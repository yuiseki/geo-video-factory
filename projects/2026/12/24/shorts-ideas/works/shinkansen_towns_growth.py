"""新幹線の駅ができた街の人口。根拠は projects/_ideas/shinkansen-towns-growth/research/findings.md。"""

import csv

from kit import *

C_POP = "人口：国勢調査（組み替えは uub.jp の表）から計算"
S_POP = """人口　都道府県市区町村「国勢調査人口」 https://uub.jp/ncs/ （元は総務省統計局の国勢調査。2020年の区域に組み替えた表）
駅の開業年　国土交通省、民間都市開発推進機構の資料"""

WORKS = {
    "ninety-towns": dict(
        probe="E3",
        title="新幹線の駅ができた90の街、人口が増えたのはいくつ？",
        sub="全国の新幹線 ｜ 2016年までの駅",
        head="増えた街はいくつ？",
        lines=[
            ("新幹線の駅ができた90の街で、人口が増えたのは、いくつでしょうか？", "駅ができた90の街|増えたのは？", C_PREF),
            ("37です。人口が増えた街は、およそ4割でした。", "答えは37|およそ4割", C_POP),
            ("駅ができる前より、人口が減った街は、53もありました。", "53の街は|駅の前より減った", C_POP),
            ("似た大きさの街を上回ったのは、83の街のうち、36でした。", "似た街を上回った|83のうち36", C_POP),
            ("駅の前から上回った34の街は、その後も23が上回りました。", "前から上回る34は|23がその後も", C_POP),
            ("あなたの街の人口は、新幹線の駅ができる前とあとで、どう変わった？", "あなたの街は|駅の前と後で？", "模式図"),
        ],
        basis=[
            "1 節 (2016 年までに駅ができた街は 90)", "1 節 (37/90、41%)。towns.csv で数え直した", "towns.csv で数え直した (減った街は 53)", "1 節 (36/83、43%)",
            "5 節の仮説 5 (前の 10 年で似た街を上回った 34 街のうち 23)", "1 節",
        ],
        note="uub.jp の表の利用の決まりを、公開の前に確かめる。「新幹線に力が無い」とは言わない。",
        description=f"""2016年までに新幹線の駅ができた90の市町村で、開業の前の国勢調査と2025年の人口を比べました。増えた街は37で、約4割です。同じくらいの大きさで駅の無い街と比べて、人口の変わり方が上回った街は83のうち36でした。人口は減ったけれど、似た街より減り方が小さかった街も入っています。

東京23区は1つの街と数えました。いまの市町村の範囲で比べています。開業の年が違うので、比べる期間の長さも街ごとに違います。横浜市など7つは、似た街が無いので83には入っていません。街の人口には工場や大学なども関わるので、新幹線に力が無いという意味ではありません。駅の近くの市区町村は人口が多いとする研究もあります。

出典・素材
{S_POP}
{S_PREF}""",
    ),
    "nishigo-village": dict(
        title="新幹線の駅がある福島県の西郷村、人口は何倍になった？",
        sub="東北新幹線 ｜ 新白河駅",
        head="村の人口は何倍？",
        lines=[
            ("新幹線の駅がある、福島県のニシゴウ村。人口は何倍に？", "駅のある西郷村|人口は何倍？", C_PREF),
            ("ニシゴウ村の人口は、1.6倍の、2万1000人になりました。", "西郷村は|1.6倍に増えた", C_POP),
            ("ニシゴウ村には、1982年に、新白河駅ができました。", "村にあるのは|新白河駅", "開業の年：国土交通省 ／ 模式図"),
            ("一方、となりの白河市は、6万人から5万5000人に減りました。", "となりの白河市は|減っていた", C_POP),
            ("ニシゴウ村と白河市を合わせると、増えたのは、4パーセントだけです。", "2つ合わせると|4％の増加", C_POP),
            ("では、駅ができた90の街のうち、人口が増えたのは、いくつ？", "駅ができた90の街|増えたのは？", "模式図"),
        ],
        basis=[
            "3 節と 5 節 (西郷村)", "5 節 (12,744 → 20,740 人、1980〜2025 年)。towns.csv で読み直した", "7 節 (東北 1982 年)、towns.csv (新白河、1982)", "5 節 (60,253 → 55,322 人)",
            "5 節 (合わせると +4.2%)", "1 節 (37。別の回で答える)",
        ],
        note="uub.jp の表の利用の決まりを、公開の前に確かめる。人が移ったとは言わない。",
        description=f"""東北新幹線の新白河駅がある福島県の西郷村は、1980年の12,744人から2025年の20,740人へ、約1.6倍に増えました。となりの白河市は60,253人から55,322人です。2つを合わせると、4.2%の増加でした。

いまの市と村の範囲で比べています。白河市から西郷村へ人が移ったかどうかは、調べていません。人口が増えた理由は、新幹線だけとは言えません。駅の画は模式図です。

出典・素材
{S_POP}
{S_PREF}""",
    ),
}


