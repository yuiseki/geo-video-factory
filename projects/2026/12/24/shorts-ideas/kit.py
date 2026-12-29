"""企画の在庫から作る Shorts の部品。works/<企画>.py は `from kit import *` で使う。

絵は 1080x1080 の RGB (numpy)。右端の 105 px は YouTube のボタンに隠れるので、字は置けない。
地図の座標は (経度, 緯度)。`cam` は fit() か look() で作るカメラ、`xy(cam, 点の列)` で画面の座標になる。
"""

from functools import lru_cache
from pathlib import Path
import json  # noqa: F401
import math
import os
import pickle
import sys
import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(HERE.parent / "shorts"))
import railways as r  # noqa: E402
from design import BG, CORAL, ICE, MINT, WHITE  # noqa: E402,F401
from railways import (  # noqa: E402,F401
    EDGE, GREY, HIGH, LAND, OSM, S_GSI, S_OSM, arc, around, between, blank, box, cut, dot, drift, fit, line, merc, mix,
    move, poly, rgb, ring, seg, train, xy,
)  # fmt: skip

IDEAS = REPO / "projects/_ideas"
CACHE = REPO / "tmp/.cache/shorts-kit"


def scratch(f):
    """書きかけを置くファイルの名前。プロセスごとに違う (並列の処理が同じ下絵を同時に作るため)。"""
    return f.with_suffix(f".{os.getpid()}.png")
GREEN, BROWN, WATER = "#508968", "#9d8673", "#3f6f86"
DASH = (24, 18)
SKETCH = "模式図"
C_PREF = f"県の形：国勢調査の境界データ ／ 湖：{OSM}"  # land() と pref() の地図を使った台詞の帯
S_PREF = f"県と市町村の形　総務省統計局「令和2年国勢調査」境界データ（e-Stat）を加工\n湖の形　{S_OSM}"  # 概要欄
C_GSI = "標高：地理院タイルを加工"
LOG = []  # 置いた字 (字, 大きさ, 左, 上, 右, 下)。check.py が重なりを調べる


# ---- 字
def put(a, x, y, msg, size=84, color=WHITE, q=1.0, anchor="m"):
    """字を置く。anchor は l (左) m (真ん中) r (右)。q は現れた割合。枠をはみ出す分は内側へ寄せる。幅が入らなければ止まる。"""
    if q <= 0:
        return
    msg = str(msg)
    h, w = r.sprite(msg, size, color).shape[:2]
    assert w <= 951, f"字が幅に入らない: {msg} ({size}px で {w}px、上限 951px)"
    left = min(max(x - {"l": 0, "m": w / 2, "r": w}[anchor], 22), 973 - w)
    y = min(max(y, h / 2 + 2), 1050 - h / 2)
    r.tag(a, left, y, msg, size, color, q, "l")
    if q > 0.9:
        g = r.font(size).getbbox(msg, anchor="lm")
        LOG.append((msg, size, left + 8, y + g[1], left + w - 8, y + g[3]))


def ask(a, x, y, size=320, color=WHITE, q=1.0, u=0.0):
    """大きな「？」。ゆっくり脈を打つ。"""
    put(a, x, y + 7 * math.sin(u * 18), "？", size, color, q)


def note(a, msg=SKETCH, x=60, y=1015, anchor="l"):
    """小さな断り (模式図、数え方など)。"""
    put(a, x, y, msg, 46, GREY, 1, anchor)


def number(a, u, value, unit="", y=480, size=250, color=MINT, form=",.0f", pre="", start=0.0, end=0.45, x=490, unit_size=None):
    """数え上げる大きな数字。end (台詞の半分まで) で止まる。単位は小さめに右へ付ける。"""
    q = seg(u, start, end)
    s = f"{pre}{value * max(q, 0.02):{form}}"
    full = f"{pre}{value:{form}}"
    us = unit_size or round(size * 0.5)
    w0 = r.font(size).getlength(full)
    w1 = r.font(us).getlength(unit) + 14 if unit else 0
    k = min(1, 930 / (w0 + w1))
    size, us, w0, w1 = int(size * k), int(us * k), w0 * k, w1 * k
    left = x - (w0 + w1) / 2
    put(a, left + w0, y, s, size, color, 1, "r")
    if unit:
        put(a, left + w0 + 14, y + (size - us) * 0.32, unit, us, WHITE, 1, "l")


