"""川の上を走る都市高速。根拠は projects/_ideas/expressways-over-rivers/research/findings.md。"""

from kit import *

D = HERE / "out/data"
C_LINE = f"{OSM} から計算 ／ 県の形：国勢調査の境界データ"
C_PLAN = "1958年4月10日 衆議院 建設委員会の会議録"
C_YOKO = "田口俊夫（日本建築学会計画系論文集 2020年3月）"
S_BASE = f"""道路と水面の形　{S_OSM}
{S_PREF}"""

WORKS = {
    "shutoko-over-river": dict(
        probe="F2",
        title="首都高速は、なぜ川の上を走っている？",
        sub="首都高速 ｜ 川と堀の上を測る",
        head="なぜ川の上を走る？",
        lines=[
            ("首都高速は、なぜ、川の上を、走っているのでしょうか？", "首都高速は|なぜ川の上？", SKETCH),
            ("早く、安く造り、土地の買い取りも、減らすためです。", "早く安く造り|買う土地を減らす", C_PLAN),
            ("1958年の計画では、4割を、川に通すつもりでした。", "最初の計画では|約4割が川", C_PLAN),
            ("いまの首都高速を測ると、川や堀の上は、およそ5％です。", "いま測ると|川の上は約5％", C_LINE),
            ("でも、千代田区だけで測ると、3割が、川や堀の上です。", "千代田区では|約3割が川の上", C_LINE),
            ("では、首都高速が、いちばん長く続けて上を走る川は、どこでしょうか？", "いちばん長く|上を走る川は？", OSM),
        ],
        basis=["6 なぜ川の上か", "6 の 2 (早期に完成、事業費を節減、土地収用上の摩擦を避ける)", "6 の 2 (62.5 km のうち 25.53 km、40.8%)",
               "3 答え (314.2 km のうち 16.0 km、5.1%)", "3 読み方 (千代田区 10.3 km のうち 32%)、by-municipality.csv", "4 (横浜の中村川。別の回で答える)"],
        note="計画と、いま測った値は、範囲も数え方も違う。「4割が5%に減った」と言わない",
        description=f"""首都高速が川の上を走る理由と、いま川の上を走る長さの話です。1958年の国会で、東京都の担当者は、計画62.5kmのうち「河川に当る部分」が25.53km、40.8％と説明しました。早く造ること、費用をおさえること、土地の買い取りの争いを避けることが、ねらいでした。

いまの約5％は、首都高速の線（約314km）を測り、川や堀の水面の上を、川にそって100m以上続けて走る所を数えた値です（約16km）。川を横切る橋、海の上、川のすぐ横、埋めた川の跡は入れていません。1958年の計画とは、範囲も数え方も違うので、割合をそのまま比べることはできません。

出典・素材
計画と理由　1958年4月10日 衆議院 建設委員会 会議録 https://kokkai.ndl.go.jp/txt/102804149X02319580410/2
{S_BASE}""",
    ),
    "nakamura-river": dict(
        title="横浜の高速道路は、なぜ中村川の上を約2.6キロも走る？",
        sub="横浜市 ｜ 首都高速 狩場線",
        head="なぜ中村川の上？",
        lines=[
            ("横浜の高速道路は、なぜ、中村川の上を、走るのでしょうか？", "横浜の高速道路|なぜ川の上？", C_LINE),
            ("横浜市が、吉田川の上を通る、もとの計画に反対したからです。", "吉田川の上に|市が反対した", f"田口俊夫（2020年）の論文 ／ {OSM}"),
            ("1968年の計画では、高速道路は、吉田川の上でした。", "1968年の計画は|吉田川の上", C_YOKO),
            ("高速道路は中村川へ移り、吉田川の跡は、公園になりました。", "吉田川の跡は|大通り公園に", C_YOKO),
            ("中村川の上は続けて2.6キロ。6つの街の都市高速で最長です。", "続けて2.6キロ|6つの街で一番", f"1つの路線が続けて走る長さ ／ {OSM} から計算"),
            ("あなたの街の高速道路の下は、昔、川だったでしょうか？", "あなたの街の|高速の下は？", SKETCH),
        ],
        basis=["4 いちばん長く (約 2.6 km)、runs.csv (2590 m)", "8 横浜", "8 横浜 (1968 年 2 月の告示)", "8 横浜", "4 (1つの路線が続けて走る長さ。東横堀川 2.3、日本橋川 2.1、城北川 2.0 km)", "問い"],
        note="中村川の側の暮らしへの影響もあるので、「うまくいった話」と言い切らない",
        description=f"""横浜の首都高速 狩場線が、中村川の上を走る理由の話です。1968年2月、吉田川の上を高架で通る案が、都市計画として告示されました。当時の市長は、高架で通ることに反対し、話し合いの末に、高速道路は中村川の上へ移りました。吉田川の跡は、大通り公園になっています。中村川の川ぞいの暮らしにも、高架の影響があります。

長さは、道路の線を測った値です。川や堀の水面の上を、川にそって続けて走る長さを、首都、阪神、名古屋、広島、福岡、北九州の都市高速で比べました。1つの路線が続けて走る長さです。

出典・素材
計画の移り変わり　田口俊夫の論文（日本建築学会計画系論文集 769号、2020年3月）
{S_BASE}""",
    ),
}


