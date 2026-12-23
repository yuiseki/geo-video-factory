"""使われなくなった高速道路。根拠は projects/_ideas/abandoned-expressways/research/findings.md。"""

from kit import *

C_LIST = "会社・会計検査院の資料と報道から集計"
C_50 = "高速道路調査会「高速道路50年の歩み」"
C_CURVE = f"古い道：国土地理院の空中写真から計測 ／ {OSM}"
S_50 = "名神高速道路の改良　高速道路調査会「高速道路50年の歩み」第4章"

WORKS = {
    "closed-expressways": dict(
        title="使われなくなった高速道路は、日本にいくつある？",
        sub="全国の高速道路 ｜ 役目を終えた道",
        head="いくつある？",
        lines=[
            ("造ったのに、使われなくなった高速道路は、日本に、いくつあるでしょうか？", "使われなくなった|高速道路はいくつ", SKETCH),
            ("車が走る本線は、少なくとも3か所。合わせて、およそ5キロです。", "本線は少なくとも|3か所 約5キロ", f"会社の資料など ／ {C_PREF}"),
            ("そのうち2か所は、名神と中央道の、カーブを直した跡です。", "名神と中央道は|カーブを直した跡", C_LIST),
            ("もう1つは、銀座のまわりの道路。2025年に、廃止されました。", "銀座の道は|2025年に廃止", "東京高速道路株式会社の発表 ／ 模式図"),
            ("ほかに、出入口など、閉じた施設が、少なくとも9か所あります。", "閉じた施設も|少なくとも9か所", C_LIST),
            ("では、名神高速道路は、なぜ、途中で道を変えたのでしょうか？", "名神高速道路は|なぜ道を変えた？", SKETCH),
        ],
        basis=["1 数と長さ、list.csv (counted=yes が12件、本線3)", "1 (1,960 + 1,310 + 約2,000 = 約5,270 m)", "2 今須、3 談合坂", "4 KK線 (2025年4月5日に廃止。公式の約2 km)",
               "1 (丁 閉じた施設 9、A と B の根拠だけ)", "2 (別の回で答える)"],
        note="全国を網羅した公式の一覧は無いので「少なくとも」を落とさない。新しい廃止が無いかを公開の前に見る",
        description=f"""いちど造って使われたのに、役目を終えた高速道路を数えました（2026年12月に調べた分）。本線は3か所で、名神高速道路の今須（岐阜県関ケ原町、約1,960m）、中央自動車道の談合坂（山梨県上野原市、約1,310m）、東京高速道路（KK線、東京都中央区ほか、約2km）です。ほかに、出入口やパーキングエリアなど、閉じた施設が9か所あります。

全国を網羅した公式の一覧は見つからなかったので、「少なくとも」の数です。場所を移した施設と、二次的な資料にしか無い施設は、入れていません。今須と談合坂の長さは、空中写真から測りました。東京高速道路は、会社が造った自動車専用の道路で、国の高速自動車国道ではありません。

出典・素材
{S_50}
談合坂の改良　NEXCO中日本 事後評価の資料
東京高速道路の廃止　東京高速道路株式会社の発表（2025年2月14日）
閉じた施設　会計検査院 平成24年度決算検査報告、NEXCO東日本と首都高速道路の発表、乗りものニュース、トラベル Watch
{S_PREF}""",
    ),
    "meishin-curve": dict(
        title="名神高速道路は、なぜ関ケ原で14年後に道を変えた？",
        sub="岐阜県関ケ原町 ｜ 名神高速道路",
        head="なぜ道を変えた？",
        lines=[
            ("名神高速道路は、なぜ、関ケ原で、道を変えたのでしょうか？", "名神高速道路は|なぜ道を変えた？", C_CURVE),
            ("前後の区間よりも、カーブと坂の条件が、厳しかったからです。", "カーブと坂が|前後より厳しい", f"「高速道路50年の歩み」 ／ 国土地理院 ／ {OSM}"),
            ("測ってみると、カーブの半径は、およそ2倍に広がり、ゆるくなりました。", "カーブの半径が|約2倍に", C_CURVE),
            ("2.9キロの区間は、2.5キロに縮みました。", "2.9キロの区間が|2.5キロに", C_50),
            ("使わなくなった道は、2017年には、雪に備える基地になっていました。", "古い道の跡は|雪に備える基地に", "乗りものニュース（2017年9月、会社の説明）"),
            ("では、使われなくなった高速道路は、日本に、いくつあるでしょうか？", "使われない高速|日本にいくつ？", SKETCH),
        ],
        basis=["2 今須 (1964-04-12 から 1978-10-02、14年5か月)", "2 (曲線半径や縦断勾配など線形条件が厳しく)", "2 (昔 237 m、今 500 m。前後200mの向きの変化)", "2 (公式の 2.9km が 2.5km に短縮)",
               "7 (雪氷対策の基地、チェーン脱着場、ヘリポート。報道、2017年の会社の説明)", "1 (別の回で答える)"],
        note="事故の話には触れない。古い道への立ち入りをすすめない",
        description=f"""名神高速道路の今須（岐阜県関ケ原町）の区間は、1964年4月12日に開通し、1978年10月2日に新しい道へ切り替わりました。公式の記録は、前後の区間よりカーブの半径や坂などの条件が厳しかったため、改良して2.9kmの区間を2.5kmに縮めた、と書いています。

カーブの半径は、いちばん急な所を測った目安で、古い道が約240m、いまの道が約500mです。古い道の形は1974〜1978年の空中写真を手でなぞり、いまの道はOpenStreetMapの線を使いました。古い道の跡は、2017年の会社の説明では、雪の対策の基地などに使われていました。中へ入ることはできません。

出典・素材
{S_50} https://www.express-highway.or.jp/Portals/0/images/company/document/50th/09_50ayumi4.pdf
古い道の形　国土地理院の空中写真（1974〜1978年）をなぞって作成
いまの道の形　{S_OSM}
跡の使われ方　乗りものニュース https://trafficnews.jp/post/78525/2""",
    ),
}


