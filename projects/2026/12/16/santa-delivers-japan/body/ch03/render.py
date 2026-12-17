"""Chapter 3 (順番をどう決めるか). Script: ../../script.md, section "3."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch03.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (cross-faded): the map and the question, five points and their tours, the growth of the number of orders and the
field of zeros, 49 cities, the convenience stores, the restaurants, a bar chart, the 10 km grid and the two-level road,
and the closing card. Nothing says the road is the shortest; the closing card says it cannot be proved.
"""
from __future__ import annotations

import argparse
import itertools
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as c  # noqa: E402

ch = c.Chapter(3)
W, H = c.W, c.H
CREDIT_TSP = "TSP の記録: ウォータールー大学 (math.uwaterloo.ca/tsp)"
FADE = 0.5


def L(i, k=None):
    return ch.at(i, k)


# ------------------------------------------------------------------ cached pieces
_cache: dict = {}


def cached(key, fn):
    if key not in _cache:
        _cache[key] = fn()
    return _cache[key]


def runs():
    """The road's parent squares (10 km = the 2nd-mesh size: 7.5' x 5'), in the road's order."""
    def f():
        lon, lat, _, _ = c.route()
        key = np.floor(lon / 0.125).astype(int) * 100000 + np.floor(lat * 12).astype(int)
        br = np.concatenate([[0], np.nonzero(key[1:] != key[:-1])[0] + 1])
        clon = np.add.reduceat(lon, br) / np.diff(np.concatenate([br, [len(lon)]]))
        clat = np.add.reduceat(lat, br) / np.diff(np.concatenate([br, [len(lon)]]))
        return br, clon, clat, key[br]
    return cached("runs", f)


def jp():
    return cached("jp", lambda: c.FlatMap(134.0, 34.6, 4500.0, veil=0.55))


def jp_dim():
    return cached("jpdim", lambda: c.FlatMap(134.0, 34.6, 4500.0, veil=0.78))


def jp_full_road():
    def f():
        m = jp()
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        m.road(ImageDraw.Draw(im, "RGBA"), None, width=1)
        return im
    return cached("jproad", f)


def jp_coarse(upto):
    m = jp()
    br, clon, clat, _ = runs()
    x, y = m.xy(clon, clat)
    pts = list(zip(x.tolist(), y.tolist()))[:max(2, upto + 1)]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(im, "RGBA").line(pts, fill=c.RED + (255,), width=3, joint="curve")
    return im


def jp_grid():
    def f():
        m = jp()
        br, clon, clat, key = runs()
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im, "RGBA")
        for k in key.tolist():
            a, b = divmod(k, 100000)
            x0, y0 = m.xy(a * 0.125, b / 12)
            x1, y1 = m.xy((a + 1) * 0.125, (b + 1) / 12)
            d.rectangle((x0, y1, x1, y0), outline=(255, 255, 255, 120))
        return im
    return cached("jpgrid", f)


KANTO = (139.62, 35.66, 42.0)


def kanto():
    return cached("kanto", lambda: c.FlatMap(*KANTO, veil=0.8))


def kids_outline(m):
    lon, lat, _, _ = c.route()
    x, y = m.xy(lon, lat)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    hw = m.ppd / 80 / 2 * 0.9
    hh = m.ppd / m.k / 120 / 2 * 0.9
    for xi, yi in zip(x.tolist(), y.tolist()):
        if -20 < xi < W + 20 and -20 < yi < H + 20:
            dd.rectangle((xi - hw, yi - hh, xi + hw, yi + hh), outline=c.YELLOW + (120,), width=1)
    return im


