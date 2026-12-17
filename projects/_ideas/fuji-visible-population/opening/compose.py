"""Put the opening together: eight cuts timed to the narration, subtitles, the credit bar and the voice.

    python3 compose.py [--stills 2]     # --stills: a contact sheet every N seconds instead of the video

Reads out/timeline.json (make_shots.py), out/fly/frames and out/aikawa/frames (the renderer), out/voice/ (narration.py),
assets/shibuya_fuji_roppongi.jpg, and the Exploration data:
  REPO/tmp/.cache/fuji-visible-population/viewshed_z11_k0.13.npz (trial/viewshed.py: ground heights and the summit's
  visibility along rays from 剣ヶ峰, every 0.02 degrees and 60 m), mesh.parquet (census 2020, 1 km), and the GSI
  dem_png tiles at zoom 10 (trial/fetch_dem.py).
Writes candidates/opening.mp4 (1920x1080, 30 fps, H.264 + MP3 so VS Code can play it).

Kept for the body (not shown): the share of people who can see the summit (30.7%), the coloured map of where it can
be seen. The beam in the sweep cut shows the computation as it turns, and its trail fades.
Colours: red = "look here" (arrows, rings, the beam's hits, the blocked line's ×), yellow = the question's words and
distances, white = the line of sight.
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
IDEA = HERE.parent
REPO = IDEA.parents[2]
sys.path.insert(0, str(IDEA / "packaging"))
import thumbs as T  # noqa: E402  (relief map, distances)


W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
CACHE = REPO / "tmp" / ".cache" / "fuji-visible-population"
WHITE, YELLOW, RED = (255, 255, 255), (255, 238, 84), (255, 50, 40)
FUJI = T.FUJI
AIKAWA = (139.3247, 35.5283)
AIKAWA_PX = (899, 884)          # 空中写真の aikawa のカットで、拡大する前の愛川町 (赤い矢印の根元) の画素
ISE = T.ISE
R = 6371000.0
K = 0.13
REFF_KM = R / (1 - K) / 1000
CREDIT = ("写真: Syced / Wikimedia Commons (CC0)、空中写真・標高: 国土地理院、衛星画像: NASA Blue Marble (NASA GIBS)、人口: 総務省統計局「令和2年国勢調査」"
          "1kmメッシュ、境界: jp-admin-2026-09、VOICEVOX:四国めたん")

_fonts: dict = {}


def relief(lon0, lat0, lon1, lat1, out_w, out_h):
    dem = T.dem_mosaic(lon0, lat0, lon1, lat1)
    px_m = (lon1 - lon0) * 111320 * math.cos(math.radians((lat0 + lat1) / 2)) / dem.shape[1]
    hs = T.shade(dem, px_m)
    land = dem > 0
    t = np.clip(dem / 2500.0, 0, 1)[..., None]
    low, high = np.array((214, 220, 196), float), np.array((150, 132, 108), float)
    col = (low * (1 - t) + high * t) * (0.45 + 0.55 * hs[..., None])
    img = np.where(land[..., None], col, np.array((26, 83, 88), float))
    im = Image.fromarray(img.clip(0, 255).astype(np.uint8)).resize((out_w, out_h), Image.LANCZOS)
    return im


def font(size, bold=False):
    k = (size, bold)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(FONT_B if bold else FONT, size, index=0)
    return _fonts[k]


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def ramp(t, a, d=0.35):
    return ease((t - a) / d)


def pop(t, a, d=0.3):
    """0 -> 1 with a small overshoot: the one thing that should be looked at."""
    u = min(max((t - a) / d, 0.0), 1.0)
    return 1 + 0.18 * math.sin(math.pi * u) if u < 1 else 1.0


def text(d, xy, s, size, fill=WHITE, anchor="la", bold=False, alpha=1.0, stroke=0, ink=None):
    """ink を "lm" のように渡すと、xy を書体の外形でなく、縁取りを含めたインクの外形の点として扱う
    (1 文字目 l/m/r が横、2 文字目 t/m/b が縦)。印の横や下に文字を添えるときに使う。"""
    if alpha <= 0.01:
        return
    fill = tuple(fill[:3]) + (int(255 * alpha),)
    f = font(size, bold)
    if ink:
        x0, y0, x1, y1 = T.ink(s, f, stroke)
        ix = {"l": x0, "m": (x0 + x1 + 1) / 2, "r": x1 + 1}[ink[0]]
        iy = {"t": y0, "m": (y0 + y1 + 1) / 2, "b": y1 + 1}[ink[1]]
        xy, anchor = (int(round(xy[0] - ix)), int(round(xy[1] - iy))), "ls"
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke,
           stroke_fill=(0, 0, 0, int(230 * alpha)) if stroke else None)


def ring(d, cx, cy, r, alpha=1.0, width=10):
    if alpha <= 0.01:
        return
    d.ellipse((cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4), outline=(0, 0, 0, int(220 * alpha)), width=width + 8)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=RED + (int(255 * alpha),), width=width)


def cross(d, cx, cy, r, alpha=1.0, width=18):
    if alpha <= 0.01:
        return
    for s in (1, -1):
        seg = [(cx - r, cy - r * s), (cx + r, cy + r * s)]
        d.line(seg, fill=(0, 0, 0, int(230 * alpha)), width=width + 10)
        d.line(seg, fill=RED + (int(255 * alpha),), width=width)


def dashed(d, p0, p1, col, width, dash=26, gap=18, alpha=1.0):
    x0, y0 = p0
    x1, y1 = p1
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 1:
        return
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    s = 0.0
    while s < L:
        e = min(s + dash, L)
        d.line([(x0 + ux * s, y0 + uy * s), (x0 + ux * e, y0 + uy * e)], fill=tuple(col[:3]) + (int(255 * alpha),),
               width=width)
        s += dash + gap


# ---------------------------------------------------------------- data
class Rays:
    def __init__(self):
        z = np.load(CACHE / "viewshed_z11_k0.13.npz")
        self.az_step = float(z["meta"][2])
        self.d = z["d"] / 1000.0
        self.H = z["H"]
        self.vis = z["vis_top_1.5"]

    def index(self, az):
        return int(round(az / self.az_step)) % self.H.shape[0]

    def profile(self, ia, dmax):
        m = self.d <= dmax
        d = self.d[m]
        h = np.maximum(self.H[ia][m].astype(float), 0) / 1000.0
        return d, h, h - d ** 2 / (2 * REFF_KM)


def ise_point(rays: Rays):
    """A sample in 伊勢市 near its city hall, on land, from which the summit is seen (75% of the city's people are)."""
    az0 = T.azimuth(FUJI, ISE)
    d0 = T.dist_km(FUJI, ISE)
    best = None
    for da in np.arange(-0.2, 0.2001, rays.az_step):
        ia = rays.index(az0 + da)
        for j in np.nonzero((rays.d > d0 - 3) & (rays.d < d0 + 3))[0]:
            if rays.vis[ia, j] and rays.H[ia, j] > 1:
                lat_off = (rays.d[j] - d0)
                score = abs(lat_off) + abs(da) * d0 * math.pi / 180
                if best is None or score < best[0]:
                    best = (score, ia, j)
    return best[1], best[2]


# ---------------------------------------------------------------- cuts
class Photo:
    """Fuji beyond Shibuya, from Roppongi Hills (Syced, CC0, 2023-02-16)."""
    FUJI_PX = (1877, 1099)             # the summit in the 3840 x 2891 photo (measured on the preview)

    def __init__(self):
        self.im = Image.open(HERE / "assets" / "shibuya_fuji_roppongi.jpg").convert("RGB")

    def box(self, u):
        w0, h0 = 3840, 2160
        x0, y0 = 0, 380
        z = 1.0 + 0.32 * u
        w, h = w0 / z, h0 / z
        fx, fy = self.FUJI_PX
        cx = (x0 + w0 / 2) + (fx - (x0 + w0 / 2)) * u * 0.8
        cy = (y0 + h0 / 2) + (fy + 250 - (y0 + h0 / 2)) * u * 0.8
        return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)

    def frame(self, t, a, b):
        u = (t - a) / (b - a)
        bx = self.box(u)
        im = self.im.crop(tuple(int(round(v)) for v in bx)).resize((W, H), Image.LANCZOS)
        sx = W / (bx[2] - bx[0])
        fpx = ((self.FUJI_PX[0] - bx[0]) * sx, (self.FUJI_PX[1] - bx[1]) * sx)
        return im, fpx


