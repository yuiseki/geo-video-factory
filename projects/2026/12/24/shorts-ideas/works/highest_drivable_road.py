"""車で行ける高い道。根拠は projects/_ideas/highest-drivable-road/research/findings.md。"""

from kit import *

D = HERE / "out/data"
C_OWN = f"高さ：地理院タイルから計測 ／ 道：{OSM}"
C_ARMY = "観光庁 多言語解説文データベース ／ 模式図"
S_OWN = f"道の高さ　{S_GSI}（標高タイル）から計測\n道の形　{S_OSM}"
S_PEAK = "山の高さ　国土地理院「都道府県の最高地点」 https://www.gsi.go.jp/KOKUJYOHO/MOUNTAIN/todofuken.pdf"
relief("fuji-roads-wide", 138.46, 35.18, 139.0, 35.54, high=3800)

WORKS = {
    "norikura-engine": dict(
        title="バスで行ける日本一高い道は、なぜ造られた？",
        sub="岐阜県〜長野県 ｜ 乗鞍岳",
        head="なぜこんな高さに？",
        lines=[
            ("バスで行ける、日本でいちばん高い道は、なぜ造られたのでしょうか？", "日本一高いバスの道|なぜ造られた？", "模式図"),
            ("戦争中に、陸軍が、飛行機のエンジンを、山の上で試すためでした。", "飛行機のエンジンを|山の上で試すため", C_ARMY),
            ("高い山の上は、空気が薄いので、高い空を飛ぶときの様子に近いのです。", "山の上は空気が薄い|空の上に近い", "気圧：標準大気の式で計算 ／ 模式図"),
            ("この道の高さは、北海道のどの山の頂上よりも、上にあります。", "道が約2700m|北海道の山より高い", f"{C_OWN} ／ 国土地理院"),
            ("地元のバス会社の社長は、自分のお金で、道の幅を広げました。", "バス会社の社長が|60cm広げた", C_ARMY),
            ("では、自分の車で行けるいちばん高い所は、標高何メートルでしょうか？", "自分の車なら|標高何メートル？", "模式図"),
        ],
        basis=["6. 乗鞍岳", "6 (1941 年に陸軍航空本部がエンジンの高地試験場のために着工)", "6 (主な試験は過給器、薄い空気を押し込む装置)、9 (畳平の気圧は海面の 72 %)",
               "2 (2,716 m) と trivia 1 (旭岳 2,291 m)", "6 (軍の計画は幅 3 m、社長が私財で 3.6 m に)", "3 (もう 1 本で答える)"],
        note="バスが通る期間は、岐阜県側が5月15日〜10月31日、長野県側が7月1日〜10月31日。夏の公開が合う。",
        description=f"""岐阜県と長野県の間の乗鞍岳には、標高約2,716mを通るバスの道があります。自家用車は入れません。1941年に、陸軍が飛行機のエンジンの高地試験場のために造り始めた道がもとになりました。1970年代に、いまの2車線の道になっています。

軍の計画では道の幅は3mで、地元のバス会社の初代社長が私財を出して3.6mに広げました。試験場がどこまで使われたかは、資料によって違います。気圧は、標準大気の式で計算した目安で、標高約2,700mでは海面の72%ほどです。

出典・素材
道の歴史　観光庁 多言語解説文データベース https://www.mlit.go.jp/tagengo-db/R3-00341.html
試験場の歴史　建設コンサルタンツ協会 会誌306号 https://www.jcca.or.jp/kaishi/306/306_toku4.pdf
{S_OWN}
{S_PEAK}""",
    ),
    "fuji-by-car": dict(
        title="富士山は、車で標高何メートルまで行ける？",
        sub="富士山 ｜ 自家用車で行ける道",
        head="車でどこまで？",
        lines=[
            ("富士山は、車で標高何メートルまで行けるのでしょうか？", "富士山は車で|何メートルまで？", "模式図"),
            ("静岡県側の五合目まで行けて、およそ2380メートルです。", "静岡県側の五合目|約2380メートル", f"道：{OSM} ／ {C_GSI}"),
            ("自分の車で走れる舗装の道では、日本でいちばん高い所です。", "自分の車で走れる|舗装の道で1位", C_OWN),
            ("2位は、山梨県のおおだるみとうげで、差は20メートルほどです。", "2位は大弛峠|差は約20メートル", C_OWN),
            ("上から10か所を並べると、9か所が、中部地方に集まりました。", "上位10か所のうち|9か所が中部", f"{C_OWN} ／ 国勢調査の境界"),
            ("では、茨城県では、いちばん高い山の、どこまで車で行けるでしょうか？", "茨城でいちばん高い山|どこまで車で？", C_PREF),
        ],
        basis=["3. 順位", "2、3 (富士宮口五合目。測った値 2,379 m、公表値 2,380 m)", "3 (自家用車が入れる舗装の道の順位)", "3、trivia 6 (2,380 m と 2,360 m)",
               "5 (上位 10 か所のうち 9 か所が中部 9 県)", "4 (もう 1 本で答える)"],
        note="富士山スカイラインは冬に閉まる。夏の自家用車の規制の期間も、公開の前に確かめて概要欄に足す。",
        description=f"""自家用車で走れる舗装の道のうち、日本でいちばん高い所は、富士山スカイラインの終点、静岡県側の富士宮口五合目で、標高約2,380mです。2位は山梨県側から上る大弛峠で約2,360m、3位は富士スバルラインで約2,305mです。

高さは、道の線と標高データから測りました。トンネルと橋は除き、3kmより近い道は1か所にまとめました。県境の道は、いちばん高い所のある県で数えています。どの道も冬などに通れない期間があり、富士山の道には、自家用車が入れない時期があります。バスだけが通る道では、乗鞍岳がさらに高い所を通ります。

出典・素材
{S_OWN}
{S_PREF}""",
    ),
    "ibaraki-8m": dict(
        title="茨城県でいちばん高い山は、頂上の何メートル下まで車で行ける？",
        sub="47都道府県 ｜ 山と道の高さの差",
        head="頂上まであと何m？",
        lines=[
            ("茨城県でいちばん高い山は、頂上の何メートル下まで車で行ける？", "茨城でいちばん高い山|頂上まであと何m？", C_PREF),
            ("福島県との境のやみぞさんで、頂上の8メートルほど下までです。", "八溝山は|あと約8メートル", f"{C_OWN} ／ 国土地理院"),
            ("この差は、47都道府県の中で、いちばん小さくなりました。", "47都道府県で|差がいちばん小さい", f"{C_OWN} ／ 国土地理院"),
            ("2番目は千葉県で、いちばん高い山との差は、49メートルです。", "2番目は千葉県|差は49メートル", f"{C_OWN} ／ 国土地理院"),
            ("静岡県の富士山では、道の先に、1400メートルほど残ります。", "静岡県の富士山は|あと約1400m", f"{C_OWN} ／ 国土地理院"),
            ("あなたの県では、いちばん高い山の、どこまで車で行けるでしょうか？", "あなたの県の山は|どこまで車で行ける？", "模式図"),
        ],
        basis=["4. 県ごとの差", "4 (茨城県 8 m、八溝山 1,022 m)", "4 (どちらの数え方でも茨城県が最小。prefectures.csv で並べ直した)", "4 (千葉県 49 m)", "4 (静岡県 1,398 m)", "見た人への問い"],
        note="八溝山の林道は、冬は通行止めになる。",
        description=f"""都道府県ごとに、いちばん高い山と、自家用車で行けるいちばん高い舗装の道の、高さの差を比べました。いちばん小さいのは茨城県で、標高1,022mの八溝山の道が、頂上の約8m下まで届きます。2番目は千葉県で49m、静岡県は1,398mです。

高さは、道の線と標高データから測った値で、数mの誤差があります。県でいちばん高い道と、いちばん高い山は、同じ場所とは限りません。八溝山の林道は、冬の間は通行止めになります。

出典・素材
{S_OWN}
{S_PEAK}
{S_PREF}""",
    ),
}


