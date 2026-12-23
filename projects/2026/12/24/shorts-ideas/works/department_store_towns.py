"""デパートのある街の話。根拠は projects/_ideas/department-store-towns/research/findings.md。"""

import csv

from kit import *

C_LIST = "日本百貨店協会の店の一覧から数えた値"
S_LIST = "店のある街　日本百貨店協会の店の一覧 https://www.depart.or.jp/member/files/list_jp.pdf と、その昔の版（Internet Archive の保存版）から数えた値"
GONE = ("山形県", "岐阜県", "島根県", "徳島県")

WORKS = {
    "department-towns": dict(
        title="デパートのある街は、全国にいくつある？",
        sub="全国の百貨店 ｜ 1999年と2026年",
        head="いくつある？",
        lines=[
            ("デパートのある街は、全国に、いくつあるでしょうか？", "デパートのある街|全国にいくつ？", "画：模式図"),
            ("百貨店協会の店がある街は2026年12月で、92です。", "協会の店がある街|92", "日本百貨店協会の一覧（2026年9月）と閉店の報道 ／ 国勢調査"),
            ("1999年には、協会の店が、150の街にありました。", "1999年には|150の街にあった", C_LIST),
            ("協会の店は、山形と岐阜と島根と徳島に、ありません。", "協会の店が無い県|4つ", "日本百貨店協会の一覧（2026年9月）から数えた値 ／ 県の形：国勢調査"),
            ("人口50万以上の街は、28のうち24に、店が残りました。", "50万人以上の街は|多くに残る", f"{C_LIST} ／ 人口：国勢調査"),
            ("では、デパートのある村は、日本に、あるのでしょうか？", "デパートのある村は|日本にある？", "画：模式図"),
        ],
        basis=["題の答えに使う物差し (先に決めたこと)", "主張 1 2026年9月 93 の街、前橋の閉店を引いて 92", "主張 1 1999年11月 303 店で 150 の街", "主張 2 いま無いのは山形、徳島、島根、岐阜", "主張 3 50 万以上で 28 のうち 24", "主張 5 村は山形村だけ (別の回で答える)"],
        note="2026年12月の数。公開の前に、協会の新しい一覧と閉店の報道を見直す。",
        description=f"""日本百貨店協会の会員の店が1つ以上ある街は、1999年11月の150から、2026年12月は92になりました。2026年9月の一覧の93から、11月に営業を終えた前橋市を引いた数です。東京23区は1つの街と数えています。92のうち8つは、1999年11月の一覧には無かった街です。

協会に入っていない店や、協会を離れて営業を続ける店は数えていません。一覧に無いことは、閉店と同じではありません。1999年11月の150の街のうち、2026年9月も店が残っていたのは、人口50万人以上で28のうち24、10万人未満で23のうち5でした。

出典・素材
{S_LIST}
前橋市の店の閉店　毎日新聞 2026年12月1日
人口　総務省統計局「令和2年国勢調査」
街の位置　デジタル庁 アドレス・ベース・レジストリ
{S_PREF}""",
    ),
    "village-department-store": dict(
        title="長野県の人口8400人の村に、なぜデパートがある？",
        sub="長野県山形村 ｜ 百貨店のある村",
        head="なぜ村にある？",
        lines=[
            ("人口8400人の長野県の村に、なぜ、デパートがあるのでしょうか？", "人口8400人の村に|なぜデパート？", "人口：国勢調査（2020年） ／ 画：模式図"),
            ("松本市の百貨店の井上が、村のショッピングセンターに、店を持つからです。", "松本市の井上が|山形村に店を持つ", f"店の位置：{OSM} ／ 市と村の形：国勢調査"),
            ("協会の店がある93の街のうち、村は、山形村だけです。", "93の街のうち|村は1つだけ", "日本百貨店協会の一覧（2026年9月1日）から数えた値"),
            ("松本駅に近い本店は、2025年3月に、店を閉じました。", "2025年3月に|駅前の本店が閉店", "市民タイムス（2025年4月2日） ／ 画：模式図"),
            ("本店から8キロほど離れた、山形村の店に、まとまったのです。", "約8km離れた|村の店にまとまる", f"店の位置：{OSM} ／ 市と村の形：国勢調査"),
            ("では、100万人を超えるのに、協会の店が無い市は、どこでしょうか？", "100万人を超えて|協会の店が無い市", "日本百貨店協会の一覧から数えた値 ／ 画：模式図"),
        ],
        basis=["主張 5 山形村 (人口 8,400)", "主張 5 アイシティ21の中の井上", "主張 5 93 の街で、村は山形村だけ", "主張 5 井上本店は 2025年3月31日に閉店", "主張 5 約 8.4 km 離れた山形村の店にまとまった", "主張 3 川崎市 (約 154 万)。答えは概要欄"],
        note="",
        description=f"""日本百貨店協会の2026年9月の一覧で、店のある93の街のうち、村は長野県の山形村だけです。人口は約8,400人（2020年）。店は、大型ショッピングセンター「アイシティ21」の中の井上です。

松本駅から約300mの井上の本店は2025年3月31日に営業を終え、約8.4km離れた山形村の店にまとまりました。距離は直線で測っています。

最後の問いの答えは、川崎市（約154万人）です。1999年の一覧には店がありました。協会に入っていない店は数えていません。

出典・素材
{S_LIST}
本店の閉店　市民タイムス https://shimintimes.co.jp/news/2025/04/post-449
店の位置　{S_OSM}
{S_PREF}""",
    ),
}


