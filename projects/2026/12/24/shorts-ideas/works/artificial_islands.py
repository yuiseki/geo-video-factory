"""人工島に住む人、福岡のアイランドシティ、神戸の高倉山。根拠は projects/_ideas/artificial-islands/research/findings.md。"""

from kit import *

C_POP = f"令和7年国勢調査を加工 ／ {OSM}"
C_FUK = "福岡市の事業計画 ／ 土木学会論文集B3（2013年）"
C_KOBE = "神戸市歴史公文書館"
S_KOBE = "神戸の山と海の工事　神戸市歴史公文書館 https://www.kobe-city-archives.jp/modern_history/archive/detail/history_24/ 、https://www.kobe-city-archives.jp/modern_history/archive/detail/history_25/"
S_POP = "人口　令和7年・令和2年国勢調査（総務省統計局、e-Stat）を加工"

WORKS = {
    "island-people": dict(
        title="海を埋めて造った日本の人工島には、何人が住んでいる？",
        sub="全国の人工島 141 ｜ 2025年",
        head="何人が住んでいる？",
        lines=[
            ("海を埋めて造った、日本の人工島には、何人が住んでいるでしょうか？", "日本の人工島に|何人が住む？", SKETCH),
            ("東京の運河で切れた埋立地も入れて、およそ38万人です。", "運河の埋立地も入れ|およそ38万人", C_POP),
            ("岸から100メートル以上離れた島だけなら、13万人ほどです。", "100m以上離れた島|だけなら13万人", C_POP),
            ("38万人のうち、7割は、東京の人工島に住んでいます。", "38万人のうち|7割は東京", C_POP),
            ("141の人工島で、100人以上が住むのは、37だけです。", "141の島のうち|100人以上は37", C_POP),
            ("では、神戸の海に造った人工島の土は、どこから来たでしょうか？", "神戸の人工島の土|どこから来た？", OSM),
        ],
        basis=["1", "1 (384,807 人)", "1 の水の幅で狭めた数、親の点検 (134,893 人)", "1 (東京 71%)", "1 (100 人以上は 37 島)", "同じ企画の kobe-mountain へつなぐ"],
        note="",
        description=f"""明治のあとに海を埋めて造り、四方が海か運河の水に囲まれた、広さ0.1平方キロ以上の陸を「人工島」と決めて数えました。全国に141あり、2025年の国勢調査から計算すると約38万5千人が住んでいます。公式の決まりではなく、自分で決めた数え方です。

豊洲や月島のように、狭い運河で切れた埋立地も入っています。岸から100m以上離れた島だけにしぼると、約13万5千人です。陸続きの埋立地と、自然の島を広げた所は数えていません。

出典・素材
{S_POP}
島の形　{S_OSM}""",
    ),
    "island-city": dict(
        title="福岡のアイランドシティは、なぜ陸続きの計画をやめて島になった？",
        sub="福岡市 アイランドシティ ｜ 博多湾",
        head="なぜ島になった？",
        lines=[
            ("福岡のアイランドシティは、なぜ、陸につなげずに、島になったのでしょう？", "アイランドシティ|なぜ島になった？", OSM),
            ("すぐそばに広がる、和白干潟に、気を配ったからです。", "そばの干潟に|気を配った", C_FUK),
            ("1978年の計画では、陸とつながった、埋立地でした。", "はじめの計画は|陸続きだった", f"{C_FUK} ／ {SKETCH}"),
            ("1989年に、間に海を残す、島の形へ変わりました。", "1989年に|島の形へ変更", f"{C_FUK} ／ {SKETCH}"),
            ("2025年には、ほぼ計画どおりの、1万8000人が住んでいます。", "ほぼ計画どおり|1万8000人", "福岡市の事業計画 ／ 令和7年国勢調査を加工"),
            ("海を埋めるなら、陸につなげますか？それとも、海を残しますか？", "陸につなげる？|海を残す？", SKETCH),
        ],
        basis=["3 の 2 (鳥と干潟)", "3 の 2 (平成元年に和白干潟へ配慮して島へ変えた)", "3 の 2 (昭和 53 年に陸続きの計画)", "3 の 2 (平成元年)",
               "2 (計画 約 18,000 人、2025 年 17,966 人)", "問いかけ"],
        note="",
        description=f"""福岡市の博多湾にあるアイランドシティは、1978年（昭和53年）には陸続きの埋立地として計画されていました。1989年（平成元年）に、近くの和白干潟へ配慮して、岸との間に海を残す島の形に変わりました。工事が始まったのは1994年です。

計画の人口は約18,000人、2025年の国勢調査では17,966人です。計画の形を示す図は模式図です。和白干潟の場所は目安です。

出典・素材
計画と移り変わり　福岡市 https://www.city.fukuoka.lg.jp/kowan/jigyokanri/islandcity/top.html 、土木学会論文集B3 69巻2号（2013年）
{S_POP}
島の形　{S_OSM}""",
    ),
    "kobe-mountain": dict(
        title="神戸の海に人工島を造るため、高倉山は何メートル削る計画だった？",
        sub="神戸市 須磨 ｜ 山から海へ",
        head="何メートル削る計画？",
        lines=[
            ("海に島を造るため、神戸の高倉山は、何メートル削る計画だった？", "神戸の高倉山|何メートル削る計画？", SKETCH),
            ("291メートルの山を、140メートル、切り下げる計画でした。", "291mの山を|140m低くする", f"{C_KOBE} ／ {SKETCH}"),
            ("削った土は、ベルトコンベヤーと船で、海へ運びました。", "ベルトコンベヤーと|船で海へ", f"{C_KOBE} ／ {SKETCH}"),
            ("ポートアイランドは、はじめの工事だけで、土が8000万立方メートル。", "ポートアイランドに|8000万立方m", f"{C_KOBE} ／ {OSM}"),
            ("土を取ったあとの山は、須磨の、大きな団地になりました。", "削ったあとの山は|団地になった", f"神戸市交通局の資料 ／ {SKETCH}"),
            ("みなさんの街の埋立地は、どこの土で、できているでしょうか？", "あなたの街の埋立地|どこの土？", SKETCH),
        ],
        basis=["4 (山の土)", "4 (高倉山 291 m を 140 m 切り下げる計画)", "4 (ベルトコンベヤーと船)", "4 (1 期は 443 ha に 8000 万 m3)", "4 (土を取った須磨の団地)", "問いかけ"],
        note="140mは計画の数字。土の行き先を島と1対1で結ばない。",
        description=f"""神戸では、須磨の山を削り、その土で海を埋めて人工島を造りました。高倉山は、291mの山を140m切り下げる計画で、4,000万立方メートルを削りました。土はベルトコンベヤーと船で運びました。

ポートアイランドのはじめの工事（1期）は、443ヘクタールに8,000万立方メートルの土を使いました。高倉山の土がどの島にどれだけ使われたかは、確かめていません。土を取ったあとの須磨には、高倉台などの団地ができました。山と団地の図は模式図です。

出典・素材
{S_KOBE}
須磨の団地　神戸市交通局 https://kotsu.city.kobe.lg.jp/wp-content/uploads/11chapter7.pdf
島の形　{S_OSM}""",
    ),
}


