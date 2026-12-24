"""甲子園の北のもう1つの球場と、5球団の後楽園。根拠は projects/_ideas/vanished-ballparks/research/findings.md。"""

import csv

from kit import *

C_NPB10 = "NPB「球跡巡り」第10回"
C_NPB1 = "NPB「球跡巡り」第1回"
C_ARIMA = "有馬ほか (2014) 都市計画論文集 49-3"
C_RAIL = f"線路：OSM ／ {C_PREF}"

WORKS = {
    "koshien-twin": dict(
        title="甲子園球場の北に、なぜもう1つプロ野球の球場があった？",
        sub="兵庫県西宮市 ｜ 1937年に開場",
        head="なぜもう1つ球場？",
        lines=[
            ("甲子園球場の北に、なぜ、もう1つ球場があったのでしょう？", "甲子園球場の北に|なぜもう1つ球場？", C_NPB10),
            ("甲子園は阪神、北の球場は阪急が、別々に造ったからです。", "阪神と阪急が|別々に造った", f"{C_NPB10}、阪神電気鉄道の発表"),
            ("その西宮球場は、甲子園から、2.6キロ北にありました。", "西宮球場は|甲子園の2.6km北", C_RAIL),
            ("どちらの球場も、大阪と神戸をつなぐ線路の、ほぼ真ん中でした。", "どちらも|大阪と神戸の真ん中", C_RAIL),
            ("西宮球場の跡は、大きな店。屋上に、本塁の印があります。", "跡は大きな店|屋上に本塁の印", "神戸新聞 2009年12月の連載"),
            ("では、昭和25年の後楽園球場は、いくつの球団の家でしたか？", "昭和25年の後楽園|いくつの球団の家？", C_NPB1),
        ],
        basis=[
            "主張 2。西宮球場は 1937 年に開場 (ballparks.csv)",
            "主張 1: 西宮は阪急。主張 2: 私鉄が建てた4つに西宮、甲子園は阪神の発表。阪急が球場を造った狙いの資料は無いので、造った会社だけを言う",
            "主張 2: 2 つの球場の距離は直線 2.55 km、東西のずれは 134 m",
            "主張 2: 西宮北口は 48 %、甲子園は 45 %",
            "主張 6 の印: 4 階の屋上庭園に本塁の陶板、元と同じ場所 (神戸新聞)",
            "答えは korakuen-five で答える",
        ],
        note="「真ん中だから選んだ」という資料は無い。位置は事実として言い、選んだ理由とは言わない。阪急の狙いも言わない。屋上の印は2009年の記事なので、公開の前に確かめる。",
        description=f"""兵庫県西宮市には、阪神電鉄の甲子園球場と、阪急電鉄の西宮球場がありました。2つの球場の間は、直線でおよそ2.6キロです。

線路をたどって測ると、西宮北口駅は阪急神戸線の48パーセント、甲子園駅は阪神本線の45パーセントの所にあります。真ん中だから選んだと書いた資料は見つかっていません。甲子園は川の跡の土地です。西宮球場の跡は商業施設になり、2009年の新聞の記事によると、屋上庭園に、本塁の場所を示す陶板があります。阪急が2つ目の球場を造った狙いを書いた資料は、確かめられていません。

出典・素材
NPB「球跡巡り」第10回 https://npb.jp/news/detail/20181226_02.html
阪神電気鉄道 2024年9月25日発表 https://www.hanshin.co.jp/press/docs/20240925_koshien_dobokuisan.pdf
神戸新聞　2009年12月の連載
線路と駅　{S_OSM}
{S_PREF}""",
    ),
    "korakuen-five": dict(
        title="1950年の後楽園球場は、いくつの球団のホームだった？",
        sub="東京都文京区 ｜ 1950年",
        head="いくつの球団の家？",
        lines=[
            ("1950年の後楽園球場は、いくつの球団の、家でしたか？", "1950年の後楽園|いくつの球団の家？", C_NPB1),
            ("答えは、5つ。巨人や、国鉄や、毎日などが使いました。", "答えは5つ|5球団が使った", C_NPB1),
            ("この年、プロ野球の球団は、8つから、15に増えていました。", "この年に球団は|8から15に増えた", C_NPB1),
            ("後楽園の試合は年に288。全体の、およそ3割です。", "後楽園で288試合|全体のおよそ3割", C_NPB1),
            ("その後、東京のまわりの本拠地は、東京駅から、遠くなりました。", "本拠地は東京駅から|平均2.9→18.7km", f"この企画の計算 ／ {C_ARIMA}"),
            ("あなたの好きな球団は、昔、どこの球場を、使っていたでしょうか？", "あなたの球団は|昔どこの球場？", C_NPB1),
        ],
        basis=[
            "主張 4: 1950 年の後楽園に 5 球団",
            "主張 4: 巨人、国鉄、毎日、大映、東急",
            "主張 4: 8 球団が 15 に増えた",
            "主張 4: 年 288 試合、全体の 30 %",
            "主張 5: 東京圏の平均は 1952 年 2.9 km、2026 年 18.7 km",
            "問い",
        ],
        note="「どこでも都心から離れた」とは言わない。関西は 1952 年 11.8、2026 年 8.3 キロ。",
        description=f"""1950年、プロ野球は8球団から15球団に増えました。後楽園球場は、巨人、国鉄、毎日、大映、東急の5球団が専用球場として使い、1年に288試合が開かれました。全体のおよそ3割です。

2.9キロと18.7キロは、東京圏の球団の本拠地から東京駅までの直線の距離の平均で、1952年と2026年の値です。横浜や所沢や千葉の球場が加わったことで遠くなりました。どの地域でも同じように離れたわけではありません。

出典・素材
NPB「球跡巡り」第1回 https://npb.jp/news/detail/20180518_01.html
有馬・井上・中野「プロ野球専用球場の立地特性と周辺整備に関する研究」都市計画論文集 49-3 (2014)
NPB「12球団本拠地球場」 https://npb.jp/stadium/franchise.html""",
    ),
}
KOSHIEN, NISHI = (135.3616, 34.7212), (135.36014, 34.74418)


