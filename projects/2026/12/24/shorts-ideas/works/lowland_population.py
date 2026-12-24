"""海より低い土地に住む人と、住む人の標高。根拠は projects/_ideas/lowland-population/research/findings.md。"""

from kit import *

C_POP = "令和2年国勢調査・標高のデータ（国土地理院など）から計算"
C_CELL = "令和2年国勢調査・地理院タイルから計算 ／ 県の形：国勢調査の境界データ"
S_LOW = f"""人口　「令和2年国勢調査」250mメッシュ（総務省統計局、e-Stat）を加工
標高　国土数値情報「標高・傾斜度5次メッシュ」と、{S_GSI}（標高タイル）を加工
{S_PREF}"""
HOW = "250mのマスごとに、平均の標高と人口を重ねて数えました。家の床の高さではなく、マスの平均の高さです。標高は、東京湾の平均の海面を0mとしたものです。三大湾のまわりと大潟村は新しい標高タイル、ほかは2009年のデータを使いました。"

WORKS = {
    "below-sea-people": dict(
        title="海より低い土地に、日本人は何人住んでいる？",
        sub="全国 ｜ 標高0メートルより下",
        head="海より下に何人？",
        lines=[
            ("海より低い土地に、日本人は、何人住んでいるでしょうか？", "海より低い土地に|何人住んでいる？", "模式図"),
            ("約180万人。70人に1人が、海より低い土地に住んでいます。", "およそ180万人|70人に1人", C_POP),
            ("そのうち半分あまりは、東京都の人です。", "その半分あまりは|東京都の人", C_CELL),
            ("いちばん多いのは江戸川区で、およそ32万人。区民の半分近くです。", "いちばん多いのは|江戸川区の32万人", C_POP),
            ("江東区の南砂は、地下水のくみ上げなどで、4.5メートルも沈みました。", "江東区の南砂は|4.5メートル沈んだ", "江東区・環境省の資料 ／ 模式図"),
            ("では、住む人の足もとが、いちばん低い街も、東京でしょうか？", "足もとが最も低い街|それも東京？", "模式図"),
        ],
        basis=["前提", "全国の人数 1,805,723 人、1.43 % (resample_log.txt で照合)", "都道府県 東京都 955,224 人、53 % (同じ記録で照合)", "市区町村 江戸川区 316,906 人、46 % (by_muni_tiles.csv で照合)",
               "trivia.md 地盤沈下 (照合済み。1918 年以来 4.5 m、地下水と天然ガスを含む水のくみ上げ)", "もう 1 本で答える"],
        note="台風や水害のあった直後は避ける。東京湾の埋立地の回 (edo-coastline-population) と続けて出さない。",
        description=f"""海面より低い土地に住む人は、全国でおよそ180万人です。2020年の国勢調査で、人口の1.43%にあたります。東京都が約96万人で、半分あまりを占めます。

{HOW}2009年の標高だけで数えると、約206万人になります。国が「ゼロメートル地帯」と呼ぶのは、満潮のときの海面より低い土地なので、この数え方より広くなります。江東区南砂の沈下は1918年からの合計で、昭和40年代の終わりごろに落ち着きました。

出典・素材
{S_LOW}
地盤沈下　江東区、環境省「全国地盤環境情報ディレクトリ」""",
    ),
    "lowest-town": dict(
        title="住む人の足もとがいちばん低い街は、海より何メートル下？",
        sub="全国の市区町村 ｜ 住む土地の高さ",
        head="海より何m下？",
        lines=[
            ("住む人の足もとが、いちばん低い街は、海より何メートルしたでしょうか？", "足もとが最も低い街|海より何m下？", "模式図"),
            ("愛知県の弥富市です。平均で、海より1.3メートル下でした。", "愛知県の弥富市|海より1.3m下", C_POP),
            ("低いほうから10番目まで並べても、東京の区は、1つも入りません。", "低い順の10番まで|東京の区は0", C_POP),
            ("10のうち6つは、木曽川などが海へ出る、名古屋の西に集まります。", "10のうち6つは|名古屋の西に", C_CELL),
            ("弥富市の地面は、60年ほどで、最大1.5メートル沈みました。", "60年ほどで最大|1.5メートル沈んだ", "環境省 全国地盤環境情報ディレクトリ ／ 模式図"),
            ("では、日本人の半分は、標高何メートルより下に住んでいるでしょうか？", "日本人の半分は|標高何mより下？", C_POP),
        ],
        basis=["前提", "市区町村 弥富市 -1.30 m (by_muni_tiles.csv と、マスの人口からの計算で照合)。G04-d だけなら福島区 -0.35 m、弥富市 -0.09 m", "市区町村 平均で海面より低い 10 市区町村に東京の区は 0", "同じ所 6 つが濃尾平野", "trivia.md 地盤沈下 (弥富市神戸の水準点で 1961 から 2020 年に 150 cm、照合済み)", "もう 1 本で答える"],
        note="台風や水害のあった直後は避ける。",
        description=f"""住む人の足もとの高さを、市区町村ごとに平均しました。いちばん低いのは愛知県弥富市で、海面より1.3m下です。2番目からは、愛知県飛島村、秋田県大潟村、愛知県蟹江町、愛知県津島市、三重県木曽岬町、大阪市西淀川区、福島区、此花区、愛知県愛西市と続きます。東京の区でいちばん低いのは墨田区で、平均は海面より0.28m上でした。

{HOW}2009年の標高だけで数えると、いちばん低いのは大阪市の福島区や西淀川区で、順位が入れ替わります。その場合も、低いほうから10番までに東京の区は入りません。政令指定都市は区ごとに数えました。弥富市の1.5mの沈下は、1961年から2020年までに、いちばん大きく沈んだ観測点の値です。

出典・素材
{S_LOW}
地盤沈下　環境省「全国地盤環境情報ディレクトリ」""",
    ),
    "half-below-23m": dict(
        title="山の多い日本で、半分の人は標高何メートルより下に住む？",
        sub="全国 ｜ 住む土地の標高",
        head="半分は何mより下？",
        lines=[
            ("山の多い日本で、半分の人は、標高何メートルより下に住むでしょうか？", "山の多い日本で|半分は何mより下？", "模式図"),
            ("23メートルです。日本人の半分は、それより低い土地に住んでいます。", "標高23メートル|半分はその下", C_POP),
            ("10メートルより下だけでも、3人に1人が住んでいます。", "10mより下に|3人に1人", C_POP),
            ("100メートルより下まで広げると、100人のうち86人になります。", "100mより下に|100人中86人", C_POP),
            ("500メートルより高い所に住む人は、100人のうち、1人か2人だけです。", "500mより上は|100人に1人か2人", C_POP),
            ("あなたの家は、標高何メートルでしょうか？", "あなたの家は|標高何メートル？", "模式図"),
        ],
        basis=["前提", "全国の人数 中央値 23.1 m (resampled.parquet から計算し直して 23.1 m)", "全国の人数 10 m 以下 30.9 %", "全国の人数 100 m 以下 85.6 %", "findings.md には無い。同じ resampled.parquet から自分で計算した。500 m 以下 98.49 %、残り 1.51 %", "次の問い"],
        note="",
        description=f"""日本人が住む土地の標高を、低いほうから順に並べました。真ん中にあたる人の標高は23mです。10mより下に31%、100mより下に86%が住み、500mより上に住む人は1.5%です。

{HOW}自分の家の標高は、国土地理院の「地理院地図」で調べられます。

出典・素材
{S_LOW}""",
    ),
}


