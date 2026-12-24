"""谷津遊園の形、私鉄の駅のそばの遊園地。根拠は projects/_ideas/railway-amusement-parks/research/findings.md。"""

import csv

from kit import *

C_SITE = f"{OSM} ／ 昔の岸：国土地理院の空中写真から読み取り"
C_PAPER = "川崎泰之 (2014) 都市計画論文集 49-3"
C_COUNT = "この企画で確かめた私鉄の遊園地の一覧"

WORKS = {
    "yatsu-square": dict(
        probe="C2",
        title="千葉の谷津遊園の跡には、なぜ海に出た角の形が残っている？",
        sub="千葉県習志野市 ｜ 1982年に閉園",
        head="なぜ角の形が残る？",
        lines=[
            ("千葉のやつ遊園の跡には、なぜ、昔の角の形が残るのでしょうか？", "千葉の谷津遊園の跡|なぜ角の形が残る？", C_PAPER),
            ("海に突き出た遊園地の角が、そのまま、住宅地の角になったからです。", "海に出た角が|そのまま住宅地の角", C_SITE),
            ("やつ遊園は1982年に閉じ、跡地に、マンションが並びました。", "1982年に閉園|集合住宅が並ぶ", f"{C_PAPER} ／ {OSM}"),
            ("閉園の理由の1つは、次の年の、東京ディズニーランドの開園でした。", "次の年に開園|東京ディズニー", C_PAPER),
            ("沖の埋め立てが進み、広い海は、1.4キロも先になりました。", "沖は埋め立て地|広い海まで1.4km", f"距離：{OSM} の海岸線から計算"),
            ("では、昔の遊園地は、なぜ、私鉄の駅のそばに多かったのでしょうか？", "昔の遊園地は|なぜ私鉄の駅の近く", C_COUNT),
        ],
        basis=[
            "6. いま何になったか (谷津)",
            "6. 谷津遊園: 海に突き出た四角い敷地の形が、そのまま集合住宅の区画に残る。1945〜50年ごろの写真と OSM の区画を重ねて、角の一致を見た",
            "7. 1982 年に閉じた。6. 住宅地 (川崎 2014)",
            "7. 谷津遊園は、東京ディズニーランドへの移行と、京成の経営の立て直しのために閉じた (川崎 2014)。開園は 1983 年 4 月",
            "vanished-beaches/research/findings.md 4 と beaches.csv: 谷津遊園の浜から広い海まで 1358 m",
            "答えは parks-by-rail で答える",
        ],
        note="目の前には谷津干潟の水面が残る。「広い海まで」を外さない。住宅地の全体は四角くないので、「四角い住宅地」と言わず、残る「角」だけを言う。",
        description=f"""千葉県習志野市にあった谷津遊園は、海に突き出た敷地の遊園地でした。1982年に閉じたあと、敷地の角の形が、集合住宅の区画の角として残りました。

閉園の理由には、東京ディズニーランドへの移行のほかに、鉄道会社の経営の立て直しもありました。1.4キロは、昔の海水浴場の浜から、広い海までの直線の距離です。すぐ目の前には、谷津干潟の水面が残っています。昔の敷地と岸の線は、空中写真から読み取った見当です。

出典・素材
川崎泰之「鉄道会社が経営する郊外遊園地の跡地利用に関する研究」都市計画論文集 49-3 (2014) https://www.jstage.jst.go.jp/article/journalcpij/49/3/49_273/_pdf
昔の敷地と岸の線　{S_GSI}（1945〜50年ごろの空中写真）を見て作成
地図と海岸線　{S_OSM}""",
    ),
    "parks-by-rail": dict(
        title="昔の遊園地は、なぜ私鉄の駅のそばに多かった？",
        sub="宝塚、二子玉川、向ヶ丘 ｜ 明治から昭和",
        head="なぜ駅のそばに？",
        lines=[
            ("昔の遊園地は、なぜ、私鉄の駅のそばに多かったのでしょうか？", "昔の遊園地|なぜ私鉄の駅の近く", C_COUNT),
            ("線路のまわりに家が建つまで、電車に乗る人が、足りなかったからです。", "家が建つまで|乗る人が足りない", "小林一三「宝塚生い立ちの記」"),
            ("宝塚をつくった小林いちぞうは、「やむをえず」造った、と書きました。", "宝塚の小林一三|「やむをえず」", "小林一三「宝塚生い立ちの記」(青空文庫)"),
            ("私鉄の遊園地を36調べると、30が、駅から1キロ以内です。", "私鉄の36のうち30が|駅から1km以内", f"{C_COUNT} ／ 距離：{OSM}"),
            ("昭和10年の名簿では、37の私鉄が、遊園地を仕事に挙げました。", "1935年には|37の私鉄が遊園地", "鉄道省「地方鉄道及軌道一覧」(1935年)"),
            ("あなたの街の、私鉄の駅のそばには、昔、何があったでしょうか？", "あなたの駅前には|昔、何があった？", C_COUNT),
        ],
        basis=[
            "3. どこにあったか",
            "4. なぜそこか (創業者の言葉)",
            "4. 「やむをえず何らかの遊覧設備をつくって多数の乗客を誘引する必要に迫られた」",
            "3. 36 園のうち 30 園が駅から直線で 1 km 以内。along_line.csv で数え直した",
            "2. 1935 年、「遊園地」を仕事に挙げた私鉄は 37 社",
            "問い",
        ],
        note="36は全国の総数ではない。駅から歩けることが数える条件に入っている。1935年の37社は、会社が届け出た仕事の名で、開いていた証明ではない。",
        description=f"""私鉄の会社が開いた、または経営した遊園地を40か所確かめ、駅からの距離を測りました。測れた36か所のうち30か所は、駅から直線で1キロ以内です。駅から歩けるか、専用の乗り物でつながる園を選んで数えたので、近い園が多く出ます。全国の全部を数えた物ではありません。

宝塚や箕面を開いた小林一三は、沿線が発展して乗客の数が固まるまでは「やむをえず何らかの遊覧設備をつくって多数の乗客を誘引する必要に迫られた」と書いています。1935年の37社は、国の名簿の「他事業」の欄に遊園地などと書いた会社の数です。沿線に先に住んだ人のために開いた遊園地もありました。

出典・素材
小林一三「宝塚生い立ちの記」青空文庫 https://www.aozora.gr.jp/cards/001256/card46655.html
鉄道省監督局「地方鉄道及軌道一覧 昭和10年4月1日現在」国立国会図書館 https://dl.ndl.go.jp/pid/1190630
駅と線路　{S_OSM}""",
    ),
}


