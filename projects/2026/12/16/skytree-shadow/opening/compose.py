"""Put the opening together: four cuts timed to the narration, subtitles, the credit bar and the voice.

    python3 compose.py [--stills 2]     # --stills: a contact sheet every N seconds instead of the video

Reads out/voice/timing.json (narration.py), the 3D layers of sun3d_blender.py (out/sun3d_b: the morning seen past the
tower from the south-east; out/sun3d_day: the whole day from above), out/kanto_photo.png (kanto_base.py) and the
Exploration data trial/out/winter_minutes.json (trial/shadow.py: the sun and the shadow's tip every minute).
Writes candidates/opening.mp4 (1920x1080, 30 fps, H.264 + MP3 so VS Code can play it).

Cuts (keys from narration.py):
  city3d   anomaly, tower   3D, 7:25 to 8:03: the tower's shadow runs away from the camera and shortens; it is dark
                            at the foot and fades out partway. On 消える, a red ring and "？" where half the sun is hidden.
  kanto    far, fade, speed the Kanto photo map at 6:50: the geometric shadow (white dashes) draws out to the hill in
                            ときがわ町の尾根, 65 km; then the shadow one sees (black, as dark as the share of the sun it hides) and
                            a red ring and "？" where it fades; then the clock runs and the tip races back to the city.
  day3d    calc             3D from above, 8:10 to 15:50: the shadow turns from north-west to north-east (a sundial).
  promise  promise          back to the 3D morning, slow push to the tower; the series' name.
Kept for the body: the visible length (about 15 km), the reason (the sun is a disc and the tower thin), the speed in
numbers (325 km/h), the evening's 71 km.
Colours: red = "look here" (rings, "？"), yellow = distances and the clock, white = the geometric shadow, black = the
shadow one sees.
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
IDEA = HERE.parent
Image.MAX_IMAGE_PIXELS = None

W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
WHITE, YELLOW, RED = (255, 255, 255), (255, 238, 84), (235, 36, 36)
SUN = np.array([255, 238, 84], float)
SHADE = np.array([43, 61, 143], float)
SKYTREE = (139.8107, 35.710063)              # lon, lat
MOROYAMA = (139.18070114, 35.99199748)       # the tip at 6:49:48: the ridge in Tokigawa (winter_minutes.json, terrain_634_pt)
TOWNS = [("川越市", (139.4856, 35.9251)), ("志木市", (139.5803, 35.8366)), ("和光市", (139.6125, 35.7812)),
         ("板橋区", (139.7094, 35.7512))]     # the city and ward offices on the morning's path (findings.md)
LEAD = 0.25                                  # a cut starts this long before its first line
CREDIT = ("3D 都市モデル: PLATEAU (国土交通省) を加工、スカイツリー: 公開資料の寸法から作成した模型、空中写真: 地理院タイル (全国最新写真) を加工、"
          "太陽: NOAA の式で計算、VOICEVOX:四国めたん")
SUN_HALF = math.radians(0.2665)
# the opaque (steel) width of the LOD3 Skytree seen from the morning sun (azimuth 125 degrees), every 1 m, as the
# research uses it (../trial/tower_width.py writes it, ../trial/shadow.py width_seen smooths it over the sun's disc)
_TW = np.loadtxt(Path(__file__).resolve().parent.parent / "trial" / "out" / "tower_width.csv", delimiter=",", skiprows=1)
TOWER_WIDTH = list(zip(_TW[:, 0], _TW[:, 1]))

_fonts: dict = {}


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


def ink(s, f, stroke=0):
    """The drawn pixels' box (x0, y0, x1, y1) of s at (0, 0) with anchor "ls" (not the font's box)."""
    l, t, r, b = f.getbbox(s, anchor="ls", stroke_width=stroke)
    m = 8
    im = Image.new("L", (int(r - l) + 2 * m, int(b - t) + 2 * m), 0)
    ImageDraw.Draw(im).text((m - l, m - t), s, font=f, fill=255, anchor="ls", stroke_width=stroke, stroke_fill=255)
    bb = im.point(lambda v: 255 if v >= 128 else 0).getbbox()
    ox, oy = m - l, m - t
    return bb[0] - ox, bb[1] - oy, bb[2] - 1 - ox, bb[3] - 1 - oy


def text(d, xy, s, size, fill=WHITE, anchor="la", bold=False, alpha=1.0, stroke=0, ink_at=None):
    """ink_at like "lm" places xy on the ink's box (first letter l/m/r across, second t/m/b down)."""
    if alpha <= 0.01:
        return
    fill = tuple(fill[:3]) + (int(255 * alpha),)
    f = font(size, bold)
    if ink_at:
        x0, y0, x1, y1 = ink(s, f, stroke)
        ix = {"l": x0, "m": (x0 + x1 + 1) / 2, "r": x1 + 1}[ink_at[0]]
        iy = {"t": y0, "m": (y0 + y1 + 1) / 2, "b": y1 + 1}[ink_at[1]]
        xy, anchor = (int(round(xy[0] - ix)), int(round(xy[1] - iy))), "ls"
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke,
           stroke_fill=(0, 0, 0, int(230 * alpha)) if stroke else None)


