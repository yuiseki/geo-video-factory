"""温泉の湯の量、泊まる人の数、くみ上げすぎた温泉。根拠は projects/_ideas/hot-spring-town-ranking/research/findings.md。

1973年度の温泉地別の順位と、草津の増え方は、原本の目視が済んでいないので使っていない。
"""

from kit import *

C_ENV = "環境省「温泉利用状況」"
C_KEN = "県の形：国勢調査の境界データ"
S_ENV1 = "湯の量と宿泊　環境省「都道府県別温泉利用状況」2024年度 https://www.env.go.jp/nature/onsen/pdf/6-7_p_1.pdf"
S_ENV3 = "泊まった人の数　環境省「温泉利用状況経年変化表」https://www.env.go.jp/nature/onsen/pdf/6-7_p_3.pdf"
S_ENV2 = "くみ上げの管理　環境省の手引き https://www.env.go.jp/nature/onsen/pdf/2-5_p_3.pdf"

WORKS = {
    "oita-water-guests": dict(
        title="温泉の湯の量が日本一の大分県、泊まる客の多さは全国で何位？",
        sub="大分県の温泉 ｜ 湯の量と客の数",
        head="客の多さは何位？",
        lines=[
            ("湯の量が日本一の大分県。温泉に泊まる客の多さは、全国何位？", "湯の量が日本一の大分県|客の多さは何位？", C_KEN),
            ("5位です。温泉に泊まる客は、1年に、のべ550万人です。", "客の多さは5位|1年に550万人", C_ENV + "（2024年度） ／ " + C_KEN),
            ("湯の量は、1分に29万リットル。お風呂、1400杯より多い。", "湯の量は1分で|お風呂1400杯超", C_ENV + "（2024年度） ／ 1杯200Lで計算"),
            ("1位は北海道。のべ1358万人が、1年に泊まります。", "客の多さ1位は|北海道", C_ENV + "（2024年度）"),
            ("2位の静岡県は、湯の量では7位。湯と客の順位は、ずれます。", "2位の静岡県は|湯の量では7位", C_ENV + "（2024年度）"),
            ("あなたの都道府県の温泉は、湯の量で、全国何位でしょうか？", "あなたの県の温泉|湯の量は何位？", "模式図"),
        ],
        basis=["7節 大分 1位", "7節 大分 550万人 5位", "7節 293,610 L/分 (200Lで割ると1,468)", "7節 北海道1,358万人", "7節 静岡 宿泊2位1,058万人、湧出7位", "(問いだけ)"],
        note="順位の相関は0.63なので「無関係」とは言っていない",
        description=f"""環境省の2024年度の統計で、温泉の湧出量と、温泉地に泊まった人の数（のべ）を都道府県で比べました。大分県の湧出量は1分あたり293,610Lで1位、泊まった人は約550万人で5位です。泊まった人の1位は北海道の約1,358万人、2位は静岡県の約1,058万人、3位は長野県の約708万人、4位は群馬県の約593万人でした。

湯の量が多い都道府県ほど客も多い、という傾向はあります。ただし上位の順番は、大きくずれています。環境省は、泊まった人の数を参考の数値としています。お風呂は1杯200Lで計算しました。

出典・素材
{S_ENV1}
{S_PREF}""",
    ),
    "showa-guests": dict(
        title="昭和48年と比べて、温泉に泊まる人は何人変わった？",
        sub="全国の温泉地 ｜ 1973年度と2024年度",
        head="何人変わった？",
        lines=[
            ("昭和48年と比べて、温泉に泊まる人は、何人変わった？", "昭和48年と比べて|温泉に泊まる人は？", "模式図"),
            ("減っていません。温泉に泊まる人は、およそ400万人、増えました。", "減っていない|約400万人増えた", C_ENV + "の参考数値（1973年度と2024年度）"),
            ("2024年度に泊まった人は、のべ1億2千5百万人です。", "2024年度は|のべ1億2500万人", C_ENV),
            ("最多は、1992年度。1億4千万人を超えました。", "いちばん多いのは|1992年度", C_ENV),
            ("2020年度は、7千6百万人。そのあと、客が戻りました。", "2020年度に減り|そのあと戻った", C_ENV),
            ("あなたが最後に温泉に泊まったのは、どこの温泉でしょうか？", "あなたが最後に|泊まった温泉は？", "模式図"),
        ],
        basis=["3節 1973年度 121,463,272", "3節 2024年度 125,414,300 (差 3,951,028)", "3節 125,414,300 (人口約1億2400万人)", "3節 1992年度 143,246,266", "3節 2020年度 76,592,711", "(問いだけ)"],
        note="1973年度と2024年度は同じ環境省の経年変化表の同じ項目 (年度延べ宿泊人員)。集め方が途中で変わったかは未確認。全国の合計だけの話。温泉地ごとの増減は言っていない。理由も言っていない",
        description=f"""環境省の統計で、全国の温泉地に泊まった人の数（1年間ののべ）を比べました。昭和48年度（1973年度）は121,463,272人、2024年度は125,414,300人です。いちばん多かったのは1992年度の143,246,266人、2020年度は76,592,711人でした。

全国の合計はほとんど同じでも、温泉地ごとに見ると、増えた所も減った所もあります。環境省は、この数を参考の数値としています。1973年度に泊まった人の数と、2024年度の数の間に、増えたり減ったりした時期があります。

出典・素材
{S_ENV3}""",
    ),
    "wells-137-to-55": dict(
        title="くみ上げすぎて湯が減った温泉は、なぜ持ち直した？",
        sub="ある温泉地の記録 ｜ 湯の水面の深さ",
        head="なぜ持ち直した？",
        lines=[
            ("くみ上げすぎて湯が減った温泉は、なぜ、持ち直したの？", "湯が減った温泉地|なぜ持ち直した？", "模式図"),
            ("井戸の数を、半分より少なく減らして、みんなで湯を分けたからです。", "井戸を減らして|湯を分けあった", "環境省の手引き ／ 模式図"),
            ("この温泉地の湯の水面は、地下20メートルにありました。", "湯の水面は|地下20mだった", "環境省の手引き（1951年ごろ）"),
            ("ところが、くみ上げすぎて、地下200メートルまで、下がります。", "くみ上げすぎて|地下200mまで", "環境省の手引き（1975年ごろ）"),
            ("137の井戸を55ほどに減らすと、3年で、水面が上がりました。", "井戸を137から55に|3年で140m台へ", "環境省の手引き（1978年から1981年）"),
            ("あなたの好きな温泉では、湯を、どこからくみ上げているでしょうか？", "あなたの好きな温泉|湯はどこから？", "模式図"),
        ],
        basis=["前提", "8節 集中管理にして源泉を137から53〜55に", "8節 1951年ごろ地下20m", "8節 1975年ごろ200m", "8節 1978年から集中管理、1981年に140m台へ回復", "(問いだけ)"],
        note="水面は200mから140m台までの回復で、元の20mには戻っていない。手引きは温泉地の名前を伏せている。推測で名前を出さない",
        description=f"""環境省の手引きに載っている、ある温泉地の記録です。湯の水面は、1951年ごろに地下20m、1960年ごろに100m、1975年ごろには200mまで下がりました。1978年から源泉をまとめて管理し、137あった源泉を53から55に減らすと、1981年には140m台まで戻りました。

手引きは温泉地の名前を書いていないので、この動画でも「ある温泉地」としています。絵は模式図です。

出典・素材
{S_ENV2}""",
    ),
}


