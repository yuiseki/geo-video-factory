"""Shared parts of the body's chapters (santa-delivers-japan): the chapter's voice and timing, fonts, colours,
subtitles, the credit bar, Santa's road and the children's squares on a flat map of Japan, the opening's furniture
(the three mysteries, the road counter, the legend, Santa), the Earth, photos, illustrations, cards, the encoder and
the contact sheet.

Chapters import this (each chapter's render.py puts body/ on sys.path); they do not import each other, and they do not
change this file. The looks are the opening's (../opening/compose.py), so a cut from the opening or from another
chapter does not jump.
"""
from __future__ import annotations

import csv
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
DATA = BODY / "data"                               # prep_data.py
ROUTE_CSV = REPO / "tmp" / ".cache" / "santa-route" / "route.csv"     # trial/santa_route.py (not in git)
TEX = REPO / "tmp" / ".cache" / "santa-body"      # earth_bluemarble_4096.jpg, moon_lroc_color_1k.jpg (NASA, PD)
N03 = REPO / "tmp" / ".cache" / "enclaves-of-japan" / "n03"            # 国土数値情報 N03 (2021), per prefecture
IRASUTOYA = REPO / "tmp" / ".cache" / "irasutoya"
RENDERER = REPO / "packages" / "renderer" / "dist" / "src" / "render.js"
sys.path.insert(0, str(REPO / "packages" / "pipeline"))
sys.path.insert(0, str(REPO / ".agents" / "skills" / "geo-video-thumbnail" / "assets"))

W, H, FPS = 1920, 1080, 30
def _font_file(weight: str) -> str:
    """Noto Sans CJK JP: the Linux package's .ttc (face 0 is JP), or the .otf a Mac user installs in ~/Library/Fonts."""
    import os
    for f in (f"/usr/share/fonts/opentype/noto/NotoSansCJK-{weight}.ttc",
              os.path.expanduser(f"~/Library/Fonts/NotoSansCJKjp-{weight}.otf"),
              f"/Library/Fonts/NotoSansCJKjp-{weight}.otf"):
        if os.path.exists(f):
            return f
    raise FileNotFoundError(f"Noto Sans CJK JP {weight} is not installed")


FONT = _font_file("Black")
FONT_B = _font_file("Bold")

# ---------------------------------------------------------------- one colour, one meaning (the whole video)
YELLOW = (255, 238, 84)       # a 1 km square with children (the opening's glow); nothing else
RED = (255, 59, 59)           # Santa's road (the opening's line), the mysteries' numbers; nothing else
HILITE = (110, 210, 255)      # the bar or thing being talked about, in charts and diagrams
GREY = (150, 158, 176)        # the other bars in a chart
WHITE = (255, 255, 255)
PALE = (205, 214, 232)        # small text
DARK = (14, 28, 25)           # the background: a fir-green night (Christmas, 2026-12-18); cards and veils use it too
# outlines of cards: (120, 160, 146), a frosted holly green. Data colours above never change for the season.

# ---------------------------------------------------------------- the numbers (research/findings.md, data/); never change
SQUARES = 127_058
CHILDREN = 14_955_692
ROAD_KM = 197_367             # 197,367.1
LAP_KM = 40_075               # the equator
MOON_KM = 384_400             # the mean distance to the Moon
NIGHT_H = 12                  # 18:00 to 06:00 (script.md)
SPEED_KMH = 16_447            # ROAD_KM / 12
R_EARTH, R_MOON = 6371.0, 1737.4


def data(name):
    """body/data/<name>.json (legs, places, pref_route, route_pref, top_cells)."""
    return json.loads((DATA / f"{name}.json").read_text())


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


_NIGHT = None


def night():
    """The plain background: DARK with a soft fir-green glow at the top left and a wine glow at the top right."""
    global _NIGHT
    if _NIGHT is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx, ny = xx / W, yy / H
        arr = np.zeros((H, W, 3), np.float32) + np.array(DARK, np.float32)
        arr *= (1.0 - 0.25 * ny)[..., None]
        arr += np.exp(-(((nx - 0.06) / 0.40) ** 2 + ((ny - 0.04) / 0.45) ** 2))[..., None] * np.array([3, 20, 13], np.float32)
        arr += np.exp(-(((nx - 0.94) / 0.36) ** 2 + ((ny - 0.06) / 0.40) ** 2))[..., None] * np.array([24, 3, 8], np.float32)
        _NIGHT = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    return _NIGHT.copy()


