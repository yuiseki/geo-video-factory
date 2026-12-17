"""Chapter 3: the commonest height in Tokyo (東京でいちばん多い高さ).

    python3 render.py              # candidates/ch03.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (each starts on its line of the narration, found by its words):
  hist     the buildings counted per metre of height (0-45 m), axis from 0; 7 m in coral with a two-storey house,
           then the cliff from 9 m to 10 m (9 m and 10 m in coral, "a third")
  law      a card: low-rise residential zones, 10 m or 12 m (Building Standards Act, Article 55)
  hist2    the histogram again, a white line at 10 m: the houses are under it anyway (rule or shape?)
  skytree  photo (CC0): Skytree, the true 634 m and the data's 355 m drawn across it; the top 5 % left out
  zoom     back to the histogram, zooming to 20-45 m (the vertical axis still from 0): no step at 31 m;
           on "the wall" the red 31 m line appears (it carries on in chapter 4)
Every count is computed from common.tower_data() (one row per building), none written here.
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
from common import CORAL, GREY, H, PALE, RED, W, WHITE, ease, font, ramp, text  # noqa: E402

CH = C.Chapter(3)
TD = C.tower_data()
HM = TD["h"]
COUNT = np.bincount(np.floor(HM).astype(int))          # buildings per metre: COUNT[7] is 7.0 m to 7.99 m
TALLEST = float(HM.max())
ILLUST = "イラスト: いらすとや"
CREDIT_SKYTREE = "写真: Akonnchiroll / Wikimedia Commons (CC0)"
SKYTREE_M = 634
# Skytree in the photo (Tokyo_Skytree_2023.jpg, 1799x3199): the tip and the ground, in the photo's pixels
SKY_TIP, SKY_GROUND = 188, 2490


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


def man(n):
    return f"{n / 10000:,.0f}万"


def count_label(v):
    return f"{v / 10000:,.0f}万" if v >= 10000 else f"{v:,.0f}"


# ---------------------------------------------------------------- the histogram, drawn for any range
class Hist:
    X0, X1, BASE, TOP = 260, 1800, 820, 300

    def __init__(self):
        self.full = (0.0, 46.0, 500_000.0)
        self.zoom = (20.0, 46.0, 8_000.0)

    def geom(self, view):
        lo, hi, ymax = view
        step = (self.X1 - self.X0) / (hi - lo)
        return lo, hi, ymax, step

    def xof(self, view, m):
        lo, hi, ymax, step = self.geom(view)
        return self.X0 + (m - lo) * step

    def yof(self, view, v):
        return self.BASE - (self.BASE - self.TOP) * min(v / view[2], 1.08)

    def draw(self, d, view, grow=1.0, lit=(), lit_v=1.0, dim=1.0):
        lo, hi, ymax, step = self.geom(view)
        # gridlines from 0
        gs = 100_000 if ymax > 200_000 else 10_000 if ymax > 20_000 else 2_000 if ymax > 4_000 else 1_000
        v = 0
        while v <= ymax * 1.001:
            y = self.yof(view, v)
            d.line((self.X0 - 10, y, self.X1, y), fill=(74, 74, 81, 255) if v else PALE + (255,), width=1 if v else 3)
            text(d, (self.X0 - 20, y), count_label(v) if v else "0", 36, fill=PALE, anchor="rm", bold=True)
            v += gs
        text(d, (self.X0 - 20, self.TOP - 50), "棟", 36, fill=PALE, anchor="rm", bold=True)
        bw = max(3.0, step * 0.8)
        for m in range(0, 46):
            x = self.X0 + (m - lo) * step
            if x + bw < self.X0 - 1 or x > self.X1 + 1:
                continue
            x0, x1 = max(self.X0, x + (step - bw) / 2), min(self.X1, x + (step + bw) / 2)
            if x1 <= x0:
                continue
            hgt = (self.BASE - self.yof(view, COUNT[m])) * grow
            v = lit_v if m in lit else 0.0
            col = tuple(int(GREY[j] + (CORAL[j] - GREY[j]) * v) for j in range(3))
            d.rectangle((x0, self.BASE - max(1, hgt), x1, self.BASE), fill=col + (int(255 * dim),))
        # metres along the bottom, every 5 m
        for m in range(0, 50, 5):
            x = self.X0 + (m - lo) * step
            if self.X0 - 5 <= x <= self.X1 + 5:
                text(d, (x, self.BASE + 46), f"{m} m" if m in (0, 10, 20, 30, 40) or m == int(lo) else f"{m}",
                     36, fill=PALE, anchor="ms", bold=True)

    def bar_top(self, view, m, grow=1.0):
        lo, hi, ymax, step = self.geom(view)
        return (self.X0 + (m - lo + 0.5) * step, self.BASE - (self.BASE - self.yof(view, COUNT[m])) * grow)


HIST = Hist()


def title(d, s, a=1.0):
    text(d, (100, 120), s, 48, alpha=a)


# ---------------------------------------------------------------- scene: the histogram, 7 m and the cliff
class HistScene:
    def __init__(self, t0):
        self.t0 = t0
        self.t7 = at("いちばん多いのは", "ナナメエトルダイノ")
        self.t49 = at("いちばん多いのは", "ヨンジュウ")
        self.t_house = at("いちばん多いのは", "ニカイダテノ")
        self.t_cliff = at("グラフを高い方へ", "ガケノ")
        self.t9 = at("9メートル台は")
        self.t10 = at("9メートル台は", "ジュウメエトルダイニ")
        self.t_third = at("9メートル台は", "サンブンノ")
        self.house = C.irasutoya("house_2f.png", 170)

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        title(d, "東京23区の建物の数 (高さ 1 m ごと)")
        g = ease((t - self.t0 - 0.3) / 1.2)
        lit, lv = (), 0.0
        if t >= self.t9:
            lit = (9,) if t < self.t10 else (9, 10)
            lv = ramp(t, self.t9 if t < self.t10 else self.t10, 0.3)
        elif t >= self.t7:
            lit, lv = (7,), ramp(t, self.t7, 0.3)
        HIST.draw(d, HIST.full, grow=g, lit=lit, lit_v=lv)
        # 7 m: the count and the house
        a = ramp(t, self.t49, 0.3) * (1 - ramp(t, self.t9 - 0.2, 0.3))
        if a > 0:
            x, y = HIST.bar_top(HIST.full, 7)
            text(d, (x, y - 70), "7 m台", 44, anchor="ms", alpha=a)
            text(d, (x, y - 14), f"{man(COUNT[7])}棟", 56, fill=CORAL, anchor="ms", alpha=a)
        a = ramp(t, self.t_house, 0.4) * (1 - ramp(t, self.t_cliff - 0.2, 0.3))
        if a > 0:
            ill = self.house.copy()
            ill.putalpha(Image.eval(ill.getchannel("A"), lambda v: int(v * a)))
            x, y = HIST.bar_top(HIST.full, 7)
            im.paste(ill, (int(x + 120), int(y + 40 + C.bob(t, 0, 6))), ill)
            d = ImageDraw.Draw(im, "RGBA")
        # the cliff from 9 m to 10 m
        a = ramp(t, self.t_cliff, 0.35)
        if a > 0:
            x9, y9 = HIST.bar_top(HIST.full, 9)
            x10, y10 = HIST.bar_top(HIST.full, 10)
            d.line((x9 + 6, y9 - 30, x10 + 60, y9 - 30, x10 + 60, y10 - 40), fill=WHITE + (int(255 * a),), width=5)
            d.polygon([(x10 + 44, y10 - 62), (x10 + 76, y10 - 62), (x10 + 60, y10 - 34)], fill=WHITE + (int(255 * a),))
            text(d, (x10 + 90, (y9 + y10) / 2 - 20), "崖", 72, anchor="lm", alpha=a * (1 - ramp(t, self.t9, 0.3)))
        b = ramp(t, self.t9, 0.3)
        if b > 0:
            x, y = HIST.bar_top(HIST.full, 9)
            x10 = HIST.bar_top(HIST.full, 10)[0]
            text(d, (x10 + 90, y - 30), f"9 m台 {man(COUNT[9])}棟", 48, fill=CORAL, anchor="lm", alpha=b)
        b = ramp(t, self.t10, 0.3)
        if b > 0:
            x, y = HIST.bar_top(HIST.full, 10)
            text(d, (x + 90, y - 30), f"10 m台 {man(COUNT[10])}棟", 48, fill=CORAL, anchor="lm", alpha=b)
        b = ramp(t, self.t_third, 0.3)
        if b > 0:
            C.card(d, (1240, 240, 1820, 470), alpha=b)
            text(d, (1530, 320), "10 m台は 9 m台の", 44, anchor="ms", alpha=b)
            k = 0.8 + 0.2 * ease((t - self.t_third) / 0.3)
            text(d, (1530, 440), f"{100 * COUNT[10] / COUNT[9]:.0f} %", int(100 * k), fill=CORAL, anchor="ms",
                 alpha=b)
        return im, (C.CREDIT_BUILDINGS, ILLUST)


# ---------------------------------------------------------------- scene: the law
class LawCard:
    def __init__(self, t0):
        self.t0 = t0
        self.t_zone = at("実は、住宅地", "テエソオジュウキョセンヨオチイキデワ")
        self.t_10 = at("実は、住宅地", "ジュウメエトルカ")
        self.t_law = at("実は、住宅地", "ホオリツデ")
        self.house = C.irasutoya("house_2f.png", 300)

    def __call__(self, t):
        im = backdrop()
        im.paste(self.house, (230, 330 + C.bob(t, 0, 5)), self.house)
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t_zone - 0.3, 0.4)
        C.card(d, (720, 200, 1800, 800), alpha=ramp(t, self.t0, 0.4))
        text(d, (780, 320), "低層住居専用地域では", 64, anchor="ls", alpha=a)
        b = ramp(t, self.t_10, 0.35)
        text(d, (780, 420), "建物の高さは", 52, fill=PALE, anchor="ls", alpha=b)
        k = 0.85 + 0.15 * ease((t - self.t_10) / 0.3)
        text(d, (780, 590), "10 m か 12 m まで", int(110 * k), anchor="ls", alpha=b)
        c = ramp(t, self.t_law, 0.35)
        text(d, (780, 720), "建築基準法 第55条", 48, fill=PALE, anchor="ls", alpha=c)
        return im, (ILLUST,)


# ---------------------------------------------------------------- scene: rule or shape?
class Hist2Scene:
    def __init__(self, t0):
        self.t0 = t0
        self.t_house = at("ただし", "ニカイダテノ")
        self.t_low = at("ただし", "ジュウメエトルヨリ")
        self.t_rule = at("ただし", "キマリノ")
        self.t_shape = at("ただし", "イエノ")
        self.house = C.irasutoya("house_2f.png", 150)

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        title(d, "東京23区の建物の数 (高さ 1 m ごと)")
        HIST.draw(d, HIST.full, lit=(7,) if t >= self.t_house else (), lit_v=ramp(t, self.t_house, 0.3))
        x10 = HIST.xof(HIST.full, 10)
        a = ramp(t, self.t0 + 0.2, 0.4)
        for y in range(HIST.TOP - 10, HIST.BASE, 26):
            d.line((x10, y, x10, min(y + 14, HIST.BASE)), fill=WHITE + (int(230 * a),), width=4)
        text(d, (x10 + 16, HIST.TOP + 20), "10 m", 48, anchor="ls", alpha=a)
        b = ramp(t, self.t_house, 0.4)
        if b > 0:
            ill = self.house.copy()
            ill.putalpha(Image.eval(ill.getchannel("A"), lambda v: int(v * b)))
            x, y = HIST.bar_top(HIST.full, 7)
            im.paste(ill, (int(x - ill.width - 50), int(y + 20 + C.bob(t, 0, 6))), ill)
            d = ImageDraw.Draw(im, "RGBA")
        c = ramp(t, self.t_low, 0.35)
        text(d, (x10 + 30, HIST.TOP + 90), "2階建ての家は、もともと10 mより低い", 44, anchor="ls",
             alpha=c * (1 - ramp(t, self.t_rule - 0.2, 0.3)))
        e = ramp(t, self.t_rule, 0.3)
        if e > 0:
            C.card(d, (1160, 300, 1800, 560), alpha=e)
            text(d, (1480, 400), "決まりのせい？", 60, anchor="ms", alpha=e)
            f = ramp(t, self.t_shape, 0.3)
            text(d, (1480, 500), "家の形のせい？", 60, anchor="ms", alpha=f)
        return im, (C.CREDIT_BUILDINGS, ILLUST)


# ---------------------------------------------------------------- scene: Skytree
class SkytreeScene:
    ZOOM = (1.0, 1.04)

    def __init__(self, t0, t1):
        self.t0, self.t1 = t0, t1
        self.img = C.photo("commons:Tokyo_Skytree_2023.jpg")
        self.ih = self.img.height
        self.t_name = at("ずっと右の端", "トオキョオスカイツリイデ")
        self.t_355 = at("ずっと右の端", "サンビャク")
        self.t_5 = at("上空から測った", "イチバン")
        self.t_out = at("上空から測った", "ホソイ")

    def yof(self, t, m):
        """Screen y of `m` metres up Skytree (the photo pinned at its top, pushing in from t0 to t1)."""
        u = ease((t - self.t0) / max(0.1, self.t1 - self.t0))
        sc = H / self.ih * (self.ZOOM[0] + (self.ZOOM[1] - self.ZOOM[0]) * u)
        y_img = SKY_GROUND - (SKY_GROUND - SKY_TIP) * m / SKYTREE_M
        return y_img * sc

    def __call__(self, t):
        im = C.photo_frame(self.img, t, self.t0, self.t1, zoom=self.ZOOM, focus=(0.5, 0.0)).convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t0 + 0.2, 0.4)
        C.card(d, (60, 160, 640, 330), alpha=a)
        text(d, (90, 230), "このデータで", 44, anchor="ls", alpha=a)
        text(d, (90, 300), "いちばん高い建物", 52, anchor="ls", alpha=a)
        y634, y355 = self.yof(t, SKYTREE_M), self.yof(t, TALLEST)
        # the part the data leaves out, between the two lines
        e = ramp(t, self.t_out, 0.4)
        if e > 0:
            d.rectangle((880, y634, 1040, y355), fill=(0, 0, 0, int(110 * e)))
            text(d, (1060, (y634 + y355) / 2 + 30), "高さに入らない", 48, anchor="lm", alpha=e, stroke=4)
        b = ramp(t, self.t_name, 0.35)
        if b > 0:
            d.line((640, y634, 1360, y634), fill=WHITE + (int(255 * b),), width=5)
            text(d, (1380, y634), f"本当は {SKYTREE_M} m", 56, anchor="lm", alpha=b, stroke=5)
        c = ramp(t, self.t_355, 0.35)
        if c > 0:
            d.line((640, y355, 1360, y355), fill=CORAL + (int(255 * c),), width=6)
            text(d, (1380, y355), f"データでは {math.floor(TALLEST)} m", 56, fill=CORAL, anchor="lm", alpha=c, stroke=5)
        f = ramp(t, self.t_5, 0.4)
        if f > 0:
            C.card(d, (60, 520, 640, 800), alpha=f)
            text(d, (90, 600), "上空から測った点の", 44, anchor="ls", alpha=f)
            text(d, (90, 680), "上の 5 % を除いて", 52, anchor="ls", alpha=f)
            text(d, (90, 760), "高さを決める", 44, anchor="ls", alpha=f)
        return im, (C.CREDIT_BUILDINGS, CREDIT_SKYTREE)


# ---------------------------------------------------------------- scene: zoom to 31 m
class ZoomScene:
    def __init__(self, t0):
        self.t0 = t0
        self.z0 = at("もう一度グラフに", "モドルト")
        self.z1 = at("もう一度グラフに", "サンジュウ")
        self.t31 = self.z1
        self.t_flat = at("もう一度グラフに", "メダツ")
        self.t_wall = at("31メートル。実は", "カベノ")

    def view(self, t):
        u = ease((t - self.z0) / max(0.4, self.z1 - self.z0))
        f, z = HIST.full, HIST.zoom
        return (f[0] + (z[0] - f[0]) * u, f[1] + (z[1] - f[1]) * u,
                math.exp(math.log(f[2]) + (math.log(z[2]) - math.log(f[2])) * u))

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        zoomed = t >= self.z1
        title(d, "高さ 20〜45 m を拡大 (縦軸も 0 から)" if zoomed else "東京23区の建物の数 (高さ 1 m ごと)")
        v = self.view(t)
        HIST.draw(d, v, lit=(31,) if t >= self.t31 else (), lit_v=ramp(t, self.t31, 0.3))
        if zoomed:
            x31 = HIST.xof(v, 31)
            a = ramp(t, self.t31, 0.3)
            red = ramp(t, self.t_wall, 0.3)
            col = tuple(int(WHITE[j] + (RED[j] - WHITE[j]) * red) for j in range(3))
            if red > 0:
                d.line((x31, HIST.TOP - 40, x31, HIST.BASE), fill=RED + (int(255 * red),), width=6)
            else:
                for y in range(HIST.TOP - 40, HIST.BASE, 26):
                    d.line((x31, y, x31, min(y + 14, HIST.BASE)), fill=WHITE + (int(230 * a),), width=4)
            text(d, (x31 + 16, HIST.TOP - 10), "31 m の壁" if red > 0.5 else "31 m", 52, fill=col, anchor="ls",
                 alpha=a)
            b = ramp(t, self.t_flat, 0.3) * (1 - ramp(t, self.t_wall - 3.5, 0.3))
            if b > 0:
                C.card(d, (1240, 200, 1800, 530), alpha=b)
                text(d, (1520, 280), "目立つ段差は無い", 52, anchor="ms", alpha=b)
                for k, m in enumerate((30, 31, 32)):
                    text(d, (1300, 360 + 62 * k), f"{m} m台", 44, fill=CORAL if m == 31 else WHITE, anchor="ls",
                         alpha=b)
                    text(d, (1740, 360 + 62 * k), f"{COUNT[m]:,} 棟", 44, fill=CORAL if m == 31 else WHITE,
                         anchor="rs", alpha=b)
        return im, (C.CREDIT_BUILDINGS,)


# ---------------------------------------------------------------- the chapter
class Chapter3:
    FADE = 0.3

    def __init__(self):
        cut = lambda words: at(words) - 0.2
        st = [0.0, cut("実は、住宅地"), cut("ただし"), cut("ずっと右の端"), cut("もう一度グラフに")]
        self.starts = st
        self.scenes = [HistScene(0.0), LawCard(st[1]), Hist2Scene(st[2]), SkytreeScene(st[3], st[4]),
                       ZoomScene(st[4])]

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
    c = Chapter3()
    print("7m", COUNT[7], "9m", COUNT[9], "10m", COUNT[10], "ratio", round(COUNT[10] / COUNT[9], 3),
          "30-32", COUNT[30:33].tolist(), "tallest", TALLEST, "scenes", [round(s, 2) for s in c.starts])
    if args.stills:
        print(C.contact_sheet(c.frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
        return
    print(C.render(c.frame, CH, HERE / "candidates" / "ch03.mp4"))


if __name__ == "__main__":
    main()