def kanto_layers():
    """(base+squares, grid, in-view groups of road indices)"""
    def f():
        m = kanto()
        base = m.base().convert("RGB")
        base.paste(kids_outline(m), (0, 0), kids_outline(m))
        grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(grid, "RGBA")
        w0, s0, e0, n0 = m.lonlat_box()
        for a in range(int(w0 / 0.125) - 1, int(e0 / 0.125) + 2):
            x, _ = m.xy(a * 0.125, 0)
            d.line((x, 0, x, H), fill=(255, 255, 255, 110), width=2)
        for b in range(int(s0 * 12) - 1, int(n0 * 12) + 2):
            _, y = m.xy(0, b / 12)
            d.line((0, y, W, y), fill=(255, 255, 255, 110), width=2)
        lon, lat, _, _ = c.route()
        x, y = m.xy(lon, lat)
        on = np.nonzero((x > -30) & (x < W + 30) & (y > -30) & (y < H + 30))[0]
        groups, cur = [], [on[0]]
        for i in on[1:]:
            if i == cur[-1] + 1:
                cur.append(i)
            else:
                groups.append(cur)
                cur = [i]
        groups.append(cur)
        groups = [(g[0], list(zip(x[g].tolist(), y[g].tolist()))) for g in groups if len(g) > 1]
        return base, grid, groups, on
    return cached("kantol", f)


def kanto_coarse():
    m = kanto()
    br, clon, clat, _ = runs()
    x, y = m.xy(clon, clat)
    ok = (x > -400) & (x < W + 400) & (y > -400) & (y < H + 400)
    return list(zip(x[ok].tolist(), y[ok].tolist()))


def zero_field():
    def f():
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im, "RGBA")
        n = 0
        for yy in range(0, H, 13):
            for xx in range(0, W, 12):
                d.text((xx, yy), "0", font=c.font(15, True), fill=(205, 214, 232, 170))
                n += 1
        return im, n
    return cached("zeros", f)


# ------------------------------------------------------------------ small helpers
def panel(d, box, a=1.0):
    c.card(d, box, a)


def paste(im, layer, a=1.0, xy=(0, 0)):
    """im is RGB (ImageDraw on an RGBA image replaces alpha instead of blending, so scenes work in RGB)."""
    layer = c.fade(layer, a) if a < 1 else layer
    im.paste(layer, xy, layer)


def rgbcanvas():
    im = Image.new("RGB", (W, H), c.DARK)
    return im, ImageDraw.Draw(im, "RGBA")


def centered_card(d, cx, cy, w, h, a=1.0):
    panel(d, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), a)


def scaled_text(d, xy, s, size, t, t0, **kw):
    """A big number that pops in at t0."""
    sc = c.pop(t, t0)
    c.text(d, xy, s, int(size * sc), alpha=c.ramp(t, t0, 0.2), **kw)