def canvas(colour=None):
    """A new RGBA frame and its drawer (the night() background unless a flat colour is given). Careful: on an RGBA image a translucent fill REPLACES the pixels (no blend).
    For translucency draw on an RGB image (im.convert("RGB")) with ImageDraw.Draw(im, "RGBA"), or on a transparent
    layer that is then alpha_composite'd (STYLE.md)."""
    im = night() if colour is None else Image.new("RGBA", (W, H), colour + (255,))
    return im, ImageDraw.Draw(im, "RGBA")


def fade(im: Image.Image, a: float) -> Image.Image:
    """im with its alpha multiplied by a (for pasting an RGBA layer at partial strength)."""
    if a >= 0.999:
        return im
    im = im.copy()
    im.putalpha(Image.eval(im.getchannel("A"), lambda v, a=a: int(v * a)))
    return im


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


# ---------------------------------------------------------------- furniture: subtitles and the credit bar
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
    """The line being spoken, above the credit bar (the opening's look). A long line takes two or three rows."""
    for l in ch.lines:
        if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
            rows = subtitle_rows(l["text"])
            if len(rows) > 3:  # a very long line: show it sentence by sentence, timed by the share of characters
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
                text(d, (W / 2, 1000 - 56 * (len(rows) - 1 - j)), row, size, anchor="ms", stroke=5)


CREDIT_CENSUS = "子ども: 総務省統計局「令和2年国勢調査」1kmメッシュ (0〜14歳)"
CREDIT_ROUTE = "道: 127,058マスを LKH で巡回 (地理動画工場)"
CREDIT_MAP = "空中写真・標高: 国土地理院"
CREDIT_EARTH = "衛星画像: NASA Blue Marble (NASA GIBS)"
CREDIT_MOON = "月: NASA SVS「CGI Moon Kit」"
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


# ---------------------------------------------------------------- the opening's furniture
QUESTIONS = ["この遠回りの行き先は？", "道の長さは全部で？", "日本の夜12時間で間に合う？"]
EMPTY = ["？", "？ km", "？"]


def mysteries(d, answers=None, highlight=None, alpha=1.0, veil=True, y0=230, title=True):
    """The opening's three questions, one numbered row each, the same place and look as the opening's last frame.
    answers: {1: "小笠原諸島の母島", ...} fills a row's answer box (else the opening's "？"). highlight: the number of
    the row being talked about (the others are dimmed). veil: darken the frame under it as the opening does."""
    answers = answers or {}
    if veil:
        d.rectangle((0, 0, W, H), fill=DARK + (int(170 * alpha),))
    if title:
        text(d, (W / 2, 170), "3つの謎", 44, fill=(220, 228, 240), anchor="ms", alpha=alpha, bold=True, stroke=3)
    for i, q in enumerate(QUESTIONS):
        k = i + 1
        ra = alpha * (0.4 if highlight and highlight != k else 1.0)
        y = y0 + i * 160
        d.rounded_rectangle((300, y, W - 300, y + 128), 18, fill=(14, 28, 25, int(235 * ra)),
                            outline=RED + (int(255 * ra),), width=5 if highlight == k else 3)
        d.ellipse((330, y + 30, 398, y + 98), fill=RED + (int(255 * ra),))
        text(d, (364, y + 66), str(k), 46, anchor="mm", alpha=ra)
        text(d, (430, y + 66), q, 58, anchor="lm", alpha=ra)
        ans = answers.get(k)
        bw = 230 if ans is None else max(230, font(46).getlength(ans) + 60)
        x1 = W - 330
        d.rounded_rectangle((x1 - bw, y + 22, x1, y + 106), 12, fill=(14, 28, 25, int(255 * ra)),
                            outline=((255, 255, 255) if ans else (150, 160, 190)) + (int(255 * ra),), width=2)
        text(d, (x1 - bw / 2, y + 66), ans or EMPTY[i], 46 if ans else 52, fill=WHITE if ans else (200, 205, 220),
             anchor="mm", alpha=ra)


def road_counter(d, km_value, alpha=1.0, label="サンタの道", unknown=False):
    """The opening's top-left counter: red label, big right-aligned number, km. unknown: "？？？？"."""
    if alpha <= 0.01:
        return
    text(d, (72, 62), label, 32, fill=RED, alpha=alpha, bold=True, stroke=3)
    xr = 66 + font(104).getlength("197,367")
    text(d, (xr, 100), "？？？？" if unknown else kms(km_value), 104, anchor="ra", alpha=alpha, stroke=5)
    text(d, (xr + 12, 160), "km", 48, alpha=alpha, stroke=4)


