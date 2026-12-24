"""戦後に無人島になった島の数、四阪島。根拠は projects/_ideas/islands-now-uninhabited/research/findings.md。"""

from kit import *

C_GONE = f"国・県・町の資料と論文、島の一覧から数えた ／ {OSM}"
C_EHIME = "愛媛県生涯学習センター「えひめの記憶」"
S_EHIME = "四阪島の人口と移り変わり　愛媛県生涯学習センター https://www.i-manabi.jp/system/regionals/regionals/ecode:1/5/view/977 と https://www.i-manabi.jp/system/regionals/regionals/ecode:2/33/view/4789"

WORKS = {
    "gone-islands": dict(
        title="人が住んでいたのに戦後に無人島になった島は、日本にいくつある？",
        sub="戦後に無人になった島 ｜ 全国",
        head="いくつの島が？",
        lines=[
            ("戦後に無人島になった島は、日本に、いくつあるでしょうか？", "戦後に無人島に|なった島はいくつ？", SKETCH),
            ("見つけられただけで、78の島です。ほとんどが、西日本にあります。", "見つけただけで|78の島", C_GONE),
            ("遠い島とは限りません。半分あまりは、陸や大きな島のそばです。", "半分あまりは|2キロ以内に陸か島", f"{OSM} から計算"),
            ("小さな島では6割近くが無人になり、大きな島では1割もありません。", "小さな島ほど|無人になった", f"{OSM} から計算 ／ 橋の無い島"),
            ("1968年度、離島で水道が使えた人は、6割ほどでした。", "離島の水道は|まだ6割だった", "久保田（2019）土木計画学の論文"),
            ("では、無人島になった島に、また人が住むことは、あるでしょうか？", "無人島に人が|戻ることはある？", SKETCH),
        ],
        basis=["答え (78、二次資料だけの物が 58)", "答え、県ごと (77 島が中国・四国・九州・沖縄、1 島が東京)", "主張 5 (77 のうち 44 が 2 km 以内)",
               "主張 6 (0.1〜0.3 km2 で 58%、1〜10 km2 で 130 のうち 8)", "主張 4 (1968 年度 59.5%)", "主張 16 (新島などの例がある。概要欄に書く)"],
        note="数は二次資料の島を含む。「見つけられただけで」を外さない。",
        description=f"""1945年の終戦のあとに人が暮らした記録があり、2020年の国勢調査で0人だった自然の島を数えました。見つけられただけで78島です。二次資料だけで確かめた島が58あり、見落としもありうるので、これより多い可能性があります。地図の点は、八重山の2島と、位置を決められなかった1島を除く75島です。国は、離島の法律で指定した島のうち55島が無人になったと、2012年の国会で答えています。

「そば」は、本土か20平方キロ以上の島から2km以内のことで、77島のうち44島です。小さな島は0.1〜0.3平方キロ、大きな島は1〜10平方キロで、橋の無い島だけで比べました。無人になった理由は島ごとに違い、小ささだけでは決まりません。最後の問いの答えは「ある」です。鹿児島市の新島は、2013年に無人になり、2019年に2人が移り住みました。

出典・素材
国の数　衆議院の会議録（2012年3月5日） https://kokkai.ndl.go.jp/txt/118005273X00120120305/36
論文　須山聡（2015） https://komazawa-u.repo.nii.ac.jp/records/2004619 、久保田（2019） http://library.jsce.or.jp/jsce/open/00039/201912_no60/60-06-01.pdf
人口　令和2年国勢調査（総務省統計局）
島の形　{S_OSM}
{S_PREF}""",
    ),
    "shisaka-island": dict(
        title="5217人が暮らした愛媛県の四阪島は、なぜ無人島になった？",
        sub="愛媛県 四阪島 ｜ 製錬所の島",
        head="なぜ無人島に？",
        lines=[
            ("5000人が暮らした愛媛県の四阪島は、なぜ無人島になったのでしょう？", "5000人の四阪島|なぜ無人島に？", OSM),
            ("働く人が、島に住むのをやめて、船で通うようになったからです。", "島に住まずに|船で通うように", f"{C_EHIME} ／ {SKETCH}"),
            ("四阪島は製錬所の島。1917年には、5000人がいました。", "製錬所の島に|5217人", C_EHIME),
            ("1977年に、四阪島は、船で通う島に変わりました。", "1977年に|通う島へ", C_EHIME),
            ("その10年後の1987年には、住む人が、いなくなります。", "1987年からは|住む人が0人", C_EHIME),
            ("働く人が通うだけの島は、みなさんの近くにも、あるでしょうか？", "通うだけの島は|近くにある？", SKETCH),
        ],
        basis=["主張 11", "主張 11 (1977 年 4 月に通勤へ)", "主張 11 (1917 年、5,217 人)", "主張 11", "主張 11 (昭和 62 年以降定住者はいない)", "問いかけ"],
        note="",
        description=f"""四阪島は、愛媛県今治市の沖にある、製錬所の島です。1917年には5,217人が暮らしていました。1977年4月に、働く人は船で通う形に変わり、昭和62年（1987年）からは、住む人がいません。

製錬所の絵は模式図で、実際の建物の形ではありません。

出典・素材
{S_EHIME}
島の形　{S_OSM}
{S_PREF}""",
    ),
}


