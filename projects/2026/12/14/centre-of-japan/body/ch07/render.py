"""Chapter 7, the circle that holds half of Japan's people (半分の円), drawn frame by frame and timed to the narration.

    python render.py              # candidates/ch07.mp4 (1920x1080, 30 fps, H.264 crf 18 + MP3 192k)
    python render.py --stills 2.5 # out/stills.jpg, a contact sheet every 2.5 s

Scenes (times come from out/ch07/lines.json; word times inside a line are estimated from the kana):
  A map    a grey circle is placed here and there on the lights, its radius (computed live from the census) on it;
           it stops at Tokyo, Nagoya and Osaka stations, then slides to Saku, shrinks and turns yellow (7/7 lights)
  B chart  the radius needed at Saku, Nagoya, Tokyo and Osaka, bars from 0; the 75 km between Saku and Tokyo
  C map    prefectures coloured by the share of their people inside the circle (legend first)
  D map    the 10, 25, 50, 75 and 90 % circles; their centres walk Shinjuku, Shinagawa, Saku, Maibara, the Wakasa sea
  E photo  Sakudaira station, then Asama from the Hokuriku Shinkansen (an image, the spot is not known)
  F figure 50 Hz and 60 Hz waves side by side; 東京 ドイツ製 50Hz / 大阪 アメリカ製 60Hz
  G map    back to Saku, in close: the frequency changes near Karuizawa
Copied from ../../opening/compose.py: the lights, the camera, pins, circles on the sphere (no import across folders).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
REPO = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
PARQUET = REPO / "tmp" / ".cache" / "estat-census-mesh-2020" / "T001100.parquet"
VOICE = PROJECT / "body" / "out" / "ch07" / "voice.wav"
LINES = PROJECT / "body" / "out" / "ch07" / "lines.json"
LIGHTS = PROJECT / "opening" / "out" / "lights_base.png"
SMALLEST = PROJECT / "trial" / "smallest_circle_census2020.json"

W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
YELLOW, CYAN, RED, WHITE = (255, 238, 84), (120, 214, 255), (255, 70, 60), (255, 255, 255)
GREY = (150, 156, 170)
SEARCH = (205, 212, 226)            # the circle while it is still being placed (not yet a centre)
HZ50, HZ60 = (160, 170, 255), (120, 225, 150)
INK = (22, 22, 29)
R_KM = 6371.0

POP_CREDIT = "人口: 政府統計の総合窓口(e-Stat)、令和2年国勢調査 1kmメッシュ (総務省統計局) を加工して作成"
SAKU_REF = "commons:Sakudaira_Station_-_2023_Dec_30_various.jpeg"
ASAMA_REF = "commons:北陸新幹線からの浅間山_-_panoramio.jpg"
SAKU_CREDIT = "写真: Nesnad「Sakudaira Station - 2023 Dec 30 various」/ Wikimedia Commons (CC BY 4.0)、切り抜き"
ASAMA_CREDIT = "写真: くろふね「北陸新幹線からの浅間山」/ Wikimedia Commons (CC BY 3.0)、切り抜き"

# the lights base (../../opening/out/lights_base.png)
BASE_LON, BASE_LAT_MAX = 121.5, 46.8
BASE_K = 200.0
COS0 = math.cos(math.radians(36.0))

TOKYO = (35.6812, 139.7671)
NAGOYA = (35.1709, 136.8815)
OSAKA = (34.7025, 135.4959)
KARUIZAWA = (36.3429, 138.6353)      # 軽井沢駅
PANEL_NAMES = ["端の円", "陸の重心", "人口の重心", "集まる場所", "半分ずつ", "全員の円", "半分の円"]
EARLIER = [(32.0412, 138.5193), (37.3449, 137.5292), (35.5677, 137.0557), (35.5349, 137.7794),
           (35.4292, 138.2438), (30.6527, 138.5063)]
# where each earlier pin's name goes, relative to the pin point (pins 3, 4, 5 are close together)
EARLIER_LABEL = [(16, 6, "la"), (16, -10, "ls"), (-14, 8, "ra"), (0, 14, "ma"), (12, 40, "la"), (16, 6, "la")]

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


def bump(t, a, d=0.35):
    """0 -> 1 -> 0 once, for the one thing to look at."""
    u = (t - a) / d
    return math.sin(math.pi * u) if 0 < u < 1 else 0.0


def text(d, xy, s, size, fill=WHITE, anchor="la", bold=False, alpha=1.0, stroke=0):
    if alpha <= 0.01:
        return
    d.text(xy, s, font=font(size, bold), fill=tuple(fill[:3]) + (int(255 * alpha),), anchor=anchor,
           stroke_width=stroke, stroke_fill=INK + (int(230 * alpha),) if stroke else None)


def rgba(c, a):
    return tuple(c[:3]) + (int(255 * max(0.0, min(1.0, a))),)


# ---------------------------------------------------------------- data
def unit(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], axis=-1)


class Census:
    def __init__(self):
        import duckdb
        rows = duckdb.sql(f"SELECT prefecture, KEY_CODE, CAST(T001100001 AS BIGINT) FROM read_parquet('{PARQUET}')"
                          ).fetchall()
        self.pref = np.array([int(r[0]) for r in rows])
        code = np.array([int(r[1]) for r in rows])
        self.pop = np.array([r[2] for r in rows], dtype=np.float64)
        assert round(self.pop.sum()) == 126_146_099
        self.lat = code // 1_000_000 / 1.5 + code // 1000 % 10 / 12 + code // 10 % 10 / 120 + 1 / 240
        self.lon = code // 10_000 % 100 + 100 + code // 100 % 10 / 8 + code % 10 / 80 + 1 / 160
        self.xyz = unit(self.lat, self.lon)
        self.half = self.pop.sum() / 2
        self._memo: dict = {}

    def dist(self, lat, lon):
        c = unit(np.array(lat), np.array(lon))
        return np.arccos(np.clip(self.xyz @ c, -1, 1)) * R_KM

    def half_radius(self, lat, lon):
        k = (round(lat, 4), round(lon, 4))
        if k not in self._memo:
            d = self.dist(lat, lon)
            o = np.argsort(d)
            i = np.searchsorted(np.cumsum(self.pop[o]), self.half)
            self._memo[k] = float(d[o][i])
        return self._memo[k]

    def pref_share(self, lat, lon, km):
        inside = self.dist(lat, lon) <= km
        return {p: self.pop[(self.pref == p) & inside].sum() / self.pop[self.pref == p].sum() for p in range(1, 48)}


SHARE_CLASSES = [(0.0, 0.0, "0 %"), (1e-9, 0.495, "1〜49 %"), (0.495, 0.895, "50〜89 %"), (0.895, 0.995, "90〜99 %"),
                 (0.995, 1.01, "100 %")]
_ZERO = (77, 77, 84)                 # 0 %: grey, as if left uncoloured
CLASS_COLOURS = [tuple(int(z + (y - z) * f) for z, y in zip(_ZERO, YELLOW)) for f in (0.0, 0.3, 0.55, 0.8, 1.0)]


def share_class(s):
    if s <= 0:
        return 0
    for i, (lo, hi, _) in enumerate(SHARE_CLASSES[1:], 1):
        if lo <= s < hi:
            return i
    return 4


def choropleth(census: Census, share: dict, size) -> Image.Image:
    bw, bh = size
    img = np.zeros((bh, bw, 3), np.uint8)
    img[:] = (22, 22, 29)
    x = ((census.lon - BASE_LON) * COS0 * BASE_K).astype(int)
    y = ((BASE_LAT_MAX - census.lat) * BASE_K).astype(int)
    ok = (x >= 0) & (x < bw - 2) & (y >= 0) & (y < bh - 1)
    cols = np.array([CLASS_COLOURS[share_class(share[p])] for p in range(1, 48)], np.uint8)
    c = cols[census.pref[ok] - 1]
    for dx in (0, 1, 2):
        for dy in (0, 1):
            img[y[ok] + dy, x[ok] + dx] = c
    return Image.fromarray(img).filter(ImageFilter.GaussianBlur(0.6))


# ---------------------------------------------------------------- camera (from compose.py)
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
    def __init__(self, lat, lon, z):
        self.lat, self.lon, self.z = lat, lon, z

    def xy(self, lat, lon):
        return W / 2 + (lon - self.lon) * COS0 * self.z, H / 2 + (self.lat - lat) * self.z

    def key(self):
        return (round(self.lat, 5), round(self.lon, 5), round(self.z, 3))

    def render(self, base: Image.Image, lon0=BASE_LON, lat_max=BASE_LAT_MAX, k=BASE_K) -> Image.Image:
        s = k / self.z
        cx = (self.lon - lon0) * COS0 * k
        cy = (lat_max - self.lat) * k
        return crop_resize(base, (cx - W / 2 * s, cy - H / 2 * s, cx + W / 2 * s, cy + H / 2 * s), fill=(22, 22, 29))


# the close views (Kanto, Saku) get their own lights at 4x the detail, drawn the same way as the opening's base
FINE_LON, FINE_LAT_MAX, FINE_LON_SPAN, FINE_LAT_SPAN, FINE_K = 135.6, 37.6, 5.8, 3.2, 800.0


def fine_lights(census) -> Image.Image:
    cache = HERE / "out" / "lights_fine.png"
    if cache.exists():
        return Image.open(cache).convert("RGB")
    bw, bh = int(FINE_LON_SPAN * COS0 * FINE_K), int(FINE_LAT_SPAN * FINE_K)
    # each 1 km square filled edge to edge (its exact pixel span), so no seams between squares
    x = np.floor((census.lon - 1 / 160 - FINE_LON) * COS0 * FINE_K).astype(int)
    x1 = np.floor((census.lon + 1 / 160 - FINE_LON) * COS0 * FINE_K).astype(int)
    y = np.floor((FINE_LAT_MAX - census.lat - 1 / 240) * FINE_K).astype(int)
    y1 = np.floor((FINE_LAT_MAX - census.lat + 1 / 240) * FINE_K).astype(int)
    ok = (x >= 0) & (x1 < bw) & (y >= 0) & (y1 < bh)
    acc = np.zeros((bh, bw), np.float32)
    for dx in range(int((x1 - x)[ok].max())):
        for dy in range(int((y1 - y)[ok].max())):
            m = ok & (x + dx < x1) & (y + dy < y1)
            acc[y[m] + dy, x[m] + dx] = census.pop[m]
    v = np.log1p(acc) / np.log1p(census.pop.max())
    core = Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    glow = core.filter(ImageFilter.GaussianBlur(10))
    halo = core.filter(ImageFilter.GaussianBlur(40))
    c, g, h = (np.asarray(im, np.float32) / 255 for im in (core, glow, halo))
    rgb = (c[..., None] ** 1.6 * np.array([1.0, 0.95, 0.82], np.float32) * 0.8
           + g[..., None] ** 1.6 * np.array([1.6, 1.0, 0.35], np.float32) * 0.35
           + h[..., None] * np.array([0.9, 0.35, 0.08], np.float32) * 0.35)
    out = Image.fromarray((np.clip(np.array([22 / 255, 22 / 255, 29 / 255], np.float32) + rgb, 0, 1) * 255).astype(np.uint8))
    out.save(cache)
    return out


def fly(a: Camera, b: Camera, u: float) -> Camera:
    u = ease(u)
    z = math.exp(math.log(a.z) * (1 - u) + math.log(b.z) * u)
    w = (1 / z - 1 / a.z) / (1 / b.z - 1 / a.z) if b.z != a.z else u
    return Camera(a.lat + (b.lat - a.lat) * w, a.lon + (b.lon - a.lon) * w, z)


def circle_points(lat0, lon0, km, n=200):
    a = km / R_KM
    la0, lo0 = math.radians(lat0), math.radians(lon0)
    out = []
    for i in range(n + 1):
        b = 2 * math.pi * i / n
        la = math.asin(math.sin(la0) * math.cos(a) + math.cos(la0) * math.sin(a) * math.cos(b))
        lo = lo0 + math.atan2(math.sin(b) * math.sin(a) * math.cos(la0), math.cos(a) - math.sin(la0) * math.sin(la))
        out.append((math.degrees(la), math.degrees(lo)))
    return out


def draw_circle(d, cam, lat, lon, km, colour, alpha, width=6, grow=1.0):
    pts = [cam.xy(la, lo) for la, lo in circle_points(lat, lon, km)]
    n = max(2, int(len(pts) * grow))
    d.line(pts[:n], fill=rgba(INK, alpha * 0.8), width=width + 6, joint="curve")
    d.line(pts[:n], fill=rgba(colour, alpha), width=width, joint="curve")


# ---------------------------------------------------------------- marks
def pin(d, px, py, r=22, fill=YELLOW, alpha=1.0, lift=0.0):
    if alpha <= 0.01:
        return
    py = py - lift
    f, o = rgba(fill, alpha), rgba(INK, alpha)
    cx, cy = px, py - r * 2.1
    d.polygon([(px, py), (cx - r * 0.78, cy + r * 0.6), (cx + r * 0.78, cy + r * 0.6)], fill=f, outline=o, width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=f, outline=o, width=3)
    d.polygon([(px, py - 4), (cx - r * 0.7, cy + r * 0.55), (cx + r * 0.7, cy + r * 0.55)], fill=f)


def tokyo_pin(d, x, y, alpha=1.0, r=18, label=True, below=False):
    if alpha <= 0.01:
        return
    pin(d, x, y, r=r, fill=WHITE, alpha=alpha)
    k = r * 1.25
    cy = y - r * 2.1
    for col, w in ((INK, 13), (RED, 8)):
        for s in (-1, 1):
            d.line([(x - k, cy - s * k), (x + k, cy + s * k)], fill=rgba(col, alpha), width=w)
    if label and below:
        text(d, (x + 8, y + 6), "東京駅", 30, alpha=alpha, stroke=5, anchor="la")
    elif label:
        text(d, (x + r + 10, cy + 4), "東京駅", 30, alpha=alpha, stroke=5, anchor="lm")


def earlier_pins(d, cam, alpha):
    if alpha <= 0.01:
        return
    for i, (la, lo) in enumerate(EARLIER):
        x, y = cam.xy(la, lo)
        if not (-40 < x < W + 40 and 0 < y < 880):
            continue
        pin(d, x, y, r=11, alpha=alpha * 0.9)
        ox, oy, an = EARLIER_LABEL[i]
        text(d, (x + ox, y + oy), PANEL_NAMES[i], 21, fill=YELLOW, bold=True, alpha=alpha * 0.9, stroke=4, anchor=an)


def dot(d, x, y, r, colour, alpha):
    d.ellipse((x - r, y - r, x + r, y + r), fill=rgba(colour, alpha), outline=rgba(INK, alpha), width=3)


def wrap(s, size, maxw=1800):
    """Break a subtitle at its commas into as few lines as fit, keeping the lines even."""
    f = font(size)
    if f.getlength(s) <= maxw:
        return [s]
    cuts = [i + 1 for i, ch in enumerate(s) if ch in "、。" and i + 1 < len(s)]
    best = None
    for n in (2, 3):
        import itertools
        for comb in itertools.combinations(cuts, n - 1):
            parts = [s[a:b] for a, b in zip((0,) + comb, comb + (len(s),))]
            widest = max(f.getlength(p) for p in parts)
            if widest <= maxw and (best is None or (len(parts), widest) < (len(best), max(f.getlength(p) for p in best))):
                best = parts
        if best:
            return best
    return [s]


# ---------------------------------------------------------------- the chapter
class Chapter:
    def __init__(self):
        self.L = json.loads(LINES.read_text())["lines"]
        self.total = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(VOICE)]))
        self.census = Census()
        self.lights = Image.open(LIGHTS).convert("RGB")
        (HERE / "out").mkdir(exist_ok=True)
        self.fine = fine_lights(self.census)
        # the fine lights fade out towards their own edges, so their frame never shows as the camera moves
        fw, fh = self.fine.size
        e = 400
        ramp_x = np.clip(np.minimum(np.arange(fw), fw - 1 - np.arange(fw)) / e, 0, 1)
        ramp_y = np.clip(np.minimum(np.arange(fh), fh - 1 - np.arange(fh)) / e, 0, 1)
        self.fine_mask = Image.fromarray((np.outer(ramp_y, ramp_x) * 255).astype(np.uint8))
        circles = json.loads(SMALLEST.read_text())["circles"]
        self.rings = [(c["share"], c["centre_lat"], c["centre_lon"], c["radius_km"]) for c in circles]
        self.saku = next((la, lo) for s, la, lo, _ in self.rings if s == 0.5)
        self.saku_r = next(r for s, _, _, r in self.rings if s == 0.5)
        self.share = self.census.pref_share(*self.saku, self.saku_r)
        self.choro = choropleth(self.census, self.share, self.lights.size)
        self.sub = [(l["start"], l["start"] + l["dur"], wrap(l["text"], 46)) for l in self.L]
        self._map_cache: dict = {}
        self._photos: dict = {}
        self.times()

    # word times, estimated inside a line from the share of kana before the word (a pause counts as 3)
    def at(self, i, word):
        k = re.sub(r"['/_]", "", self.L[i]["kana"])
        j = k.find(word)
        assert j >= 0, (i, word, k)
        wt = lambda s: sum(3 if ch in "、。" else 1 for ch in s)
        return self.L[i]["start"] + self.L[i]["dur"] * wt(k[:j]) / wt(k)

    def end(self, i):
        return self.L[i]["start"] + self.L[i]["dur"]

    def times(self):
        at, L = self.at, self.L
        self.t_tokyo = at(1, "トオキョオエキオ")
        self.t_273 = at(1, "ニヒャク")
        self.t_nagoya = at(2, "ナゴヤエキ")
        self.t_259 = at(2, "ニヒャク")
        self.t_osaka = at(2, "オオサカエキ")
        self.t_381 = at(2, "サンビャク")
        self.t_saku = at(3, "サクシ")
        self.t_198 = at(3, "ヒャク")
        # scene cuts
        self.cut_chart = at(3, "トオキョオエキオ") - 0.3
        self.t_75 = at(3, "ナナジュウ")
        self.cut_choro = L[4]["start"] - 0.25
        self.t_lab = {"東京都": at(4, "トオキョオモ"), "愛知県": at(4, "ナゴヤモ"), "新潟県": at(4, "ニイガタモ"),
                      "石川県": at(4, "カナザワモ"), "大阪府": at(4, "オオサカト"), "京都府": at(4, "キョオトワ")}
        self.t_kansai_c = at(5, "カンサイ")
        self.cut_rings = L[6]["start"] - 0.25
        self.t_ring = [at(7, "ジュウブンノイチ"), at(7, "ヨンブンノイチ"), at(8, "サクシ"), at(9, "ヨンブンノサン"),
                       at(9, "ジュウブンノキュウ")]
        self.t_west = at(10, "ニシエ")
        self.t_kansai = at(10, "カンサイ")
        self.cut_photo1 = L[11]["start"] - 0.25
        self.cut_photo2 = L[12]["start"] - 0.25
        self.t_hz = at(12, "ゴジュウヘルツ")
        self.cut_waves = L[13]["start"] - 0.25
        self.t_de = at(13, "トオキョオワ")
        self.t_us = at(13, "オオサカワ")
        self.cut_end = L[14]["start"] - 0.25
        self.t_switch = at(14, "キリカワル")
        # the roaming circle: (time it arrives, place), moving with a stop at each
        self.roam = [(1.4, (38.26, 140.88)), (2.9, (37.91, 139.06)), (4.3, (36.58, 136.65)),
                     (5.8, (35.00, 135.76)), (7.1, (34.97, 138.38)), (self.t_tokyo, TOKYO),
                     (self.t_nagoya - 1.1, TOKYO), (self.t_nagoya, NAGOYA), (self.t_osaka - 1.1, NAGOYA),
                     (self.t_osaka, OSAKA), (L[3]["start"], OSAKA), (self.t_saku, self.saku)]

    # ------------------------------------------------ the frame
    def frame(self, t) -> Image.Image:
        if t < self.cut_chart:
            img, credit = self.scene_search(t)
        elif t < self.cut_choro:
            img, credit = self.scene_chart(t)
        elif t < self.cut_rings:
            img, credit = self.scene_choro(t)
        elif t < self.cut_photo1:
            img, credit = self.scene_rings(t)
        elif t < self.cut_waves:
            img, credit = self.scene_photos(t)
        elif t < self.cut_end:
            img, credit = self.scene_waves(t)
        else:
            img, credit = self.scene_end(t)
        img = img.convert("RGBA")
        hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(hud)
        photo = self.cut_photo1 <= t < self.cut_waves
        self.panel(d, t, 0.55 if photo else 1.0)
        for a, b, parts in self.sub:
            if a - 0.05 <= t <= b + 0.2:
                for k, p in enumerate(reversed(parts)):
                    text(d, (W / 2, 1006 - k * 58), p, 46, anchor="ms", stroke=6)
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        if credit:
            f = font(15, True)
            size = 15 if f.getlength(credit) < W - 40 else int(15 * (W - 40) / f.getlength(credit))
            text(d, (W / 2, H - 9), credit, size, fill=(160, 172, 196), anchor="ms", bold=True)
        img.alpha_composite(hud)
        return img.convert("RGB")

    def map_image(self, cam: Camera, base="lights"):
        k = (base,) + cam.key()
        if k not in self._map_cache:
            if len(self._map_cache) > 6:
                self._map_cache.clear()
            if base == "lights":
                m = cam.render(self.lights)
                f = ease((cam.z - 160) / 120)          # the fine lights take over as the camera comes in
                if f > 0:
                    fine = cam.render(self.fine, FINE_LON, FINE_LAT_MAX, FINE_K)
                    mask = cam.render(self.fine_mask.convert("RGB"), FINE_LON, FINE_LAT_MAX, FINE_K).convert("L")
                    m = Image.composite(fine, m, mask.point(lambda v: int(v * f)))
            else:
                m = cam.render(self.choro)
            self._map_cache[k] = m
        return self._map_cache[k].copy()

    # ------------------------------------------------ the panel: 測り方 k/7, top right, never moves
    def panel(self, d, t, alpha):
        """STYLE.md 右上の札の寸法 (the same as ch09/render.py panel()); slot 7 lights with the Saku pin."""
        x0, y0, x1, row = 1594, 34, 1886, 41
        t7 = self.t_saku + 0.35
        u7 = ramp(t, t7, 0.4)
        d.rounded_rectangle((x0, y0, x1, y0 + 70 + row * 7 + 6), radius=16, fill=(22, 22, 29, int(175 * alpha)))
        text(d, (x0 + 20, y0 + 52), "測り方", 36, alpha=alpha, anchor="ls")
        text(d, (x1 - 20, y0 + 54), f"{7 if t >= t7 else 6}/7", 44, fill=YELLOW, alpha=alpha, anchor="rs")
        off_name = (150, 158, 176)
        for k, name in enumerate(PANEL_NAMES):
            cy = y0 + 70 + row * k + row / 2
            cx = x0 + 34
            u = 1.0 if k < 6 else u7
            r = 12 * (1 + 0.3 * bump(t, t7, 0.4)) if k == 6 else 12
            fill = tuple(int(c * u) for c in YELLOW) + (int((120 + 135 * u) * alpha),)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill,
                      outline=rgba(INK if u >= 1 else YELLOW, alpha), width=2 if u >= 1 else 3)
            num = tuple(int(YELLOW[i] + ((22, 22, 29)[i] - YELLOW[i]) * u) for i in range(3))
            text(d, (cx, cy + 1), str(k + 1), 17, fill=num, alpha=alpha, anchor="mm", bold=True)
            nc = tuple(int(off_name[i] + (255 - off_name[i]) * u) for i in range(3))
            text(d, (cx + 26, cy), name, 28, fill=nc, alpha=alpha, anchor="lm", bold=True)

    # ------------------------------------------------ A: the search
    CAM_A = Camera(35.45, 137.3, 105.0)

    def roam_at(self, t):
        R = self.roam
        if t <= R[0][0]:
            return R[0][1]
        for (t0, a), (t1, b) in zip(R, R[1:]):
            if t <= t1:
                u = ease((t - t0) / (t1 - t0))
                return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
        return R[-1][1]

    def scene_search(self, t):
        cam = self.CAM_A
        img = self.map_image(cam)
        d = ImageDraw.Draw(img, "RGBA")
        earlier_pins(d, cam, 1.0)
        # Nagoya and Osaka stations: grey dots, named when the circle stops there
        for (la, lo), name, t0 in ((NAGOYA, "名古屋駅", self.t_nagoya), (OSAKA, "大阪駅", self.t_osaka)):
            a = ramp(t, t0 - 0.2, 0.3)
            if a > 0:
                x, y = cam.xy(la, lo)
                dot(d, x, y, 9, GREY, a)
                text(d, (x - 10, y + 10), name, 30, alpha=a, stroke=5, anchor="ra")
        x, y = cam.xy(*TOKYO)
        tokyo_pin(d, x, y)
        a = ramp(t, 1.0, 0.5)
        if a <= 0:
            return img, POP_CREDIT
        la, lo = self.roam_at(t)
        km = self.census.half_radius(la, lo)
        yel = ramp(t, self.t_saku, 0.5)
        col = tuple(int(SEARCH[i] + (YELLOW[i] - SEARCH[i]) * yel) for i in range(3))
        draw_circle(d, cam, la, lo, km, col, a, width=6)
        cx, cy = cam.xy(la, lo)
        if yel > 0:
            fall = (1 - ease((t - self.t_saku) / 0.45)) * 120
            pin(d, cx, cy, r=24, alpha=ramp(t, self.t_saku, 0.15), lift=fall)
            text(d, (cx + 30, cy - 40), "長野県佐久市", 40, fill=YELLOW, alpha=ramp(t, self.t_saku + 0.2, 0.3), stroke=6,
                 anchor="ls")
        else:
            d.line([(cx - 12, cy), (cx + 12, cy)], fill=rgba(col, a), width=4)
            d.line([(cx, cy - 12), (cx, cy + 12)], fill=rgba(col, a), width=4)
        # the radius, read on the words
        pop = 0.0
        for t0 in (self.t_273, self.t_259, self.t_381, self.t_198):
            pop = max(pop, bump(t, t0, 0.4))
        size = int(48 * (1 + 0.3 * pop))
        text(d, (cx, cy + 22), f"半径 {km:.0f} km", size, fill=col, alpha=a, anchor="ma", stroke=7)
        if t < self.t_tokyo - 0.2:
            text(d, (cx, cy - 30), "日本人の半分", 34, fill=col, alpha=a * (1 - ramp(t, 5.0, 0.4)),
                 anchor="ms", stroke=6)
        return img, POP_CREDIT

    # ------------------------------------------------ B: the bars
    def scene_chart(self, t):
        img = Image.new("RGB", (W, H), (22, 22, 29))
        d = ImageDraw.Draw(img, "RGBA")
        t0 = self.cut_chart
        text(d, (120, 120), "日本人の半分を入れる円の半径", 56, stroke=0, alpha=ramp(t, t0, 0.3))
        x0, k = 430, 3.0               # 0 km at x0, 3 px per km
        rows = [("佐久市が中心", self.saku_r, YELLOW), ("名古屋駅が中心", 258.7, GREY), ("東京駅が中心", 273.3, WHITE),
                ("大阪駅が中心", 381.2, GREY)]
        ys = [330, 470, 610, 750]
        axis_a = ramp(t, t0, 0.3)
        for km in (0, 100, 200, 300, 400):
            x = x0 + km * k
            d.line([(x, 280), (x, 830)], fill=rgba((70, 70, 77), axis_a), width=2)
            text(d, (x, 870), f"{km}", 28, fill=GREY, alpha=axis_a, anchor="ma", bold=True)
        text(d, (x0 + 400 * k + 30, 870), "km", 28, fill=GREY, alpha=axis_a, bold=True)
        d.line([(x0, 280), (x0, 830)], fill=rgba((200, 205, 220), axis_a), width=4)
        for i, ((name, km, col), y) in enumerate(zip(rows, ys)):
            g = ease((t - t0 - 0.2 - 0.15 * i) / 0.8)
            text(d, (x0 - 24, y), name, 40, fill=col, alpha=ramp(t, t0 + 0.15 * i, 0.3), anchor="rm")
            if g > 0:
                d.rectangle((x0, y - 42, x0 + km * k * g, y + 42), fill=rgba(col, 1.0))
                text(d, (x0 + km * k * g + 20, y), f"{km:.0f} km", 44, fill=col, alpha=ramp(t, t0 + 0.8 + 0.15 * i, 0.3),
                     anchor="lm")
        # the 75 km between Saku and Tokyo
        a = ramp(t, self.t_75 - 0.3, 0.4)
        if a > 0:
            xa, xb, yb = x0 + self.saku_r * k, x0 + 273.3 * k, 610 - 62
            d.line([(xa, 330 + 44), (xa, yb + 12)], fill=rgba(YELLOW, a), width=4)
            d.line([(xa, yb), (xb, yb)], fill=rgba(YELLOW, a), width=6)
            for xx in (xa, xb):
                d.line([(xx, yb - 12), (xx, yb + 12)], fill=rgba(YELLOW, a), width=6)
            s = 1 + 0.2 * bump(t, self.t_75, 0.4)
            text(d, (xb + 30, yb - 6), "75 km 小さい", int(46 * s), fill=YELLOW, alpha=a, anchor="lm", stroke=6)
        return img, POP_CREDIT

    # ------------------------------------------------ C: the prefectures
    CAM_C = Camera(35.45, 137.3, 105.0)
    PREF_LABEL = {"東京都": (13, (35.66, 139.45), (24, 18)), "愛知県": (23, (35.05, 137.15), (0, 40)),
                  "新潟県": (15, (37.65, 138.85), (0, -10)), "石川県": (17, (36.75, 136.70), (-20, -6)),
                  "大阪府": (27, (34.62, 135.48), (-24, 30)), "京都府": (26, (35.30, 135.40), (-30, -26))}

    def scene_choro(self, t):
        t0 = self.cut_choro
        cam = self.CAM_C
        m = ramp(t, t0 + 0.9, 0.6)
        img = self.map_image(cam)
        if m > 0:
            img = Image.blend(img, self.map_image(cam, "choro"), m)
        d = ImageDraw.Draw(img, "RGBA")
        draw_circle(d, cam, *self.saku, self.saku_r, YELLOW, 1.0, width=6)
        earlier_pins(d, cam, 1.0)
        x, y = cam.xy(*self.saku)
        pin(d, x, y, r=22)
        x, y = cam.xy(*TOKYO)
        tokyo_pin(d, x, y, label=False)
        # the legend first
        la = ramp(t, t0, 0.35)
        lx, ly = 56, 44
        d.rounded_rectangle((lx - 16, ly - 14, lx + 470, ly + 300), 14, fill=(22, 22, 29, int(190 * la)))
        text(d, (lx, ly), "県の人のうち、", 30, alpha=la, bold=True)
        text(d, (lx, ly + 38), "円の中に住む人の割合", 30, alpha=la, bold=True)
        for i, (_, _, name) in enumerate(SHARE_CLASSES[::-1]):
            col = CLASS_COLOURS[4 - i]
            yy = ly + 98 + i * 40
            d.rectangle((lx, yy - 14, lx + 54, yy + 14), fill=rgba(col, la), outline=rgba(INK, la), width=2)
            text(d, (lx + 72, yy), name, 28, alpha=la, anchor="lm", bold=True)
        for name, (code, (pla, plo), (ox, oy)) in self.PREF_LABEL.items():
            a = ramp(t, self.t_lab[name], 0.25)
            if a <= 0:
                continue
            px, py = cam.xy(pla, plo)
            s = self.share[code]
            pc = f"{s * 100:.0f} %" if 0 < s < 0.995 else ("100 %" if s >= 0.995 else "0 %")
            sz = 40 * (1 + 0.25 * bump(t, self.t_lab[name], 0.35))
            an = "ra" if ox < 0 else ("la" if ox > 0 else "ma")
            colour = WHITE if s == 0 else YELLOW
            text(d, (px + ox, py + oy), f"{name} {pc}", int(sz), fill=colour, alpha=a, anchor=an, stroke=7)
        a = ramp(t, self.t_kansai_c - 0.1, 0.3)
        if a > 0:
            px, py = cam.xy(34.62, 135.48)
            text(d, (px - 24, py + 84), "関西", 56, fill=WHITE, alpha=a, anchor="ra", stroke=7)
        return img, POP_CREDIT

    # ------------------------------------------------ D: five circles, the centre walks west
    CAM_TOKYO = Camera(35.70, 139.62, 520.0)
    CAM_WIDE = Camera(35.65, 136.9, 68.0)
    RING_NAMES = ["東京都新宿区", "品川区", "長野県佐久市", "滋賀県米原市", "若狭湾の沖"]
    RING_SHARE = ["10分の1", "4分の1", "半分", "4分の3", "10分の9"]

    def cam_rings(self, t):
        t0, t1 = self.cut_rings, self.L[7]["start"] - 0.2
        o0, o1 = self.L[8]["start"] - 0.1, self.t_ring[2] - 0.1
        if t < t1:
            return fly(self.CAM_C, self.CAM_TOKYO, (t - t0) / (t1 - t0))
        if t < o0:
            return self.CAM_TOKYO
        return fly(self.CAM_TOKYO, self.CAM_WIDE, (t - o0) / (o1 - o0))

    def scene_rings(self, t):
        cam = self.cam_rings(t)
        img = self.map_image(cam)
        d = ImageDraw.Draw(img, "RGBA")
        wide = ramp(t, self.t_ring[2] - 0.4, 0.4)
        earlier_pins(d, cam, max(wide, 1 - ramp(t, self.cut_rings, 1.0)))
        x, y = cam.xy(*TOKYO)
        tokyo_pin(d, x, y, label=t < self.cut_rings + 1.0 or wide > 0.5 or cam.z > 300, below=True)
        shown = [i for i, t0 in enumerate(self.t_ring) if t >= t0]
        cur = shown[-1] if shown else -1
        # the trail of the centres, kept
        pts = [cam.xy(la, lo) for i, (_, la, lo, _) in enumerate(self.rings) if i in shown]
        if cur >= 1:
            t0 = self.t_ring[cur]
            g = ease((t - t0) / 0.6)
            trail = pts[:-1] + [(pts[-2][0] + (pts[-1][0] - pts[-2][0]) * g, pts[-2][1] + (pts[-1][1] - pts[-2][1]) * g)]
            d.line(trail, fill=rgba(INK, 0.9), width=12, joint="curve")
            d.line(trail, fill=rgba(YELLOW, 1.0), width=6, joint="curve")
        for i in shown:
            s, la, lo, km = self.rings[i]
            t0 = self.t_ring[i]
            g = ease((t - t0 - 0.3) / 0.9)
            a = 1.0 if i == cur else (0.5 if i != 2 else 0.8)
            draw_circle(d, cam, la, lo, km, YELLOW, a, width=6 if i == cur or i == 2 else 4, grow=g)
            x, y = cam.xy(la, lo)
            dot(d, x, y, 10 * (1 + 0.5 * bump(t, t0, 0.4)), YELLOW, 1.0)
            if wide > 0.5 and i < 2:
                continue                        # Shinjuku and Shinagawa sit under Tokyo when seen from afar
            off = {0: (-22, -30, "rs"), 1: (-22, 40, "ra"), 2: (20, -44, "ls"), 3: (-22, 30, "ra"), 4: (-22, -22, "rs")}[i]
            text(d, (x + off[0], y + off[1]), self.RING_NAMES[i], 36 if i != cur else 42, fill=YELLOW,
                 alpha=ramp(t, t0, 0.3), anchor=off[2], stroke=6)
        # the card of the five, on the left
        if shown:
            lx, ly = 52, 44
            d.rounded_rectangle((lx - 14, ly - 12, lx + 600, ly + 26 + 58 * len(shown)), 14, fill=(22, 22, 29, 190))
            for k, i in enumerate(shown):
                a = ramp(t, self.t_ring[i], 0.3)
                yy = ly + 34 + k * 58
                text(d, (lx + 8, yy), self.RING_SHARE[i], 36, fill=WHITE, alpha=a, anchor="lm")
                text(d, (lx + 190, yy), self.RING_NAMES[i], 36, fill=YELLOW, alpha=a, anchor="lm")
                text(d, (lx + 590, yy), f"{self.rings[i][3]:.0f} km", 36, fill=YELLOW, alpha=a, anchor="rm")
        # west, west: a head runs along the trail; then the Kansai it reaches for
        a = ramp(t, self.t_west - 0.2, 0.3)
        if a > 0 and len(pts) == 5:
            u = ((t - self.t_west) / 2.2) % 1.0
            seg = [math.dist(p, q) for p, q in zip(pts, pts[1:])]
            s = u * sum(seg)
            for (p, q), L in zip(zip(pts, pts[1:]), seg):
                if s <= L:
                    hx, hy = p[0] + (q[0] - p[0]) * s / L, p[1] + (q[1] - p[1]) * s / L
                    break
                s -= L
            d.ellipse((hx - 16, hy - 16, hx + 16, hy + 16), fill=rgba(WHITE, a), outline=rgba(INK, a), width=4)
            text(d, (W / 2 - 40, 150), "← 西へ", 64, fill=WHITE, alpha=a, anchor="mm", stroke=8)
        a = ramp(t, self.t_kansai - 0.1, 0.3)
        if a > 0:
            px, py = cam.xy(34.75, 135.45)
            text(d, (px, py + 34), "関西", 56, fill=WHITE, alpha=a, anchor="ma", stroke=7)
        return img, POP_CREDIT

    # ------------------------------------------------ E: photos
    def photo(self, ref):
        if ref not in self._photos:
            sys.path.insert(0, str(REPO / "packages" / "pipeline"))
            from photos import photo_store
            self._photos[ref] = Image.open(photo_store.path(ref)).convert("RGB")
        return self._photos[ref]

    def photo_frame(self, ref, u, focus):
        """Cover the screen, then move in slowly (8 %) towards focus (fx, fy in 0..1 of the photo)."""
        im = self.photo(ref)
        s0 = max(W / im.width, H / im.height)
        s = s0 * (1 + 0.08 * u)
        vw, vh = W / s, H / s
        fx, fy = focus
        cx = min(max(fx * im.width, vw / 2), im.width - vw / 2)
        cy = min(max(fy * im.height, vh / 2), im.height - vh / 2)
        return crop_resize(im, (cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2), resample=Image.BICUBIC)

    def scene_photos(self, t):
        if t < self.cut_photo2:
            u = (t - self.cut_photo1) / (self.cut_photo2 - self.cut_photo1)
            img = self.photo_frame(SAKU_REF, u, (0.5, 0.62))
            d = ImageDraw.Draw(img, "RGBA")
            text(d, (60, 70), "佐久平駅 (長野県佐久市)", 48, alpha=ramp(t, self.cut_photo1 + 0.3, 0.3), stroke=7)
            credit = SAKU_CREDIT
        else:
            u = (t - self.cut_photo2) / (self.cut_waves - self.cut_photo2)
            img = self.photo_frame(ASAMA_REF, u, (0.3, 0.5))
            d = ImageDraw.Draw(img, "RGBA")
            text(d, (60, 70), "北陸新幹線から見た浅間山 (イメージ)", 44, alpha=ramp(t, self.cut_photo2 + 0.3, 0.3), stroke=7)
            a = ramp(t, self.t_hz, 0.3)
            if a > 0:
                x, y = W / 2, 700
                f = font(84)
                w50, w60 = f.getlength("50Hz"), f.getlength("60Hz")
                gap = 150
                d.rounded_rectangle((x - w50 - gap / 2 - 40, y - 80, x + w60 + gap / 2 + 40, y + 70), 20,
                                    fill=(22, 22, 29, int(200 * a)))
                text(d, (x - gap / 2, y), "50Hz", 84, fill=HZ50, alpha=a, anchor="rm")
                text(d, (x, y), "→", 84, alpha=ramp(t, self.t_hz + 0.6, 0.3), anchor="mm")
                text(d, (x + gap / 2, y), "60Hz", 84, fill=HZ60, alpha=ramp(t, self.t_hz + 1.0, 0.3), anchor="lm")
            credit = ASAMA_CREDIT
        return img, credit

    # ------------------------------------------------ F: two waves
    def scene_waves(self, t):
        img = Image.new("RGB", (W, H), (22, 22, 29))
        d = ImageDraw.Draw(img, "RGBA")
        t0 = self.cut_waves
        boxes = [(120, HZ50, 50, "東京  ドイツ製  50Hz", self.t_de), (1010, HZ60, 60, "大阪  アメリカ製  60Hz", self.t_us)]
        for x0, col, hz, tag, tt in boxes:
            a = ramp(t, t0, 0.35)
            bw, y_mid, amp = 790, 470, 150
            text(d, (x0 + bw / 2, 190), f"{hz}Hz", 96, fill=col, alpha=a, anchor="mm")
            d.line([(x0, y_mid), (x0 + bw, y_mid)], fill=rgba((81, 81, 88), a), width=2)
            g = ease((t - t0 - 0.2) / 1.2)
            n = int(bw * g)
            if n > 2:
                cycles = hz / 10                   # 0.1 s across the box
                pts = [(x0 + i, y_mid - amp * math.sin(2 * math.pi * cycles * i / bw)) for i in range(n)]
                d.line(pts, fill=rgba(col, a), width=7, joint="curve")
            # 0.1 s under the wave, the same for both
            yb = y_mid + amp + 50
            d.line([(x0, yb), (x0 + bw, yb)], fill=rgba(GREY, a), width=3)
            for xx in (x0, x0 + bw):
                d.line([(xx, yb - 12), (xx, yb + 12)], fill=rgba(GREY, a), width=3)
            text(d, (x0 + bw / 2, yb + 18), f"0.1秒に {hz // 10} 回", 34, fill=GREY, alpha=a, anchor="ma", bold=True)
            b = ramp(t, tt, 0.3)
            if b > 0:
                s = 1 + 0.15 * bump(t, tt, 0.35)
                f = font(int(52 * s))
                w = f.getlength(tag)
                cx, cy = x0 + bw / 2, 820
                d.rounded_rectangle((cx - w / 2 - 30, cy - 46, cx + w / 2 + 30, cy + 40), 16, fill=rgba((32, 32, 39), b),
                                    outline=rgba(col, b), width=4)
                text(d, (cx, cy - 2), tag, int(52 * s), alpha=b, anchor="mm")
        return img, ""

    # ------------------------------------------------ G: back to Saku, close
    CAM_E0 = Camera(35.6, 137.6, 105.0)
    CAM_E1 = Camera(36.30, 138.52, 520.0)

    def scene_end(self, t):
        t0 = self.cut_end
        cam = fly(self.CAM_E0, self.CAM_E1, (t - t0 - 0.6) / 2.8)
        img = self.map_image(cam)
        d = ImageDraw.Draw(img, "RGBA")
        draw_circle(d, cam, *self.saku, self.saku_r, YELLOW, 1.0, width=6)
        earlier_pins(d, cam, 1 - ramp(t, t0 + 1.0, 0.6))
        x, y = cam.xy(*TOKYO)
        tokyo_pin(d, x, y, label=False)
        x, y = cam.xy(*self.saku)
        pin(d, x, y, r=26)
        text(d, (x - 34, y - 30), "半分の円の中心", 40, fill=YELLOW, anchor="rs", stroke=6)
        text(d, (x - 34, y + 16), "長野県佐久市", 34, fill=YELLOW, anchor="ra", stroke=6)
        a = ramp(t, self.t_switch - 0.2, 0.35)
        if a > 0:
            kx, ky = cam.xy(*KARUIZAWA)
            dot(d, kx, ky, 11, WHITE, a)
            text(d, (kx + 22, ky + 4), "軽井沢駅", 34, alpha=a, anchor="lm", stroke=6)
            bx, by = kx + 20, ky - 120
            f = font(48)
            w = f.getlength("50Hz → 60Hz")
            d.rounded_rectangle((bx - 20, by - 90, bx + max(w, 470) + 20, by + 34), 16, fill=(22, 22, 29, int(200 * a)))
            text(d, (bx, by - 54), "電気の周波数が、このあたりで", 30, alpha=a, anchor="lm", bold=True)
            text(d, (bx, by), "50Hz", 48, fill=HZ50, alpha=a, anchor="lm")
            text(d, (bx + f.getlength("50Hz "), by), "→", 48, alpha=a, anchor="lm")
            text(d, (bx + f.getlength("50Hz → "), by), "60Hz", 48, fill=HZ60, alpha=a, anchor="lm")
        return img, POP_CREDIT


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    ap.add_argument("--at", type=float, nargs="*")
    args = ap.parse_args()
    ch = Chapter()
    print("shares:", {p: round(s, 3) for p, s in ch.share.items() if s > 0})
    print("radius at Tokyo/Nagoya/Osaka/Saku:", [round(ch.census.half_radius(*p), 1) for p in (TOKYO, NAGOYA, OSAKA, ch.saku)])
    (HERE / "out").mkdir(exist_ok=True)
    if args.at:
        for t in args.at:
            ch.frame(t).save(HERE / "out" / f"at_{t:06.2f}.png")
        return
    if args.stills:
        ts = np.arange(0, ch.total, args.stills)
        cols = 6
        sheet = Image.new("RGB", (cols * 320, math.ceil(len(ts) / cols) * 180))
        dd = ImageDraw.Draw(sheet)
        for k, t in enumerate(ts):
            sheet.paste(ch.frame(t).resize((320, 180), Image.LANCZOS), ((k % cols) * 320, (k // cols) * 180))
            dd.text(((k % cols) * 320 + 4, (k // cols) * 180 + 2), f"{t:.1f}", fill=(255, 0, 255), font=font(18))
        sheet.save(HERE / "out" / "stills.jpg", quality=88)
        print(HERE / "out" / "stills.jpg")
        return
    out = HERE / "candidates"
    out.mkdir(exist_ok=True)
    n = int(round(ch.total * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(VOICE), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-t", f"{ch.total:.3f}", str(out / "ch07.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(ch.frame(i / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    print(out / "ch07.mp4", n / FPS)


if __name__ == "__main__":
    main()
