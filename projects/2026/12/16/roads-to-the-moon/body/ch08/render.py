"""Chapter 8: which prefecture's roads are the longest (どの都道府県の道がいちばん長いか).

    python3 prep_prefs.py          # once: the prefectures' outlines (N03) into tmp/.cache/roads-to-the-moon/
    python3 render.py              # candidates/ch08.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (each starts on its line of the narration):
  map      the 47 prefectures on the flat map of Japan; the legend first, the colours hidden while the question is
           asked, then filled by the length of their roads (one new colour, violet); Hokkaido, then Ibaraki, outlined
           in yellow with their cards                                                                   (lines 0-2)
  ibaraki  Ibaraki's shape, the cards "面積 24 位" and "人が住める土地の広さ 4 位", then its roads (OSM)    (line 3)
  chart    47 horizontal bars, longest first, axis from 0; the prefecture talked about yellow; Tokyo 23rd (line 4)
  short    three bars: Okinawa 8,270, Tottori 9,020 and Japan's expressways 9,201 (orange)              (lines 5-6)
  space    the Earth and the Moon: the prefectures' roads joined longest first, the 8th (Fukuoka) reaches the Moon
                                                                                                          (line 7)
  gifu     the square of all the road land (10,753 km²) beside Gifu's shape, to one scale               (line 8)
Numbers: trial/road_breakdown_mlit2025.json (表4, the designated cities added to their prefectures).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from common import GREY, H, PALE, ROAD, SPACE, W, WHITE, YELLOW, ease, font, ramp, text  # noqa: E402

CH = C.Chapter(8)
RB = json.loads((C.PROJ / "trial" / "road_breakdown_mlit2025.json").read_text())
PREFS = sorted(RB["prefectures"], key=lambda p: -p["km"])          # longest first
KM_OF = {p["name"]: p["km"] for p in PREFS}
RANK = {p["name"]: i + 1 for i, p in enumerate(PREFS)}
ROAD_AREA = RB["road_area_km2"]                                    # 10,752.8
GIFU_AREA = 10_621.29                                              # 国土地理院「全国都道府県市区町村別面積調」
N_MOON = RB["longest_first_prefectures_to_reach_moon"]             # 8
SHAPES = json.loads((C.REPO / "tmp" / ".cache" / "roads-to-the-moon" / "pref_rings_n03_2021.json").read_text())
RINGS = {k: v["rings"] for k, v in SHAPES["prefectures"].items()}
assert set(RINGS) == set(KM_OF), set(RINGS) ^ set(KM_OF)

# ---------------------------------------------------------------- new colours (legend shown before they mean anything)
PREF = (186, 132, 255)        # a prefecture's roads' length, on the map (violet; light = long)
LAND = (92, 104, 128)         # a prefecture's land, a shape (slate)
ROADLAND = (232, 198, 140)    # the land under all the roads, gathered (sand)

CREDIT_N03 = "行政区域: 国土数値情報 (国土交通省、2021 年)"
CREDIT_IBARAKI = "順位: 茨城県「地理と気候」"
CREDIT_AREA = "面積: 国土地理院「全国都道府県市区町村別面積調」"

L_Q, L_HOK, L_IBA, L_IBA2, L_RANK, L_SHORT, L_EXP, L_MOON, L_LAND = range(9)
T_HOK = CH.at(L_HOK)
T_HOK_NAME = CH.at(L_HOK, "ホッカイドオデス")
T_HOK_NUM = CH.at(L_HOK, "キュウマン")
T_HOK_LAP = CH.at(L_HOK, "チキュウオ")
T_IBA = CH.at(L_IBA)
T_IBA_NAME = CH.at(L_IBA, "イバラキケンデス")
T_IBA_NUM = CH.at(L_IBA, "ゴマン")
T_IBA2 = CH.at(L_IBA2)
T_AREA = CH.at(L_IBA2, "メンセキワ")
T_AREA_NUM = CH.at(L_IBA2, "ニジュウ")
T_LIVE = CH.at(L_IBA2, "ヒトガ")
T_LIVE_NUM = CH.at(L_IBA2, "ヨンバンメ")
T_ROADS = CH.at(L_IBA2, "ソコニ")
T_RANK = CH.at(L_RANK)
T_AICHI = CH.at(L_RANK, "アイチケン")
T_NAGANO = CH.at(L_RANK, "ナガノケンデシタ")
T_TOKYO = CH.at(L_RANK, "トオキョオトノ")
T_TOKYO_NUM = CH.at(L_RANK, "ニマン")
T_SHORT = CH.at(L_SHORT)
T_OKI = CH.at(L_SHORT, "オキナワケンノ")
T_OKI_NUM = CH.at(L_SHORT, "ハッセン")
T_TOT = CH.at(L_SHORT, "トットリケンノ")
T_TOT_NUM = CH.at(L_SHORT, "キュウセン")
T_EXP = CH.at(L_EXP)
T_EXP_BAR = CH.at(L_EXP, "ニホンノ")
T_EXP_SHORT = CH.at(L_EXP, "ミジカイ")
T_MOON = CH.at(L_MOON)
T_CHAIN = CH.at(L_MOON, "ジュンニ")
T_EIGHT = CH.at(L_MOON, "ヤッツメノ")
T_FUK = CH.at(L_MOON, "フクオカケンデ")
T_REACH = CH.at(L_MOON, "ツキニ")
T_LAND = CH.at(L_LAND)
T_GATHER = CH.at(L_LAND, "アツメルト")
T_LAND_NUM = CH.at(L_LAND, "イチマン")
T_GIFU = CH.at(L_LAND, "ギフケンヨリ")
T_WIDER = CH.at(L_LAND, "スコシ")
FADE = 0.4


def mix(a, b, u):
    u = max(0.0, min(1.0, u))
    return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))


BG = None


def bg():
    global BG
    if BG is None:
        im, d = C.canvas()
        for y in range(0, H, 4):
            u = y / H
            d.rectangle((0, y, W, y + 4), fill=(int(10 + (4 - 10) * u), int(16 + (6 - 16) * u), int(32 + (14 - 32) * u), 255))
        BG = im
    return BG.copy()


def fill_rings(size, rings, xy, value=255, ss=1):
    """An L mask of the rings, drawn at ss times the size and shrunk (smooth edges)."""
    m = Image.new("L", (size[0] * ss, size[1] * ss), 0)
    d = ImageDraw.Draw(m)
    for r in rings:
        pts = [xy(x, y) for x, y in r]
        d.polygon([(px * ss, py * ss) for px, py in pts], fill=value)
    return m.resize(size, Image.LANCZOS) if ss > 1 else m


def tint(mask: Image.Image, colour, alpha=1.0):
    im = Image.new("RGBA", mask.size, colour + (0,))
    im.putalpha(Image.eval(mask, lambda v: int(v * alpha)))
    return im


def fade(im: Image.Image, a: float) -> Image.Image:
    im = im.copy()
    im.putalpha(Image.eval(im.getchannel("A"), lambda v: int(v * a)))
    return im


def legend(d, x, y, a):
    """The violet's meaning, shown before the colours: dark = short, light = long."""
    if a <= 0:
        return
    C.card(d, (x - 24, y - 84, x + 460, y + 116), alpha=a)
    text(d, (x, y - 24), "都道府県の道の長さ", 40, anchor="ls", alpha=a, bold=True)
    for i in range(0, 400, 4):
        c = pref_colour(i / 400 * 1.0)
        d.rectangle((x + 10 + i, y, x + 14 + i, y + 40), fill=c + (int(255 * a),))
    text(d, (x + 10, y + 96), "短い", 40, fill=PALE, anchor="ls", alpha=a)
    text(d, (x + 410, y + 96), "長い", 40, fill=PALE, anchor="rs", alpha=a)