# ---- 線と印
def arrow(a, p0, p1, color=WHITE, w=14, q=1.0):
    p0, p1 = np.array(p0, float), np.array(p1, float)
    if np.hypot(*(p1 - p0)) * q < 3.4 * w:  # 矢じりより短いうちは描かない
        return
    e, d = p0 + (p1 - p0) * q, (p1 - p0) / max(np.hypot(*(p1 - p0)), 1e-6)
    n = np.array([-d[1], d[0]])
    line(a, [p0, e - d * 2.2 * w], color, w)
    poly(a, [e, e - d * 3 * w + n * 1.9 * w, e - d * 3 * w - n * 1.9 * w], color)


def cross(a, x, y, s=70, color=CORAL, q=1.0, w=22):
    if q > 0:
        for k in (-1, 1):
            line(a, [(x - s * q, y - s * k * q), (x + s * q, y + s * k * q)], color, w)


def run(a, p, f, color=WHITE, tail=0.1, w=12):
    """線の上を走る光と、その尾。f は 0〜1。"""
    f = min(max(f, 0.001), 1)
    line(a, cut(p, max(0, f - tail), f), color, w, halo=False)
    dot(a, *cut(p, 0, f)[-1], 17, color)


def pin(a, p, name="", dx=0, dy=-75, size=84, color=WHITE, q=1.0, r_=20):
    """場所の点と名前。p は画面の座標。"""
    if q > 0:
        dot(a, *p, r_ * q, color)
        if name:
            put(a, p[0] + dx, p[1] + dy, name, size, color, q, "l" if dx > 0 else "r" if dx < 0 else "m")


def pulse(a, p, u, color=CORAL, r_=46):
    """見てほしい所のまわりで脈を打つ輪。"""
    ring(a, *p, r_ + 8 * math.sin(u * 22), color, 10)


# ---- 地図: 都道府県と市町村
@lru_cache(2)
def shapes(name="prefs"):
    return pickle.loads((CACHE / f"{name}.pkl").read_bytes())


@lru_cache(None)
def town(pref, name):
    """市区町村の形の輪。name は「札幌市」でも「札幌市中央区」でもよい。無ければ止まる。"""
    got = [g for p, c, w, n, _, g in shapes("towns") if p == pref and name in (c, n)]
    assert got, (pref, name, "が見つからない")
    return [q for g in got for q in g]


def bounds(geoms):
    p = np.vstack(geoms)
    return p[:, 0].min(), p[:, 1].min(), p[:, 0].max(), p[:, 1].max()


def look(*prefs, area=(70, 150, 930, 990), main=True):
    """県をいくつか収めるカメラ。main なら、いちばん大きい陸だけで測る (離島を除く)。"""
    g = [q for p in prefs for q in (shapes("prefs")[p][:1] if main else shapes("prefs")[p])]
    return fit(*bounds(g), area)


JAPAN = fit(129.2, 31.0, 145.7, 45.6, (60, 90, 940, 1010))  # 北海道から九州
WEST = fit(129.4, 31.0, 137.6, 36.4, (40, 120, 950, 1000))
EAST = fit(136.6, 34.5, 142.2, 41.6, (60, 90, 940, 1010))


def rings_on(a, cam, geoms, color, alpha=1.0, edge=None, w=3):
    for g in geoms:
        q = xy(cam, g)
        if q[:, 0].max() < -10 or q[:, 0].min() > 1090 or q[:, 1].max() < -10 or q[:, 1].min() > 1090:
            continue
        if color is not None and alpha > 0:
            poly(a, q, color, alpha)
        if edge:
            cv2.polylines(a, [np.round(q * 16).astype(np.int32)], True, rgb(edge), w, cv2.LINE_AA, 4)


def land(cam, fills=None, base=LAND, edge=EDGE):
    """県の形の地図を描いて返す。fills は {県: 色} で、その県だけ色を変える。"""
    a = blank()
    fine = shapes("prefs-fine" if cam[2] > 220 else "prefs")
    for p, g in fine.items():
        rings_on(a, cam, g, (fills or {}).get(p, base), 1, edge, 2)
    water(a, cam)
    return a


