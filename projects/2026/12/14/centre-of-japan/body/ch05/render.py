"""Chapter 5, 人口を半分ずつに分ける: drawn frame by frame and timed to the fixed narration (../out/ch05).

    python render.py                 # candidates/ch05.mp4 (1920x1080, 30 fps, H.264 crf 18 + MP3 192k)
    python render.py --stills 2.5    # out/stills.jpg, a contact sheet every 2.5 s

Scenes (times come from lines.json):
  A map    a parallel sweeps down from the north with 北 x% / 南 y% (from the 2020 1 km mesh) and stops at 50/50,
           then a meridian sweeps from the west with 西 / 東; a pin 半分ずつ drops at the crossing (slot 5 lights);
           the camera moves in and 静岡駅 is joined to the pin, 52.6 km
  B photo  静岡市 from 日本平 (Σ64, CC BY 3.0), only the label 静岡市
  C map    the 138.24 E meridian and the 糸魚川静岡構造線, drawn straight from 糸魚川 to 静岡 (おおよその位置)
  D illus  丸餅 (west) and 角餅 (east) of いらすとや, with 関ケ原 between them
  E map    関ケ原 and the 138.24 E meridian, an arrow: 人口の東西の境は、餅の境より東
Colours: yellow a centre, cyan latitude and longitude, white pin with red cross Tokyo, green the fault line (this
chapter only), pink the mochi line (this chapter only).
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
BODY = HERE.parent
PROJ = BODY.parent
REPO = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
PARQUET = REPO / "tmp" / ".cache" / "estat-census-mesh-2020" / "T001100.parquet"
IRASUTOYA = REPO / "tmp" / ".cache" / "irasutoya"
VOICE = BODY / "out" / "ch05" / "voice.wav"
LINES = BODY / "out" / "ch05" / "lines.json"
LIGHTS = PROJ / "opening" / "out" / "lights_base.png"

W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
YELLOW, CYAN, RED, WHITE = (255, 238, 84), (120, 214, 255), (255, 70, 60), (255, 255, 255)
GREEN, PINK, GREY = (130, 232, 150), (255, 150, 196), (200, 206, 220)
DARK = (22, 22, 29)

TOKYO_STATION = (35.6812, 139.7671)
SHIZUOKA_STATION = (34.9717, 138.3890)
MEDIAN = (35.4292, 138.2438)                 # ../trial/japan_centres_2020.json
ITOIGAWA, SHIZUOKA_END = (37.04, 137.86), (34.98, 138.38)
SEKIGAHARA = (35.365, 136.465)
PINS = [  # earlier chapters' centres (STYLE.md), with where their names go
    (1, "端の円", (32.0412, 138.5193), "r"),
    (2, "陸の重心", (37.3449, 137.5292), "l"),
    (3, "人口の重心", (35.5677, 137.0557), "l"),
    (4, "集まる場所", (35.5349, 137.7794), "ul"),
]
NAMES = ["端の円", "陸の重心", "人口の重心", "集まる場所", "半分ずつ", "全員の円", "半分の円"]
K = 5

PHOTO_REF = "commons:Mt.Fuji_from_Nihondaira_01.jpg"
CREDIT_POP = "人口: 政府統計の総合窓口(e-Stat)、令和2年国勢調査 1kmメッシュ (総務省統計局) を加工して作成"
CREDIT_PHOTO = "写真: Σ64 / Wikimedia Commons (CC BY 3.0、切り抜き)"
CREDIT_ILLUS = "イラスト: いらすとや"

BASE_LON, BASE_LAT_MAX = 121.5, 46.8
BASE_K = 200.0
COS0 = math.cos(math.radians(36.0))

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


def bump(t, t0, d=0.35, k=0.25):
    """1 + a short swell after t0: for the one thing to look at."""
    return 1 + k * math.sin(math.pi * min(max((t - t0) / d, 0), 1))


def text(d, xy, s, size, fill=WHITE, anchor="la", bold=False, alpha=1.0, stroke=0):
    if alpha <= 0.01:
        return
    d.text(xy, s, font=font(size, bold), fill=tuple(fill[:3]) + (int(255 * alpha),), anchor=anchor,
           stroke_width=stroke, stroke_fill=DARK + (int(230 * alpha),) if stroke else None)


# ---------------------------------------------------------------- the people
def mesh():
    """Mesh centres and people (the formula of ../trial/half_circle_by_year.py)."""
    import duckdb
    rows = duckdb.sql(f"SELECT KEY_CODE, CAST(T001100001 AS BIGINT) FROM read_parquet('{PARQUET}')").fetchall()
    code = np.array([int(c) for c, _ in rows])
    pop = np.array([p for _, p in rows], dtype=np.float64)
    p, u = code // 1_000_000, code // 10_000 % 100
    q, r = code // 1000 % 10, code // 100 % 10
    s, t = code // 10 % 10, code % 10
    return p / 1.5 + q / 12 + s / 120 + 1 / 240, u + 100 + r / 8 + t / 80 + 1 / 160, pop


class Share:
    """Share of the people north of a parallel, or west of a meridian."""

    def __init__(self):
        lat, lon, pop = mesh()
        assert round(pop.sum()) == 126_146_099
        self.total = pop.sum()
        o = np.argsort(lat)
        self.lat, self.lat_cum = lat[o], np.cumsum(pop[o])          # people at or south of
        o = np.argsort(lon)
        self.lon, self.lon_cum = lon[o], np.cumsum(pop[o])          # people at or west of
        self.north_at_median = self.north(MEDIAN[0])
        self.west_at_median = self.west(MEDIAN[1])
        print(f"north {self.north_at_median:.4f}  east {1 - self.west_at_median:.4f}", file=sys.stderr)

    def north(self, la):
        i = np.searchsorted(self.lat, la, side="right")
        return 1 - (self.lat_cum[i - 1] if i else 0) / self.total

    def west(self, lo):
        i = np.searchsorted(self.lon, lo, side="right")
        return (self.lon_cum[i - 1] if i else 0) / self.total


# ---------------------------------------------------------------- the map
def crop_resize(im: Image.Image, box, size=(W, H), resample=Image.BILINEAR, fill=(0, 0, 0)):
    x0, y0, x1, y1 = box
    sx, sy = size[0] / (x1 - x0), size[1] / (y1 - y0)
    ix0, iy0, ix1, iy1 = max(x0, 0), max(y0, 0), min(x1, im.width), min(y1, im.height)
    out = Image.new("RGB", size, fill)
    if ix1 <= ix0 or iy1 <= iy0:
        return out
    dx0, dy0 = round((ix0 - x0) * sx), round((iy0 - y0) * sy)
    dx1, dy1 = round((ix1 - x0) * sx), round((iy1 - y0) * sy)
    if dx1 > dx0 and dy1 > dy0:
        part = im.resize((dx1 - dx0, dy1 - dy0), resample, box=(ix0, iy0, ix1, iy1),
                         reducing_gap=2.0 if (ix1 - ix0) > 2 * (dx1 - dx0) else None)
        out.paste(part, (dx0, dy0))
    return out


class Camera:
    """Centre (lat, lon) and zoom z (screen pixels per degree of latitude)."""

    def __init__(self, lat, lon, z):
        self.lat, self.lon, self.z = lat, lon, z

    def xy(self, lat, lon):
        return W / 2 + (lon - self.lon) * COS0 * self.z, H / 2 + (self.lat - lat) * self.z

    def lon_at(self, x):
        return self.lon + (x - W / 2) / (COS0 * self.z)

    def lat_at(self, y):
        return self.lat - (y - H / 2) / self.z

    def render(self, base: Image.Image) -> Image.Image:
        s = BASE_K / self.z
        cx = (self.lon - BASE_LON) * COS0 * BASE_K
        cy = (BASE_LAT_MAX - self.lat) * BASE_K
        return crop_resize(base, (cx - W / 2 * s, cy - H / 2 * s, cx + W / 2 * s, cy + H / 2 * s), fill=(22, 22, 29))


def fly(a: Camera, b: Camera, u: float) -> Camera:
    u = ease(u)
    z = math.exp(math.log(a.z) * (1 - u) + math.log(b.z) * u)
    w = (1 / z - 1 / a.z) / (1 / b.z - 1 / a.z) if b.z != a.z else u
    return Camera(a.lat + (b.lat - a.lat) * w, a.lon + (b.lon - a.lon) * w, z)


JAPAN = Camera(37.0, 139.0, 60.0)          # all of Japan from the base, the panel over the empty sea
NEAR_A = Camera(35.25, 138.45, 270.0)      # the crossing, 静岡駅 and Tokyo
FAULT = Camera(35.95, 138.25, 165.0)       # 糸魚川 to 静岡, with the meridian
MOCHI = Camera(35.55, 137.45, 215.0)       # 関ケ原 to the meridian


def pin(d, px, py, r=22, fill=YELLOW, mark="", alpha=1.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    f, o = tuple(fill[:3]) + (a,), DARK + (a,)
    cx, cy = px, py - r * 2.1
    d.polygon([(px, py), (cx - r * 0.78, cy + r * 0.6), (cx + r * 0.78, cy + r * 0.6)], fill=f, outline=o, width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=f, outline=o, width=3)
    d.polygon([(px, py - 4), (cx - r * 0.7, cy + r * 0.55), (cx + r * 0.7, cy + r * 0.55)], fill=f)


def tokyo(d, cam, alpha):
    x, y = cam.xy(*TOKYO_STATION)
    if not (-50 < x < W + 50 and -50 < y < H + 50):
        return
    pin(d, x, y, r=16, fill=WHITE, alpha=alpha)
    k, cy = 15, y - 34
    for col, w in ((DARK, 11), (RED, 6)):
        for s in (-1, 1):
            d.line([(x - k, cy - s * k), (x + k, cy + s * k)], fill=col + (int(255 * alpha),), width=w)
    text(d, (x + 26, y - 30), "東京", 30, alpha=alpha, stroke=5)


def earlier_pins(d, cam, alpha, sides=None):
    for k, name, (la, lo), side in PINS:
        side = (sides or {}).get(k, side)
        x, y = cam.xy(la, lo)
        if not (-80 < x < W + 80 and -80 < y < H + 80):
            continue
        pin(d, x, y, r=13, alpha=alpha)
        if side == "r":
            text(d, (x + 20, y - 26), name, 26, fill=YELLOW, alpha=alpha, stroke=5, anchor="lm")
        elif side == "l":
            text(d, (x - 20, y - 26), name, 26, fill=YELLOW, alpha=alpha, stroke=5, anchor="rm")
        elif side == "d":
            text(d, (x, y + 8), name, 26, fill=YELLOW, alpha=alpha, stroke=5, anchor="mt")
        else:
            text(d, (x - 4, y - 50), name, 26, fill=YELLOW, alpha=alpha, stroke=5, anchor="rs")


def dashed(d, p0, p1, colour, alpha, width=4, dash=18, gap=12):
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 1:
        return
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    s = 0.0
    while s < L:
        e = min(s + dash, L)
        d.line([(x0 + ux * s, y0 + uy * s), (x0 + ux * e, y0 + uy * e)], fill=tuple(colour) + (int(255 * alpha),),
               width=width)
        s += dash + gap


def thick(d, p0, p1, colour, alpha, width=6):
    d.line([p0, p1], fill=DARK + (int(220 * alpha),), width=width + 6)
    d.line([p0, p1], fill=tuple(colour) + (int(255 * alpha),), width=width)


def arrow(d, p0, p1, colour, alpha, width=10, head=34):
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 4:
        return
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    bx, by = x1 - ux * head, y1 - uy * head
    tri = [(x1, y1), (bx - uy * head * 0.6, by + ux * head * 0.6), (bx + uy * head * 0.6, by - ux * head * 0.6)]
    a = int(255 * alpha)
    d.line([(x0, y0), (bx, by)], fill=DARK + (a,), width=width + 8)
    d.polygon(tri, fill=DARK + (a,), outline=DARK + (a,), width=6)
    d.line([(x0, y0), (bx, by)], fill=tuple(colour) + (a,), width=width)
    d.polygon(tri, fill=tuple(colour) + (a,))


# ---------------------------------------------------------------- pictures
def load_photo():
    sys.path.insert(0, str(REPO / "packages" / "pipeline"))
    from photos import photo_store
    im = Image.open(photo_store.path(PHOTO_REF)).convert("RGB")
    assert im.size == (1920, 1280), im.size
    return im


def photo_frame(im, u):
    """Fill the screen, then move slowly in on the city and the port (x 760, y 640 of the photo)."""
    u = ease(u)
    s = 1.0 + 0.10 * u                                  # screen px per photo px
    fx, fy = 960 * (1 - u) + 820 * u, 540 * (1 - u) + 600 * u
    box = (fx - W / 2 / s, fy - H / 2 / s, fx + W / 2 / s, fy + H / 2 / s)
    return crop_resize(im, box, resample=Image.BICUBIC)


def cutout(name, width):
    im = Image.open(IRASUTOYA / name).convert("RGBA")
    im = im.crop(im.getbbox())
    return im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)


# ---------------------------------------------------------------- the chapter
class Chapter:
    def __init__(self):
        self.tl = json.loads(LINES.read_text())
        self.L = self.tl["lines"]
        self.total = self.tl["total"]
        self.base = Image.open(LIGHTS).convert("RGB")
        self.share = Share()
        self.photo = load_photo()
        self.maru, self.kaku = cutout("mochi_maru.png", 560), cutout("mochi_shikaku.png", 560)
        self.maru_s, self.kaku_s = cutout("mochi_maru.png", 96), cutout("mochi_shikaku.png", 96)
        L = self.L
        # the sweeps
        self.h0, self.h1 = L[1]["start"] + 1.6, L[1]["start"] + 7.4
        self.v0, self.v1 = L[2]["start"] + 1.0, L[2]["start"] + 5.4
        self.t_pin = self.at(3, "マジワ")
        self.t_in0, self.t_in1 = self.at(3, "シズオカ") - 0.2, self.at(3, "シズオカ") + 1.6
        self.t_station = self.at(3, "ミナミ")
        # the scenes and their cuts
        self.cut_photo = L[4]["start"] - 0.3
        self.cut_fault = L[5]["start"] - 0.35
        self.cut_mochi = L[9]["start"] - 0.35
        self.cut_map = L[10]["start"] - 0.35
        self.t_lon = L[5]["start"] + 0.4
        self.t_fault = L[6]["start"] + 2.6
        self.t_fname = L[7]["start"]
        self.t_itoi = self.at(7, "ニイガタ")
        self.t_shiz = self.at(7, "シズ'オカマデ")
        self.t_seki = self.at(9, "ギフ")
        self.t_kaku = self.at(9, "ヒガシワ")
        self.t_maru = self.at(9, "ニシワ")
        self.t_arrow = self.at(10, "ズット")
        self.scenes = [(0.0, "A"), (self.cut_photo, "B"), (self.cut_fault, "C"), (self.cut_mochi, "D"),
                       (self.cut_map, "E")]

    def at(self, i, kana):
        """When a word is said in line i, by its place in the line's kana."""
        l = self.L[i]
        k = l["kana"].replace("'", "").replace("/", "").replace("_", "")
        j = k.find(kana.replace("'", "").replace("/", "").replace("_", ""))
        assert j >= 0, (i, kana)
        return l["start"] + l["dur"] * j / len(k)

    # ---- the frame
    def frame(self, t) -> Image.Image:
        cur = max(i for i, (t0, _) in enumerate(self.scenes) if t >= t0)
        img, credit = self.scene(self.scenes[cur][1], t)
        f = 0.45
        if cur > 0 and t < self.scenes[cur][0] + f:
            prev, _ = self.scene(self.scenes[cur - 1][1], t)
            img = Image.blend(prev, img, ease((t - self.scenes[cur][0]) / f))
        img = img.convert("RGBA")
        hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(hud)
        on_photo = self.scenes[cur][1] == "B" and t > self.scenes[cur][0] + f
        self.panel(d, t, 0.55 if on_photo else 1.0)
        self.subtitle(d, t)
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        fo = font(15, True)
        size = 15 if fo.getlength(credit) < W - 40 else int(15 * (W - 40) / fo.getlength(credit))
        text(d, (W / 2, H - 9), credit, size, fill=(160, 172, 196), anchor="ms", bold=True)
        img.alpha_composite(hud)
        return img.convert("RGB")

    def scene(self, key, t):
        if key == "A":
            return self.scene_sweep(t), CREDIT_POP
        if key == "B":
            return self.scene_photo(t), CREDIT_PHOTO
        if key == "C":
            return self.scene_fault(t), CREDIT_POP
        if key == "D":
            return self.scene_mochi(t), CREDIT_ILLUS
        return self.scene_east(t), CREDIT_POP + "  /  " + CREDIT_ILLUS

    def subtitle(self, d, t):
        for l in self.L:
            if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
                rows = wrap(l["text"], 46, W - 140)
                for k, row in enumerate(reversed(rows)):
                    text(d, (W / 2, 1006 - k * 60), row, 46, anchor="ms", stroke=6)

    def panel(self, d, t, alpha):
        """Top right, the measures of STYLE.md (右上の札の寸法); slot 5 lights when its pin drops."""
        x0, y0, x1 = 1594, 34, 1886
        row = 41
        y1 = y0 + 70 + row * 7 + 6
        t_on = self.t_pin + 0.25
        g = ease((t - t_on) / 0.4)                       # slot 5: 0 unlit, 1 lit
        A = lambda v: int(v * alpha)
        d.rounded_rectangle((x0, y0, x1, y1), radius=16, fill=(22, 22, 29, A(175)))
        text(d, (x0 + 20, y0 + 52), "測り方", 36, anchor="ls", alpha=alpha)
        text(d, (x1 - 20, y0 + 54), f"{K if t >= t_on else K - 1}/7", 44, fill=YELLOW, anchor="rs", alpha=alpha)
        mix = lambda p, q, u: tuple(round(p[i] + (q[i] - p[i]) * u) for i in range(3))
        for k, name in enumerate(NAMES):
            cy = y0 + 70 + row * k + row / 2
            cx = x0 + 34
            u = 1.0 if k < K - 1 else (g if k == K - 1 else 0.0)
            r = 12 * (bump(t, t_on, 0.4, 0.3) if k == K - 1 else 1)
            if u >= 1:
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=YELLOW + (A(255),), outline=DARK + (A(255),), width=2)
            else:
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(0, 0, 0, A(120)), outline=YELLOW + (A(255),), width=3)
                if u > 0:
                    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=YELLOW + (A(255 * u),))
            text(d, (cx, cy + 1), str(k + 1), 17, fill=mix(YELLOW, (22, 22, 29), u), anchor="mm", bold=True,
                 alpha=alpha)
            text(d, (cx + 26, cy), name, 28, fill=mix((150, 158, 176), WHITE, u), anchor="lm", bold=True,
                 alpha=alpha)

    # ---- A: the sweeps
    def camera_a(self, t):
        if t <= self.t_in0:
            return JAPAN
        return fly(JAPAN, NEAR_A, (t - self.t_in0) / (self.t_in1 - self.t_in0))

    def scene_sweep(self, t):
        cam = self.camera_a(t)
        img = cam.render(self.base).convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        earlier_pins(d, cam, 1.0)
        tokyo(d, cam, 1.0)
        top_lat, west_lon = 45.8, 127.0
        # the parallel
        if t >= self.h0 - 0.3:
            u = ease((t - self.h0) / (self.h1 - self.h0))
            la = top_lat + (MEDIAN[0] - top_lat) * u
            _, y = cam.xy(la, 0)
            a = ramp(t, self.h0 - 0.3, 0.3)
            dashed(d, (-10, y), (W + 10, y), CYAN, a, width=5)
            n = self.share.north(la) if u < 1 else self.share.north_at_median
            c = 1 - ramp(t, self.t_pin + 1.0, 0.5)
            s = 52 * bump(t, self.h1, 0.4, 0.3)
            y = max(y, 70)
            text(d, (60, y - 14), f"北 {round(100 * n)}%", s, alpha=a * c, stroke=7, anchor="ls")
            text(d, (60, y + 14), f"南 {round(100 * (1 - n))}%", s, alpha=a * c, stroke=7, anchor="lt")
            text(d, (W - 40, y - 12), "北緯35.43度", 34, fill=CYAN, alpha=ramp(t, self.h1, 0.4), stroke=5,
                 anchor="rs")
        # the meridian
        if t >= self.v0 - 0.3:
            u = ease((t - self.v0) / (self.v1 - self.v0))
            lo = west_lon + (MEDIAN[1] - west_lon) * u
            x, _ = cam.xy(0, lo)
            a = ramp(t, self.v0 - 0.3, 0.3)
            dashed(d, (x, -10), (x, H + 10), CYAN, a, width=5)
            wst = self.share.west(lo) if u < 1 else self.share.west_at_median
            c = 1 - ramp(t, self.t_pin + 1.0, 0.5)
            s = 52 * bump(t, self.v1, 0.4, 0.3)
            text(d, (x - 18, 880), f"西 {round(100 * wst)}%", s, alpha=a * c, stroke=7, anchor="rs")
            text(d, (x + 18, 880), f"東 {round(100 * (1 - wst))}%", s, alpha=a * c, stroke=7, anchor="ls")
            text(d, (x + 14, 120), "東経138.24度", 34, fill=CYAN, alpha=ramp(t, self.v1, 0.4), stroke=5)
        # the crossing
        if t >= self.t_pin:
            u = min((t - self.t_pin) / 0.45, 1)
            fall = (1 - ease(u)) * 140
            x, y = cam.xy(*MEDIAN)
            r = 18 + 6 * ease((t - self.t_in0) / (self.t_in1 - self.t_in0))
            pin(d, x, y - fall, r=r, alpha=ramp(t, self.t_pin, 0.15))
            text(d, (x + 30, y + 8), "半分ずつ", 50, fill=YELLOW, alpha=ramp(t, self.t_pin + 0.3, 0.3), stroke=7,
                 anchor="lt")
        # 静岡駅, 52.6 km to the south
        a = ramp(t, self.t_station, 0.4)
        if a > 0:
            x0, y0 = cam.xy(*MEDIAN)
            x1, y1 = cam.xy(*SHIZUOKA_STATION)
            g = ease((t - self.t_station) / 0.8)
            dashed(d, (x0, y0), (x0 + (x1 - x0) * g, y0 + (y1 - y0) * g), GREY, a, width=4, dash=12, gap=9)
            d.ellipse((x1 - 9, y1 - 9, x1 + 9, y1 + 9), fill=GREY + (int(255 * a),), outline=DARK + (int(255 * a),),
                      width=3)
            text(d, (x1 + 18, y1 + 4), "静岡駅", 32, alpha=a, stroke=5, anchor="lm")
            text(d, ((x0 + x1) / 2 - 22, (y0 + y1) / 2 + 10), "52.6 km", 38, alpha=ramp(t, self.t_station + 0.6, 0.3),
                 stroke=6, anchor="rm")
        return img.convert("RGB")

    # ---- B: the photo
    def scene_photo(self, t):
        u = (t - self.cut_photo) / (self.cut_fault + 0.45 - self.cut_photo)
        img = photo_frame(self.photo, u).convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (90, 150), "静岡市", 84, alpha=ramp(t, self.cut_photo + 0.4, 0.4), stroke=8)
        return img.convert("RGB")

    # ---- C: the meridian and the fault line
    def scene_fault(self, t):
        cam = FAULT
        img = cam.render(self.base).convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        earlier_pins(d, cam, 1.0)
        tokyo(d, cam, 1.0)
        x, _ = cam.xy(0, MEDIAN[1])
        dashed(d, (x, -10), (x, H + 10), CYAN, 1.0, width=5)
        s = 34 + 16 * ramp(t, self.t_lon, 0.4)
        text(d, (x - 16, 70), "東経138.24度", s, fill=CYAN, stroke=6, anchor="rt")
        # the fault line, drawn down from 糸魚川 to 静岡
        g = ease((t - self.t_fault) / 2.0)
        if g > 0:
            p0, p1 = cam.xy(*ITOIGAWA), cam.xy(*SHIZUOKA_END)
            thick(d, p0, (p0[0] + (p1[0] - p0[0]) * g, p0[1] + (p1[1] - p0[1]) * g), GREEN, 1.0, width=8)
            a = ramp(t, self.t_fname, 0.4)
            mx, my = cam.xy(36.55, 137.98)
            text(d, (mx + 70, my - 30), "糸魚川静岡構造線", 46, fill=GREEN, alpha=a, stroke=7)
            text(d, (mx + 72, my + 26), "おおよその位置", 28, fill=GREEN, alpha=a, stroke=5, bold=True)
            for (la, lo), name, t0, off in ((ITOIGAWA, "糸魚川", self.t_itoi, (-18, 0, "rm")),
                                            (SHIZUOKA_END, "静岡", self.t_shiz, (18, 14, "lm"))):
                b = ramp(t, t0, 0.3)
                if b > 0:
                    px, py = cam.xy(la, lo)
                    rr = 10 * bump(t, t0, 0.4, 0.4)
                    d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=GREEN + (int(255 * b),),
                              outline=DARK + (int(255 * b),), width=3)
                    text(d, (px + off[0], py + off[1]), name, 38, alpha=b, stroke=6, anchor=off[2])
        # the centre of this chapter, at the crossing of the meridian and its parallel
        px, py = cam.xy(*MEDIAN)
        pin(d, px, py, r=22)
        text(d, (px + 30, py + 8), "半分ずつ", 40, fill=YELLOW, stroke=6, anchor="lt")
        return img.convert("RGB")

    # ---- D: the mochi
    def scene_mochi(self, t):
        img = Image.new("RGBA", (W, H), (22, 22, 29, 255))
        d = ImageDraw.Draw(img, "RGBA")
        cx = W // 2
        a = ramp(t, self.t_seki - 0.2, 0.4)
        dashed(d, (cx, 200), (cx, 900), PINK, a, width=6, dash=22, gap=14)
        if a > 0:
            s = 46 * bump(t, self.t_seki, 0.4, 0.2)
            text(d, (cx, 130), "関ケ原 (岐阜県)", s, fill=PINK, alpha=a, stroke=6, anchor="mm")
        for im, t0, x, label in ((self.kaku, self.t_kaku, cx + 160, "東: 角餅"),
                                 (self.maru, self.t_maru, cx - 160 - self.maru.width, "西: 丸餅")):
            b = ramp(t, t0 - 0.15, 0.35)
            if b <= 0:
                continue
            k = bump(t, t0 - 0.15, 0.45, 0.08)
            sm = im.resize((round(im.width * k), round(im.height * k)), Image.BILINEAR)
            sm.putalpha(sm.getchannel("A").point(lambda v: int(v * b)))
            ox = x + (im.width - sm.width) // 2
            oy = 300 + (im.height - sm.height) // 2
            img.alpha_composite(sm, (ox, oy))
            text(d, (x + im.width / 2, 860), label, 56, alpha=b, stroke=6, anchor="ms")
        return img.convert("RGB")

    # ---- E: the population line is east of the mochi line
    def scene_east(self, t):
        cam = MOCHI
        img = cam.render(self.base).convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        earlier_pins(d, cam, 0.75, {3: "d"})
        tokyo(d, cam, 1.0)
        x, _ = cam.xy(0, MEDIAN[1])
        dashed(d, (x, -10), (x, H + 10), CYAN, 1.0, width=5)
        text(d, (x + 16, 28), "東経138.24度", 40, fill=CYAN, stroke=6)
        px, py = cam.xy(*MEDIAN)
        pin(d, px, py, r=20)
        text(d, (px + 28, py + 8), "半分ずつ", 34, fill=YELLOW, stroke=6, anchor="lt")
        # 関ケ原: the mochi line, with the two mochi either side
        sx, sy = cam.xy(*SEKIGAHARA)
        dashed(d, (sx, sy - 190), (sx, sy + 120), PINK, 1.0, width=6, dash=16, gap=10)
        d.ellipse((sx - 10, sy - 10, sx + 10, sy + 10), fill=PINK + (255,), outline=DARK + (255,), width=3)
        text(d, (sx, sy - 200), "関ケ原", 40, fill=PINK, stroke=6, anchor="ms")
        hw = font(40).getlength("関ケ原") / 2
        img.alpha_composite(self.maru_s, (int(sx - hw - 16 - self.maru_s.width), int(sy - 200 - 14 - self.maru_s.height // 2)))
        img.alpha_composite(self.kaku_s, (int(sx + hw + 16), int(sy - 200 - 14 - self.kaku_s.height // 2)))
        d = ImageDraw.Draw(img, "RGBA")
        # the arrow, from the mochi line to the people's line
        g = ease((t - self.t_arrow + 0.6) / 1.2)
        if g > 0:
            ay = sy + 70
            arrow(d, (sx + 14, ay), (sx + 14 + (x - 10 - sx - 14) * g, ay), WHITE, 1.0)
            a = ramp(t, self.t_arrow + 0.3, 0.4)
            text(d, ((sx + x) / 2, ay + 46), "人口の東西の境は、", 40, alpha=a, stroke=6, anchor="mt")
            text(d, ((sx + x) / 2, ay + 98), "餅の境より東", 40, alpha=a, stroke=6, anchor="mt")
        return img.convert("RGB")


def wrap(s, size, width):
    """Split a subtitle at its commas into as few rows as fit, as even as can be."""
    f = font(size)
    if f.getlength(s) <= width:
        return [s]
    cuts = [i + 1 for i, ch in enumerate(s) if ch in "、。" and i + 1 < len(s)]
    for n in range(2, 5):
        best = None
        import itertools
        for cs in itertools.combinations(cuts, n - 1):
            parts = [s[a:b] for a, b in zip((0,) + cs, cs + (len(s),))]
            m = max(f.getlength(p) for p in parts)
            if m <= width and (best is None or m < best[0]):
                best = (m, parts)
        if best:
            return best[1]
    return [s]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    args = ap.parse_args()
    ch = Chapter()
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                         "default=nw=1:nk=1", str(VOICE)]))
    n = int(round(dur * FPS))
    if args.stills:
        ts = np.arange(0, dur, args.stills)
        cols = 5
        sheet = Image.new("RGB", (cols * 384, math.ceil(len(ts) / cols) * 216))
        dd = ImageDraw.Draw(sheet)
        for k, t in enumerate(ts):
            sheet.paste(ch.frame(t).resize((384, 216), Image.LANCZOS), ((k % cols) * 384, (k // cols) * 216))
            dd.text(((k % cols) * 384 + 6, (k // cols) * 216 + 4), f"{t:.1f}", font=font(20), fill=(0, 255, 0))
        (HERE / "out").mkdir(exist_ok=True)
        sheet.save(HERE / "out" / "stills.jpg", quality=88)
        print(HERE / "out" / "stills.jpg")
        return
    out = HERE / "candidates"
    out.mkdir(exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(VOICE), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-t", f"{dur:.3f}", str(out / "ch05.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(ch.frame(i / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    print(out / "ch05.mp4", n / FPS)


if __name__ == "__main__":
    main()