@lru_cache(None)
def data(name):
    return json.loads((D / f"highest-drivable-road-{name}.json").read_text())


def bus(a, x, y, s=1.0, color=CORAL):
    """横から見たバス。y はタイヤの下。"""
    box(a, x - 125 * s, y - 125 * s, x + 125 * s, y - 20 * s, color)
    for i in range(4):
        box(a, x - 108 * s + 56 * s * i, y - 108 * s, x - 64 * s + 56 * s * i, y - 66 * s, mix(color, WHITE, 0.75))
    for d in (-72, 72):
        dot(a, x + d * s, y - 20 * s, 22 * s, WHITE, 5)


def engine(a, x, y, s, t):
    """台に載った飛行機のエンジンとプロペラ (横から)。"""
    box(a, x - 130 * s, y, x + 150 * s, y + 24 * s, BROWN)
    for d in (-100, 120):
        line(a, [(x + d * s, y + 10 * s), (x + d * s, y + 110 * s)], BROWN, int(18 * s))
    box(a, x - 90 * s, y - 130 * s, x + 120 * s, y - 10 * s, GREY)
    for i in range(4):
        box(a, x - 74 * s + 48 * s * i, y - 165 * s, x - 44 * s + 48 * s * i, y - 20 * s, mix(GREY, WHITE, 0.45))
    box(a, x - 140 * s, y - 84 * s, x - 90 * s, y - 56 * s, WHITE)
    h = 190 * s * abs(math.cos(t))
    poly(a, [(x - 150 * s, y - 70 * s - h), (x - 128 * s, y - 70 * s - h), (x - 134 * s, y - 70 * s), (x - 128 * s, y - 70 * s + h), (x - 150 * s, y - 70 * s + h), (x - 144 * s, y - 70 * s)], CORAL)
    dot(a, x - 140 * s, y - 70 * s, 18 * s, CORAL, 0)


