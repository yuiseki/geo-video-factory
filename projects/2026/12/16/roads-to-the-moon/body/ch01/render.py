"""Chapter 1: peel off the national roads (国道を剥がす).

    python3 render.py              # candidates/ch01.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (each starts on its line of the narration, found by its words):
  space0   the opening's last picture (the Earth and the Moon to one scale, the first part's tower, the orange
           expressways, the dots, "？"); on "国道から" the national row of the panel lights
  map      Japan flat with the expressways and the national roads; the blue glows, and on "剥がして" the blue layer
           lifts off the map and floats away
  card     the peeled blue network on its own, and the national roads' length counted up to 56,193 km; the panel's
           national row fills
  space1   back to the Earth and the Moon: the blue line runs on from the orange tip ("つなぐと"), 65,395 km
  laps     the Earth large: the orange stops short of one lap, the blue takes the line round once ("1 周") and on to
           1.63 laps
  bars     horizontal bars from 0: the first part's tower 17,137 km and the joined road 65,395 km; the road passes the
           tower, then four tower-lengths are laid under it ("およそ 4 倍")
  space2   the Earth and the Moon again: the tip of the blue is still by the Earth; the dots run on to the Moon
The panel of the four kinds of road stays top left, unmoved, through every scene.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from common import (CORAL, CUM_KM, DARK, EX, EY, H, KM, LAP_KM, PALE, ROAD, SCALE, SPACE, TOWER_KM, W,  # noqa: E402
                    WHITE, ease, font, kms, ramp, text)

CH = C.Chapter(1)
ORANGE, BLUE = ROAD["expressway"], ROAD["national"]
EXP_KM, NAT_KM, JOIN_KM = KM["expressway"], KM["national"], CUM_KM["national"]
LAPS = JOIN_KM / LAP_KM                                   # 1.63
SPACE_CREDIT = (C.CREDIT_ROADS, C.CREDIT_TOWER, C.CREDIT_EARTH)


def at(i, kana=None, nth=0):
    """Line i's start, or the nth accent phrase starting with kana."""
    if kana is None:
        return CH.lines[i]["start"]
    hits = [t for k, t in CH.phrases[i] if k.startswith(kana)]
    return CH.lines[i]["start"] + hits[nth]


def fade(im: Image.Image, a: float) -> Image.Image:
    if a >= 0.999:
        return im
    im = im.copy()
    im.putalpha(Image.eval(im.getchannel("A"), lambda v: int(v * a)))
    return im


# ---------------------------------------------------------------- the panel (top left, never moves)
T_NAT_FILL = at(1, "サンキロメエトル") + 0.3


def panel(d, t):
    filled = {"expressway": EXP_KM}
    if t >= T_NAT_FILL:
        filled["national"] = NAT_KM
    # the national row is the one being talked about in this chapter: a quiet blue band behind it
    a = ramp(t, at(0, "コクドオカラデス"), 0.5)
    if a > 0:
        y = 70 + 74
        d.rounded_rectangle((56, y - 4, 720, y + 62), 12, fill=BLUE + (int(46 * a),), outline=BLUE + (int(150 * a),),
                            width=2)
    C.kinds_panel(d, filled, highlight="national" if t >= T_NAT_FILL else None)
    # the moment the number lands: a short flash on the value
    f = ramp(t, T_NAT_FILL, 0.15) * (1 - ramp(t, T_NAT_FILL + 0.3, 0.6))
    if f > 0:
        y = 70 + 74
        d.rounded_rectangle((458, y + 2, 712, y + 56), 10, outline=WHITE + (int(220 * f),), width=3)


# ---------------------------------------------------------------- the Earth and the Moon
SPACE_BG = None


def space_bg():
    global SPACE_BG
    if SPACE_BG is None:
        SPACE_BG = C.space_scene()
    return SPACE_BG.copy()


X0 = C._x0()                     # the Earth's surface on the line
X1M = C._x1()                    # the Moon's near surface
MX = C.MX