# ------------------------------------------------------------------ S0 the question on the map
def s0(t):
    m = jp()
    im = m.base().convert("RGB")
    dim = c.ramp(t, L(0, "ソノ"), 0.6)
    paste(im, m.children())
    # the road drawn in one stroke while the narration says "1本の道"
    u = c.ease((t - L(0, "イッポンノ")) / 1.6)
    if u > 0:
        n = len(c.route()[0])
        m.road(ImageDraw.Draw(im, "RGBA"), upto=max(1, int(u * (n - 1))), width=2)
    d = ImageDraw.Draw(im, "RGBA")
    if dim > 0:
        d.rectangle((0, 0, W, H), fill=c.DARK + (int(150 * dim),))
    # the count of squares
    a = c.ramp(t, L(0, "ジュウ"), 0.4)
    d.rounded_rectangle((80, 60, 780, 250), 16, fill=(22, 22, 29, int(220 * a)), outline=(120, 140, 180, int(255 * a)), width=2)
    d.rounded_rectangle((110, 120, 150, 160), 6, fill=c.YELLOW + (int(255 * a),))
    c.text(d, (170, 106), "子どものいるマス", 44, alpha=a, bold=True)
    c.text(d, (110, 205), "127,058 個", 80 if t < L(0, "マスオ") else int(80 * c.pop(t, L(0, "マスオ"))), alpha=a, bold=True, anchor="lm")
    if dim > 0:
        who = c.irasutoya("businessman_question.png", 560)
        yb = 190 + c.bob(t, 0.0, 8)
        s = c.pop(t, L(0, "ソノ"))
        who = who.resize((int(who.width * s), int(who.height * s)))
        paste(im, who, dim, (1330 - who.width // 2, yb))
        centered_card(d, 760, 470, 760, 220, dim)
        c.text(d, (760, 420), "サンタの道の", 56, anchor="mm", alpha=dim, bold=True)
        c.text(d, (760, 500), "回る順番は、どう決める？", 66, anchor="mm", alpha=dim, bold=True)
    return im


# ------------------------------------------------------------------ S1 five points
PTS5 = [(250, 380), (560, 220), (800, 470), (640, 760), (300, 700)]
CX1 = 120   # diagram offset x


def tours5():
    ts = []
    for p in itertools.permutations(range(1, 5)):
        if p[0] < p[-1]:
            ts.append((0,) + p)
    return ts


def tour_len(tr, pts):
    return sum(math.dist(pts[tr[i]], pts[tr[(i + 1) % len(tr)]]) for i in range(len(tr)))


def s1(t):
    im, d = rgbcanvas()
    pts = [(x + CX1, y) for x, y in PTS5]
    ts = tours5()
    best = min(ts, key=lambda tr: tour_len(tr, pts))
    t_cycle0, t_best = L(1, "ゼンブノ"), L(1, "イチバン")
    a_all = c.ramp(t, t_cycle0, 0.3)
    if t < t_best:
        k = int((t - t_cycle0) / 0.32) % len(ts) if t >= t_cycle0 else 0
        tr = ts[k]
        for i in range(5):
            d.line([pts[tr[i]], pts[tr[(i + 1) % 5]]], fill=c.GREY + (int(230 * a_all),), width=6)
    else:
        for tr in ts:
            for i in range(5):
                d.line([pts[tr[i]], pts[tr[(i + 1) % 5]]], fill=c.GREY + (50,), width=3)
        u = c.ramp(t, t_best, 0.5)
        for i in range(5):
            d.line([pts[best[i]], pts[best[(i + 1) % 5]]], fill=c.HILITE + (int(255 * u),), width=10)
    for j, (x, y) in enumerate(pts):
        r = 26 * (c.pop(t, L(1, "チテンオ") + 0.08 * j) if j else c.pop(t, L(1, "チテンオ")))
        d.ellipse((x - r, y - r, x + r, y + r), fill=c.WHITE + (255,), outline=c.DARK + (255,), width=4)
    # the start point
    a = c.ramp(t, L(1, "シュッパツテンニ"), 0.3)
    x, y = pts[0]
    c.text(d, (x, y + 56), "出発点", 44, anchor="mm", alpha=a, bold=True, stroke=3)
    # right panel
    a = c.ramp(t, L(1, "マワッテ"), 0.35)
    centered_card(d, 1420, 400, 760, 300, a)
    c.text(d, (1420, 320), "5つの点を回る順番は", 48, anchor="mm", alpha=a, bold=True)
    c.text(d, (1420, 430), f"{len(ts)} 通り", int(120 * c.pop(t, L(1, "マワッテ"))), anchor="mm", alpha=a, bold=True)
    a = c.ramp(t, t_best, 0.4)
    centered_card(d, 1420, 700, 760, 130, a)
    c.text(d, (1420, 700), "いちばん短い道は、どれ？", 54, fill=c.HILITE, anchor="mm", alpha=a, bold=True)
    a = c.ramp(t, L(1, "ジュンカイセエル"), 0.4)
    if a > 0:
        d.rectangle((0, 40, W, 190), fill=(22, 22, 29, int(235 * a)))
        c.text(d, (W / 2, 115), "巡回セールスマン問題", int(104 * c.pop(t, L(1, "ジュンカイセエル"))), anchor="mm", alpha=a, bold=True)
    return im


# ------------------------------------------------------------------ S2 growth and zeros
def ring(n, cx=480, cy=560, r=300):
    return [(cx + r * math.sin(2 * math.pi * i / n), cy - r * math.cos(2 * math.pi * i / n)) for i in range(n)]


def s2(t):
    im, d = rgbcanvas()
    stages = [(5, L(2, "マワル")), (8, L(2, "チテンガ")), (12, L(2, "トテツモナイ")), (16, L(2, "カズニ")), (20, L(2, "ナリマス"))]
    t_forty = L(2, "ヨンマン")
    cur = None
    for n, ts in stages:
        if t >= ts:
            cur = (n, ts)
    t_zero0, t_zero = L(2, "ジュンバンノ", ), L(2, "ゼロガ")
    # find the second ジュンバンノ (the one near 26.6)
    t_zero0 = ch.lines[2]["start"] + [tt for k, tt in ch.phrases[2] if k.startswith("ジュンバンノ")][1]
    ringa = 1 - c.ramp(t, t_forty, 0.4)
    if cur and ringa > 0:
        n, ts = cur
        pts = ring(n)
        for i in range(n):
            for j in range(i + 1, n):
                d.line([pts[i], pts[j]], fill=(205, 214, 232, int(70 * ringa)), width=2)
        for x, y in pts:
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=c.WHITE + (int(255 * ringa),))
        a = ringa
        centered_card(d, 1370, 420, 980, 420, a)
        c.text(d, (1370, 290), f"{n} 個の点を回る順番は", 52, anchor="mm", alpha=a, bold=True)
        orders = math.factorial(n - 1) // 2
        s = f"{orders:,}"
        size = 110 if len(s) <= 7 else 96 if len(s) <= 10 else 70
        c.text(d, (1370, 440), s, int(size * c.pop(t, ts)), fill=c.HILITE, anchor="mm", alpha=a, bold=True)
        c.text(d, (1370, 560), "通り", 52, anchor="mm", alpha=a, bold=True)
    # forty thousand points
    a = c.ramp(t, t_forty, 0.4) * (1 - c.ramp(t, t_zero0 + 0.6, 0.4))
    if a > 0:
        rnd = random.Random(7)
        for _ in range(900):
            x, y = rnd.uniform(60, W - 60), rnd.uniform(80, 800)
            d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=c.WHITE + (int(150 * a),))
        centered_card(d, W / 2, 440, 1000, 320, a)
        c.text(d, (W / 2, 370), "地点が", 56, anchor="mm", alpha=a, bold=True)
        c.text(d, (W / 2, 490), "4万", int(150 * c.pop(t, t_forty)), fill=c.HILITE, anchor="mm", alpha=a, bold=True)
    # the field of zeros
    field, n0 = zero_field()
    u = c.ease((t - t_zero0) / 1.6)
    dimf = 1 - 0.7 * c.ramp(t, L(3, "ゼンブノ"), 0.6)
    if u > 0:
        h = int(H * u)
        layer = field.crop((0, 0, W, h))
        paste(im, layer, dimf)
    a = c.ramp(t, t_zero, 0.3) * (1 - c.ramp(t, L(3, "ゼンブノ"), 0.5))
    if a > 0:
        centered_card(d, W / 2, 470, 1500, 400, a)
        c.text(d, (520, 400), "0 が", 120, anchor="mm", alpha=a, bold=True)
        v = int(160_000 * c.ease((t - t_zero) / 1.6))
        c.text(d, (1040, 420), f"{v:,}", 170, fill=c.WHITE, anchor="mm", alpha=a, bold=True)
        c.text(d, (1480, 420), "個以上", 90, anchor="mm", alpha=a, bold=True)
        c.text(d, (W / 2, 560), "地点が 4万 あるときの、順番の数の桁", 48, fill=c.PALE, anchor="mm", alpha=a)
    a = c.ramp(t, L(3, "ゼンブノ"), 0.5)
    if a > 0:
        centered_card(d, W / 2, 440, 1500, 360, a)
        c.text(d, (W / 2, 370), "全部の順番を試すことは、", 76, anchor="mm", alpha=a, bold=True)
        c.text(d, (W / 2, 490), "どんな計算機にもできない", 96, fill=c.WHITE, anchor="mm", alpha=a * c.ramp(t, L(3, "ドンナ"), 0.4), bold=True)
    return im


