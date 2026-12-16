"""Chapter 8 「逆に、日本人全員を23区へ」: the start of the reverse anomaly. How much floor one person needs to live
(91 m2 a home, 2.2 people, 41 m2 each), Tokyo's homes the smallest of all prefectures, 120 million x 41 m2 = 4,922 km2
of floor = 7 times all of today's 23-ward floor; National Geographic's 7 billion standing in Los Angeles (43 cm square
each), all Japanese standing on 23 km2, but living needs more than 200 times the room standing needs.
No corner tag. Pink = people and per-person numbers, amber = floor, white = things compared with, grey = others.
Nothing stacks upward (the tower is the 12-17 episode): floor is shown as slabs side by side and rooms from above.

Scenes
  A  0.0-8.7    map: Japan's shape (pink) shrinks from the whole country onto the 23 wards of the Kanto map
  B  8.7-32.7   diagram + irasutoya: one person and 「？」, then a home's floor (91 m2) with 2 adults and a child,
                「2.2人」, split into one person's 41 m2
  C  32.7-45.4  chart from 0: floor of a home, 東京都 64.02 (smallest) and 富山県 140.01 (largest), 全国 90.86 as a line,
                half of Toyama marked
  D  45.4-61.1  cards + diagram: 1億2千万人 x 41 m2 = 4,922 km2, then seven 689 km2 slabs side by side (and 0.15 more)
  E  61.1-77.4  diagram: 世界の全人口 and Los Angeles, National Geographic 2011, 70億人 standing shoulder to shoulder
  F  77.4-89.5  diagram: one person seen from above on 43 cm square; then all Japanese on 23 km2 inside Setagaya's shape
  G  89.5-end   diagram: the 43 cm square and a 41 m2 room at the same scale, 216 squares, 「200倍以上」

  python render.py             -> candidates/ch08.mp4
  python render.py --stills 2  -> out/stills.jpg
  python render.py --outline   -> rebuild the cached outlines (needs duckdb and shapely; run under the resource limits)
"""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

W, H = C.W, C.H
CACHE = C.REPO / "tmp" / ".cache" / "tokyo-flat-or-tall" / "ch08"
JP_ADMIN = Path("/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data")
DIM = (70, 80, 100)
KCOS = math.cos(math.radians(36.0))


# ---------------------------------------------------------------- outlines (Japan, Setagaya), built once
def build_outlines():
    import duckdb
    from shapely import wkb
    from shapely.ops import unary_union
    CACHE.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute("SET memory_limit='2GB'")
    parts = [wkb.loads(bytes(g)).simplify(0.01, preserve_topology=True).buffer(0.01)
             for (g,) in con.execute(f"select geometry from '{JP_ADMIN}/prefectures.parquet'").fetchall()]
    u = unary_union(parts).buffer(-0.01).simplify(0.02, preserve_topology=True)
    rings = [[[round(x, 4), round(y, 4)] for x, y in p.exterior.coords]
             for p in getattr(u, "geoms", [u]) if p.area * 111 * 111 * KCOS > 150]
    json.dump({"source": "jp-admin-2026-09 prefectures (CC BY 4.0): union, simplified 0.02 deg, parts over 150 km2",
               "rings": rings}, open(CACHE / "japan_outline.json", "w"))
    (g,) = con.execute(f"select geometry from '{JP_ADMIN}/municipalities.parquet' where name = '世田谷区'").fetchone()
    s = wkb.loads(bytes(g))
    s = max(getattr(s, "geoms", [s]), key=lambda p: p.area)
    json.dump({"source": "jp-admin-2026-09 municipalities 世田谷区 (CC BY 4.0)",
               "ring": [[round(x, 5), round(y, 5)] for x, y in s.simplify(0.0004).exterior.coords]},
              open(CACHE / "setagaya_outline.json", "w"))


if "--outline" in sys.argv:
    build_outlines()
    sys.exit(0)

ch = C.Chapter(8)

