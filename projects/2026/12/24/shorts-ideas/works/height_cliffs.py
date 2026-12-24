"""建物の高さの崖と、そろった高さ。根拠は projects/_ideas/height-cliffs/research/findings.md と trivia.md。"""

from kit import *

C_PL = "建物の高さ：国土交通省 PLATEAU を加工"
S_PL = "建物の高さ　国土交通省 PLATEAU「3D都市モデル」を加工して計算 https://www.mlit.go.jp/plateau/"
C_FUK = "福岡市「航空法の高さ制限の緩和」"
S_FUK = "福岡市「航空法の高さ制限の緩和」 https://www.city.fukuoka.lg.jp/jutaku-toshi/kaihatsu/shisei/tbb_kiseikanwa.html"
C_GINZA = "中央区「銀座地区地区計画」"
S_GINZA = "中央区「銀座地区地区計画」計画書 https://www.city.chuo.lg.jp/documents/5159/ginzatikutikukeikaku.pdf"

WORKS = {
    "building-cliff": dict(
        title="東京の高いビルの街は、なぜ道1本で急に低くなる？",
        sub="東京23区 ｜ 建物の高さ",
        head="道1本で急に低い",
        lines=[
            ("東京の高いビルの街は、なぜ道1本で、急に低くなるのでしょう？", "東京のビルの街|道1本で急に低い", SKETCH),
            ("大きくまとめた土地と、小さく分かれた土地が、となり合うからかもしれません。", "大きな土地の隣に|小さな土地", C_PL),
            ("麻布台ヒルズのビルは、道の東の街の、およそ25倍の高さです。", "麻布台ヒルズは|東の街の25倍", C_PL),
            ("でも、建ててよい大きさの上限は、高い側も低い側も、ほぼ同じです。", "決まりの上限は|どちらもほぼ同じ", f"{C_PL} ／ 東京都の敷地の容積率"),
            ("東京23区を升目で数えると、高さの崖は、860組です。", "東京23区に|高さの崖が860組", C_PL),
            ("では、銀座のビルが、同じ高さにそろって見えるのは、なぜでしょうか？", "銀座のビルは|なぜそろって見える", SKETCH),
        ],
        basis=["発見1", "発見1 (仮説。高い側7棟と571m2、低い側17棟と176m2)", "東京の崖の数と場所 (306.9mと12.4m、24.8倍)",
               "発見1 (指定容積率の中央値 400％と379％)", "東京の崖の数と場所 (860組、100mの升目)", "指定された場所の確かめ (銀座)"],
        note="理由は仮説なので「かもしれません」のまま使う。",
        description=f"""東京23区を100メートルの升目に切り、となりの升目と建物の高さが30メートル以上、しかも3倍以上違う所を「高さの崖」として数えると、860組ありました。高い側は大きな敷地に少ない建物、低い側は小さな敷地に多い建物、という違いがあります。建ててよい床の広さの上限（指定容積率）の中央値は、400％と379％で、ほとんど同じでした。土地をまとめたことが崖の理由、というのは仮説です。

麻布台の25倍は、升目の平均の高さ、約307メートルと約12メートルの比です。

出典・素材
{S_PL}""",
    ),
    "ginza-56m": dict(
        title="銀座の大通りのビルは、なぜ同じ高さでそろっている？",
        sub="東京都中央区 ｜ 銀座",
        head="なぜそろっている？",
        lines=[
            ("銀座の大通りのビルは、なぜ、同じ高さで、そろっているのでしょうか？", "銀座の大通り|高さがそろう", OSM),
            ("銀座の大通りの建物は、56メートルまでと、決められているからです。", "銀座の大通りは|56mまで", C_GINZA),
            ("屋上の看板を足しても、10メートル上の、66メートルまでです。", "屋上の看板も|66mまで", C_GINZA),
            ("細い道では、もっと低く、幅4メートルの道なら、18メートルまで。", "細い道はもっと低い|幅4mなら18m", C_GINZA),
            ("ギンザシックスは、床を増やす特例を受けても、56メートルを守りました。", "GINZA SIXも|56mを守った", "東京都の都市計画資料「銀座六丁目10地区」"),
            ("では、福岡の博多駅のまわりに、高いビルが無いのは、なぜでしょうか？", "博多駅のまわり|なぜ高いビルが無い", SKETCH),
        ],
        basis=["指定された場所の確かめ (銀座)", "雑学: 銀座ルール (幅20m以上の道、56m)", "雑学: 銀座ルール (上限に10mを加えた値)",
               "雑学: 銀座ルール (幅4m以上6m未満、18m)", "雑学: 銀座ルール (容積率1,360％、高さ56m)", "福岡 (最も高い建物は65.2m)"],
        note="",
        description=f"""銀座の地区計画では、建物の高さの上限が、前の道の幅で決まります。指定容積率800％の区域では、幅20メートル以上の道に面する所で56メートル、幅4メートル以上6メートル未満の道では18メートルです。屋上の広告塔などを入れても、上限に10メートルを足した高さまでです。昭和通りの側には、これより高い建物もあります。

出典・素材
最初の地図　{S_OSM}
{S_GINZA}
GINZA SIX　東京都 都市計画資料 https://www.toshiseibi.metro.tokyo.lg.jp/bosai/pdf/kushi_data_32.pdf
{S_PL}""",
    ),
    "hakata-65m": dict(
        title="福岡の博多駅のまわりには、なぜ100メートルのビルが無い？",
        sub="福岡市 ｜ 博多駅と福岡空港",
        head="なぜ高くできない？",
        lines=[
            ("福岡の博多駅のまわりには、なぜ、100メートルのビルが無いのでしょうか？", "博多駅のまわり|なぜ高くない？", C_PL),
            ("福岡空港が近く、飛行機のために、建物の高さに上限があるからです。", "福岡空港が近く|高さに上限", C_FUK),
            ("博多駅のまわりで、いちばん高い建物は、65メートルでした。", "博多駅の一番は|65m", C_PL),
            ("東京駅のそばには、200メートルの建物があります。3倍の高さです。", "東京駅は200m|博多駅の3倍", C_PL),
            ("福岡の天神では、上限を上げて、115メートルにした所もあります。", "天神は上限が上がり|115mの所も", C_FUK),
            ("では、あなたの街でいちばん高い建物は、何メートルでしょうか？", "あなたの街の一番|何メートル？", SKETCH),
        ],
        basis=["福岡", "雑学: 福岡 (空港の高さ制限)", "福岡 (65.2m。東西1.4km、南北1.1km)", "東京駅 (八重洲側202m)", "雑学: 福岡 (約76mから約115m、2017年)", "次の問い"],
        note="博多駅のまわりの65mは2024年度のデータ。公開の前に、新しい高い建物ができていないかを見る。",
        description=f"""福岡市によると、天神など空港に近い所では、航空法で建物の高さが制限されてきました。博多駅のまわり（東西1.4キロ、南北1.1キロ）の建物を2024年度の3D都市モデルで調べると、いちばん高い建物は約65メートルでした。天神は2014年に国家戦略特区になり、場所によっては約115メートルまで緩和されています。

動画のビルの絵は模式図です。東京駅のそばの建物は、八重洲の側の約202メートルの建物です。

出典・素材
{S_FUK}
{S_PL}""",
    ),
}