def boxed(d, s, f, cx, cy, fill, col=WHITE, outline=(0, 0, 0, 255), ow=6, pad=0.36, radius=0.3):
    """One line in a rounded box, equal ink margins top and bottom, and left and right (whole pixels)."""
    x0, y0, x1, y1 = ink(s, f)
    w, h = x1 - x0 + 1, y1 - y0 + 1
    py = int(round(pad * h))
    px = int(round(py * 1.6))
    bw, bh = w + 2 * (px + ow), h + 2 * (py + ow)
    rx0, ry0 = int(round(cx - bw / 2)), int(round(cy - bh / 2))
    d.rounded_rectangle((rx0, ry0, rx0 + bw - 1, ry0 + bh - 1), radius=int(radius * bh), fill=fill, outline=outline,
                        width=ow)
    d.text((rx0 + ow + px - x0, ry0 + ow + py - y0), s, font=f, fill=col, anchor="ls")


def ring(d, cx, cy, r, alpha=1.0, width=10):
    if alpha <= 0.01 or r <= 1:
        return
    d.ellipse((cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4), outline=(0, 0, 0, int(220 * alpha)), width=width + 8)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=RED + (int(255 * alpha),), width=width)


def question(d, x, y, t, ta, size=120):
    text(d, (x, y), "？", int(size * pop(t, ta)), fill=RED, anchor="ls", alpha=ramp(t, ta, 0.12), stroke=8)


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
        seg = [(x0 + ux * s, y0 + uy * s), (x0 + ux * e, y0 + uy * e)]
        d.line(seg, fill=(0, 0, 0, int(200 * alpha)), width=width + 6)
        d.line(seg, fill=tuple(col[:3]) + (int(255 * alpha),), width=width)
        s += dash + gap


