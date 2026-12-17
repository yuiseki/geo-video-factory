"""Chapter 8: the half-of-Japan circle over a hundred years, and after.

    python render.py              # candidates/ch08.mp4 (1920x1080, 30 fps, H.264 + MP3), as long as voice.wav
    python render.py --stills 2.5 # out/stills.jpg, a contact sheet for checking

Scenes (times come from ../out/ch08/lines.json; inside a line, from the share of its kana):
  map    0     the 2020 circle we found; a bar of years appears at 1920 and the 1920 circle is drawn
  photo  L3    馬籠宿 (中津川市), 1920
  photo  L4    妻籠宿 (南木曽町), 1940 and 1960; the bar steps 1940, 1950, 1960
  map    L4+   the circles of 1940 to 2000, older ones kept faint; 2000 to 2010 the centre jumps north
               (the bar stops for 0.3 s, then the circle snaps to 佐久市 with an arrow, about 120 km)
  chart  L8    the two candidates' radii, 1990 to 2020: south (根羽村) and north (佐久市), crossing; yellow dot
  chart  L11   the radius by year, 254 km (1920) to 198 km (2020), dashed to 171 km (2050, projection)
  photo  L12   八ヶ岳 from 北杜市, 2050
  map    L13   every circle, the centre's track from 1920 to 2050
Kept on screen through the chapter: the panel 測り方 7/7 (all lit), the disclaimer on the approximated circles
(lower left), subtitles and the credit bar. The bar of years shows on maps and photos and is hidden on charts.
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
PROJECT = HERE.parent.parent
TRIAL = PROJECT / "trial"
VOICE = HERE.parent / "out" / "ch08" / "voice.wav"
LINES = HERE.parent / "out" / "ch08" / "lines.json"
LIGHTS = PROJECT / "opening" / "out" / "lights_base.png"
W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
YELLOW, CYAN, RED, WHITE = (255, 238, 84), (120, 214, 255), (255, 70, 60), (255, 255, 255)
GREY, GREY2 = (150, 158, 176), (205, 210, 222)
BG = (22, 22, 29)
R_KM = 6371.0
TOKYO_STATION = (35.6812, 139.7671)

CREDIT_MAP = ("人口: 政府統計の総合窓口(e-Stat)、令和2年国勢調査 1kmメッシュ (総務省統計局)、"
              "国立社会保障・人口問題研究所『人口統計資料集』表12-2・表12-6 を加工して作成")
CREDIT_CHART = ("人口: 国立社会保障・人口問題研究所『人口統計資料集』表12-2・表12-6 (2030〜2050年は2023年の推計)、"
                "政府統計の総合窓口(e-Stat)、令和2年国勢調査 1kmメッシュ (総務省統計局) を加工して作成")
DISCLAIMER = "1920〜2010年と2030〜2050年の円は、都道府県別の人口から作った近似"
PHOTOS = {
    "magome": ("commons:Magome-juku.jpg", "写真: lumoplank / Wikimedia Commons (CC0、切り抜き)",
               "馬籠宿 (岐阜県中津川市)", (0.5, 0.42)),
    "tsumago": ("commons:Looking_down_the_Nakasendō_in_the_central_part_of_the_village,_Tsumago-juku,_Nagiso,_2016.jpg",
                "写真: DimiTalen / Wikimedia Commons (CC0、切り抜き)", "妻籠宿 (長野県南木曽町)", (0.55, 0.45)),
    "yatsu": ("commons:150720_Southern_Yatsugatake_Volcanic_Group_at_Hokuto_Yamanashi_pref_Japan02n.jpg",
              "写真: 663highland / Wikimedia Commons (CC BY 2.5、切り抜き)", "山梨県北杜市から見た八ヶ岳", (0.5, 0.38)),
}

# the seven measures and their centres (STYLE.md); label offsets chosen so they do not collide at this zoom
MEASURES = ["端の円", "陸の重心", "人口の重心", "集まる場所", "半分ずつ", "全員の円", "半分の円"]
PINS = [((32.0412, 138.5193), (16, -24), "la"), ((37.3449, 137.5292), (16, -26), "la"),
        ((35.5677, 137.0557), (-14, -30), "ra"), ((35.5349, 137.7794), (-26, 2), "ra"),
        ((35.4292, 138.2438), (14, -8), "la"), ((30.6527, 138.5063), (16, -24), "la"),
        ((36.232, 138.394), (-14, -40), "ra")]

# the lights: one picture of all of Japan (../opening/out/lights_base.png)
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

    def render(self, base: Image.Image) -> Image.Image:
        s = BASE_K / self.z
        cx = (self.lon - BASE_LON) * COS0 * BASE_K
        cy = (BASE_LAT_MAX - self.lat) * BASE_K
        box = (cx - W / 2 * s, cy - H / 2 * s, cx + W / 2 * s, cy + H / 2 * s)
        return crop_resize(base, box, fill=BG)


# the whole chapter's map: all seven pins (the southern sea one too) above the subtitles, every circle inside
CAM = Camera(33.9, 138.2, 100.0)


def circle_points(lat0, lon0, km, n=180):
    a = km / R_KM
    la0, lo0 = math.radians(lat0), math.radians(lon0)
    out = []
    for i in range(n + 1):
        b = 2 * math.pi * i / n
        la = math.asin(math.sin(la0) * math.cos(a) + math.cos(la0) * math.sin(a) * math.cos(b))
        lo = lo0 + math.atan2(math.sin(b) * math.sin(a) * math.cos(la0), math.cos(a) - math.sin(la0) * math.sin(la))
        out.append((math.degrees(la), math.degrees(lo)))
    return out


def pin(d, px, py, r=22, fill=YELLOW, alpha=1.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    f, o = tuple(fill[:3]) + (a,), (22, 22, 29, a)
    cx, cy = px, py - r * 2.1
    d.polygon([(px, py), (cx - r * 0.78, cy + r * 0.6), (cx + r * 0.78, cy + r * 0.6)], fill=f, outline=o, width=2)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=f, outline=o, width=2)
    d.polygon([(px, py - 3), (cx - r * 0.7, cy + r * 0.55), (cx + r * 0.7, cy + r * 0.55)], fill=f)


def polyline(d, pts, colour, alpha, width, dashed=False, dash=14, gap=10, shadow=True):
    """A line through pts; dashed by length along it."""
    if alpha <= 0.01 or len(pts) < 2:
        return
    segs = []
    if not dashed:
        segs = [pts]
    else:
        acc, on, cur = 0.0, True, [pts[0]]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0)
            s = 0.0
            while s < L:
                left = (dash if on else gap) - acc
                step = min(left, L - s)
                s += step
                acc += step
                p = (x0 + (x1 - x0) * s / max(L, 1e-9), y0 + (y1 - y0) * s / max(L, 1e-9))
                if on:
                    cur.append(p)
                if acc >= (dash if on else gap) - 1e-9:
                    if on and len(cur) > 1:
                        segs.append(cur)
                    on, acc, cur = not on, 0.0, [p]
        if on and len(cur) > 1:
            segs.append(cur)
    for s in segs:
        if shadow:
            d.line(s, fill=(22, 22, 29, int(150 * alpha)), width=width + 4, joint="curve")
    for s in segs:
        d.line(s, fill=tuple(colour[:3]) + (int(255 * alpha),), width=width, joint="curve")


def arrow_head(d, p0, p1, colour, alpha, size=26):
    (x0, y0), (x1, y1) = p0, p1
    ang = math.atan2(y1 - y0, x1 - x0)
    pts = [(x1, y1), (x1 - size * math.cos(ang - 0.45), y1 - size * math.sin(ang - 0.45)),
           (x1 - size * math.cos(ang + 0.45), y1 - size * math.sin(ang + 0.45))]
    d.polygon(pts, fill=tuple(colour) + (int(255 * alpha),), outline=(22, 22, 29, int(255 * alpha)))


# ---------------------------------------------------------------- timing
class Timing:
    def __init__(self):
        tl = json.loads(LINES.read_text())
        self.lines = tl["lines"]
        self.total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                           "csv=p=0", str(VOICE)], capture_output=True, text=True).stdout)

    def start(self, i):
        return self.lines[i]["start"]

    def end(self, i):
        return self.lines[i]["start"] + self.lines[i]["dur"]

    def at(self, i, kana):
        """When kana is said inside line i, from its share of the line's kana (a pause counts as 2)."""
        k = self.lines[i]["kana"].replace("'", "").replace("/", "").replace("_", "")
        j = k.find(kana)
        assert j >= 0, (i, kana, k)
        w = lambda s: sum(2 if c == "、" else 1 for c in s)
        return self.lines[i]["start"] + self.lines[i]["dur"] * w(k[:j]) / w(k)