def road(a, x0, x1, y=930, u=0.0, w=70):
    box(a, x0, y, x1, y + w, "#2b2b33")
    for i in range(12):
        x = x0 + (i * 120 + u * 500) % (x1 - x0)
        line(a, [(x, y + w / 2), (min(x + 50, x1), y + w / 2)], GREY, 8, halo=False)


def sign(a, x, y, w, h, text, size, color=MINT):
    box(a, x - w / 2, y - h / 2, x + w / 2, y + h / 2, color)
    put(a, x, y, text, size, WHITE)


def dim(a, x, y0, y1, color=CORAL, w=12):
    """高さを示す、上下に止めの付いた線。"""
    line(a, [(x, y0), (x, y1)], color, w)
    for y in (y0, y1):
        line(a, [(x - 30, y), (x + 30, y)], color, w)


def ground_line(a, y=930):
    box(a, 0, y, 1080, 1080, "#2b2b33")


def tower(a, x, y, w, h, u=0.0, color=GREY):
    """窓に順に明かりが付くビル。"""
    box(a, x - w / 2, y - h, x + w / 2, y, color)
    k, n = max(1, int(w // 42)), max(1, int(h // 52))
    s = w / k
    for i in range(n):
        for j in range(k):
            on = math.sin(i * 7.3 + j * 3.1 + u * 9) > -0.2
            box(a, x - w / 2 + s * j + s * 0.22, y - h + 14 + 52 * i, x - w / 2 + s * j + s * 0.78, y - h + 42 + 52 * i, mix(ICE, color, 0.35) if on else mix(color, BG, 0.45))


def building_cliff(j, u):
    a = blank()
    if j == 0:
        ground_line(a)
        for i, (x, w, h) in enumerate(((90, 150, 640), (270, 170, 800), (440, 130, 700))):
            tower(a, x, 930, w, h, u)
        for i in range(4):
            house(a, 660 + 105 * i, 930, 0.62)
        car(a, 545, 925, 0.62)
        ask(a, 760, 440, 430, WHITE, seg(u, 0.1, 0.25), u)
        arrow(a, (560, 180), (560, 800), CORAL, 18, seg(u, 0.3, 0.7))
        return a
    if j == 1:
        put(a, 235, 110, "大きな土地", 84, MINT)
        put(a, 735, 110, "小さな土地", 84, CORAL)
        q = seg(u, 0.05, 0.4)
        box(a, 40, 200, 440, 900, mix(MINT, BG, 0.55))
        box(a, 140, 360, 340, 740, mix(MINT, BG, 0.15))
        box(a, 455, 180, 520, 920, "#2b2b33")
        n = 0
        for r_ in range(6):
            for c in range(4):
                if n / 24 < q:
                    x, y = 540 + 105 * c, 200 + 118 * r_
                    box(a, x, y, x + 95, y + 106, mix(CORAL, BG, 0.65))
                    box(a, x + 18, y + 20, x + 76, y + 84, CORAL)
                n += 1
        for i in range(4):
            box(a, 480, 200 + (i * 190 + u * 500) % 700, 494, 260 + (i * 190 + u * 500) % 700, GREY)
        put(a, 240, 550, "ビル1つ", 96, WHITE, seg(u, 0.4, 0.55))
        put(a, 735, 550, "家がたくさん", 72, WHITE, seg(u, 0.5, 0.65))
        note(a, "上から見た模式図", 60, 985)
        return a
    if j == 2:
        ground_line(a, 960)
        q = seg(u, 0, 0.4)
        h = 860
        tower(a, 180, 960, 200, max(h * q, 20), u)
        for i in range(6):  # 実物の高さの比 (307m と 12.4m)
            box(a, 420 + 90 * i, 960 - h * 12.4 / 306.9, 490 + 90 * i, 960, CORAL)
        put(a, 650, 215, "約307m", 124, WHITE, seg(u, 0.3, 0.42))
        number(a, u, 25, "倍", 510, 330, MINT, x=640, end=0.45, unit_size=150)
        put(a, 670, 820, "約12m", 124, CORAL, seg(u, 0.45, 0.58))
        arrow(a, (900, 700), (900, 890), CORAL, 14, seg(u, 0.6, 0.85))
        return a
    if j == 3:
        put(a, 490, 110, "建ててよい床の広さ", 88, WHITE)
        vbars(a, u, [("高い側", 400, "400％", MINT), ("低い側", 379, "379％", CORAL)], top=370, size=150, word=104, width=300, end=0.45, together=True)
        put(a, 490, 620 + 6 * math.sin(u * 20), "ほぼ同じ", 150, WHITE, seg(u, 0.5, 0.65))
        return a
    if j == 4:
        x = 0
        for i in range(22):  # 高い所と低い所が隣り合う街並みが、右へ流れる
            hh = (90, 520, 110, 80, 430, 95, 330, 70)[i % 8]
            x = i * 110 - u * 330
            if -120 < x < 1080:
                box(a, x, 1000 - hh, x + 104, 1000, GREY if hh > 200 else HIGH)
                nx = (90, 520, 110, 80, 430, 95, 330, 70)[(i + 1) % 8]
                if abs(nx - hh) > 200:
                    line(a, [(x + 107, 1000 - hh), (x + 107, 1000 - nx)], CORAL, 14)
        ground_line(a, 1000)
        number(a, u, 860, "組", 240, 330, CORAL, end=0.45, unit_size=130)
        note(a, "100m四方の升目で、となりと比べた", 60, 1038)
        return a
    ground_line(a)
    for i in range(6):
        tower(a, 95 + 160 * i, 930, 145, 420, u, (GREY, HIGH)[i % 2])
    line(a, [(20, 505), (20 + 940 * max(seg(u, 0.05, 0.6), 0.01), 505)], MINT, 16)
    put(a, 330, 250, "銀座", 230, WHITE)
    ask(a, 760, 260, 330, WHITE, 1, u)
    return a


@lru_cache(1)
def opening():
    """最初の場面の地図。openings_data.py が作る。"""
    return json.loads((HERE / "out/data/opening-ginza.json").read_text())


def ginza_56m(j, u):
    a = blank()
    if j == 0:
        cam = drift(fit(139.7604, 35.6671, 139.7694, 35.6752, (10, 230, 970, 1040)), u, 0.05)
        a = blank()
        d = opening()
        q = seg(u, 0.02, 0.4)
        rings_on(a, cam, [np.array(g) for g in d["other"]], LAND, 1)
        rings_on(a, cam, [np.array(g) for g in d["front"]], mix(GREY, MINT, 0.35 + 0.65 * q), 1, BG, 2)
        for g in d["street"]:
            line(a, xy(cam, np.array(g)), WHITE, 12, halo=False)
        long = xy(cam, np.array([(139.7612, 35.6677), (139.7686, 35.6746)]))
        dot(a, *(long[0] + (long[1] - long[0]) * ((u * 1.6) % 1)), 18, CORAL)
        put(a, 60, 120, "銀座の大通り", 130, WHITE, 1, "l")
        ask(a, 830, 880, 300, WHITE, 1, u)
        return a
    if j == 1:
        ground_line(a)
        for i in range(5):
            tower(a, 110 + 190 * i, 930, 172, 560, u, (GREY, HIGH)[i % 2])
        for i, x in enumerate((130, 420, 700)):
            person(a, (x + u * 160) % 960, 1000, 0.55, WHITE)
        q = seg(u, 0.05, 0.4)
        line(a, [(20, 365), (960, 365)], CORAL, 18)
        dim(a, 490, 930 - 560 * max(q, 0.05), 930)
        number(a, u, 56, "mまで", 190, 300, CORAL, end=0.4, unit_size=130)
        return a
    if j == 2:
        ground_line(a)
        tower(a, 270, 930, 380, 560, u, GREY)
        q = seg(u, 0.1, 0.4)
        box(a, 130, 370 - 100 * q, 410, 370, MINT)
        if q > 0.9:
            put(a, 270, 320, "看板", 84, WHITE)
        dim(a, 540, 370, 930, CORAL)
        put(a, 590, 650, "56m", 160, CORAL, 1, "l")
        dim(a, 540, 370 - 100 * max(q, 0.05), 370, MINT)
        put(a, 590, 315, "＋10m", 120, MINT, seg(u, 0.25, 0.4), "l")
        put(a, 490, 130, "全部で66mまで", 124, WHITE, seg(u, 0.5, 0.65))
        for i in range(3):
            dot(a, 190 + 80 * i, 245 - 6, 14 + 6 * math.sin(u * 30 + i * 2), WHITE if q > 0.9 else BG, 0)
        return a
    if j == 3:
        put(a, 490, 100, "道の幅と、高さの上限", 84, WHITE)
        vbars(a, u, [("幅4m", 18, "18m", CORAL), ("幅10m", 40, "40m", GREY), ("幅20m", 56, "56m", MINT)], base=830, top=330, size=132, word=84, end=0.55)
        for i, w in enumerate((18, 45, 90)):  # 道の幅の印
            box(a, 190 + 300 * i - w * 1.3, 960, 190 + 300 * i + w * 1.3, 1000, "#2b2b33")
            f = (u * 3 + i * 0.3) % 1
            line(a, [(190 + 300 * i, 962 + 26 * f), (190 + 300 * i, 970 + 26 * f)], WHITE, 6, halo=False)
        return a
    if j == 4:
        ground_line(a)
        q = seg(u, 0.05, 0.4)
        w = 420 + 420 * q  # 床を増やしても、上には伸びない
        tower(a, 490, 930, w, 500, u, GREY)
        line(a, [(20, 425), (960, 425)], CORAL, 18)
        put(a, 490, 660, "GINZA SIX", 124, WHITE)
        put(a, 490, 170, "高さは56m", 170, CORAL, seg(u, 0.4, 0.55))
        put(a, 490, 320, "のまま", 110, WHITE, seg(u, 0.5, 0.65))
        note(a)
        return a
    ground_line(a)
    for i in range(6):
        tower(a, 90 + 165 * i, 930, 150, (260, 300, 240, 310, 270, 290)[i], u, (HIGH, GREY)[i % 2])
    plane(a, 1100 - 1300 * u, 470 + 20 * u, 1.9, 184)
    put(a, 340, 210, "博多駅", 200, WHITE)
    ask(a, 840, 230, 280, WHITE, 1, u)
    return a


def hakata_65m(j, u):
    a = blank()
    if j == 0:
        ground_line(a)
        for i in range(6):
            tower(a, 90 + 165 * i, 930, 150, (300, 330, 290, 340, 310, 320)[i], u, (HIGH, GREY)[i % 2])
        train(a, 100 + 700 * u, 1010, 0, 0.7)
        put(a, 490, 150, "博多駅", 210, WHITE)
        for x in range(40, 940, 70):
            line(a, [(x, 420), (x + 36, 420)], CORAL, 14, halo=False)
        put(a, 280, 335, "100m", 120, CORAL, 1)
        ask(a, 800, 370, 280, WHITE, seg(u, 0.2, 0.35), u)
        return a
    if j == 1:
        ground_line(a)
        q = seg(u, 0.05, 0.45)
        poly(a, [(0, 0), (1080, 0), (1080, 760), (960, 760), (0, 420)], mix(CORAL, BG, 0.72), max(q, 0.01))
        line(a, [(960, 760), (960 - 960 * max(q, 0.01), 760 - 340 * max(q, 0.01))], CORAL, 18)
        for i in range(5):
            tower(a, 80 + 150 * i, 930, 130, 330 - 25 * i, u, (HIGH, GREY)[i % 2])
        f = (u * 1.1) % 1
        plane(a, 30 + 850 * f, 215 + 400 * f, 1.9, -20)
        put(a, 930, 985, "福岡空港", 96, WHITE, 1, "r")
        put(a, 940, 130, "建てられない高さ", 100, CORAL, seg(u, 0.5, 0.65), "r")
        note(a, SKETCH, 40, 1000)
        return a
    if j == 2:
        ground_line(a)
        for i, h in enumerate((300, 420, 340)):
            tower(a, 110 + 165 * i, 930, 150, h * seg(u, 0, 0.35) + 5, u, (HIGH, GREY)[i % 2])
        dim(a, 520, 930 - 420 * max(seg(u, 0, 0.35), 0.03), 930)
        number(a, u, 65, "m", 230, 400, CORAL, end=0.4)
        put(a, 760, 700, "博多駅の", 92, WHITE)
        put(a, 765, 820, "まわりの一番", 64, WHITE)
        plane(a, 1080 - 1250 * u, 445, 1.1, 184)
        return a
    if j == 3:
        vbars(a, u, [("博多駅", 65, "65m", CORAL), ("東京駅", 202, "202m", MINT)], top=230, size=150, word=112, width=260, end=0.5)
        put(a, 265, 330 + 8 * math.sin(u * 20), "3倍", 230, WHITE, seg(u, 0.55, 0.7))
        return a
    if j == 4:
        ground_line(a)
        q = seg(u, 0.1, 0.5)
        h = 440 + 226 * q  # 76m から 115m (実物の比)
        tower(a, 230, 930, 260, h, u)
        line(a, [(40, 930 - h), (520, 930 - h)], CORAL, 18)
        put(a, 740, 150, "天神", 170, WHITE)
        put(a, 740, 780, "約76m", 110, GREY)
        arrow(a, (740, 700), (740, 540), WHITE, 18, seg(u, 0.3, 0.5))
        put(a, 740, 430, "約115m", 140, CORAL, seg(u, 0.45, 0.6))
        return a
    ground_line(a)
    for i in range(5):
        tower(a, 100 + 195 * i, 930, 150, 130 + 330 * abs(math.sin(u * 3 + i * 1.3)), u, (HIGH, GREY, MINT)[i % 3])
    put(a, 330, 230, "あなたの街", 116, WHITE)
    ask(a, 830, 240, 280, WHITE, 1, u)
    return a