@lru_cache(1)
def lakes():
    return pickle.loads((CACHE / "lakes.pkl").read_bytes())


def water(a, cam, color=WATER):
    """大きい湖 (琵琶湖、霞ヶ浦、猪苗代湖など) を描く。県や市を塗ったあとで呼び直すと、湖が上に出る。"""
    rings_on(a, cam, [g for _, g in lakes()], color)


def pref(a, cam, name, color, q=1.0, edge=None):
    """県を 1 つ、あとから塗る。q は濃さ。"""
    rings_on(a, cam, shapes("prefs-fine" if cam[2] > 220 else "prefs")[name], color, q, edge, 4)


def centre(name):
    """県のいちばん大きい陸の真ん中 (経度, 緯度)。"""
    c = shapes("prefs")[name][0]
    m = cv2.moments(np.float32(c - c[0]))
    return c[0] + np.array([m["m10"], m["m01"]]) / m["m00"]


def city(a, cam, pref_, name, color, q=1.0, edge=None):
    rings_on(a, cam, town(pref_, name), color, q, edge, 4)


# ---- 地図: 標高で塗った地形
class Dem:
    """国土地理院の標高タイル。手元に無ければ取って共有の置き場に入れる。海とタイルの無い所だけが欠測になる。"""

    def __init__(self, z):
        sys.path.insert(0, str(REPO / "projects/2026/12/23/shinkansen-detours/trial"))
        import terrain

        self.t = terrain.Dem(z)
        self.cached, self.decode, self.gsi, self.url, self.fetch = (
            terrain._cached, terrain._decode_dem_png_nan, terrain.GSI, terrain.URL, terrain._fetch)  # fmt: skip
        self.t.tile = self.tile

    def tile(self, tx, ty):
        d, z = self.t, self.t.z
        if (tx, ty) not in d.tiles:
            data = self.cached(self.gsi, f"{d.layer}/{z}/{tx}/{ty}.png", self.url.format(layer=d.layer, z=z, x=tx, y=ty), self.fetch)
            d.tiles[tx, ty] = np.full((256, 256), np.nan) if data is None else self.decode(data)
        return d.tiles[tx, ty]

    def grid(self, *b):
        return self.t.grid(*b)


def relief(name, west, south, east, north, zoom=None, high=2500, up=1.0, width=2000):
    """地形の下絵を登録する。works の先頭で 1 度呼ぶ。zoom を省くと範囲から決める。up は低い土地の高さの強調。"""
    if zoom is None:
        zoom = int(min(14, max(6, round(math.log2(width / (east - west) * 360 / 256)))))
    r.SPEC[f"k-{name}"] = (west, south, east, north, width, zoom, high)
    r.TINTED[f"k-{name}"] = 1
    UP[f"k-{name}"] = up


UP = {}


def ground(name, cam):
    """登録した地形を、カメラに合わせて切り出す。1 度目だけ下絵を作る (海の無い平らな土地も陸として塗る)。"""
    key = f"k-{name}"
    f = r.base_file(key)
    if not f.exists():
        real, up = r.dem, UP[key]

        class Lifted:
            def __init__(self, z):
                self.d = Dem(z)

            def grid(self, *b):
                g, lon, lat = self.d.grid(*b)
                return np.where(np.isnan(g), g, np.maximum(g, 0.1) * up), lon, lat

        r.dem = Lifted
        try:
            a, _ = r.relief(*r.SPEC[key], 1)
        finally:
            r.dem = real
        tmp = scratch(f)
        Image.fromarray(a).save(tmp)
        tmp.replace(f)
    return r.shot(key, cam)