@lru_cache(1)
def towns():
    """駅の街 90: (名前, 経度, 緯度, 開業の前からの伸び %)"""
    rows = [t for t in csv.DictReader((IDEAS / "shinkansen-towns-growth/research/towns.csv").open()) if int(t["opened"]) <= 2016]
    names, got = list(shapes("prefs")), []
    for t in rows:
        p = names[int(t["code"][:2]) - 1]
        lon, lat = (139.75, 35.69) if t["code"] == "13100" else town(p, t["name"])[0].mean(0)
        got.append((t["name"], float(lon), float(lat), float(t["g_now"])))
    assert len(got) == 90 and sum(g[3] > 0 for g in got) == 37
    return got


TOWNS = fit(129.4, 31.2, 142.2, 42.4, (30, 60, 950, 1020))


def station(a, x, y, s=1.0, name=None):
    """新幹線の駅: 高い線路の上のホームと屋根。y は地面。"""
    for d in (-300, -100, 100, 300):
        box(a, x + (d - 18) * s, y - 170 * s, x + (d + 18) * s, y, GREY)
    box(a, x - 420 * s, y - 200 * s, x + 420 * s, y - 160 * s, GREY)
    poly(a, [(x - 380 * s, y - 380 * s), (x + 380 * s, y - 380 * s), (x + 330 * s, y - 425 * s), (x - 330 * s, y - 425 * s)], HIGH)
    for d in (-330, 330):
        box(a, x + (d - 10) * s, y - 380 * s, x + (d + 10) * s, y - 200 * s, HIGH)
    if name:
        box(a, x - 230 * s, y - 130 * s, x + 230 * s, y - 20 * s, WHITE)
        put(a, x, y - 75 * s, name, int(84 * s), MINT)


def bullet(a, x, y, s=1.0):
    """右向きの新幹線。y は線路の上。"""
    poly(a, [(x - 460 * s, y - 95 * s), (x + 120 * s, y - 95 * s), (x + 200 * s, y - 80 * s), (x + 330 * s, y - 14 * s), (x + 300 * s, y), (x - 460 * s, y)], WHITE)
    box(a, x - 460 * s, y - 34 * s, x + 290 * s, y - 22 * s, "#2f8f78")
    for i in range(9):
        box(a, x + (-430 + 60 * i) * s, y - 76 * s, x + (-398 + 60 * i) * s, y - 50 * s, BG)