@lru_cache(1)
def yatsu():
    return json.loads((HERE / "out/data/railway-amusement-parks-yatsu.json").read_text())


@lru_cache(1)
def walks():
    rows = csv.DictReader((IDEAS / "railway-amusement-parks/trial/out/along_line.csv").open())
    return sorted(float(r_["walk"]) for r_ in rows if r_["km"])


def outline(a, p, color, w=8):
    cv2.polylines(a, [np.round(np.asarray(p) * 16).astype(np.int32)], True, rgb(color), w, cv2.LINE_AA, 4)


def wheel(a, x, y, r0, t, color=MINT, w=12):
    """観覧車。y は軸の高さ。"""
    for d in (-1, 1):
        line(a, [(x, y), (x + d * r0 * 0.55, y + r0 * 1.3)], GREY, w + 4, halo=False)
    ring(a, x, y, r0, color, w)
    for k in range(8):
        g = t + k * math.pi / 4
        line(a, [(x, y), (x + r0 * math.cos(g), y + r0 * math.sin(g))], mix(color, BG, 0.5), max(3, w // 3), halo=False)
    for k in range(8):
        g = t + k * math.pi / 4
        dot(a, x + r0 * math.cos(g), y + r0 * math.sin(g) + r0 * 0.09, r0 * 0.11, (CORAL, ICE)[k % 2], 3)
    dot(a, x, y, r0 * 0.09, WHITE, 3)


def coaster(a, x, y, s, u, color=CORAL):
    """ジェットコースター。左右 260*s の山と、走る車。"""
    t = np.linspace(0, 1, 90)
    p = np.stack([x + (t - 0.5) * 520 * s, y - s * (40 + 190 * np.sin(t * math.pi * 2.6) ** 2 * (1 - 0.45 * t))], 1)
    for k in range(4, 90, 9):
        line(a, [p[k], (p[k][0], y)], GREY, max(4, int(7 * s)), halo=False)
    line(a, p, color, max(6, int(14 * s)), halo=False)
    f = (u * 1.7) % 1
    for d in (0, 0.045, 0.09):
        q = cut(p, 0, max(f - d, 0.003))[-1]
        dot(a, q[0], q[1] - 16 * s, 19 * s, WHITE, 0)


def tower(a, x, y, w, h, color=WHITE):
    building(a, x, y, w, h, color, mix(color, BG, 0.45))


def yatsu_map(u, wide=False):
    cam = drift(fit(139.9995, 35.6755, 140.0135, 35.6860, (40, 120, 960, 1000)), u, 0.05)
    a = blank()
    box(a, 0, 0, 1080, 1080, mix(LAND, BG, 0.35))
    return a, cam


def yatsu_square(j, u):
    d = yatsu()
    if j == 0:
        a = blank()
        waves(a, 860, u)
        box(a, 0, 780, 700, 1080, LAND)
        wheel(a, 240, 480, 190, u * 3)
        coaster(a, 520, 780, 0.62, u)
        q = seg(u, 0.35, 0.5)
        for i in range(4):
            tower(a, 140 + 150 * i, 780, 120 * q + 1, 330 * q, GREY)
        ask(a, 835, 330, 340, WHITE, seg(u, 0.4, 0.52), u)
        put(a, 380, 930, "谷津遊園", 130)
        return a
    if j in (1, 2):
        a, cam = yatsu_map(u + (j - 1))
        sea = xy(cam, d["coast"])
        fill = 0 if j == 1 else 1
        for p in d["roads"]:
            line(a, xy(cam, p), LAND, 6, halo=False)
        new = seg(u, 0.5, 0.7) if j == 1 else 1
        poly(a, np.vstack([sea, [(1500, 1500), (-500, 1500)]]), WATER, 1 - 0.75 * new)
        for g in d["tidal"]:
            poly(a, xy(cam, g), WATER, new)
        old = xy(cam, d["old"])
        poly(a, old, CORAL, (0.85 if j == 1 else 0) * (1 - new))
        for g in d["home"]:
            poly(a, xy(cam, g), MINT, new * 0.8)
        if j == 1:
            outline(a, old, CORAL, 12)
            pulse(a, xy(cam, inv_(588, 732)), u, WHITE, 60)
            put(a, 60, 120, "海に出た遊園地" if new < 0.5 else "角がそのまま残る", 108, CORAL if new < 0.5 else MINT, 1, "l")
            put(a, *xy(cam, (140.0018, 35.6775)), "海", 120, ICE, 1 - new)
        else:
            for i, p in enumerate(((140.0070, 35.6816), (140.0082, 35.6812), (140.0070, 35.6801), (140.0094, 35.6799), (140.0105, 35.6790))):
                q = seg(u, 0.1 + 0.07 * i, 0.22 + 0.07 * i)
                x, y = xy(cam, p)
                tower(a, x, y + 45, 80, 130 * q + 1, WHITE)
            for g in d["rose"]:
                poly(a, xy(cam, g), CORAL, seg(u, 0.45, 0.6) * 0.8)
            put(a, 60, 120, "1982年に閉園", 120, WHITE, 1, "l")
            put(a, *(xy(cam, (140.0056, 35.6810)) + [-215, -10]), "バラ園", 84, CORAL, seg(u, 0.5, 0.65))
            put(a, 490, 985, "集合住宅の区画に", 100, MINT, seg(u, 0.25, 0.4))
        return a
    if j == 3:
        a = blank()
        line(a, [(60, 560), (930, 560)], GREY, 12, halo=False)
        f = seg(u, 0.1, 0.55)
        line(a, [(230, 560), (230 + 510 * max(f, 0.01), 560)], MINT, 16, halo=False)
        dot(a, 230, 560, 28, CORAL)
        put(a, 230, 440, "1982年", 120, CORAL)
        put(a, 230, 680, "谷津遊園", 92)
        put(a, 230, 790, "閉園", 92, CORAL)
        g = seg(u, 0.45, 0.6)
        dot(a, 740, 560, 28 * g + 0.1, MINT)
        put(a, 740, 440, "1983年", 120, MINT, g)
        put(a, 740, 680, "ディズニー", 84, WHITE, g)
        put(a, 740, 790, "開園", 92, MINT, g)
        for k in range(9):  # 花火
            t = (u * 1.5 + k / 9) % 1
            cx, cy = 560 + 45 * k, 200 + 70 * math.sin(k * 2.3)
            for m in range(8):
                e = m * math.pi / 4
                dot(a, cx + 60 * t * math.cos(e), cy + 60 * t * math.sin(e), 6 * (1 - t) * g + 0.1, (MINT, ICE, WHITE)[k % 3], 0)
        train(a, 1080 - 1400 * u + 100, 985, 0, 0.9)
        line(a, [(0, 990), (1080, 990)], GREY, 8, halo=False)
        return a
    if j == 4:
        a = blank()  # 断面: 昔の浜、埋め立て地、海
        q = seg(u, 0.05, 0.5)
        waves(a, 700, u)
        edge = 250 + 530 * q
        poly(a, [(0, 640), (250, 640), (330, 1080), (0, 1080)], LAND)
        poly(a, [(250, 640), (edge, 640), (edge + 40, 1080), (250, 1080)], mix(BROWN, BG, 0.25))
        for i in range(6):
            x = 310 + 82 * i
            if x < edge - 20:
                tower(a, x, 640, 62, (150, 230, 120, 260, 180, 140)[i] * seg(edge, x + 20, x + 90), GREY)
        house(a, 110, 640, 1.0)
        arrow(a, (250, 770), (max(edge - 10, 300), 770), WHITE, 18, 1)
        put(a, 500, 185, f"{1.4 * q:.1f}km" if q < 1 else "1.4km", 230, MINT)
        put(a, 200, 910, "昔の浜", 92, WHITE)
        put(a, 830, 870, "広い海", 100, ICE, seg(u, 0.4, 0.55))
        note(a, "模式図。前に干潟の水面が残る", 60, 1030)
        return a
    a = blank()
    box(a, 0, 800, 1080, 1080, LAND)
    for i in range(20):
        box(a, 60 * i - 10, 838, 60 * i + 14, 868, BROWN)
    line(a, [(0, 834), (1080, 834)], GREY, 10, halo=False)
    box(a, 560, 640, 930, 800, HIGH)
    poly(a, [(530, 645), (960, 645), (900, 570), (590, 570)], CORAL)
    put(a, 745, 730, "駅", 110)
    wheel(a, 270, 500, 200, u * 3)
    train(a, -250 + 1500 * u, 840, 0, 1.0)
    ask(a, 745, 330, 320, WHITE, 1, u)
    put(a, 490, 975, "なぜ駅のそば？", 124, MINT, seg(u, 0.35, 0.5))
    return a


def inv_(x, y):
    """読み取りに使った画の座標を経度と緯度へ。"""
    n = 256 * 2**16
    a, b = 14913137 + x / 2, 6606252 + y / 2
    return a / n * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * b / n))))