@lru_cache(1)
def towns():
    return [r for r in csv.DictReader(open(IDEAS / "department-store-towns/trial/out/towns.csv")) if r["lon"]]


def store(a, x, y, w=560, h=560, u=0.0, lit=1.0, flag="デパート"):
    """屋上に観覧車のあるデパート。(x, y) は足もとの真ん中。lit は窓の明るさ。"""
    cx, cy, R = x + w * 0.22, y - h - 110, 95
    for t in (-0.5, 0.5):
        line(a, [(cx, cy), (cx + 110 * t, y - h)], GREY, 12, halo=False)
    ring(a, cx, cy, R, WHITE, 9)
    for i in range(8):
        t = u * 2.2 + i * math.pi / 4
        p = (cx + R * math.cos(t), cy + R * math.sin(t))
        line(a, [(cx, cy), p], GREY, 5, halo=False)
        dot(a, *p, 17, CORAL if i % 2 else MINT, 0)
    box(a, x - w / 2, y - h, x + w / 2, y, HIGH)
    for i in range(4):
        for k in range(6):
            x0 = x - w / 2 + 34 + (w - 68) / 6 * k
            y0 = y - h + 130 + (h - 270) / 4 * i
            box(a, x0 + 6, y0, x0 + (w - 68) / 6 - 6, y0 + 52, mix("#5d5b62", ICE, lit))
    box(a, x - w / 2 + 40, y - 105, x + w / 2 - 40, y, "#5d5b62")
    box(a, x - w / 2 + 40, y - 135, x + w / 2 - 40, y - 100, CORAL)
    if flag:
        put(a, x, y - h + 62, flag, 84, WHITE)


def crowd(a, y, u, n=6, s=1.0):
    for i in range(n):
        d = 1 if i % 2 else -1
        person(a, (80 + 170 * i + d * 170 * u) % 1000, y, s, (ICE, WHITE, MINT)[i % 3])


