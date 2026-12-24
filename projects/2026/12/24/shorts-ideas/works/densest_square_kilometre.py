"""人が密集した1キロ四方、軍艦島、昼の東京駅。根拠は projects/_ideas/densest-square-kilometre/research/findings.md。"""

from kit import *

C_MESH = "令和2年国勢調査のメッシュから計算"
C_LAND = "県の形：国勢調査の境界データ"
C_FLOW = "国土交通省「全国の人流オープンデータ」2019年"
S_MESH = "人口　国勢調査 地域メッシュ統計（総務省統計局、e-Stat）を加工 https://www.e-stat.go.jp/gis"
S_FLOW = "昼の人数　国土交通省「全国の人流オープンデータ」https://www.geospatial.jp/ckan/dataset/mlit-1km-fromto"

WORKS = {
    "densest-km": dict(
        title="日本でいちばん人が密集した1キロ四方には、何人住んでいる？",
        sub="全国の1km四方 ｜ 国勢調査で測る",
        head="1km四方に何人？",
        lines=[
            ("日本一、人が密集した1キロ四方。何人が住んでいるでしょうか？", "いちばん密集した|1km四方に何人？", "模式図"),
            ("東京の、勝どきと晴海のあたり。3万7789人です。", "勝どき・晴海・月島|3万7789人", C_MESH + "（2020年） ／ " + C_LAND),
            ("このあたりの1キロ四方に住む人は、25年で3倍に増えました。", "25年の間に|3倍に増えた", "国勢調査のメッシュから計算（500mずつ動かす枠）"),
            ("2位は西葛西。タワーマンションは少ないのに、差はおよそ600人。", "2位の西葛西は|600人の差", C_MESH + "（2020年）"),
            ("ただし、枠を動かさない決まりで数えると、1位は、大森です。", "枠の決め方で|1位は大森に", C_MESH + " ／ " + C_LAND),
            ("あなたの家のまわり、1キロ四方には、何人が住んでいるでしょうか？", "あなたの家は|1km四方に何人？", "模式図"),
        ],
        basis=["前提", "1節 250mずつ動かすと37,789人 / 親の点検", "4節 1995年11,384人、2020年35,022人 (500mずつ動かす枠)", "1節 37,165人、3節 15階以上7%", "1節 動かさない1位は大森 32,706人", "(問いだけ)"],
        note="答えは枠の動かし方で変わる。1行目の画に「250mずつ動かして探した」と出し、4行目で言っている。37,789人は昔の測地系 (JGD2000) の升の表 (T001102)。新しい測地系 (JGD2011) の表 (T001142) では37,794人で、順位は同じ",
        description=f"""2020年の国勢調査で、1km四方の枠を250mずつ動かして、住む人がいちばん多い所を探しました。1位は東京都中央区の勝どき・晴海・月島のあたりで、37,789人です。2位は江戸川区の西葛西のあたりで、37,165人でした。

答えは枠の決め方で変わります。枠を動かさず、国の決めた区切りのまま数えると、1位は大田区と品川区にまたがる大森のあたり（32,706人）です。25年の比べは、500mずつ動かす枠で、1995年の11,384人と2020年の35,022人です。15階以上に住む世帯の割合は、勝どきのあたりが51%、西葛西のあたりが7%です。「1km四方」は緯度と経度で区切るので、東京では約1.05km²です。

出典・素材
{S_MESH}
{S_PREF}""",
    ),
    "gunkanjima-rank": dict(
        title="人が密集した軍艦島は、1キロ四方で数えると日本で何番目？",
        sub="長崎県の軍艦島 ｜ 1km四方で比べる",
        head="日本で何番目？",
        lines=[
            ("人が密集した軍艦島は、1キロ四方で数えると、日本で何番目？", "軍艦島を|1km四方で数えると", "模式図"),
            ("およそ6千番目です。軍艦島は、とても小さい島だからです。", "およそ6千番目|島が小さいから", C_MESH + "（2020年の順位に当てはめた）"),
            ("軍艦島の広さは、1キロ四方の、16分の1しかありません。", "島の広さは|1km四方の1/16", "島の広さ 0.063平方キロ ／ 模式図"),
            ("その小さい島に、いちばん多いころは、5300人が住みました。", "小さい島に|5300人", "長崎県観光連盟 ／ 模式図"),
            ("島の広さだけで比べると、日本一の勝どきの、2倍を超えます。", "島の広さで比べると|勝どきの2倍超", C_MESH + " ／ 長崎県観光連盟"),
            ("あなたの街と軍艦島。1キロ四方なら、どちらが混んでいるでしょうか？", "1km四方なら|あなたの街と軍艦島", "模式図"),
        ],
        basis=["前提", "2節 6,054番目 (5,300人なら6,000番目。メッシュから計算し直した)", "2節 0.063 km²", "2節 約5,300人", "2節 約83,600人/km² と 1節 36,108人/km²", "(問いだけ)"],
        note="最盛期の人数は約5,300人と丸めて言う。原表は未確認",
        description=f"""長崎県の軍艦島（端島）には、いちばん多いころ約5,300人が住んでいました。この人数を1km四方の人数とみなして、2020年の国勢調査の1km四方と比べると、およそ6,000番目です。人が住む1km四方は、全国に約17万7千あります。

島の広さは約0.063km²です。島の広さだけで割ると、1km²あたり約8万4千人になります。2020年にいちばん人が密集した1km四方（東京の勝どき・晴海・月島のあたり）は、1km²あたり約3万6千人でした。島の形の絵は模式図です。

出典・素材
{S_MESH}
軍艦島の人口　長崎県観光連盟 https://at-nagasaki.jp/feature/aonosekai-botsunew""",
    ),
    "tokyo-station-noon": dict(
        title="平日の昼、東京駅のまわり1キロ四方には何人いる？",
        sub="昼の1km四方 ｜ 人の動きのデータ",
        head="東京駅に何人いる？",
        lines=[
            ("平日の昼、東京駅のまわり1キロ四方に、何人いるでしょうか？", "平日の昼の東京駅|1km四方に何人？", C_LAND),
            ("36万9千人です。全国の1キロ四方で、いちばん多い。", "36万9千人|全国でいちばん", C_FLOW + "（平日11〜14時台）"),
            ("夜に、いちばん多くの人が住む勝どきの、およそ10倍です。", "住む人が1位の|勝どきの約10倍", C_FLOW + " ／ 令和2年国勢調査"),
            ("ところが休みの日は、大阪の梅田が、全国で1位になります。", "休みの日の1位は|大阪の梅田", C_FLOW + "（休日11〜14時台） ／ " + C_LAND),
            ("休みの日の東京駅は、平日の半分より少ない、13万人です。", "休日の東京駅は|13万人", C_FLOW),
            ("あなたの街がいちばん混むのは、平日と休日、どちらでしょうか？", "あなたの街は|平日？休日？", "模式図"),
        ],
        basis=["前提", "6節 369,264人", "6節 夜の1位の約10倍", "6節 休日の昼は梅田206,927人が1位", "6節の計算の記録 休日の昼 東京駅 133,931人 (3位)", "(問いだけ)"],
        note="2019年の推計。帯に年を出している",
        description=f"""携帯電話の位置から推計したデータで、2019年の平日の11時から14時台に、1km四方にいた人の数を比べました。東京駅と丸の内のあたりは369,264人で全国1位です。休日の昼は、大阪の梅田のあたりが206,927人で1位、名古屋駅のあたりが146,502人で2位、東京駅のあたりは133,931人で3位でした。

「勝どきの約10倍」は、2020年の国勢調査でいちばん人が多く住む1km四方（37,789人）との比べです。推計した人数と国勢調査では数え方が違うので、目安です。

出典・素材
{S_FLOW}
{S_MESH}
{S_PREF}""",
    ),
}
KACHI, OMORI = (139.77812, 35.65833), (139.73125, 35.5875)


