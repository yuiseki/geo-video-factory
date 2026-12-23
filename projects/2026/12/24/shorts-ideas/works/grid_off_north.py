"""碁盤の目の街の向きの 2 本。根拠は projects/_ideas/grid-off-north/research/findings.md (OSM の道、2026-08-31)。"""

import os

from kit import *

C_CALC = f"道の向きを集計　道：{OSM}"
SEGMENTS = REPO / "tmp/.cache/grid-off-north/segments.parquet"
S_CALC = f"道の向き　{S_OSM} から地理動画工場が計算（2026年8月31日の地図）"
PLACE = {  # 真ん中の経度、緯度
    "kyoto": (135.7595, 35.0037), "sapporo": (141.3505, 43.0605), "kitami": (143.9035, 43.8050), "seam": (142.4042, 43.7747),
    "suehiro": (142.3870, 43.8040), "center": (142.3580, 43.7680), "kagura": (142.3640, 43.7420), "toyooka": (142.4060, 43.7680),
}  # fmt: skip
SOFT = "#7f8aa6"

WORKS = {
    "north-share": dict(
        title="日本の碁盤の目の街は、何割が真北を向いている？",
        sub="全国の碁盤の目の街 ｜ 道の向き",
        head="何割が真北？",
        lines=[
            ("日本の碁盤の目の街は、何割が、真北を向いているでしょうか？", "碁盤の目の街|何割が真北向き？", "絵は模式図"),
            ("4割弱です。残りの6割は、真北から5度以上、傾いています。", "真北は4割弱|6割は傾いている", C_CALC),
            ("京都の碁盤の目は、真北から、0.2度しか、ずれていません。", "京都のずれは|0.2度だけ", C_CALC),
            ("北海道では、真北を向く碁盤の目の街が、1割もありません。", "北海道では|1割も無い", C_CALC),
            ("札幌市の中心は10度、北見市には、35度傾いた街もあります。", "札幌市は10度|北見市に35度の街", C_CALC),
            ("では、45度も傾いた碁盤の目の街は、どこにあるでしょうか？", "45度も傾いた|街はどこ？", "絵は模式図"),
        ],
        basis=["全国の割合", "1 km 四方 3,893 個のうち 5 度未満が 37.9% (cells_S1000.parquet で再計算)", "京都 0.2 度", "北海道 8.8% (623 個)、ほかの都府県 43.5% (3,270 個) を再計算", "札幌 約 10 度、北見 35.0 度 (市街の西側と南側は 5 度なので『街もある』と言う)", "別の回で答える (旭川など)"],
        note="『街』は 1km 四方のます目で数えた。北は地図の上の真北で、方位磁針の北とは違う",
        description=f"""道が直角に交わる碁盤の目の街を、全国から1キロ四方ごとに3893か所選び、道の向きを測りました。真北から5度未満だったのは37.9パーセントです。北海道だけでは8.8パーセント、北海道を除くと43.5パーセントでした。北海道の碁盤の目は、川や、もとからあった道などに合わせて、地域ごとに向きを決めたといわれています。

碁盤の目は90度回すと元の形に重なるので、傾きは最大で45度です。5度という境目や、碁盤の目と見なす条件を変えると、割合は変わります。

出典・素材
{S_CALC}""",
    ),
    "asahikawa": dict(
        title="旭川市の碁盤の目は、川を1本わたると何度向きが変わる？",
        sub="北海道旭川市 ｜ 道の向き",
        head="何度変わる？",
        lines=[
            ("旭川市の碁盤の目は、川を1本わたると、何度、向きが変わる？", "川を1本わたると|何度変わる？", "絵は模式図"),
            ("45度です。測った全国の碁盤の目の境目で、最大の差です。", "45度|全国で最大の差", f"{C_CALC} ／ 絵は模式図"),
            ("川の南の道は、ほぼ真北を向き、北の道は、ななめに走ります。", "南はほぼ真北|北はななめ", C_CALC),
            ("碁盤の目は、45度より大きく回すと、元の向きに近づきます。", "45度は|傾きの限界", "絵は模式図"),
            ("旭川市の街には、4つの向きの碁盤の目が、並んでいます。", "旭川市の街には|4つの向き", C_CALC),
            ("では、札幌市の碁盤の目は、真北から何度、傾いているでしょう？", "札幌市の傾きは|何度？", f"道：{OSM}"),
        ],
        basis=["旭川の確かめ 継ぎ目", "全国の継ぎ目 226 組で最大 44.9 度 (4.2 度と 49.1 度)、北緯 43.775 東経 142.404", "牛朱別川の南 4 度、北 49 度", "直角の格子は 90 度ごとに重なる", "末広 45.0 度、駅の北 21.8 度、神楽 北西へ 22.4 度、豊岡 4.4 度", "答えは既存の札幌の動画 (10 度)"],
        note="牛朱別川の北側は田と道が多い。末広が 45 度になった理由は分かっていないので言わない",
        description=f"""旭川市の豊岡のあたりでは、牛朱別川をはさんで、南の道は真北から4度、北の道は49度の向きです。差は44.9度で、同じ物差しで測った全国の226組の境目のうち、いちばん大きい値でした。

旭川市では、末広が45度、駅の北の中心街が22度、神楽が反対まわりに22度、豊岡が4度です。北海道の碁盤の目は、川や、もとからあった道などに合わせて、地域ごとに向きを決めたといわれています。旭川の1つ1つの街の理由までは、確かめられていません。

出典・素材
{S_CALC}""",
    ),
}


