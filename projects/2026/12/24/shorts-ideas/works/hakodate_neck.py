"""函館のくびれと五稜郭。根拠は projects/_ideas/hakodate-neck/research/findings.md と trivia.md。

out/data/hakodate-neck.json は、国土地理院の標高 (約5.5m の升目) から切り出した陸と、標高20m より上の土地。
"""

from kit import *

C_LAND = f"陸の形と{C_GSI}"
S_LAND = "陸の形と標高　国土地理院の標高タイルを加工 https://maps.gsi.go.jp/development/ichiran.html"
C_POP = "人口：国勢調査（500mの升目）"
S_POP = "人口　総務省統計局「国勢調査」の地域メッシュ統計と人口集中地区 https://www.e-stat.go.jp/"
C_BUGYO = "函館市中央図書館「箱館奉行所」"
S_BUGYO = "函館市中央図書館「箱館奉行所」 https://hakodate-lib.jp/wp-content/themes/renew/img/infomation/bugyousho.pdf"
FORT, SUMMIT, HEART = (140.7570, 41.7969), (140.7044, 41.7590), (140.7574, 41.8005)
BAY, STRAIT = (140.71802, 41.7665), (140.72685, 41.7616)

WORKS = {
    "hakodate-neck": dict(
        title="函館の夜景は、なぜ真ん中がくびれている？",
        sub="北海道函館市 ｜ 函館山からの夜景",
        head="なぜくびれている？",
        lines=[
            ("函館山から見る夜景は、なぜ、真ん中が、くびれているのでしょうか？", "函館山の夜景|なぜくびれている？", C_LAND),
            ("右も左も海の、細い砂の土地の上に、函館の街があるからです。", "右も左も海|細い砂の土地", C_LAND),
            ("函館山は、もとは島で、砂が積もって、陸とつながったといわれています。", "函館山は元は島|砂でつながった", f"道南ミュージアムズ「函館山」 ／ {C_GSI}"),
            ("いちばん細い所は、海から海まで、917メートルしかありません。", "いちばん細い所|幅は917m", C_LAND),
            ("くびれの土地の高さは、平均で、たったの2.2メートルです。", "くびれの高さは|平均2.2m", C_LAND),
            ("では、函館の人が住む場所の真ん中は、くびれと五稜郭、どちらでしょう？", "人の真ん中は|くびれ？五稜郭？", SKETCH),
        ],
        basis=["結果 (くびれ)", "雑学: くびれの成り立ち (陸繋砂州、照合済み)", "雑学: くびれの成り立ち (道南ミュージアムズ)", "結果 (917m。岸壁と埋め立て地を含む今の陸)", "結果 (平均2.2m)", "結果 (人口の重心。別の回)"],
        note="917mは、岸壁と埋め立て地を含む、いまの陸の幅。",
        description=f"""函館の街の南の部分は、函館山と北の陸をつなぐ砂の土地の上にあります。国土地理院の標高データで測ると、いちばん細い所の幅は917メートル（岸壁や埋め立て地を含む、いまの陸の幅）、くびれの部分の高さは平均2.2メートルでした。

島と陸がつながる動きは模式図です。

出典・素材
函館山の成り立ち　道南ミュージアムズ https://donan-museums.jp/?p=420
{S_LAND}""",
    ),
    "hakodate-centre": dict(
        title="函館の街の真ん中は、なぜ夜景のくびれではなく五稜郭？",
        sub="北海道函館市 ｜ 人が住む場所の真ん中",
        head="街の真ん中はどこ？",
        lines=[
            ("函館の街の真ん中は、なぜ、くびれではなく五稜郭なのでしょうか？", "函館の真ん中は|なぜ五稜郭？", C_LAND),
            ("街が、狭いくびれから、五稜郭のある北へ、広がったからです。", "狭いくびれから|街は北へ広がった", f"人口集中地区：国勢調査 ／ {C_LAND}"),
            ("人の住む場所の真ん中を計算すると、五稜郭の、すぐ北になります。", "計算で出た真ん中は|五稜郭のすぐ北", f"{C_POP} ／ {C_LAND}"),
            ("建物の集まる街の広さは、60年間で、2.1倍になりました。", "街の広さは|60年で2.1倍", "国勢調査の人口集中地区（1960年と2020年）"),
            ("くびれと函館山のふもとに住む人は、市全体の、およそ7パーセントです。", "くびれとふもとに|住む人は約7％", "人口：2020年の国勢調査（250mの升目）"),
            ("では、五稜郭は、なぜ、海から離れた所に造られたのでしょうか？", "五稜郭はなぜ|海から離れている？", SKETCH),
        ],
        basis=["結果 (人口の重心)", "結果 (DIDの重心は60年で北北東へ1.96km)", "結果 (五稜郭の中心の約0.4km北。旧函館市)", "結果 (20.6km2から43.6km2)", "結果 (約1.8万人、市の約7％)", "雑学: 奉行所と五稜郭 (別の回)"],
        note="人の真ん中は、2004年に合併した東の町を除いた、もとの函館市で計算した物。",
        description=f"""2020年の国勢調査の500メートルの升目から、函館の人が住む場所の重心を計算すると、五稜郭の中心から約0.4キロ北になりました（2004年に合併した戸井、恵山、椴法華、南茅部を除く、もとの函館市の範囲）。人が集まって住む地区（人口集中地区）の広さは、1960年の20.6平方キロから、2020年の43.6平方キロへ広がっています。

街が広がる絵は模式図です。

出典・素材
{S_POP}
{S_LAND}""",
    ),
    "goryokaku-inland": dict(
        title="函館の五稜郭は、なぜ海から離れた所に造られた？",
        sub="北海道函館市 ｜ 幕末の五稜郭",
        head="なぜ海から遠い？",
        lines=[
            ("函館の五稜郭は、なぜ、海から離れた所に造られたのでしょうか？", "函館の五稜郭|なぜ海から遠い？", C_LAND),
            ("海のそばでは、役所を守りにくいので、内陸へ、移したからです。", "海のそばは|守りにくい", C_BUGYO),
            ("はじめの役所は、函館山のふもと。海から、およそ100メートルでした。", "最初の役所は|海から約100m", f"{C_BUGYO} ／ 距離：{C_LAND}"),
            ("五稜郭は、海から2.6キロ。26倍も、離れた所です。", "五稜郭は|海から2.6km", f"距離：{C_LAND}"),
            ("五稜郭の工事は、1857年に始まり、9年かかりました。", "1857年に始まり|完成まで9年", C_BUGYO),
            ("では、函館山から見る夜景は、なぜ、くびれているのでしょうか？", "函館山の夜景|なぜくびれている？", C_LAND),
        ],
        basis=["雑学: 奉行所と五稜郭", "雑学: 奉行所と五稜郭 (防備の問題などから移転、照合済み)", "結果 (元町公園の付近は海から0.1km)", "結果 (五稜郭の中心は今の海岸線から2.6km)", "雑学: 奉行所と五稜郭 (1857年に始まり、1866年に全部の工事が終わる)", "結果 (別の回)"],
        note="海からの距離は、いまの海岸線で測った物。大砲の届く距離の話は、確かめた資料が無いので入れていない。",
        description=f"""幕府の役所だった箱館奉行所は、はじめ函館山のふもとにありました。守りの問題などから内陸へ移すことになり、そのまわりに造られたのが五稜郭です。工事は1857年に始まり、1864年にほぼ完成、全部の工事が終わったのは1866年でした。

海からの距離は、いまの海岸線で測っています。五稜郭の絵は、形を簡単にした模式図です。

出典・素材
{S_BUGYO}
{S_LAND}""",
    ),
}