def km(a, cam, c, color=CORAL, w=10, q=1.0, fill=0.0):
    """地図の上の 1km 四方の枠 (緯度30秒、経度45秒)。"""
    p = xy(cam, np.array([(c[0] + sx / 160 * q, c[1] + sy / 240 * q) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]))
    if fill:
        poly(a, p[:4], color, fill)
    line(a, p, color, w)
    return p


def crowd(a, x0, y0, w, h, n, u, color=WHITE, s=0.4, cols=12):
    rows = max(1, math.ceil(n / cols))
    for i in range(int(n)):
        x = x0 + w * (i % cols + 0.5) / cols
        y = y0 + h * (i // cols + 1) / rows
        person(a, x, y - 5 * abs(math.sin(u * 14 + i * 1.7)), s, color)


def densest_km(j, u):
    if j == 0:
        a = blank()
        box(a, 110, 250, 870, 1010, LAND)
        q = seg(u, 0.0, 0.7)
        crowd(a, 120, 330, 740, 670, 40 + 80 * q, u, HIGH, 0.52, 12)
        line(a, [(110, 250), (870, 250), (870, 1010), (110, 1010), (110, 250)], CORAL, 14)
        put(a, 490, 120, "1km四方に", 150, WHITE)
        put(a, 490, 630, "何人？", 260, MINT, seg(u, 0.15, 0.3))
        return a
    if j == 1:
        wide, near = fit(139.62, 35.54, 139.94, 35.80, (0, 0, 980, 1080)), fit(139.742, 35.63, 139.814, 35.688, (0, 0, 980, 1080))
        cam = drift(move(wide, near, seg(u, 0.0, 0.35)), u, 0.05)
        a = land(cam)
        for p, n in (("東京都", "中央区"), ("東京都", "江東区"), ("東京都", "港区")):
            city(a, cam, p, n, mix(LAND, WHITE, 0.12), 1, EDGE)
        km(a, cam, KACHI, CORAL, 12, 1, 0.35)
        x, y = xy(cam, KACHI)
        for i in range(5):
            building(a, x - 170 + 85 * i, y + 60, 62, (170, 260, 210, 290, 180)[i] * seg(u, 0.3, 0.5) + 2, GREY, HIGH if int(u * 11 + i) % 4 else MINT)
        put(a, 490, 110, f"{37789 * seg(u, 0.1, 0.48):,.0f}人", 210, MINT)
        put(a, 490, 900, "勝どきのあたり", 120, WHITE)
        note(a, "枠を250mずつ動かして探した（2020年）", 60, 1026)
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.1, 0.48)
        put(a, 60, 120, "25年で3倍", 150, WHITE, 1, "l")
        for x, n, t, k in ((250, 38, "1995年", 1), (720, 117, "2020年", q)):
            line(a, [(x - 205, 350), (x + 205, 350), (x + 205, 880), (x - 205, 880), (x - 205, 350)], CORAL, 8)
            m = n if x < 400 else 38 + 79 * q
            for i in range(int(m)):
                xx, yy = x - 185 + 370 * (i % 10 + 0.5) / 10, 868 - 42 * (i // 10)
                dot(a, xx, yy - 4 * abs(math.sin(u * 16 + i)), 15, (MINT if i >= 38 else HIGH), 0)
            put(a, x, 935, t, 92, WHITE)
        put(a, 250, 275, "1万1千", 104, HIGH)
        put(a, 720, 275, "3万5千", 104, MINT, seg(u, 0.4, 0.5))
        note(a, "丸1つが300人", 60, 1030)
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.05, 0.4)
        box(a, 0, 790, 1080, 1080, LAND)
        for i, h in enumerate((450, 530, 400)):
            building(a, 110 + 130 * i, 790, 100, h * q + 2, GREY, HIGH if int(u * 10 + i) % 3 else MINT)
        for i in range(3):
            building(a, 590 + 145 * i, 790, 130, (230, 260, 215)[i] * q + 2, GREY, HIGH if int(u * 10 + i) % 3 else MINT)
        put(a, 240, 860, "勝どき", 100, WHITE)
        put(a, 730, 860, "西葛西", 100, WHITE)
        put(a, 240, 1020, "37,789", 100, MINT)
        put(a, 730, 1020, "37,165", 100, MINT)
        put(a, 490, 120, "差は約600人", 150, CORAL, seg(u, 0.4, 0.5))
        return a
    if j == 4:
        cam = drift(fit(139.64, 35.555, 139.86, 35.73, (0, 0, 980, 1080)), u, 0.05)
        a = land(cam)
        for n in ("大田区", "品川区", "中央区"):
            city(a, cam, "東京都", n, mix(LAND, WHITE, 0.12), 1, EDGE)
        q = seg(u, 0.15, 0.45)
        x0, x1 = xy(cam, (139.6375, 35.55)), xy(cam, (139.6500, 35.5583))
        dx, dy = x1[0] - x0[0], x0[1] - x1[1]
        for i in range(-6, 26):
            line(a, [(x0[0] + dx * i, 0), (x0[0] + dx * i, 1080 * q)], EDGE, 3, halo=False)
            line(a, [(0, x0[1] - dy * i), (1080 * q, x0[1] - dy * i)], EDGE, 3, halo=False)
        km(a, cam, KACHI, GREY if q > 0.5 else CORAL, 10)
        k, o = xy(cam, KACHI), xy(cam, OMORI)
        put(a, k[0], k[1] - 95, "勝どき", 96, GREY if q > 0.5 else WHITE)
        if q > 0.5:
            km(a, cam, OMORI, CORAL, 12, 1, 0.35)
            pulse(a, o, u, CORAL, 85)
            put(a, o[0], o[1] - 140, "大森", 150, WHITE)
        put(a, 60, 105, "枠を動かさない", 112, WHITE, seg(u, 0.05, 0.15), "l")
        return a
    a = blank()
    box(a, 90, 230, 890, 1020, mix(BG, GREEN, 0.6))
    line(a, [(90, 625), (890, 625)], GREY, 44, halo=False)
    line(a, [(490, 230), (490, 1020)], GREY, 44, halo=False)
    for i in range(8):
        x, y = (205, 365, 615, 775)[i % 4], (560, 955)[i // 4]
        if i != 5:
            house(a, x, y, 0.85, HIGH, "#2f8f78" if i % 3 else CORAL)
    house(a, 365, 955, 1.05, HIGH, MINT)
    ring(a, 365, 900, 105 + 7 * math.sin(u * 22), WHITE, 10)
    line(a, [(90, 230), (890, 230), (890, 1020), (90, 1020), (90, 230)], CORAL, 14)
    put(a, 490, 115, "家のまわり1km四方", 98, WHITE)
    put(a, 640, 380, "何人？", 170, WHITE)
    car(a, 130 + 700 * u, 645, 0.6)
    return a


ISLE = np.array([(-60, -150), (-15, -165), (30, -140), (55, -80), (70, 0), (62, 80), (30, 150), (-20, 165), (-50, 120), (-66, 40), (-70, -60)], float)


def isle(a, x, y, s=1.0, u=0.0, lit=True):
    """海に浮かぶ島と、すき間の無い建物 (横から見た絵)。"""
    poly(a, [(x - 330 * s, y), (x + 330 * s, y), (x + 300 * s, y - 60 * s), (x - 300 * s, y - 60 * s)], BROWN)
    for i, h in enumerate((150, 230, 200, 290, 330, 250, 280, 190, 140)):
        building(a, x - 256 * s + 64 * s * i, y - 58 * s, 60 * s, h * s, (GREY, mix(GREY, BG, 0.25))[i % 2], HIGH if (int(u * 9) + i) % 5 and lit else MINT)


def gunkanjima_rank(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 0, 1080, 1080, mix(BG, ICE, 0.3))
        isle(a, 490, 850, 1.35, u)
        waves(a, 835, u)
        put(a, 490, 110, "軍艦島", 180, WHITE)
        put(a, 490, 965, "日本で何番目？", 124, WHITE, seg(u, 0.25, 0.4))
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.05, 0.48)
        put(a, 490, 170, f"約{6000 * q:,.0f}番目", 156, CORAL)
        n = 26
        for i in range(n):
            h = 640 * (0.10 + 0.90 * math.exp(-i / 7))
            x = 50 + 34 * i
            on = i == 21
            box(a, x, 930 - h, x + 26, 930, CORAL if on and q == 1 else GREY if i <= n * q else LAND)
        put(a, 60, 990, "1番 勝どき", 84, WHITE, 1, "l")
        put(a, 930, 990, "軍艦島", 84, CORAL, seg(u, 0.45, 0.55), "r")
        if q == 1:
            arrow(a, (777, 560 + 14 * math.sin(u * 22)), (777, 800 + 14 * math.sin(u * 22)), CORAL, 18)
        note(a, "2020年の順位に当てはめた模式図", x=930, y=300, anchor="r")
        return a
    if j == 2:
        a = blank()
        box(a, 0, 0, 1080, 1080, WATER)
        s = 760 / 1000
        line(a, [(110, 250), (870, 250), (870, 1010), (110, 1010), (110, 250)], WHITE, 12)
        k = seg(u, 0.0, 0.2)
        # 島はおよそ 480m x 160m
        p = ISLE * [s * 160 / 136, s * 480 / 330]
        poly(a, p + [490, 630], HIGH)
        for i in range(14):
            x, y = 490 - 32 + 32 * (i % 3), 480 + 60 * (i // 3)
            box(a, x - 11, y - 20, x + 11, y + 20, GREY)
        for i in range(16):
            f = seg(u, 0.12 + 0.02 * i, 0.16 + 0.02 * i)
            x, y = 110 + 190 * (i % 4), 250 + 190 * (i // 4)
            if f > 0:
                line(a, [(x, y), (x + 190 * f, y)], ICE, 5, halo=False)
                line(a, [(x, y), (x, y + 190 * f)], ICE, 5, halo=False)
        put(a, 490, 120, "1km四方の1/16", 122, WHITE, k)
        put(a, 690, 640, "軍艦島", 92, HIGH)
        ring(a, 490, 630, 215 + 7 * math.sin(u * 22), CORAL, 9)
        note(a, "島の形は模式図", 130, 975)
        return a
    if j == 3:
        a = blank()
        box(a, 0, 0, 1080, 1080, mix(BG, ICE, 0.3))
        q = seg(u, 0.05, 0.48)
        number(a, u, 5300, "人", y=160, size=280, start=0.05, end=0.48)
        isle(a, 490, 860, 1.0, u)
        for i in range(int(53 * q)):
            x, y = 205 + 21.5 * (i % 27), 870 - 32 * (i // 27)
            person(a, x, y - 7 * abs(math.sin(u * 16 + i)), 0.36, (WHITE, MINT, CORAL)[i % 3])
        waves(a, 875, u)
        note(a, "1人が100人", 60, 1020)
        return a
    if j == 4:
        a = blank()
        vbars(a, u, [("勝どき", 36, "3.6万人", HIGH), ("軍艦島", 83.6, "8.4万人", CORAL)], base=850, top=330, size=130, word=110, width=280, start=0.02, end=0.48)
        put(a, 490, 115, "1km²あたりにすると", 92, WHITE)
        if u > 0.5:
            y = 850 - 520 * 36 / 83.6
            for k in (1, 2):
                yy = 850 - (850 - y) * k
                line(a, [(560, yy), (560 + 310 * seg(u, 0.5, 0.75), yy)], WHITE, 9)
            put(a, 715, 700, "2倍超", 116, WHITE, seg(u, 0.7, 0.8))
        note(a, "軍艦島は最盛期、勝どきは2020年", 60, 1026)
        return a
    a = blank()
    for x, t in ((255, "あなたの街"), (725, "軍艦島")):
        line(a, [(x - 205, 380), (x + 205, 380), (x + 205, 790), (x - 205, 790), (x - 205, 380)], CORAL, 10)
        put(a, x, 875, t, 80, WHITE)
    box(a, 525, 385, 925, 785, WATER)
    poly(a, ISLE * [0.42, 0.62] + [725, 585], HIGH)
    box(a, 55, 385, 455, 785, mix(BG, GREEN, 0.6))
    for i in range(9):
        house(a, 120 + 135 * (i % 3), 500 + 130 * (i // 3) - 4 * math.sin(u * 14 + i), 0.55, HIGH, "#2f8f78")
    put(a, 490, 150, "混んでいるのは？", 112, WHITE)
    ask(a, 490, 590, 260, WHITE, 1, u)
    put(a, 490, 985, "1km四方で比べると", 84, MINT, seg(u, 0.1, 0.2))
    return a


def tokyo_station_noon(j, u):
    TKY = (139.76875, 35.67917)
    if j == 0:
        cam = drift(fit(139.70, 35.625, 139.835, 35.735, (0, 0, 980, 1080)), u, 0.06)
        a = land(cam)
        for n in ("千代田区", "中央区", "港区"):
            city(a, cam, "東京都", n, mix(LAND, WHITE, 0.12), 1, EDGE)
        km(a, cam, TKY, CORAL, 13, 1, 0.3)
        x, y = xy(cam, TKY)
        crowd(a, x - 75, y - 60, 150, 120, 18, u, WHITE, 0.33, 6)
        put(a, x, y - 135, "東京駅", 124, WHITE)
        put(a, 490, 110, "平日の昼", 160, WHITE)
        put(a, 490, 930, "1km四方に何人？", 112, MINT, seg(u, 0.25, 0.4))
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.03, 0.48)
        number(a, u, 36.9, "万人", y=165, size=280, form=".1f", start=0.03, end=0.48, unit_size=120)
        line(a, [(60, 330), (920, 330), (920, 1010), (60, 1010), (60, 330)], CORAL, 12)
        n = int(185 * q)
        k = int(u * 40) % 185
        for i in range(n):
            x, y = 88 + 45 * (i % 19), 425 + 63 * (i // 19)
            person(a, x, y - (10 if i == k else 0) - 3 * math.sin(u * 18 + i), 0.42, MINT if i == k else HIGH)
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.05, 0.48)
        put(a, 60, 95, "約10倍", 150, MINT, 1, "l")
        building(a, 190, 900, 90, 60, GREY, HIGH)
        put(a, 190, 945, "夜の勝どき", 72, WHITE)
        put(a, 190, 780, "3.8万", 92, HIGH)
        for i in range(10):
            f = min(max(10 * q - i, 0), 1)
            if f > 0:
                box(a, 500, 900 - 60 * (i + f), 860, 900 - 60 * i - 5, MINT if int(u * 16) % 10 == i else CORAL)
        put(a, 680, 945, "昼の東京駅", 72, WHITE)
        put(a, 930, 238, "36.9万", 110, CORAL, seg(u, 0.4, 0.5), "r")
        note(a, "推計の人数と国勢調査の比べ（目安）", 60, 1030)
        box(a, 100, 840, 280, 895, HIGH)
        line(a, [(40, 902), (940, 902)], GREY, 7, halo=False)
        return a
    if j == 3:
        cam = drift(look("大阪府", area=(280, 60, 940, 1020)), u, 0.05)
        a = land(cam, {"大阪府": mix(LAND, WHITE, 0.14)})
        city(a, cam, "大阪府", "大阪市北区", MINT)
        p = xy(cam, (135.49375, 34.70417))
        pulse(a, p, u, CORAL, 62)
        put(a, 60, 110, "休みの日の1位", 116, WHITE, 1, "l")
        put(a, p[0], p[1] + 125, "梅田", 160, WHITE, seg(u, 0.1, 0.2))
        put(a, 60, 930, f"{20.7 * seg(u, 0.1, 0.48):.1f}万人", 190, MINT, 1, "l")
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.05, 0.45)
        put(a, 60, 110, "東京駅の昼", 130, WHITE, 1, "l")
        for x, v, t, c, k in ((250, 36.9, "平日", GREY, 1), (715, 13.4, "休日", CORAL, q)):
            box(a, x - 170, 900 - 560 * v / 36.9 * k, x + 170, 900, c)
            put(a, x, 980, t, 120, WHITE)
            put(a, x, 900 - 560 - 75 if x < 400 else 825, "37万人" if x < 400 else "13万人", 104, WHITE, 1 if x < 400 else seg(u, 0.4, 0.5))
        line(a, [(40, 902), (940, 902)], GREY, 7, halo=False)
        if u > 0.48:
            line(a, [(430, 620), (430 + 480 * seg(u, 0.48, 0.8), 620)], WHITE, 8)
            put(a, 715, 555, "平日の半分", 88, WHITE, seg(u, 0.55, 0.65))
        return a
    a = blank()
    day = int(u * 4) % 2
    for i, (t, c) in enumerate((("平日", CORAL), ("休日", MINT))):
        x = 60 + 450 * i
        box(a, x, 270, x + 420, 640, HIGH)
        box(a, x, 270, x + 420, 370, c if day == i else GREY)
        put(a, x + 210, 510, t, 160, WHITE)
    crowd(a, 60 + 450 * day, 760, 420, 230, 24, u, (CORAL, MINT)[day], 0.75, 8)
    put(a, 490, 130, "混むのはどっち？", 112, WHITE)
    return a