@lru_cache(1)
def gone():
    return json.loads((HERE / "out/data/islands-now-uninhabited-78.json").read_text())


@lru_cache(1)
def shisaka():
    return [np.array(g) for g in json.loads((HERE / "out/data/islands-now-uninhabited-shisaka.json").read_text())]


def isle(a, x, y, w, h, color=GREEN):
    t = np.linspace(0, math.pi, 60)
    poly(a, np.stack([x - w / 2 * np.cos(t), y - h * np.sin(t) * (1 + 0.12 * np.sin(5 * t))], 1), color)


def chimney(a, x, y, u, s=1.0, smoke=True):
    poly(a, [(x - 34 * s, y), (x + 34 * s, y), (x + 20 * s, y - 330 * s), (x - 20 * s, y - 330 * s)], CORAL)
    if smoke:
        for i in range(4):
            q = (u * 1.5 + i / 4) % 1
            dot(a, x + 130 * q * s, y - (350 + 120 * q) * s, (16 + 36 * q) * s, mix(GREY, BG, q), 0)


def gone_islands(j, u):
    if j == 0:
        a = blank()
        waves(a, 800, u)
        isle(a, 490, 820, 820, 330)
        for i, x in enumerate((250, 370, 490, 610, 730)):
            q = seg(u, 0.1 + 0.12 * i, 0.22 + 0.12 * i)
            house(a, x, 700 + 25 * abs(i - 2), 0.85 * (1 - q) + 0.001)
        waves(a, 800, u)
        put(a, 490, 110, "無人島になった島", 112)
        ask(a, 490, 340, 300, CORAL, seg(u, 0.15, 0.3), u)
        put(a, 490, 960, "いくつ？", 150)
        return a
    if j == 1:
        cam = drift(fit(127.0, 25.8, 140.6, 36.4, (40, 120, 950, 1010)), u, 0.04)
        a = land(cam)
        d = gone()
        q = seg(u, 0, 0.5) * len(d)
        for i, x in enumerate(sorted(d, key=lambda v: v["lon"])):
            if i < q:
                p = xy(cam, (x["lon"], x["lat"]))
                dot(a, *p, 13 + (4 * math.sin(u * 30 + i) if u > 0.5 else 0), CORAL, 3)
        number(a, u, 78, "島", 170, 280, CORAL)
        put(a, 930, 940, "見つけただけで", 92, WHITE, 1, "r")
        note(a, "地図の点は75島", 930, 1025, "r")
        return a
    if j == 2:
        a = blank()
        waves(a, 560, u, WATER, 8, 660)
        poly(a, [(0, 590), (0, 420), (150, 400), (250, 540), (290, 590)], GREY)
        put(a, 60, 340, "陸", 104, WHITE, 1, "l")
        isle(a, 560, 580, 210, 110)
        waves(a, 575, u, WATER, 8, 660)
        arrow(a, (300, 480), (450, 480), CORAL, 14, seg(u, 0.05, 0.3))
        put(a, 660, 390, "2km以内", 130, CORAL, seg(u, 0.1, 0.3))
        put(a, 490, 100, "無人になった島は", 104)
        n = 44 * seg(u, 0.2, 0.5)
        for i in range(77):
            x, y = 70 + 45.5 * (i % 20), 760 + 60 * (i // 20)
            dot(a, x, y, 19 if not (u > 0.5 and i == int(u * 70) % 44) else 24, CORAL if i < n else LAND, 0)
        note(a, "本土か大きな島から。77島のうち44島", 60, 1025)
        return a
    if j == 3:
        a = blank()
        put(a, 490, 90, "無人になった割合", 108)
        q = seg(u, 0.05, 0.45)
        for x, r_, s, t, c, n in ((250, 170, 0.58, "58%", CORAL, "小さな島"), (710, 210, 0.06, "6%", CORAL, "大きな島")):
            pie(a, x, 480, r_, s, c, LAND, q)
            put(a, x, 480 if s > 0.3 else 500, t, 150, WHITE, seg(q, 0.6, 1))
            put(a, x, 790, n, 104)
        waves(a, 940, u, WATER, 9)
        isle(a, 250, 950, 120, 60)
        isle(a, 710, 950, 380, 90)
        waves(a, 946, u, WATER, 7)
        return a
    if j == 4:
        a = blank()
        put(a, 60, 85, "離島の水道", 124, WHITE, 1, "l")
        put(a, 930, 385, "約6割", 190, ICE, seg(u, 0.25, 0.45), "r")
        put(a, 60, 215, "1968年度", 84, GREY, 1, "l")
        n = 6 * seg(u, 0.1, 0.5)
        for i in range(10):
            x, y = 120 + 185 * (i % 5), 640 + 290 * (i // 5)
            house(a, x, y, 0.95, HIGH if i < n else LAND, ICE if i < n else EDGE)
            if i < n:
                k = (u * 3 + i * 0.17) % 1
                dot(a, x, y + 20 + 60 * k, 13 * (1 - 0.5 * k), ICE, 0)
        note(a, "1軒 = 離島の人の1割", 60, 1025)
        return a
    a = blank()
    waves(a, 830, u)
    isle(a, 720, 850, 480, 260)
    waves(a, 840, u)
    x = 180 + 260 * seg(u, 0, 0.9)
    ship(a, x, 830, 1.1)
    person(a, x - 5, 700, 0.6, MINT)
    put(a, 490, 130, "人は戻る？", 170)
    ask(a, 720, 440, 320, CORAL, seg(u, 0.1, 0.25), u)
    put(a, 490, 970, "無人島", 120)
    return a


def smelter(a, u, y=760, smoke=True):
    isle(a, 490, y + 40, 940, 230, GREEN)
    chimney(a, 640, y - 90, u, 1.0, smoke)
    box(a, 520, y - 150, 860, y - 20, GREY)
    for i in range(5):
        box(a, 545 + 62 * i, y - 115, 580 + 62 * i, y - 65, BG)


def shisaka_island(j, u):
    if j == 0:
        cam = drift(fit(133.1765, 34.1005, 133.1935, 34.1145, (40, 330, 940, 1060)), u, 0.06)
        a = blank()
        a[:] = mix(WATER, BG, 0.45)
        for g in shisaka():
            poly(a, xy(cam, g), mix(MINT, LAND, 0.0) if len(g) == 193 else LAND)
        q = xy(cam, (133.185, 34.107))
        put(a, 490, 110, "愛媛県の四阪島", 124)
        put(a, 490, 290, "5217人", 200, WHITE)
        ask(a, q[0], q[1] - 20, 380, CORAL, seg(u, 0.15, 0.3), u)
        return a
    a = blank()
    if j == 1:
        waves(a, 790, u)
        poly(a, [(0, 830), (0, 560), (120, 540), (250, 800), (260, 830)], LAND)
        isle(a, 790, 830, 440, 170)
        chimney(a, 850, 700, u, 0.8)
        for i, x in enumerate((95,)):
            house(a, x, 560, 1.0)
        waves(a, 800, u)
        t = (u * 1.5) % 2
        f = t if t < 1 else 2 - t
        ship(a, 320 + 230 * f, 790, 0.9)
        put(a, 490, 120, "住む島", 170, GREY, 1 - seg(u, 0.2, 0.35))
        put(a, 490, 120, "船で通う島", 170, MINT, seg(u, 0.35, 0.5))
        put(a, 110, 930, "家", 110)
        put(a, 790, 930, "職場", 110)
        return a
    if j == 2:
        waves(a, 780, u)
        smelter(a, u, 760)
        waves(a, 790, u)
        for i, (x, y) in enumerate(((110, 770), (200, 735), (290, 765), (380, 720), (450, 770))):
            house(a, x, y, 0.7)
        number(a, u, 5217, "人", 235, 220, MINT)
        for i in range(12):
            person(a, 65 + 78 * i, 985 - 8 * abs(math.sin(u * 14 + i)), 0.72, MINT if i / 12 < u * 2 else LAND)
        put(a, 60, 70, "1917年", 104, WHITE, 1, "l")
        return a
    if j == 3:
        put(a, 490, 150, "1977年", 220)
        for i, (t, c) in enumerate((("住む島", GREY), ("通う島", MINT))):
            x = 250 + 480 * i
            q = 1 if i == 0 else seg(u, 0.3, 0.5)
            isle(a, x, 640, 380, 170, mix(GREEN, BG, 0.55) if i == 0 and u > 0.4 else GREEN)
            put(a, x, 860, t, 124, c, q)
        house(a, 190, 500, 0.8)
        house(a, 310, 510, 0.8)
        waves(a, 630, u, WATER, 8, 750)
        arrow(a, (430, 860), (540, 860), WHITE, 16, seg(u, 0.2, 0.4))
        f = seg(u, 0.3, 1)
        ship(a, 940 - 230 * f, 660, 0.7)
        chimney(a, 780, 500, u, 0.5)
        return a
    if j == 4:
        q = seg(u, 0.05, 0.5)
        put(a, 60, 100, "住む人の数", 108, WHITE, 1, "l")
        rows = [("1917年", 5217, "5217人", GREY), ("1987年", 0, "0人", CORAL)]
        for i, (n, v, t, c) in enumerate(rows):
            x = 250 + 460 * i
            h = 560 * v / 5217
            k = 1 if i == 0 else seg(q, 0.5, 1)
            box(a, x - 130, 880 - h, x + 130, 880, c)
            put(a, x, 960, n, 100, WHITE, 1)
            put(a, x, 880 - h - (80 if i == 0 else 130), t, 140 if i == 0 else 200, c, k)
        dot(a, 60 + 860 * u, 1035, 13, CORAL, 0)
        box(a, 40, 880, 940, 888, GREY)
        return a
    waves(a, 820, u)
    isle(a, 760, 850, 420, 190)
    chimney(a, 800, 720, u, 0.7)
    waves(a, 830, u)
    t = (u * 1.4) % 1
    ship(a, 160 + 330 * t, 815, 1.0)
    put(a, 60, 120, "通うだけの島", 136, WHITE, 1, "l")
    ask(a, 330, 430, 330, MINT, 1, u)
    put(a, 490, 960, "あなたの近くに？", 108)
    return a
