"""Chapter 1 (円の測り方). Script: ../../script.md, section "1."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch01.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (by the narration's lines; the time of each cut is ch.at(...)):
  A  line 0-1   map     Japan (CellMap, 52.4 % counter, legend) -> zoom into hills west of Tokyo, "1 km" on one square
  B  line 2     card    176,962 inhabited squares, a table with a row only for each inhabited square
  C  line 3     map     Japan again, the 52.4 % counter
  D  line 4     card    the national figure (about half) next to the 1 km figure (47.6 % inhabited)
  E  line 5     chart   uninhabited share, 1 km 52.4 % and 250 m 79.8 % (bars from 0)
  F  line 6     schema  one house at the edge of a 1 km square: the 1 km square is all red-brown, 250 m only one square
  G  line 7     chart   inhabited share, about 5 tenths / about 2 tenths
  H  line 8     map     zoom to the hills, a point every 250 m (5.85 million)
  I  line 9     map     three points; a circle grows from each until it touches an inhabited square
  J1 line 10    schema  a circle must not go out to sea
  J2 line 10    aerial  a lake may be inside the circle (the opening's Tokuyama cut)
  K  line 11    map     Chiba port: the first circle in the water, then the map without the water
  L  line 12    map     the Northern Territories (hatched), not surveyed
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
import common as c  # noqa: E402
from common import W, H, FPS, ease, ramp, pop, text, font  # noqa: E402

ch = c.Chapter(1)
RANK = c.data("rank")
SHARE1 = RANK["share_uninhabited"]["1km"] * 100       # 52.4
SHARE250 = RANK["share_uninhabited"]["250m"] * 100    # 79.8
LIVED_SHARE1, LIVED_SHARE250 = 100 - SHARE1, 100 - SHARE250     # 47.6, 20.2
N_CELLS = 176962
N_POINTS = 5850226
TOKYO = RANK["prefectures_land"]["13"][0]             # (138.98, 35.86) the opening's "grow" circle, r 5.16

CREDIT_NATION = "国の値: 国土審議会 長期展望委員会「国土の長期展望」中間とりまとめ (2011)"
cells = np.asarray(c.cells())
MAP = c.CellMap()
_views: dict = {}


def at(i, k=None):
    return ch.at(i, k)


def at_exact(i, kana):
    for k, t in ch.phrases[i]:
        if k == kana:
            return ch.lines[i]["start"] + t
    raise KeyError(kana)


def mview(v, white=1.0):
    """A CellMap view as an RGB image (static ones are cached)."""
    key = tuple(round(x, 3) for x in v) + (round(white, 2),)
    if key not in _views:
        if len(_views) > 6:
            _views.pop(next(iter(_views)))
        _views[key] = MAP.view(*v, white).convert("RGB")
    return _views[key].copy()


def new():
    im = Image.new("RGB", (W, H), c.DARK)
    return im, ImageDraw.Draw(im, "RGBA")


def fadeto(a, b, u):
    u = ease(u)
    return b if u >= 1 else a if u <= 0 else Image.blend(a, b, u)


# ---------------------------------------------------------------- distances on the 250 m grid
def pix(lon, lat):
    return (c.LAT1 - lat) * 480, (lon - c.LON0) * 320


def nearest(arr, lon, lat, val, R_km=30.0):
    """Distance (km) from a point to the nearest 250 m pixel of value val, and its 1 km block (bi, bj)."""
    i, j = pix(lon, lat)
    k = math.cos(math.radians(lat))
    ri, rj = int(R_km / 110.95 * 480) + 2, int(R_km / (111.32 * k) * 320) + 2
    i0, j0 = max(0, int(i) - ri), max(0, int(j) - rj)
    sub = arr[i0:int(i) + ri, j0:int(j) + rj]
    ys, xs = np.nonzero(sub == val)
    if len(ys) == 0:
        return None
    ys, xs = ys + i0, xs + j0
    dy = np.maximum(0, np.maximum(ys - i, i - (ys + 1))) / 480 * 110.95
    dx = np.maximum(0, np.maximum(xs - j, j - (xs + 1))) / 320 * 111.32 * k
    d = np.hypot(dx, dy)
    m = int(d.argmin())
    return float(d[m]), (int(ys[m]) // 4, int(xs[m]) // 4)


def block_rect(view, blk):
    """Screen rectangle (x0, y0, x1, y1) of a 1 km block (bi, bj)."""
    bi, bj = blk
    lat_t, lon_l = c.LAT1 - bi * 4 / 480, c.LON0 + bj * 4 / 320
    x0, y0 = c.CellMap.px(view, lon_l, lat_t)
    x1, y1 = c.CellMap.px(view, lon_l + 4 / 320, lat_t - 4 / 480)
    return x0, y0, x1, y1


def touch_point(view, lon, lat, blk):
    """The point of the block nearest to (lon, lat), in screen px, and the centre in px."""
    x0, y0, x1, y1 = block_rect(view, blk)
    cx, cy = c.CellMap.px(view, lon, lat)
    return (min(max(cx, x0), x1), min(max(cy, y0), y1)), (cx, cy)


def circle(d, v, lon, lat, r, alpha=1.0, label=None, width=12, size=48):
    return c.CellMap.circle(d, v, lon, lat, r, alpha=alpha, width=width, label=label, size=size)


def dot(d, x, y, a=1.0, r=9):
    d.ellipse((x - r, y - r, x + r, y + r), fill=c.RED + (int(255 * a),), outline=(0, 0, 0, int(255 * a)), width=3)


def ring_cell(d, v, blk, a, pad=0):
    x0, y0, x1, y1 = block_rect(v, blk)
    d.rectangle((x0 - pad, y0 - pad, x1 + pad, y1 + pad), outline=c.YELLOW + (int(255 * a),), width=11)


# ---------------------------------------------------------------- shared furniture
def counter(d, t, a, white=1.0, pulse=0.0):
    """The opening's counter, top left: the share of land with nobody."""
    if a <= 0.01:
        return
    text(d, (72, 62), "人が住んでいない陸地", 40, fill=c.YELLOW, alpha=a, stroke=5)
    s = f"{SHARE1 * white:.1f}"
    sz = int(132 * (1 + pulse))
    text(d, (66, 108), s, sz, alpha=a, stroke=7)
    text(d, (78 + font(sz).getlength(s), 178), "%", 64, alpha=a, stroke=5)


