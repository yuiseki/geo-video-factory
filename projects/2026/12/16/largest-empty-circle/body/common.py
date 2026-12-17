"""Shared parts of the body's chapters (largest-empty-circle): the chapter's voice and timing, fonts, colours,
subtitles, the credit bar, the series' tag, the map of inhabited 1 km cells (the opening's CellMap), circles,
the opening's aerial renderer, photos, illustrations, cards, the encoder and the contact sheet.

Chapters import this (each chapter's render.py puts body/ on sys.path); they do not import each other, and they do not
change this file. The looks are the opening's (../opening/compose.py), so a cut from the opening or from another
chapter does not jump.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BODY = Path(__file__).resolve().parent
PROJ = BODY.parent
REPO = next(p for p in BODY.parents if (p / "packages" / "pipeline").is_dir())
OPENING = PROJ / "opening"
TRIAL = PROJ / "trial" / "out"                     # rank.json, lowland.json, contents.json, farthest_islets.json, past_years.json
DATA = BODY / "data"                               # this body's own small tables (road.json)
CACHE = REPO / "tmp" / ".cache" / "largest-empty-circle"   # land_muni.npy, radius_*.npz, past/ (not in git)
MESH = "/sata_hdd_24tb/hf_data/__published/estat-census-mesh-2020/data/parquet/T001100.parquet"
N03 = REPO / "tmp" / ".cache" / "enclaves-of-japan" / "n03"            # 国土数値情報 N03 (2021), per prefecture
IRASUTOYA = REPO / "tmp" / ".cache" / "irasutoya"
RENDERER = REPO / "packages" / "renderer" / "dist" / "src" / "render.js"
sys.path.insert(0, str(REPO / "packages" / "pipeline"))

W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

# ---------------------------------------------------------------- one colour, one meaning (the whole video, as the opening)
SEA = (18, 71, 74)            # the sea
EMPTY = (248, 243, 228)       # land where nobody lives
LIVED = (176, 52, 38)         # a 1 km square where people live
RED = (255, 43, 43)           # a circle with nobody in it (the thumbnails' red); nothing else
YELLOW = (255, 238, 84)       # the thing being pointed at now (the square a circle touches, "0人", the series' tag)
HILITE = (110, 210, 255)      # the bar being talked about, in charts
GREY = (150, 158, 176)        # the other bars in a chart
WHITE = (255, 255, 255)
PALE = (205, 214, 232)        # small text
DARK = (22, 22, 29)             # the background of cards and charts
RENDER_CREDIT = 34            # the renderer's own credit bar (creditBar: true), cut off by aerial_frame()


def data(name):
    """trial/out/<name>.json (rank, lowland, contents, farthest_islets, past_years) or body/data/<name>.json (road)."""
    p = DATA / f"{name}.json"
    return json.loads((p if p.exists() else TRIAL / f"{name}.json").read_text())


def diameter(r_km) -> str:
    """The way the narration says a size: the diameter in whole km ("44")."""
    return f"{2 * r_km:.0f}"


# ---------------------------------------------------------------- basics
_fonts: dict = {}


def font(size, bold=False):
    k = (int(size), bold)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(FONT_B if bold else FONT, int(size), index=0)
    return _fonts[k]


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def ramp(t, a, d=0.35):
    return ease((t - a) / d)


def pop(t, a, d=0.35):
    """A scale for something that pops in (only for what should be looked at): overshoots a little and settles."""
    u = min(max((t - a) / d, 0.0), 1.0)
    return 1 + 0.18 * math.sin(math.pi * u) if u < 1 else 1.0


def text(d, xy, s, size, fill=WHITE, anchor="la", bold=False, alpha=1.0, stroke=0):
    if alpha <= 0.01:
        return
    fill = tuple(fill[:3]) + (int(255 * alpha),)
    d.text(xy, s, font=font(size, bold), fill=fill, anchor=anchor, stroke_width=stroke,
           stroke_fill=(0, 0, 0, int(220 * alpha)) if stroke else None)


def kms(v):
    return f"{v:,.0f}"


def canvas(colour=DARK):
    """A new RGBA frame and its drawer. Careful: on an RGBA image a translucent fill REPLACES the pixels (no blend).
    For translucency draw on an RGB image (im.convert("RGB")) with ImageDraw.Draw(im, "RGBA"), or on a transparent
    layer that is then alpha_composite'd (STYLE.md)."""
    im = Image.new("RGBA", (W, H), tuple(colour) + (255,))
    return im, ImageDraw.Draw(im, "RGBA")