def clock_label(d, jst_min, alpha=1.0):
    """The clock in the top-right corner: the day and the time (yellow, one meaning: time and distance)."""
    hh, mm = int(jst_min // 60), int(jst_min % 60)
    text(d, (W - 60, 70), "12月22日 冬至", 44, anchor="ra", alpha=alpha, stroke=5)
    text(d, (W - 60, 175), f"{hh}:{mm:02d}", 96, fill=YELLOW, anchor="ra", alpha=alpha, stroke=7)


# ---------------------------------------------------------------- shadow physics (trial/shadow.py)
def width_at(h):
    hs, ws = zip(*TOWER_WIDTH)
    return np.interp(h, hs, ws, left=60.0, right=0.0)


def blocked_fraction(w, s):
    x = np.clip((w / 2) / (s * math.tan(SUN_HALF)), 0, 1)
    return (2 / math.pi) * (np.arcsin(x) + x * np.sqrt(1 - x * x))


def _seen_table(max_rv=120):
    """trial/shadow.py's: the width averaged over the sun's disc as it spreads up and down the tower (radius 0..120 m)."""
    w = _TW[:, 1]
    pad = np.concatenate([np.full(max_rv, w[0]), w, np.zeros(max_rv)])
    rows = [w.copy()]
    for rv in range(1, max_rv + 1):
        k = np.arange(-rv, rv + 1)
        wt = np.sqrt(np.clip(1 - (k / (rv + 0.5)) ** 2, 0, 1))
        rows.append(np.convolve(pad, wt / wt.sum(), mode="same")[max_rv:max_rv + len(w)])
    return np.array(rows)


_SEEN = _seen_table()


def width_seen(h, s, alt_deg):
    h = np.clip(np.asarray(h, dtype=float), 0, len(_TW) - 1.001)
    rv = np.asarray(s, dtype=float) * math.tan(SUN_HALF) / math.cos(math.radians(alt_deg))
    ri = np.clip(np.rint(rv), 0, len(_SEEN) - 1).astype(int)
    i0 = np.floor(h).astype(int)
    fr = h - i0
    return _SEEN[ri, i0] * (1 - fr) + _SEEN[ri, i0 + 1] * fr


def seen_darkness(D, alt_deg):
    """The share of the sun's disc hidden at ground distance D (m) from the foot, flat ground, apparent altitude."""
    h = np.asarray(D, float) * math.tan(math.radians(alt_deg))
    s = np.maximum(h / math.sin(math.radians(alt_deg)), 1e-6)
    f = blocked_fraction(width_seen(h, s, alt_deg), s)
    return np.where(h <= 634, f, 0.0)


# ---------------------------------------------------------------- 3D layers
def tone(color, light):
    """tokyo-sky-view-factor's sun3d tone: shaded parts darker and navy, lit parts a touch warm."""
    k = np.clip(light / 0.8, 0, 1)[..., None]
    base = color * (0.38 + 0.70 * k)
    base = base * (1 - 0.40 * (1 - k)) + SHADE * 0.40 * (1 - k)
    base = base * (1 - 0.10 * k) + SUN * 0.10 * k
    return np.clip(base, 0, 255)


class Layers3D:
    def __init__(self, d: Path, sun_json: Path):
        c4 = np.asarray(Image.open(d / "color.png").convert("RGBA")).astype(np.float32)
        self.color, self.alpha = c4[..., :3], c4[..., 3:] / 255
        y = np.linspace(0, 1, c4.shape[0], dtype=np.float32)[:, None, None]
        self.sky = np.array([120, 145, 190], np.float32) * (1 - y) + np.array([235, 205, 175], np.float32) * y
        self.files = sorted(d.glob("light_*.png"))
        sun = json.loads(sun_json.read_text())
        self.idx = [int(p.stem.split("_")[1]) for p in self.files]
        self.mins = [sun["jst_min"][i] for i in self.idx]
        pp = d / "points_px.json"
        self.points = json.loads(pp.read_text()) if pp.exists() else None
        self._cache: dict = {}

    def light(self, k):
        if k not in self._cache:
            if len(self._cache) > 6:
                self._cache.pop(next(iter(self._cache)))
            self._cache[k] = np.asarray(Image.open(self.files[k]).convert("L")).astype(np.float32) / 255
        return self._cache[k]

    def at(self, jst_min):
        x = float(np.interp(jst_min, self.mins, np.arange(len(self.mins))))
        i = min(int(x), len(self.files) - 2)
        w = x - i
        L = self.light(i) * (1 - w) + self.light(i + 1) * w
        img = tone(self.color, L) * self.alpha + self.sky * (1 - self.alpha)
        return Image.fromarray(img.astype(np.uint8))

    def point(self, jst_min, which=0):
        """Image pixel of the shadow's end at that time: which 0 = half the sun hidden, 1 = the umbra's end."""
        xs = [self.points[2 * i + which] for i in self.idx]
        return (float(np.interp(jst_min, self.mins, [p[0] for p in xs])),
                float(np.interp(jst_min, self.mins, [p[1] for p in xs])))


def zoom_crop(img, z, cx, cy):
    """Scale img by z about (cx, cy) in its own pixels, keeping (cx, cy) where it is."""
    if z <= 1.0001:
        return img
    w, h = W / z, H / z
    x0, y0 = cx - cx / z, cy - cy / z
    return img.transform((W, H), Image.AFFINE, (w / W, 0, x0, 0, h / H, y0), resample=Image.BICUBIC)


# ---------------------------------------------------------------- Kanto map
class Kanto:
    """The GSI photo at z12 in Web Mercator, darkened, viewed through a moving window."""

    def __init__(self):
        meta = json.loads((HERE / "out" / "kanto_photo.json").read_text())
        self.z, self.px0, self.py0 = meta["z"], meta["px0"], meta["py0"]
        src = np.asarray(Image.open(HERE / "out" / "kanto_photo.png").convert("RGB")).astype(np.float32)
        grey = src.mean(axis=2, keepdims=True)
        dark = (src * 0.6 + grey * 0.4) * 0.85 + np.array([22, 22, 29], np.float32)
        self.img = Image.fromarray(np.clip(dark, 0, 255).astype(np.uint8))
        self.wm = json.loads((IDEA / "trial" / "out" / "winter_minutes.json").read_text())

    def merc(self, lon, lat):
        n = 256 * 2 ** self.z
        return ((lon + 180) / 360 * n - self.px0,
                (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n - self.py0)

    def view(self, centre_lonlat, km_across):
        cx, cy = self.merc(*centre_lonlat)
        m_per_px = 40075016.7 * math.cos(math.radians(35.75)) / (256 * 2 ** self.z)
        s = km_across * 1000 / m_per_px / W        # source px per output px
        x0, y0 = cx - W / 2 * s, cy - H / 2 * s
        bg = self.img.transform((W, H), Image.AFFINE, (s, 0, x0, 0, s, y0), resample=Image.BILINEAR)

        def P(lon, lat):
            x, y = self.merc(lon, lat)
            return ((x - x0) / s, (y - y0) / s)
        return bg, P, m_per_px * s

    def row(self, jst_min):
        return min(self.wm, key=lambda r: abs(r["jst_min"] - jst_min))

    def tip(self, jst_min):
        """The geometric tip (terrain, curvature) at a fractional minute, interpolated between the minutes."""
        a = [r for r in self.wm if r["jst_min"] <= jst_min][-1]
        b = next((r for r in self.wm if r["jst_min"] > jst_min), a)
        def ll(r):
            p = r.get("terrain_634_pt")
            if p:
                return p[1], p[0]
            return r["flat_634_lon"], r["flat_634_lat"]
        (lo0, la0), (lo1, la1) = ll(a), ll(b)
        u = 0.0 if b is a else (jst_min - a["jst_min"]) / (b["jst_min"] - a["jst_min"])
        return lo0 + (lo1 - lo0) * u, la0 + (la1 - la0) * u


def dest(lon, lat, bearing, dist_m):
    b = math.radians(bearing)
    return (lon + dist_m * math.sin(b) / (111_320 * math.cos(math.radians(lat))), lat + dist_m * math.cos(b) / 110_950)


# ---------------------------------------------------------------- the opening
class Opening:
    def __init__(self):
        self.tl = json.loads((HERE / "out" / "voice" / "timing.json").read_text())
        self.L = {l["key"]: l for l in self.tl["lines"]}
        keys = [("city3d", "anomaly"), ("kanto", "far"), ("day3d", "calc"), ("promise", "promise")]
        starts = [0.0] + [self.L[k]["start"] - LEAD for _, k in keys[1:]]
        ends = starts[1:] + [self.tl["total"]]
        self.cuts = {n: (a, b) for (n, _), a, b in zip(keys, starts, ends)}
        self.morning = Layers3D(HERE / "out" / "sun3d_b", HERE / "out" / "work" / "sun.json")
        day = HERE / "out" / "sun3d_day"
        self.day = Layers3D(day, HERE / "out" / "work" / "sun_day.json") if (day / "color.png").exists() else None
        self.kanto = Kanto()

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

    # 3D morning: 7:25 to 8:03, slowing toward the end; after about 8:10 the shortened shadow hides behind the tower
    # in this view, so the ring on 消える lands near 8:00 while the shadow's end is still in sight above the tower
    def morning_min(self, t, a, b):
        u = (t - a) / (b - a)
        return 7 * 60 + 25 + 38 * (1 - (1 - u) ** 1.4)

    def frame(self, i):
        t = i / FPS
        name, a, b = self.cut_of(t)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        if name == "city3d":
            jm = self.morning_min(t, a, b)
            base = self.morning.at(jm)
            clock_label(d, jm, alpha=ramp(t, 0.3, 0.4))
            tv = self.at("tower", "キエル")
            if t >= tv:
                x, y = self.morning.point(jm, 0)
                ring(d, x, y, 46 * pop(t, tv), alpha=ramp(t, tv, 0.12))
                question(d, x + 56, y - 20, t, tv, 110)
        elif name == "kanto":
            base = self.kanto_frame(d, t, a, b)
        elif name == "day3d":
            u = (t - a) / (b - a)
            jm = min(8 * 60 + 10 + 460 * ease(u * 1.05), 15 * 60 + 50)
            base = self.day.at(jm) if self.day else self.morning.at(8 * 60 + 3)
            clock_label(d, jm)
        else:  # promise: the morning's last image, a slow push to the tower, and the series' name
            u = (t - a) / (b - a)
            base = zoom_crop(self.morning.at(8 * 60 + 3), 1 + 0.25 * ease(u), 965, 560)
            ts = self.at("promise", "イヘンオ")
            if t >= ts:
                k = pop(t, ts)
                boxed(d, "地理異変探索室", font(int(110 * k)), W / 2, 190,
                      fill=(140, 16, 20, int(235 * ramp(t, ts, 0.12))))
        im = base.convert("RGBA")
        for l in self.tl["lines"]:
            if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
                s = l["text"]
                size = 46 if font(46).getlength(s) < W - 120 else int(46 * (W - 120) / font(46).getlength(s))
                text(d, (W / 2, 1010), s, size, anchor="ms", stroke=5)
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        f = font(15, True)
        size = 15 if f.getlength(CREDIT) < W - 40 else int(15 * (W - 40) / f.getlength(CREDIT))
        text(d, (W / 2, H - 15), CREDIT, size, fill=(160, 172, 196), anchor="mm", bold=True)
        im.alpha_composite(lay)
        return im.convert("RGB")

    def kanto_frame(self, d, t, a, b):
        K = self.kanto
        tf, tfa, tsp = self.at("far"), self.at("fade"), self.at("speed")
        # the window: the whole line from the tower to 毛呂山町, then a little closer for the race
        zin = ease((t - tsp) / 1.2)
        centre = (139.48 + 0.06 * zin, 35.855 - 0.02 * zin)
        bg, P, m_per_px = K.view(centre, 100 - 18 * zin)
        st = P(*SKYTREE)
        # time: 6:50 until the race; the race runs the clock 6:50 -> 7:40 (slow at first: the tip is fast then)
        race_u = ease((t - (tsp + self.L["speed"]["phrases"][2][1] - 0.2)) / 4.6)
        jm = 6 * 60 + 50 + 50 * race_u ** 1.9
        clock_label(d, jm, alpha=ramp(t, a, 0.3))
        row = K.row(max(jm, 6 * 60 + 50))
        tip_ll = K.tip(max(jm, 6 * 60 + 50))
        tip = P(*tip_ll)
        # 1. the geometric shadow: white dashes from the tower to the tip, drawn on "埼玉県の丘まで"
        t0, t1 = self.at("far", "サイタマ") - 1.2, self.at("far", "ロクジュウ") + 0.3
        u = ease((t - t0) / (t1 - t0))
        if u > 0:
            end = (st[0] + (tip[0] - st[0]) * u, st[1] + (tip[1] - st[1]) * u)
            dashed(d, st, end, WHITE, 8)
        # 2. the shadow one sees: black, as dark as the share of the sun it hides (half-sun ends where the ring goes)
        tv0 = self.at("fade", "メニ")
        if t >= tv0:
            grow = ease((t - tv0) / 1.6)
            bearing, alt = row["bearing"], row["app_alt"]
            Lmax = 30000.0 * grow
            Ds = np.arange(0, Lmax, 150.0)
            f = seen_darkness(Ds, alt)
            for D0, ff in zip(Ds, f):
                if ff < 0.02:
                    continue
                p0 = P(*dest(*SKYTREE, bearing, D0))
                p1 = P(*dest(*SKYTREE, bearing, D0 + 170))
                d.line([p0, p1], fill=(0, 0, 0, int(250 * min(1.0, ff * 1.15))), width=18)
            if t < tsp - 0.2:
                pl = P(*dest(*SKYTREE, bearing, 7000))
                text(d, (pl[0] + 26, pl[1] + 30), "目に見える影", 44, alpha=ramp(t, tv0 + 0.6, 0.3), stroke=6,
                     ink_at="lt")
            tb = self.at("fade", "ボヤケテ")
            if tb <= t < tsp - 0.2:
                pe = P(*dest(*SKYTREE, bearing, row["half_end"]))
                ring(d, pe[0], pe[1], 40 * pop(t, tb), alpha=ramp(t, tb, 0.12))
                question(d, pe[0] - 40, pe[1] - 56, t, tb, 100)
        # labels of the far phase
        if u > 0.3 and t < tsp - 0.2:
            mx, my = (st[0] + tip[0]) / 2, (st[1] + tip[1]) / 2
            text(d, (mx + 10, my - 40), "65km", 84, fill=YELLOW, anchor="ms", alpha=ramp(t, t1 - 0.5, 0.3), stroke=7)
            text(d, (mx - 120, my + 70), "計算上の影の先", 40, alpha=ramp(t, t1 - 0.3, 0.3), stroke=5, anchor="ms")
        tn = self.at("far", "サイタマ")
        if tn <= t < tsp - 0.2:
            text(d, (tip[0], tip[1] - 34), "埼玉県ときがわ町", 56, anchor="ms", alpha=ramp(t, tn, 0.25), stroke=6)
        # 3. the race: the tip (red, look here) with a short trail, and the dashes shrink behind it
        if t >= tsp - 0.2:
            trail = [P(*K.tip(max(jm - k * 0.6, 6 * 60 + 50))) for k in range(6)]
            for k in range(len(trail) - 1, 0, -1):
                d.line([trail[k], trail[k - 1]], fill=RED + (int(200 * (1 - k / 6)),), width=14)
            rr = 16
            d.ellipse((tip[0] - rr, tip[1] - rr, tip[0] + rr, tip[1] + rr), fill=RED + (255,), outline=(0, 0, 0, 255),
                      width=5)
        # the tower: a white mark and its name
        d.polygon([(st[0], st[1] - 34), (st[0] - 16, st[1] + 10), (st[0] + 16, st[1] + 10)], fill=WHITE + (255,),
                  outline=(0, 0, 0, 255), width=5)
        text(d, (st[0], st[1] + 34), "東京スカイツリー", 46, ink_at="mt", stroke=6)
        # the towns the tip crosses in the race (grey: names only)
        if t >= tsp - 0.2:
            al = ramp(t, tsp, 0.4)
            for name, ll in TOWNS:
                x, y = P(*ll)
                d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(230, 230, 230, int(230 * al)))
                text(d, (x + 14, y + 4), name, 38, fill=(235, 235, 235), alpha=al, stroke=5, ink_at="lt")
        return bg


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
