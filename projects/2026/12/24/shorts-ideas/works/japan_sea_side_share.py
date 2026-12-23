"""日本海側の人口の割合。根拠は projects/_ideas/japan-sea-side-share/research/findings.md。"""

import csv

from kit import *

C_OLD = "人口：総務省統計局「日本の長期統計系列」・国勢調査"
S_POP = """人口　総務省統計局「日本の長期統計系列」第2章、「令和7年国勢調査」（e-Stat） https://www.e-stat.go.jp/"""
EIGHT = ("秋田県", "山形県", "新潟県", "富山県", "石川県", "福井県", "鳥取県", "島根県")
OUT = IDEAS / "japan-sea-side-share/trial/out"

WORKS = {
    "niigata-first": dict(
        probe="E2",
        title="明治21年、日本でいちばん人が多かった県は、なぜ新潟県？",
        sub="新潟県と東京 ｜ 明治から2025年",
        head="なぜ日本一だった？",
        lines=[
            ("明治21年、日本でいちばん人が多かった県は、なぜ新潟県？", "明治21年の日本一|なぜ新潟県？", C_PREF),
            ("東京や大阪に、まだ人が集まる前だったからかもしれません。", "東京や大阪に|まだ集まる前だから？", C_OLD + " ／ 理由は推測"),
            ("新潟県は166万人。4位の東京は、135万人。", "新潟県は166万人|東京は4位", C_OLD),
            ("新潟県の人口は、いまは207万人で、明治より多いのです。", "新潟県はいま207万人|明治より多い", C_OLD),
            ("ほかの県の伸びがもっと大きく、新潟県は、15位になりました。", "ほかの県が伸びて|新潟県は15位", C_OLD),
            ("では、日本海側の8つの県に住む人は、日本の何人に1人でしょうか？", "日本海側の8県は|何人に1人？", C_PREF),
        ],
        basis=[
            "4 節 (1888 年と 1893 年に全国 1 位)", "理由は推測 (理由を直接書いた箇所は無い)。pref_pop.csv の 1888 年 (東京 135 万、大阪 124 万)、5 節 (東京、大阪などの割合が後で増えた)", "pref_pop.csv の 1888 年 (新潟 1,662,900、東京 1,354,400 で 4 位)",
            "pref_pop.csv (2025 年 2,067,144 人。頂点は 1996 年)", "4 節 (2025 年は 15 位)", "2 節 (16 人に 1 人。別の回で答える)",
        ],
        note="同じ問いの動画がほかのチャンネルにもある。",
        description=f"""1888年（明治21年）、日本でいちばん人が多かったのは新潟県で、約166万人でした。東京府は約135万人で4位です。東京や大阪に人が集まる前だったから、という理由は推測です。2025年の新潟県は約207万人に増えましたが、順位は15位です。

明治の人口は、役所への届け出をもとにした数（現住人口）で、国勢調査とは数え方が違います。東京府には、まだ多摩が入っていません。新潟県の人口は1996年がいちばん多く、そのあとは減っています。

出典・素材
{S_POP}
{S_PREF}""",
    ),
    "eight-prefs-share": dict(
        title="日本海側の8つの県に住む人は、日本の何人に1人？",
        sub="秋田から島根まで ｜ 本州の8県",
        head="何人に1人？",
        lines=[
            ("日本海側の8つの県に住む人は、日本の何人に1人でしょうか？", "日本海側の8県は|何人に1人？", C_PREF),
            ("16人に1人です。8つの県に、790万人ほどが住んでいます。", "答えは|16人に1人", C_OLD),
            ("明治17年は、6人に1人が、この8つの県に住んでいました。", "明治17年は|6人に1人", C_OLD),
            ("8つの県の人口は、600万人から、790万人に増えました。", "明治より人は多い|600万→790万人", C_OLD),
            ("割合がいちばん急に下がったのは、1960年からの5年間でした。", "いちばん急なのは|1960年から5年", C_OLD),
            ("では、明治21年に、日本でいちばん人が多かった県は？", "明治21年の|人口日本一は？", C_PREF),
        ],
        basis=[
            "1 節 (主の線の 8 県)", "2 節 (7,890,202 人、6.4%)", "2 節 (1884 年 5,999,000 人、16.0%)", "2 節 (約 1.3 倍に増えた)",
            "4 節 (1960 年から 1965 年がいちばん急)", "4 節 (新潟県。別の回で答える)",
        ],
        note="「日本海側の全部」とは言わない。8 県の名を画面に出す。",
        description=f"""本州で、県の海岸がすべて日本海に面する8つの県（秋田、山形、新潟、富山、石川、福井、鳥取、島根）に住む人の割合を調べました。1884年（明治17年）は約600万人で6人に1人、2025年は約790万人で16人に1人です。

京都府や兵庫県の北、山口県の北、青森県の西は入っていません。人の数は1985年がいちばん多く、そのあとは減っています。明治の人口は届け出をもとにした数で、国勢調査とは数え方が違うため、グラフの線は1918年と1920年の間で切り、「いちばん急に下がった」の比べからも外しました。戦争のころの1945年の調査も外しています。

出典・素材
{S_POP}
{S_PREF}""",
    ),
}