# ---------------------------------------------------------------- timing (accent phrases of the voice)
T_JP = ch.at(0, "ニホンジン")
T_23 = ch.at(0, "トオキョオニジュウ")
T_B = ch.end(0) + 0.2
T_HOME = ch.at(2, "ニホンノ")
T_91 = ch.at(2, "キュウジュウ")
T_PEOPLE = ch.at(2, "イッコニ")
T_22 = ch.at(2, "ニテンニ")
T_41 = ch.at(3, "ヒトリアタリニ")
T_41N = ch.at(3, "ヨンジュウ")
T_C = (ch.end(3) + ch.at(4)) / 2
T_TOKYO = ch.at(4, "ロクジュウ")
T_SMALL = ch.at(4, "セマク")
T_TOYAMA = ch.at(4, "ヒロイ")
T_HALF = ch.at(4, "ハンブン")
T_D = (ch.end(4) + ch.at(5)) / 2
T_120 = ch.at(5, "イチオク")
T_X41 = ch.at(5, "ヨンジュウ")
T_4922 = ch.at(5, "ヨンセン")
T_689 = ch.at(6, "イマノ")
T_7X = ch.at(6, "ナナバイ")
T_E = (ch.end(6) + ch.at(7)) / 2
T_WORLD = ch.at(7, "セカイノ")
T_LA = ch.at(7, "ロサンゼルスニ")
T_NG = ch.at(8, "ナショナル")
T_SHOULDER = ch.at(8, "カタオ")
T_7B = ch.at(8, "ナナジュウ")
T_F = (ch.end(8) + ch.at(9)) / 2
T_43 = ch.at(9, "ヨンジュウ")
T_F2 = ch.at(9, "コノ") - 0.2
T_ALL = ch.at(9, "ニホンジン")
T_23KM = ch.at(9, "ニジュウ")
T_SETA = ch.at(9, "セタガヤクノ")
T_G = (ch.end(9) + ch.at(10)) / 2
T_LIVE = ch.at(10, "スムト")
T_STAND = ch.at(10, "タツ")
T_200 = ch.at(10, "ニヒャクバイ")

CR_HOUSING = "住宅の床と人数: 総務省統計局 住宅・土地統計調査 (2023)"
CR_PREF = "都道府県の住宅の床: 東京都 住宅・土地統計調査 (2023)"
CR_POP = "人口: 総務省統計局 人口推計 (2025)"
CR_NG = "70億人とロサンゼルス: National Geographic「7 Billion」(2011)"
CR_IRASUTO = "イラスト: いらすとや (https://www.irasutoya.com/)"
CR_JAPAN = "日本の形: jp-admin-2026-09 (CC BY 4.0) を簡略化"

BG = C.dark_bg().convert("RGB")


def fade(t, a, b, d=0.4):
    return min(C.ramp(t, a, d), 1 - C.ramp(t, b - d, d))


def pop(t, a, d=0.35):
    u = (t - a) / d
    if u <= 0:
        return 0.0
    if u >= 1:
        return 1.0
    return 1 + 0.12 * math.sin(math.pi * u) * (1 - u) + (C.ease(u) - 1)


def rgba(c, a):
    return tuple(c[:3]) + (int(255 * max(0.0, min(1.0, a))),)


def dashed(d, p0, p1, fill, width=3, dash=14, gap=10):
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    k = 0.0
    while k < L:
        k1 = min(L, k + dash)
        d.line((x0 + (x1 - x0) * k / L, y0 + (y1 - y0) * k / L, x0 + (x1 - x0) * k1 / L, y0 + (y1 - y0) * k1 / L),
               fill=fill, width=width)
        k += dash + gap


def tint(im, colour):
    """An irasutoya pictogram (grey silhouette) recoloured, keeping its alpha."""
    a = im.split()[3]
    out = Image.new("RGBA", im.size, tuple(colour[:3]) + (255,))
    out.putalpha(a)
    return out


def paste_alpha(im, sprite, xy, alpha):
    if alpha <= 0.01:
        return
    s = sprite
    if alpha < 0.999:
        s = sprite.copy()
        s.putalpha(s.split()[3].point(lambda p: int(p * alpha)))
    im.paste(s, (int(xy[0]), int(xy[1])), s)