class Space0:
    """The opening's last picture, unchanged: tower, orange line, its labels, the dots, "？"."""

    # the opening ends 1.03x in (compose.py: s *= 1 + 0.03 * ease((t - promise) / 6), promise at 71.6 s of a 79.9 s
    # opening, so the push has finished). The picture and the lines are zoomed about the Earth's centre (EX, EY);
    # the labels keep their size and follow the zoomed positions. The zoom eases back to 1.0 as the chapter starts.
    PUSH, PUSH_T = 0.03, 1.8

    def __call__(self, t):
        k = 1 + self.PUSH * (1 - ease(t / self.PUSH_T))
        im = space_bg()
        d = ImageDraw.Draw(im, "RGBA")
        C.tower_line(d)
        tip = C.road_line(d, [(ORANGE, EXP_KM)])
        C.dots_to_moon(d, tip[0])
        if k > 1.00001:
            im = im.transform(im.size, Image.AFFINE, (1 / k, 0, EX - EX / k, 0, 1 / k, EY - EY / k), Image.BICUBIC)
        d = ImageDraw.Draw(im, "RGBA")
        zx = lambda x: EX + (x - EX) * k
        text(d, (EX, EY - 46), "地球", 44, anchor="ms", stroke=4)
        text(d, (zx(MX), EY - 46), "月", 44, anchor="ms", stroke=4)
        text(d, (zx(X0) - 6, EY + 38), f"高速道路 {kms(EXP_KM)} km", 30, fill=ORANGE, bold=True, stroke=3)
        text(d, (zx(X0) - 6, EY + 76), "東京の建物を積んだ塔 (前編)", 26, fill=CORAL, bold=True, stroke=3)
        text(d, (zx((tip[0] + MX) / 2), EY - 40), "？", 190, anchor="ms", stroke=6)
        return im, SPACE_CREDIT


class SpaceJoin:
    """The blue line runs on from the orange tip (space1), and later stays put, short of the Moon (space2)."""

    def __init__(self, t0, grow=None, ending=False):
        self.t0, self.grow, self.ending = t0, grow, ending

    def km(self, t):
        if self.grow is None:
            return JOIN_KM
        g0, g1 = self.grow
        return EXP_KM + NAT_KM * ease((t - g0) / (g1 - g0))

    def __call__(self, t):
        im = space_bg()
        d = ImageDraw.Draw(im, "RGBA")
        C.tower_line(d)
        km = self.km(t)
        tip = C.road_line(d, [(ORANGE, EXP_KM), (BLUE, NAT_KM)], upto_km=km)
        C.space_labels(d)
        # the line's label: the expressways' alone, then the joined road's
        j = 1.0 if self.grow is None else ramp(t, self.grow[0], 0.4)
        text(d, (X0 - 6, EY + 38), f"高速道路 {kms(EXP_KM)} km", 30, fill=ORANGE, bold=True, stroke=3, alpha=1 - j)
        if j > 0:
            text(d, (X0 - 6, EY + 30), "つないだ道", 40, alpha=j, stroke=4)
            text(d, (X0 + 204, EY + 30), f"{kms(km)} km", 40, fill=BLUE, alpha=j, stroke=4)
        text(d, (X0 - 6, EY + 92), "東京の建物を積んだ塔 (前編)", 30, fill=CORAL, bold=True, stroke=3)
        if not self.ending:
            # the "？" of the opening goes as the blue runs; the dots keep pointing at the Moon from the tip
            q = 1 - ramp(t, self.grow[0], 0.5)
            text(d, ((tip[0] + MX) / 2, EY - 40), "？", 190, anchor="ms", stroke=6, alpha=q)
            C.dots_to_moon(d, tip[0])
            # a bracket over the blue piece as it lands: this is the national roads
            b = ramp(t, self.grow[1], 0.4)
            if b > 0:
                xa, xb = C.km_to_xy(EXP_KM)[0], tip[0]
                y = EY - 30
                d.line((xa, y, xb, y), fill=BLUE + (int(255 * b),), width=3)
                d.line((xa, y, xa, y + 10), fill=BLUE + (int(255 * b),), width=3)
                d.line((xb, y, xb, y + 10), fill=BLUE + (int(255 * b),), width=3)
                text(d, ((xa + xb) / 2 + 60, y - 14), f"国道 {kms(NAT_KM)} km", 40, fill=BLUE, anchor="ls", alpha=b,
                     stroke=4)
            return im, SPACE_CREDIT
        # the ending: the tip is still by the Earth; a ring round the tip on "すぐそばに"; the dots run on to the Moon
        r = ramp(t, at(5, "マダ"), 0.4)
        if r > 0:
            pulse = 0.5 + 0.5 * math.cos(2 * math.pi * max(0.0, t - at(5, "マダ")) / 1.6)
            rad = 30 + 8 * pulse
            d.ellipse((tip[0] - rad, tip[1] - rad, tip[0] + rad, tip[1] + rad), outline=WHITE + (int(220 * r),),
                      width=4)
        dots = ease((t - at(5, "マダ")) / 2.0) if t < at(6) else 1.0
        dots = max(dots, 0.0)
        C.dots_to_moon(d, tip[0], upto=dots, alpha=1.0)
        m = ramp(t, at(6, "マダマダ"), 0.4)
        if m > 0:
            # the Moon, far: its name grows a little on "まだまだ遠い"
            k = 1 + 0.25 * m
            text(d, (MX, EY - 46 - 6 * m), "月", int(44 * k), anchor="ms", stroke=4)
        return im, SPACE_CREDIT