class RingsMap:
    """Census mesh dots (one per 1 km cell), rings at 100, 200, 300 km from Fuji growing one by one."""

    def __init__(self):
        import pyarrow.parquet as pq
        import shapely
        lon0, lon1, lat0, lat1 = 129.4, 143.0, 31.0, 41.6
        merc = T.merc
        y1, y0 = float(merc(lat1)), float(merc(lat0))
        sx = (H + 40) / math.degrees(y1 - y0)
        hgt = sx * math.degrees(y1 - y0)
        ox, oy = W - (lon1 - lon0) * sx + 40 - 260, -20      # Fuji nearer the middle than in the thumbnail

        def P(lon, lat):
            return ox + (np.asarray(lon) - lon0) * sx, oy + (y1 - merc(np.asarray(lat))) / (y1 - y0) * hgt

        self.P = P
        im = Image.new("RGB", (W, H), (196, 214, 228))
        dr = ImageDraw.Draw(im)
        for g in pq.read_table(T.PREFS, columns=["geometry"]).column("geometry").to_pylist():
            g = shapely.from_wkb(g) if isinstance(g, (bytes, bytearray)) else g
            for p in getattr(g, "geoms", [g]):
                xs, ys = P(*np.asarray(p.exterior.coords).T)
                if len(xs) > 2:
                    dr.polygon(list(zip(xs, ys)), fill=(236, 233, 226), outline=(150, 160, 170))
        t = pq.read_table(CACHE / "mesh.parquet", columns=["lon", "lat", "pop"])
        lon, lat, popn = (t.column(c).to_numpy() for c in ("lon", "lat", "pop"))
        o = np.argsort(popn)
        o = o[popn[o] > 0]
        xs, ys = P(lon[o], lat[o])
        dots = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(dots)
        for x, y, v in zip(xs, ys, np.log10(popn[o])):
            r = 0.7 + 0.45 * v
            dd.ellipse((x - r, y - r, x + r, y + r), fill=(36, 92, 118, int(np.clip(30 + 60 * v, 30, 255))))
        im.paste(dots, (0, 0), dots)
        self.bg = im
        self.fuji = tuple(float(v) for v in P(*FUJI))

    def circle(self, km):
        pts = []
        la1, lo1 = math.radians(FUJI[1]), math.radians(FUJI[0])
        dr_ = km * 1000 / R
        for b in np.linspace(0, 360, 241):
            br = math.radians(b)
            la2 = math.asin(math.sin(la1) * math.cos(dr_) + math.cos(la1) * math.sin(dr_) * math.cos(br))
            lo2 = lo1 + math.atan2(math.sin(br) * math.sin(dr_) * math.cos(la1),
                                   math.cos(dr_) - math.sin(la1) * math.sin(la2))
            x, y = self.P(math.degrees(lo2), math.degrees(la2))
            pts.append((float(x), float(y)))
        return pts

    def frame(self, t, a, b):
        im = self.bg.copy().convert("RGBA")
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        for k, km in enumerate((100, 200, 300)):
            t0 = a + 0.5 + k * 0.75
            u = ease((t - t0) / 0.6)
            if u <= 0:
                continue
            pts = self.circle(km * u)
            for p, q in zip(pts[::2], pts[1::2]):
                d.line([p, q], fill=(210, 30, 30, 255), width=8)
            if u > 0.95:
                x, y = pts[0]
                text(d, (x, y - 12), f"{km}km", 46, fill=RED, anchor="ms", alpha=ramp(t, t0 + 0.55, 0.2),
                     stroke=0)
        fx, fy = self.fuji
        d.polygon([(fx, fy - 34), (fx - 30, fy + 20), (fx + 30, fy + 20)], fill=RED + (255,), outline=(0, 0, 0, 255),
                  width=5)
        text(d, (fx - 40, fy - 20), "富士山", 50, anchor="rs", stroke=5)
        im.alpha_composite(lay)
        return im.convert("RGB")


