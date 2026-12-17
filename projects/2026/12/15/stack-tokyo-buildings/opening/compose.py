"""The opening, drawn in Python from the PLATEAU heights, timed to the narration (out/voice/timing.json).

    python3 narration.py                 # first: the voice, 四国めたん (ノーマル)
    python3 compose.py [--stills 2]      # --stills: a contact sheet every N seconds instead of the video

Cuts (each starts on its line):
  count    every building of the 23 wards from above, lit as a counter runs to 1,871,391
  kinds    the same buildings from the south sky, each a stroke of its height (heights x9), a slow push in
  stack    one take from here: the first buildings drop onto one another, the camera pulls back as the tower grows
  pass     Tokyo Tower, Skytree, Mt Fuji, Everest drawn to the tower's scale beside it, passed on their words
  space    the edge of space (100 km); the sky has gone black
  few      held at 100 km: only about 11,000 of the 1.87 million used (the bar at the top)
  where    the Earth, the tower a short spike from Tokyo, pulling back
  moon     the Earth and the Moon to one scale (the same picture as roads-to-the-moon), a dotted line, a "？"
  promise  the source: PLATEAU, the 3D city model of the Ministry
Kept back (the video's answers): the whole tower's height, what it passes after 100 km, what it is made of.
The tower is the real buildings in a random order (seed 1), each block its measured height; its width is the square
root of the roof area, held at 28 px or more once the scale makes it thinner (it would vanish).

Reads the shared cache tmp/.cache/plateau-heights/2025/ (../trial/fetch_heights.py) through ../trial/records.py,
and ../thumbnails/assets/ (Earth, Moon). Writes candidates/opening.mp4 (1920x1080, 30 fps, H.264 + MP3).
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
sys.path.insert(0, str(HERE.parent / "body"))
import building_views  # noqa: E402
sys.path.insert(0, str(HERE.parent / "trial"))
import records  # noqa: E402

W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
CORAL, WHITE, PALE = (255, 102, 85), (255, 255, 255), (205, 214, 232)
ALL_BUILDINGS = 1_871_391            # PLATEAU 2025, the 23 wards, one per building with a height (../trial/records.py)
R_EARTH, R_MOON, MOON_KM = 6371.0, 1737.4, 384_400
G = 900                               # the ground line in the tower scene
TX = 840                              # the tower's centre
CREDIT = ("建物: 国土交通省 PLATEAU 建築物モデル (2025年度、東京23区)、衛星画像: NASA Blue Marble (NASA GIBS)、"
          "月: NASA SVS「CGI Moon Kit」、富士山とエベレストの形は高さに合わせて描いた図、VOICEVOX:四国めたん")
# landmarks, passed on these words of the "pass" line (the index of the accent phrase) and their heights in metres
LANDMARKS = [("東京タワー", 333, 2), ("スカイツリー", 634, 4), ("富士山", 3776, 6), ("エベレスト", 8849, 7)]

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


def text(d, xy, s, size, fill=WHITE, anchor="la", bold=False, alpha=1.0, stroke=0):
    if alpha <= 0.01:
        return
    d.text(xy, s, font=font(size, bold), fill=tuple(fill[:3]) + (int(255 * alpha),), anchor=anchor,
           stroke_width=stroke, stroke_fill=(0, 0, 0, int(220 * alpha)) if stroke else None)


def fmt_h(m):
    return f"{m:,.0f} m" if m < 1000 else f"{m / 1000:,.1f} km"


class Opening:
    def __init__(self, timing):
        self.tl = timing
        self.L = {l["key"]: l for l in timing["lines"]}
        d = records.arrays()             # one row per building (parts merged), not thumbs.load()
        d = {k: d[k] for k in ("h", "a", "lon", "lat")}
        idx = np.random.default_rng(1).permutation(len(d["h"]))
        self.h = d["h"][idx].astype(np.float64)
        self.wm = np.clip(np.sqrt(d["a"][idx].astype(np.float64)), 6, 40)
        self.top = np.cumsum(self.h)                        # the top of each block
        self.g = np.random.default_rng(5).uniform(0.72, 1.0, len(self.h))
        print("tower", self.top[-1] / 1000, "km")
        # the pictures that do not move
        self.dots = [building_views.dots({k: v[:int(len(v) * f)] for k, v in d.items()}, 1300, 1040)
                     for f in np.linspace(0.02, 1, 24)]
        sky = building_views.stars(seed=11).resize((W, H))
        self.skyline = sky.copy()
        self.skyline.alpha_composite(building_views.city(d, W, H, horizon=700, exag=9.0, cam_back_km=6.0, cam_up_km=2.0))
        self.city = building_views.city(d, W, H, horizon=760, exag=9.0, cam_back_km=6.0, cam_up_km=2.0)
        tex = np.asarray(Image.open(HERE.parent / "thumbnails" / "assets" / "earth_bluemarble_4096.jpg")
                         .convert("RGB")).astype(np.float32) / 255
        self.earth = tex
        self.moon_tex = np.asarray(Image.open(HERE.parent / "thumbnails" / "assets" / "moon_lroc_color_1k.jpg")
                                   .convert("RGB")).astype(np.float32) / 255
        self.stars = building_views.stars(seed=3, n=420).resize((W, H))
        self.keys = self.height_keys()

    # ---------------------------------------------------------------- times
    def at(self, key, kana=None, i=None):
        l = self.L[key]
        if i is not None:
            return l["start"] + l["phrases"][i][1]
        if kana is None:
            return l["start"]
        return l["start"] + next(t for k, t in l["phrases"] if k.startswith(kana))

    def end(self, key):
        return self.L[key]["start"] + self.L[key]["dur"]

    def height_keys(self):
        """(time, number of buildings stacked). The first ten drop one by one; after that the tower's height is
        keyed in log space so each landmark is passed on its word."""
        n_of = lambda m: float(np.searchsorted(self.top, m)) + 1
        t0 = self.at("stack", "イットオ")
        keys = [(t0, 0.0), (self.at("pass"), 10.0)]
        for name, m, i in LANDMARKS:
            keys.append((self.at("pass", i=i) + 0.15, n_of(m * 1.03)))
        keys.append((self.at("space", "タカ"), n_of(60_000)))
        keys.append((self.at("space", "トドキ"), n_of(100_000)))
        return keys

    def stacked(self, t):
        """How many buildings are on the tower at t (fractional: the next one is falling)."""
        ks = self.keys
        if t <= ks[0][0]:
            return 0.0
        for (ta, na), (tb, nb) in zip(ks, ks[1:]):
            if t <= tb:
                u = (t - ta) / (tb - ta)
                if nb <= 10:                                   # one by one, each falling into place
                    return na + (nb - na) * u
                la, lb = math.log(max(self.top[int(na) - 1], 1)), math.log(self.top[int(nb) - 1])
                hm = math.exp(la + (lb - la) * u)
                return float(np.searchsorted(self.top, hm)) + 1
        return ks[-1][1]

    # ---------------------------------------------------------------- the tower scene
    def tower_frame(self, t):
        n = self.stacked(t)
        whole = int(n)
        fall = n - whole if n < 10.5 else 0.0
        hm = self.top[whole - 1] if whole > 0 else 0.0
        view = math.sqrt(120.0 ** 2 + (hm * 1.32) ** 2)        # metres from the ground to the top of the frame
        s = (G - 40) / view                                     # px per metre
        alt = view
        # the sky darkens with the height in view
        lv = math.log10(max(alt, 100))
        u = min(max((lv - 2.6) / (5.0 - 2.6), 0), 1)            # 400 m .. 100 km
        top = np.array([36, 36, 45]) * (1 - u) + np.array([12, 12, 16]) * u
        hor = np.array([46, 74, 122]) * (1 - u) ** 1.5 + np.array([22, 22, 29]) * (1 - (1 - u) ** 1.5)
        grad = np.linspace(0, 1, G)[:, None, None]
        sky = (top + (hor - top) * grad) * np.ones((G, W, 1))
        img = np.zeros((H, W, 3), np.float32)
        img[:G] = sky
        img[G:] = (22, 22, 29)
        im = Image.fromarray(img.astype(np.uint8)).convert("RGBA")
        if u > 0.3:
            st = np.asarray(self.stars).astype(np.float32)
            st[..., 3] = 255 * min(1, (u - 0.3) / 0.5)
            im.alpha_composite(Image.fromarray(st.astype(np.uint8)))
        # the city behind the tower, shrinking toward the ground as the camera pulls back
        k = s / ((G - 40) / 120.0)
        if k > 0.02:
            cw, ch = max(1, int(W * k ** 0.35)), max(1, int(H * k))
            c = self.city.resize((cw, ch), Image.BILINEAR)
            im.alpha_composite(c, (int(W / 2 - cw / 2 + (TX - W / 2) * (1 - k ** 0.35)), int(G - 760 * k)))
        d = ImageDraw.Draw(im)
        # landmarks to the same scale
        for name, m, _ in sorted(LANDMARKS, key=lambda x: -x[1]):   # the tallest behind
            ph = m * s
            if ph < 6 or ph > G - 120:                        # only once it fits under the frame, gone when tiny
                continue
            a = min(1.0, (ph - 6) / 30, (G - 120 - ph) / 60)
            self.landmark(im, name, m, s, a)
        # the edge of space
        ky = G - 100_000 * s
        if ky > 60:
            a = ramp(t, self.at("space", "ウチュウ"), 0.6)
            for x in range(0, W, 36):
                d.line((x, ky, x + 20, ky), fill=(140, 200, 255, int(220 * a)), width=3)
            text(d, (W - 60, ky - 14), "宇宙の入口 (高さ100 km)", 40, fill=(160, 210, 255), anchor="rs",
                 alpha=a, stroke=4)
        # the tower
        self.draw_tower(im, whole, fall, s)
        return im, hm, whole

    def landmark(self, im, name, m, s, a):
        d = ImageDraw.Draw(im)
        x = 1320
        if name in ("東京タワー", "スカイツリー"):
            x = 1180 if name == "東京タワー" else 1420
            base = (95 if name == "東京タワー" else 68) * s / 2
            hp = m * s
            col = (232, 80, 50) if name == "東京タワー" else (220, 228, 240)
            body = [(x - max(base, 3), G), (x - max(base * 0.12, 1), G - hp * 0.9), (x, G - hp),
                    (x + max(base * 0.12, 1), G - hp * 0.9), (x + max(base, 3), G)]
            d.polygon(body, fill=col + (int(235 * a),))
            lx, ly = x, G - hp - 14
        else:
            half = (15_000 if name == "富士山" else 9_000) * s     # the slopes reach this far at sea level
            cx = 1560 if name == "富士山" else 1640
            pts = []
            for i in range(161):
                v = i / 160 * 2 - 1
                if name == "富士山":
                    y = m * max(0.0, 1 - abs(v)) ** 2.0 if abs(v) > 0.03 else m * 0.97 ** 2
                else:
                    y = m * max(0.0, 1 - abs(v)) ** 1.4 * (1 + 0.08 * math.sin(v * 23) * (1 - abs(v)))
                pts.append((cx + v * half, G - y * s))
            fill = (81, 81, 88) if name == "富士山" else (95, 95, 102)
            d.polygon(pts + [(cx + half, G), (cx - half, G)], fill=fill + (int(235 * a),))
            if name == "富士山":
                snow = [(px, py) for px, py in pts if G - py > m * s * 0.6]
                if len(snow) > 2:
                    d.polygon(snow, fill=(236, 242, 250, int(240 * a)))
            lx, ly = cx, G - m * s - 14
        la = a * min(1.0, max(0.0, (m * s - 40) / 40))
        text(d, (lx, ly - 44), name, 40, anchor="ms", alpha=la, stroke=4)
        text(d, (lx, ly), f"{m:,} m", 32, fill=PALE, anchor="ms", alpha=la, bold=True, stroke=3)

    def draw_tower(self, im, whole, fall, s):
        d = ImageDraw.Draw(im)
        if whole == 0 and fall == 0:
            return
        hp = self.h[:whole + 1] * s
        bottoms = np.concatenate([[0], self.top[:whole]]) * s
        big = hp[:whole] >= 2.0
        col_w = 28
        # the tiny blocks, as one solid column under the drawn ones
        if whole and not big.all():
            last_small = np.nonzero(~big)[0].max()
            ytop = G - (bottoms[last_small] + hp[last_small])
            d.rectangle((TX - col_w / 2, ytop, TX + col_w / 2, G), fill=(236, 132, 120, 255))
            for y in np.arange(G - 3, ytop, -5):                # a faint grain, so it reads as stacked
                d.line((TX - col_w / 2, y, TX + col_w / 2, y), fill=(187, 85, 73, 255), width=1)
        for i in np.nonzero(big)[0][-400:]:
            self.block(d, i, G - bottoms[i], hp[i], s)
        if fall > 0 and whole < len(self.h):                   # the next one dropping into place
            y_land = G - bottoms[whole]
            y = y_land - (1 - ease(fall)) * 900
            self.block(d, whole, y, hp[whole], s)
        # a soft glow round the column once it is thin
        if s < 0.5:
            glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
            gd = ImageDraw.Draw(glow)
            ytop = G - self.top[whole - 1] * s if whole else G
            gd.rectangle((TX - 26, ytop, TX + 26, G), fill=(255, 102, 85, 60))
            im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
            ImageDraw.Draw(im).rectangle((TX - col_w / 2, ytop, TX + col_w / 2, G), fill=(240, 142, 128, 255))

    def block(self, d, i, ybot, hp, s):
        wp = max(28.0, self.wm[i] * s)
        g = self.g[i]
        x0, x1 = TX - wp / 2, TX + wp / 2
        d.rectangle((x0, ybot - hp, x1, ybot), fill=(*(int(v * g) for v in (250, 150, 136)), 255),
                    outline=(70, 48, 24, 255), width=2 if hp > 12 else 1)
        if hp > 26:                                             # floors and windows (about 3.2 m a floor)
            fl = max(8.0, 3.2 * s)
            for y in np.arange(ybot - hp + fl * 0.35, ybot - fl * 0.4, fl):
                for x in np.arange(x0 + 7, x1 - 9, max(12.0, 2.4 * s)):
                    d.rectangle((x, y, x + max(4, 1.0 * s), y + max(3, fl * 0.35)), fill=(86, 64, 36, 255))

    # ---------------------------------------------------------------- the Earth and the Moon
    def sphere(self, img, tex, cx, cy, r, lon0, lat0, amb=0.35):
        ss = 1 if r > 260 else 3
        x0, x1 = max(0, int(cx - r - 2)), min(W, int(cx + r + 3))
        y0, y1 = max(0, int(cy - r - 2)), min(H, int(cy + r + 3))
        if x0 >= x1 or y0 >= y1 or r < 0.5:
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
        lx, ly, lz = -0.45, -0.3, 0.84
        shade = amb + (1 - amb) * np.clip(nx * lx + ny * -ly + nz * lz, 0, 1)
        col = tex[vv, uu] * shade[..., None] * inside[..., None]
        cov = inside.astype(np.float32)
        hh, ww = y1 - y0, x1 - x0
        col = col.reshape(hh, ss, ww, ss, 3).mean((1, 3))
        cov = cov.reshape(hh, ss, ww, ss).mean((1, 3))
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - cov[..., None]) + col

    def space_frame(self, t):
        """From a near Earth (Tokyo at the top of the disc, the tower a spike) out to the Earth and the Moon to scale."""
        t0 = self.at("where")
        u = ease((t - t0 - 0.6) / (self.at("moon") - t0 + 0.4))
        s0, s1 = 1250 / R_EARTH, 1450 / MOON_KM                   # px per km
        s = math.exp(math.log(s0) + (math.log(s1) - math.log(s0)) * u)
        r = R_EARTH * s
        ex = 250 + (TX - 250) * (r / 1250) ** 0.5
        ey = 560 + (G + 0.87 * 1250 - 560) * (r / 1250)             # Tokyo starts on the top of the disc, at the old ground
        lat0 = (35.68 - 60) + (20 - (35.68 - 60)) * u
        img = np.zeros((H, W, 3), np.float32)
        st = np.asarray(self.stars.convert("RGB")).astype(np.float32) / 255
        img += st
        lift = 1.25 + 1.0 * u
        self.sphere(img, np.clip(self.earth * lift, 0, 1), ex, ey, R_EARTH * s, 139.75, lat0)
        mx = ex + MOON_KM * s
        if mx - R_MOON * s < W + 50:
            self.sphere(img, np.clip(self.moon_tex * 1.5, 0, 1), mx, ey, R_MOON * s, 0, 0, amb=0.45)
        im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
        d = ImageDraw.Draw(im)
        # Tokyo on this Earth (orthographic), and the 100 km tower as a spike, never shorter than 4 px
        p0, ph = math.radians(lat0), math.radians(35.68)
        jx = ex
        jy = ey - R_EARTH * s * (math.cos(p0) * math.sin(ph) - math.sin(p0) * math.cos(ph))
        ln = max(4.0, 100 * s)
        # the radial direction at Tokyo on the visible disc
        rx, ry = jx - ex, jy - ey
        rr = math.hypot(rx, ry) or 1
        dx, dy = rx / rr, ry / rr
        d.line((jx, jy, jx + dx * ln, jy + dy * ln), fill=CORAL + (255,), width=max(3, int(6 - 3 * u)))
        a = 1 - ramp(t, self.at("moon") - 0.6, 0.6)
        text(d, (jx + 40, jy + dy * ln - 10), "いまの塔 (高さ100 km)", 36, fill=CORAL, alpha=a * ramp(t, t0 + 0.8),
             stroke=4)
        # to the Moon: a dotted line and a question, the length of the whole tower is not shown
        ma = ramp(t, self.at("moon"), 0.5)
        if ma > 0:
            x1 = ex + R_EARTH * s + 14
            xs = np.arange(x1, mx - R_MOON * s - 14, 22)
            for x in xs:
                if (x - x1) / max(1, mx - x1) <= ease((t - self.at("moon")) / 1.2):
                    d.ellipse((x - 3, ey - 3, x + 3, ey + 3), fill=(200, 210, 230, int(200 * ma)))
            text(d, (mx, ey - 46), "月", 44, alpha=ma, anchor="ms", stroke=4)
            text(d, (ex, ey - 46), "地球", 44, alpha=ma, anchor="ms", stroke=4)
            tq = self.at("moon", "ツキ") + 0.9
            qa = ramp(t, tq, 0.3)
            if qa > 0:
                k = 0.7 + 0.3 * ease((t - tq) / 0.45)
                text(d, ((ex + mx) / 2, ey - 40), "？", int(190 * k), alpha=qa, anchor="ms", stroke=6)
        return im

    # ---------------------------------------------------------------- what runs over everything
    def hud(self, t, im, hm, whole):
        d = ImageDraw.Draw(im)
        # count: the buildings of the 23 wards
        c0, c1 = self.at("count") + 0.2, self.at("count", "アリマ")
        a = ramp(t, c0 - 0.2) * (1 - ramp(t, self.at("stack") - 0.5, 0.4))
        if a > 0:
            v = ALL_BUILDINGS * ease((t - c0) / (c1 - c0))
            text(d, (72, 66), "東京23区の、高さの分かる建物", 36, fill=CORAL, alpha=a, stroke=4)
            text(d, (68, 108), f"{v:,.0f}", 108, alpha=a, stroke=6)
            text(d, (76 + font(108).getlength(f"{ALL_BUILDINGS:,}"), 170), "件", 52, alpha=a, stroke=4)
        # the tower: its height, how many are on it, and how many of the 1.87 million that is
        t_stack = self.at("stack", "イットオ")
        a = ramp(t, t_stack - 0.2) * (1 - ramp(t, self.at("where") + 0.2, 0.5))
        if a > 0:
            text(d, (72, 60), "塔の高さ", 36, fill=CORAL, alpha=a, stroke=4)
            text(d, (68, 100), fmt_h(hm), 100, alpha=a, stroke=6)
            text(d, (72, 236), f"積んだ建物  {whole:,} 棟", 40, alpha=a, stroke=4)
            # the bar of the 1.87 million, with the part used so far
            bx, by, bw = 72, 300, 520
            frac = whole / ALL_BUILDINGS
            few = ramp(t, self.at("few", "マダ"), 0.4) * (1 - ramp(t, self.at("where") - 0.4, 0.4))
            d.rounded_rectangle((bx, by, bx + bw, by + 26), 6, outline=PALE + (int(255 * a),), width=2)
            d.rectangle((bx + 2, by + 2, bx + 2 + max(2, (bw - 4) * frac), by + 24), fill=CORAL + (int(255 * a),))
            text(d, (bx + bw + 16, by + 24), "187万件", 30, fill=PALE, alpha=a, bold=True, stroke=3)
            if few > 0:
                pct = 100 * frac
                text(d, (bx, by + 84), f"{pct:.2f} %", 56, fill=CORAL, alpha=few, stroke=5)
                text(d, (bx + font(56).getlength(f"{pct:.2f} %") + 16, by + 80), "しか使っていない", 40,
                     alpha=few, stroke=4)
        # the source, on the words that name it
        pa = ramp(t, self.at("promise", "クニノ"), 0.4)
        if pa > 0:
            x, y = W / 2 - 330, 770 - 16 * (1 - pa)
            d.rounded_rectangle((x, y, x + 660, y + 130), 14, fill=(22, 22, 29, int(230 * pa)),
                                outline=(120, 140, 180, int(255 * pa)), width=2)
            text(d, (x + 330, y + 56), "PLATEAU", 46, anchor="ms", alpha=pa)
            text(d, (x + 330, y + 104), "国土交通省の3D都市モデル (2025年度、東京23区)", 26, fill=PALE,
                 anchor="ms", alpha=pa, bold=True)
        # subtitles
        for l in self.tl["lines"]:
            if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
                text(d, (W / 2, 1010), l["text"], 44 if len(l["text"]) < 36 else 40, anchor="ms", stroke=5)
        # the credit bar, always at the bottom
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        f = font(15, True)
        size = 15 if f.getlength(CREDIT) < W - 40 else int(15 * (W - 40) / f.getlength(CREDIT))
        text(d, (W / 2, H - 9), CREDIT, size, fill=(160, 172, 196), anchor="ms", bold=True)

    # ---------------------------------------------------------------- one frame
    def frame(self, i):
        t = i / FPS
        t_kinds, t_stack, t_where = self.at("kinds") - 0.3, self.at("stack") + 0.2, self.at("where") + 0.2
        hm, whole = 0.0, 0
        if t < t_kinds + 0.8:
            k = min(len(self.dots) - 1, int(len(self.dots) * ease((t - 0.4) / (self.at("count", "アリマ") - 0.4))))
            im = Image.new("RGBA", (W, H), (22, 22, 29, 255))
            im.alpha_composite(building_views.stars(seed=5, n=160).resize((W, H)))
            im.alpha_composite(self.dots[k], (560, 10))
            if t > t_kinds:
                im = Image.blend(im, self.skyline_at(t), ease((t - t_kinds) / 0.8))
        elif t < t_stack:
            im = self.skyline_at(t)
            if t > t_stack - 0.9:
                tw, hm, whole = self.tower_frame(t)
                im = Image.blend(im, tw, ease((t - t_stack + 0.9) / 0.9))
        elif t < t_where:
            im, hm, whole = self.tower_frame(t)
            if t > t_where - 0.9:
                im = Image.blend(im, self.space_frame(t), ease((t - t_where + 0.9) / 0.9))
        else:
            im = self.space_frame(t)
            hm, whole = self.top[int(self.keys[-1][1]) - 1], int(self.keys[-1][1])
        if t >= t_stack - 0.9 and t < t_where + 0.5 and whole == 0:
            n = self.stacked(t)
            whole = int(n)
            hm = self.top[whole - 1] if whole else 0.0
        im = im.convert("RGBA")
        self.hud(t, im, hm, whole)
        return im.convert("RGB")

    def skyline_at(self, t):
        u = ease((t - self.at("kinds")) / (self.at("stack") - self.at("kinds") + 1))
        k = 1 + 0.07 * u
        im = self.skyline.resize((int(W * k), int(H * k)), Image.BILINEAR)
        x, y = int((im.width - W) / 2), int((im.height - H) * 0.75)
        return im.crop((x, y, x + W, y + H)).convert("RGBA")


def audio(tl, out: Path):
    rate = 24000
    track = np.zeros(int(rate * (tl["total"] + 1)), np.float32)
    for l in tl["lines"]:
        with wave.open(str(HERE / l["wav"])) as w:
            rate = w.getframerate()
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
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
    tl = json.loads((HERE / "out" / "voice" / "timing.json").read_text())
    op = Opening(tl)
    n = int(round(tl["total"] * FPS))
    if args.stills:
        ts = np.arange(0, tl["total"], args.stills)
        sheet = Image.new("RGB", (4 * 480, math.ceil(len(ts) / 4) * 270))
        for k, t in enumerate(ts):
            sheet.paste(op.frame(int(t * FPS)).resize((480, 270), Image.LANCZOS), ((k % 4) * 480, (k // 4) * 270))
        (HERE / "out").mkdir(exist_ok=True)
        sheet.save(HERE / "out" / "compose-stills.jpg", quality=88)
        print(HERE / "out" / "compose-stills.jpg")
        return
    wav = HERE / "out" / "narration.wav"
    audio(tl, wav)
    out = HERE / "candidates"
    out.mkdir(exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-shortest", str(out / "opening.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(op.frame(i).tobytes())
    p.stdin.close()
    p.wait()
    print(out / "opening.mp4", n / FPS)


if __name__ == "__main__":
    main()