# ---------------------------------------------------------------- data
def load_years():
    rows = json.loads((TRIAL / "half_circle_by_year.json").read_text())
    return {int(r["year"]): (r["centre_lat"], r["centre_lon"], r["radius_km"]) for r in rows}


def load_candidates():
    rows = json.loads((TRIAL / "two_candidates_by_year.json").read_text())
    by = {int(r["year"]): r for r in rows}
    years = [1990, 2000, 2010, 2020]
    south = [by[y]["根羽村のあたり"]["radius_km"] for y in years]
    north = [by[y]["佐久市のあたり"]["radius_km"] for y in years]
    assert south == [210.8, 209.9, 208.2, 206.7] and north == [229.8, 220.1, 205.2, 197.8], (south, north)
    return years, south, north


PLACE = {1920: "岐阜県中津川市", 1940: "長野県南木曽町", 1960: "長野県南木曽町", 1970: "根羽村のあたり",
         1980: "根羽村のあたり", 1990: "根羽村のあたり", 2000: "根羽村のあたり", 2010: "佐久市のあたり",
         2020: "佐久市のあたり", 2050: "山梨県北杜市"}


# ---------------------------------------------------------------- photo
class Photo:
    def __init__(self, key):
        root = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
        sys.path.insert(0, str(root / "packages" / "pipeline"))
        from photos import photo_store
        ref, self.credit, self.caption, self.focus = PHOTOS[key]
        self.im = Image.open(photo_store.path(ref)).convert("RGB")

    def frame(self, u):
        """u in 0..1 across the shot: a slow push in toward the focus point."""
        z = 1.0 + 0.09 * ease(u)
        s = max(W / self.im.width, H / self.im.height) * z
        fx, fy = self.focus[0] * self.im.width, self.focus[1] * self.im.height
        vw, vh = W / s, H / s
        # start centred, move a little toward the focus point
        cx = self.im.width / 2 + (fx - self.im.width / 2) * 0.5 * ease(u)
        cy = self.im.height / 2 + (fy - self.im.height / 2) * 0.5 * ease(u)
        cx = min(max(cx, vw / 2), self.im.width - vw / 2)
        cy = min(max(cy, vh / 2), self.im.height - vh / 2)
        return crop_resize(self.im, (cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2), resample=Image.BICUBIC)