def department_towns(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 960, 1080, 1080, LAND)
        store(a, 400, 960, 620, 600, u)
        crowd(a, 1040, u, 6, 0.95)
        ask(a, 840, 480, 340, WHITE, seg(u, 0.15, 0.3), u)
        return a
    if j == 1:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        rows = sorted((r for r in towns() if int(r["new"]) and r["machi"] != "前橋市"), key=lambda r: float(r["lon"]))
        for i, r in enumerate(rows):
            q = seg(u, 0.4 * i / len(rows), 0.4 * i / len(rows) + 0.06)
            if q > 0:
                dot(a, *xy(cam, (float(r["lon"]), float(r["lat"]))), 13 * q, MINT, 3)
        put(a, 60, 200, f"{round(92 * seg(u, 0, 0.45))}", 300, MINT, 1, "l")
        put(a, 60, 390, "2026年12月", 84, WHITE, 1, "l")
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.55, 0.85)
        s = 58
        for i in range(150):  # 150 の街。あとから 92 だけが残る
            x, y = 62 + s * (i % 15 + 0.5), 400 + s * (i // 15 + 0.5)
            if seg(u, 0, 0.4) * 150 > i:
                dot(a, x, y, 21, MINT if i < 92 else mix(CORAL, LAND, q), 0)
        put(a, 60, 160, "1999年", 104, WHITE, 1, "l")
        put(a, 60, 310, "150", 200, CORAL, 1, "l")
        put(a, 930, 160, "2026年", 104, WHITE, seg(u, 0.5, 0.6), "r")
        put(a, 930, 310, "92", 200, MINT, seg(u, 0.5, 0.6), "r")
        arrow(a, (470, 310), (650, 310), WHITE, 18, seg(u, 0.45, 0.6))
        note(a, "92のうち8つは、新しく入った街", y=1030)
        return a
    if j == 3:
        cam = drift(fit(131.2, 33.3, 141.9, 39.6, (40, 260, 950, 950)), u, 0.05)
        a = land(cam)
        for i, p in enumerate(GONE):
            q = seg(u, 0.18 + 0.09 * i, 0.26 + 0.09 * i)
            pref(a, cam, p, CORAL, q)
            x, y = xy(cam, centre(p))
            dx, dy, an = {"山形県": (-70, 0, "r"), "岐阜県": (-20, -210, "r"), "島根県": (0, -100, "m"), "徳島県": (50, 95, "l")}[p]
            put(a, x + dx, y + dy, p[:2], 92, WHITE, q, an)
        water(a, cam)
        put(a, 60, 120, "協会の店が無い県", 100, WHITE, 1, "l")
        return a
    if j == 4:
        a = blank()
        put(a, 490, 100, "店が残った街の割合", 96, WHITE)
        rows = [("10万未満", 5 / 23, "5/23", CORAL), ("50万以上", 24 / 28, "24/28", MINT)]
        vbars(a, u, rows, base=880, top=330, width=270, size=130, word=96, end=0.5)
        if u > 0.5:
            for i in range(3):
                person(a, 715 + 60 * (i - 1), 870 - 8 * abs(math.sin(u * 16 + i)), 0.8, BG)
        return a
    a = blank()
    for x, w, h in ((180, 620, 330), (620, 800, 430), (980, 560, 300)):
        mountain(a, x, 760, w, h, mix(GREEN, BG, 0.35), snow=True)
    box(a, 0, 760, 1080, 1080, GREEN)
    for i in range(5):
        house(a, 120 + 190 * i, 930 + 60 * (i % 2), 0.95, HIGH, BROWN)
    for i in range(6):
        tree(a, 40 + 180 * i, 1060, 0.7, "#3c6d50")
    ask(a, 490, 420, 400, WHITE, 1, u)
    k = 1 if u > 0.25 else seg(u, 0.1, 0.25)
    put(a, 490, 110, "デパートのある村", 108, WHITE, k)
    return a


MATSU, YAMA = (137.96795, 36.22964), (137.8926, 36.1842)  # 本店があった所と、村の店 (OpenStreetMap)


def village_department_store(j, u):
    if j == 0:
        a = blank()
        for x, w, h in ((150, 640, 340), (560, 820, 450), (980, 600, 320)):
            mountain(a, x, 640, w, h, mix(GREEN, BG, 0.35), snow=True)
        box(a, 0, 640, 1080, 1080, GREEN)
        store(a, 640, 930, 480, 330, u)
        for i in range(3):
            house(a, 100 + 135 * i, 800 + 90 * (i % 2), 1.0, HIGH, BROWN)
        crowd(a, 1040, u, 5, 0.85)
        ask(a, 200, 380, 330, WHITE, seg(u, 0.2, 0.35), u)
        return a
    if j == 1:
        wide = look("長野県")
        near = fit(137.72, 36.07, 138.12, 36.33, (60, 200, 920, 960))
        cam = drift(move(wide, near, seg(u, 0.02, 0.35)), u, 0.05)
        a = land(cam)
        city(a, cam, "長野県", "松本市", ICE, 0.55 + 0.45 * seg(u, 0, 0.15))
        city(a, cam, "長野県", "山形村", CORAL, 1, WHITE)
        m, y = xy(cam, MATSU), xy(cam, YAMA)
        q = seg(u, 0.35, 0.5)
        put(a, 940, 110, "長野県", 110, WHITE, 1, "r")
        pin(a, m, "松本市", 0, -80, 104, WHITE, q)
        pin(a, y, "山形村", 0, 90, 110, WHITE, q)
        arrow(a, m + (y - m) * 0.1, m + (y - m) * 0.86, MINT, 20, seg(u, 0.5, 0.65))
        return a
    if j == 2:
        a = blank()
        for i in range(93):
            x, y = 85 + 82 * (i % 11), 330 + 76 * (i // 11)
            on = seg(u, 0.35 * i / 93, 0.35 * i / 93 + 0.05)
            if i == 48:
                continue
            building(a, x, y + 34, 38, 58 * max(on, 0.05), GREY)
        x, y = 85 + 82 * 4, 330 + 76 * 4
        g = seg(u, 0.4, 0.5)
        house(a, x, y + 34 + 12 * g, 0.42 + 0.75 * g, HIGH, CORAL)
        pulse(a, (x, y - 10), u, MINT, 40 + 55 * g)
        put(a, 60, 130, "93の街", 108, WHITE, 1, "l")
        put(a, 935, 130, "村は1つ", 120, MINT, seg(u, 0.42, 0.54), "r")
        return a
    if j == 3:
        a = blank()
        box(a, 0, 930, 1080, 1080, LAND)
        q = seg(u, 0.35, 0.65)
        store(a, 300, 930, 460, 400, 0.5 * min(u, 0.5), 1 - q, "本店")
        box(a, 640, 760, 1000, 930, GREY)
        poly(a, [(620, 762), (1020, 762), (820, 670)], "#5d5b62")
        put(a, 810, 845, "松本駅", 92, WHITE)
        line(a, [(560, 1000), (1080, 1000)], GREY, 12, halo=False)
        train(a, 1180 - 420 * u, 996, 0, 0.9)
        put(a, 60, 120, "2025年3月", 150, WHITE, 1, "l")
        put(a, 940, 450, "営業終了", 78, WHITE, seg(u, 0.3, 0.45), "r")
        note(a)
        return a
    if j == 4:
        cam = drift(fit(137.81, 36.11, 138.03, 36.27, (60, 160, 920, 960)), u, 0.05)
        a = land(cam)
        city(a, cam, "長野県", "松本市", ICE, 0.45)
        city(a, cam, "長野県", "山形村", CORAL, 1, WHITE)
        m, y = xy(cam, MATSU), xy(cam, YAMA)
        q = seg(u, 0.05, 0.45)
        line(a, [m, y], WHITE, 18, q, DASH)
        dot(a, *m, 22, WHITE)
        put(a, m[0], m[1] - 85, "本店があった所", 84, WHITE)
        p = m + (y - m) * q
        building(a, p[0], p[1], 90, 110, MINT, WHITE)
        put(a, y[0], y[1] + 80, "山形村の店", 100, WHITE, seg(u, 0.4, 0.5))
        put(a, 940, 860, "約8km", 170, MINT, seg(u, 0.35, 0.48), "r")
        return a
    a = blank()
    for i in range(12):
        h = 170 + 60 * ((i * 7) % 5)
        building(a, 45 + 90 * i, 930, 78, h * (0.6 + 0.4 * seg(u, 0.02 * i, 0.02 * i + 0.25)), LAND, ICE if (i + int(u * 9)) % 4 == 0 else None)
    box(a, 0, 930, 1080, 1080, "#5d5b62")
    crowd(a, 1040, u, 7, 0.8)
    put(a, 490, 120, "100万人の街", 140, WHITE)
    ask(a, 490, 360, 330, MINT, 1, u)
    return a
