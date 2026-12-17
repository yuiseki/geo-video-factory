"""Chapter 4: 道路と庭を残すと (the flat city has no road; the 1963 rule ties the floor to the road in front;
layout 2/4 keeps roads and gardens at today's 30.4 % -> radius 28 km).

Scenes
  A  0.0-11.7   irasutoya: a city of nothing but floor seen from above, a puzzled man and a car that cannot move
  B  11.7-16.0  diagram: the 23 wards' land as 100 cells (chapter 3's), the 22 road cells lit
  C  16.0-42.0  diagram: 1963, the floor limited by the road in front (a narrow road and a small box, a wide road
                and a big box), still in force today
  D  42.0-end   the Kanto map (the opening's): tag 並べ方 2/4, the opening's four 「？」 labels and rings come back at
                「どこまで広がるでしょうか」, then at 「広がりました」 the floor grows to 28 km, stops and holds; cards for
                2,265 km2 and for the survey's floor (29 km) sit top left over the mountains; the labels answer.
                The map runs on into chapter 5 (the same drawing code, the same state at the cut).

  python render.py            -> candidates/ch04.mp4
  python render.py --stills 2 -> out/stills.jpg
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

ch = C.Chapter(4)
W, H = C.W, C.H

# ---------------------------------------------------------------- timing
T_TITLE = 0.6
T_FLOOR = ch.at(1, "ユカオ")
T_NOROAD = ch.at(1, "ドオロガ")
T_MAN = ch.at(1)
T_PEOPLE = ch.at(1, "ヒトモ")
T_CAR = ch.at(1, "クルマモ")
T_B = ch.at(2)                                   # scene B
T_ROADS = ch.at(2, "ニワリアマリガ")
T_C = ch.at(3)                                   # scene C
T_1963 = ch.at(4, "セン")
T_LIMIT = ch.at(4, "ホオリツデ")
T_ROADS2 = ch.at(3, "ハバワ")
T_NARROW = ch.at(4, "マエノ")
T_SMALL = ch.at(4, "チイサクナル")
T_STILL = ch.at(5, "イマモ")
T_BIG = ch.at(5, "オオキナ")
T_D = ch.at(6)                                   # scene D (the map)
T_TAG = ch.at(6, "フタト")
T_RINGS = ch.at(7, "ヒラヤノ")
T_Q = ch.at(7, "ドコマデ")
T_REV = ch.at(8, "ヒロガリマシタ")               # the 28 km circle does not exist before this word
T_AREA = ch.at(9, "ニセン")
T_X36 = ch.at(9, "イマノ")
T_TOKYO = ch.at(9, "トオキョオトノ")
T_AREA_OUT = ch.at(10) - 0.4
T_SAITAMA = ch.at(10) + 0.1
T_TOKORO = ch.at(11, "トコロザワ")
T_KASHIWA = ch.at(11, "カシワ")
T_YOKO = ch.at(11, "ヨコハマノ")
T_MAKU = ch.at(11, "チバノ")
T_SAME = ch.at(11, "ホボ")
T_HACHI = ch.at(12, "ハチオオジト")
T_CHIBA = ch.at(12, "チバシヤクショニワ")
T_SURVEY = ch.at(13)
T_DIFF = ch.at(13, "サワ")
T_SURVEY_OUT = ch.end(13) + 0.15                 # the map at the cut is the same as chapter 5's first frame

CR_IRASUTO = "イラスト: いらすとや (https://www.irasutoya.com/)"
CR_LAND = "土地の割合: 東京都 土地利用現況調査 (令和3年 区部)"
CR_LAW = "建築基準法の改正 (昭和38年法律第151号)、建築基準法 第52条"
CR_MAP0 = C.credits(C.CREDIT_GSI, C.CREDIT_ADMIN)
CR_MAP = C.credits(C.CREDIT_GSI, C.CREDIT_PLATEAU, "建ぺい率: " + C.CREDIT_SURVEY)

BG = C.dark_bg().convert("RGB")


def out_ease(u):
    u = min(max(u, 0.0), 1.0)
    return 1 - (1 - u) ** 3


def bump(t, t0, d=0.45):
    u = (t - t0) / d
    return math.sin(math.pi * u) if 0 < u < 1 else 0.0


def fade(img, a):
    if a >= 0.999:
        return img
    im = img.copy()
    im.putalpha(im.split()[3].point(lambda p: int(p * a)))
    return im


# ================================================================ scene A: a city of nothing but floor
def make_floor():
    rnd = random.Random(4)
    im = Image.new("RGB", (W + 200, H + 120), (0, 0, 0))
    d = ImageDraw.Draw(im)

    def split(x0, y0, x1, y1, depth):
        if depth > 5 or (x1 - x0 < 150 and y1 - y0 < 150):
            k = rnd.uniform(0.70, 0.92)
            col = tuple(int(c * k) for c in C.CORAL)
            d.rectangle((x0, y0, x1, y1), fill=col, outline=tuple(int(c * 0.45) for c in C.CORAL), width=3)
            return
        if (x1 - x0) > (y1 - y0):
            m = rnd.uniform(x0 + (x1 - x0) * 0.3, x0 + (x1 - x0) * 0.7)
            split(x0, y0, m, y1, depth + 1)
            split(m, y0, x1, y1, depth + 1)
        else:
            m = rnd.uniform(y0 + (y1 - y0) * 0.3, y0 + (y1 - y0) * 0.7)
            split(x0, y0, x1, m, depth + 1)
            split(x0, m, x1, y1, depth + 1)

    for gx in range(0, W + 200, 460):
        for gy in range(0, H + 120, 400):
            split(gx, gy, gx + 460, gy + 400, 0)
    return im


FLOOR = make_floor()
MAN = C.irasutoya("businessman_question.png", 470)
CAR = C.irasutoya("topview_car.png", 330).rotate(90, expand=True)


def scene_a(t):
    # the floor drifts slowly (seen from above, nothing but roofs and floors joined edge to edge)
    off = min(t, T_B) * 6
    im = FLOOR.crop((int(off), int(off * 0.5), int(off) + W, int(off * 0.5) + H))
    im = Image.blend(im, Image.new("RGB", (W, H), (0, 0, 0)), 0.18)
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_TITLE, 0.5)
    d.rectangle((0, 0, W, 250), fill=(0, 0, 0, int(110 * a)))
    C.text(d, (80, 130), "平屋の東京", 84, alpha=a, anchor="ls", stroke=6)
    b = C.ramp(t, T_FLOOR, 0.5)
    C.text(d, (80, 210), "床を隙間なく敷き詰めた街", 50, fill=C.CORAL, alpha=b, anchor="ls", stroke=6)
    m = C.ramp(t, T_MAN, 0.5)
    if m > 0:
        im.paste(fade(MAN, m), (260, 400 + C.bob(t, amp=6)), fade(MAN, m))
    c = C.ramp(t, T_CAR, 0.5)
    if c > 0:
        im.paste(fade(CAR, c), (1260, 600), fade(CAR, c))
    k = C.ramp(t, T_NOROAD, 0.4)
    if k > 0:
        C.card(d, (840, 330, 1640, 540), k)
        C.text(d, (1240, 418), "道路が 1本もない", 64, alpha=k, anchor="ms")
        C.text(d, (1240, 500), "人も車も 通れない", 50, fill=C.PALE, alpha=C.ramp(t, T_PEOPLE, 0.4), anchor="ms")
    return im, C.credits(CR_IRASUTO)


# ================================================================ scene B: 100 cells, the roads lit
LOT_OPEN = (128, 104, 84)     # chapter 3's colours for the land without a building
OTHER = (78, 138, 104)
CATS = [(30, C.CORAL), (22, C.GREY), (19, OTHER), (29, LOT_OPEN)]
ORDER = [k for k, (n, _) in enumerate(CATS) for _ in range(n)]
GX, GY, CELL, GAP = 170, 110, 72, 6


def scene_b(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_B, 0.4)
    lit = C.ramp(t, T_ROADS, 0.5)
    C.text(d, (GX + 5 * (CELL + GAP) - GAP / 2, GY - 24), "今の23区の土地を 100マスにすると", 44, alpha=a, anchor="ms")
    for i, k in enumerate(ORDER):
        r, c = divmod(i, 10)
        x, y = GX + c * (CELL + GAP), GY + r * (CELL + GAP)
        col = CATS[k][1]
        if k == 1:
            al = 0.35 + 0.65 * lit
            col = tuple(int(g + (255 - g) * 0.35 * lit) for g in col)
        else:
            al = 0.35 - 0.2 * lit
        d.rectangle((x, y, x + CELL, y + CELL), fill=tuple(col) + (int(255 * al * a),))
    C.text(d, (1420, 380), "今の23区の土地", 56, alpha=a, anchor="ms")
    d.rectangle((1130, 470, 1200, 540), fill=C.GREY + (int(255 * lit),))
    C.text(d, (1230, 530), "道路", 64, alpha=lit, anchor="ls")
    C.text(d, (1420, 730), "22 %", 170, alpha=lit, anchor="ms")
    C.text(d, (1420, 810), "2割あまりが道路", 48, fill=C.PALE, alpha=lit, anchor="ms", bold=True)
    return im, C.credits(CR_LAND)


# ================================================================ scene C: 1963, the road in front limits the floor
GROUND = 800
FLOOR_H = 62


def lot(d, x_road, road_w, x_box, box_w, floors, a_road, a_box, label_road, label_box):
    if a_road <= 0:
        return
    # the ground of the lot and the road, in section
    d.rectangle((x_road - 30, GROUND, x_box + box_w + 60, GROUND + 14), fill=(110, 118, 136, int(255 * a_road)))
    d.rectangle((x_road, GROUND - 4, x_road + road_w, GROUND + 14), fill=C.GREY + (int(255 * a_road),))
    # the width of the road, an arrow
    y = GROUND - 40
    d.line((x_road, y, x_road + road_w, y), fill=C.WHITE + (int(255 * a_road),), width=4)
    for xx, s in ((x_road, 1), (x_road + road_w, -1)):
        d.polygon([(xx, y), (xx + 16 * s, y - 10), (xx + 16 * s, y + 10)], fill=C.WHITE + (int(255 * a_road),))
    C.text(d, (x_road + road_w / 2, GROUND + 66), label_road, 46, alpha=a_road, anchor="ms")
    if a_box <= 0:
        return
    hgt = floors * FLOOR_H * out_ease(a_box)
    top = GROUND - hgt
    d.rectangle((x_box, top, x_box + box_w, GROUND), fill=C.CORAL + (235,), outline=(120, 40, 40, 255), width=3)
    k = 1
    while GROUND - k * FLOOR_H > top + 4:
        yy = GROUND - k * FLOOR_H
        d.line((x_box, yy, x_box + box_w, yy), fill=(154, 56, 56, 255), width=3)
        k += 1
    C.text(d, (x_box + box_w / 2, top - 22), label_box, 48, fill=C.CORAL, alpha=min(1, a_box * 2), anchor="ms", stroke=4)


def scene_c(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_C, 0.4)
    C.text(d, (W / 2, 120), "前の道路の幅 と 建物の床の広さ", 60, alpha=a, anchor="ms")
    y = C.ramp(t, T_1963, 0.4)
    if y > 0:
        C.card(d, (150, 170, 1060, 330), y)
        C.text(d, (190, 290), "1963年", 100, alpha=y, anchor="ls")
        C.text(d, (560, 280), "床の広さに 上限", 56, fill=C.CORAL, alpha=C.ramp(t, T_LIMIT, 0.4), anchor="ls")
    s = C.ramp(t, T_STILL, 0.4)
    if s > 0:
        C.card(d, (1120, 170, 1770, 330), s, outline=C.WHITE)
        C.text(d, (1445, 250), "いまも続く", 64, alpha=s, anchor="ms")
        C.text(d, (1445, 308), "建築基準法 第52条", 40, fill=C.PALE, alpha=s, anchor="ms", bold=True)
    r = C.ramp(t, T_NARROW, 0.4)
    C.text(d, (W / 2, 410), "道路の幅 x 0.6", 48, fill=C.PALE, alpha=r, anchor="ms", bold=True)
    w = C.ramp(t, T_ROADS2, 0.5)       # both roads from 「道路の幅は」; the boxes rise when the narration says so
    lot(d, 170, 90, 400, 380, 2, w, C.ramp(t, T_SMALL, 1.0), "狭い道路", "小さな床")
    lot(d, 1010, 300, 1370, 380, 5, w, C.ramp(t, T_BIG, 1.2), "広い道路", "大きな床")
    return im, C.credits(CR_LAW)


# ================================================================ the map (the same block in ch04 and ch05)
SHIFT = 30        # the map sits 30 px higher so that the 37 km circle clears the subtitles; the credit bar covers the gap
R_ANGLE = math.radians(-60)       # the radius line points down-right, over Tokyo Bay and Boso (no town labels there)


class Map:
    def __init__(self):
        self.k = C.KantoMap()
        base = self.k.base()
        self.k.draw_wards(base, 1.0)
        img = Image.new("RGBA", (W, H), (16, 16, 20, 255))
        img.alpha_composite(base, (0, 0), (0, SHIFT))
        self.base = img.convert("RGB")
        self.cx, self.cy = self.k.cx, self.k.cy - SHIFT

    def xy(self, place):
        p = C.PLACES[place]
        x, y = self.k.xy(p["lon"], p["lat"])
        return x, y - SHIFT

    def px(self, r_km):
        return self.k.km(r_km)

    def zoom(self, im, z):
        if z <= 1.0001:
            return im
        cw, chh = W / z, H / z
        x0 = min(max(self.cx - cw / 2, 0), W - cw)
        y0 = min(max(self.cy - chh / 2, 0), H - chh)
        return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + chh))).resize((W, H), Image.BILINEAR)

    def disc(self, d, r_km, a=1.0):
        r = self.px(r_km)
        d.ellipse((self.cx - r, self.cy - r, self.cx + r, self.cy + r), fill=C.CORAL + (int(255 * 0.30 * a),))

    def ring(self, d, r_km, width=7, a=1.0):
        r = self.px(r_km)
        A = int(255 * a)
        for w_, c in ((width + 5, (0, 0, 0, A // 3)), (width, C.CYAN + (A,))):
            d.ellipse((self.cx - r, self.cy - r, self.cx + r, self.cy + r), outline=c, width=w_)

    def radius(self, d, r_km, label, a=1.0, label_a=None):
        """The radius line from the palace, and the label 平屋の東京 半径 N km at its end."""
        if a <= 0.01:
            return
        r = self.px(r_km)
        ex, ey = self.cx + r * math.cos(R_ANGLE), self.cy - r * math.sin(R_ANGLE)
        d.line((self.cx, self.cy, ex, ey), fill=(0, 0, 0, int(90 * a)), width=9)
        d.line((self.cx, self.cy, ex, ey), fill=C.CYAN + (int(255 * a),), width=5)
        la = a if label_a is None else label_a
        C.text(d, (ex + 22, ey + 6), label, 50, fill=C.CYAN, alpha=la, anchor="lm", stroke=7)

    def rings_spill(self, d, t, t0, a=1.0):
        """The opening's spilling rings: from the wards' edge outwards, never stopping (no answer)."""
        if t < t0 or a <= 0.01:
            return
        speed, gap, r0 = 6.0, 9.0, 13.0
        s = (t - t0) * speed
        for j in range(12):
            km = r0 + s - j * gap
            if km < r0 or km > 95:
                continue
            r = km * self.k.px_km
            al = int(245 * a * min(1, (km - r0) / 3) * max(0, 1 - (km - r0) / 70))
            for w_, c in ((12, (0, 0, 0, al // 3)), (7, C.CYAN + (al,))):
                d.ellipse((self.cx - r, self.cy - r, self.cx + r, self.cy + r), outline=c, width=w_)

    def label(self, d, place, s, colour, a, side="above", size=42, scale=1.0, lift=0.0, dot=True):
        if a <= 0.01:
            return
        x, y = self.xy(place)
        if dot:
            r = 11 * scale
            d.ellipse((x - r - 4, y - r - 4, x + r + 4, y + r + 4), fill=(0, 0, 0, int(200 * a)))
            d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(colour[:3]) + (int(255 * a),))
        sz = int(round(size * scale))
        if side == "above":
            C.text(d, (x, y - 26 - lift), s, sz, fill=colour, anchor="ms", alpha=a, stroke=6)
        elif side == "below":
            C.text(d, (x, y + 30 + sz * 0.8 - lift), s, sz, fill=colour, anchor="ms", alpha=a, stroke=6)
        elif side == "left":
            C.text(d, (x - 24, y - lift), s, sz, fill=colour, anchor="rm", alpha=a, stroke=6)
        else:
            C.text(d, (x + 24, y - lift), s, sz, fill=colour, anchor="lm", alpha=a, stroke=6)


def mix(c0, c1, u):
    return tuple(int(a + (b - a) * u) for a, b in zip(c0[:3], c1[:3]))


def draw_labels(m, d, t, timeline):
    """timeline: {place: [(t, text, colour, side, alpha, pop)]}. Each change crossfades in 0.35 s; the first one
    rises into place like the opening's 「？」. pop: the label swells once (only what the narration points at)."""
    for place, states in timeline.items():
        i = -1
        for k, st in enumerate(states):
            if t >= st[0]:
                i = k
        if i < 0:
            continue
        ts, s, col, side, al, pop = states[i]
        u = C.ramp(t, ts, 0.35)
        sc = 1 + 0.18 * bump(t, ts, 0.5) if pop else 1.0
        size = 46 if s.endswith("？") else 42
        if i == 0:
            m.label(d, place, s, col, al * u, side, size, sc, lift=14 * (1 - u))
            continue
        ps, pcol, pside, pal = states[i - 1][1:5]
        if u < 1:
            psize = 46 if ps.endswith("？") else 42
            m.label(d, place, ps, pcol, pal * (1 - u), pside, psize, 1.0, dot=False)
        # the dot changes colour in place; the text crossfades
        if u >= 1:
            m.label(d, place, s, col, al, side, size, sc)
        else:
            x, y = m.xy(place)
            cc = mix(pcol, col, u)
            aa = pal + (al - pal) * u
            d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=(0, 0, 0, int(200 * aa)))
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=cc + (int(255 * aa),))
            m.label(d, place, s, col, al * u, side, size, sc, dot=False)