def mini_legend(d, x, y, a=1.0, lit=None, labels=("人が住む 1 km 四方のマス", "誰も住んでいない陸地"), card=True):
    if card and a > 0.01:
        d.rounded_rectangle((x - 18, y - 12, x + 60 + max(font(36).getlength(l) for l in labels) + 22, y + 62 + 38 + 12), 14,
                            fill=(22, 22, 29, int(220 * a)), outline=(150, 166, 200, int(255 * a)), width=2)
    for k, (col, label) in enumerate([(c.LIVED, labels[0]), (c.EMPTY, labels[1])]):
        yy = y + k * 62
        sz = 38 * (1.25 if lit == k else 1.0)
        d.rectangle((x, yy + 19 - sz / 2, x + sz, yy + 19 + sz / 2), fill=tuple(col) + (int(255 * a),),
                    outline=(0, 0, 0, int(255 * a)), width=3)
        text(d, (x + 60, yy), label, 36, alpha=a, stroke=4)


def panel(d, box, a=1.0, outline=(150, 166, 200)):
    d.rounded_rectangle(box, 20, fill=(22, 22, 29, int(235 * a)), outline=outline + (int(255 * a),), width=2)


def hbar(d, x0, y, full, val, h, col, a=1.0, prog=1.0, scale=100.0):
    w = full * val / scale * prog
    if w > 1 and a > 0.01:
        d.rectangle((x0, y, x0 + w, y + h), fill=tuple(col) + (int(255 * a),))
    return x0 + w


def axis(d, x0, y, full, a=1.0):
    for v in (0, 50, 100):
        x = x0 + full * v / 100
        d.line((x, y - 14, x, y + 8), fill=(160, 172, 196, int(255 * a)), width=3)
        text(d, (x, y + 18), f"{v}%", 32, fill=c.PALE, anchor="ma", alpha=a, bold=True)
    d.line((x0, y, x0 + full, y), fill=(160, 172, 196, int(255 * a)), width=3)


# ---------------------------------------------------------------- A: Japan, then the hills west of Tokyo
V_HILLS = (TOKYO["lon"] - 0.0, TOKYO["lat"] + 0.025, 2600.0)
T_A_END = at(2)


def scene_A(t):
    z0, z1 = at(0, "イチキロ") + 0.3, at(1, "マスゴトニ") - 0.2
    u = (t - z0) / (z1 - z0)
    v = c.JAPAN if u <= 0 else c.lerp_view(c.JAPAN, V_HILLS, u)
    im = mview(v) if u <= 0 or u >= 1 else MAP.view(*v).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    a_in = ramp(t, 0.0, 0.5)
    ca = a_in * (1 - ramp(t, at(1, "マスゴトニ") - 0.4, 0.5))
    counter(d, t, ca)
    la = a_in
    lit = 0 if at(0, "イチキロ") <= t < at(0, "イチキロ") + 1.6 else None
    mini_legend(d, 72, 300, la, lit)
    sa = ramp(t, at(1, "コクセエ"), 0.35) * (1 - ramp(t, at(1, "ニホンオ") + 1.0, 0.0001))
    if t >= at(1, "コクセエ"):
        c.card(d, 72, 470, "令和2年 国勢調査", "1 km 四方のマスごとの人口 (総務省)", ramp(t, at(1, "コクセエ"), 0.35), size=44)
    if t >= at(1, "マスゴトニ"):                       # one real inhabited 1 km square, outlined and named
        blk = nearest(cells, V_HILLS[0] - 0.01, V_HILLS[1] - 0.03, 2, 12)[1]
        x0, y0, x1, y1 = block_rect(v, blk)
        k = ramp(t, at(1, "マスゴトニ"), 0.3)
        d.rectangle((x0 - 6, y0 - 6, x1 + 6, y1 + 6), outline=c.YELLOW + (int(255 * k),), width=6)
        text(d, ((x0 + x1) / 2, y0 - 22), "1 km 四方", 48, fill=c.YELLOW, anchor="ms", alpha=k, stroke=6)
    return im