# ---------------------------------------------------------------- scene A: Japan's shape onto the 23 wards (map)
KM = C.KantoMap()
_mask = C.thumbs.wards_mask(C.VIEW)
_bb = _mask.getbbox()
WCX, WCY = (_bb[0] + _bb[2]) / 2, (_bb[1] + _bb[3]) / 2
WARDS_H = _bb[3] - _bb[1]
MAP0 = KM.base()
KM.draw_wards(MAP0)
MAP0 = MAP0.convert("RGB")
_pink = Image.new("RGB", (W, H), C.PINK)
MAP_PINK = Image.composite(_pink, MAP0, _mask.point(lambda p: 150 if p else 0))
JAPAN = json.loads((CACHE / "japan_outline.json").read_text())["rings"]
_xs = [p[0] for r in JAPAN for p in r]
_ys = [p[1] for r in JAPAN for p in r]
JP_C = ((min(_xs) + max(_xs)) / 2, (min(_ys) + max(_ys)) / 2)          # bbox centre (lon, lat)
JP_HKM = (max(_ys) - min(_ys)) * 110.6
JP_KM = [[((x - JP_C[0]) * 111.3 * KCOS, -(y - JP_C[1]) * 110.6) for x, y in r] for r in JAPAN]
TOKYO_KM = ((C.PALACE[0] - JP_C[0]) * 111.3 * KCOS, -(C.PALACE[1] - JP_C[1]) * 110.6)
S0 = 900 / JP_HKM                       # px per km at the start: the whole country 900 px tall
S1 = WARDS_H * 1.15 / JP_HKM            # at the end: the country as tall as the 23 wards
T_SHRINK0, T_SHRINK1 = 2.3, 6.6


def scene_a(t):
    u = C.ease((t - T_SHRINK0) / (T_SHRINK1 - T_SHRINK0))
    mapa = C.ramp(t, T_SHRINK0 - 0.3, 1.6)
    im = Image.blend(BG, MAP0, mapa) if mapa < 0.999 else MAP0.copy()
    pinkw = C.ramp(t, T_SHRINK1 - 0.2, 0.8)
    if pinkw > 0.01:
        im = Image.blend(im, MAP_PINK, pinkw)
    d = ImageDraw.Draw(im, "RGBA")
    s = S0 * (S1 / S0) ** u
    ax, ay = W / 2 + (WCX - W / 2) * u, H / 2 - 20 + (WCY - H / 2 + 20) * u
    sil = (1 - C.ramp(t, T_SHRINK1 + 0.3, 0.9)) * C.ramp(t, 0.1, 0.5)
    for r in JP_KM:
        pts = [(ax + x * s, ay + y * s) for x, y in r]
        d.polygon(pts, fill=rgba(C.PINK, 0.85 * sil), outline=rgba(C.WHITE, 0.9 * sil))
    # Tokyo's spot on the whole country, before it shrinks
    ta = fade(t, 0.6, T_SHRINK0 + 0.3)
    if ta > 0.01:
        tx, ty = ax + TOKYO_KM[0] * s, ay + TOKYO_KM[1] * s
        d.ellipse((tx - 10, ty - 10, tx + 10, ty + 10), fill=rgba(C.WHITE, ta), outline=rgba(C.DARK, ta), width=3)
        C.text(d, (tx + 22, ty + 12), "東京23区", 40, alpha=ta, stroke=5)
    a1 = C.ramp(t, T_JP - 0.1, 0.4)
    C.card(d, (70, 60, 760, 190), a1)
    C.text(d, (110, 150), "日本人全員", 70, fill=C.PINK, alpha=a1, anchor="ls")
    a2 = C.ramp(t, T_23 - 0.1, 0.4)
    C.card(d, (70, 214, 760, 344), a2)
    C.text(d, (110, 304), "東京23区に", 70, fill=C.WHITE, alpha=a2, anchor="ls")
    return im, d, C.credits(CR_JAPAN, C.CREDIT_ADMIN, C.CREDIT_GSI)


# ---------------------------------------------------------------- scene B: one home's floor split per person
MAN = tint(C.irasutoya("house_person1_man.png", 280), C.PINK)
KID = tint(C.irasutoya("house_person3_kid.png", 175), C.PINK)
MAN_BIG = tint(C.irasutoya("house_person1_man.png", 380), C.PINK)
PXM = 70                      # px per metre in the floor plan
FX0, FY0 = 200, 250           # the home's floor: 13 m x 7 m = 91 m2
FW, FH = 13 * PXM, 7 * PXM
SPLIT = 41.0 / 91.0 * FW