# ---------------------------------------------------------------- the map's state in chapter 4
MAP = Map()
STAG = 0.22
LABELS = {
    "さいたま市役所": [(T_Q, "さいたま？", C.YELLOW, "above", 1.0, False),
                    (T_SAITAMA, "さいたま市役所 内側", C.YELLOW, "above", 1.0, True)],
    "八王子市役所": [(T_Q + STAG, "八王子？", C.YELLOW, "above", 1.0, False),
                  (T_HACHI, "八王子市役所 まだ", C.GREY, "left", 1.0, True)],
    "横浜市役所 (関内)": [(T_Q + 2 * STAG, "横浜？", C.YELLOW, "above", 1.0, False),
                     (T_YOKO, "横浜の関内", C.YELLOW, "below", 1.0, True)],
    "千葉市役所": [(T_Q + 3 * STAG, "千葉？", C.YELLOW, "above", 1.0, False),
                (T_MAKU, "千葉？", C.YELLOW, "below", 1.0, False),      # makes room for 千葉の幕張 above
                (T_CHIBA, "千葉市役所 まだ", C.GREY, "below", 1.0, True)],
    "所沢市役所": [(T_TOKORO, "所沢", C.YELLOW, "above", 1.0, True)],
    "柏市役所": [(T_KASHIWA, "柏", C.YELLOW, "above", 1.0, True)],
    "幕張 (千葉市美浜区)": [(T_MAKU, "千葉の幕張", C.YELLOW, "above", 1.0, True)],
}
R2 = C.LAYOUTS[1][2]          # 28.3 km (PLATEAU floor)