ZIG = np.array([(60, 1010), (760, 930), (330, 830), (700, 730), (400, 630), (610, 540), (490, 450)], float)


def norikura_engine(j, u):
    if j == 0:
        a = blank()
        mountain(a, 490, 1050, 1080, 760, GREEN, True)
        line(a, ZIG, GREY, 40)
        f = 0.08 + 0.85 * u
        p = cut(ZIG, 0, f)[-1]
        bus(a, p[0], p[1] + 14, 0.9 - 0.35 * u)
        ask(a, 820, 270, 380, WHITE, seg(u, 0.05, 0.2), u)
        return a
    if j == 1:
        a = blank()
        mountain(a, 490, 1300, 1900, 560, GREEN)
        box(a, 180, 738, 800, 1080, GREEN)
        engine(a, 500, 630, 1.6, u * 60)
        for i in range(6):
            y = 380 + 60 * i
            x = 870 - (u * 1400 + 170 * i) % 300
            line(a, [(x, y), (x + 80, y)], ICE, 9, halo=False)
        put(a, 490, 150, "エンジンの試験", 126, WHITE)
        put(a, 490, 960, "1941年に着工", 120, MINT, seg(u, 0.35, 0.5))
        return a
    if j == 2:
        a = blank()
        rng = np.random.default_rng(3)
        poly(a, [(0, 1080), (0, 980), (330, 980), (640, 380), (1080, 380), (1080, 1080)], GREEN)
        for k, (x0, y0, n) in enumerate(((60, 600, 50), (650, 60, 36))):
            box(a, x0, y0, x0 + 300, y0 + 300, LAND)
            for x, y, s in rng.random((n, 3)):
                dot(a, x0 + 18 + 264 * ((x + 0.12 * math.sin(6 * u + 9 * s)) % 1), y0 + 18 + 264 * ((y + 0.12 * math.cos(6 * u + 7 * s)) % 1), 9, ICE, 0)
        put(a, 210, 500, "海の高さ", 92, WHITE)
        put(a, 800, 460, "山の上", 100, WHITE)
        put(a, 800, 640, "72%", 180, MINT, seg(u, 0.3, 0.45))
        put(a, 800, 790, "気圧（海面比）", 72, WHITE, seg(u, 0.35, 0.5))
        return a
    if j == 3:
        a = blank()
        k = 640 / 2716
        for x, h, c, t in ((270, 2291, LAND, 0), (720, 2716, GREEN, 0.12)):
            mountain(a, x, 890, 420, max(8, h * k * seg(u, t, t + 0.3)), c)
        line(a, [(40, 890), (940, 890)], GREY, 7, halo=False)
        y = 890 - 2716 * k
        line(a, [(940, y), (940 - 880 * seg(u, 0.4, 0.55), y)], CORAL, 9, dash=DASH, halo=False)
        if u > 0.35:
            bus(a, 720, y + 4, 0.55 + 0.02 * math.sin(u * 40))
        put(a, 270, 965, "北海道の旭岳", 76, WHITE)
        put(a, 720, 965, "バスの道", 84, WHITE)
        put(a, 270, 700, "2291m", 110, WHITE, seg(u, 0.2, 0.3))
        put(a, 700, 110, "約2700m", 160, MINT, seg(u, 0.35, 0.48))
        return a
    if j == 4:
        a = blank()
        k = 190
        w = 3 + 0.6 * seg(u, 0.2, 0.5)
        x0 = 490 - 1.8 * k
        box(a, 0, 420, 1080, 1080, GREEN)
        box(a, x0, 420, x0 + 3 * k, 1080, LAND)
        box(a, x0 + 3 * k, 420, x0 + w * k, 1080, MINT)
        bus(a, x0 + 1.5 * k, 940 - 340 * u, 1.35)
        arrow(a, (x0 + 1.5 * k, 370), (x0 + 8, 370), WHITE, 13)
        arrow(a, (x0 + 1.5 * k, 370), (x0 + w * k - 8, 370), WHITE, 13)
        put(a, 490, 270, f"幅 {w:.1f}m", 150, WHITE)
        put(a, 490, 100, "＋60cm", 170, MINT, seg(u, 0.4, 0.5))
        return a
    a = blank()
    mountain(a, 490, 1080, 1300, 700, WATER, True)
    p = np.array([(40, 1040), (250, 830), (420, 610)], float)
    line(a, p, GREY, 34)
    q = cut(p, 0, 0.1 + 0.85 * u)[-1]
    car(a, q[0], q[1] + 10, 1.2)
    put(a, 490, 160, "標高 ？ m", 200, WHITE)
    return a


