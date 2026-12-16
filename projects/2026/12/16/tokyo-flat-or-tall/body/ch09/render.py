"""Chapter 9 「何階建ての東京になるか」: the 4,922 km² of floor for everyone in Japan, built in the 23 wards.
No tower (STYLE.md): storeys are shown as a wide street cross-section (amber boxes, a darker back row behind) and
number cards. Pink = people (density), white = things compared with (the Yamanote ring, Mori JP Tower), grey = others.

Scenes
  A  0.0-7.0    section: today's low 23-ward street (amber boxes on their plots); card 「日本人全員の家の床 4,922 km²」
  B  7.0-21.7   section: the same plots rebuilt to 26 storeys (card 26階建て); then the roads and parks vanish and
                the boxes spread wall to wall at 8 storeys (floor kept; card 8階建て)
  C  21.7-33.4  chart from 0: マニラ市 7.4万, 23区に日本人全員 19.1万 per km²; 「2.6倍」
  D  33.4-39.4  oblique aerial still (yamanote): the ring redrawn in white, its inside filling pink (everyone moves in)
  E  39.4-62.1  section, inside the Yamanote line: grows to 263 storeys while the camera pulls back (the section
                stays wide, a district not a tower; motion stops on 263); then wall to wall, 80 storeys; Mori JP Tower
                (64 storeys) as a white outline at the same storey scale, below the top of the wall
  F  62.1-69.6  the still again, inside pink; card 「1 km² あたり およそ195万人」
  G  69.6-79.7  photo: Kowloon Walled City, 1991 (Roger Price, CC BY 2.0); card 「およそ127万人」
  H  79.7-end   chart from 0: 九龍城砦 127万, 山手線の内側に日本人全員 195万; 「1.5倍」; the caveat card once

  python render.py            -> candidates/ch09.mp4
  python render.py --stills 2 -> out/stills.jpg
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

ch = C.Chapter(9)
W, H = C.W, C.H
AMBER, PINK, WHITE, GREY, PALE = C.AMBER, C.PINK, C.WHITE, C.GREY, C.PALE
PHOTOS = C.REPO / "tmp" / ".cache" / "tokyo-flat-or-tall" / "photos"
DIM = (70, 80, 100)


def shade(c, k):
    return tuple(int(v * k) for v in c[:3])


AMBER_LINE = shade(AMBER, 0.72)      # storey lines inside a box
AMBER_BACK = shade(AMBER, 0.50)      # the back row of the street (the same buildings, behind)
AMBER_BACK_LINE = shade(AMBER, 0.38)

# ---------------------------------------------------------------- numbers (trial/out/scenarios.json, script.md)
ST_23_FOOT = 26.4      # on today's footprints
ST_23_ALL = 7.8        # all the land of the 23 wards
ST_Y_304 = 262.8       # inside the Yamanote line, 30.4 % covered
ST_Y_ALL = 79.9        # inside the Yamanote line, all covered
MORI = 64              # Azabudai Hills Mori JP Tower, storeys

# ---------------------------------------------------------------- timing
def at_exact(i, kana):
    """ch.at, but the accent phrase must equal kana (line 1 has ニジュウサンクノ before ニジュウ)."""
    for k, t in ch.phrases[i]:
        if k == kana:
            return ch.lines[i]["start"] + t
    raise KeyError(kana)


T_B = (ch.end(0) + ch.at(1)) / 2
T_4922 = ch.at(0, "ヨンセン")
T_FOOT = ch.at(1, "シキチニ")
T_GROW_B0, T_GROW_B1 = ch.at(1, "ゼンブノ"), at_exact(1, "ニジュウ")
T_26 = at_exact(1, "ニジュウ")
T_LINE2 = ch.at(2)
T_ROADS = ch.at(2, "ドオロモ")
T_SPREAD_B0, T_SPREAD_B1 = ch.at(2, "ゼンブ"), ch.at(2, "ハッカイダテデ") - 0.1
T_8 = ch.at(2, "ハッカイダテデ")
T_C = (ch.end(2) + ch.at(3)) / 2
T_19 = ch.at(3, "ジュウ")
T_MANILA = ch.at(3, "マニラシノ")
T_26X = ch.at(3, "ニイテン")
T_D = (ch.end(3) + ch.at(4)) / 2
T_RING = ch.at(4, "ヤマノテセンノ")
T_FILL = ch.at(4, "ニホンジン")
T_E = (ch.end(4) + ch.at(5)) / 2
T_KEEP = ch.at(5, "ドオロト")
T_GROW_E0, T_GROW_E1 = ch.at(5, "ヤマノテセンノ"), ch.at(5, "ニヒャク")
T_263 = ch.at(5, "ニヒャク")
T_ALL = ch.at(5, "トチオ")
T_SPREAD_E0, T_SPREAD_E1 = ch.at(5, "ゼンブ"), ch.at(5, "ハチジュッカイダテデス") - 0.1
T_80 = ch.at(5, "ハチジュッカイダテデス")
T_MORI = ch.at(6, "アザブダイヒルズモリ")
T_64 = ch.at(6, "ロクジュウ")
T_FILLED = ch.at(6, "ソレヨリモ")
T_F = (ch.end(6) + ch.at(7)) / 2
T_195 = ch.at(7, "ヒャク")
T_G = (ch.end(7) + ch.at(8)) / 2
T_HK = ch.at(8, "ホンコンノ")
T_127 = ch.at(8, "ヒャク")
T_H = (ch.end(8) + ch.at(9)) / 2
T_YBAR = ch.at(9, "ヤマノテセンノ")
T_15 = ch.at(9, "イッテン")
T_NOTE = ch.at(10, "タダシ")

# ---------------------------------------------------------------- credits
CR_FLOOR = "人口と1人あたりの床: 総務省統計局"
CR_PH = "マニラ市: フィリピン統計庁 (2020年国勢調査)"
CR_KWC = "九龍城砦の人口と広さ: 1987年の香港政府の調査 (二次資料による)"
CR_MORI = "森JPタワーの階数: 森ビル"
CR_PHOTO = "写真: Roger Price / Wikimedia Commons (CC BY 2.0)、切り抜き"

# ---------------------------------------------------------------- the street (metres along the section)
GROUND = 880          # px, the ground line
TOP = 340             # px, the highest a box may reach (cards live above)
SPAN = GROUND - TOP


def make_street(seed, pitch, coverage, today, x0=-6000, x1=6000):
    """Plots along the street: (plot0, plot1, b0, b1, today's storeys). The building covers `coverage` of its plot."""
    rng = random.Random(seed)
    out, x = [], x0
    while x < x1:
        p = rng.uniform(*pitch)
        bw = p * coverage
        off = rng.uniform(0.15, 0.85) * (p - bw)
        out.append((x, x + p, x + off, x + off + bw, rng.choice(today)))
        x += p
    return out


STREET_23 = make_street(3, (50, 72), ST_23_ALL / ST_23_FOOT, [1, 2, 2, 2, 3, 3, 3, 4])
BACK_23 = make_street(4, (50, 72), ST_23_ALL / ST_23_FOOT, [1, 2, 2, 3, 3, 4])
STREET_Y = make_street(5, (95, 150), ST_Y_ALL / ST_Y_304, [3, 4, 5, 6, 8, 10])
BACK_Y = make_street(6, (95, 150), ST_Y_ALL / ST_Y_304, [3, 4, 5, 7, 9])


def box_state(pl, grow, tall, spread, wall):
    """x0, x1 (m) and storeys of one plot's building: grow from today's to `tall` on its footprint, then spread to
    the whole plot keeping its floor, ending at `wall` storeys."""
    p0, p1, b0, b1, today = pl
    h = today + (tall - today) * grow
    x0 = b0 + (p0 - b0) * spread
    x1 = b1 + (p1 - b1) * spread
    if spread > 0:
        h = tall * (b1 - b0) / (x1 - x0)
        h *= 1 + (wall / (tall * (b1 - b0) / (p1 - p0)) - 1) * spread
    return x0, x1, h


def draw_street(d, front, back, grow, tall, spread, wall, s, hx, labels=0.0):
    """The section: ground, the back row (darker), the front row; s px per storey, hx px per metre."""
    d.rectangle((0, GROUND, W, GROUND + 62), fill=(28, 32, 44))
    d.line((0, GROUND, W, GROUND), fill=(90, 98, 116), width=3)
    for row, fill, line in ((back, AMBER_BACK, AMBER_BACK_LINE), (front, AMBER, AMBER_LINE)):
        for pl in row:
            x0, x1, h = box_state(pl, grow, tall, spread, wall)
            X0, X1 = W / 2 + x0 * hx, W / 2 + x1 * hx
            if X1 < -10 or X0 > W + 10:
                continue
            Y = GROUND - h * s
            d.rectangle((X0, Y, X1, GROUND), fill=fill)
            if s >= 6:
                k = 1
                while k < h:
                    yy = GROUND - k * s
                    d.line((X0, yy, X1, yy), fill=line, width=1 if s < 14 else 2)
                    k += 1
            if row is front and X1 - X0 > 6:
                d.line((X1, Y, X1, GROUND), fill=line, width=2)
    if labels > 0.01:                      # what fills the gaps today: roads, gardens, parks (grey, under the ground)
        names = ["道路", "庭", "公園", "道路", "庭", "道路", "公園"]
        k = 0
        for a, b in zip(front, front[1:]):
            g0, g1 = W / 2 + a[3] * hx, W / 2 + b[2] * hx
            if g1 - g0 > 110 and 40 < (g0 + g1) / 2 < W - 40:
                C.text(d, ((g0 + g1) / 2, GROUND + 48), names[k % len(names)], 40, fill=GREY, anchor="ms",
                       alpha=labels)
                k += 1


def caption(d, rows, alpha=1.0):
    """Top left: what this section is (white)."""
    if alpha <= 0.01:
        return
    C.card(d, (60, 60, 1080, 60 + 40 + 62 * len(rows)), alpha)
    for k, (s, c) in enumerate(rows):
        C.text(d, (96, 136 + 62 * k), s, 48, fill=c, anchor="ls", alpha=alpha)


def number_card(d, s, colour, alpha=1.0, pop=1.0, box=(1180, 60, 1860, 290)):
    if alpha <= 0.01:
        return
    C.card(d, box, alpha)
    size = int(140 * (0.9 + 0.1 * pop))
    C.text(d, ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2 + 50), s, size, fill=colour, anchor="ms", alpha=alpha)


