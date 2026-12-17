"""Chapter 1, 東西南北の端で測る: the four extreme points of Japan and the smallest circle around them.

    python3 render.py              # candidates/ch01.mp4 (1920x1080, 30 fps, H.264 crf 18 + MP3 192k)
    python3 render.py --stills 2   # out/stills.jpg, a contact sheet every 2 s, for checking

Run with limits (STYLE.md):
    systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=300% -- \
        uv run --no-project -q --with 'duckdb>=1.5.5' --with numpy --with pillow python render.py

The scenes, timed to the words of ../out/ch01/voice.wav (the onsets of speech after each pause):
  map    the lights of Japan; the panel 「測り方 0/7」 appears top right on 「右上の札は」, its seven slots pulse on
         「全部で7つ」; on 「東西南北の端は」 the camera pulls out to the whole circle and the four ends appear
  photo  the four ends, one photo each on its name: 択捉島 (ISS, north up, checked against GSI maps), 南鳥島 (1987),
         沖ノ鳥島, 与那国島 (the 最西端之地 stone)
  map    the four ends named; the smallest circle is drawn (geodesic, clockwise from north) and each end it touches
         lights as the line passes it; 沖ノ鳥島 stays unlit; the centre pin drops on 「円の中心は」 and slot 1 「端の円」
         lights; 伊豆諸島 is named, then 海の上; the radius is drawn to each of the three ends on their names;
         the line to 沖ノ鳥島 stops short of the circle (約1,310 km against 約1,740 km)
Extreme points: 国土地理院「日本の東西南北端点の経度緯度」 (seconds). Centre and radius: ../research/script_numbers.json.
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
BODY = HERE.parent
PROJECT = BODY.parent
REPO = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
PARQUET = REPO / "tmp" / ".cache" / "estat-census-mesh-2020" / "T001100.parquet"
VOICE = BODY / "out" / "ch01" / "voice.wav"
LINES = BODY / "out" / "ch01" / "lines.json"

W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
YELLOW, CYAN, RED, WHITE = (255, 238, 84), (120, 214, 255), (255, 70, 60), (255, 255, 255)
GREY = (150, 156, 170)
R_KM = 6371.0

# the measure of this chapter
CENTRE = (32.0412, 138.5193)
RADIUS_KM = 1741.8
OKINO_KM = 1314.4


def dms(d, m, s):
    return d + m / 60 + s / 3600


# 国土地理院「日本の東西南北端点の経度緯度」(world geodetic system, seconds)
ENDS = {
    "etorofu": dict(name="択捉島", side="北の端", ll=(dms(45, 33, 26), dms(148, 45, 8)), on=True),
    "minamitori": dict(name="南鳥島", side="東の端", ll=(dms(24, 16, 59), dms(153, 59, 12)), on=True),
    "okinotori": dict(name="沖ノ鳥島", side="南の端", ll=(dms(20, 25, 31), dms(136, 4, 11)), on=False),
    "yonaguni": dict(name="与那国島", side="西の端", ll=(dms(24, 27, 5), dms(122, 55, 57)), on=True),
}
IZU = (34.78, 32.42, 140.9)  # a bracket from 伊豆大島 to 青ヶ島, east of the islands, named on the word
IZU_SOUTH = [("八丈島", (33.11, 139.79)), ("青ヶ島", (32.46, 139.76))]   # dotted so the centre reads as south-west of them

PANEL_NAMES = ["端の円", "陸の重心", "人口の重心", "集まる場所", "半分ずつ", "全員の円", "半分の円"]
K_CHAPTER = 1

CREDIT_MAP = ("人口: 政府統計の総合窓口(e-Stat)、令和2年国勢調査 1kmメッシュ (総務省統計局) を加工して作成  /  "
              "端の位置: 国土地理院「日本の東西南北端点の経度緯度」")
PHOTOS = [
    dict(key="etorofu", ref="commons:Iturup_ISS045.jpg", focus=(0.5, 0.45), to=(0.55, 0.38), note=None,
         credit="写真: NASA Johnson Space Center (Image Science and Analysis Laboratory) / Wikimedia Commons "
                "(パブリックドメイン、切り抜き)"),
    dict(key="minamitori", ref="commons:Aerial-View-Minamitori-Island-1987.jpg", focus=(0.5, 0.55),
         to=(0.5, 0.56), note="1987年撮影",
         credit="写真: Don Sutherland, U.S. Air Force / Wikimedia Commons (パブリックドメイン、切り抜き)"),
    dict(key="okinotori", ref="commons:Okinotorishima20070602.jpg", focus=(0.5, 0.5), to=(0.42, 0.52), note=None,
         credit="写真: 国土交通省関東地方整備局京浜河川事務所 / Wikimedia Commons (CC BY 4.0、切り抜き)"),
    dict(key="yonaguni", ref="commons:Irizaki_Westmost_Point_Marker.jpg", focus=(0.5, 0.37), to=(0.51, 0.2),
         note=None, credit="写真: Melkov / Wikimedia Commons (CC0、切り抜き)"),
]

# the lights, widened south to 沖ノ鳥島 and east to 南鳥島 (and so to all of 小笠原)
BASE_LON, BASE_LAT_MAX, BASE_LON_SPAN, BASE_LAT_SPAN = 121.5, 46.8, 34.5, 28.0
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


def bump(t, a, d=0.4):
    """0 -> 1 -> 0 over d seconds from a: a single pulse."""
    u = (t - a) / d
    return math.sin(math.pi * u) if 0 < u < 1 else 0.0


def text(d, xy, s, size, fill=WHITE, anchor="la", bold=False, alpha=1.0, stroke=0):
    if alpha <= 0.01:
        return
    d.text(xy, s, font=font(size, bold), fill=tuple(fill[:3]) + (int(255 * alpha),), anchor=anchor,
           stroke_width=stroke, stroke_fill=(22, 22, 29, int(230 * alpha)) if stroke else None)


# ---------------------------------------------------------------- the lights (from ../../opening/compose.py)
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
    cache = HERE / "out" / "lights_base_wide.png"
    if cache.exists():
        return Image.open(cache).convert("RGB")
    lat, lon, pop = mesh(PARQUET)
    assert round(pop.sum()) == 126_146_099
    bw, bh = int(BASE_LON_SPAN * COS0 * BASE_K), int(BASE_LAT_SPAN * BASE_K)
    x = ((lon - BASE_LON) * COS0 * BASE_K).astype(int)
    y = ((BASE_LAT_MAX - lat) * BASE_K).astype(int)
    ok = (x >= 0) & (x < bw) & (y >= 0) & (y < bh)
    assert ok.all(), f"{(~ok).sum()} squares outside the base"
    acc = np.zeros((bh, bw), np.float32)
    np.add.at(acc, (y[ok], x[ok]), pop[ok])
    v = np.log1p(acc) / np.log1p(acc.max())
    del acc
    core = Image.fromarray((np.clip(v * 1.25, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    del v
    glow = core.filter(ImageFilter.GaussianBlur(10))
    halo = core.filter(ImageFilter.GaussianBlur(40))
    img = np.empty((bh, bw, 3), np.float32)
    img[:] = np.array([22 / 255, 22 / 255, 29 / 255], np.float32)
    for im, col in ((core, (1.0, 0.95, 0.82)), (glow, (1.44, 0.9, 0.315)), (halo, (1.08, 0.42, 0.096))):
        a = np.asarray(im, np.float32) / 255
        for k in range(3):
            img[..., k] += a * col[k]
    out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    cache.parent.mkdir(parents=True, exist_ok=True)
    out.save(cache)
    return out


def crop_resize(im: Image.Image, box, size=(W, H), resample=Image.BILINEAR, fill=(0, 0, 0)):
    """im.resize(size, box=box), with the parts of box outside the image left as fill."""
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

    def key(self):
        return (round(self.lat, 5), round(self.lon, 5), round(self.z, 4))

    def xy(self, lat, lon):
        return W / 2 + (lon - self.lon) * COS0 * self.z, H / 2 + (self.lat - lat) * self.z


class Lights:
    """The base at two scales: full for close views, a quarter for the wide ones (faster, same look)."""

    def __init__(self):
        self.full = base_lights()
        self.small = self.full.resize((self.full.width // 4, self.full.height // 4), Image.LANCZOS)
        self._last = (None, None)

    def render(self, cam: Camera) -> Image.Image:
        if self._last[0] == cam.key():
            return self._last[1].copy()
        k = BASE_K if cam.z > 45 else BASE_K / 4
        im = self.full if cam.z > 45 else self.small
        s = k / cam.z
        cx = (cam.lon - BASE_LON) * COS0 * k
        cy = (BASE_LAT_MAX - cam.lat) * k
        out = crop_resize(im, (cx - W / 2 * s, cy - H / 2 * s, cx + W / 2 * s, cy + H / 2 * s), fill=(22, 22, 29))
        # shrinking the picture averages the thin lights away; brighten as the camera pulls out to keep Japan readable
        g = 1 + 0.9 * min(max((60 - cam.z) / 32, 0), 1)
        if g > 1.01:
            out = out.point([min(255, int(v * g)) if v > 20 else v for v in range(256)] * 3)
        self._last = (cam.key(), out)
        return out.copy()


def fly(a: Camera, b: Camera, u: float) -> Camera:
    """Zoom on a log scale and keep the centre moving with it, so the pull-out reads as one move."""
    u = ease(u)
    z = math.exp(math.log(a.z) * (1 - u) + math.log(b.z) * u)
    w = (1 / z - 1 / a.z) / (1 / b.z - 1 / a.z) if b.z != a.z else u
    return Camera(a.lat + (b.lat - a.lat) * w, a.lon + (b.lon - a.lon) * w, z)


JAPAN = Camera(37.0, 137.8, 60.0)                   # where the opening left the lights
WIDE_Z = 28.0
_top = CENTRE[0] + math.degrees(RADIUS_KM / R_KM)   # the circle's northernmost latitude
WIDE = Camera(_top - (H / 2 - 48) / WIDE_Z, CENTRE[1], WIDE_Z)   # the whole circle, above the subtitles
IZU_CAM = Camera(33.6, 139.2, 110.0)                # close enough to see the pin fall south-west of 伊豆諸島


# ---------------------------------------------------------------- the sphere
def unit(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])


def dist_km(a, b):
    return R_KM * math.acos(min(1.0, float(unit(*a) @ unit(*b))))


def bearing(a, b):
    """Initial bearing from a to b, radians clockwise from north (the same b as circle_points)."""
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    y = math.sin(lo2 - lo1) * math.cos(la2)
    x = math.cos(la1) * math.sin(la2) - math.sin(la1) * math.cos(la2) * math.cos(lo2 - lo1)
    return math.atan2(y, x) % (2 * math.pi)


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


def geodesic(a, b, n=60, extend=1.0):
    """Points along the great circle from a towards b; extend > 1 runs on past b."""
    p, q = unit(*a), unit(*b)
    om = math.acos(min(1.0, float(p @ q)))
    out = []
    for i in range(n + 1):
        f = extend * i / n
        v = (math.sin((1 - f) * om) * p + math.sin(f * om) * q) / math.sin(om)
        out.append((math.degrees(math.asin(v[2])), math.degrees(math.atan2(v[1], v[0]))))
    return out


def check_numbers():
    d = {k: dist_km(CENTRE, e["ll"]) for k, e in ENDS.items()}
    for k, e in ENDS.items():
        if e["on"]:
            assert abs(d[k] - RADIUS_KM) < 1.0, (k, d[k])
    assert abs(d["okinotori"] - OKINO_KM) < 1.0, d
    nums = json.loads((PROJECT / "research" / "script_numbers.json").read_text())["端の円の中心から各端まで km"]
    assert abs(nums["沖ノ鳥島"] - OKINO_KM) < 0.05 and abs(nums["南鳥島"] - RADIUS_KM) < 0.05, nums
    return d


# ---------------------------------------------------------------- marks
def pin(d, px, py, r=22, fill=YELLOW, mark="", alpha=1.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    f, o = tuple(fill[:3]) + (a,), (22, 22, 29, a)
    cx, cy = px, py - r * 2.1
    d.polygon([(px, py), (cx - r * 0.78, cy + r * 0.6), (cx + r * 0.78, cy + r * 0.6)], fill=f, outline=o, width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=f, outline=o, width=3)
    d.polygon([(px, py - 4), (cx - r * 0.7, cy + r * 0.55), (cx + r * 0.7, cy + r * 0.55)], fill=f)
    d.ellipse([cx - r * 0.36, cy - r * 0.36, cx + r * 0.36, cy + r * 0.36], fill=(22, 22, 29, a))


def polyline(d, pts, colour, alpha, width, dash=None):
    if alpha <= 0.01 or len(pts) < 2:
        return
    c = tuple(colour[:3]) + (int(255 * alpha),)
    if dash is None:
        d.line(pts, fill=c, width=width, joint="curve")
        return
    on, off = dash
    acc, drawing, seg = 0.0, True, [pts[0]]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        s = 0.0
        while s < L:
            left = (on if drawing else off) - acc
            step = min(left, L - s)
            s += step
            acc += step
            p = (x0 + (x1 - x0) * s / L, y0 + (y1 - y0) * s / L)
            if drawing:
                seg.append(p)
            if acc >= (on if drawing else off) - 1e-6:
                if drawing and len(seg) > 1:
                    d.line(seg, fill=c, width=width)
                drawing, acc, seg = not drawing, 0.0, [p]
    if drawing and len(seg) > 1:
        d.line(seg, fill=c, width=width)


def partial(pts, g):
    """The first fraction g of a polyline."""
    if g >= 1:
        return pts
    n = (len(pts) - 1) * max(g, 0)
    i = int(n)
    if i >= len(pts) - 1:
        return pts
    f = n - i
    (x0, y0), (x1, y1) = pts[i], pts[i + 1]
    return pts[:i + 1] + [(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f)]


def wrap(s, size=46, width=W - 120):
    """The subtitle as one row, or two rows split at the 。 or 、 nearest the middle when one is too wide."""
    f = font(size)
    if f.getlength(s) <= width:
        return [s]
    cuts = [i + 1 for i, c in enumerate(s[:-1]) if c in "。、"]
    i = min(cuts, key=lambda i: (s[i - 1] != "。", abs(f.getlength(s[:i]) - f.getlength(s[i:]))))
    if max(f.getlength(s[:i]), f.getlength(s[i:])) > width:
        i = min(cuts, key=lambda i: abs(f.getlength(s[:i]) - f.getlength(s[i:])))
    return [s[:i], s[i:]]


# ---------------------------------------------------------------- the photos
class Photo:
    def __init__(self, spec):
        sys.path.insert(0, str(REPO / "packages" / "pipeline"))
        from photos import photo_store
        self.spec = spec
        self.im = Image.open(photo_store.path(spec["ref"])).convert("RGB")
        assert self.im.width == 1920 and self.im.height >= 1080, self.im.size

    def frame(self, u):
        """Cover the screen and move in slowly, 1.00 -> 1.07, from focus to `to` (fractions of the photo)."""
        u = ease(u)
        zoom = 1.0 + 0.07 * u
        s = max(W / self.im.width, H / self.im.height) * zoom        # screen px per photo px
        fx = (self.spec["focus"][0] * (1 - u) + self.spec["to"][0] * u) * self.im.width
        fy = (self.spec["focus"][1] * (1 - u) + self.spec["to"][1] * u) * self.im.height
        hw, hh = W / 2 / s, H / 2 / s
        fx = min(max(fx, hw), self.im.width - hw)
        fy = min(max(fy, hh), self.im.height - hh)
        return crop_resize(self.im, (fx - hw, fy - hh, fx + hw, fy + hh), resample=Image.BICUBIC)


# ---------------------------------------------------------------- timing from the voice
def onsets(lines, wav):
    """For each line, the times speech starts again after each pause of 0.1 s or more (the first is the line's own)."""
    with wave.open(str(wav)) as w:
        rate = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
    hop = rate // 100
    n = len(a) // hop
    e = np.sqrt((a[: n * hop].reshape(n, hop) ** 2).mean(1))
    out = []
    for l in lines:
        i0, i1 = int(l["start"] * 100), int((l["start"] + l["dur"]) * 100)
        quiet = e[i0:i1] < 150
        res, st = [], None
        for k, q in enumerate(quiet):
            if q and st is None:
                st = k
            if not q and st is not None:
                if k - st >= 10:
                    res.append(l["start"] + k / 100)
                st = None
        if not res or res[0] > l["start"] + 0.3:
            res.insert(0, l["start"])
        out.append(res)
    return out


# ---------------------------------------------------------------- the chapter
class Chapter:
    def __init__(self):
        self.dists = check_numbers()
        self.tl = json.loads(LINES.read_text())
        self.lines = self.tl["lines"]
        assert len(self.lines) == 8, len(self.lines)
        with wave.open(str(VOICE)) as w:
            self.total = w.getnframes() / w.getframerate()
        on = onsets(self.lines, VOICE)
        for i, n in ((1, 3), (2, 5), (3, 2), (4, 3), (5, 8), (7, 3)):   # pauses the times below rely on
            assert len(on[i]) == n, (i, on[i])
        self.lights = Lights()
        self.photos = [Photo(p) for p in PHOTOS]
        L = self.lines
        # the panel
        self.t_panel = on[1][0]
        self.t_seven = on[1][2]
        # the four ends: the pull-out and the dots on 東西南北, then a photo per name
        self.t_out0, self.t_out1 = L[1]["start"] + L[1]["dur"] - 0.2, on[2][0] + 1.0
        self.t_dots = [on[2][0] + 0.25 + 0.38 * i for i in range(4)]
        names = on[2][1:5]                                # 択捉島, 南鳥島, 沖ノ鳥島, 与那国島
        self.photo_t = [n - 0.15 for n in names] + [L[3]["start"] - 0.25]
        # the circle
        self.t_labels = self.photo_t[-1]
        self.t_draw0 = on[3][1]
        self.t_draw1 = self.t_draw0 + 1.9
        self.t_touch = {}
        for k, e in ENDS.items():
            self.t_touch[k] = self.t_draw0 + (self.t_draw1 - self.t_draw0) * bearing(CENTRE, e["ll"]) / (2 * math.pi)
        self.t_pin = on[4][0] + 0.15
        self.t_lit = self.t_pin + 0.45                    # slot 1 lights as the pin lands
        self.t_izu = on[4][1]
        self.t_sea = on[4][2]
        t_in, t_back = self.t_izu - 0.25, L[5]["start"] - 0.3
        self.keys = [(self.t_out0, JAPAN), (self.t_out1, WIDE), (t_in, WIDE), (t_in + 1.0, IZU_CAM),
                     (t_back, IZU_CAM), (t_back + 1.0, WIDE)]
        self.t_back = t_back
        self.t_radius = max(on[5][0] + 0.1, t_back + 1.0)
        self.t_km = on[5][1]
        self.t_named = {"etorofu": on[5][3], "minamitori": on[5][4], "yonaguni": on[5][5]}
        self.t_three = on[5][6]
        self.t_okino = L[6]["start"] + 0.15
        self.t_inside = on[6][1] if len(on[6]) > 1 else L[6]["start"] + 2.3
        self.t_final_centre = on[7][1]
        self.t_final_sea = on[7][2]

    # the camera: hold on Japan, pull out to the whole circle on 「東西南北の端は」, in to 伊豆諸島 on its name, out again
    def camera(self, t):
        keys = self.keys
        if t <= keys[0][0]:
            return keys[0][1]
        for (t0, a), (t1, b) in zip(keys, keys[1:]):
            if t <= t1:
                return fly(a, b, (t - t0) / (t1 - t0)) if a is not b else a
        return keys[-1][1]

    def scene(self, t):
        """('map', None) or ('photo', index)."""
        if self.photo_t[0] <= t < self.photo_t[4]:
            i = max(i for i in range(4) if self.photo_t[i] <= t)
            return "photo", i
        return "map", None

    def frame(self, t) -> Image.Image:
        kind, i = self.scene(t)
        if kind == "photo":
            t0, t1 = self.photo_t[i], self.photo_t[i + 1]
            img = self.photos[i].frame((t - t0) / (t1 - t0 + 0.3)).convert("RGBA")
            credit = PHOTOS[i]["credit"]
        else:
            img = self.lights.render(self.camera(t)).convert("RGBA")
            credit = CREDIT_MAP
        hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(hud)
        if kind == "photo":
            self.photo_marks(d, t, i)
        else:
            self.map_marks(d, t, self.camera(t))
        self.panel(d, t, dim=0.55 if kind == "photo" else 1.0)
        for l in self.lines:
            if l["start"] <= t <= l["start"] + l["dur"]:
                for k, row in enumerate(reversed(wrap(l["text"]))):
                    text(d, (W / 2, 1006 - 60 * k), row, 46, anchor="ms", stroke=6)
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        f = font(15, True)
        size = 15 if f.getlength(credit) < W - 40 else int(15 * (W - 40) / f.getlength(credit))
        text(d, (W / 2, H - 9), credit, size, fill=(160, 172, 196), anchor="ms", bold=True)
        img.alpha_composite(hud)
        return img.convert("RGB")

    def photo_marks(self, d, t, i):
        spec = PHOTOS[i]
        e = ENDS[spec["key"]]
        a = ramp(t, self.photo_t[i] + 0.1, 0.25)
        x, y = 70, 70
        text(d, (x, y), e["side"], 44, fill=WHITE, alpha=a, stroke=7)
        text(d, (x, y + 58), e["name"], 92, fill=WHITE, alpha=a, stroke=9)
        if spec["note"]:
            text(d, (x + 4, y + 196), spec["note"], 36, fill=WHITE, alpha=a, stroke=6, bold=True)

    def map_marks(self, d, t, cam):
        if t < self.t_dots[0]:
            return
        # the circle, drawn clockwise from north
        g = (t - self.t_draw0) / (self.t_draw1 - self.t_draw0)
        ring = [cam.xy(*p) for p in circle_points(*CENTRE, RADIUS_KM)]
        if g > 0:
            pts = partial(ring, ease(g) if g < 1 else 1)
            polyline(d, pts, (22, 22, 29), 0.9, 11)
            polyline(d, pts, YELLOW, 1.0, 6)
        cx, cy = cam.xy(*CENTRE)
        # radii to the three ends that fix the circle, each on its name
        a_rad = ramp(t, self.t_radius, 0.3)
        for k, t0 in self.t_named.items():
            first = self.t_radius if k == "etorofu" else t0
            gr = ease((t - first) / 0.8)
            if gr > 0:
                pts = partial([cam.xy(*p) for p in geodesic(CENTRE, ENDS[k]["ll"])], gr)
                polyline(d, pts, (22, 22, 29), 0.8, 8, dash=(16, 10))
                polyline(d, pts, YELLOW, 1.0, 4, dash=(16, 10))
        if a_rad > 0:
            mid = geodesic(CENTRE, ENDS["etorofu"]["ll"])[30]
            mx, my = cam.xy(*mid)
            text(d, (mx + 22, my + 6), "半径 約1,740 km", 40, fill=YELLOW, alpha=ramp(t, self.t_km, 0.3), stroke=7)
        # 沖ノ鳥島: the line stops short of the circle; the rest of the way to the circle is left faint
        go = ease((t - self.t_okino) / 0.8)
        if go > 0:
            e = ENDS["okinotori"]["ll"]
            full = self.dists["okinotori"]
            ext = RADIUS_KM / full
            line = [cam.xy(*p) for p in geodesic(CENTRE, e)]
            rest = [cam.xy(*p) for p in geodesic(e, geodesic(CENTRE, e, n=1, extend=ext)[-1])]
            polyline(d, partial(line, go), (22, 22, 29), 0.8, 8, dash=(16, 10))
            polyline(d, partial(line, go), WHITE, 1.0, 4, dash=(16, 10))
            gr = ease((t - self.t_inside) / 0.7)
            if gr > 0:
                polyline(d, partial(rest, gr), GREY, 0.8, 3, dash=(6, 10))
            mx, my = cam.xy(*geodesic(CENTRE, e)[34])
            text(d, (mx - 22, my), "約1,310 km", 38, fill=WHITE, alpha=ramp(t, self.t_okino + 0.6, 0.3),
                 anchor="rm", stroke=7)
        # the four ends
        for n, (k, e) in enumerate(ENDS.items()):
            t0 = self.t_dots[n]
            a = ramp(t, t0, 0.2)
            if a <= 0:
                continue
            x, y = cam.xy(*e["ll"])
            lit = e["on"] and t >= self.t_touch[k]
            pop = bump(t, t0, 0.35)
            if lit:
                # a ring bursts where the circle touches; it pulses again on its name and on 「3つの端」
                for tb in (self.t_touch[k], self.t_named.get(k, -9), self.t_three):
                    u = (t - tb) / 0.7
                    if 0 < u < 1:
                        rr = 14 + 46 * u
                        d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=WHITE + (int(255 * (1 - u)),), width=5)
                glow = 1 + 0.35 * bump(t, self.t_named.get(k, -9), 0.5) + 0.35 * bump(t, self.t_three, 0.5)
                r = 13 * glow
                d.ellipse((x - r - 8, y - r - 8, x + r + 8, y + r + 8), fill=(255, 255, 255, 60))
                d.ellipse((x - r, y - r, x + r, y + r), fill=WHITE + (255,), outline=(22, 22, 29, 255), width=3)
            else:
                r = 11 * (1 + 0.5 * pop)
                hi = bump(t, self.t_okino, 0.6) if k == "okinotori" else 0
                col = WHITE if t < self.t_draw0 else GREY
                d.ellipse((x - r, y - r, x + r, y + r), fill=(22, 22, 29, int(255 * a)),
                          outline=tuple(col) + (int(255 * a),), width=4)
                if hi > 0:
                    rr = r + 10 + 18 * hi
                    d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=WHITE + (int(220 * hi),), width=4)
            # the names, once the photos have shown them
            b = ramp(t, self.t_labels, 0.3)
            if b > 0:
                lab = {"etorofu": (24, -6, "la"), "minamitori": (24, -6, "la"), "okinotori": (24, -6, "la"),
                       "yonaguni": (-24, -6, "ra")}[k]
                colour = GREY if (not e["on"] and t >= self.t_draw0) else WHITE
                text(d, (x + lab[0], y + lab[1] - 20), e["name"], 38, fill=colour, alpha=b, anchor=lab[2], stroke=7)
                text(d, (x + lab[0], y + lab[1] + 24), e["side"], 26, fill=colour, alpha=b, anchor=lab[2],
                     bold=True, stroke=5)
        # 伊豆諸島, named on its words
        a = ramp(t, self.t_izu, 0.3) * (1 - ramp(t, self.t_back - 0.3, 0.3))     # only while the camera is close
        if a > 0:
            n0, s0, lo = IZU
            (x, y0), (_, y1) = cam.xy(n0, lo), cam.xy(s0, lo)
            y1 = y0 + (y1 - y0) * ease((t - self.t_izu) / 0.5)
            for wdt, col in ((8, (22, 22, 29)), (4, WHITE)):
                c = tuple(col) + (int(255 * a),)
                d.line([(x - 14, y0), (x, y0), (x, y1), (x - 14, y1)], fill=c, width=wdt, joint="curve")
            text(d, (x + 20, (y0 + y1) / 2), "伊豆諸島", 40, fill=WHITE, alpha=a, anchor="lm", stroke=6)
            for name, ll in IZU_SOUTH:
                ix, iy = cam.xy(*ll)
                d.ellipse((ix - 7, iy - 7, ix + 7, iy + 7), fill=WHITE + (int(255 * a),), outline=(22, 22, 29, int(255 * a)),
                          width=2)
                text(d, (ix + 14, iy), name, 26, fill=WHITE, alpha=a, anchor="lm", bold=True, stroke=5)
        # the centre: a pin drops on 「円の中心は」
        if t >= self.t_pin:
            u = min((t - self.t_pin) / 0.45, 1)
            fall = (1 - ease(u)) * 140 - 10 * math.sin(math.pi * min(max((t - self.t_pin - 0.45) / 0.2, 0), 1))
            r = 24 * (1 + 0.2 * bump(t, self.t_final_centre, 0.5))
            pin(d, cx, cy - fall, r=r, alpha=ramp(t, self.t_pin, 0.15))
            s = 1 + 0.15 * bump(t, self.t_final_sea, 0.5)
            text(d, (cx + 34, cy + 8), "海の上", int(54 * s), fill=YELLOW, alpha=ramp(t, self.t_sea, 0.3),
                 anchor="lm", stroke=8)

    def panel(self, d, t, dim=1.0):
        """Top right, fixed, the sizes and colours of STYLE.md 「右上の札の寸法」 (as ch09/render.py's panel()).

        This chapter introduces it: it fades in on 「右上の札は」 with its edge flashing once, the seven slots pulse in
        turn on 「全部で7つ」, and slot 1 「端の円」 lights (0.4 s, one 1.3x bounce) as the centre pin lands."""
        a = ramp(t, self.t_panel, 0.4) * dim
        if a <= 0:
            return
        x0, y0, x1 = 1594, 34, 1886
        row = 41
        y1 = y0 + 70 + row * 7 + 6
        hi = bump(t, self.t_panel + 0.2, 0.8)
        d.rounded_rectangle((x0, y0, x1, y1), radius=16, fill=(22, 22, 29, int(175 * a)),
                            outline=(255, 255, 255, int(255 * a * hi)) if hi > 0 else None, width=4)
        lit_u = ease((t - self.t_lit) / 0.4)                 # 0 -> 1: slot 1 lighting
        lit = 1 if t >= self.t_lit else 0
        text(d, (x0 + 20, y0 + 52), "測り方", 36, alpha=a, anchor="ls")
        text(d, (x1 - 20, y0 + 54), f"{lit}/7", 44, fill=YELLOW, alpha=a, anchor="rs")
        for k, name in enumerate(PANEL_NAMES):
            cy = y0 + 70 + row * k + row / 2
            cx = x0 + 34
            u = lit_u if k < K_CHAPTER else 0.0
            p = bump(t, self.t_seven + 0.12 * k, 0.4) * 0.3 + (bump(t, self.t_lit, 0.4) * 0.3 if k < K_CHAPTER else 0)
            r = 12 * (1 + p)
            fill = tuple(int(0 + (YELLOW[c] - 0) * u) for c in range(3)) + (int(a * (120 + 135 * u)),)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill, outline=YELLOW + (int(255 * a * (1 - u)),),
                      width=3)
            if u > 0:
                d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(22, 22, 29, int(255 * a * u)), width=2)
            num = tuple(int(YELLOW[c] + ((22, 22, 29)[c] - YELLOW[c]) * u) for c in range(3))
            text(d, (cx, cy + 1), str(k + 1), 17, fill=num, alpha=a, anchor="mm", bold=True)
            col = tuple(int((150, 158, 176)[c] + (255 - (150, 158, 176)[c]) * u) for c in range(3))
            text(d, (cx + 26, cy), name, 28, fill=col, alpha=a, anchor="lm", bold=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    args = ap.parse_args()
    ch = Chapter()
    n = int(round(ch.total * FPS))
    if args.stills:
        ts = np.arange(0.25, ch.total, args.stills)
        cols = 5
        sheet = Image.new("RGB", (cols * 384, math.ceil(len(ts) / cols) * 216))
        dr = ImageDraw.Draw(sheet)
        for k, t in enumerate(ts):
            sheet.paste(ch.frame(t).resize((384, 216), Image.LANCZOS), ((k % cols) * 384, (k // cols) * 216))
            dr.text(((k % cols) * 384 + 6, (k // cols) * 216 + 4), f"{t:.1f}", fill=(0, 255, 0), font=font(20))
        (HERE / "out").mkdir(exist_ok=True)
        sheet.save(HERE / "out" / "stills.jpg", quality=88)
        print(HERE / "out" / "stills.jpg")
        return
    out = HERE / "candidates"
    out.mkdir(exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(VOICE), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-shortest", str(out / "ch01.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(ch.frame(i / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    print(out / "ch01.mp4", n / FPS)


if __name__ == "__main__":
    main()