@lru_cache(None)
def low():
    d = json.loads((HERE / "out/data/lowland-population-cells.json").read_text())
    return {k: np.array(v) for k, v in d.items()}


def squares(a, cam, pts, color):
    s = max(3, 0.0031 * cam[2])
    for x, y in xy(cam, pts):
        box(a, x - s / 2, y - s / 2.4, x + s / 2, y + s / 2.4, color)


def shore(a, u, level, floor):
    """左に海、右に海より低い土地。真ん中の堤防が海を止める。"""
    waves(a, level, u, WATER)
    poly(a, [(330, 1080), (390, level - 90), (450, level - 90), (520, floor), (1080, floor), (1080, 1080)], BROWN)
    box(a, 0, 1010, 1080, 1080, BROWN)


def below_sea_people(j, u):
    if j == 0:
        a = blank()
        shore(a, u, 560, 850)
        line(a, [(0, 560), (1080, 560)], ICE, 8, dash=DASH, halo=False)
        put(a, 940, 495, "海の高さ", 92, ICE, 1, "r")
        for i in range(3):
            house(a, 620 + 150 * i, 850, 0.8)
        ask(a, 490, 240, 380, WHITE, seg(u, 0.05, 0.2), u)
        ship(a, 180, 552 + 7 * math.sin(u * 20), 0.9)
        note(a)
        return a
    if j == 1:
        a = blank()
        number(a, u, 180, "万人", 200, 270, MINT, pre="約", end=0.4)
        k = seg(u, 0.4, 0.6)
        for i in range(70):
            x, y = 95 + 64 * (i % 14), 500 + 108 * (i // 14)
            hit = i == 37
            person(a, x, y - (12 * abs(math.sin(u * 16)) if hit else 0), 0.62, mix(GREY, MINT, k) if hit else mix(GREY, BG, 0.35 * k))
        put(a, 490, 1000, "70人に1人", 108, WHITE, seg(u, 0.45, 0.6))
        return a
    if j == 2:
        cam = drift(fit(139.68, 35.60, 139.95, 35.83, (30, 170, 950, 1010)), u, 0.06)
        a = land(cam)
        p = low()["東京都"]
        p = p[np.argsort(p[:, 0])]
        squares(a, cam, p[: int(len(p) * seg(u, 0, 0.6))], ICE)
        put(a, 60, 110, "東京都 96万人", 122, MINT, seg(u, 0.1, 0.25), "l")
        put(a, 60, 960, "海より低い所", 100, ICE, seg(u, 0.35, 0.5), "l")
        return a
    if j == 3:
        a = blank()
        put(a, 490, 140, "江戸川区", 170, WHITE)
        pie(a, 490, 600, 320, 0.456, ICE, LAND, seg(u, 0.02, 0.45))
        put(a, 490, 560, "32万人", 200, MINT, seg(u, 0.15, 0.3))
        t = -math.pi / 2 + 2 * math.pi * 0.456 * u
        dot(a, 490 + 350 * math.cos(t), 600 + 350 * math.sin(t), 20, WHITE)
        put(a, 490, 990, "区民の46%", 116, ICE, seg(u, 0.45, 0.6))
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.05, 0.6)
        y = 420 + 380 * q
        box(a, 0, y, 1080, 1080, BROWN)
        for x in (150, 320):
            person(a, x, y, 1.18, WHITE)
        house(a, 480, y, 1.3)
        line(a, [(0, 420), (1080, 420)], WHITE, 8, dash=DASH, halo=False)
        put(a, 60, 355, "昔の地面", 88, WHITE, 1, "l")
        arrow(a, (740, 425), (740, 795), CORAL, 24, q)
        put(a, 60, 150, "4.5m沈んだ", 160, CORAL, seg(u, 0.35, 0.5), "l")
        for i in range(5):  # くみ上げる水
            f = (u * 3 + i / 5) % 1
            dot(a, 890, 1060 - (1060 - y) * f, 17, ICE, 0)
        put(a, 860, 960, "南砂", 92, WHITE)
        return a
    a = blank()
    shore(a, u, 470, 800)
    put(a, 60, 130, "いちばん低い街", 128, WHITE, 1, "l")
    for i in range(4):
        person(a, 580 + 110 * i, 800 - 14 * abs(math.sin(u * 14 + i)), 1.1)
    ask(a, 860, 420, 300, MINT, seg(u, 0.05, 0.2), u)
    put(a, 760, 930, "東京？", 150, WHITE, seg(u, 0.3, 0.45))
    return a


