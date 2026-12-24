"""県庁のある街の駅の順位。根拠は projects/_ideas/capital-station-not-busiest/research/findings.md。"""

import csv

from kit import *

C_S12 = "国土数値情報（駅別乗降客数 2024年度）から計算"
C_MAP = f"{C_S12} ／ 県の形：国勢調査"
S_S12 = "駅の客の数　国土数値情報（駅別乗降客数データ 2024年度、国土交通省）を加工 https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-S12-2024.html"
COUNT = "客の数は、1日に乗る人と降りる人の合計（2024年度）です。同じ名前で300m以内の駅は、会社が違っても1つにまとめました。数え方は会社ごとに違い、会社をまたいで乗り換える人は2回数えられます。"

WORKS = {
    "chiba-fifth": dict(
        title="千葉駅は、千葉県で何番目に客が多い駅？",
        sub="千葉県 ｜ 2024年度の駅の客",
        head="千葉駅は何番目？",
        lines=[
            ("県庁のある街の千葉駅は、千葉県で、何番目に客が多い駅でしょう？", "千葉駅は千葉県で|何番目に多い？", f"県の形：国勢調査 ／ {OSM}"),
            ("千葉駅は5番目です。1番は、船橋市の、西ふなばし駅でした。", "千葉駅は5番目|1番は西船橋駅", C_S12),
            ("西ふなばし駅は、1日64万人で、千葉駅の2.7倍です。", "西船橋は64万人|千葉の約2.7倍", C_S12),
            ("千葉駅より上の4つの駅は、どれも、東京寄りの街にあります。", "上の4つの駅は|東京寄りの街", C_MAP),
            ("でも、人口が1番の街は、千葉市で、船橋市の1.5倍です。", "人口の1番は千葉市|船橋市の1.5倍", "2020年国勢調査（総務省統計局）"),
            ("では、県庁の街の駅が、県で1番でない県は、いくつあるでしょうか？", "県庁の街の駅が|1番でない県は？", "模式図"),
        ],
        basis=["前提", "市と同じ名前の駅は、県で何番か (千葉は 5 番)。S12 の値を会社で足して確かめた。JR だけなら 4 番なので、足した数だと画に書く (capital-not-top と同じ条件)", "答え (西船橋 643,203、千葉 236,596。2.72 倍)", "S12 の値 (西船橋 643,203、柏 379,914、船橋 375,104、松戸 273,339、千葉 236,596)", "街の人口の順位とは顔ぶれが違う (千葉市 974,951、船橋市 642,907)", "問い。もう 1 本で答える"],
        note="2024 年度の値。公開のときに新しい年度のデータが出ていれば、順位を見直す",
        description=f"""千葉駅は、千葉県で5番目に客が多い駅です。1番の西船橋駅は643,203人、2番の柏駅は379,914人、3番の船橋駅は375,104人、4番の松戸駅は273,339人、5番の千葉駅は236,596人でした。千葉市は、県でいちばん人口が多い街です（2020年に974,951人、船橋市は642,907人）。

{COUNT}JRだけで比べると、千葉駅は4番目で、西船橋、船橋、柏の3駅が千葉駅より多くなります。

出典・素材
{S_S12}
人口　2020年国勢調査（総務省統計局）
駅の位置　国土数値情報（鉄道データ 2025年度、国土交通省）を加工
{S_PREF}""",
    ),
    "capital-not-top": dict(
        title="県庁のある街の駅が、県で1番ではない県はいくつある？",
        sub="46の道府県 ｜ 2024年度の駅の客",
        head="1番でない県は？",
        lines=[
            ("県庁のある街の駅なのに、県で1番ではない。そんな県は、いくつある？", "県庁の街の駅が|1番でない県は？", "模式図"),
            ("東京都を除いた46の道府県のうち、6つの県です。", "46の道府県のうち|6つの県", C_S12),
            ("茨城、群馬、千葉、三重、滋賀、山口です。", "茨城・群馬・千葉|三重・滋賀・山口", C_MAP),
            ("群馬では、高崎駅の客が、県庁のある前橋の、3倍をこえます。", "高崎駅の客は|前橋駅の3倍以上", C_S12),
            ("滋賀の大津駅は、県で7番目。1番は、となりの市の草津駅です。", "滋賀の大津駅は|県で7番目", C_S12),
            ("あなたの県で、いちばん客が多い駅は、県庁のある街の駅でしょうか？", "あなたの県の|1番の駅はどこ？", "模式図"),
        ],
        basis=["前提", "答え (6 県)。ranks_2024.csv (会社を足した数) で数え直した。会社ごとに分けても 6 県だが、茨城が福島に替わる", "答え (6 県の名前)", "答え (高崎 67,620、前橋 19,804。3.41 倍)", "市と同じ名前の駅は、県で何番か (大津は 7 番)、答え (草津 59,070)", "問い"],
        note="2024 年度の値。公開のときに新しい年度のデータが出ていれば、県の数を見直す。茨城は数え方で入れ替わる",
        description=f"""県でいちばん客が多い駅が、県庁のある市の外にある県を数えました。茨城、群馬、千葉、三重、滋賀、山口の6県です。1番の駅は、守谷、高崎、西船橋、近鉄四日市、草津、下関でした。

{COUNT}数え方を変えると、会社ごとに分けた場合は茨城県の代わりに福島県が入り、名前が違っても近い駅を足す場合は奈良県が加わります。どの数え方でも入るのは、群馬、千葉、三重、滋賀、山口の5県です。東京都は、23区が1つの市ではないので除きました。

出典・素材
{S_S12}
{S_PREF}""",
    ),
    "two-matsuyama": dict(
        title="愛媛の松山には、なぜ松山駅と松山市駅がある？",
        sub="愛媛県松山市 ｜ 1888年と1927年",
        head="なぜ駅が2つ？",
        lines=[
            ("愛媛の松山には、なぜ、松山駅と松山市駅が、あるのでしょう？", "松山駅と松山市駅|なぜ2つある？", "模式図"),
            ("先に松山を名乗っていた私鉄の駅が、国鉄に、名前をゆずったからです。", "私鉄の駅が|国鉄に名前をゆずる", "伊予鉄の資料"),
            ("私鉄の伊予鉄は、国鉄より39年早く、松山駅を開きました。", "伊予鉄の松山駅は|39年早い", "伊予鉄の資料"),
            ("国鉄の駅ができた年に、伊予鉄の駅は、松山市駅に変わりました。", "1927年|松山市駅に変わる", "伊予鉄の資料"),
            ("客が多いのは松山市駅で、JRの松山駅の1.6倍です。", "客が多いのは|松山市駅", C_S12),
            ("よく似た名前の、2つの駅。あなたの街には、ありますか？", "よく似た名前の駅|あなたの街には？", "模式図"),
        ],
        basis=["駅が街の中心を外れた例 (松山)", "同じ (1927 年に国鉄が届き、伊予鉄は「松山」の名を譲った)", "同じ (1888 年と 1927 年で 39 年)", "同じ", "市の名前の駅が 1 番ではない街 (松山市 17,615、松山 11,056。1.59 倍)", "問い"],
        note="",
        description=f"""愛媛県松山市には、JRの松山駅と、伊予鉄の松山市駅があります。1888年に、伊予鉄が先に「松山」駅を開きました。1927年に国鉄の線路が松山に届くと、伊予鉄は「松山」の名をゆずり、自分の駅を「松山市」に変えました。

2024年度に1日に乗り降りした人は、松山市駅が17,615人、JRの松山駅が11,056人です。松山市駅は、鉄道の客だけで、路面電車の停留場の客は入れていません。数え方は会社ごとに違います。

出典・素材
2つの駅の歴史　伊予鉄 https://www.iyotetsu.co.jp/group/guide/column/?p=shieki
国鉄の松山駅　愛媛県史 https://www.i-manabi.jp/system/regionals/regionals/ecode:2/45/view/5852
{S_S12}""",
    ),
}
SIX = {"茨城県": "守谷", "群馬県": "高崎", "千葉県": "西船橋", "三重県": "近鉄四日市", "滋賀県": "草津", "山口県": "下関"}
FIVE = [("西船橋", 643203), ("柏", 379914), ("船橋", 375104), ("松戸", 273339), ("千葉", 236596)]