def fade(im: Image.Image, a: float) -> Image.Image:
    """im with its alpha multiplied by a (for pasting an RGBA layer at partial strength)."""
    if a >= 0.999:
        return im
    im = im.copy()
    im.putalpha(Image.eval(im.getchannel("A"), lambda v, a=a: int(v * a)))
    return im


def blend(a: Image.Image, b: Image.Image, u: float) -> Image.Image:
    """A cross-fade from a to b (u 0..1), both W x H."""
    u = ease(u)
    if u <= 0:
        return a
    if u >= 1:
        return b
    return Image.blend(a.convert("RGBA"), b.convert("RGBA"), u)


# ---------------------------------------------------------------- the chapter's voice
class Chapter:
    """body/out/chNN/lines.json and voice.wav (split_chapters.py), with each line's accent phrases."""

    def __init__(self, n: int):
        import re
        self.n = n
        self.dir = BODY / "out" / f"ch{n:02d}"
        self.voice = self.dir / "voice.wav"
        self.lines = json.loads((self.dir / "lines.json").read_text())["lines"]
        with wave.open(str(self.voice)) as w:
            self.total = w.getnframes() / w.getframerate()
        mine = [r for r in json.loads((BODY / "out" / "timing.json").read_text())["lines"] if int(r["chapter"]) == n]
        self.phrases = [[(re.sub(r"['_]", "", k), t) for k, t in r["phrases"]] for r in mine]

    def at(self, i, kana=None):
        """When line i starts, or one of its accent phrases (kana as VOICEVOX writes it, marks dropped)."""
        l = self.lines[i]
        if kana is None:
            return l["start"]
        for k, t in self.phrases[i]:
            if k.startswith(kana):
                return l["start"] + t
        raise KeyError(f"{kana} not in line {i}: {[k for k, _ in self.phrases[i]]}")

    def end(self, i):
        return self.lines[i]["start"] + self.lines[i]["dur"]


# ---------------------------------------------------------------- furniture: subtitles, the credit bar, the tag
def subtitle_rows(s: str, size: int = 46) -> list[str]:
    """Break a line at the full stop or comma nearest the middle, again and again, until every row fits."""
    if font(size).getlength(s) <= W - 160:
        return [s]
    cuts = [i + 1 for i, c in enumerate(s[:-1]) if c in "、。"]
    if not cuts:
        return [s]
    k = min(cuts, key=lambda i: abs(i - len(s) / 2))
    return subtitle_rows(s[:k], size) + subtitle_rows(s[k:], size)


def subtitles(d, t, ch: Chapter):
    """The line being spoken, above the credit bar (the opening's look). A long line takes two or three rows;
    a longer one is shown sentence by sentence."""
    for l in ch.lines:
        if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
            rows = subtitle_rows(l["text"])
            if len(rows) > 2:
                sents = [x + "。" for x in l["text"].split("。") if x]
                f = (t - l["start"]) / max(l["dur"], 0.1)
                acc = 0
                for x in sents:
                    acc += len(x) / len(l["text"])
                    if f <= acc or x is sents[-1]:
                        rows = subtitle_rows(x)
                        break
            for j, row in enumerate(rows):
                size = 46 if font(46).getlength(row) <= W - 120 else 40
                text(d, (W / 2, 1012 - 56 * (len(rows) - 1 - j)), row, size, anchor="ms", stroke=5)