def parks_by_rail(j, u):
    a = blank()
    if j == 0:
        box(a, 0, 820, 1080, 1080, LAND)
        line(a, [(0, 850), (1080, 850)], GREY, 12, halo=False)
        wheel(a, 250, 500, 225, u * 3)
        coaster(a, 660, 815, 0.95, u)
        train(a, 1250 - 1500 * u, 858, 0, 1.05)
        ask(a, 830, 270, 330, WHITE, seg(u, 0.15, 0.3), u)
        put(a, 490, 975, "私鉄の駅のそば", 124, WHITE, seg(u, 0.3, 0.45))
        return a
    if j == 1:
        box(a, 0, 640, 1080, 1080, mix(GREEN, BG, 0.45))
        for k in range(9):  # 畑のうね
            line(a, [(60 + 120 * k, 1080), (240 + 75 * k, 660)], mix(GREEN, BG, 0.62), 10, halo=False)
        line(a, [(0, 780), (1080, 780)], GREY, 12, halo=False)
        train(a, -200 + 1250 * u, 788, 0, 1.25)
        put(a, 490, 170, "乗る人が足りない", 112, CORAL, seg(u, 0.35, 0.5))
        house(a, 850, 640, 0.9)
        for i in range(5):
            tree(a, 90 + 135 * i, 650, 0.8)
        put(a, 490, 975, "畑の中の線路", 112, WHITE, seg(u, 0.05, 0.2))
        return a
    if j == 2:
        b = 14 * math.sin(u * 9)  # 開いた本
        for d in (-1, 1):
            poly(a, [(490, 300), (490 + d * 420, 250 + b), (490 + d * 420, 850 + b), (490, 900)], HIGH)
            for k in range(7):
                w = seg(u, 0.04 * k + (0 if d < 0 else 0.1), 0.04 * k + 0.12 + (0 if d < 0 else 0.1))
                y = 340 + 74 * k
                line(a, [(490 + d * 385 if d < 0 else 530, y - 30 + (b if d < 0 else 0)), (490 + d * 385 + 340 * w if d < 0 else 530 + 340 * w, y - 30 + 10)], mix(HIGH, BG, 0.4), 9, halo=False)
        line(a, [(490, 300), (490, 900)], BG, 6, halo=False)
        put(a, 490, 575, "「やむをえず」", 126, MINT, seg(u, 0.4, 0.55))
        put(a, 490, 135, "小林一三が書いた", 108, WHITE)
        put(a, 490, 985, "人を呼ぶ物が必要", 104, WHITE, seg(u, 0.55, 0.7))
        return a
    if j == 3:
        x = lambda km: 130 + 330 * km  # noqa: E731
        box(a, x(0), 330, x(1), 850, mix(MINT, BG, 0.72))
        line(a, [(x(0), 850), (x(2.45), 850)], GREY, 10, halo=False)
        pile, n = {}, 0
        for i, km in enumerate(walks()):
            k = int(km / 0.17)
            pile[k] = pile.get(k, 0) + 1
            q = seg(u, 0.03 + 0.012 * i, 0.12 + 0.012 * i)
            n += q > 0.5 and km <= 1
            if q > 0:
                dot(a, x(0.17 * (k + 0.5)), 850 - 52 * (pile[k] - 0.5) - 200 * (1 - q), 23, MINT if km <= 1 else GREY, 0)
        put(a, 60, 145, f"{n}か所", 180, MINT, 1, "l")
        put(a, 60, 285, "36か所のうち", 72, WHITE, seg(u, 0.1, 0.25), "l")
        put(a, x(0), 930, "駅", 92)
        put(a, x(1), 930, "1km", 92)
        put(a, x(2), 930, "2km", 92)
        run(a, np.array([(x(0), 1000), (x(1), 1000)]), (u * 2) % 1, MINT)
        return a
    if j == 4:
        poly(a, [(150, 90), (830, 90), (830, 1000), (150, 1000)], HIGH)
        n = round(37 * seg(u, 0.05, 0.5))
        for i in range(37):  # 名簿の行
            y, x0 = 415 + 42 * (i % 13), 195 + 215 * (i // 13)
            on = i < n
            box(a, x0, y, x0 + 175, y + 24, GREEN if on else mix(HIGH, BG, 0.18))
        put(a, 490, 245, f"{n}社" if n < 37 else "37社", 250, MINT)
        k = int(u * 37 * 1.4) % 37
        ring(a, 195 + 215 * (k // 13) + 88, 427 + 42 * (k % 13), 40, CORAL, 8)
        return a
    box(a, 0, 800, 1080, 1080, LAND)
    box(a, 270, 590, 710, 800, HIGH)
    poly(a, [(230, 595), (750, 595), (680, 500), (300, 500)], CORAL)
    put(a, 490, 700, "駅", 130)
    line(a, [(0, 850), (1080, 850)], GREY, 12, halo=False)
    train(a, 1300 - 1650 * u, 858, 0, 1.0)
    for x, w, h in ((110, 130, 330), (860, 130, 260)):
        tower(a, x, 800, w, h, GREY)
    wheel_q = 0.5 + 0.5 * math.sin(u * 9)
    ring(a, 490, 330, 165, mix(BG, GREY, 0.3 + 0.5 * wheel_q), 8)
    ask(a, 490, 330, 260, WHITE, 1, u)
    put(a, 490, 975, "昔、何があった？", 112, MINT, seg(u, 0.35, 0.5))
    return a
