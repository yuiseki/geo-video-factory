"""陸軍の兵営の跡の話。根拠は projects/_ideas/former-army-barracks/research/findings.md。"""

import csv

from kit import *

C_SITE = "自治体と大学の資料、昔の空中写真、地図から調べた値"
S_SITE = "兵営の一覧　『現行法令輯覧 明治43年上巻』（国立国会図書館デジタルコレクション） https://dl.ndl.go.jp/pid/787419\n昔の空中写真　国土地理院 地理院タイル"

WORKS = {
    "barracks-now": dict(
        title="明治の陸軍の兵営は、何か所が公園や学校になった？",
        sub="全国の兵営の跡 ｜ 明治43年の名簿から",
        head="いまは何がある？",
        lines=[
            ("明治の陸軍の兵営は、何か所が、公園や学校になったでしょうか？", "明治の陸軍の兵営|公園や学校は何か所", "画：模式図"),
            ("調べられた67か所のうち、41か所が、公園や学校です。", "67か所のうち|41か所", "自治体と大学の資料、昔の空中写真などから調べた値 ／ 国勢調査"),
            ("公園が19、大学が14、高校などが8か所です。", "公園19、大学14|学校8", C_SITE),
            ("お城の跡にあった兵営では、17か所のうち、13が公園になりました。", "お城の跡では|17のうち13が公園", C_SITE),
            ("仙台の明治の兵舎は、建物ごと動かされ、資料館になりました。", "仙台の兵舎は|動かされて資料館に", "宮城県の資料（旧歩兵第四連隊兵舎） ／ 画：模式図"),
            ("あなたの街の大きな公園には、昔、何があったのでしょうか？", "あなたの街の公園|昔は何だった？", "画：模式図"),
        ],
        basis=["答え: 使い道の数", "確かめられた 67。公園 19 + 大学 14 + 学校 8 = 41", "67 の内訳", "発見 1 確かめられた城の跡 17 のうち 13 が公園", "発見 6 仙台 4 (曳家で公園の中へ。仙台市歴史民俗資料館)", "答え: 使い道の数"],
        note="67か所のうち28か所は、根拠が資料か写真の片方だけ。確かめが進むと数が変わることがある。",
        description=f"""明治43年の法令集に載る、本土の歩兵連隊76の兵営が、いま何に使われているかを調べました。場所と使い道を確かめられた67か所では、公園19、大学14、高校までの学校8で、合わせて41か所です。ほかは、自衛隊や米軍の施設、住宅、店、会社、病院などです。

1つの土地がいくつもの使い道に分かれた所では、いちばん広い使い道を選びました。隣り合う2つの連隊も別々に数えています。67か所のうち28か所は、根拠が資料か写真の片方だけです。両方がそろう39か所では、公園11、大学11、学校4でした。

出典・素材
{S_SITE}
仙台の兵舎　宮城県 https://www.pref.miyagi.jp/soshiki/bunkazai/hohei4.html
使い道　{S_OSM}
{S_PREF}""",
    ),
    "akita-lawsuit": dict(
        title="明治の秋田市民は、なぜ市を訴えて勝った？",
        sub="秋田市 ｜ 明治31年の裁判",
        head="なぜ勝った？",
        lines=[
            ("明治の秋田で、市民が、市を訴えて、勝ちました。なぜでしょうか？", "明治の秋田市民|なぜ市に勝った？", "『判例彙報 第11巻』（国立国会図書館） ／ 画：模式図"),
            ("市が、兵営の土地のお金を、家の税金に、上乗せしたからです。", "兵営の土地代を|家の税金に上乗せ", "『判例彙報 第11巻』 行政裁判所の判決"),
            ("秋田市は、土地を買って、陸軍省へ、寄付することにしていました。", "市が土地を買い|陸軍省へ寄付する", "『判例彙報 第11巻』 ／ 画：模式図"),
            ("裁判所は、兵営は国の守りで、市の仕事とは言えない、としました。", "兵営は国の仕事|市の仕事ではない", "『判例彙報 第11巻』 行政裁判所の判決（1898年）"),
            ("取り消されたのは、税金の上乗せで、兵営ではありません。", "取り消されたのは|税金の上乗せだけ", "『判例彙報 第11巻』 ／ 画：模式図"),
            ("全国の兵営の跡は、何か所が、公園や学校になったでしょうか？", "全国の兵営の跡|公園や学校は何か所", "画：模式図"),
        ],
        basis=["発見 3 秋田の裁判", "発見 3 返済に家屋税の割り増しを当てた", "発見 3 陸軍省へ寄付する兵営の敷地を市債で買い", "発見 3 理由の要点", "発見 3 兵営そのものは取り消されていない", "答え: 使い道の数 (別の回で答える)"],
        note="裁判のあとに費用をどう払ったかは調べていない。",
        description="""明治31年（1898年）10月7日、行政裁判所が、秋田市の家屋税のうち、兵営の土地の買い取りと建物の移転の費用にあたる部分を取り消しました。訴えたのは、原告と、ほかに89人の市民です。

秋田市は、陸軍省へ寄付する土地を借金で買い、返すお金を家屋税の割り増しで集めようとしました。裁判所は、兵営は国の守りに属し、市の公共の事務とは言えないと判断しています。取り消されたのは税金の一部で、兵営そのものではありません。

出典・素材
判決　『判例彙報 第11巻』（国立国会図書館デジタルコレクション） https://dl.ndl.go.jp/pid/795049
画は、判決の内容をもとにした模式図です""",
    ),
}