@lru_cache(1)
def data():
    d = json.loads((HERE / "out/data/hakodate-neck.json").read_text())
    return {k: [np.array(q) for q in v] for k, v in d.items()}


ALL = fit(140.694, 41.744, 140.795, 41.821, (20, 20, 960, 1050))
NECK = fit(140.698, 41.748, 140.745, 41.784, (20, 20, 960, 1050))


def town_map(cam, night=False, hill=GREEN):
    a = blank()
    a[:] = rgb(mix(WATER, BG, 0.55))
    rings_on(a, cam, data()["land"], LAND, 1, GREY, 4)
    rings_on(a, cam, data()["hill"], hill if not night else mix(GREEN, BG, 0.6))
    return a


@lru_cache(1)
def lights():
    """街の明かりのつぶ。低い陸の上に、ならべて置く (絵のための物で、建物の場所ではない)。"""
    lon, lat = np.meshgrid(np.arange(140.700, 140.80, 0.00125), np.arange(41.750, 41.83, 0.00095))
    m, h = np.zeros((1600, 1600), np.uint8), np.zeros((1600, 1600), np.uint8)
    s = lambda p: np.round((np.asarray(p) - [140.68, 41.73]) * [12000, 14000]).astype(np.int32)  # noqa: E731
    for q in data()["land"]:
        cv2.fillPoly(m, [s(q)], 255)
    for q in data()["hill"]:
        cv2.fillPoly(m, [s(q)], 0)
    m = cv2.erode(m, np.ones((9, 9), np.uint8))
    p = np.stack([lon.ravel(), lat.ravel()], 1)
    k = s(p)
    p = p[(k < 1600).all(1)]
    k = k[(k < 1600).all(1)]
    g = np.random.default_rng(3)
    p = p[(m[k[:, 1], k[:, 0]] > 0) & (g.random(len(p)) < 0.62)]
    return p + g.uniform(-0.0005, 0.0005, p.shape)