def pref_colour(u):
    """u: a prefecture's roads' length over the longest's (0..1), from dark violet to light."""
    return mix((40, 26, 72), (226, 200, 255), 0.06 + 0.94 * u)


# ---------------------------------------------------------------- scene: the map of the 47 prefectures
class MapScene:
    def __init__(self):
        self.base = C.japan_map({})
        names = list(KM_OF)
        lab = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(lab)
        for i, n in enumerate(names):
            for r in RINGS[n]:
                d.polygon([C.lonlat_xy(x, y) for x, y in r], fill=i + 1)
        L = np.asarray(lab)
        self.idx = {n: i + 1 for i, n in enumerate(names)}
        mx = max(KM_OF.values())
        hidden = np.zeros((H, W, 4), np.uint8)
        shown = np.zeros((H, W, 4), np.uint8)
        land = L > 0
        hidden[land] = LAND + (235,)
        lut = np.zeros((48, 3), np.uint8)
        for n, i in self.idx.items():
            lut[i] = pref_colour(KM_OF[n] / mx)
        shown[..., :3] = lut[L]
        shown[..., 3] = np.where(land, 240, 0)
        # borders between prefectures, dark
        b = np.zeros_like(land)
        b[:, 1:] |= (L[:, 1:] != L[:, :-1]) & (L[:, 1:] > 0) & (L[:, :-1] > 0)
        b[1:, :] |= (L[1:, :] != L[:-1, :]) & (L[1:, :] > 0) & (L[:-1, :] > 0)
        for a in (hidden, shown):
            a[b] = (12, 14, 26, 255)
        self.hidden, self.shown = Image.fromarray(hidden), Image.fromarray(shown)
        self.outline, self.centre = {}, {}
        for n in ("北海道", "茨城県"):
            m = Image.fromarray(((L == self.idx[n]) * 255).astype(np.uint8))
            ring = np.asarray(m.filter(ImageFilter.MaxFilter(7))).astype(int) - np.asarray(m.filter(ImageFilter.MinFilter(3)))
            self.outline[n] = Image.fromarray(np.clip(ring, 0, 255).astype(np.uint8))
            ys, xs = np.nonzero(L == self.idx[n])
            self.centre[n] = (float(np.median(xs)), float(np.median(ys)))
        self.credit_q = C.credits(C.CREDIT_EARTH, CREDIT_N03)
        self.credit = C.credits(C.CREDIT_ROADS, C.CREDIT_EARTH, CREDIT_N03)

    def __call__(self, t):
        im = self.base.copy()
        u = ramp(t, T_HOK_NAME - 0.3, 0.8)          # the colours, once the first answer is said
        im.alpha_composite(self.hidden if u <= 0 else (self.shown if u >= 1 else Image.blend(self.hidden, self.shown, u)))
        d = ImageDraw.Draw(im, "RGBA")
        # the question, top left, until the answer
        q = ramp(t, 0.6, 0.4) * (1 - ramp(t, T_HOK_NAME - 0.4, 0.4))
        text(d, (70, 140), "どの都道府県の道が、", 60, alpha=q, stroke=6, bold=True)
        text(d, (70, 220), "いちばん長い？", 72, alpha=q, stroke=6, bold=True)
        legend(d, 90, 740, ramp(t, 1.4, 0.4))
        # Hokkaido, then Ibaraki
        hk = ramp(t, T_HOK_NAME, 0.3) * (1 - ramp(t, T_IBA - 0.2, 0.3))
        ib = ramp(t, T_IBA_NAME, 0.3)
        for n, a in (("北海道", hk), ("茨城県", ib)):
            if a > 0:
                im.alpha_composite(tint(self.outline[n], YELLOW, a))
        d = ImageDraw.Draw(im, "RGBA")
        self.card(d, t, "北海道", hk, T_HOK_NUM, (60, 180, 620, 600), lap=ramp(t, T_HOK_LAP, 0.35))
        self.card(d, t, "茨城県", ib, T_IBA_NUM, (60, 280, 620, 600))
        return im, (self.credit_q if t < T_HOK_NAME - 0.3 else self.credit)

    def card(self, d, t, name, a, t_num, box, lap=0.0):
        if a <= 0:
            return
        x0, y0, x1, y1 = box
        cx, cy = self.centre[name]
        d.line(((x1, (y0 + y1) / 2), (cx, cy)), fill=YELLOW + (int(220 * a),), width=4)
        C.card(d, box, alpha=a)
        text(d, (x0 + 40, y0 + 90), f"{RANK[name]} 位", 64, fill=YELLOW, alpha=a, bold=True)
        text(d, (x0 + 230, y0 + 90), name, 64, alpha=a, bold=True)
        text(d, (x0 + 40, y0 + 210), f"{KM_OF[name]:,.0f} km", 96, alpha=a * ramp(t, t_num, 0.3), bold=True)
        if lap > 0:
            text(d, (x0 + 40, y0 + 335), "地球 2 周以上", 56, fill=PALE, alpha=a * lap, bold=True)