TEN = ["弥富市", "飛島村", "大潟村", "蟹江町", "津島市", "木曽岬町", "西淀川区", "福島区", "此花区", "愛西市"]
NOBI = [("愛知県", "弥富市"), ("愛知県", "飛島村"), ("愛知県", "蟹江町"), ("愛知県", "津島市"), ("愛知県", "愛西市"), ("三重県", "木曽岬町")]


def lowest_town(j, u):
    if j in (0, 1):
        a = blank()
        waves(a, 330, u, mix(WATER, BG, 0.35))
        box(a, 0, 330 + 445 * (1 if j else 0.8), 1080, 1080, BROWN)
        y = 775 if j else 686
        person(a, 300, y, 4.8 if j else 3.6, WHITE)
        line(a, [(0, 330), (1080, 330)], ICE, 9, dash=DASH, halo=False)
        put(a, 940, 265, "海の高さ", 100, ICE, 1, "r")
        if j == 0:
            arrow(a, (660, 340), (660, 676), CORAL, 24, 0.7 + 0.3 * math.sin(u * 9) ** 2)
            ask(a, 820, 520, 330, WHITE, seg(u, 0.05, 0.2), u)
            put(a, 490, 880, "いちばん低い街", 128, WHITE)
        else:
            arrow(a, (510, 340), (510, 765), CORAL, 24, seg(u, 0.25, 0.5))
            number(a, u, 1.3, "m下", 560, 150, CORAL, ".1f", x=760, start=0.2, end=0.5)
            put(a, 490, 900, "愛知県 弥富市", 140, MINT, seg(u, 0.0, 0.12))
            put(a, 940, 120, "住む人の平均", 92, WHITE, seg(u, 0.4, 0.55), "r")
        return a
    if j == 2:
        a = blank()
        put(a, 60, 90, "低い順の10番まで", 92, WHITE, 1, "l")
        k = int(u * 20) % 10
        for i, n in enumerate(TEN):
            q = seg(u, 0.035 * i, 0.035 * i + 0.06)
            x, y = 60 + 455 * (i // 5), 220 + 128 * (i % 5)
            on = u > 0.45 and k == i
            box(a, x, y - 54, x + 430 * q, y + 54, "#77747d" if on else LAND)
            put(a, x + 18, y, f"{i + 1}", 72, MINT, q, "l")
            put(a, x + 412, y, n, 72, WHITE, q, "r")
        put(a, 490, 945, "東京の区は0", 150, CORAL, seg(u, 0.42, 0.56))
        return a
    if j == 3:
        cam = drift(fit(136.60, 34.98, 136.98, 35.24, (30, 150, 950, 900)), u, 0.06)
        a = land(cam)
        for i, (p, n) in enumerate(NOBI):
            city(a, cam, p, n, ICE, seg(u, 0.05 + 0.07 * i, 0.12 + 0.07 * i), BG)
        put(a, *xy(cam, (136.70, 35.195)), "6つの市町村", 92, ICE, seg(u, 0.45, 0.6))
        put(a, *xy(cam, (136.91, 35.165)), "名古屋市", 88)
        put(a, *xy(cam, (136.76, 35.02)), "海", 130, WHITE)
        put(a, 60, 110, "名古屋の西", 150, WHITE, 1, "l")
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.05, 0.6)
        y = 430 + 300 * q
        box(a, 0, y, 1080, 1080, BROWN)
        line(a, [(0, 430), (1080, 430)], WHITE, 8, dash=DASH, halo=False)
        put(a, 940, 365, "1961年の地面", 84, WHITE, 1, "r")
        person(a, 300, y, 2.35)
        arrow(a, (620, 435), (620, 725), CORAL, 24, q)
        put(a, 60, 160, "最大1.5m沈んだ", 120, CORAL, seg(u, 0.35, 0.5), "l")
        put(a, 940, 860, "弥富市", 130, WHITE, 1, "r")
        dot(a, 620, 450 + 270 * ((u * 3) % 1), 15, WHITE)
        return a
    a = blank()
    for i, h in enumerate((1000, 860, 700, 540, 380)):
        box(a, 60 + 175 * i, h, 60 + 175 * (i + 1), 1080, mix(GREEN, BROWN, i / 4))
        person(a, 147 + 175 * i, h - 12 * abs(math.sin(u * 13 + i)), 1.0)
    y = 960 - 520 * (0.5 + 0.5 * math.sin(u * 8 - 1))
    line(a, [(40, y), (950, y)], ICE, 12, dash=DASH)
    put(a, 60, 140, "半分の人は", 124, WHITE, 1, "l")
    put(a, 60, 300, "この線の下？", 124, ICE, 1, "l")
    return a


