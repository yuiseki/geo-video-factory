"""Chapter 6, 全員を囲む円: the smallest circle around every inhabited 1 km square.

    python render.py              # candidates/ch06.mp4 (1920x1080, 30 fps, H.264 + MP3), as long as out/ch06/voice.wav
    python render.py --stills 2.5 # out/stills.jpg, a contact sheet of frames every 2.5 s

Scenes (from the words in ../out/ch06/lines.json):
  map A    wide lights; a circle shrinks in from outside and stops on three squares, which light up;
           the centre pin drops on 海の上 (panel slot 6 lights); the radius 1,680 km
  photo    与那国島 西崎 (西), then 南鳥島 (東) for a moment
  map B    宗谷岬のあたり (北); Tokyo to 南鳥島, about 1,860 km
  card     9人: the people counted on 南鳥島
  diagram  a flat cloud and its smallest circle: moving an outer point changes it, moving the inner ones does not
  map C    the centre on the sea
  photo    Sylvester (portrait, blurred sides); timeline tag 1857
  diagram  points added fast, the circle kept up to date; timeline tag 1991
  map D    from all to half: the circle that holds half of Japan's people, at its size (not its place), with a '?'
The lights are rebuilt here, wider to the south (to 23.4 N) so that 南鳥島 and 与那国島 are inside.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
BODY = HERE.parent
REPO = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
PARQUET = REPO / "tmp" / ".cache" / "estat-census-mesh-2020" / "T001100.parquet"
VOICE = BODY / "out" / "ch06" / "voice.wav"
LINES = json.loads((BODY / "out" / "ch06" / "lines.json").read_text())["lines"]
W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
YELLOW, CYAN, RED, WHITE = (255, 238, 84), (120, 214, 255), (255, 70, 60), (255, 255, 255)
GREY = (130, 136, 150)
LIGHT = (255, 223, 198)                 # a person: the colour of the lights
BG = (22, 22, 29)
R_KM = 6371.0

# the circle (research/script_numbers.json, trial/japan_centres_2020.json)
CENTRE = (30.6527, 138.5063)
RADIUS_KM = 1680.2
YONAGUNI, MINAMITORI, SOYA = (24.446, 122.944), (24.296, 153.981), (45.521, 141.956)
TOKYO_STATION = (35.6812, 139.7671)
HALF_RADIUS_KM = 197.8
HALF_AT = (33.6, 144.8)                 # as in the opening: the half circle at its size, off the coast, not its place
EARLIER = [(1, "端の円", (32.0412, 138.5193)), (2, "陸の重心", (37.3449, 137.5292)),
           (3, "人口の重心", (35.5677, 137.0557)), (4, "集まる場所", (35.5349, 137.7794)),
           (5, "半分ずつ", (35.4292, 138.2438))]
NAMES = ["端の円", "陸の重心", "人口の重心", "集まる場所", "半分ずつ", "全員の円", "半分の円"]

C_POP = "人口: 政府統計の総合窓口(e-Stat)、令和2年国勢調査 1kmメッシュ (総務省統計局) を加工して作成"
C_YONA = "写真: Melkov / Wikimedia Commons (CC0)"
C_MINA = "写真: Chief Master Sergeant Don Sutherland, U.S. Air Force / Wikimedia Commons (パブリックドメイン)"
C_SYL = "肖像画: Alfred Edward Emslie / St John's College, Cambridge / Wikimedia Commons (パブリックドメイン)"
P_YONA = "commons:Irizaki_from_Kubura-bari_shore.jpg"
P_MINA = "commons:Aerial-View-Minamitori-Island-1987.jpg"
P_SYL = ("commons:Alfred_Edward_Emslie_(1848-1918)_-_James_Joseph_Sylvester_(1814–1897),"
         "_Mathematician_-_129_-_St_John's_College.jpg")

# the lights, wider than the opening's: same scale and west/north edges, down to 23.4 N
BASE_LON, BASE_LAT_MAX, BASE_LON_SPAN, BASE_LAT_SPAN = 121.5, 46.8, 36.0, 23.4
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


def ease_out(u):
    u = min(max(u, 0.0), 1.0)
    return 1 - (1 - u) ** 3


def ramp(t, a, d=0.35):
    return ease((t - a) / d)


def bump(t, a, d=0.4):
    """0 -> 1 -> 0 once, starting at a: for the one bounce of something to look at."""
    u = (t - a) / d
    return math.sin(math.pi * u) if 0 <= u <= 1 else 0.0


def text(d, xy, s, size, fill=WHITE, anchor="la", bold=False, alpha=1.0, stroke=0):
    if alpha <= 0.01:
        return
    d.text(xy, s, font=font(size, bold), fill=tuple(fill[:3]) + (int(255 * alpha),), anchor=anchor,
           stroke_width=stroke, stroke_fill=(22, 22, 29, int(230 * alpha)) if stroke else None)


def weight(s):
    return sum(3.0 if c == "、" else 0.0 if c in "'/_" else 1.0 for c in s)


def at(i, kana=None):
    """When line i says kana: its share of the line's kana (a pause counted as three), from the line's start."""
    l = LINES[i]
    if kana is None:
        return l["start"]
    k = l["kana"]
    j = k.index(kana)
    return l["start"] + l["dur"] * weight(k[:j]) / weight(k)


def end(i):
    return LINES[i]["start"] + LINES[i]["dur"]


def subtitle_rows(s, limit=1760):
    """The line as is, or split in two at the 、 or 。 nearest the middle when it is wider than the screen."""
    f = font(46)
    if f.getlength(s) <= limit:
        return [s]
    cuts = [i + 1 for i, c in enumerate(s[:-1]) if c in "、。"]
    i = min(cuts, key=lambda i: abs(f.getlength(s[:i]) - f.getlength(s[i:])))
    return [s[:i], s[i:]]


# ---------------------------------------------------------------- the lights
def mesh(path):
    import duckdb
    rows = duckdb.sql(f"SELECT KEY_CODE, CAST(T001100001 AS BIGINT) FROM read_parquet('{path}')").fetchall()
    code = np.array([int(c) for c, _ in rows])
    pop = np.array([p for _, p in rows], dtype=np.float64)
    p, u = code // 1_000_000, code // 10_000 % 100
    q, r = code // 1000 % 10, code // 100 % 10
    s, t = code // 10 % 10, code % 10
    return p / 1.5 + q / 12 + s / 120 + 1 / 240, u + 100 + r / 8 + t / 80 + 1 / 160, pop


def base_lights() -> Image.Image:
    cache = HERE / "out" / "lights_wide.png"
    if cache.exists():
        return Image.open(cache).convert("RGB")
    lat, lon, pop = mesh(PARQUET)
    assert round(pop.sum()) == 126_146_099
    # the three squares that fix the circle are in the data
    for la, lo in (YONAGUNI, MINAMITORI, SOYA):
        assert np.min(np.hypot(lat - la, lon - lo)) < 0.004, (la, lo)
    bw, bh = int(BASE_LON_SPAN * COS0 * BASE_K), int(BASE_LAT_SPAN * BASE_K)
    x = ((lon - BASE_LON) * COS0 * BASE_K).astype(int)
    y = ((BASE_LAT_MAX - lat) * BASE_K).astype(int)
    ok = (x >= 0) & (x < bw) & (y >= 0) & (y < bh)
    assert ok.sum() == len(ok), "some squares fall outside the wide base"
    acc = np.zeros((bh, bw), np.float32)
    np.add.at(acc, (y[ok], x[ok]), pop[ok])
    v = np.log1p(acc) / np.log1p(acc.max())
    core = Image.fromarray((np.clip(v * 1.25, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    glow = core.filter(ImageFilter.GaussianBlur(10))
    halo = core.filter(ImageFilter.GaussianBlur(40))
    del acc, v
    img = np.full((bh, bw, 3), [22 / 255, 22 / 255, 29 / 255], np.float32)
    for im, col in ((core, [1.0, 0.95, 0.82]), (glow, [1.44, 0.9, 0.315]), (halo, [1.08, 0.42, 0.096])):
        img += (np.asarray(im, np.float32) / 255)[..., None] * np.array(col, np.float32)
    out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    cache.parent.mkdir(parents=True, exist_ok=True)
    out.save(cache)
    return out


def crop_resize(im: Image.Image, box, size=(W, H), resample=Image.BILINEAR, fill=BG):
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
    def __init__(self, lat, lon, z):
        self.lat, self.lon, self.z = lat, lon, z

    def xy(self, lat, lon):
        return W / 2 + (lon - self.lon) * COS0 * self.z, H / 2 + (self.lat - lat) * self.z

    def render(self, base):
        s = BASE_K / self.z
        cx = (self.lon - BASE_LON) * COS0 * BASE_K
        cy = (BASE_LAT_MAX - self.lat) * BASE_K
        return crop_resize(base, (cx - W / 2 * s, cy - H / 2 * s, cx + W / 2 * s, cy + H / 2 * s))


def circle_points(lat0, lon0, km, n=360):
    a = km / R_KM
    la0, lo0 = math.radians(lat0), math.radians(lon0)
    out = []
    for i in range(n + 1):
        b = 2 * math.pi * i / n
        la = math.asin(math.sin(la0) * math.cos(a) + math.cos(la0) * math.sin(a) * math.cos(b))
        lo = lo0 + math.atan2(math.sin(b) * math.sin(a) * math.cos(la0), math.cos(a) - math.sin(la0) * math.sin(la))
        out.append((math.degrees(la), math.degrees(lo)))
    return out


def km_between(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * R_KM * math.asin(math.sqrt(h))


# the whole circle, from its top (45.76 N) to its bottom (15.54 N), above the subtitles
_top, _bot = CENTRE[0] + math.degrees(RADIUS_KM / R_KM), CENTRE[0] - math.degrees(RADIUS_KM / R_KM)
WIDE_Z = 29.0
WIDE = Camera(_top - (H / 2 - 40) / WIDE_Z, CENTRE[1], WIDE_Z)


# ---------------------------------------------------------------- marks
def pin(d, px, py, r=22, fill=YELLOW, mark="", alpha=1.0, mark_fill=(22, 22, 29)):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    f, o = tuple(fill[:3]) + (a,), (22, 22, 29, a)
    cx, cy = px, py - r * 2.1
    d.polygon([(px, py), (cx - r * 0.78, cy + r * 0.6), (cx + r * 0.78, cy + r * 0.6)], fill=f, outline=o, width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=f, outline=o, width=3)
    d.polygon([(px, py - 4), (cx - r * 0.7, cy + r * 0.55), (cx + r * 0.7, cy + r * 0.55)], fill=f)
    if mark:
        d.text((cx, cy + r * 0.05), mark, font=font(int(r * 1.45)), fill=tuple(mark_fill) + (a,), anchor="mm")


def dashed(d, p0, p1, colour, alpha, width=4, dash=18, gap=12, grow=1.0):
    (x0, y0), (x1, y1) = p0, p1
    n = max(1e-6, math.hypot(x1 - x0, y1 - y0))
    L, ux, uy = n * grow, (x1 - x0) / n, (y1 - y0) / n
    s = 0.0
    while s < L:
        e = min(s + dash, L)
        d.line([(x0 + ux * s, y0 + uy * s), (x0 + ux * e, y0 + uy * e)], fill=tuple(colour) + (int(255 * alpha),),
               width=width)
        s += dash + gap


_glow: dict = {}


def glow_sprite(r, colour=LIGHT):
    """A soft light, r px to its faint edge, bright at the middle."""
    if r not in _glow:
        n = 2 * r + 1
        yy, xx = np.mgrid[0:n, 0:n] - r
        q = np.hypot(xx, yy) / r
        a = np.clip(np.exp(-(q * 3.2) ** 2) * 1.0 + np.exp(-(q * 1.6) ** 2) * 0.45, 0, 1) * (q < 1)
        rgba = np.zeros((n, n, 4), np.uint8)
        rgba[..., :3] = colour
        rgba[..., 3] = (a * 255).astype(np.uint8)
        _glow[r] = Image.fromarray(rgba)
    return _glow[r]


def put_glow(img, x, y, r, alpha=1.0, colour=LIGHT):
    if alpha <= 0.01 or r < 2:
        return
    g = glow_sprite(int(r), colour)
    if alpha < 1:
        g = g.copy()
        g.putalpha(g.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(g, (int(x - r), int(y - r)))


def poly(d, pts, colour, alpha, width):
    d.line(pts, fill=tuple(colour) + (int(255 * alpha),), width=width, joint="curve")


# ---------------------------------------------------------------- photos
def load_photo(ref):
    sys.path.insert(0, str(REPO / "packages" / "pipeline"))
    from photos import photo_store
    return Image.open(photo_store.path(ref)).convert("RGB")


class Cover:
    """A landscape photo filling the screen, moving in slowly on a point of it."""

    def __init__(self, im, focus, zoom=1.08):
        self.im, self.focus, self.zoom = im, focus, zoom

    def frame(self, u):
        u = ease(u)
        s0 = max(W / self.im.width, H / self.im.height)
        s = s0 * (1 + (self.zoom - 1) * u)
        bw, bh = W / s, H / s
        cx = self.im.width / 2 * (1 - u) + self.focus[0] * u
        cy = self.im.height / 2 * (1 - u) + self.focus[1] * u
        cx = min(max(cx, bw / 2), self.im.width - bw / 2)
        cy = min(max(cy, bh / 2), self.im.height - bh / 2)
        return crop_resize(self.im, (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), resample=Image.BICUBIC)


class Portrait:
    """A portrait photo at full height, the same photo blurred and darkened on both sides."""

    def __init__(self, im, zoom=1.05):
        self.im, self.zoom = im, zoom
        s = W / im.width
        bg = im.resize((W, int(im.height * s)), Image.BICUBIC)
        top = (bg.height - H) // 3
        bg = bg.crop((0, top, W, top + H))
        self.bg = Image.blend(bg.filter(ImageFilter.GaussianBlur(30)), Image.new("RGB", (W, H), (22, 22, 29)), 0.5)

    def frame(self, u):
        u = ease(u)
        s = H / self.im.height * (1 + (self.zoom - 1) * u)
        w, h = int(self.im.width * s), int(self.im.height * s)
        fg = self.im.resize((w, h), Image.BICUBIC)
        out = self.bg.copy()
        out.paste(fg, ((W - w) // 2, int(H - h * 0.97 - (h - H) * 0.0)))
        return out


# ---------------------------------------------------------------- the smallest circle, flat
def _c2(a, b):
    cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    return cx, cy, math.hypot(a[0] - cx, a[1] - cy)


def _c3(a, b, c):
    ax, ay = a
    bx, by = b
    cx, cy = c
    dd = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(dd) < 1e-12:
        return max((_c2(a, b), _c2(a, c), _c2(b, c)), key=lambda k: k[2])
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / dd
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / dd
    return ux, uy, math.hypot(ax - ux, ay - uy)


def _inside(c, p, eps=1e-7):
    return math.hypot(p[0] - c[0], p[1] - c[1]) <= c[2] * (1 + eps) + eps


def mec(points, seed=7):
    """Welzl's smallest enclosing circle (the iterative form), on a fixed shuffle."""
    p = list(points)
    random.Random(seed).shuffle(p)
    c = None
    for i, a in enumerate(p):
        if c is None or not _inside(c, a):
            c = (a[0], a[1], 0.0)
            for j in range(i):
                b = p[j]
                if not _inside(c, b):
                    c = _c2(a, b)
                    for k in range(j):
                        if not _inside(c, p[k]):
                            c = _c3(a, b, p[k])
    return c