# ---------------------------------------------------------------- scene: Ibaraki, its ranks and its roads
IB_BOX = (139.62, 35.70, 140.92, 37.00)           # lon/lat, the crop
IB_H = 840
IB_W = round(IB_H * (IB_BOX[2] - IB_BOX[0]) * math.cos(math.radians(35)) / (IB_BOX[3] - IB_BOX[1]))
IB_X, IB_Y = 110, 70


class IbarakiScene:
    def __init__(self):
        w0, s0, e0, n0 = IB_BOX

        def xy(lon, lat):
            return (lon - w0) / (e0 - w0) * IB_W, (n0 - lat) / (n0 - s0) * IB_H
        self.mask = fill_rings((IB_W, IB_H), RINGS["茨城県"], xy, ss=2)
        self.shape = tint(self.mask, LAND)
        # the four kinds of road (the opening's layers, OSM) cut to Ibaraki
        mw0, ms0, me0, mn0 = C.MAP_BOX
        roads = Image.new("RGBA", (IB_W, IB_H), (0, 0, 0, 0))
        for k in ["prefectural", "municipal", "national", "expressway"]:
            src = Image.open(C.ASSETS / "roads" / f"{k}.png")
            sx, sy = src.width / (me0 - mw0), src.height / (mn0 - ms0)
            box = ((w0 - mw0) * sx, (mn0 - n0) * sy, (e0 - mw0) * sx, (mn0 - s0) * sy)
            lay = src.resize((IB_W, IB_H), Image.BICUBIC, box=box)
            a = np.asarray(lay).astype(np.float32)
            a[..., 3] = np.clip(a[..., 3] * 2.6, 0, 255) * (np.asarray(self.mask) / 255)
            roads.alpha_composite(Image.fromarray(a.astype(np.uint8)))
        self.roads = roads
        self.credit = C.credits(C.CREDIT_ROADS, CREDIT_IBARAKI, CREDIT_N03)
        self.credit_roads = C.credits(C.CREDIT_ROADS, CREDIT_IBARAKI, CREDIT_N03, C.CREDIT_OSM)

    def __call__(self, t):
        im = bg()
        im.alpha_composite(self.shape, (IB_X, IB_Y))
        r = ramp(t, T_ROADS, 1.0)
        if r > 0:
            im.alpha_composite(fade(self.roads, r), (IB_X, IB_Y))
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (IB_X + IB_W * 0.42, IB_Y + IB_H * 0.42), "茨城県", 72, anchor="mm", stroke=6, bold=True,
             alpha=1 - 0.6 * r)
        self.rank(d, t, (900, 170, 1830, 450), "茨城県の面積", "全国 24 位", T_AREA, T_AREA_NUM, T_LIVE - 0.2)
        self.rank(d, t, (900, 510, 1830, 790), "茨城県の、人が住める土地の広さ", "全国 4 位", T_LIVE, T_LIVE_NUM, T_ROADS)
        return im, (self.credit if r <= 0 else self.credit_roads)

    def rank(self, d, t, box, small, big, t0, t_num, t_off):
        a = ramp(t, t0, 0.35)
        if a <= 0:
            return
        x0, y0, x1, y1 = box
        C.card(d, box, alpha=a)
        text(d, ((x0 + x1) / 2, y0 + 80), small, 48, fill=PALE, anchor="ms", alpha=a, bold=True)
        n = ramp(t, t_num, 0.3)
        talk = 1 - ramp(t, t_off, 0.4)
        pop = 1 + 0.06 * math.sin(math.pi * min(1, max(0, (t - t_num) / 0.5)))
        text(d, ((x0 + x1) / 2, y0 + 210), big, int(110 * pop), fill=mix(WHITE, YELLOW, talk), anchor="ms", alpha=a * n,
             bold=True)


