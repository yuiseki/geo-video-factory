"""Chapter 2, 陸地の重心で測る, drawn frame by frame and timed to the fixed narration (../out/ch02/).

    python render.py              # candidates/ch02.mp4 (1920x1080, 30 fps, H.264 crf 18 + MP3 192k)
    python render.py --stills 2.5 # out/stills.jpg, a contact sheet of frames every 2.5 s

Scenes (times come from lines.json; words inside a line are placed by their share of the kana):
  1  map      the lights of Japan (../../opening/out/lights_base.png), chapter 1's pin and Tokyo
  1  diagram  the land turns into a white card, the lights go, the card lifts and tilts into view; it sits on a
              clear, weightless sheet so it can rest on a needle anywhere
  2  diagram  a needle comes up under the wrong point: the card tips. The needle slides to the centroid, the card
              wobbles and settles level; the point is marked
  3  map      the card lays itself back on the map and the pin 陸の重心 drops off Toyama Bay: 2/7
  4  diagram  the land as a flat card, the bow it makes, and for about one second a crescent whose centroid is
              outside it; the pin sits on the inner side of the bow, on the sea
  5  map      in close: our centroid and the government's 国土の面積重心, 24.8 km apart
  6  photo    Toyama Bay with Tateyama beyond (くろふね, CC BY 4.0)
The land is the prefecture polygons of jp-admin-2026-09 (the e-Stat 2020 census small-area boundaries, dissolved),
the same land the centroid in ../../trial/japan_centres_2020.json was computed from.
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
PROJ = HERE.parent.parent
VOICE = HERE.parent / "out" / "ch02"
LIGHTS = PROJ / "opening" / "out" / "lights_base.png"
PREFS = Path("/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet")
W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
YELLOW, CYAN, RED, WHITE = (255, 238, 84), (120, 214, 255), (255, 70, 60), (255, 255, 255)
GREY = (150, 156, 170)
TOKYO_STATION = (35.6812, 139.7671)
PREV = [("端の円", (32.0412, 138.5193))]                   # chapter 1's centre, kept on the maps
LAND_C = (37.3449, 137.5292)                                # trial/japan_centres_2020.json, 面積の重心
GOV_C = (37 + 30 / 60 + 52 / 3600, 137 + 42 / 60 + 44 / 3600)   # 総務省, 国土の面積重心 (37°30'52", 137°42'44")
PHOTO_REF = "commons:雨晴海岸（氷見線・立山連峰）20250215-IMG_2861.jpg"
NAMES = ["端の円", "陸の重心", "人口の重心", "集まる場所", "半分ずつ", "全員の円", "半分の円"]
K_CH = 2

CR_POP = "人口: 政府統計の総合窓口(e-Stat)、令和2年国勢調査 1kmメッシュ (総務省統計局) を加工して作成"
CR_LAND = "陸地: 政府統計の総合窓口(e-Stat)、令和2年国勢調査 小地域境界データ を加工して作成"
CR_GOV = "国土の重心: 総務省「公的統計を通してセカイを見る！」"
CR_PHOTO = "写真: くろふね「雨晴海岸（氷見線・立山連峰）」/ Wikimedia Commons (CC BY 4.0、切り抜き)"

# the lights base (see STYLE.md) and the land card share one projection: x = (lon - lon0) cos 36 k, y = (lat0 - lat) k
BASE_LON, BASE_LAT_MAX, BASE_K = 121.5, 46.8, 200.0
COS0 = math.cos(math.radians(36.0))
# the land card: Yonaguni to Nemuro, Okinawa included; Minamitorishima and Okinotorishima are off the card
M_LON0, M_LON1, M_LAT0, M_LAT1, M_K = 122.5, 146.5, 23.8, 45.8, 100.0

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


def lerp(a, b, u):
    return a + (b - a) * u


def text(d, xy, s, size, fill=WHITE, anchor="la", bold=False, alpha=1.0, stroke=0):
    if alpha <= 0.01:
        return
    d.text(xy, s, font=font(size, bold), fill=tuple(fill[:3]) + (int(255 * alpha),), anchor=anchor,
           stroke_width=stroke, stroke_fill=(22, 22, 29, int(230 * alpha)) if stroke else None)


def crop_resize(im: Image.Image, box, size=(W, H), resample=Image.BILINEAR, fill=(0, 0, 0)):
    """im.resize(size, box=box), with the parts of box outside the image left as fill."""
    x0, y0, x1, y1 = box
    sx, sy = size[0] / (x1 - x0), size[1] / (y1 - y0)
    ix0, iy0, ix1, iy1 = max(x0, 0), max(y0, 0), min(x1, im.width), min(y1, im.height)
    out = Image.new(im.mode, size, fill)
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

    def render(self, base: Image.Image) -> Image.Image:
        s = BASE_K / self.z
        cx = (self.lon - BASE_LON) * COS0 * BASE_K
        cy = (BASE_LAT_MAX - self.lat) * BASE_K
        return crop_resize(base, (cx - W / 2 * s, cy - H / 2 * s, cx + W / 2 * s, cy + H / 2 * s), fill=(22, 22, 29))

    def render_mask(self, mask: Image.Image) -> Image.Image:
        s = M_K / self.z
        cx = (self.lon - M_LON0) * COS0 * M_K
        cy = (M_LAT1 - self.lat) * M_K
        return crop_resize(mask, (cx - W / 2 * s, cy - H / 2 * s, cx + W / 2 * s, cy + H / 2 * s), fill=0)


def fly(a: Camera, b: Camera, u: float) -> Camera:
    u = ease(u)
    z = math.exp(math.log(a.z) * (1 - u) + math.log(b.z) * u)
    w = (1 / z - 1 / a.z) / (1 / b.z - 1 / a.z) if b.z != a.z else u
    return Camera(a.lat + (b.lat - a.lat) * w, a.lon + (b.lon - a.lon) * w, z)


JAPAN = Camera(37.0, 137.8, 60.0)
TOYAMA = Camera(37.12, 137.5, 600.0)      # Noto, Toyama Bay and both centres, with room for the labels


# ---------------------------------------------------------------- marks
def pin(d, px, py, r=22, fill=YELLOW, mark="", alpha=1.0, ring=False):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    f, o = tuple(fill[:3]) + (a,), (22, 22, 29, a)
    cx, cy = px, py - r * 2.1
    d.polygon([(px, py), (cx - r * 0.78, cy + r * 0.6), (cx + r * 0.78, cy + r * 0.6)], fill=f, outline=o, width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=f, outline=o, width=3)
    d.polygon([(px, py - 4), (cx - r * 0.7, cy + r * 0.55), (cx + r * 0.7, cy + r * 0.55)], fill=f)
    if ring:
        k = r * 0.45
        d.ellipse([cx - k, cy - k, cx + k, cy + k], fill=(22, 22, 29, a))
    if mark:
        d.text((cx, cy + r * 0.05), mark, font=font(int(r * 1.45)), fill=(22, 22, 29, a), anchor="mm")


def tokyo_pin(d, x, y, alpha):
    if alpha <= 0.01:
        return
    pin(d, x, y, r=16, fill=WHITE, alpha=alpha)
    k, cy = 20, y - 34
    for colour, wd in (((22, 22, 29), 13), (RED, 8)):
        for s in (-1, 1):
            d.line([(x - k, cy - s * k), (x + k, cy + s * k)], fill=colour + (int(255 * alpha),), width=wd)
    text(d, (x + 28, y - 52), "東京", 34, alpha=alpha, stroke=5)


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


# ---------------------------------------------------------------- the land card
def land_mask() -> Image.Image:
    cache = HERE / "out" / "land_mask.png"
    if cache.exists():
        return Image.open(cache).convert("L")
    import duckdb
    import shapely
    rows = duckdb.sql(f"SELECT geometry::BLOB FROM read_parquet('{PREFS}')").fetchall()
    ss = 2
    mw, mh = int((M_LON1 - M_LON0) * COS0 * M_K), int((M_LAT1 - M_LAT0) * M_K)
    big = Image.new("L", (mw * ss, mh * ss), 0)
    d = ImageDraw.Draw(big)
    to = lambda c: [((x - M_LON0) * COS0 * M_K * ss, (M_LAT1 - y) * M_K * ss) for x, y in c]
    for (wkb,) in rows:
        g = shapely.simplify(shapely.from_wkb(bytes(wkb)), 0.002)
        for poly in getattr(g, "geoms", [g]):
            if poly.is_empty or not (M_LON0 < poly.centroid.x < M_LON1 and M_LAT0 < poly.centroid.y < M_LAT1):
                continue
            d.polygon(to(poly.exterior.coords), fill=255)
            for ring in poly.interiors:                      # only real lakes; slivers between small areas are land
                if shapely.Polygon(ring).area > 0.03:
                    d.polygon(to(ring.coords), fill=0)
    mask = big.resize((mw, mh), Image.LANCZOS)
    cache.parent.mkdir(parents=True, exist_ok=True)
    mask.save(cache)
    return mask


def mask_centroid(mask: Image.Image):
    """Area-weighted mean position of the card (each pixel weighted by its true area, cos latitude)."""
    a = np.asarray(mask, np.float64) / 255
    ys, xs = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    lat = M_LAT1 - (ys + 0.5) / M_K
    lon = M_LON0 + (xs + 0.5) / (COS0 * M_K)
    w = a * np.cos(np.radians(lat))
    return float((lat * w).sum() / w.sum()), float((lon * w).sum() / w.sum())


def board_xy(lat, lon):
    return (lon - M_LON0) * COS0 * M_K, (M_LAT1 - lat) * M_K


def homography(src, dst):
    """Coefficients for Image.transform(PERSPECTIVE): maps output (dst) points to input (src) points."""
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    return np.linalg.solve(np.array(A, float), np.array(b, float)).tolist()


class Card:
    """The land as a card of some thickness on a clear sheet, seen at a pitch, tilted on a pivot.

    pivot: the card point (card px) the needle touches; S: where the pivot is on screen; s: screen px per card px;
    pitch: how far the view leans from straight down; tilt, tdir: the card's tilt and the card direction that goes
    down."""
    F = 2600.0

    def __init__(self, mask):
        self.mask = mask
        self.mw, self.mh = mask.size

    def project(self, P, pivot, S, s, pitch, tilt, tdir, z=0.0):
        X, Y, Z = P[0] - pivot[0], P[1] - pivot[1], z
        dx, dy = tdir
        ax, ay = -dy, dx                                     # axis: points along tdir go down
        c, sn = math.cos(tilt), math.sin(tilt)
        dot = ax * X + ay * Y
        cx, cy, cz = ay * Z, -ax * Z, ax * Y - ay * X        # a x v
        X, Y, Z = X * c + cx * sn + ax * dot * (1 - c), Y * c + cy * sn + ay * dot * (1 - c), Z * c + cz * sn
        sp, cp = math.sin(pitch), math.cos(pitch)
        near = (Y * sp + Z * cp) * s
        k = self.F / (self.F - near)
        return S[0] + s * k * X, S[1] + s * k * (Y * cp - Z * sp)

    def draw(self, img: Image.Image, pivot, S, s, pitch, tilt, tdir, thick=0.0, sheet=0.0, alpha=1.0):
        corners = [(0, 0), (self.mw, 0), (self.mw, self.mh), (0, self.mh)]
        geo = (pivot, S, s, pitch, tilt, tdir)
        if sheet > 0.01:
            # the clear sheet: a pane with a faint face and a light rim
            pad = 0
            sc = [self.project(p, *geo, z=-thick * 0.15) for p in corners]
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dl = ImageDraw.Draw(layer)
            dl.polygon(sc, fill=(170, 200, 230, int(34 * sheet)), outline=(200, 220, 245, int(150 * sheet)), width=2)
            img.alpha_composite(layer)
        faces = []
        if thick > 0.3:
            faces.append((-thick, (120, 126, 140)))
        faces.append((0.0, None))
        for z, colour in faces:
            dst = [self.project(p, *geo, z=z) for p in corners]
            m = self.mask.transform((W, H), Image.PERSPECTIVE, homography(corners, dst), Image.BILINEAR)
            if alpha < 1:
                m = m.point(lambda v: int(v * alpha))
            if colour is None:
                shade = int(244 - 40 * abs(math.sin(tilt)) * 3)
                colour = (shade, shade, min(255, shade + 6))
            img.paste(Image.new("RGBA", (W, H), colour + (255,)), (0, 0), m)


# ---------------------------------------------------------------- the photo
class Photo:
    def __init__(self):
        root = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
        sys.path.insert(0, str(root / "packages" / "pipeline"))
        from photos import photo_store
        self.im = Image.open(photo_store.path(PHOTO_REF)).convert("RGB")

    def frame(self, u):
        """u 0..1: a slow push in, kept small (the photo is 1600 px wide)."""
        cover = max(W / self.im.width, H / self.im.height)
        s = cover * (1.0 + 0.07 * ease(u))
        fx, fy = self.im.width * 0.5, self.im.height * (0.52 - 0.04 * ease(u))
        box = (fx - W / 2 / s, fy - H / 2 / s, fx + W / 2 / s, fy + H / 2 / s)
        return crop_resize(self.im, box, resample=Image.BICUBIC)


# ---------------------------------------------------------------- timing
class Lines:
    def __init__(self, path):
        self.data = json.loads(path.read_text())
        self.lines = self.data["lines"]
        self.total = self.data["total"]

    def start(self, i):
        return self.lines[i]["start"]

    def end(self, i):
        return self.lines[i]["start"] + self.lines[i]["dur"]

    def at(self, i, kana, nth=0):
        """When the kana substring is said in line i, by its share of the line's kana (a comma weighs four)."""
        l = self.lines[i]
        raw = l["kana"].replace("'", "").replace("/", "").replace("_", "")
        wt = [4.0 if ch == "、" else 1.0 for ch in raw]
        idx, pos = -1, -1
        for _ in range(nth + 1):
            idx = raw.find(kana, idx + 1)
            assert idx >= 0, (i, kana, raw)
        pos = idx
        return l["start"] + l["dur"] * sum(wt[:pos]) / sum(wt)


