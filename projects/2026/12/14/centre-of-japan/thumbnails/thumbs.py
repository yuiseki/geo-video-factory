"""Thumbnail candidates for centre-of-japan (../thumbs.md), 1280x720 JPEG under 2 MB.

    uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow python thumbs.py <T001100.parquet> [ids...]

The base picture is Japan drawn only from where people live: the 2020 census by 1 km grid square
(e-Stat, T001100), each square's people summed into pixels, log-scaled and given a glow, so the
country appears as lights on black. No other map is drawn.

  A  「日本の中心」は、どこ？          the lights alone (the open question, a control)
  B  「日本の中心」が、7つ？           seven '?' pins at the seven centres the video measures, unnamed
  C  日本の中心は、東京じゃない！？     a pin on Tokyo station, struck through
  D  この円に、日本人の半分。どこ？     a circle of radius 197.8 km off the coast, to be placed
  E  「日本のへそ」は、本当に中心？      the 135 E meridian and 35 N parallel crossing at Nishiwaki's claimed navel
  F  1億2614万人の真ん中は、どこ？      the lights and the census total, the size of the question

The series 「地理異変探索室」 (2026-12-15) re-words A, C and F round the anomaly, on the same pictures:
  G  日本地図に異変！ 日本の中心が、7か所？   A's lights alone
  H  日本の中心が、7か所。東京は、1つも無い！？  C's Tokyo struck through
  I  1億2614万人の真ん中が、7か所！？        F's lights, 「真ん中」 red as the owner asked for F

No answer is written: no place names of the centres, no circle at its true place, no years.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import duckdb
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "candidates"
TRIAL = HERE.parent / "trial"
TW, TH = 1280, 720
SS = 2  # supersampling
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
R_KM = 6371.0
TOKYO_STATION = (35.6812, 139.7671)
HALF_RADIUS_KM = 197.8  # trial/smallest_circle_census2020.json, share 0.5


class Frame:
    """Equirectangular with the x axis shrunk by cos(lat0), so shapes near the middle are true."""

    def __init__(self, lon_min: float, lon_span: float, lat_max: float, lat0: float = 36.0):
        self.c = math.cos(math.radians(lat0))
        self.k = TW * SS / (lon_span * self.c)
        self.lon_min, self.lat_max = lon_min, lat_max

    def xy(self, lat, lon):
        return (np.asarray(lon) - self.lon_min) * self.c * self.k, (self.lat_max - np.asarray(lat)) * self.k


def load(path: str):
    rows = duckdb.sql(f"SELECT KEY_CODE, CAST(T001100001 AS BIGINT) FROM read_parquet('{path}')").fetchall()
    code = np.array([int(c) for c, _ in rows])
    pop = np.array([p for _, p in rows], dtype=np.float64)
    p, u = code // 1_000_000, code // 10_000 % 100
    q, r = code // 1000 % 10, code // 100 % 10
    s, t = code // 10 % 10, code % 10
    lat = p / 1.5 + q / 12 + s / 120 + 1 / 240
    lon = u + 100 + r / 8 + t / 80 + 1 / 160
    return lat, lon, pop


def lights(lat, lon, pop, fr: Frame) -> Image.Image:
    W, H = TW * SS, TH * SS
    x, y = fr.xy(lat, lon)
    ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
    acc = np.zeros((H, W))
    np.add.at(acc, (y[ok].astype(int), x[ok].astype(int)), pop[ok])
    v = np.log1p(acc) / np.log1p(acc.max())
    core = Image.fromarray((np.clip(v * 1.15, 0, 1) * 255).astype(np.uint8))
    glow = core.filter(ImageFilter.GaussianBlur(6 * SS))
    halo = core.filter(ImageFilter.GaussianBlur(22 * SS))
    c, g, h = (np.asarray(im, np.float32) / 255 for im in (core, glow, halo))
    # warm city light: white cores, amber glow, a faint deep-orange halo
    rgb = (c[..., None] * np.array([1.0, 0.95, 0.82]) + g[..., None] * np.array([1.6, 1.0, 0.35]) * 0.9
           + h[..., None] * np.array([0.9, 0.35, 0.08]) * 1.2)
    bg = np.array([0.02, 0.03, 0.07])
    img = np.clip(bg + rgb, 0, 1)
    return Image.fromarray((img * 255).astype(np.uint8))


def font(px: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT, px * SS)


def headline(d: ImageDraw.ImageDraw, lines, x=48, y=40, size=104, gap=18, colour="#ffffff", accent=None):
    """Big words only. `accent` maps a line index to (substring, colour) for one highlighted word."""
    yy = y * SS
    for i, line in enumerate(lines):
        f = font(size)
        xx = x * SS
        parts = [(line, colour)]
        if accent and i in accent:
            sub, col = accent[i]
            a, b = line.split(sub, 1)
            parts = [(a, colour), (sub, col), (b, colour)]
        for text, col in parts:
            if not text:
                continue
            d.text((xx, yy), text, font=f, fill=col, stroke_width=7 * SS, stroke_fill="#05060c")
            xx += d.textlength(text, font=f)
        yy += (size + gap) * SS


def pin(d: ImageDraw.ImageDraw, px, py, r=30, fill="#ffd23f", mark="?", mark_fill="#0a0c18"):
    """A teardrop pin whose tip is at (px, py)."""
    r *= SS
    cx, cy = px, py - r * 2.1
    d.polygon([(px, py), (cx - r * 0.78, cy + r * 0.6), (cx + r * 0.78, cy + r * 0.6)], fill=fill,
              outline="#05060c", width=3 * SS)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline="#05060c", width=3 * SS)
    d.polygon([(px, py - 4 * SS), (cx - r * 0.7, cy + r * 0.55), (cx + r * 0.7, cy + r * 0.55)], fill=fill)
    if mark:
        f = ImageFont.truetype(FONT, int(r * 1.45))
        w = d.textlength(mark, font=f)
        d.text((cx - w / 2, cy - r * 0.98), mark, font=f, fill=mark_fill)


def circle_points(lat0, lon0, km, n=240):
    """Points at a great-circle distance `km` from (lat0, lon0)."""
    a = km / R_KM
    la0, lo0 = math.radians(lat0), math.radians(lon0)
    pts = []
    for i in range(n):
        b = 2 * math.pi * i / n
        la = math.asin(math.sin(la0) * math.cos(a) + math.cos(la0) * math.sin(a) * math.cos(b))
        lo = lo0 + math.atan2(math.sin(b) * math.sin(a) * math.cos(la0), math.cos(a) - math.sin(la0) * math.sin(la))
        pts.append((math.degrees(la), math.degrees(lo)))
    return pts


def save(img: Image.Image, name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{name}.jpg"
    img.resize((TW, TH), Image.LANCZOS).save(out, "JPEG", quality=90)
    assert out.stat().st_size < 2_000_000, out
    return out


def centres():
    c = json.loads((TRIAL / "japan_centres_2020.json").read_text())
    half = json.loads((TRIAL / "smallest_circle_census2020.json").read_text())["circles"]
    pts = [(v["lat"], v["lon"]) for v in c.values()]
    pts += [(h["centre_lat"], h["centre_lon"]) for h in half if h["share"] == 0.5]
    assert len(pts) == 7, pts
    return pts


WIDE = Frame(lon_min=121.0, lon_span=36.0, lat_max=46.2)    # all of Japan's main islands, the southern sea pins
NEAR = Frame(lon_min=127.0, lon_span=22.0, lat_max=41.0)    # Kyushu to Tohoku, for the circle at a readable size


def make(ids, data):
    lat, lon, pop = data
    made = []
    if "A" in ids:
        img = lights(lat, lon, pop, WIDE)
        d = ImageDraw.Draw(img)
        headline(d, ["「日本の中心」は、", "どこ？"], size=112, accent={1: ("どこ？", "#ffd23f")})
        made.append(save(img, "A-where"))
    if "B" in ids:
        img = lights(lat, lon, pop, WIDE)
        d = ImageDraw.Draw(img)
        for la, lo in sorted(centres()):  # draw southern pins first so northern ones overlap them
            x, y = WIDE.xy(la, lo)
            pin(d, float(x), float(y), r=22)
        headline(d, ["「日本の中心」が、", "7つ？"], size=112, accent={1: ("7つ", "#ffd23f")})
        made.append(save(img, "B-seven"))
    if "C" in ids:
        img = lights(lat, lon, pop, WIDE)
        d = ImageDraw.Draw(img)
        x, y = (float(v) for v in WIDE.xy(*TOKYO_STATION))
        pin(d, x, y, r=34, fill="#ffffff", mark="")
        s, cy = 44 * SS, y - 71 * SS  # the cross sits on the pin's head
        for dx in (-1, 1):
            d.line([(x - s, cy - dx * s), (x + s, cy + dx * s)], fill="#05060c", width=26 * SS)
        for dx in (-1, 1):
            d.line([(x - s, cy - dx * s), (x + s, cy + dx * s)], fill="#ff3b3b", width=15 * SS)
        f = font(72)
        d.text((x + 52 * SS, cy - 46 * SS), "東京", font=f, fill="#ffffff", stroke_width=7 * SS, stroke_fill="#05060c")
        headline(d, ["日本の中心は、", "東京じゃない！？"], size=104, accent={1: ("じゃない！？", "#ff5a4a")})
        made.append(save(img, "C-not-tokyo"))
    if "D" in ids:
        img = lights(lat, lon, pop, NEAR)
        d = ImageDraw.Draw(img)
        # the circle is drawn off the coast, at its true size for this map, waiting to be placed
        cl, co = 32.9, 142.3
        pts = [tuple(float(v) for v in NEAR.xy(a, b)) for a, b in circle_points(cl, co, HALF_RADIUS_KM)]
        for i in range(0, len(pts), 2):
            d.line([pts[i], pts[(i + 1) % len(pts)]], fill="#ffd23f", width=8 * SS)
        cx, cy = (float(v) for v in NEAR.xy(cl, co))
        f = font(150)
        w = d.textlength("?", font=f)
        d.text((cx - w / 2, cy - 110 * SS), "?", font=f, fill="#ffd23f", stroke_width=6 * SS, stroke_fill="#05060c")
        headline(d, ["この円に、", "日本人の半分。", "どこに置く？"], size=96, gap=10,
                 accent={1: ("半分", "#ffd23f"), 2: ("どこに置く？", "#ffd23f")})
        made.append(save(img, "D-half-circle"))
    if "E" in ids:
        img = lights(lat, lon, pop, WIDE)
        d = ImageDraw.Draw(img)
        # the navel is a claim the video tests (chapter 2), not one of its answers
        x0, _ = WIDE.xy(35.0, 135.0)
        _, y0 = WIDE.xy(35.0, 135.0)
        x0, y0 = float(x0), float(y0)
        for i in range(0, TH * SS, 24 * SS):
            d.line([(x0, i), (x0, i + 14 * SS)], fill="#9fd8ff", width=4 * SS)
        for i in range(0, TW * SS, 24 * SS):
            d.line([(i, y0), (i + 14 * SS, y0)], fill="#9fd8ff", width=4 * SS)
        pin(d, x0, y0, r=30, fill="#ffd23f", mark="?")
        f = font(60)
        d.text((x0 + 26 * SS, y0 + 14 * SS), "日本のへそ", font=f, fill="#ffffff", stroke_width=7 * SS,
               stroke_fill="#05060c")
        headline(d, ["「日本のへそ」は、", "本当に中心？"], size=104, accent={1: ("本当に", "#ffd23f")})
        made.append(save(img, "E-navel"))
    if "F" in ids:
        img = lights(lat, lon, pop, WIDE)
        d = ImageDraw.Draw(img)
        assert round(pop.sum()) == 126_146_099
        headline(d, ["1億2614万人の", "真ん中は、どこ？"], size=112,
                 accent={0: ("1億2614万人", "#ffd23f"), 1: ("真ん中", "#ff5a4a")})  # red: the owner, 2026-12-15
        made.append(save(img, "F-everyone"))
    if "G" in ids:
        img = lights(lat, lon, pop, WIDE)
        d = ImageDraw.Draw(img)
        headline(d, ["日本地図に異変！", "日本の中心が、7か所？"], size=100, accent={1: ("7か所？", "#ffd23f")})
        made.append(save(img, "G-anomaly-seven"))
    if "H" in ids:
        img = lights(lat, lon, pop, WIDE)
        d = ImageDraw.Draw(img)
        x, y = (float(v) for v in WIDE.xy(*TOKYO_STATION))
        pin(d, x, y, r=34, fill="#ffffff", mark="")
        s_, cy = 44 * SS, y - 71 * SS
        for dx in (-1, 1):
            d.line([(x - s_, cy - dx * s_), (x + s_, cy + dx * s_)], fill="#05060c", width=26 * SS)
        for dx in (-1, 1):
            d.line([(x - s_, cy - dx * s_), (x + s_, cy + dx * s_)], fill="#ff3b3b", width=15 * SS)
        f = font(72)
        d.text((x + 52 * SS, cy - 46 * SS), "東京", font=f, fill="#ffffff", stroke_width=7 * SS, stroke_fill="#05060c")
        headline(d, ["日本の中心が、7か所。", "東京は、1つも無い！？"], size=100,
                 accent={0: ("7か所", "#ffd23f"), 1: ("1つも無い！？", "#ff5a4a")})
        made.append(save(img, "H-anomaly-tokyo"))
    if "I" in ids:
        img = lights(lat, lon, pop, WIDE)
        d = ImageDraw.Draw(img)
        assert round(pop.sum()) == 126_146_099
        headline(d, ["1億2614万人の", "真ん中が、7か所！？"], size=112,
                 accent={0: ("1億2614万人", "#ffd23f"), 1: ("真ん中", "#ff5a4a")})
        made.append(save(img, "I-anomaly-everyone"))
    return made


def contact_sheet(paths):
    """The candidates at 240 px wide, as they are seen in a list on a phone."""
    small = [Image.open(p).resize((240, 135), Image.LANCZOS) for p in paths]
    sheet = Image.new("RGB", (260 * len(small) + 20, 155), "#ffffff")
    for i, s in enumerate(small):
        sheet.paste(s, (20 + 260 * i, 10))
    sheet.save(OUT / "_small.png")


if __name__ == "__main__":
    ids = set(sys.argv[2:]) or {"A", "B", "C", "D", "E", "F", "G", "H", "I"}
    made = make(ids, load(sys.argv[1]))
    contact_sheet(sorted(OUT.glob("[A-Z]-*.jpg")))
    for p in made:
        print(p, p.stat().st_size)
