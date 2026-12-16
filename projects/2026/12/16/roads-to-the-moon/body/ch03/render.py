"""Chapter 3: peeling off the municipal roads, the road in front of the house (家の前の道を剥がす).

    python3 render.py              # candidates/ch03.mp4
    python3 render.py --stills 2   # out/stills.jpg
    python3 render.py --at 26.6    # out/at_026.6.jpg (single frames to check)

Scenes (each starts on its line of the narration, found by its words):
  map     Japan flat (common.japan_map): the municipal roads (white) light up and fill Japan, and on "剥がして" lift
          off the map (the same lift as chapter 2); then a card: municipal roads are the towns' and villages' roads
  photos  three photos filling the frame, one per phrase: the narrow road in front of a house, a school route,
          a road through the rice fields
  space   the Earth and the Moon to one scale: white grows from the tip of the green towards the Moon (dotted way);
          on "届きました" it touches the Moon, the Moon bounces and the white line flashes once; a card shows how
          little of the municipal roads that took; then the line folds back to the Earth, out to the Moon again, and
          stops a little past the second Moon (road_line folds it, 1,231,333 km)
  total   a number card: 1,231,333 km large; the panel's 市町村道 fills; the four kinds as one band from 0 to 100 %
  tower   the Earth and the Moon again: the first part's tower (amber) above the whole road (four colours); "72 倍"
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
from common import (AMBER, CUM_KM, DARK, EX, EY, H, KM, MX, PALE, ROAD, SPACE, TOTAL_KM, TOWER_KM, W, WHITE,  # noqa: E402
                    ease, ramp, text)

CH = C.Chapter(3)
CREDIT_BM = "衛星画像: NASA Blue Marble (NASA GIBS)"
PHOTOS = [  # (ref, credit, label, focus)
    ("commons:2_Chome_Kitazawa,_Setagaya-ku,_Tōkyō-to_155-0031,_Japan_-_panoramio_(280).jpg",
     "写真: 運転太郎 / Wikimedia Commons (CC BY 3.0)", "家の前の道", (0.5, 0.6)),
    ("commons:通学路。_-_panoramio.jpg",
     "写真: shigen / Wikimedia Commons (CC BY 3.0)", "通学路", (0.5, 0.7)),
    ("commons:20210819_Railroad_crossing_at_Nishikawaguchi,_Nagaoka_City,_Niigata_Prefecture_37.2575,_138.8622.jpg",
     "写真: Tyutyanya / Wikimedia Commons (CC0)", "田んぼの中の道", (0.5, 0.6)),
]
ORANGE, BLUE, GREEN, MUNI = ROAD["expressway"], ROAD["national"], ROAD["prefectural"], ROAD["municipal"]
PIECES = [(ORANGE, KM["expressway"]), (BLUE, KM["national"]), (GREEN, KM["prefectural"]), (MUNI, KM["municipal"])]
LEG = C.leg_km()                       # the Earth's surface to the Moon's, at the picture's scale
TOUCH_FRAC = (LEG - CUM_KM["prefectural"]) / KM["municipal"]     # how much of the municipal roads reach the Moon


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


def backdrop():
    g = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([10, 16, 32]), np.array([4, 6, 14])
    arr = (top + (bot - top) * g) * np.ones((1, W, 1))
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")


def pop(t, t0, d=0.3):
    """A size factor growing from 0.85 to 1 (a number arriving)."""
    return 0.85 + 0.15 * ease((t - t0) / d)


# ---------------------------------------------------------------- the panel's state through the chapter
T_FILL = at("そのうち、市町村道は", "ヒャク")        # 1,036,102 goes in as it is spoken


def panel(d, t):
    filled = {k: KM[k] for k in ("expressway", "national", "prefectural")}
    if t >= T_FILL:
        filled["municipal"] = KM["municipal"]
    C.kinds_panel(d, filled, highlight="municipal")


# ---------------------------------------------------------------- scene: the map, white lit and peeled
class MapScene:
    def __init__(self, t0):
        self.t0 = t0
        self.t_lit = at("では、最後に", "シチョオソンドオオ")
        self.t_peel = at("では、最後に", "ハガシテ")
        self.t_card = at("市町村道は、町や村", "マチヤ")
        self.base = C.japan_map({})
        key = next(iter(C._flat))
        self.white, self.wpos = C._flat[key][1]["municipal"]
        self.glow = self.white.filter(ImageFilter.GaussianBlur(6))

    def __call__(self, t):
        im = self.base.copy()
        # chapter 2 left the white at 0.3; here it comes up to full and Japan fills white
        lit = 0.3 + 0.7 * ramp(t, self.t_lit - 0.6, 0.8)
        u = ease((t - self.t_peel) / 1.4)
        if u < 0.999:
            dy, dx = int(-160 * u), int(-60 * u)
            if u < 0.02:
                im.alpha_composite(fade_img(self.glow, 0.8 * ramp(t, self.t_lit - 0.6, 0.8)), self.wpos)
            im.alpha_composite(fade_img(self.white, lit * (1 - u)), (self.wpos[0] + dx, self.wpos[1] + dy))
        d = ImageDraw.Draw(im, "RGBA")
        b = ramp(t, self.t_card - 0.2, 0.4)
        if b > 0:
            C.card(d, (60, 450, 720, 720), alpha=b)
            text(d, (100, 540), "市町村道は", 52, alpha=b, anchor="ls")
            text(d, (100, 640), "町や村が管理する道", 60, alpha=b, anchor="ls")
        return im, (C.CREDIT_ROADS, C.CREDIT_OSM, CREDIT_BM)


# ---------------------------------------------------------------- scene: the three photos
def fill_16x9(img, fy):
    """Cut a 4:3 photo to 16:9 (at fy from the top), so it fills the frame with no blurred sides."""
    w, h = img.size
    if w / h >= W / H:
        return img
    nh = int(w * H / W)
    y = int((h - nh) * fy)
    return img.crop((0, y, w, y + nh))


class PhotoScene:
    def __init__(self, starts, t_end):
        self.starts = starts + [t_end]
        self.imgs = [fill_16x9(C.photo(ref), focus[1]) for ref, _, _, focus in PHOTOS]

    def __call__(self, t):
        k = max(i for i in range(len(PHOTOS)) if t >= self.starts[i] or i == 0)
        ref, credit, label, focus = PHOTOS[k]
        t0, t1 = self.starts[k], self.starts[k + 1]
        im = C.photo_frame(self.imgs[k], t, t0, t1 + 0.3, zoom=(1.0, 1.07), focus=(0.5, 0.5))
        if k > 0 and t - t0 < 0.3:
            prev = C.photo_frame(self.imgs[k - 1], t, self.starts[k - 1], t0 + 0.3, zoom=(1.0, 1.07))
            im = Image.blend(prev.convert("RGB"), im.convert("RGB"), ease((t - t0) / 0.3)).convert("RGBA")
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, t0, 0.3)
        w = C.font(64).getlength(label)
        d.rounded_rectangle((1840 - w - 60, 70, 1840, 170), 16, fill=(10, 16, 30, int(210 * a)))
        text(d, (1840 - 30, 145), label, 64, alpha=a, anchor="rs")
        return im, (credit,)


# ---------------------------------------------------------------- scene: the Earth and the Moon, folded
class SpaceScene:
    def __init__(self, t0):
        self.t0 = t0
        self.bg = C.space_scene()
        self.t_grow = at("つないだ道が、月へ", "ツナイダ")
        self.t_touch = at("まだ5分の1", "トドキマシタ")
        self.t_reached = at("日本の道は、月まで")
        self.t_left = at("それでも", "ソレデモ")
        self.t_rest = at("それでも", "ハチワリ")
        self.t_back0 = at("地球へ引き返します", "チキュウエ")
        self.t_earth = at("地球へ引き返します", "モドルト")
        self.t_out0 = at("地球へ引き返します", "モオイチド")
        self.t_moon2 = at("2度目の月", "ツキオ")
        self.t_end = at("2度目の月", "ツキマシタ")
        r = 14
        self.moon = self.bg.crop((int(MX - r), int(EY - r), int(MX + r), int(EY + r)))
        # the white flash, drawn once: the white from the green's tip to the Moon, blurred
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        road = ImageDraw.Draw(lay, "RGBA")
        C.road_line(road, [(MUNI, LEG - CUM_KM["prefectural"])], start_km=CUM_KM["prefectural"], width=22)
        self.glow = lay.filter(ImageFilter.GaussianBlur(10))

    def upto(self, t):
        pre = CUM_KM["prefectural"]
        if t < self.t_touch:            # the first leg, quickening into the Moon
            u = min(max((t - (self.t_grow + 0.2)) / (self.t_touch - self.t_grow - 0.2), 0), 1)
            return pre + (LEG - pre) * u ** 1.5
        if t < self.t_back0:
            return LEG
        if t < self.t_earth:            # back to the Earth
            return LEG + LEG * ease((t - self.t_back0) / (self.t_earth - self.t_back0))
        if t < self.t_out0:
            return 2 * LEG
        if t < self.t_moon2:            # out to the Moon again
            return 2 * LEG + LEG * ease((t - self.t_out0) / (self.t_moon2 - self.t_out0))
        # a little past the second Moon, until the municipal roads run out
        return 3 * LEG + (TOTAL_KM - 3 * LEG) * ease((t - self.t_moon2) / (self.t_end - self.t_moon2))

    def __call__(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        km = self.upto(t)
        if km < LEG - 1:
            tip = C.km_to_xy(km)
            C.dots_to_moon(d, tip[0])
        C.road_line(d, PIECES, upto_km=km)
        # the flash: once, as the line touches the Moon
        f = max(0.0, 1 - abs(t - self.t_touch - 0.15) / 0.55)
        if f > 0:
            im.alpha_composite(fade_img(self.glow, f))
            im.alpha_composite(fade_img(self.glow, f * 0.6))
            d = ImageDraw.Draw(im, "RGBA")
            C.road_line(d, [(MUNI, LEG - CUM_KM["prefectural"])], start_km=CUM_KM["prefectural"], width=int(7 + 4 * f))
        # the Moon bounces as it is touched
        s = t - self.t_touch
        if 0 <= s < 1.2:
            k = 1 + 1.6 * math.exp(-3.2 * s) * abs(math.sin(math.pi * s / 0.45))
            mm = self.moon.resize((int(self.moon.width * k), int(self.moon.height * k)), Image.LANCZOS)
            im.alpha_composite(mm, (int(MX - mm.width / 2), int(EY - mm.height / 2)))
            d = ImageDraw.Draw(im, "RGBA")
        C.space_labels(d)
        # 日本の道は、月に届いた
        a = ramp(t, self.t_reached - 0.1, 0.35) * (1 - ramp(t, self.t_left - 0.2, 0.3))
        if a > 0:
            text(d, (1290, 300), "日本の道は、", 64, alpha=a, anchor="ms", stroke=5)
            text(d, (1290, 420), "月に届いた", int(104 * pop(t, self.t_reached - 0.1)), alpha=a, anchor="ms",
                 stroke=6)
        # 市町村道は、まだ 8 割以上残っている: one white bar of the municipal roads, the part used filled
        b = ramp(t, self.t_left - 0.1, 0.35) * (1 - ramp(t, self.t_back0 - 0.3, 0.3))
        if b > 0:
            C.card(d, (960, 120, 1840, 440), alpha=b)
            text(d, (1000, 200), "市町村道は", 48, alpha=b, anchor="ls")
            x0, x1, y0, y1 = 1000, 1800, 240, 310
            xu = x0 + (x1 - x0) * TOUCH_FRAC
            d.rectangle((x0, y0, xu, y1), fill=MUNI + (int(255 * b),))
            d.rectangle((xu, y0, x1, y1), outline=MUNI + (int(255 * b),), width=3)
            c = ramp(t, self.t_rest, 0.35)
            if c > 0:
                for x in range(int(xu) + 14, x1, 22):
                    d.line((x, y1 - 6, x + 12, y0 + 6), fill=MUNI + (int(110 * b * c),), width=3)
                text(d, ((xu + x1) / 2, 400), "まだ 8 割以上 残っている", int(52 * pop(t, self.t_rest)), alpha=b * c,
                     anchor="ms")
            text(d, ((x0 + xu) / 2, 400), "月まで", 44, fill=PALE, alpha=b, anchor="ms")
        return im, (C.CREDIT_ROADS, C.CREDIT_EARTH)


# ---------------------------------------------------------------- scene: the total and the four kinds' shares
class TotalScene:
    def __init__(self, t0):
        self.t0 = t0
        self.t_num = at("全部つないだ1本の道は", "ヒャク")
        self.t_band = at("そのうち、市町村道は", "ニホンノ")
        self.t_84 = at("そのうち、市町村道は", "ハチジュウ")
        self.bg = backdrop()

    def __call__(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t0 + 0.1, 0.4)
        text(d, (1840, 150), "日本の道を全部つないだ 1 本の道", 52, alpha=a, anchor="rs")
        b = ramp(t, self.t_num - 0.1, 0.35)
        text(d, (1840, 330), f"{C.kms(TOTAL_KM)} km", int(120 * pop(t, self.t_num - 0.1)), alpha=b, anchor="rs")
        # the band: the four kinds from 0 to 100 %, in the order the line was joined
        c = ramp(t, self.t_band - 0.2, 0.4)
        if c > 0:
            x0, x1, y0, y1 = 160, 1760, 440, 570
            grow = ease((t - self.t_band + 0.2) / 1.0)
            x = x0
            spans = {}
            for kind, _ in C.KINDS:
                w = (x1 - x0) * KM[kind] / TOTAL_KM
                xe = min(x + w, x0 + (x1 - x0) * grow)
                if xe > x:
                    d.rectangle((x, y0, xe, y1), fill=ROAD[kind] + (int(255 * c),))
                spans[kind] = (x, x + w)
                x += w
            d.line((x0, y0 - 20, x0, y1 + 20), fill=PALE + (int(255 * c),), width=3)
            d.line((x1, y0 - 20, x1, y1 + 20), fill=PALE + (int(255 * c),), width=3)
            text(d, (x0, y0 - 34), "0 %", 40, fill=PALE, alpha=c, anchor="ms")
            text(d, (x1, y0 - 34), "100 %", 40, fill=PALE, alpha=c, anchor="ms")
            # the three small shares, labelled below with a leader
            e = c * ramp(t, self.t_band + 0.8, 0.4)
            for j, kind in enumerate(("prefectural", "national", "expressway")):
                xa, xb = spans[kind]
                xm = (xa + xb) / 2
                yl = y1 + 110 + 64 * j
                d.line((xm, y1 + 6, xm, yl - 40), fill=ROAD[kind] + (int(255 * e),), width=3)
                name = dict(C.KINDS)[kind]
                text(d, (xm - 10, yl), f"{name} {100 * KM[kind] / TOTAL_KM:.1f} %", 44,
                     fill=ROAD[kind], alpha=e, anchor="ls")
            # 市町村道 84 %, in the white
            f = ramp(t, self.t_84, 0.3)
            if f > 0:
                xa, xb = spans["municipal"]
                text(d, ((xa + xb) / 2 + 60, (y0 + y1) / 2 + 36),
                     f"市町村道 {100 * KM['municipal'] / TOTAL_KM:.0f} %", int(100 * pop(t, self.t_84)), fill=DARK,
                     alpha=f, anchor="ms")
        return im, (C.CREDIT_ROADS,)


# ---------------------------------------------------------------- scene: the tower and the whole road
class TowerScene:
    def __init__(self, t0):
        self.t0 = t0
        self.bg = C.space_scene()
        self.t_tower = at("前編の、東京の建物", "トオキョオノ")
        self.t_road = at("前編の、東京の建物", "ニホンノ")
        self.t_72 = at("前編の、東京の建物", "ナナジュウ")
        self.t_bill = at("ビルでは届かない", "ビルデワ")
        self.t_road2 = at("ビルでは届かない", "ドオロナラ")
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        C.tower_line(ImageDraw.Draw(lay, "RGBA"))
        self.tower_glow = lay.filter(ImageFilter.GaussianBlur(6))

    def __call__(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        C.road_line(d, PIECES)
        # the tower comes in on "東京の建物" and glows while it is named
        a = ramp(t, self.t_tower - 0.2, 0.4)
        if a > 0:
            g = max(0.0, 1 - abs(t - self.t_tower - 0.3) / 0.6)
            if g > 0:
                im.alpha_composite(fade_img(self.tower_glow, g))
                d = ImageDraw.Draw(im, "RGBA")
            C.tower_line(d, alpha=a)
            x_tip = EX + C.R_EARTH * C.SCALE + 2 + TOWER_KM * C.SCALE
            text(d, (x_tip + 16, EY - 70), "前編の塔 (東京の建物)", 44, fill=AMBER, alpha=a, anchor="ls", stroke=4)
            d.line((x_tip - 30, EY - 62, x_tip - 30, EY - 22), fill=AMBER + (int(255 * a),), width=3)
        b = ramp(t, self.t_road - 0.2, 0.4)
        if b > 0:
            text(d, (1000, EY + 130), "日本の道の全部", 44, alpha=b, anchor="ms", stroke=4)
            d.line((1000, EY + 88, 1000, EY + 62), fill=PALE + (int(255 * b),), width=3)
        C.space_labels(d)
        c = ramp(t, self.t_72 - 0.15, 0.35)
        if c > 0:
            C.card(d, (980, 90, 1840, 420), alpha=c)
            text(d, (1410, 180), "日本の道は、塔の", 52, alpha=c, anchor="ms")
            text(d, (1410, 360), "およそ 72 倍", int(116 * pop(t, self.t_72 - 0.15)), alpha=c, anchor="ms")
        return im, (C.CREDIT_ROADS, C.CREDIT_TOWER, C.CREDIT_EARTH)


# ---------------------------------------------------------------- the chapter
class Chapter3:
    FADE = 0.3

    def __init__(self):
        cut = lambda words: at(words) - 0.25
        t_house = at("市町村道は、町や村", "イエノ") - 0.15
        t_school = at("市町村道は、町や村", "ツウガクロ") - 0.15
        t_paddy = at("市町村道は、町や村", "タンボノ") - 0.15
        st = [0.0, t_house, cut("つないだ道が、月へ"), cut("全部つないだ1本の道は"), cut("前編の、東京の建物")]
        self.starts = st
        self.scenes = [MapScene(0.0), PhotoScene([t_house, t_school, t_paddy], st[2]), SpaceScene(st[2]),
                       TotalScene(st[3]), TowerScene(st[4])]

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
    c = Chapter3()
    sp = c.scenes[2]
    print("scenes", [round(s, 2) for s in c.starts], "touch", round(sp.t_touch, 2), "moon2", round(sp.t_moon2, 2),
          "end", round(sp.t_end, 2), "touch_frac", round(TOUCH_FRAC, 3), "total", round(CH.total, 2))
    if args.at:
        (HERE / "out").mkdir(exist_ok=True)
        for t in args.at:
            c.frame(t).save(HERE / "out" / f"at_{t:05.1f}.jpg", quality=88)
        return
    if args.stills:
        print(C.contact_sheet(c.frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
        return
    print(C.render(c.frame, CH, HERE / "candidates" / "ch03.mp4"))


if __name__ == "__main__":
    main()