def legend(d, children=True, road=True, alpha=1.0):
    """The opening's legend, top right: yellow = a 1 km square with children, red = Santa's road."""
    ly = 64
    if children:
        d.rounded_rectangle((W - 470, ly, W - 446, ly + 24), 4, fill=YELLOW + (int(255 * alpha),))
        text(d, (W - 432, ly - 6), "子どものいる1kmマス", 30, alpha=alpha, bold=True, stroke=3)
    if road:
        d.line((W - 472, ly + 66, W - 444, ly + 66), fill=RED + (int(255 * alpha),), width=8)
        text(d, (W - 432, ly + 48), "サンタの道", 30, alpha=alpha, bold=True, stroke=3)


_santa: dict = {}


def santa(width=300, flip=True):
    """いらすとや「ソリに乗ったサンタとトナカイ」(christmas_santa_sori.png), facing right as in the opening."""
    k = (width, flip)
    if k not in _santa:
        im = Image.open(IRASUTOYA / "christmas_santa_sori.png").convert("RGBA")
        if flip:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        _santa[k] = im.resize((width, round(width * im.height / im.width)), Image.LANCZOS)
    return _santa[k]


# ---------------------------------------------------------------- Santa's road and the squares
_route = None


def route():
    """(lon, lat, children, cum_km) numpy arrays in the road's order (127,058 squares). cum_km[i]: km along the road
    to square i (the closing leg back to Yonaguni is not in it; ROAD_KM includes it)."""
    global _route
    if _route is None:
        rows = list(csv.DictReader(ROUTE_CSV.open()))
        lon = np.array([float(r["lon"]) for r in rows])
        lat = np.array([float(r["lat"]) for r in rows])
        kids = np.array([int(r["children"]) for r in rows])
        p1, p2 = np.radians(lat[:-1]), np.radians(lat[1:])
        dl = np.radians(lon[1:] - lon[:-1])
        h = np.sin((p2 - p1) / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
        leg = 2 * 6371.0 * np.arcsin(np.sqrt(h))
        _route = (lon, lat, kids, np.concatenate([[0.0], np.cumsum(leg)]))
    return _route


def order_at_km(km):
    """The index of the last square reached after `km` along the road."""
    return int(np.searchsorted(route()[3], km, side="right") - 1)


# ---------------------------------------------------------------- Japan flat (cheap; most map moments)
class FlatMap:
    """A flat map (longitude shrunk by cos of the centre latitude) on the night-dark Blue Marble.
    view: (lon_c, lat_c, km_across) - the frame is km_across wide. xy(lon, lat) works on numbers and numpy arrays.
    base() is cached; children() draws the squares as the opening's yellow glow; road(d, upto) draws Santa's road."""

    def __init__(self, lon_c=136.0, lat_c=35.0, km_across=2400.0, veil=0.55):
        self.lon_c, self.lat_c, self.veil = lon_c, lat_c, veil
        self.k = math.cos(math.radians(lat_c))
        self.ppd = W / (km_across / (111.32 * self.k))       # px per degree of longitude
        self._base = self._kids = self._xy = None

    def xy(self, lon, lat):
        x = W / 2 + (np.asarray(lon) - self.lon_c) * self.ppd
        y = H / 2 - (np.asarray(lat) - self.lat_c) * self.ppd / self.k
        return x, y

    def lonlat_box(self):
        dl, dp = W / 2 / self.ppd, H / 2 / self.ppd * self.k
        return self.lon_c - dl, self.lat_c - dp, self.lon_c + dl, self.lat_c + dp

    def base(self):
        if self._base is None:
            bm = Image.open(TEX / "earth_bluemarble_4096.jpg").convert("RGB")
            w0, s0, e0, n0 = self.lonlat_box()
            box = ((w0 + 180) / 360 * bm.width, (90 - n0) / 180 * bm.height,
                   (e0 + 180) / 360 * bm.width, (90 - s0) / 180 * bm.height)
            b = np.asarray(bm.resize((W, H), Image.BICUBIC, box=box)).astype(np.float32) / 255
            b = b * (1 - self.veil) + np.array(DARK) / 255 * self.veil
            self._base = Image.fromarray((b * 255).astype(np.uint8)).convert("RGBA")
        return self._base.copy()

    def children(self, glow=True):
        """The squares with children as a transparent RGBA layer (brighter where more children), as in the opening.
        At a close view (a square wider than 6 px) each square is drawn as an outlined box instead."""
        if self._kids is None:
            lon, lat, kids, _ = route()
            x, y = self.xy(lon, lat)
            sq = self.ppd / 80                                # a square's width in px
            im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dd = ImageDraw.Draw(im, "RGBA")
            on = (x > -20) & (x < W + 20) & (y > -20) & (y < H + 20)
            lv = 0.55 + 0.45 * np.minimum(1.0, np.log10(1 + kids) / 3)
            if sq > 6:
                hw, hh = sq / 2 * 0.92, self.ppd / self.k / 120 / 2 * 0.92
                for xi, yi, a in zip(x[on], y[on], lv[on]):
                    dd.rectangle((xi - hw, yi - hh, xi + hw, yi + hh), fill=YELLOW + (int(70 * a),),
                                 outline=YELLOW + (230,), width=max(1, int(sq / 14)))
            else:
                a = np.zeros((H, W), np.float32)
                xi, yi = x[on].astype(int), y[on].astype(int)
                ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
                np.maximum.at(a, (yi[ok], xi[ok]), lv[on][ok])
                core = Image.fromarray((a * 255).astype(np.uint8))
                g = np.asarray(core, np.float32)
                if glow:
                    g = np.maximum(g, np.asarray(core.filter(ImageFilter.GaussianBlur(3)), np.float32) * 2.6)
                rgba = np.zeros((H, W, 4), np.uint8)
                rgba[..., :3] = YELLOW
                rgba[..., 3] = np.clip(g, 0, 255).astype(np.uint8)
                im = Image.fromarray(rgba)
            self._kids = im
        return self._kids

    def road(self, d, upto=None, start=0, colour=RED, width=4, alpha=1.0):
        """Santa's road from square `start` to square `upto` (an index; None = the whole road, closed)."""
        if self._xy is None:
            lon, lat, _, _ = route()
            x, y = self.xy(lon, lat)
            self._xy = list(zip(x.tolist(), y.tolist()))
        pts = self._xy[start:(len(self._xy) if upto is None else upto + 1)]
        if upto is None and start == 0:
            pts = pts + [self._xy[0]]
        if len(pts) >= 2:
            d.line(pts, fill=tuple(colour) + (int(255 * alpha),), width=width, joint="curve")


def japan(d=None):
    """The view of the whole of Japan that most chapters use (Yonaguni to Hokkaido, Ogasawara in the frame)."""
    return FlatMap(lon_c=134.0, lat_c=34.6, km_across=4500.0)


def pref_outline(pref_code: int):
    """The outline of a prefecture (N03, 2021) as a list of rings of (lon, lat). pref_code: 13 = 東京都 etc."""
    gj = json.loads(next(N03.glob(f"N03-21_{pref_code:02d}_210101.geojson")).read_text())
    rings = []
    for ft in gj["features"]:
        g = ft["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        rings += [p[0] for p in polys]
    return rings


# ---------------------------------------------------------------- the Earth (big, for laps) and the Moon
_tex: dict = {}


def texture(name):
    if name not in _tex:
        f = {"earth": "earth_bluemarble_4096.jpg", "moon": "moon_lroc_color_1k.jpg"}[name]
        _tex[name] = np.asarray(Image.open(TEX / f).convert("RGB")).astype(np.float32) / 255
    return _tex[name]


def sphere(img, tex, cx, cy, r, lon0, lat0, amb=0.35, light=(-0.55, -0.25, 0.8)):
    """An orthographic sphere of radius r px at (cx, cy) facing (lon0, lat0), into img (float HxWx3, 0..1)."""
    if r < 0.5:
        return
    ss = 1 if r > 260 else 3
    x0, x1 = max(0, int(cx - r - 2)), min(img.shape[1], int(cx + r + 3))
    y0, y1 = max(0, int(cy - r - 2)), min(img.shape[0], int(cy + r + 3))
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1:1 / ss, x0:x1:1 / ss]
    nx, ny = (xx + 0.5 / ss - cx) / r, -(yy + 0.5 / ss - cy) / r
    rho2 = nx * nx + ny * ny
    inside = rho2 <= 1
    nz = np.sqrt(np.clip(1 - rho2, 0, 1))
    p0, l0 = math.radians(lat0), math.radians(lon0)
    lat = np.arcsin(np.clip(nz * math.sin(p0) + ny * math.cos(p0), -1, 1))
    lon = l0 + np.arctan2(nx, nz * math.cos(p0) - ny * math.sin(p0))
    th, tw = tex.shape[:2]
    uu = ((np.degrees(lon) + 180) % 360 / 360 * tw).astype(int) % tw
    vv = np.clip(((90 - np.degrees(lat)) / 180 * th).astype(int), 0, th - 1)
    lx, ly, lz = light
    n = math.sqrt(lx * lx + ly * ly + lz * lz)
    shade = amb + (1 - amb) * np.clip((nx * lx + ny * -ly + nz * lz) / n, 0, 1)
    col = tex[vv, uu] * shade[..., None] * inside[..., None]
    cov = inside.astype(np.float32)
    hh, ww = y1 - y0, x1 - x0
    col = col.reshape(hh, ss, ww, ss, 3).mean((1, 3))
    cov = cov.reshape(hh, ss, ww, ss).mean((1, 3))
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - cov[..., None]) + col