def glow(a, cam, u, q=1.0):
    p = xy(cam, lights())
    for i, v in enumerate(p[: int(len(p) * q)]):
        if 0 < v[0] < 1080 and 0 < v[1] < 1080:
            c = WHITE if math.sin(i * 2.3 + u * 16) > 0 else HIGH
            dot(a, *v, 5, c, 0)


def star(a, x, y, s, color=GREEN, moat=WATER, f=1.0, turn=0.0):
    """五稜郭の形 (星)。外が堀、中が土手。"""
    t = np.linspace(0, 2 * math.pi, 11)[:-1] - math.pi / 2 + turn
    r_ = np.where(np.arange(10) % 2 == 0, 1.0, 0.56)
    p = np.stack([np.cos(t) * r_, np.sin(t) * r_], 1)
    if moat:
        poly(a, p * s * 1.22 + [x, y], moat)
    poly(a, p * s + [x, y], color)
    q = np.vstack([p, p[:1]]) * s + [x, y]
    line(a, cut(q, 0, max(f, 0.01)), WHITE, max(4, int(s / 16)), halo=False)


def hakodate_neck(j, u):
    if j == 0:
        cam = drift(ALL, u, 0.07)
        a = town_map(cam, True)
        glow(a, cam, u, max(seg(u, 0, 0.3), 0.35))
        put(a, *(xy(cam, SUMMIT) + [10, 0]), "函館山", 88, WHITE)
        ask(a, 760, 850, 380, WHITE, seg(u, 0.25, 0.4), u)
        return a
    if j == 1:
        cam = drift(move(ALL, NECK, seg(u, 0, 0.35)), u, 0.05)
        a = town_map(cam)
        glow(a, cam, u)
        b, s = xy(cam, BAY), xy(cam, STRAIT)
        q = seg(u, 0.35, 0.5)
        put(a, 230, 330, "海", 220, ICE, q)
        put(a, 760, 900, "海", 220, ICE, q)
        arrow(a, b + [-170, -120], b + [-15, -10], CORAL, 18, seg(u, 0.5, 0.7))
        arrow(a, s + [160, 110], s + [15, 12], CORAL, 18, seg(u, 0.5, 0.7))
        return a
    if j == 2:
        a = blank()
        waves(a, 700, u)
        q = seg(u, 0.25, 0.75)
        poly(a, [(700, 720), (770, 640), (1080, 600), (1080, 1080), (640, 1080)], LAND)
        if q > 0:  # 砂が両側から積もって、島と陸の間を埋める
            poly(a, [(330, 740), (330 + 200 * q, 705), (720 - 160 * q, 705), (720, 740), (720, 1080), (330, 1080)], BROWN, q)
        poly(a, [(60, 1080), (90, 720), (170, 520), (250, 430), (320, 500), (390, 720), (420, 1080)], GREEN)
        for i in range(24):
            f = (u * 2 + i * 0.137) % 1
            if 0.15 < u < 0.8:
                dot(a, 440 + (i * 53) % 260, 560 + 170 * f, 8, BROWN, 0)
        put(a, 245, 340, "函館山", 112, WHITE)
        put(a, 860, 540, "陸", 130, WHITE)
        put(a, 555, 860, "砂", 170, WHITE, seg(u, 0.5, 0.65))
        put(a, 60, 130, "もとは島", 150, MINT, 1 - seg(u, 0.55, 0.7), "l")
        put(a, 60, 130, "つながった", 150, MINT, seg(u, 0.7, 0.82), "l")
        note(a, SKETCH, 930, 1018, "r")
        return a
    if j == 3:
        cam = drift(NECK, u, 0.05)
        a = town_map(cam)
        b, s = xy(cam, BAY), xy(cam, STRAIT)
        q = max(seg(u, 0, 0.4), 0.02)
        line(a, [b, b + (s - b) * q], CORAL, 24)
        dot(a, *b, 20, WHITE)
        dot(a, *(b + (s - b) * q), 20, WHITE)
        number(a, u, 917, "m", 170, 330, CORAL, end=0.45, x=490)
        put(a, 600, 960, "歩いて約12分", 108, WHITE, seg(u, 0.55, 0.7))
        return a
    if j == 4:
        a = blank()
        number(a, u, 2.2, "m", 200, 340, CORAL, form=".1f", end=0.4)
        waves(a, 900, u)
        poly(a, [(130, 1080), (150, 885), (200, 700), (780, 700), (830, 885), (850, 1080)], BROWN)  # 2.2m と、人と家の高さの比
        k = 200 / 2.2
        for x in (330,):
            person(a, x, 700, 1.7 * k / 142 * 1.0, WHITE)
        house(a, 560, 700, 1.9, HIGH)
        line(a, [(880, 900), (880, 900 - 200 * max(seg(u, 0.05, 0.4), 0.02))], CORAL, 16)
        for y in (900, 700):
            line(a, [(850, y), (910, y)], CORAL, 12)
        note(a, SKETCH, 60, 1018)
        return a
    a = blank()  # 2 つの札を並べて、どちらかを考えてもらう
    on = int(u * 6) % 2
    for i, x in enumerate((40, 505)):
        box(a, x, 230, x + 435, 760, mix(MINT, BG, 0.55) if on == i else LAND)
    poly(a, [(130, 290), (385, 290), (300, 420), (300, 440), (385, 570), (130, 570), (215, 440), (215, 420)], HIGH)
    star(a, 722, 435, 125, GREEN, WATER, 1, 0.3 * u)
    put(a, 257, 665, "くびれ", 124, WHITE)
    put(a, 722, 665, "五稜郭", 124, WHITE)
    put(a, 490, 120, "人の真ん中は", 130, WHITE)
    ask(a, 490, 900, 250, WHITE, 1, u)
    return a