@lru_cache(None)
def roads(name):
    """中心から 2.4 km 四方の道 (東へ m、北へ m、向き、長さ)。1 度だけ取り出す。"""
    f = HERE / f"out/data/grid-off-north-{name}.npz"
    if not f.exists():
        import duckdb

        x, y = PLACE[name]
        k = 111320 * math.cos(math.radians(y))
        q = duckdb.sql(f"""select lon, lat, a180, len_m from '{SEGMENTS}' where lon between {x - 1500 / k} and {x + 1500 / k}
            and lat between {y - 1500 / 110950} and {y + 1500 / 110950}""").fetchnumpy()
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_name(f"{f.stem}.{os.getpid()}.tmp.npz")
        np.savez_compressed(tmp, z=np.stack([(q["lon"] - x) * k, (q["lat"] - y) * 110950, q["a180"], q["len_m"]], 1).astype("f4"))
        tmp.replace(f)
    return np.load(f)["z"]


def streets(a, name, area, scale, color=SOFT, w=6, pick=None):
    """道を実際の向きで描く。area は画面の四角 (x0, y0, x1, y1)。"""
    x0, y0, x1, y1 = area
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    keep = a.copy()
    z = roads(name)
    t = np.radians(z[:, 2])
    X, Y = cx + z[:, 0] * scale, cy - z[:, 1] * scale
    dx, dy = np.sin(t) * z[:, 3] * scale / 2, -np.cos(t) * z[:, 3] * scale / 2
    for x, y, ex, ey, r in zip(X, Y, dx, dy, z):
        if x0 - 60 < x < x1 + 60 and y0 - 60 < y < y1 + 60:
            line(a, [(x - ex, y - ey), (x + ex, y + ey)], pick(r) if pick else color, w, halo=False)
    m = np.ones(a.shape[:2], bool)
    m[max(0, int(y0)) : int(y1), max(0, int(x0)) : int(x1)] = False
    a[m] = keep[m]


def grid(a, x, y, r, deg, color=SOFT, n=5, w=12):
    """回した碁盤の目。r は一辺の半分。"""
    t = math.radians(deg)
    m = np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]])
    for i in range(n):
        k = -r + 2 * r * i / (n - 1)
        for p in ([(k, -r), (k, r)], [(-r, k), (r, k)]):
            line(a, np.array(p) @ m + [x, y], color, w, halo=False)


def north(a, x, y0, y1, color=WHITE, size=84):
    """真北の矢印。"""
    line(a, [(x, y0), (x, y1 + 40)], color, 9, dash=DASH)
    poly(a, [(x - 26, y1 + 46), (x + 26, y1 + 46), (x, y1)], color)
    put(a, x, y1 - 50, "北", size, color)