@lru_cache(None)
def data(name):
    return json.loads((D / f"expressways-over-rivers-{name}.json").read_text())


def city_map(cam, w, near):
    """水面と高速道路。w は線の太さ。川の上だけ MINT。"""
    a = blank()
    for g in shapes("prefs-fine").values():
        rings_on(a, cam, g, LAND)
    for g in data(f"water-{near}"):
        rings_on(a, cam, g[:1], WATER)
        rings_on(a, cam, g[1:], LAND)
    return a


def roads(a, cam, w, lit=1.0, only=None):
    for on in (0, 1):
        for route, c, _, p in data("lines"):
            if (c == "川の上") != bool(on) or (only and only not in route):
                continue
            q = xy(cam, p)
            if q[:, 0].max() < 0 or q[:, 0].min() > 1080 or q[:, 1].max() < 0 or q[:, 1].min() > 1080:
                continue
            line(a, q, mix(GREY, MINT, lit) if on else GREY, w + 5 * on, halo=bool(on))


def deck(a, u, x1=1080, y=470, wet=1.0, cars=True):
    """川の上の高架。x1 まで伸びる。wet は水の量。"""
    top = 1080 - 260 * wet
    if wet > 0:
        waves(a, top, u)
    for x in range(120, 1080, 280):
        if x < x1:
            box(a, x - 30, y + 50, x + 30, 1080, HIGH)
            box(a, x - 85, y + 40, x + 85, y + 82, HIGH)
    box(a, 0, y, x1, y + 46, GREY)
    box(a, 0, y - 26, x1, y - 14, GREY)
    if cars:
        for i, c in enumerate((CORAL, ICE, WHITE)):
            x = (i * 400 + u * 520) % 1240 - 90
            if x < x1 - 60:
                car(a, x, y + 2, 1.25, c)


def shutoko_over_river(j, u):
    if j == 0:
        a = blank()
        deck(a, u)
        put(a, 490, 150, "首都高速", 150, WHITE)
        put(a, 490, 960, "川", 160, WHITE)
        ask(a, 820, 690, 280, WHITE, 1, u)
        return a
    if j == 1:
        a = blank()
        for i, (t, c) in enumerate((("早く造る", MINT), ("安く造る", MINT), ("買う土地を減らす", MINT))):
            q = seg(u, 0.04 + 0.16 * i, 0.16 + 0.16 * i)
            put(a, 60, 130 + 150 * i, t, 112, c, q, "l")
        waves(a, 890, u, h=10)
        box(a, 0, 860, 250, 1080, BROWN)
        box(a, 730, 860, 1080, 1080, BROWN)
        for x in (90, 830, 960):
            house(a, x, 862, 0.95)
        w = seg(u, 0.35, 0.9)
        for x in (330, 500, 670):
            if w * 520 > x - 230:
                box(a, x - 16, 660, x + 16, 1080, HIGH)
        box(a, 230, 620, 230 + 520 * max(w, 0.01), 664, GREY)
        if w > 0.3:
            car(a, 230 + 440 * w, 622, 1.0)
        return a
    if j == 2:
        a = blank()
        put(a, 60, 110, "1958年の計画", 104, WHITE, 1, "l")
        cells(a, u, 100, 41, MINT, LAND, 10, 70, 200, 520, 0.05, 0.5, False)
        put(a, 790, 380, f"{40.8 * max(seg(u, 0.05, 0.5), 0.02):.1f}", 160, MINT)
        put(a, 790, 520, "％", 120, WHITE)
        put(a, 790, 655, "が川", 120, WHITE, seg(u, 0.4, 0.55))
        waves(a, 850, u, h=12)
        x = 100 + 800 * u
        box(a, 0, 800, 1080, 822, GREY)
        car(a, x, 802, 0.9)
        put(a, 490, 960, "全部で62.5キロの計画", 84, WHITE)
        return a
    if j == 3:
        cam = drift(fit(139.54, 35.36, 139.95, 35.92, (90, 60, 920, 1050)), u, 0.07)
        a = city_map(cam, 4, "tokyo")
        roads(a, cam, 5, seg(u, 0.1, 0.35))
        put(a, 60, 110, "川や堀の上", 92, MINT, 1, "l")
        number(a, u, 5, "％", 270, 250, MINT, pre="約", end=0.4, x=290)
        put(a, 940, 1000, "全体は約314キロ", 72, WHITE, seg(u, 0.45, 0.6), "r")
        return a
    if j == 4:
        cam = drift(fit(139.728, 35.665, 139.787, 35.708, (50, 200, 960, 1000)), u, 0.08)
        a = city_map(cam, 10, "tokyo")
        city(a, cam, "東京都", "千代田区", mix(LAND, WHITE, 0.22), 1, WHITE)
        for g in data("water-tokyo"):
            rings_on(a, cam, g[:1], WATER)
        roads(a, cam, 11, seg(u, 0.1, 0.4))
        put(a, 60, 110, "千代田区では", 100, WHITE, 1, "l")
        number(a, u, 32, "％", 950, 210, MINT, end=0.45, x=300)
        return a
    a = blank()
    deck(a, u, 1080, 860, 0.35)
    quiz(a, u, ["日本橋川", "中村川", "隅田川"], 190, 215, 112)
    return a


