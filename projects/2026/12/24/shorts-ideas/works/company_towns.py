"""豊田市の税、宮若市の昼と夜、トヨタの工場の場所。根拠は projects/_ideas/company-towns/research/findings.md。"""

from kit import *

C_TAX = "総務省 市町村別決算状況調（法人の市民税）"
C_POP = "国勢調査（2005年までは宮田町と若宮町の合計）"
C_75 = "トヨタ自動車75年史 ／ 豊田市博物館の案内"
S_CENSUS = "人口　国勢調査（総務省統計局、e-Stat）https://www.e-stat.go.jp/"
S_75 = "工場の場所と土地の値段　トヨタ自動車75年史 https://www.toyota.co.jp/jpn/company/history/75years/text/taking_on_the_automotive_business/chapter2/section4/item2.html\n街の側の動き　豊田市博物館の案内 https://hakubutsukan.city.toyota.aichi.jp/guide/travel/gendai"

WORKS = {
    "toyota-tax": dict(
        title="トヨタの街、豊田市の会社の税は、なぜ2年で15分の1になった？",
        sub="愛知県豊田市 ｜ 市に入る税",
        head="なぜ15分の1に？",
        lines=[
            ("トヨタ市の会社の税は、なぜ、2年で15分の1になったのでしょう？", "豊田市の会社の税|なぜ15分の1に？", C_PREF),
            ("会社が市に納める税は、会社のもうけに合わせて、大きく動くからです。", "会社の税は|もうけで動く", "模式図"),
            ("トヨタ市に入った会社の税は、2007年度に491億円。", "2007年度|491億円", C_TAX),
            ("その会社の税が、2年後には、34億円まで減りました。", "2年後|34億円", C_TAX),
            ("ところが2024年度は548億円。減る前を超えました。", "2024年度|548億円に増えた", C_TAX),
            ("あなたの街の会社の税は、多い年と少ない年で、何倍ちがうでしょうか？", "あなたの街の税は|何倍ちがう？", "模式図"),
        ],
        basis=["5節 491.4億円から33.7億円", "5節 市の税が、会社の利益で大きく動く", "5節 2007年度 491.4億円", "5節 2009年度 33.7億円", "5節 2024年度 548.2億円", "5節 (問いだけ)"],
        note="法人の市民税だけの話。市の税の全部が15分の1になったのではない",
        description=f"""愛知県豊田市に会社が納める税（法人の市民税）は、2007年度の491.4億円から、2009年度は33.7億円になりました。2024年度は548.2億円です。

市の税には、ほかに住む人の市民税や固定資産税があり、市の税の全部が15分の1になったのではありません。市の貯金や国からの交付税が動きを和らげるので、市のサービスがそのまま揺れるわけでもありません。途中で税率も変わっているため、動きの全部が会社の利益のせいとは言えません。

出典・素材
市の税　総務省「市町村別決算状況調」https://www.soumu.go.jp/iken/zaisei/
{S_PREF}""",
    ),
    "factory-day-night": dict(
        title="トヨタの工場が来た福岡県宮若市、住む人は何人変わった？",
        sub="福岡県宮若市 ｜ 昼と夜の人口",
        head="住む人は増えた？",
        lines=[
            ("トヨタの工場が来た、福岡県宮若市。住む人は、何人変わった？", "トヨタの工場が来た|住む人は増えた？", C_PREF),
            ("住む人は増えず、35年で、8600人ほど減りました。", "住む人は|増えていない", C_POP),
            ("ところが、昼に宮若市にいる人は、30年で、5千人も増えました。", "昼にいる人は|5千人増えた", C_POP),
            ("宮若市の外に住んで、宮若市へ働きに来る人が、増えたのです。", "市の外から|働きに来る", "国勢調査の昼と夜の人口から ／ 模式図"),
            ("夜の宮若市を100人とすると、昼は、133人になります。", "夜100人なら|昼は133人", "令和2年国勢調査"),
            ("あなたの街は、昼と夜、どちらのほうが、人が多いでしょうか？", "あなたの街は|昼と夜どちら？", "模式図"),
        ],
        basis=["1節 1992年12月に操業", "4節 1990年32,669人から2025年24,070人 (差8,599人)", "4節 / population.csv 1990年30,042人から2020年35,101人 (差5,059人)", "4節 昼夜の比 1990年92.0から2020年133.5。竜王町の町長の説明", "4節 133.5 (原数値)", "4節 (問いだけ)"],
        note="住む人が増えなかった理由は、市の資料で確かめていないので言っていない",
        description=f"""福岡県宮若市では、1992年12月にトヨタ自動車九州の工場が動き始めました。住む人は1990年の32,669人から、2025年は24,070人になりました。一方、昼にいる人は、1990年の30,042人から2020年は35,101人に増えています。

人口は国勢調査の数です。宮若市は2006年に宮田町と若宮町が一緒になってできたので、それより前は2つの町の合計です。昼の人数がいちばん多かったのは、2010年の36,384人です。昼と夜の比は、年齢などが分からない人を補わない値です。工場が無かったら人口がどうなっていたかは、この数字からは分かりません。

出典・素材
{S_CENSUS}
宮若市人口ビジョン https://www.city.miyawaka.lg.jp/kiji003445641/3_445641_16670_up_o8ur50e1.pdf
{S_PREF}""",
    ),
    "why-toyota-city": dict(
        title="トヨタの工場は、なぜ愛知県の豊田市にできた？",
        sub="愛知県豊田市 ｜ 昭和のはじめ",
        head="なぜここに工場？",
        lines=[
            ("トヨタの自動車工場は、なぜ、愛知県のトヨタ市にできたのでしょうか？", "トヨタの工場|なぜ豊田市に？", C_PREF),
            ("安くて広い原っぱに、鉄道と水と電気が、そろっていたからです。", "広い原っぱに|鉄道と水と電気", C_75 + " ／ 模式図"),
            ("工場の土地の値段は、平均すると、ひと坪30銭でした。", "土地の値段|1坪30銭", "トヨタ自動車75年史"),
            ("まゆの値下がりに困っていた街も、工場を呼ぶ委員会を作りました。", "街の側も|工場を呼んだ", C_75),
            ("街の名前は、ころも。トヨタ市になったのは、1959年です。", "昔の名は挙母|1959年に豊田市", "豊田市「とよたの記録」"),
            ("大阪府の池田市にも、会社の名前の町があります。何という町でしょうか？", "大阪府池田市の|会社の名前の町は？", C_PREF),
        ],
        basis=["6節 豊田市", "6節 安くて広い原野、三河鉄道、地下水、割安な電力", "trivia 4章 平均で1坪30銭 (75年史)", "6節 1934年の誘致委員会、繭の値下がり", "9節 1959年1月に豊田市", "9節 池田市ダイハツ町"],
        note="5行目の答えはダイハツ町 (概要欄に書いた)",
        description=f"""トヨタの自動車工場が、昔の挙母（ころも）町にできた理由です。安くて広い原野（論地ヶ原）があり、三河鉄道、地下水と固い地盤、矢作川の水力による割安な電力がそろっていました。1934年には、町議会が工場の誘致委員会を作りました。挙母市は1959年1月に豊田市になります。

工場がある場所の絵は模式図です。最後の問いの答えは、大阪府池田市のダイハツ町です。

出典・素材
{S_75}
市の名前　豊田市「とよたの記録」https://www.city.toyota.aichi.jp/shisei/profile/1041786.html
{S_PREF}""",
    ),
}