CREDIT_CENSUS = "人口: 総務省「令和2年国勢調査」1kmメッシュ (e-Stat)"
CREDIT_CENSUS_PAST = "人口: 総務省「国勢調査」2005〜2020年 1kmメッシュ (e-Stat)"
CREDIT_LAND = "陸地: 国勢調査の小地域境界"
CREDIT_MAP = "空中写真・標高: 国土地理院"
CREDIT_OSM = "道・地名: © OpenStreetMap contributors (ODbL)"
CREDIT_N03 = "行政区域: 国土数値情報 (国土交通省)"
CREDIT_IRASUTOYA = "イラスト: いらすとや"
CREDIT_VOICE = "VOICEVOX:四国めたん"


def credits(*parts):
    return "、".join([p for p in parts if p] + [CREDIT_VOICE])


def credit_bar(d, credit: str):
    """Always the very bottom of the frame (y 1050-1080), subtitles or not."""
    d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
    f = font(15, True)
    size = 15 if f.getlength(credit) < W - 40 else int(15 * (W - 40) / f.getlength(credit))
    text(d, (W / 2, H - 9), credit, size, fill=(160, 172, 196), anchor="ms", bold=True)


def tag(d, alpha=1.0):
    """The series' tag 地理異変探索室, top right (the opening's and the thumbnails'). Only in chapters 2 and 9."""
    s, size = "地理異変探索室", 34
    w = font(size).getlength(s)
    x1, y0 = W - 56, 52
    d.rounded_rectangle((x1 - w - 44, y0, x1, y0 + size + 30), 10, fill=(22, 22, 29, int(225 * alpha)),
                        outline=YELLOW + (int(255 * alpha),), width=3)
    text(d, (x1 - w - 22, y0 + 12), s, size, fill=YELLOW, alpha=alpha)


def card(d, x, y, title, sub=None, alpha=1.0, title_col=WHITE, size=52):
    """The opening's card: a dark rounded box with a big title and an optional smaller line under it.
    Returns the box (x0, y0, x1, y1)."""
    w = max(font(size).getlength(title), font(30, True).getlength(sub) if sub else 0) + 64
    h = size + (58 if sub else 0) + 44
    if alpha > 0.01:
        d.rounded_rectangle((x, y, x + w, y + h), 16, fill=(22, 22, 29, int(215 * alpha)),
                            outline=(150, 166, 200, int(255 * alpha)), width=2)
        text(d, (x + 32, y + 22), title, size, fill=title_col, alpha=alpha)
        if sub:
            text(d, (x + 32, y + 30 + size + 12), sub, 30, fill=PALE, alpha=alpha, bold=True)
    return (x, y, x + w, y + h)


def zero_people(d, x=72, y=60, label="この円の中、", alpha=1.0):
    """The opening's "この円の中、/ 住人 0人" (0人 in yellow)."""
    text(d, (x, y), label, 72, alpha=alpha, stroke=7)
    text(d, (x, y + 90), "住人", 72, alpha=alpha, stroke=7)
    text(d, (x + font(72).getlength("住人 "), y + 90), "0人", 72, fill=YELLOW, alpha=alpha, stroke=7)


def legend(d, x=72, y=300, alpha=1.0, lit=None):
    """The opening's legend: the red-brown square = a 1 km square where people live, the white = land with nobody.
    lit: 0 or 1 to enlarge that square a little (when the narration names it)."""
    for k, (col, label) in enumerate([(LIVED, "人が住む 1 km 四方のマス"), (EMPTY, "誰も住んでいない陸地")]):
        yy = y + k * 62
        sz = 38 * (1.25 if lit == k else 1.0)
        d.rectangle((x, yy + 19 - sz / 2, x + sz, yy + 19 + sz / 2), fill=tuple(col) + (int(255 * alpha),),
                    outline=(0, 0, 0, int(255 * alpha)), width=3)
        text(d, (x + 60, yy), label, 36, alpha=alpha, stroke=4)