def ninety_towns(j, u):
    if j == 0:
        cam = drift(TOWNS, u, 0.06)
        a = land(cam)
        n = 90 * seg(u, 0, 0.5) + 12
        for i, (_, x, y, _) in enumerate(sorted(towns(), key=lambda t: t[1])):
            if i < n:
                dot(a, *xy(cam, (x, y)), 13 + 3 * math.sin(u * 20 + i), WHITE, 3)
        put(a, 60, 110, "駅ができた街 90", 112, WHITE, 1, "l")
        ask(a, 260, 420, 380, MINT, 1, u)
        return a
    if j == 1:
        a = blank()
        put(a, 60, 130, "37", 230, MINT, 1, "l")
        put(a, 400, 150, "/ 90の街", 120, WHITE, 1, "l")
        cells(a, u, 90, 37, MINT, LAND, 10, 60, 270, 860, 0.0, 0.48)
        k = int(u * 37)
        s = 86
        ring(a, 60 + s * (k % 10 + 0.5), 270 + s * (k // 10 + 0.5), 40, WHITE, 6)
        return a
    if j == 2:
        cam = drift(TOWNS, u, 0.06)
        a = land(cam)
        for i, (_, x, y, g) in enumerate(sorted(towns(), key=lambda t: t[1])):
            p = xy(cam, (x, y))
            q = seg(u, 0.02 + 0.004 * i, 0.08 + 0.004 * i)
            d = 26 * q
            poly(a, [(p[0] - 17, p[1]), (p[0] + 17, p[1]), (p[0], p[1] + (-d if g > 0 else d))], MINT if g > 0 else CORAL)
        put(a, 60, 130, "減った 53", 140, CORAL, 1, "l")
        put(a, 60, 300, "増えた 37", 110, MINT, 1, "l")
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.05, 0.48)
        put(a, 490, 110, "似た街を上回った", 108, WHITE)
        pie(a, 490, 560, 330, 36 / 83, MINT, LAND, q)
        put(a, 660, 520, "36", 210, WHITE, seg(u, 0.35, 0.48))
        put(a, 330, 640, "47", 130, GREY, seg(u, 0.35, 0.48))
        put(a, 490, 970, "83の街のうち", 110, WHITE)
        t = -math.pi / 2 + 2 * math.pi * u
        dot(a, 490 + 350 * math.cos(t), 560 + 350 * math.sin(t), 18, WHITE)
        return a
    if j == 4:
        a = blank()
        put(a, 490, 100, "前から上回った街", 98, WHITE)
        for i in range(34):
            r_, c = divmod(i, 9)
            q = seg(u, 0.05 + 0.012 * i, 0.12 + 0.012 * i)
            x, base = 92 + 98 * c, 330 + 150 * r_
            up = i < 23
            house(a, x, base + (8 * math.sin(u * 20 + i) if up else 0), 0.55 + (0.15 * q if up else 0), HIGH if up else LAND, MINT if up else GREY)
        put(a, 490, 860, "34のうち23が", 100, WHITE)
        put(a, 490, 990, "その後も上回った", 110, MINT, seg(u, 0.4, 0.52))
        return a
    a = blank()
    box(a, 0, 860, 1080, 1080, LAND)
    station(a, 490, 860, 1.05)
    bullet(a, -200 + 1000 * u, 645, 0.85)
    for i, x in enumerate((60, 190, 800, 925)):
        house(a, x, 985, 0.9, HIGH, MINT if i % 2 else CORAL)
    put(a, 490, 110, "あなたの街は？", 130, WHITE)
    ask(a, 490, 285, 220, MINT, 1, u)
    return a


NISHI = [("福島県", "西郷村"), ("福島県", "白河市")]


def village(u, area=(60, 170, 930, 1000)):
    g = [q for p, n in NISHI for q in town(p, n)]
    return drift(fit(*bounds(g), area), u, 0.05)


def nishigo_village(j, u):
    if j == 0:
        near = village(u)
        cam = move(drift(look("福島県"), u, 0.03), near, seg(u, 0.05, 0.4))
        a = land(cam)
        city(a, cam, "福島県", "西郷村", MINT)
        put(a, 490, 110, "福島県の西郷村", 120, WHITE)
        ask(a, *(xy(cam, town("福島県", "西郷村")[0]).mean(0)), 300, WHITE, seg(u, 0.3, 0.42), u)
        put(a, 640, 960, "人口は何倍？", 100, MINT, seg(u, 0.4, 0.5))
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.05, 0.48)
        put(a, 490, 170, f"{1 + 0.6 * q:.1f}倍", 260, MINT)
        for x, t, n, c in ((250, "1980年", 12744, GREY), (710, "2025年", 12744 + (20740 - 12744) * q, MINT)):
            h = 400 * n / 20740
            box(a, x - 140, 890 - h, x + 140, 890, c)
            put(a, x, 960, t, 88, WHITE)
            person(a, x, 885 - 10 * abs(math.sin(u * 20 + x)), 1.3, WHITE)
        put(a, 250, 890 - 400 * 12744 / 20740 - 62, "1.3万人", 100, WHITE)
        put(a, 710, 890 - 400 * (12744 + 7996 * q) / 20740 - 62, "2.1万人" if q == 1 else f"{(1.2744 + 0.7996 * q):.1f}万人", 100, MINT)
        return a
    if j == 2:
        a = blank()
        box(a, 0, 880, 1080, 1080, LAND)
        for i, x in enumerate((90, 230, 370)):
            mountain(a, x * 2.1, 880, 560, 230 + 60 * (i % 2), mix(GREEN, BG, 0.35))
        station(a, 490, 880, 1.15, "新白河駅")
        bullet(a, -350 + 1150 * seg(u, 0, 1), 880 - 200 * 1.15, 0.9)
        put(a, 490, 120, "1982年", 190, WHITE)
        put(a, 490, 290, "西郷村に駅ができた", 96, MINT, seg(u, 0.1, 0.22))
        note(a, x=60, y=1030)
        return a
    if j == 3:
        cam = village(u)
        a = land(cam)
        city(a, cam, "福島県", "西郷村", MINT)
        q = seg(u, 0.0, 0.2)
        city(a, cam, "福島県", "白河市", CORAL, q)
        put(a, *xy(cam, town("福島県", "西郷村")[0]).mean(0), "西郷村", 100, WHITE)
        c = xy(cam, town("福島県", "白河市")[0]).mean(0)
        put(a, c[0] + 90, c[1] + 30, "白河市", 110, WHITE)
        put(a, 490, 100, f"{60253 - (60253 - 55322) * seg(u, 0.1, 0.48):,.0f}人", 170, CORAL)
        put(a, 490, 960, "1980年は60,253人", 90, WHITE)
        return a
    if j == 4:
        a = blank()
        put(a, 490, 85, "西郷村 ＋ 白河市", 112, WHITE)
        q = seg(u, 0.05, 0.45)
        k = 520 / 76062
        for i, (x, t, n, s) in enumerate(((240, "1980年", 12744, 60253), (700, "2025年", 20740, 55322))):
            g = 1 if i == 0 else q
            box(a, x - 150, 860 - s * k * g, x + 150, 860, CORAL)
            box(a, x - 150, 860 - (s + n) * k * g, x + 150, 860 - s * k * g, MINT)
            put(a, x, 930, t, 88, WHITE)
        put(a, 240, 860 - 27000 * k, "白河市", 84, WHITE)
        put(a, 240, 860 - 66600 * k, "西郷村", 72, WHITE)
        y = 860 - 72997 * k
        line(a, [(70, y), (930, y)], WHITE, 7, dash=DASH, halo=False)
        put(a, 680, 245, "＋4％", 140, WHITE, seg(u, 0.42, 0.55))
        dot(a, 70 + 860 * u, y, 16, WHITE)
        return a
    a = blank()
    quiz(a, u, ("およそ4割", "およそ6割", "およそ8割"), y0=430, step=215, size=110, w=620)
    put(a, 490, 110, "駅ができた90の街", 104, WHITE)
    put(a, 490, 240, "人口が増えたのは？", 96, MINT)
    return a