def steam(a, x, y, u, s=1.0, color=WHITE, n=3):
    for i in range(n):
        q = x + (i - (n - 1) / 2) * 52 * s
        p = [(q + 16 * s * math.sin(t * 0.09 + u * 26 + i), y - t * s) for t in range(0, 120, 8)]
        line(a, p, color, max(3, int(11 * s)), halo=False)


def tub(a, x, y, s=1.0, u=0.0, water=ICE):
    """湯船と湯気。(x, y) は湯船の下の中央。"""
    box(a, x - 150 * s, y - 105 * s, x + 150 * s, y, BROWN)
    box(a, x - 150 * s, y - 118 * s, x + 150 * s, y - 92 * s, water)
    steam(a, x, y - 135 * s, u, s)


def oita_water_guests(j, u):
    if j == 0:
        cam = drift(look("大分県"), u, 0.06)
        a = land(cam, {"大分県": MINT})
        c = xy(cam, centre("大分県"))
        steam(a, c[0], c[1] + 50, u, 1.6)
        put(a, 490, 110, "大分県の温泉", 140, WHITE)
        put(a, 60, 830, "湯の量 1位", 118, MINT, 1, "l")
        put(a, 60, 965, "客の多さ ？位", 118, WHITE, seg(u, 0.2, 0.35), "l")
        return a
    if j == 1:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam, {p: CORAL if p == "大分県" else mix(LAND, WHITE, 0.35) for p in ("北海道", "静岡県", "長野県", "群馬県", "大分県")})
        pulse(a, xy(cam, centre("大分県")), u, WHITE, 60)
        q = seg(u, 0.05, 0.3)
        put(a, 60, 150, "5位", 280, MINT, max(q, 0.05), "l")
        put(a, 930, 940, f"{550 * seg(u, 0.1, 0.48):.0f}万人", 170, WHITE, 1, "r")
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.05, 0.48)
        put(a, 60, 110, "1分で", 120, WHITE, 1, "l")
        put(a, 930, 250, f"{29 * q:.0f}万L", 220, MINT, 1, "r")
        for i in range(140):
            x, y = 66 + 44 * (i % 20) + 6, 450 + 72 * (i // 20)
            on = i < 140 * q
            box(a, x - 17, y - 14, x + 17, y + 16, BROWN if on else LAND)
            if on:
                box(a, x - 17, y - 20, x + 17, y - 10, MINT if int(u * 50) % 20 == i % 20 else ICE)
        put(a, 930, 985, "お風呂1,400杯超", 104, WHITE, 1, "r")
        note(a, "1つが10杯", 60, 385)
        return a
    if j == 3:
        a = blank()
        hbars(a, u, [("北海道", 1358, "1,358万", MINT), ("静岡県", 1058, "1,058万", HIGH), ("長野県", 708, "708万", HIGH), ("群馬県", 593, "593万", HIGH), ("大分県", 550, "550万", CORAL)],
              y0=215, step=175, size=84, h=46, word=84, start=0.02, end=0.48)
        put(a, 490, 95, "泊まる客の多さ", 116, WHITE)
        k = (u * 2) % 1
        dot(a, 60 + 870 * k, 215 + 56 + 23, 17, WHITE)
        return a
    if j == 4:
        a = blank()
        put(a, 285, 110, "湯の量", 104, ICE)
        put(a, 735, 110, "客の数", 104, WHITE)
        for i in range(7):
            y = 235 + 122 * i
            for x in (285, 735):
                dot(a, x, y, 44, LAND, 0)
                put(a, x, y, str(i + 1), 60, GREY)
        for n, l, r, c, t in (("大分", 0, 4, CORAL, 0.02), ("静岡", 6, 1, MINT, 0.2)):
            q = seg(u, t, t + 0.26)
            p, e = np.array([285, 235 + 122 * l]), np.array([735, 235 + 122 * r])
            line(a, [p, p + (e - p) * q], c, 18)
            dot(a, *p, 50, c)
            put(a, 60, p[1], n, 84, c, 1, "l")
            if q == 1:
                dot(a, *e, 50, c)
                put(a, 810, e[1], n, 84, c, 1, "l")
        k = (u * 2.2) % 1
        for l, r in ((0, 4), (6, 1)):
            if u > 0.48:
                dot(a, 285 + 450 * k, 235 + 122 * (l + (r - l) * k), 17, WHITE)
        return a
    cam = drift(JAPAN, u, 0.06)
    a = land(cam)
    for i, p in enumerate(("北海道", "青森県", "長野県", "静岡県", "兵庫県", "愛媛県", "鹿児島県")):
        c = xy(cam, centre(p))
        steam(a, c[0], c[1] + 26, u + i * 0.13, 0.5, MINT if int(u * 12) % 7 == i else WHITE)
    put(a, 60, 120, "あなたの県は", 128, WHITE, 1, "l")
    put(a, 60, 280, "何位？", 200, MINT, seg(u, 0.1, 0.25), "l")
    return a


GUESTS = [("1973", 12146), ("1992", 14325), ("2020", 7659), ("2024", 12541)]


def guests(a, u, show, t, hot, y0=880, top=380):
    """泊まった人の棒 4 本。show 本まで。最後の棒が t の間に伸びる。"""
    for i, (y, v) in enumerate(GUESTS):
        x = 130 + 238 * i
        q = 0 if i > show else seg(u, *t) if i == show else 1
        h = (y0 - top) * v / 14325 * q
        c = hot if i == show else GREY
        if q > 0:
            box(a, x - 92, y0 - h, x + 92, y0, c)
            put(a, x, y0 + 65, y, 84, WHITE if i == show else GREY)
    line(a, [(20, y0 + 3), (960, y0 + 3)], GREY, 6, halo=False)


def showa_guests(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 870, 1080, 1080, LAND)
        for i, h in enumerate((300, 380, 260)):
            building(a, 160 + 330 * i, 870, 230, h, GREY, HIGH if (int(u * 9) + i) % 3 else MINT)
        for i in range(3):
            steam(a, 325 + 330 * i, 850, u + i * 0.2, 0.9)
        for i in range(6):
            x = -50 + 700 * u + 80 * i
            person(a, x, 1010 - 8 * abs(math.sin(u * 36 + i)), 1.1, (WHITE, MINT, CORAL)[i % 3])
        put(a, 490, 120, "昭和48年と比べて", 112, WHITE)
        put(a, 490, 320, "何人変わった？", 130, WHITE, seg(u, 0.15, 0.3))
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.05, 0.48)
        put(a, 490, 150, f"+{400 * q:.0f}万人", 200, MINT)
        for x, t, v, c, k in ((270, "昭和48年度", 12146, GREY, 1), (710, "2024年度", 12541, MINT, q)):
            h = 520 * v / 12541 * k
            box(a, x - 170, 880 - h, x + 170, 880, c)
            put(a, x, 960, t, 80, WHITE)
        if q == 1:
            arrow(a, (710, 580), (710, 420 + 20 * math.sin(u * 24)), WHITE, 18)
        y = 880 - 520 * 12146 / 12541
        line(a, [(100, y), (100 + 780 * seg(u, 0.3, 0.75), y)], CORAL, 9)
        put(a, 270, 640, "1.21億", 104, WHITE)
        put(a, 710, 640, "1.25億", 104, WHITE, seg(u, 0.4, 0.5))
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.03, 0.48)
        put(a, 490, 170, f"{12541 * q / 10000:.2f}億人", 220, MINT)
        for i in range(60):
            x, y = 75 + 91 * (i % 10), 500 + 96 * (i // 10)
            on = i < 60 * q
            person(a, x, y - 7 * abs(math.sin(u * 16 + i * 1.3)), 0.75, (MINT if int(u * 30) % 60 == i else HIGH) if on else LAND)
        put(a, 490, 330, "のべの数", 84, WHITE)
        return a
    if j == 3:
        a = blank()
        guests(a, u, 1, (0.03, 0.45), MINT)
        put(a, 490, 130, f"{14325 / 10000 * seg(u, 0.03, 0.45):.2f}億人", 200, MINT)
        arrow(a, (700, 420 + 14 * math.sin(u * 20)), (490, 420 + 14 * math.sin(u * 20)), CORAL, 18)
        put(a, 715, 420, "最多", 120, CORAL, 1, "l")
        return a
    if j == 4:
        a = blank()
        if u < 0.42:
            guests(a, u, 2, (0.02, 0.3), CORAL)
        else:
            guests(a, u, 3, (0.42, 0.7), MINT)
            put(a, 60, 280, "1.25億人", 130, MINT, seg(u, 0.55, 0.68), "l")
            person(a, 844, 860 - 12 * abs(math.sin(u * 24)), 1.6, WHITE)
        put(a, 60, 110, "7千6百万人", 150, CORAL, seg(u, 0.05, 0.2), "l")
        return a
    a = blank()
    box(a, 0, 0, 1080, 1080, mix(BG, ICE, 0.25))
    poly(a, [(0, 560), (250, 330), (470, 520), (720, 300), (1080, 560)], mix(BG, GREEN, 0.8))
    box(a, 0, 560, 1080, 1080, BROWN)
    poly(a, [(490 + 420 * math.cos(t), 800 + 175 * math.sin(t)) for t in np.linspace(0, 6.28, 40)], ICE)
    for i, c in enumerate((WHITE, MINT, CORAL)):
        x, y = 260 + 230 * i, 770 + 12 * math.sin(u * 14 + i)
        dot(a, x, y, 52, HIGH)
        box(a, x - 40, y - 74, x + 40, y - 46, c)
    for i in range(3):
        steam(a, 260 + 230 * i, 660, u + i * 0.2, 0.9)
    put(a, 490, 120, "最後に泊まった", 128, WHITE)
    put(a, 490, 1000, "どこの温泉？", 120, WHITE, seg(u, 0.05, 0.2))
    return a


def ground_(a, depth, y0=330, k=2.9):
    """地面の断面。depth は湯の水面の深さ (m)。"""
    box(a, 0, y0, 1080, 1080, BROWN)
    y = y0 + k * depth
    box(a, 0, y, 1080, 1080, WATER)
    return y


def wells(a, n, u, y0, y1, color=GREY, x0=60, x1=920):
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(n - 1, 1)
        line(a, [(x, y0 - 46), (x, y1)], color, 9, halo=False)
        box(a, x - 16, y0 - 62, x + 16, y0 - 34, color)
        f = (u * 5 + i * 0.37) % 1
        dot(a, x, y1 - (y1 - y0) * f, 11, ICE, 0)


def wells_137_to_55(j, u):
    if j == 0:
        a = blank()
        y = ground_(a, 175 - 60 * u, 420, 2.9)
        wells(a, 9, u, 420, 1040)
        steam(a, 490, 350, u, 0.8 + 0.4 * u)
        put(a, 490, 110, "湯が減った温泉", 128, WHITE)
        put(a, 490, 620, "なぜ持ち直した？", 112, WHITE, seg(u, 0.15, 0.3))
        for i in range(6):
            line(a, [(40 + 170 * i, y + 26 + 8 * math.sin(u * 20 + i)), (130 + 170 * i, y + 26 + 8 * math.sin(u * 20 + i + 2))], ICE, 6, halo=False)
        return a
    if j == 1:
        a = blank()
        box(a, 0, 480, 1080, 1080, BROWN)
        box(a, 0, 900, 1080, 1080, WATER)
        q = seg(u, 0.15, 0.45)
        n = 15
        for i in range(n):
            x = 50 + 63 * i
            keep = i % 5 in (1, 3)
            c = GREY if keep else mix(GREY, BROWN, q)
            if keep or q < 1:
                line(a, [(x, 440), (x, 960)], c, 11, halo=False)
                box(a, x - 18, 420, x + 18, 450, c)
        if q > 0.5:
            line(a, [(50, 435), (932, 435)], MINT, 16)
            for i in range(4):
                f = (u * 3 + i / 4) % 1
                dot(a, 60 + 860 * f, 435, 13, WHITE, 0)
            for i in range(5):
                house(a, 120 + 185 * i, 418, 0.75, HIGH, "#2f8f78")
        put(a, 490, 130, "井戸を減らす", 145, WHITE)
        put(a, 490, 660, "湯を分けあう", 145, WHITE, seg(u, 0.4, 0.5))
        return a
    if j in (2, 3):
        a = blank()
        d = 20 * seg(u, 0.0, 0.35) if j == 2 else 20 + 180 * seg(u, 0.05, 0.48)
        y0, k = 330, 2.9
        y = ground_(a, d, y0, k)
        wells(a, 5 if j == 2 else 14, u, y0, min(y + 60, 1060))
        for i in range(6):
            line(a, [(30 + 170 * i, y + 30 + 8 * math.sin(u * 20 + i)), (120 + 170 * i, y + 30 + 8 * math.sin(u * 20 + i + 2))], ICE, 6, halo=False)
        put(a, 60, 120, "地下", 100, WHITE, 1, "l")
        put(a, 930, 120, f"{d:.0f}m", 210, MINT if j == 2 else CORAL, 1, "r")
        if j == 2:
            put(a, 490, 720, "湯の水面", 150, WHITE)
            arrow(a, (490, 620 + 14 * math.sin(u * 20)), (490, y + 55 + 14 * math.sin(u * 20)), WHITE, 18)
        else:
            arrow(a, (490, y0 + 60), (490, max(y, y0 + 130)), CORAL, 26)
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.05, 0.48)
        w = seg(u, 0.4, 0.9)
        y = ground_(a, 200 - 55 * w, 430, 2.5)
        n = round(20 - 12 * q)
        wells(a, n, u, 430, 1050)
        put(a, 60, 290, "井戸", 100, WHITE, 1, "l")
        put(a, 490, 115, f"137→{137 - 82 * q:.0f}", 190, MINT)
        arrow(a, (490, 1010), (490, 1010 - 190 * max(w, 0.2)), WHITE, 26)
        put(a, 490, 660, "地下140m台へ", 130, WHITE, seg(u, 0.45, 0.55))
        for i in range(6):
            line(a, [(30 + 170 * i, y + 30 + 8 * math.sin(u * 20 + i)), (120 + 170 * i, y + 30 + 8 * math.sin(u * 20 + i + 2))], ICE, 6, halo=False)
        return a
    a = blank()
    box(a, 0, 560, 1080, 1080, BROWN)
    box(a, 0, 960, 1080, 1080, WATER)
    tub(a, 300, 560, 1.35, u)
    line(a, [(520, 500), (700, 500), (700, 1010)], GREY, 26)
    for i in range(6):
        f = (u * 1.6 + i / 6) % 1
        dot(a, 700, 1000 - 490 * f, 15, ICE, 0)
    put(a, 490, 120, "好きな温泉の湯は", 112, WHITE)
    ask(a, 860, 760, 260, WHITE, 1, u)
    put(a, 340, 760, "どこから？", 120, WHITE, seg(u, 0.05, 0.2))
    return a
