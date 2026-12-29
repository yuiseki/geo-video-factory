"""「私鉄の線路は、なぜそうなった？」の 3 本。根拠は projects/_ideas/rail-private/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from line_shapes import C_MAP, C_RAIL, S_RAIL, coach, shape
from why_shapes import rail, stations, top

C_COM = "鉄道コム（2019年）"
C_MERKMAL = "Merkmal（2025年）"
C_DIAMOND = "ダイヤモンド・オンライン"
C_MORI = "上野文化の杜"
C_MAINICHI = "毎日新聞（2022年）"
C_GENDAI = "現代ビジネス（2019年）"
C_DIA19 = "ダイヤモンド・オンライン（2019年）"
C_SITE = f"敷地と道：{OSM}"

WORKS = {
    "seibu-shinjuku": dict(
        title="西武新宿駅は、なぜ新宿駅から離れている？",
        sub="東京都新宿区 ｜ 西武新宿線",
        head="なぜ離れている？",
        lines=[
            ("西武新宿駅は、なぜ、新宿駅から離れている？", "西武新宿駅はなぜ|離れている？", f"{C_RAIL} ／ 建物：{OSM} ／ {C_GSI}"),
            ("新宿駅へ乗り入れるまでの、仮の駅が、そのまま残ったからです。", "乗り入れるまでの|仮の駅が残った", f"{C_COM} ／ {C_RAIL} ／ 建物：{OSM}"),
            ("1952年、西武は、新宿駅から約400メートルの所に、仮の駅を開きました。", "1952年に仮の駅|新宿駅から約400m", f"{C_COM} ／ {C_RAIL} ／ 建物：{OSM}"),
            ("西武の線路は、新宿駅の東口に建つ駅ビルの、2階へ入る計画でした。", "東口の駅ビルの|2階へ入る計画", f"{C_COM} ／ {C_MERKMAL} ／ 模式図"),
            ("しかし、駅ビルに入れるのは、6両編成まで。増える乗客を運びきれないと、判断されます。", "入れるのは6両まで|乗客を運びきれない", f"{C_COM} ／ {C_MERKMAL} ／ 模式図"),
            ("仮の駅だった西武新宿駅には、のちに、10両編成の電車も、来るようになりました。", "仮の駅だった所に|10両編成の電車", f"{C_COM} ／ 模式図"),
        ],
        basis=["1. 西武新宿駅", "1. 西武新宿駅 (鉄道コム「仮駅であった西武新宿駅が本設のターミナル駅となりました」)", "1. 西武新宿駅 (鉄道コム「1952年の新宿延伸当時」「およそ400メートル」)",
               "1. 西武新宿駅 (鉄道コム「この建物の2階へと乗り入れることとなった」、Merkmal「2階に、西武線を引き込む計画」)",
               "1. 西武新宿駅 (鉄道コム「6両編成対応」「将来的に裁ききれなくなると判断された」、Merkmal「最大6両編成にしか対応できなかった」)",
               "1. 西武新宿駅 (鉄道コム「10両編成の列車も運行されている」)"],
        note="ホームの形は資料で食い違うので「6両編成まで」とだけ言う。やめた年は台詞で言わない (1965年頃と1965年)。乗り入れの線は、西武新宿駅と駅ビルを結んだ模式図。1980年代の地下の計画は概要欄だけ。",
        description=f"""西武新宿駅は、JRの新宿駅から約400m離れています。

鉄道コムとMerkmalの記事によると、西武新宿駅は、1952年に仮の駅として開業しました。新宿駅の東口に建つ駅ビル（いまのルミネエスト新宿）の2階へ、線路を延ばして乗り入れる計画でした。しかし、駅ビルに用意された場所は、6両編成の電車までしか入れない広さでした。増える乗客を運びきれなくなると判断され、乗り入れは1965年頃に取りやめになり、仮の駅がそのまま残りました。1980年代の後半にも、地下の線路で新宿駅の近くへ乗り入れる計画がありましたが、これも断念されています。

