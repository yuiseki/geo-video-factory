"""公開日を決めていない在庫 (stories-stock.txt) の場面。材料は `prep26.py stock` が out/history-stock.json に置く。
線路と駅は、駅を本線に置き直した tracks_on_track.json を読む (projects/2026/12/23/shinkansen-detours/trial/09_station_on_track.py)。"""

from functools import lru_cache
import json
import math
import numpy as np
from PIL import Image
import history as h
import railways as r
from design import BG, CORAL, ICE, MINT, WHITE
from history import DASH, OSM, S_LINE, S_PREF, arrow, ask, blank, box, cut, dot, drift, fit, line, mix, poly, put, ring, run, seg, shot, station, xy
from railways import GREY, HIGH, JAPAN, LAND

SPEC = {
    "s-shizuoka": (134.0, 32.8, 141.4, 38.0, 3300, 10, 2500),
    "s-ibaraki": (139.1, 35.7, 140.5, 36.7, 2000, 11, 700),
    "s-tohoku": (136.6, 35.0, 143.6, 41.9, 2200, 9, 1900),
    "s-ichinoseki": (140.85, 38.65, 141.4, 39.1, 1800, 12, 500),
    "s-tsugaru": (139.4, 40.4, 141.6, 42.1, 2000, 10, 1000),
}
r.SPEC.update(SPEC)
r.TINTED |= dict.fromkeys(SPEC, 1)
C_LINE = f"線路：{OSM} ／ 標高：地理院タイルを加工"
C_BOTH = f"{OSM}・国勢調査の境界データから計算"
C_POP = f"2020年国勢調査（250mメッシュ）・{OSM}から計算"
S_POP = "人口　総務省統計局「令和2年国勢調査」地域メッシュ統計（250m）を加工して作成"

META = {
    "shizuoka-third": dict(
        sub="東海道新幹線 ｜ 静岡県",
        head="のぞみは、なぜ通過？",
        credits=[C_LINE, C_BOTH, C_LINE, "鐵坊主『鉄道会社vs地方自治体』による", "2019年度。鐵坊主『鉄道会社vs地方自治体』による", C_LINE],
        description=f"""東海道新幹線の線路515kmのうち、171kmは静岡県の中にあります。割合では3分の1です。駅は、熱海、三島、新富士、静岡、掛川、浜松の6つありますが、ふだんの「のぞみ」は、どの駅にも止まりません。

理由は、大きな市場のある東京、名古屋、新大阪を最短の時間で結ぶためだといわれています。JR東海が公式にそう説明した資料は、見つけられませんでした。静岡駅の1日およそ2万人は、2019年度に新幹線に乗った人の数です。線路の長さは、地図の線から測った値です。

出典・素材
「のぞみ」が止まらない理由と乗車人員　鐵坊主『鉄道会社vs地方自治体』（KAWADE夢新書）、PRESIDENT Online（2024年2月12日）
{S_LINE}
県の形　{S_PREF}""",
    ),
    "ibaraki-pass": dict(
        sub="東北新幹線 ｜ 茨城県",
        head="なぜ駅が無い？",
        credits=[C_LINE, C_BOTH, "距離：乗りものニュース（2025年8月） ／ 標高：地理院タイルを加工", "乗りものニュース（2025年8月） ／ 模式図", "乗りものニュース（2025年8月） ／ 標高：地理院タイルを加工", "県の形：国勢調査の境界データ"],
        description=f"""東北新幹線は、茨城県の西の端、古河市と五霞町を約10km走りますが、県内に新幹線の駅はありません。新幹線が通るのに駅が無い都道府県は、茨城県だけです。

古河駅から、新幹線の止まる小山駅までは約15kmです。駅を増やすと、列車の着く時間やダイヤに影響するため、難しい面があるといわれています。地元では1988年に、駅を求める会ができました。2025年8月の時点で、具体的な計画にはなっていません。線路の長さは、地図の線から測った値です。

出典・素材
茨城県の新駅の要望　乗りものニュース（2023年8月6日、2025年8月14日）
{S_LINE}
県の形　{S_PREF}""",
    ),
    "tohoku-borders": dict(
        sub="東北新幹線 ｜ 東京〜新青森",
        head="県境を何回越える？",
        credits=[C_LINE, C_BOTH, C_BOTH, C_LINE, "模式図", C_LINE],
        description=f"""東北新幹線は、東京都、埼玉県、茨城県、栃木県、福島県、宮城県、岩手県、青森県の8つを通ります。1回ずつなら、県境を越えるのは7回です。地図の線路を20mごとに調べると、15回でした。栃木と福島、福島と宮城、宮城と岩手の境では、行ったり来たりします。

回数は、数え方と、県の形のデータの細かさで変わります。いちばん短い出入りは約40mで、200mより短い出入りを数えないと、11回になります。線路が県境を何度も越える理由は、県境と線路の形からの、この動画の考えです。

出典・素材
{S_LINE}
県の形　{S_PREF}""",
    ),
    "fewest-people": dict(
        sub="全国の新幹線の駅 100か所",
        head="人がいちばん少ない駅は？",
        credits=[C_POP, C_POP, C_POP, C_LINE, "乗りものニュース（2021年6月） ／ 模式図", C_POP],
        description=f"""全国の新幹線の駅100か所で、駅から1km以内に住む人を数えました。いちばん少ないのは、青森県今別町の奥津軽いまべつ駅で、およそ100人でした。東京駅は約5,000人、岐阜羽島駅は約7,600人です。

駅は、青函トンネルの本州側の入口の近くにあります。長さ約54kmのトンネルを管理する基地で、緊急の時の避難場所でもあります。人数は、250m四方のます目の中心が、駅から1km以内にある所を足した目安です。数え方で少し変わります。秋田新幹線と山形新幹線だけの駅は入れていません。

出典・素材
{S_POP}
駅の役目　乗りものニュース（2021年6月3日）
{S_LINE}""",
    ),
}