# ------------------------------------------------------------------ S4 49 cities
def tour_of(pts):
    order = list(range(len(pts)))
    imp = True
    while imp:
        imp = False
        for i in range(1, len(order) - 1):
            for j in range(i + 1, len(order)):
                a, b = order[i - 1], order[i]
                cc, dd = order[j], order[(j + 1) % len(order)]
                if math.dist(pts[a], pts[cc]) + math.dist(pts[b], pts[dd]) < math.dist(pts[a], pts[b]) + math.dist(pts[cc], pts[dd]) - 1e-9:
                    order[i:j + 1] = reversed(order[i:j + 1])
                    imp = True
    return order


def pts49():
    def f():
        rnd = random.Random(1954)
        pts = [(rnd.uniform(120, 1000), rnd.uniform(240, 780)) for _ in range(49)]
        return pts, tour_of(pts)
    return cached("p49", f)


def s4(t):
    im, d = rgbcanvas()
    pts, order = pts49()
    t0, t1954, t49 = L(4, "スコシズツ"), L(4, "セン"), L(4, "ヨンジュウ")
    n = 49 if t >= t1954 else 5 + int(44 * c.ease((t - L(4, "ソレデモ")) / (t1954 - L(4, "ソレデモ"))))
    shown = list(range(n))
    a_t = c.ramp(t, t49 - 0.2, 0.6)
    if a_t > 0:
        pos = {p: k for k, p in enumerate(order)}
        for k in range(49):
            d.line([pts[order[k]], pts[order[(k + 1) % 49]]], fill=c.HILITE + (int(255 * a_t),), width=5)
    for i in shown:
        x, y = pts[i]
        r = 9 * (c.pop(t, L(4, "ソレデモ") + 0.04 * i, 0.2) if i < 5 else 1)
        d.ellipse((x - r, y - r, x + r, y + r), fill=c.WHITE + (255,))
    a = c.ramp(t, t1954, 0.4)
    centered_card(d, 1440, 330, 700, 280, a)
    c.text(d, (1440, 330), "1954年", int(130 * c.pop(t, t1954)), anchor="mm", alpha=a, bold=True)
    a = c.ramp(t, t49, 0.3)
    centered_card(d, 1440, 700, 700, 300, a)
    c.text(d, (1250, 700), "49", int(190 * c.pop(t, t49)), fill=c.HILITE, anchor="mm", alpha=a, bold=True)
    c.text(d, (1560, 720), "都市", 90, anchor="mm", alpha=a, bold=True)
    return im


