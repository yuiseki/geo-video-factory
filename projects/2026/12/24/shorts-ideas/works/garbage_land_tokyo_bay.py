"""夢の島の名前、もしも夢の島に空港ができていたら、ごみで造った土地の割合。根拠は projects/_ideas/garbage-land-tokyo-bay/research/findings.md。"""

from kit import *

C_YUME = "夢の島公園の公式ページ"
C_NIKKEI = "日本経済新聞（2013年11月15日）"
C_AREA = "国土交通省・東京都の資料から計算"
S_YUME = "夢の島の歴史　夢の島公園 https://yumenoshima.jp/park/history"
S_NIKKEI = "空港の計画　日本経済新聞（2013年11月15日） https://www.nikkei.com/article/DGXNASFK13038_U3A111C1000000/ 、遠藤毅（2004）地学雑誌113巻6号"

WORKS = {
    "yumenoshima-name": dict(
        title="ごみで埋めた東京の夢の島は、なぜ「夢の島」という名前？",
        sub="東京都江東区 夢の島 ｜ 名前の由来",
        head="なぜ「夢の島」？",
        lines=[
            ("ごみで埋めた、東京の夢の島は、なぜ、夢の島という名前なのでしょう？", "ごみで埋めた島|なぜ「夢の島」？", SKETCH),
            ("ごみが来るより前に、夢の島という、海水浴場があったからです。", "ごみより前に|海水浴場があった", f"{C_YUME} ／ {SKETCH}"),
            ("海水浴場は、1947年に開いて、3年で閉じました。", "海水浴場は|わずか3年", C_YUME),
            ("ごみが運ばれてきたのは、そのあとの、1957年からです。", "ごみが来たのは|1957年から", f"{C_YUME} ／ {SKETCH}"),
            ("いまの夢の島には、公園や、熱帯の植物館があります。", "いまの夢の島は|公園と植物館", f"{C_YUME} ／ {SKETCH}"),
            ("では、海水浴場より前は、何になる計画だったでしょうか？", "海水浴場より前|何になる計画？", SKETCH),
        ],
        basis=["3", "3 (1947 年に夢の島海水浴場が開いて名が付いた)", "3 (3 年で閉じた)", "3 (1957 年からごみ)", "3 (1978 年に公園)、5 (植物館)", "3 (飛行場。同じ企画の yumenoshima-airport へつなぐ)"],
        note="",
        description=f"""東京都江東区の夢の島は、1957年から1967年まで、ごみの埋立地でした。名前は、その前の1947年に開いた「夢の島海水浴場」から付いたと、夢の島公園の公式ページは書いています。海水浴場は3年で閉じました。公園になったのは1978年です。

絵は模式図です。

出典・素材
{S_YUME}
植物館　夢の島熱帯植物館 https://yumenoshima.jp/botanicalhall""",
    ),
    "yumenoshima-airport": dict(
        title="もしも夢の島に空港ができていたら、東京駅から何キロだった？",
        sub="昭和13年の計画 ｜ 東京の空港",
        head="東京駅から何キロ？",
        lines=[
            ("もしも、夢の島に空港ができたら、東京駅から何キロだったでしょう？", "夢の島に空港なら|東京駅から何キロ？", C_PREF),
            ("およそ6キロです。羽田空港までの、3分の1しか、ありません。", "およそ6キロ|羽田の3分の1", f"{C_NIKKEI} ／ {SKETCH}"),
            ("夢の島の空港は、1938年に、本当に計画されました。", "1938年に|本当に計画された", f"{C_YUME} ／ {SKETCH}"),
            ("計画の広さは、当時の羽田空港の、3倍をこえていました。", "当時の羽田の|3倍をこえる広さ", "日本経済新聞（2013年） ／ 遠藤毅（2004）"),
            ("ところが、海を埋める工事は途中で止まり、空港は幻になりました。", "工事は途中で中止|幻の空港に", f"{C_YUME} ／ {SKETCH}"),
            ("もしも空港ができていたら、東京の街は、どう変わったでしょうか？", "空港ができたら|東京はどうなった？", SKETCH),
        ],
        basis=["3", "3 (東京駅から約 6 km、羽田は約 18 km)", "3 (1938 年に東京市が飛行場を計画)", "3 (約 251 ha、羽田 53 ha で 4.7 倍。遠藤の 174 ha なら 3.3 倍。どちらでも 3 倍をこえる)", "3 (埋立の途中で中止)", "問いかけ"],
        note="距離と広さは新聞の記事の値 (江東区史などを引く)。論文には 174 万 m2 (羽田の約 3.3 倍) もあるので、台詞は「3倍をこえる」。174 は埋立の分だけの値と見られるが未確認。当時の新聞は見ていない。",
        description=f"""1938年、当時の東京市は、いまの夢の島に飛行場を計画しました。東京駅からは約6kmで、羽田の約18kmの3分の1です。計画の広さは、新聞の記事では約251ヘクタール、論文では174ヘクタールで、どちらでも当時の羽田（53ヘクタール）の3倍をこえます。海を埋める工事は始まりましたが、途中で中止されました。

距離と羽田の広さは、江東区史などを引いた新聞の記事の値です。絵は模式図で、滑走路の向きや形は、実際の計画とは違います。

出典・素材
{S_NIKKEI}
{S_YUME}
{S_PREF}""",
    ),
    "tokyo-garbage-share": dict(
        title="東京の海の埋立地のうち、ごみで造った土地は何割ある？",
        sub="東京都の埋立地 ｜ 明治より後",
        head="ごみの土地は何割？",
        lines=[
            ("東京の海の埋立地のうち、ごみで造った土地は、何割あるでしょうか？", "東京の埋立地|ごみの土地は何割？", SKETCH),
            ("明治より後の埋立地では、およそ1割です。", "ごみの土地は|およそ1割", C_AREA),
            ("残りのほとんどは、海や運河の底を、さらった土で造られました。", "残りの多くは|海の底の土", C_AREA),
            ("お台場や晴海も、おもに、海や運河の底の土の側です。", "お台場も晴海も|海の底の土", f"東京都港湾局の地盤図 ／ {SKETCH}"),
            ("一方、中央防波堤では、ごみの山が、30メートルほどになりました。", "中央防波堤では|高さ約30m", f"東京都港湾局 ／ {C_GSI} ／ {SKETCH}"),
            ("では、東京のごみを埋める場所は、あと何年、もつでしょうか？", "ごみを埋める場所|あと何年？", SKETCH),
        ],
        basis=["1", "1 (11.1〜12.0%)、親の点検 (「およそ 1 割」)", "1 (おもに浚渫土などの所は 81%、分からない所は 10%)", "2、雑学 2", "4 (海の森公園の公式「高さ 30 メートル」、内側の上位 5% は 31.5 m)", "6 (都の試算で 50 年程度。概要欄に書く)"],
        note="色分けの地図は出していない (元の図の利用の決まりが未確認)。50年は2026年11月の都の試算。",
        description=f"""東京都の、明治の地図より後にできた埋立地で、昭和2年より後にごみで造った土地などの広さを足すと、約11〜12%でした。広さの測り方で幅があります。ごみの土地にも、覆いの土などが入ります。約8割は、おもに海や運河の底をさらった土で造られ、残りの約1割は、何で造ったか分かりません。

川崎市、横浜市、千葉県は入れていません。最後の問いの答えは、東京都の試算では50年程度です（2026年11月の更新）。

出典・素材
陸の形　国土交通省国土調査（土地履歴調査）を加工
ごみの埋立地の広さ　東京都環境局 https://www.kankyo.metro.tokyo.lg.jp/resource/landfill/chubou 、東京都地質調査業協会 https://tokyo-geo.or.jp/topics/pdf/col_tokyo_landfillground.pdf
ごみの山の高さ　東京都港湾局 https://www.kouwan.metro.tokyo.lg.jp/kanko/uminomori/project.html
あと何年　東京都環境局 https://www.kankyo.metro.tokyo.lg.jp/resource/landfill/cat8032
標高　{S_GSI}（標高タイル）を加工""",
    ),
}

