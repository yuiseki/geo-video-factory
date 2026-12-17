"""Chapter 1: how far into space the tower reaches (塔は宇宙のどこまで届くか).

    python3 render.py              # candidates/ch01.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (each starts on its line of the narration, found by its words):
  hold     the opening's tower held at the edge of space (100 km), the top-left panel as in the opening
  karman   photo: von Kármán at the blackboard (NACA), "a very round number" (FAI)
  x15      photo: the X-15 in flight (NASA), the US Air Force's 80 km
  grow     the tower grows again from 100 km and passes the ISS (400 km); a log ruler of heights on the right
  iss      photo: the ISS (NASA), 90 minutes a lap, 16 sunrises a day
  grow2    held at the ISS (about 2 % of the buildings used), then on to the Earth's diameter
  earth    the Earth to one scale: the tower beside it as tall as its diameter, then through it to the South
           Atlantic and out the other side
  card     the whole tower's height, the buildings without a height left out (said once)
  gps      illustration (US Government): a GPS satellite, labelled 想像図
  gpsgap   the whole tower under the GPS orbit: 85 %, 3,063 km short
  moon?    a card: did it reach the Moon? (the Moon itself is kept for the last chapter)
Every number is computed from common.tower_data() / stacked_at() and the records summary, none written here.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from common import CORAL, G, GREY, H, PALE, SPACE, TX, W, WHITE, ease, font, ramp, text  # noqa: E402

CH = C.Chapter(1)
TD = C.tower_data()
N_ALL = len(TD["h"])
TOP_M = float(TD["top"][-1])
SUMMARY = json.loads((C.PROJ / "trial" / "records_summary_2025.json").read_text())
N_NOH = int(SUMMARY["records_without_height"])                 # buildings without a height, not stacked

EDGE_M, ISS_M, GPS_M, GEO_M = 100_000.0, 400_000.0, 20_200_000.0, 35_786_000.0
DIAM_M = 2 * C.R_EARTH * 1000
N_EDGE, N_ISS, N_DIAM = C.stacked_at(EDGE_M), C.stacked_at(ISS_M), C.stacked_at(DIAM_M)
OVER_KM = TOP_M / 1000 - DIAM_M / 1000                           # out the other side of the Earth
GPS_SHORT_KM = GPS_M / 1000 - TOP_M / 1000
GPS_SHARE = TOP_M / GPS_M


CREDIT_NACA = "写真: NACA / Wikimedia Commons (パブリックドメイン)"
CREDIT_NASA = "写真: NASA / Wikimedia Commons (パブリックドメイン)"
CREDIT_GPS = "GPS衛星の想像図: 米国政府 / Wikimedia Commons (パブリックドメイン)"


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


def backdrop():
    g = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([36, 36, 44]), np.array([17, 17, 22])
    arr = (top + (bot - top) * g) * np.ones((1, W, 1))
    return Image.fromarray(arr.astype(np.uint8)).convert("RGB")


def fit(img, scale=1.15):
    """A copy small enough to resize every frame, still covering the frame at the push-in's end."""
    iw, ih = img.size
    k = max(W / iw, H / ih) * scale
    if k < 1:
        img = img.resize((int(iw * k), int(ih * k)), Image.LANCZOS)
    return img