@lru_cache(1)
def data():
    return json.loads((r.OUT / "history-stock.json").read_text())


@lru_cache(1)
def tracks():
    d = json.loads((r.REPO / "tmp/.cache/shinkansen-detours/tracks_on_track.json").read_text())
    return {n: (np.array(t["track"]), {k: np.array(v) for k, v in t["stations"].items()}) for n, t in d.items()}


def rail(name, lo=-1, hi=1e9):
    t = tracks()[name][0]
    return t[(t[:, 2] >= lo) & (t[:, 2] <= hi)][:, :2]


def at(name, s):
    return tracks()[name][1][s][:2]


def pref(a, cam, name, color, alpha):
    for p in data()["prefs"][name]:
        poly(a, xy(cam, p), color, alpha)


def edge(a, cam, name, color=WHITE, w=5):
    for p in data()["prefs"][name]:
        line(a, xy(cam, p + p[:1]), color, w, halo=False)


def inside(name, p):
    """線路のうち、県 p の中を走る部分 (始まりの km、終わりの km)。"""
    return [(k, k + d) for n, _, _, k, d in data()["runs"][name] if n == p]


def shizuoka(j, u):
    if j == 3:
        a = blank()
        x, y = (130, 490, 850), 560
        line(a, [(x[0], y), (x[2], y)], ICE, 22, halo=False)
        for k, n in enumerate(("東京", "名古屋", "大阪")):
            dot(a, x[k], y, 34, WHITE)
            put(a, x[k], y + 110, n, 96, WHITE)
        for k in range(3):
            t = (u * 2.2 + k / 3) % 1
            line(a, [(x[0] + 600 * t, y), (x[0] + 600 * t + 120, y)], MINT, 22, halo=False)
        put(a, 490, 270, "早く結ぶため？", 130, MINT)
        return a
    if j == 4:
        a = blank()
        put(a, 490, 200, "静岡駅で新幹線に乗る人", 78, WHITE)
        for i in range(40):
            q = seg(u, 0.012 * i, 0.012 * i + 0.08)
            if q > 0:
                x, y = 95 + 88 * (i % 10), 660 + 95 * (i // 10) - 16 * abs(math.sin(u * 14 + i))
                dot(a, x, y - 30, 17 * q, MINT, 0)
                box(a, x - 19 * q, y - 10, x + 19 * q, y + 34, MINT)
        put(a, 490, 420, f"約{2 * seg(u, 0, 0.5):.1f}万人" if u < 0.5 else "約2万人", 190, WHITE)
        return a
    far = j in (0, 1, 5)
    cam = drift(fit(135.2, 34.2, 140.0, 36.1, (40, 170, 950, 900)) if far else fit(137.45, 34.5, 139.2, 35.6, (50, 130, 940, 950)), u, 0.05)
    a = shot("s-shizuoka", cam)
    p = xy(cam, rail("東海道"))
    if j < 5:
        pref(a, cam, "静岡県", CORAL, 0.32)
    line(a, p, ICE, 13)
    (lo, hi), = inside("東海道", "静岡県")
    part = xy(cam, rail("東海道", lo, hi))
    if j < 5:
        line(a, part, CORAL, 20, 1 if j != 1 else max(0.05, seg(u, 0, 0.45)))
    if j == 0:
        run(a, p, 0.02 + 0.96 * u, w=16)
        put(a, 490, 170, "3分の1が静岡県", 118, CORAL)
        ask(a, 490, 830, 300, WHITE, 1, u)
    elif j == 1:
        run(a, part, 0.05 + 0.9 * u, w=18)
        put(a, 490, 200, f"{171 * seg(u, 0, 0.45):.0f}km", 220, CORAL)
    elif j == 2:
        for i, (n, dx, dy) in enumerate((("熱海", 0, -75), ("三島", -30, -75), ("新富士", 0, 80), ("静岡", 0, 80), ("掛川", 0, 80), ("浜松", 0, 80))):
            if u > 0.03 + 0.05 * i:
                station(a, xy(cam, at("東海道", n)), n, dx, dy, 72)
        t = xy(cam, rail("東海道"))
        run(a, t, 0.1 + 0.62 * ((u * 1.6) % 1), WHITE, w=20)
        put(a, 490, 170, "のぞみは全部通過", 108, WHITE, seg(u, 0.35, 0.5))
    else:
        run(a, p, 0.02 + 0.96 * u, w=16)
        pref(a, cam, "静岡県", mix(CORAL, BG, 0.4), 0.8)
        put(a, 490, 200, "次に長いのは？", 120, WHITE)
        ask(a, 490, 820, 330, WHITE, 1, u)
    return a


def ibaraki(j, u):
    if j == 1 or j == 5:
        cam = drift(JAPAN, u, 0.05)
        a = shot("japan", cam)
        for n in tracks():
            line(a, xy(cam, rail(n)), ICE, 8)
        if j == 1:
            pref(a, cam, "茨城県", CORAL, 1)
            c = xy(cam, (140.3, 36.3))
            ring(a, *c, 70 + 9 * math.sin(u * 22), WHITE, 10)
            put(a, 60, 250, "全国で", 110, WHITE, 1, "l")
            put(a, 60, 400, "茨城県だけ", 130, CORAL, 1, "l")
        else:
            for n in tracks():
                run(a, xy(cam, rail(n)), u, w=11)
            ask(a, 300, 380, 420, WHITE, 1, u)
        return a
    if j == 3:
        a = blank()
        y, x = 620, (110, 490, 870)
        line(a, [(x[0], y), (x[2], y)], GREY, 16, halo=False)
        for k, c in ((0, WHITE), (1, CORAL), (2, WHITE)):
            dot(a, x[k], y, 34, c)
        put(a, 490, y + 110, "新しい駅", 92, CORAL)
        t = (u * 1.25) % 1
        q = 0.5 * seg(t, 0, 0.3) + 0.5 * seg(t, 0.65, 0.95)
        r.train(a, x[0] + 640 * q, y - 20, 0, 1.15, ICE)
        put(a, 490, 380, "止まる", 130, CORAL, seg(t, 0.28, 0.34) * (1 - seg(t, 0.62, 0.68)))
        put(a, 490, 180, "着くのが遅くなる", 110, WHITE, seg(u, 0.35, 0.5))
        put(a, 60, 1010, "模式図", 46, WHITE, 1, "l")
        return a
    cam = drift(fit(139.45, 35.95, 140.0, 36.4, (40, 90, 950, 990)), u, 0.05)
    a = shot("s-ibaraki", cam)
    pref(a, cam, "茨城県", CORAL, 0.3)
    p = xy(cam, rail("東北", 15, 130))
    line(a, p, ICE, 15)
    (lo, hi), = inside("東北", "茨城県")
    line(a, xy(cam, rail("東北", lo - 0.1, hi + 0.1)), CORAL, 24)
    e = xy(cam, at("東北", "小山"))
    if j < 4:
        station(a, e, "小山駅", 55, 0, 84)
    if j == 0:
        run(a, p, 0.1 + 0.7 * u, w=18)
        put(a, 940, 480, "茨城県", 116, CORAL, 1, "r")
        ask(a, 270, 700, 330, WHITE, 1, u)
    elif j == 2:
        k = xy(cam, (139.7096, 36.1936))
        dot(a, *k, 22, WHITE)
        put(a, k[0] + 55, k[1] + 55, "古河駅", 84, WHITE, 1, "l")
        q = seg(u, 0.05, 0.45)
        arrow(a, k + [-45, 0], k + [-45, 0] + (e - k) * max(q, 0.08), WHITE, 15)
        put(a, 940, 860, f"約{15 * q:.0f}km", 170, WHITE, 1, "r")
        run(a, p, 0.1 + 0.7 * u, w=18)
    else:
        c = xy(cam, rail("東北", lo, hi))
        m = c[len(c) // 2]
        s = 60 + 8 * math.sin(u * 22)
        line(a, np.array([(-s, -s), (s, -s), (s, s), (-s, s), (-s, -s)]) + m, WHITE, 10, 1, DASH)
        put(a, 60, 180, "38年前から", 130, WHITE, 1, "l")
        put(a, 60, 800, "まだ", 120, CORAL, seg(u, 0.45, 0.58), "l")
        put(a, 60, 940, "決まっていない", 120, CORAL, seg(u, 0.45, 0.58), "l")
        run(a, p, 0.1 + 0.7 * u, w=18)
    return a


def crossings():
    return [(x, y) for _, x, y, _, _ in data()["runs"]["東北"][1:]]


EIGHT = ("東京都", "埼玉県", "茨城県", "栃木県", "福島県", "宮城県", "岩手県", "青森県")


def tohoku(j, u):
    if j == 4:
        a = blank()
        x = np.linspace(-20, 1100, 200)
        y = 600 + 150 * np.sin(x / 78 + 0.6) * (0.75 + 0.25 * np.sin(x / 190))
        poly(a, np.vstack([np.stack([x, y], 1), [(1100, 1080), (-20, 1080)]]), mix(CORAL, BG, 0.45))
        poly(a, np.vstack([np.stack([x, y], 1), [(1100, 0), (-20, 0)]]), mix(ICE, BG, 0.55))
        line(a, np.stack([x, y], 1), WHITE, 9, 1, DASH)
        line(a, [(-20, 600), (1100, 600)], MINT, 20)
        hit = [x[i] - (y[i] - 600) * (x[i + 1] - x[i]) / (y[i + 1] - y[i]) for i in range(199) if (y[i] - 600) * (y[i + 1] - 600) < 0]
        t = -60 + 1160 * u
        n = 0
        for c in hit:
            if c < t:
                n += 1
                ring(a, c, 600, 34, WHITE, 9)
        r.train(a, t, 585, 0, 0.95, WHITE)
        put(a, 60, 150, "くねくねの県境", 110, WHITE, 1, "l")
        put(a, 60, 950, f"{n}回", 150, WHITE, 1, "l")
        put(a, 940, 1015, "模式図", 46, WHITE, 1, "r")
        return a
    if j == 3:
        cam = drift(fit(141.02, 38.77, 141.24, 38.95, (40, 60, 960, 1020)), u, 0.04)
        a = shot("s-ichinoseki", cam)
        pref(a, cam, "宮城県", CORAL, 0.38)
        pref(a, cam, "岩手県", ICE, 0.38)
        p = xy(cam, rail("東北", 385, 412))
        line(a, p, WHITE, 16)
        run(a, p, 0.12 + 0.76 * u, MINT, 0.05, 20)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        for c in crossings():
            q = xy(cam, c)
            if np.hypot(*(p - q).T).min() < 30 and s[np.hypot(*(p - q).T).argmin()] / s[-1] < 0.12 + 0.76 * u:
                ring(a, *q, 32, WHITE, 9)
        put(a, 60, 880, "宮城県", 130, WHITE, 1, "l")
        put(a, 60, 190, "岩手県", 130, WHITE, 1, "l")
        return a
    cam = drift(fit(138.2, 35.4, 142.4, 41.2, (40, 40, 960, 1040)), u, 0.04)
    a = shot("s-tohoku", cam)
    p = xy(cam, rail("東北"))
    if j == 1:
        for i, n in enumerate(EIGHT):
            pref(a, cam, n, (CORAL, ICE)[i % 2], 0.5 * seg(u, 0.05 * i, 0.05 * i + 0.08))
    line(a, p, MINT if j else ICE, 14)
    if j == 2:
        t = seg(u, 0, 0.62)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        n = 0
        for c in crossings():
            q = xy(cam, c)
            if s[np.hypot(*(p - q).T).argmin()] / s[-1] <= t:
                n += 1
                dot(a, *q, 17, CORAL)
        put(a, 50, 260, f"{n}回", 205, WHITE, 1, "l")
        run(a, p, (t + 0.001) if t < 1 else (u - 0.62) * 2.6, w=17)
        return a
    run(a, p, 0.02 + 0.96 * u, w=17)
    station(a, p[0], "東京", 40, 10, 84)
    station(a, p[-1], "新青森", -40, -10, 84)
    if j == 1:
        put(a, 60, 330, "7回？", 210, WHITE, seg(u, 0.45, 0.58), "l")
    else:
        ask(a, 245, 480, 380, WHITE, 1, u)
    return a


def tunnel():
    """青函トンネル。海峡線の線路のうち、本州側の入口から北海道側の出口まで。"""
    return next(np.array(q) for q in data()["seikan"] if q[0][1] > 41.592 and q[-1][1] < 41.178)[::-1]


def fewest(j, u):
    stops = np.array(sorted({tuple(np.round(p[:2], 4)) for _, s in tracks().values() for p in s.values()}))
    if j in (0, 5):
        cam = drift(JAPAN, u, 0.05)
        a = shot("japan", cam)
        for n in tracks():
            line(a, xy(cam, rail(n)), mix(ICE, BG, 0.4), 6)
        for i, q in enumerate(xy(cam, stops)):
            on = (i * 37) % 100 / 100 < (u * 1.6 if j == 0 else 2)
            if on:
                dot(a, *q, 11 + 5 * max(0, math.sin(u * 20 + i)), MINT if j == 0 else ICE)
        if j == 0:
            put(a, 60, 330, "？人", 290, WHITE, 1, "l")
        else:
            put(a, 60, 170, "いちばん多い駅は", 92, WHITE, 1, "l")
            ask(a, 260, 460, 380, WHITE, 1, u)
        return a
    if j == 2:
        a = blank()
        base, k = 860, 560 / 7648
        for i, (n, v, c, w) in enumerate(((190, 110, CORAL, "奥津軽"), (490, 5035, ICE, "東京"), (790, 7648, MINT, "岐阜羽島"))):
            q = max(0.02, seg(u, 0.1 * i, 0.3 + 0.1 * i))
            box(a, n - 105, base - max(8, v * k * q), n + 105, base, c)
            put(a, n, base - v * k * q - 75, ("約100", "約5,000", "約7,600")[i], 84, c, seg(u, 0.1 * i, 0.12 + 0.1 * i))
            put(a, n, base + 65, w, 78, WHITE)
        line(a, [(50, base), (930, base)], GREY, 7, halo=False)
        put(a, 60, 85, "駅から1km以内に住む人", 72, WHITE, 1, "l")
        y = 640 + 22 * math.sin(u * 24)
        arrow(a, (190, y - 120), (190, y), CORAL, 20)
        return a
    if j == 4:
        a = blank()
        x = np.linspace(-10, 1090, 240)
        deep = np.clip((x - 230) / 170, 0, 1) * np.clip((850 - x) / 170, 0, 1)
        top = 420 + 260 * deep ** 0.8 - 60 * (1 - deep)
        poly(a, [(0, 420), (1080, 420), (1080, 760), (0, 760)], mix(ICE, BG, 0.4))
        poly(a, np.vstack([np.stack([x, top], 1), [(1090, 1080), (-10, 1080)]]), LAND)
        way = np.array([(60, 372), (130, 385), (400, 830), (680, 830), (950, 385), (1080, 372)])
        line(a, way, mix(HIGH, BG, 0.2), 34, halo=False)
        for t in ((u * 0.9) % 1, (u * 0.9 + 0.5) % 1):
            dot(a, *cut(way, 0, 0.02 + 0.97 * t)[-1], 17, MINT)
        ring(a, 95, 372, 52 + 7 * math.sin(u * 22), CORAL, 12)
        put(a, 60, 250, "駅", 110, CORAL, 1, "l")
        put(a, 540, 950, "長さ54km", 130, WHITE)
        put(a, 540, 540, "津軽海峡", 84, WHITE)
        put(a, 60, 1020, "模式図", 46, WHITE, 1, "l")
        return a
    near = fit(139.95, 40.72, 141.05, 41.72, (60, 60, 950, 1010))
    cam = drift(near, u, 0.05)
    a = shot("s-tsugaru", cam)
    s = xy(cam, at("北海道", "奥津軽いまべつ"))
    p = xy(cam, rail("北海道"))
    line(a, p, ICE, 13)
    run(a, p, 0.05 + 0.9 * u, w=16)
    if j == 1:
        ring(a, *s, 62 + 9 * math.sin(u * 22), CORAL, 13)
        dot(a, *s, 20, WHITE)
        put(a, 490, 200, "約100人", 210, CORAL)
        put(a, s[0] + 10, s[1] + 130, "奥津軽いまべつ", 88, WHITE)
    else:
        t = xy(cam, tunnel())
        line(a, t, CORAL, 22, max(0.04, seg(u, 0.25, 0.75)))
        dot(a, *s, 22, WHITE)
        put(a, s[0] + 40, s[1] + 70, "奥津軽いまべつ", 80, WHITE, 1, "l")
        m = t[len(t) // 2]
        put(a, m[0] + 60, m[1], "青函トンネル", 92, CORAL, seg(u, 0.4, 0.52), "l")
    return a


def scene(name, j, u):
    h.terrain(SPEC)
    draw = {"shizuoka-third": shizuoka, "ibaraki-pass": ibaraki, "tohoku-borders": tohoku, "fewest-people": fewest}[name]
    return Image.fromarray(draw(j, u))