# ------------------------------------------------------------------ S5 convenience stores
def s5(t):
    m = jp_dim()
    im = m.base().convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    a = c.ramp(t, L(5, "カナダノ"), 0.4)
    panel(d, (70, 110, 960, 260), a)
    c.text(d, (110, 185), "カナダ・ウォータールー大学", 58, alpha=a, bold=True, anchor="lm")
    a = c.ramp(t, L(5, "コンビニ"), 0.4)
    panel(d, (70, 290, 960, 500), a)
    c.text(d, (110, 345), "日本のコンビニ", 48, alpha=a, bold=True, anchor="lm")
    c.text(d, (110, 430), "40,426 店", int(120 * c.pop(t, L(5, "ヨンマン"))), fill=c.HILITE, alpha=a, bold=True, anchor="lm")
    a = c.ramp(t, L(5, "アルイテ"), 0.4)
    panel(d, (70, 530, 960, 640), a)
    c.text(d, (110, 585), "歩いて回る道を求めた", 56, alpha=a, bold=True, anchor="lm")
    a = c.ramp(t, L(5, "アルキツズケテ"), 0.4)
    panel(d, (70, 670, 1060, 890), a)
    u = c.ease((t - L(5, "アルキツズケテ")) / (L(5, "ジュウ") - L(5, "アルキツズケテ") + 0.6))
    days = 411 + 18 / 24
    v = days * u
    dd, hh = int(v), int((v - int(v)) * 24)
    big = int(86 * (c.pop(t, L(5, "ミチデス"), 0.3) if t >= L(5, "ミチデス") else 1))
    c.text(d, (110, 735), f"{dd} 日 {hh} 時間", big, alpha=a, bold=True, anchor="lm")
    # a bar of days, with a tick at one year
    x0, x1 = 110, 1020
    sc = (x1 - x0) / 460
    d.rectangle((x0, 840, x0 + v * sc * 1.0, 865), fill=c.HILITE + (int(255 * a),))
    d.line((x0 + 365 * sc, 825, x0 + 365 * sc, 880), fill=c.WHITE + (int(255 * a),), width=4)
    c.text(d, (x0 + 365 * sc, 818), "1年", 40, anchor="mb", alpha=a, bold=True, stroke=3)
    return im