# ---- 図
def vbars(a, u, rows, base=880, top=300, width=None, size=100, word=84, start=0.0, end=0.5, together=False):
    """縦の棒。rows は (名前, 値, 数字の字, 色) の列。軸は 0 から。右から左へ増える順は自分で決める。"""
    n, big = len(rows), max(v for _, v, *_ in rows)
    step = 900 / n
    width = width or min(250, step * 0.62)
    for i, (name, v, text, c) in enumerate(rows):
        t0 = start if together else start + (end - start) * i / n
        t1 = end if together else start + (end - start) * (i + 1) / n
        q = seg(u, t0, t1)
        x, h = 40 + step * (i + 0.5), (base - top) * v / big * q
        box(a, x - width / 2, base - max(h, 3), x + width / 2, base, c)
        put(a, x, base + 68, name, word, WHITE)
        put(a, x, base - h - size * 0.72, text, size, c, seg(q, 0.7, 1))
    line(a, [(40, base), (940, base)], GREY, 7, halo=False)


def hbars(a, u, rows, y0=200, step=230, x0=60, x1=930, h=92, size=92, word=76, start=0.0, end=0.55):
    """横の棒。rows は (名前, 値, 数字の字, 色) の列。名前は棒の上、数字は棒の上の右。軸は 0 から。"""
    big = max(v for _, v, *_ in rows)
    for i, (name, v, text, c) in enumerate(rows):
        t = start + (end - start) * i / len(rows)
        q = seg(u, t, t + (end - start) / len(rows))
        y = y0 + step * i
        put(a, x0, y, name, word, WHITE, 1, "l")
        put(a, x1, y, text, size, c, seg(q, 0.6, 1), "r")
        box(a, x0, y + 56, x0 + max((x1 - x0) * v / big * q, 4), y + 56 + h, c)


def cells(a, u, total, lit, color=MINT, dim=LAND, cols=10, x0=70, y0=250, w=840, start=0.05, end=0.55, round_=True):
    """total 個のうち lit 個が光る升目。割合は total=100 で使う。"""
    s = w / cols
    n = lit * seg(u, start, end)
    for i in range(total):
        x, y = x0 + s * (i % cols + 0.5), y0 + s * (i // cols + 0.5)
        c = color if i < n else dim
        if round_:
            dot(a, x, y, s * 0.36, c, 0)
        else:
            box(a, x - s * 0.4, y - s * 0.4, x + s * 0.4, y + s * 0.4, c)


def years(a, u, rows, y=560, start=0.0, end=0.7, size=92, word=64, color=MINT):
    """年表。rows は (年の数, 年の字, 出来事) の列。横の位置は年に比例。上下に互い違いに出る。3 件まで。"""
    lo, hi = rows[0][0], rows[-1][0]
    x = lambda v: 130 + 720 * (v - lo) / max(hi - lo, 1)  # noqa: E731
    line(a, [(60, y), (930, y)], GREY, 10, halo=False)
    q = seg(u, start, end)
    line(a, [(60, y), (60 + (x(hi) - 60) * max(q, 0.01), y)], color, 14, halo=False)
    for i, (v, text, what) in enumerate(rows):
        g = seg(60 + (x(hi) - 60) * q, x(v) - 60, x(v))
        if g > 0:
            d = -1 if i % 2 == 0 else 1
            dot(a, x(v), y, 24 * g, color)
            put(a, x(v), y + d * (185 if d < 0 else 105), text, size, color, g)
            put(a, x(v), y + d * (90 if d < 0 else 200), what, word, WHITE, g)


def quiz(a, u, options, y0=330, step=230, size=120, w=600, head=None):
    """選択肢の札。どれも答えとして光らせず、順に明るくなる。"""
    on = int(u * 3 * len(options)) % len(options)
    for i, o in enumerate(options):
        y = y0 + step * i
        box(a, 60, y - 92, 60 + w, y + 92, mix(MINT, BG, 0.35) if on == i else LAND)
        put(a, 60 + w / 2, y, o, size, WHITE)
    if head:
        put(a, 60, 130, head, 84, WHITE, 1, "l")
    ask(a, 60 + w + 135, y0 + step * (len(options) - 1) / 2, 260, WHITE, 1, u)


def pie(a, x, y, r_, share, color=MINT, dim=LAND, q=1.0):
    """円のうち share (0〜1) を塗る。"""
    dot(a, x, y, r_, dim, 0)
    t = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi * share * q, 120)
    poly(a, np.vstack([[(x, y)], np.stack([x + r_ * np.cos(t), y + r_ * np.sin(t)], 1)]), color)