TOKYO, YUME, HANEDA = (139.767, 35.681), (139.829, 35.651), (139.781, 35.549)
SAND = HIGH


def slab(a, y=760, color=LAND, x0=90, x1=890):
    poly(a, [(x0, y - 60), (x1, y - 60), (x1 + 40, y + 90), (x0 - 40, y + 90)], color)


def trash(a, x, y, s=1.0, color=GREY):
    """ごみ袋。y は底。"""
    dot(a, x, y - 34 * s, 36 * s, color, 0)
    poly(a, [(x - 12 * s, y - 62 * s), (x + 12 * s, y - 62 * s), (x + 24 * s, y - 92 * s), (x - 24 * s, y - 92 * s)], color)


def parasol(a, x, y, s=1.0, color=CORAL):
    line(a, [(x, y), (x, y - 170 * s)], WHITE, max(4, int(10 * s)), halo=False)
    t = np.linspace(math.pi, 0, 40)
    poly(a, np.stack([x + 110 * s * np.cos(t), y - 150 * s - 80 * s * np.sin(t)], 1), color)


def beach(a, u, q=1.0):
    slab(a, 760, SAND)
    for i, x in enumerate((210, 480, 750)):
        parasol(a, x, 715, 0.95 * q + 0.01, (CORAL, MINT, ICE)[i])
    for i, x in enumerate((320, 385, 590, 655)):
        person(a, x, 725 - 10 * abs(math.sin(u * 16 + i)), 0.62 * q + 0.01, "#2f8f78")
    waves(a, 800, u)
    ring(a, 330 + 60 * math.sin(u * 6), 860, 34, CORAL, 14)
    ring(a, 690 - 60 * math.sin(u * 6), 885, 34, WHITE, 14)