# ------------------------------------------------------------------ S6 restaurants and 10 computers
def s6(t):
    im, d = rgbcanvas()
    a = c.ramp(t, L(6, "インショクテン"), 0.4)
    panel(d, (80, 90, 1000, 470), a)
    c.text(d, (120, 160), "日本の飲食店", 50, alpha=a, bold=True, anchor="lm")
    c.text(d, (120, 320), "102,175 軒", int(130 * c.pop(t, L(6, "ジュウマン"))), fill=c.HILITE, alpha=a, bold=True, anchor="lm")
    a = c.ramp(t, L(6, "ウォオタアルウダイガクノ"), 0.4)
    panel(d, (1040, 90, 1840, 470), a)
    c.text(d, (1080, 140), "ウォータールー大学の計算機", 40, alpha=a, bold=True, anchor="lm")
    tc = L(6, "ジュウダイデ")
    c.text(d, (1080, 420), "10 台", int(110 * c.pop(t, tc)), alpha=a * c.ramp(t, tc, 0.3), bold=True, anchor="lm")
    # the ten machines
    for i in range(10):
        x, y = 1100 + (i % 5) * 140, 205 + (i // 5) * 78
        on = c.ramp(t, tc + 0.07 * i, 0.2)
        blink = 0.5 + 0.5 * math.sin(t * 6 + i)
        d.rounded_rectangle((x, y, x + 120, y + 62), 8, fill=(44, 44, 51, int(255 * a)), outline=(150, 160, 190, int(255 * a)), width=2)
        if on > 0:
            d.ellipse((x + 14, y + 22, x + 34, y + 42), fill=c.HILITE + (int(255 * a * on * (0.6 + 0.4 * blink)),))
        d.line((x + 52, y + 31, x + 104, y + 31), fill=(150, 160, 190, int(255 * a)), width=4)
    # the year
    ty = L(6, "イチネン")
    a = c.ramp(t, ty, 0.4)
    panel(d, (80, 510, 1840, 850), a)
    c.text(d, (120, 570), "計算にかかった月日", 48, alpha=a, bold=True, anchor="lm")
    months = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 1, 2]
    u = c.ease((t - ty) / (L(6, "トカレマシタ") - ty + 0.4))
    bx0, bw = 140, 125
    for i, mo in enumerate(months):
        x = bx0 + i * bw
        fill = c.HILITE if i + 1 <= 11.75 * u + 0.0001 and (i + 1 - 1) < 11.75 * u else (57, 57, 64)
        frac = min(1.0, max(0.0, 11.75 * u - i))
        d.rectangle((x + 3, 660, x + bw - 3, 740), fill=(57, 57, 64, int(255 * a)))
        if frac > 0:
            d.rectangle((x + 3, 660, x + 3 + (bw - 6) * frac, 740), fill=c.HILITE + (int(255 * a),))
        c.text(d, (x + bw / 2, 785), f"{mo}月", 40, alpha=a, bold=True, anchor="mm")
    c.text(d, (1700, 570), "2025年3月12日〜", 40, fill=c.PALE, alpha=a, anchor="rm")
    c.text(d, (1700, 620), "2026年2月23日", 40, fill=c.PALE, alpha=a, anchor="rm")
    ab = c.ramp(t, L(6, "チカクカケテ"), 0.4)
    c.text(d, (1700, 710), "1年近く", int(80 * c.pop(t, L(6, "チカクカケテ"))), alpha=ab, bold=True, anchor="rm")
    return im