@lru_cache(1)
def imasu():
    d = json.loads((HERE / "out/data/abandoned-expressways-imasu.json").read_text())
    return np.array(d["old"]), [np.array(p) for p in d["new"]]


def highway(a, y, q=1.0, color=GREY, barrier=0.0):
    """手前へ続く高速道路と、行き止まりの柵。"""
    poly(a, [(420, y), (560, y), (980, 1080), (0, 1080)], mix(LAND, color, q))
    for i in range(6):
        t0, t1 = (i / 6) ** 1.6, ((i + 0.5) / 6) ** 1.6
        w0, w1 = 3 + 14 * t0, 3 + 14 * t1
        y0, y1 = y + (1080 - y) * t0, y + (1080 - y) * t1
        poly(a, [(490 - w0, y0), (490 + w0, y0), (490 + w1, y1), (490 - w1, y1)], WHITE)
    if barrier > 0:
        h = 90 * barrier
        box(a, 170, 850 - h, 810, 850, HIGH)
        for x in range(170, 800, 128):
            poly(a, [(x, 850), (x + 64, 850), (x + 110, 850 - h), (x + 46, 850 - h)], CORAL)


def closed_expressways(j, u):
    if j == 0:
        a = blank()
        highway(a, 430, 0.5, GREY, seg(u, 0.15, 0.4))
        mountain(a, 210, 432, 560, 190)
        mountain(a, 800, 432, 620, 230)
        put(a, 490, 110, "使われない高速", 126, WHITE)
        ask(a, 490, 610, 330, WHITE, 1, u)
        return a
    if j == 1:
        cam = drift(fit(135.9, 34.5, 140.4, 36.5, (40, 330, 950, 960)), u, 0.05)
        a = land(cam)
        for i, (n, p, dx, dy) in enumerate((("今須", (136.445, 35.3465), 0, -80), ("談合坂", (139.079, 35.633), -20, -80), ("銀座", (139.7645, 35.6735), 0, 95))):
            x, q = xy(cam, p), seg(u, 0.05 + 0.12 * i, 0.15 + 0.12 * i)
            pin(a, x, "", q=q, color=CORAL)
            put(a, x[0] + dx, x[1] + dy, n, 92, WHITE, q)
        pulse(a, xy(cam, (136.445, 35.3465)), u)
        put(a, 60, 130, "本線は3か所", 130, CORAL, 1, "l")
        put(a, 60, 285, "合わせて約5km", 104, WHITE, seg(u, 0.45, 0.6), "l")
        return a
    if j == 2:
        a = blank()
        t = np.linspace(0, 1, 80)
        for i, (n, amp) in enumerate((("名神 今須", 200), ("中央道 談合坂", 130))):
            y = 330 + 450 * i
            old = np.stack([70 + 850 * t, y + 60 - amp * np.sin(math.pi * t) ** 2 + 45 * np.sin(6 * t)], 1)
            new = np.stack([70 + 850 * t, y + 60 - amp * 0.3 * np.sin(math.pi * t) ** 2 + 45 * np.sin(6 * t)], 1)
            line(a, old, mix(GREY, CORAL, 1), 24, 1, DASH)
            line(a, new, MINT, 24, seg(u, 0.1 + 0.25 * i, 0.4 + 0.25 * i))
            put(a, 60, y + 175, n, 100, WHITE, 1, "l")
        run(a, np.stack([70 + 850 * t, 390 - 60 * np.sin(math.pi * t) ** 2 + 45 * np.sin(6 * t)], 1), u, WHITE)
        put(a, 930, 70, "点線が昔の道", 72, CORAL, 1, "r")
        note(a, SKETCH, 940, 1030, "r")
        return a
    if j == 3:
        a = blank()
        for x, h in ((80, 430), (210, 560), (345, 380), (640, 470), (770, 600), (900, 420)):
            building(a, x, 800, 110, h, mix(GREY, BG, 0.35))
        box(a, 0, 760, 1080, 830, GREY)
        for x in range(80, 1080, 200):
            box(a, x - 24, 830, x + 24, 1080, HIGH)
        stop = seg(u, 0.45, 0.6)
        if stop < 1:
            for i in range(3):
                x = i * 380 - 150 + 900 * u
                if x < 1100:
                    car(a, x, 764, 1.1, (CORAL, ICE, WHITE)[i])
        for i in range(5):
            q = seg(u, 0.55 + 0.05 * i, 0.68 + 0.05 * i)
            if q > 0.05:
                person(a, 130 + 175 * i + 40 * u, 762, 1.15 * q, MINT)
        put(a, 490, 110, "2025年", 190, WHITE)
        put(a, 490, 920, "約2キロを廃止", 130, CORAL, seg(u, 0.3, 0.45))
        note(a, "跡は歩く人の広場になる計画", 490, 1030, "m")
        return a
    if j == 4:
        a = blank()
        put(a, 490, 110, "閉じた施設", 130, WHITE)
        put(a, 490, 960, "少なくとも9か所", 116, CORAL, seg(u, 0.45, 0.6))
        for i in range(9):
            x, y = 190 + 300 * (i % 3), 310 + 205 * (i // 3)
            box(a, x - 115, y - 75, x + 115, y + 75, "#2f8f78")
            if i < 3 or i == 8:  # 出入口と橋
                arrow(a, (x - 60, y + 45), (x + 50, y - 45), WHITE, 13)
            else:
                put(a, x, y, "P", 116, WHITE)
            cross(a, x, y, 84, CORAL, seg(u, 0.05 + 0.05 * i, 0.12 + 0.05 * i), 18)
        dot(a, 70 + 860 * u, 850, 12, WHITE)
        return a
    a = blank()
    t = np.linspace(0, 1, 100)
    p = np.stack([60 + 880 * t, 700 - 330 * np.sin(math.pi * t) ** 3], 1)
    line(a, p, CORAL, 40, 1)
    x = cut(p, 0, max(u, 0.01))[-1]
    car(a, *(x + [0, 6]), 1.2, ICE)
    put(a, 490, 120, "名神高速道路", 140, WHITE)
    ask(a, 490, 600, 320, WHITE, 1, u)
    put(a, 490, 920, "開通から14年", 130, MINT)
    return a


def meishin_curve(j, u):
    old, new = imasu()
    if j in (0, 1):
        cam = drift(fit(136.433, 35.3415, 136.4535, 35.3545, (20, 230, 980, 960)), u + j, 0.04)
        a = blank()
        box(a, 0, 0, 1080, 1080, LAND)
        if j == 1:
            for p in new:
                line(a, xy(cam, p), MINT, 22, seg(u, 0.35, 0.7), halo=False)
        line(a, xy(cam, old), CORAL, 26, 1 if j else max(seg(u, -0.6, 0.35), 0.02))
        run(a, xy(cam, old), u if j == 0 else (u * 1.5) % 1)
        put(a, 490, 110, "昔の名神高速道路" if j == 0 else "カーブが急だった", 112, CORAL)
        if j == 0:
            ask(a, 720, 870, 280, WHITE, 1, u)
        else:
            put(a, 930, 960, "いまの道", 116, MINT, seg(u, 0.6, 0.75), "r")
        return a
    if j == 2:
        a = blank()
        for i, (n, v, c) in enumerate((("昔", 237, CORAL), ("いま", 500, MINT))):
            q = seg(u, 0.05 + 0.25 * i, 0.35 + 0.25 * i)
            rr = v * 1.12
            t = np.linspace(math.pi * 0.98, math.pi * 0.02, 90)
            p = np.stack([490 + rr * 0.8 * np.cos(t), 860 - rr * np.sin(t)], 1)
            line(a, p, c, 34, max(q, 0.01))
            if q > 0.98:
                run(a, p, (u * 2) % 1, WHITE)
        put(a, 490, 760, "昔 約240m", 88, CORAL)
        put(a, 490, 455, "いま 約500m", 100, MINT, seg(u, 0.4, 0.55))
        put(a, 490, 110, "カーブの半径", 124, WHITE)
        put(a, 490, 960, "約2倍ゆるい", 140, MINT, seg(u, 0.6, 0.72))
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.35, 0.7)
        for i, (n, v, c) in enumerate((("昔の道", 2.9, CORAL), ("いまの道", 2.5, MINT))):
            y = 330 + 400 * i
            put(a, 60, y - 130, n, 96, WHITE, 1, "l")
            put(a, 930, y - 130, f"{v}km", 136, c, 1 if i == 0 else seg(u, 0.3, 0.45), "r")
            w = 860 * v / 2.9 * (seg(u, 0, 0.3) if i == 0 else q)
            box(a, 60, y, 60 + max(w, 4), y + 110, c)
            for x in range(80, int(60 + w) - 50, 110):
                box(a, x, y + 50, x + 55, y + 60, WHITE)
            car(a, 100 + max(w - 90, 0) * (u if i == 0 else q), y + 58, 0.8, ICE)
        put(a, 490, 960, "約400m短く", 140, WHITE, seg(u, 0.7, 0.82))
        return a
    if j == 4:
        a = blank()
        mountain(a, 200, 700, 700, 420, mix(GREEN, WHITE, 0.45), True)
        mountain(a, 780, 700, 800, 520, mix(GREEN, WHITE, 0.45), True)
        box(a, 0, 700, 1080, 1080, HIGH)
        box(a, 0, 790, 1080, 930, GREY)
        x = -100 + 750 * u
        box(a, x - 130, 760, x + 90, 850, MINT)  # 除雪車
        box(a, x + 20, 690, x + 90, 770, ICE)
        poly(a, [(x + 95, 730), (x + 160, 760), (x + 160, 880), (x + 95, 880)], CORAL)
        for k in (-80, 40):
            dot(a, x + k, 862, 34, BG)
        for i in range(90):
            sx, sy = (i * 397 % 1080 + 60 * math.sin(u * 5 + i)) % 1080, (i * 211 + 500 * u * (1 + i % 3 * 0.3)) % 1080
            dot(a, sx, sy, 4 + i % 4, WHITE, 0)
        put(a, 490, 120, "2017年の古い道", 116, WHITE)
        put(a, 490, 1000, "雪に備える基地", 118, CORAL)
        return a
    a = blank()
    highway(a, 480, 0.5, GREY, 1)
    ask(a, 490, 290, 360, WHITE, 1, u)
    put(a, 490, 970, "日本にいくつ？", 128, MINT)
    x = 200 + 580 * (0.5 + 0.5 * math.sin(u * 7))
    dot(a, x, 740, 22, CORAL if int(u * 12) % 2 else WHITE)
    return a