@lru_cache(1)
def sta():
    return {k: np.array(v) for k, v in json.loads((HERE / "out/data/capital-station-not-busiest-stations.json").read_text()).items()}


@lru_cache(1)
def six():
    got = [x["pref"] for x in csv.DictReader(open(IDEAS / "capital-station-not-busiest/trial/out/ranks_2024.csv")) if x["outside"] == "True"]
    assert sorted(got) == sorted(SIX)
    return got


def depot(a, x, y, s, name="", color=HIGH, roof=CORAL, size=92):
    """駅の建物。時計が付く。"""
    box(a, x - 170 * s, y - 130 * s, x + 170 * s, y, color)
    box(a, x - 185 * s, y - 152 * s, x + 185 * s, y - 128 * s, roof)
    poly(a, [(x - 62 * s, y - 150 * s), (x + 62 * s, y - 150 * s), (x, y - 225 * s)], roof)
    dot(a, x, y - 172 * s, 17 * s, WHITE, 0)
    for d in (-115, -45, 45, 115):
        box(a, x + d * s - 24 * s, y - 82 * s, x + d * s + 24 * s, y, BG)
    if name:
        put(a, x, y - 285 * s, name, size, WHITE)


def chiba_fifth(j, u):
    if j == 0:
        cam = drift(look("千葉県", area=(170, 210, 830, 1010)), u, 0.05)
        a = land(cam, {"千葉県": mix(GREEN, LAND, 0.4)})
        p = xy(cam, sta()["千葉"])
        pin(a, p, "千葉駅", 0, -95, 130, WHITE, 1, 30)
        pulse(a, p, u)
        put(a, 490, 110, "何番目？", 160, MINT)
        return a
    if j == 1:
        a = blank()
        for i, (n, v) in enumerate(FIVE):
            y = 160 + 190 * i
            q = seg(u, 0.05 * (4 - i), 0.05 * (4 - i) + 0.2)
            c = CORAL if n == "千葉" else MINT if i == 0 else LAND
            box(a, 60, y - 80, 60 + 870 * q, y + 80, c if n == "千葉" else mix(c, BG, 0.35))
            put(a, 90, y, f"{i + 1}", 140, WHITE, q, "l")
            if n in ("千葉", "西船橋"):
                put(a, 250, y, n + "駅", 130, WHITE, q, "l")
        note(a, "同じ名前の駅は、会社が違っても合計", y=40)
        k = 160 + 190 * 4
        train(a, 800 + 25 * math.sin(u * 5), k + 74, 0, 0.6, ICE)
        return a
    if j == 2:
        a = blank()
        vbars(a, u, [("西船橋", 64.3, "64万人", MINT), ("千葉", 23.7, "24万人", CORAL)], top=300, size=140, word=120, width=290, end=0.45)
        put(a, 690, 420, "2.7倍", 170, WHITE, seg(u, 0.45, 0.6))
        put(a, 60, 90, "1日の客", 100, WHITE, 1, "l")
        for k in range(7):
            person(a, 60 + (900 * u + 130 * k) % 880, 878, 0.55, WHITE)
        return a
    if j == 3:
        cam = drift(fit(139.68, 35.55, 140.18, 35.92, (40, 150, 940, 1000)), u, 0.05)
        a = land(cam, {"千葉県": mix(GREEN, LAND, 0.4)})
        off = {"西船橋": (-20, 95), "船橋": (150, -45), "柏": (0, -85), "松戸": (-20, -85), "千葉": (0, 90)}
        for i, (n, v) in enumerate(FIVE):
            q = seg(u, 0.04 + 0.08 * i, 0.12 + 0.08 * i)
            if q:
                p = xy(cam, sta()[n])
                dot(a, *p, 36 * math.sqrt(v / 236596) * q * (1 + 0.05 * math.sin(u * 20 + i)), CORAL if n == "千葉" else MINT)
        for n, _ in FIVE:
            put(a, *(xy(cam, sta()[n]) + np.array(off[n])), n, 88, WHITE, seg(u, 0.05, 0.2))
        put(a, 60, 110, "東京", 120, ICE, 1, "l")
        arrow(a, (230, 230), (110, 230), ICE, 16, seg(u, 0.2, 0.5))
        return a
    if j == 4:
        a = blank()
        put(a, 490, 110, "人口なら千葉市", 124, WHITE)
        hbars(a, u, [("千葉市", 97.5, "97万人", CORAL), ("船橋市", 64.3, "64万人", MINT)], 280, 300, h=130, size=108, word=88, end=0.45)
        for i in range(15):
            q = seg(u, 0.3 + 0.03 * i, 0.4 + 0.03 * i)
            if q:
                house(a, 90 + 57 * i, 990, 0.42 * q, HIGH, CORAL)
        return a
    a = blank()
    for i, x in enumerate((180, 490, 800)):
        s = 0.72 + 0.06 * math.sin(u * 14 - i * 2)
        depot(a, x, 960, s, "", HIGH, (CORAL, MINT, ICE)[i])
        put(a, x, 700, "？", 150, WHITE)
    put(a, 490, 150, "1番でない県は？", 114, WHITE)
    number_at = 380
    put(a, 490, number_at, "いくつ？", 200, MINT, seg(u, 0.15, 0.3))
    return a