# ---- 絵 (x は真ん中、y は足もと、s は大きさの倍率)
def house(a, x, y, s=1.0, color=HIGH, roof=CORAL):
    box(a, x - 60 * s, y - 75 * s, x + 60 * s, y, color)
    poly(a, [(x - 82 * s, y - 72 * s), (x + 82 * s, y - 72 * s), (x, y - 135 * s)], roof)
    box(a, x - 16 * s, y - 45 * s, x + 16 * s, y, BG)


def building(a, x, y, w=120, h=360, color=GREY, lit=None, u=0.0):
    box(a, x - w / 2, y - h, x + w / 2, y, color)
    c = lit or mix(color, BG, 0.45)
    for i in range(max(1, int(h // 48))):
        for j in range(max(1, int(w // 38))):
            box(a, x - w / 2 + 12 + 38 * j, y - h + 14 + 48 * i, x - w / 2 + 32 + 38 * j, y - h + 40 + 48 * i, c)


def person(a, x, y, s=1.0, color=WHITE):
    dot(a, x, y - 118 * s, 24 * s, color, 0)
    poly(a, [(x - 34 * s, y - 86 * s), (x + 34 * s, y - 86 * s), (x + 26 * s, y), (x - 26 * s, y)], color)


def ship(a, x, y, s=1.0, color=WHITE, hull=CORAL):
    box(a, x - 60 * s, y - 95 * s, x + 50 * s, y - 45 * s, color)
    box(a, x - 5 * s, y - 135 * s, x + 25 * s, y - 95 * s, hull)
    poly(a, [(x - 135 * s, y - 48 * s), (x + 150 * s, y - 48 * s), (x + 105 * s, y + 12 * s), (x - 110 * s, y + 12 * s)], hull)


def car(a, x, y, s=1.0, color=CORAL):
    poly(a, [(x - 52 * s, y - 52 * s), (x - 30 * s, y - 88 * s), (x + 30 * s, y - 88 * s), (x + 56 * s, y - 52 * s)], mix(color, WHITE, 0.45))
    box(a, x - 88 * s, y - 54 * s, x + 88 * s, y - 14 * s, color)
    for d in (-48, 48):
        dot(a, x + d * s, y - 14 * s, 17 * s, WHITE, 5)


def tree(a, x, y, s=1.0, color=GREEN):
    box(a, x - 8 * s, y - 40 * s, x + 8 * s, y, BROWN)
    for g in (0.25, 0.5):
        h = 150 * s
        poly(a, [(x - h * (0.42 - g / 3), y - h * g), (x + h * (0.42 - g / 3), y - h * g), (x, y - h * (g + 0.5))], color)


def mountain(a, x, y, w=600, h=380, color=GREEN, snow=False):
    poly(a, [(x - w / 2, y), (x + w / 2, y), (x + w * 0.05, y - h), (x - w * 0.05, y - h)], color)
    if snow:
        k = 0.28
        e = w * (0.05 + 0.45 * k)
        poly(a, [(x - w * 0.05, y - h), (x + w * 0.05, y - h), (x + e, y - h * (1 - k)), (x + e / 2, y - h * (1 - k * 0.8)),
                 (x, y - h * (1 - k * 1.25)), (x - e / 2, y - h * (1 - k * 0.8)), (x - e, y - h * (1 - k))], WHITE)  # fmt: skip


def plane(a, x, y, s=1.0, deg=0.0, color=WHITE):
    """右向きの飛行機。deg で左回りに傾く。x, y は真ん中。"""
    p = [(95, 0), (70, -13), (25, -15), (-25, -80), (-48, -80), (-18, -14), (-62, -11), (-82, -38), (-98, -38), (-88, 0)]
    p = np.array(p + [(q[0], -q[1]) for q in p[::-1]], float) * s
    t = math.radians(-deg)
    poly(a, p @ np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]]) + [x, y], color)


def waves(a, y, u, color=WATER, h=14, bottom=1080):
    """y を水面にして、下を水で塗る。"""
    x = np.linspace(0, 1080, 160)
    poly(a, np.vstack([np.stack([x, y + h * np.sin(x / 46 + u * 26)], 1), [(1080, bottom), (0, bottom)]]), color)