def pop(t, t0):
    """1 at rest; a short overshoot just after t0 (only for the number that is being said)."""
    u = (t - t0) / 0.35
    if u < 0 or u > 1:
        return 1.0
    return 1 + 0.6 * np.sin(np.pi * u)


# ---------------------------------------------------------------- scenes A and B: a 23-ward street
S_B = SPAN / ST_23_FOOT        # px per storey with 26 storeys filling the space
HX_B = 4.4                     # px per metre


def scene_street_23(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    grow = C.ease((t - T_GROW_B0) / (T_GROW_B1 - T_GROW_B0))
    spread = C.ease((t - T_SPREAD_B0) / (T_SPREAD_B1 - T_SPREAD_B0))
    labels = C.ramp(t, T_FOOT) * (1 - min(1.0, spread * 1.6))
    draw_street(d, STREET_23, BACK_23, grow, ST_23_FOOT, spread, ST_23_ALL, S_B, HX_B, labels)
    # footprints marked under the boxes while the voice says 「建物の敷地」
    if T_FOOT <= t < T_SPREAD_B0:
        a = C.ramp(t, T_FOOT) * (1 - C.ramp(t, T_GROW_B1 + 0.6, 0.6))
        for pl in STREET_23:
            X0, X1 = W / 2 + pl[2] * HX_B, W / 2 + pl[3] * HX_B
            if X1 > 0 and X0 < W:
                d.rectangle((X0, GROUND + 4, X1, GROUND + 14), fill=AMBER + (int(255 * a),))
    if t < T_B:
        caption(d, [("今の23区の街の断面", WHITE)], C.ramp(t, 0.2))
        a = C.ramp(t, T_4922 - 0.2)
        C.card(d, (1060, 60, 1860, 290), a)
        C.text(d, (1460, 128), "日本人全員の家の床", 46, anchor="ms", alpha=a)
        C.text(d, (1460, 250), "4,922 km²", 110, fill=AMBER, anchor="ms", alpha=a)
    elif t < T_LINE2:
        caption(d, [("23区の建物", WHITE), ("今の敷地のまま建て直すと", WHITE)])
        number_card(d, "26階建て", AMBER, C.ramp(t, T_26 - 0.1, 0.25), pop(t, T_26))
    else:
        caption(d, [("23区の建物", WHITE), ("道路も公園も無しに全部覆うと", WHITE)])
        number_card(d, "26階建て", GREY, 1 - C.ramp(t, T_SPREAD_B0, 0.4))
        number_card(d, "8階建て", AMBER, C.ramp(t, T_8 - 0.1, 0.25), pop(t, T_8))
    return im, C.credits(C.CREDIT_PLATEAU, CR_FLOOR)


# ---------------------------------------------------------------- scene C: the first density chart
def chart_title(d, s, alpha=1.0):
    C.text(d, (120, 200), s, 56, alpha=alpha)


def scene_chart_23(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    chart_title(d, "1 km² あたりの人", C.ramp(t, T_C))
    x, y, w = 100, 360, 1720
    g23 = C.ease((t - T_19 + 0.2) / 0.8)
    gm = C.ease((t - T_MANILA + 0.1) / 0.8)
    kw = dict(row_h=150, size=48, fmt="{:.1f}万人", label_w=520)
    C.hbars(d, x, y, w, [("23区に日本人全員", 19.09, PINK)], 20.0, alpha=C.ramp(t, T_C + 0.2), grow=g23, **kw)
    C.hbars(d, x, y + 170, w, [("マニラ市", 7.39, GREY)], 20.0, alpha=C.ramp(t, T_MANILA - 0.2), grow=gm, **kw)
    d.line((x + 520, y - 10, x + 520, y + 330), fill=(120, 130, 150), width=3)        # the axis at 0
    C.text(d, (x + 520, y + 372), "0", 36, fill=PALE, anchor="ms", alpha=C.ramp(t, T_C + 0.2))
    a = C.ramp(t, T_26X - 0.1, 0.25)
    if a > 0.01:
        C.text(d, (1820, 800), "23区に日本人全員は マニラ市の 2.6倍", 60, fill=PINK, anchor="rs", alpha=a)
    return im, C.credits(CR_FLOOR, CR_PH)


# ---------------------------------------------------------------- scenes D and F: the Yamanote still
def build_ring_stills():
    """still("yamanote") with the packaging's magenta ring redrawn in white, and its inside as a mask."""
    base = C.still("yamanote").convert("RGB")
    ring = np.asarray(C.still("yamanote-ring").convert("RGB")).astype(int)
    mag = (ring[..., 0] > 170) & (ring[..., 1] < 130) & (ring[..., 2] > 170)
    m = Image.fromarray((mag * 255).astype(np.uint8))
    filled = m.copy()
    ImageDraw.floodfill(filled, (5, 5), 128)
    inside = Image.fromarray(((np.asarray(filled) == 0) * 255).astype(np.uint8))
    edge = m.filter(ImageFilter.MaxFilter(5))
    white = Image.new("RGB", (W, H), WHITE)
    dark = Image.new("RGB", (W, H), (0, 0, 0))
    outline = base.copy()
    outline.paste(dark, mask=edge.filter(ImageFilter.MaxFilter(5)).point(lambda p: 110 if p else 0))
    outline.paste(white, mask=edge)
    pink = Image.new("RGB", (W, H), PINK)
    filled_img = outline.copy()
    filled_img.paste(pink, mask=inside.point(lambda p: 120 if p else 0))
    filled_img.paste(white, mask=edge)
    # where the ring is, for the label
    ys, xs = np.nonzero(mag)
    return base, outline, filled_img, (int(xs.mean()), int(ys.min()))


def scene_still(t):
    a_ring = C.ramp(t, T_RING - 0.2, 0.5)
    a_fill = C.ramp(t, T_FILL, 1.0) if t < T_E else 1.0
    if a_fill > 0.99:
        img = STILL_FILL
    elif a_fill > 0.01:
        img = Image.blend(STILL_RING, STILL_FILL, a_fill)
    elif a_ring > 0.99:
        img = STILL_RING
    else:
        img = Image.blend(STILL_BASE, STILL_RING, a_ring)
    z = (1.0, 1.10) if t < T_E else (1.10, 1.18)
    t0, t1 = (T_D, T_E) if t < T_E else (T_F, T_G)
    fx, fy = RING_TOP[0] / W, 0.5
    im = C.push(img.convert("RGBA"), t, t0, t1, zoom=z, focus=(fx, fy)).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    if t < T_E:
        a = C.ramp(t, T_RING)
        C.card(d, (60, 60, 760, 172), a)
        C.text(d, (96, 136), "山手線の内側", 56, fill=WHITE, anchor="ls", alpha=a)
        a2 = C.ramp(t, T_FILL)
        if a2 > 0.01:
            C.card(d, (60, 190, 1000, 302), a2)
            C.text(d, (96, 266), "日本人全員 1.2億人が入る", 52, fill=PINK, anchor="ls", alpha=a2)
    else:
        C.card(d, (60, 60, 760, 172))
        C.text(d, (96, 136), "山手線の内側", 56, fill=WHITE, anchor="ls")
        a = C.ramp(t, T_195 - 0.1, 0.25)
        if a > 0.01:
            C.card(d, (420, 300, 1500, 620), a)
            C.text(d, (960, 390), "1 km² あたり およそ", 56, anchor="ms", alpha=a)
            sz = int(150 * (0.9 + 0.1 * pop(t, T_195)))
            C.text(d, (960, 570), "195万人", sz, fill=PINK, anchor="ms", alpha=a)
    return im, C.credits(C.CREDIT_GSI, CR_FLOOR)


# ---------------------------------------------------------------- scene E: inside the Yamanote line
HX_E0 = 2.9


def scene_street_y(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    grow = C.ease((t - T_GROW_E0) / (T_GROW_E1 - T_GROW_E0))
    spread = C.ease((t - T_SPREAD_E0) / (T_SPREAD_E1 - T_SPREAD_E0))
    tallest = max(box_state(pl, grow, ST_Y_304, spread, ST_Y_ALL)[2] for pl in STREET_Y if abs(pl[0]) < 2000)
    s = min(S_B, SPAN / tallest)             # the camera pulls back as the boxes grow, so the section fits
    hx = HX_E0 * (s / S_B) ** 0.35           # and widens less than it shrinks: many blocks across, a district
    labels = C.ramp(t, T_KEEP) * (1 - C.ramp(t, T_GROW_E0, 0.8))
    draw_street(d, STREET_Y, BACK_Y, grow, ST_Y_304, spread, ST_Y_ALL, s, hx, labels)
    # Mori JP Tower, 64 storeys at the same storey scale, a white outline in front of the wall
    a = C.ramp(t, T_MORI - 0.2, 0.5)
    if a > 0.01:
        mx0, mx1 = 1380, 1540
        my = GROUND - MORI * s
        d.rectangle((mx0 - 3, my - 3, mx1 + 3, GROUND), outline=(0, 0, 0, int(160 * a)), width=11)
        d.rectangle((mx0, my, mx1, GROUND), fill=WHITE + (int(90 * a),), outline=WHITE + (int(255 * a),), width=8)
        C.text(d, ((mx0 + mx1) / 2, my - 20), "森JPタワー", 44, anchor="ms", alpha=a, stroke=6)
        a64 = C.ramp(t, T_64 - 0.1, 0.25)
        C.text(d, ((mx0 + mx1) / 2, my + 70), "64階", 56, anchor="ms", alpha=a64, stroke=6)
    if t < T_ALL:
        caption(d, [("山手線の内側の建物", WHITE), ("道路と庭を今の割合で残すと", WHITE)], C.ramp(t, T_E))
        number_card(d, "263階建て", AMBER, C.ramp(t, T_263 - 0.1, 0.25), pop(t, T_263))
    elif t < T_MORI - 0.2:
        caption(d, [("山手線の内側の建物", WHITE), ("土地を全部建物で覆うと", WHITE)])
        number_card(d, "263階建て", GREY, 1 - C.ramp(t, T_SPREAD_E0, 0.4))
        number_card(d, "80階建て", AMBER, C.ramp(t, T_80 - 0.1, 0.25), pop(t, T_80))
    else:
        a = C.ramp(t, T_MORI - 0.2, 0.4)
        caption(d, [("日本一高いビル", WHITE), ("麻布台ヒルズ森JPタワー 64階建て", WHITE)], a)
        number_card(d, "80階建て", AMBER)
        a2 = C.ramp(t, T_FILLED, 0.5)
        if a2 > 0.01:                     # the wall's height, measured beside it
            wy = GROUND - ST_Y_ALL * s
            d.line((70, wy, 70, GROUND), fill=WHITE + (int(255 * a2),), width=4)
            for yy in (wy, GROUND):
                d.line((56, yy, 84, yy), fill=WHITE + (int(255 * a2),), width=4)
            C.text(d, (100, wy + 70), "80階", 56, fill=AMBER, anchor="ls", alpha=a2, stroke=6)
    return im, C.credits(C.CREDIT_PLATEAU, CR_FLOOR, CR_MORI)


# ---------------------------------------------------------------- scene G: Kowloon Walled City
def scene_kowloon(t):
    im = C.photo_frame(KWC, t, T_G, T_H, zoom=(1.42, 1.52), focus=(0.36, 0.0)).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_HK - 0.2)
    if a > 0.01:
        C.card(d, (60, 440, 800, 570), a)
        C.text(d, (90, 525), "香港の九龍城砦 (1991年)", 50, anchor="ls", alpha=a)
    a2 = C.ramp(t, T_127 - 0.1, 0.25)
    if a2 > 0.01:
        C.card(d, (60, 590, 800, 820), a2)
        C.text(d, (430, 655), "1 km² あたり およそ", 48, anchor="ms", alpha=a2)
        sz = int(130 * (0.9 + 0.1 * pop(t, T_127)))
        C.text(d, (430, 795), "127万人", sz, fill=PINK, anchor="ms", alpha=a2)
    return im, C.credits(CR_PHOTO, CR_KWC)


# ---------------------------------------------------------------- scene H: the second chart, and the caveat
def scene_chart_y(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    note = C.ramp(t, T_NOTE - 0.1, 0.4)
    chart_title(d, "1 km² あたりの人", C.ramp(t, T_H) * (1 - note))
    x, y, w = 100, 360, 1720
    kw = dict(row_h=150, size=48, fmt="{:.0f}万人", label_w=640)
    gk = C.ease((t - T_H) / 0.8)
    gy = C.ease((t - T_YBAR) / 1.0)
    C.hbars(d, x, y, w, [("九龍城砦", 127, GREY)], 200, alpha=C.ramp(t, T_H), grow=gk, **kw)
    C.hbars(d, x, y + 170, w, [("山手線の内側に日本人全員", 195, PINK)], 200, alpha=C.ramp(t, T_YBAR - 0.2),
            grow=gy, **kw)
    d.line((x + 640, y - 10, x + 640, y + 330), fill=(120, 130, 150), width=3)
    C.text(d, (x + 640, y + 372), "0", 36, fill=PALE, anchor="ms", alpha=C.ramp(t, T_H))
    a = C.ramp(t, T_15 - 0.1, 0.25)
    if a > 0.01:
        C.text(d, (1820, 800), "山手線の内側は 九龍城砦の 1.5倍", 60, fill=PINK, anchor="rs", alpha=a)
    if note > 0.01:                      # the caveat, once, while the voice says it
        C.card(d, (100, 60, 1820, 300), note)
        C.text(d, (960, 150), "九龍城砦の人口と広さは 資料によって幅がある", 52, anchor="ms", alpha=note)
        C.text(d, (960, 246), "ここでは 1987年の香港政府の調査とされる数字", 52, fill=PALE, anchor="ms", alpha=note)
    return im, C.credits(CR_KWC, CR_FLOOR)


# ---------------------------------------------------------------- the chapter
BG = C.dark_bg().convert("RGB")
STILL_BASE, STILL_RING, STILL_FILL, RING_TOP = build_ring_stills()
KWC = Image.open(PHOTOS / "kwc-1991-roger-price.jpg").convert("RGB")


def frame(t):
    if t < T_C:
        im, cr = scene_street_23(t)
    elif t < T_D:
        im, cr = scene_chart_23(t)
    elif t < T_E:
        im, cr = scene_still(t)
    elif t < T_F:
        im, cr = scene_street_y(t)
    elif t < T_G:
        im, cr = scene_still(t)
    elif t < T_H:
        im, cr = scene_kowloon(t)
    else:
        im, cr = scene_chart_y(t)
    d = ImageDraw.Draw(im, "RGBA")
    C.subtitles(d, t, ch)
    C.credit_bar(d, cr)
    return im


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--stills":
        print(C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=float(sys.argv[2])))
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch09.mp4"))