# ---------------------------------------------------------------- Japan flat, and the national roads peeled off
def national_layer(height=1000, cx=W / 2 + 120, cy=H / 2 - 10):
    """The national roads' layer as japan_map draws it (same box, same alpha boost), and where it goes."""
    x0, y0, w, h = C.map_geom(height, cx, cy)
    im = Image.open(C.ASSETS / "roads" / "national.png").resize((round(w), round(h)), Image.BOX)
    a = np.asarray(im).astype(np.float32)
    a[..., 3] = np.clip(a[..., 3] * 2.2, 0, 255)
    return Image.fromarray(a.astype(np.uint8)), (round(x0), round(y0))


class MapPeel:
    def __init__(self, t0):
        self.t0 = t0
        self.t_peel = at(0, "ハガシテ") - 0.1
        self.base = C.japan_map({"expressway": 1.0})          # the map with the expressways only
        self.nat, self.pos = national_layer()
        self.glow = self.nat.copy()
        # a soft glow for the blue: the layer blurred and strengthened
        from PIL import ImageFilter
        g = self.nat.filter(ImageFilter.GaussianBlur(6))
        ga = np.asarray(g).astype(np.float32)
        ga[..., 3] = np.clip(ga[..., 3] * 2.5, 0, 255)
        self.glow = Image.fromarray(ga.astype(np.uint8))

    def __call__(self, t):
        im = self.base.copy()
        # before the peel: the blue glows on the map (from half to full, plus a breathing glow)
        on = 0.5 + 0.5 * ramp(t, self.t0 + 0.1, 0.6)
        u = ease((t - self.t_peel) / 1.6)                      # the peel: up, a little larger, away
        if u <= 0:
            br = 0.35 + 0.25 * math.sin(2 * math.pi * (t - self.t0) / 1.4)
            im.alpha_composite(fade(self.glow, on * max(0.0, br)), self.pos)
            im.alpha_composite(fade(self.nat, on), self.pos)
            return im, (C.CREDIT_OSM, C.CREDIT_EARTH)
        # what is left behind: a faint trace where the blue was, for a moment
        trace = 0.25 * (1 - ramp(t, self.t_peel + 0.6, 0.8))
        if trace > 0:
            im.alpha_composite(fade(self.nat, trace), self.pos)
        s = 1 + 0.10 * u
        lay = self.nat.resize((int(self.nat.width * s), int(self.nat.height * s)), Image.BILINEAR)
        gl = self.glow.resize(lay.size, Image.BILINEAR)
        cx = self.pos[0] + self.nat.width / 2
        cy = self.pos[1] + self.nat.height / 2 - 140 * u
        p = (int(cx - lay.width / 2), int(cy - lay.height / 2))
        a = 1 - ease((t - self.t_peel - 0.7) / 0.9)
        # a shadow under the lifted sheet, dropping away as it rises
        sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        sh.putalpha(Image.eval(lay.getchannel("A"), lambda v: int(v * 0.5 * a)))
        im.alpha_composite(sh, (p[0] + int(20 * u), p[1] + int(60 * u)))
        im.alpha_composite(fade(gl, 0.6 * a), p)
        im.alpha_composite(fade(lay, a), p)
        return im, (C.CREDIT_OSM, C.CREDIT_EARTH)


