"""道の駅。根拠は projects/_ideas/roadside-stations/research/findings.md。"""

from kit import *

C_LIST = "国土交通省「道の駅」一覧（2026年9月4日）"
C_MAP = f"数：国土交通省の一覧 ／ {C_PREF}"
S_LIST = "道の駅の数と場所　国土交通省「道の駅」一覧 https://www.mlit.go.jp/road/Michi-no-Eki/list.html"

WORKS = {
    "no-roadside-station": dict(
        probe="F1",
        title="道の駅は、なぜ横浜市にも大阪市にも名古屋市にも無い？",
        sub="全国の道の駅 ｜ 2026年9月の数",
        head="なぜ大きな街に無い？",
        lines=[
            ("道の駅は、なぜ、横浜市にも大阪市にも名古屋市にも、無い？", "横浜 大阪 名古屋|なぜ道の駅が無い", C_MAP),
            ("道の駅は、街と街のあいだで、休むための場所だから、かもしれません。", "街と街のあいだで|休む場所だから？", "理由は、場所の計算からの推測"),
            ("2026年9月の時点で、道の駅は1234か所です。", "道の駅は全国に|1,234か所", f"国土交通省の一覧 ／ 県の形：国勢調査 ／ {OSM}"),
            ("20ある政令指定都市のうち、14の市には、1つもありません。", "大きな20の市で|14の市に無い", C_LIST),
            ("まわり5キロに、10万人以上が住む道の駅は、3％ほどです。", "人の多い所には|約3％だけ", f"{OSM} と国勢調査のメッシュ人口から計算"),
            ("では、東京都に、道の駅は、いくつあるでしょうか？", "では東京都には|いくつある？", C_PREF),
        ],
        basis=["親の点検 (無い14市)、国の一覧を数え直して一致", "5 どこに建つか (場所の計算からの推測。市の説明ではない)", "1 今の数", "親の点検 (札幌から福岡までの14市が0)",
               "5 どこに建つか (10万人以上は3.3%。道の上の無作為の点は13.4%)", "1 今の数 (1か所。別の回で答える)"],
        note="横浜市、大阪市、名古屋市に無い理由は、市の資料で確かめられていない。理由は推測として言う。公開の前に、国の新しい登録で3市と14市の数を確かめる",
        description=f"""全国に1,234か所ある道の駅が、横浜市、大阪市、名古屋市には1つもありません（2026年9月4日の登録まで）。20の政令指定都市のうち、札幌、仙台、さいたま、千葉、川崎、横浜、相模原、名古屋、大阪、堺、岡山、広島、北九州、福岡の14市に無く、新潟、静岡、浜松、京都、神戸、熊本の6市にあります。

理由は、道の駅の場所を計算した結果からの推測です。3つの市が理由を説明した資料は、見つけられませんでした。まわり5kmに10万人以上が住む道の駅は、場所の分かった1,186か所の3.3％です。国道と主な県道の上から無作為に選んだ地点では、13.4％でした。

出典・素材
{S_LIST}
道の駅の位置と道路　{S_OSM}
人口　令和2年国勢調査 メッシュ人口（総務省統計局、e-Stat）を加工
{S_PREF}""",
    ),
    "tokyo-one": dict(
        title="全国に1,234か所ある道の駅、東京都にはいくつある？",
        sub="東京都の道の駅 ｜ 2026年9月の数",
        head="東京都にいくつ？",
        lines=[
            ("全国に1234か所ある道の駅。東京都にはいくつある？", "全国に1,234か所|東京都には？", C_MAP),
            ("答えは、1つ。八王子市の「八王子滝山」だけです。", "答えは1つ|八王子市だけ", C_MAP),
            ("東京23区には、1つもありません。", "東京23区には|1つも無い", C_MAP),
            ("皇居からいちばん近い道の駅は、千葉県の市川市。およそ17キロです。", "皇居に近いのは|千葉県の市川市", f"{OSM} から計算（直線の距離）"),
            ("一番多い北海道は、東京都の128倍の、128か所です。", "1位は北海道|東京都の128倍", C_LIST),
            ("あなたの家から、いちばん近い道の駅は、何キロ先でしょうか？", "あなたの家から|何キロ先にある？", SKETCH),
        ],
        basis=["1 今の数", "親の点検 (八王子滝山、2005年8月)", "6 意外な道の駅 (23区の中には無い)", "6 (いちかわ 16.7 km、川口・あんぎょう 18.2 km)", "1 今の数 (北海道128、岐阜55)", "問い"],
        note="公開の前に、国の新しい登録で東京都の数を確かめる",
        description=f"""道の駅の数を、都道府県で比べました。2026年9月4日の登録までで、全国に1,234か所。東京都は八王子市の「八王子滝山」の1か所だけです（2005年8月に登録）。東京23区にはありません。多いのは、北海道128、岐阜県55、長野県54の順です。

皇居からの距離は、直線で測った目安です。市川市の道の駅「いちかわ」までは約16.7km、埼玉県川口市の「川口・あんぎょう」までは約18.2kmです。

出典・素材
{S_LIST}
道の駅の位置　{S_OSM}
{S_PREF}""",
    ),
}
BIG = [("神奈川県", "横浜市", (139.60, 35.46)), ("愛知県", "名古屋市", (136.93, 35.14)), ("大阪府", "大阪市", (135.50, 34.68))]