def damped(t, t0, amp, tau, omega):
    if t < t0:
        return 0.0
    return amp * math.exp(-(t - t0) / tau) * math.cos(omega * (t - t0))


# ---------------------------------------------------------------- the chapter
class Chapter:
    def __init__(self):
        self.L = Lines(VOICE / "lines.json")
        self.total = self.L.total
        self.lights = Image.open(LIGHTS).convert("RGB")
        self.mask = land_mask()
        self.card = Card(self.mask)
        self.photo = Photo()
        self.mc = mask_centroid(self.mask)
        L = self.L
        # times, from the words
        self.t_cut = L.at(0, "キリヌ")
        self.t_needle = L.at(0, "ハリ")
        self.t_tip = L.start(1) + 0.15
        self.t_slide = L.at(1, "ハリ")
        self.t_point = L.at(1, "テンガ")
        self.t_name = L.at(1, "ジュウシン")
        self.t_back = L.end(1) + 0.05
        self.t_map = self.t_back + 0.5
        self.t_drop = max(L.at(2, "トヤマ"), self.t_map + 0.3)
        self.t_sea = L.at(2, "ウミノ")
        self.t_diag2 = L.end(2) + 0.1
        self.t_bow = L.at(3, "ユミ")
        self.t_cres = L.at(3, "マンナカ")
        self.t_inner = L.at(3, "ウチガワ")
        self.t_map2 = L.end(3) + 0.1
        self.t_zoom = L.start(4) + 0.4
        self.t_gov = L.at(4, "コクド")
        self.t_ours = L.at(4, "ワタシ")
        self.t_km = L.at(4, "ニジュウ")
        self.t_photo = L.end(4) + 0.1
        # the card's poses
        self.c_b = board_xy(*LAND_C)
        self.wrong_b = board_xy(34.6, 133.4)                 # a needle under Okayama: the card tips
        self.lift_S, self.lift_s, self.lift_pitch = (1010.0, 400.0), 44.0 / M_K, math.radians(56)

    # ---- where things are
    def scene(self, t):
        if t < self.t_map:
            return "card"
        if t < self.t_diag2:
            return "map"
        if t < self.t_map2:
            return "flat"
        if t < self.t_photo:
            return "map2"
        return "photo"

    def camera(self, t):
        if t < self.t_map2 + 0.2 or t < self.t_zoom:
            return JAPAN
        return fly(JAPAN, TOYAMA, (t - self.t_zoom) / 2.0)

    def flat_pose(self):
        S = JAPAN.xy(*LAND_C)
        return self.c_b, S, JAPAN.z / M_K, 0.0

    def card_pose(self, t):
        """pivot, S, s, pitch, tilt, tdir, thick, sheet."""
        c, wrong = self.c_b, self.wrong_b
        fp, fS, fs, _ = self.flat_pose()
        lift0, lift1 = self.t_cut + 1.6, self.t_cut + 3.6
        u = ease((t - lift0) / (lift1 - lift0))
        if t > self.t_back:
            u = 1 - ease((t - self.t_back) / 0.5)
        # where the needle touches the card
        if t < self.t_slide:
            pivot = wrong
        else:
            v = ease((t - self.t_slide) / 1.3)
            pivot = (lerp(wrong[0], c[0], v), lerp(wrong[1], c[1], v))
        # the pivot is kept at the screen point S while lifted; flat, it is wherever the map has it
        flatS = (fS[0] + (pivot[0] - fp[0]) * fs, fS[1] + (pivot[1] - fp[1]) * fs)
        S = (lerp(flatS[0], self.lift_S[0], u), lerp(flatS[1], self.lift_S[1], u))
        s = math.exp(lerp(math.log(fs), math.log(self.lift_s), u))
        pitch = self.lift_pitch * u
        # tilt: tips on the wrong point, eases as the needle reaches the centroid, then wobbles and settles
        dx, dy = c[0] - wrong[0], c[1] - wrong[1]
        n = math.hypot(dx, dy)
        tdir = (dx / n, dy / n)
        tilt = 0.0
        if self.t_tip <= t < self.t_slide + 1.3:
            tip = math.radians(15) * ease((t - self.t_tip) / 0.6)
            tilt = tip * (1 - ease((t - self.t_slide) / 1.3))
        t_w = self.t_slide + 1.0
        if t >= t_w:
            a = damped(t, t_w, math.radians(9), 0.9, 2 * math.pi / 0.85)
            b = damped(t, t_w + 0.2, math.radians(5), 0.8, 2 * math.pi / 0.7)
            # two rocking directions make the wobble wander instead of see-saw
            tilt = math.hypot(a, b) * (1 if a >= 0 else -1)
            ang = math.atan2(b, abs(a) + 1e-9)
            ca, sa = math.cos(ang), math.sin(ang)
            tdir = (tdir[0] * ca - tdir[1] * sa, tdir[0] * sa + tdir[1] * ca)
            if tilt < 0:
                tilt, tdir = -tilt, (-tdir[0], -tdir[1])
            if t > self.t_name:
                tilt *= 1 - ramp(t, self.t_name, 0.5)
        thick = (14.0 / self.lift_s) * u * self.lift_s / s if s > 0 else 0.0
        return pivot, S, s, pitch, tilt, tdir, thick * u, u

    # ---- drawing
    def frame(self, t) -> Image.Image:
        sc = self.scene(t)
        if sc == "card":
            img = self.draw_card_scene(t)
        elif sc == "map":
            img = self.draw_map(t, JAPAN)
        elif sc == "flat":
            img = self.draw_flat(t)
        elif sc == "map2":
            img = self.draw_map(t, self.camera(t))
        else:
            img = self.draw_photo(t)
        # cross-fades between scenes
        for t0, a, b in ((self.t_diag2, "map", "flat"), (self.t_map2, "flat", "map2"), (self.t_photo, "map2", "photo")):
            if t0 <= t < t0 + 0.4:
                prev = {"map": lambda: self.draw_map(t, JAPAN), "flat": lambda: self.draw_flat(t),
                        "map2": lambda: self.draw_map(t, self.camera(t))}[a]()
                img = Image.blend(prev.convert("RGB"), img.convert("RGB"), ease((t - t0) / 0.4)).convert("RGBA")
        hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(hud)
        self.panel(d, t, dim=0.55 if sc == "photo" else 1.0)
        for l in self.L.lines:
            if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
                for j, row in enumerate(reversed(wrap(l["text"], font(46), W - 160))):
                    text(d, (W / 2, 1006 - j * 60), row, 46, anchor="ms", stroke=6)
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        cr = self.credit(t)
        f = font(15, True)
        size = 15 if f.getlength(cr) < W - 40 else int(15 * (W - 40) / f.getlength(cr))
        text(d, (W / 2, H - 9), cr, size, fill=(160, 172, 196), anchor="ms", bold=True)
        img = img.convert("RGBA")
        img.alpha_composite(hud)
        return img.convert("RGB")

    def credit(self, t):
        sc = self.scene(t)
        if sc == "card":
            return CR_POP + "  /  " + CR_LAND if t < self.t_cut + 2.6 else CR_LAND
        if sc == "map":
            return CR_POP + "  /  " + CR_LAND if t < self.t_map + 0.6 else CR_POP
        if sc == "flat":
            return CR_LAND
        if sc == "map2":
            return CR_POP + "  /  " + CR_GOV if t >= self.t_gov - 0.2 else CR_POP
        return CR_PHOTO

    def backdrop(self):
        bg = Image.new("RGBA", (W, H), (22, 22, 29, 255))
        g = Image.new("L", (W, H), 0)
        ImageDraw.Draw(g).ellipse((360, 40, 1560, 980), fill=40)
        g = g.filter(ImageFilter.GaussianBlur(160))
        bg.paste(Image.new("RGBA", (W, H), (57, 57, 64, 255)), (0, 0), g)
        return bg

    def draw_card_scene(self, t):
        pivot, S, s, pitch, tilt, tdir, thick, u = self.card_pose(t)
        # the lights under the card, fading out as the card is lifted off the map (and back in at the end)
        lit = 1 - ramp(t, self.t_cut + 0.9, 0.8)
        if t > self.t_back:
            lit = ramp(t, self.t_back, 0.5)
        img = self.backdrop()
        if lit > 0:
            m = JAPAN.render(self.lights).convert("RGBA")
            img = Image.blend(img, m, lit)
        d = ImageDraw.Draw(img, "RGBA")
        if lit > 0.02:
            self.map_marks(d, t, JAPAN, alpha=lit, new_pin=False)
        # the needle: under the card, from its base up to the pivot
        na = ramp(t, self.t_needle, 0.4) * (1 - ramp(t, self.t_back, 0.3))
        if na > 0:
            grow = ease((t - self.t_needle) / 0.9)
            Lb = 12.5 * M_K
            top = self.card.project(pivot, pivot, S, s, pitch, 0, (1, 0), z=-thick)
            bot = self.card.project(pivot, pivot, S, s, pitch, 0, (1, 0), z=-thick - Lb)
            # before it touches, the needle stops short of the card
            gap = (1 - grow) * 0.6
            tip = (lerp(top[0], bot[0], gap), lerp(top[1], bot[1], gap))
            ex = 70
            d.ellipse((bot[0] - ex, bot[1] - ex * 0.28, bot[0] + ex, bot[1] + ex * 0.28), fill=(79, 79, 86, int(255 * na)))
            d.line([bot, tip], fill=(34, 34, 41, int(255 * na)), width=11)
            d.line([bot, tip], fill=(196, 202, 214, int(255 * na)), width=6)
        # the card, laid back on the map at the end
        a = 1.0 if t < self.t_back + 0.3 else 1 - ramp(t, self.t_back + 0.3, 0.4)
        ca = ramp(t, self.t_cut, 0.6)
        self.card.draw(img, pivot, S, s, pitch, tilt, tdir, thick=thick, sheet=u, alpha=ca * a)
        d = ImageDraw.Draw(img, "RGBA")
        # the centroid, marked where the needle stops; it is on the clear sheet, off the land
        pa = ramp(t, self.t_point, 0.3)
        if pa > 0:
            cx, cy = self.card.project(self.c_b, pivot, S, s, pitch, tilt, tdir)
            pop = 1 + 0.35 * math.sin(math.pi * min(max((t - self.t_point) / 0.35, 0), 1))
            r = 13 * pop * lerp(0.8, 1.0, u)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=YELLOW + (int(255 * pa),), outline=(22, 22, 29, int(255 * pa)),
                      width=3)
            na2 = ramp(t, min(self.t_name, self.t_point + 0.3), 0.35) * (1 - ramp(t, self.t_back, 0.3))
            text(d, (cx + 30, cy - 70), "陸地の重心", 52, fill=YELLOW, alpha=na2, stroke=7)
        return img

    def map_marks(self, d, t, cam, alpha=1.0, new_pin=True):
        for name, (la, lo) in PREV:
            x, y = cam.xy(la, lo)
            if -50 < x < W + 50 and -50 < y < H + 80:
                pin(d, x, y, r=14, alpha=alpha * 0.9)
                text(d, (x + 22, y - 30), name, 28, fill=YELLOW, alpha=alpha * 0.9, stroke=5)
        x, y = cam.xy(*TOKYO_STATION)
        if -50 < x < W + 50 and -50 < y < H + 80:
            tokyo_pin(d, x, y, alpha * 0.9)
        if not new_pin or t < self.t_drop:
            return
        x, y = cam.xy(*LAND_C)
        u = min((t - self.t_drop) / 0.45, 1)
        fall = (1 - ease(u)) * 160 - 10 * math.sin(math.pi * min(max((t - self.t_drop - 0.45) / 0.2, 0), 1))
        pin(d, x, y - fall, r=24, alpha=alpha * ramp(t, self.t_drop, 0.15))
        text(d, (x + 34, y - 56), "陸の重心", 44, fill=YELLOW, alpha=alpha * ramp(t, self.t_drop + 0.25, 0.3), stroke=6)

    def draw_map(self, t, cam):
        img = cam.render(self.lights).convert("RGBA")
        sc = self.scene(t)
        # the card still lies on the map for a moment, then lifts away into the lights
        if sc == "map" and t < self.t_map + 0.8:
            m = cam.render_mask(self.mask).point(lambda v: int(v * (1 - ramp(t, self.t_map, 0.8))))
            img.paste(Image.new("RGBA", (W, H), (244, 244, 250, 255)), (0, 0), m)
        d = ImageDraw.Draw(img, "RGBA")
        if sc == "map" or (sc == "flat" and t < self.t_map2):
            self.map_marks(d, t, cam)
            a = ramp(t, self.t_sea, 0.3) * (1 - ramp(t, self.t_sea + 1.8, 0.3))
            x, y = cam.xy(*LAND_C)
            text(d, (x - 40, y - 150), "海の上", 64, fill=YELLOW, alpha=a, anchor="rs", stroke=8)
            return img
        # in close on Toyama Bay: ours and the government's
        self.map_marks(d, t, cam, new_pin=False)
        z = ramp(t, self.t_zoom + 1.6, 0.4)
        x, y = cam.xy(*LAND_C)
        pin(d, x, y, r=lerp(24, 30, z))
        text(d, (x - 40, y - 40), "陸の重心", 48, fill=YELLOW, anchor="rs", stroke=7)
        ta = ramp(t, self.t_ours, 0.4)
        text(d, (x - 40, y + 14), "この動画の計算", 32, alpha=ta, anchor="rs", stroke=5, bold=True)
        g = ramp(t, self.t_gov, 0.3)
        gx, gy = cam.xy(*GOV_C)
        if g > 0:
            fall = (1 - ease((t - self.t_gov) / 0.45)) * 140
            pin(d, gx, gy - fall, r=30, ring=True, alpha=g)
            text(d, (gx + 44, gy - 78), "国土の面積重心", 48, fill=YELLOW, alpha=ramp(t, self.t_gov + 0.25, 0.3), stroke=7)
            text(d, (gx + 44, gy - 30), "国 (総務省) の資料", 32, alpha=ramp(t, self.t_gov + 0.25, 0.3), stroke=5,
                 bold=True)
        k = ramp(t, self.t_km - 0.6, 0.3)
        if k > 0:
            grow = ease((t - self.t_km + 0.6) / 0.7)
            dashed(d, (x, y), (gx, gy), WHITE, k, width=5, dash=14, gap=10, grow=grow)
            mx, my = (x + gx) / 2, (y + gy) / 2
            text(d, (mx + 26, my + 30), "24.8 km", 54, alpha=ramp(t, self.t_km, 0.3), stroke=7)
        # the place names that make the close view readable
        la = ramp(t, self.t_zoom + 1.4, 0.4)
        for name, (lat, lon) in (("富山湾", (37.0, 137.3)), ("能登半島", (37.25, 136.88))):
            px, py = cam.xy(lat, lon)
            text(d, (px, py), name, 34, fill=(225, 230, 240), alpha=la * 0.9, anchor="mm", stroke=5, bold=True)
        return img

    def draw_flat(self, t):
        """The land as a flat white card on the map's frame: the bow it makes, a crescent, the pin on the sea."""
        img = self.backdrop()
        m = JAPAN.render_mask(self.mask)
        img.paste(Image.new("RGBA", (W, H), (240, 240, 246, 255)), (0, 0), m)
        d = ImageDraw.Draw(img, "RGBA")
        # the bow: drawn along the islands from Kyushu to Hokkaido
        b = ramp(t, self.t_bow, 0.3)
        if b > 0:
            pts = [(31.6, 130.6), (33.4, 131.4), (34.4, 133.6), (35.0, 136.0), (35.9, 138.3), (37.6, 140.2),
                   (39.6, 141.0), (41.2, 140.9), (42.9, 142.6), (43.6, 144.4)]
            xy = smooth([JAPAN.xy(*p) for p in pts])
            n = int(len(xy) * ease((t - self.t_bow) / 1.2))
            if n > 1:
                d.line(xy[:n], fill=(22, 22, 29, int(200 * b)), width=16, joint="curve")
                d.line(xy[:n], fill=(255, 150, 90, int(255 * b)), width=9, joint="curve")
        # the crescent, for about a second: its centroid is off the shape
        ca = ramp(t, self.t_cres - 0.2, 0.25) * (1 - ramp(t, self.t_cres + 1.1, 0.25))
        if ca > 0:
            self.crescent(img, (1500, 650), 150, ca)
            d = ImageDraw.Draw(img, "RGBA")
        # the pin: on the sea, on the inner side of the bow
        x, y = JAPAN.xy(*LAND_C)
        pop = 1 + 0.3 * math.sin(math.pi * min(max((t - self.t_inner) / 0.4, 0), 1))
        pin(d, x, y, r=24 * pop)
        text(d, (x + 34, y - 56), "陸の重心", 44, fill=YELLOW, stroke=6)
        return img

    def crescent(self, img, centre, R, alpha):
        cx, cy = centre
        ss = 3
        size = int(R * 2.4)
        m = Image.new("L", (size * ss, size * ss), 0)
        dm = ImageDraw.Draw(m)
        o = size * ss / 2
        dm.ellipse((o - R * ss, o - R * ss, o + R * ss, o + R * ss), fill=255)
        off, r2 = 0.42 * R, 0.86 * R
        dm.ellipse((o + off * ss - r2 * ss, o - r2 * ss, o + off * ss + r2 * ss, o + r2 * ss), fill=0)
        a = np.asarray(m, np.float64)
        ys, xs = np.nonzero(a)
        gx = xs.mean() / ss - size / 2
        gy = ys.mean() / ss - size / 2
        m = m.resize((size, size), Image.LANCZOS).point(lambda v: int(v * alpha))
        img.paste(Image.new("RGBA", (size, size), (240, 240, 246, 255)), (int(cx - size / 2), int(cy - size / 2)), m)
        d = ImageDraw.Draw(img, "RGBA")
        px, py = cx + gx, cy + gy
        r = 13
        d.ellipse((px - r, py - r, px + r, py + r), fill=YELLOW + (int(255 * alpha),), outline=(22, 22, 29, int(255 * alpha)),
                  width=3)

    def draw_photo(self, t):
        u = (t - self.t_photo) / max(1.0, self.total - self.t_photo)
        img = self.photo.frame(u).convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        a = ramp(t, self.t_photo + 0.6, 0.5)
        text(d, (56, 70), "富山湾 (氷見市の雨晴海岸から立山連峰を望む)", 36, alpha=a, stroke=6)
        return img

    def panel(self, d, t, dim=1.0):
        """Top right, fixed (STYLE.md 右上の札の寸法, as ch09): 測り方 k/7; slot 2 lights when the pin drops."""
        x0, y0, x1, row = 1594, 34, 1886, 41
        y1 = y0 + 70 + row * 7 + 6
        t_on = self.t_drop + 0.2
        g = ramp(t, t_on, 0.4)                                   # the colour change of slot 2
        bump = 1 + 0.3 * math.sin(math.pi * min(max((t - t_on) / 0.4, 0), 1))
        A = lambda v: int(v * dim)
        d.rounded_rectangle((x0, y0, x1, y1), radius=16, fill=(22, 22, 29, A(175)))
        text(d, (x0 + 20, y0 + 52), "測り方", 36, alpha=dim, anchor="ls")
        text(d, (x1 - 20, y0 + 54), f"{K_CH if t >= t_on else K_CH - 1}/7", 44, fill=YELLOW, alpha=dim, anchor="rs")
        for k, name in enumerate(NAMES):
            cy = y0 + 70 + row * k + row / 2
            cx = x0 + 34
            on = 1.0 if k < K_CH - 1 else (g if k == K_CH - 1 else 0.0)
            r = 12 * (bump if k == K_CH - 1 else 1)
            fill = tuple(int(lerp(0, c, on)) for c in YELLOW) + (A(lerp(120, 255, on)),)
            edge = tuple(int(lerp(y, o, on)) for y, o in zip(YELLOW, (22, 22, 29))) + (A(255),)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill, outline=edge, width=2 if on > 0.5 else 3)
            num = tuple(int(lerp(y, o, on)) for y, o in zip(YELLOW, (22, 22, 29)))
            text(d, (cx, cy + 1), str(k + 1), 17, fill=num, alpha=dim, anchor="mm", bold=True)
            nm = tuple(int(lerp(gc, 255, on)) for gc in (150, 158, 176))
            text(d, (cx + 26, cy), name, 28, fill=nm, alpha=dim, anchor="lm", bold=True)