# ---------------------------------------------------------------- the card: the peeled blue on its own, counted
class CountCard:
    def __init__(self, t0):
        self.t0 = t0
        self.c0, self.c1 = at(1, "ゴマン"), at(1, "サンキロメエトル") + 0.3
        nat, _ = national_layer()
        k = 0.56
        self.net = nat.resize((int(nat.width * k), int(nat.height * k)), Image.LANCZOS)
        self.bg = Image.new("RGBA", (W, H), DARK + (255,))

    def __call__(self, t):
        im = self.bg.copy()
        a = ramp(t, self.t0, 0.5)
        # the peeled sheet drifts down into place
        y = 400 - 40 * (1 - a) + C.bob(t, 0.0, 4)
        im.alpha_composite(fade(self.net, a), (150, int(y)))
        d = ImageDraw.Draw(im, "RGBA")
        b = ramp(t, at(1, "ニホンノ"), 0.4)
        C.card(d, (820, 400, 1820, 800), alpha=b)
        text(d, (1320, 500), "日本の国道", 64, anchor="ms", alpha=b)
        v = NAT_KM * ease((t - self.c0) / (self.c1 - self.c0)) if t >= self.c0 else 0
        k = 1 + 0.06 * (ramp(t, self.c1 - 0.1, 0.15) * (1 - ramp(t, self.c1 + 0.15, 0.3)))
        if t >= self.c0 - 0.3:
            text(d, (1320, 690), f"{kms(v)} km", int(120 * k), fill=BLUE, anchor="ms", alpha=b, stroke=4)
        return im, (C.CREDIT_ROADS, C.CREDIT_OSM)


# ---------------------------------------------------------------- the Earth large: laps
TOKYO = (139.7, 35.7)


def _vec(lon, lat):
    lo, la = math.radians(lon), math.radians(lat)
    return np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])


def _lonlat(v):
    return math.degrees(math.atan2(v[1], v[0])), math.degrees(math.asin(max(-1.0, min(1.0, v[2]))))