# ---------------------------------------------------------------- B: the census table
ROWS = [("53383343", "1"), ("53383344", None), ("53383345", "564"), ("53383346", "1,065"),
        ("53383347", "1,208"), ("53383348", "1,738")]       # real rows of the e-Stat mesh table T001100 (2020)


def scene_B(t):
    im, d = new()
    t0 = at(2, "ヒトガ")
    a = ramp(t, t0, 0.4)
    text(d, (72, 250), "人が住む 1 km 四方のマス", 52, alpha=a, stroke=0)
    n = int(N_CELLS * ease((t - at(2, "ゼンコクニ")) / (at(2, "アリマス") - at(2, "ゼンコクニ") + 0.3)))
    s = f"{n:,}"
    na = ramp(t, at(2, "ゼンコクニ") - 0.2, 0.3)
    sc = pop(t, at(2, "アリマス"), 0.4)
    text(d, (66, 330), s, int(150 * sc), fill=c.WHITE, alpha=na)
    text(d, (84 + font(int(150 * sc)).getlength(s), 430), "個", 72, alpha=na)
    # the table
    x0, x1, y0 = 960, 1850, 120
    panel(d, (x0 - 30, y0 - 30, x1 + 30, y0 + 7 * 96 + 40), a)
    text(d, (x0 + 100, y0 + 6), "メッシュコード", 38, fill=c.PALE, bold=True, alpha=a)
    text(d, (x1 - 8, y0 + 6), "人口 (人)", 38, fill=c.PALE, bold=True, alpha=a, anchor="ra")
    for k, (code, pop_) in enumerate(ROWS):
        y = y0 + 72 + k * 96
        if pop_ is not None:
            ra = ramp(t, t0 + 0.3 + 0.55 * k, 0.35)
            if ra > 0:
                d.rectangle((x0, y + 14, x0 + 56, y + 70), fill=c.LIVED + (int(255 * ra),), outline=(0, 0, 0, int(255 * ra)), width=3)
                text(d, (x0 + 100, y + 8), code, 46, alpha=ra)
                text(d, (x1 - 8, y + 8), pop_, 46, alpha=ra, anchor="ra")
        else:
            ga = ramp(t, at(2, "ダレモ"), 0.4)
            hl = ramp(t, at(2, "ヒョオニ"), 0.3)
            if ga > 0:
                d.rectangle((x0, y + 14, x0 + 56, y + 70), fill=c.EMPTY + (int(255 * ga),), outline=(0, 0, 0, int(255 * ga)), width=3)
                text(d, (x0 + 100, y + 8), code, 46, fill=c.PALE, alpha=ga * 0.7)
                bw = 4 + int(2 * hl)
                for xa in range(x0 + 90, x1 + 10, 32):          # a dashed frame: the row that is not there
                    d.line((xa, y - 2, min(xa + 18, x1 + 10), y - 2), fill=c.YELLOW + (int(255 * ga),), width=bw)
                    d.line((xa, y + 84, min(xa + 18, x1 + 10), y + 84), fill=c.YELLOW + (int(255 * ga),), width=bw)
                tx = at(2, "ギョウソノ")
                lab = "行そのものが、ない" if t >= tx else "行がない"
                text(d, (x1 - 8, y + 8), lab, 46, fill=c.YELLOW, alpha=ramp(t, at(2, "ヒョオニ") - 0.1, 0.3), anchor="ra")
    return im


# ---------------------------------------------------------------- C: Japan, the share
def scene_C(t):
    im = mview(c.JAPAN)
    d = ImageDraw.Draw(im, "RGBA")
    pulse = 0.12 * math.sin(math.pi * min(max((t - at(3, "ゴジュウ")) / 0.5, 0), 1))
    counter(d, t, 1.0, pulse=pulse)
    lit = 1 if at(3, "ダレモ") <= t < at(3, "ダレモ") + 1.6 else (0 if at(3, "シホオノ") <= t < at(3, "シホオノ") + 1.0 else None)
    mini_legend(d, 72, 300, 1.0, lit)
    return im


# ---------------------------------------------------------------- D: the national figure
def scene_D(t):
    im, d = new()
    pa = ramp(t, at(4), 0.4)
    panel(d, (90, 200, 900, 700), pa)
    text(d, (130, 240), "国の資料では", 40, fill=c.PALE, bold=True, alpha=pa)
    ka = ramp(t, at(4, "ヤク"), 0.35)
    text(d, (130, 330), "国土の約5割に", 70, alpha=ka)
    text(d, (130, 420), "人が居住", 70, alpha=ka)
    text(d, (130, 590), "国土審議会「国土の長期展望」(2011)", 32, fill=c.PALE, bold=True, alpha=pa)
    t1 = at(4, "コノ")
    ra = ramp(t, t1 - 0.2, 0.25)
    panel(d, (1030, 200, 1840, 700), ra)
    text(d, (1070, 240), "1 km 四方のマスで数えると", 40, fill=c.PALE, bold=True, alpha=ra)
    text(d, (1070, 330), "人が住む陸地", 60, alpha=ra)
    sc = pop(t, t1 + 0.1, 0.4)
    num = f"{LIVED_SHARE1:.1f}"
    text(d, (1070, 400), num, int(150 * sc), alpha=ramp(t, t1, 0.25))
    text(d, (1090 + font(int(150 * sc)).getlength(num), 480), "%", 80, alpha=ramp(t, t1, 0.25))
    ea = ramp(t, at(4, "アッテ"), 0.3)
    s = pop(t, at(4, "アッテ"), 0.4)
    text(d, (960, 440), "=", int(130 * s), fill=c.YELLOW, anchor="mm", alpha=ea, stroke=6)
    return im


