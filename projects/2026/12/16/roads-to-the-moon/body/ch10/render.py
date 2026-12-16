"""Chapter 10: the close (結び).

    python3 render.py              # candidates/ch10.mp4
    python3 render.py --stills 2   # out/stills.jpg
    python3 render.py --at 30 60   # out/at_030.0.jpg (single frames to check)

Scenes (each starts on its line of the narration, found by its words):
  space   the Earth and the Moon to one scale (the opening's last picture), the four kinds panel top left. The line is
          told again, piece by piece: orange (the expressways) short, "地球 1 周にも届かない"; then blue, green, and the
          white of the road in front of the house out to the Moon (the Moon bounces), back to the Earth, out past the
          Moon again. On "前編では" the first part's tower (amber) comes in above it. On "ビルでは届かない" the panel
          goes and the title's words come up large at the top of the frame.
  photo   the road in front of a house (chapter 3's photo) filling the frame, slowly pushing in
  ask     the Earth and the Moon dimmed, one card: subscribe and like (the first part's ending card)
  quiet   the Earth and the Moon again, the whole line and the tower; on "まだ余りました" the part past the second
          Moon glows once; then one large card: "あなたの街の異変を、コメントで教えてください"
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from common import (AMBER, CUM_KM, EX, EY, H, KM, MX, PALE, ROAD, TOTAL_KM, TOWER_KM, W, WHITE,  # noqa: E402
                    ease, ramp, text)

CH = C.Chapter(10)
HOUSE = ("commons:2_Chome_Kitazawa,_Setagaya-ku,_Tōkyō-to_155-0031,_Japan_-_panoramio_(280).jpg",
         "写真: 運転太郎 / Wikimedia Commons (CC BY 3.0)", 0.6)
ORANGE, BLUE, GREEN, MUNI = ROAD["expressway"], ROAD["national"], ROAD["prefectural"], ROAD["municipal"]
PIECES = [(ORANGE, KM["expressway"]), (BLUE, KM["national"]), (GREEN, KM["prefectural"]), (MUNI, KM["municipal"])]
LEG = C.leg_km()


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


def pop(t, t0, d=0.3):
    return 0.85 + 0.15 * ease((t - t0) / d)


def glow_of(draw_fn, blur):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(lay, "RGBA"))
    return lay.filter(ImageFilter.GaussianBlur(blur))


def tower_label(d, a):
    x_tip = EX + C.R_EARTH * C.SCALE + 2 + TOWER_KM * C.SCALE
    text(d, (x_tip + 16, EY - 70), "前編の塔 (東京の建物)", 44, fill=AMBER, alpha=a, anchor="ls", stroke=4)
    d.line((x_tip - 30, EY - 62, x_tip - 30, EY - 22), fill=AMBER + (int(255 * a),), width=3)


# ---------------------------------------------------------------- scene: the Earth and the Moon, told again
class SpaceScene:
    def __init__(self):
        self.bg = C.space_scene()
        self.t_exp = at("日本の高速道路は", "コオソクドオロワ")
        self.t_lap = at("日本の高速道路は", "チキュウオ")
        self.t_nat = at("でも、国道", "コクドオ")
        self.t_pre = at("でも、国道", "トドオフケンドオ")
        self.t_mun = at("でも、国道", "イエノ")
        self.t_touch = at("でも、国道", "ツキマデ")
        self.t_back = at("でも、国道", "イッテ")
        self.t_out = at("でも、国道", "モオイチド")
        self.t_moon2 = at("でも、国道", "ツキオ")
        self.t_past = at("でも、国道", "コエマシタ")
        self.t_tower = at("前編では", "トオキョオノ")
        self.t_title = at("ビルでは届かない", "ビルデワ")
        self.t_title2 = at("ビルでは届かない", "ドオロナラ")
        r = 14
        self.moon = self.bg.crop((int(MX - r), int(EY - r), int(MX + r), int(EY + r)))
        self.tower_glow = glow_of(C.tower_line, 6)
        self.orange_glow = glow_of(lambda d: C.road_line(d, [(ORANGE, KM["expressway"])], width=20), 8)

    def upto(self, t):
        def grow(a, b, k0, k1, p=1.0):
            u = min(max((t - a) / max(0.1, b - a), 0), 1)
            return k0 + (k1 - k0) * (u ** p if p != 1.0 else ease(u))
        if t < self.t_nat:
            return grow(self.t_exp, self.t_exp + 1.4, 0, CUM_KM["expressway"])
        if t < self.t_pre:
            return grow(self.t_nat, self.t_pre - 0.05, CUM_KM["expressway"], CUM_KM["national"])
        if t < self.t_mun:
            return grow(self.t_pre, self.t_pre + 1.1, CUM_KM["national"], CUM_KM["prefectural"])
        if t < self.t_touch:            # the white, quickening into the Moon
            return grow(self.t_mun, self.t_touch, CUM_KM["prefectural"], LEG, p=1.6)
        if t < self.t_back:
            return LEG
        if t < self.t_out:
            return grow(self.t_back, self.t_out - 0.05, LEG, 2 * LEG)
        if t < self.t_moon2:
            return grow(self.t_out, self.t_moon2, 2 * LEG, 3 * LEG)
        return grow(self.t_moon2, self.t_past + 0.4, 3 * LEG, TOTAL_KM)

    def panel(self, d, t):
        a = 1 - ramp(t, self.t_title - 0.4, 0.4)
        if a <= 0:
            return
        starts = [("expressway", 0.0), ("national", self.t_nat), ("prefectural", self.t_pre),
                  ("municipal", self.t_mun)]
        filled = {k: KM[k] for k, s in starts if t >= s}
        hl = None
        if t < at("前編では") - 0.3:
            hl = max((k for k, s in starts if t >= s), key=lambda k: dict(starts)[k])
        C.kinds_panel(d, filled, alpha=a, highlight=hl)

    def __call__(self, t):
        im = self.bg.copy()
        d = ImageDraw.Draw(im, "RGBA")
        km = self.upto(t)
        if km < LEG - 1:
            C.dots_to_moon(d, C.km_to_xy(km)[0])
        # the expressways glow while "地球を1周することもできませんでした" is said
        g = ramp(t, self.t_lap - 0.2, 0.4) * (1 - ramp(t, self.t_nat - 0.6, 0.5))
        if g > 0:
            im.alpha_composite(fade_img(self.orange_glow, 0.8 * g))
            d = ImageDraw.Draw(im, "RGBA")
        C.road_line(d, PIECES, upto_km=km)
        # the Moon bounces as the white touches it
        s = t - self.t_touch
        if 0 <= s < 1.2:
            k = 1 + 1.2 * math.exp(-3.2 * s) * abs(math.sin(math.pi * s / 0.45))
            mm = self.moon.resize((int(self.moon.width * k), int(self.moon.height * k)), Image.LANCZOS)
            im.alpha_composite(mm, (int(MX - mm.width / 2), int(EY - mm.height / 2)))
            d = ImageDraw.Draw(im, "RGBA")
        C.space_labels(d)
        # 高速道路は、地球 1 周にも届かない
        a = ramp(t, self.t_lap - 0.1, 0.35) * (1 - ramp(t, self.t_nat - 0.5, 0.35))
        if a > 0:
            C.card(d, (980, 110, 1840, 400), alpha=a)
            text(d, (1410, 210), "高速道路は", 56, fill=ORANGE, alpha=a, anchor="ms")
            text(d, (1410, 340), "地球 1 周にも届かない", int(76 * pop(t, self.t_lap - 0.1)), alpha=a, anchor="ms")
        # 日本の道の全部 (under the folded line, from "越えました")
        b = ramp(t, self.t_past - 0.1, 0.4)
        if b > 0:
            text(d, (1000, EY + 130), "日本の道の全部", 44, alpha=b, anchor="ms", stroke=4)
            d.line((1000, EY + 88, 1000, EY + 62), fill=PALE + (int(255 * b),), width=3)
        # the first part's tower
        c = ramp(t, self.t_tower - 0.2, 0.4)
        if c > 0:
            gl = max(0.0, 1 - abs(t - self.t_tower - 0.3) / 0.6)
            if gl > 0:
                im.alpha_composite(fade_img(self.tower_glow, gl))
                d = ImageDraw.Draw(im, "RGBA")
            C.tower_line(d, alpha=c)
            tower_label(d, c * (1 - ramp(t, self.t_title - 0.4, 0.4)))
        # the title's words, large, at the top (the subtitles are at the bottom)
        e = ramp(t, self.t_title - 0.1, 0.35)
        if e > 0:
            text(d, (W / 2, 190), "ビルでは届かない月に、", int(76 * pop(t, self.t_title - 0.1)), alpha=e,
                 anchor="ms", stroke=6)
            f = ramp(t, self.t_title2 - 0.1, 0.35)
            text(d, (W / 2, 370), "道路なら、届く", int(140 * pop(t, self.t_title2 - 0.1)), alpha=f, anchor="ms",
                 stroke=8)
        self.panel(d, t)
        credit = [C.CREDIT_ROADS, C.CREDIT_EARTH] + ([C.CREDIT_TOWER] if c > 0 else [])
        return im, tuple(credit)


# ---------------------------------------------------------------- scene: the road in front of the house
def fill_16x9(img, fy):
    w, h = img.size
    if w / h >= W / H:
        return img
    nh = int(w * H / W)
    y = int((h - nh) * fy)
    return img.crop((0, y, w, y + nh))


class PhotoScene:
    def __init__(self, t0, t1):
        self.t0, self.t1 = t0, t1
        self.img = fill_16x9(C.photo(HOUSE[0]), HOUSE[2])
        self.t_label = at("月まで届いたのは", "イエノ")

    def __call__(self, t):
        im = C.photo_frame(self.img, t, self.t0, self.t1 + 0.3, zoom=(1.0, 1.08))
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t_label - 0.1, 0.35)
        label = "家の前の細い道"
        w = C.font(64).getlength(label)
        if a <= 0.01:
            return im, (HOUSE[1],)
        d.rounded_rectangle((1840 - w - 60, 70, 1840, 170), 16, fill=(10, 16, 30, int(210 * a)))
        text(d, (1840 - 30, 145), label, 64, alpha=a, anchor="rs")
        return im, (HOUSE[1],)


# ---------------------------------------------------------------- the whole line and the tower, for the end
def whole_picture():
    im = C.space_scene()
    d = ImageDraw.Draw(im, "RGBA")
    C.road_line(d, PIECES)
    C.tower_line(d)
    C.space_labels(d)
    return im


class AskScene:
    def __init__(self, base):
        self.dim = Image.eval(base.convert("RGB"), lambda v: int(v * 0.35)).convert("RGBA")
        self.t_ask = at("この動画が")
        self.t_like = at("この動画が", "コオヒョオカ")

    def __call__(self, t):
        im = self.dim.copy()
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t_ask, 0.35)
        C.card(d, (240, 220, 1680, 540), alpha=a)
        text(d, (960, 330), "面白いと思ったら", 52, fill=PALE, anchor="ms", alpha=a)
        text(d, (900, 460), "チャンネル登録", 80, anchor="rs", alpha=a)
        b = ramp(t, self.t_like, 0.35)
        text(d, (960, 460), "・", 80, fill=PALE, anchor="ms", alpha=a * b)
        text(d, (1020, 460), "高評価", int(80 * pop(t, self.t_like)), anchor="ls", alpha=a * b)
        return im, (C.CREDIT_ROADS, C.CREDIT_EARTH, C.CREDIT_TOWER)


class QuietScene:
    def __init__(self, base):
        self.base = base
        self.t_rest = at("今日、こちらから", "アマリマシタ")
        self.t_com = at("あなたの街の")
        self.t_com2 = at("あなたの街の", "コメントデ")
        self.rest_glow = glow_of(lambda d: C.road_line(d, [(ROAD["municipal"], TOTAL_KM - 3 * LEG)],
                                                       start_km=3 * LEG, width=22), 10)

    def __call__(self, t):
        im = self.base.copy()
        g = max(0.0, 1 - abs(t - self.t_rest - 0.3) / 0.7)
        if g > 0:
            im.alpha_composite(fade_img(self.rest_glow, g))
            im.alpha_composite(fade_img(self.rest_glow, 0.6 * g))
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t_com - 0.1, 0.4)
        if a > 0:
            C.card(d, (260, 120, 1660, 470), alpha=a)
            text(d, (960, 250), "あなたの街の異変を", 76, anchor="ms", alpha=a)
            b = ramp(t, self.t_com2 - 0.1, 0.35)
            text(d, (960, 400), "コメントで教えてください", int(84 * pop(t, self.t_com2 - 0.1)), anchor="ms",
                 alpha=a * b)
        return im, (C.CREDIT_ROADS, C.CREDIT_EARTH, C.CREDIT_TOWER)


# ---------------------------------------------------------------- the chapter
class Chapter10:
    FADE = 0.35

    def __init__(self):
        cut = lambda words: at(words) - 0.25
        st = [0.0, cut("月まで届いたのは"), cut("この動画が"), cut("今日、こちらから")]
        self.starts = st
        base = whole_picture()
        self.scenes = [SpaceScene(), PhotoScene(st[1], st[2]), AskScene(base), QuietScene(base)]

    def frame(self, t):
        k = max(i for i, s in enumerate(self.starts) if t >= s)
        im, credit = self.scenes[k](t)
        if k > 0 and t - self.starts[k] < self.FADE:
            prev, _ = self.scenes[k - 1](t)
            im = Image.blend(prev.convert("RGB"), im.convert("RGB"), ease((t - self.starts[k]) / self.FADE))
        if t < 0.4:                                     # in from chapter 9 through black
            im = Image.blend(Image.new("RGB", (W, H)), im.convert("RGB"), ease(t / 0.4))
        im = im.convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        C.subtitles(d, t, CH)
        C.credit_bar(d, C.credits(*credit))
        return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    ap.add_argument("--at", type=float, nargs="*")
    args = ap.parse_args()
    c = Chapter10()
    print("scenes", [round(s, 2) for s in c.starts], "legs", round(TOTAL_KM / LEG, 3), "total", round(CH.total, 2))
    if args.at:
        (HERE / "out").mkdir(exist_ok=True)
        for t in args.at:
            c.frame(t).save(HERE / "out" / f"at_{t:05.1f}.jpg", quality=88)
        return
    if args.stills:
        print(C.contact_sheet(c.frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
        return
    print(C.render(c.frame, CH, HERE / "candidates" / "ch10.mp4"))


if __name__ == "__main__":
    main()