# ---------------------------------------------------------------- the tower scenes
class Tower:
    """The opening's tower scene, its height keyed in log space between (time, metres) keys; the top-left panel
    unmoving; a log ruler of heights on the right."""
    RX, RY0, RY1, LO, HI = 1850, 860, 150, 50_000.0, 40_000_000.0     # the ruler: x, y of LO, y of HI
    MARKS = [(EDGE_M, "宇宙の入口", SPACE), (ISS_M, "宇宙ステーション", SPACE), (DIAM_M, "地球の直径", WHITE),
             (GPS_M, "GPS衛星", SPACE), (GEO_M, "静止衛星", SPACE)]
    LINES = [(EDGE_M, "宇宙の入口 100 km", SPACE), (ISS_M, "宇宙ステーション 400 km", SPACE),
             (DIAM_M, "地球の直径 12,742 km", WHITE)]

    def __init__(self, keys, few=None, view_m=None):
        self.keys = keys                     # [(t, height in metres)], the height held outside them
        self.few = few                       # (t0, t1): the share of the 1.87 million used, under the panel
        self.view_m = view_m
        self.cache = {}

    def height(self, t):
        ks = self.keys
        if t <= ks[0][0]:
            return ks[0][1]
        for (ta, ha), (tb, hb) in zip(ks, ks[1:]):
            if t <= tb:
                u = ease((t - ta) / max(0.01, tb - ta)) if ha == hb else (t - ta) / max(0.01, tb - ta)
                return math.exp(math.log(ha) + (math.log(hb) - math.log(ha)) * u)
        return ks[-1][1]

    def ry(self, m):
        lv = (math.log10(m) - math.log10(self.LO)) / (math.log10(self.HI) - math.log10(self.LO))
        return self.RY0 + (self.RY1 - self.RY0) * lv

    def base(self, whole):
        if whole not in self.cache:
            if len(self.cache) > 4:
                self.cache.clear()
            hm = float(TD["top"][whole - 1])
            im, s, _ = C.tower_scene(hm, view_m=self.view_m, edge_of_space=False)
            d = ImageDraw.Draw(im, "RGBA")
            for m, lab, col in self.LINES:
                ky = G - m * s
                if 60 < ky < G - 20:
                    C.dashed_h(d, ky, col + (220,), x0=640 if ky < 440 else 0, x1=1480)   # clear of the panel
                    text(d, (TX + 60, ky - 14), lab, 40, fill=col, anchor="ls", stroke=4)
            self.cache[whole] = (im.convert("RGB"), hm, s)
        return self.cache[whole]

    def ruler(self, d, hm):
        d.line((self.RX, self.RY0, self.RX, self.RY1), fill=PALE + (200,), width=3)
        for m, lab, col in self.MARKS:
            y = self.ry(m)
            d.line((self.RX - 14, y, self.RX + 14, y), fill=col + (255,), width=3)
            text(d, (self.RX - 24, y), lab, 36, fill=col, anchor="rm", bold=True, stroke=3)
        y = self.ry(max(hm, self.LO))
        d.line((self.RX, self.RY0, self.RX, y), fill=CORAL + (255,), width=9)
        d.polygon([(self.RX + 14, y), (self.RX + 40, y - 14), (self.RX + 40, y + 14)], fill=CORAL + (255,))

    def __call__(self, t):
        whole = C.stacked_at(self.height(t))
        im, hm, s = self.base(whole)
        im = im.copy()
        d = ImageDraw.Draw(im, "RGBA")
        self.ruler(d, hm)
        C.tower_hud(d, hm, whole)
        if self.few:
            a = ramp(t, self.few[0], 0.4) * (1 - ramp(t, self.few[1], 0.3))
            if a > 0:
                pct = 100 * whole / C.ALL_BUILDINGS
                text(d, (72, 384), f"{pct:.1f} %", 56, fill=CORAL, alpha=a, stroke=5)
                text(d, (72 + font(56).getlength(f"{pct:.1f} %") + 16, 380), "しか使っていない", 40, alpha=a,
                     stroke=4)
        return im, s


class HoldScene:
    """Held at 100 km."""

    def __init__(self):
        self.tower = Tower([(0.0, EDGE_M)])

    def __call__(self, t):
        im, _ = self.tower(t)
        return im, (C.CREDIT_BUILDINGS,)


class GrowScene:
    """From 100 km past the ISS."""

    def __init__(self):
        t0 = at("積んでいきましょう", "ツンデ")
        t1 = at("国際宇宙ステーションを越え", "コエマシタ")
        self.tower = Tower([(t0, float(TD["top"][N_EDGE - 1])), (t1, float(TD["top"][N_ISS - 1]))])

    def __call__(self, t):
        im, _ = self.tower(t)
        return im, (C.CREDIT_BUILDINGS,)


