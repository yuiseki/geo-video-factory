"""Chapter 5: the roads that are not paved (舗装されていない道).

    python render.py              # candidates/ch05.mp4
    python render.py --stills 2   # out/stills.jpg

Scenes (each starts on its line of the narration):
  map      Japan's roads (the opening's map, flat), the total; then the bar of the three kinds of surface appears
  firm     photo: a two-lane paved town street with a centre line, card 355,594 km; the bar's first part is yellow
  thin     photo: a narrow paved lane in a village (Sado), card 668,054 km; the bar's second part is yellow
  unpaved  photo: a gravel forest road (Kami, Hyogo), card 207,684 km; the bar's third part is yellow
  earth    the Earth large, five rings round it (the unpaved roads' length, 5.18 laps)
  space    the Earth and the Moon to one scale; a thin yellow line (the legend first: "しっかり舗装された道") grows
           and stops just short of the Moon: "あと少し" (no distance is written)
  cards    "1 年に約 1,000 km", "このままなら 30 年ほど先"
The line's yellow is this chapter's one new colour: the firmly paved roads (legend on screen first). It is not one of
the four road colours.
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
from common import DARK, GREY, H, PALE, ROAD, SPACE, W, WHITE, YELLOW, ease, font, ramp, text  # noqa: E402

CH = C.Chapter(5)


def card(d, box, alpha=1.0, **kw):
    if alpha > 0.02:
        C.card(d, box, alpha=alpha, **kw)

# ---------------------------------------------------------------- numbers (road statistics 2025, table 3)
FIRM_KM, THIN_KM, UNPAVED_KM = 355_594, 668_054, 207_684
PARTS = [FIRM_KM, THIN_KM, UNPAVED_KM]
PCT = [round(100 * k / sum(PARTS)) for k in PARTS]          # 29, 54, 17
assert sum(PCT) == 100

PHOTOS = {
    "firm": ("commons:Ibaraki_Prefectural_Road_and_Chiba_Prefectural_Road_Route_2.jpg", (0.5, 0.75),
             "写真: Syced / Wikimedia Commons (CC0)"),
    "thin": ("commons:北戎集落_01.jpg", (0.5, 1.0), "写真: Indiana jo / Wikimedia Commons (CC0)"),
    "unpaved": ("commons:Shizukawa_hinoyama_rindou.jpg", (0.5, 0.8), "写真: Navian / Wikimedia Commons (パブリックドメイン)"),
}


def at(i, kana=None, plus=0.0):
    if kana:
        try:
            return CH.at(i, kana) + plus
        except KeyError:
            pass
    return CH.lines[i]["start"] + plus


def backdrop():
    g = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([36, 36, 44]), np.array([16, 16, 21])
    arr = (top + (bot - top) * g) * np.ones((1, W, 1))
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")


_VEIL = None


def veil():
    global _VEIL
    if _VEIL is None:
        col = np.zeros((210, W, 4), np.uint8)
        col[..., :3] = (16, 16, 20)
        col[..., 3] = (200 * (1 - np.linspace(0, 1, 210)) ** 1.2).astype(np.uint8)[:, None]
        _VEIL = Image.fromarray(col)
    return _VEIL


# ---------------------------------------------------------------- the bar of the three surfaces (the chart)
BX0, BX1, BY0, BY1 = 160, 1760, 70, 150


def surface_bar(im, t, shown, hl, t_in):
    """One horizontal bar, 0 at the left end. shown[k]: when part k's % appears. hl: the part being talked about
    (yellow), the others grey. t_in: when the bar slides in."""
    a = ramp(t, t_in, 0.5)
    if a <= 0.01:
        return
    im.alpha_composite(veil(), (0, 0))
    d = ImageDraw.Draw(im, "RGBA")
    total = sum(PARTS)
    x = BX0
    right = BX0 + (BX1 - BX0) * ease((t - t_in) / 0.9)
    for k, km in enumerate(PARTS):
        w = (BX1 - BX0) * km / total
        x1 = min(x + w, right)
        if x1 > x:
            col = YELLOW if hl == k else GREY
            d.rectangle((x, BY0, x1 - 3, BY1), fill=col + (int(255 * a),))
            la = ramp(t, shown[k], 0.4)
            if la > 0 and x1 >= x + w - 1:
                text(d, ((x + x1) / 2 - 1, (BY0 + BY1) / 2 + 2), f"{PCT[k]} %", 52, fill=DARK, anchor="mm",
                     bold=True, alpha=la)
        x += w


# ---------------------------------------------------------------- scenes
class MapScene:
    """Japan's roads, the total; the bar of the three surfaces slides in on 'どれくらい' -> line 1."""

    def __init__(self, t_bar):
        self.t_bar = t_bar
        self.base = C.japan_map({k: 1 for k in ROAD})

    def __call__(self, t):
        im = self.base.copy()
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, 0.4, 0.6)
        card(d, (60, 330, 700, 620), alpha=a)
        text(d, (90, 360), "日本の道", 64, alpha=a)
        text(d, (90, 450), f"{C.kms(C.TOTAL_KM)}", 100, anchor="la", alpha=a, bold=True)
        text(d, (90 + font(100, True).getlength(f"{C.kms(C.TOTAL_KM)}") + 16, 506), "km", 52, fill=PALE, alpha=a)
        surface_bar(im, t, [1e9] * 3, None, self.t_bar)
        b = ramp(t, self.t_bar + 0.4, 0.5)
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (BX0, 178), "日本の道を、路面で分ける", 48, alpha=b, stroke=4)
        return im, (C.CREDIT_ROADS, C.CREDIT_OSM, C.CREDIT_EARTH)