# ---------------------------------------------------------------- scene: 47 bars, longest first
CX0, CX1, C_MAX = 210, 1310, 100_000              # the axis: 0 .. 10 万 km
ROW0, PITCH, BAR = 90, 15.4, 11


def cbx(v):
    return CX0 + (CX1 - CX0) * v / C_MAX


class ChartScene:
    # (name, when it starts being talked about, when it stops; label row y)
    CALLS = [("北海道", None, None, 115), ("茨城県", None, None, 185), ("愛知県", T_AICHI, T_NAGANO, 255),
             ("長野県", T_NAGANO, T_TOKYO, 325), ("東京都", T_TOKYO, 1e9, None)]

    def __init__(self):
        self.credit = C.credits(C.CREDIT_ROADS)

    def __call__(self, t):
        im = bg()
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, T_RANK - 0.1, 0.4)
        ya = ROW0 + PITCH * 46 + 30
        for v in range(0, C_MAX + 1, 20_000):
            x = cbx(v)
            d.line((x, ROW0 - 20, x, ya), fill=(120, 140, 180, int(90 * a)), width=2)
            text(d, (x, ya + 48), "0" if v == 0 else f"{v // 10_000} 万", 40, fill=PALE, anchor="ms", alpha=a)
        text(d, (CX1 + 110, ya + 48), "km", 40, fill=PALE, anchor="ms", alpha=a)
        text(d, (CX0 - 20, ROW0 + 6), "1 位", 40, fill=PALE, anchor="rm", alpha=a)
        text(d, (CX0 - 20, ROW0 + PITCH * 46), "47 位", 40, fill=PALE, anchor="rm", alpha=a)
        talk = {}
        for n, t0, t1, _ in self.CALLS:
            if t0 is not None:
                talk[n] = ramp(t, t0, 0.3) * (1 - ramp(t, t1 - 0.1, 0.3))
        for i, p in enumerate(PREFS):
            y = ROW0 + PITCH * i
            g = ease((t - T_RANK - 0.2 - 0.02 * i) / 0.8)
            if g <= 0:
                continue
            c = mix(GREY, YELLOW, talk.get(p["name"], 0))
            d.rectangle((CX0, y - BAR / 2, CX0 + max(2, (cbx(p["km"]) - CX0) * g), y + BAR / 2), fill=c + (255,))
        # the labels of the prefectures talked about (and the two just named on the map)
        for n, t0, t1, ly in self.CALLS:
            i = RANK[n] - 1
            y = ROW0 + PITCH * i
            la = ramp(t, T_RANK + 1.0, 0.4) if t0 is None else ramp(t, t0, 0.3)
            if la <= 0:
                continue
            u = talk.get(n, 0)
            col = mix(PALE, YELLOW, u)
            ly = y if ly is None else ly
            xe = cbx(KM_OF[n])
            lx = 1370
            d.line(((xe + 10, y), (lx - 14, ly)), fill=col + (int(200 * la),), width=3)
            s = f"{RANK[n]} 位  {n}  {KM_OF[n]:,.0f} km"
            size = 46 if u > 0 or n in ("北海道", "茨城県") else 44
            text(d, (lx, ly), s, size, fill=col if u > 0 else (WHITE if n == "東京都" else PALE), anchor="lm",
                 alpha=la, bold=True, stroke=3)
        return im, self.credit