class Profile:
    """A cross-section between Fuji and a town, apparent heights (the Earth's curve and refraction, k = 0.13)."""

    def __init__(self, rays: Rays, ia, j_town, fuji_left: bool, lo, hi, town, dist_label, pad=60):
        self.d, self.h, self.app = rays.profile(ia, rays.d[j_town] + 0.5)
        self.jt = min(j_town, len(self.d) - 1)
        self.dt = self.d[self.jt]
        self.fuji_left, self.lo, self.hi = fuji_left, lo, hi
        self.town, self.dist_label = town, dist_label
        self.x_f = 200 if fuji_left else W - 200
        self.x_t = W - 200 if fuji_left else 200
        self.pad = pad
        e = self.app[self.jt] + 0.0015                 # the eye, 1.5 m above the ground
        self.eye = (self.dt, e)
        # the line from the eye to the summit, and the first point from the summit where the ground rises above it
        dd = self.d
        line = e + (3.776 - e) * (1 - dd / self.dt)
        blocked = (self.app > line) & (dd > 1.5) & (dd < self.dt - 0.2)
        self.block = dd[np.nonzero(blocked)[0].min()] if blocked.any() else None
        self.bg = self.draw_bg()

    def X(self, dd):
        return self.x_f + (self.x_t - self.x_f) * dd / self.dt

    def Y(self, hh):
        return 120 + (self.hi - hh) / (self.hi - self.lo) * (H - 120 - 190)

    def draw_bg(self):
        im = Image.new("RGB", (W, H))
        dr = ImageDraw.Draw(im)
        top, bot = np.array((60, 110, 180), float), np.array((185, 210, 236), float)
        for yy in range(H):
            u = yy / H
            dr.line([(0, yy), (W, yy)], fill=tuple(int(v) for v in top * (1 - u) + bot * u))
        n = 240
        ds = np.linspace(0, self.dt, n)
        sea = [(self.X(x), self.Y(-x ** 2 / (2 * REFF_KM))) for x in ds]
        dr.polygon(sea + [(self.X(self.dt), H), (self.X(0), H)], fill=(25, 60, 120))
        dr.line(sea, fill=(120, 170, 230), width=4)
        on = self.h > 0
        i = 0
        while i < len(self.d):
            if not on[i]:
                i += 1
                continue
            j = i
            while j < len(self.d) and on[j]:
                j += 1
            seg = [(self.X(x), self.Y(a)) for x, a in zip(self.d[i:j], self.app[i:j])]
            base = [(self.X(self.d[j - 1]), self.Y(-self.d[j - 1] ** 2 / (2 * REFF_KM))),
                    (self.X(self.d[i]), self.Y(-self.d[i] ** 2 / (2 * REFF_KM)))]
            if len(seg) >= 2:
                dr.polygon(seg + base, fill=(60, 82, 52))
                dr.line(seg, fill=(130, 160, 96), width=4)
            i = j
        snow = [(self.X(x), self.Y(a)) for x, a in zip(self.d, self.app) if a > 3.0 and x < 15]
        if len(snow) >= 2:
            dr.polygon(snow, fill=(245, 245, 245))
        return im

    def frame(self, t, t_line0, t_line1, t_mark, a):
        """The line of sight runs from the summit toward the town. It stops at the blocking ridge (× and the ground
        above the line in red), or reaches the town (a ring on the town)."""
        im = self.bg.copy().convert("RGBA")
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        e = self.eye[1]
        ex, ey = self.X(self.eye[0]), self.Y(e)
        sx, sy = self.X(0), self.Y(3.776)

        def line_h(dd):
            return e + (3.776 - e) * (1 - dd / self.dt)

        stop_d = self.block if self.block is not None else self.eye[0]
        u = ease((t - t_line0) / max(0.1, t_line1 - t_line0))
        cur = stop_d * u
        if u > 0:
            p1 = (self.X(cur), self.Y(line_h(cur)))
            d.line([(sx, sy), p1], fill=(0, 0, 0, 230), width=16)
            d.line([(sx, sy), p1], fill=WHITE + (255,), width=8)
        if self.block is not None and t >= t_mark:
            al = ramp(t, t_mark, 0.25)
            m = (self.app > line_h(self.d)) & (self.d > 1.5) & (self.d < self.dt - 0.2)
            idx = np.nonzero(m)[0]
            # the ground above the line, in red
            runs = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1) if len(idx) else []
            for r_ in runs:
                if len(r_) < 2:
                    continue
                top = [(self.X(self.d[j]), self.Y(self.app[j])) for j in r_]
                bot = [(self.X(self.d[j]), self.Y(line_h(self.d[j]))) for j in r_[::-1]]
                d.polygon(top + bot, fill=RED + (int(230 * al),))
            bx, by = self.X(self.block), self.Y(line_h(self.block))
            dashed(d, (bx, by), (ex, ey), (230, 230, 230), 5, alpha=0.8 * al)
            cross(d, bx, by, 34 * pop(t, t_mark), alpha=ramp(t, t_mark, 0.15))
        if self.block is None and u >= 1:
            ring(d, ex, ey, 46 * pop(t, t_line1), alpha=ramp(t, t_line1, 0.15))
        # labels
        d.ellipse((ex - 14, ey - 14, ex + 14, ey + 14), fill=WHITE + (255,), outline=(0, 0, 0, 255), width=5)
        ty = ey + 90 if ey < 800 else ey - 40      # below the point unless that runs into the subtitles
        text(d, (ex, ty), self.town, 64, anchor="ms", alpha=ramp(t, a + 0.1), stroke=6)
        text(d, (sx + (60 if self.fuji_left else -60), sy + 10), "富士山", 64, anchor="lm" if self.fuji_left else "rm",
             alpha=ramp(t, a + 0.1), stroke=6)
        text(d, ((ex + sx) / 2, min(ey, sy) - 40), self.dist_label, 72, fill=YELLOW, anchor="ms",
             alpha=ramp(t, a + 0.3), stroke=6)
        im.alpha_composite(lay)
        return im.convert("RGB"), lay