@lru_cache(1)
def points():
    return np.array(json.loads((HERE / "out/data/roadside-stations-points.json").read_text()))


def shop(a, x, y, s=1.0, color=MINT, name=True):
    """道の駅: 横長の建物、大きい屋根、駐車場。"""
    box(a, x - 190 * s, y - 120 * s, x + 190 * s, y, HIGH)
    poly(a, [(x - 230 * s, y - 115 * s), (x + 230 * s, y - 115 * s), (x + 150 * s, y - 215 * s), (x - 150 * s, y - 215 * s)], color)
    for k in (-130, -45, 45, 130):
        box(a, x + (k - 30) * s, y - 85 * s, x + (k + 30) * s, y - 22 * s, BG)
    if name:
        put(a, x, y - 285 * s, "道の駅", max(int(110 * s), 56), WHITE)


def road(a, y, u, speed=60):
    box(a, 0, y, 1080, y + 120, LAND)
    for x in np.arange(-120, 1100, 120):
        box(a, x + speed * u % 120, y + 54, x + speed * u % 120 + 60, y + 66, HIGH)


def no_roadside_station(j, u):
    if j == 0:
        cam = drift(fit(134.9, 34.0, 140.4, 36.2, (40, 260, 940, 900)), u, 0.05)
        a = land(cam)
        put(a, 490, 120, "道の駅が無い", 130, WHITE)
        for i, (p, n, c) in enumerate(BIG):
            q = seg(u, 0.12 + 0.18 * i, 0.22 + 0.18 * i)
            city(a, cam, p, n, CORAL, max(q, 0.35))
            x = xy(cam, c)
            pulse(a, x, u, CORAL, 40)
            put(a, x[0] - 30 * (i == 0), x[1] + (125 if i != 1 else -110), n, 96, CORAL, max(q, 0.5))
        ask(a, 850, 350, 260, WHITE, 1, u)
        return a
    if j == 1:
        a = blank()
        road(a, 860, u)
        for x, h in ((70, 420), (175, 300), (810, 340), (915, 480)):
            building(a, x, 860, 90, h, GREY)
        shop(a, 490, 860, 0.85 * max(seg(u, 0.05, 0.3), 0.05), MINT, u > 0.25)
        car(a, -80 + 1150 * u, 962, 1.25)
        put(a, 490, 110, "街と街のあいだで", 108, WHITE)
        put(a, 490, 250, "休む場所？", 150, MINT, seg(u, 0.35, 0.5))
        return a
    if j == 2:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        p = xy(cam, points())
        for x, y in p[: int(len(p) * seg(u, 0, 0.5))]:
            dot(a, x, y, 5, MINT, 0)
        number(a, u, 1234, "か所", 180, 165, WHITE, x=400)
        note(a, "点は場所の分かった1,186か所", 940, 1015, "r")
        return a
    if j == 3:
        a = blank()
        put(a, 490, 110, "政令指定都市 20", 108, WHITE)
        for i in range(20):
            x, y = 130 + 180 * (i % 5), 290 + 165 * (i // 5)
            no = i < 14
            q = seg(u, 0.03 + 0.045 * i, 0.09 + 0.045 * i)
            building(a, x, y + 60, 100, 118, mix(LAND, CORAL if no else MINT, q))
        put(a, 60, 975, "無い 14", 122, CORAL, seg(u, 0.62, 0.7), "l")
        put(a, 930, 975, "有る 6", 122, MINT, seg(u, 0.88, 0.95), "r")
        return a
    if j == 4:
        a = blank()
        put(a, 60, 105, "5キロ以内に10万人以上", 82, WHITE, 1, "l")
        hbars(a, u, [("道の駅では", 3.3, "3.3％", MINT), ("国道などの上では", 13.4, "13.4％", GREY)], 260, 330, h=130, size=108, word=58)
        for i in range(12):
            person(a, 90 + 76 * i, 1040 + 6 * math.sin(u * 20 + i), 0.75, CORAL if i < 12 * u else LAND)
        return a
    cam = drift(fit(138.93, 35.45, 139.95, 35.95, (30, 330, 970, 950)), u, 0.05)
    a = land(cam, {"東京都": mix(LAND, WHITE, 0.55)})
    put(a, 490, 130, "東京都には", 130, WHITE)
    ask(a, *xy(cam, (139.42, 35.70)), 330, WHITE, 1, u)
    return a


def tokyo_one(j, u):
    tokyo = fit(138.93, 35.45, 139.95, 35.95, (30, 330, 970, 950))
    if j == 0:
        a = blank()
        road(a, 880, u)
        shop(a, 490, 880, 1.35, MINT, False)
        car(a, -80 + 1150 * u, 985, 1.25)
        put(a, 490, 110, "道の駅", 170, WHITE)
        put(a, 490, 290, "東京都に何か所？", 112, MINT)
        ask(a, 490, 490, 200, WHITE, 1, u)
        return a
    if j in (1, 2):
        cam = drift(tokyo, u + j - 1, 0.04)
        a = land(cam, {"東京都": mix(LAND, WHITE, 0.4)})
        x = xy(cam, (139.345, 35.69))
        if j == 1:
            city(a, cam, "東京都", "八王子市", MINT, seg(u, 0.1, 0.3))
            number(a, u, 1, "つだけ", 170, 270, MINT, end=0.05)
            pulse(a, x, u, CORAL, 40)
            dot(a, *x, 20, CORAL)
            put(a, x[0], 930, "八王子滝山", 120, WHITE, seg(u, 0.2, 0.35))
        else:
            city(a, cam, "東京都", "八王子市", MINT)
            dot(a, *x, 20, CORAL)
            for k in range(23):
                n = WARDS[k]
                city(a, cam, "東京都", n, CORAL, seg(u, 0.02 * k, 0.1 + 0.02 * k))
            put(a, 490, 170, "23区には0", 170, CORAL, seg(u, 0.35, 0.5))
        return a
    if j == 3:
        a = blank()
        box(a, 0, 760, 1080, 1080, LAND)
        p, q = (150, 760), (830, 760)
        building(a, 75, 760, 90, 260, GREY)
        building(a, 175, 760, 90, 360, GREY)
        shop(a, 800, 760, 0.62, MINT, False)
        put(a, 150, 860, "皇居", 120, WHITE)
        put(a, 800, 860, "市川市", 120, WHITE)
        t = np.linspace(0, 1, 60)
        arcp = np.stack([p[0] + (q[0] - p[0]) * t, 370 - 130 * np.sin(math.pi * t)], 1)
        line(a, arcp, MINT, 14, seg(u, 0, 0.45))
        run(a, arcp, seg(u, 0.45, 1), WHITE)
        number(a, u, 17, "km", 520, 220, MINT, pre="約", x=500)
        put(a, 490, 110, "いちばん近い道の駅", 98, WHITE)
        note(a, "直線の距離", 940, 1010, "r")
        return a
    if j == 4:
        a = blank()
        vbars(a, u, [("北海道", 128, "128", MINT), ("岐阜県", 55, "55", GREY), ("長野県", 54, "54", GREY), ("東京都", 1, "1", CORAL)], 880, 230, size=140, word=68, end=0.6)
        car(a, 40 + 860 * u, 1062, 0.7)
        return a
    a = blank()
    road(a, 860, u)
    house(a, 170, 860, 1.5)
    q = 0.5 + 0.5 * math.sin(u * 10)
    shop(a, 780, 860, 0.72, MINT, False)
    arrow(a, (300, 640), (320 + 250 * q, 640), WHITE, 20)
    put(a, 490, 420, "何キロ？", 210, WHITE)
    put(a, 490, 160, "いちばん近い道の駅", 98, MINT)
    car(a, 290 + 330 * u, 960, 1.2)
    return a


WARDS = [f"{n}区" for n in "千代田 中央 港 新宿 文京 台東 墨田 江東 品川 目黒 大田 世田谷 渋谷 中野 杉並 豊島 北 荒川 板橋 練馬 足立 葛飾 江戸川".split()]