@lru_cache(1)
def rails():
    return json.loads((HERE / "out/data/vanished-ballparks-hanshin.json").read_text())


def park(a, x, y, s, color=GREEN, seats=GREY, q=1.0):
    """上から見た球場。本塁は下。"""
    s *= max(q, 0.02)
    t = np.linspace(math.radians(-140), math.radians(-40), 40)
    f = np.vstack([[(x, y + 95 * s)], np.stack([x + 235 * s * np.cos(t), y + 95 * s + 235 * s * np.sin(t)], 1)])
    dot(a, x, y - 5 * s, 178 * s, seats, 0)
    dot(a, x, y - 5 * s, 143 * s, mix(seats, BG, 0.5), 0)
    poly(a, f, color)
    d = [(x, y + 85 * s), (x + 58 * s, y + 27 * s), (x, y - 31 * s), (x - 58 * s, y + 27 * s)]
    poly(a, d, BROWN)
    poly(a, [(x + (px - x) * 0.55, y + 27 * s + (py - y - 27 * s) * 0.55) for px, py in d], color)
    for px, py in d:
        dot(a, px, py, 8 * s, WHITE, 0)


def ball(a, x, y, r_, t):
    dot(a, x, y, r_, WHITE)
    for d in (0, math.pi):
        g = np.linspace(-0.9, 0.9, 14) + t + d
        cx, cy = x + 1.35 * r_ * math.cos(t + d), y + 1.35 * r_ * math.sin(t + d)
        line(a, np.stack([cx - 0.95 * r_ * np.cos(g), cy - 0.95 * r_ * np.sin(g)], 1), CORAL, max(3, int(r_ * 0.1)), halo=False)


def fly(a, u, y0=700, h=430, r_=34):
    """球が弧を描いて飛ぶ。"""
    t = (u * 1.5) % 1
    ball(a, 60 + 860 * t, y0 - h * 4 * t * (1 - t), r_, u * 14)