# ---------------------------------------------------------------- E, G: bars from 0
X0, FULL, BH = 420, 1300, 130


def bar_row(d, y, label, val, col, a, prog, big=None, big_a=1.0):
    text(d, (X0, y - 60), label, 44, alpha=a, bold=True)
    hbar(d, X0, y, FULL, val, BH, col, a, prog)
    xe = X0 + FULL * val / 100 * prog
    if a > 0.01 and prog > 0.02:
        text(d, (xe + 22, y + BH / 2), f"{val * prog:.1f}%" if big is None else big, 90 if big is None else 100,
             anchor="lm", alpha=a * big_a, stroke=6)


def scene_E(t):
    im, d = new()
    text(d, (72, 90), "人が住んでいない陸地の割合", 58, alpha=ramp(t, at(5), 0.4))
    axis(d, X0, 760, FULL, ramp(t, at(5), 0.4))
    a1 = ramp(t, at(5), 0.4)
    hi2 = ramp(t, at(5, "ヒャクゴジュウ"), 0.3)
    col1 = tuple(int(c.HILITE[k] + (c.GREY[k] - c.HILITE[k]) * hi2) for k in range(3))
    bar_row(d, 330, "1 km 四方のマス", SHARE1, col1, a1, ease((t - at(5)) / 0.8))
    a2 = ramp(t, at(5, "ヒャクゴジュウ"), 0.4)
    bar_row(d, 560, "250 m 四方のマス", SHARE250, c.HILITE, a2, ease((t - at(5, "ナナジュウ")) / 1.3))
    return im


def scene_G(t):
    im, d = new()
    text(d, (72, 90), "人が住む陸地の割合", 58, alpha=ramp(t, at(7), 0.4))
    axis(d, X0, 760, FULL, ramp(t, at(7), 0.4))
    h1 = ramp(t, at(7, "ゴワリニ"), 0.3) * (1 - ramp(t, at(7, "ニワリニ"), 0.3))
    h2 = ramp(t, at(7, "ニワリニ"), 0.3)
    mix = lambda h: tuple(int(c.GREY[k] + (c.HILITE[k] - c.GREY[k]) * h) for k in range(3))
    g = ease((t - at(7, "モノサシ")) / 0.9)
    bar_row(d, 330, "1 km 四方のマス", LIVED_SHARE1, mix(h1), ramp(t, at(7), 0.4), g,
            big="約5割", big_a=ramp(t, at(7, "ゴワリニ"), 0.25))
    bar_row(d, 560, "250 m 四方のマス", LIVED_SHARE250, mix(h2), ramp(t, at(7, "モノサシ") - 0.2, 0.4), g,
            big="約2割", big_a=ramp(t, at(7, "ニワリニ"), 0.25))
    return im


# ---------------------------------------------------------------- F: a house at the edge of a 1 km square
HOUSE = c.irasutoya("house_2f.png", 104)