def r_now(t):
    return 13.0 + (R2 - 13.0) * out_ease((t - T_REV) / 1.5)


def scene_d(t):
    im = MAP.base.copy()
    d = ImageDraw.Draw(im, "RGBA")
    # the opening's rings while the question is asked; they fade just before the answer
    ra = C.ramp(t, T_RINGS, 0.6) * (1 - C.ramp(t, T_REV - 0.7, 0.5))
    MAP.rings_spill(d, t, T_RINGS, ra)
    if t >= T_REV:
        r = r_now(t)
        a = C.ramp(t, T_REV, 0.25)
        MAP.disc(d, r, a)
        # one brighter beat of the edge at 「ほぼ同時に」: the four towns share it
        MAP.ring(d, r, 7 + int(4 * bump(t, T_SAME, 0.8)), a)
        MAP.radius(d, r, "平屋の東京 半径28 km", C.ramp(t, T_REV + 1.6, 0.6))
    z = 1.3 - 0.3 * C.ease((t - T_D) / max(0.1, T_Q - T_D))
    im = MAP.zoom(im, z)
    d = ImageDraw.Draw(im, "RGBA")
    draw_labels(MAP, d, t, LABELS)
    # cards top left, over the mountains (nothing named there)
    a = C.ramp(t, T_AREA, 0.6) * (1 - C.ramp(t, T_AREA_OUT, 0.4))
    if a > 0:
        C.card(d, (48, 48, 640, 380), a)
        C.text(d, (84, 112), "平屋の東京の広さ", 42, fill=C.PALE, alpha=a, anchor="ls", bold=True)
        C.text(d, (84, 236), "2,265 km²", 112, fill=C.CYAN, alpha=a, anchor="ls")
        C.text(d, (84, 302), "今の23区の 3.6 倍", 46, alpha=a * C.ramp(t, T_X36, 0.4), anchor="ls")
        C.text(d, (84, 356), "東京都の全体と ほぼ同じ", 42, alpha=a * C.ramp(t, T_TOKYO, 0.4), anchor="ls")
    b = C.ramp(t, T_SURVEY, 0.5) * (1 - C.ramp(t, T_SURVEY_OUT, 0.4))
    if b > 0:
        C.card(d, (48, 48, 640, 380), b)
        C.text(d, (84, 112), "東京都の調査の床で計算すると", 38, fill=C.PALE, alpha=b, anchor="ls", bold=True)
        C.text(d, (84, 176), "平屋の東京", 48, alpha=b, anchor="ls")
        C.text(d, (84, 290), "半径 29 km", 104, fill=C.CYAN, alpha=b, anchor="ls")
        C.text(d, (84, 354), "差は 1 km ほど", 46, alpha=b * C.ramp(t, T_DIFF, 0.4), anchor="ls")
    if t >= T_TAG:
        C.layout_tag(d, 2, C.ramp(t, T_TAG, 0.4))
    return im, (CR_MAP if t >= T_TAG else CR_MAP0)


# ================================================================ frame
def frame(t):
    if t < T_B:
        im, cr = scene_a(t)
    elif t < T_C:
        im, cr = scene_b(t)
    elif t < T_D:
        im, cr = scene_c(t)
    else:
        im, cr = scene_d(t)
        if t < T_D + 0.6:                                     # cross-fade from the diagram into the map
            prev, _ = scene_c(t)
            im = Image.blend(prev, im, C.ease((t - T_D) / 0.6))
    d = ImageDraw.Draw(im, "RGBA")
    C.subtitles(d, t, ch)
    C.credit_bar(d, cr)
    return im


if __name__ == "__main__":
    if "--stills" in sys.argv:
        step = float(sys.argv[sys.argv.index("--stills") + 1])
        print(C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=step))
    elif "--at" in sys.argv:
        for s in sys.argv[sys.argv.index("--at") + 1:]:
            frame(float(s)).convert("RGB").save(HERE / "out" / f"at_{s}.jpg", quality=88)
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch04.mp4"))