def runway(a, x0, x1, y, h=60):
    box(a, x0, y - h / 2, x1, y + h / 2, GREY)
    for x in np.arange(x0 + 20, x1 - 40, 70):
        box(a, x, y - 4, x + 36, y + 4, WHITE)


def yumenoshima_name(j, u):
    a = blank()
    if j == 0:
        slab(a, 780)
        for i in range(15):
            r_ = 0 if i < 7 else 1 if i < 12 else 2
            k = i - (0, 7, 12)[r_]
            trash(a, 175 + 105 * k + 52 * r_, 730 - 66 * r_ - (6 * math.sin(u * 18 + i) if i % 3 == 0 else 0), 1.0, (GREY, EDGE, BROWN)[i % 3])
        waves(a, 820, u)
        put(a, 490, 150, "夢の島", 230, MINT)
        ask(a, 830, 410, 250, WHITE, seg(u, 0.05, 0.2), u)
        put(a, 490, 965, "なぜこの名前？", 116)
        return a
    if j == 1:
        beach(a, u, seg(u, 0.0, 0.3))
        dot(a, 840, 330, 70 + 4 * math.sin(u * 14), CORAL, 0)
        put(a, 490, 110, "夢の島海水浴場", 124, MINT, seg(u, 0.1, 0.25))
        return a
    if j == 2:
        put(a, 490, 90, "夢の島海水浴場", 108)
        x = [160, 380, 600, 820]
        q = seg(u, 0.05, 0.5)
        line(a, [(100, 820), (900, 820)], GREY, 10, halo=False)
        for i in range(3):
            f = seg(q, i / 3, (i + 1) / 3)
            box(a, x[i], 740, x[i] + 215 * f, 800, MINT)
            parasol(a, x[i] + 108, 730, 0.75 * f + 0.01, (CORAL, MINT, ICE)[i])
            put(a, x[i] + 108, 890, f"{i + 1}年目", 72, WHITE, f)
        put(a, 60, 280, "1947年", 150, WHITE, 1, "l")
        put(a, 930, 430, "3年で閉じた", 140, CORAL, seg(u, 0.45, 0.58), "r")
        dot(a, 100 + 800 * u, 975, 13, MINT, 0)
        return a
    if j == 3:
        slab(a, 800)
        n = int(16 * seg(u, 0.05, 0.75))
        for i in range(n):
            r_ = 0 if i < 7 else 1 if i < 13 else 2
            k = i - (0, 7, 13)[r_]
            trash(a, 170 + 105 * k + 52 * r_, 750 - 66 * r_, 1.0, (GREY, EDGE, BROWN)[i % 3])
        waves(a, 840, u)
        ship(a, 940 - 330 * u, 990, 1.0)
        for i in range(3):
            trash(a, 900 - 330 * u + 36 * i, 948, 0.45)
        put(a, 490, 130, "1957年から", 164)
        put(a, 490, 330, "ごみの埋立地", 130, CORAL, seg(u, 0.2, 0.35))
        return a
    if j == 4:
        slab(a, 800, GREEN)
        t = np.linspace(math.pi, 0, 50)
        for x, r_ in ((300, 120), (490, 170), (690, 130)):
            poly(a, np.stack([x + r_ * np.cos(t), 750 - r_ * 1.05 * np.sin(t)], 1), mix(ICE, BG, 0.25))
            for k in (0.33, 0.66):
                poly(a, np.stack([x + r_ * k * np.cos(t), 750 - r_ * 1.05 * np.sin(t)], 1), mix(ICE, BG, 0.25 + 0.2 * k))
            tree(a, x, 748, r_ / 135, "#2f8f78")
        for x in (130, 850):
            tree(a, x, 755, 1.1)
        for i in range(6):
            person(a, 120 + ((150 * i + 260 * u) % 760), 835 - 8 * abs(math.sin(u * 20 + i)), 0.55)
        waves(a, 880, u)
        put(a, 490, 120, "いまの夢の島", 140)
        put(a, 490, 330, "公園と植物館", 124, MINT, seg(u, 0.1, 0.3))
        return a
    waves(a, 700, u)
    q = 0.55 + 0.08 * math.sin(u * 12)
    line(a, [(130, 660), (850, 660), (850, 760), (130, 760), (130, 660)], MINT, 10, 1, DASH, False)
    put(a, 490, 120, "1938年の計画は？", 105)
    ask(a, 490, 410, 430, WHITE, 1, u)
    put(a, 490, 940, "夢の島", 170, mix(MINT, WHITE, q))
    return a