@lru_cache(1)
def sites():
    return [r for r in csv.DictReader(open(IDEAS / "former-army-barracks/research/sites.csv")) if r["grade"] in "AB"]


def barracks(a, x, y, w=760, h=250, color=HIGH, roof="#5d5b62", lit=ICE):
    """木造 2 階建ての、長い兵舎。(x, y) は足もとの真ん中。"""
    box(a, x - w / 2, y - h, x + w / 2, y, color)
    poly(a, [(x - w / 2 - 26, y - h + 4), (x + w / 2 + 26, y - h + 4), (x + w / 2 - 50, y - h - 80), (x - w / 2 + 50, y - h - 80)], roof)
    n = max(4, int(w // 78))
    for i in range(n):
        for k in range(2):
            wx, wy = x - w / 2 + w / n * (i + 0.5), y - h + 32 + h * 0.48 * k
            box(a, wx - 18, wy, wx + 18, wy + 62, lit)
    line(a, [(x - w / 2, y - h * 0.51), (x + w / 2, y - h * 0.51)], roof, 8, halo=False)
    box(a, x - 38, y - 100, x + 38, y, roof)


def city_hall(a, x, y, s=1.0):
    box(a, x - 130 * s, y - 180 * s, x + 130 * s, y, HIGH)
    poly(a, [(x - 150 * s, y - 178 * s), (x + 150 * s, y - 178 * s), (x, y - 270 * s)], "#5d5b62")
    for i in range(4):
        box(a, x + (-108 + 62 * i) * s, y - 165 * s, x + (-80 + 62 * i) * s, y, GREY)


def castle(a, x, y, s=1.0):
    poly(a, [(x - 230 * s, y), (x + 230 * s, y), (x + 170 * s, y - 130 * s), (x - 170 * s, y - 130 * s)], GREY)
    for w, y0, h in ((300, 130, 100), (220, 260, 90), (140, 375, 80)):
        box(a, x - w / 2 * s, y - (y0 + h) * s, x + w / 2 * s, y - y0 * s, HIGH)
        poly(a, [(x - (w / 2 + 48) * s, y - (y0 + h - 14) * s), (x + (w / 2 + 48) * s, y - (y0 + h - 14) * s), (x + (w / 2 - 34) * s, y - (y0 + h + 42) * s), (x - (w / 2 - 34) * s, y - (y0 + h + 42) * s)], "#5d5b62")


def barracks_now(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 900, 1080, 1080, LAND)
        barracks(a, 490, 900, 860, 300)
        for i in range(4):
            tree(a, 90 + 250 * i + 20, 1040, 1.0 * seg(u, 0.25 + 0.1 * i, 0.45 + 0.1 * i) + 0.01)
        ask(a, 490, 270, 340, WHITE, seg(u, 0.05, 0.2), u)
        put(a, 490, 840, "明治の兵営", 100, WHITE)
        return a
    if j == 1:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        rows = sorted((r for r in sites() if r["use"] in ("公園", "大学", "学校")), key=lambda r: float(r["lon"]))
        for i, r in enumerate(rows):
            q = seg(u, 0.42 * i / len(rows), 0.42 * i / len(rows) + 0.08)
            if q > 0:
                dot(a, *xy(cam, (float(r["lon"]), float(r["lat"]))), 19 * q, MINT, 4)
        put(a, 60, 210, round(41 * seg(u, 0, 0.45)), 320, MINT, 1, "l")
        put(a, 60, 420, "67のうち", 110, WHITE, 1, "l")
        note(a, "明治43年の、本土の歩兵連隊の兵営")
        return a
    if j == 2:
        a = blank()
        vbars(a, u, [("公園", 19, "19", MINT), ("大学", 14, "14", ICE), ("学校", 8, "8", CORAL)], base=880, top=330, width=230, size=190, word=110, end=0.5)
        if u > 0.2:
            tree(a, 190, 870, 1.1 + 0.04 * math.sin(u * 20))
        for x, t in ((490, 0.4), (790, 0.55)):
            if u > t:
                person(a, x + 16 * math.sin(u * 14 + x), 868, 1.0, BG)
        return a
    if j == 3:
        a = blank()
        box(a, 0, 640, 1080, 660, LAND)
        castle(a, 260, 645, 1.0)
        for i in range(4):
            tree(a, 560 + 110 * i + 5 * math.sin(u * 16 + i), 645, (1.25 + 0.06 * math.sin(u * 20 + i)) * seg(u, 0.1 + 0.08 * i, 0.3 + 0.08 * i) + 0.01)
        put(a, 940, 210, "13", 260, MINT, seg(u, 0.35, 0.5), "r")
        put(a, 940, 390, "17のうち", 100, WHITE, 1, "r")
        cells(a, u, 17, 13, MINT, LAND, 9, 60, 720, 860, 0.05, 0.5)
        note(a, "緑が公園になった所")
        return a
    if j == 4:
        a = blank()
        box(a, 0, 860, 1080, 1080, GREEN)
        q = seg(u, 0.1, 0.75)
        x = 330 + 330 * q
        for i in range(7):  # 建物の下で転がる丸太
            lx = x - 290 + 97 * i
            dot(a, lx, 850, 26, BROWN, 4)
            t = q * 14
            line(a, [(lx, 850), (lx + 20 * math.cos(t), 850 + 20 * math.sin(t))], HIGH, 6, halo=False)
        barracks(a, x, 822, 620, 250)
        for k in (-1, 1):
            person(a, x + 385 * k, 950 - 6 * abs(math.sin(u * 20)), 1.2, WHITE)
        arrow(a, (170, 400), (840, 400), MINT, 24, seg(u, 0.05, 0.6))
        put(a, 490, 130, "建物ごと動かす", 120, WHITE)
        put(a, 490, 270, "仙台の兵舎", 96, MINT)
        note(a)
        return a
    a = blank()
    box(a, 0, 560, 1080, 1080, BROWN)
    box(a, 0, 545, 1080, 590, GREEN)
    for i, s in enumerate((1.5, 2.1, 1.7, 2.3, 1.6)):
        tree(a, 90 + 210 * i, 552, s + 0.03 * math.sin(u * 18 + i))
    for i in range(2):
        person(a, (250 + 420 * i + 160 * u) % 1000, 552, 0.9, (ICE, WHITE)[i])
    barracks(a, 490, 1000, 700, 200, mix(BROWN, HIGH, 0.35 + 0.2 * math.sin(u * 14)), mix(BROWN, BG, 0.4), mix(BROWN, BG, 0.4))
    ask(a, 490, 830, 340, WHITE, 1, u)
    return a


def akita_lawsuit(j, u):
    if j == 0:
        a = blank()
        t = 0.24 * seg(u, 0.1, 0.6) + 0.03 * math.sin(u * 14)  # 市民の皿が下がる
        c = np.array([490, 330])
        line(a, [(490, 330), (490, 930)], GREY, 26, halo=False)
        box(a, 330, 920, 650, 960, GREY)
        e = np.array([math.cos(t), math.sin(t)]) * 320
        line(a, [c - e, c + e], WHITE, 20)
        for p, k in ((c - e, -1), (c + e, 1)):
            for d in (-120, 120):
                line(a, [p, (p[0] + d, p[1] + 260)], GREY, 6, halo=False)
            box(a, p[0] - 140, p[1] + 255, p[0] + 140, p[1] + 280, WHITE)
            if k < 0:
                city_hall(a, p[0], p[1] + 255, 0.75)
            else:
                for i in range(3):
                    person(a, p[0] - 70 + 70 * i, p[1] + 255, 1.15, MINT)
        put(a, 170, 830, "市", 130, WHITE)
        put(a, 810, 930, "市民", 130, MINT)
        ask(a, 490, 170, 240, WHITE, seg(u, 0.2, 0.35), u)
        return a
    if j == 1:
        a = blank()
        box(a, 0, 900, 1080, 1080, LAND)
        for i in range(3):
            house(a, 190 + 300 * i, 900, 1.6, HIGH, BROWN)
        for i in range(3):
            q = seg(u, 0.15 + 0.08 * i, 0.4 + 0.08 * i)
            y = 670 - 260 * (1 - q)
            box(a, 190 + 300 * i - 112, y - 60, 190 + 300 * i + 112, y, CORAL, max(q, 0.02))
            put(a, 190 + 300 * i, y - 30 + 4 * math.sin(u * 18 + i), "税", 84, WHITE, q)
        put(a, 490, 140, "兵営の土地代", 140, WHITE)
        put(a, 490, 300, "家の税金に上乗せ", 104, CORAL, seg(u, 0.3, 0.45))
        put(a, 490, 990, "秋田市の家々", 88, WHITE)
        return a
    if j == 2:
        a = blank()
        city_hall(a, 190, 560, 0.95)
        put(a, 190, 640, "秋田市", 100, WHITE)
        barracks(a, 760, 560, 330, 170)
        put(a, 740, 640, "陸軍省", 100, WHITE)
        arrow(a, (350, 480), (570, 480), MINT, 24, seg(u, 0.35, 0.6))
        put(a, 460, 340, "寄付", 110, MINT, seg(u, 0.35, 0.5))
        q = seg(u, 0.1, 0.35)  # 買った土地が、市から陸軍省へ移る
        x = 190 + 550 * seg(u, 0.45, 0.8)
        poly(a, [(x - 170 * q, 930), (x + 110 * q, 930), (x + 170 * q, 800), (x - 110 * q, 800)], GREEN)
        put(a, x, 865, "土地", 100, WHITE, q)
        put(a, 490, 130, "買って、寄付する", 116, WHITE)
        note(a)
        return a
    if j == 3:
        a = blank()
        put(a, 490, 120, "裁判所の考え", 120, WHITE)
        for y, w, c, t in ((400, "国の仕事", MINT, 0.1), (730, "市の仕事", CORAL, 0.4)):
            q = seg(u, t, t + 0.12)
            box(a, 60, y - 130, 60 + 870 * max(q, 0.02), y + 130, LAND)
            put(a, 100, y, w, 140, WHITE, q, "l")
            g = seg(u, t + 0.12, t + 0.24)
            if c == MINT:
                ring(a, 800, y, 82 * g + 3 * math.sin(u * 20) * g, c, 26)
            else:
                cross(a, 800, y, 72 + 4 * math.sin(u * 20), c, g, 26)
        put(a, 490, 950, "兵営は、どちら？", 104, WHITE)
        return a
    if j == 4:
        a = blank()
        box(a, 0, 940, 1080, 1080, LAND)
        barracks(a, 690, 940, 480, 200)
        put(a, 690, 640, "残る", 130, MINT, seg(u, 0.55, 0.7))
        house(a, 220, 940, 1.9, HIGH, BROWN)
        q = seg(u, 0.15, 0.45)
        y = 640 - 330 * q
        box(a, 95, y - 65, 345, y + 65, mix(CORAL, LAND, q))
        put(a, 220, y, "上乗せ", 76, WHITE)
        cross(a, 220, y, 90, WHITE, seg(u, 0.4, 0.52), 20)
        for i in range(2):
            person(a, 385 + 70 * i, 1030 - 26 * abs(math.sin(u * 12 + i)) * seg(u, 0.5, 0.6), 1.0, ICE)
        put(a, 490, 120, "消えたのは上乗せだけ", 90, WHITE)
        return a
    a = blank()
    k = int(u * 6) % 3
    for i, w in enumerate(("公園", "大学", "学校")):
        y = 230 + 235 * i
        box(a, 520, y - 92, 930, y + 92, mix(MINT, BG, 0.35) if i == k else LAND)
        put(a, 725, y, w, 130, WHITE)
    barracks(a, 235, 560, 330, 220)
    arrow(a, (420, 480), (505, 480), WHITE, 16, 1)
    ask(a, 235, 730, 220, WHITE, 1, u)
    put(a, 490, 985, "全国で何か所？", 116, WHITE)
    return a
