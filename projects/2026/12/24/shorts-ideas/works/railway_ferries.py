"""国の鉄道の連絡船。根拠は projects/_ideas/railway-ferries/research/findings.md。"""

import csv

from kit import *

C_LIST = "鉄道省と国鉄の資料から集計（1年を通して走った航路）"
C_SEN = "鉄道統計年報（1963年度）"
C_GI = "鉄道技術発達史（国鉄）"
S_LIST = """鉄道線路哩程表（日本鉄道史 下篇、1921年）https://dl.ndl.go.jp/pid/960216/1/563
鉄道統計年報 第3編 船舶（1963年度）https://dl.ndl.go.jp/pid/2480956/1/7"""

WORKS = {
    "jr-ferry": dict(
        probe="",
        title="国の鉄道の連絡船が走った航路は16、JRの船が残るのはいくつ？",
        sub="全国の鉄道連絡船 ｜ 1906年から",
        head="残るのはいくつ？",
        lines=[
            ("国の鉄道の連絡船が走った16の航路。JRの船が残るのはいくつ？", "国の鉄道の航路は16|残るのはいくつ？", f"{C_LIST} ／ {C_PREF}"),
            ("1つだけです。広島県の宮島へ渡る船が、JRの船で残りました。", "1つだけ|広島県の宮島の船", f"{C_LIST} ／ 模式図"),
            ("16のうち、橋や海底トンネルに替わった航路は、5つでした。", "橋やトンネルに|替わったのは5つ", C_LIST),
            ("京都府の舞鶴と宮津の船は、列車が走り始める前の日に終わりました。", "舞鶴と宮津の船は|列車の前の日に終わる", f"鉄道省年報（大正13年度） ／ 模式図"),
            ("短い宮島は船で残り、113キロの青函はトンネルになりました。", "短い宮島は船のまま|長い青函はトンネル", C_SEN),
            ("青函連絡船より、1年のお客が多かった連絡船は、どこでしょう？", "1年のお客が青函より|多かった船は？", "模式図"),
        ],
        basis=["数え方 (16) / 確かめ", "何に変わったか (JR の船のまま 1)", "何に変わったか (橋かトンネル 5)", "16 の航路 (舞鶴〜宮津、1924-04-11、翌日に鉄道が開通)", "距離と運賃 (1.8 km と 113.0 km)", "旅客数 (関門。kanmon-ferry で答える)"],
        note="公開の前に、JR の船が宮島だけであることを確かめ直す。",
        description=f"""1906年に始まる国の鉄道（鉄道院、鉄道省、国鉄）とJRが、1年を通して人や貨物を運んだ海の航路を数えました。16あり、2026年の時点でJRグループの船が定期に走るのは、JR西日本宮島フェリーの1つです。

16の行き先は、鉄道のトンネル3、鉄道の橋1、道路の橋1、陸の線路4、短い航路への集約2、別の会社の船2、定期の船が無い2、JRの船1です。季節だけの航路、川の航路、枝の貨物航路は入れていません。この数え方は、動画の制作側で決めました。地図の線は、2つの港をまっすぐ結んだ目安です。

出典・素材
{S_LIST}
鉄道省年報（大正13年度）https://dl.ndl.go.jp/pid/974233/1/67
{S_PREF}""",
    ),
    "kanmon-ferry": dict(
        probe="",
        title="関門海峡の連絡船は、青函連絡船の何倍の人を運んだ？",
        sub="山口県と福岡県 ｜ 関門連絡船",
        head="青函の何倍？",
        lines=[
            ("関門海峡の連絡船は、青函連絡船の何倍の人を運んだでしょう？", "関門の連絡船|青函の何倍の人？", "模式図"),
            ("多い年どうしで1.8倍。1年に880万人です。", "およそ1.8倍|1年に880万人", f"{C_GI} ／ 函館市史"),
            ("下関と門司の間は3.7キロ。船は18分で渡りました。", "下関と門司の間|3.7kmを18分", f"{C_SEN} ／ 模式図"),
            ("海の底に鉄道のトンネルができても、船は、22年も走り続けました。", "トンネルができても|船は22年続いた", f"{C_GI}・鉄道統計年報 ／ 模式図"),
            ("1963年度のお客は40万人。次の年に船は終わりました。", "880万人から40万人|次の年に終わる", f"{C_GI} ／ {C_SEN}"),
            ("113キロの青函の海を、国鉄は貨物の運賃で何キロと数えた？", "青函の海は113km|貨物の運賃では？", C_SEN),
        ],
        basis=["旅客数 (関門 8,799,412 人、青函 498 万人)", "旅客数 (1941 年度と 1973 年度、1.77 倍)", "距離と運賃 / 前と後の時間 (関門 3.7 km、18 分)", "16 の航路 (1942 年のトンネルから 1964-10-31 まで)", "旅客数 (1963 年度 402,830 人)", "距離と運賃 (貨物 300 km。答えは概要欄)"],
        note="",
        description=f"""下関と門司を結んだ関門連絡船は、いちばん多い1941年度に8,799,412人を運びました。青函連絡船のいちばん多い年は、1973年度の498万人です。人数どうしを比べた値で、運んだ距離をかけると、青函のほうがずっと大きくなります。

関門の鉄道トンネルは1942年に開通し、連絡船は1964年10月31日まで走りました。お客が減った理由は、確かめられていません。国鉄は、113kmの青函の海を、貨物の運賃では300kmと数えました（1963年度）。

出典・素材
鉄道技術発達史 https://dl.ndl.go.jp/pid/2423736/1/733
函館市史 https://archives.c.fun.ac.jp/hakodateshishi/tsuusetsu_04/shishi_07-03/shishi_07-03-55.htm
{S_LIST.splitlines()[1]}""",
    ),
}