def scene_F(t):
    im, d = new()
    S = 520
    lx, rx, y0 = 250, 1150, 230
    la = ramp(t, at(6), 0.4)
    text(d, (lx + S / 2, y0 - 36), "1 km 四方のマス", 52, anchor="ms", alpha=la)
    text(d, (rx + S / 2, y0 - 36), "250 m 四方のマス", 52, anchor="ms", alpha=ramp(t, at(6, "ハシニ") - 0.6, 0.4))
    T_FILL = at_exact(6, "マス")
    fa = ramp(t, T_FILL, 0.4)
    for x in (lx, rx):
        d.rectangle((x, y0, x + S, y0 + S), fill=c.EMPTY + (255,), outline=(0, 0, 0, 255), width=4)
    # left: the whole square turns red-brown
    d.rectangle((lx + 2, y0 + 2, lx + S - 2, y0 + S - 2), fill=c.LIVED + (int(255 * fa),))
    d.rectangle((lx, y0, lx + S, y0 + S), outline=(0, 0, 0, 255), width=4)
    # right: 4 x 4 small squares, only the one with the house turns
    cs = S / 4
    ra = ramp(t, at(6, "ハシニ") - 0.6, 0.5)
    d.rectangle((rx + 3 * cs + 2, y0 + 3 * cs + 2, rx + S - 2, y0 + S - 2), fill=c.LIVED + (int(255 * fa),))
    for k in range(5):
        d.line((rx + k * cs, y0, rx + k * cs, y0 + S), fill=(0, 0, 0, int(255 * ra)), width=3)
        d.line((rx, y0 + k * cs, rx + S, y0 + k * cs), fill=(0, 0, 0, int(255 * ra)), width=3)
    d.rectangle((rx, y0, rx + S, y0 + S), outline=(0, 0, 0, 255), width=4)
    # the house, on the edge (bottom right) of both
    ha = ramp(t, at(6, "イエガ"), 0.3)
    if ha > 0.01:
        s = pop(t, at(6, "イエガ"), 0.45)
        hh = HOUSE.resize((int(HOUSE.width * s), int(HOUSE.height * s)), Image.LANCZOS)
        hh = c.fade(hh, ha)
        for x in (lx, rx):
            cx, cy = x + S - 65, y0 + S - 65
            im.paste(hh, (int(cx - hh.width / 2), int(cy - hh.height / 2)), hh)
        ya = at(6, "ハシニ") + 0.0
    # pointing at the house on the word 端に
    pa = ramp(t, at(6, "ハシニ"), 0.3) * (1 - ramp(t, T_FILL, 0.3))
    if pa > 0.01:
        for x in (lx, rx):
            cx, cy = x + S - 65, y0 + S - 65
            half = 65 if x == rx else 78
            d.rectangle((cx - half, cy - half, cx + half, cy + half), outline=c.YELLOW + (int(255 * pa),), width=7)
    mini_legend(d, 380, 776, la, labels=("人が住むマス", "誰も住んでいない陸地"))
    return im


# ---------------------------------------------------------------- H, I: points and circles on the hills west of Tokyo
V_DOT = (TOKYO["lon"], TOKYO["lat"], 7000.0)
_dots = {}


def dots_layer():
    """A transparent layer with a dark dot at the centre of every land 250 m pixel in V_DOT."""
    if "l" in _dots:
        return _dots["l"]
    v = V_DOT
    k = math.cos(math.radians(v[1]))
    dlat, dlon = H / 2 / v[2], W / 2 / (v[2] * k)
    i0, i1 = int((c.LAT1 - (v[1] + dlat)) * 480) - 1, int((c.LAT1 - (v[1] - dlat)) * 480) + 1
    j0, j1 = int((v[0] - dlon - c.LON0) * 320) - 1, int((v[0] + dlon - c.LON0) * 320) + 1
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(layer)
    for i in range(i0, i1):
        for j in range(j0, j1):
            if cells[i, j] == 0:
                continue
            x, y = c.CellMap.px(v, c.LON0 + (j + 0.5) / 320, c.LAT1 - (i + 0.5) / 480)
            if 0 <= x < W and 0 <= y < H:
                dd.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 255, 255, 255))
                dd.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(22, 22, 29, 255))
    _dots["l"] = layer
    return layer


def scene_H(t):
    z1 = at(8, "ニヒャク") + 0.2
    u = (t - (at(8) + 0.3)) / (z1 - at(8) - 0.3)
    v = c.JAPAN if u <= 0 else V_DOT if u >= 1 else c.lerp_view(c.JAPAN, V_DOT, u)
    im = mview(v) if u <= 0 or u >= 1 else MAP.view(*v).convert("RGB")
    s0, s1 = at(8, "クギルト"), at(8, "ゴヒャク") + 0.3
    if t > s0:
        layer = dots_layer()
        xs = int(W * ease((t - s0) / (s1 - s0)))
        part = layer.crop((0, 0, xs, H))
        im.paste(part, (0, 0), part)
    d = ImageDraw.Draw(im, "RGBA")
    mini_legend(d, 72, 60)
    ca = ramp(t, at(8, "ニヒャク"), 0.35)
    if t < at(8, "ゴヒャク") - 0.3:
        c.card(d, 72, 250, "250 m おきの点", None, ca, size=56)
    else:
        sc = pop(t, at(8, "ゴヒャク"), 0.4)
        c.card(d, 72, 250, "585万個の点", None, ramp(t, at(8, "ゴヒャク") - 0.3, 0.3), size=int(66 * sc))
    return im


PTS = [(139.0609, 35.8514), (138.8984, 35.8556), (TOKYO["lon"], TOKYO["lat"])]
_ci = {}


def pts_info():
    if not _ci:
        for n, (lo, la) in enumerate(PTS):
            r, blk = nearest(cells, lo, la, 2, 12)
            _ci[n] = (r, blk)
    return _ci