地図の白い点線は、西武新宿駅と駅ビルを結んだ模式図で、線の位置は目安です。駅ビルと電車の図も模式図です。

出典・素材
鉄道コム（2019年） https://tetsudo.com/special/report/20190111
Merkmal（2025年） https://merkmal-biz.jp/post/95961/2
{S_RAIL}
建物の形　{S_OSM}
土地の高さ　{S_GSI}""",
    ),
    "keisei-ueno": dict(
        title="京成の電車は、なぜ上野公園の地下で何度も曲がる？",
        sub="東京都台東区 ｜ 京成本線 上野トンネル",
        head="なぜ地下で曲がる？",
        lines=[
            ("京成の電車は、なぜ、上野公園の地下で、何度も曲がる？", "京成の電車はなぜ|地下で何度も曲がる？", f"{C_RAIL} ／ {C_SITE} ／ {C_GSI}"),
            ("博物館や動物園、お寺などを、できるだけ避けて、道の下に、トンネルを通したからです。", "博物館やお寺を避け|道の下を通した", f"{C_DIAMOND} ／ {C_RAIL} ／ {C_SITE}"),
            ("線路を敷く許可には、山の上でなく、地下を通すという条件が、付きました。", "線路を敷く条件は|地下を通すこと", f"{C_MORI} ／ {C_MAINICHI} ／ 模式図"),
            ("すでにある建物に支障を与えないことや、桜の根を傷つけないことも、条件でした。", "建物に支障なし|桜の根も傷つけない", f"{C_MORI} ／ 模式図"),
            ("最短の道は取れず、約1.4キロのトンネルは、細かいカーブの連続になりました。", "約1.4kmのトンネル|細かいカーブの連続", f"{C_DIAMOND} ／ {C_RAIL} ／ {C_SITE}"),
            ("あなたの町の地下にも、何かを避けて曲がる線路が、ありますか？", "あなたの町の地下|何を避けて曲がる？", "模式図"),
        ],
        basis=["2. 京成の上野トンネル", "2. 京成の上野トンネル (ダイヤモンド「寛永寺、国立博物館、図書館、動物園、学校などを避け、道路・歩道下にトンネルを敷設した」)",
               "2. 京成の上野トンネル (上野文化の杜「山の上でなく、地下を通すこと」、毎日新聞「上野公園は地上走行が許されず」)",
               "2. 京成の上野トンネル (上野文化の杜「既存の施設に支障を与えないこと」「桜の根を傷つけてはならない」)",
               "2. 京成の上野トンネル (ダイヤモンド「約1.4キロの「上野トンネル」」「最短経路は取れず、細かいカーブを組み合わせている」)", "見た人への問い"],
        note="桜の根は、許可に付いた条件としてだけ言う。曲がった理由だとは言わない。地図の敷地は2026年の形で、動物園と寛永寺の端は線と少し重なる。「下をまったく通らない」とは言わない。",
        description=f"""京成本線は、日暮里駅と京成上野駅の間で、上野公園の地下を通ります。まっすぐではなく、何度も曲がりながら進みます。

ダイヤモンド・オンラインの記事によると、約1.4kmの上野トンネルは、寛永寺、国立博物館、図書館、動物園、学校などを避けて、道路や歩道の下に造られました。そのため最短の道にはならず、細かいカーブを組み合わせた形になりました。上野文化の杜の解説によると、線路を敷く許可には、地下を通すこと、すでにある施設に支障を与えないこと、工事で桜の根を傷つけないことという条件が付いていました。この区間は1933年に開業しました。

線路は国土数値情報の線、敷地の形は2026年のOpenStreetMapで、どちらも開業した頃の形とは違う所があります。端が少し重なる所もあります。地下の断面の図は模式図です。

