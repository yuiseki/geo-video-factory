"""Chapter 6: if we stacked every skyscraper in the world (世界の超高層ビルを全部積んだら).

    python3 render.py              # candidates/ch06.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (each starts on its line of the narration, found by its words, so a re-synthesised voice still fits):
  tall      tower: Tokyo's buildings of 100 m or more stacked into their own tower, under the edge of space
  harbour   photo: Hong Kong's skyscrapers at night
  shanghai  photo: Shanghai's skyline, with a card: the world's completed buildings of 150 m or more (CTBUH)
  sum       a card: about 8,000 buildings x 300 m = about 2,400 km, an upper bound
  three     tower: three towers to one scale: all of Tokyo (coral), Tokyo's houses only (coral), the world's
            skyscrapers at most (grey); a card: not even a seventh
  japan     a card: Japan's buildings of 150 m or more
Tokyo's heights come from common.tower_data() (the records, trial/records.py); the CTBUH counts are the table of
research/findings.md (fetched 2026-12-15).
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
from common import CORAL, G, GREY, H, PALE, SPACE, TX, W, WHITE, ease, font, ramp, text  # noqa: E402

CH = C.Chapter(6)
TD = C.tower_data()
HM = TD["h"]
N_ALL = len(HM)
TOP_M = float(TD["top"][-1])
ILLUST = "イラスト: いらすとや"
CREDIT_CTBUH = "資料: CTBUH Skyscraper Center (2026年12月15日取得)"
REF_HARBOUR = "commons:Victoria_Harbour_skyscrapers.jpg"
REF_SHANGHAI = "commons:Shanghai_skyline_waterfront_pudong_5166168_69_70.jpg"
CREDIT_HARBOUR = "写真: Wilfredo Rodríguez / Wikimedia Commons (CC0)"
CREDIT_SHANGHAI = "写真: Ermell / Wikimedia Commons (CC0)"

# CTBUH, the 73 countries of https://www.skyscrapercenter.com/countries summed (research/findings.md)
WORLD_150 = 7_995
JAPAN_150 = 292
ASSUMED_M = 300.0                                   # every one as tall as 300 m: an upper bound

# ---------------------------------------------------------------- numbers from the records
TALL = HM >= 100
N_TALL = int(TALL.sum())
TALL_H = HM[TALL]
TALL_KM = float(TALL_H.sum()) / 1000
HOUSE_KM = float(HM[TD["u"] == C.USE_NAMES.index("住宅")].sum()) / 1000
N_HOUSE = int((TD["u"] == C.USE_NAMES.index("住宅")).sum())
TOT_KM = TOP_M / 1000
WORLD_KM = WORLD_150 * ASSUMED_M / 1000
WORLD_ROUND = round(WORLD_150, -3)                  # "およそ8,000棟"


# ---------------------------------------------------------------- times, found by the words of the narration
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


def shrink(img, k=1.5):
    sc = max(W / img.width, H / img.height) * k
    if img.width / img.height < W / H * 0.85:
        sc = H / img.height * k
    if sc >= 1:
        return img
    return img.resize((int(img.width * sc), int(img.height * sc)), Image.LANCZOS)


# ---------------------------------------------------------------- scene: the skyscrapers' own tower
class TallTower:
    VIEW = 130_000.0

    def __init__(self):
        s = (G - 40) / self.VIEW
        im = C.sky(self.VIEW)
        d = ImageDraw.Draw(im)
        self.ky = G - 100_000 * s
        C.dashed_h(d, self.ky, SPACE + (220,))
        text(d, (W - 60, self.ky - 14), "宇宙の入口 (高さ100 km)", 40, fill=(160, 210, 255), anchor="rs", stroke=4)
        tops = np.cumsum(TALL_H)
        ys = np.arange(int(G - tops[-1] * s), G)
        bi = np.searchsorted(tops, (G - ys - 0.5) / s)
        arr = np.asarray(im.convert("RGB")).copy()
        shade = np.where(bi % 2 == 0, 1.0, 0.78)[:, None] * np.array([250, 150, 136])[None, :]
        arr[ys[:, None], np.arange(TX - 30, TX + 30)[None, :], :3] = shade[:, None, :].astype(np.uint8)
        self.base = Image.fromarray(arr)
        self.ytip = G - tops[-1] * s
        self.t_km = at("超高層ビルの分", "ハチジュッキロ")

    def __call__(self, t):
        im = self.base.copy()
        d = ImageDraw.Draw(im, "RGBA")
        C.tower_hud(d, TALL_KM * 1000, N_TALL)
        text(d, (TX + 60, self.ytip + 50), "超高層ビルだけの塔", 48, fill=CORAL, stroke=4)
        text(d, (TX + 60, self.ytip + 106), f"高さ100 m以上の {N_TALL:,} 棟", 40, stroke=4)
        a = ramp(t, self.t_km, 0.3)
        if a > 0:
            k = 0.8 + 0.2 * ease((t - self.t_km) / 0.3)
            text(d, (TX + 60, self.ytip + 230), f"{TALL_KM:,.0f} km", int(96 * k), fill=CORAL, alpha=a, stroke=6)
        return im, (C.CREDIT_BUILDINGS,)


# ---------------------------------------------------------------- photo scenes
class Photo:
    def __init__(self, ref, t0, t1, credit, zoom=(1.0, 1.08), focus=(0.5, 0.5), card=None):
        self.img = shrink(C.photo(ref))
        self.t0, self.t1, self.credit, self.zoom, self.focus = t0, t1, credit, zoom, focus
        self.card = card

    def __call__(self, t):
        im = C.photo_frame(self.img, t, self.t0, self.t1, zoom=self.zoom, focus=self.focus).convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        credit = (self.credit,)
        if self.card:
            credit = self.card(d, t) + credit
        return im, credit


def harbour_card(d, t):
    a = ramp(t, at("それなら", "セカイジュウノ"), 0.4)
    C.card(d, (60, 60, 1080, 200), alpha=a)
    text(d, (570, 156), "世界中の超高層ビルを積んだら？", 60, anchor="ms", alpha=a)
    return ()


def shanghai_card(d, t):
    a = ramp(t, at("国際的な団体"), 0.4)
    C.card(d, (60, 60, 980, 420), alpha=a)
    text(d, (100, 130), "高層ビルの国際的な団体 CTBUH", 44, anchor="ls", alpha=a)
    b = ramp(t, at("国際的な団体", "タカサ"), 0.35)
    text(d, (100, 210), "高さ150 m以上の完成したビル (世界)", 44, fill=PALE, anchor="ls", alpha=b)
    tn = at("国際的な団体", "ハッセントオ")
    c = ramp(t, tn, 0.3)
    k = 0.8 + 0.2 * ease((t - tn) / 0.3)
    text(d, (100, 360), f"およそ {WORLD_ROUND:,}", int(110 * k), fill=WHITE, anchor="ls", alpha=c)
    text(d, (100 + font(int(110 * k)).getlength(f"およそ {WORLD_ROUND:,}") + 16, 360), "棟", int(64 * k),
         anchor="ls", alpha=c)
    return (CREDIT_CTBUH,)


# ---------------------------------------------------------------- scene: the sum, as a card
class SumCard:
    def __init__(self, t0):
        self.t0 = t0
        self.t300 = at("仮に", "サンビャク")
        self.t_res = at("仮に", "ニセン")

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (960, 200), "仮に、全部が300 mの高さだったとしても", 52, anchor="ms", alpha=ramp(t, self.t0, 0.4))
        a = ramp(t, self.t0 + 0.6, 0.4)
        text(d, (960, 440), f"{WORLD_ROUND:,} 棟", 96, anchor="ms", alpha=a)
        b = ramp(t, self.t300, 0.4)
        text(d, (960, 580), f"× {ASSUMED_M:.0f} m", 96, anchor="ms", alpha=b)
        d.line((560, 640, 1360, 640), fill=PALE + (int(255 * b),), width=4)
        c = ramp(t, self.t_res, 0.3)
        k = 0.8 + 0.2 * ease((t - self.t_res) / 0.3)
        text(d, (960, 790), f"= 最大 {round(WORLD_KM, -2):,.0f} km", int(120 * k), fill=GREY, anchor="ms", alpha=c)
        return im, (CREDIT_CTBUH,)


# ---------------------------------------------------------------- scene: three towers to one scale
class ThreeTowers:
    X_ALL, X_HOUSE, X_WORLD, COLW = TX, 1230, 1600, 110

    def __init__(self, t0):
        self.t0 = t0
        view = TOP_M * 1.16
        self.s = (G - 40) / view
        im = C.sky(view)
        C.draw_tower(im, N_ALL, self.s, x=self.X_ALL, min_w=self.COLW)
        self.base = im.convert("RGB")
        self.t_world = t0 + 0.2
        self.t_7 = at("7分の1", "ナナブンノ")
        self.t_house = at("住宅だけ", "ジュウタクダケオ")
        self.t_win = at("摩天楼", "カテナイ")

    def column(self, d, x, km, u, fill, stripes):
        hp = km * 1000 * self.s * u
        if hp < 1:
            return G
        y0 = G - hp
        d.rectangle((x - self.COLW / 2, y0, x + self.COLW / 2, G), fill=fill + (255,))
        if stripes:
            for y in np.arange(G - 5, y0, -5):
                d.line((x - self.COLW / 2, y, x + self.COLW / 2, y), fill=(187, 85, 73, 255), width=1)
        return y0

    def __call__(self, t):
        im = self.base.copy()
        d = ImageDraw.Draw(im, "RGBA")
        C.tower_hud(d, TOP_M, N_ALL)
        ytop = G - TOP_M * self.s
        text(d, (self.X_ALL + 80, ytop + 50), "東京23区の全部", 44, fill=CORAL, stroke=4)
        text(d, (self.X_ALL + 80, ytop + 106), f"{TOT_KM:,.0f} km", 52, stroke=4)
        # the world, at most
        uw = ease((t - self.t_world) / 0.9)
        yw = self.column(d, self.X_WORLD, WORLD_KM, uw, GREY, False)
        a = ramp(t, self.t_world, 0.4)
        text(d, (self.X_WORLD, yw - 120), "世界の超高層ビル", 40, fill=GREY, anchor="ms", alpha=a, stroke=4)
        text(d, (self.X_WORLD, yw - 70), f"約{WORLD_ROUND:,}棟", 40, anchor="ms", alpha=a, stroke=4)
        text(d, (self.X_WORLD, yw - 16), f"最大 {round(WORLD_KM, -2):,.0f} km", 44, anchor="ms", alpha=a, stroke=4)
        # Tokyo's houses only
        uh = ease((t - self.t_house) / 1.0)
        if uh > 0:
            yh = self.column(d, self.X_HOUSE, HOUSE_KM, uh, (236, 132, 120), True)
            b = ramp(t, self.t_house, 0.4)
            text(d, (self.X_HOUSE, yh - 70), "東京の住宅だけ", 40, fill=CORAL, anchor="ms", alpha=b, stroke=4)
            text(d, (self.X_HOUSE, yh - 16), f"{HOUSE_KM * uh:,.0f} km", 48, anchor="ms", alpha=b, stroke=4)
        # the card
        c = ramp(t, self.t_7, 0.3)
        if c > 0:
            k = 0.85 + 0.15 * ease((t - self.t_7) / 0.3)
            C.card(d, (72, 430, 700, 640), alpha=c)
            text(d, (386, 500), "世界の超高層ビルの塔は", 40, fill=PALE, anchor="ms", alpha=c)
            text(d, (386, 600), "7 分の 1 にも届かない", int(60 * k), fill=WHITE, anchor="ms", alpha=c)
        e = ramp(t, self.t_win, 0.4)
        if e > 0:
            text(d, (386, 720), f"東京23区の {100 * WORLD_KM / TOT_KM:.0f} %", 48, anchor="ms", alpha=e, stroke=4)
        return im, (C.CREDIT_BUILDINGS, CREDIT_CTBUH)


# ---------------------------------------------------------------- scene: Japan
class JapanCard:
    def __init__(self, t0):
        self.t0 = t0
        self.ill = C.irasutoya("kousou_building.png", 460)
        self.t_n = at("ちなみに", "ヒャクキュウジュウニ")

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        im.paste(self.ill, (480 - self.ill.width // 2, 200 + C.bob(t, 0, 6)), self.ill)
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t0, 0.4)
        text(d, (960, 330), "日本のビル", 64, anchor="ls", alpha=a)
        text(d, (960, 420), "高さ150 m以上 (CTBUH)", 48, fill=PALE, anchor="ls", alpha=a)
        b = ramp(t, self.t_n - 0.25, 0.3)
        if b > 0:
            k = 0.8 + 0.2 * ease((t - self.t_n + 0.25) / 0.3)
            text(d, (960, 680), f"{JAPAN_150:,}", int(170 * k), fill=WHITE, anchor="ls", alpha=b)
            text(d, (960 + font(int(170 * k)).getlength(f"{JAPAN_150:,}") + 24, 680), "棟", int(80 * k), anchor="ls",
                 alpha=b)
        return im, (CREDIT_CTBUH, ILLUST)


# ---------------------------------------------------------------- the chapter
class Chapter6:
    FADE = 0.3

    def __init__(self):
        cut = lambda words: at(words) - 0.2
        starts = [0.0, cut("それなら"), cut("国際的な団体"), cut("仮に"), cut("7分の1"), cut("ちなみに")]
        self.starts = starts
        self.scenes = [
            TallTower(),
            Photo(REF_HARBOUR, starts[1], starts[2], CREDIT_HARBOUR, zoom=(1.0, 1.08), focus=(0.5, 0.4),
                  card=harbour_card),
            Photo(REF_SHANGHAI, starts[2], starts[3], CREDIT_SHANGHAI, zoom=(1.0, 1.1), focus=(0.6, 0.5),
                  card=shanghai_card),
            SumCard(starts[3]),
            ThreeTowers(starts[4]),
            JapanCard(starts[5]),
        ]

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
    c = Chapter6()
    print("tall", N_TALL, round(TALL_KM, 1), "house", N_HOUSE, round(HOUSE_KM, 1), "total", round(TOT_KM, 1),
          "world", WORLD_KM, "share", round(WORLD_KM / TOT_KM, 3), "scenes", [round(s, 2) for s in c.starts])
    if args.stills:
        print(C.contact_sheet(c.frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
        return
    print(C.render(c.frame, CH, HERE / "candidates" / "ch06.mp4"))


if __name__ == "__main__":
    main()