def ruler(a, y, name, color, q=1.0):
    """標高の線と名前。"""
    if q > 0:
        line(a, [(40, y), (40 + 900 * max(q, 0.01), y)], color, 11, dash=DASH)
        put(a, 940, y - 62, name, 96, color, q, "r")


def half_below_23m(j, u):
    a = blank()
    if j == 0:
        mountain(a, 700, 960, 800, 540, GREEN, True)
        mountain(a, 300, 960, 620, 400, mix(GREEN, BG, 0.25))
        box(a, 0, 955, 1080, 1080, BROWN)
        for i, (x, y) in enumerate(((110, 958), (260, 958), (430, 958))):
            house(a, x, y, 0.8)
        y = 860 - 420 * (0.5 + 0.5 * math.sin(u * 9 - 1.2))
        line(a, [(40, y), (940, y)], ICE, 12, dash=DASH)
        put(a, 60, 120, "半分の人は、", 128, WHITE, 1, "l")
        put(a, 60, 270, "何mより下？", 128, ICE, 1, "l")
        note(a)
    elif j == 1:
        number(a, u, 23, "m", 230, 420, MINT, end=0.35)
        line(a, [(40, 690), (940, 690)], MINT, 12, seg(u, 0.1, 0.35), DASH)
        for i in range(20):
            x, up = 85 + 88 * (i % 10), i < 10
            q = seg(u, 0.2 + 0.02 * i, 0.26 + 0.02 * i)
            person(a, x, (650 if up else 860) - 9 * abs(math.sin(u * 14 + i)) * q, 0.95, mix(LAND, GREY if up else MINT, q))
        put(a, 490, 960, "半分は、この下", 116, MINT, seg(u, 0.5, 0.62))
    elif j == 2:
        put(a, 60, 110, "標高10mより下", 116, WHITE, 1, "l")
        for i in range(3):
            hit = i == 0
            q = seg(u, 0.1 + 0.12 * i, 0.2 + 0.12 * i)
            person(a, 180 + 310 * i, (760 if hit else 640) - (16 * abs(math.sin(u * 14)) if hit else 0), 3.0, mix(LAND, MINT if hit else GREY, q))
        waves(a, 800, u, WATER)
        put(a, 490, 940, "3人に1人", 170, MINT, seg(u, 0.4, 0.52))
    elif j == 3:
        put(a, 60, 85, "標高100mより下", 108, WHITE, 1, "l")
        cells(a, u, 100, 86, MINT, LAND, 10, 160, 160, 660, 0.0, 0.45)
        k = int(u * 60)
        if u > 0.45:
            i = k % 86
            dot(a, 160 + 66 * (i % 10 + 0.5), 160 + 66 * (i // 10 + 0.5), 28, WHITE, 0)
        put(a, 490, 930, "86人 / 100人", 142, MINT, seg(u, 0.4, 0.5))
    elif j == 4:
        mountain(a, 490, 1080, 1100, 760, GREEN, False)
        ruler(a, 560, "500m", WHITE, seg(u, 0, 0.2))
        for i in range(8):
            person(a, 120 + 106 * i, 1000 - 8 * abs(math.sin(u * 14 + i)), 0.9, GREY)
        house(a, 490, 330, 0.85)
        q = seg(u, 0.2, 0.35)
        put(a, 60, 80, "100人に1〜2人", 124, MINT, q, "l")
        pulse(a, (490, 270), u, MINT, 95)
    else:
        for i, h in enumerate((940, 800, 640)):
            box(a, 60 + 300 * i, h, 360 + 300 * i, 1080, mix(GREEN, BROWN, i / 2))
            house(a, 210 + 300 * i, h, 1.45, HIGH, CORAL if int(u * 9) % 3 == i else GREY)
        put(a, 60, 130, "あなたの家は", 136, WHITE, 1, "l")
        put(a, 60, 310, "何メートル？", 136, MINT, seg(u, 0.05, 0.2), "l")
    return a
