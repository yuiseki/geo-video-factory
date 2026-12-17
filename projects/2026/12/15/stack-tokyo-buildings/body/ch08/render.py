"""Chapter 8: geostationary satellites and the space elevator (静止衛星と宇宙エレベーター).

    python3 render.py              # candidates/ch08.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (each starts on its line of the narration, found by its words):
  orbits     the Earth with, to one scale, the tower from Tokyo and the GPS and geostationary orbits (SPACE dotted)
  pole       the Earth seen from above the North Pole, turning; a geostationary satellite (Himawari) turns with it
  bars       the tower's height against the geostationary height, from 0
  elevator   our own picture of the space elevator (Obayashi's 2012 concept): a cable from the equator past the
             geostationary orbit, 96,000 km, to one scale; the tower laid along it
  year       a card: the year the concept aims at
The tower's length comes from common.TOWER_KM; the orbits and the concept are fixed facts (script.md).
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
from common import CORAL, GREY, H, PALE, R_EARTH, SPACE, W, WHITE, ease, font, ramp, text  # noqa: E402

CH = C.Chapter(8)
TOWER_KM = C.TOWER_KM
GPS_KM = 20_200.0          # NASA Earth Observatory (script.md, chapter 1)
GEO_KM = 35_786.0          # geostationary altitude
CABLE_KM = 96_000.0        # Obayashi, 2012
TOKYO_LAT, HIMAWARI_LON = 35.68, 140.7
ILLUST = "イラスト: いらすとや"
EARTH_ONLY = C.CREDIT_EARTH.split("、")[0]
CREDIT_ELEV = "宇宙エレベーターの図: 大林組「宇宙エレベーター建設構想」(2012年) の数字をもとに描いた図"


def line(words):
    for i, l in enumerate(CH.lines):
        if words in l["text"]:
            return i
    raise KeyError(words)


def at(words, kana=None, frac=0.0):
    i = line(words)
    if kana:
        try:
            return CH.at(i, kana)
        except KeyError:
            pass
    return CH.lines[i]["start"] + frac * CH.lines[i]["dur"]


def dotted_circle(d, cx, cy, r, fill, step=20, rr=3, upto=1.0, a0=-math.pi / 2):
    n = max(12, int(2 * math.pi * r / step))
    for k in range(n):
        if k / n > upto:
            break
        a = a0 + 2 * math.pi * k / n
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if -10 < x < W + 10 and -10 < y < H + 10:
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=fill)


def backdrop():
    g = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([36, 36, 44]), np.array([17, 17, 22])
    return Image.fromarray(((top + (bot - top) * g) * np.ones((1, W, 1))).astype(np.uint8)).convert("RGB")


# ---------------------------------------------------------------- the Earth, the tower and the orbits
class Orbits:
    CX, CY, RG = 760, 490, 430         # RG: the geostationary orbit's radius in px

    def __init__(self, t0):
        self.t0 = t0
        self.s = self.RG / (R_EARTH + GEO_KM)
        self.r = R_EARTH * self.s
        img = C.space_bg()
        lat0 = TOKYO_LAT - 60
        C.earth(img, self.CX, self.CY, self.r, 139.75, lat0, lift=1.6)
        self.base = C.to_image(img).convert("RGB")
        p0, ph = math.radians(lat0), math.radians(TOKYO_LAT)
        self.ty = self.CY - self.r * (math.cos(p0) * math.sin(ph) - math.sin(p0) * math.cos(ph))
        self.tip = self.CY - (self.r + TOWER_KM * self.s)      # the tower stands radially; Tokyo is on the meridian
        self.t_geo = at("さらに上", "セエシエエセエガ", 0.7) - 0.3
        self.t_alt = at("さらに上", "タカサ", 0.35)

    def __call__(self, t):
        im = self.base.copy()
        d = ImageDraw.Draw(im, "RGBA")
        cx, cy = self.CX, self.CY
        rgps = (R_EARTH + GPS_KM) * self.s
        a = ramp(t, self.t0, 0.4)
        dotted_circle(d, cx, cy, rgps, SPACE + (int(200 * a),), step=18)
        text(d, (cx, cy - rgps - 16), f"GPS衛星  {GPS_KM:,.0f} km", 40, fill=SPACE, anchor="ms", alpha=a, stroke=4)
        u = ease((t - self.t_alt) / 1.6)
        if u > 0:
            dotted_circle(d, cx, cy, self.RG, SPACE + (235,), step=20, rr=4, upto=u)
        b = ramp(t, self.t_geo, 0.4)
        text(d, (cx + self.RG + 24, cy - 10), "静止衛星", 52, fill=SPACE, anchor="ls", alpha=b, stroke=4)
        text(d, (cx + self.RG + 24, cy + 46), f"高さ {GEO_KM:,.0f} km", 44, anchor="ls", alpha=b, stroke=4)
        # the tower
        d.line((cx, self.ty, cx, self.tip), fill=CORAL + (255,), width=7)
        ym = (self.ty + self.tip) / 2
        text(d, (cx - 24, ym), "東京の塔", 44, fill=CORAL, anchor="rs", stroke=4)
        text(d, (cx - 24, ym + 48), f"{TOWER_KM:,.0f} km", 40, anchor="rs", bold=True, stroke=4)
        return im, (EARTH_ONLY,)


# ---------------------------------------------------------------- seen from above the North Pole
class Pole:
    CX, CY, RG = 820, 480, 420

    def __init__(self, t0):
        self.t0 = t0
        self.s = self.RG / (R_EARTH + GEO_KM)
        self.r = R_EARTH * self.s
        self.bg = C.space_bg()
        self.sat = C.irasutoya("space_jinkoueisei.png", 96)
        self.t1 = at("静止衛星は")
        self.t2 = at("静止衛星は", "オナジミノ", 0.85)       # end of the turning
        self.t_same = at("静止衛星は", "チキュウノ", 0.13)
        self.t_still = at("静止衛星は", "イツモ", 0.47)
        self.t_hima = at("静止衛星は", "ヒマワリモ", 0.84)

    def __call__(self, t):
        u = (t - self.t0) / max(1.0, self.t2 - self.t0)
        turn = 150 * u                                         # degrees the Earth has turned (not to time scale)
        # seen from above the pole, a longitude L sits at the screen angle L - lon0, counter-clockwise from the
        # bottom; the Earth turns east (counter-clockwise), so lon0 falls as it turns
        lon0 = HIMAWARI_LON + 135 - turn
        img = self.bg.copy()
        C.earth(img, self.CX, self.CY, self.r, lon0, 90, lift=1.6)
        im = C.to_image(img).convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        dotted_circle(d, self.CX, self.CY, self.RG, SPACE + (220,), step=20, rr=4)
        # the angle on screen of Himawari's longitude (counter-clockwise from the bottom as the Earth turns)
        th = math.radians(HIMAWARI_LON - lon0)
        dx, dy = math.sin(th), math.cos(th)
        jx, jy = self.CX + self.r * math.cos(math.radians(TOKYO_LAT)) * dx, self.CY + self.r * math.cos(
            math.radians(TOKYO_LAT)) * dy
        sx, sy = self.CX + self.RG * dx, self.CY + self.RG * dy
        a = ramp(t, self.t_still, 0.4)
        C.dotted(d, (jx, jy), (sx, sy), WHITE + (int(200 * a),), step=14, r=2)
        d.ellipse((jx - 6, jy - 6, jx + 6, jy + 6), fill=WHITE + (255,))
        im.paste(self.sat, (int(sx - self.sat.width / 2), int(sy - self.sat.height / 2)), self.sat)
        text(d, (jx + 14 * dx + 12, jy + 14 * dy), "日本", 40, anchor="lm", stroke=4)
        text(d, (72, 110), "北極の上から見た地球", 44, fill=PALE, anchor="ls", stroke=4)
        b = ramp(t, self.t_same, 0.4)
        text(d, (72, 200), "地球の自転と同じ速さで回る", 48, anchor="ls", alpha=b, stroke=4)
        text(d, (72, 270), "いつも同じ場所の上", 48, fill=SPACE, anchor="ls", alpha=a, stroke=4)
        c = ramp(t, self.t_hima, 0.4)
        text(d, (sx + 60 * dx + (60 if dx >= 0 else -60), sy + 60 * dy), "ひまわり", 52, anchor="lm" if dx >= 0 else "rm",
             alpha=c, stroke=5)
        return im, (EARTH_ONLY, ILLUST)


# ---------------------------------------------------------------- the tower against the geostationary height
class Bars:
    X0, BAR, Y0 = 560, 1100, 380

    def __init__(self, t0):
        self.t0 = t0
        self.t_tower = at("半分ほど", "トオワ", 0.3)
        self.t_half = at("半分ほど", "ハンブン", 0.8)

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        g = ease((t - self.t0) / 0.8)
        k = self.BAR / GEO_KM
        d.line((self.X0, self.Y0 - 40, self.X0, self.Y0 + 330), fill=PALE + (255,), width=3)
        text(d, (self.X0, self.Y0 + 380), "0", 36, fill=PALE, anchor="ms", bold=True)
        d.rectangle((self.X0, self.Y0, self.X0 + GEO_KM * k * g, self.Y0 + 90), fill=SPACE + (255,))
        text(d, (self.X0 - 24, self.Y0 + 64), "静止衛星の高さ", 44, anchor="rs")
        text(d, (self.X0 + GEO_KM * k * g - 16, self.Y0 + 64), f"{GEO_KM:,.0f} km", 44, fill=(36, 36, 44),
             anchor="rs", alpha=g)
        u = ease((t - self.t_tower) / 0.8)
        y1 = self.Y0 + 190
        d.rectangle((self.X0, y1, self.X0 + max(2, TOWER_KM * k * u), y1 + 90), fill=CORAL + (255,))
        text(d, (self.X0 - 24, y1 + 64), "東京の塔", 44, anchor="rs")
        text(d, (self.X0 + TOWER_KM * k * u + 20, y1 + 64), f"{TOWER_KM:,.0f} km", 44, anchor="ls", alpha=u)
        a = ramp(t, self.t_half, 0.3)
        if a > 0:
            xh = self.X0 + GEO_KM * k / 2
            C.dotted(d, (xh, self.Y0 - 30), (xh, y1 + 120), WHITE + (int(220 * a),), step=14, r=3)
            text(d, (xh, self.Y0 - 50), "半分", 44, anchor="ms", alpha=a)
            kk = 0.8 + 0.2 * ease((t - self.t_half) / 0.3)
            text(d, (W - 120, 240), f"{100 * TOWER_KM / GEO_KM:.0f} %", int(120 * kk), fill=CORAL, anchor="rs",
                 alpha=a)
            text(d, (W - 120, 120), "静止衛星の高さの", 44, anchor="rs", alpha=a)
        text(d, (100, 140), "東京の塔と、静止衛星の高さ", 48, anchor="ls")
        return im, (C.CREDIT_BUILDINGS,)


# ---------------------------------------------------------------- the space elevator, our own picture
class Elevator:
    CX, CY, XEND = 170, 500, 1800

    def __init__(self, t0):
        self.t0 = t0
        self.s = (self.XEND - self.CX) / (R_EARTH + CABLE_KM)
        self.r = R_EARTH * self.s
        img = C.space_bg()
        C.earth(img, self.CX, self.CY, self.r, 60, 0, lift=1.6)     # the right limb is the Pacific at the equator
        self.base = C.to_image(img).convert("RGB")
        self.xs = self.CX + self.r                                   # the foot of the cable, on the equator
        self.xg = self.CX + (R_EARTH + GEO_KM) * self.s
        self.t_name = at("宇宙エレベーター", "ウチュウエレベエタア", 0.8)
        self.t_geo = at("宇宙エレベーター", "セエシエエセエノ", 0.05)
        self.t_ob = at("大林組が")
        self.t_sea = at("大林組が", "セキドオノ", 0.4)
        self.t_len0 = at("大林組が", "ナガサ", 0.55)
        self.t_len1 = at("大林組が", "ケエブルオ", 0.76)
        self.t_tower = at("5分の1", "トオワ", 0.15)
        self.t_pct = at("5分の1", "ゴブンノ", 0.6)

    def __call__(self, t):
        im = self.base.copy()
        d = ImageDraw.Draw(im, "RGBA")
        cy = self.CY
        a = ramp(t, self.t_geo, 0.5)
        dotted_circle(d, self.CX, cy, self.xg - self.CX, SPACE + (int(220 * a),), step=20, rr=4)
        text(d, (self.xg + 16, cy - 390), "静止衛星の高さ", 44, fill=SPACE, anchor="ls", alpha=a, stroke=4)
        text(d, (self.xg + 16, cy - 340), f"{GEO_KM:,.0f} km", 40, anchor="ls", alpha=a, stroke=4)
        # the cable: up to the geostationary height on its name, then on to its full length
        u1 = ease((t - self.t_name) / 1.0)
        u2 = ease((t - self.t_len0) / max(0.5, self.t_len1 - self.t_len0))
        x1 = self.xs + (self.xg - self.xs) * u1 + (self.XEND - self.xg) * u2
        if u1 > 0:
            d.line((self.xs, cy, x1, cy), fill=WHITE + (255,), width=3)
            if u2 >= 1:
                d.rectangle((self.XEND - 4, cy - 14, self.XEND + 14, cy + 14), fill=WHITE + (255,))
            # a climber going up the cable
            cu = ((t - self.t_name) * 0.03) % 1.0
            xc = self.xs + 20 + (min(x1, self.xg) - self.xs - 40) * cu
            d.rectangle((xc - 10, cy - 9, xc + 10, cy + 9), fill=WHITE + (255,))
        b = ramp(t, self.t_name, 0.4)
        text(d, (1330, cy - 210), "宇宙エレベーター", 64, anchor="ms", alpha=b, stroke=5)
        c = ramp(t, self.t_ob, 0.4)
        text(d, (1330, cy - 150), "大林組の構想 (2012年)", 44, fill=PALE, anchor="ms", alpha=c,
             stroke=4)
        e = ramp(t, self.t_sea, 0.4)
        text(d, (self.xs - 10, cy + 160), "赤道の海から", 44, anchor="ms", alpha=e, stroke=4)
        if e > 0:
            d.line((self.xs, cy + 112, self.xs, cy + 20), fill=WHITE + (int(220 * e),), width=3)
        f = ramp(t, self.t_len1 - 0.3, 0.4)
        text(d, (self.XEND, cy - 40), "ケーブルの長さ", 44, anchor="rs", alpha=f, stroke=4)
        text(d, (self.XEND, cy + 90), f"{CABLE_KM:,.0f} km", 64, anchor="rs", alpha=f, stroke=5)
        # the tower laid along the cable
        g = ease((t - self.t_tower) / 0.7)
        if g > 0:
            xt = self.xs + TOWER_KM * self.s * g
            d.line((self.xs, cy - 16, xt, cy - 16), fill=CORAL + (255,), width=8)
            text(d, (self.xs + 30, cy + 70), "東京の塔", 44, fill=CORAL, anchor="ls", alpha=g, stroke=4)
        h = ramp(t, self.t_pct, 0.3)
        if h > 0:
            C.card(d, (1180, 650, 1860, 880), alpha=h)
            text(d, (1520, 730), "東京の塔は、ケーブルの", 44, anchor="ms", alpha=h)
            kk = 0.8 + 0.2 * ease((t - self.t_pct) / 0.3)
            text(d, (1520, 856), f"{100 * TOWER_KM / CABLE_KM:.1f} %", int(110 * kk), fill=CORAL, anchor="ms",
                 alpha=h)
        return im, (EARTH_ONLY, CREDIT_ELEV)


class Year:
    def __init__(self, t0):
        self.t0 = t0
        self.t_y = at("2050年", "ニセン", 0.68)

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t0, 0.4)
        text(d, (W / 2, 330), "大林組の宇宙エレベーター建設構想が目指す完成", 52, anchor="ms", alpha=a)
        b = ramp(t, self.t_y, 0.3)
        k = 0.8 + 0.2 * ease((t - self.t_y) / 0.3)
        text(d, (W / 2, 640), "2050年", int(220 * k), anchor="ms", alpha=b)
        return im, (CREDIT_ELEV,)


class Chapter8:
    FADE = 0.3

    def __init__(self):
        cut = lambda words: at(words) - 0.2
        self.starts = [0.0, cut("静止衛星は"), cut("半分ほど"), cut("宇宙エレベーター"), cut("2050年")]
        self.scenes = [Orbits(self.starts[0]), Pole(self.starts[1]), Bars(self.starts[2]), Elevator(self.starts[3]),
                       Year(self.starts[4])]

    def frame(self, t):
        k = max(i for i, s in enumerate(self.starts) if t >= s)
        im, credit = self.scenes[k](t)
        if k > 0 and t - self.starts[k] < self.FADE:
            prev, _ = self.scenes[k - 1](t)
            im = Image.blend(prev.convert("RGB"), im.convert("RGB"), ease((t - self.starts[k]) / self.FADE))
        im = im.convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        C.subtitles(d, t, CH)
        C.credit_bar(d, C.credits(*credit))
        return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    args = ap.parse_args()
    c = Chapter8()
    print("tower/GEO", round(100 * TOWER_KM / GEO_KM, 1), "tower/cable", round(100 * TOWER_KM / CABLE_KM, 1))
    if args.stills:
        print(C.contact_sheet(c.frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
        return
    print(C.render(c.frame, CH, HERE / "candidates" / "ch08.mp4"))


if __name__ == "__main__":
    main()