class Grow2Scene:
    """Held at the ISS, the share of buildings used, then on to the Earth's diameter."""

    def __init__(self):
        t_iss = float(TD["top"][N_ISS - 1])
        g0 = at("さらに伸びて", "ノビテ")
        g1 = at("さらに伸びて", "コエマシタ")
        few = (at("ここまでに積んだ", "マダ"), g0)
        self.tower = Tower([(g0, t_iss), (g1, float(TD["top"][N_DIAM - 1]))], few=few)

    def __call__(self, t):
        im, _ = self.tower(t)
        return im, (C.CREDIT_BUILDINGS,)


class GpsGapScene:
    """The whole tower under the GPS orbit."""
    VIEW = 23_000_000.0

    def __init__(self):
        self.tower = Tower([(0.0, TOP_M)], view_m=self.VIEW)
        self.t85 = at("GPSの衛星", "ハチジュウ")
        self.t_gap = at("スマートフォン", "アト")
        self.t_short = at("スマートフォン", "トドキマセンデシタ")

    def __call__(self, t):
        im, s = self.tower(t)
        d = ImageDraw.Draw(im, "RGBA")
        gy = G - GPS_M * s
        ty = G - TOP_M * s
        C.dashed_h(d, gy, SPACE + (230,), x0=620, x1=1480)
        text(d, (TX + 60, gy - 14), "GPS衛星 20,200 km", 40, fill=SPACE, anchor="ls", stroke=4)
        a = ramp(t, self.t85, 0.35)
        if a > 0:
            k = 0.8 + 0.2 * ease((t - self.t85) / 0.3)
            text(d, (TX + 60, ty + 12), f"GPS衛星の高さの {100 * GPS_SHARE:.0f} %", int(56 * k), fill=CORAL,
                 alpha=a, stroke=5)
        a = ramp(t, self.t_gap, 0.35)
        if a > 0:
            C.dotted(d, (TX, ty - 12), (TX, gy + 10), SPACE + (int(255 * a),), step=14, r=3,
                     upto=ease((t - self.t_gap) / 0.6))
            text(d, (TX + 60, (gy + ty) / 2), f"あと {GPS_SHORT_KM:,.0f} km", 60, anchor="lm", alpha=a, stroke=5)
        return im, (C.CREDIT_BUILDINGS,)


# ---------------------------------------------------------------- photos
class PhotoScene:
    def __init__(self, ref, t0, t1, credit, zoom=(1.0, 1.08), focus=(0.5, 0.5)):
        self.img = fit(C.photo(ref), zoom[1] + 0.02)
        self.t0, self.t1, self.credit, self.zoom, self.focus = t0, t1, credit, zoom, focus

    def base(self, t):
        return C.photo_frame(self.img, t, self.t0, self.t1, zoom=self.zoom, focus=self.focus).convert("RGB")


class KarmanScene(PhotoScene):
    def __init__(self, t0, t1):
        super().__init__("commons:Theodore_von_Karman_-_GPN-2000-001500.jpg", t0, t1, CREDIT_NACA,
                         zoom=(1.0, 1.1), focus=(0.75, 0.3))
        self.t_name = at("フォン・カルマン", "フォン")
        self.t_round = at("フォン・カルマン", "トテモ")
        self.t_fai = at("フォン・カルマン", "コクサイコオクウレンメエノ")

    def __call__(self, t):
        im = self.base(t)
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t_name, 0.4)
        if a > 0:
            C.card(d, (60, 520, 860, 880), alpha=a)
            text(d, (100, 600), "科学者 フォン・カルマン", 48, anchor="ls", alpha=a)
            text(d, (100, 670), "宇宙の入口の 100 km を提案", 44, fill=PALE, anchor="ls", alpha=a)
            b = ramp(t, self.t_round, 0.3)
            k = 0.85 + 0.15 * ease((t - self.t_round) / 0.3)
            text(d, (100, 790), "「とても丸い数字」", int(68 * k), fill=SPACE, anchor="ls", alpha=a * b)
            c = ramp(t, self.t_fai, 0.4)
            text(d, (100, 850), "国際航空連盟 (FAI) の文書より", 40, fill=PALE, anchor="ls", alpha=a * c)
        return im, (self.credit,)