def scene_I(t):
    v = V_DOT
    im = mview(v)
    layer = dots_layer()
    im.paste(layer, (0, 0), layer)
    d = ImageDraw.Draw(im, "RGBA")
    mini_legend(d, 72, 60)
    info = pts_info()
    T = [at(9, "テンカラ"), at(9, "ダレモ"), at(9, "エンノ") + 0.2]
    G = [(at(9, "キョリオ"), 1.2), (at(9, "ダレモ") + 0.35, 0.9), (at(9, "ハンケエ") - 0.5, 1.2)]
    for n, (lo, la) in enumerate(PTS):
        if t < T[n]:
            continue
        r, blk = info[n]
        g0, gd = G[n]
        gu = ease((t - g0) / gd)
        fp = 0.4 if (n < 2 and t > T[n + 1] - 0.1) else 1.0
        cx, cy = c.CellMap.px(v, lo, la)
        if n == 0 and gu <= 0 and t > at(9, "ヒトノ"):
            ring_cell(d, v, blk, ramp(t, at(9, "ヒトノ"), 0.3))
        if gu > 0:
            circle(d, v, lo, la, r * gu, alpha=fp, width=16)
        dot(d, cx, cy, ramp(t, T[n], 0.3) * fp, r=13)
        if gu >= 1:
            ring_cell(d, v, blk, fp)
            tp, ce = touch_point(v, lo, la, blk)
            d.line((ce[0], ce[1], tp[0], tp[1]), fill=c.YELLOW + (int(255 * fp),), width=9)
            if n == 0:
                la_ = ramp(t, at(9, "ソノ"), 0.3) * (1 - ramp(t, T[1] - 0.2, 0.4))
                mx, my = (ce[0] + tp[0]) / 2, (ce[1] + tp[1]) / 2
                text(d, (mx - 40, my + 70), "この距離が、", 56, fill=c.YELLOW, anchor="ra", alpha=la_, stroke=7)
                text(d, (mx - 40, my + 132), "円の半径", 56, fill=c.YELLOW, anchor="ra", alpha=la_, stroke=7)
    ea = ramp(t, at(9, "ハンケエ") + 0.9, 0.4)
    if ea > 0.01:
        cx, cy = c.CellMap.px(v, *PTS[2])
        rpx = info[2][0] / 110.95 * v[2]
        text(d, (cx, cy - rpx - 34), "誰も住んでいない円", 56, anchor="ms", alpha=ea, stroke=7)
    return im


# ---------------------------------------------------------------- J1: a circle does not go out to sea (a schema)
def scene_J1(t):
    im, d = new()
    cxm, R = 960, 190
    coast = lambda x: 506 + 14 * (1 - math.cos((x - cxm) / 70))
    d.rectangle((0, 0, W, H), fill=c.SEA + (255,))
    land = [(0, 0), (W, 0)] + [(x, coast(x)) for x in range(W, -1, -8)]
    d.polygon(land, fill=c.EMPTY + (255,))
    for (x, y) in ((250, 70), (1560, 120), (1160, 40)):             # inhabited squares, far away on the land
        d.rectangle((x, y, x + 60, y + 60), fill=c.LIVED + (255,), outline=(0, 0, 0, 255), width=3)
    cy = 506 - R
    g = ease((t - at(10, "エンワ")) / 1.0)
    if g > 0:
        c.CellMap.circle(d, (0, 0, 1), 0, 0, 0)       # (no-op, keeps the import used)
    r = R * g
    if r > 2:
        for wdt, col in ((16, (0, 0, 0, 200)), (10, c.RED + (255,))):
            d.ellipse((cxm - r, cy - r, cxm + r, cy + r), outline=col, width=wdt)
    sa = ramp(t, at(10, "ウミニ") - 0.2, 0.4)
    text(d, (260, 760), "海", 120, fill=c.PALE, alpha=sa, stroke=6)
    ta = ramp(t, at(10, "ウミニ"), 0.3)
    if ta > 0.01 and g >= 1:
        d.ellipse((cxm - 22, 506 - 22, cxm + 22, 506 + 22), outline=c.YELLOW + (int(255 * ta),), width=6)
    # the circle that would go out to sea: dashed, grey, crossed out
    ga = ramp(t, at(10, "デテワ"), 0.4)
    if ga > 0.01:
        R2 = 285
        cy2 = 506 - R + (R2 - R) * 0.0
        cy2 = 440
        for k in range(0, 360, 8):
            a0, a1 = math.radians(k), math.radians(k + 4.5)
            d.arc((cxm - R2, cy2 - R2, cxm + R2, cy2 + R2), k, k + 4.5, fill=(210, 214, 224, int(255 * ga)), width=8)
        xa = ramp(t, at(10, "イケマセン"), 0.3)
        text(d, (cxm, cy2 + R2 + 80), "×", int(150 * (0.6 + 0.4 * xa)), fill=c.GREY, anchor="mm", alpha=xa, stroke=6)
        text(d, (cxm + 130, cy2 + R2 + 80), "海に出ない", 54, fill=c.WHITE, anchor="lm", alpha=xa, stroke=6)
    return im


# ---------------------------------------------------------------- J2: a lake inside the circle (the opening's Tokuyama cut)
TK = None


def scene_J2(t, t0):
    global TK
    if TK is None:
        TK = c.opening_cut("tokuyama")
    im = c.aerial_frame(TK, t0 - 100 / FPS, t).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    c.card(d, 72, 90, "湖は、円の中に入ってよい", "岐阜県の円と、徳山湖", ramp(t, at(10, "ミズウミ"), 0.4), size=52)
    return im


# ---------------------------------------------------------------- K: Chiba port
V_CHIBA = (140.02, 35.40, 1700.0)
_chiba = {}
CHIBA_WATER = HERE / "out" / "chiba_water.json"      # estat-boundary-2020 small areas with HCODE 8154 near Tokyo Bay