出典・素材
ダイヤモンド・オンライン（2024年） https://diamond.jp/articles/-/338345?page=3
上野文化の杜「旧博物館動物園駅の歴史をめぐる」 https://artsandculture.google.com/story/bQXx6VepAhdmKw?hl=ja
毎日新聞（2022年） https://mainichi.jp/articles/20221202/k00/00m/040/329000c
{S_RAIL}
敷地と道の形　{S_OSM}
土地の高さ　{S_GSI}""",
    ),
    "sotetsu-yokohama": dict(
        title="相鉄の新宿行きは、なぜ横浜駅を通らない？",
        sub="神奈川県と東京都 ｜ 相鉄・JR直通線",
        head="なぜ横浜を通らない？",
        lines=[
            ("相鉄の新宿行きは、なぜ、横浜駅を通らない？", "相鉄の新宿行き|なぜ横浜を通らない？", C_MAP),
            ("相鉄の線路の近くに、JRの貨物線と貨物駅が、すでにあったからです。", "相鉄の近くに|JRの貨物線と貨物駅", f"{C_GENDAI} ／ {C_MAP}"),
            ("そこで、相鉄のにしや駅と、貨物駅のある羽沢を、新しい線路で結びました。", "西谷と羽沢を|新しい線路で結ぶ", f"{C_GENDAI} ／ {C_MAP}"),
            ("新しい線路は、2キロあまり。短いので、お金の負担も軽くなったとされます。", "新しい線路は|2キロあまり", f"{C_GENDAI} ／ {C_DIA19} ／ {C_RAIL}から計測"),
            ("電車は、羽沢から貨物線を走り、武蔵小杉を通って、新宿へ向かいます。", "羽沢から貨物線へ|武蔵小杉から新宿", f"{C_DIA19} ／ {C_MAP}"),
            ("あなたの町の貨物線に、電車が走るなら、どこへ行きたいですか？", "町の貨物線に電車|どこへ行きたい？", "模式図"),
        ],
        basis=["3. 相鉄の直通線", "3. 相鉄の直通線 (現代ビジネス「JR東日本の東海道貨物線が走っておりたまたま都合の良いことに羽沢貨物駅が立地していた」)",
               "3. 相鉄の直通線 (現代ビジネス「西谷からJR東日本の東海道貨物線の羽沢貨物駅までの短い新線」)",
               "3. 相鉄の直通線 (現代ビジネス「ごく短距離の新線なので財源負担が大きく軽減される」、ダイヤモンド「約2.7kmのトンネルだけ」、線の形から 2.0 km と 34.7 km)",
               "3. 相鉄の直通線 (ダイヤモンド「横浜羽沢駅から新川崎駅付近まで走行するのが…東海道貨物線」「武蔵小杉を経由して品川に向かうこの線路も、元々は貨物線」)", "見た人への問い"],
        note="新しい線は資料で2.1kmと2.7km (測る区間の違いらしい) なので「2キロあまり」。負担が軽くなった話は資料1つなので「とされます」。「相鉄が横浜駅を嫌った」とは言わない。新横浜を回る東急との直通線は概要欄だけ。",
        description=f"""相鉄線からJR線へ直通する新宿行きの電車は、横浜駅を通りません。横浜駅より手前の西谷駅で相鉄本線から分かれ、羽沢横浜国大駅からJRの貨物線に入ります。

現代ビジネスの記事によると、相鉄の都心への直通の計画では、道すじの近くにJRの東海道貨物線と羽沢の貨物駅があったため、ここを通る形になりました。新しく造る線路が短いので、お金の負担が軽くなる利点がありました。電車は貨物線を走ったあと、武蔵小杉駅などを通って新宿駅へ向かいます。2019年11月に直通運転が始まりました。相鉄線には、新横浜駅を通って東急線へ直通する電車もあります。

新しい線路の長さは、区間の取り方で、約2.1kmとする資料と約2.7kmとする資料があります。羽沢横浜国大駅から新宿駅までの約35kmは、国土数値情報の線の形から測った値で、営業キロとは違います。

出典・素材
現代ビジネス（2019年） https://gendai.media/articles/-/69446
ダイヤモンド・オンライン（2019年） https://diamond.jp/articles/-/192066
東洋経済オンライン（2019年） https://toyokeizai.net/articles/-/316773
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
}