# ------------------------------------------------------------------ S7 bars
def s7(t):
    im, d = rgbcanvas()
    rows = [("コンビニ", 40_426, c.GREY, L(7, "ウォオ") if False else L(7, "サンタノ")),
            ("飲食店", 102_175, c.GREY, L(7, "サンタノ") + 0.3),
            ("サンタのマス", 127_058, c.HILITE, L(7, "マスワ"))]
    x0, wmax = 520, 1100
    for i, (name, v, col, ts) in enumerate(rows):
        y = 220 + i * 190
        a = c.ramp(t, ts, 0.3)
        c.text(d, (x0 - 30, y + 60), name, 56, alpha=a, bold=True, anchor="rm")
        w = wmax * v / 127_058 * c.ease((t - ts) / 0.9)
        d.rectangle((x0, y, x0 + w, y + 120), fill=col + (int(255 * a),))
        if t > ts + 0.6:
            c.text(d, (x0 + w + 20, y + 60), f"{v:,}", 60, alpha=c.ramp(t, ts + 0.6, 0.3), bold=True, anchor="lm")
    d.line((x0, 190, x0, 800), fill=c.WHITE + (255,), width=3)
    c.text(d, (x0, 810), "0", 40, anchor="ma", fill=c.PALE)
    a = c.ramp(t, L(7, "サラニ"), 0.4)
    if a > 0:
        panel(d, (380, 800, 1540, 890), a)
        c.text(d, (960, 845), f"サンタのマスは、飲食店より {127_058 - 102_175:,} 個多い", 50, alpha=a, bold=True, anchor="mm")
    return im


# ------------------------------------------------------------------ S8 the grid and the two-level road
def s8_japan(t):
    m = jp()
    im = m.base().convert("RGB")
    paste(im, m.children())
    ga = c.ramp(t, L(8, "ニホンオ"), 0.8)
    paste(im, jp_grid(), ga)
    br, clon, clat, key = runs()
    t0, t1 = L(8, "クカクオ"), L(8, "クカクノ")
    u = c.ease((t - t0) / (t1 - t0 - 0.2))
    if u > 0:
        paste(im, jp_coarse(int(u * (len(br) - 1))))
    d = ImageDraw.Draw(im, "RGBA")
    a = c.ramp(t, L(8, "ジュッキロ"), 0.4)
    panel(d, (70, 110, 960, 360), a)
    c.text(d, (110, 165), "日本を 10キロ四方の区画に分ける", 48, alpha=a, bold=True, anchor="lm")
    c.text(d, (110, 270), "4,078 個", int(130 * c.pop(t, L(8, "ヨンセン"))), fill=c.WHITE, alpha=a, bold=True, anchor="lm")
    a = c.ramp(t, t0, 0.4)
    panel(d, (70, 390, 960, 500), a)
    c.text(d, (110, 445), "区画を回る順番を決める", 52, alpha=a, bold=True, anchor="lm")
    return im