def fuji(a, x, y, w, h):
    """富士山 (模式図)。"""
    t = np.linspace(-1, 1, 160)
    e = np.where(np.abs(t) < 0.06, 1, ((1 - np.abs(t)) / 0.94) ** 1.75)
    p = np.stack([x + w / 2 * t, y - h * e], 1)
    poly(a, np.vstack([p, [(x + w / 2, y), (x - w / 2, y)]]), WATER)
    k = e > 0.8
    s = p[k]
    n = len(s)
    z = np.stack([np.linspace(s[-1][0], s[0][0], 9), y - h * (0.8 + 0.06 * (np.arange(9) % 2) * ((np.arange(9) > 0) & (np.arange(9) < 8)))], 1)
    if n:
        poly(a, np.vstack([s, z]), WHITE)
    return p


def fuji_by_car(j, u):
    if j == 0:
        a = blank()
        p = fuji(a, 490, 960, 1040, 780)
        box(a, 0, 960, 1080, 1080, LAND)
        q = p[: 80]
        f = 0.05 + 0.6 * u
        line(a, q, GREY, 22, f)
        c = cut(q, 0, f)[-1]
        car(a, c[0] - 10, c[1] + 6, 1.1)
        put(a, 190, 240, "？m", 180, WHITE)
        return a
    if j == 1:
        cam = drift(fit(138.56, 35.27, 138.90, 35.46, (40, 100, 950, 1000)), u, 0.06)
        a = ground("fuji-roads-wide", cam)
        p, top = xy(cam, (138.73335, 35.33678)), xy(cam, (138.7274, 35.3606))
        put(a, top[0], top[1] - 70, "山頂", 100, WHITE)
        dot(a, *top, 16, WHITE)
        dot(a, *p, 26, CORAL)
        pulse(a, p, u, CORAL, 56)
        put(a, p[0], p[1] + 125, "五合目", 110, WHITE, seg(u, 0.05, 0.2))
        number(a, u, 2380, "m", 130, 230, MINT, ".0f", pre="約", end=0.45)
        return a
    if j == 2:
        a = blank()
        mountain(a, 490, 900, 900, 560, GREEN)
        for i, (h, w, c) in enumerate(((330, 270, CORAL), (240, 270, MINT), (180, 270, GREY))):
            x = (490, 210, 770)[i]
            q = seg(u, 0.12 * (2 - i), 0.12 * (2 - i) + 0.2)
            box(a, x - w / 2, 1000 - h * q, x + w / 2, 1000, c)
            put(a, x, 1000 - h * 0.45, str(i + 1), 150, WHITE, q)
        car(a, 490, 672 - 8 * abs(math.sin(u * 16)), 1.5)
        put(a, 490, 130, "舗装の道で日本一", 108, WHITE)
        return a
    if j == 3:
        a = blank()
        k = 560 / 2380
        for x, h, n, c, t in ((260, 2380, "富士山", CORAL, 0), (700, 2360, "大弛峠", MINT, 0.12)):
            q = seg(u, t, t + 0.33)
            box(a, x - 150, 890 - h * k * q, x + 150, 890, c)
            put(a, x, 965, n, 110, WHITE)
            put(a, x, 560, f"{h}m", 124, WHITE, seg(q, 0.8, 1))
            if q >= 1:
                car(a, x + 40 * math.sin(u * 9 + x), 890 - h * k + 4, 0.9)
        line(a, [(40, 890), (940, 890)], GREY, 7, halo=False)
        put(a, 490, 120, "差は約20m", 165, WHITE, seg(u, 0.42, 0.55))
        return a
    if j == 4:
        cam = drift(fit(136.2, 34.5, 140.2, 38.0, (40, 60, 950, 1020)), u, 0.05)
        chubu = ("新潟県", "富山県", "石川県", "福井県", "山梨県", "長野県", "岐阜県", "静岡県", "愛知県")
        a = land(cam, {p: mix(MINT, BG, 0.55) for p in chubu})
        g = [(x[1], x[2], x[4]) for x in data("top")] + [(138.663, 35.873, "山梨県")]
        g.sort(key=lambda x: x[2] == "群馬県")
        for i, (x, y, p) in enumerate(g[:10]):
            q = seg(u, 0.04 * i, 0.08 + 0.04 * i)
            if q > 0:
                dot(a, *xy(cam, (x, y)), 22 * q, WHITE if p == "群馬県" else CORAL)
        k = int(u * 20) % len(g)
        pulse(a, xy(cam, g[k][:2]), u, WHITE, 36)
        put(a, 60, 130, "中部に9か所", 140, WHITE, seg(u, 0.35, 0.5), "l")
        return a
    cam = drift(look("茨城県", area=(120, 330, 900, 1010)), u, 0.05)
    a = land(cam, {"茨城県": MINT})
    p = xy(cam, (140.273, 36.93))
    mountain(a, p[0] + 10, p[1] + 60, 260, 170, WHITE)
    pulse(a, (p[0] + 10, p[1] - 20), u, CORAL, 120)
    ask(a, 440, 620, 420, WHITE, seg(u, 0.1, 0.25), u)
    return a


