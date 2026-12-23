"""明治の大きな街 50、川崎宿、萩の城下町。根拠は projects/_ideas/meiji-big-cities/research/findings.md。"""

import csv

from kit import *

T11 = "明治19年の統計（国立国会図書館）"
C25 = "2025年国勢調査"
KAWA = "川崎市「川崎市の歩み」"
HAGI = "萩市の資料"
S_T11 = "明治19年の街の人口　内閣統計局『日本帝国人口静態統計 明治41年12月31日調』第十一表（国立国会図書館デジタルコレクション） https://dl.ndl.go.jp/pid/805975"
S_25 = "2025年の人口　総務省統計局「令和7年国勢調査」人口等基本集計"

WORKS = {
    "top50-left": dict(
        probe="E",
        title="明治の日本の大きな街50のうち、いまの50位にも入る街はいくつ？",
        sub="日本の大きな街 ｜ 明治19年と2025年",
        head="いくつ残った？",
        lines=[
            ("明治の大きな街50のうち、いまの50位にも入るのは、いくつ？", "明治の大きな街50|いくつ残った？", f"{T11} ／ {C_PREF}"),
            ("市の人口で数えると、答えは23。半分より、少し下です。", "残ったのは23|半分より少し下", f"{T11} ／ {C25}"),
            ("明治の金沢は全国5位。横浜や神戸より、大きな街でした。", "明治の金沢は5位|横浜より大きい", T11),
            ("静岡県の浜松は、96位から16位まで、上がりました。", "浜松は96位から|16位へ", f"{T11} ／ {C25}"),
            ("街の中心から5キロの、市の中だけで数えても、21が残ります。", "中心から5キロでも|残るのは21", "2020年国勢調査 250mメッシュ ／ 県の形：国勢調査の境界データ"),
            ("では、いま7位の川崎市は、明治には、何人の街だったでしょうか？", "いま7位の川崎市|明治は何人？", C25),
        ],
        basis=[
            "1. 明治の街の人口 (第十一表の上位50)",
            "2. いまの順位と答え (23)。親の点検で一致。CSV でも 24 行から京都と重なる伏見を除いて 23",
            "雑学 1 章 2 (金沢 97,653、横浜 89,545、神戸 80,446。第十一表)",
            "5. 順位が大きく動いた街 (浜松 96 → 16)",
            "3. 合併の影響をのぞく (自分の市の中だけ、半径 5 km で 21)",
            "2 と 5 (川崎 7 位)。答えは kawasaki-post-town",
        ],
        note="順位は2025年国勢調査。岐阜48位、長崎49位は線の近く。",
        description=f"""明治19年（1886年）に人口が多かった街50のうち、2025年の国勢調査でも市の人口が50位までに入るのは23でした。東京23区は1つの街と数えています。いまの那覇市に入る首里と、京都市に入る伏見は、残った街に数えていません。

答えは測り方で変わります。街の中心から半径5キロの、自分の市の中の人だけを2020年の人口で数えると21です。となりの市の人も足すと、大都市の近くの市が上に並び、7まで減ります。明治の人口は、届け出をもとにした現住人口で、実地に数えた国勢調査とは別の数え方です。

出典・素材
{S_T11}
{S_25}
同じ広さの人口　総務省統計局「令和2年国勢調査」地域メッシュ統計（e-Stat）を加工
{S_PREF}""",
    ),
    "kawasaki-post-town": dict(
        probe="E",
        title="人口150万人を超える川崎市は、明治には何人の街だった？",
        sub="神奈川県川崎市 ｜ 明治19年から",
        head="明治は何人の街？",
        lines=[
            ("人口150万人を超える川崎市は、明治には何人の街だった？", "150万人の川崎市|明治は何人？", f"{C25} ／ 市の形：国勢調査の境界データ"),
            ("川崎ジュクだけで4031人。東海道の、宿場の町でした。", "川崎宿の4031人|東海道の宿場町", "明治19年『市街名邑及町村二百戸以上戸口表』の川崎駅"),
            ("明治の終わりから、川崎は、町をあげて、工場を呼びました。", "町をあげて|工場を呼んだ", KAWA),
            ("川崎市ができた1924年、人口は、4万8千人でした。", "川崎市の誕生|4万8千人", KAWA),
            ("それから49年で、人口は、100万人を超えます。", "49年で|100万人を超えた", KAWA),
            ("あなたの街は、明治には、何人の街だったでしょうか？", "あなたの街は|明治に何人？", KAWA),
        ],
        basis=[
            "2025 年 1,559,571 人 (ranks_1920_2025.csv)",
            "1. 明治の街の人口 (川崎駅 現住 4,031 人、戸口表)",
            "7. 川崎 (明治の終わりから町をあげて工場を呼び)",
            "7. 川崎 (1924 年 48,394 人)",
            "雑学 6 章 13 (1924 年 48,394、1957 年 50 万、1973 年 100 万)。1973 - 1924 = 49",
            "問いかけ",
        ],
        note="",
        description=f"""神奈川県川崎市の人口は、2025年の国勢調査で155万9571人です。明治19年（1886年）の資料に載っている「川崎駅」、つまり東海道の川崎宿に住んでいた人は、4031人でした。いまの川崎市の範囲ぜんぶの人口ではなく、宿場の町だけの人数です。

川崎市は1924年に4万8394人で生まれ、1957年に50万人、1973年に100万人、2017年に150万人を超えました。

出典・素材
明治19年の人口　『市街名邑及町村二百戸以上戸口表』（国立国会図書館デジタルコレクション） https://dl.ndl.go.jp/pid/805884
川崎市の歩み　川崎市 https://www.city.kawasaki.jp/170/cmsfiles/contents/0000179/179981/history/
{S_25}
{S_PREF}""",
    ),
    "hagi-old-map": dict(
        probe="D",
        title="山口県の萩には、なぜ江戸時代の城下町の形が残った？",
        sub="山口県萩市 ｜ 江戸時代と明治",
        head="なぜ形が残った？",
        lines=[
            ("山口県の萩には、なぜ江戸時代の城下町の形が残った？", "萩の城下町|なぜ形が残った？", C_PREF),
            ("政治の中心が、山口へ移り、大きな開発が、無かったからです。", "中心が山口へ|大開発は無かった", f"{HAGI} ／ {C_PREF}"),
            ("萩の三角州の中では、江戸時代の地図が、そのまま使えるそうです。", "江戸時代の地図が|そのまま使える", HAGI),
            ("明治の萩では、暮らしに困った元武士のために、夏みかんを植えました。", "元武士のために|夏みかんを植えた", HAGI),
            ("やがて夏みかんの生産額は、町の予算の8倍になりました。", "夏みかんの生産額|町の予算の8倍", HAGI),
            ("江戸時代の地図で歩ける街は、ほかに、どこがあるでしょうか？", "江戸の地図で歩ける街|ほかにどこ？", HAGI),
        ],
        basis=[
            "7. 萩 (城下町の形が残った)",
            "7. 萩 (1863 年に藩庁が山口へ、大規模な都市開発が無く)",
            "雑学 5 章 8 (萩市の資料 579.pdf)",
            "7. 萩 (1876 年から、暮らしに困った士族のために)",
            "雑学 5 章 7 (natumikan.pdf、1900 年ごろ、町の 1 年の予算の 8 倍)",
            "問いかけ",
        ],
        note="",
        description=f"""山口県の萩は、長州藩の城下町でした。1863年に藩の役所が山口へ移り、そのまま山口が県庁の街になります。萩市の資料は、萩では大規模な都市開発が無く、城下町の形が残ったと説明しています。

夏みかんは、暮らしに困った士族を助けるために、1876年から植えられました。1900年ごろの生産額は、町の1年の予算の8倍になったと、萩の資料にあります。動画の街並みと地図の絵は模式図です。

出典・素材
城下町の形　萩市 https://hagilib.city.hagi.lg.jp/hagilib-archive/image/579.pdf
夏みかん　https://hagishi.com/wp/wp-content/uploads/2020/01/natumikan.pdf
{S_PREF}""",
    ),
}