@lru_cache(1)
def routes():
    rows = csv.DictReader(open(IDEAS / "railway-ferries/trial/routes.tsv"), delimiter="\t")
    return [(x["id"], x["after"], np.array([(float(x["a_lon"]), float(x["a_lat"])), (float(x["b_lon"]), float(x["b_lat"]))])) for x in rows]


def bow(p, k=0.18):
    """2 点を、少しふくらんだ線で結ぶ。"""
    p0, p1 = np.array(p[0], float), np.array(p[1], float)
    d = p1 - p0
    m = (p0 + p1) / 2 + np.array([-d[1], d[0]]) * k
    t = np.linspace(0, 1, 40)[:, None]
    return (1 - t) ** 2 * p0 + 2 * t * (1 - t) * m + t**2 * p1


def ferry(a, x, y, s=1.0, color=WHITE, hull=CORAL):
    """連絡船。"""
    box(a, x - 170 * s, y - 100 * s, x + 130 * s, y - 45 * s, color)
    box(a, x - 130 * s, y - 145 * s, x + 90 * s, y - 100 * s, color)
    for k in (-60, 20):
        box(a, x + (k - 20) * s, y - 200 * s, x + (k + 20) * s, y - 145 * s, hull)
    for k in range(7):
        dot(a, x + (-145 + 42 * k) * s, y - 72 * s, 10 * s, BG, 0)
    poly(a, [(x - 215 * s, y - 48 * s), (x + 235 * s, y - 48 * s), (x + 175 * s, y + 18 * s), (x - 180 * s, y + 18 * s)], hull)


def railcar(a, x, y, s=1.0, color=MINT):
    box(a, x - 170 * s, y - 150 * s, x + 170 * s, y - 24 * s, color)
    box(a, x - 158 * s, y - 166 * s, x + 158 * s, y - 148 * s, GREY)
    box(a, x - 170 * s, y - 62 * s, x + 170 * s, y - 44 * s, WHITE)
    for k in range(5):
        box(a, x + (-146 + 62 * k) * s, y - 128 * s, x + (-102 + 62 * k) * s, y - 80 * s, BG)
    for k in (-110, -64, 64, 110):
        dot(a, x + k * s, y - 16 * s, 16 * s, GREY, 0)


def track(a, y, color=GREY, dash=None):
    line(a, [(0, y), (1080, y)], color, 14, 1, dash, halo=False)


def torii(a, x, y, s=1.0, color=CORAL):
    """海に立つ鳥居。"""
    for d in (-1, 1):
        poly(a, [(x + d * 118 * s, y), (x + d * 146 * s, y), (x + d * 122 * s, y - 330 * s), (x + d * 98 * s, y - 330 * s)], color)
    box(a, x - 165 * s, y - 262 * s, x + 165 * s, y - 232 * s, color)
    poly(a, [(x - 215 * s, y - 370 * s), (x - 130 * s, y - 350 * s), (x + 130 * s, y - 350 * s), (x + 215 * s, y - 370 * s), (x + 190 * s, y - 318 * s), (x - 190 * s, y - 318 * s)], color)