@lru_cache(1)
def people():
    """{年: {県: 人口}}"""
    rows = csv.DictReader((OUT / "pref_pop.csv").open())
    return {int(r["year"]): {k: float(v or 0) for k, v in r.items() if k != "year"} for r in rows}


@lru_cache(1)
def share():
    rows = csv.DictReader((OUT / "share.csv").open())
    return [(int(r["year"]), float(r["core8_share"]) * 100) for r in rows if int(r["year"]) != 1945]


def full(k):
    return k if k == "北海道" else k + {"東京": "都", "大阪": "府", "京都": "府"}.get(k, "県")


def niigata_first(j, u):
    if j == 0:
        cam = drift(EAST, u, 0.06)
        a = land(cam, {"新潟県": MINT})
        put(a, 60, 110, "明治21年", 150, WHITE, 1, "l")
        put(a, 60, 280, "人口 日本一", 110, MINT, seg(u, 0.05, 0.15), "l")
        ask(a, *xy(cam, (138.95, 37.45)), 260, WHITE, seg(u, 0.15, 0.3), u)
        put(a, *xy(cam, (138.6, 35.2)), "新潟県", 120, WHITE, 1)
        return a
    if j == 1:
        a = blank()
        put(a, 490, 110, "東京や大阪は", 120, WHITE)
        put(a, 490, 250, "まだ大きくない", 120, WHITE)
        for i, (name, n) in enumerate((("新潟県", 17), ("東京", 14), ("大阪", 12))):
            x = 170 + 310 * i
            for m in range(n):
                if u > 0.03 + 0.02 * m + 0.05 * i:
                    r_, c = divmod(m, 4)
                    person(a, x - 90 + 60 * c, 840 - 104 * r_ - 5 * abs(math.sin(u * 20 + m)), 0.62, MINT if i == 0 else GREY)
            put(a, x, 910, name, 88, MINT if i == 0 else WHITE)
        note(a, "1人＝10万人（1888年）", 490, 1010, "m")
        return a
    if j == 2:
        a = blank()
        d = people()[1888]
        top = sorted(d, key=d.get, reverse=True)[:4]
        put(a, 60, 90, "1888年の人口", 90, WHITE, 1, "l")
        for i, k in enumerate(top):
            y = 210 + 205 * i
            q = seg(u, 0.05 + 0.1 * i, 0.18 + 0.1 * i)
            c = MINT if k == "新潟" else CORAL if k == "東京" else GREY
            big = k in ("新潟", "東京")
            put(a, 60, y, f"{i + 1}位 {full(k) if k != '東京' else '東京府'}", 84, WHITE, 1, "l")
            put(a, 930, y, f"{d[k] / 1e4:.0f}万人", 100 if big else 84, c, seg(q, 0.6, 1), "r")
            box(a, 60, y + 56, 60 + 870 * d[k] / d["新潟"] * max(q, 0.01), y + 112 + (4 * math.sin(u * 22) if big else 0), c)
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.05, 0.48)
        v = 166 + (207 - 166) * q
        for x, t, n, c in ((250, "1888年", 166, GREY), (710, "2025年", v, MINT)):
            h = 560 * n / 207
            box(a, x - 150, 860 - h, x + 150, 860, c)
            put(a, x, 930, t, 92, WHITE)
        put(a, 235, 860 - 560 * 166 / 207 - 70, "166万人", 100, WHITE)
        put(a, 710, 860 - 560 * v / 207 - 80, f"{v:.0f}万人", 116, MINT)
        put(a, 490, 90, "新潟県の人口", 100, WHITE)
        arrow(a, (420, 480), (545, 400), WHITE, 16, seg(u, 0.4, 0.95))
        return a
    if j == 4:
        a = blank()
        ys = [y for y in sorted(people()) if y == 1888 or y == 1893 or y == 1898 or (y >= 1920 and y % 10 == 0) or y == 2025]
        rank = [1 + sum(v > people()[y]["新潟"] for v in people()[y].values()) for y in ys]
        X = lambda y: 170 + 640 * (y - 1888) / 137  # noqa: E731
        Y = lambda r_: 240 + 640 * (r_ - 1) / 14  # noqa: E731
        for r_ in (1, 5, 10, 15):
            line(a, [(150, Y(r_)), (850, Y(r_))], EDGE, 4, halo=False)
            put(a, 135, Y(r_), f"{r_}位", 60, GREY, 1, "r")
        p = np.array([(X(y), Y(r_)) for y, r_ in zip(ys, rank)])
        q = seg(u, 0.02, 0.5)
        line(a, p, MINT, 22, max(q, 0.01))
        dot(a, *cut(p, 0, max(q, 0.01))[-1], 28 + 5 * math.sin(u * 24), WHITE)
        put(a, 60, 100, "新潟県の順位", 100, WHITE, 1, "l")
        put(a, 680, 370, "15位", 200, MINT, seg(u, 0.48, 0.6))
        put(a, 170, 975, "1888年", 72, WHITE)
        put(a, 830, 975, "2025年", 72, WHITE)
        return a
    cam = drift(fit(130.6, 34.0, 141.8, 41.2, (30, 160, 950, 960)), u, 0.05)
    a = land(cam)
    for i, p in enumerate(EIGHT):
        pref(a, cam, p, MINT, seg(u, 0.03 + 0.05 * i, 0.09 + 0.05 * i))
    water(a, cam)
    put(a, 60, 130, "何人に1人？", 160, WHITE, 1, "l")
    ask(a, 200, 450, 280, WHITE, 1, u)
    return a