def to_image(img):
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert("RGBA")


def big_earth(cx=W / 2, cy=H / 2 + 20, r=420, lon0=137.0, lat0=25.0, lift=1.0):
    """The Earth large, for laps drawn round it. Returns (RGBA image, project) where project(lon, lat) -> (x, y, seen)."""
    img = np.zeros((H, W, 3), np.float32) + np.array(DARK) / 255
    sphere(img, np.clip(texture("earth") * lift, 0, 1), cx, cy, r, lon0, lat0)
    p0, l0 = math.radians(lat0), math.radians(lon0)

    def project(lon, lat):
        ph, l = math.radians(lat), math.radians(lon) - l0
        x = cx + r * math.cos(ph) * math.sin(l)
        y = cy - r * (math.cos(p0) * math.sin(ph) - math.sin(p0) * math.cos(ph) * math.cos(l))
        seen = math.sin(p0) * math.sin(ph) + math.cos(p0) * math.cos(ph) * math.cos(l) > 0
        return x, y, seen
    return to_image(img), project


def earth_and_moon(ex=250.0, mx=1700.0, ey=600.0, lift=2.0):
    """The Earth and the Moon to one scale (centres ex and mx px apart = 384,400 km). Returns (RGBA image, km_to_x)
    where km_to_x(km) is the x of a line `km` long drawn from the Earth's surface toward the Moon."""
    s = (mx - ex) / MOON_KM
    img = np.zeros((H, W, 3), np.float32) + np.array(DARK) / 255
    sphere(img, np.clip(texture("earth") * lift, 0, 1), ex, ey, R_EARTH * s, 136.6, 20)
    sphere(img, np.clip(texture("moon") * 1.5, 0, 1), mx, ey, R_MOON * s, 0, 0, amb=0.45)
    return to_image(img), (lambda km: ex + R_EARTH * s + km * s)