def scene_b(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    # the question: one person, how much floor?
    qa = 1 - C.ramp(t, T_HOME - 0.4, 0.5)
    if qa > 0.01:
        a = C.ramp(t, T_B, 0.4) * qa
        paste_alpha(im, MAN_BIG, (W / 2 - MAN_BIG.width / 2 - 200, 300 + C.bob(t)), a)
        dashed(d, (W / 2 - 520, 720), (W / 2 + 120, 720), rgba(C.AMBER, a), width=5)
        C.text(d, (W / 2 + 330, 560), "？", 200, fill=C.AMBER, alpha=C.ramp(t, ch.at(1, "ユカガ") - 0.2, 0.4) * qa,
               anchor="ms")
        C.text(d, (W / 2 - 200, 220), "1人が住むには 床は どれくらい？", 56, alpha=a, anchor="ms")
    ha = C.ramp(t, T_HOME - 0.2, 0.5)
    if ha > 0.01:
        g = C.ease((t - T_HOME + 0.2) / 0.8)
        fw = FW * g
        split = C.ramp(t, T_41 - 0.1, 0.6)
        # the floor: amber; once split, one person's part bright and the rest dim
        d.rectangle((FX0, FY0, FX0 + fw, FY0 + FH), fill=rgba(C.AMBER, ha * (0.55 - 0.3 * split)))
        if split > 0.01:
            d.rectangle((FX0, FY0, FX0 + SPLIT, FY0 + FH), fill=rgba(C.AMBER, 0.25 + 0.5 * split))
            for k in (1, 2):
                x = FX0 + SPLIT * k
                dashed(d, (x, FY0), (x, FY0 + FH), rgba(C.WHITE, split), width=4)
        d.rectangle((FX0, FY0, FX0 + fw, FY0 + FH), outline=rgba(C.AMBER, ha), width=6)
        C.text(d, (FX0, FY0 - 110), "日本の住宅 1戸の床", 50, alpha=ha, anchor="ls")
        s = pop(t, T_91 - 0.1)
        if s > 0.1:
            C.text(d, (FX0, FY0 - 24), "およそ91 m²", int(80 * s), fill=C.AMBER, anchor="ls")
        # the people: 2 adults and a child
        pa = C.ramp(t, T_PEOPLE - 0.2, 0.4)
        dimp = 1 - 0.55 * split
        xs = [FX0 + SPLIT * 0.5 - MAN.width / 2, FX0 + SPLIT * 1.35 - MAN.width / 2, FX0 + SPLIT * 1.9]
        ybase = FY0 + FH - 40
        paste_alpha(im, MAN, (xs[0], ybase - MAN.height + C.bob(t, 0.0, 4)), pa)
        paste_alpha(im, MAN, (xs[1], ybase - MAN.height + C.bob(t, 0.3, 4)), pa * dimp)
        paste_alpha(im, KID, (xs[2], ybase - KID.height + C.bob(t, 0.6, 4)), pa * dimp)
        # cards on the right
        x0 = FX0 + FW + 80
        s = pop(t, T_22 - 0.1)
        C.card(d, (x0, FY0, W - 60, FY0 + 200), C.ramp(t, T_PEOPLE - 0.2, 0.4))
        C.text(d, (x0 + 36, FY0 + 70), "1戸に住む人", 44, alpha=C.ramp(t, T_PEOPLE - 0.2, 0.4), anchor="ls")
        if s > 0.1:
            C.text(d, (x0 + 36, FY0 + 170), "およそ2.2人", int(72 * s), fill=C.PINK, anchor="ls")
        a4 = C.ramp(t, T_41 - 0.1, 0.4)
        C.card(d, (x0, FY0 + 240, W - 60, FY0 + FH), a4)
        C.text(d, (x0 + 36, FY0 + 320), "1人あたり", 48, alpha=a4, anchor="ls")
        s = pop(t, T_41N - 0.1)
        if s > 0.1:
            C.text(d, (x0 + 36, FY0 + 480), "41 m²", int(130 * s), fill=C.PINK, anchor="ls")
            C.text(d, (FX0 + SPLIT / 2, FY0 + FH + 62), "1人分 41 m²", 48, fill=C.PINK, anchor="ms",
                   alpha=C.ramp(t, T_41N, 0.4))
    return im, d, C.credits(CR_HOUSING, CR_IRASUTO)


# ---------------------------------------------------------------- scene C: the smallest and the largest prefecture
CX0, CXW = 420, 1180          # 0 to 150 m2
CMAX = 150.0


def cx(v):
    return CX0 + CXW * v / CMAX


def scene_c(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_C, 0.4)
    C.text(d, (160, 130), "住宅 1戸あたりの床 (2023年)", 52, fill=C.PALE, alpha=a, anchor="ls")
    rows = [("東京都", 64.02, C.AMBER, T_TOKYO), ("富山県", 140.01, C.WHITE, T_TOYAMA)]
    ys = [300, 520]
    for (name, v, col, t0), y in zip(rows, ys):
        g = C.ease((t - t0 + 0.2) / 0.8)
        C.text(d, (CX0 - 24, y + 70), name, 56, fill=col if g > 0 else C.GREY, alpha=a, anchor="rs")
        if g > 0:
            d.rectangle((CX0, y, CX0 + CXW * v / CMAX * g, y + 110), fill=rgba(col, 1.0))
            C.text(d, (cx(v) * g + CX0 * (1 - g) + 20, y + 84), f"{v:.2f} m²", 56, fill=col, alpha=g, anchor="ls")
    # axis from 0
    d.line((CX0, 280, CX0, 720), fill=rgba(C.PALE, a), width=4)
    C.text(d, (CX0, 770), "0", 36, fill=C.PALE, alpha=a, anchor="ms")
    C.text(d, (cx(150), 770), "150 m²", 36, fill=C.PALE, alpha=a, anchor="ms")
    d.line((CX0, 740, cx(150), 740), fill=rgba(C.PALE, a * 0.6), width=2)
    # the whole country as a thin line
    xn = cx(90.86)
    dashed(d, (xn, 270), (xn, 720), rgba(C.GREY, a), width=4)
    C.text(d, (xn, 250), "全国 90.86 m²", 40, fill=C.GREY, alpha=a, anchor="ms")
    # the smallest
    s = pop(t, T_SMALL - 0.1)
    if s > 0.1:
        C.text(d, (cx(64.02) + 330, 300 + 84), "都道府県で いちばん狭い", 46, fill=C.AMBER, anchor="ls")
    s2 = C.ramp(t, T_TOYAMA + 0.6, 0.4)
    if s2 > 0.01:
        C.text(d, (cx(140.01) + 20, 520 + 150), "いちばん広い", 42, fill=C.WHITE, alpha=s2, anchor="ls")
    # half of Toyama
    ha = C.ramp(t, T_HALF - 0.1, 0.4)
    if ha > 0.01:
        xh = cx(70.0)
        dashed(d, (xh, 480), (xh, 700), rgba(C.WHITE, ha), width=5)
        C.text(d, (xh + 16, 700), "富山県の半分 70 m²", 40, fill=C.WHITE, alpha=ha, anchor="ls")
    return im, d, C.credits(CR_PREF, CR_HOUSING)


# ---------------------------------------------------------------- scene D: 4,922 km2 = seven slabs of 689 km2
SLAB_W, SLAB_H, SLAB_SK = 196, 130, 60      # a slab seen slightly from above: a parallelogram


def slab(d, x, y, w, col, a, outline=None):
    pts = [(x + SLAB_SK, y), (x + w + SLAB_SK, y), (x + w, y + SLAB_H), (x, y + SLAB_H)]
    d.polygon(pts, fill=rgba(col, a), outline=rgba(outline or C.DARK, a))
    d.polygon([(x, y + SLAB_H), (x + w, y + SLAB_H), (x + w, y + SLAB_H + 14), (x, y + SLAB_H + 14)],
              fill=rgba(tuple(int(c * 0.6) for c in col), a))


def scene_d(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    up = C.ease((t - T_689 + 0.3) / 0.7)
    y0 = 300 - 170 * up
    sz = 1 - 0.35 * up
    a = C.ramp(t, T_D, 0.4)
    C.card(d, (90, y0 - 150 * sz, W - 90, y0 + 90 * sz), a)
    C.text(d, (140, y0 - 90 * sz), "日本の人口", int(44 * sz), alpha=a, anchor="ls")
    C.text(d, (140 + 720 * sz, y0 - 90 * sz), "1人あたり", int(44 * sz), alpha=C.ramp(t, T_X41 - 0.1, 0.4), anchor="ls")
    C.text(d, (140 + 1170 * sz, y0 - 90 * sz), "床の全部", int(44 * sz), alpha=C.ramp(t, T_4922 - 0.1, 0.4), anchor="ls")
    s = pop(t, T_120 - 0.1)
    if s > 0.1:
        C.text(d, (140, y0 + 40 * sz), "1億2千万人", int(96 * s * sz), fill=C.PINK, anchor="ls")
    s = pop(t, T_X41 - 0.1)
    if s > 0.1:
        C.text(d, (140 + 620 * sz, y0 + 40 * sz), "×", int(90 * sz), alpha=1, anchor="ls")
        C.text(d, (140 + 720 * sz, y0 + 40 * sz), "41 m²", int(96 * s * sz), fill=C.PINK, anchor="ls")
    s = pop(t, T_4922 - 0.1)
    if s > 0.1:
        C.text(d, (140 + 1070 * sz, y0 + 40 * sz), "＝", int(90 * sz), anchor="ls")
        C.text(d, (140 + 1170 * sz, y0 + 40 * sz), "4,922 km²", int(100 * s * sz), fill=C.AMBER, anchor="ls")
    # the slabs: today's 23-ward floor, then seven of them side by side
    if t > T_689 - 0.2:
        gap = 14
        x0 = (W - (7 * SLAB_W + 0.15 * SLAB_W + 7 * gap + SLAB_SK)) / 2
        y = 500
        for k in range(8):
            w = SLAB_W if k < 7 else SLAB_W * 0.15
            t0 = T_689 if k == 0 else T_7X - 0.9 + 0.11 * k
            g = C.ramp(t, t0, 0.35)
            if g <= 0.01:
                continue
            col = C.AMBER
            slab(d, x0 + k * (SLAB_W + gap), y + (1 - g) * 30, w, col, g)
        a1 = C.ramp(t, T_689, 0.4)
        C.text(d, (x0 + SLAB_W / 2 + SLAB_SK / 2, y + SLAB_H + 70), "今の23区の床の全部", 38, alpha=a1, anchor="ms")
        C.text(d, (x0 + SLAB_W / 2 + SLAB_SK / 2, y + SLAB_H + 120), "689 km²", 50, fill=C.AMBER, alpha=a1,
               anchor="ms")
        s = pop(t, T_7X)
        if s > 0.1:
            xe = x0 + 7 * (SLAB_W + gap) + 0.15 * SLAB_W + SLAB_SK
            d.line((x0, y - 40, xe, y - 40), fill=rgba(C.WHITE, 1), width=4)
            d.line((x0, y - 40, x0, y - 18), fill=rgba(C.WHITE, 1), width=4)
            d.line((xe, y - 40, xe, y - 18), fill=rgba(C.WHITE, 1), width=4)
            C.text(d, (W - 120, y + SLAB_H + 200), "7倍", int(160 * s), fill=C.AMBER, anchor="rs")
    cr = C.credits(CR_POP, CR_HOUSING) if t < T_689 - 0.2 else C.credits(CR_POP, CR_HOUSING, C.CREDIT_PLATEAU)
    return im, d, cr


# ---------------------------------------------------------------- scene E: 7 billion people standing in Los Angeles
LA_BOX = (560, 300, 1360, 820)
rng = random.Random(8)
CROWD = [(rng.uniform(LA_BOX[0] + 8, LA_BOX[2] - 8), rng.uniform(LA_BOX[1] + 8, LA_BOX[3] - 8), rng.random())
         for _ in range(5200)]
CROWD.sort(key=lambda p: p[2])


def scene_e(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    la = C.ramp(t, T_LA - 0.1, 0.5)
    d.rounded_rectangle(LA_BOX, 28, fill=rgba((24, 34, 56), la), outline=rgba(C.WHITE, la), width=6)
    C.text(d, ((LA_BOX[0] + LA_BOX[2]) / 2, LA_BOX[1] - 30), "アメリカ ロサンゼルス", 54, alpha=la, anchor="ms")
    fill_u = C.ease((t - T_SHOULDER) / max(0.5, T_7B + 1.0 - T_SHOULDER))
    n = int(len(CROWD) * fill_u)
    for x, y, _ in CROWD[:n]:
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=C.PINK + (230,))
    wa = C.ramp(t, T_WORLD - 0.1, 0.4)
    C.card(d, (80, 300, 500, 520), wa)
    C.text(d, (290, 400), "世界の", 50, alpha=wa, anchor="ms")
    C.text(d, (290, 480), "全人口", 64, fill=C.PINK, alpha=wa, anchor="ms")
    s = pop(t, T_7B - 0.1)
    if s > 0.1:
        C.text(d, (290, 640), "70億人", int(96 * s), fill=C.PINK, anchor="ms")
    ng = C.ramp(t, T_NG - 0.1, 0.4)
    C.card(d, (1420, 300, 1860, 560), ng)
    C.text(d, (1640, 380), "ナショナル", 48, alpha=ng, anchor="ms")
    C.text(d, (1640, 440), "ジオグラフィック", 48, alpha=ng, anchor="ms")
    C.text(d, (1640, 520), "2011年", 50, fill=C.PALE, alpha=ng, anchor="ms")
    sa = C.ramp(t, T_SHOULDER - 0.1, 0.4)
    C.text(d, (1640, 650), "肩を寄せ合って", 44, alpha=sa, anchor="ms")
    C.text(d, (1640, 710), "立てば", 44, alpha=sa, anchor="ms")
    return im, d, C.credits(CR_NG)


# ---------------------------------------------------------------- one person seen from above
def person_top(d, cx_, cy_, m, a=1.0, col=C.PINK):
    """A person from straight above at m px per metre: shoulders 0.42 m wide, head 0.2 m."""
    sw, sd = 0.42 * m / 2, 0.22 * m / 2
    for fx in (-0.07, 0.07):                     # the toes, poking out in front
        d.ellipse((cx_ + (fx - 0.045) * m, cy_ + 0.06 * m, cx_ + (fx + 0.045) * m, cy_ + 0.19 * m),
                  fill=rgba(tuple(int(c * 0.75) for c in col), a))
    d.rounded_rectangle((cx_ - sw, cy_ - sd, cx_ + sw, cy_ + sd), radius=sd, fill=rgba(col, a))
    hr = 0.1 * m
    hc = tuple(int(c * 0.55) for c in col)
    d.ellipse((cx_ - hr, cy_ - hr, cx_ + hr, cy_ + hr), fill=rgba(hc, a))


# ---------------------------------------------------------------- scene F: 43 cm square, then 23 km2 in Setagaya
SETA = json.loads((CACHE / "setagaya_outline.json").read_text())["ring"]
_sx = [p[0] for p in SETA]
_sy = [p[1] for p in SETA]
SETA_C = ((min(_sx) + max(_sx)) / 2, (min(_sy) + max(_sy)) / 2)
_kc = math.cos(math.radians(SETA_C[1]))
SETA_KM = [((x - SETA_C[0]) * 111.3 * _kc, -(y - SETA_C[1]) * 110.6) for x, y in SETA]
SETA_AREA = abs(sum(SETA_KM[i][0] * SETA_KM[i - 1][1] - SETA_KM[i - 1][0] * SETA_KM[i][1]
                    for i in range(len(SETA_KM)))) / 2
SPX = 64.0                  # px per km for the Setagaya diagram
SQ_KM = math.sqrt(23.0)     # all Japanese standing: 23 km2 as a square


def scene_f(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    a1 = C.ramp(t, T_F, 0.4) * (1 - C.ramp(t, T_F2, 0.5))
    if a1 > 0.01:
        m = 1000.0                                   # px per metre: the 43 cm square 430 px wide
        cx_, cy_ = 700, 490
        h = 0.43 * m / 2
        d.rectangle((cx_ - h, cy_ - h, cx_ + h, cy_ + h), fill=rgba((40, 28, 44), a1), outline=rgba(C.PINK, a1),
                    width=6)
        person_top(d, cx_, cy_, m, a1)
        C.text(d, (cx_, cy_ - h - 30), "真上から見た 1人", 44, fill=C.PALE, alpha=a1, anchor="ms")
        s = pop(t, T_43 - 0.1)
        if s > 0.1:
            C.card(d, (1100, 340, 1800, 640), a1)
            C.text(d, (1140, 420), "1人あたり", 48, alpha=a1, anchor="ls")
            C.text(d, (1140, 580), "43 cm 四方", int(100 * s), fill=C.PINK, alpha=a1, anchor="ls")
    a2 = C.ramp(t, T_F2 + 0.2, 0.5)
    if a2 > 0.01:
        ox, oy = 640, 470
        pts = [(ox + x * SPX, oy + y * SPX) for x, y in SETA_KM]
        d.polygon(pts, fill=rgba((26, 34, 54), a2), outline=rgba(C.WHITE, a2))
        d.line(pts + [pts[0]], fill=rgba(C.WHITE, a2), width=5)
        sa = C.ramp(t, T_SETA - 0.1, 0.4)
        C.text(d, (ox, 150), "世田谷区", 56, fill=C.WHITE, alpha=sa, anchor="ms")
        g = C.ease((t - T_23KM + 0.2) / 0.7)
        if g > 0:
            hs = SQ_KM * SPX / 2 * g
            d.rectangle((ox - hs, oy - hs, ox + hs, oy + hs), fill=rgba(C.PINK, 0.9))
        ca = C.ramp(t, T_ALL - 0.1, 0.4)
        C.card(d, (1180, 300, 1840, 640), ca)
        C.text(d, (1220, 390), "日本人全員が", 50, fill=C.PINK, alpha=ca, anchor="ls")
        C.text(d, (1220, 450), "立つ広さ", 50, alpha=ca, anchor="ls")
        s = pop(t, T_23KM)
        if s > 0.1:
            C.text(d, (1220, 590), "23 km²", int(120 * s), fill=C.PINK, anchor="ls")
        ha = C.ramp(t, ch.at(9, "ハンブン") - 0.1, 0.4)
        C.text(d, (1510, 720), "世田谷区の 半分もない", 50, alpha=ha, anchor="ms")
    cr = C.credits(CR_NG) if t < T_F2 + 0.2 else C.credits(CR_NG, C.CREDIT_ADMIN)
    return im, d, cr


# ---------------------------------------------------------------- scene G: standing vs living, same scale
RM = 100.0                    # px per metre: the 41 m2 room 6.40 m square = 640 px
ROOM = math.sqrt(41.0)
RX0, RY0 = 580, 140


def scene_g(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_G, 0.4)
    rw = ROOM * RM
    ra = C.ramp(t, T_LIVE - 0.1, 0.5)
    d.rectangle((RX0, RY0, RX0 + rw, RY0 + rw), fill=rgba(C.AMBER, 0.35 * ra), outline=rgba(C.AMBER, ra), width=6)
    # 216 squares of 43 cm fill the room
    ga = C.ramp(t, T_200 - 0.2, 0.6)
    if ga > 0.01:
        c = 0.43 * RM
        k = 1
        while k * c < rw:
            d.line((RX0 + k * c, RY0, RX0 + k * c, RY0 + rw), fill=rgba(C.WHITE, 0.35 * ga), width=1)
            d.line((RX0, RY0 + k * c, RX0 + rw, RY0 + k * c), fill=rgba(C.WHITE, 0.35 * ga), width=1)
            k += 1
    # the standing square, in the room's corner, same scale
    s = 0.43 * RM
    sx, sy = RX0 + 0, RY0 + rw - s
    d.rectangle((sx, sy, sx + s, sy + s), fill=rgba((40, 28, 44), a), outline=rgba(C.PINK, a), width=3)
    person_top(d, sx + s / 2, sy + s / 2, RM, a)
    d.line((sx - 6, sy + s / 2, sx - 90, sy + s / 2), fill=rgba(C.PINK, a), width=4)
    C.text(d, (sx - 100, sy + s / 2 + 16), "立つ 43 cm 四方", 44, fill=C.PINK, alpha=a, anchor="rs")
    C.text(d, (RX0 + rw / 2, RY0 - 30), "住む 1人あたり 41 m²", 52, fill=C.PINK, alpha=ra, anchor="ms")
    C.text(d, (RX0 + rw, RY0 + rw + 56), "部屋と 43 cm 四方は 同じ縮尺", 38, fill=C.PALE, alpha=a, anchor="rs")
    s2 = pop(t, T_200 - 0.1)
    if s2 > 0.1:
        C.card(d, (1280, 300, 1860, 700))
        C.text(d, (1310, 390), "住むための床は", 50, anchor="ls")
        C.text(d, (1310, 450), "立つための広さの", 50, anchor="ls")
        C.text(d, (1310, 640), "200倍以上", int(110 * s2), fill=C.PINK, anchor="ls")
    return im, d, C.credits(CR_HOUSING, CR_NG)


# ---------------------------------------------------------------- the chapter
SCENES = [(0.0, scene_a), (T_B, scene_b), (T_C, scene_c), (T_D, scene_d), (T_E, scene_e), (T_F, scene_f),
          (T_G, scene_g)]


def frame(t):
    fn = [f for t0, f in SCENES if t >= t0][-1]
    im, d, cr = fn(t)
    C.subtitles(d, t, ch)
    C.credit_bar(d, cr)
    return im


if __name__ == "__main__":
    if "--stills" in sys.argv:
        step = float(sys.argv[sys.argv.index("--stills") + 1])
        print(C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=step))
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch08.mp4"))