def chiba():
    if _chiba:
        return _chiba
    import json
    rings = json.loads(CHIBA_WATER.read_text())
    arr = np.array(cells)
    i0, j0 = pix(139.6, 35.9)
    i1, j1 = pix(140.4, 35.15)
    i0, j0, i1, j1 = int(i0), int(j0), int(i1) + 1, int(j1) + 1
    m = Image.new("L", (j1 - j0, i1 - i0), 0)
    dm = ImageDraw.Draw(m)
    for ring in rings:
        dm.polygon([(pix(lo, la)[1] - j0, pix(lo, la)[0] - i0) for lo, la in ring], fill=255)
    mask = np.asarray(m) > 0
    sub = arr[i0:i1, j0:j1]
    water = mask & (sub == 0)
    sub[water] = 1                                        # the 8154 water areas counted as land (the first attempt)
    _chiba["before"] = c.CellMap(arr)
    best = None
    ys, xs = np.nonzero(water)
    for y, x in zip(ys[::3], xs[::3]):
        lo, la = c.LON0 + (x + j0 + 0.5) / 320, c.LAT1 - (y + i0 + 0.5) / 480
        if lo < 139.88:                                   # the Chiba side of the bay
            continue
        a = nearest(arr, lo, la, 2, 25)
        b = nearest(arr, lo, la, 0, 25)
        r = min(a[0] if a else 99, b[0] if b else 99)
        if best is None or r > best[0]:
            best = (r, lo, la)
    _chiba["best"] = best
    print("chiba failure circle", best, "water pixels", int(water.sum()))
    return _chiba


def scene_K(t):
    ci = chiba()
    v = V_CHIBA
    real = mview(v)
    key = ("before",)
    if key not in _views:
        _views[key] = ci["before"].view(*v).convert("RGB")
    before = _views[key].copy()
    u = ease((t - (at(11, "ノゾイテ") - 0.6)) / 0.5)
    base = fadeto(before, real, u)
    d = ImageDraw.Draw(base, "RGBA")
    r, lo, la = ci["best"]
    px, py = c.CellMap.px(v, lo, la)
    rpx = r / 110.95 * v[2]
    T_MIN = at(11, "ミナトノ")
    if u < 1:
        a = 1 - u
        ya = ramp(t, T_MIN, 0.4) * a
        if ya > 0.01:                                     # the water that was counted as land, tinted yellow
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            diff = np.any(np.asarray(before) != np.asarray(real), axis=2)
            mk = Image.fromarray((diff * int(120 * ya)).astype(np.uint8))
            ov.paste(Image.new("RGBA", (W, H), c.YELLOW + (255,)), (0, 0), mk)
            base.paste(ov, (0, 0), ov)
            d = ImageDraw.Draw(base, "RGBA")
        g = ease((t - at(11, "チバケンデ")) / 1.2)
        if g > 0:
            circle(d, v, lo, la, r * g, alpha=a, width=12)
            dot(d, px, py, a)
        xa = ramp(t, at(11, "シマイマシタ"), 0.3) * a
        if xa > 0.01:
            text(d, (px, py), "×", int(rpx * 1.5), fill=c.GREY, anchor="mm", alpha=xa, stroke=8)
        # labels, one at a time (never two at once, and clear of the circle)
        la1 = ramp(t, at(11, "チバコオノ"), 0.3) * (1 - ramp(t, at(11, "チバケンデ"), 0.3)) * a
        text(d, (px + rpx + 30, py + 70), "千葉港", 64, anchor="lm", alpha=la1, stroke=7)
        la2 = ramp(t, at(11, "チバケンデ") + 1.2, 0.3) * (1 - ramp(t, T_MIN - 0.1, 0.3)) * a
        text(d, (px + rpx + 30, py - 20), "千葉県でいちばん大きな円", 52, anchor="lm", alpha=la2, stroke=7)
        text(d, (px + rpx + 30, py + 44), "(失敗)", 52, fill=c.GREY, anchor="lm", alpha=la2, stroke=7)
        la3 = ramp(t, T_MIN, 0.3) * a
        text(d, (px + rpx + 30, py), "港や湾の水面", 64, fill=c.YELLOW, anchor="lm", alpha=la3, stroke=7)
    if u > 0:                                             # after: the real map, the real biggest circle of Chiba
        p = RANK["prefectures_land"]["12"][0]
        gg = ease((t - at(11, "ハカリナオシ")) / 0.9)
        circle(d, v, p["lon"], p["lat"], p["r_land_1km"] * gg, alpha=u, width=8,
               label=f"直径 {c.diameter(p['r_land_1km'])} km" if gg >= 1 else None, size=52)
    mini_legend(d, 72, 60)
    return base


# ---------------------------------------------------------------- L: the Northern Territories (N03 outlines)
V_NT = (145.5, 44.1, 360.0)
N03_HOKKAIDO = c.N03 / "N03-21_01_210101.geojson"
NT_VILLAGES = ("色丹村", "泊村", "留夜別村", "留別村", "紗那村", "蘂取村")
NT_CACHE = HERE / "out" / "nt_islands.json"
_nt = {}