class Sweep:
    """A beam turns once around Fuji. Along it, red where the summit is seen from the ground (1.5 m), on land.
    The trail fades within 30 degrees, so the whole map is never shown (it is the body's answer)."""
    BOX = (134.9, 32.9, 142.6, 38.3)

    def __init__(self, rays: Rays):
        lon0, lat0, lon1, lat1 = self.BOX
        tx0, ty0 = T.tile_xy(lon0, lat1, 10)
        tx1, ty1 = T.tile_xy(lon1, lat0, 10)
        rel = relief(lon0, lat0, lon1, lat1, W, H)
        self.bg = Image.fromarray((np.asarray(rel).astype(np.float32) * 0.55).astype(np.uint8))

        def P(lon, lat):
            x, y = np.vectorize(lambda a, b: T.tile_xy(a, b, 10))(lon, lat)
            return (x - tx0) / (tx1 - tx0) * W, (y - ty0) / (ty1 - ty0) * H

        self.fuji = tuple(float(v) for v in P(FUJI[0], FUJI[1]))
        # rays every 0.2 degrees, samples every 300 m: their pixels and whether the summit is seen
        step_a = int(round(0.2 / rays.az_step))
        ias = np.arange(0, rays.H.shape[0], step_a)
        js = np.arange(0, len(rays.d), 5)
        self.az = ias * rays.az_step
        dist = rays.d[js] * 1000
        la1, lo1 = math.radians(FUJI[1]), math.radians(FUJI[0])
        br = np.radians(self.az)[:, None]
        dr_ = (dist / R)[None, :]
        la2 = np.arcsin(np.sin(la1) * np.cos(dr_) + np.cos(la1) * np.sin(dr_) * np.cos(br))
        lo2 = lo1 + np.arctan2(np.sin(br) * np.sin(dr_) * np.cos(la1), np.cos(dr_) - np.sin(la1) * np.sin(la2))
        lon, lat = np.degrees(lo2), np.degrees(la2)
        n = 2 ** 10
        x = ((lon + 180) / 360 * n - tx0) / (tx1 - tx0) * W
        y = ((1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * n - ty0) / (ty1 - ty0) * H
        self.x, self.y = x, y
        land = rays.H[np.ix_(ias, js)] > 0
        self.hit = rays.vis[np.ix_(ias, js)] & land
        self.land = land

    def frame(self, t, a, b):
        u = ease((t - a - 0.3) / (b - a - 1.0))
        head = 360 * u
        base = np.asarray(self.bg).astype(np.float32)
        out = base.copy()
        trail = 30.0
        lag = (head - self.az) % 360
        sel = np.nonzero((lag < trail) & (u > 0) & (self.az <= head + 1e-6))[0]
        for i in sel:
            w = 1 - lag[i] / trail
            m = self.hit[i]
            xi = np.clip(self.x[i][m].astype(int), 0, W - 1)
            yi = np.clip(self.y[i][m].astype(int), 0, H - 1)
            for dx in (0, 1):
                for dy in (0, 1):
                    xx, yy = np.clip(xi + dx, 0, W - 1), np.clip(yi + dy, 0, H - 1)
                    out[yy, xx] = out[yy, xx] * (1 - w) + np.array(RED, np.float32) * w
        im = Image.fromarray(out.clip(0, 255).astype(np.uint8)).convert("RGBA")
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        if 0 < u < 1:
            i = int(np.argmin(np.abs(((self.az - head + 180) % 360) - 180)))
            d.line([self.fuji, (self.x[i][-1], self.y[i][-1])], fill=(255, 255, 255, 170), width=3)
        fx, fy = self.fuji
        d.polygon([(fx, fy - 30), (fx - 26, fy + 18), (fx + 26, fy + 18)], fill=WHITE + (255,), outline=(0, 0, 0, 255),
                  width=5)
        im.alpha_composite(lay)
        return im.convert("RGB")


class IseMap:
    """Relief of central Japan (GSI zoom 10): a line runs from Fuji to 伊勢市, then a ring on the town."""
    BOX = (135.55, 33.95, 139.25, 36.05)       # the thumbnail D's extent

    def __init__(self):
        lon0, lat0, lon1, lat1 = self.BOX
        self.tx0, self.ty0 = T.tile_xy(lon0, lat1, 10)
        self.tx1, self.ty1 = T.tile_xy(lon1, lat0, 10)
        self.bg = relief(lon0, lat0, lon1, lat1, W, H)

    def P(self, p):
        x, y = T.tile_xy(p[0], p[1], 10)
        return ((x - self.tx0) / (self.tx1 - self.tx0) * W, (y - self.ty0) / (self.ty1 - self.ty0) * H)


# ---------------------------------------------------------------- assembly
class Opening:
    def __init__(self):
        self.tl = json.loads((HERE / "out" / "timeline.json").read_text())
        self.L = {l["key"]: l for l in self.tl["lines"]}
        self.cuts = self.tl["cuts"]
        rays = Rays()
        self.photo = Photo()
        self.rings = RingsMap()
        self.isemap = IseMap()
        self.sweep = Sweep(rays)
        del rays
        self.fly = sorted((HERE / "out" / "fly" / "frames").glob("*.jpg"))
        self.aik = sorted((HERE / "out" / "aikawa" / "frames").glob("*.jpg"))
        self.end_bg = Image.fromarray((np.asarray(self.sweep.bg).astype(np.float32) * 0.8).astype(np.uint8))

    def at(self, key, kana=None, end=False):
        l = self.L[key]
        if end:
            return l["start"] + l["dur"]
        if kana is None:
            return l["start"]
        return l["start"] + next(x for a, x in l["phrases"] if a.startswith(kana))

    def cut_of(self, t):
        for name, (a, b) in self.cuts.items():
            if a <= t < b:
                return name, a, b
        name = list(self.cuts)[-1]
        return name, *self.cuts[name]

    def frame(self, i):
        t = i / FPS
        name, a, b = self.cut_of(t)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        if name == "photo":
            base, (fx, fy) = self.photo.frame(t, a, b)
            tr = self.at("tokyo", "フジサンガ")
            ring(d, fx, fy + 40, 120 * pop(t, tr), alpha=ramp(t, tr, 0.15))
            text(d, (40, 70), "写真: Syced / Wikimedia Commons (CC0)", 30, alpha=1, bold=True, stroke=3)
        elif name == "fly":
            k = min(int(round((t - a) * FPS)), len(self.fly) - 1)
            base = Image.open(self.fly[k]).convert("RGB")
            tq = self.at("ask", "ナンワリ")
            if t >= tq:
                k = pop(t, tq)
                f1, f2 = font(int(56 * k)), font(int(170 * k))
                s1, s2 = "日本人の", "？割"
                i1, i2 = T.ink(s1, f1, 5), T.ink(s2, f2, 8)
                h1, h2 = i1[3] - i1[1] + 1, i2[3] - i2[1] + 1
                w_ = max(i1[2] - i1[0] + 1, i2[2] - i2[0] + 1)
                gap = int(round(0.35 * h1))
                block_h = h1 + gap + h2
                pad = int(round(0.6 * h1))
                bw, bh = w_ + 2 * int(round(pad * 1.6)) + 12, block_h + 2 * pad + 12
                cx, cy = 1450, 330
                x0, y0 = int(round(cx - bw / 2)), int(round(cy - bh / 2))
                d.rounded_rectangle((x0, y0, x0 + bw - 1, y0 + bh - 1), int(0.12 * bh),
                                    fill=(22, 22, 29, int(225 * ramp(t, tq, 0.12))), outline=(0, 0, 0, 255), width=6)
                top = y0 + 6 + pad
                T.centred(d, s1, f1, x0 + bw / 2, top + h1 / 2, WHITE + (255,), stroke=5, stroke_fill=(0, 0, 0, 230))
                T.centred(d, s2, f2, x0 + bw / 2, top + h1 + gap + h2 / 2, YELLOW + (255,), stroke=8,
                          stroke_fill=(0, 0, 0, 230))
        elif name == "rings":
            base = self.rings.frame(t, a, b)
            # on "異変" the map closes in on Fuji, and 愛川町 gets a red ring and "？"
            t_in = self.at("anomaly")
            z = 1 + 2.2 * ease((t - t_in) / 1.4)
            fx, fy = self.rings.fuji
            cx, cy = 960 + (fx - 960) * min(1, z - 1), 540 + (fy - 540) * min(1, z - 1)
            if z > 1.001:
                w, h = W / z, H / z
                box = (fx - (fx - (cx - w / 2)) , cy - h / 2)
                x0 = fx - (fx - 0) / z if False else fx - w / 2
                y0 = fy - h / 2
                base = base.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.LANCZOS)
            else:
                x0, y0 = 0.0, 0.0

            def S(p):
                return ((p[0] - x0) * z, (p[1] - y0) * z)

            ta = self.at("anomaly", "イヘンガ")
            if t >= ta:
                x, y = S(tuple(float(v) for v in self.rings.P(*AIKAWA)))
                ring(d, x, y, 60 * pop(t, ta), alpha=ramp(t, ta, 0.12), width=10)
                text(d, (x + 70, y - 30), "？", int(130 * pop(t, ta)), fill=RED, anchor="ls",
                     alpha=ramp(t, ta, 0.12), stroke=8)
        elif name == "aikawa":
            k = min(int(round((t - a) * FPS)), len(self.aik) - 1)
            base = Image.open(self.aik[k]).convert("RGB")
            u = (t - a) / (b - a)
            zf = 2 ** (0.12 * u)

            def S(p):
                return (960 + (p[0] - 960) * zf, 540 + (p[1] - 540) * zf)

            tk = self.at("aikawa", "ゴジュウ")
            if t >= tk:
                s = pop(t, tk)
                x, y = S((1330, 600))
                T.boxed(d, "56km", font(int(76 * s)), cx=x, cy=y, fill=(220, 30, 30, 255), col=WHITE + (255,),
                        outline=(0, 0, 0, 255))
            tn = self.at("aikawa", "カナガワケン")
            x, y = S(AIKAWA_PX)
            text(d, (x + 40, y), "神奈川県愛川町", 64, ink="lm", alpha=ramp(t, tn, 0.25), stroke=6)
            tm = self.at("aikawa", "ミエマセン")
            x, y = S((1018, 392))
            cross(d, x, y, 44 * pop(t, tm), alpha=ramp(t, tm, 0.12))
        elif name == "ise":
            base = self.isemap.bg.copy()
            f, i_ = self.isemap.P(FUJI), self.isemap.P(ISE)
            t0, t1 = self.at("ise", "ニヒャク"), self.at("ise", "ハナレテ") + 0.4
            u = ease((t - t0) / (t1 - t0))
            if u > 0:
                p1 = (f[0] + (i_[0] - f[0]) * u, f[1] + (i_[1] - f[1]) * u)
                dashed(d, f, p1, WHITE, 10)
            d.polygon([(f[0], f[1] - 40), (f[0] - 38, f[1] + 26), (f[0] + 38, f[1] + 26)], fill=WHITE + (255,),
                      outline=(0, 0, 0, 255), width=6)
            text(d, (f[0], f[1] + 90), "富士山", 64, anchor="ms", stroke=6)
            if u > 0.3:
                mx, my = (f[0] + i_[0]) / 2, (f[1] + i_[1]) / 2
                text(d, (mx + 30, my + 90), "208km", 80, fill=YELLOW, anchor="ms", alpha=ramp(t, t0 + 0.4, 0.3),
                     stroke=7)
            tn = self.at("ise", "ミエケン")
            d.ellipse((i_[0] - 18, i_[1] - 18, i_[0] + 18, i_[1] + 18), fill=WHITE + (int(255 * ramp(t, tn, 0.2)),),
                      outline=(0, 0, 0, int(255 * ramp(t, tn, 0.2))), width=6)
            text(d, (i_[0], i_[1] + 92), "三重県伊勢市", 72, anchor="ms", alpha=ramp(t, tn, 0.25), stroke=6)
            tm = self.at("ise", "ミエマス")
            ring(d, i_[0], i_[1], 50 * pop(t, tm), alpha=ramp(t, tm, 0.12))
        elif name == "sweep":
            base = self.sweep.frame(t, a, b)
        else:  # promise: the two towns, and the series' name
            base = self.end_bg.copy()
            sw = self.sweep
            lon0, lat0, lon1, lat1 = sw.BOX

            def P(p):
                tx0, ty0 = T.tile_xy(lon0, lat1, 10)
                tx1, ty1 = T.tile_xy(lon1, lat0, 10)
                x, y = T.tile_xy(p[0], p[1], 10)
                return ((x - tx0) / (tx1 - tx0) * W, (y - ty0) / (ty1 - ty0) * H)

            fx, fy = P(FUJI)
            d.polygon([(fx, fy - 30), (fx - 26, fy + 18), (fx + 26, fy + 18)], fill=WHITE + (255,),
                      outline=(0, 0, 0, 255), width=5)
            ax, ay = P(AIKAWA)
            ix, iy = P(ISE)
            tA, tI = self.at("promise", "チカイ"), self.at("promise", "トオイ")
            cross(d, ax, ay, 30 * pop(t, tA), alpha=ramp(t, tA, 0.12), width=14)
            text(d, (ax + 30 + 22, ay), "愛川町 56km", 56, ink="lm", alpha=ramp(t, tA, 0.2), stroke=6)
            ring(d, ix, iy, 34 * pop(t, tI), alpha=ramp(t, tI, 0.12), width=10)
            text(d, (ix, iy + 34 + 22), "伊勢市 208km", 56, ink="mt", alpha=ramp(t, tI, 0.2), stroke=6)
            ts = self.at("promise", "フジサンノ")
            if t >= ts:
                k = pop(t, ts)
                T.boxed(d, "地理異変探索室", font(int(110 * k)), cx=W / 2, cy=190,
                        fill=(140, 16, 20, int(235 * ramp(t, ts, 0.12))), col=WHITE + (255,), outline=(0, 0, 0, 255))
        im = base.convert("RGBA")
        # subtitles
        for l in self.tl["lines"]:
            if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
                s = l["text"]
                size = 46 if font(46).getlength(s) < W - 120 else int(46 * (W - 120) / font(46).getlength(s))
                text(d, (W / 2, 1010), s, size, anchor="ms", stroke=5)
        # the credit bar, always at the bottom
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        f = font(15, True)
        size = 15 if f.getlength(CREDIT) < W - 40 else int(15 * (W - 40) / f.getlength(CREDIT))
        T.centred(d, CREDIT, font(size, True), W / 2, H - 15, (160, 172, 196, 255))
        im.alpha_composite(lay)
        return im.convert("RGB")