YOKO = (139.606, 35.4275, 139.655, 35.4545)
KANNAI, BANDO = (139.6362, 35.4433), (139.6253, 35.4376)


def nakamura_river(j, u):
    if j in (0, 1):
        cam = drift(fit(*YOKO, (30, 190, 980, 900)), u, 0.05)
        a = city_map(cam, 9, "yokohama")
        roads(a, cam, 10, 1 if j else seg(u, 0, 0.2))
        n, y = xy(cam, (139.6255, 35.4310)), xy(cam, [BANDO, KANNAI])
        if j == 0:
            put(a, 490, 110, "横浜の高速道路", 116, WHITE)
            put(a, n[0], n[1] + 105, "中村川", 112, MINT)
            p = [q for r_, c, w, q in data("lines") if c == "川の上" and w == "中村川"]
            run(a, xy(cam, max(p, key=len)), u * 1.6 % 1)
            ask(a, 780, 880, 260, WHITE, 1, u)
        else:
            line(a, y, CORAL, 16, 1, DASH)
            cross(a, *y.mean(0), 66, CORAL, seg(u, 0.3, 0.45))
            put(a, y[0][0] - 60, y.mean(0)[1] - 130, "吉田川", 112, CORAL)
            arrow(a, y.mean(0) + [30, 95], y.mean(0) + [75, 285], WHITE, 22, seg(u, 0.5, 0.75))
            put(a, n[0], n[1] + 105, "中村川", 112, MINT)
            put(a, 490, 110, "市が高架に反対", 112, WHITE)
            note(a, "点線は吉田川のあった所の目安")
        return a
    if j == 2:
        a = blank()
        waves(a, 850, u)
        put(a, 490, 130, "1968年", 190, WHITE)
        w = 1080 * seg(u, 0.1, 0.8)
        for x in range(0, int(w), 46):
            box(a, x, 520, x + 26, 560, CORAL)
        for x in range(120, 1080, 280):
            if x < w:
                for y in range(570, 1000, 44):
                    box(a, x - 14, y, x + 14, y + 24, CORAL)
        put(a, 490, 380, "高速道路の計画", 104, CORAL)
        put(a, 490, 960, "吉田川", 130, WHITE)
        return a
    if j == 3:
        a = blank()
        box(a, 0, 830, 1080, 1080, "#2f8f78")
        waves(a, 830 + 260 * seg(u, 0.05, 0.4), u)
        for i, x in enumerate((110, 300, 690, 880)):
            q = seg(u, 0.25 + 0.05 * i, 0.45 + 0.05 * i)
            if q > 0.05:
                tree(a, x, 850, 2.3 * q)
        for i in range(3):
            person(a, 180 + 230 * i + 110 * u, 960, 1.1, (WHITE, ICE, CORAL)[i])
        put(a, 490, 120, "吉田川の跡は", 100, WHITE)
        put(a, 490, 290, "大通り公園", 170, MINT, seg(u, 0.3, 0.45))
        return a
    if j == 4:
        a = blank()
        hbars(a, u, [("横浜 中村川", 2.59, "2.6km", MINT), ("大阪 東横堀川", 2.3, "2.3km", GREY), ("東京 日本橋川", 2.1, "2.1km", GREY),
                     ("大阪 城北川", 2.0, "2.0km", GREY)], 90, 240, h=84, size=104, word=80, end=0.6)
        x = 60 + 800 * u
        car(a, x, 1062, 0.75)
        return a
    a = blank()
    deck(a, u, 1080, 520, 0.9 * (0.5 + 0.5 * math.sin(u * 9)))
    ask(a, 490, 250, 380, WHITE, 1, u)
    return a