relief("rp-shinjuku", 139.685, 35.680, 139.715, 35.706, high=120)
relief("rp-ueno-town", 139.745, 35.695, 139.800, 35.745, high=60)
relief("rp-hazawa", 139.50, 35.42, 139.72, 35.56, high=250)
relief("rp-wide", 139.35, 35.35, 139.95, 35.80, high=400)


def along(p, f):
    """線の上の割合 f の点と、少し先の点 (電車の向き)。"""
    f = min(max(f, 0.01), 0.985)
    return cut(p, 0, f)[-1], cut(p, 0, f + 0.012)[-1]


def cars(a, x, y, n, w=88, h=70, color=CORAL):
    """真横から見た n 両の電車。x は左の端、y は車輪の下。"""
    for i in range(n):
        x0 = x + w * i
        box(a, x0 + 3, y - h, x0 + w - 3, y - 10, color)
        for k in range(2):
            box(a, x0 + 13 + (w - 22) / 2 * k, y - h + 13, x0 + 5 + (w - 22) / 2 * (k + 1), y - h + 36, BG)
        for k in (0.25, 0.75):
            dot(a, x0 + w * k, y - 7, 8, GREY, 0)


# ---- 西武新宿駅
PLAN = np.array([(139.70004, 35.69530), (139.70010, 35.69420), (139.70055, 35.69300), (139.70105, 35.69180), (139.70112, 35.69120)])  # 模式の線
JR = (139.70035, 35.69010)  # JR の新宿駅のあたり


def shinjuku_map(u, j):
    cam = drift(fit(139.6950, 35.6886, 139.7058, 35.6985, (60, 210, 940, 960)), u, 0.04)
    a = ground("rp-shinjuku", cam)
    town = shape("rp-shinjuku-osm")
    for q in town["buildings"]:
        poly(a, xy(cam, q), mix(GREY, BG, 0.55))
    est = town["est"][0]
    line(a, xy(cam, rail("rp-yamanote")), HIGH, 18)
    s = xy(cam, rail("rp-seibu"))
    end, goal = xy(cam, PLAN[0]), xy(cam, JR)
    s = np.vstack([s, [end]])
    line(a, s, CORAL, 30)
    if j == 0:
        run(a, s, 0.55 + 0.45 * u, WHITE, 0.06)
        pulse(a, end, u, WHITE, 60)
        top(a, "なぜ離れている？", 165)
    elif j == 1:
        poly(a, xy(cam, est), MINT)
        line(a, xy(cam, PLAN), WHITE, 22, 0.05 + 0.95 * seg(u, 0.05, 0.5), DASH, False)
        pulse(a, end, u, WHITE, 60)
        put(a, *(xy(cam, est).mean(0) + (-75, -10)), "駅ビル", 100, MINT, seg(u, 0.3, 0.45), "r")
        top(a, "仮の駅だった", 175, CORAL, seg(u, 0.3, 0.45))
        note(a, "白い点線は模式図。線の位置は目安", 60, 1046)
    else:
        k = seg(u, 0.15, 0.5)
        x = min(end[0], goal[0]) - 60
        line(a, [(x, end[1]), (x, end[1] + (goal[1] - end[1]) * max(k, 0.02))], WHITE, 16)
        for y in (end[1], goal[1]):
            line(a, [(x - 34, y), (x + 34, y)], WHITE, 12)
        run(a, s, 0.4 + 0.6 * u, WHITE, 0.06)
        put(a, x - 40, (end[1] + goal[1]) / 2, "約400m", 92, WHITE, seg(u, 0.35, 0.5), "r")
        top(a, "1952年 仮の駅", 165, CORAL, seg(u, 0.05, 0.2))
    pin(a, end, "西武新宿", 60, -30, 110, WHITE, 1, 28)
    pin(a, goal, "新宿駅", 60, 30, 110, WHITE, 1, 28)
    return a