def yumenoshima_airport(j, u):
    if j == 0:
        cam = drift(fit(139.70, 35.52, 139.90, 35.72, (30, 120, 950, 1010)), u, 0.06)
        a = land(cam)
        t, y = xy(cam, TOKYO), xy(cam, YUME)
        line(a, [t, y], MINT, 14, seg(u, 0.05, 0.35), DASH)
        pin(a, t, "東京駅", -30, -75, 112)
        pin(a, y, "夢の島", 0, 85, 112)
        plane(a, y[0] - 10 + 40 * u, y[1] - 95 - 40 * u, 1.0, 20)
        put(a, 490, 940, "空港なら何km？", 116, MINT)
        return a
    a = blank()
    if j == 1:
        put(a, 60, 90, "東京駅から", 108, WHITE, 1, "l")
        for i, (n, v, c) in enumerate((("夢の島", 6, MINT), ("羽田空港", 18, GREY))):
            y = 480 + 360 * i
            q = seg(u, 0.05 + 0.12 * i, 0.3 + 0.18 * i)
            put(a, 60, y - 150, n, 88, WHITE, 1, "l")
            put(a, 930, y - 170, f"約{v}km", 160 if i == 0 else 112, c, q, "r")
            line(a, [(80, y), (80 + 820 * v / 18 * max(q, 0.01), y)], c, 40, halo=False)
            dot(a, 80, y, 28, WHITE)
            f = (u * (3 if i == 0 else 1)) % 1
            car(a, 80 + 820 * v / 18 * max(q, 0.01) * f, y - 22, 0.6)
        return a
    if j == 2:
        box(a, 130, 230, 850, 960, mix(WATER, BG, 0.2))
        for k in range(1, 9):
            box(a, 130, 230 + 81 * k, 850, 232 + 81 * k, WATER)
            box(a, 130 + 80 * k, 230, 132 + 80 * k, 960, WATER)
        p = np.array([(250, 400), (700, 340), (770, 760), (620, 860), (290, 800), (250, 400)], float)
        line(a, p, WHITE, 12, seg(u, 0.0, 0.3), None, False)
        for i, (s, e) in enumerate((((310, 480), (680, 700)), ((320, 730), (690, 430)), ((300, 610), (720, 600)))):
            line(a, [s, e], MINT, 34, seg(u, 0.2 + 0.1 * i, 0.32 + 0.1 * i), None, False)
        if u > 0.45:
            f = (u - 0.45) / 0.55
            plane(a, 320 + 400 * f, 612 - 14 * f, 0.7)
        put(a, 490, 105, "1938年の計画", 140)
        put(a, 490, 1000, "夢の島の空港", 100, MINT)
        return a
    if j == 3:
        q = seg(u, 0.05, 0.45)
        k = 620 / math.sqrt(251)
        s = k * math.sqrt(251) * q
        s1 = k * math.sqrt(174) * q
        box(a, 60, 960 - s1, 60 + s1, 960, "#2f8f78")
        line(a, [(60, 960), (60, 960 - s), (60 + s, 960 - s), (60 + s, 960), (60, 960)], MINT, 8, 1, DASH, False)
        s2 = k * math.sqrt(53)
        box(a, 60, 960 - s2, 60 + s2, 960, GREY)
        put(a, 60 + s2 / 2, 960 - s2 / 2, "羽田", 104)
        put(a, 370, 500, "夢の島", 120, WHITE, seg(q, 0.7, 1))
        put(a, 60, 120, "174〜251ha", 150, MINT, 1, "l")
        put(a, 930, 560, "3倍", 140, CORAL, seg(u, 0.4, 0.52), "r")
        put(a, 930, 700, "をこえる", 72, WHITE, seg(u, 0.4, 0.52), "r")
        plane(a, 720 + 180 * u, 380 - 60 * u, 0.9, 14)
        note(a, "広さは実際の比。計画は2つの資料の値", 60, 1015)
        return a
    if j == 4:
        waves(a, 780, u)
        slab(a, 780, BROWN, 90, 90 + 400 * seg(u, 0.0, 0.3))
        line(a, [(90, 720), (890, 720), (925, 860), (55, 860), (90, 720)], WHITE, 8, 1, DASH, False)
        waves(a, 820, u)
        k = seg(u, 0.4, 0.55)
        plane(a, 640, 520 + 12 * math.sin(u * 12), 1.7, 14, mix(WHITE, BG, 0.75 * k))
        cross(a, 640, 520, 130, CORAL, k, 26)
        put(a, 490, 130, "工事は途中で中止", 112)
        put(a, 250, 640, "途中まで", 92, WHITE, seg(u, 0.25, 0.38))
        put(a, 490, 960, "幻の空港", 170, CORAL, seg(u, 0.45, 0.6))
        return a
    box(a, 0, 800, 1080, 1080, LAND)
    for i, (x, h) in enumerate(((90, 260), (220, 380), (350, 300))):
        building(a, x, 800, 112, h, GREY)
    runway(a, 460, 940, 860, 70)
    f = u
    plane(a, 480 + 420 * f, 700 - 260 * f, 1.4, 24)
    put(a, 490, 120, "もしも夢の島空港", 110)
    ask(a, 560, 430, 300, MINT, seg(u, 0.1, 0.25), u)
    put(a, 490, 985, "東京はどう変わる？", 100)
    return a