def ibaraki_8m(j, u):
    if j == 0:
        cam = drift(look("茨城県", area=(120, 330, 900, 1010)), u, 0.06)
        a = land(cam, {"茨城県": MINT})
        p = xy(cam, (140.273, 36.93))
        mountain(a, p[0] + 10, p[1] + 60, 280, 190, WHITE)
        pulse(a, (p[0] + 10, p[1] - 20), u, CORAL, 130)
        put(a, *xy(cam, (140.36, 36.32)), "茨城県", 130, WHITE)
        put(a, 60, 130, "あと？m", 170, WHITE, seg(u, 0.1, 0.25), "l")
        return a
    if j == 1:
        a = blank()
        x = np.linspace(0, 1080, 120)
        y = 520 + 330 * (np.abs(x - 640) / 640) ** 1.3
        poly(a, np.vstack([np.stack([x, y], 1), [(1080, 1080), (0, 1080)]]), GREEN)
        r0 = 780
        line(a, [(0, 960), (260, r0), (330, r0)], GREY, 50)
        c = seg(u, 0, 0.4)
        car(a, 60 + 220 * c, 930 - 150 * c + 15, 1.0)
        line(a, [(330, r0 - 10), (640, r0 - 10)], WHITE, 8, dash=DASH, halo=False)
        arrow(a, (640, r0 - 10), (640, 535), CORAL, 18, seg(u, 0.35, 0.5))
        for i, s in ((820, 1.0), (930, 0.8)):
            tree(a, i, 630 + 0.1 * i - 60, s)
        number(a, u, 8, "m", 220, 330, MINT, pre="約", start=0.2, end=0.48)
        put(a, 700, 940, "八溝山", 130, WHITE)
        if u > 0.5:
            pulse(a, (640, 650), u, WHITE, 100)
        return a
    if j == 2:
        a = blank()
        g = sorted(data("gaps"), key=lambda x: x[2])
        big = g[-1][2]
        n = 47 * seg(u, 0, 0.45)
        for i, (p, _, d) in enumerate(g):
            if i < n:
                x = 60 + 18.6 * i
                box(a, x, 860 - 560 * d / big, x + 13, 860, CORAL if i == 0 else GREY)
        line(a, [(40, 860), (945, 860)], GREY, 6, halo=False)
        arrow(a, (66, 660), (66, 815 + 8 * math.sin(u * 22)), CORAL, 16)
        put(a, 60, 590, "茨城県", 120, CORAL, 1, "l")
        put(a, 60, 170, "山と道の高さの差", 100, WHITE, 1, "l")
        note(a, "左から小さい順。47都道府県")
        return a
    if j == 3:
        a = blank()
        k = 10
        for x, d, n, c, t in ((260, 8, "茨城県", CORAL, 0.05), (700, 49, "千葉県", MINT, 0.15)):
            q = seg(u, t, t + 0.3)
            box(a, x - 130, 850 - d * k * q, x + 130, 850, c)
            put(a, x, 940, n, 120, WHITE)
            put(a, x, 850 - d * k - 100, f"{d}m", 180, c, seg(q, 0.6, 1))
        line(a, [(40, 850), (940, 850)], GREY, 7, halo=False)
        s = (u * 1.3) % 1
        dot(a, 700, 850 - 490 * s, 16, WHITE)
        put(a, 330, 80, "山と道の差", 110, WHITE)
        return a
    if j == 4:
        a = blank()
        p = fuji(a, 490, 990, 1060, 800)
        r0 = 990 - 800 * 2378 / 3776
        q = p[:80]
        k = np.argmin(np.abs(q[:, 1] - r0))
        line(a, q[: k + 1], GREY, 22, seg(u, 0, 0.35))
        c = cut(q[: k + 1], 0, max(0.02, seg(u, 0, 0.35)))[-1]
        car(a, c[0] - 20, c[1] + 6, 0.9)
        line(a, [(c[0], r0), (800, r0)], WHITE, 8, dash=DASH, halo=False) if u > 0.35 else None
        arrow(a, (800, r0), (800, 200), CORAL, 20, seg(u, 0.35, 0.55))
        put(a, 60, 110, "あと約1400m", 140, CORAL, seg(u, 0.4, 0.52), "l")
        put(a, 490, 880, "静岡県の富士山", 110, WHITE)
        if u > 0.55:
            dot(a, 800, r0 - (r0 - 210) * ((u - 0.55) / 0.45), 17, WHITE)
        return a
    a = blank()
    for i, (x, h, c) in enumerate(((170, 330, GREEN), (490, 560, WATER), (800, 420, BROWN))):
        mountain(a, x, 960, 380, h, c)
        f = 0.5 + 0.35 * math.sin(u * 7 + 2 * i)
        car(a, x - 190 + 150 * f, 960 - h * 0.85 * f + 8, 0.9)
        put(a, x, 960 - h - 110, "？", 190, WHITE)
    box(a, 0, 960, 1080, 1080, LAND)
    return a