class Laps:
    """A line from Japan heading east on a great circle, round and round, each lap a little further south so the
    second lap is seen beside the first."""
    CX, CY, R = 1090.0, 600.0, 400.0
    STEP = 8.0                                                # degrees south per lap

    def __init__(self, t0):
        self.t0 = t0
        self.img, self.project = C.big_earth(cx=self.CX, cy=self.CY, r=self.R, lon0=170.0, lat0=10.0)
        a = _vec(*TOKYO)
        east = np.array([-math.sin(math.radians(TOKYO[0])), math.cos(math.radians(TOKYO[0])), 0.0])
        n = np.cross(a, east)
        self.a, self.b, self.n = a, east, n
        # the orange runs on "高速道路だけでは" and stops short; the blue runs on "つなぐと", past one lap on the second
        # "1周", and stops at 1.63 on "半分以上"
        self.o0, self.o1 = at(3) + 0.2, at(3, "イッシュウモ")
        self.b0 = at(3, "ツナグト")
        self.b1 = at(3, "イッシュウ", nth=1)
        self.b2 = at(3, "イジョオ") + 0.3

    def laps(self, t):
        e = EXP_KM / LAP_KM
        if t < self.b0:
            return e * ease((t - self.o0) / (self.o1 - self.o0))
        if t < self.b1:
            return e + (1 - e) * ((t - self.b0) / (self.b1 - self.b0)) ** 1.1
        return 1 + (LAPS - 1) * ease((t - self.b1) / (self.b2 - self.b1))

    def point(self, s):
        th = 2 * math.pi * s
        ph = -math.radians(self.STEP) * s
        v = math.cos(ph) * (math.cos(th) * self.a + math.sin(th) * self.b) + math.sin(ph) * self.n
        return self.project(*_lonlat(v))

    def __call__(self, t):
        im = self.img.copy()
        d = ImageDraw.Draw(im, "RGBA")
        L = self.laps(t)
        e = EXP_KM / LAP_KM
        # the path drawn in short pieces: behind the Earth faint, in front full
        n = max(2, int(L * 720))
        pts = [self.point(L * i / (n - 1)) for i in range(n)]
        for i in range(n - 1):
            s = L * i / (n - 1)
            col = ORANGE if s < e else BLUE
            (x0, y0, v0), (x1, y1, v1) = pts[i], pts[i + 1]
            a = 255 if (v0 and v1) else 60
            d.line((x0, y0, x1, y1), fill=col + (a,), width=7 if a == 255 else 4)
        # the start, in Japan
        sx, sy, _ = self.point(0)
        d.ellipse((sx - 9, sy - 9, sx + 9, sy + 9), fill=WHITE + (255,))
        text(d, (sx - 18, sy - 18), "日本", 40, anchor="rs", stroke=4)
        # the tip
        if L > 0.002:
            tx, ty, tv = pts[-1]
            if tv:
                d.ellipse((tx - 8, ty - 8, tx + 8, ty + 8), fill=(ORANGE if L < e else BLUE) + (255,),
                          outline=WHITE + (255,), width=2)
        # "1 周" where the line comes back to Japan
        a1 = ramp(t, self.b1, 0.3)
        if a1 > 0:
            k = 0.8 + 0.2 * ease((t - self.b1) / 0.3)
            text(d, (sx + 26, sy - 60), "1 周", int(64 * k), anchor="ls", alpha=a1, stroke=5)
        # the counter, right
        ca = ramp(t, self.t0 + 0.2, 0.4)
        text(d, (1880, 250), "地球を", 48, anchor="rs", alpha=ca, stroke=4)
        col = ORANGE if t < self.b0 else BLUE
        text(d, (1800, 380), f"{L:.2f}", 110, fill=col, anchor="rs", alpha=ca, stroke=5)
        text(d, (1880, 380), "周", 56, anchor="rs", alpha=ca, stroke=4)
        # the expressways alone: "1 周もできませんでした"
        na = ramp(t, at(3, "デキマセンデシタ"), 0.3) * (1 - ramp(t, self.b0, 0.3))
        if na > 0:
            text(d, (1880, 460), "高速道路だけ", 44, fill=ORANGE, anchor="rs", alpha=na, stroke=4)
        ja = ramp(t, self.b0, 0.3)
        if ja > 0:
            text(d, (1880, 460), "国道をつなぐと", 44, fill=BLUE, anchor="rs", alpha=ja, stroke=4)
        return im, (C.CREDIT_ROADS, C.CREDIT_EARTH, C.CREDIT_OSM)


