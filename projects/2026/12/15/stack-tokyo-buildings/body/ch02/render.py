"""Chapter 2: what the tower is made of (塔は何でできているか).

    python3 render.py              # candidates/ch02.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (each starts on its line of the narration, found by its words, so a re-synthesised voice still fits):
  tower    the whole tower, drawn wide, recoloured by use from the ground up; the legend first
  uses     horizontal bars: the tower's height by use, the bar spoken about in its use colour, the others grey
  tall     a card: the buildings of 100 m or more, and how many
  tall587  those buildings stacked into their own tower, stopping under the edge of space (100 km)
  bands    vertical bars: the share of the tower by height band, under 10 m in coral
  half     the tower stacked from the tallest down: how many buildings reach half its height
  map      every building from above; the low ones (under 10 m) stay lit
Every number is computed from common.tower_data() (the tower the narration describes), none is written here.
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
from common import CORAL, G, GREY, H, PALE, SPACE, TX, W, WHITE, ease, font, ramp, text  # noqa: E402

CH = C.Chapter(2)
TD = C.tower_data()
HM = TD["h"]
N_ALL = len(HM)
TOP_M = float(TD["top"][-1])
ILLUST = "イラスト: いらすとや"


# ---------------------------------------------------------------- times, found by the words of the narration
def line(words):
    for i, l in enumerate(CH.lines):
        if words in l["text"]:
            return i
    raise KeyError(words)


def at(words, kana=None, frac=0.0):
    """When the line containing `words` starts, or its accent phrase `kana` (else a fraction of the line)."""
    i = line(words)
    if kana:
        try:
            return CH.at(i, kana)
        except KeyError:
            pass
    return CH.lines[i]["start"] + frac * CH.lines[i]["dur"]


# ---------------------------------------------------------------- numbers, all from the tower's data
USE_SUM = {n: float(HM[TD["u"] == k].sum()) / 1000 for k, n in enumerate(C.USE_NAMES)}   # km
TOT_KM = TOP_M / 1000
TALL = HM >= 100
N_TALL = int(TALL.sum())
TALL_H = HM[TALL]                                   # in the tower's order
TALL_KM = float(TALL_H.sum()) / 1000
BANDS = [("10 m未満", 0, 10), ("10〜20 m", 10, 20), ("20〜31 m", 20, 31), ("31〜60 m", 31, 60), ("60 m以上", 60, 1e9)]
BAND_SHARE = [float(HM[(HM >= a) & (HM < b)].sum()) / TOP_M for _, a, b in BANDS]
N_LOW = int((HM < 10).sum())
DESC = np.cumsum(np.sort(HM)[::-1])
N_HALF = int(np.searchsorted(DESC, DESC[-1] / 2) + 1)


def man(n):
    """1,537,670 -> 154万"""
    return f"{n / 10000:,.0f}万"


def pct(x):
    return f"{100 * x:.0f} %"


# ---------------------------------------------------------------- scene: the tower recoloured
MIN_W = 110


class TowerScene:
    def __init__(self):
        view = math.sqrt(120.0 ** 2 + (TOP_M * 1.32) ** 2)
        self.s = (G - 40) / view
        self.ytop = int(G - TOP_M * self.s)
        imgs = []
        for colour in (None, C.use_colour):
            im = C.sky(view)
            C.draw_tower(im, N_ALL, self.s, colour=colour, min_w=MIN_W)
            imgs.append(np.asarray(im).copy())
        self.coral, self.use = imgs
        self.t_legend = at("使い道ごと", "タテモノノ")
        self.t_wave = at("使い道ごと", "イロワケ")
        self.t_house = at("いちばん多い", "ジュウタクデス")

    def __call__(self, t):
        u = ease((t - self.t_wave) / 1.8)
        yw = int(G - (G - self.ytop + 4) * u)            # rows below yw are recoloured
        arr = self.coral.copy()
        if u > 0:
            arr[yw:G] = self.use[yw:G]
        im = Image.fromarray(arr).convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        if 0 < u < 1:                                    # the front of the wave
            d.line((TX - MIN_W / 2 - 14, yw, TX + MIN_W / 2 + 14, yw), fill=WHITE + (230,), width=3)
        C.tower_hud(d, TOP_M, N_ALL)
        a = ramp(t, self.t_legend, 0.5)
        if a > 0:
            legend(d, 1270, 300, a, focus=("住宅",) if t >= self.t_house else None)
        return im, (C.CREDIT_BUILDINGS,)


LEGEND_NAMES = {"住宅": "住宅", "共同住宅": "共同住宅", "店舗等併用住宅": "店舗等併用住宅",
                "業務施設": "業務施設 (オフィス)", "その他": "そのほか・不明"}


def legend(d, x, y, a, focus=None):
    C.card(d, (x, y, x + 600, y + 92 + 76 * 5), alpha=a)
    text(d, (x + 32, y + 66), "建物の使い道", 40, fill=PALE, anchor="ls", alpha=a)
    for k, n in enumerate(C.USE_NAMES):
        yy = y + 96 + 76 * k
        dim = 0.35 if focus and n not in focus else 1.0
        d.rounded_rectangle((x + 32, yy, x + 80, yy + 48), 6, fill=C.USE_COLOURS[n] + (int(255 * a * dim),))
        text(d, (x + 104, yy + 24), LEGEND_NAMES[n], 44, anchor="lm", alpha=a * dim)


# ---------------------------------------------------------------- scene: bars by use
ROWS = [("住宅", "住宅", "house_2f.png"), ("共同住宅", "共同住宅", "building_mansion2.png"),
        ("店舗等併用住宅", "店舗等併用住宅", "building_syouten.png"),
        ("業務施設", "業務施設 (オフィス)", "building_high2.png"), ("その他", "そのほか・不明", None)]


class UsesScene:
    X0, BAR, Y0, DY = 620, 700, 290, 118

    def __init__(self, t0):
        self.t0 = t0
        self.ill = {n: C.irasutoya(f, 96) for n, _, f in ROWS if f}
        t3, t4, t5 = at("共同住宅、つまり"), at("合わせると"), at("オフィスビル")
        self.focus = [(t0, ("住宅",)), (t3, ("共同住宅",)), (t4, ("住宅", "共同住宅")),
                      (at("合わせると", "オミセノ", 0.45), ("住宅", "共同住宅", "店舗等併用住宅")),
                      (t5, ("業務施設",))]
        self.t_70 = at("合わせると", "ナナワリニ", 0.3)
        self.t_80 = at("合わせると", "ハチワリ", 0.7)
        self.t_off = t5
        self.mx = max(USE_SUM.values())

    def lit(self, t, name):
        """0..1: how strongly the row shows its colour now."""
        v = 0.0
        for k, (ts, names) in enumerate(self.focus):
            te = self.focus[k + 1][0] if k + 1 < len(self.focus) else 1e9
            if ts <= t < te + 0.25 and name in names:
                v = max(v, min(ramp(t, ts, 0.25), 1 - ramp(t, te, 0.25)))
        return v

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (100, 120), "東京の塔の高さを、使い道ごとに足すと", 48)
        g = ease((t - self.t0) / 0.9)
        d.line((self.X0, self.Y0 - 30, self.X0, self.Y0 + self.DY * len(ROWS) - 40), fill=PALE + (255,), width=3)
        for k, (n, label, f) in enumerate(ROWS):
            y = self.Y0 + self.DY * k
            km = USE_SUM[n]
            L = self.BAR * km / self.mx * g
            v = self.lit(t, n)
            col = tuple(int(GREY[j] + (C.USE_COLOURS[n][j] - GREY[j]) * v) for j in range(3))
            d.rectangle((self.X0, y, self.X0 + max(2, L), y + 64), fill=col + (255,))
            text(d, (self.X0 - 24, y + 50), label, 44 if font(44).getlength(label) < 520 else 40, anchor="rs",
                 alpha=0.6 + 0.4 * v)
            text(d, (self.X0 + L + 20, y + 50), f"{km:,.0f} km", 40, fill=PALE, alpha=g, bold=True)
            text(d, (self.X0 + L + 20 + font(40, True).getlength(f"{km:,.0f} km") + 20, y + 52),
                 pct(km / TOT_KM), 48, fill=col if v > 0.5 else WHITE, alpha=g * (0.6 + 0.4 * v))
            if f:
                ill = self.ill[n]
                yy = y + 32 - ill.height // 2 + (C.bob(t, k * 0.2, 7) if v > 0.5 else 0)
                im.paste(ill, (1800 - ill.width // 2, yy), ill)
        # the sums of the homes
        a70 = ramp(t, self.t_70, 0.3) * (1 - ramp(t, self.t_off - 0.3, 0.3))
        if a70 > 0:
            homes = USE_SUM["住宅"] + USE_SUM["共同住宅"]
            with_shops = homes + USE_SUM["店舗等併用住宅"]
            show80 = t >= self.t_80
            C.card(d, (1260, 26, 1880, 220), alpha=a70)
            cap = "人の住む建物 (店舗併用まで)" if show80 else "住宅 + 共同住宅"
            text(d, (1570, 86), cap, 40 if show80 else 44, anchor="ms", alpha=a70)
            k = 0.8 + 0.2 * ease((t - (self.t_80 if show80 else self.t_70)) / 0.3)
            text(d, (1570, 196), pct((with_shops if show80 else homes) / TOT_KM), int(100 * k), fill=CORAL,
                 anchor="ms", alpha=a70)
        return im, (C.CREDIT_BUILDINGS, ILLUST)


def backdrop():
    g = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([36, 36, 44]), np.array([17, 17, 22])
    arr = (top + (bot - top) * g) * np.ones((1, W, 1))
    return Image.fromarray(arr.astype(np.uint8)).convert("RGB")


# ---------------------------------------------------------------- scene: the skyscrapers, as a card
class TallCard:
    def __init__(self, t0):
        self.t0 = t0
        self.ill = C.irasutoya("kousou_building.png", 440)
        self.t_100 = at("超高層ビルはどう", "タカサ", 0.5)
        self.t_n = at("超高層ビルはどう", "ゴヒャク", 0.78)

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        im.paste(self.ill, (480 - self.ill.width // 2, 230 + C.bob(t, 0, 6)), self.ill)
        a = ramp(t, self.t0, 0.4)
        text(d, (1000, 330), "超高層ビル", 64, anchor="ls", alpha=a)
        a = ramp(t, self.t_100, 0.4)
        text(d, (1000, 420), "高さ100 m以上の建物 (東京23区)", 48, fill=PALE, anchor="ls", alpha=a)
        a = ramp(t, self.t_n, 0.25)
        if a > 0:
            k = 0.75 + 0.25 * ease((t - self.t_n) / 0.3)
            text(d, (1000, 700), f"{N_TALL:,}", int(170 * k), fill=CORAL, anchor="ls", alpha=a)
            text(d, (1000 + font(int(170 * k)).getlength(f"{N_TALL:,}") + 24, 700), "棟", int(80 * k), anchor="ls",
                 alpha=a)
        return im, (C.CREDIT_BUILDINGS, ILLUST)


# ---------------------------------------------------------------- scene: the skyscrapers' own tower
class TallTower:
    VIEW = 130_000.0

    def __init__(self, t0):
        self.t0 = t0
        self.s = (G - 40) / self.VIEW
        self.base = C.sky(self.VIEW)
        d = ImageDraw.Draw(self.base)
        self.ky = G - 100_000 * self.s
        C.dashed_h(d, self.ky, SPACE + (220,))
        text(d, (W - 60, self.ky - 14), "宇宙の入口 (高さ100 km)", 40, fill=(160, 210, 255), anchor="rs", stroke=4)
        self.base = self.base.convert("RGB")
        self.tops = np.cumsum(TALL_H)
        self.g0 = at("全部積んでも", "ゼンブ", 0.2)
        self.g1 = at("全部積んでも", "ハチジュッ", 0.4)
        self.t_lab = at("全部積んでも", "チョオコオソオビルダケ", 0.55)
        self.t_gap = at("全部積んでも", "ウチュウノ", 0.75)

    def __call__(self, t):
        im = self.base.copy()
        d = ImageDraw.Draw(im, "RGBA")
        u = ease((t - self.g0) / max(0.3, self.g1 - self.g0))
        n = int(round(N_TALL * u))
        hm = float(self.tops[n - 1]) if n else 0.0
        if n:
            ys = np.arange(int(G - hm * self.s), G)
            bi = np.searchsorted(self.tops, (G - ys - 0.5) / self.s)
            arr = np.asarray(im).copy()
            shade = np.where(bi % 2 == 0, 1.0, 0.78)[:, None] * np.array([250, 150, 136])[None, :]
            arr[ys[:, None], np.arange(TX - 30, TX + 30)[None, :], :3] = shade[:, None, :].astype(np.uint8)
            im = Image.fromarray(arr)
            d = ImageDraw.Draw(im, "RGBA")
        C.tower_hud(d, hm, n)
        ytip = G - hm * self.s
        a = ramp(t, self.t_lab, 0.4)
        text(d, (TX + 60, ytip + 50), "超高層ビルだけの塔", 48, fill=CORAL, alpha=a, stroke=4)
        text(d, (TX + 60, ytip + 106), f"{N_TALL:,} 棟", 40, alpha=a, stroke=4)
        a = ramp(t, self.t_gap, 0.4)
        if a > 0:
            C.dotted(d, (TX, ytip - 10), (TX, self.ky + 10), WHITE + (int(230 * a),), step=14, r=3)
            text(d, (TX + 40, (ytip + self.ky) / 2), f"あと {100 - TALL_KM:.1f} km", 48, anchor="lm", alpha=a,
                 stroke=4)
        return im, (C.CREDIT_BUILDINGS,)


# ---------------------------------------------------------------- scene: bands of height
class BandsScene:
    X0, BW, STEP, BASE, PX = 200, 170, 236, 830, 8.4    # PX: px per percent

    def __init__(self, t0):
        self.t0 = t0
        self.t_hi = at("逆に", "ジュウメエトルニ", 0.15)
        self.t_n = at("逆に", "ヒャクゴジュウ", 0.4)
        self.t_share = at("逆に", "ロクワリ", 0.62)
        self.ill = C.irasutoya("house_2f.png", 150)

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (100, 120), "東京の塔の高さを、建物の高さの帯ごとに分けると", 48)
        g = ease((t - self.t0) / 0.9)
        x_end = self.X0 + self.STEP * len(BANDS) - 40
        d.line((self.X0 - 30, self.BASE, x_end, self.BASE), fill=PALE + (255,), width=3)
        text(d, (self.X0 - 40, self.BASE + 12), "0 %", 36, fill=PALE, anchor="rm", bold=True)
        hi = ramp(t, self.t_hi, 0.3)
        for k, (lab, _, _) in enumerate(BANDS):
            x = self.X0 + self.STEP * k
            sh = BAND_SHARE[k]
            hp = 100 * sh * self.PX * g
            v = hi if k == 0 else 0
            col = tuple(int(GREY[j] + (CORAL[j] - GREY[j]) * v) for j in range(3))
            d.rectangle((x, self.BASE - max(2, hp), x + self.BW, self.BASE), fill=col + (255,))
            text(d, (x + self.BW / 2, self.BASE - hp - 18), f"{100 * sh:.1f} %", 48 if k == 0 else 40,
                 fill=col if v > 0.5 else WHITE, anchor="ms", alpha=g)
            text(d, (x + self.BW / 2, self.BASE + 56), lab, 40, anchor="ms")
        # the card of the low buildings
        a = ramp(t, self.t_n, 0.35)
        if a > 0:
            C.card(d, (1420, 300, 1860, 760), alpha=a)
            im.paste(self.ill, (1640 - self.ill.width // 2, 320 + C.bob(t, 0, 6)), self.ill)
            d = ImageDraw.Draw(im, "RGBA")
            text(d, (1640, 530), "高さ10 m未満", 44, anchor="ms", alpha=a)
            text(d, (1640, 640), f"{man(N_LOW)}棟", 96, fill=CORAL, anchor="ms", alpha=a)
            b = ramp(t, self.t_share, 0.3)
            text(d, (1640, 725), f"塔の {100 * BAND_SHARE[0]:.0f} %", 52, anchor="ms", alpha=a * b)
        return im, (C.CREDIT_BUILDINGS, ILLUST)


# ---------------------------------------------------------------- scene: from the tallest down
class HalfScene:
    X0, X1, Y0, Y1 = 360, 1520, 830, 230

    def __init__(self, t0):
        self.t0 = t0
        self.c0 = at("高い順", "ツンデ", 0.15)
        self.c1 = at("高い順", "トドクマデニ", 0.6)
        self.t_n = at("高い順", "ロクジュウ", 0.7)
        k = np.linspace(0, N_ALL - 1, 1200).astype(int)
        self.px = self.X0 + (self.X1 - self.X0) * (k + 1) / N_ALL
        self.py = self.Y0 - (self.Y0 - self.Y1) * DESC[k] / DESC[-1]
        self.xh = self.X0 + (self.X1 - self.X0) * N_HALF / N_ALL
        self.yh = (self.Y0 + self.Y1) / 2

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (100, 120), "高い建物から順に積んでいくと", 48)
        d.line((self.X0, self.Y1 - 20, self.X0, self.Y0, self.X1 + 20, self.Y0), fill=PALE + (255,), width=3)
        text(d, (self.X0 - 18, self.Y0 + 12), "0", 36, fill=PALE, anchor="rm", bold=True)
        text(d, (self.X0 - 18, self.Y1), f"{TOT_KM:,.0f} km", 36, fill=PALE, anchor="rm", bold=True)
        text(d, (self.X0 - 18, self.yh), f"{TOT_KM / 2:,.0f} km", 36, fill=PALE, anchor="rm", bold=True)
        text(d, (self.X1, self.Y0 + 50), f"{man(N_ALL)}棟", 36, fill=PALE, anchor="ma", bold=True)
        text(d, ((self.X0 + self.X1) / 2, self.Y0 + 50), "積んだ建物の数", 40, fill=PALE, anchor="ma")
        text(d, (self.X0 + 20, self.Y1 - 50), "塔の高さ", 40, fill=PALE)
        C.dashed_h(d, self.yh, WHITE + (200,), x0=self.X0, x1=self.X1, dash=16, gap=12, width=2)
        text(d, (self.X1 - 10, self.yh - 16), "塔の半分の高さ", 40, anchor="rs")
        # the curve: coral up to half, grey after the line is spoken
        u = ease((t - self.c0) / max(0.3, self.c1 - self.c0))
        m = int(np.searchsorted(self.px, self.X0 + (self.xh - self.X0) * u))
        pts = list(zip(self.px[:m + 1], self.py[:m + 1]))
        if len(pts) > 1:
            d.line(pts, fill=CORAL + (255,), width=7, joint="curve")
        a = ramp(t, self.c1 + 0.8, 0.6)
        if a > 0:
            j = int(np.searchsorted(self.px, self.xh))
            d.line(list(zip(self.px[j:], self.py[j:])), fill=GREY + (int(255 * a),), width=5)
        a = ramp(t, self.t_n, 0.3)
        if a > 0:
            C.dotted(d, (self.xh, self.yh), (self.xh, self.Y0), CORAL + (int(255 * a),), step=14, r=3)
            d.ellipse((self.xh - 12, self.yh - 12, self.xh + 12, self.yh + 12), fill=CORAL + (int(255 * a),))
            k = 0.8 + 0.2 * ease((t - self.t_n) / 0.3)
            text(d, (self.xh + 30, self.yh + 120), f"{man(N_HALF)}棟", int(96 * k), fill=CORAL, alpha=a)
        return im, (C.CREDIT_BUILDINGS,)


# ---------------------------------------------------------------- scene: the map, low buildings lit
class MapScene:
    def __init__(self, t0):
        import building_views
        import thumbs
        self.t0 = t0
        d = thumbs.load()
        low = {k: v[d["h"] < 10] for k, v in d.items()}
        self.all = building_views.dots(d, 1300, 1040)
        a = np.asarray(self.all).astype(np.float32)
        lum = a[..., 0] / 255
        grey = np.dstack([lum * 120, lum * 128, lum * 146, a[..., 3] * 0.6])
        self.grey = Image.fromarray(grey.astype(np.uint8))
        self.low = building_views.dots(low, 1300, 1040)
        self.bg = Image.new("RGBA", (W, H), (22, 22, 29, 255))
        self.bg.alpha_composite(building_views.stars(seed=5, n=160).resize((W, H)))
        self.t_low = at("宇宙まで届けた", "ヒクイ", 0.75)
        self.t_lab = at("宇宙まで届けた", "ワタシタチガ", 0.55)

    def __call__(self, t):
        im = self.bg.copy()
        u = ease((t - self.t_lab) / 0.8)
        if u < 1:
            a = self.all.copy()
            a.putalpha(Image.eval(a.getchannel("A"), lambda v: int(v * (1 - u))))
            im.alpha_composite(a, (560, 10))
        if u > 0:
            g = self.grey.copy()
            g.putalpha(Image.eval(g.getchannel("A"), lambda v: int(v * u)))
            im.alpha_composite(g, (560, 10))
            lo = self.low.copy()
            lo.putalpha(Image.eval(lo.getchannel("A"), lambda v: int(v * u)))
            im.alpha_composite(lo, (560, 10))
        im = im.convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t_lab, 0.5)
        text(d, (72, 150), "高さ10 m未満の建物", 48, fill=CORAL, anchor="ls", alpha=a, stroke=4)
        text(d, (68, 290), f"{man(N_LOW)}棟", 110, anchor="ls", alpha=a, stroke=6)
        b = ramp(t, self.t_low, 0.5)
        text(d, (72, 380), f"東京の塔の {100 * BAND_SHARE[0]:.0f} %", 52, anchor="ls", alpha=a * b, stroke=4)
        return im, (C.CREDIT_BUILDINGS,)


# ---------------------------------------------------------------- the chapter
class Chapter2:
    FADE = 0.3

    def __init__(self):
        cut = lambda words: at(words) - 0.2
        b = at("いちばん多い", "トオノ", 0.36) - 0.15
        starts = [0.0, b, cut("超高層ビルはどう"), cut("全部積んでも"), cut("逆に"), cut("高い順"), cut("宇宙まで届けた")]
        self.starts = starts
        self.scenes = [TowerScene(), UsesScene(starts[1]), TallCard(starts[2]), TallTower(starts[3]),
                       BandsScene(starts[4]), HalfScene(starts[5]), MapScene(starts[6])]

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
    c = Chapter2()
    print("uses km", {k: round(v, 1) for k, v in USE_SUM.items()}, "tall", N_TALL, round(TALL_KM, 1),
          "low", N_LOW, "half", N_HALF, "bands", [round(b, 3) for b in BAND_SHARE])
    if args.stills:
        print(C.contact_sheet(c.frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
        return
    print(C.render(c.frame, CH, HERE / "candidates" / "ch02.mp4"))


if __name__ == "__main__":
    main()