def tokyo_garbage_share(j, u):
    a = blank()
    if j == 0:
        slab(a, 720)
        for i, x in enumerate((190, 330, 470)):
            building(a, x, 665, 112, 240 + 70 * (i % 2), GREY)
        for i in range(4):
            trash(a, 620 + 82 * i, 662 - 8 * abs(math.sin(u * 14 + i)), 0.95, CORAL)
        waves(a, 780, u)
        put(a, 490, 110, "東京の埋立地", 140)
        put(a, 60, 940, "ごみは何割", 124, CORAL, 1, "l")
        ask(a, 880, 930, 190, WHITE, 1, u)
        return a
    if j in (1, 2):
        q = seg(u, 0.05, 0.45)
        for i in range(100):
            x, y = 100 + 78 * (i % 10), 345 + 70 * (i // 10)
            c = LAND
            if i < 11 and (j == 2 or i < 11 * q):
                c = CORAL
            elif j == 2 and i < 11 + 81 * q:
                c = ICE
            k = 5 * math.sin(u * 22 + i) if (i < 11) == (j == 1) and c != LAND and u > 0.45 else 0
            box(a, x - 32 - k / 2, y - 28 - k / 2, x + 32 + k / 2, y + 28 + k / 2, c)
        if j == 1:
            put(a, 60, 200, "ごみの土地", 84, WHITE, 1, "l")
            put(a, 490, 80, "東京の埋立地", 92, GREY)
            put(a, 950, 195, "約1割", 132, CORAL, seg(u, 0.25, 0.42), "r")
        else:
            put(a, 60, 175, "海の底の土", 84, ICE, 1, "l")
            put(a, 950, 170, "約8割", 132, ICE, seg(u, 0.25, 0.42), "r")
        return a
    if j == 3:
        waves(a, 640, u, WATER, 10)
        x = np.linspace(0, 1080, 80)
        poly(a, np.vstack([np.stack([x, 890 + 14 * np.sin(x / 90)], 1), [(1080, 1080), (0, 1080)]]), BROWN)
        poly(a, [(530, 900), (560, 560), (900, 560), (930, 900)], BROWN)
        box(a, 555, 545, 905, 575, GREEN)
        for i, (px, h) in enumerate(((620, 200), (730, 290), (840, 170))):
            building(a, px, 548, 92, h, GREY)
        s = 250
        box(a, s - 150, 560, s + 150, 640, GREY)
        line(a, [(s, 600), (s, 870)], GREY, 22, halo=False)
        p = np.array([(s, 870), (s, 585), (420, 500), (600, 540)], float)
        for i in range(12):
            e = cut(p, 0, max((u * 1.3 + i / 12) % 1, 0.01))[-1]
            dot(a, *e, 15, BROWN, 3)
        put(a, 490, 110, "お台場も晴海も", 124)
        put(a, 490, 985, "海の底の土", 116, WHITE)
        note(a, x=60, y=250)
        return a
    if j == 4:
        q = seg(u, 0.0, 0.45)
        waves(a, 860, u)
        poly(a, [(90, 860), (820, 860), (680, 860 - 480 * q), (250, 860 - 480 * q)], BROWN)
        for k in range(1, 6):
            if k / 6 < q:
                y = 860 - 80 * k
                line(a, [(90 + 27 * k, y), (820 - 23 * k, y)], EDGE, 10, halo=False)
        if q >= 1:
            for i in range(5):
                tree(a, 290 + 90 * i, 384, 0.6 * seg(u, 0.5 + 0.06 * i, 0.6 + 0.06 * i) + 0.01)
        arrow(a, (880, 860), (880, 860 - 480 * max(q, 0.1)), WHITE, 16)
        put(a, 60, 100, "中央防波堤", 116, WHITE, 1, "l")
        put(a, 930, 265, f"約{30 * q:.0f}m", 160, CORAL, 1, "r")
        put(a, 460, 660, "ごみの山", 140, WHITE)
        note(a)
        return a
    waves(a, 760, u)
    line(a, [(170, 700), (170, 880), (810, 880), (810, 700)], GREY, 26, halo=False)
    k = 0.35 + 0.4 * u
    box(a, 184, 868 - 160 * k, 796, 868, BROWN)
    for i in range(3):
        f = (u * 2 + i / 3) % 1
        trash(a, 330 + 160 * i, 480 + 300 * f * 0.9, 0.9, (GREY, EDGE, CORAL)[i])
    put(a, 490, 130, "埋める場所は", 124)
    put(a, 390, 300, "あと何年", 150, CORAL)
    ask(a, 860, 300, 210, WHITE, 1, u)
    put(a, 490, 985, "東京のごみ", 104)
    return a