# ---------------------------------------------------------------- the map (the opening's renderer; heavy)
def map_assets(chdir: Path):
    """Link the opening's layers (opening/assets: children.png, squares.png, dim.png, dim_light.png; made by
    opening/make_opening_shot.py) under chNN/assets/opening, so a shot JSON in chNN can use them with --project chNN.
    Their bboxes are in opening/shots/opening.json."""
    (chdir / "assets").mkdir(parents=True, exist_ok=True)
    link = chdir / "assets" / "opening"
    if not link.exists():
        link.symlink_to(os.path.relpath(OPENING / "assets", chdir / "assets"))
    return link


def render_map(shot_json: Path, chdir: Path, out_name="map"):
    """Render a shot with the opening's renderer, map layer only (no voice), into chdir/out/<out_name>/frames/*.jpg.
    About 10 s of render per 10 s of video; chapters take turns (a lock file). The caller wraps the whole render.py run in the host's memory limit."""
    out = chdir / "out" / out_name
    # one renderer at a time across the chapters (they share the GPUs): wait on a lock file
    lock = TEX / "renderer.lock"
    subprocess.run(["flock", str(lock), "node", str(RENDERER), str(shot_json), "--project", str(chdir), "--out",
                    str(out), "--layer", "map", "--no-voice"], check=True)
    return sorted((out / "frames").glob("*.jpg"))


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


def card(d, box, alpha=1.0, fill=(14, 28, 25), outline=(120, 160, 146)):
    d.rounded_rectangle(box, 16, fill=fill + (int(232 * alpha),), outline=outline + (int(255 * alpha),), width=2)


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