# ---------------------------------------------------------------- scene: the two shortest and the expressways
SX0, SX1, S_MAX = 640, 1740, 10_000
SROWS = [300, 450, 600]
SBAR = 100


def sbx(v):
    return SX0 + (SX1 - SX0) * v / S_MAX


class ShortScene:
    def __init__(self):
        self.credit = C.credits(C.CREDIT_ROADS)

    def __call__(self, t):
        im = bg()
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, T_SHORT - 0.1, 0.4)
        text(d, (W / 2, 140), "道がいちばん短い都道府県", 60, anchor="ms", alpha=a, bold=True)
        ya = SROWS[-1] + SBAR / 2 + 30
        for v in range(0, S_MAX + 1, 2_000):
            x = sbx(v)
            d.line((x, SROWS[0] - SBAR / 2 - 20, x, ya), fill=(120, 140, 180, int(90 * a)), width=2)
            text(d, (x, ya + 50), f"{v:,}", 40, fill=PALE, anchor="ms", alpha=a)
        text(d, (SX1 + 40, ya + 100), "km", 40, fill=PALE, anchor="rs", alpha=a)
        both = ramp(t, T_EXP, 0.3)
        rows = [("沖縄県", KM_OF["沖縄県"], T_OKI, T_OKI_NUM,
                 max(ramp(t, T_OKI, 0.3) * (1 - ramp(t, T_TOT - 0.1, 0.3)), both)),
                ("鳥取県", KM_OF["鳥取県"], T_TOT, T_TOT_NUM, max(ramp(t, T_TOT, 0.3), both)),
                ("日本の高速道路", C.KM["expressway"], T_EXP_BAR, T_EXP_BAR + 0.6, None)]
        for (name, v, t0, tn, talk), y in zip(rows, SROWS):
            la = ramp(t, t0, 0.3)
            if la <= 0:
                continue
            text(d, (SX0 - 30, y), name, 52, anchor="rm", alpha=la, bold=True,
                 fill=ROAD["expressway"] if talk is None else WHITE)
            g = ease((t - t0) / 0.7)
            c = ROAD["expressway"] if talk is None else mix(GREY, YELLOW, talk)
            d.rectangle((SX0, y - SBAR / 2, SX0 + (sbx(v) - SX0) * g, y + SBAR / 2), fill=c + (255,))
            text(d, (sbx(v) - 20, y + 2), f"{v:,.0f} km", 48, fill=(10, 14, 26), anchor="rm",
                 alpha=ramp(t, tn, 0.3) * (g > 0.95), bold=True)
        # the expressways' end, carried up over the two prefectures' bars
        e = ramp(t, T_EXP_SHORT, 0.4)
        if e > 0:
            x = sbx(C.KM["expressway"])
            for y in range(int(SROWS[0] - SBAR / 2 - 20), int(SROWS[2]), 18):
                d.line((x, y, x, y + 10), fill=ROAD["expressway"] + (int(255 * e),), width=4)
            text(d, (W / 2, 850), "沖縄県の道も、鳥取県の道も、日本の高速道路より短い", 52, anchor="ms", alpha=e, bold=True,
                 stroke=4)
        return im, self.credit