class X15Scene(PhotoScene):
    def __init__(self, t0, t1):
        super().__init__("commons:X-15_in_flight.jpg", t0, t1, CREDIT_NASA, zoom=(1.02, 1.1), focus=(0.6, 0.45))
        self.t_af = at("アメリカ空軍", "アメリカクウグンワ")
        self.t_80 = at("アメリカ空軍", "ハチジュッキロメエトルオ")
        self.t_wing = at("アメリカ空軍", "ウチュウヒコオシノ")

    def __call__(self, t):
        im = self.base(t)
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t_af, 0.4)
        if a > 0:
            C.card(d, (60, 60, 860, 400), alpha=a)
            text(d, (100, 140), "アメリカ空軍の線引き", 48, anchor="ls", alpha=a)
            b = ramp(t, self.t_80, 0.3)
            k = 0.8 + 0.2 * ease((t - self.t_80) / 0.3)
            text(d, (100, 270), "高さ 80 km", int(100 * k), fill=SPACE, anchor="ls", alpha=a * b)
            c = ramp(t, self.t_wing, 0.4)
            text(d, (100, 350), "超えたら 宇宙飛行士の記章", 44, anchor="ls", alpha=a * c)
        text(d, (W - 60, 860), "実験機 X-15", 44, anchor="rs", alpha=ramp(t, self.t0 + 0.3), stroke=4)
        return im, (self.credit,)


class IssScene(PhotoScene):
    def __init__(self, t0, t1):
        super().__init__("commons:International_Space_Station_after_undocking_of_STS-132.jpg", t0, t1,
                         CREDIT_NASA, zoom=(1.0, 1.08), focus=(0.5, 0.4))
        self.t_90 = at("90分で", "キュウジュップンデ")
        self.t_16 = at("90分で", "ジュウ")

    def __call__(self, t):
        im = self.base(t)
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (60, 110), "国際宇宙ステーション", 52, anchor="ls", alpha=ramp(t, self.t0 + 0.2), stroke=5)
        a = ramp(t, self.t_90, 0.35)
        if a > 0:
            C.card(d, (1240, 560, 1860, 880), alpha=a)
            text(d, (1550, 640), "90分で地球を1周", 48, anchor="ms", alpha=a)
            b = ramp(t, self.t_16, 0.3)
            k = 0.75 + 0.25 * ease((t - self.t_16) / 0.3)
            text(d, (1550, 780), "1日に 16 回", int(92 * k), fill=SPACE, anchor="ms", alpha=a * b)
            text(d, (1550, 850), "日の出を見る", 44, anchor="ms", alpha=a * b)
        return im, (self.credit,)


class GpsScene(PhotoScene):
    def __init__(self, t0, t1):
        super().__init__("commons:GPS-IIRM.jpg", t0, t1, CREDIT_GPS, zoom=(1.0, 1.08), focus=(0.3, 0.35))
        self.t_h = at("GPSの衛星", "ジイピイエスエエセエノ")

    def __call__(self, t):
        im = self.base(t)
        d = ImageDraw.Draw(im, "RGBA")
        C.card(d, (W - 260, 50, W - 60, 140))
        text(d, (W - 160, 113), "想像図", 48, anchor="ms")
        text(d, (60, 120), "GPS衛星", 60, anchor="ls", alpha=ramp(t, self.t0 + 0.3), stroke=5)
        a = ramp(t, self.t_h, 0.35)
        if a > 0:
            C.card(d, (1180, 620, 1860, 880), alpha=a)
            text(d, (1520, 700), "GPS衛星の高さ", 48, anchor="ms", alpha=a)
            text(d, (1520, 830), "およそ 20,200 km", 80, fill=SPACE, anchor="ms", alpha=a)
        return im, (self.credit,)