def crowd(a, u, n, cols, x0, y0, step, s, q=1.0):
    """n 人が並び、最初の 1 人だけ色が付く。"""
    for i in range(n):
        r_, c = divmod(i, cols)
        if q * n > i:
            person(a, x0 + step * c, y0 + step * 1.72 * r_ - (10 * abs(math.sin(u * 18)) if i == 0 else 0), s, MINT if i == 0 else GREY)


def eight_prefs_share(j, u):
    if j == 0:
        cam = drift(fit(130.6, 34.0, 141.8, 41.2, (30, 130, 950, 990)), u, 0.05)
        a = land(cam, dict.fromkeys(EIGHT, MINT))
        put(a, 60, 110, "日本海側の8つの県", 100, WHITE, 1, "l")
        ask(a, 230, 420, 340, WHITE, 1, u)
        put(a, 640, 960, "何人に1人？", 100, WHITE, seg(u, 0.3, 0.42))
        return a
    if j == 1:
        a = blank()
        put(a, 490, 120, "16人に1人", 175, WHITE)
        crowd(a, u, 16, 8, 95, 440, 113, 1.22, seg(u, 0, 0.35))
        put(a, 490, 770, "2025年 約790万人", 108, MINT, seg(u, 0.4, 0.52))
        for i in range(2):
            put(a, 490, 890 + 100 * i, "・".join(p[:-1] for p in EIGHT[4 * i : 4 * i + 4]), 80, WHITE, seg(u, 0.1 + 0.1 * i, 0.2 + 0.1 * i))
        return a
    if j == 2:
        a = blank()
        put(a, 490, 120, "6人に1人", 190, WHITE)
        crowd(a, u, 6, 6, 115, 620, 150, 2.05, seg(u, 0, 0.35))
        put(a, 490, 770, "明治17年", 150, WHITE, seg(u, 0.05, 0.15))
        put(a, 490, 930, "約600万人", 130, MINT, seg(u, 0.4, 0.52))
        return a
    if j == 3:
        a = blank()
        vbars(a, u, [("1884年", 600, "600万人", GREY), ("2025年", 789, "790万人", MINT)], base=860, top=390, width=300, size=120, end=0.5)
        put(a, 490, 110, "8つの県の人口", 115, WHITE)
        for i, x in enumerate((265, 715)):
            if u > 0.25 + 0.25 * i:
                person(a, x, 855 - 14 * abs(math.sin(u * 20 + i)), 1.9, WHITE)
        return a
    if j == 4:
        a = blank()
        s = share()
        X = lambda y: 130 + 760 * (y - 1884) / 141  # noqa: E731
        Y = lambda v: 860 - 620 * v / 18  # noqa: E731
        line(a, [(100, 860), (930, 860)], GREY, 7, halo=False)
        q = seg(u, 0.0, 0.42)
        lim = 1884 + 141 * q
        for part in ([v for v in s if v[0] < 1919], [v for v in s if v[0] > 1919]):
            p = [(X(y), Y(v)) for y, v in part if y <= lim]
            if len(p) > 1:
                line(a, p, ICE, 16)
        hot = [(X(y), Y(v)) for y, v in s if 1960 <= y <= 1965]
        if u > 0.42:
            line(a, hot, CORAL, 30, seg(u, 0.42, 0.55))
            pulse(a, np.mean(hot, 0), u, CORAL, 66)
            put(a, 400, 740, "1960〜65年", 105, CORAL, seg(u, 0.45, 0.55))
        put(a, 60, 100, "8つの県の割合", 110, WHITE, 1, "l")
        put(a, 330, Y(16) - 60, "16.0%", 84, WHITE)
        put(a, 940, Y(6.4) + 65, "6.4%", 84, WHITE, seg(u, 0.4, 0.5), "r")
        put(a, 150, 930, "1884年", 68, WHITE)
        put(a, 860, 930, "2025年", 68, WHITE)
        return a
    cam = drift(JAPAN, u, 0.05)
    a = land(cam)
    names = ("東京都", "大阪府", "兵庫県", "新潟県", "愛知県", "広島県")
    k = int(u * 15) % len(names)
    pref(a, cam, names[k], MINT)
    put(a, 60, 130, "明治21年", 150, WHITE, 1, "l")
    put(a, 60, 280, "日本一は？", 130, MINT, 1, "l")
    ask(a, 240, 520, 300, WHITE, 1, u)
    return a