# ---------------------------------------------------------------- scene: the prefectures joined to the Moon
SPACE_BG = None
TONES = [SPACE, GREY]                              # alternate, to tell one prefecture's piece from the next


class SpaceScene:
    def __init__(self):
        global SPACE_BG
        if SPACE_BG is None:
            SPACE_BG = C.space_scene()
        self.pieces = [(TONES[i % 2], p["km"]) for i, p in enumerate(PREFS[:N_MOON])]
        self.cum = np.cumsum([0] + [p["km"] for p in PREFS[:N_MOON]])
        # when each prefecture's piece has run its whole length: Hokkaido by "順に", the next six evenly up to
        # "8つ目の", Fukuoka creeping to the Moon by "月に" and folding back after
        ends = [T_CHAIN] + list(np.linspace(T_CHAIN, T_EIGHT, N_MOON - 1)[1:])
        self.keys = [(T_MOON + 0.1, 0.0)] + [(te, self.cum[i + 1]) for i, te in enumerate(ends)]
        self.keys += [(T_FUK, self.cum[N_MOON - 1]), (T_REACH, C.leg_km()), (T_REACH + 0.8, self.cum[N_MOON])]
        self.credit = C.credits(C.CREDIT_ROADS, C.CREDIT_EARTH)

    def km(self, t):
        ks = self.keys
        if t <= ks[0][0]:
            return 0.0
        for (t0, k0), (t1, k1) in zip(ks, ks[1:]):
            if t <= t1:
                return k0 + (k1 - k0) * ((t - t0) / max(1e-6, t1 - t0))
        return ks[-1][1]

    def __call__(self, t):
        im = SPACE_BG.copy()
        d = ImageDraw.Draw(im, "RGBA")
        km = self.km(t)
        tip = C.road_line(d, self.pieces, upto_km=max(km, 1.0), width=9)
        C.dots_to_moon(d, tip[0] if km < C.leg_km() else C._x1() + 100)
        C.space_labels(d)
        for i, p in enumerate(PREFS[:N_MOON]):
            if km <= self.cum[i]:
                break
            la = min(1.0, (km - self.cum[i]) / 6000)
            mid = (self.cum[i] + min(km, self.cum[i + 1])) / 2
            x, y = C.km_to_xy(min(mid, C.leg_km() - 1))
            if i % 2 == 0:
                text(d, (min(x, C.MX - 130), y - 30), f"{i + 1} {p['name']}", 40, fill=TONES[0], anchor="ms", alpha=la,
                     stroke=4, bold=True)
            else:
                text(d, (min(x, C.MX - 60), y + 74), f"{i + 1} {p['name']}", 40, fill=TONES[0], anchor="ms", alpha=la,
                     stroke=4, bold=True)
        r = ramp(t, T_REACH, 0.35)
        if r > 0:
            glow = 1 + 0.08 * math.sin(math.pi * min(1, max(0, (t - T_REACH) / 0.6)))
            text(d, (W / 2, 300), "8 つ目の福岡県で、月に届く", int(76 * glow), anchor="ms", alpha=r, stroke=6, bold=True)
        text(d, (W / 2, 190), "道の長い都道府県から、順につなぐ", 56, anchor="ms", alpha=ramp(t, T_MOON, 0.4), stroke=5,
             bold=True)
        return im, self.credit