def wrap(s, f, maxw):
    """Split a subtitle at the comma nearest the middle when it is too wide for one line (as ch09)."""
    if f.getlength(s) <= maxw:
        return [s]
    cuts = [i + 1 for i, c in enumerate(s) if c in "、。" and i + 1 < len(s)]
    best = min(cuts, key=lambda i: abs(f.getlength(s[:i]) - f.getlength(s[i:])))
    return [s[:best]] + wrap(s[best:], f, maxw)


def smooth(pts, n=12):
    """Catmull-Rom through the points."""
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            u = k / n
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in range(2)))
    out.append(pts[-1])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    args = ap.parse_args()
    ch = Chapter()
    print("card centroid", ch.mc, "trial", LAND_C)
    n = int(round(ch.total * FPS))
    (HERE / "out").mkdir(exist_ok=True)
    if args.stills:
        ts = np.arange(0.2, ch.total, args.stills)
        cols = 5
        sheet = Image.new("RGB", (cols * 384, math.ceil(len(ts) / cols) * 216))
        dd = ImageDraw.Draw(sheet)
        for k, t in enumerate(ts):
            sheet.paste(ch.frame(t).resize((384, 216), Image.LANCZOS), ((k % cols) * 384, (k // cols) * 216))
            dd.text(((k % cols) * 384 + 6, (k // cols) * 216 + 4), f"{t:.1f}", fill=(255, 0, 255), font=font(18))
        sheet.save(HERE / "out" / "stills.jpg", quality=88)
        print(HERE / "out" / "stills.jpg")
        return
    out = HERE / "candidates"
    out.mkdir(exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(VOICE / "voice.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-t", f"{ch.total:.3f}", str(out / "ch02.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(ch.frame(i / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    print(out / "ch02.mp4", n / FPS)


if __name__ == "__main__":
    main()