# ---------------------------------------------------------------- the Earth to scale
class EarthScene:
    Y_TOP = 70

    def __init__(self, t0):
        self.t0 = t0
        self.s = (G - self.Y_TOP) / (TOP_M / 1000) * 0.985       # px per km: the whole tower fits from Tokyo down
        self.r = C.R_EARTH * self.s
        self.cx, self.cy = 760, self.Y_TOP + self.r
        img = C.space_bg()
        C.earth(img, self.cx, self.cy, self.r, lon0=139.75, lat0=35.68 - 90)    # Tokyo on the top of the disc
        self.bg = C.to_image(img).convert("RGB")
        self.t_side = t0 + 0.3
        self.t_stick = at("突き刺す", "ツキサスト")
        self.t_through = at("突き刺す", "ツキヌケテ")
        self.t_atl = at("突き刺す", "ミナミタイセエヨオニ")
        self.t_more0 = at("突き刺す", "サラニ")
        self.t_more1 = at("突き刺す", "アマリマス")
        self.t_side_out = at("突き刺す")

    def __call__(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        top, bot = self.cy - self.r, self.cy + self.r
        # the Earth's diameter, a white dimension line on the left
        xd = self.cx - self.r - 70
        d.line((xd, top, xd, bot), fill=WHITE + (230,), width=3)
        for y in (top, bot):
            d.line((xd - 16, y, xd + 16, y), fill=WHITE + (230,), width=3)
        text(d, (xd - 30, self.cy - 30), "地球の直径", 44, anchor="rs", stroke=4)
        text(d, (xd - 30, self.cy + 30), "12,742 km", 44, anchor="ra", stroke=4)
        # the tower beside the Earth, as tall as its diameter
        a = ramp(t, self.t_side, 0.5) * (1 - ramp(t, self.t_side_out, 0.4))
        if a > 0:
            xs = 1250
            d.rectangle((xs - 8, top, xs + 8, bot), fill=CORAL + (int(255 * a),))
            for y in (top, bot):
                C.dashed_h(d, y, WHITE + (int(150 * a),), x0=self.cx + 10, x1=xs - 20, dash=12, gap=10, width=2)
            text(d, (xs + 30, top + 60), "東京の塔", 48, fill=CORAL, alpha=a, stroke=4)
            text(d, (xs + 30, top + 116), f"積んだ建物 {N_DIAM:,} 棟", 40, alpha=a, stroke=4)
        # Tokyo, and the tower stuck through the Earth
        b = ramp(t, self.t_stick - 0.4, 0.4)
        if b > 0:
            d.ellipse((self.cx - 9, top - 9, self.cx + 9, top + 9), fill=CORAL + (int(255 * b),))
            text(d, (self.cx - 30, top + 30), "東京", 44, anchor="rm", alpha=b, stroke=4)
            if t < self.t_more0:
                km = DIAM_M / 1000 * ease((t - self.t_stick) / max(0.3, self.t_through - self.t_stick))
            else:
                km = DIAM_M / 1000 + OVER_KM * ease((t - self.t_more0) / max(0.3, self.t_more1 - self.t_more0))
            if km > 0:
                y1 = top + km * self.s
                inside = min(y1, bot)
                d.rectangle((self.cx - 7, top, self.cx + 7, inside), fill=CORAL + (210,))
                if y1 > bot:
                    d.rectangle((self.cx - 8, bot, self.cx + 8, y1), fill=CORAL + (255,))
        c = ramp(t, self.t_atl, 0.4)
        if c > 0:
            d.ellipse((self.cx - 9, bot - 9, self.cx + 9, bot + 9), fill=WHITE + (int(255 * c),))
            text(d, (self.cx - 30, bot - 20), "南大西洋", 44, anchor="rs", alpha=c, stroke=4)
            text(d, (self.cx - 30, bot + 20), "(東京の反対側)", 36, fill=PALE, anchor="ra", alpha=c, stroke=4)
        e = ramp(t, self.t_more0 + 0.6, 0.4)
        if e > 0:
            y_end = top + TOP_M / 1000 * self.s
            text(d, (self.cx + 40, (bot + y_end) / 2), f"{OVER_KM:,.0f} km 余る", 56, fill=CORAL, anchor="lm",
                 alpha=e, stroke=5)
        return im, (C.CREDIT_EARTH,)


# ---------------------------------------------------------------- cards
class TotalCard:
    def __init__(self, t0):
        self.t0 = t0
        self.c0 = at("最後の1棟", "イットオオ")
        self.c1 = at("最後の1棟", "ナナキロメエトルニ")
        self.t_note = at("高さのデータが無い", "タカサノ")

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (W / 2, 250), "東京の塔の高さ", 60, anchor="ms", alpha=ramp(t, self.t0, 0.4))
        u = ease((t - self.c0) / max(0.3, self.c1 - self.c0))
        n = int(N_DIAM + (N_ALL - N_DIAM) * u)
        km = float(TD["top"][n - 1]) / 1000
        k = 1.0 + 0.08 * (ease((t - self.c1) / 0.25) - ease((t - self.c1 - 0.25) / 0.3))
        text(d, (W / 2, 520), f"{km:,.0f} km", int(200 * k), fill=CORAL, anchor="ms")
        text(d, (W / 2, 640), f"積んだ建物  {n:,} 棟", 56, anchor="ms")
        a = ramp(t, self.t_note, 0.4)
        if a > 0:
            pct = 100 * N_NOH / (N_NOH + N_ALL)
            text(d, (W / 2, 800), f"高さのデータが無い {N_NOH:,} 件 (約{pct:.0f} %) は積んでいない", 44, fill=PALE,
                 anchor="ms", alpha=a)
        return im, (C.CREDIT_BUILDINGS,)