def on_circle(c, points, eps=1e-6):
    return [q for q in points if abs(math.hypot(q[0] - c[0], q[1] - c[1]) - c[2]) <= c[2] * eps + 1e-6]


# ---------------------------------------------------------------- the chapter
class Chapter:
    def __init__(self):
        self.total = self.voice_seconds()
        self.base = base_lights()
        self.map_img = WIDE.render(self.base)
        self.yona = Cover(load_photo(P_YONA), focus=(985, 690), zoom=1.12)
        self.mina = Cover(load_photo(P_MINA), focus=(960, 640), zoom=1.05)
        self.syl = Portrait(load_photo(P_SYL))
        # times, from the words
        self.t_draw = at(1) + 0.2                         # 描きます: the circle comes in from outside
        self.t_touch = at(1, "エガキマ") + 0.6               # it stops on the three squares
        self.t_pin = at(2, "ウ'ミ")                        # 海の上: the centre drops, panel slot 6 lights
        self.t_radius = at(2, "ハ'ンケエ")                   # 半径
        self.t_three = at(3, "サンカ")                       # たった3か所
        self.t_soya = at(4, "ソオヤ")
        self.t_tokyo_line = at(5, "トオキョ")
        self.t_nine = at(5, "キュウ'")
        self.t_inner = at(6, "マンナカ")
        self.t_half = at(10, "ハンブ")
        self.t_all_go = at(10, "ゼンイン")
        # scenes: (start, kind)
        self.scenes = [
            (0.0, "mapA"),
            (at(4), "yona"),
            (at(4, "ヒガ") - 0.05, "mina"),
            (at(4, "ヒガ") + 1.4, "mapB"),
            (at(5, "コ_クセ") - 0.1, "card"),
            (at(6) - 0.15, "flat"),
            (at(7) - 0.15, "mapC"),
            (at(8) - 0.15, "syl"),
            (at(9) - 0.15, "welzl"),
            (at(10) - 0.15, "mapD"),
        ]
        self.t_tag = self.scenes[7][0]
        self.t_tag_end = self.scenes[9][0]
        self.flat_init()
        self.welzl_init()

    @staticmethod
    def voice_seconds():
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                              str(VOICE)], capture_output=True, text=True, check=True).stdout
        return float(out)

    # ------------------------------------------------------------ scene plumbing
    def scene_index(self, t):
        i = 0
        for k, (t0, _) in enumerate(self.scenes):
            if t >= t0:
                i = k
        return i

    def frame(self, t):
        X = 0.25                                        # cross-fade length
        i = self.scene_index(t)
        img = self.draw_scene(i, t)
        t0 = self.scenes[i][0]
        if i > 0 and t < t0 + X:
            prev = self.draw_scene(i - 1, t)
            img = Image.blend(prev, img, ease((t - t0) / X))
        img = img.convert("RGBA")
        hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(hud)
        kind = self.scenes[i][1]
        self.timeline_tag(d, t)
        self.panel(d, t, dim=kind in ("yona", "mina", "syl"))
        for l in LINES:
            if l["start"] <= t <= l["start"] + l["dur"]:
                for k, row in enumerate(reversed(subtitle_rows(l["text"]))):
                    text(d, (W / 2, 1006 - k * 60), row, 46, anchor="ms", stroke=6)
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        credit = {"yona": C_YONA, "mina": C_MINA, "syl": C_SYL, "flat": "", "welzl": ""}.get(kind, C_POP)
        if credit:
            f = font(15, True)
            size = 15 if f.getlength(credit) < W - 40 else int(15 * (W - 40) / f.getlength(credit))
            text(d, (W / 2, H - 9), credit, size, fill=(160, 172, 196), anchor="ms", bold=True)
        img.alpha_composite(hud)
        return img.convert("RGB")

    def draw_scene(self, i, t):
        t0, kind = self.scenes[i]
        t1 = self.scenes[i + 1][0] if i + 1 < len(self.scenes) else self.total
        u = (t - t0) / max(0.1, t1 - t0)
        if kind.startswith("map"):
            return self.map_scene(kind, t)
        if kind == "yona":
            img = self.yona.frame(u).convert("RGBA")
            d = ImageDraw.Draw(img, "RGBA")
            a = ramp(t, t0 + 0.1, 0.3)
            text(d, (80, 70), "西", 44, fill=WHITE, alpha=a, stroke=6)
            text(d, (80, 120), "与那国島", 84, alpha=a, stroke=8)
            text(d, (84, 230), "西崎の灯台", 36, bold=True, alpha=a, stroke=5)
            return img.convert("RGB")
        if kind == "mina":
            img = self.mina.frame(u).convert("RGBA")
            d = ImageDraw.Draw(img, "RGBA")
            text(d, (80, 70), "東", 44, alpha=1, stroke=6)
            text(d, (80, 120), "南鳥島", 84, stroke=8)
            text(d, (84, 230), "1987年撮影", 32, bold=True, stroke=5)
            return img.convert("RGB")
        if kind == "syl":
            img = self.syl.frame(u).convert("RGBA")
            d = ImageDraw.Draw(img, "RGBA")
            a = ramp(t, at(8, "シルベ") - 0.2, 0.4)
            text(d, (120, 470), "シルベスター", 64, alpha=a, stroke=7)
            text(d, (124, 560), "イギリスの数学者", 36, bold=True, alpha=a, stroke=5)
            text(d, (124, 612), "1814〜1897年", 32, bold=True, alpha=a, stroke=5)
            return img.convert("RGB")
        if kind == "card":
            return self.card(t, t0)
        if kind == "flat":
            return self.flat(t, t0)
        if kind == "welzl":
            return self.welzl(t, t0)
        raise ValueError(kind)

    # ------------------------------------------------------------ the map
    def map_scene(self, kind, t):
        img = self.map_img.copy().convert("RGBA")
        cam = WIDE
        d = ImageDraw.Draw(img, "RGBA")
        # the earlier centres: small dots at their places, names in a column over the empty sea to the west
        col_x, col_y = 800, 168
        for k, (n, name, (la, lo)) in enumerate(EARLIER):
            x, y = cam.xy(la, lo)
            if n == 1:
                lx, ly = x - 34, y - 6
                text(d, (lx, ly), f"{n} {name}", 26, fill=YELLOW, anchor="rm", bold=True, stroke=4)
            else:
                lx, ly = col_x, col_y + (n - 2) * 40
                d.line([(lx + 8, ly), (x, y)], fill=YELLOW + (150,), width=2)
                text(d, (lx, ly), f"{n} {name}", 26, fill=YELLOW, anchor="rm", bold=True, stroke=4)
        for n, name, (la, lo) in EARLIER:
            x, y = cam.xy(la, lo)
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=YELLOW + (255,), outline=(22, 22, 29, 255), width=2)
        # Tokyo, white with a red cross
        x, y = cam.xy(*TOKYO_STATION)
        pin(d, x, y, r=11, fill=WHITE)
        cx, cy, k = x, y - 11 * 2.1, 8
        for s in (-1, 1):
            d.line([(cx - k, cy - s * k), (cx + k, cy + s * k)], fill=RED + (255,), width=4)
        text(d, (x + 18, y - 30), "東京", 26, bold=True, stroke=4)

        # the circle
        if kind == "mapA":
            g = ease_out((t - self.t_draw) / (self.t_touch - self.t_draw))
            km = RADIUS_KM + (2700 - RADIUS_KM) * (1 - g)
            ca = ramp(t, self.t_draw - 0.2, 0.4)
        elif kind == "mapD":
            km, ca = RADIUS_KM, 1 - 0.7 * ramp(t, self.t_all_go, 0.8)
        else:
            km, ca = RADIUS_KM, 1.0
        if ca > 0:
            pts = [cam.xy(la, lo) for la, lo in circle_points(*CENTRE, km)]
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ld = ImageDraw.Draw(layer)
            poly(ld, pts, (22, 22, 29), 0.8, 10)
            poly(ld, pts, YELLOW, 1.0, 5)
            if ca < 1:
                layer.putalpha(layer.getchannel("A").point(lambda v: int(v * ca)))
            img.alpha_composite(layer)
        touched = kind != "mapA" or t >= self.t_touch
        # the three squares that fix it, lit
        if touched:
            for k, p in enumerate((YONAGUNI, MINAMITORI, SOYA)):
                x, y = cam.xy(*p)
                b = 0.0
                if kind == "mapA":
                    b = max(bump(t, self.t_touch, 0.5), bump(t, self.t_three + 0.25 * k, 0.45))
                if kind == "mapB":
                    b = bump(t, self.t_soya, 0.45) if p == SOYA else bump(t, self.t_tokyo_line, 0.45) if p == MINAMITORI else 0
                a = ramp(t, self.t_touch, 0.3) if kind == "mapA" else 1.0
                put_glow(img, x, y, 34 * (1 + 0.5 * b), a)
                d.ellipse((x - 13 - 5 * b, y - 13 - 5 * b, x + 13 + 5 * b, y + 13 + 5 * b),
                          outline=(255, 255, 255, int(255 * a)), width=3)
        # the centre
        if kind != "mapA" or t >= self.t_pin:
            x, y = cam.xy(*CENTRE)
            tp = self.t_pin if kind == "mapA" else -10
            fall = (1 - ease_out((t - tp) / 0.45)) * 120
            pin(d, x, y - fall, r=11, alpha=ramp(t, tp, 0.15))
            la = ramp(t, tp + 0.3, 0.3)
            text(d, (x + 22, y - 24), "全員の円", 34, fill=YELLOW, alpha=la, anchor="lm", stroke=5)
            if kind == "mapC":
                text(d, (x + 22, y + 16), "中心は海の上", 28, fill=WHITE, alpha=ramp(t, at(7) + 0.2, 0.3),
                     anchor="lm", bold=True, stroke=4)
        # the radius
        if kind == "mapA" and t >= self.t_radius:
            p0, p1 = cam.xy(*CENTRE), cam.xy(*YONAGUNI)
            g = ease((t - self.t_radius) / 0.7)
            dashed(d, p0, p1, YELLOW, 0.95, width=4, grow=g)
            mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
            text(d, (mx - 10, my + 40), "半径 1,680 km", 38, alpha=ramp(t, self.t_radius + 0.4, 0.3), anchor="mm",
                 stroke=6)
        # names of the three, then Tokyo to 南鳥島
        if kind in ("mapB", "mapC", "mapD"):
            fade = 1.0 if kind == "mapB" else 0.0
            if fade:
                x, y = cam.xy(*YONAGUNI)
                text(d, (x, y + 30), "与那国島", 36, anchor="ma", stroke=5)
                x, y = cam.xy(*MINAMITORI)
                text(d, (x, y + 30), "南鳥島", 36, anchor="ma", stroke=5)
                x, y = cam.xy(*SOYA)
                text(d, (x + 26, y), "宗谷岬のあたり", 36, anchor="lm", alpha=ramp(t, self.t_soya - 0.1, 0.3), stroke=5)
                if t >= self.t_tokyo_line:
                    p0, p1 = cam.xy(*TOKYO_STATION), cam.xy(*MINAMITORI)
                    g = ease((t - self.t_tokyo_line) / 0.9)
                    dashed(d, p0, p1, WHITE, 0.95, width=4, grow=g)
                    mx, my = p0[0] + (p1[0] - p0[0]) * 0.62, p0[1] + (p1[1] - p0[1]) * 0.62
                    text(d, (mx + 40, my - 20), f"約{round(km_between(TOKYO_STATION, MINAMITORI), -1):,.0f} km", 40,
                         alpha=ramp(t, self.t_tokyo_line + 0.6, 0.3), anchor="lm", stroke=6)
        # from all to half: the half circle at its size, with a '?'
        if kind == "mapD" and t >= self.t_half - 0.2:
            a = ramp(t, self.t_half - 0.2, 0.4)
            pts = [cam.xy(la, lo) for la, lo in circle_points(*HALF_AT, HALF_RADIUS_KM, 120)]
            g = ease((t - self.t_half + 0.2) / 0.9)
            n = int(len(pts) * g)
            for j in range(0, n - 1, 2):
                d.line([pts[j], pts[j + 1]], fill=YELLOW + (int(255 * a),), width=5)
            x, y = cam.xy(*HALF_AT)
            text(d, (x, y + 2), "?", 64, fill=YELLOW, alpha=ramp(t, self.t_half + 0.5, 0.3), anchor="mm", stroke=6)
            text(d, (x + 70, y + 4), "日本人の半分", 36, fill=YELLOW, alpha=ramp(t, self.t_half + 0.3, 0.3), anchor="lm",
                 stroke=6)
        return img.convert("RGB")

    # ------------------------------------------------------------ the card: 9人
    def card(self, t, t0):
        img = Image.new("RGBA", (W, H), (22, 22, 29, 255))
        d = ImageDraw.Draw(img, "RGBA")
        a = ramp(t, t0 + 0.1, 0.3)
        text(d, (W / 2, 250), "南鳥島で、国勢調査に数えられた人", 52, anchor="ms", alpha=a, stroke=0)
        b = ramp(t, self.t_nine - 0.1, 0.25)
        pop = 1 + 0.08 * bump(t, self.t_nine - 0.1, 0.35)
        text(d, (W / 2, 540), "9人", int(230 * pop), anchor="ms", alpha=b)
        # nine people, one by one
        for k in range(9):
            tk = self.t_nine + 0.08 * k
            c = ramp(t, tk, 0.15)
            if c <= 0:
                continue
            x, y = W / 2 + (k - 4) * 92, 700
            put_glow(img, x, y + 10, 46, c * 0.5)
            col = LIGHT + (int(255 * c),)
            d.ellipse((x - 15, y - 58, x + 15, y - 28), fill=col)
            d.rounded_rectangle((x - 25, y - 20, x + 25, y + 52), radius=18, fill=col)
        text(d, (W / 2, 840), "2020年 (1kmメッシュの値)", 32, anchor="ms", bold=True, fill=(190, 198, 215),
             alpha=ramp(t, self.t_nine + 0.6, 0.3))
        return img.convert("RGB")

    # ------------------------------------------------------------ the flat diagram
    def flat_init(self):
        rng = random.Random(3)
        self.f_c, self.f_R = (960.0, 540.0), 300.0
        self.f_outer = [math.radians(a) for a in (205, 330, 85)]     # an acute triangle: all three on the circle
        self.f_inner = []
        while len(self.f_inner) < 70:
            x, y = rng.gauss(0, 0.33), rng.gauss(0, 0.30)
            if math.hypot(x, y) < 0.6:
                self.f_inner.append((x, y, rng.uniform(0, 6.28), rng.uniform(0.6, 1.4)))

    def flat_points(self, t, t0):
        cx, cy = self.f_c
        R = self.f_R
        out = []
        # the outer three: first one moves out and back, then another
        m1 = bump(t, t0 + 0.7, 1.7)
        m2 = bump(t, t0 + 2.3, 1.6)
        for k, a in enumerate(self.f_outer):
            r = R * (1 + (0.35 * m1 if k == 1 else 0) + (0.28 * m2 if k == 0 else 0))
            out.append((cx + r * math.cos(a), cy - r * math.sin(a)))
        # the inner ones: wander as a crowd, then each its own way, never near the edge
        w = ramp(t, self.t_inner - 0.6, 0.6)
        s = t - self.t_inner
        sx, sy = 0.22 * math.sin(0.9 * s) * w, 0.16 * math.sin(1.3 * s + 1) * w
        for x, y, ph, sp in self.f_inner:
            jx = 0.10 * math.sin(sp * s * 1.7 + ph) * w
            jy = 0.10 * math.cos(sp * s * 1.3 + ph) * w
            px, py = x + sx + jx, y + sy + jy
            q = math.hypot(px, py)
            if q > 0.82:
                px, py = px * 0.82 / q, py * 0.82 / q
            out.append((cx + R * px, cy + R * py))
        return out

    def flat(self, t, t0):
        img = Image.new("RGBA", (W, H), (22, 22, 29, 255))
        d = ImageDraw.Draw(img, "RGBA")
        pts = self.flat_points(t, t0)
        c = mec(pts)
        ring = on_circle(c, pts)
        d.ellipse((c[0] - c[2], c[1] - c[2], c[0] + c[2], c[1] + c[2]), outline=YELLOW + (255,), width=5)
        for x, y in pts:
            put_glow(img, x, y, 16, 0.8)
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 238, 200, 255))
        for x, y in ring:
            d.ellipse((x - 16, y - 16, x + 16, y + 16), outline=(255, 255, 255, 255), width=3)
        a1 = ramp(t, t0 + 0.2, 0.3) * (1 - ramp(t, self.t_inner - 0.7, 0.3))
        a2 = ramp(t, self.t_inner - 0.4, 0.3)
        text(d, (W / 2, 140), "外側の3人が動くと、円が変わる", 52, anchor="ms", alpha=a1, stroke=6)
        text(d, (W / 2, 140), "内側の人が動いても、円は変わらない", 52, anchor="ms", alpha=a2, stroke=6)
        return img.convert("RGB")

    # ------------------------------------------------------------ the fast method, many points
    def welzl_init(self):
        rng = random.Random(11)
        blobs = [(-0.55, 0.30, 0.10), (-0.20, 0.05, 0.12), (0.15, -0.10, 0.10), (0.45, -0.35, 0.09),
                 (0.0, 0.0, 0.35)]
        self.w_pts = []
        while len(self.w_pts) < 3000:
            bx, by, s = blobs[rng.randrange(len(blobs))]
            x, y = bx + rng.gauss(0, s), by + rng.gauss(0, s * 0.8)
            if abs(x) < 1.0 and abs(y) < 0.75:
                self.w_pts.append((960 + 330 * x, 520 + 330 * y))
        self.w_cache: dict = {}

    def welzl(self, t, t0):
        img = Image.new("RGBA", (W, H), (22, 22, 29, 255))
        d = ImageDraw.Draw(img, "RGBA")
        u = (t - (t0 + 1.0)) / 7.5
        n = int(round(3 * 1000 ** min(max(u, 0.0), 1.0)))
        pts = self.w_pts[:n]
        if n not in self.w_cache:
            self.w_cache[n] = mec(pts)
        c = self.w_cache[n]
        for x, y in pts:
            d.ellipse((x - 2.5, y - 2.5, x + 2.5, y + 2.5), fill=LIGHT + (220,))
        d.ellipse((c[0] - c[2], c[1] - c[2], c[0] + c[2], c[1] + c[2]), outline=YELLOW + (255,), width=5)
        for x, y in on_circle(c, pts):
            d.ellipse((x - 14, y - 14, x + 14, y + 14), outline=(255, 255, 255, 255), width=3)
        a = ramp(t, t0 + 0.4, 0.3)
        text(d, (120, 470), "点の数", 36, bold=True, alpha=a, stroke=5)
        text(d, (120, 560), f"{n:,}", 80, alpha=a, stroke=6)
        return img.convert("RGB")

    # ------------------------------------------------------------ the HUD
    def timeline_tag(self, d, t):
        a = ramp(t, self.t_tag, 0.3) * (1 - ramp(t, self.t_tag_end - 0.1, 0.3))
        if a <= 0.01:
            return
        x0, x1, y = 70, 430, 96
        d.line([(x0, y), (x1, y)], fill=(200, 205, 220, int(200 * a)), width=5)
        on2 = t >= self.scenes[8][0] + 0.2 and t >= at(9, "セ'") - 0.2
        for x, yr, who, on in ((x0, "1857年", "シルベスター", True), (x1, "1991年", "ヴェルツル", on2)):
            col = WHITE
            fill = (255, 255, 255, int(255 * a)) if on else (47, 47, 54, int(255 * a))
            d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=fill, outline=(22, 22, 29, int(255 * a)), width=3)
            anchor = "ls" if x == x0 else "rs"
            text(d, (x - 13 if x == x0 else x + 13, y - 26), yr, 34, fill=col if on else GREY, alpha=a,
                 anchor=anchor, stroke=5)
            text(d, (x - 13 if x == x0 else x + 13, y + 54), who, 28, fill=col if on else GREY, alpha=a,
                 anchor=anchor, bold=True, stroke=4)

    def panel(self, d, t, dim=False):
        """Top right, as STYLE.md (ch09's panel()): 測り方 k/7; slot 6 lights when the centre drops."""
        a = 0.55 if dim else 1.0
        A = lambda v: int(v * a)
        x0, y0, x1, row = 1594, 34, 1886, 41
        t6 = self.t_pin + 0.2
        g = ramp(t, t6, 0.4)                                   # slot 6: fill and name move over 0.4 s
        d.rounded_rectangle((x0, y0, x1, y0 + 70 + row * 7 + 6), radius=16, fill=(22, 22, 29, A(175)))
        text(d, (x0 + 20, y0 + 52), "測り方", 36, alpha=a, anchor="ls")
        text(d, (x1 - 20, y0 + 54), f"{5 + (t >= t6)}/7", 44, fill=YELLOW, alpha=a, anchor="rs")
        mix = lambda p, q, u: tuple(int(p[k] + (q[k] - p[k]) * u) for k in range(3))
        for k, name in enumerate(NAMES):
            cy = y0 + 70 + row * k + row / 2
            cx = x0 + 34
            u = 1.0 if k < 5 else g if k == 5 else 0.0
            r = 12 * (1 + 0.3 * bump(t, t6, 0.4)) if k == 5 else 12
            if u >= 1:
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=YELLOW + (A(255),), outline=(22, 22, 29, A(255)), width=2)
            else:
                fill = mix((0, 0, 0), YELLOW, u) + (A(120 + 135 * u),)
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill, outline=YELLOW + (A(255),), width=3)
            text(d, (cx, cy + 1), str(k + 1), 17, fill=mix(YELLOW, (22, 22, 29), u), alpha=a, anchor="mm", bold=True)
            text(d, (cx + 26, cy), name, 28, fill=mix((150, 158, 176), WHITE, u), alpha=a, anchor="lm", bold=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    ap.add_argument("--at", type=float, nargs="*")
    args = ap.parse_args()
    ch = Chapter()
    if args.at:
        for t in args.at:
            ch.frame(t).save(HERE / "out" / f"frame_{t:05.1f}.png")
        return
    if args.stills:
        ts = np.arange(0.2, ch.total, args.stills)
        cols = 6
        sheet = Image.new("RGB", (cols * 320, math.ceil(len(ts) / cols) * 180))
        dd = ImageDraw.Draw(sheet)
        for k, t in enumerate(ts):
            sheet.paste(ch.frame(t).resize((320, 180), Image.LANCZOS), ((k % cols) * 320, (k // cols) * 180))
            dd.text(((k % cols) * 320 + 4, (k // cols) * 180 + 2), f"{t:.1f}", fill=(0, 255, 0), font=font(18, True))
        sheet.save(HERE / "out" / "stills.jpg", quality=88)
        print(HERE / "out" / "stills.jpg")
        return
    out = HERE / "candidates"
    out.mkdir(exist_ok=True)
    n = int(round(ch.total * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(VOICE), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", str(out / "ch06.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(ch.frame(i / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    print(out / "ch06.mp4", n / FPS)


if __name__ == "__main__":
    main()