def koshien_twin(j, u):
    a = blank()
    if j == 0:
        park(a, 490, 770, 1.25)
        park(a, 490, 270, 0.9, GREEN, GREY, seg(u, 0.12, 0.3))
        put(a, 490, 985, "甲子園球場", 124)
        ask(a, 800, 270, 330, WHITE, seg(u, 0.25, 0.4), u)
        put(a, 60, 90, "北にもう1つ", 100, WHITE, 1, "l")
        fly(a, u, 660, 300, 26)
        return a
    if j == 1:
        for y in (300, 780):
            line(a, [(0, y + 118), (1080, y + 118)], GREY, 10, halo=False)
            for k in range(14):
                box(a, 80 * k, y + 120, 80 * k + 40, y + 136, BROWN)
        train(a, -150 + 700 * u, 412, 0, 1.0)
        train(a, 1150 - 700 * u, 892, 0, 1.0)
        park(a, 760, 230, 0.85, GREEN, MINT, seg(u, 0.3, 0.5))
        park(a, 760, 710, 0.85, GREEN, ICE)
        put(a, 60, 105, "阪急", 130, MINT, 1, "l")
        put(a, 60, 230, "西宮球場", 92, WHITE, seg(u, 0.4, 0.55), "l")
        put(a, 60, 585, "阪神", 130, ICE, 1, "l")
        put(a, 60, 710, "甲子園球場", 92, WHITE, 1, "l")
        return a
    if j in (2, 3):
        big = fit(135.335, 34.712, 135.387, 34.7545, (30, 120, 960, 1000))
        wide = fit(135.175, 34.62, 135.515, 34.80, (30, 210, 945, 900))
        cam = drift(big if j == 2 else wide, u, 0.05)
        a = land(cam)
        for name, c in (("阪急", MINT), ("阪神", ICE)):
            line(a, xy(cam, rails()[name]), c, 14)
        k, n = xy(cam, KOSHIEN), xy(cam, NISHI)
        if j == 2:
            q = seg(u, 0.15, 0.5)
            line(a, [k, k + (n - k) * max(q, 0.01)], WHITE, 14, 1, DASH)
            park(a, *k, 0.5, GREEN, ICE)
            park(a, *n, 0.5, GREEN, MINT, seg(u, 0.1, 0.25))
            fly_t = (u * 1.4) % 1
            ball(a, *(k + (n - k) * fly_t), 20, u * 12)
            put(a, 60, 130, f"{2.6 * q:.1f}km" if q < 1 else "2.6km", 200, WHITE, 1, "l")
            put(a, 630, n[1] + 5, "西宮球場", 92, MINT, seg(u, 0.2, 0.35), "l")
            put(a, 630, k[1] - 5, "甲子園", 92, ICE, 1, "l")

            return a
        for p, c in ((k, ICE), (n, MINT)):
            dot(a, *p, 24, c)
            ring(a, *p, 26 + 40 * ((u * 2) % 1), WHITE, 5)
        for name, f in (("阪急", u * 0.9), ("阪神", 1 - u * 0.9)):
            run(a, xy(cam, rails()[name]), f % 1, WHITE, 0.03)
        put(a, 850, 330, "大阪", 124)
        put(a, 150, 380, "神戸", 124)
        put(a, 490, 790, "2つともほぼ真ん中", 100, MINT, seg(u, 0.3, 0.45))
        put(a, 490, 150, "2本の線路", 112, WHITE)
        return a
    if j == 4:
        box(a, 0, 940, 1080, 1080, LAND)
        box(a, 90, 480, 890, 940, HIGH)
        for i in range(3):
            box(a, 90, 600 + 115 * i, 890, 614 + 115 * i, GREY)
            for k in range(7):
                box(a, 130 + 108 * k, 632 + 115 * i, 205 + 108 * k, 700 + 115 * i, ICE if (k + i + int(u * 8)) % 4 else MINT)
        for x in (150, 250, 740, 830):
            tree(a, x, 485, 0.75)
        q = seg(u, 0.35, 0.5)
        s = 1.0 + 0.06 * math.sin(u * 16)
        poly(a, [(490 - 75 * s, 330), (490 + 75 * s, 330), (490 + 75 * s, 395), (490, 460), (490 - 75 * s, 395)], WHITE, q)
        put(a, 490, 130, "屋上に本塁の印", 126, MINT, seg(u, 0.4, 0.55))
        if q > 0:
            ring(a, 490, 390, 95 + 60 * ((u * 2) % 1), CORAL, 7)
        for k in range(3):
            person(a, (120 + 300 * k + 420 * u) % 900 + 40, 1030, 0.95, (CORAL, WHITE, MINT)[k])
        return a
    park(a, 490, 640, 1.75)
    ask(a, 490, 600, 330, WHITE, 1, u)
    fly(a, u, 800, 420, 34)
    put(a, 60, 110, "後楽園は何球団？", 112, WHITE, 1, "l")
    return a


TEAMS = ("巨人", "国鉄", "毎日", "大映", "東急")


def cap(a, x, y, s, c):
    """野球の帽子。"""
    t = np.linspace(math.pi, 2 * math.pi, 40)
    poly(a, np.stack([x + 78 * s * np.cos(t), y + 76 * s * np.sin(t)], 1), c)
    cv2.ellipse(a, (int(x + 62 * s), int(y)), (int(84 * s), int(17 * s)), 0, 0, 360, rgb(mix(c, BG, 0.3)), -1, cv2.LINE_AA)
    dot(a, x, y - 76 * s, 9 * s, WHITE, 0)


