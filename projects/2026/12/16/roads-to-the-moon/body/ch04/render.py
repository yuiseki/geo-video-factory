"""Chapter 4: the narrow roads (細い道の正体).

    python3 render.py              # candidates/ch04.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (each starts on its line of the narration; the chapter does not open on the Earth and the Moon):
  map      all four kinds of road on the flat map of Japan, "日本の道は、こんなに長い？"        (line 0)
  chart    horizontal bars of the road's length by width (axis from 0); the bar talked about is yellow,
           the others grey; "0.3 %" and "7 割超" cards                                             (lines 1-3)
  pass     the top view of two cars passing on a road 5.5 m wide (the irasutoya car, to scale)     (line 4)
  alley    photo: a narrow residential street, about one car wide (Haneda 3-chome, Ota), pushing in (line 5)
  mountain photo: a one-lane paved road winding through the mountains (Asakita, Hiroshima)        (line 6, to the number)
  trucks   the number card 137,310 km; then the Earth large with the line wound 3.4 times round it  (lines 6-7)
  house    the irasutoya house with the narrow road in front of it                                  (line 8)
The class boundaries (19.5 m, 13 m, 5.5 m) and the lengths are read from trial/road_breakdown_mlit2025.json.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from common import GREY, H, PALE, ROAD, SPACE, W, WHITE, YELLOW, ease, font, ramp, text  # noqa: E402

CH = C.Chapter(4)
BK = json.loads((C.PROJ / "trial" / "road_breakdown_mlit2025.json").read_text())["breakdown_km"]
ILLUST = "イラスト: いらすとや"
PH_ALLEY = "commons:羽田３丁目_-_panoramio.jpg"
PH_MOUNTAIN = "commons:Asacho_Oaza_Kuchi,_Asakita_Ward,_Hiroshima,_Hiroshima_Prefecture_731-3362,_Japan_-_panoramio_(6).jpg"
CREDIT_ALLEY = "写真: alonfloc / Wikimedia Commons (CC BY 3.0)"
CREDIT_MOUNTAIN = "写真: warabi hatogaya / Wikimedia Commons (CC BY 3.0)"


# ---------------------------------------------------------------- the numbers, from the json
def label(key: str) -> str:
    """improved_19_5m_plus -> 19.5 m 以上; improved_13_19_5m -> 13〜19.5 m; improved_5_5_13m -> 5.5〜13 m;
    improved_under_5_5m (+ unimproved) -> 5.5 m 未満."""
    s = key.replace("improved_", "")
    if s.endswith("m_plus"):
        return s[:-len("m_plus")].replace("_", ".") + " m 以上"
    if s.startswith("under_"):
        return s[len("under_"):-1].replace("_", ".") + " m 未満"
    a, b = re.match(r"(\d+(?:_5)?)_(\d+(?:_5)?)m$", s).groups()
    return f"{a.replace('_', '.')}〜{b.replace('_', '.')} m"


BARS = [("improved_19_5m_plus", BK["improved_19_5m_plus"]),
        ("improved_13_19_5m", BK["improved_13_19_5m"]),
        ("improved_5_5_13m", BK["improved_5_5_13m"]),
        ("under_5_5m", BK["under_5_5m"])]                 # improved and unimproved under 5.5 m, together
TOTAL = BK["total"]
UNDER_PCT = BK["under_5_5m"] / TOTAL * 100                # 70.7
WIDE_PCT = BK["improved_19_5m_plus"] / TOTAL * 100        # 0.3
NO_TRUCK = BK["no_motor_traffic"]                         # 137,310.4
LAPS = NO_TRUCK / C.LAP_KM                                # 3.43


def bar_label(key):
    return label("improved_under_5_5m") if key == "under_5_5m" else label(key)


def line(words):
    for i, l in enumerate(CH.lines):
        if words in l["text"]:
            return i
    raise KeyError(words)


L_WHY, L_SPLIT, L_WIDE, L_NARROW, L_PASS, L_SEVEN, L_TRUCK, L_EARTH, L_END = range(9)
T_SPLIT = CH.at(L_SPLIT)
T_WIDE = CH.at(L_WIDE)
T_WIDE_NUM = CH.at(L_WIDE, "サンゼン")
T_WIDE_PCT = CH.at(L_WIDE, "ワズカ")
T_NARROW = CH.at(L_NARROW)
T_NARROW_NUM = CH.at(L_NARROW, "ハチジュウ")
T_SEVEN = CH.at(L_NARROW, "ナナワリオ")
T_PASS = CH.at(L_PASS)
T_CARS = CH.at(L_PASS, "ニダイガ")
T_ALLEY = CH.at(L_SEVEN)
T_MOUNTAIN = CH.at(L_TRUCK)
T_CARD = CH.at(L_TRUCK, "ジュウ")            # 十三万七千三百十 km
T_WRAP = CH.at(L_EARTH, "チキュウオ")
T_END = CH.at(L_END)
FADE = 0.4


def backdrop():
    im, d = C.canvas()
    for y in range(0, H, 4):
        u = y / H
        d.rectangle((0, y, W, y + 4), fill=(int(10 + (4 - 10) * u), int(16 + (6 - 16) * u), int(32 + (14 - 32) * u), 255))
    return im


BG = None


def bg():
    global BG
    if BG is None:
        BG = backdrop()
    return BG.copy()


def mix(a, b, u):
    return tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3))


# ---------------------------------------------------------------- scene: the map of Japan, all roads
class MapScene:
    def __init__(self):
        self.base = C.japan_map({"prefectural": 1, "municipal": 1, "national": 1, "expressway": 1})
        self.credit = C.credits(C.CREDIT_ROADS, C.CREDIT_EARTH)

    def __call__(self, t):
        im = self.base.copy()
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, 0.8, 0.6)
        text(d, (90, 400), "日本の道は、", 70, anchor="ls", alpha=a, stroke=6, bold=True)
        text(d, (90, 490), "こんなに長い？", 70, anchor="ls", alpha=a, stroke=6, bold=True)
        return im, self.credit


# ---------------------------------------------------------------- scene: the chart of widths
X0, X1 = 560, 1780                  # the axis: 0 .. AXIS_MAX km
AXIS_MAX = 1_000_000
ROWS = [230, 370, 510, 650]
BAR_H = 92


def bx(v):
    return X0 + (X1 - X0) * v / AXIS_MAX


class ChartScene:
    def __init__(self):
        self.credit = C.credits(C.CREDIT_ROADS)

    def colour(self, i, t):
        """Yellow only while the bar is the one being talked about."""
        if i == 0:
            u = ramp(t, T_WIDE, 0.3) - ramp(t, T_NARROW - 0.1, 0.3)
        elif i == 3:
            u = ramp(t, T_NARROW, 0.3) - ramp(t, T_PASS - 0.2, 0.4)
        else:
            u = 0
        return mix(GREY, YELLOW, max(0.0, min(1.0, u)))

    def __call__(self, t):
        im = bg()
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, T_SPLIT - 0.1, 0.4)
        text(d, (W / 2, 110), "日本の道の長さを、幅で分ける", 58, anchor="ms", alpha=a, bold=True)
        # axis from 0
        ya = ROWS[-1] + BAR_H / 2 + 40
        for v in range(0, AXIS_MAX + 1, 250_000):
            x = bx(v)
            d.line((x, ROWS[0] - BAR_H / 2 - 20, x, ya), fill=(120, 140, 180, int(90 * a)), width=2)
            text(d, (x, ya + 54), "0" if v == 0 else f"{v // 10_000}万", 40, fill=PALE, anchor="ms", alpha=a)
        text(d, (X1, ya + 100), "km", 36, fill=PALE, anchor="rs", alpha=a)
        for i, (key, v) in enumerate(BARS):
            y = ROWS[i]
            g = ramp(t, T_SPLIT + 1.0 + 0.35 * i, 1.0)
            text(d, (X0 - 30, y), bar_label(key), 46, anchor="rm", alpha=ramp(t, T_SPLIT + 0.8 + 0.35 * i, 0.4))
            if g <= 0:
                continue
            w = (bx(v) - X0) * ease(g)
            c = self.colour(i, t)
            d.rectangle((X0, y - BAR_H / 2, X0 + max(w, 2), y + BAR_H / 2), fill=c + (255,))
            val = f"{v:,.0f} km"
            show = {0: ramp(t, T_WIDE_NUM, 0.3), 3: ramp(t, T_NARROW_NUM, 0.3)}.get(i, ramp(t, T_SPLIT + 2.6 + 0.35 * i, 0.4))
            if show > 0 and g > 0.95:
                if bx(v) - X0 > 420:
                    text(d, (bx(v) - 20, y), val, 44, fill=(22, 22, 29), anchor="rm", alpha=show, bold=True)
                else:
                    text(d, (bx(v) + 20, y), val, 44, anchor="lm", alpha=show, stroke=3)
        # the cards: the wide roads' share, then the narrow ones'
        self.share(d, t, T_WIDE_PCT, T_NARROW - 0.2, 200, 430, "0.3 %", "幅 19.5 m 以上")
        self.share(d, t, T_SEVEN, T_PASS - 0.2, 150 + 150, 560, "7 割超", f"{UNDER_PCT:.1f} %")
        return im, self.credit

    def share(self, d, t, a0, a1, y0, y1, big, small):
        a = ramp(t, a0, 0.35) * (1 - ramp(t, a1, 0.35))
        if a <= 0:
            return
        pop = 1 + 0.06 * math.sin(math.pi * min(1, max(0, (t - a0) / 0.5)))
        cx, cy = 1580, (y0 + y1) / 2 + 60
        hw, hh = 250 * pop, (y1 - y0) / 2 * pop
        C.card(d, (cx - hw, cy - hh, cx + hw, cy + hh), alpha=a)
        text(d, (cx, cy + 8), big, 110, fill=YELLOW, anchor="ms", alpha=a, bold=True)
        text(d, (cx, cy + 66), small, 44, fill=PALE, anchor="ms", alpha=a)


# ---------------------------------------------------------------- scene: two cars passing on 5.5 m
PXM = 120.0                         # px per metre: the road, 5.5 m, is 660 px
ROAD_W_M = 5.5
CAR_LEN_M = 4.6


class PassScene:
    def __init__(self):
        car = Image.open(C.IRASUTOYA / "topview_car.png").convert("RGBA")
        bb = car.getbbox()
        car = car.crop(bb)
        k = CAR_LEN_M * PXM / car.height
        car = car.resize((int(car.width * k), int(CAR_LEN_M * PXM)), Image.LANCZOS)
        red = car.copy()
        grey = car.copy()                                   # the same car in silver (a colour that means nothing)
        px = grey.load()
        for y in range(grey.height):
            for x in range(grey.width):
                r, g, b, a = px[x, y]
                if a and r > 150 and g < 80 and b < 80:
                    v = int(r * 0.78)
                    px[x, y] = (v, v, min(255, v + 10), a)
        self.a = red.rotate(90, expand=True)                # the nose to the left
        self.b = grey.rotate(-90, expand=True)              # the nose to the right
        self.credit = C.credits(ILLUST)

    def __call__(self, t):
        im = bg()
        d = ImageDraw.Draw(im, "RGBA")
        cy = 470
        half = ROAD_W_M * PXM / 2
        top, bot = cy - half, cy + half
        # the houses' walls along both sides, the road between them
        d.rectangle((0, 0, W, top), fill=(51, 51, 59, 255))
        d.rectangle((0, bot, W, H), fill=(51, 51, 59, 255))
        for k in range(-1, 12):
            x = k * 190 + 20
            d.rectangle((x, 24, x + 150, top - 26), fill=(78, 70, 66, 255), outline=(30, 30, 40, 255), width=3)
            d.rectangle((x, bot + 26, x + 150, H - 24), fill=(78, 70, 66, 255), outline=(30, 30, 40, 255), width=3)
        d.rectangle((0, top, W, bot), fill=(74, 74, 84, 255))
        d.line((0, top, W, top), fill=(200, 205, 220, 255), width=4)
        d.line((0, bot, W, bot), fill=(200, 205, 220, 255), width=4)
        a = ramp(t, T_PASS, 0.4)
        # the cars: from both ends, meeting in the middle
        t0, t1 = T_PASS + 0.9, CH.end(L_PASS) + 0.2
        u = (t - t0) / (t1 - t0)
        if 0 <= u <= 1:
            xa = 2350 - 2900 * u
            xb = -400 + 2900 * u
            lane = 155
            im.alpha_composite(self.a, (int(xa - self.a.width / 2), int(cy - lane - self.a.height / 2)))
            im.alpha_composite(self.b, (int(xb - self.b.width / 2), int(cy + lane - self.b.height / 2)))
        # the width of the road, to scale (5.5 m), on top
        x = 150
        d2 = ImageDraw.Draw(im, "RGBA")
        d2.line((x, top, x, bot), fill=WHITE + (int(255 * a),), width=5)
        for yy, dy in ((top, 1), (bot, -1)):
            d2.polygon([(x, yy), (x - 14, yy + 30 * dy), (x + 14, yy + 30 * dy)], fill=WHITE + (int(255 * a),))
        text(d2, (x + 28, cy), "幅 5.5 m", 60, anchor="lm", alpha=a, stroke=6, bold=True)
        return im, self.credit


# ---------------------------------------------------------------- scenes: the photos
class PhotoScene:
    def __init__(self, ref, t0, t1, credit, focus=(0.5, 0.5)):
        img = C.photo(ref)
        h = int(img.width * 9 / 16)                    # a 16:9 piece of the photo (at focus), so it fills the frame
        if h < img.height:
            y = int((img.height - h) * focus[1])
            img, focus = img.crop((0, y, img.width, y + h)), (focus[0], 0.5)
        self.img, self.t0, self.t1, self.focus = img, t0, t1, focus
        self.credit = C.credits(credit)

    def __call__(self, t):
        return C.photo_frame(self.img, t, self.t0, self.t1, focus=self.focus), self.credit


# ---------------------------------------------------------------- scene: the number card, then the Earth wound round
class TruckScene:
    def __init__(self):
        self.earth, self.project = C.big_earth(cx=1380, cy=520, r=330, lon0=140.0, lat0=22.0, plain=True)
        self.credit = C.credits(C.CREDIT_ROADS, C.CREDIT_EARTH)
        n = 360
        self.pts = []                                       # the line wound round the Earth LAPS times
        for k in range(n + 1):
            u = k / n
            lon = 140.0 + 360.0 * LAPS * u
            lat = -34 + 68 * u
            self.pts.append((lon, lat))

    def __call__(self, t):
        im = bg()
        d = ImageDraw.Draw(im, "RGBA")
        e = ramp(t, T_WRAP - 0.3, 0.6)
        if e > 0:
            ei = self.earth.copy()
            ei.putalpha(Image.eval(ei.getchannel("A"), lambda v: int(v * e)))
            im.alpha_composite(ei)
            d = ImageDraw.Draw(im, "RGBA")
            g = ease((t - T_WRAP) / 2.4)
            k = int(len(self.pts) * g)
            seg = []
            for lon, lat in self.pts[:k + 1]:
                x, y, seen = self.project(lon, lat)
                if seen:
                    seg.append((x, y))
                elif len(seg) > 1:
                    d.line(seg, fill=SPACE + (int(255 * e),), width=6)
                    seg = []
                else:
                    seg = []
            if len(seg) > 1:
                d.line(seg, fill=SPACE + (int(255 * e),), width=7)
            text(d, (1380, 920), "地球 3 周以上", 72, anchor="ms", alpha=ramp(t, CH.at(L_EARTH, "サンシュウ"), 0.4),
                 stroke=6, bold=True)
        # the number card, left, from the number onward
        a = ramp(t, T_CARD, 0.4)
        cx = 960 - 480 * ease((t - (T_WRAP - 0.3)) / 0.6)
        C.card(d, (cx - 430, 330, cx + 430, 700), alpha=a)
        text(d, (cx, 480), f"{NO_TRUCK:,.0f} km", 112, fill=WHITE, anchor="ms", alpha=a, bold=True)
        text(d, (cx, 570), "4 トンのトラックが", 48, fill=PALE, anchor="ms", alpha=a)
        text(d, (cx, 636), "通れない道", 48, fill=PALE, anchor="ms", alpha=a)
        return im, self.credit


# ---------------------------------------------------------------- scene: the house and the narrow road
class HouseScene:
    def __init__(self):
        self.house = C.irasutoya("house_2f.png", 520)
        self.pair = C.irasutoya("walking_group2.png", 330)
        self.credit = C.credits(ILLUST)

    def __call__(self, t):
        im = bg()
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, T_END, 0.5)
        gy = 760
        d.rectangle((0, gy, W, gy + 70), fill=(74, 74, 84, 255))        # the narrow road
        d.line((0, gy, W, gy), fill=(200, 205, 220, 255), width=4)
        d.line((0, gy + 70, W, gy + 70), fill=(200, 205, 220, 255), width=4)
        im.alpha_composite(self.house, (300, gy - self.house.height + 12 + C.bob(t, 0, 2)))
        im.alpha_composite(self.pair, (1100, gy - self.pair.height + 70 + C.bob(t, 0.3, 5)))
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (W / 2, 190), "日本の道の大部分は、", 70, anchor="ms", alpha=a, stroke=6, bold=True)
        text(d, (W / 2, 330), "家の前の細い道", 90, anchor="ms",
             alpha=ramp(t, CH.at(L_END, "イエノ"), 0.4), stroke=6, bold=True)
        return im, self.credit


# ---------------------------------------------------------------- the chapter
def build():
    end = CH.total
    sc = [(0.0, T_SPLIT, MapScene()),
          (T_SPLIT, T_PASS, ChartScene()),
          (T_PASS, T_ALLEY, PassScene()),
          (T_ALLEY, T_MOUNTAIN, PhotoScene(PH_ALLEY, T_ALLEY, T_MOUNTAIN, CREDIT_ALLEY, focus=(0.5, 0.6))),
          (T_MOUNTAIN, T_CARD, PhotoScene(PH_MOUNTAIN, T_MOUNTAIN, T_CARD, CREDIT_MOUNTAIN, focus=(0.5, 0.75))),
          (T_CARD, T_END, TruckScene()),
          (T_END, end + 1, HouseScene())]
    # the photo of the mountain road lingers a little under the number card's first second, then the card takes over
    return sc


def make_frame(ch=CH):
    sc = build()

    def render_at(t, k):
        s0, s1, fn = sc[k]
        im, credit = fn(max(t, 0.0))
        return im.convert("RGBA"), credit

    def frame(t):
        k = max(i for i, s in enumerate(sc) if t >= s[0] - 1e-9)
        im, credit = render_at(t, k)
        if k > 0 and t < sc[k][0] + FADE:
            prev, pc = render_at(t, k - 1)
            u = ease((t - sc[k][0]) / FADE)
            im = Image.blend(prev, im, u)
        d = ImageDraw.Draw(im, "RGBA")
        C.subtitles(d, t, ch)
        C.credit_bar(d, credit)
        return im

    return frame


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0, help="a contact sheet, one still every N seconds")
    args = ap.parse_args()
    frame = make_frame()
    if args.stills:
        print(C.contact_sheet(frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
    else:
        print(C.render(frame, CH, HERE / "candidates" / "ch04.mp4"))