class PhotoScene:
    def __init__(self, key, t0, t1, hl, shown, lines3, t_num, t_bar_in=-10.0):
        ref, (fx, fy), self.credit = PHOTOS[key]
        img = C.photo(ref)
        h = int(img.width * 9 / 16)                    # a 16:9 piece of the photo, so it fills the frame
        y0 = int((img.height - h) * fy)
        img = img.crop((0, y0, img.width, y0 + h))
        self.img = img.resize((2400, int(2400 * 9 / 16)), Image.LANCZOS)
        self.t0, self.t1, self.hl, self.shown = t0, t1, hl, shown
        self.lines3, self.t_num = lines3, t_num

    def __call__(self, t):
        im = C.photo_frame(self.img, t, self.t0, self.t1, zoom=(1.0, 1.08))
        surface_bar(im, t, self.shown, self.hl, -10.0)
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t0 + 0.3, 0.5)
        card(d, (70, 480, 1040, 850), alpha=a, fill=(22, 22, 29))
        name, num, sub = self.lines3
        text(d, (110, 512), name, 56, alpha=a, stroke=2)
        n = ramp(t, self.t_num, 0.4)
        text(d, (110, 590), num, 120, alpha=n, bold=True)
        text(d, (110 + font(120, True).getlength(num) + 20, 664), "km", 56, fill=PALE, alpha=n)
        text(d, (110, 770), sub, 44, fill=PALE, alpha=a)
        return im, (C.CREDIT_ROADS, self.credit)


class EarthScene:
    """The Earth large; the unpaved roads' length drawn as rings round it (5.18 laps)."""
    CX, CY, R, GAP = 1230, 570, 280, 14

    def __init__(self, t0, t1, shown):
        self.base, _ = C.big_earth(cx=self.CX, cy=self.CY, r=self.R, lon0=140.0, lat0=25.0)
        self.t0, self.t1, self.shown = t0, t1, shown
        self.laps = UNPAVED_KM / C.LAP_KM

    def __call__(self, t):
        im = self.base.copy()
        surface_bar(im, t, self.shown, 2, -10.0)
        d = ImageDraw.Draw(im, "RGBA")
        u = ease((t - self.t0) / (self.t1 - self.t0))
        l = self.laps * u
        for k in range(6):
            frac = min(1.0, max(0.0, l - k))
            if frac <= 0:
                break
            r = self.R + self.GAP * (k + 1)
            d.arc((self.CX - r, self.CY - r, self.CX + r, self.CY + r), -90, -90 + 360 * frac, fill=YELLOW + (255,),
                  width=8)
        a = ramp(t, self.t0 - 0.2, 0.5)
        card(d, (60, 300, 800, 640), alpha=a, fill=(22, 22, 29))
        text(d, (100, 330), "舗装されていない道", 56, alpha=a)
        num = C.kms(UNPAVED_KM)
        text(d, (100, 410), num, 120, alpha=a, bold=True)
        text(d, (100 + font(120, True).getlength(num) + 20, 484), "km", 56, fill=PALE, alpha=a)
        done = int(l + 1e-6)
        if done >= 1:
            text(d, (100, 680), f"地球を {done} 周", 64, alpha=1.0, stroke=3)
        return im, (C.CREDIT_ROADS, C.CREDIT_EARTH)