def plant(a, x, y, s=1.0, color=GREY, u=0.0):
    """のこぎり屋根の工場。x は真ん中、y は足もと。"""
    box(a, x - 200 * s, y - 120 * s, x + 200 * s, y, color)
    for i in range(4):
        q = x - 200 * s + 100 * s * i
        poly(a, [(q, y - 118 * s), (q, y - 190 * s), (q + 100 * s, y - 118 * s)], mix(color, WHITE, 0.3))
        box(a, q + 22 * s, y - 85 * s, q + 78 * s, y - 40 * s, BG)
    box(a, x + 130 * s, y - 300 * s, x + 170 * s, y - 118 * s, color)
    for i in range(3):
        f = (u * 1.6 + i / 3) % 1
        dot(a, x + 150 * s + 70 * f * s, y - 320 * s - 130 * f * s, (18 + 26 * f) * s, mix(GREY, WHITE, 0.6 * (1 - f)), 0)


def coins(a, n, q=1.0):
    """1 枚 10 億円の硬貨。n 枚 (小数は欠けた 1 枚) を 10 列で並べる。"""
    for i in range(55):
        x, y = 95 + 88 * (i % 10), 360 + 98 * (i // 10)
        k = min(max(n - i, 0), 1)
        ring(a, x, y, 34, EDGE, 3)
        if k > 0:
            pie(a, x, y, 38, k, MINT, LAND)
            ring(a, x, y, 24, BG, 5)


def toyota_tax(j, u):
    if j == 0:
        cam = drift(look("愛知県", area=(80, 260, 900, 990)), u, 0.06)
        a = land(cam)
        city(a, cam, "愛知県", "豊田市", MINT)
        put(a, 490, 115, "会社の税が 1/15", 116, CORAL, seg(u, 0.4, 0.5))
        x, y = xy(cam, (137.32, 35.18))
        put(a, x, y - 95, "豊田市", 116, WHITE)
        car(a, x - 60 + 120 * u, y + 110, 1.25)
        return a
    if j == 1:
        a = blank()
        v = 0.55 + 0.4 * math.cos(u * 12.6)
        plant(a, 300, 900, 1.05, GREY, u)
        put(a, 300, 990, "会社", 92)
        for x, k, c, name in ((640, 1, WHITE, "もうけ"), (850, 0.75, MINT, "税")):
            box(a, x - 75, 900 - 620 * v * k, x + 75, 900, c)
            put(a, x, 990, name, 84, c)
        line(a, [(540, 900), (950, 900)], GREY, 7, halo=False)
        put(a, 60, 120, "いっしょに動く", 116, WHITE, 1, "l")
        note(a, x=60, y=230)
        return a
    if j in (2, 3):
        a = blank()
        q = seg(u, 0.02, 0.45)
        v = 491 * q if j == 2 else 491 + (34 - 491) * q
        coins(a, v / 10)
        put(a, 60, 120, f"{v:.0f}億円", 190, MINT if j == 2 else CORAL, 1, "l")
        put(a, 930, 965, "2007年度" if j == 2 else "2009年度", 110, WHITE, 1, "r")
        note(a, "丸1つが10億円", 60, 965)
        k = int(u * 55) % (49 if j == 2 else 4)
        if q == 1:
            ring(a, 95 + 88 * (k % 10), 360 + 98 * (k // 10), 42, WHITE, 6)
        return a
    if j == 4:
        a = blank()
        vbars(a, u, [("2007年度", 491, "491", GREY), ("2009年度", 34, "34", CORAL), ("2024年度", 548, "548", MINT)], size=140, word=60, top=360, end=0.5)
        put(a, 60, 110, "会社の税（億円）", 92, WHITE, 1, "l")
        if u > 0.5:
            y = 880 - 520 * 491 / 548
            line(a, [(190, y), (190 + 600 * seg(u, 0.5, 0.9), y)], WHITE, 8)
        return a
    a = blank()
    h = [0.5 + 0.42 * math.sin(i * 1.7 + u * 7) for i in range(8)]
    for i, v in enumerate(h):
        box(a, 60 + 112 * i, 960 - 480 * v, 145 + 112 * i, 960, mix(CORAL, MINT, v))
    line(a, [(40, 960), (950, 960)], GREY, 7, halo=False)
    put(a, 60, 130, "いちばん多い年は", 92, WHITE, 1, "l")
    put(a, 60, 300, "何倍？", 200, WHITE, 1, "l")
    note(a)
    return a


def sky(u_, night):
    """昼か夜の空と、太陽か月。"""
    a = blank()
    box(a, 0, 0, 1080, 1080, BG if night else mix(BG, ICE, 0.42))
    dot(a, 830, 170 + 14 * math.sin(u_ * 9), 75, HIGH if night else CORAL, 0)
    if night:
        dot(a, 800, 150 + 14 * math.sin(u_ * 9), 66, BG, 0)
    box(a, 0, 900, 1080, 1080, LAND)
    return a


def factory_day_night(j, u):
    if j == 0:
        cam = drift(look("福岡県", area=(70, 230, 900, 1010)), u, 0.06)
        a = land(cam)
        city(a, cam, "福岡県", "宮若市", MINT)
        x, y = xy(cam, (130.62, 33.72))
        pulse(a, (x, y), u, WHITE, 95)
        put(a, 490, 110, "福岡県 宮若市", 130, WHITE)
        car(a, 180 + 560 * u, 990, 1.3)
        put(a, 700, 760, "何人変わった？", 116, WHITE, seg(u, 0.4, 0.55))
        return a
    if j == 1:
        a = sky(u, True)
        put(a, 60, 110, "住む人", 130, WHITE, 1, "l")
        n = 32669 + (24070 - 32669) * seg(u, 0.1, 0.5)
        put(a, 60, 270, f"{n:,.0f}人", 190, CORAL if u > 0.1 else WHITE, 1, "l")
        put(a, 60, 470, "1990年" if u < 0.5 else "2025年", 100, WHITE, 1, "l")
        for i in range(11):
            on = i < n / 3000
            house(a, 95 + 155 * (i % 6), 720 + 190 * (i // 6), 0.85, HIGH if on else LAND, CORAL if on else EDGE)
            if on and (int(u * 12) + i) % 4 == 0:
                box(a, 95 + 155 * (i % 6) + 20, 720 + 190 * (i // 6) - 55, 95 + 155 * (i % 6) + 42, 720 + 190 * (i // 6) - 33, MINT)
        note(a, "家1つが3,000人", 60, 1015)
        return a
    if j == 2:
        a = sky(u, False)
        put(a, 60, 110, "昼にいる人", 130, WHITE, 1, "l")
        n = 30042 + (35101 - 30042) * seg(u, 0.1, 0.5)
        put(a, 60, 270, f"{n:,.0f}人", 190, MINT, 1, "l")
        put(a, 60, 470, "1990年" if u < 0.5 else "2020年", 100, WHITE, 1, "l")
        for i in range(12):
            q = min(max(n / 3000 - i, 0), 1)
            if q > 0:
                person(a, 95 + 155 * (i % 6), 720 + 190 * (i // 6) - 8 * abs(math.sin(u * 14 + i)), 1.05 * q, MINT if i >= 10 else WHITE)
        note(a, "1人が3,000人", 60, 1015)
        return a
    if j == 3:
        a = sky(u, False)
        box(a, 520, 340, 1080, 1080, mix(LAND, MINT, 0.3))
        plant(a, 745, 760, 0.95, GREY, u)
        put(a, 745, 415, "宮若市", 116, WHITE)
        for x in (120, 290):
            house(a, x, 640, 1.0)
        put(a, 205, 415, "市の外", 100, WHITE)
        for i in range(6):
            f = (u * 0.9 + i / 6) % 1
            car(a, 60 + 820 * f, 880 + 105 * (i % 2), 1.0, (CORAL, ICE, HIGH)[i % 3])
        arrow(a, (330, 240), (700, 240), WHITE, 22, seg(u, 0.05, 0.4))
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.05, 0.45)
        for x, n, name, c in ((240, 100, "夜", ICE), (710, 133, "昼", MINT)):
            put(a, x, 105, name, 116, c)
            m = n * (1 if x < 400 else q)
            for i in range(140):
                if i < m:
                    d = 5 * math.sin(u * 20 + i)
                    dot(a, x - 180 + 40 * (i % 10), 850 - 45 * (i // 10) + d * 0.6, 16, c if i < 100 else CORAL, 0)
            put(a, x, 955, f"{m:.0f}人", 150, c)
        return a
    a = sky(u, int(u * 4) % 2 == 1)
    for i, h in enumerate((300, 430, 240, 380, 330)):
        building(a, 130 + 180 * i, 900, 140, h, mix(GREY, BG, 0.35), HIGH if int(u * 4) % 2 else ICE)
    put(a, 60, 160, "夜？" if int(u * 4) % 2 else "昼？", 240, WHITE, 1, "l")
    put(a, 490, 985, "人が多いのは", 100, WHITE)
    return a


def why_toyota_city(j, u):
    if j == 0:
        cam = drift(look("愛知県", area=(60, 230, 900, 980)), u, 0.06)
        a = land(cam)
        city(a, cam, "愛知県", "豊田市", MINT)
        x, y = xy(cam, (137.30, 35.13))
        plant(a, x, y + 40, 0.85, HIGH, u)
        put(a, x, y + 120, "豊田市", 116, WHITE)
        put(a, 490, 110, "トヨタの工場", 130, WHITE)
        ask(a, 130, 830, 260, WHITE, seg(u, 0.3, 0.45), u)
        return a
    if j == 1:
        a = blank()
        box(a, 0, 620, 1080, 1080, mix(GREEN, BG, 0.35))
        for i in range(24):
            x, y = (i * 173) % 1000 + 20, 660 + (i * 97) % 380
            line(a, [(x, y), (x + 6 * math.sin(u * 16 + i), y - 28)], GREEN, 7, halo=False)
        put(a, 490, 110, "そろっていた物", 116)
        things = (("鉄道", 175, ICE), ("水", 490, ICE), ("電気", 800, ICE))
        for i, (t, x, c) in enumerate(things):
            q = seg(u, 0.12 + 0.13 * i, 0.22 + 0.13 * i)
            if q > 0:
                put(a, x, 470, t, 116, MINT, q)
        if u > 0.12:
            line(a, [(20, 330), (330, 330)], GREY, 14)
            box(a, 60 + 60 * u, 230, 250 + 60 * u, 316, MINT)
            for i in range(3):
                box(a, 80 + 60 * u + 58 * i, 248, 118 + 60 * u + 58 * i, 282, BG)
        if u > 0.25:
            for i in range(3):
                y = 250 + 40 * i
                x = np.linspace(400, 580, 40)
                line(a, np.stack([x, y + 11 * np.sin(x / 18 + u * 22)], 1), ICE, 13, halo=False)
        if u > 0.38:
            poly(a, [(815, 205), (745, 300), (795, 300), (775, 365), (860, 265), (808, 265)], WHITE if int(u * 14) % 2 else MINT)
        put(a, 490, 790, "安くて広い原っぱ", 104, WHITE, seg(u, 0.02, 0.1))
        plant(a, 490, 1040, 0.9 * max(seg(u, 0.6, 0.8), 0.01), HIGH, u) if u > 0.6 else None
        note(a, x=60, y=1015)
        return a
    if j == 2:
        a = blank()
        k = seg(u, -0.1, 0.3)
        box(a, 60, 1000, 920, 1012, LAND)
        k = max(k, 0.25)
        poly(a, [(490 - 330 * k, 720), (490, 720 - 190 * k), (490 + 330 * k, 720), (490, 720 + 190 * k)], GREEN)
        put(a, 490, 720, "1坪", 130, WHITE, k)
        put(a, 490, 960, "畳およそ2枚分", 92, WHITE, seg(u, 0.4, 0.5))
        for i in range(3):
            q = seg(u, 0.35 + 0.08 * i, 0.43 + 0.08 * i)
            if q > 0:
                y = 450 - 60 * (1 - q) + 8 * math.sin(u * 16 + i)
                dot(a, 290 + 200 * i, y, 84, BROWN, 6)
                put(a, 290 + 200 * i, y, "10銭", 64, WHITE)
        put(a, 490, 180, "30銭", 250, MINT, seg(u, 0.1, 0.25))
        return a
    if j == 3:
        a = blank()
        put(a, 60, 110, "まゆの値段", 116, WHITE, 1, "l")
        p = [(80, 260), (260, 290), (380, 420), (560, 450), (730, 590)]
        arrow(a, p[0], (max(120, 80 + 650 * seg(u, 0, 0.4)), 260 + 330 * seg(u, 0, 0.4)), CORAL, 20, 1)
        for i in range(4):
            x, y = 620 + 95 * i, 290 + 26 * math.sin(u * 13 + i)
            dot(a, x, y - 26, 32, WHITE, 0)
            dot(a, x, y + 26, 32, WHITE, 0)
            box(a, x - 32, y - 26, x + 32, y + 26, WHITE)
            dot(a, x, y, 25, WHITE, 0)
        q = seg(u, 0.45, 0.6)
        for i in range(5):
            person(a, 120 + 130 * i, 990 - 12 * abs(math.sin(u * 15 + i)) * (u > 0.45), 1.35, MINT if u > 0.45 else GREY)
        put(a, 380, 735, "工場を、この街へ", 100, MINT, q)
        plant(a, 820, 990, 0.7, HIGH, u) if u > 0.6 else None
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.4, 0.55)
        for x in (260, 720):
            box(a, x - 14, 620, x + 14, 1000, BROWN)
        box(a, 90, 260, 890, 640, HIGH)
        box(a, 112, 282, 868, 618, "#2f8f78" if q > 0.5 else BROWN)
        s = abs(1 - 2 * q)
        if s > 0.3:
            put(a, 490, 450, "豊田市" if q > 0.5 else "挙母", 220, WHITE)
        put(a, 490, 135, "1959年に" if q > 0.5 else "はじめの名前", 130, WHITE)
        car(a, -80 + 1100 * u, 1010, 1.5)
        return a
    cam = drift(look("大阪府", area=(180, 120, 800, 1010)), u, 0.06)
    a = land(cam)
    city(a, cam, "大阪府", "池田市", MINT)
    x, y = xy(cam, (135.43, 34.83))
    pulse(a, (x, y), u, WHITE, 60)
    put(a, 60, 110, "大阪府 池田市", 116, WHITE, 1, "l")
    box(a, 330, 700, 930, 900, HIGH)
    put(a, 630, 800, "？？？？町", 116, "#2f8f78", 1 if int(u * 5) % 2 == 0 else 0.75)
    return a