# ---------------------------------------------------------------- bars from 0: the tower and the joined road
class Bars:
    X0, X1 = 160, 1760
    YT, YR, BH = 500, 690, 64                                  # bar tops: the tower, the road

    def __init__(self, t0):
        self.t0 = t0
        self.px = (self.X1 - self.X0) / JOIN_KM
        self.g0, self.g1 = at(4, "トオモ"), at(4, "オイコシマシタ") + 0.6
        self.r0 = at(4, "トオノ")
        self.r4 = at(4, "ヨンバイノ")
        self.bg = Image.new("RGBA", (W, H), DARK + (255,))

    def __call__(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        px = self.px
        # the axis at 0
        d.line((self.X0, self.YT - 80, self.X0, self.YR + self.BH + 70), fill=PALE + (255,), width=3)
        text(d, (self.X0, self.YR + self.BH + 120), "0 km", 40, fill=PALE, anchor="ms", bold=True)
        # the tower
        a = ramp(t, self.t0, 0.4)
        xt = self.X0 + TOWER_KM * px
        text(d, (self.X0 + 16, self.YT - 20), "東京の建物を積んだ塔 (前編)", 44, fill=CORAL, anchor="ls", alpha=a)
        d.rectangle((self.X0, self.YT, xt, self.YT + self.BH), fill=CORAL + (int(255 * a),))
        text(d, (xt + 20, self.YT + self.BH / 2), f"{kms(TOWER_KM)} km", 48, anchor="lm", alpha=a)
        # the road, growing past the tower on "追い越しました"
        g = ease((t - self.g0) / (self.g1 - self.g0))
        b = ramp(t, self.t0 + 0.2, 0.4)
        text(d, (self.X0 + 16, self.YR - 20), "つないだ道 (高速道路と国道)", 44, anchor="ls", alpha=b)
        L = JOIN_KM * g
        xo = self.X0 + min(L, EXP_KM) * px
        if L > 0:
            d.rectangle((self.X0, self.YR, xo, self.YR + self.BH), fill=ORANGE + (255,))
        if L > EXP_KM:
            d.rectangle((xo, self.YR, self.X0 + L * px, self.YR + self.BH), fill=BLUE + (255,))
        if g > 0:
            xe = self.X0 + L * px
            lab = f"{kms(L)} km"
            if xe + 20 + font(48).getlength(lab) < W - 40:
                text(d, (xe + 20, self.YR + self.BH / 2), lab, 48, anchor="lm")
            else:
                text(d, (xe - 20, self.YR + self.BH / 2), lab, 48, anchor="rm", stroke=4)
        # the tower laid along the road, one length at a time, from "塔の、およそ4倍"
        for k in range(4):
            u = ramp(t, self.r0 + 0.35 * k, 0.3)
            if u <= 0:
                continue
            xa = self.X0 + k * TOWER_KM * px
            xb = min(self.X0 + (k + 1) * TOWER_KM * px, self.X1)
            yb = self.YR + self.BH + 14
            d.rectangle((xa + 3, yb, xb - 3, yb + 22), outline=CORAL + (int(255 * u),), width=4)
            text(d, ((xa + xb) / 2, yb + 62), f"{k + 1}", 40, fill=CORAL, anchor="ms", alpha=u)
        c = ramp(t, self.r4, 0.3)
        if c > 0:
            k = 0.85 + 0.15 * ease((t - self.r4) / 0.3)
            text(d, (1760, 440), "およそ 4 倍", int(110 * k), anchor="rs", alpha=c, stroke=5)
        return im, (C.CREDIT_ROADS, C.CREDIT_TOWER)


# ---------------------------------------------------------------- the chapter
class Chapter1:
    FADE = 0.35

    def __init__(self):
        cut = lambda i, kana=None: at(i, kana) - 0.25
        st = [0.0, cut(0, "ニホンノ"), cut(1), cut(2), at(2, "ナリマシタ") + 1.1, cut(4), cut(5)]
        self.starts = st
        self.scenes = [Space0(), MapPeel(st[1]), CountCard(st[2]),
                       SpaceJoin(st[3], grow=(at(2, "ツナグト"), at(2, "ゴキロメエトルニ") + 0.4)),
                       Laps(st[4]), Bars(st[5]), SpaceJoin(st[6], ending=True)]

    def frame(self, t):
        k = max(i for i, s in enumerate(self.starts) if t >= s)
        im, credit = self.scenes[k](t)
        if k > 0 and t - self.starts[k] < self.FADE:
            prev, _ = self.scenes[k - 1](t)
            im = Image.blend(prev.convert("RGB"), im.convert("RGB"), ease((t - self.starts[k]) / self.FADE))
        im = im.convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        panel(d, t)
        C.subtitles(d, t, CH)
        C.credit_bar(d, C.credits(*credit))
        return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    ap.add_argument("--at", type=float, nargs="*", help="write single frames at these times to out/")
    args = ap.parse_args()
    c = Chapter1()
    print("scenes", [round(s, 2) for s in c.starts], "total", round(CH.total, 2), "laps", round(LAPS, 3),
          "ratio", round(JOIN_KM / TOWER_KM, 2))
    if args.at:
        (HERE / "out").mkdir(exist_ok=True)
        for t in args.at:
            c.frame(t).save(HERE / "out" / f"f_{t:05.1f}.jpg", quality=88)
        return
    if args.stills:
        print(C.contact_sheet(c.frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
        return
    print(C.render(c.frame, CH, HERE / "candidates" / "ch01.mp4"))


if __name__ == "__main__":
    main()