@lru_cache(1)
def isles():
    d = json.loads((HERE / "out/data/artificial-islands-all.json").read_text())
    return [dict(x, g=[np.array(q) for q in x["g"]]) for x in d]


@lru_cache(1)
def coasts():
    d = json.loads((HERE / "out/data/artificial-islands-coast.json").read_text())
    return {k: [(o, np.array(g)) for o, g in v] for k, v in d.items()}


def shore(name, cam):
    """OpenStreetMap の海岸線で描いた、海と陸。"""
    a = blank()
    sea = mix(WATER, BG, 0.4)
    a[:] = sea
    for outer, g in coasts()[name]:
        rings_on(a, cam, [g], LAND if outer else sea)
    return a


def apart(a, x, y, h, w=110):
    building(a, x, y, w, h, HIGH, WATER)


def bank(a, x0, x1, y, h=70, color=GREY):
    """水から出た四角い島 (横から)。"""
    poly(a, [(x0, y - h), (x1, y - h), (x1 + 30, y + 60), (x0 - 30, y + 60)], color)


def island_people(j, u):
    if j == 0:
        a = blank()
        bank(a, 130, 850, 800)
        for i, h in enumerate((210, 330, 270, 390, 240)):
            apart(a, 210 + 140 * i, 732, h * (0.55 + 0.45 * seg(u, 0.05 * i, 0.3 + 0.05 * i)))
        waves(a, 800, u)
        put(a, 490, 110, "日本の人工島", 140)
        put(a, 360, 950, "何人", 190, MINT)
        ask(a, 730, 950, 220, WHITE, 1, u)
        return a
    if j == 1:
        cam = drift(fit(139.745, 35.61, 139.83, 35.685, (30, 120, 950, 1020)), u, 0.06)
        a = shore("tokyo", cam)
        got = sorted([x for x in isles() if x["name"].startswith("東京") and x["p"] >= 100], key=lambda x: -x["lat"])
        for i, x in enumerate(got):
            rings_on(a, cam, x["g"], "#2f8f78", seg(u, 0.02 * i, 0.1 + 0.02 * i), MINT, 3)
        for n, p in (("豊洲", (139.7955, 35.654)), ("月島", (139.784, 35.6655))):
            put(a, *xy(cam, p), n, 84)
        number(a, u, 38, "万人", 850, 250, MINT, pre="約")
        note(a, "全国の合計。地図は東京の例", 60, 1025)
        return a
    if j == 2:
        a = blank()
        rows = [("全部", 38.5, "38万人", GREY), ("離れた島", 13.5, "13万人", MINT)]
        vbars(a, u, rows, 730, 330, 280, 130, 100)
        waves(a, 930, u, WATER, 8)
        poly(a, [(0, 1000), (0, 870), (150, 870), (210, 1000)], LAND)
        bank(a, 660, 860, 940, 60)
        apart(a, 760, 882, 1, 1)
        arrow(a, (210, 900), (610, 900), CORAL, 12, seg(u, 0.2, 0.45))
        waves(a, 945, u, WATER, 8)
        put(a, 420, 1000, "100m以上", 92, CORAL)
        put(a, 60, 80, "人工島に住む人", 104, WHITE, 1, "l")
        return a
    if j == 3:
        a = blank()
        pie(a, 490, 590, 380, 0.71, MINT, LAND, seg(u, 0.0, 0.45))
        t = 2 * math.pi * u
        put(a, 640, 620, "東京", 170, WHITE)
        put(a, 640, 800, "7割", 200, WHITE, seg(u, 0.3, 0.45))
        put(a, 290, 400, "ほか", 104, GREY)
        dot(a, 490 + 410 * math.sin(t), 590 - 410 * math.cos(t), 14, WHITE)
        put(a, 60, 80, "人工島に住む人", 104, WHITE, 1, "l")
        return a
    if j == 4:
        a = blank()
        number(a, u, 37, "島", 140, 240)
        n = 37 * seg(u, 0.05, 0.5)
        for i in range(141):
            x, y = 70 + 56 * (i % 16), 385 + 72 * (i // 16)
            on = i < n
            box(a, x - 22, y, x + 22, y + 22, MINT if on else LAND)
            if on:
                k = 4 * math.sin(u * 20 + i) if u > 0.5 else 0
                box(a, x - 12, y - 24 - k, x + 12, y, HIGH)
        note(a, "0.1km²以上の人工島。四角1つ = 1島", 60, 285)
        return a
    cam = drift(fit(135.05, 34.58, 135.36, 34.80, (30, 100, 950, 1000)), u, 0.06)
    a = shore("kobe", cam)
    for x in isles():
        if x["name"].startswith("神戸"):
            rings_on(a, cam, x["g"], MINT)
    p = xy(cam, (135.219, 34.666))
    put(a, p[0] - 30, p[1] + 150, "神戸の人工島", 116)
    for i, s in enumerate(((135.12, 34.76), (135.24, 34.78), (135.1, 34.66))):
        q = xy(cam, s)
        arrow(a, q, q + (p - q) * 0.62, CORAL, 18, seg(u, 0.05 + 0.12 * i, 0.3 + 0.12 * i))
    put(a, 490, 110, "土はどこから？", 126)
    ask(a, *p, 200, WHITE, 1, u)
    return a


FUK = fit(130.375, 33.635, 130.455, 33.705, (30, 130, 950, 1010))


def bay(a, u, joined, q=1.0):
    """上から見た、岸と埋立地の模式図。joined は陸続きの割合。"""
    a[:] = mix(WATER, BG, 0.4)
    x = np.linspace(0, 1080, 60)
    poly(a, np.vstack([np.stack([x, 790 + 26 * np.sin(x / 120)], 1), [(1080, 1080), (0, 1080)]]), LAND)
    y = 720 - 190 * (1 - joined)
    poly(a, [(230, 300 - 90 * (1 - joined)), (750, 260 - 90 * (1 - joined)), (790, y), (210, y + 20)], MINT, q)
    if joined > 0.02:
        poly(a, [(210, y + 15), (790, y - 5), (800, 830), (200, 830)], MINT, joined)


def bird(a, x, y, s, u):
    k = 26 * math.sin(u * 40 + x)
    line(a, [(x - 52 * s, y - k * s), (x, y), (x + 52 * s, y - k * s)], WHITE, max(3, int(12 * s)), halo=False)


def island_city(j, u):
    if j in (0, 1):
        cam = drift(FUK, u, 0.06)
        a = shore("fukuoka", cam)
        for x in isles():
            if x["name"] == "福岡 アイランドシティ":
                rings_on(a, cam, x["g"], MINT)
        c = xy(cam, (130.4125, 33.662))
        if j == 0:
            put(a, 490, 100, "アイランドシティ", 112)
            ask(a, c[0], c[1], 360, WHITE, seg(u, 0.05, 0.2), u)
            put(a, 490, 975, "なぜ陸から離れた？", 100)
            return a
        w = xy(cam, (130.4265, 33.6885))
        pulse(a, w, u, ICE, 90)
        put(a, 380, 110, "和白干潟", 170, ICE)
        arrow(a, (490, 205), (w[0] - 40, w[1] - 100), ICE, 14, seg(u, 0.05, 0.3))
        for i in range(5):
            bird(a, w[0] - 170 + 85 * i + 30 * math.sin(u * 6 + i), w[1] + 25 * math.cos(u * 8 + 2 * i), 0.8, u)
        put(a, c[0], c[1] + 40, "島", 170, WHITE)
        note(a, "干潟の場所は目安")
        return a
    if j in (2, 3):
        a = blank()
        f = 1 if j == 2 else 1 - seg(u, 0.2, 0.5)
        bay(a, u, f, seg(u, 0, 0.3) if j == 2 else 1)
        put(a, 490, 110, "1978年の計画" if j == 2 else "1989年に変更", 128)
        put(a, 490, 930, "岸", 120)
        if j == 2:
            put(a, 500, 540, "陸続き", 170, WHITE, seg(u, 0.25, 0.4))
            t = seg(u, 0.4, 1)
            car(a, 500, 830 - 130 * t, 0.8)
        else:
            put(a, 500, 380, "島", 200, WHITE, seg(u, 0.4, 0.52))
            put(a, 490, 680, "海を残す", 130, ICE, seg(u, 0.45, 0.58))
            for i in range(4):
                bird(a, (150 + 230 * i + 160 * u) % 1000, 610 + 20 * math.sin(u * 9 + i), 0.6, u)
        return a
    if j == 4:
        a = blank()
        rows = [("計画", 18000, "1万8000人", GREY), ("2025年", 17966, "1万7966人", MINT)]
        put(a, 490, 85, "アイランドシティの人口", 84)
        hbars(a, u, rows, 230, 330, h=130, size=112, word=76, end=0.5)
        for i in range(12):
            person(a, 65 + 78 * i, 1010 - 9 * abs(math.sin(u * 14 + i)), 0.8, MINT if i / 12 < u * 2 else LAND)
        return a
    a = blank()
    k = seg(math.sin(u * 2 * math.pi * 1.5), -0.5, 0.5)
    bay(a, u, k)
    put(a, 490, 110, "つなげる？残す？", 108)
    ask(a, 500, 460, 300, WHITE, 1, u)
    put(a, 490, 940, "岸", 120)
    return a


def peak(a, cutm, x=490, y=880, k=2.2, color=GREEN, w=820):
    """291 m の山。cutm メートル削った形。"""
    h = 291 * k
    c = cutm * k
    f = c / h
    if f < 0.02:
        poly(a, [(x - w / 2, y), (x + w / 2, y), (x + 30, y - h), (x - 30, y - h)], color)
    else:
        e = 30 + (w / 2 - 30) * f
        poly(a, [(x - w / 2, y), (x + w / 2, y), (x + e, y - h + c), (x - e, y - h + c)], color)


def kobe_mountain(j, u):
    a = blank()
    if j == 0:
        peak(a, 0, y=900, k=1.9)
        for i in range(5):
            tree(a, 260 + 115 * i, 890 - (0 if i in (0, 4) else 60), 0.9, "#2f8f78")
        put(a, 490, 110, "神戸の高倉山", 140)
        x = 740 - 60 * abs(math.sin(u * 9))
        line(a, [(960, 480), (x + 90, 400), (x, 500)], CORAL, 26)
        poly(a, [(x - 50, 480), (x + 40, 480), (x + 20, 560), (x - 40, 560)], CORAL)
        put(a, 300, 990, "何m", 170, MINT)
        ask(a, 640, 980, 190, WHITE, 1, u)
        put(a, 480, 640, "削る", 130, WHITE, seg(u, 0.1, 0.25))
        return a
    if j == 1:
        q = seg(u, 0.1, 0.5)
        peak(a, 0, color=LAND)
        peak(a, 140 * q)
        y0, y1 = 880 - 291 * 2.2, 880 - 151 * 2.2
        line(a, [(560, y0), (950, y0)], WHITE, 6, 1, DASH, False)
        put(a, 60, y0 + 30, "291m", 130, WHITE, 1, "l")
        arrow(a, (880, y0 + 6), (880, y0 + 6 + (y1 - y0) * max(q, 0.06)), CORAL, 18)
        put(a, 930, 100, f"−{140 * q:.0f}m", 190, CORAL, 1, "r")
        put(a, 490, 740, "高倉山", 130)
        for i in range(3):
            f = (u * 2 + i / 3) % 1
            car(a, 180 + 640 * f, 960, 0.6, CORAL)
        note(a, "計画の数字。形は模式図")
        return a
    if j == 2:
        poly(a, [(0, 850), (0, 300), (170, 300), (430, 850)], GREEN)
        p = np.array([(150, 330), (430, 640), (640, 640)], float)
        waves(a, 860, u)
        line(a, p, GREY, 34)
        for i in range(12):
            e = cut(p, 0, max((u * 1.2 + i / 12) % 1, 0.01))[-1]
            dot(a, e[0], e[1] - 30, 19, BROWN, 0)
        for x in (450, 620):
            line(a, [(x, 660), (x, 860)], GREY, 16, halo=False)
        for i in range(3):
            dot(a, 675 + 14 * i, 670 + 130 * ((u * 5 + i / 3) % 1), 14, BROWN, 0)
        s = 745 + 110 * seg(u, 0.5, 1)
        poly(a, [(s - 95, 815), (s + 60, 815), (s - 15, 760)], BROWN)
        ship(a, s, 860, 0.95)
        waves(a, 872, u)
        put(a, 930, 120, "山の土を海へ", 124, WHITE, 1, "r")
        put(a, 930, 540, "ベルトコンベヤー", 84, WHITE, 1, "r")
        return a
    if j == 3:
        a[:] = mix(WATER, BG, 0.4)
        x = next(x for x in isles() if x["name"] == "神戸 ポートアイランド")
        cam = drift(fit(135.196, 34.648, 135.242, 34.684, (90, 380, 890, 1040)), u, 0.05)
        q = seg(u, 0.0, 0.45)
        rings_on(a, cam, x["g"], BROWN, 0.25 + 0.75 * q, MINT, 6)
        number(a, u, 8000, "万m³", 230, 230, WHITE)
        put(a, 490, 80, "はじめの工事で", 100)
        c = xy(cam, (135.2165, 34.667))
        put(a, c[0], c[1], "ポートアイランド", 100)
        note(a, "形はいまの島の全体", y=1025)
        for i in range(6):
            f = (u * 3 + i / 6) % 1
            dot(a, 300 + 70 * i, 400 + 130 * f, 15 * (1 - f) + 3, BROWN, 0)
        return a
    if j == 4:
        peak(a, 140, y=900)
        y = 900 - 151 * 2.2
        for i in range(5):
            q = seg(u, 0.05 + 0.09 * i, 0.17 + 0.09 * i)
            if q > 0:
                apart(a, 290 + 100 * i, y, (170 + 50 * (i % 2)) * q, 82)
        put(a, 490, 120, "山のあとに団地", 130)
        for i in range(8):
            if u > 0.4:
                person(a, 200 + 84 * i, 900 - 60 - 8 * abs(math.sin(u * 14 + i)), 0.6, MINT)
        note(a)
        return a
    waves(a, 700, u)
    bank(a, 90, 890, 720, 130, BROWN)
    for i in range(6):
        house(a, 170 + 130 * i, 592, 0.8)
    waves(a, 760, u)
    put(a, 490, 120, "あなたの街の埋立地", 100)
    put(a, 350, 920, "どこの土", 140, WHITE)
    ask(a, 780, 910, 220, MINT, 1, u)
    k = int(u * 14) % 6
    pulse(a, (170 + 130 * k, 660), u, CORAL, 40)
    return a
