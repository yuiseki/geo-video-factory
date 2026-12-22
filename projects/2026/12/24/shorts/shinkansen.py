"""新幹線の Shorts 5 本の場面。scene(作品, 台詞 0〜5, 台詞の中の進み 0〜1) が 1080x1080 の RGB を返す。

部品と下絵の作り方は railways.py と同じ。下絵は 1 度だけ作って out/ に置く。標高は手元のタイルだけを使う。
下絵を作り直すときだけ、環境変数 HF_DATA に、公開データセット (osm-japan-src、jp-admin) の親フォルダを入れる。
"""

from functools import lru_cache
import json
import math
import os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import railways as r
from design import BG, CORAL, ICE, MINT, WHITE, font
from railways import (
    C_RELIEF, DASH, DIM, EDGE, GREY, HIGH, LAND, OSM, OUT, S_GSI, S_OSM, S_PREF, arc, ask, bars, between, blank, box, cut,
    drift, fit, line, mix, move, pairs, poly, rgb, ring, seg, shot, tag, tracks, train, xy,
)  # fmt: skip

r.SPEC.update(
    {  # 西, 南, 東, 北, 横の画素, 標高のズーム, 明るさの上限の標高
        "shinkansen-kanmon": (130.72, 33.78, 131.12, 34.1, 2200, 12, 700),
        "shinkansen-tsugaru": (139.5, 40.7, 141.2, 42.1, 2000, 10, 1100),
        "shinkansen-ueno": (139.69, 35.65, 139.85, 35.75, 1900, 14, 60),
        "shinkansen-omiya": (139.2, 35.45, 140.2, 36.1, 1900, 11, 500),
        "shinkansen-biwa": (135.4, 34.6, 136.7, 35.75, 2000, 11, 1300),
        "shinkansen-alps": (135.9, 33.5, 140.9, 37.1, 3400, 11, 2900),
    }
)



def lowland(names=("shinkansen-ueno", "shinkansen-omiya", "shinkansen-alps", "shinkansen-biwa")):
    """海面より低い土地 (東京の東、名古屋の西) を、海でなく陸として下絵に描く。値の無い画素だけが海。琵琶湖は水面として抜く。"""
    for name in names:
        f = OUT / f"railways-{name}.png"
        if f.exists():
            continue
        real = r.dem

        class Lifted:
            def __init__(self, z):
                self.d = real(z)

            def grid(self, *box):
                g, lon, lat = self.d.grid(*box)
                if name == "shinkansen-biwa":  # 湖の中の 1 点と同じ高さで、つながる平らな所
                    from scipy.ndimage import binary_opening, label

                    y, x = np.abs(lat - 35.25).argmin(), np.abs(lon - 136.08).argmin()
                    parts, _ = label(binary_opening(np.abs(g - g[y, x]) < 0.35, np.ones((3, 3))))
                    g = np.where(parts == parts[y, x], np.nan, g)
                return np.where(np.isnan(g), g, np.maximum(g, 0.1)), lon, lat

        r.dem = Lifted
        try:
            a, g = r.relief(*r.SPEC[name])
        finally:
            r.dem = real
        Image.fromarray(a).save(f)
        if name == "shinkansen-alps":  # 標高 2,000 m 以上の所
            Image.fromarray(((g >= 2000) * 255).astype(np.uint8)).save(OUT / f"railways-{name}-high.png")


# ---- 題と概要欄
C_CALC = f"{OSM} から計算"
C_SKETCH = "模式図"
LENGTH = "駅の間の長さは、OpenStreetMap の線から測った値で、時刻表の営業キロとは違います。"
S_KANMON = "池田和彦・大島洋志「山陽新幹線、岡山博多間の路線地質概要」（応用地質 12巻1号、1971年）"
S_UENO = "藤田昌宏「上野〜大宮間建設工事の概要」（コンクリート工学 23巻4号、1985年）"
S_BIWA = "乗りものニュース（2026年12月10日の記事）"

META = {
    "kanmon": dict(
        sub="山陽新幹線 ｜ 新下関〜小倉",
        head="なぜ遠回りする？",
        credits=[C_RELIEF, f"地質：応用地質 12巻1号（1971年） ／ {OSM}", C_RELIEF, C_RELIEF, C_SKETCH, C_SKETCH],
        description=f"""山陽新幹線の新下関と小倉は、まっすぐ結ぶと約15kmですが、線路は約21kmあります。海峡の底の地質が、在来線の関門トンネルの付近より、東の国道に沿ったルートのほうが良かったことが、大きな要因とされています。

{LENGTH}「まっすぐ」は、2つの駅を地球の表面で結ぶ最短の線です。新関門トンネルは18,713mで、1975年に開業しました。トンネルの断面は、高さを強調した模式図です。

出典・素材
地質とルート　{S_KANMON}
線路の形　{S_OSM}
標高　{S_GSI}（標高タイル）を加工""",
    ),
    "longest-gap": dict(
        sub="北海道新幹線 ｜ 青函トンネル",
        head="なぜ駅がない？",
        credits=[C_RELIEF, C_RELIEF, C_CALC, C_SKETCH, "模式図 ／ 廃止の年：JR北海道", C_SKETCH],
        description=f"""北海道新幹線の奥津軽いまべつ〜木古内は、約75kmのあいだ駅がありません。大半が青函トンネルで、海と山の下を通るからです。

{LENGTH}青函トンネルは全長53.85km、海底の下は23.3kmです。竜飛海底駅と吉岡海底駅は、在来線の列車のための駅で、2014年3月に廃止されました。同じ時に廃止された知内駅は、地上にありました。トンネルの断面は、高さを強調した模式図です。

出典・素材
海底の駅の廃止　JR北海道のサイト
線路の形　{S_OSM}
標高　{S_GSI}（標高タイル）を加工""",
    ),
    "shortest-gap": dict(
        sub="東北新幹線 ｜ 東京〜上野",
        head="なぜ両方に駅が？",
        credits=[C_RELIEF, C_SKETCH, C_RELIEF] + ["模式図 ／ コンクリート工学 23巻4号（1985年）"] * 2 + [C_SKETCH],
        description=f"""東北新幹線の東京〜上野は、線路で4kmもありません。はじめの計画では、東京の次の駅は大宮でした。東京駅で東北新幹線が使えるホームが2つから1つに減り、上野の地下に駅をつくることになりました。

ホームの数は、上野の駅をつくると決めた当時の計画のものです。東京駅のホームは、その後さらに変わりました。地元の台東区も、駅の設置を求めて運動していました。{LENGTH}ホームの図は模式図です。

出典・素材
駅の計画　{S_UENO}
線路の形　{S_OSM}
標高　{S_GSI}（標高タイル）を加工""",
    ),
    "tokaido-gap": dict(
        sub="東海道新幹線 ｜ 米原〜京都",
        head="なぜ駅がない？",
        credits=[C_RELIEF, C_RELIEF, f"{C_RELIEF} ／ 市の形：国土数値情報", C_SKETCH, C_CALC, C_SKETCH],
        description=f"""東海道新幹線の米原〜京都は、約68kmのあいだ駅がありません。滋賀県栗東市で、新しい駅（仮称・南びわ湖駅）の工事が2006年5月に始まりましたが、2007年10月に中止が決まりました。

1964年の開業の時からこの区間に駅が無かった理由は、これとは別にあります。{LENGTH}地図の駅の印は、およその位置です。

出典・素材
新しい駅の経緯　{S_BIWA}
線路の形　{S_OSM}
標高　{S_GSI}（標高タイル）を加工
市の形　{S_PREF}""",
    ),
    "tokyo-nagoya": dict(
        sub="東海道新幹線 ｜ 東京〜名古屋",
        head="なぜ遠回りする？",
        credits=[C_RELIEF] * 3 + [f"{C_RELIEF} ／ 高さを強調"] + [C_RELIEF, C_SKETCH],
        description=f"""東京〜名古屋は、まっすぐ結ぶと約268kmですが、東海道新幹線の線路は340km以上あります。まっすぐの線は、富士山の北を通り、南アルプスを横切ります。高い山をよけたから、というのは、地形からの推測です。

{LENGTH}「まっすぐの線」は、2つの駅を地球の表面で結ぶ最短の線で、計算上の線です。実際に検討された案ではありません。断面の図は、高さを強調しています。

出典・素材
線路の形　{S_OSM}
標高　{S_GSI}（標高タイル）を加工""",
    ),
}