def s8_kanto(t):
    base, grid, groups, on = kanto_layers()
    im = base.copy()
    paste(im, grid)
    d = ImageDraw.Draw(im, "RGBA")
    coarse = kanto_coarse()
    t0, t1 = L(8, "ナカオ"), L(8, "トイテ")
    u = c.ease((t - t0) / (t1 - t0))
    fa = 1 - 0.55 * c.ramp(t, t0, 0.6)
    d.line(coarse, fill=c.RED + (int(255 * fa),), width=8, joint="curve")
    total = sum(len(p) for _, p in groups)
    left = int(u * total)
    for i0, p in groups:
        if left < 2:
            break
        d.line(p[:left], fill=c.RED + (255,), width=5, joint="curve")
        left -= len(p)
    a = c.ramp(t, t0 - 0.2, 0.4)
    panel(d, (70, 110, 960, 220), a)
    c.text(d, (110, 165), "区画の中を回る順番も決める", 52, alpha=a, bold=True, anchor="lm")
    # a 10 km scale bar
    x0, _ = kanto().xy(139.75 - 0.0, 35.7)
    ppk = kanto().ppd / (111.32 * kanto().k)
    d.line((1560, 840, 1560 + 10 * ppk, 840), fill=c.WHITE + (255,), width=6)
    c.text(d, (1560 + 5 * ppk, 800), "10 km", 40, anchor="mm", bold=True, stroke=3)
    return im


def s8(t):
    t_k = L(8, "クカクノ") - 0.2
    if t < t_k:
        return s8_japan(t)
    a = c.ramp(t, t_k, FADE)
    im = s8_japan(min(t, t_k + 0.5))
    if a >= 1:
        return s8_kanto(t)
    return Image.blend(im, s8_kanto(t), a)


# ------------------------------------------------------------------ S9 the whole road, honestly
def s9(t):
    m = jp()
    im = m.base().convert("RGB")
    paste(im, m.children())
    paste(im, jp_full_road())
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 0, W, H), fill=c.DARK + (int(90 * c.ramp(t, L(9, "イチバン"), 0.6)),))
    a = c.ramp(t, L(9, "イチバン"), 0.4)
    panel(d, (70, 110, 1130, 300), a)
    c.text(d, (110, 175), "この方法では、", 50, alpha=a, bold=True, anchor="lm")
    c.text(d, (110, 245), "いちばん短い道だと証明できない", 56, alpha=a, bold=True, anchor="lm")
    a = c.ramp(t, L(9, "ホボ"), 0.4)
    panel(d, (70, 340, 1130, 540), a)
    c.text(d, (110, 400), "サンタの道は、", 50, alpha=a, bold=True, anchor="lm")
    c.text(d, (110, 480), "ほぼ最短の道", int(100 * c.pop(t, L(9, "ホボ"))), fill=c.WHITE, alpha=a, bold=True, anchor="lm")
    return im


# ------------------------------------------------------------------ the chapter
SCENES = [
    (0.0, s0, [c.CREDIT_CENSUS, c.CREDIT_ROUTE, c.CREDIT_EARTH, c.CREDIT_IRASUTOYA]),
    (L(1), s1, []),
    (L(2), s2, []),
    (L(4), s4, [CREDIT_TSP]),
    (L(5), s5, [CREDIT_TSP, c.CREDIT_EARTH]),
    (L(6), s6, [CREDIT_TSP]),
    (L(7), s7, [CREDIT_TSP, c.CREDIT_CENSUS]),
    (L(8), s8, [c.CREDIT_CENSUS, c.CREDIT_ROUTE, c.CREDIT_EARTH]),
    (L(9), s9, [c.CREDIT_CENSUS, c.CREDIT_ROUTE, c.CREDIT_EARTH]),
]
# a scene starts a little before its first line so the cross-fade lands on the narration
STARTS = [0.0] + [max(0.0, a - 0.25) for a, _, _ in SCENES[1:]]


def frame(t: float):
    k = max(i for i, s in enumerate(STARTS) if t >= s)
    fn, creds = SCENES[k][1], SCENES[k][2]
    im = fn(t).convert("RGB")
    if k > 0 and t < STARTS[k] + FADE:
        prev = SCENES[k - 1][1](t).convert("RGB")
        im = Image.blend(prev, im, c.ease((t - STARTS[k]) / FADE))
        creds = creds or SCENES[k - 1][2]
    d = ImageDraw.Draw(im, "RGBA")
    c.subtitles(d, t, ch)
    c.credit_bar(d, c.credits(*creds))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    a = ap.parse_args()
    if a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch03.mp4"))


if __name__ == "__main__":
    main()