def hakodate_centre(j, u):
    if j == 0:
        cam = drift(ALL, u, 0.05)
        a = town_map(cam)
        f = xy(cam, FORT)
        n = xy(cam, (140.7225, 41.7655))
        star(a, *f, 80, MINT, None, turn=u * 0.4)
        put(a, f[0], f[1] - 165, "五稜郭", 130, WHITE)
        put(a, n[0] + 90, n[1] + 40, "くびれ", 116, WHITE, 1, "l")
        ask(a, 890, 960, 200, WHITE, seg(u, 0.2, 0.35), u)
        return a
    if j == 1:
        a = blank()
        waves(a, 0, u, mix(WATER, BG, 0.55))
        q = seg(u, 0.1, 0.65)
        poly(a, [(330, 1080), (330, 760), (90, 420), (60, 0), (930, 0), (900, 420), (640, 760), (640, 1080)], LAND)
        for r_ in range(15):  # 南の細い所から北へ、家が増える
            y = 1010 - 68 * r_
            w = 120 if y > 760 else 120 + (760 - y) * 0.75
            if r_ / 15 < 0.25 + 0.75 * q:
                for x in np.arange(485 - min(w, 380), 485 + min(w, 380) + 1, 82):
                    house(a, x, y, 0.42)
        arrow(a, (485, 850), (485, 200), MINT, 30, seg(u, 0.2, 0.65))
        put(a, 720, 900, "くびれ", 104, WHITE, 1, "l")
        put(a, 490, 110, "北へ", 170, WHITE, seg(u, 0.5, 0.65))
        note(a)
        return a
    if j == 2:
        cam = drift(move(ALL, fit(140.725, 41.777, 140.79, 41.822, (20, 20, 960, 1050)), seg(u, 0, 0.4)), u, 0.05)
        a = town_map(cam)
        f, h = xy(cam, FORT), xy(cam, HEART)
        star(a, *f, 62 + 70 * seg(u, 0, 0.4), MINT, None)
        q = seg(u, 0.4, 0.55)
        if q > 0:
            dot(a, *h, 34 * q, CORAL)
            pulse(a, h, u, CORAL, 66)
            put(a, h[0] + 20, h[1] - 170, "人の真ん中", 130, CORAL, q)
        put(a, f[0], f[1] + 210, "五稜郭", 130, WHITE)
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.05, 0.5)
        k = 26.0  # 面積の比を、正方形の広さで見せる
        s0, s1 = math.sqrt(20.6) * k * 4, math.sqrt(20.6 + 23.0 * q) * k * 4
        x0, y1 = 60, 1000
        box(a, x0, y1 - s1, x0 + s1, y1, mix(MINT, BG, 0.45))
        box(a, x0, y1 - s0, x0 + s0, y1, MINT)
        put(a, x0 + s0 / 2, y1 - s0 / 2, "1960年", 116, WHITE)
        put(a, x0 + s1 / 2, y1 - s1 + 95, "2020年", 116, WHITE, seg(u, 0.4, 0.5))
        number(a, u, 2.1, "倍", 150, 260, MINT, form=".1f", start=0.05, end=0.5, x=520, unit_size=130)
        ring(a, x0 + s1, y1 - s1, 20 + 6 * math.sin(u * 24), WHITE, 8)
        return a
    if j == 4:
        a = blank()
        cells(a, u, 100, 7, CORAL, LAND, 10, 40, 330, 690, 0.05, 0.35)
        number(a, u, 7, "％", 170, 260, CORAL, end=0.35, x=400, pre="約", unit_size=130)
        for i in range(3):
            person(a, 800 + 62 * i, 640 + 10 * abs(math.sin(u * 14 + i)), 1.25, CORAL)
        put(a, 850, 760, "くびれと", 58, WHITE)
        put(a, 850, 840, "ふもと", 58, WHITE)
        return a
    a = blank()
    a[700:] = rgb(LAND)
    waves(a, 950, u)
    star(a, 490, 400, 300, GREEN, WATER, seg(u, 0, 0.8), 0.15 * u)
    put(a, 330, 830, "五稜郭", 170, WHITE)
    ask(a, 800, 810, 300, WHITE, 1, u)
    return a