@lru_cache(1)
def fifty():
    with open(IDEAS / "meiji-big-cities/trial/out/meiji50_now.csv") as f:
        rows = list(csv.DictReader(f))
    ok = [int(float(r_["rank2025"])) <= 50 and r_["town"] not in ("伏見", "首里") for r_ in rows]
    assert len(rows) == 50 and sum(ok) == 23
    return [((float(r_["lon"]), float(r_["lat"])), k) for r_, k in zip(rows, ok)]


def top50_left(j, u):
    if j == 0:
        cam = drift(JAPAN, u, 0.06)
        a = land(cam)
        for i, (p, _) in enumerate(fifty()):
            q = seg(u, 0.012 * i, 0.012 * i + 0.06)
            if q > 0:
                dot(a, *xy(cam, p), 15 * q, WHITE, 4)
        put(a, 60, 130, "明治の50の街", 116, WHITE, 1, "l")
        put(a, 60, 300, "いくつ？", 170, MINT, seg(u, 0.4, 0.55), "l")
        return a
    if j == 1:
        a = blank()
        number(a, u, 23, "/ 50", 185, 300, end=0.4)
        cells(a, u, 50, 23, y0=390, w=840, end=0.4)
        k = int(u * 23 * 1.6) % 23
        if u > 0.42:
            ring(a, 70 + 84 * (k % 10 + 0.5), 390 + 84 * (k // 10 + 0.5), 38, WHITE, 7)
        put(a, 490, 925, "明治の街の行方", 92, WHITE, seg(u, 0.45, 0.6))
        return a
    if j == 2:
        a = blank()
        hbars(a, u, [("金沢 5位", 97653, "9万8千人", MINT), ("横浜", 89545, "9万人", GREY), ("神戸", 80446, "8万人", GREY)], y0=200, step=270, h=120, size=104, word=100, end=0.6)
        w = seg(u, 0.62, 0.98)
        if w > 0:
            box(a, 60 + 850 * w, 256, 80 + 850 * w, 376, WHITE)
        return a
    if j == 3:
        a = blank()
        y = lambda v: 190 + 700 * (v - 1) / 99  # noqa: E731
        for v in (1, 50, 100):
            line(a, [(210, y(v)), (900, y(v))], EDGE, 5, halo=False)
            put(a, 185, y(v), f"{v}位", 64, GREY, 1, "r")
        p = np.array([(290, y(96)), (790, y(16))])
        q = seg(u, 0.12, 0.5)
        line(a, p, MINT, 20, max(q, 0.01))
        e = p[0] + (p[1] - p[0]) * q
        dot(a, *p[0], 26, WHITE)
        dot(a, *e, 30 + 5 * math.sin(u * 24), MINT)
        put(a, 380, y(96) - 110 + 200, "96位 明治19年", 84, WHITE, 1, "l")
        put(a, 640, y(16) - 105, "16位", 170, MINT, seg(u, 0.45, 0.6))
        put(a, 330, 400, "浜松", 170, WHITE)
        return a
    if j == 4:
        c = (136.655, 36.565)
        cam = drift(fit(136.50, 36.44, 136.88, 36.72, (40, 60, 940, 1000)), u, 0.06)
        a = land(cam)
        city(a, cam, "石川県", "金沢市", GREY)
        x = xy(cam, c)
        rad = 5 / (111.32 * math.cos(math.radians(c[1]))) * cam[2]
        poly(a, circle(*x, rad * max(seg(u, 0.1, 0.35), 0.02)), MINT, 0.55)
        ring(a, *x, rad * max(seg(u, 0.1, 0.35), 0.02), MINT, 9)
        put(a, *x, "半径5キロ", 92, WHITE, seg(u, 0.25, 0.4))
        put(a, 60, 125, "例：金沢市", 92, WHITE, 1, "l")
        put(a, 490, 930, "残るのは21", 170, MINT, seg(u, 0.5, 0.65))
        return a
    a = blank()
    for i in range(8):
        q = seg(u, 0.05 * i, 0.05 * i + 0.12)
        if q > 0:
            building(a, 110 + 107 * i, 960, 92, (260 + 120 * ((i * 5) % 4)) * q, GREY, MINT if (i + int(u * 9)) % 3 == 0 else None)
    line(a, [(40, 960), (940, 960)], GREY, 8, halo=False)
    put(a, 490, 120, "川崎市 いま7位", 116, WHITE)
    ask(a, 490, 420, 420, MINT, 1, u)
    return a


def circle(x, y, r_):
    t = np.linspace(0, 2 * math.pi, 90)
    return np.stack([x + r_ * np.cos(t), y + r_ * np.sin(t)], 1)


def factory(a, x, y, s, u, color=GREY):
    """のこぎり屋根の工場と、動く煙。"""
    box(a, x + 70 * s, y - 330 * s, x + 112 * s, y - 100 * s, color)
    for i in range(3):
        f = (u * 1.6 + i / 3) % 1
        dot(a, x + (91 + 70 * f) * s, y - (350 + 130 * f) * s, (18 + 26 * f) * s, mix(GREY, BG, 0.3 + 0.6 * f), 0)
    for i in range(3):
        x0 = x - 130 * s + 80 * i * s
        poly(a, [(x0, y - 100 * s), (x0, y - 180 * s), (x0 + 80 * s, y - 100 * s)], color)
    box(a, x - 130 * s, y - 102 * s, x + 112 * s, y, color)
    for i in range(4):
        box(a, x - 108 * s + 55 * i * s, y - 66 * s, x - 78 * s + 55 * i * s, y - 28 * s, BG)


def kawasaki_post_town(j, u):
    if j == 0:
        cam = drift(fit(*bounds(town("神奈川県", "川崎市")), (60, 220, 930, 960)), u, 0.07)
        a = land(cam)
        city(a, cam, "神奈川県", "川崎市", MINT)
        put(a, 60, 130, "川崎市", 170, WHITE, 1, "l")
        put(a, 930, 330, "155万人", 170, MINT, seg(u, 0.05, 0.2), "r")
        put(a, 60, 830, "明治は？", 170, WHITE, seg(u, 0.4, 0.55), "l")
        return a
    if j == 1:
        a = blank()
        number(a, u, 4031, "人", 230, 300, end=0.35)
        poly(a, [(40, 1010), (940, 1010), (640, 640), (340, 640)], BROWN)
        for i in range(4):
            y, s, d = 700 + 90 * i, 0.75 + 0.35 * i, 230 + 62 * i
            for k in (-1, 1):
                house(a, 490 + k * d, y, s, HIGH, GREY)
        f = seg(u, 0.1, 1)
        person(a, 490, 720 + 260 * f, 0.6 + 0.9 * f, WHITE)
        put(a, 490, 460, "東海道の川崎宿", 104, WHITE, seg(u, 0.3, 0.45))
        return a
    if j == 2:
        a = blank()
        line(a, [(30, 940), (950, 940)], GREY, 10, halo=False)
        house(a, 110, 936, 0.9)
        house(a, 260, 936, 0.9)
        for i, x in enumerate((470, 790)):
            q = seg(u, 0.12 + 0.2 * i, 0.32 + 0.2 * i)
            if q > 0:
                factory(a, x, 936 + 400 * (1 - q), 1.25, u, MINT if i == 0 else GREEN)
        box(a, 0, 946, 1080, 1080, BG)
        put(a, 490, 130, "工場を呼ぶ", 170, WHITE)
        put(a, 490, 300, "明治の終わりから", 84, MINT, seg(u, 0.2, 0.35))
        return a
    if j == 3:
        a = blank()
        put(a, 490, 120, "1924年 川崎市に", 108, WHITE)
        vbars(a, u, [("明治の宿場", 4031, "4千", GREY), ("1924年", 48394, "4万8千", MINT)], top=430, width=260, size=150, word=92)
        y = 880 - 450 * seg(u, 0.25, 0.5)
        if u > 0.5:
            ring(a, 715, y, 16 + 120 * ((u * 3) % 1), WHITE, 6)
        return a
    if j == 4:
        a = blank()
        pts = [(1924, 4.8), (1957, 50), (1973, 100), (2017, 150)]
        x = lambda v: 110 + 780 * (v - 1924) / 93  # noqa: E731
        y = lambda v: 900 - 640 * v / 150  # noqa: E731
        line(a, [(60, 900), (930, 900)], GREY, 8, halo=False)
        line(a, [(60, y(100)), (930, y(100))], EDGE, 5, halo=False)
        p = [(x(b), y(c)) for b, c in pts]
        q = seg(u, 0.05, 0.9)
        line(a, p, MINT, 20, max(q, 0.01))
        dot(a, *cut(p, 0, max(q, 0.01))[-1], 26, MINT)
        put(a, 60, 120, "100万人", 200, WHITE, seg(u, 0.35, 0.5), "l")
        pin(a, p[2], "1973年", 45, 85, 100, WHITE, seg(u, 0.45, 0.6), 22)
        put(a, 110, 975, "1924", 72, GREY)
        put(a, 890, 975, "2017", 72, GREY, 1, "r")
        return a
    a = blank()
    line(a, [(30, 930), (950, 930)], GREY, 10, halo=False)
    q = seg((u * 2) % 1, 0.15, 0.6)
    for i in range(4):
        x = 140 + 233 * i
        building(a, x, 928, 150, 130 + (250 + 90 * (i % 3)) * (1 - q), mix(GREY, GREEN, q))
        if q > 0.55:
            box(a, x - 90, 560, x + 90, 926, BG)
            house(a, x, 928, 1.15)
    ask(a, 490, 330, 480, MINT, 1, u)
    return a


HOFU = (131.401, 34.4125)


def old_map(a, u, x0=130, y0=250, w=720, h=640, walk=1.0):
    """古い地図の絵: 三角州の形と、碁盤の道。"""
    box(a, x0 - 40, y0 - 40, x0 + w + 40, y0 + h + 40, HIGH)
    delta = np.array([(0.06, 0.12), (0.55, 0.04), (0.95, 0.2), (0.9, 0.5), (0.62, 0.95), (0.3, 0.72), (0.08, 0.45)]) * [w, h] + [x0, y0]
    m = np.zeros(a.shape[:2], np.uint8)
    cv2.fillPoly(m, [delta.astype(np.int32)], 255)
    b = np.full_like(a, rgb(GREEN))
    for i in range(1, 9):
        cv2.line(b, (x0 + w * i // 9, y0), (x0 + w * i // 9, y0 + h), rgb(HIGH), 13, cv2.LINE_AA)
        cv2.line(b, (x0, y0 + h * i // 9), (x0 + w, y0 + h * i // 9), rgb(HIGH), 13, cv2.LINE_AA)
    a[m > 0] = b[m > 0]
    cv2.polylines(a, [delta.astype(np.int32)], True, rgb(WATER), 16, cv2.LINE_AA)
    g = lambda i, k: (x0 + w * i / 9, y0 + h * k / 9)  # noqa: E731
    path = np.array([g(1, 2), g(3, 2), g(3, 4), g(5, 4), g(5, 6), g(6, 6), g(6, 3), g(8, 3)])
    line(a, path, CORAL, 14, max(walk, 0.01))
    dot(a, *cut(path, 0, max(walk, 0.01))[-1], 28, CORAL)


def fruit_tree(a, x, y, s, q=1.0):
    box(a, x - 16 * s, y - 130 * s, x + 16 * s, y, BROWN)
    for d, e, r_ in ((-70, -190, 85), (70, -190, 85), (0, -260, 95), (0, -170, 80)):
        dot(a, x + d * s, y + e * s, r_ * s, GREEN, 0)
    for i, (d, e) in enumerate(((-90, -190), (-30, -260), (45, -290), (95, -200), (10, -170), (-45, -140), (60, -130))):
        k = seg(q, i / 9, i / 9 + 0.2)
        if k > 0:
            dot(a, x + d * s, y + e * s, 27 * s * k, CORAL, 3)


def hagi_old_map(j, u):
    if j == 0:
        cam = drift(look("山口県", area=(40, 330, 950, 1000)), u, 0.06)
        a = land(cam, {"山口県": GREY})
        city(a, cam, "山口県", "萩市", MINT)
        water(a, cam)
        put(a, 490, 130, "萩の城下町", 170, WHITE)
        x = xy(cam, HOFU)
        pulse(a, x, u, WHITE)
        ask(a, 780, 440, 330, WHITE, seg(u, 0.25, 0.4), u)
        return a
    if j == 1:
        cam = drift(look("山口県", area=(40, 330, 950, 1000)), u, 0.06)
        a = land(cam, {"山口県": GREY})
        city(a, cam, "山口県", "萩市", MINT)
        city(a, cam, "山口県", "山口市", CORAL, seg(u, 0.3, 0.45))
        water(a, cam)
        h, y = xy(cam, HOFU), xy(cam, (131.471, 34.178))
        arrow(a, h, y, WHITE, 20, seg(u, 0.15, 0.4))
        put(a, h[0] - 40, h[1] - 75, "萩", 130, WHITE)
        put(a, y[0], y[1] + 90, "山口", 130, WHITE, seg(u, 0.35, 0.5))
        put(a, 490, 130, "1863年に移った", 116, WHITE)
        return a
    if j == 2:
        a = blank()
        old_map(a, u, walk=seg(u, 0.05, 0.98))
        put(a, 490, 110, "江戸時代の地図", 116, WHITE)
        note(a)
        return a
    if j == 3:
        a = blank()
        line(a, [(30, 950), (950, 950)], BROWN, 14, halo=False)
        for i, x in enumerate((210, 490, 770)):
            k = seg(u, 0.05 + 0.15 * i, 0.3 + 0.15 * i)
            if k > 0:
                fruit_tree(a, x, 945, 1.25 * k, seg(u, 0.35 + 0.1 * i, 0.98))
        put(a, 490, 130, "夏みかん", 190, WHITE)
        put(a, 490, 330, "1876年から", 104, MINT, seg(u, 0.25, 0.4))
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.08, 0.5)
        box(a, 170, 800, 400, 890, GREY)
        for i in range(8):
            k = seg(q, i / 8, (i + 1) / 8)
            if k > 0:
                y = 890 - 90 * i
                box(a, 560, y - 84 * k, 790, y, CORAL)
        line(a, [(60, 895), (920, 895)], GREY, 8, halo=False)
        put(a, 285, 965, "町の予算", 92, WHITE)
        put(a, 675, 965, "夏みかん", 92, WHITE)
        put(a, 285, 420, "8倍", 250, CORAL, seg(u, 0.4, 0.55))
        if u > 0.5:
            k = int(u * 16) % 8
            box(a, 560, 806 - 90 * k, 790, 890 - 90 * k, mix(CORAL, WHITE, 0.5))
        return a
    a = blank()
    old_map(a, u, walk=0.35 * seg(u, 0, 0.9))
    ask(a, 560, 590, 560, WHITE, 1, u)
    put(a, 490, 110, "江戸の地図で歩く", 110, WHITE)
    return a
