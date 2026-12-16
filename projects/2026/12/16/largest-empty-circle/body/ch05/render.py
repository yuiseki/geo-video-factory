"""Chapter 5 (あなたの県の空白). Script: ../../script.md, section "5."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch05.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (by the narration's lines):
  0-4  map     Japan (CellMap look) with the 47 prefectures' borders; the 47 circles are added north to south,
               each a true-size circle plus a ring marker, "n/47" counter, a ticker of the latest additions on the right,
               a zoom panel on the left that flies to the circle of each prefecture the narration names
               (北海道, 青森, 新潟, 東京 (the circle grows again, 奥多摩町), 神奈川 (丹沢), 埼玉 (秩父)),
               Okinawa (off the map's box) in its own inset.
  5    chart   47 bars of the diameter (from 0), sorted; 千葉, 香川, 大阪 in HILITE on their words
  6    map     千葉県 (CellMap, N03 border), a push to the circle in 鴨川市, the 東京大学千葉演習林 cards
  7-8  chart   two bars: the share of 1 km squares with nobody (千葉 9.5%, 北海道 77.1%), the national 52.4% as a line
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as c  # noqa: E402
from common import W, H, ease, ramp, text, blend, pop  # noqa: E402

ch = c.Chapter(5)
RANK = c.data("rank")
SHARE = RANK["share_uninhabited"]
GEO = HERE / "out" / "geo.json"

PREFS = []
for code in range(1, 48):
    p = dict(RANK["prefectures_land"][str(code)][0])
    p["code"] = code
    p["r"] = p["r_land_1km"]
    p["d"] = 2 * p["r"]
    p["dtxt"] = c.diameter(p["r"])
    p["share"] = SHARE["1km_by_pref"][str(code)] * 100
    PREFS.append(p)
BYCODE = {p["code"]: p for p in PREFS}
BYNAME = {p["pref"]: p for p in PREFS}


def phrase(i, kana, nth=0):
    """Time of the nth accent phrase of line i that starts with kana."""
    k = 0
    for key, t in ch.phrases[i]:
        if key.startswith(kana):
            if k == nth:
                return ch.lines[i]["start"] + t
            k += 1
    raise KeyError((i, kana, nth))


# ---------------------------------------------------------------- the extra geometry (borders, Okinawa), cached once
def prep():
    if GEO.exists():
        return json.loads(GEO.read_text())

    def decimate(ring, tol):
        out = [ring[0]]
        for pt in ring[1:-1]:
            if abs(pt[0] - out[-1][0]) >= tol or abs(pt[1] - out[-1][1]) >= tol:
                out.append(pt)
        out.append(ring[-1])
        return [[round(a, 5), round(b, 5)] for a, b in out]

    geo = {"wide": {}, "chiba": [], "oki": [], "oki_cells": []}
    for code in range(1, 48):
        rings = c.pref_outline(code)
        geo["wide"][str(code)] = [decimate(r, 0.012) for r in rings if len(r) > 3]
        if code == 12:
            geo["chiba"] = [decimate(r, 0.0006) for r in rings if len(r) > 3]
        if code == 47:
            for r in rings:
                if any(123.2 < x < 124.5 and 23.8 < y < 24.9 for x, y in r):
                    geo["oki"].append(decimate(r, 0.0004))
        del rings
    import duckdb
    keys = np.array([int(r[0]) for r in duckdb.connect().execute(
        f"select distinct KEY_CODE from '{c.MESH}' where cast(KEY_CODE as bigint) // 1000000 = 36").fetchall()])
    lat = keys // 1000000 / 1.5 + keys // 1000 % 10 / 12 + keys // 10 % 10 / 120
    lon = keys // 10000 % 100 + 100 + keys // 100 % 10 / 8 + keys % 10 / 80
    ok = (lon > 123.2) & (lon < 124.5) & (lat > 23.8) & (lat < 24.9)
    geo["oki_cells"] = [[float(a), float(b)] for a, b in zip(lon[ok], lat[ok])]
    GEO.parent.mkdir(parents=True, exist_ok=True)
    GEO.write_text(json.dumps(geo))
    return geo


# ---------------------------------------------------------------- a fast version of the opening's CellMap view
class FastMap:
    """The same picture as c.CellMap().view(), cropped and resized from one big RGB image (any output size)."""

    def __init__(self):
        cells = c.cells()
        self.R, self.C = cells.shape
        pal = np.array([c.SEA, c.EMPTY, c.LIVED], np.uint8)
        self.img = Image.fromarray(pal[np.asarray(cells)])

    def view(self, lon, lat, ppd, w=W, h=H):
        k = math.cos(math.radians(lat))
        dlat, dlon = h / 2 / ppd, w / 2 / (ppd * k)
        i0, i1 = (c.LAT1 - (lat + dlat)) * 480, (c.LAT1 - (lat - dlat)) * 480
        j0, j1 = (lon - dlon - c.LON0) * 320, (lon + dlon - c.LON0) * 320
        sx, sy = w / (j1 - j0), h / (i1 - i0)
        can = Image.new("RGB", (w, h), c.SEA)
        bi0, bi1, bj0, bj1 = max(0.0, i0), min(float(self.R), i1), max(0.0, j0), min(float(self.C), j1)
        if bi1 - bi0 < 1e-6 or bj1 - bj0 < 1e-6:
            return can
        x0, y0 = round((bj0 - j0) * sx), round((bi0 - i0) * sy)
        x1, y1 = round((bj1 - j0) * sx), round((bi1 - i0) * sy)
        if x1 <= x0 or y1 <= y0:
            return can
        tile = self.img.resize((x1 - x0, y1 - y0), Image.BOX if sx < 1 else Image.NEAREST, box=(bj0, bi0, bj1, bi1))
        can.paste(tile, (x0, y0))
        return can


def px(view, lon, lat, w=W, h=H):
    clon, clat, ppd = view
    k = math.cos(math.radians(clat))
    return w / 2 + (lon - clon) * ppd * k, h / 2 - (lat - clat) * ppd


def red_circle(d, cx, cy, rpx, alpha=1.0, width=12):
    width = max(3, min(width, int(rpx / 5)))
    for wdt, col in ((width + max(3, width // 2), (0, 0, 0, int(200 * alpha))), (width, c.RED + (int(255 * alpha),))):
        d.ellipse((cx - rpx, cy - rpx, cx + rpx, cy + rpx), outline=col, width=wdt)


def lines(d, view, rings, col, width=1, w=W, h=H):
    for ring in rings:
        pts = [px(view, x, y, w, h) for x, y in ring]
        d.line(pts, fill=col, width=width)


# ---------------------------------------------------------------- timing
T_NAMED = {  # code -> the word that names it
    1: phrase(2, "ホッカイドオワ"), 2: phrase(2, "アオモリ"), 15: phrase(2, "ニイガタ"),
    13: phrase(3, "トオキョオトノ"), 14: phrase(4, "カナガワ"), 11: phrase(4, "サイタマ"),
}
NAMED = sorted(T_NAMED, key=T_NAMED.get)
UNNAMED = sorted([p for p in PREFS if p["code"] not in T_NAMED], key=lambda p: -p["lat"])
ADD = dict(T_NAMED)


def spread(items, a, b):
    for k, p in enumerate(items):
        ADD[p["code"]] = a + (b - a) * k / max(1, len(items) - 1)


spread(UNNAMED[0:4], 17.25, 18.3)
spread(UNNAMED[4:10], 19.75, 21.2)
spread(UNNAMED[10:13], 26.0, 27.6)
spread(UNNAMED[13:], 29.7, 37.35)
assert len(ADD) == 47
ORDER = sorted(ADD, key=ADD.get)
T_END_MAP = ch.at(5, "イチバン") - 0.2          # the map scene ends, the chart follows
T_CHART_END = ch.at(6, "チバケンノ") - 0.15
T_CHIBA_END = ch.at(7, "チバケンワ") - 0.15

# the zoom panel: what each named prefecture shows on its words
PANEL_AT = {  # code -> (the place label's word time or None, label, the diameter's word time)
    1: (None, None, phrase(2, "チョッケイヨンジュウ")),
    2: (None, None, phrase(2, "ニジュウ")),
    15: (None, None, phrase(2, "サンジュッキロ")),
    13: (phrase(3, "オクタマ"), "奥多摩町", phrase(3, "チョッケエ")),
    14: (phrase(4, "タンザワ"), "丹沢", phrase(4, "チョッケエジュウ", 0)),
    11: (phrase(4, "チチブ"), "秩父", phrase(4, "チョッケエジュウ", 1)),
}
PANEL_X, PANEL_Y, PANEL_W, PANEL_H = 50, 370, 580, 500
PANEL_R = 150
WIDE = (134.5, 36.34, 54.0)
RIGHT_X = 1490
OKI = BYCODE[47]

FM = None
GEOD = None
_cache: dict = {}


def wide_base():
    if "wide" not in _cache:
        im = FM.view(*WIDE).convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        for code, rings in GEOD["wide"].items():
            lines(d, WIDE, rings, (230, 236, 250, 120), 1)
        _cache["wide"] = im
    return _cache["wide"]


# ---------------------------------------------------------------- scene A: the 47 circles on the map
def panel_target(code):
    p = BYCODE[code]
    return (p["lon"], p["lat"], PANEL_R * 110.95 / p["r"])


def arc(a, b, u, w=PANEL_W):
    """From view a to view b: the centre slides, the scale changes in log space and dips (zooms out) in the middle if the
    two centres would not both fit."""
    u = min(max(u, 0.0), 1.0)
    e = ease(u)
    lon = a[0] + (b[0] - a[0]) * e
    lat = a[1] + (b[1] - a[1]) * e
    lin = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * e)
    k = math.cos(math.radians((a[1] + b[1]) / 2))
    dist = max(abs(b[0] - a[0]) * k, abs(b[1] - a[1]), 1e-6)
    need = 0.55 * w / dist
    ppd = lin * (min(1.0, need / lin)) ** math.sin(math.pi * u)
    return (lon, lat, ppd)


T_ARRIVE = 0.55


def panel_state(t):
    """(code, view, tw) for the zoom panel at time t, or None."""
    t0 = T_NAMED[NAMED[0]] - 0.2
    if t < t0:
        return None
    prev = None
    for k, code in enumerate(NAMED):
        tw = T_NAMED[code]
        nxt = T_NAMED[NAMED[k + 1]] if k + 1 < len(NAMED) else 1e9
        if t < nxt - 0.2:
            tgt = panel_target(code)
            start = (tgt[0], tgt[1], 100.0) if prev is None else panel_target(prev)
            u = (t - (tw - 0.2)) / (T_ARRIVE + 0.2)
            v = arc(start, tgt, u)
            if u >= 1:
                v = (v[0], v[1], v[2] * (1 + 0.03 * min(1.0, (t - tw - T_ARRIVE) / 3.0)))
            return code, v, tw
        prev = code
    return None


def draw_ticker(d, t):
    done = [code for code in ORDER if ADD[code] <= t]
    last = done[-7:]
    text(d, (RIGHT_X, 56), "各県 1位の円の直径", 36, fill=c.PALE, bold=True, stroke=4, alpha=ramp(t, ch.at(1, "ヨンジュウ"), 0.3))
    for i, code in enumerate(last):
        p = BYCODE[code]
        a = ramp(t, ADD[code], 0.15) * (0.45 + 0.55 * (i + 1) / len(last))
        new = i == len(last) - 1
        col = c.YELLOW if new else c.WHITE
        y = 112 + i * 58
        s = f"{p['pref']}  {p['dtxt']} km"
        text(d, (RIGHT_X, y), s, 40, fill=col, alpha=a, stroke=5)
        if code == 25:
            text(d, (RIGHT_X + c.font(40).getlength(s) + 14, y + 8), "琵琶湖", 30, fill=c.PALE, alpha=a, stroke=4, bold=True)


def draw_wide_markers(d, t, active):
    for code in ORDER:
        if code == 47 or ADD[code] > t:
            continue
        p = BYCODE[code]
        x, y = px(WIDE, p["lon"], p["lat"])
        rpx = p["r"] / 110.95 * WIDE[2]
        s = pop(t, ADD[code], 0.35)
        ring = max(rpx + 5, 9.5) * s
        age = t - ADD[code]
        if rpx >= 1.2:
            d.ellipse((x - rpx, y - rpx, x + rpx, y + rpx), fill=c.RED + (255,))
        d.ellipse((x - ring, y - ring, x + ring, y + ring), outline=(0, 0, 0, 220), width=6)
        d.ellipse((x - ring, y - ring, x + ring, y + ring), outline=c.RED + (255,), width=3)
        if 0 <= age < 0.8 or code == active:
            a = 1.0 if code == active else 1 - age / 0.8
            rr = ring + 10 + (6 * (1 - ramp(t, ADD[code], 0.4)))
            d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=c.YELLOW + (int(255 * a),), width=4)
    # the callouts of the named ones (on their words)
    for code in NAMED:
        tw = T_NAMED[code]
        if tw <= t < tw + 3.2:
            p = BYCODE[code]
            x, y = px(WIDE, p["lon"], p["lat"])
            a = ramp(t, tw, 0.2) * (1 - ramp(t, tw + 2.7, 0.5))
            s = f"{p['pref']}  直径 {p['dtxt']} km" if t >= PANEL_AT[code][2] else p["pref"]
            right = x < 1100
            side = 1 if right else -1
            text(d, (x + side * 34, y - 24), s, 38, anchor="lm" if right else "rm", alpha=a, stroke=6)


def draw_okinawa(d, im, t):
    ta = ADD[47]
    if t < ta:
        return
    a = ramp(t, ta, 0.4)
    x0, y0, w, h = RIGHT_X, 540, 400, 330
    box = Image.new("RGB", (w, h), c.SEA)
    bd = ImageDraw.Draw(box, "RGBA")
    view = (OKI["lon"], OKI["lat"] - 15 / 1431, 1431.0)
    for ring in GEOD["oki"]:
        bd.polygon([px(view, x, y, w, h) for x, y in ring], fill=c.EMPTY + (255,))
    for lon, lat in GEOD["oki_cells"]:
        xa, ya = px(view, lon, lat + 1 / 120, w, h)
        xb, yb = px(view, lon + 1 / 80, lat, w, h)
        bd.rectangle((xa, ya, xb, yb), fill=c.LIVED + (255,))
    cx, cy = px(view, OKI["lon"], OKI["lat"], w, h)
    red_circle(bd, cx, cy, OKI["r"] / 110.95 * view[2], width=8)
    region = im.crop((x0, y0, x0 + w, y0 + h))
    im.paste(Image.blend(region, box, a), (x0, y0))
    d.rectangle((x0, y0, x0 + w, y0 + h), outline=c.PALE + (int(255 * a),), width=3)
    text(d, (x0 + 14, y0 + 10), "沖縄県 (別の枠)", 38, alpha=a, stroke=5)
    text(d, (x0 + w / 2, y0 + h - 14), f"直径 {OKI['dtxt']} km", 40, anchor="ms", alpha=a, stroke=5)


def draw_panel(im, d, t):
    st = panel_state(t)
    if st is None:
        return None
    code, view, tw = st
    p = BYCODE[code]
    a = ramp(t, T_NAMED[NAMED[0]] - 0.2, 0.3)
    mp = FM.view(view[0], view[1], view[2], PANEL_W, PANEL_H)
    pd = ImageDraw.Draw(mp, "RGBA")
    grow_d = 1.9 if code == 13 else 0.8
    g = ease((t - tw - 0.15) / grow_d)
    cx, cy = px(view, p["lon"], p["lat"], PANEL_W, PANEL_H)
    # exactly one circle: the shown prefecture's; the previous one fades out while the panel flies
    k = NAMED.index(code)
    if k > 0:
        fa = 1 - ramp(t, tw - 0.2, 0.3)
        if fa > 0.01:
            q = BYCODE[NAMED[k - 1]]
            qx, qy = px(view, q["lon"], q["lat"], PANEL_W, PANEL_H)
            red_circle(pd, qx, qy, q["r"] / 110.95 * view[2], alpha=fa, width=8)
    rr = p["r"] / 110.95 * view[2]
    if g > 0.01:
        red_circle(pd, cx, cy, rr * g, width=10)
    reg = im.crop((PANEL_X, PANEL_Y, PANEL_X + PANEL_W, PANEL_Y + PANEL_H))
    im.paste(Image.blend(reg, mp, a), (PANEL_X, PANEL_Y))
    d.rectangle((PANEL_X, PANEL_Y, PANEL_X + PANEL_W, PANEL_Y + PANEL_H), outline=c.PALE + (int(255 * a),), width=3)
    text(d, (PANEL_X + 16, PANEL_Y + 8), p["pref"], 56, alpha=a, stroke=6)
    lt, label, td = PANEL_AT[code]
    if label and t >= lt:
        text(d, (PANEL_X + 18, PANEL_Y + 74), label, 44, fill=c.YELLOW, alpha=ramp(t, lt, 0.2), stroke=5)
    if t >= td:
        text(d, (PANEL_X + PANEL_W / 2, PANEL_Y + PANEL_H - 14), f"直径 {p['dtxt']} km", 56, anchor="ms",
             alpha=ramp(t, td, 0.2), stroke=6)
    return code


def scene_map(t):
    im = wide_base().copy()
    d = ImageDraw.Draw(im, "RGBA")
    # the opening's legend (+ the borders), top left
    la = ramp(t, 0.9, 0.5)
    c.legend(d, x=72, y=196, alpha=la)
    d.line((72, 196 + 124 + 19, 132, 196 + 124 + 19), fill=(230, 236, 250, int(200 * la)), width=3)
    text(d, (72 + 60, 196 + 124), "都道府県の境", 36, alpha=la, stroke=4)
    # a question, then the counter
    qa = ramp(t, 0.6, 0.4) * (1 - ramp(t, 7.0, 0.4))
    text(d, (72, 40), "あなたの住む都道府県の", 54, alpha=qa, stroke=6)
    text(d, (72, 108), "1位の円は、どこ？", 54, alpha=qa, stroke=6)
    n = sum(1 for code in ORDER if ADD[code] <= t)
    ca = ramp(t, ch.at(1, "ヨンジュウ"), 0.3)
    text(d, (72, 22), f"{n}/47", 132, fill=c.WHITE, alpha=ca, stroke=8)
    # "from the north": a yellow arrow beside the map
    ta = ch.at(1, "キタカラ")
    aa = ramp(t, ta, 0.4)
    if aa > 0:
        yb = 120 + (840 - 120) * min(1.0, (t - ta) / 1.2)
        ax = 660
        d.line((ax, 110, ax, yb), fill=c.YELLOW + (int(255 * aa),), width=6)
        d.polygon([(ax - 16, yb - 6), (ax + 16, yb - 6), (ax, yb + 22)], fill=c.YELLOW + (int(255 * aa),))
        text(d, (ax + 20, 100), "北", 44, fill=c.YELLOW, alpha=aa, stroke=5)
        text(d, (ax + 20, 800), "南", 44, fill=c.YELLOW, alpha=aa * ramp(t, ta + 1.0, 0.3), stroke=5)
    st = panel_state(t)
    draw_wide_markers(d, t, st[0] if st else None)
    draw_ticker(d, t)
    draw_panel(im, d, t)
    draw_okinawa(d, im, t)
    return im.convert("RGBA")


# ---------------------------------------------------------------- scene B: the 47 bars
def chart_order():
    big = sorted([p for p in PREFS if p["code"] not in (12, 37, 27)], key=lambda p: -p["d"])
    return big + [BYCODE[12], BYCODE[37], BYCODE[27]]      # the three at the end, in the narration's order (千葉, 香川, 大阪)


def short(p):
    return p["pref"][:-1] if p["pref"][-1] in "都府県" else p["pref"]


def scene_chart(t):
    t0 = ch.at(5, "イチバン")
    im, d = c.canvas()
    order = chart_order()
    base, top, maxd = 735, 235, 44.0
    x0, x1 = 80, 1850
    step = (x1 - x0) / 47
    bw = step * 0.78
    title = "47都道府県の、1位の円の直径"
    text(d, (72, 40), title, 62)
    text(d, (72 + c.font(62).getlength(title) + 24, 66), "47/47", 44, fill=c.PALE, bold=True)
    d.line((x0 - 14, base, x1 + 6, base), fill=c.PALE + (255,), width=3)
    text(d, (x0 - 20, base - 8), "0", 30, fill=c.PALE, anchor="rs", bold=True)
    hl = {12: phrase(5, "チバケン"), 37: phrase(5, "カガワケン"), 27: phrase(5, "オオサカフノ")}
    for i, p in enumerate(order):
        cx = x0 + step * (i + 0.5)
        g = ease((t - (t0 + 0.05 + 0.012 * i)) / 0.5)
        hh = (base - top) * p["d"] / maxd * g
        big = p["code"] in hl and t >= hl[p["code"]]
        d.rectangle((cx - bw / 2, base - hh, cx + bw / 2, base), fill=(c.HILITE if big else c.GREY) + (255,))
        for k, chh in enumerate(short(p)):
            text(d, (cx, base + 10 + k * (32 if big else 25)), chh, 28 if big else 22, fill=c.WHITE if big else c.PALE,
                 anchor="ma", alpha=ramp(t, t0 + 0.6, 0.4), bold=big)
    text(d, (x0 + step * 0.5 - 10, base - (base - top) * BYNAME["北海道"]["d"] / maxd - 14), f"{BYNAME['北海道']['dtxt']} km",
         44, anchor="ls", alpha=ramp(t, t0 + 1.0, 0.3), stroke=5)
    tb = phrase(5, "ヨンキロメエトルホド")
    if t >= hl[12]:
        xa = x0 + step * 44.5 - bw / 2 - 6
        xb = x0 + step * 46.5 + bw / 2 + 6
        ay = base - (base - top) * 4.2 / maxd - 18
        a = ramp(t, tb - 0.2, 0.3)
        if a > 0:
            col = c.HILITE + (int(255 * a),)
            d.line((xa, ay, xa, ay - 16), fill=col, width=4)
            d.line((xb, ay, xb, ay - 16), fill=col, width=4)
            d.line((xa, ay - 16, xb, ay - 16), fill=col, width=4)
            text(d, (xb, ay - 30), "直径 4 km ほど", 56, anchor="rs", alpha=a, stroke=6)
    return im


# ---------------------------------------------------------------- scene C: Chiba
CHIBA = BYCODE[12]


def scene_chiba(t):
    t0 = ch.at(6, "チバケンノ")
    pref_v = (140.22, 35.52, 700.0)
    ppdz = 270 * 110.95 / CHIBA["r"]
    zoom_v = (CHIBA["lon"] + 340 / (ppdz * math.cos(math.radians(CHIBA["lat"]))), CHIBA["lat"] - 40 / ppdz, ppdz)
    ta, tb = phrase(6, "カモガワ") - 0.2, phrase(6, "ヤマノ") + 0.9
    u = (t - ta) / (tb - ta)
    view = c.lerp_view(pref_v, zoom_v, u)
    im = FM.view(*view).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    lines(d, view, GEOD["chiba"], (230, 236, 250, 150), 2)
    cx, cy = px(view, CHIBA["lon"], CHIBA["lat"])
    rpx = CHIBA["r"] / 110.95 * view[2]
    g = ease((t - (ta + 0.5)) / 1.2)
    if g > 0.001:
        red_circle(d, cx, cy, max(rpx * g, 1.0), width=12)
    if 0.02 < g and rpx * g < 40:       # still a speck in the first moments: a ring to find it
        rr = 22 + 10 * (1 - g)
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=c.YELLOW + (255,), width=4)
    text(d, (72, 50), "千葉県", 96, alpha=ramp(t, t0, 0.3), stroke=8)
    text(d, (72, 160), "1位の円", 56, alpha=ramp(t, phrase(6, "イチイワ"), 0.3), stroke=6)
    tk = phrase(6, "カモガワ")
    text(d, (72, 232), "鴨川市の山の中", 56, fill=c.YELLOW, alpha=ramp(t, tk, 0.3), stroke=6)
    if g > 0.6:
        text(d, (cx, cy - rpx - 30), "直径 4 km", 56, anchor="ms", alpha=ramp(g, 0.6, 0.4), stroke=6)
    # the forest's cards
    tf = phrase(6, "チカクニワ")
    c.card(d, 1010, 130, "東京大学千葉演習林", "この円の近く", alpha=ramp(t, tf, 0.3), size=52)
    c.card(d, 1010, 290, "1894年 創設", None, alpha=ramp(t, phrase(6, "セン"), 0.3), title_col=c.YELLOW, size=52)
    c.card(d, 1010, 420, "日本で最初の大学の演習林", None, alpha=ramp(t, phrase(6, "ニホンデ"), 0.3), size=52)
    return im.convert("RGBA")


# ---------------------------------------------------------------- scene D: two bars
def scene_bars(t):
    im, d = c.canvas()
    text(d, (72, 44), "陸地のうち、誰も住んでいない 1 km マスの割合", 56)
    base, top = 790, 215                         # 100 % at top
    per = (base - top) / 100.0
    d.line((260, base, 1760, base), fill=c.PALE + (255,), width=3)
    text(d, (240, base), "0%", 36, fill=c.PALE, anchor="rm", bold=True)
    text(d, (240, top), "100%", 36, fill=c.PALE, anchor="rm", bold=True)
    bw = 300
    t_hok = phrase(8, "ホッカイドオワ")
    items = [(12, 620, ch.at(7, "ダレモ"), phrase(7, "キュウテン")), (1, 1150, t_hok, phrase(8, "ナナジュウ"))]
    for code, cx, ta, tl in items:
        p = BYCODE[code]
        g = ease((t - ta) / 0.9)
        hh = p["share"] * per * g
        talking = (code == 12 and t < t_hok - 0.4) or (code == 1 and t >= t_hok)
        col = c.HILITE if talking else c.GREY
        d.rectangle((cx - bw / 2, base - hh, cx + bw / 2, base), fill=col + (255,))
        text(d, (cx, base + 14), p["pref"], 64, anchor="ma", alpha=ramp(t, ta, 0.3))
        text(d, (cx, base - p["share"] * per - 20), f"{p['share']:.1f}%", 104, anchor="ms", alpha=ramp(t, tl, 0.3), stroke=6)
    # the national figure, as a line (the opening's 52.4 %)
    tn = phrase(7, "ゼンコクデ")
    a = ramp(t, tn, 0.3)
    yn = base - SHARE["1km"] * 100 * per
    for xx in range(260, 1760, 36):
        d.line((xx, yn, xx + 20, yn), fill=c.PALE + (int(255 * a),), width=3)
    text(d, (1760, yn - 12), f"日本全体 {SHARE['1km'] * 100:.1f}%", 40, fill=c.PALE, anchor="rb", alpha=a, stroke=4)
    return im


# ---------------------------------------------------------------- the whole chapter
T_X = 0.45                                       # cross-fade length


def credits_for(t):
    if t < T_END_MAP or T_CHART_END <= t < T_CHIBA_END:
        return c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND, c.CREDIT_N03)
    return c.credits(c.CREDIT_CENSUS, c.CREDIT_LAND)


def scenes(t):
    if t < T_END_MAP - T_X / 2:
        return scene_map(t)
    if t < T_END_MAP + T_X / 2:
        return blend(scene_map(t), scene_chart(t), (t - (T_END_MAP - T_X / 2)) / T_X)
    if t < T_CHART_END - T_X / 2:
        return scene_chart(t)
    if t < T_CHART_END + T_X / 2:
        return blend(scene_chart(t), scene_chiba(t), (t - (T_CHART_END - T_X / 2)) / T_X)
    if t < T_CHIBA_END - T_X / 2:
        return scene_chiba(t)
    if t < T_CHIBA_END + T_X / 2:
        return blend(scene_chiba(t), scene_bars(t), (t - (T_CHIBA_END - T_X / 2)) / T_X)
    return scene_bars(t)


def frame(t):
    im = scenes(t).copy()
    d = ImageDraw.Draw(im, "RGBA")
    c.subtitles(d, t, ch)
    c.credit_bar(d, credits_for(t))
    return im


def main():
    global FM, GEOD
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    a = ap.parse_args()
    GEOD = prep()
    FM = FastMap()
    if a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch05.mp4"))


if __name__ == "__main__":
    main()