class SpaceScene:
    """The firmly paved roads alone, a thin yellow line from the Earth that stops just short of the Moon."""

    def __init__(self, t0, t_grow0, t_grow1, t_left, t_dots):
        self.bg = C.space_scene()
        self.t0, self.g0, self.g1, self.t_left, self.t_dots = t0, t_grow0, t_grow1, t_left, t_dots

    def __call__(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        C.space_labels(d)
        # the legend first, before the line
        la = ramp(t, self.t0 + 0.3, 0.5)
        card(d, (60, 50, 1000, 170), alpha=la, fill=(22, 22, 29))
        d.line((92, 110, 212, 110), fill=YELLOW + (int(255 * la),), width=6)
        text(d, (236, 82), "しっかり舗装された道", 52, alpha=la, stroke=2)
        u = ease((t - self.g0) / (self.g1 - self.g0))
        km = FIRM_KM * u
        tip = C.km_to_xy(0)
        if km > 1:
            tip = C.road_line(d, [(YELLOW, FIRM_KM)], upto_km=km, width=5)
        tipx, _ = C.km_to_xy(FIRM_KM)
        x1 = C._x1()
        da = ramp(t, self.t_dots, 0.6)
        if da > 0:
            C.dots_to_moon(d, tipx, alpha=da, upto=min(1.0, (t - self.t_dots) / 1.0))
        ba = ramp(t, self.t_left, 0.5)
        if ba > 0:                                       # the little that is left, no number
            y = C.EY + 56
            col = SPACE + (int(255 * ba),)
            d.line((tipx, y, x1, y), fill=col, width=4)
            d.line((tipx, y - 10, tipx, y + 10), fill=col, width=4)
            d.line((x1, y - 10, x1, y + 10), fill=col, width=4)
            text(d, ((tipx + x1) / 2, y + 100), "あと少し", 80, anchor="ms", alpha=ba, stroke=5)
        return im, (C.CREDIT_ROADS, C.CREDIT_EARTH)


class CardsScene:
    """1 year about 1,000 km; 30 years or so ahead."""

    def __init__(self, t_c1, t_c2, t_end):
        self.t1, self.t2, self.t_end = t_c1, t_c2, t_end
        self.bg = backdrop()

    def __call__(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        a1 = ramp(t, self.t1, 0.5)
        card(d, (240, 90, 1680, 340), alpha=a1)
        text(d, (960, 130), "しっかり舗装された道は、ここ 2 年", 48, fill=PALE, anchor="ma", alpha=a1)
        text(d, (960, 200), "1 年に約 1,000 km", 116, anchor="ma", alpha=a1, bold=True)
        a2 = ramp(t, self.t2, 0.5)
        card(d, (240, 380, 1680, 630), alpha=a2)
        text(d, (960, 420), "この速さのままなら、月に届くのは", 48, fill=PALE, anchor="ma", alpha=a2)
        text(d, (960, 490), "30 年ほど先", 116, anchor="ma", alpha=a2, bold=True)
        # a line from today to the Moon, growing while the years are spoken
        la = ramp(t, self.t2 + 0.3, 0.5)
        if la > 0:
            x0, x1, y = 300, 1620, 770
            d.line((x0, y, x1 - 40, y), fill=GREY + (int(120 * la),), width=4)
            u = ease((t - (self.t2 + 0.6)) / max(0.5, self.t_end - self.t2 - 1.0))
            d.line((x0, y, x0 + (x1 - 40 - x0) * u, y), fill=YELLOW + (int(255 * la),), width=7)
            d.ellipse((x1 - 40, y - 26, x1 + 12, y + 26), fill=(205, 205, 200, int(255 * la)))
            text(d, (x1 - 14, y - 50), "月", 44, anchor="ms", alpha=la, stroke=3)
            text(d, (x0, y + 36), "いま", 44, fill=PALE, anchor="ma", alpha=la)
            text(d, (x0 + 40, y - 40), "しっかり舗装された道", 40, fill=YELLOW, anchor="ls", alpha=la, stroke=3)
        return im, (C.CREDIT_ROADS,)


# ---------------------------------------------------------------- the chapter
class Chapter5:
    FADE = 0.3

    def __init__(self):
        s = lambda i: CH.lines[i]["start"] - 0.2
        self.starts = [0.0, s(2), s(3), s(4), s(5), s(6), s(7)]
        shown = [at(2, "サンジュウ"), at(3, "ロクジュウ"), at(4, "ニジュウ")]
        t_bar = CH.lines[1]["start"]
        g1 = at(6, "マダ", -0.2)
        self.scenes = [
            MapScene(t_bar),
            PhotoScene("firm", self.starts[1], self.starts[2], 0, shown,
                       ("しっかり舗装された道", "355,594", "アスファルト、コンクリート"), at(2, "サンジュウ")),
            PhotoScene("thin", self.starts[2], self.starts[3], 1, shown,
                       ("薄い舗装の道", "668,054", "日本の道の半分以上"), at(3, "ロクジュウ")),
            PhotoScene("unpaved", self.starts[3], self.starts[4], 2, shown,
                       ("舗装されていない道", "207,684", "土や砂利の道"), at(4, "ニジュウ")),
            EarthScene(at(5, "チキュウオ"), CH.end(5) - 0.2, shown),
            SpaceScene(self.starts[5], at(6, "ツナグト"), g1, at(6, "アト"), g1 + 0.2),
            CardsScene(at(7, "イチネンニ", -0.3), at(7, "コノ", -0.2), CH.end(7)),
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
    c = Chapter5()
    print("scenes", [round(s, 2) for s in c.starts], "total", round(CH.total, 2))
    if args.stills:
        print(C.contact_sheet(c.frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
        return
    print(C.render(c.frame, CH, HERE / "candidates" / "ch05.mp4"))


if __name__ == "__main__":
    main()