# ---------------------------------------------------------------- the map of inhabited cells (the opening's look)
LAT0, LAT1, LON0, LON1 = 30.0, 45.6, 128.4, 146.2      # the raster's box: the main islands (not Okinotori or Iwo)
JAPAN = (137.3, 37.8, (H - 40) / (LAT1 - LAT0 - 0.6))  # a view: centre lon, lat, px per degree of latitude
HOKKAIDO = (142.9, 43.45, 205.0)
KANTO = (139.3, 35.9, 520.0)


def cells() -> np.ndarray:
    """0 sea, 1 land with nobody, 2 land in an inhabited 1 km cell (2020), on the 250 m grid of the box above.
    Made once by the opening (opening/out/cells.npy)."""
    return np.load(OPENING / "out" / "cells.npy", mmap_mode="r")


class CellMap:
    """The opening's map. view = (lon, lat, ppd): centre and px per degree of latitude.
    m.view(*view) -> RGBA frame; CellMap.px(view, lon, lat) -> (x, y); m.circle(d, view, lon, lat, r_km)."""

    def __init__(self, c: np.ndarray | None = None):
        self.c = cells() if c is None else c
        self.rand = np.random.default_rng(7).random((self.c.shape[0] // 4 + 1, self.c.shape[1] // 4 + 1)).astype(np.float32)

    def view(self, lon, lat, ppd, white=1.0):
        """white: how far the uninhabited cells have turned from red to white (each 1 km cell at its own moment)."""
        k = math.cos(math.radians(lat))
        dlat, dlon = H / 2 / ppd, W / 2 / (ppd * k)
        i0, i1 = (LAT1 - (lat + dlat)) * 480, (LAT1 - (lat - dlat)) * 480
        j0, j1 = (lon - dlon - LON0) * 320, (lon + dlon - LON0) * 320
        ii0, ii1 = max(0, int(math.floor(i0))), min(self.c.shape[0], int(math.ceil(i1)))
        jj0, jj1 = max(0, int(math.floor(j0))), min(self.c.shape[1], int(math.ceil(j1)))
        sub = np.asarray(self.c[ii0:ii1, jj0:jj1])
        if white < 1.0:
            r = np.repeat(np.repeat(self.rand[ii0 // 4:(ii1 + 3) // 4, jj0 // 4:(jj1 + 3) // 4], 4, 0), 4, 1)
            r = r[ii0 % 4:ii0 % 4 + sub.shape[0], jj0 % 4:jj0 % 4 + sub.shape[1]]
            sub = np.where((sub == 1) & (r > white), 2, sub)
        can = Image.new("RGB", (W, H), SEA)
        if sub.size:
            rgb = np.array([SEA, EMPTY, LIVED], np.uint8)[sub]
            im = Image.fromarray(rgb)
            sx, sy = W / (j1 - j0), H / (i1 - i0)
            w, h = max(1, round(sub.shape[1] * sx)), max(1, round(sub.shape[0] * sy))
            im = im.resize((w, h), Image.BOX if sx < 1 else Image.NEAREST)
            can.paste(im, (round((jj0 - j0) * sx), round((ii0 - i0) * sy)))
        return can.convert("RGBA")

    @staticmethod
    def px(view, lon, lat):
        clon, clat, ppd = view
        k = math.cos(math.radians(clat))
        return W / 2 + (lon - clon) * ppd * k, H / 2 - (lat - clat) * ppd

    @staticmethod
    def circle(d, view, lon, lat, r_km, alpha=1.0, width=12, label=None, size=48):
        """A circle with nobody in it: red with a black edge, as in the opening. label above it (e.g. "直径 44 km")."""
        cx, cy = CellMap.px(view, lon, lat)
        rpx = r_km / 110.95 * view[2]
        width = max(3, min(width, int(rpx / 5)))        # a small circle gets a thin line, so it does not fill in
        for wdt, col in ((width + max(3, width // 2), (0, 0, 0, int(200 * alpha))), (width, RED + (int(255 * alpha),))):
            d.ellipse((cx - rpx, cy - rpx, cx + rpx, cy + rpx), outline=col, width=wdt)
        if label:
            text(d, (cx, cy - rpx - 30), label, size, anchor="ms", alpha=alpha, stroke=6)
        return cx, cy, rpx


def lerp_view(a, b, u):
    u = ease(u)
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u,
            math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * u))


def mesh_sw(year=2020):
    """The south-west corners (lon, lat numpy arrays) of the inhabited 1 km cells of the 2020 census, whole Japan
    (the islands outside the CellMap's box too). Other years: see trial/09_past_years.py (CACHE/past/<year>/*.zip)."""
    p = CACHE / "mesh_sw_2020.npy"
    if not p.exists():
        import duckdb
        c = np.array([int(r[0]) for r in duckdb.connect().execute(f"select distinct KEY_CODE from '{MESH}'").fetchall()])
        lat = c // 1000000 / 1.5 + c // 1000 % 10 / 12 + c // 10 % 10 / 120
        lon = c // 10000 % 100 + 100 + c // 100 % 10 / 8 + c % 10 / 80
        np.save(p, np.stack([lon, lat]))
    lon, lat = np.load(p)
    return lon, lat


def pref_outline(pref_code: int):
    """The outline of a prefecture (N03, 2021) as a list of rings of (lon, lat). pref_code: 27 = 大阪府 etc."""
    gj = json.loads(next(N03.glob(f"N03-21_{pref_code:02d}_210101.geojson")).read_text())
    rings = []
    for ft in gj["features"]:
        g = ft["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        rings += [p[0] for p in polys]
    return rings


# ---------------------------------------------------------------- the opening's aerial renderer (heavy)
def circle_coords(lon, lat, r_km, n=180):
    return [[lon + r_km * math.sin(2 * math.pi * k / n) / (111.32 * math.cos(math.radians(lat))),
             lat + r_km * math.cos(2 * math.pi * k / n) / 110.95] for k in range(n + 1)]


def cam(center, zoom, pitch, bearing):
    return {"center": list(center), "zoom": zoom, "pitch": pitch, "bearing": bearing}


def aerial(chdir: Path, name: str, duration: float, frm: dict, to: dict, overlays=(), exaggeration=1.5):
    """Render one aerial cut (地理院の空中写真と標高, the opening's look) into chdir/out/<name>/frames/*.jpg and return
    the frame paths. overlays: renderer overlays, e.g. {"type": "line", "coords": circle_coords(...), "color": "#ff2b2b",
    "width": 14} (a line's "draw" window is a FRACTION of the cut, start it at -0.005). Cached: the render runs again
    only when the shot changes. The renderer is shared by the chapters: one at a time (a lock file)."""
    spec = {"width": W, "height": H, "fps": FPS, "base": "seamlessphoto", "dem": "gsi", "hillshade": 0.3,
            "exaggeration": exaggeration, "creditBar": True, "subtitles": False,
            "shots": [{"duration": round(duration, 3), "ease": "smoothstep", "from": frm, "to": to,
                       "overlays": list(overlays)}]}
    shots = chdir / "shots"
    shots.mkdir(parents=True, exist_ok=True)
    js = shots / f"{name}.json"
    out = chdir / "out" / name
    frames = sorted((out / "frames").glob("*.jpg")) + sorted((out / "frames").glob("*.png"))
    new = json.dumps(spec, ensure_ascii=False)
    if js.exists() and js.read_text() == new and len(frames) >= int(duration * FPS) - 1:
        return frames
    js.write_text(new)
    CACHE.mkdir(parents=True, exist_ok=True)
    subprocess.run(["flock", str(CACHE / "renderer.lock"), "node", str(RENDERER), str(js), "--project", str(chdir),
                    "--out", str(out), "--layer", "map", "--no-voice"], check=True, stdin=subprocess.DEVNULL)
    return sorted((out / "frames").glob("*.jpg")) + sorted((out / "frames").glob("*.png"))


def aerial_frame(frames, t0, t) -> Image.Image:
    """The frame of an aerial cut that started at t0, at time t, with the renderer's credit bar cut off (a 3 % zoom,
    as the opening)."""
    i = min(len(frames) - 1, max(0, int((t - t0) * FPS)))
    im = Image.open(frames[i]).convert("RGB")
    h = H - RENDER_CREDIT
    w = h * W / H
    return im.crop(((W - w) / 2, 0, (W + w) / 2, h)).resize((W, H), Image.LANCZOS).convert("RGBA")


def opening_cut(name) -> list[Path]:
    """The frames of one of the opening's aerial cuts (hidaka, jukai, alps, tokuyama), to reuse."""
    return sorted((OPENING / "out" / name / "frames").glob("*.jpg")) + sorted((OPENING / "out" / name / "frames").glob("*.png"))


# ---------------------------------------------------------------- photos and illustrations
def photo(ref):
    from photos import photo_store
    p = photo_store.path(ref)
    if p is None:
        raise FileNotFoundError(f"{ref} is not in the photo store (put it there first, geo-video-materials)")
    return Image.open(p).convert("RGB")


def photo_frame(img: Image.Image, t, t0, t1, zoom=(1.0, 1.08), focus=(0.5, 0.5)):
    """A photo filling the frame, slowly pushing in from t0 to t1. A tall photo sits on a blurred copy of itself."""
    u = ease((t - t0) / max(0.1, t1 - t0))
    z = zoom[0] + (zoom[1] - zoom[0]) * u
    iw, ih = img.size
    if iw / ih >= W / H * 0.85:
        sc = max(W / iw, H / ih) * z
        big = img.resize((int(iw * sc), int(ih * sc)), Image.LANCZOS)
        x = int((big.width - W) * focus[0]); y = int((big.height - H) * focus[1])
        return big.crop((x, y, x + W, y + H)).convert("RGBA")
    back = img.resize((W, int(ih * W / iw)), Image.BILINEAR)
    back = back.crop((0, (back.height - H) // 2, W, (back.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(30))
    back = Image.eval(back, lambda v: int(v * 0.45))
    sc = H / ih * z
    fg = img.resize((int(iw * sc), int(ih * sc)), Image.LANCZOS)
    y = int((fg.height - H) * focus[1])
    back = back.convert("RGBA")
    back.paste(fg.crop((0, y, fg.width, y + H)), ((W - fg.width) // 2, 0))
    return back


def irasutoya(name: str, height: int) -> Image.Image:
    """A PNG kept in the shared cache (tmp/.cache/irasutoya/<name>), scaled to `height` px."""
    im = Image.open(IRASUTOYA / name).convert("RGBA")
    return im.resize((int(im.width * height / im.height), height), Image.LANCZOS)


def bob(t, phase=0.0, amp=6):
    return int(amp * math.sin(2 * math.pi * (t * 0.6 + phase)))


# ---------------------------------------------------------------- output
def render(frame, ch: Chapter, out: Path):
    """frame(t) -> RGBA image WITH subtitles and the credit bar drawn last; out: chNN/candidates/chNN.mp4."""
    out.parent.mkdir(parents=True, exist_ok=True)
    n = int(round(ch.total * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(ch.voice), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-shortest", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).convert("RGB").tobytes())
    p.stdin.close()
    p.wait()
    return out


def contact_sheet(frame, ch: Chapter, out: Path, step=2.0):
    ts = np.arange(0.2, ch.total, step)
    cols = 4
    sheet = Image.new("RGB", (cols * 480, math.ceil(len(ts) / cols) * 270))
    for k, t in enumerate(ts):
        sheet.paste(frame(float(t)).convert("RGB").resize((480, 270), Image.LANCZOS), ((k % cols) * 480, (k // cols) * 270))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=85)
    return out