def korakuen_five(j, u):
    a = blank()
    if j == 0:
        park(a, 490, 660, 1.85)
        for k in range(12):
            t = 2 * math.pi * k / 12 + u * 1.2
            cap(a, 490 + 400 * math.cos(t), 660 + 385 * math.sin(t), 0.55, GREY)
        ask(a, 490, 640, 360, WHITE, seg(u, 0.1, 0.25), u)
        put(a, 60, 105, "1950年の後楽園", 116, WHITE, 1, "l")
        return a
    if j == 1:
        park(a, 490, 830, 1.1)
        put(a, 490, 165, "5球団", 230, MINT, seg(u, 0.03, 0.15))
        for i, name in enumerate(TEAMS):
            q = seg(u, 0.12 + 0.07 * i, 0.22 + 0.07 * i)
            x, y = 130 + 180 * i, 440 + 40 * abs(i - 2) - 14 * abs(math.sin(u * 12 + i))
            if q > 0:
                cap(a, x - 12, y, 0.8 * q + 0.02, (CORAL, MINT, ICE, WHITE, GREEN)[i])
                put(a, x, y + 78, name, 80, WHITE, q)
        fly(a, u, 860, 180, 24)
        return a
    if j == 2:
        n = 8 + 7 * seg(u, 0.2, 0.5)
        for i in range(15):
            x, y = 130 + 180 * (i % 5), 560 + 190 * (i // 5) - 10 * abs(math.sin(u * 14 + i))
            q = 1 if i < 8 else min(1, max(0, n - i))
            if q > 0:
                cap(a, x - 12, y, 0.85 * q + 0.02, GREY if i < 8 else CORAL)
        put(a, 60, 170, f"{int(n)}球団", 230, WHITE if n < 15 else CORAL, 1, "l")
        put(a, 60, 350, "1950年に急に増えた", 92, WHITE, seg(u, 0.35, 0.5), "l")
        return a
    if j == 3:
        number(a, u, 288, "試合", 180, 250, MINT)
        k = 0.3 * seg(u, 0.1, 0.5)
        t = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi * k, 80)
        dot(a, 490, 680, 295, LAND, 0)
        if k > 0.002:
            poly(a, np.vstack([[(490, 680)], np.stack([490 + 295 * np.cos(t), 680 + 295 * np.sin(t)], 1)]), MINT)
        put(a, 620, 590, "後楽園", 84, WHITE, seg(u, 0.3, 0.45))
        put(a, 420, 790, "ほかの球場", 84, GREY)
        put(a, 490, 1022, "全体のおよそ3割", 88, WHITE, seg(u, 0.45, 0.6))
        e = u * 5
        ball(a, 490 + 345 * math.cos(e), 680 + 330 * math.sin(e), 28, u * 12)
        return a
    if j == 4:
        c, scale = np.array([490, 650]), 20.0
        q = seg(u, 0.12, 0.5)
        km = 2.9 + 15.8 * q
        for r_ in (5, 10, 15, 20):
            ring(a, *c, r_ * scale, LAND, 5)
        dot(a, *c, km * scale, mix(CORAL, BG, 0.65), 0)
        ring(a, *c, km * scale, CORAL, 12)
        t = u * 6
        ball(a, *(c + km * scale * np.array([math.cos(t), math.sin(t)])), 28, u * 12)
        dot(a, *c, 18, WHITE)
        put(a, 490, 745, "東京駅", 92)
        put(a, 60, 135, f"{km:.1f}km" if 0 < q < 1 else ("2.9km" if q == 0 else "18.7km"), 160, CORAL, 1, "l")
        put(a, 940, 150, "1952年" if u < 0.3 else "2026年", 60, WHITE, 1, "r")
        return a
    for i in range(5):
        cap(a, 120 + 185 * i - 12, 820 - 34 * abs(math.sin(u * 9 + i * 0.7)), 0.95, (CORAL, MINT, ICE, WHITE, GREEN)[i])
    box(a, 0, 850, 1080, 1080, GREEN)
    ask(a, 490, 440, 420, WHITE, 1, u)
    put(a, 490, 130, "あなたの好きな球団", 100, WHITE)
    put(a, 490, 960, "昔はどこの球場？", 112, WHITE, seg(u, 0.2, 0.35))
    fly(a, u, 760, 420, 32)
    return a