# ---------------------------------------------------------------- scene: the road land gathered, beside Gifu
PX_KM = 3.6                                       # px per km, both shapes
SIDE = math.sqrt(ROAD_AREA) * PX_KM


class GifuScene:
    def __init__(self):
        rings = RINGS["岐阜県"]
        xs = [p[0] for r in rings for p in r]
        ys = [p[1] for r in rings for p in r]
        lon0, lat0 = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        kx, ky = 111.32 * math.cos(math.radians(lat0)) * PX_KM, 110.57 * PX_KM
        self.gw, self.gh = int((max(xs) - min(xs)) * kx) + 8, int((max(ys) - min(ys)) * ky) + 8

        def xy(lon, lat):
            return (lon - min(xs)) * kx + 4, (max(ys) - lat) * ky + 4
        self.gifu = tint(fill_rings((self.gw, self.gh), rings, xy, ss=2), LAND)
        self.credit = C.credits(C.CREDIT_ROADS, CREDIT_AREA, CREDIT_N03)

    def __call__(self, t):
        im = bg()
        d = ImageDraw.Draw(im, "RGBA")
        cy = 450
        g = ramp(t, T_GIFU, 0.6)
        # the square of the road land: grows at "集めると", then steps right when Gifu comes in
        s = ease((t - T_GATHER) / 0.8)
        sx = W / 2 + (1330 - W / 2) * g
        if s > 0:
            h = SIDE * s / 2
            d.rectangle((sx - h, cy - h, sx + h, cy + h), fill=ROADLAND + (255,))
            text(d, (sx, cy + SIDE / 2 + 64), "日本の道の土地", 48, anchor="ms", alpha=s, bold=True, fill=ROADLAND)
            text(d, (sx, cy + SIDE / 2 + 130), f"{ROAD_AREA:,.0f} km²", 64, anchor="ms",
                 alpha=ramp(t, T_LAND_NUM, 0.3), bold=True)
        if g > 0:
            gx = 590
            im.alpha_composite(fade(self.gifu, g), (int(gx - self.gw / 2), int(cy - self.gh / 2)))
            d = ImageDraw.Draw(im, "RGBA")
            text(d, (gx, cy + self.gh / 2 + 64), "岐阜県", 48, anchor="ms", alpha=g, bold=True)
            text(d, (gx, cy + self.gh / 2 + 130), f"{GIFU_AREA:,.0f} km²", 64, anchor="ms", alpha=g, bold=True)
        w = ramp(t, T_WIDER, 0.4)
        text(d, (W / 2, 120), "日本の道の土地は、岐阜県より少し広い", 60, anchor="ms", alpha=w, bold=True, stroke=4)
        text(d, (W / 2, 120), "日本の道の土地を、全部 1 か所に集める", 60, anchor="ms",
             alpha=ramp(t, T_LAND + 0.2, 0.4) * (1 - w), bold=True, stroke=4)
        return im, self.credit