def turned(a, x, y, r, deg, q, color=MINT):
    """真北と、deg だけ回した向き。"""
    t = np.radians(np.linspace(0, deg * q, 24))
    line(a, np.stack([x + r * 0.62 * np.sin(t), y - r * 0.62 * np.cos(t)], 1), color, 12)
    d = math.radians(deg * q)
    line(a, [(x, y), (x + r * math.sin(d), y - r * math.cos(d))], color, 14)


def north_share(j, u):
    a = blank()
    if j == 0:
        grid(a, 490, 590, 270, 45 * math.sin(u * 6), SOFT)
        north(a, 490, 960, 150)
        ask(a, 800, 230, 320, MINT, 1, u)
        put(a, 490, 975, "碁盤の目の街", 130, WHITE)
        return a
    if j == 1:
        k = int(u * 30) % 10
        for i in range(10):
            on = i < 4
            q = seg(u, 0.03 * i, 0.03 * i + 0.12)
            x, y = 125 + 182 * (i % 5), 470 + 215 * (i // 5)
            c = (MINT if on else CORAL) if q > 0.5 else GREY
            grid(a, x, y, 58, 0 if on else (12 + 6 * i) * q + 4 * math.sin(u * 20 + i), mix(c, WHITE, 0.6) if k == i else c, 4, 9)
        put(a, 60, 160, "4割弱", 260, MINT, seg(u, 0.1, 0.25), "l")
        put(a, 490, 880, "6割は5度以上傾く", 104, CORAL, seg(u, 0.4, 0.55))
        note(a, "1km四方で数えて、5度未満は37.9%", 60, 1010)
        return a
    if j == 2:
        streets(a, "kyoto", (0, 250, 1080, 1080), 0.55 * (1 + 0.05 * u))
        q = seg(u, 0.1, 0.45)
        line(a, [(490, 1060), (490, 1060 - 780 * max(q, 0.01))], MINT, 16)
        if q >= 1:
            run(a, [(490, 1060), (490, 290)], u * 3 % 1, WHITE)
        put(a, 60, 130, "0.2度", 220, MINT, seg(u, 0.2, 0.35), "l")
        put(a, 940, 130, "京都", 130, WHITE, 1, "r")
        return a
    if j == 3:
        hbars(a, u, [("北海道", 8.8, "9％", MINT), ("北海道以外", 43.5, "43％", GREY)], y0=330, step=330, h=130, size=160, word=88, start=0, end=0.5)
        put(a, 490, 120, "真北を向く割合", 120, WHITE)
        grid(a, 760, 480, 70, 30 * math.sin(u * 14), SOFT, 4, 9)
        return a
    if j == 4:
        for i, (n, name, d) in enumerate((("sapporo", "札幌市", 10), ("kitami", "北見市", 35))):
            y0 = 540 * i
            s = -1 if n == "sapporo" else 1
            streets(a, n, (0, y0, 1080, y0 + 532), 0.42 * (1 + 0.05 * u), "#59627a", 5)
            q = seg(u, 0.05 + 0.25 * i, 0.3 + 0.25 * i)
            line(a, [(300, y0 + 480), (300, y0 + 60)], WHITE, 9, dash=DASH)
            turned(a, 300, y0 + 480, 420, s * d, max(q, 0.02))
            put(a, 940, y0 + 190, f"{round(d * q)}度", 210, MINT, 1, "r")
            put(a, 940, y0 + 370, name, 120, WHITE, 1, "r")
        box(a, 0, 532, 1080, 540, BG)
        p = u * 3 % 1
        run(a, [(300, 1020), (300 + 420 * math.sin(math.radians(35)), 1020 - 420 * math.cos(math.radians(35)))], p, WHITE)
        return a
    q = seg(u, 0, 0.4)
    grid(a, 400, 620, 250, 45 * q + 3 * math.sin(u * 18), CORAL)
    north(a, 400, 960, 160)
    put(a, 740, 180, "45度", 200, CORAL)
    ask(a, 860, 640, 380, WHITE, 1, u)
    put(a, 490, 990, "どこの街？", 120, WHITE)
    return a


def asahikawa(j, u):
    a = blank()
    if j == 0:
        w = [(x, 540 + 26 * math.sin(x / 120 + u * 6)) for x in range(-20, 1101, 20)]
        for k in range(7):
            line(a, [(80 + 160 * k, 540), (80 + 160 * k, 1080)], SOFT, 10, halo=False)
        for y in (680, 840, 1000):
            line(a, [(0, y), (1080, y)], SOFT, 10, halo=False)
        poly(a, [*w, (1080, 0), (0, 0)], BG)
        line(a, w, "#4f7fa3", 80, halo=False)
        y = 1000 - 780 * seg(u, 0, 0.9)
        person(a, 220, y, 0.9)
        ask(a, 620, 260, 400, MINT, 1, u)
        put(a, 620, 900, "川をわたると", 116, WHITE)
        return a
    if j == 1:
        q = seg(u, 0.05, 0.45)
        t = 45 * q
        grid(a, 490, 700, 210, 0, "#4a4d5a")
        grid(a, 490, 700, 210, t + (2 * math.sin(u * 26) if q >= 1 else 0), MINT)
        put(a, 490, 190, f"{round(t)}度", 320, MINT)
        return a
    if j == 2:
        def pick(r):
            t = r[2] % 90
            return MINT if 40 < t < 58 else ICE if t < 13 or t > 85 else "#59627a"

        streets(a, "seam", (0, 0, 1080, 1080), 0.62 * (1 + 0.06 * u), w=8, pick=pick)
        put(a, 490, 170, "北は49度", 160, MINT, seg(u, 0.35, 0.5))
        put(a, 490, 890, "南は4度", 160, ICE, seg(u, 0.1, 0.25))
        run(a, [(120, 700), (120, 380)], u * 2 % 1, WHITE)
        return a
    if j == 3:
        t = 90 * (seg(u, 0, 0.95) if u < 0.95 else 1)
        d = t if t <= 45 else 90 - t
        grid(a, 300, 640, 190, t, CORAL if d > 40 else MINT)
        north(a, 300, 985, 230)
        put(a, 775, 470, f"{round(d)}度", 180, CORAL if d > 40 else MINT)
        put(a, 755, 660, "傾き", 110, WHITE)
        put(a, 745, 940, "最大45度", 104, CORAL, seg(u, 0.5, 0.6))
        return a
    if j == 4:
        for i, (n, name, d) in enumerate((("suehiro", "末広", 45), ("center", "中心街", 22), ("kagura", "神楽", 22), ("toyooka", "豊岡", 4))):
            x, y = 490 * (i % 2), 540 * (i // 2)
            q = seg(u, 0.03 + 0.13 * i, 0.16 + 0.13 * i)
            on = int(u * 8) % 4 == i
            streets(a, n, (x, y, x + 482, y + 532), 0.36, mix(BG, WHITE if on else MINT, 0.25 + 0.4 * q), 6)
            b = (x + 240, y + 505)
            line(a, [b, (b[0], y + 30)], WHITE, 7, dash=DASH)
            t = math.radians(-d if n == "kagura" else d) * q
            line(a, [b, (b[0] + 230 * math.sin(t), b[1] - 230 * math.cos(t))], MINT, 14)
            put(a, x + 240, y + 150, f"{d}度", 170, MINT, q)
            put(a, x + 240, y + 440, name, 104, WHITE, q)
        return a
    streets(a, "sapporo", (0, 0, 1080, 1080), 0.62 * (1 + 0.06 * u), SOFT, 7)
    line(a, [(330, 900), (330, 120)], WHITE, 10, dash=DASH)
    put(a, 330, 90, "北", 90, WHITE)
    ask(a, 690, 420, 460, MINT, 1, u)
    put(a, 490, 970, "札幌市は何度？", 124, WHITE)
    return a