def jr_ferry(j, u):
    if j == 0:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        for i, (n, after, p) in enumerate(routes()):
            q = seg(u, 0.02 + 0.025 * i, 0.12 + 0.025 * i)
            b = bow(xy(cam, p))
            if q > 0:
                line(a, b, ICE, 11, q)
                dot(a, *b[0], 12, WHITE)
        put(a, 60, 150, "16", 270, ICE, 1, "l")
        put(a, 60, 350, "の航路", 130, ICE, 1, "l")
        put(a, 940, 970, "残るのは？", 130, WHITE, seg(u, 0.4, 0.52), "r")
        return a
    if j == 1:
        a = blank()
        mountain(a, 760, 720, 700, 330, mix(GREEN, BG, 0.25))
        torii(a, 720, 790, 1.15)
        waves(a, 740, u, WATER, 13)
        for d in (-1, 1):
            line(a, [(720 + d * 152, 740), (720 + d * 154, 800)], CORAL, 26, halo=False)
        ferry(a, -60 + 470 * seg(u, 0, 0.9), 850 + 7 * math.sin(u * 20), 0.95, WHITE, MINT)
        put(a, 60, 170, "1つだけ", 210, MINT, 1, "l")
        put(a, 490, 975, "広島県の宮島", 120, WHITE)
        return a
    if j == 2:
        a = blank()
        put(a, 60, 150, "16のうち", 110, WHITE, 1, "l")
        n = 5 * seg(u, 0.05, 0.48)
        put(a, 930, 150, f"{round(n)}つ", 230, CORAL, 1, "r")
        for i in range(16):
            x, y = 140 + 232 * (i % 4), 390 + 150 * (i // 4)
            if i < n:
                if i < 2:  # 橋
                    line(a, [(x - 90, y + 10), (x + 90, y + 10)], CORAL, 16, halo=False)
                    for d in (-45, 45):
                        box(a, x + d - 7, y - 55, x + d + 7, y + 50, CORAL)
                    line(a, [(x - 90, y + 5), (x - 45, y - 50), (x, y), (x + 45, y - 50), (x + 90, y + 5)], CORAL, 6, halo=False)
                else:  # トンネル
                    t = np.linspace(math.pi, 2 * math.pi, 30)
                    poly(a, np.vstack([np.stack([x + 72 * np.cos(t), y + 10 + 65 * np.sin(t)], 1), [(x + 72, y + 48), (x - 72, y + 48)]]), CORAL)
                    poly(a, np.vstack([np.stack([x + 46 * np.cos(t), y + 14 + 44 * np.sin(t)], 1), [(x + 46, y + 48), (x - 46, y + 48)]]), BG)
            else:
                ferry(a, x, y + 40 + 5 * math.sin(u * 20 + i), 0.38, GREY, LAND)
        put(a, 490, 990, "橋か海底トンネル", 104, WHITE)
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.42, 0.56)
        put(a, 60, 120, "1924年", 180, WHITE, 1, "l")
        waves(a, 470, u, WATER, 12, 640)
        poly(a, [(0, 640), (0, 430), (110, 430), (160, 640)], GREEN)
        poly(a, [(1080, 640), (1080, 430), (870, 430), (820, 640)], GREEN)
        box(a, 0, 640, 1080, 1080, LAND)
        ferry(a, 670 - 200 * min(u / 0.45, 1), 480 + 6 * math.sin(u * 20), 0.72, mix(WHITE, GREY, q), mix(CORAL, GREY, q))
        track(a, 850, MINT if q > 0.5 else GREY, None if q > 0.5 else DASH)
        put(a, 60, 345, "宮津", 120, WHITE, 1, "l")
        put(a, 940, 345, "舞鶴", 120, WHITE, 1, "r")
        if u > 0.5:
            railcar(a, 1180 - 750 * seg(u, 0.5, 1.0), 845, 0.95, MINT)
        put(a, 490, 960, "次の日から列車", 120, MINT, q)
        return a
    if j == 4:
        a = blank()
        hbars(a, u, [("宮島", 1.8, "1.8km", MINT), ("青函", 113, "113km", CORAL)], y0=130, step=430, h=100, size=128, word=120, end=0.45)
        ferry(a, 220 + 80 * math.sin(u * 7), 440, 0.55, WHITE, MINT)
        put(a, 930, 400, "船のまま", 116, MINT, seg(u, 0.2, 0.32), "r")
        put(a, 490, 880, "トンネルに", 140, CORAL, seg(u, 0.45, 0.58))
        run(a, [(60, 766), (930, 766)], (u * 1.7) % 1, WHITE, 0.12)
        return a
    a = blank()
    waves(a, 790, u, WATER, 13)
    ferry(a, 260, 800 + 8 * math.sin(u * 18), 0.85, WHITE, ICE)
    ferry(a, 720, 800 + 8 * math.sin(u * 18 + 2), 0.85, WHITE, CORAL)
    for i in range(9):
        q = seg(u, 0.03 * i, 0.03 * i + 0.1)
        if i < 5:
            person(a, 120 + 68 * i, 560, 0.75 * max(q, 0.05), HIGH)
        person(a, 560 + 72 * (i % 5), 560 - 120 * (i // 5), 0.75 * max(q, 0.05), HIGH)
    put(a, 250, 975, "青函", 130, WHITE)
    put(a, 720, 975, "どこ？", 150, CORAL)
    put(a, 490, 110, "もっと運んだ船", 120, WHITE)
    return a


def kanmon_ferry(j, u):
    if j == 0:
        a = blank()
        for y, name, c, d in ((400, "関門", CORAL, 0), (850, "青函", ICE, 2)):
            box(a, 0, y, 1080, y + 85, WATER)
            waves(a, y, u + d, WATER, 9, y + 90)
            ferry(a, 690 + 60 * math.sin(u * 5 + d), y + 14, 1.0, WHITE, c)
            put(a, 60, y - 90, name, 150, c, 1, "l")
        put(a, 60, 110, "何倍？", 170, WHITE, 1, "l")
        put(a, 490, 1000, "運んだ人の数", 92, WHITE)
        return a
    if j == 1:
        a = blank()
        vbars(a, u, [("青函", 498, "498万人", ICE), ("関門", 880, "880万人", CORAL)], base=850, top=420, size=118, word=130, end=0.45)
        put(a, 60, 120, "1.8倍", 200, CORAL, seg(u, 0.35, 0.48), "l")
        note(a, "関門は1941年度、青函は1973年度", y=1010)
        run(a, [(715, 840), (715, 480)], (u * 2) % 1, WHITE, 0.15) if u > 0.45 else None
        return a
    if j == 2:
        a = blank()
        box(a, 0, 330, 1080, 800, WATER)
        poly(a, [(0, 330), (250, 330), (210, 450), (270, 580), (200, 700), (230, 800), (0, 800)], GREEN)
        poly(a, [(1080, 330), (760, 330), (720, 470), (780, 600), (730, 720), (760, 800), (1080, 800)], GREEN)
        s, m = (250, 610), (760, 610)
        line(a, [s, m], ICE, 11, 1, DASH)
        f = 0.5 - 0.5 * math.cos(u * 2 * math.pi * 1.2)
        ferry(a, 360 + 270 * f, 610, 0.55, WHITE, CORAL)
        for x in (s, m):
            dot(a, *x, 20, WHITE)
        put(a, 40, 430, "下関", 116, WHITE, 1, "l")
        put(a, 940, 430, "門司", 116, WHITE, 1, "r")
        put(a, 60, 160, "3.7km", 210, WHITE, 1, "l")
        put(a, 940, 935, "18分", 210, MINT, seg(u, 0.35, 0.48), "r")
        return a
    if j == 3:
        a = blank()
        waves(a, 480, u, WATER, 12)
        poly(a, [(0, 420), (120, 430), (300, 720), (680, 720), (860, 430), (1080, 420), (1080, 1080), (0, 1080)], BROWN)
        t = np.array([(-40, 560), (130, 640), (320, 850), (660, 850), (850, 640), (1120, 560)], float)
        line(a, t, BG, 84, halo=False)
        for d in (0, 0.1, 0.2):
            f = (u * 1.1 + d) % 1.25
            if 0.09 < f < 1:
                line(a, cut(t, f - 0.085, f), MINT, 48, halo=False)
        ferry(a, 380 + 220 * u, 488 + 6 * math.sin(u * 20), 0.75, WHITE, CORAL)
        put(a, 60, 95, "+22年", 164, WHITE, seg(u, 0.1, 0.25), "l")
        put(a, 940, 250, "船も続く", 108, CORAL, 1, "r")
        put(a, 490, 985, "海の底に鉄道", 110, WHITE)
        return a
    if j == 4:
        a = blank()
        hbars(a, u, [("1941年度", 880, "880万人", GREY), ("1963年度", 40, "40万人", CORAL)], y0=110, step=330, h=110, size=118, word=84, end=0.45)
        waves(a, 970, u, WATER, 12)
        ferry(a, 330 + 420 * u, 980, 0.75, mix(WHITE, GREY, u), mix(CORAL, GREY, u))
        put(a, 60, 740, "次の年に終わる", 104, WHITE, seg(u, 0.55, 0.68), "l")
        return a
    a = blank()
    waves(a, 520, u, WATER, 13, 700)
    poly(a, [(0, 700), (0, 480), (110, 470), (170, 700)], GREEN)
    poly(a, [(1080, 700), (1080, 480), (860, 470), (810, 700)], GREEN)
    ferry(a, 300 + 380 * u, 535, 0.8, WHITE, CORAL)
    line(a, [(120, 740), (860, 740)], WHITE, 12, halo=False)
    for x in (120, 860):
        line(a, [(x, 715), (x, 765)], WHITE, 12, halo=False)
    put(a, 490, 130, "青函の海 113km", 110, WHITE)
    put(a, 490, 900, "貨物は？km", 160, MINT)
    return a
