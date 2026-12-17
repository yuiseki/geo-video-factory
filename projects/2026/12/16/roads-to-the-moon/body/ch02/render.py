"""Chapter 2: peeling off the prefectural roads (都道府県道を剥がす).

    python3 render.py              # candidates/ch02.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (each starts on its line of the narration, found by its words):
  map     Japan flat (common.japan_map): the prefectural roads (green) light up, and on "剥がして" lift off the map;
          the panel fills 都道府県道 129,836 km on the number; on "国道の2倍以上" a card of two bars from 0
  sum     a number card: the joined road as one bar from 0 (orange, blue, then green growing), 195,231 km
  laps    the Earth large: the joined road wound round it, about 5 laps
  space   the Earth and the Moon to one scale: green grows on from the tip of the blue; a white dotted mark stands
          halfway between the Earth and the Moon and bounces only when the line passes it
  house   いらすとや: houses, the narrow road in front (white = municipal), a man walking his dog; on "本当に届く"
          a man wondering
The four kinds panel stays top left through every scene (drawn once on the finished frame, never moving).
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from common import (CUM_KM, DARK, EY, EX, H, KM, LAP_KM, MX, PALE, ROAD, SPACE, W, WHITE, ease, font,  # noqa: E402
                    ramp, text)

CH = C.Chapter(2)
ILLUST = "イラスト: いらすとや"
CREDIT_BM = "衛星画像: NASA Blue Marble (NASA GIBS)"
ORANGE, BLUE, GREEN, MUNI = ROAD["expressway"], ROAD["national"], ROAD["prefectural"], ROAD["municipal"]
PIECES = [(ORANGE, KM["expressway"]), (BLUE, KM["national"]), (GREEN, KM["prefectural"])]


def line(words):
    for i, l in enumerate(CH.lines):
        if words in l["text"]:
            return i
    raise KeyError(words)


def at(words, kana=None):
    i = line(words)
    return CH.at(i, kana) if kana else CH.lines[i]["start"]


def fade_img(im, a):
    if a >= 0.999:
        return im
    im = im.copy()
    im.putalpha(Image.eval(im.getchannel("A"), lambda v: int(v * a)))
    return im


def kms_count(v):
    return f"{v:,.0f}"


# ---------------------------------------------------------------- the panel's state through the chapter
T_FILL = at("全部で12万", "ジュウ")          # the number spoken: 129,836 goes in


def panel(d, t):
    filled = {"expressway": KM["expressway"], "national": KM["national"]}
    hl = None
    if t >= T_FILL:
        filled["prefectural"] = KM["prefectural"]
        hl = "prefectural"
    if t >= at("残っているのは", "シチョオソンドオデス"):
        hl = "municipal"                     # the one still "？"
    C.kinds_panel(d, filled, highlight=hl)


# ---------------------------------------------------------------- scene: the map, green lit and peeled
class MapScene:
    def __init__(self, t0):
        self.t0 = t0
        self.t_lit = at("次は", "トドオフケンドオデス")
        self.t_peel = at("次は", "ハガシテ")
        self.t_twice = at("全部で12万", "コクドオノ")
        self.t_2x = at("全部で12万", "ニバイ")
        self.base = C.japan_map({"municipal": 0.3})
        key = next(iter(C._flat))
        self.green, self.gpos = C._flat[key][1]["prefectural"]
        g = self.green.copy()
        glow = g.filter(ImageFilter.GaussianBlur(6))
        self.glow = glow

    def __call__(self, t):
        im = self.base.copy()
        lit = 0.5 + 0.5 * ramp(t, self.t_lit, 0.5)
        u = ease((t - self.t_peel) / 1.4)
        if u < 0.999:
            dy = int(-160 * u)
            dx = int(-60 * u)
            a = lit * (1 - u)
            if u < 0.02:
                gl = fade_img(self.glow, 0.7 * ramp(t, self.t_lit, 0.5))
                im.alpha_composite(gl, self.gpos)
            im.alpha_composite(fade_img(self.green, a), (self.gpos[0] + dx, self.gpos[1] + dy))
        d = ImageDraw.Draw(im, "RGBA")
        # the card: two bars from 0, prefectural more than twice national
        b = ramp(t, self.t_twice - 0.2, 0.4)
        if b > 0:
            C.card(d, (60, 430, 640, 820), alpha=b)
            x0, full = 100, 480
            for k, (kind, name) in enumerate([("national", "国道"), ("prefectural", "都道府県道")]):
                y = 500 + k * 115
                text(d, (x0, y), name, 42, alpha=b, anchor="ls")
                grow = ease((t - self.t_twice) / 0.8)
                wpx = full * KM[kind] / KM["prefectural"] * grow
                d.rectangle((x0, y + 14, x0 + max(2, wpx), y + 58), fill=ROAD[kind] + (int(255 * b),))
            d.line((x0, 500 + 10, x0, 500 + 115 + 64), fill=PALE + (int(255 * b),), width=3)
            c = ramp(t, self.t_2x, 0.3)
            k = 0.85 + 0.15 * ease((t - self.t_2x) / 0.3)
            text(d, (350, 790), "2 倍以上", int(92 * k), fill=WHITE, anchor="ms", alpha=c)
        return im, (C.CREDIT_ROADS, C.CREDIT_OSM, CREDIT_BM)


# ---------------------------------------------------------------- scene: the joined road as one bar from 0
class SumScene:
    X0, X1, Y = 160, 1760, 700

    def __init__(self, t0):
        self.t0 = t0
        self.g0 = at("都道府県道をつなぐと", "ツナグト")
        self.g1 = at("都道府県道をつなぐと", "ジュウ")
        self.t_num = at("都道府県道をつなぐと", "イチキロメエトルニ")
        self.bg = C.canvas()[0]

    def __call__(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        g = ease((t - self.g0) / max(0.5, self.g1 - self.g0))
        total = CUM_KM["national"] + KM["prefectural"] * g
        sc = (self.X1 - self.X0) / CUM_KM["prefectural"]
        x = self.X0
        for col, km in [(ORANGE, KM["expressway"]), (BLUE, KM["national"]), (GREEN, KM["prefectural"] * g)]:
            d.rectangle((x, self.Y, x + km * sc, self.Y + 70), fill=col + (255,))
            x += km * sc
        d.line((self.X0, self.Y - 20, self.X0, self.Y + 90), fill=PALE + (255,), width=3)
        text(d, (self.X0, self.Y + 140), "0 km", 40, fill=PALE, anchor="ms", bold=True)
        text(d, (1250, 470), "つないだ道", 56, anchor="ms", alpha=ramp(t, self.t0 + 0.1, 0.4))
        v = round(total) if g < 0.999 else CUM_KM["prefectural"]
        k = 1.0 + 0.12 * math.sin(math.pi * min(1, max(0, (t - self.t_num) / 0.4)))
        text(d, (1250, 620), f"{kms_count(v)} km", int(116 * k), fill=WHITE, anchor="ms")
        return im, (C.CREDIT_ROADS,)


# ---------------------------------------------------------------- scene: about 5 laps of the Earth
class LapsScene:
    CX, CY, R = 1120, 560, 400
    LAT0, LAT1, LON0 = -22.0, 22.0, 70.0

    def __init__(self, t0):
        self.t0 = t0
        self.t5 = at("地球をおよそ5周", "ゴシュウ")
        self.bg, self.project = C.big_earth(cx=self.CX, cy=self.CY, r=self.R, lon0=150.0, lat0=10.0)
        s = np.arange(0, CUM_KM["prefectural"] + 1, 150.0)
        self.s = s
        self.pts = []
        for v in s:
            lon = self.LON0 + 360 * v / LAP_KM
            lat = self.LAT0 + (self.LAT1 - self.LAT0) * v / CUM_KM["prefectural"]
            self.pts.append(self.project(lon, lat))

    @staticmethod
    def colour(v):
        return ORANGE if v < CUM_KM["expressway"] else BLUE if v < CUM_KM["national"] else GREEN

    def __call__(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        g = ease((t - self.t0 - 0.2) / max(0.6, self.t5 + 0.4 - self.t0 - 0.2))
        upto = CUM_KM["prefectural"] * g
        for i in range(1, len(self.s)):
            if self.s[i] > upto:
                break
            (x0, y0, s0), (x1, y1, s1) = self.pts[i - 1], self.pts[i]
            if s0 and s1:
                d.line((x0, y0, x1, y1), fill=self.colour(self.s[i]) + (255,), width=6)
        laps = upto / LAP_KM
        a = ramp(t, self.t0 + 0.2, 0.3)
        if t < self.t5:
            text(d, (1860, 200), f"{laps:.1f} 周", 72, anchor="rs", alpha=a, stroke=4)
        else:
            k = 0.85 + 0.15 * ease((t - self.t5) / 0.3)
            text(d, (1860, 200), "およそ 5 周", int(96 * k), anchor="rs", stroke=5)
        text(d, (1860, 270), "地球を", 44, fill=PALE, anchor="rs", alpha=a, stroke=4)
        return im, (C.CREDIT_ROADS, C.CREDIT_EARTH, C.CREDIT_OSM)


# ---------------------------------------------------------------- scene: the Earth and the Moon
class SpaceScene:
    MID = (EX + MX) / 2                                  # halfway between the Earth and the Moon

    def __init__(self, t0):
        self.t0 = t0
        self.g0 = at("そして、地球と月", "ツナイダ")
        self.t_mark = at("そして、地球と月", "ツキマデノ")
        self.g1 = at("そして、地球と月", "コエマシタ") + 0.3
        self.bg = C.space_scene()
        # when the tip passes the mark (the growth eases, so find it)
        self.t_cross = None
        for tt in np.arange(self.g0, self.g1 + 0.5, 1 / 300):
            if C.km_to_xy(self.upto(tt))[0] >= self.MID:
                self.t_cross = float(tt)
                break

    def upto(self, t):
        g = ease((t - self.g0) / (self.g1 - self.g0))
        return CUM_KM["national"] + KM["prefectural"] * g

    def __call__(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        C.tower_line(d)
        tip = C.road_line(d, PIECES, upto_km=self.upto(t))
        C.dots_to_moon(d, tip[0])
        C.space_labels(d)
        # the mark halfway, bouncing only when the line passes it
        a = ramp(t, self.t_mark, 0.4)
        if a > 0:
            bounce = 0.0
            if self.t_cross is not None and t >= self.t_cross:
                u = (t - self.t_cross) / 0.7
                if u < 1:
                    bounce = math.sin(u * math.pi * 3) * (1 - u)
            hh = 150 * (1 + 0.35 * max(0, bounce)) + 0 * bounce
            wd = 4 + int(4 * abs(bounce))
            y = EY - hh
            while y < EY + hh:
                d.line((self.MID, y, self.MID, min(y + 14, EY + hh)), fill=WHITE + (int(235 * a),), width=wd)
                y += 26
            k = 1 + 0.25 * max(0, bounce)
            text(d, (self.MID, EY - hh - 20), "半分", int(48 * k), anchor="ms", alpha=a, stroke=4)
        return im, (C.CREDIT_ROADS, C.CREDIT_EARTH, C.CREDIT_TOWER, C.CREDIT_OSM)


# ---------------------------------------------------------------- scene: the narrow road in front of the house
class HouseScene:
    ROAD_Y0, ROAD_Y1 = 720, 800

    def __init__(self, t0, t1):
        self.t0, self.t1 = t0, t1
        self.t_road = at("残っているのは", "イエノ")
        self.t_ask = at("月までは、あと半分", "ホントオニ")
        self.house = C.irasutoya("tatemono_jutakugai.png", 460)
        self.walker = C.irasutoya("pet_sanpo_man.png", 230)
        q = C.irasutoya("businessman_question.png", 380)
        a = np.asarray(q).copy()
        r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
        greenish = (g > r + 30) & (g > b + 30)       # the "？" is green in the original: green means prefectural
        a[greenish, 0:3] = np.array(WHITE, np.uint8)
        self.asker = Image.fromarray(a)
        bg, d = C.canvas()
        top, bot = np.array([36, 36, 44]), np.array([16, 16, 21])
        gr = np.linspace(0, 1, H)[:, None, None]
        arr = (top + (bot - top) * gr) * np.ones((1, W, 1))
        bg = Image.fromarray(arr.astype(np.uint8)).convert("RGBA")
        d = ImageDraw.Draw(bg, "RGBA")
        d.rectangle((0, self.ROAD_Y0, W, self.ROAD_Y1), fill=(74, 74, 84, 255))       # the narrow road
        bg.alpha_composite(self.house, (820, self.ROAD_Y0 - self.house.height + 20))
        self.bg = bg

    def __call__(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        # the road's white edges light up when it is named (white = municipal roads)
        a = ramp(t, self.t_road, 0.5)
        for y in (self.ROAD_Y0, self.ROAD_Y1):
            d.line((0, y, W, y), fill=MUNI + (int(120 + 135 * a),), width=6)
        text(d, (80, (self.ROAD_Y0 + self.ROAD_Y1) / 2), "市町村道", 52, fill=MUNI, anchor="lm", alpha=a, stroke=4)
        # a man walking his dog along it, slowly
        u = (t - self.t0) / max(1.0, self.t1 - self.t0)
        x = int(380 + 420 * u)
        im.alpha_composite(self.walker, (x, self.ROAD_Y1 - 14 - self.walker.height + C.bob(t, 0.0, 4)))
        b = ramp(t, self.t_ask - 0.2, 0.4)
        if b > 0:
            im.alpha_composite(fade_img(self.asker, b), (1460, 440 + C.bob(t, 0.3, 6)))
        return im, (ILLUST,)


# ---------------------------------------------------------------- the chapter
class Chapter2:
    FADE = 0.3

    def __init__(self):
        cut = lambda words: at(words) - 0.25
        st = [0.0, cut("都道府県道をつなぐと"), cut("地球をおよそ5周"), cut("そして、地球と月"), cut("残っているのは")]
        self.starts = st
        self.scenes = [MapScene(0.0), SumScene(st[1]), LapsScene(st[2]), SpaceScene(st[3]), HouseScene(st[4], CH.total)]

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
    ap.add_argument("--at", type=float, nargs="*")
    args = ap.parse_args()
    c = Chapter2()
    print("scenes", [round(s, 2) for s in c.starts], "cross", c.scenes[3].t_cross, "total", round(CH.total, 2))
    if args.at:
        for t in args.at:
            c.frame(t).save(HERE / "out" / f"at_{t:05.1f}.jpg", quality=88)
        return
    if args.stills:
        print(C.contact_sheet(c.frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
        return
    print(C.render(c.frame, CH, HERE / "candidates" / "ch02.mp4"))


if __name__ == "__main__":
    main()