def seibu_shinjuku(j, u):
    if j < 3:
        return shinjuku_map(u, j)
    a = blank()
    if j == 3:  # 駅ビルの 2 階へ、左から線路が入る
        box(a, 0, 940, 1080, 1080, mix(GREY, BG, 0.6))
        X, W = 560, 370
        box(a, X, 300, X + W, 940, HIGH)
        for f in range(5):
            y = 940 - 128 * (f + 1)
            box(a, X + 14, y + 12, X + W - 14, y + 116, mix(MINT, BG, 0.25) if f == 1 else mix(HIGH, BG, 0.6))
        k = seg(u, 0.05, 0.45)
        y = 940 - 128 - 14
        for x0 in range(40, 560, 130):
            if x0 < 560 * k:
                box(a, x0, y + 14, x0 + 22, 940, GREY)
        line(a, [(0, y + 6), (max((X + W - 20) * k, 12), y + 6)], WHITE, 16, halo=False)
        f = seg(u, 0.45, 0.95)
        if f > 0:
            cars(a, -290 + 855 * f, y, 4, 82, 72)
        put(a, 745, 252, "駅ビル", 84, WHITE)
        put(a, X + W / 2, 1006, "1階が地上", 60, GREY)
        put(a, 270, 600, "2階", 170, MINT, seg(u, 0.3, 0.42))
        top(a, "2階へ乗り入れ", 150, CORAL, seg(u, 0.1, 0.25))
        note(a, SKETCH, 60, 1046)
        return a
    if j == 4:  # 6 両分の場所と、増える人
        k = seg(u, 0.02, 0.35)
        box(a, 60, 500, 930, 530, GREY)
        cars(a, 60 - 950 * (1 - k), 500, 6, 145, 120)
        for i in range(6):
            put(a, 60 + 145 * (i + 0.5), 580, i + 1, 72, WHITE, seg(k, 0.6, 1))
        n = 3 + 24 * seg(u, 0.35, 0.92)
        for i in range(27):
            q = min(max(n - i, 0), 1)
            if q > 0:
                person(a, 95 + 100 * (i % 9), 780 + 110 * (i // 9) + 4 * math.sin(u * 30 + i), 0.66 * q, mix(ICE, WHITE, (i % 3) / 3))
        top(a, "6両編成まで", 185, CORAL, seg(u, 0.1, 0.25))
        note(a, SKETCH, 60, 262)
        return a
    k = seg(u, 0.05, 0.4)  # 6 両と 10 両の比べ
    put(a, 60, 330, "駅ビルの計画", 88, WHITE, 1, "l")
    box(a, 60, 500, 60 + 87 * 6, 520, GREY)
    cars(a, 60, 500, 6, 87, 90, GREY)
    put(a, 930, 455, "6両", 120, GREY, 1, "r")
    put(a, 60, 650, "西武新宿駅", 100, WHITE, 1, "l")
    box(a, 60, 840, 930, 862, HIGH)
    cars(a, 60 + 1050 * (1 - k), 840, 10, 87, 100, CORAL)
    put(a, 930, 950, "10両", 170, CORAL, seg(u, 0.35, 0.5), "r")
    f = seg(u, 0.4, 1)
    for i in range(5):  # 降りて歩く人
        x = 90 + 75 * i + 60 * f
        if k >= 1:
            person(a, x, 985 + 5 * math.sin(u * 40 + i), 0.75, WHITE)
    top(a, "仮の駅が終点に", 160, CORAL, seg(u, 0.1, 0.25))
    note(a, SKETCH, 60, 1046)
    return a


# ---- 京成の上野トンネル
NAMES = {"博物館": (139.7757, 35.7190), "動物園": (139.7699, 35.7160), "寛永寺": (139.7752, 35.7217)}


def ueno_map(u, j):
    p = rail("rp-keisei")
    near = j == 1
    cam = drift(fit(139.7690, 35.7116, 139.7795, 35.7228, (40, 250, 960, 960)) if near else fit(139.7655, 35.7116, 139.7800, 35.7284, (60, 290, 940, 960)), u, 0.04)
    a = ground("rp-ueno-town", cam)
    for q in shape("sh-ueno-park")["park"]:
        poly(a, xy(cam, q), GREEN)
    for q in shape("sh-ueno-park")["water"]:
        poly(a, xy(cam, q), WATER)
    g = shape("rp-ueno-osm")
    order = ["動物園", "博物館", "寛永寺", "美術館", "学校"]
    for i, n in enumerate(order):
        q = 1 if j != 1 else seg(u, 0.03 + 0.07 * i, 0.13 + 0.07 * i)
        for ring_ in g["places"][n]:
            poly(a, xy(cam, ring_), BROWN, 0.35 + 0.6 * q)
    for w in g["roads"]:
        line(a, xy(cam, w), mix(HIGH, LAND, 0.55), 5, halo=False)
    m = xy(cam, p)
    if j == 0:
        line(a, m, CORAL, 28)
        run(a, m, u, WHITE)
        top(a, "なぜ曲がる？", 175)
    elif j == 1:
        line(a, m, CORAL, 28, 0.05 + 0.95 * seg(u, 0.2, 0.7))
        if u > 0.7:
            run(a, m, (u - 0.7) / 0.3, WHITE)
        top(a, "避けて道の下へ", 165, CORAL, seg(u, 0.4, 0.55))
    else:
        line(a, [m[0], m[-1]], WHITE, 16, 0.05 + 0.95 * seg(u, 0.02, 0.2), DASH, False)
        line(a, m, CORAL, 30, 0.05 + 0.95 * seg(u, 0.2, 0.6))
        if u > 0.6:
            run(a, m, (u - 0.6) / 0.4, WHITE)
        top(a, "トンネル 約1.4km", 200, CORAL, seg(u, 0.25, 0.4))
        note(a, "点線は2駅を結ぶ直線", 60, 1046)
    for n, c in NAMES.items():
        put(a, *xy(cam, c), n, 104 if near else 84, WHITE, 1, "l" if n != "動物園" else "m")
    if not near:
        pin(a, m[0], "日暮里", -45, 0, 96, WHITE, 1, 24)
    pin(a, m[-1], "京成上野", 45, -10, 96, WHITE, 1, 24)
    return a


def hill(a, y=560):
    """上野の山の断面。"""
    x = np.linspace(0, 1080, 120)
    h = y - 70 * np.sin(np.pi * x / 1080) ** 0.7
    poly(a, np.vstack([np.stack([x, h], 1), [(1080, 1080), (0, 1080)]]), mix(BROWN, BG, 0.45))
    line(a, np.stack([x, h], 1), GREEN, 34, halo=False)


def tube(a, y=880, h=88):
    box(a, 0, y - h, 1080, y + h, HIGH)
    box(a, 0, y - h + 16, 1080, y + h - 16, BG)
    box(a, 0, y + h - 34, 1080, y + h - 16, GREY)


def museum(a, x, y, s=1.0):
    """柱の並ぶ建物。y は足もと。"""
    box(a, x - 150 * s, y - 20 * s, x + 150 * s, y, HIGH)
    for k in range(5):
        box(a, x - 130 * s + 58 * s * k, y - 120 * s, x - 102 * s + 58 * s * k, y - 20 * s, WHITE)
    box(a, x - 150 * s, y - 140 * s, x + 150 * s, y - 118 * s, HIGH)
    poly(a, [(x - 165 * s, y - 140 * s), (x + 165 * s, y - 140 * s), (x, y - 215 * s)], HIGH)


def cherry(a, x, y, s=1.0, q=1.0):
    """桜の木と、地面の下の根。q は根の見える割合。"""
    for dx, dy in ((-105, 95), (-50, 135), (0, 150), (55, 130), (110, 90)):
        line(a, [(x, y), (x + dx * 0.4 * s, y + dy * 0.6 * s), (x + dx * s, y + dy * s)], BROWN, 12, max(q, 0.02), halo=False)
    box(a, x - 14 * s, y - 130 * s, x + 14 * s, y, BROWN)
    for dx, dy, r_ in ((-62, -145, 58), (62, -145, 58), (0, -190, 72), (-30, -120, 48), (35, -118, 48)):
        dot(a, x + dx * s, y + dy * s, r_ * s, mix(CORAL, WHITE, 0.6), 0)


def keisei_ueno(j, u):
    if j in (0, 1, 4):
        return ueno_map(u, j)
    a = blank()
    hill(a)
    if j == 2:  # 山の上は不可、地下ならよい
        for x0 in (110, 930):
            tree(a, x0, 535, 1.5)
        k = seg(u, 0.4, 0.55)
        x = 340 + 120 * seg(u, 0, 0.35)
        cars(a, x, 482, 3, 100, 80, mix(CORAL, GREY, k))
        cross(a, x + 150, 440, 85, WHITE, seg(u, 0.3, 0.42), 24)
        arrow(a, (490, 560), (490, 770), WHITE, 24, seg(u, 0.42, 0.55))
        tube(a)
        f = seg(u, 0.5, 1)
        if f > 0:
            cars(a, -420 + 1000 * f, 934, 4, 104, 90)
        put(a, 930, 690, "地下へ", 120, WHITE, seg(u, 0.5, 0.62), "r")
        top(a, "条件は「地下」", 165, CORAL, seg(u, 0.1, 0.25))
    elif j == 3:
        museum(a, 270, 512, 1.15)
        cherry(a, 760, 500, 1.15, seg(u, 0.35, 0.65))
        tube(a, 910, 84)
        f = (u * 1.4) % 1
        cars(a, -420 + 1500 * f, 962, 4, 104, 86)
        pulse(a, (760, 610), u, WHITE, 150) if u > 0.6 else None
        put(a, 270, 640, "建物", 110, WHITE, seg(u, 0.1, 0.22))
        put(a, 760, 760, "桜の根", 110, WHITE, seg(u, 0.5, 0.62))
        top(a, "条件はほかにも", 160, CORAL, seg(u, 0.03, 0.15))
    else:  # 見た人への問い。地面の下で、何かをよけて曲がる線
        for i, x0 in enumerate((130, 330, 740, 930)):
            house(a, x0, 520, 0.95)
        t = np.linspace(0, 1, 160)
        w = np.stack([-20 + 1120 * t, 800 + 120 * np.sin(t * 3.2 * np.pi)], 1)
        line(a, w, HIGH, 74, halo=False)
        line(a, w, BG, 48, halo=False)
        p, q = along(w, (u * 1.15) % 1)
        coach(a, p + (0, 42), q + (0, 42), 0.75, CORAL)
        ask(a, 530, 410, 250, WHITE, 1, u)
        top(a, "何を避けて曲がる？", 145)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 相鉄と JR の直通線
YOKOHAMA = (139.62179, 35.46593)


def sotetsu_main():
    """相鉄本線の、海老名から西谷まで。"""
    p, c = rail("rp-sotetsu"), stations("rp-sotetsu")["西谷"]
    return p, int(np.argmin(np.hypot(*(p - c).T)))


def sotetsu_yokohama(j, u):
    if j == 5:
        return freight_ask(u)
    if j == 3:
        a = blank()
        hbars(a, u, [("新しい線", 2.04, "2kmあまり", CORAL), ("JRの線路", 34.7, "約35km", MINT)], y0=420, step=300, size=92, word=80, end=0.5)
        line(a, [(60, 960), (930, 960)], GREY, 10, halo=False)
        run(a, [(60, 960), (930, 960)], (u * 1.4) % 1, WHITE)
        top(a, "新しい線路は短い", 150, CORAL, seg(u, 0.05, 0.2))
        note(a, "JRの線路は羽沢から新宿まで", 60, 262)
        return a
    main, i = sotetsu_main()
    new, jr = rail("rp-new"), rail("rp-jr")
    wide = j in (0, 4)
    cam = drift(fit(139.50, 35.43, 139.76, 35.71, (40, 250, 940, 1010)) if wide else fit(139.548, 35.448, 139.642, 35.512, (60, 270, 940, 1000)), u, 0.04)
    a = ground("rp-wide" if wide else "rp-hazawa", cam)
    m, n, g, y = xy(cam, main), xy(cam, new), xy(cam, jr), xy(cam, YOKOHAMA)
    if wide:
        whole = np.vstack([m[: i + 1], n, g])
        line(a, m[i:], GREY, 14)
        line(a, xy(cam, rail("rp-tokaido")), GREY, 12)
        if j == 0:
            line(a, whole, CORAL, 26)
            run(a, whole, 0.3 + 0.7 * u, WHITE)
            pulse(a, y, u, WHITE, 60)
            top(a, "なぜ通らない？", 160)
        else:
            line(a, np.vstack([m[: i + 1], n]), CORAL, 16)
            line(a, g, MINT, 28, 0.05 + 0.95 * seg(u, 0.05, 0.65))
            if u > 0.65:
                run(a, g, (u - 0.65) / 0.35, WHITE)
            pin(a, xy(cam, stations("rp-jr")["武蔵小杉"]), "武蔵小杉", -55, 0, 96, WHITE, seg(u, 0.4, 0.5), 24)
            pin(a, g[0], "羽沢", -40, -60, 96, WHITE, 1, 24)
            top(a, "貨物線を走る", 170, MINT, seg(u, 0.1, 0.25))
        pin(a, g[-1], "新宿", -55, 0, 110, WHITE, 1, 26)
        pin(a, y, "横浜駅", 60, 40, 105, WHITE if j == 0 else GREY, 1, 26)
        return a
    line(a, m, HIGH, 22)
    if j == 1:
        line(a, g, MINT, 30, 0.02 + 0.98 * seg(u, 0.15, 0.6))
        run(a, m[::-1], (u * 1.2) % 1, WHITE, 0.05)
        pulse(a, g[0], u, WHITE, 60)
        put(a, *(xy(cam, (139.613, 35.4985)) + (0, -20)), "JRの貨物線", 96, MINT, seg(u, 0.4, 0.52))
        put(a, *xy(cam, (139.5830, 35.4870)), "貨物駅", 96, WHITE, seg(u, 0.5, 0.62), "r")
        top(a, "近くに貨物線", 170, MINT, seg(u, 0.2, 0.35))
    else:
        line(a, g, MINT, 22)
        line(a, n, CORAL, 34, 0.05 + 0.95 * seg(u, 0.1, 0.55))
        if u > 0.55:
            run(a, np.vstack([n, g]), (u - 0.55) / 0.45 * 0.35, WHITE, 0.05)
        pin(a, g[0], "羽沢", -20, -80, 110, WHITE, 1, 26)
        top(a, "短くつないだ", 170, CORAL, seg(u, 0.2, 0.35))
    pin(a, n[0], "西谷", 0, 90, 105, WHITE, 1, 26)
    pin(a, y, "横浜駅", 0, -85, 105, GREY, 1, 26)
    put(a, *(xy(cam, (139.5765, 35.4565))), "相鉄", 96, HIGH) if j == 1 else None
    return a


def freight_ask(u):
    """見た人への問い。貨物列車のあとに、電車が来る。"""
    a = blank()
    box(a, 0, 230, 1080, 760, mix(WATER, BG, 0.45))
    box(a, 0, 760, 1080, 1080, mix(GREEN, BG, 0.35))
    for x0, s in ((120, 1.0), (300, 0.9), (800, 1.0), (960, 0.9)):
        house(a, x0, 760, s)
    line(a, [(0, 900), (1080, 900)], HIGH, 14, halo=False)
    x = 1000 - 2300 * u
    for i, c in enumerate((GREY, BROWN, GREEN, BROWN)):  # 貨車
        box(a, x + 190 * i, 812, x + 190 * i + 172, 872, c)
        box(a, x + 190 * i - 10, 872, x + 190 * i + 182, 884, GREY)
    cars(a, x + 1050, 896, 7, 150, 118)
    ask(a, 545, 500, 290, WHITE, 1, u)
    top(a, "どこへ行きたい？", 160)
    note(a, SKETCH, 60, 1046)
    return a