# ---------------------------------------------------------------- subtitles
def subtitles(d, t, ch):
    """common.subtitles, except a line whose two halves still do not fit (line 3, three sentences) is set in one
    row per sentence, in the same size and place."""
    for l in ch.lines:
        if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
            s = l["text"]
            rows = [r + "。" for r in s.split("。") if r]
            cuts = [i + 1 for i, c in enumerate(s[:-1]) if c == "。"]
            k = min(cuts, key=lambda i: abs(i - len(s) / 2)) if cuts else 0
            halves_too_wide = cuts and max(font(40).getlength(s[:k]), font(40).getlength(s[k:])) > W - 120
            if len(rows) >= 3 and halves_too_wide:
                for j, row in enumerate(rows):
                    size = 46 if font(46).getlength(row) <= W - 120 else 40
                    text(d, (W / 2, 1000 - 56 * (len(rows) - 1 - j)), row, size, anchor="ms", stroke=5)
                return
    C.subtitles(d, t, ch)


# ---------------------------------------------------------------- the chapter
def build():
    return [(0.0, MapScene()),
            (T_IBA2, IbarakiScene()),
            (T_RANK, ChartScene()),
            (T_SHORT, ShortScene()),
            (T_MOON, SpaceScene()),
            (T_LAND, GifuScene())]


def make_frame(ch=CH):
    sc = build()

    def render_at(t, k):
        im, credit = sc[k][1](max(t, 0.0))
        return im.convert("RGBA"), credit

    def frame(t):
        k = max(i for i, s in enumerate(sc) if t >= s[0] - 1e-9)
        im, credit = render_at(t, k)
        if k > 0 and t < sc[k][0] + FADE:
            prev, _ = render_at(t, k - 1)
            im = Image.blend(prev, im, ease((t - sc[k][0]) / FADE))
        d = ImageDraw.Draw(im, "RGBA")
        subtitles(d, t, ch)
        C.credit_bar(d, credit)
        return im

    return frame


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0, help="a contact sheet, one still every N seconds")
    ap.add_argument("--at", type=float, nargs="*", help="single frames at these seconds into out/at_<t>.jpg")
    args = ap.parse_args()
    frame = make_frame()
    if args.at:
        for t in args.at:
            frame(t).convert("RGB").save(HERE / "out" / f"at_{t:05.1f}.jpg", quality=88)
    elif args.stills:
        print(C.contact_sheet(frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
    else:
        print(C.render(frame, CH, HERE / "candidates" / "ch08.mp4"))