# ---- 部品
def dot(a, x, y, rad, color, halo=5):
    if rad > 3:  # 現れる前の点に、縁だけが残らないように
        r.dot(a, x, y, rad, color, halo)


def put(a, x, y, msg, size=52, color=WHITE, q=1.0, anchor="m"):
    """字を置く。枠をはみ出す分だけ内側へ寄せる。"""
    if q > 0:
        h, w = r.sprite(msg, size, color).shape[:2]
        left = x - {"l": 0, "m": w / 2, "r": w}[anchor]
        left = min(max(left, 22), 973 - w)
        tag(a, left, min(max(y, h / 2 + 2), 1050 - h / 2), msg, size, color, q, "l")


def arrow(a, p0, p1, color, w=12, q=1.0):
    if q <= 0.05:
        return
    p0, p1 = np.array(p0, float), np.array(p1, float)
    e = p0 + (p1 - p0) * q
    d = (p1 - p0) / np.hypot(*(p1 - p0))
    n = np.array([-d[1], d[0]])
    line(a, [p0, e - d * 2.2 * w], color, w)
    poly(a, [e, e - d * 3 * w + n * 1.9 * w, e - d * 3 * w - n * 1.9 * w], color)


def cross(a, x, y, s, color, q, w=18):
    if q > 0:
        for k in (-1, 1):
            line(a, [(x - s * q, y - s * k * q), (x + s * q, y + s * k * q)], color, w)


def station(a, p, name, dx, dy, size=56, q=1.0):
    dot(a, *p, 15, WHITE)
    put(a, p[0] + dx, p[1] + dy, name, size, WHITE, q, "l" if dx > 0 else "r" if dx < 0 else "m")


def run(a, p, f, color=WHITE, tail=0.1, w=12):
    """線の上を走る光と、その尾。"""
    f = min(max(f, 0.001), 1)
    line(a, cut(p, max(0, f - tail), f), color, w, halo=False)
    dot(a, *cut(p, 0, f)[-1], 17, color)


def lonlat(name, *names):
    return np.array([tracks()[name]["st"][s][:2] for s in names])


def saved(name, make):
    """計算した表を 1 度だけ作り、out/ に置く。"""
    f = OUT / f"shinkansen-{name}.json"
    if not f.exists():
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(make(), ensure_ascii=False))
        tmp.replace(f)
    return json.loads(f.read_text())


# ---- 新下関〜小倉
@lru_cache(1)
def old_line():
    """関門海峡の在来線。(線の列, 海峡の下のトンネル)"""

    def make():
        import duckdb

        f = Path(os.environ["HF_DATA"]) / "osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet"
        c = duckdb.connect()
        c.execute("load spatial; set memory_limit='4GB'; set threads=4")
        rows = c.execute(f"""with t as (select name, tunnel,
            ST_Transform(way, 'EPSG:3857', 'EPSG:4326', always_xy := true) g from '{f}'
            where railway = 'rail' and name in ('JR山陽本線', 'JR鹿児島本線'))
            select tunnel, ST_AsGeoJSON(g) from t
            where ST_Intersects(g, ST_MakeEnvelope(130.72, 33.78, 131.12, 34.1))""").fetchall()
        out = [(t == "yes", json.loads(g)["coordinates"]) for t, g in rows]
        under = max((p for t, p in out if t), key=lambda p: abs(p[0][1] - p[-1][1]))
        return {"lines": [p for _, p in out], "tunnel": under if under[0][1] > under[-1][1] else under[::-1]}

    d = saved("kanmon-old", make)
    return [np.array(p) for p in d["lines"]], np.array(d["tunnel"])


STRAIT = fit(130.895, 33.895, 130.995, 33.99, (70, 90, 940, 1000))


def strait_map(cam, both=1.0):
    a = shot("shinkansen-kanmon", cam)
    for p in old_line()[0]:
        line(a, xy(cam, p), mix(CORAL, BG, 0.62), 5, halo=False)
    return a