# ---------------------------------------------------------------- the chapter
class Chapter:
    def __init__(self):
        T = self.T = Timing()
        self.years = load_years()
        self.cand = load_candidates()
        self.base = CAM.render(Image.open(LIGHTS).convert("RGB"))
        self.photos = {k: Photo(k) for k in PHOTOS}
        self.total = T.total

        # scene cuts
        c_magome = T.at(3, "エドジダイ") - 0.3
        c_tsumago = T.start(4) - 0.1
        c_map2 = T.at(4, "ナギソマチ") + 0.2
        c_chart1 = T.start(8) - 0.2
        c_chart2 = T.start(11) - 0.25
        c_yatsu = T.at(12, "ニセンゴジュウネン") - 0.2
        c_map3 = T.start(13) - 0.2
        self.scenes = [(0.0, "map1"), (c_magome, "magome"), (c_tsumago, "tsumago"), (c_map2, "map2"),
                       (c_chart1, "chart1"), (c_chart2, "chart2"), (c_yatsu, "yatsu"), (c_map3, "map3")]
        self.xfade = 0.4

        # the years: when each circle is drawn, and where the bar's knob is
        t1920 = T.at(1, "センキュウヒャクニジュウネン")
        t1940 = T.at(4, "センキュウヒャクヨンジュウ")
        t1960 = T.at(4, "センキュウヒャクロクジュウ")
        t1950 = (t1940 + t1960) / 2
        t1970 = T.at(5, "センキュウヒャクナナジュウ")
        t2000s = T.at(5, "ニセンネンマデ")
        self.t_jump = T.at(6, "サクシエ")
        self.t_120 = T.at(6, "オヨソ")
        self.t_q = T.start(7)
        ev = {1920: t1920, 1940: t1940, 1950: t1950, 1960: t1960}
        step = (t2000s - t1970) / 3
        for k, y in enumerate((1970, 1980, 1990, 2000)):
            ev[y] = t1970 + step * k
        ev[2010] = self.t_jump
        ev[2020] = T.start(11)             # off screen (charts); the last map shows all of them
        ev[2030] = T.start(12) + 0.8
        ev[2040] = T.start(12) + 1.6
        ev[2050] = T.start(12) + 2.4
        self.events = sorted(ev.items(), key=lambda kv: kv[1])
        glide0 = T.start(6) + 0.4
        kf = [(0.0, 1920.0)]
        for y, t0 in self.events:
            if y == 2010:
                kf += [(glide0, 2000.0), (self.t_jump - 0.3, 2010.0), (self.t_jump, 2010.0)]   # the 0.3 s hold
            elif y > 1920:
                kf += [(t0 - 0.35, kf[-1][1]), (t0, float(y))]
        self.kf = kf
        self.t_bar = T.start(1) + 0.2

        # chart 1: the two candidates
        self.c1_s1990 = c_chart1 + 0.9
        self.c1_n1990 = T.at(8, "センキュウヒャクキュウジュウ")
        self.c1_2000 = T.at(9, "ドンドン")
        self.c1_2010 = T.at(9, "ニセンジュウネンニ")
        self.c1_cross = T.at(9, "オイコシタ")
        self.c1_2020 = self.c1_cross + 1.0
        self.c1_swap = T.at(10, "フタツノ")
        # chart 2: the radius by year
        self.c2_0 = c_chart2 + 0.6
        self.c2_198 = T.at(11, "ヒャクキュウジュウ")
        self.c2_dash0 = T.start(12) + 0.2
        self.c2_dash1 = c_yatsu - 0.6
        # last map: the track
        self.m3_0 = c_map3 + 0.4
        self.m3_1 = T.at(13, "トオキョオ") + 0.6

    # -------------------------------------------------- helpers
    def scene_at(self, t):
        cur = self.scenes[0]
        for s in self.scenes:
            if t >= s[0]:
                cur = s
        return cur

    def bar_year(self, t):
        kf = self.kf
        if t <= kf[0][0]:
            return kf[0][1]
        for (t0, a), (t1, b) in zip(kf, kf[1:]):
            if t <= t1:
                return a if t1 <= t0 else a + (b - a) * ease((t - t0) / (t1 - t0))
        return kf[-1][1]

    def shown(self, t):
        return [(y, t0) for y, t0 in self.events if t >= t0]

    # -------------------------------------------------- frames
    def frame(self, t) -> Image.Image:
        idx = max(i for i, s in enumerate(self.scenes) if t >= s[0])
        name = self.scenes[idx][1]
        img = self.render_scene(name, t)
        # cross-fade from the previous scene
        if idx > 0 and t - self.scenes[idx][0] < self.xfade:
            prev = self.render_scene(self.scenes[idx - 1][1], t)
            img = Image.blend(prev, img, ease((t - self.scenes[idx][0]) / self.xfade))
        img = img.convert("RGBA")
        hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(hud)
        kind = lambda n: "chart" if n.startswith("chart") else ("photo" if n in PHOTOS else "map")
        u = ease((t - self.scenes[idx][0]) / self.xfade) if idx > 0 else 1.0
        k_now, k_prev = kind(name), kind(self.scenes[idx - 1][1]) if idx > 0 else kind(name)
        vis = lambda k: 0.0 if k == "chart" else 1.0
        bar_a = (vis(k_prev) * (1 - u) + vis(k_now) * u) * ramp(t, self.t_bar, 0.4)
        dimp = lambda k: 0.55 if k == "photo" else 1.0
        panel_a = dimp(k_prev) * (1 - u) + dimp(k_now) * u
        self.year_bar(d, t, bar_a)
        self.panel(d, panel_a)
        self.disclaimer(d)
        if name in PHOTOS:
            a = ramp(t, self.scenes[idx][0] + 0.3, 0.4)
            text(d, (48, 756), self.photos[name].caption, 44, alpha=a, stroke=7)
        self.subtitles(d, t)
        credit = self.photos[name].credit if name in PHOTOS else (CREDIT_CHART if name.startswith("chart")
                                                                   else CREDIT_MAP)
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        f = font(15, True)
        size = 15 if f.getlength(credit) < W - 40 else int(15 * (W - 40) / f.getlength(credit))
        text(d, (W / 2, H - 9), credit, size, fill=(160, 172, 196), anchor="ms", bold=True)
        img.alpha_composite(hud)
        return img.convert("RGB")

    def render_scene(self, name, t) -> Image.Image:
        if name in PHOTOS:
            i = [s[1] for s in self.scenes].index(name)
            t0 = self.scenes[i][0]
            t1 = self.scenes[i + 1][0] + self.xfade if i + 1 < len(self.scenes) else self.total
            return self.photos[name].frame((t - t0) / (t1 - t0))
        if name.startswith("chart"):
            img = Image.new("RGBA", (W, H), BG + (255,))
            d = ImageDraw.Draw(img, "RGBA")
            (self.chart1 if name == "chart1" else self.chart2)(d, t)
            return img.convert("RGB")
        img = self.base.copy().convert("RGBA")
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        self.map_marks(d, t, name)
        img.alpha_composite(lay)
        return img.convert("RGB")

    # -------------------------------------------------- the map
    def pins(self, d):
        for (ll, (ox, oy), anchor), nm in zip(PINS, MEASURES):
            x, y = CAM.xy(*ll)
            pin(d, x, y, r=11, alpha=0.8)
            text(d, (x + ox, y + oy), nm, 22, fill=YELLOW, anchor=anchor, bold=True, alpha=0.8, stroke=4)
        x, y = CAM.xy(*TOKYO_STATION)
        pin(d, x, y, r=13, fill=WHITE)
        cy, k = y - 27, 11
        for s in (-1, 1):
            d.line([(x - k, cy - s * k), (x + k, cy + s * k)], fill=(22, 22, 29, 255), width=9)
        for s in (-1, 1):
            d.line([(x - k, cy - s * k), (x + k, cy + s * k)], fill=RED + (255,), width=5)
        text(d, (x + 24, y - 34), "東京", 30, alpha=1.0, stroke=5)

    def circle(self, d, year, alpha, width, frac=1.0, scale=1.0):
        la, lo, r = self.years[year]
        pts = [CAM.xy(a, b) for a, b in circle_points(la, lo, r * scale)]
        n = max(2, int(len(pts) * frac))
        polyline(d, pts[:n], YELLOW, alpha, width, dashed=year > 2020)

    def centre_label(self, d, year, alpha):
        la, lo, _ = self.years[year]
        x, y = CAM.xy(la, lo)
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=YELLOW + (int(255 * alpha),), outline=(22, 22, 29, int(255 * alpha)),
                  width=3)
        nm = PLACE.get(year)
        if not nm:
            return
        south = la < 35.8
        lx, ly = (770, 268) if south else (1190, 236)
        d.line([(x, y), (lx + (8 if south else -8), ly + 14)], fill=YELLOW + (int(200 * alpha),), width=3)
        text(d, (lx, ly), nm, 40, fill=YELLOW, anchor="rm" if south else "lm", alpha=alpha, stroke=6)

    def map_marks(self, d, t, name):
        T = self.T
        if name == "map3":
            self.map_final(d, t)
            return
        # the 2020 circle we found, at the start; it gives way when the years start from 1920
        a = ramp(t, 0.4, 0.5) * (1 - ramp(t, self.t_bar - 0.2, 0.5))
        if a > 0:
            self.circle(d, 2020, a, 6)
            la, lo, r = self.years[2020]
            x, y = CAM.xy(la + r / 111.2 * 0.72, lo + r / 111.2 / COS0 * 0.72)
            text(d, (x + 10, y - 6), "日本人の半分", 40, fill=YELLOW, alpha=a, stroke=6)
        shown = self.shown(t)
        if not shown:
            self.pins(d)
            return
        cur_y, cur_t = shown[-1]
        for y, t0 in shown[:-1]:
            self.circle(d, y, 0.28, 3)
        if cur_y == 2010:
            g = (t - cur_t) / 0.35
            self.circle(d, 2010, 1.0, 6, scale=1 + 0.06 * math.sin(math.pi * min(max(g, 0), 1)))
        else:
            self.circle(d, cur_y, 1.0, 6, frac=ease((t - cur_t) / 0.45))
        self.pins(d)
        if cur_y == 2010:
            # the jump: snapped with a short overshoot above, and an arrow from where it was
            p0 = CAM.xy(*self.years[2000][:2])
            p1 = CAM.xy(*self.years[2010][:2])
            u = ease((t - cur_t) / 0.45)
            if u > 0:
                q1 = (p0[0] + (p1[0] - p0[0]) * u * 0.92, p0[1] + (p1[1] - p0[1]) * u * 0.92)
                polyline(d, [p0, q1], YELLOW, 1.0, 7)
                arrow_head(d, p0, q1, YELLOW, 1.0, 30)
            a = ramp(t, self.t_120, 0.3)
            mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
            text(d, (mx + 28, my + 30), "約120km", 46, fill=YELLOW, alpha=a, stroke=7)
            q = ramp(t, self.t_q + 0.1, 0.25)
            if q > 0:
                pop = 1 + 0.3 * math.sin(math.pi * min(max((t - self.t_q - 0.1) / 0.35, 0), 1))
                text(d, (mx - 40, my - 10), "?", int(100 * pop), fill=YELLOW, anchor="mm", alpha=q, stroke=7)
            self.centre_label(d, 2010, ramp(t, cur_t + 0.2, 0.3))
        else:
            self.centre_label(d, cur_y, ramp(t, cur_t, 0.3))
        if cur_y == 1920:
            # the radius, when its centre is named
            a = ramp(t, T.start(3) + 0.3, 0.4)
            if a > 0:
                la, lo, r = self.years[1920]
                c = CAM.xy(la, lo)
                e = CAM.xy(la, lo - r / 111.2 / math.cos(math.radians(la)))
                polyline(d, [c, e], YELLOW, a, 4)
                text(d, ((c[0] + e[0]) / 2, c[1] + 16), "254km", 40, fill=YELLOW, anchor="ma", alpha=a, stroke=6)

    def map_final(self, d, t):
        order = [y for y, _ in self.events]
        for y in order[:-1]:
            self.circle(d, y, 0.26, 3)
        self.circle(d, 2050, 1.0, 6)
        self.pins(d)
        # the centre's track, 1920 to 2050, drawn as it is said
        pts = [CAM.xy(*self.years[y][:2]) for y in order]
        u = ease((t - self.m3_0) / (self.m3_1 - self.m3_0))
        L = [0.0]
        for p, q in zip(pts, pts[1:]):
            L.append(L[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        goal = L[-1] * u
        tr = [pts[0]]
        for i in range(1, len(pts)):
            if L[i] <= goal:
                tr.append(pts[i])
            else:
                f = (goal - L[i - 1]) / max(L[i] - L[i - 1], 1e-9)
                tr.append((pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f,
                           pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f))
                break
        polyline(d, tr, YELLOW, 1.0, 4)
        for p, l in zip(pts, L):
            if l <= goal:
                d.ellipse((p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5), fill=YELLOW + (255,))
        x, y = tr[-1]
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=YELLOW + (255,), outline=(22, 22, 29, 255), width=3)
        if u >= 0.999:
            self.centre_label(d, 2050, ramp(t, self.m3_1, 0.3))

    # -------------------------------------------------- charts
    def axes(self, d, box, ymax, yticks, a, ylabel):
        x0, y0, x1, y1 = box
        for v in yticks:
            yy = y1 - (y1 - y0) * v / ymax
            d.line([(x0, yy), (x1, yy)], fill=(82, 82, 89, int(255 * a)), width=2)
            text(d, (x0 - 16, yy), f"{v}", 30, fill=GREY2, anchor="rm", bold=True, alpha=a)
        d.line([(x0, y1), (x1, y1)], fill=GREY2 + (int(255 * a),), width=3)
        d.line([(x0, y0 - 10), (x0, y1)], fill=GREY2 + (int(255 * a),), width=3)
        text(d, (x0, y0 - 30), ylabel, 30, fill=GREY2, anchor="rs", bold=True, alpha=a)

    def chart1(self, d, t):
        years, south, north = self.cand
        box = (230, 230, 1330, 770)
        x0, y0, x1, y1 = box
        ymax = 250
        a = ramp(t, self.scenes[4][0], 0.5)
        text(d, (x0, 110), "2つの候補の、円の半径", 52, alpha=a, stroke=0)
        self.axes(d, box, ymax, [0, 50, 100, 150, 200, 250], a, "半径 (km)")
        X = lambda yr: x0 + 60 + (x1 - x0 - 120) * (yr - 1990) / 30
        Y = lambda v: y1 - (y1 - y0) * v / ymax
        for yr in years:
            text(d, (X(yr), y1 + 18), f"{yr}年", 30, fill=GREY2, anchor="ma", bold=True, alpha=a)
        times = {1990: None, 2000: self.c1_2000, 2010: self.c1_2010, 2020: self.c1_2020}

        def draw(vals, t_first, colour, label, above, square):
            seq = [(years[0], vals[0], t_first)] + [(yr, v, times[yr]) for yr, v in zip(years[1:], vals[1:])]
            for (ya, va, ta), (yb, vb, tb) in zip(seq, seq[1:]):
                g = ease((t - (tb - 0.6)) / 0.6)
                if g > 0 and t >= ta:
                    pa, pb = (X(ya), Y(va)), (X(yb), Y(vb))
                    polyline(d, [pa, (pa[0] + (pb[0] - pa[0]) * g, pa[1] + (pb[1] - pa[1]) * g)], colour, 1.0, 6,
                             shadow=False)
            for yr, v, t0 in seq:
                b = ramp(t, t0, 0.3)
                if b <= 0:
                    continue
                x, y = X(yr), Y(v)
                if square:
                    d.rectangle((x - 9, y - 9, x + 9, y + 9), fill=colour + (int(255 * b),), outline=BG + (255,), width=2)
                else:
                    d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=colour + (int(255 * b),), outline=BG + (255,),
                              width=2)
                up = above if yr < 2010 else not above
                text(d, (x, y - 22 if up else y + 22), f"{v}", 28, fill=colour, anchor="ms" if up else "ma", bold=True,
                     alpha=b)
            b = ramp(t, t_first, 0.3)
            x, y = X(years[0]), Y(vals[0])
            text(d, (x - 20, y - 60 if above else y + 60), label, 34, fill=colour, anchor="ls" if above else "la",
                 alpha=b)

        draw(south, self.c1_s1990, GREY, "南: 根羽村のあたり", False, False)
        draw(north, self.c1_n1990, GREY2, "北: 佐久市のあたり", True, True)
        # where the lines cross (the segment 2000 to 2010)
        s0, s1, n0, n1 = south[1], south[2], north[1], north[2]
        f = (n0 - s0) / ((n0 - s0) - (n1 - s1))
        cx, cy = X(2000 + 10 * f), Y(s0 + (s1 - s0) * f)
        b = ramp(t, self.c1_cross, 0.3)
        if b > 0:
            pulse = 1 + 0.35 * math.sin(math.pi * min(max((t - self.c1_cross) / 0.4, 0), 1)) \
                + 0.35 * math.sin(math.pi * min(max((t - self.c1_swap) / 0.4, 0), 1))
            r = 16 * pulse
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=YELLOW + (int(255 * b),), outline=BG + (255,), width=3)
            text(d, (cx, cy + 170), "1位が入れ替わる", 44, fill=YELLOW, anchor="ma", alpha=ramp(t, self.c1_swap, 0.3),
                 stroke=6)
            if t >= self.c1_swap:
                polyline(d, [(cx, cy + 160), (cx, cy + 26)], YELLOW, ramp(t, self.c1_swap, 0.3), 4, shadow=False)

    def chart2(self, d, t):
        box = (230, 230, 1420, 770)
        x0, y0, x1, y1 = box
        ymax = 300
        a = ramp(t, self.scenes[5][0], 0.5)
        text(d, (x0, 110), "日本人の半分の円の、半径", 52, alpha=a)
        self.axes(d, box, ymax, [0, 100, 200, 300], a, "半径 (km)")
        X = lambda yr: x0 + 50 + (x1 - x0 - 100) * (yr - 1920) / 130
        Y = lambda v: y1 - (y1 - y0) * v / ymax
        for yr in (1920, 1950, 1980, 2020, 2050):
            text(d, (X(yr), y1 + 18), f"{yr}年", 30, fill=GREY2, anchor="ma", bold=True, alpha=a)
        ys = sorted(self.years)
        past = [(X(y), Y(self.years[y][2])) for y in ys if y <= 2020]
        fut = [(X(y), Y(self.years[y][2])) for y in ys if y >= 2020]

        def grow(pts, g):
            if g <= 0:
                return []
            L = [0.0]
            for p, q in zip(pts, pts[1:]):
                L.append(L[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
            goal, out = L[-1] * g, [pts[0]]
            for i in range(1, len(pts)):
                if L[i] <= goal:
                    out.append(pts[i])
                else:
                    f = (goal - L[i - 1]) / max(L[i] - L[i - 1], 1e-9)
                    out.append((pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f,
                                pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f))
                    break
            return out

        g1 = ease((t - self.c2_0) / (self.c2_198 - self.c2_0))
        polyline(d, grow(past, g1), YELLOW, 1.0, 7, shadow=False)
        g2 = ease((t - self.c2_dash0) / (self.c2_dash1 - self.c2_dash0))
        polyline(d, grow(fut, g2), YELLOW, 1.0, 7, dashed=True, dash=18, gap=12, shadow=False)
        for y in ys:
            x, yy = X(y), Y(self.years[y][2])
            on = (y <= 2020 and x <= (grow(past, g1) or [(x0, 0)])[-1][0] + 1) or \
                 (y > 2020 and g2 > 0 and x <= grow(fut, g2)[-1][0] + 1)
            if on:
                d.ellipse((x - 8, yy - 8, x + 8, yy + 8), fill=YELLOW + (255,), outline=BG + (255,), width=2)
        for yr, v, t0, dy in ((1920, "254km", self.c2_0, -24), (2020, "198km", self.c2_198, -24),
                              (2050, "171km", self.c2_dash1, -24)):
            b = ramp(t, t0, 0.3)
            text(d, (X(yr), Y(self.years[yr][2]) + dy), v, 40, fill=YELLOW, anchor="ms", alpha=b, stroke=0)
        b = ramp(t, self.c2_dash0 + 0.4, 0.4)
        text(d, ((X(2020) + X(2050)) / 2, Y(150)), "国の推計", 34, fill=YELLOW, anchor="mm", alpha=b)

    # -------------------------------------------------- always on
    def year_bar(self, d, t, a):
        if a <= 0.01:
            return
        x0, x1, y = 120, 1360, 122
        X = lambda yr: x0 + (x1 - x0) * (yr - 1920) / 130
        x20 = X(2020)
        d.line([(x0, y), (x20, y)], fill=(200, 205, 220, int(200 * a)), width=6)
        polyline(d, [(x20, y), (x1, y)], (200, 205, 220), a * 0.8, 6, dashed=True, dash=14, gap=10, shadow=False)
        d.line([(x20, y - 12), (x20, y + 12)], fill=(200, 205, 220, int(220 * a)), width=3)
        yr = self.bar_year(t)
        xk = X(yr)
        if yr <= 2020:
            d.line([(x0, y), (xk, y)], fill=YELLOW + (int(255 * a),), width=8)
        else:
            d.line([(x0, y), (x20, y)], fill=YELLOW + (int(255 * a),), width=8)
            polyline(d, [(x20, y), (xk, y)], YELLOW, a, 8, dashed=True, dash=14, gap=10, shadow=False)
        d.ellipse((xk - 14, y - 14, xk + 14, y + 14), fill=YELLOW + (int(255 * a),), outline=(22, 22, 29, int(255 * a)),
                  width=3)
        text(d, (x0 - 16, y), "1920年", 28, alpha=a * min(1, abs(xk - x0) / 120), anchor="rm", stroke=5)
        text(d, (x1 + 16, y), "2050年", 28, alpha=a * min(1, abs(x1 - xk) / 120), anchor="lm", stroke=5)
        shown_year = max([yy for yy, _ in self.events if yy <= yr + 0.5] or [1920])
        text(d, (xk, y - 28), f"{shown_year}年", 44, fill=YELLOW, alpha=a, anchor="ms", stroke=6)

    def panel(self, d, a):
        """Top right, the same place in every scene (STYLE.md, as ch09's panel()): 測り方 7/7, all seven lit.
        a < 1 thins it over full-screen photos."""
        x0, y0, x1 = 1594, 34, 1886
        row = 41
        y1 = y0 + 70 + row * 7 + 6
        d.rounded_rectangle((x0, y0, x1, y1), radius=16, fill=(22, 22, 29, int(175 * a)))
        text(d, (x0 + 20, y0 + 52), "測り方", 36, anchor="ls", alpha=a)
        text(d, (x1 - 20, y0 + 54), "7/7", 44, fill=YELLOW, anchor="rs", alpha=a)
        for k, nm in enumerate(MEASURES):
            cy = y0 + 70 + row * k + row / 2
            cx = x0 + 34
            d.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=YELLOW + (int(255 * a),),
                      outline=(22, 22, 29, int(255 * a)), width=2)
            text(d, (cx, cy + 1), str(k + 1), 17, fill=(22, 22, 29), anchor="mm", bold=True, alpha=a)
            text(d, (cx + 26, cy), nm, 28, anchor="lm", bold=True, alpha=a)

    def disclaimer(self, d):
        x, y = 40, 868
        f = font(24, True)
        w = f.getlength(DISCLAIMER)
        d.rounded_rectangle((x - 12, y - 36, x + w + 12, y + 8), 8, fill=(22, 22, 29, 190))
        text(d, (x, y - 4), DISCLAIMER, 24, fill=(225, 230, 240), bold=True)

    def subtitles(self, d, t):
        for l in self.T.lines:
            if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
                for k, s in enumerate(reversed(wrap(l["text"], 46, 1800))):
                    text(d, (W / 2, 1006 - k * 58), s, 46, anchor="ms", stroke=6)


def wrap(s, size, maxw):
    """One line if it fits, else two, split at the punctuation nearest the middle."""
    f = font(size)
    if f.getlength(s) <= maxw:
        return [s]
    cuts = [i + 1 for i, c in enumerate(s[:-1]) if c in "、。"]
    widest = lambda i: max(f.getlength(s[:i]), f.getlength(s[i:]))
    cuts = [i for i in cuts if widest(i) <= maxw] or list(range(1, len(s)))   # no fitting punctuation: any break
    best = min(cuts, key=widest)
    out = [s[:best], s[best:]]
    assert all(f.getlength(p) <= maxw for p in out), out
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    ap.add_argument("--at", type=float, nargs="*")
    args = ap.parse_args()
    ch = Chapter()
    (HERE / "out").mkdir(exist_ok=True)
    if args.at:
        for t in args.at:
            ch.frame(t).save(HERE / "out" / f"at_{t:06.2f}.png")
        return
    if args.stills:
        ts = np.arange(0.5, ch.total, args.stills)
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
           "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-t", f"{ch.total:.3f}", str(out / "ch08.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(ch.frame(i / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    print(out / "ch08.mp4", n / FPS)


if __name__ == "__main__":
    main()