def capital_not_top(j, u):
    if j == 0:
        a = blank()
        depot(a, 260, 720, 1.1, "県庁の街", HIGH, CORAL, 88)
        depot(a, 730, 720, 1.25, "別の街", HIGH, MINT, 100)
        for i, (x, n, c) in enumerate(((260, 4, CORAL), (730, 8, MINT))):
            for k in range(n):
                q = seg(u, 0.05 * k, 0.05 * k + 0.1)
                if q:
                    person(a, x - 165 + 110 * (k % 4), 870 + 150 * (k // 4) + 5 * math.sin(u * 20 + k), 0.85 * q, c)
        put(a, 490, 110, "県で1番は、どちら？", 92, WHITE)
        return a
    if j == 1:
        a = blank()
        cells(a, u, 46, 6, CORAL, cols=8, x0=60, y0=430, w=860, end=0.45, round_=False)
        number(a, u, 6, "つの県", 190, 330, CORAL, end=0.45)
        note(a, "同じ名前の駅は、会社が違っても合計", y=390)
        k = int(u * 45.9)
        s = 860 / 8
        ring(a, 60 + s * (k % 8 + 0.5), 430 + s * (k // 8 + 0.5), 62, WHITE, 6)
        return a
    if j == 2:
        cam = drift(fit(130.4, 32.3, 141.4, 38.0, (30, 250, 960, 960)), u, 0.04)
        a = land(cam)
        name = {"茨城県": (75, 5), "群馬県": (-30, -90), "千葉県": (75, 75), "三重県": (30, 120), "滋賀県": (-20, -140), "山口県": (0, -100)}
        t = {"茨城県": 0.02, "群馬県": 0.14, "千葉県": 0.26, "三重県": 0.5, "滋賀県": 0.62, "山口県": 0.74}
        for p in six():
            pref(a, cam, p, CORAL, seg(u, t[p], t[p] + 0.1), WHITE if u > t[p] + 0.05 else None)
        water(a, cam)
        for p in six():
            put(a, *(xy(cam, centre(p)) + np.array(name[p])), p[:-1], 88, WHITE, seg(u, t[p], t[p] + 0.1))
        number(a, u, 6, "県", 140, 230, CORAL, x=250, end=0.5)
        note(a, "同じ名前の駅は、会社が違っても合計")
        return a
    if j == 3:
        a = blank()
        put(a, 490, 110, "群馬県の駅の客", 116, WHITE)
        for i, (n, v, c) in enumerate((("高崎", 67620, MINT), ("前橋", 19804, CORAL))):
            y = 370 + 390 * i
            put(a, 60, y - 110, n, 130, c, 1, "l")
            m = round(v / 3400)
            for k in range(m):
                q = seg(u, 0.02 * k + 0.02, 0.02 * k + 0.1)
                if q:
                    person(a, 90 + 86 * (k % 10), y + 80 + 125 * (k // 10) - 5 * max(0, math.sin(u * 22 - k)), 0.78, c)
        put(a, 930, 260, "6.8万人", 120, WHITE, seg(u, 0.2, 0.35), "r")
        put(a, 930, 650, "2.0万人", 120, WHITE, seg(u, 0.2, 0.35), "r")
        put(a, 490, 975, "3倍以上", 140, WHITE, seg(u, 0.45, 0.6))
        return a
    if j == 4:
        a = blank()
        rows = ("草津", "", "", "", "", "", "大津")
        for i, n in enumerate(rows):
            h = 660 - 78 * i
            q = seg(u, 0.05 * (6 - i), 0.05 * (6 - i) + 0.15)
            x = 60 + 127 * i
            c = MINT if i == 0 else CORAL if i == 6 else LAND
            box(a, x, 900 - h * q, x + 112, 900, c)
            put(a, x + 56, 840, f"{i + 1}", 100, WHITE, q)
            if n:
                put(a, x + 56, 980, n, 92, c, q)
        put(a, 600, 130, "滋賀の大津駅", 104, WHITE)
        put(a, 680, 290, "7番目", 190, CORAL, seg(u, 0.3, 0.45))
        ring(a, 878, 840, 74 + 7 * math.sin(u * 20), WHITE, 7)
        note(a, "棒の高さは順位", x=330, y=1000)
        return a
    a = blank()
    cam = drift(fit(129.2, 31.0, 145.7, 45.6, (150, 60, 960, 960)), u, 0.05)
    a = land(cam)
    ps = list(shapes("prefs"))
    pref(a, cam, ps[int(u * 14) * 11 % 47], MINT)
    put(a, 60, 130, "あなたの県は？", 124, WHITE, 1, "l")
    ask(a, 200, 420, 300, WHITE, 1, u)
    return a


def two_matsuyama(j, u):
    a = blank()
    if j == 0:
        depot(a, 250, 640, 1.15, "松山駅", HIGH, MINT, 120)
        depot(a, 730, 640, 1.15, "松山市駅", HIGH, CORAL, 104)
        ask(a, 490, 880, 300, WHITE, 1, u)
        line(a, [(0, 655), (1080, 655)], GREY, 12, halo=False)
        train(a, 1080 * u, 725, 0, 0.6, ICE)
        return a
    if j == 1:
        depot(a, 240, 900, 1.0, "", HIGH, CORAL)
        depot(a, 740, 900, 1.0, "", HIGH, MINT)
        put(a, 240, 985, "私鉄", 110, CORAL)
        put(a, 740, 985, "国鉄", 110, MINT)
        t = seg(u, 0.2, 0.6)
        x, y = 240 + 500 * t, 540 - 220 * math.sin(math.pi * t)
        box(a, x - 170, y - 85, x + 170, y + 85, WHITE)
        box(a, x - 156, y - 71, x + 156, y + 71, GREEN)
        put(a, x, y, "松山", 130, WHITE)
        put(a, 490, 110, "名前をゆずった", 120, WHITE)
        dot(a, 60 + 870 * u, 1048, 10, WHITE)
        return a
    if j == 2:
        number(a, u, 39, "年早い", 250, 340, CORAL, end=0.45)
        line(a, [(60, 720), (930, 720)], GREY, 10, halo=False)
        line(a, [(150, 720), (150 + 660 * max(0.01, seg(u, 0.02, 0.45)), 720)], CORAL, 18, halo=False)
        dot(a, 150, 720, 28, CORAL)
        put(a, 170, 600, "1888年", 104, WHITE)
        put(a, 170, 840, "伊予鉄", 104, CORAL)
        q = seg(u, 0.4, 0.5)
        if q:
            dot(a, 810, 720, 28 * q, MINT)
        put(a, 800, 600, "1927年", 104, WHITE, q)
        put(a, 800, 840, "国鉄", 104, MINT, q)
        train(a, 120 + 700 * u, 990, 0, 0.8, CORAL)
        return a
    if j == 3:
        put(a, 490, 120, "1927年", 180, WHITE)
        t = seg(u, 0.25, 0.6)
        depot(a, 490, 960, 1.7, "", HIGH, CORAL)
        box(a, 160, 330, 820, 560, WHITE)
        box(a, 176, 346, 804, 544, CORAL)
        # 札が裏返る
        w = abs(math.cos(math.pi * t))
        if t < 0.5:
            put(a, 490, 445, "松山", 170, WHITE, w)
        else:
            put(a, 490, 445, "松山市", 170, WHITE, w)
        line(a, [(0, 972), (1080, 972)], GREY, 12, halo=False)
        train(a, -60 + 1100 * u, 1040, 0, 0.6, ICE)
        return a
    if j == 4:
        vbars(a, u, [("松山市駅", 17615, "17,615", CORAL), ("松山駅", 11056, "11,056", MINT)], top=350, size=130, word=100, width=280, end=0.45)
        put(a, 490, 100, "1日の客（人）", 110, WHITE)
        put(a, 700, 330, "1.6倍", 150, WHITE, seg(u, 0.45, 0.6))
        for k in range(6):
            person(a, 60 + (900 * u + 150 * k) % 880, 878, 0.55, WHITE)
        return a
    for i, n in enumerate(("○○駅", "○○市駅")):
        y = 300 + 300 * i
        q = 0.5 + 0.5 * math.sin(u * 12 + 3 * i)
        box(a, 150, y - 120, 830, y + 120, WHITE)
        box(a, 166, y - 104, 814, y + 104, mix((MINT, CORAL)[i], BG, 0.35 + 0.3 * q))
        put(a, 490, y, n, 160, WHITE)
    ask(a, 490, 890, 260, WHITE, 1, u)
    return a