def kanmon(j, u):
    track = between("山陽", "新下関", "小倉")
    st = lonlat("山陽", "新下関", "小倉")
    if j == 0:
        cam = drift(fit(130.87, 33.87, 130.975, 34.022, (150, 110, 830, 960)), u, 0.05)
        a = shot("shinkansen-kanmon", cam)
        p, e = xy(cam, track), xy(cam, st)
        fill = seg(u, 0.3, 0.55)
        poly(a, np.vstack([p, e[::-1]]), MINT, 0.2 * fill)
        line(a, e, WHITE, 8, max(0.05, seg(u, 0, 0.35)), DASH)
        line(a, p, ICE, 16)
        run(a, p, (u * 1.15 + 0.05) % 1)
        station(a, e[0], "新下関", -34, -20, 68)
        station(a, e[1], "小倉", -30, -46, 68)
        ask(a, 250, 380, 270, WHITE, 1, u)
        return a
    if j == 1:
        cam = drift(STRAIT, u, 0.05)
        a = strait_map(cam)
        old, new = xy(cam, old_line()[1]), xy(cam, track)
        q, g = seg(u, 0.0, 0.2), seg(u, 0.2, 0.5)
        line(a, old, CORAL, 16, max(q, 0.1))
        line(a, new, ICE, 16, g)
        m = old[len(old) // 2]
        s = xy(cam, (130.9646, 33.9642))
        put(a, 40, m[1] + 70, "在来線の", 60, CORAL, seg(u, 0.05, 0.15), "l")
        put(a, 40, m[1] + 142, "トンネル", 60, CORAL, seg(u, 0.05, 0.15), "l")
        put(a, s[0] - 70, s[1] + 205, "新幹線の", 60, ICE, seg(u, 0.35, 0.45), "r")
        put(a, s[0] - 70, s[1] + 277, "トンネル", 60, ICE, seg(u, 0.35, 0.45), "r")
        k = seg(u, 0.5, 0.62)
        ring(a, *s, (78 + 7 * math.sin(u * 24)) * k, MINT, 12)
        put(a, s[0] - 115, s[1] - 60, "地質が良い", 92, MINT, k, "r")
        if u > 0.62:
            run(a, new, 0.1 + 0.9 * (u - 0.62) / 0.38)
        return a
    if j == 2:
        cam = fit(130.87, 33.875, 130.975, 34.015, (300, 80, 800, 680))
        return r.compare("山陽", "新下関", "小倉", "shinkansen-kanmon", cam, ICE, u, (-120, -10), (-85, -30))
    if j == 3:
        s = np.array([130.9646, 33.9642])
        near = fit(130.94, 33.945, 130.99, 33.985, (90, 160, 930, 900))
        cam = drift(move(STRAIT, near, seg(u, 0.25, 0.55)), u, 0.04)
        a = strait_map(cam)
        old, new = xy(cam, old_line()[1]), xy(cam, track)
        line(a, old, CORAL, 16)
        line(a, new, ICE, 18)
        x, y = xy(cam, s)
        f = 1 - seg(u, 0.25, 0.4)
        m = old[len(old) // 2]
        put(a, 60, m[1] + 90, "在来線", 72, CORAL, f, "l")
        arrow(a, m + [70, -30], (x - 60, y + 80), WHITE, 16, seg(u, 0.05, 0.22) if f > 0.02 else 0)
        run(a, new, 0.14 + 0.3 * ((u * 1.7) % 1), tail=0.05, w=14)
        q = seg(u, 0.5, 0.68)
        d = np.array([-0.62, -0.78]) * (6 * math.sin(u * 26))
        # 両岸から海峡を挟む矢印。海峡の軸に直角の向き
        t = np.array([0.55, 0.835])
        for sg in (-1, 1):
            c = np.array([x, y]) + np.array([0.835, -0.55]) * 150
            arrow(a, c - sg * t * 330 + d, c - sg * t * 165 + d, WHITE, 18, q)
        put(a, 60, 900, "海峡のせまい所", 82, WHITE, q, "l")
        return a
    if j == 4:
        a = blank()
        x = np.linspace(0, 1080, 200)
        top = 470 - 190 * np.exp(-(((x - 190) / 130) ** 2)) - 230 * np.exp(-(((x - 800) / 170) ** 2))
        top += 190 * np.exp(-(((x - 440) / 85) ** 4))
        poly(a, np.vstack([np.stack([x, top], 1), [(1080, 1080), (0, 1080)]]), LAND)
        sea = (x > 345) & (x < 535)
        waves(a, 352, 528, 482, u)
        put(a, 440, 410, "海", 60)
        depth = 560 + 170 * np.exp(-(((x - 440) / 190) ** 2))
        t = np.stack([x, depth], 1)[(x > 70) & (x < 930)]
        assert (depth[sea] > top[sea] + 40).all()
        q = max(0.06, seg(u, 0, 0.42))
        line(a, t, DIM, 74, 1, halo=False)
        line(a, t, ICE, 74, q, halo=False)
        line(a, t, BG, 54, q, halo=False)
        f = 0.08 + (u * 0.95) % 0.84
        c = cut(t, 0, f)
        d = cut(t, 0, f + 0.01)[-1] - c[-1]
        if f < q:
            train(a, c[-1][0], c[-1][1] + 24, -math.degrees(math.atan2(d[1], d[0])), 0.4, WHITE)
        put(a, 70, 850, f"{18.7 * min(1, q):.1f}km", 150, ICE, 1, "l")
        k = seg(u, 0.5, 0.62)
        put(a, 500, 130 + 4 * math.sin(u * 20), "1975年 日本一", 116, MINT, k)
        put(a, 70, 1000, "高さを強調した模式図", 46, GREY, 1, "l")
        return a
    a = blank()
    x0, x1, y = 90, 920, 640
    poly(a, [(0, 520), (230, 420), (330, 520), (720, 520), (830, 400), (1080, 520), (1080, 1080), (0, 1080)], LAND)
    box(a, 330, 512, 720, 575, BG)
    waves(a, 332, 718, 525, u)
    t = np.linspace(0, 1, 60)
    p = np.stack([x0 + (x1 - x0) * t, 600 + 125 * np.sin(np.pi * t)], 1)
    line(a, p, ICE, 16)
    run(a, p, (u * 1.2) % 1)
    for x, n, c in ((x0, "奥津軽いまべつ", "l"), (x1, "木古内", "r")):
        dot(a, x, 600, 22, WHITE)
    put(a, 40, 800, "奥津軽いまべつ", 54, WHITE, 1, "l")
    put(a, 950, 800, "木古内", 54, WHITE, 1, "r")
    arrow(a, (500, 920), (80, 920), WHITE, 9, 1)
    arrow(a, (500, 920), (930, 920), WHITE, 9, 1)
    put(a, 505, 920, f"{75 * max(0.1, seg(u, 0, 0.4)):.0f}km", 110)
    ask(a, 505, 250, 300, WHITE, 1, u)
    put(a, 950, 1010, "模式図", 46, GREY, 1, "r")
    return a


def waves(a, x0, x1, y, u, color=WHITE):
    x = np.linspace(x0, x1, 80)
    line(a, np.stack([x, y + 7 * np.sin(x / 17 + u * 22)], 1), color, 6, halo=False)


# ---- 青函トンネル
GAP = 74.8
TUNNEL, SEA = (6.0, 59.85), (19.65, 42.95)  # 奥津軽いまべつからの km。海の区間は、線路と海岸線から


@lru_cache(1)
def seikan():
    """線路と、トンネルの両端、海の下の両端の割合。"""
    p = between("北海道", "奥津軽いまべつ", "木古内")
    d = np.hypot(np.diff(p[:, 0]) * math.cos(math.radians(41.4)), np.diff(p[:, 1])) * 111.2
    s = np.r_[0, np.cumsum(d)]
    at = [s[np.hypot(*(p - q).T).argmin()] for q in ((140.4582, 41.1777), (140.3117, 41.5833))]
    assert abs(at[1] - at[0] - 53.85) < 0.6, at
    return p, (at[0] / s[-1], SEA[0] / GAP, SEA[1] / GAP, at[1] / s[-1])


def part(p, f0, f1):
    """経度と緯度の線を割合で切る。"""
    return cut(p, f0, f1)


def bore(a, X, u, f=1.0):
    """青函トンネルの断面の模式図。X は入口からの km を画面の x にする関数。海面は y = 430。"""
    k = np.linspace(-12, 66, 300)
    s0, s1 = 13.55, 36.85
    m = (s0 + s1) / 2
    ground = 430 - 170 * np.exp(-(((k - 7.5) / 3.6) ** 2)) - 200 * np.exp(-(((k - 44.5) / 4.6) ** 2)) - 18
    inside = np.clip(1 - ((k - m) / ((s1 - s0) / 2)) ** 2, 0, 1)
    ground = np.where((k > s0) & (k < s1), 430 + 170 * inside**0.6, ground)
    poly(a, np.vstack([np.stack([X(k), ground], 1), [(X(66), 1080), (X(-12), 1080)]]), LAND)
    waves(a, X(s0) + 4, X(s1) - 4, 430, u)
    t = np.linspace(0, 53.85, 160)
    y = 425 + 330 * np.sin(np.pi * np.clip(t / 53.85, 0, 1)) ** 0.8
    return np.stack([X(t), y], 1), (s0 / 53.85, s1 / 53.85)


def longest(j, u):
    p0, (t0, s0, s1, t1) = seikan()
    st = lonlat("北海道", "奥津軽いまべつ", "木古内")
    if j < 2:
        far = fit(139.95, 41.08, 140.8, 41.74, (90, 130, 930, 980))
        cam = drift(far, u if j == 0 else 1 + u, 0.05)
        a = shot("shinkansen-tsugaru", cam)
        for x, y, n in ((140.43, 41.02, "青森"), (140.1, 41.62, "北海道")):
            put(a, *xy(cam, (x, y)), n, 60, GREY)
        p, e = xy(cam, p0), xy(cam, st)
        line(a, p, ICE, 16)
        if j == 0:
            run(a, p, (u * 1.1 + 0.03) % 1)
            put(a, e[0][0] + 36, e[0][1] - 12, "奥津軽", 60, WHITE, 1, "l")
            put(a, e[0][0] + 36, e[0][1] + 56, "いまべつ", 60, WHITE, 1, "l")
            put(a, e[1][0] + 34, e[1][1] - 20, "木古内", 60, WHITE, 1, "l")
            ask(a, 720, 500, 300, WHITE, 1, u)
        else:
            f = t0 + (t1 - t0) * max(0.05, seg(u, 0, 0.5))
            for g0, g1, c in ((t0, s0, MINT), (s0, s1, CORAL), (s1, t1, MINT)):
                if f > g0:
                    line(a, part(p, g0, min(f, g1)), c, 24)
            mid = lambda g0, g1: part(p, 0, (g0 + g1) / 2)[-1]  # noqa: E731
            put(a, *(mid(t0, s0) + [-45, 50]), "山の下", 80, MINT, seg(u, 0.12, 0.22), "r")
            put(a, *(mid(s0, s1) + [60, 0]), "海の下", 96, CORAL, seg(u, 0.25, 0.35), "l")
            put(a, *(mid(s1, t1) + [60, 0]), "山の下", 80, MINT, seg(u, 0.4, 0.5), "l")
            if u > 0.5:
                run(a, part(p, t0, t1), (u - 0.5) / 0.5)
            for i, w in enumerate(("青函", "トンネル")):
                put(a, 50, 610 + 90 * i, w, 84, WHITE, seg(u, 0.5, 0.6), "l")
        for q in e:
            dot(a, *q, 17, WHITE)
        return a
    if j == 2:
        a = blank()
        k = 800 / 76.7
        x0 = 80
        rows = (
            (300, ("東京", "小田原"), 76.7, (6.7, 25.5), ("品川", "新横浜"), "間の駅 2つ", GREY, "約77km"),
            (730, ("奥津軽いまべつ", "木古内"), 74.8, (), (), "間の駅 0", ICE, "約75km"),
        )
        for i, (y, names, km, mids, words, note, c, num) in enumerate(rows):
            q = max(0.04, seg(u, 0.02 + 0.2 * i, 0.32 + 0.2 * i))
            x1 = x0 + km * k
            line(a, [(x0, y), (x1, y)], DIM, 12)
            line(a, [(x0, y), (x1, y)], c, 20, q)
            if q > 0.98:
                run(a, np.array([(x0, y), (x1, y)]), (u * 1.3 + 0.3 * i) % 1, tail=0.07)
            dot(a, x0, y, 20, WHITE)
            put(a, 50, y - 80, names[0], 60, WHITE, 1, "l")
            if q > 0.95:
                dot(a, x1, y, 20, WHITE)
            put(a, 940, y - 80, names[1], 60, WHITE, seg(q, 0.7, 0.98), "r")
            for m, w in zip(mids, words):
                g = seg(u, 0.12 + 0.004 * m, 0.22 + 0.004 * m)
                dot(a, x0 + m * k, y, 17 * g, MINT)
                put(a, x0 + m * k + (10 if m > 10 else 0), y + 68, w, 54, MINT, g)
            put(a, 940, y + 68, num, 66, c if i else WHITE, seg(q, 0.7, 0.98), "r")
            put(a, 80, y + (165 if i == 0 else 100), note, 84, MINT if i == 0 else CORAL, seg(u, 0.35 + 0.23 * i, 0.45 + 0.23 * i), "l")
        return a
    if j in (3, 4):
        a = blank()
        z = 15.4 if j == 3 else 15.4 + 6.6 * seg(u, 0, 0.18)
        X = lambda k: 500 + (k - 26.9 + (1.7 * (z - 15.4) / 6.6)) * z  # noqa: E731
        t, (g0, g1) = bore(a, X, u)
        put(a, X(25.2), 505, "津軽海峡", 58)
        if j == 3:
            q = max(0.05, seg(u, 0.0, 0.4))
            line(a, t, ICE, 26, q)
            under = seg(u, 0.5, 0.75)
            if under > 0.05:
                line(a, t[(t[:, 0] > X(13.55)) & (t[:, 0] < X(13.75 + 23.1 * under))], CORAL, 26, halo=False)
            run(a, t, (u * 1.2) % 1 * q)
            put(a, 60, 110, f"約{54 * min(q, 1):.0f}km", 130, ICE, 1, "l")
            put(a, 580, 118, "トンネル", 62, ICE, 1, "l")
            y = 812
            if under > 0.05:
                x0, x1 = X(13.55), X(13.55 + 23.3 * under)
                for x in (x0, x1):
                    line(a, [(x, 520 if x == x0 else 520), (x, y + 20)], CORAL, 4, 1, (10, 10), False)
                line(a, [(x0, y), (x1, y)], CORAL, 10)
                put(a, X(25.2), 888, f"約{23 * min(1, under * 1.3):.0f}km", 112, CORAL, min(1, under * 3))
        else:
            line(a, t, ICE, 26)
            run(a, t, (u * 0.9 + 0.1) % 1)
            gone = seg(u, 0.5, 0.62)
            for i, (km, n) in enumerate(((13.9, "竜飛海底駅"), (36.5, "吉岡海底駅"))):
                q = seg(u, 0.1 + 0.12 * i, 0.22 + 0.12 * i)
                x, y = t[np.abs(t[:, 0] - X(km)).argmin()]
                c = mix(MINT, GREY, gone)
                box(a, x - 74 * q, y - 34 * q, x + 74 * q, y + 34 * q, BG)
                box(a, x - 66 * q, y - 26 * q, x + 66 * q, y + 26 * q, c)
                put(a, x + (-40 if i == 0 else 40), y + 100, n, 62, "#%02x%02x%02x" % c, q)
                cross(a, x, y, 62, CORAL, seg(u, 0.52 + 0.05 * i, 0.62 + 0.05 * i))
            put(a, 500, 130 + 4 * math.sin(u * 20), "2014年 廃止", 116, CORAL, gone)
        put(a, 60, 1015, "高さを強調した模式図", 46, GREY, 1, "l")
        return a
    a = blank()
    y, x0, x1 = 700, 250, 750
    line(a, [(0, y + 6), (1080, y + 6)], GREY, 10, halo=False)
    for x, n in ((x0, "東京"), (x1, "上野")):
        line(a, [(x, 545), (x, y)], GREY, 12, halo=False)
        sign(a, x, 460, n)
    f = 0.5 - 0.5 * math.cos(u * 11)
    train(a, x0 + (x1 - x0) * f, y, 0, 0.62)
    q = max(0.35, seg(u, 0, 0.3))
    for d in (-1, 1):
        arrow(a, (500, 830), (500 + d * 250, 830), WHITE, 10, q)
    put(a, 500, 920, "4kmもない", 104)
    ask(a, 500, 200, 280, WHITE, 1, u)
    put(a, 950, 1010, "模式図", 46, GREY, 1, "r")
    return a


def sign(a, x, y, name, w=150, color=ICE, size=96):
    """駅名の板。"""
    box(a, x - w, y - 85, x + w, y + 85, WHITE)
    box(a, x - w, y + 48, x + w, y + 85, color)
    im = Image.fromarray(a)
    ImageDraw.Draw(im).text((x, y - 18), name, fill=BG, font=font(size), anchor="mm")
    a[:] = np.array(im)


# ---- 東京〜上野
def island(a, x0, x1, y, color, alpha=1.0, label=None, q=1.0):
    """上から見た島のホームと、その両側の線路。"""
    for d in (-78, 78):
        line(a, [(x0 - 50, y + d), (x1 + 80, y + d)], mix(GREY, BG, 1 - alpha), 7, halo=False)
    box(a, x0, y - 42, x1, y + 42, color, alpha)
    if label:
        put(a, (x0 + x1) / 2, y, label, 54, WHITE, q)


def car(a, x, y, color=ICE, w=400, way=1):
    """上から見た電車。x は先頭。way が -1 なら左向き。"""
    s = way
    poly(a, [(x - s * w, y - 24), (x - s * 34, y - 24), (x, y - 8), (x, y + 8), (x - s * 34, y + 24), (x - s * w, y + 24)], color)
    for k in range(3):
        e = sorted((x - s * (w - 20 - k * (w - 60) / 3), x - s * (w - (k + 1) * (w - 60) / 3)))
        box(a, e[0], y - 9, e[1], y + 9, BG)


def shortest(j, u):
    track = between("東北", "東京", "上野")
    st = lonlat("東北", "東京", "上野")
    if j == 0:
        cam = drift(fit(139.735, 35.674, 139.815, 35.72, (90, 180, 900, 900)), u, 0.06)
        a = shot("shinkansen-ueno", cam)
        full = between("東北", "東京", "大宮")
        line(a, xy(cam, full), mix(ICE, BG, 0.55), 10)
        p, e = xy(cam, track), xy(cam, st)
        line(a, p, ICE, 20)
        run(a, p, 0.5 - 0.5 * math.cos(u * 9), tail=0)
        for q, n in zip(e, ("東京駅", "上野駅")):
            ring(a, *q, 40 + 14 * ((u * 4) % 1), WHITE, 5)
            dot(a, *q, 24, WHITE)
            put(a, q[0] - 75, q[1], n, 92, WHITE, 1, "r")
        ask(a, e[:, 0].mean() + 230, e[:, 1].mean(), 280, WHITE, 1, u)
        return a
    if j == 1:
        a = blank()
        put(a, 60, 120, "東京駅", 104, WHITE, 1, "l")
        for i, y in enumerate((330, 560)):
            island(a, 60, 560, y, LAND)
            put(a, 310, y, "ホーム", 50)
        for i, y in enumerate((252, 408, 482, 638)):
            x = 60 + 500 * max(0.4, seg(u, -0.1 + 0.05 * i, 0.12 + 0.05 * i))
            car(a, x, y, ICE, 440)
        q = seg(u, 0.32, 0.5)
        if q > 0:
            y = 850
            line(a, [(560, y), (1080, y)], GREY, 7, halo=False)
            car(a, 1100 - 740 * q + 14 * math.sin(u * 30) * q, y, CORAL, 400, -1)
        cross(a, 230, 850, 60 + 5 * math.sin(u * 22), CORAL, seg(u, 0.52, 0.62))
        put(a, 60, 970, "入る線路がない", 84, CORAL, seg(u, 0.55, 0.65), "l")
        put(a, 950, 1015, "模式図", 46, GREY, 1, "r")
        return a
    if j == 2:
        cam = drift(fit(139.52, 35.655, 139.9, 35.93, (90, 150, 920, 950)), u, 0.05)
        a = shot("shinkansen-omiya", cam)
        p = xy(cam, between("東北", "東京", "大宮"))
        e = xy(cam, lonlat("東北", "東京", "上野", "大宮"))
        line(a, p, mix(ICE, BG, 0.6), 14)
        f = max(0.03, seg(u, 0.02, 0.45))
        line(a, p, ICE, 18, f, halo=False)
        run(a, p, f if u < 0.5 else (u - 0.5) * 2)
        station(a, e[0], "東京", 44, 10, 88)
        dot(a, *e[1], 15, GREY)
        put(a, e[1][0] - 44, e[1][1] - 5, "上野は駅なし", 62, WHITE, seg(u, 0.12, 0.24), "r")
        station(a, e[2], "大宮", 44, -10, 88)
        put(a, 60, 980, "はじめの計画", 80, WHITE, 1, "l")
        ring(a, *e[2], (46 + 8 * math.sin(u * 24)) * seg(u, 0.42, 0.52), MINT, 10)
        put(a, e[2][0] + 44, e[2][1] + 90, "次の駅", 72, MINT, seg(u, 0.42, 0.52), "l")
        return a
    if j == 3:
        a = blank()
        put(a, 60, 110, "東京駅", 104, WHITE, 1, "l")
        put(a, 60, 210, "東北新幹線のホーム（当時の計画）", 54, WHITE, 1, "l")
        gone = seg(u, 0.35, 0.55)
        y0, y1 = 420, 700
        island(a, 60, 900, y0, mix(ICE, BG, 0.35))
        island(a, 60, 900, y1, mix(ICE, BG, 0.35), max(0.0, 1 - gone))
        c = 940 - 760 * (1 - seg(u, 0, 0.2))
        car(a, min(c, 880), y0 - 78, WHITE, 420)
        car(a, 560 + 330 * math.sin(max(0, u - 0.2) * 5), y0 + 78, WHITE, 420)
        if gone < 1:
            for y in (y1 - 78, y1 + 78):
                x = min(c, 880) + 700 * gone
                if x - 420 < 1080:
                    car(a, x, y, mix(WHITE, BG, gone), 420)
        if gone > 0:
            for p in ([(60, y1 - 42), (900, y1 - 42)], [(900, y1 + 42), (60, y1 + 42)], [(60, y1 - 42), (60, y1 + 42)], [(900, y1 - 42), (900, y1 + 42)]):
                line(a, p, CORAL, 6, 1, (18, 14), False)
            cross(a, 480, y1, 58 + 4 * math.sin(u * 22), CORAL, gone)
        n = "2つ" if u < 0.45 else "1つ"
        put(a, 480, 910 + (0 if u < 0.45 else 5 * math.sin(u * 20)), f"ホーム {n}", 130, WHITE if u < 0.45 else CORAL)
        put(a, 950, 1015, "模式図", 46, GREY, 1, "r")
        return a
    if j == 4:
        a = blank()
        g = 330
        box(a, 0, g, 1080, 1080, LAND)
        box(a, 120, 130, 520, g, GREY)
        for k in range(5):
            box(a, 150 + 75 * k, 200, 195 + 75 * k, 250, BG)
        put(a, 545, 170, "上野駅", 100, WHITE, 1, "l")
        put(a, 545, 270, "地上", 56, WHITE, 1, "l")
        dig = max(0.06, seg(u, 0.0, 0.3))
        y0, y1 = 560, 860
        box(a, 60, y0, 60 + 850 * dig, y1, BG)
        line(a, [(500, g), (500, y0)], GREY, 40, seg(u, 0.05, 0.25), halo=False)
        put(a, 90, 480, "地下", 84, MINT, seg(u, 0.1, 0.2), "l")
        for i, x in enumerate((275, 695)):
            q = seg(u, 0.28 + 0.12 * i, 0.4 + 0.12 * i)
            box(a, x - 90, y1 - 70 * q, x + 90, y1, MINT)
            put(a, x, y1 + 65, f"ホーム {i + 1}", 66, MINT, q)
            for m, d in enumerate((-150, 150)):
                t = seg(u, 0.5 + 0.06 * (2 * i + m), 0.6 + 0.06 * (2 * i + m))
                if t > 0:  # 正面から見た電車が、奥から近づく
                    s = 0.35 + 0.65 * t
                    X, Y = x + d, y1 - 8
                    b = 3 * math.sin(u * 40 + m) if t == 1 else 0
                    poly(a, [(X - 50 * s, Y), (X - 50 * s, Y - 100 * s + b), (X - 28 * s, Y - 140 * s + b), (X + 28 * s, Y - 140 * s + b), (X + 50 * s, Y - 100 * s + b), (X + 50 * s, Y)], ICE)
                    box(a, X - 32 * s, Y - 120 * s + b, X + 32 * s, Y - 78 * s + b, BG)
                    for k in (-34, 34):
                        dot(a, X + k * s, Y - 34 * s + b, 8 * s, WHITE, 0)
        for k in range(4):  # 地上から地下へ降りる人の流れ
            f = (u * 1.6 + k / 4) % 1
            if u > 0.25:
                dot(a, 500, g + (y0 - g) * f, 13, WHITE, 0)
        put(a, 950, 1015, "模式図", 46, GREY, 1, "r")
        return a
    a = blank()
    sign(a, 480, 470, "米原", 380, ICE, 130)
    put(a, 100, 610, "米原", 60, WHITE, 1, "l")
    put(a, 860, 610, "つぎは 京都", 60, WHITE, 1, "r")
    p = np.array([(100, 710), (860, 710)])
    line(a, p, ICE, 18)
    run(a, p, (u * 1.3) % 1)
    for x, _ in p:
        dot(a, x, 710, 22, WHITE)
    put(a, 480, 850, f"{68 * max(0.1, seg(u, 0, 0.4)):.0f}km", 150)
    ask(a, 480, 210, 280, WHITE, 1, u)
    put(a, 950, 1010, "模式図", 46, GREY, 1, "r")
    return a


# ---- 米原〜京都
@lru_cache(1)
def ritto():
    """栗東市の外側の輪と、駅の予定地のおよその位置 (米原から 44 km の線路の上)。"""

    def make():
        g = r.admin().set_index("city").g["栗東市"]
        return [c.tolist() for c in r.rings(g, 0.0005)]

    p = between("東海道", "米原", "京都")
    return [np.array(c) for c in saved("ritto", make)], cut(p, 0, 44 / 68.1)[-1]


def dashed_ring(a, x, y, rad, color, turn, w=10):
    for k in range(10):
        t = np.linspace(k * 0.628 + turn, k * 0.628 + 0.4 + turn, 8)
        line(a, np.stack([x + rad * np.cos(t), y + rad * np.sin(t)], 1), color, w, halo=False)


def tokaido(j, u):
    track = between("東海道", "米原", "京都")
    st = lonlat("東海道", "米原", "京都")
    wide = fit(135.72, 34.93, 136.34, 35.42, (90, 130, 910, 960))
    if j < 3:
        rings_, spot = ritto()
        near = fit(135.85, 34.93, 136.15, 35.13, (80, 160, 930, 900))
        c0 = drift(wide, 1, 0.05)
        mid = move(c0, near, 0.45)
        cam = {
            0: drift(wide, u, 0.05),
            1: drift(move(c0, mid, seg(u, 0, 0.35)), u, 0.02),
            2: drift(move(drift(mid, 1, 0.02), near, seg(u, 0, 0.3)), u, 0.04),
        }[j]
        a = shot("shinkansen-biwa", cam)
        p, e, s = xy(cam, track), xy(cam, st), xy(cam, spot)
        if j == 2:
            q = seg(u, 0.12, 0.3)
            for c in rings_:
                poly(a, xy(cam, c), WHITE, 0.24 * q)
                if q > 0:
                    line(a, xy(cam, np.vstack([c, c[:1]])), WHITE, 5, q, halo=False)
        line(a, p, ICE, 16)
        put(a, *xy(cam, (136.08, 35.25)), "琵琶湖", 66, GREY, {0: 1, 1: 1 - seg(u, 0.4, 0.5), 2: 0}[j])
        if j == 0:
            run(a, p, (u * 1.1 + 0.03) % 1)
            station(a, e[0], "米原", -30, -40, 80)
            station(a, e[1], "京都", 0, 74, 80)
            ask(a, 800, 770, 250, WHITE, 1, u)
            return a
        for q, n, d in zip(e, ("米原", "京都"), ((-30, -40), (0, 74))):
            if 0 < q[0] < 1000 and 0 < q[1] < 1000 and j == 1:
                station(a, q, n, *d, 80)
        if j == 1:
            q, stop = seg(u, 0.1, 0.28), seg(u, 0.5, 0.62)
            dashed_ring(a, *s, 78 * q + 0.1, CORAL, u * 5)
            dot(a, *s, 34 * q, mix(CORAL, GREY, stop))
            put(a, s[0] + 105, s[1] + 45, "新しい駅", 88, CORAL, q, "l")
            cross(a, *s, 74 + 5 * math.sin(u * 22), WHITE, stop, 20)
            put(a, 480, 130, "中止", 170, CORAL, stop)
            return a
        run(a, p, 0.45 + 0.4 * ((u * 1.4) % 1), tail=0.04)
        dashed_ring(a, *s, 62, CORAL, u * 5)
        dot(a, *s, 26, CORAL)
        put(a, *(xy(cam, (136.02, 34.985)) + [30, 20]), "栗東市", 100, WHITE, seg(u, 0.2, 0.35))
        q = seg(u, 0.45, 0.58)
        put(a, s[0] - 45, s[1] - 325, "南びわ湖駅", 110, CORAL, q)
        put(a, s[0] - 45, s[1] - 230, "（仮の名前）", 60, CORAL, q)
        return a
    if j == 3:
        a = blank()
        x0, x1, y = 130, 850, 760
        q = seg(u, 0.05, 0.62)
        gone = seg(u, 0.62, 0.72)
        base = 600
        box(a, 60, base, 920, base + 12, GREY)
        c = mix(ICE, DIM, gone)
        for k in range(4):  # 途中まで建つ駅の柱と床
            h = 210 * max(0, min(1, q * 1.6 - 0.25 * k))
            box(a, 240 + 150 * k, base - h, 280 + 150 * k, base, c)
        box(a, 210, base - 250, 210 + 560 * max(0, min(1, (q - 0.55) * 1.4)), base - 210, c)
        swing = math.sin(u * 14) * (1 - gone)
        line(a, [(860, base), (860, 190)], GREY, 12, halo=False)  # クレーン
        tip = (560 + 70 * swing, 170)
        line(a, [(900, 215), tip], GREY, 12, halo=False)
        line(a, [tip, (tip[0], 280 + 25 * swing)], GREY, 5, halo=False)
        cross(a, 480, 430, 150 + 6 * math.sin(u * 22), CORAL, gone, 34)
        line(a, [(x0, y), (x1, y)], DIM, 14, halo=False)
        line(a, [(x0, y), (x1, y)], WHITE, 14, max(q, 0.02), halo=False)
        dot(a, x0, y, 24, WHITE)
        dot(a, x0 + (x1 - x0) * q, y, 20 + 3 * math.sin(u * 25), WHITE)
        put(a, 60, 835, "2006年5月", 72, WHITE, 1, "l")
        put(a, 60, 920, "工事開始", 80, ICE, 1, "l")
        if gone > 0:
            dot(a, x1, y, 28, CORAL)
        put(a, 950, 835, "2007年10月", 72, WHITE, gone, "r")
        put(a, 950, 925, "中止", 100, CORAL, gone, "r")
        put(a, 60, 1020, "模式図", 46, GREY, 1, "l")
        return a
    if j == 4:
        a = blank()
        names = "東京 品川 新横浜 小田原 熱海 三島 新富士 静岡 掛川 浜松 豊橋 三河安城 名古屋 岐阜羽島 米原 京都 新大阪".split()
        km = [pairs()[p]["track_km"] for p in zip(names, names[1:])]
        base, k, w = 850, 8.6, 54
        order = sorted(range(16), key=lambda i: -km[i])
        for i, v in enumerate(km):
            q = max(0.12, seg(u, 0.015 * i, 0.2 + 0.015 * i))
            hot = seg(u, 0.4, 0.5) if i == order[0] else 0
            x = 60 + w * i
            box(a, x + 5, base - v * k * q, x + w - 5, base, mix(ICE, CORAL, hot) if i == order[0] else mix(ICE, BG, 0.45))
        line(a, [(50, base + 4), (935, base + 4)], GREY, 6, halo=False)
        put(a, 50, base + 60, "東京", 56, WHITE, 1, "l")
        put(a, 940, base + 60, "新大阪", 56, WHITE, 1, "r")
        f = (u * 1.25) % 1
        dot(a, 60 + 864 * f, base + 4, 15, WHITE)
        x = 60 + w * (order[0] + 0.5)
        q = seg(u, 0.42, 0.54)
        put(a, 940, base - km[order[0]] * k - 130, "米原〜京都", 72, CORAL, q, "r")
        put(a, 940, base - km[order[0]] * k - 50 + 3 * math.sin(u * 20), "約68km", 74, CORAL, q, "r")
        assert names[order[1]] == "新横浜"
        q = seg(u, 0.62, 0.74)
        y = base - km[order[1]] * k
        put(a, 60, y - 130, "2位 新横浜〜小田原", 50, WHITE, q, "l")
        put(a, 60, y - 56, "約51km", 72, WHITE, q, "l")
        return a
    a = blank()
    e = np.array([(860, 330), (130, 560)])
    t = np.linspace(0, 1, 80)[:, None]
    p = e[0] * (1 - t) + e[1] * t + np.array([0.31, 0.95]) * (330 * np.sin(np.pi * t) ** 0.9 + 26 * np.sin(t * 17) * np.sin(np.pi * t))
    line(a, e, WHITE, 10, max(0.1, seg(u, 0, 0.4)), DASH)
    line(a, p, ICE, 20)
    run(a, p, (u * 1.15 + 0.05) % 1)
    for q, n, d in zip(e, ("東京", "名古屋"), (-80, -104)):
        dot(a, *q, 24, WHITE)
        put(a, q[0], q[1] + d, n, 92)
    ask(a, 420, 230, 300, WHITE, 1, u)
    put(a, 640, 900, "新幹線", 72, ICE)
    put(a, 950, 1010, "模式図", 46, GREY, 1, "r")
    return a


# ---- 東京〜名古屋
@lru_cache(1)
def straight():
    """東京駅から名古屋駅までの最短の線。(経度, 緯度) と、その地面の高さ (m)。"""
    p = arc(*lonlat("東海道", "東京", "名古屋"), 1400)[0]

    def make():
        g, lon, lat = r.dem(11).grid(136.8, 35.0, 139.9, 35.8)
        ix = np.abs(lon[None] - p[:, :1]).argmin(1)
        iy = np.abs(lat[None] - p[:, 1:]).argmin(1)
        z = np.nan_to_num(np.maximum(g[iy, ix], 0))
        return [round(float(v), 1) for v in z]

    z = np.array(saved("tokyo-nagoya-ground", make))
    assert 2500 < z.max() < 2650 and p[np.abs(p[:, 0] - 138.7274).argmin(), 1] > 35.45  # 富士山 (北緯 35.36 度) の北
    return p, z


def alps_high(cam):
    return r.stencil("shinkansen-alps", "high", cam)


def glow(a, cam, q):
    al = (alps_high(cam) / 255 * 0.8 * q)[..., None]
    a[:] = np.round(a * (1 - al) + np.array(rgb(HIGH)) * al)


FUJI = (138.7274, 35.3606)


def tokyo_nagoya(j, u):
    track = between("東海道", "東京", "名古屋")
    st = lonlat("東海道", "東京", "名古屋")
    line0, ground = straight()
    wide = fit(136.75, 34.5, 139.85, 35.85, (70, 260, 940, 820))
    if j == 0:
        cam = drift(wide, u, 0.04)
        a = shot("shinkansen-alps", cam)
        p, s, e = xy(cam, track), xy(cam, line0), xy(cam, st)
        poly(a, np.vstack([p, s[::-1]]), MINT, 0.22 * seg(u, 0.25, 0.5))
        line(a, s, WHITE, 9, max(0.05, seg(u, 0, 0.35)), DASH)
        line(a, p, ICE, 16)
        run(a, p, (u * 1.15 + 0.05) % 1)
        station(a, e[0], "東京", 0, -70, 80)
        station(a, e[1], "名古屋", 0, -92, 80)
        ask(a, 480, 190, 290, WHITE, 1, u)
        put(a, 500, 960, "＋約75km", 120, MINT, seg(u, 0.35, 0.5))
        return a
    if j == 1:
        near = fit(137.2, 34.5, 139.2, 36.0, (60, 100, 960, 960))
        cam = drift(move(drift(wide, 1, 0.04), near, seg(u, 0, 0.25)), u, 0.04)
        a = shot("shinkansen-alps", cam)
        glow(a, cam, seg(u, 0.05, 0.25))
        p, s = xy(cam, track), xy(cam, line0)
        line(a, s, WHITE, 9, 1, DASH)
        line(a, p, ICE, 16)
        hit = s[np.abs(line0[:, 0] - 138.32).argmin()]
        go = seg(u, 0.2, 0.42)
        x0 = s[np.abs(line0[:, 0] - 139.0).argmin()]
        if u < 0.5:
            dot(a, *(x0 + (hit - x0) * go), 20, WHITE)
        cross(a, *hit, 46, CORAL, seg(u, 0.4, 0.48), 18)
        put(a, hit[0] - 20, hit[1] - 170, "南アルプス", 104, HIGH, seg(u, 0.1, 0.22))
        if u > 0.5:
            run(a, p, 0.25 + 0.5 * (u - 0.5) / 0.5, tail=0.06)
        q = xy(cam, (138.3, 34.82))
        put(a, q[0] + 60, q[1] + 135, "よけた？", 110, ICE, seg(u, 0.55, 0.65))
        return a
    if j == 2:
        cam = drift(fit(136.75, 34.5, 139.85, 35.85, (80, 170, 930, 660)), u, 0.03)
        a = shot("shinkansen-alps", cam)
        p, s, e = xy(cam, track), xy(cam, line0), xy(cam, st)
        q = seg(u, 0.02, 0.5)
        line(a, s, WHITE, 9, max(q, 0.02), DASH)
        head = line(a, p, ICE, 14, max(q, 0.02))
        dot(a, *(head if q < 1 else cut(p, 0, seg(u, 0.5, 1))[-1]), 15, WHITE)
        station(a, e[0], "東京", 0, -62, 64)
        station(a, e[1], "名古屋", 0, -78, 64)
        x0, x1, x2 = 60, 60 + 550 * 268 / 343, 610
        for y, x, c, w, n in ((760, x1, WHITE, "まっすぐ", "268km"), (930, x2, ICE, "新幹線", "340km以上")):
            put(a, x0, y - 62, w, 54, c, 1, "l")
            box(a, x0, y - 26, x0 + (x - x0) * max(q, 0.03), y + 42, c)
            put(a, x + 24, y + 8, n, 64 if c == WHITE else 56, c, seg(u, 0.4, 0.5), "l")
        d = seg(u, 0.58, 0.75)
        box(a, x1, 904, x1 + (x2 - x1) * d, 972, MINT)
        return a
    if j == 3:
        cam = fit(136.75, 34.9, 139.85, 35.75, (70, 110, 940, 480))
        a = shot("shinkansen-alps", cam)
        glow(a, cam, 0.7)
        s, f = xy(cam, line0), xy(cam, FUJI)
        line(a, s, WHITE, 8, 1, DASH)
        q = min(1, max(0.02, u / 0.8))
        q = q if u < 0.8 else 1
        i = round(q * (len(line0) - 1))
        poly(a, [(f[0] - 22, f[1] + 16), (f[0] + 22, f[1] + 16), (f[0], f[1] - 22)], CORAL)
        put(a, f[0] + 10, f[1] + 62, "富士山", 60, CORAL)
        a[560:] = rgb(BG)
        # 断面。東京を右に置き、地図と同じ横の位置にそろえる
        x, y = s[:, 0], 960 - ground * 0.125
        dim = np.vstack([np.stack([x, y], 1), [(x[-1], 962), (x[0], 962)]])
        poly(a, dim, LAND)
        poly(a, np.vstack([np.stack([x[: i + 1], y[: i + 1]], 1), [(x[i], 962), (x[0], 962)]]), HIGH)
        line(a, [(x[-1], 964), (x[0], 964)], GREY, 6, halo=False)
        dot(a, *s[i], 18, WHITE)
        if u < 0.8:
            dot(a, x[i], y[i], 18, WHITE)
            line(a, [s[i], (x[i], y[i])], WHITE, 3, 1, (8, 12), False)
        top = int(ground.argmax())
        k = seg(u, 0.36, 0.46)
        put(a, x[top] - 40, y[top] - 60, "南アルプス 約2,600m", 66, HIGH, k)
        if u > 0.8:
            ring(a, x[top], y[top], 20 + 60 * ((u - 0.8) * 8 % 1), WHITE, 7)
        put(a, 940, 1010, "東京", 54, WHITE, 1, "r")
        put(a, 60, 1010, "名古屋", 54, WHITE, 1, "l")
        put(a, 500, 1010, "高さを強調", 46, GREY)
        return a
    if j == 4:
        go = seg(u, 0.02, 0.98)
        pos = cut(track, 0, go)[-1] if go > 0 else track[0]
        cam = fit(pos[0] - 0.62, pos[1] - 0.45, pos[0] + 0.62, pos[1] + 0.45, (60, 120, 940, 900))
        lo = fit(136.95, 34.6, 139.75, 35.6, (60, 120, 940, 900))
        cam[0] = min(max(pos[0], 137.25), 139.4)
        cam[1] = r.merc(np.clip(pos[1] + 0.12, 34.95, 35.55))
        cam = move(cam, lo, 1 - seg(u, 0, 0.12) + seg(u, 0.88, 1))
        a = shot("shinkansen-alps", cam)
        p = xy(cam, track)
        line(a, p, mix(ICE, BG, 0.4), 14)
        line(a, p, ICE, 18, go, halo=False)
        for n, d in (("東京", (-30, -62)), ("静岡", (0, -78)), ("浜松", (0, -78)), ("名古屋", (40, -60))):
            q = xy(cam, tracks()["東海道"]["st"][n][:2])
            if 60 < q[0] < 930 and 60 < q[1] < 1000:
                hot = n in ("静岡", "浜松")
                dot(a, *q, 20 if hot else 14, MINT if hot else WHITE)
                put(a, q[0] + d[0], q[1] + d[1], n, 96 if hot else 64, MINT if hot else WHITE)
        q = xy(cam, (138.2, 34.42))
        if 150 < q[0] < 900 and q[1] < 1000:
            put(a, *q, "海", 90, GREY)
        dot(a, *xy(cam, pos), 20, WHITE)
        return a
    a = blank()
    x = np.linspace(0, 1080, 200)
    top = 700 - 330 * np.exp(-(((x - 420) / 150) ** 2)) - 190 * np.exp(-(((x - 700) / 120) ** 2)) + 12 * np.sin(x / 23)
    poly(a, np.vstack([np.stack([x, top], 1), [(1080, 1080), (0, 1080)]]), LAND)
    for px, py in ((420, top[np.abs(x - 420).argmin()]),):
        m = (np.abs(x - px) < 90)
        poly(a, np.vstack([np.stack([x[m], top[m]], 1), np.stack([x[m][::-1], top[m][::-1] * 0 + top[m].max() + 14 * np.sin(x[m] / 9)], 1)]), HIGH)
    t = np.array([(0, 790), (1080, 790)])
    line(a, t, WHITE, 96, 1, halo=False)
    line(a, t, BG, 78, 1, halo=False)
    line(a, [(0, 826), (1080, 826)], GREY, 6, halo=False)
    train(a, -150 + 1380 * ((u * 1.5 + 0.35) % 1), 822, 0, 0.56, ICE)
    put(a, 480, 945 + 6 * math.sin(u * 18), "？km", 170)
    ask(a, 800, 220, 260, WHITE, 1, u)
    put(a, 60, 1015, "模式図", 46, GREY, 1, "l")
    return a


def scene(name, j, u):
    lowland()
    draw = {
        "kanmon": kanmon, "longest-gap": longest, "shortest-gap": shortest, "tokaido-gap": tokaido, "tokyo-nagoya": tokyo_nagoya,
    }[name]  # fmt: skip
    return Image.fromarray(draw(j, u))