class MoonQuestion:
    def __init__(self, t0):
        self.t0 = t0
        self.t_q = at("月までは", "トドイタ")

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (W / 2, 420), "東京の塔は、月まで届いたのか", 72, anchor="ms", alpha=ramp(t, self.t0 + 0.1, 0.4))
        a = ramp(t, self.t_q, 0.3)
        k = 0.7 + 0.3 * ease((t - self.t_q) / 0.4)
        text(d, (W / 2, 760), "？", int(240 * k), anchor="ms", alpha=a)
        return im, ()


# ---------------------------------------------------------------- the chapter
class Chapter1:
    FADE = 0.3

    def __init__(self):
        cut = lambda words: at(words) - 0.2
        st = [0.0, cut("フォン・カルマン"), cut("アメリカ空軍"), cut("積んでいきましょう"), cut("90分で"),
              cut("ここまでに積んだ"), at("さらに伸びて", "コレワ") - 0.25, cut("最後の1棟"), cut("GPSの衛星"),
              at("GPSの衛星", "トオキョオノ") - 0.2, cut("月までは")]
        self.starts = st
        end = lambda k: st[k + 1] if k + 1 < len(st) else CH.total
        self.scenes = [HoldScene(), KarmanScene(st[1], end(1)), X15Scene(st[2], end(2)), GrowScene(),
                       IssScene(st[4], end(4)), Grow2Scene(), EarthScene(st[6]), TotalCard(st[7]),
                       GpsScene(st[8], end(8)), GpsGapScene(), MoonQuestion(st[10])]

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
    c = Chapter1()
    print("tower km", round(TOP_M / 1000, 1), "blocks", N_ALL, "edge", N_EDGE, "iss", N_ISS, "diam", N_DIAM,
          "over km", round(OVER_KM), "gps short", round(GPS_SHORT_KM), "gps share", round(GPS_SHARE, 3),
          "no height", N_NOH, "scenes", [round(s, 2) for s in c.starts])
    if args.stills:
        print(C.contact_sheet(c.frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
        return
    print(C.render(c.frame, CH, HERE / "candidates" / "ch01.mp4"))


if __name__ == "__main__":
    main()