def nt_rings():
    """Outer rings (lon, lat) of the Northern Territories from N03: the six villages, and Nemuro city's islands
    east of 145.95 E (the Habomai islands)."""
    import json
    if NT_CACHE.exists():
        return json.loads(NT_CACHE.read_text())
    gj = json.loads(N03_HOKKAIDO.read_text())
    out = []
    for ft in gj["features"]:
        name = ft["properties"]["N03_004"]
        g = ft["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for pl in polys:
            ring = pl[0]
            if name in NT_VILLAGES or (name == "根室市" and min(x for x, _ in ring) > 145.95):
                out.append([[round(x, 4), round(y, 4)] for x, y in ring])
    NT_CACHE.write_text(json.dumps(out))
    return out


def nt_layers():
    if "m" not in _nt:
        rings = nt_rings()
        m = Image.new("L", (W, H), 0)
        dm = ImageDraw.Draw(m)
        edge = Image.new("L", (W, H), 0)
        de = ImageDraw.Draw(edge)
        for ring in rings:
            xy = [c.CellMap.px(V_NT, lo, la) for lo, la in ring]
            dm.polygon(xy, fill=255)
            de.line(xy + [xy[0]], fill=255, width=4)
        hatch = Image.new("L", (W, H), 0)
        dh = ImageDraw.Draw(hatch)
        for k in range(-H, W, 16):
            dh.line((k, H, k + H, 0), fill=255, width=4)
        _nt["m"], _nt["e"], _nt["h"] = m, edge, hatch
    return _nt


def scene_L(t):
    im = mview(V_NT)
    nt = nt_layers()
    a = ramp(t, at(12, "ホッポオ"), 0.5)
    mk = np.asarray(nt["m"], np.float32) / 255
    im.paste(Image.new("RGB", (W, H), c.SEA), (0, 0), Image.fromarray((mk * a * 255).astype(np.uint8)))
    hm = Image.fromarray((mk * np.asarray(nt["h"], np.float32) * a).astype(np.uint8))
    im.paste(Image.new("RGB", (W, H), c.PALE), (0, 0), hm)
    im.paste(Image.new("RGB", (W, H), c.YELLOW), (0, 0), Image.fromarray((np.asarray(nt["e"], np.float32) * a).astype(np.uint8)))
    d = ImageDraw.Draw(im, "RGBA")
    mini_legend(d, 72, 60)
    la = ramp(t, at(12, "ホッポオ"), 0.4)
    text(d, (1290, 120), "北方領土", 76, fill=c.YELLOW, anchor="mm", alpha=la, stroke=7)
    ka = ramp(t, at(12, "コクセエ"), 0.4)
    c.card(d, 72, 250, "国勢調査の対象外", "住む人の数が、分からない", ka, size=52)
    ca = ramp(t, at(12, "エンノ"), 0.4)
    c.card(d, 72, 470, "円の候補に入れていない", None, ca, size=52)
    return im


# ---------------------------------------------------------------- the timeline
def scenes():
    bJ = at(10, "ミズウミ") - 0.1
    return [
        (0.0, at(2), scene_A, c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND)),
        (at(2), at(3), scene_B, c.credits(c.CREDIT_CENSUS + " (行の例はメッシュコード 53383343〜48)")),
        (at(3), at(4), scene_C, c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND)),
        (at(4), at(5), scene_D, c.credits(c.CREDIT_CENSUS, CREDIT_NATION)),
        (at(5), at(6), scene_E, c.credits(c.CREDIT_CENSUS + " (250 mメッシュ集計も同じ調査)")),
        (at(6), at(7), scene_F, c.credits("マスと家は模式図", c.CREDIT_IRASUTOYA)),
        (at(7), at(8), scene_G, c.credits(c.CREDIT_CENSUS)),
        (at(8), at(9), scene_H, c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND)),
        (at(9), at(10), scene_I, c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND)),
        (at(10), bJ, scene_J1, c.credits("海と円は模式図")),
        (bJ, at(11), None, c.credits(c.CREDIT_MAP)),
        (at(11), at(12), scene_K, c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND)),
        (at(12), 1e9, scene_L, c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND, c.CREDIT_N03)),
    ]


SC = None


def base_at(i, t):
    s = SC[i]
    if s[2] is None:
        return scene_J2(t, s[0])
    return s[2](t)


def frame(t):
    global SC
    if SC is None:
        SC = scenes()
    i = next(k for k, s in enumerate(SC) if s[0] <= t < s[1]) if t < SC[-1][1] else len(SC) - 1
    im = base_at(i, t)
    if i > 0 and t - SC[i][0] < 0.3:
        im = fadeto(base_at(i - 1, SC[i][0] - 0.01), im, (t - SC[i][0]) / 0.3)
    d = ImageDraw.Draw(im, "RGBA")
    c.subtitles(d, t, ch)
    c.credit_bar(d, SC[i][3])
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    a = ap.parse_args()
    if a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch01.mp4"))


if __name__ == "__main__":
    main()