def goryokaku_inland(j, u):
    if j == 0:
        cam = drift(ALL, u, 0.05)
        a = town_map(cam)
        f = xy(cam, FORT)
        star(a, *f, 90, MINT, None)
        put(a, f[0], f[1] - 175, "五稜郭", 140, WHITE)
        put(a, 130, 330, "海", 190, ICE)
        s = xy(cam, (140.7455, 41.7752))
        line(a, [f, f + (s - f) * max(seg(u, 0.1, 0.45), 0.02)], CORAL, 18)
        ask(a, 820, 870, 340, WHITE, seg(u, 0.3, 0.45), u)
        return a
    if j == 1:
        a = blank()
        waves(a, 860, u)
        poly(a, [(360, 1080), (390, 850), (1080, 790), (1080, 1080)], GREEN)
        ship(a, 170, 865 + 6 * math.sin(u * 20), 1.15, WHITE, GREY)
        q = seg(u, 0.3, 0.7)
        x = 480 + 340 * q
        hall(a, x, 845 - 0.087 * (x - 390), 1.0)
        arrow(a, (470, 560), (840, 530), MINT, 26, q)
        put(a, 170, 660, "海", 170, ICE)
        put(a, 490, 170, "守りやすい所へ", 128, WHITE, seg(u, 0.45, 0.6))
        put(a, 490, 330, "役所を移す", 112, MINT, seg(u, 0.2, 0.35))
        note(a)
        return a
    if j == 2:
        cam = drift(fit(140.698, 41.7555, 140.722, 41.774, (20, 20, 960, 1050)), u, 0.05)
        a = town_map(cam)
        p = xy(cam, (140.7100, 41.7655))
        put(a, 620, 130, "約100m", 200, CORAL, seg(u, 0.35, 0.5))
        hall(a, p[0], p[1] + 40, 1.0)
        pulse(a, p, u, CORAL, 130)
        put(a, p[0] + 160, p[1] + 60, "最初の役所", 100, WHITE, 1, "l")
        put(a, *(xy(cam, (140.7045, 41.7582)) + [60, 0]), "函館山", 120, WHITE)
        put(a, 110, 420, "海", 170, ICE)
        return a
    if j == 3:
        a = blank()
        hbars(a, u, [("はじめの役所", 0.1, "0.1km", GREY), ("五稜郭", 2.6, "2.6km", MINT)], 180, 330, h=130, size=120, word=72, end=0.5)
        star(a, 790, 900, 105, MINT, WATER, 1, u * 0.8)
        put(a, 60, 900, "26倍", 200, CORAL, seg(u, 0.55, 0.7), "l")
        return a
    if j == 4:
        a = blank()
        n = 9 * seg(u, 0.05, 0.6)
        star(a, 490, 590, 340, mix(GREEN, BG, 0.75 - 0.75 * n / 9), mix(WATER, BG, 0.7 - 0.7 * n / 9), n / 9)
        put(a, 490, 600, "9年", 260, WHITE, seg(u, 0.5, 0.62))
        put(a, 40, 100, "1857年", 130, WHITE, 1, "l")
        put(a, 940, 990, "1866年", 130, MINT, seg(u, 0.6, 0.72), "r")
        for i in range(3):
            person(a, 90 + 90 * i, 1010 - 14 * abs(math.sin(u * 20 + i)), 0.8, HIGH)
        return a
    cam = drift(ALL, u, 0.05)
    a = town_map(cam, True)
    glow(a, cam, u)
    put(a, 760, 780, "くびれ", 150, WHITE)
    ask(a, 780, 960, 210, WHITE, 1, u)
    return a


def hall(a, x, y, s=1.0):
    """奉行所 (瓦の屋根の役所)。"""
    box(a, x - 95 * s, y - 80 * s, x + 95 * s, y, HIGH)
    poly(a, [(x - 130 * s, y - 75 * s), (x + 130 * s, y - 75 * s), (x + 75 * s, y - 135 * s), (x - 75 * s, y - 135 * s)], GREY)
    box(a, x - 30 * s, y - 185 * s, x + 30 * s, y - 135 * s, HIGH)
    poly(a, [(x - 50 * s, y - 180 * s), (x + 50 * s, y - 180 * s), (x, y - 215 * s)], GREY)
    for d in (-60, 0, 60):
        box(a, x + (d - 16) * s, y - 58 * s, x + (d + 16) * s, y, BG)