def audio(tl, out: Path):
    rate, total = 24000, tl["total"]
    track = None
    for l in tl["lines"]:
        with wave.open(str(HERE / l["wav"])) as w:
            rate = w.getframerate()
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
        if track is None:
            track = np.zeros(int(rate * (total + 1)), np.float32)
        i = int(l["start"] * rate)
        track[i:i + len(a)] += a[: len(track) - i]
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(np.clip(track, -32768, 32767).astype(np.int16).tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    args = ap.parse_args()
    op = Opening()
    tl = op.tl
    n = int(round(tl["total"] * FPS))
    if args.stills:
        ts = np.arange(0, tl["total"], args.stills)
        sheet = Image.new("RGB", (4 * 480, math.ceil(len(ts) / 4) * 270))
        for k, t in enumerate(ts):
            sheet.paste(op.frame(int(t * FPS)).resize((480, 270), Image.LANCZOS), ((k % 4) * 480, (k // 4) * 270))
        sheet.save(HERE / "out" / "compose-stills.jpg", quality=88)
        print(HERE / "out" / "compose-stills.jpg")
        return
    out = HERE / "candidates"
    out.mkdir(exist_ok=True)
    wav = HERE / "out" / "narration.wav"
    audio(tl, wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", "-c:a", "libmp3lame",
           "-b:a", "192k", "-shortest", str(out / "opening.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(op.frame(i).tobytes())
    p.stdin.close()
    p.wait()
    print("== done ==", out / "opening.mp4", n / FPS)


if __name__ == "__main__":
    main()
