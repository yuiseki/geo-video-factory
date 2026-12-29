"""「中央線、総武線、常磐線は、なぜ、その道すじ？」の 3 本。根拠は projects/_ideas/rail-chuo/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from line_shapes import S_RAIL, coach, shape
from why_shapes import rail, stations, top

C_MAP = "線路：国土数値情報 ／ 標高：地理院タイル"
C_TOYO = "東洋経済オンライン（2020年）"
C_NORI = "乗りものニュース（2023年）"
C_NORI26 = "乗りものニュース（2026年）"
C_GENDAI = "現代ビジネス（2025年）"
C_NIPPON = "nippon.com（2024年）"
C_MOAT = f"線路：国土数値情報 ／ 堀と川：{OSM} ／ 標高：地理院"
C_FREIGHT = f"線路：国土数値情報、{OSM} ／ 標高：地理院"

WORKS = {
    "chuo-moat": dict(
        title="中央線は、なぜ江戸城の堀にそって曲がる？",
        sub="東京都心 ｜ 中央線 四ツ谷〜飯田橋",
        head="なぜ堀にそう？",
        lines=[
            ("中央線は、なぜ、江戸城の堀にそって曲がる？", "中央線はなぜ|江戸城の堀にそう？", C_MOAT),
            ("堀ぞいは低く、高台からの道が、線路の上を、またぎやすかったためとされます。", "堀ぞいは低くて|道が上をまたげた", f"{C_TOYO} ／ 模式図"),
            ("明治の東京では、線路と道を、立体交差にするよう、求められていました。", "明治の東京の条件|線路と道は立体交差", f"{C_TOYO} ／ {C_NORI} ／ 模式図"),
            ("四ツ谷から飯田橋までは、堀の南が高台で、道はそこから橋で、線路をまたぎます。", "堀の南は高台|道は橋でまたぐ", f"東洋経済（2020年） ／ {C_MOAT}"),
            ("四ツ谷の手前のトンネルも、堀のおかげで、約290メートルで、済んだとされます。", "堀のおかげで|トンネルは約290m", f"{C_TOYO} ／ 模式図"),
            ("あなたの町の線路は、何にそって、曲がっていますか？", "あなたの町の線路|何にそって曲がる？", "模式図"),
        ],
        basis=["1. 中央線と外堀", "1. 中央線と外堀 (東洋経済「外濠の地形が、道路と線路との立体交差に対し有利に働いた」)",
               "1. 中央線と外堀 (東洋経済「立体交差とすること」、乗りものニュース「線路と道路の完全立体交差化」)",
               "1. 中央線と外堀 (東洋経済「外濠の南側が高台」「高台から延びて線路をまたぐ橋となる」)",
               "1. 中央線と外堀 (東洋経済「当初約290m掘るだけで済んだ」「約1kmのトンネル（または切り通し）が必要」)", "見た人への問い"],
        note="地形が立体交差に有利だったという説明と、トンネルの長さは、東洋経済の記事 1 つだけなので「とされます」と言う。「堀を全部埋めて線路にした」とは言わない。約 290 m は造られた当初の長さ。",
        description=f"""中央線は、四ツ谷駅から飯田橋駅までの約2kmを、江戸城の外堀にそって走ります。

中央線のこの区間は、明治時代に甲武鉄道が造りました。当時の東京では、市区改正委員会が、線路と道路を立体交差にするよう求めていました。東洋経済オンラインの記事によると、外堀の南側は高台で、高台から延びる道が、低い所を通る線路を橋でまたげたため、長い高架橋を造り続けずにすみました。四ツ谷駅の手前のトンネルも、堀があったので、当初は約290mですみ、堀が無ければ約1kmのトンネルか切り通しが必要だったとされます。

約2kmは、国土数値情報の線路の形から測った値で、営業キロとは違います。地図の堀は2026年8月の形で、土地の高さは見やすいように強めています。断面の図は模式図です。

出典・素材
東洋経済オンライン（2020年） https://toyokeizai.net/articles/-/336940?page=3 と https://toyokeizai.net/articles/-/336940?page=4
乗りものニュース（2023年） https://news.livedoor.com/article/detail/24404770/
{S_RAIL}
堀と川の形　{S_OSM}
土地の高さ　{S_GSI}""",
    ),
    "sobu-ryogoku": dict(
        title="総武線は、なぜ28年も両国で止まっていた？",
        sub="東京都墨田区 ｜ 総武線 両国駅",
        head="なぜ両国で止まった？",
        lines=[
            ("総武線は、なぜ、28年も、りょうごくで止まっていた？", "総武線はなぜ|28年も両国止まり？", C_MOAT),
            ("隅田川に橋を架けるのも、その先で土地を得るのも、難しかったためとされます。", "川の橋も、先の土地も|難しかった", f"{C_NORI26} ／ 模式図"),
            ("1904年から、りょうごく駅は、千葉や銚子へ向かう列車の、始発駅でした。", "1904年から両国は|千葉や銚子への始発駅", f"{C_GENDAI} ／ {C_MAP}"),
            ("関東大震災のあと、街を造り直したときに、線路の土地が、手に入りました。", "街を造り直すときに|線路の土地を確保", f"{C_NORI26} ／ {C_GENDAI} ／ 模式図"),
            ("1932年、総武線は、隅田川を渡って、御茶ノ水まで、つながりました。", "1932年に川を渡り|御茶ノ水へつながる", f"{C_GENDAI} ／ {C_MOAT}"),
            ("あなたの町にも、昔の終点だった駅は、ありますか？", "昔の終点だった駅|あなたの町にもある？", "模式図"),
        ],
        basis=["2. 総武線と両国", "2. 総武線と両国 (乗りものニュース「隅田川を渡る鉄橋の建設が難しかったこと」「用地確保が困難だった」)",
               "2. 総武線と両国 (現代ビジネス「1904(明治37)年に本所から両国橋(現両国)まで延伸」「千葉・銚子、さらには房総方面へのターミナル」)",
               "2. 総武線と両国 (現代ビジネス「区画整理により両国－御茶ノ水間の線路用地が確保された」、乗りものニュース「延伸用地を確保することができた」)",
               "2. 総武線と両国 (現代ビジネス「1932(昭和7)年7月1日に延伸を完了」)", "見た人への問い"],
        note="止まっていた理由 (橋と土地) は乗りものニュースの記事 1 つだけなので「とされます」と言う。28 年は 1904 年と 1932 年の引き算。震災は街の造り直しのきっかけとして 1 回だけ言い、被害は語らない。はじめの駅の名前は両国橋駅。",
        description=f"""総武線は1904年に両国まで届き、1932年に御茶ノ水までつながりました。あいだは28年です。

乗りものニュースの記事によると、総武鉄道は秋葉原までの免許を持っていましたが、隅田川を渡る鉄橋を造るのが難しく、その先は江戸時代からの市街地で土地を手に入れるのも難しかったため、両国を起点にしました。関東大震災のあとの区画整理で線路の土地が手に入り、1932年7月1日に御茶ノ水までつながりました。両国駅のはじめの名前は、両国橋駅です。

28年は、2つの年の引き算です。御茶ノ水駅から両国駅までの約2.6kmは、国土数値情報の線路の形から測った値で、営業キロとは違います。地図の線路と川は新しい形で、川と街の図は模式図です。

出典・素材
乗りものニュース（2026年） (ポイントサイト pex.jp の「ポイントニュース」への転載で確認。元の記事の所在は未確認)
現代ビジネス（2025年） https://gendai.media/articles/-/150891?page=4
{S_RAIL}
川と堀の形　{S_OSM}
土地の高さ　{S_GSI}""",
    ),
    "joban-nippori": dict(
        title="常磐線は、なぜ日暮里で大きく曲がって遠回りする？",
        sub="東京都荒川区 ｜ 常磐線 日暮里駅",
        head="なぜ遠回りする？",
        lines=[
            ("じょうばん線は、なぜ、日暮里で大きく曲がって、遠回りする？", "常磐線はなぜ|日暮里で大きく曲がる？", C_MAP),
            ("はじめは田端につながっていた線路を、あとから、日暮里へ曲げたからです。", "田端への線路を|あとから日暮里へ", f"東洋経済（2023年） ／ {C_FREIGHT}"),
            ("はじめのころ、上野へ行く列車は、田端駅で、向きを変えていました。", "上野へ行く列車は|田端で向きを変えた", f"東洋経済（2023年） ／ {C_FREIGHT}"),
            ("その手間を無くすため、日本鉄道は1905年に、日暮里へ曲がる線路を足しました。", "手間を無くすため|1905年に線路を足す", f"{C_NIPPON} ／ {C_FREIGHT}"),
            ("上野へまっすぐ造らなかったのは、街なかの高架の計画が、決まる前だったためとされます。", "まっすぐ上野へは|高架の計画が決まる前", f"{C_NORI26} ／ 模式図"),
            ("田端へまっすぐ進む線路は、貨物列車の道として、残りました。", "田端への線路は|貨物列車の道に", f"東洋経済（2023年） ／ {C_FREIGHT}"),
        ],
        basis=["3. 常磐線と日暮里", "3. 常磐線と日暮里 (東洋経済「田端駅経由から日暮里駅経由へとルートを変更」「線路が急カーブしているのはそのため」)",
               "3. 常磐線と日暮里 (東洋経済「上りも下りも田端駅でスイッチバックが生じる」、乗りものニュース「田端で機関車を付け替え、スイッチバック」)",
               "3. 常磐線と日暮里 (東洋経済「そのタイムロスを解消するべく、日本鉄道は1905年に」、nippon.com「1905（明治38）年、スイッチバックを廃止」)",
               "3. 常磐線と日暮里 (乗りものニュース「市街鉄道の設計はまだ定まっていませんでした」)", "3. 常磐線と日暮里 (東洋経済「隅田川線は残り、現在も同線には貨物列車が走っている」)"],
        note="南千住から上野へまっすぐ造らなかった理由は、乗りものニュースの記事 1 つだけなので「とされます」と言う。田端の「坂のため」は使わない (資料が食い違う)。最後の行は、問いかけでなく答えの念押し。",
        description=f"""常磐線は、上野駅を出ると日暮里駅まで北へ進み、そこから大きく曲がって南千住駅へ向かいます。

はじめの線路は田端駅につながっていて、上野へ行く列車は田端駅で向きを変えていました。日本鉄道は、この手間を無くすため、1905年に日暮里へ曲がる線路を足しました。乗りものニュースの記事によると、上野と南千住のあたりをまっすぐ結ぶには、市内に高架の線路が必要で、その計画がまだ定まっていなかったとされます。田端へまっすぐ進む線路は、貨物列車の道として残りました。

上野駅から南千住駅までは、国土数値情報の線路の形から測ると、常磐線が約5.4km、日比谷線が約3.1kmです。測った値で、営業キロとは違います。昔の線路は新しい線路の形を借りて描いたので、位置は目安です。高架の図は模式図です。

出典・素材
東洋経済オンライン（2023年） https://toyokeizai.net/articles/-/668720?page=3
乗りものニュース（2026年） https://topics.smt.docomo.ne.jp/article/trafficnews/trend/trafficnews-727144?page=2
nippon.com（2024年） https://nippon.com/ja/japan-topics/c13314
{S_RAIL}
貨物の線の形　{S_OSM}
土地の高さ　{S_GSI}""",
    ),
}

relief("rch-moat", 139.700, 35.660, 139.795, 35.722, high=60, up=16)
relief("rch-sobu", 139.735, 35.665, 139.845, 35.735, high=60, up=7)
relief("rch-chiba", 139.60, 35.25, 141.00, 36.10, high=400, up=3)
relief("rch-joban", 139.735, 35.695, 139.825, 35.765, high=60, up=9)


def along(p, f):
    """線の上の割合 f の点と、少し先の点 (電車の向き)。"""
    f = min(max(f, 0.01), 0.985)
    return cut(p, 0, f)[-1], cut(p, 0, f + 0.012)[-1]


def smooth(p, n=160):
    """折れ線の角を丸める (模式図の線)。"""
    p = np.array(p, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    q = np.stack([np.interp(np.linspace(0, d[-1], n), d, p[:, i]) for i in (0, 1)], 1)
    for _ in range(140):
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return q


def near(p, s):
    """線 p の点のうち、s にいちばん近い点の番号。"""
    return int(np.argmin(np.hypot(p[:, 0] - s[0], p[:, 1] - s[1])))


def cartrain(a, p, q, s=1.0, color=CORAL):
    """真上から見た電車。p から q の向きに置く。"""
    d = np.subtract(q, p) / max(1e-6, np.hypot(*np.subtract(q, p)))
    n = np.array([-d[1], d[0]])
    f = lambda x, y: np.asarray(p, float) + d * x * s + n * y * s  # noqa: E731
    poly(a, [f(-95, -30), f(60, -30), f(100, 0), f(60, 30), f(-95, 30)], WHITE)
    poly(a, [f(45, -30), f(60, -30), f(100, 0), f(60, 30), f(45, 30)], color)


def front(a, x, y, s=1.0, color=CORAL):
    """正面から見た電車。y は車輪の下。"""
    box(a, x - 75 * s, y - 175 * s, x + 75 * s, y - 14 * s, color)
    box(a, x - 58 * s, y - 155 * s, x + 58 * s, y - 85 * s, BG)
    for d in (-45, 45):
        dot(a, x + d * s, y - 48 * s, 13 * s, WHITE, 0)
        box(a, x + d * s - 14 * s, y - 14 * s, x + d * s + 14 * s, y, GREY)


# ---- 中央線と外堀
@lru_cache(1)
def waters():
    return {k: [np.array(q) for q in v] for k, v in shape("rch-water").items()}


def wet(a, cam, outer=ICE, thick=0):
    """川、内側の堀、外堀。"""
    w = waters()
    for k, c in (("river", WATER), ("moat", WATER), ("outer", outer)):
        for q in w[k]:
            poly(a, xy(cam, q), c)
            if thick and k != "river":  # 細い堀が線路に隠れないように太らせる
                line(a, xy(cam, q), c, thick if k == "outer" else thick // 2, halo=False)


def moat_map(u, j):
    p, st = rail("rch-moat"), stations("rch-moat")
    if j == 0:
        cam = drift(fit(139.7265, 35.6760, 139.7630, 35.7045, (50, 270, 940, 990)), u, 0.05)
    else:
        cam = drift(fit(139.7270, 35.6850, 139.7490, 35.7030, (90, 270, 900, 930)), u, 0.05)
    a = ground("rch-moat", cam)
    wet(a, cam, thick=34)
    m = xy(cam, p)
    line(a, m, CORAL, 18)
    s = {k: xy(cam, v) for k, v in st.items()}
    if j == 0:
        run(a, m, u, WHITE)
        put(a, *xy(cam, (139.7548, 35.6880)), "江戸城", 116, WHITE)
        put(a, *(xy(cam, (139.7368, 35.6955)) + (-20, 0)), "外堀", 92, ICE, 1, "r")
        note(a, "堀は太く描いた", 60, 1046)
        pin(a, s["四ツ谷"], "四ツ谷", 34, 60, 84, WHITE, 1, 22)
        pin(a, s["飯田橋"], "飯田橋", -40, -45, 88, WHITE, 1, 22)
        top(a, "なぜ堀にそう？", 170)
        return a
    f = (u * 1.5) % 1
    run(a, m[near(p, st["四ツ谷"]) : near(p, st["飯田橋"]) + 1], f, WHITE)
    for i, (x, y) in enumerate(((139.7372, 35.6893), (139.7405, 35.6937), (139.7434, 35.6975))):  # 高台から線路の上へ
        c = xy(cam, (x, y))
        v = m[int(np.argmin(np.hypot(*(m - c).T)))]
        d = (v - c) / np.hypot(*(v - c))
        arrow(a, c, v + d * 75, WHITE, 22, seg(u, 0.35 + 0.12 * i, 0.5 + 0.12 * i))
    put(a, 800, 760, "高台", 150, WHITE, seg(u, 0.05, 0.18))
    pin(a, s["四ツ谷"], "四ツ谷", 45, 0, 92, WHITE, 1, 24)
    pin(a, s["飯田橋"], "飯田橋", -40, -45, 92, WHITE, 1, 24)
    top(a, "堀の南は高台", 165, CORAL, seg(u, 0.1, 0.25))
    note(a, "矢印は目安。堀は太く、高さは強調", 930, 1046, "r")
    return a


def moat_cut(u):
    """堀を横切る断面。左が高台、線路は堀の手前の低い所。"""
    a = blank()
    poly(a, [(0, 470), (330, 470), (430, 850), (640, 850), (690, 960), (930, 960), (985, 700), (1080, 700), (1080, 1080), (0, 1080)], mix(BROWN, BG, 0.35))
    x = np.linspace(660, 962, 60)
    poly(a, np.vstack([np.stack([x, 885 + 6 * np.sin(x / 30 + u * 26)], 1), [(930, 960), (690, 960)]]), ICE)
    g = 0.6 + 0.4 * seg(u, 0, 0.9)
    k = seg(u, 0.2, 0.45)
    front(a, 535, 850, 1.25 * g, CORAL)
    if k > 0:
        line(a, [(320, 482), (320 + 700 * k, 482 + 222 * k)], HIGH, 30, halo=False)
        if k > 0.5:
            box(a, 646, 586, 674, 850, HIGH)
    if u > 0.45:
        f = (u - 0.45) / 0.55
        x0 = 60 + 860 * f
        car(a, x0, 470 + max(0, x0 - 320) * 222 / 700, 0.85, MINT)
    else:
        car(a, 60, 470, 0.85, MINT)
    put(a, 170, 600, "高台", 120, WHITE)
    put(a, 810, 1010, "堀", 100, ICE)
    top(a, "道が上をまたぐ", 160, CORAL, seg(u, 0.3, 0.45))
    note(a, SKETCH, 60, 1046)
    return a


def moat_rule(u):
    """上が踏切、下が立体交差。"""
    a = blank()
    line(a, [(0, 505), (1080, 505)], GREY, 16, halo=False)
    coach(a, (-80 + 520 * seg(u, 0, 0.35), 498), (0 + 520 * seg(u, 0, 0.35), 498), 1.25, HIGH)
    box(a, 640, 230, 760, 640, mix(GREY, BG, 0.5))
    line(a, [(640, 505), (760, 505)], GREY, 16, halo=False)
    car(a, 700, 640 - 20 * seg(u, 0, 0.3), 1.0, MINT)
    cross(a, 700, 480, 120, CORAL, seg(u, 0.25, 0.4), 34)
    put(a, 60, 330, "踏切", 120, WHITE, 1, "l")
    box(a, 0, 685, 1080, 692, GREY)
    k = seg(u, 0.4, 0.55)
    if k > 0:
        line(a, [(0, 1000), (1080, 1000)], GREY, 16, halo=False)
        way = np.array([(60, 990), (330, 840), (800, 840), (1070, 990)], float)
        line(a, way, HIGH, 26, max(k, 0.02), halo=False)
        for x0 in (380, 750):
            box(a, x0 - 14, 850, x0 + 14, 1000, HIGH)
        f = seg(u, 0.5, 1)
        coach(a, (560 - 100 + 200 * f, 992), (570 + 200 * f, 992), 1.2, CORAL)
        car(a, 340 + 440 * f, 835, 0.8, MINT)
        put(a, 60, 765, "立体交差", 112, WHITE, k, "l")
    top(a, "踏切は造らない", 160, CORAL, seg(u, 0.3, 0.45))
    note(a, SKETCH, 930, 1046, "r")
    return a


def moat_tunnel(u):
    """トンネルの長さを、同じ縮尺で上下に並べる。"""
    a = blank()
    k = 0.8  # 1 m あたりの px
    for i, (y, n, c, name, t0) in enumerate(((560, 1000, GREY, "堀なし", 0.05), (950, 290, CORAL, "堀あり", 0.4))):
        x = np.linspace(40, 960, 120)
        h = y - 150 * np.clip(np.minimum((x - 40) / 60, (960 - x) / 60), 0, 1) ** 0.6
        if i:
            h = np.where(x > 90 + 290 * k, y + 0.0, h)
        poly(a, np.vstack([np.stack([x, h], 1), [(960, y + 40), (40, y + 40)]]), mix(BROWN, BG, 0.3))
        q = seg(u, t0, t0 + 0.3)
        line(a, [(0, y), (1080, y)], GREY, 12, halo=False)
        if q > 0:
            line(a, [(90, y - 32), (90 + n * k * q, y - 32)], c, 52, halo=False)
        put(a, 60, y - 210, name, 88, WHITE, 1, "l")
        put(a, 930, y - 215 if i == 0 else y - 100, ("約1km", "約290m")[i], (125, 140)[i], (WHITE, CORAL)[i], seg(q, 0.6, 1), "r")
    f = (u * 1.3) % 1
    dot(a, 40 + 920 * f, 950 - 32, 17, WHITE)
    dot(a, 40 + 920 * f, 560 - 32, 17, WHITE)
    top(a, "トンネルの長さ", 160, WHITE)
    note(a, SKETCH, 60, 1046)
    return a


CURVY = smooth([(-40, 930), (300, 900), (420, 700), (700, 640), (800, 430), (1120, 380)])


def chuo_moat(j, u):
    if j in (0, 3):
        return moat_map(u, j)
    if j == 1:
        return moat_cut(u)
    if j == 2:
        return moat_rule(u)
    if j == 4:
        return moat_tunnel(u)
    a = blank()  # 川にそう線路
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.4))
    line(a, CURVY + [30, 95], WATER, 90, halo=False)
    line(a, CURVY, HIGH, 24, halo=False)
    cartrain(a, *along(CURVY, (u * 1.2) % 1), 1.0)
    for x0, y0 in ((130, 480), (250, 620), (900, 900)):
        house(a, x0, y0, 0.9)
    tree(a, 760, 950, 1.2)
    ask(a, 440, 420, 300, WHITE, 1, u)
    top(a, "何にそってる？", 165)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 総武線と両国
def sobu_map(u, j):
    p, st = rail("rch-sobu"), stations("rch-sobu")
    cam = drift(fit(139.7630, 35.6830, 139.8180, 35.7130, (50, 290, 940, 990)), u, 0.04)
    a = ground("rch-sobu", cam)
    wet(a, cam, WATER)
    m, i = xy(cam, p), near(p, st["両国"])
    s = {k: xy(cam, v) for k, v in st.items()}
    east = m[i:][::-1]  # 東から両国まで
    line(a, east, CORAL, 30)
    put(a, *xy(cam, (139.7965, 35.7050)), "隅田川", 100, ICE, 1, "l")
    if j == 0:
        f = 0.35 + 0.65 * seg(u, 0, 0.45)
        cartrain(a, *along(east, f), 0.9)
        k = seg(u, 0.35, 0.5)
        if k > 0:
            e = s["両国"]
            line(a, [e + (-24, -95 * k), e + (-24, 95 * k)], WHITE, 26)
        pulse(a, s["両国"], u, WHITE, 66)
        pin(a, s["両国"], "両国", 0, 165, 130, WHITE, 1, 26)
        put(a, 60, 470, "都心", 120, WHITE, 1, "l")
        top(a, "28年 両国まで", 165)
        return a
    west = m[: i + 1][::-1]
    q = seg(u, 0.05, 0.5)
    if q > 0:
        line(a, west, CORAL, 30, max(q, 0.02))
    if u > 0.5:
        cartrain(a, *along(m[::-1], (u - 0.5) / 0.5), 0.9)
    pin(a, s["両国"], "両国", 50, 100, 105, WHITE, 1, 26)
    pin(a, s["御茶ノ水"], "御茶ノ水", 5, -110, 105, WHITE, seg(u, 0.35, 0.5), 26)
    number(a, seg(u, 0.1, 0.5), 2.6, "km", 940, 160, CORAL, ",.1f", "約", 0, 1, x=330)
    top(a, "1932年", 190, CORAL)
    return a


def crowd(a, x0, x1, y, k=1.0):
    """すき間の無い古い街。"""
    for i, x in enumerate(range(x0, x1, 78)):
        house(a, x, y - 4 * (i % 2), 0.62 * k, HIGH, BROWN)


def sobu(u):
    """右が両国、まんなかが隅田川、左が江戸時代からの街。"""
    a = blank()
    waves(a, 850, u, WATER, 8)
    for x0, x1 in ((0, 360), (720, 1080)):
        box(a, x0, 760, x1, 1080, mix(BROWN, BG, 0.4))
    crowd(a, 45, 350, 760)
    crowd(a, 80, 330, 690)
    line(a, [(740, 748), (1080, 748)], GREY, 16, halo=False)
    line(a, [(20, 580), (720, 580)], GREY, 14, 1, DASH, False)
    x = 1010 - 170 * seg(u, 0, 0.3)
    coach(a, (x, 742), (x - 10, 742), 1.05, CORAL)
    put(a, 540, 480, "橋", 150, WHITE)
    put(a, 185, 480, "土地", 150, WHITE)
    cross(a, 540, 660, 85, CORAL, seg(u, 0.12, 0.27), 28)
    cross(a, 185, 690, 85, CORAL, seg(u, 0.45, 0.6), 28)
    put(a, 860, 900, "両国", 110, WHITE)
    put(a, 540, 960, "隅田川", 100, ICE)
    top(a, "どちらも難しい", 165, CORAL, seg(u, 0.5, 0.65))
    note(a, SKETCH, 60, 1046)
    return a


def sobu_start(u):
    p, st = rail("rch-choshi"), stations("rch-choshi")
    cam = drift(fit(139.76, 35.36, 140.90, 35.95, (60, 330, 930, 930)), u, 0.04)
    a = ground("rch-chiba", cam)
    m, s = xy(cam, p), {k: xy(cam, v) for k, v in st.items()}
    line(a, m, CORAL, 24, 0.05 + 0.95 * seg(u, 0.02, 0.5))
    if u > 0.5:
        run(a, m, (u - 0.5) / 0.5, WHITE)
    pulse(a, s["両国"], u, WHITE, 58)
    pin(a, s["両国"], "両国", 5, -110, 130, WHITE, 1, 26)
    pin(a, s["千葉"], "千葉", 0, 100, 105, WHITE, seg(u, 0.2, 0.3), 22)
    pin(a, s["銚子"], "銚子", 0, -100, 105, WHITE, seg(u, 0.4, 0.5), 22)
    top(a, "始発駅は両国", 165, CORAL)
    return a


def sobu_plan(u):
    """まがった道の街を、まっすぐな道と線路の土地に組みかえる。"""
    a = blank()
    box(a, 40, 235, 940, 985, mix(GREY, BG, 0.75))
    k = seg(u, 0.12, 0.5)
    r0 = np.random.default_rng(3)
    for i in range(6):
        for n in range(5):
            off = r0.uniform(-26, 26, (4, 2)) * (1 - k)
            x, y = 115 + 150 * i, 305 + 150 * n + (25 if n > 1 else -20) * k
            w, h = 64 - 6 * k, 62 - 8 * k
            if n == 2:  # 線路の土地になる列
                y += 0
            c = mix(HIGH, BG, 0.25 + 0.35 * ((i + n) % 2))
            if n == 2 and k > 0:
                c = mix(c, mix(GREY, BG, 0.75), k)
            poly(a, np.array([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)]) + off, c)
    q = seg(u, 0.5, 0.75)
    if q > 0:
        y = 630
        box(a, 940 - 900 * q, y - 62, 940, y + 62, mix(CORAL, BG, 0.45))
        line(a, [(940, y), (940 - 900 * q, y)], CORAL, 20, halo=False)
        put(a, 490, 630, "線路の土地", 125, WHITE, seg(q, 0.7, 1))
    f = (u * 1.5) % 1
    car(a, 60 + 860 * f, 880, 0.55, MINT)
    top(a, "街を造り直す", 165, CORAL, seg(u, 0.1, 0.25))
    note(a, SKETCH, 60, 1046)
    return a


def sobu_ryogoku(j, u):
    if j in (0, 4):
        return sobu_map(u, j)
    if j == 1:
        return sobu(u)
    if j == 2:
        return sobu_start(u)
    if j == 3:
        return sobu_plan(u)
    a = blank()  # 行き止まりの駅
    box(a, 0, 800, 1080, 1080, mix(GREEN, BG, 0.4))
    line(a, [(330, 800), (1080, 800)], GREY, 18, halo=False)
    box(a, 280, 690, 320, 815, CORAL)
    box(a, 420, 862, 1080, 915, HIGH)
    x = 1150 - 560 * seg(u, 0, 0.5) + 560 * seg(u, 0.62, 1)
    coach(a, (x, 792), (x - 10, 792), 1.5, WHITE)
    for x0, c in ((520, MINT), (680, WHITE), (860, ICE)):
        person(a, x0, 1010 - 5 * abs(math.sin(u * 20 + x0)), 0.9, c)
    tree(a, 110, 800, 1.6)
    ask(a, 490, 430, 300, WHITE, 1, u)
    top(a, "昔の終点は？", 170)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 常磐線と日暮里
@lru_cache(1)
def joban_lines():
    """(上野から日暮里、日暮里から北千住の手前、そこから田端への貨物の線、田端から上野)。"""
    up, jo, fr, ta = (rail(f"rch-{k}") for k in ("ueno", "joban", "freight", "tabata"))
    jo = jo[jo[:, 1] < 35.7420]  # 北千住の手前まで
    i = near(jo, fr[0])
    first = np.vstack([jo[i:][::-1], fr])
    curve = jo[: near(jo, (139.77598, 35.73354)) + 1]
    return up, jo, first, ta[::-1], curve


def joban_map(u, j):
    up, jo, first, ta, curve = joban_lines()
    sj, su, stb = stations("rch-joban"), stations("rch-ueno"), stations("rch-tabata")
    if j == 0:
        cam = drift(fit(139.7590, 35.7125, 139.8080, 35.7440, (50, 270, 930, 950)), u, 0.05)
    else:
        cam = drift(fit(139.7560, 35.7130, 139.8030, 35.7420, (50, 290, 940, 950)), u, 0.04)
    a = ground("rch-joban", cam)
    U, J, F, T, C = (xy(cam, q) for q in (up, jo, first, ta, curve))
    ueno, nip, minami, tab = xy(cam, su["上野"]), xy(cam, sj["日暮里"]), xy(cam, sj["南千住"]), xy(cam, stb["田端"])
    whole = np.vstack([U, J])
    if j == 0:
        line(a, [ueno, minami], WHITE, 12, 1, DASH, False)
        line(a, whole, CORAL, 30)
        cartrain(a, *along(whole, 0.02 + 0.8 * u), 0.8)
        pulse(a, nip, u, WHITE, 64)
        pin(a, nip, "日暮里", 90, 0, 112, WHITE, 1, 26)
        pin(a, ueno, "上野", 60, -20, 110, WHITE, 1, 26)
        pin(a, minami, "南千住", -40, -65, 105, WHITE, 1, 26)
        top(a, "なぜ遠回り？", 175)
        note(a, "点線は2駅を結ぶ直線", 60, 1046)
        return a
    line(a, T, HIGH, 14)
    if j == 1:
        line(a, F, MINT, 28, 0.05 + 0.95 * seg(u, 0.02, 0.4))
        q = seg(u, 0.5, 0.8)
        if q > 0:
            line(a, C[::-1], CORAL, 34, max(q, 0.03))
        if u > 0.8:
            run(a, C[::-1], (u - 0.8) / 0.2, WHITE)
        elif 0.4 < u <= 0.5:
            run(a, F, (u - 0.4) * 10, WHITE)
        top(a, "あとから曲げた", 160, CORAL, seg(u, 0.5, 0.65))
    elif j == 2:
        line(a, F, MINT, 28)
        line(a, T, HIGH, 22)
        if u < 0.45:
            cartrain(a, *along(F, 0.35 + 0.65 * seg(u, 0, 0.4)), 0.85)
        else:
            cartrain(a, *along(T, seg(u, 0.52, 1)), 0.85)
        if 0.36 < u < 0.6:
            pulse(a, tab, u * 2, CORAL, 105)
        top(a, "田端で向きを変える", 150, CORAL, seg(u, 0.36, 0.48))
    elif j == 3:
        line(a, F, GREY, 16)
        q = seg(u, 0.3, 0.6)
        line(a, J[near(jo, curve[-1]) :], CORAL, 28)
        if q > 0:
            line(a, C[::-1], CORAL, 34, max(q, 0.03))
        if q >= 1:
            line(a, U, CORAL, 28)
            cartrain(a, *along(whole[::-1], 0.35 + 0.65 * (u - 0.6) / 0.4), 0.85)
        else:
            pulse(a, xy(cam, curve[-1]), u, WHITE, 50)
        top(a, "1905年", 190, CORAL)
    else:
        line(a, whole, CORAL, 20)
        line(a, F, MINT, 30)
        f = seg(u, 0, 1)
        for d in (0, 0.09, 0.18):  # 貨物列車
            q0, q1 = along(F, 0.30 + 0.62 * f - d)
            cartrain(a, q0, q1, 0.55, MINT if d else CORAL)
        top(a, "まっすぐは貨物の道", 150, MINT, seg(u, 0.1, 0.25))
    pin(a, tab, "田端", -30, -75, 115, WHITE, 1, 26)
    pin(a, nip, "日暮里", 90, 0, 100, WHITE if j != 2 else GREY, 1, 24)
    pin(a, ueno, "上野", 60, -20, 105, WHITE, 1, 24)
    pin(a, minami, "南千住", -40, -65, 100, WHITE, 1, 24)
    if j != 5:
        note(a, "昔の線の位置は目安", 60, 1046)
    return a


def joban_plan(u):
    """街の中の、まだ決まっていない高架。"""
    a = blank()
    box(a, 0, 900, 1080, 1080, mix(GREY, BG, 0.7))
    for i in range(12):
        house(a, 50 + 92 * i, 900, 0.72, HIGH if i % 2 else ICE, BROWN)
    q = seg(u, 0.05, 0.5)
    for x0 in range(130, 960, 190):
        if x0 < 1000 * q:
            line(a, [(x0, 900), (x0, 610)], GREY, 14, 1, DASH, False)
    line(a, [(0, 590), (1080, 590)], WHITE, 22, max(q, 0.02), DASH, False)
    line(a, [(0, 650), (1080, 650)], WHITE, 12, max(q, 0.02), DASH, False)
    put(a, 60, 515, "上野", 100, WHITE, 1, "l")
    put(a, 930, 515, "南千住", 100, WHITE, 1, "r")
    ask(a, 440, 380, 220, CORAL, seg(u, 0.4, 0.55), u)
    x = 60 + 860 * ((u * 1.4) % 1)
    person(a, x, 1010, 0.8, MINT)
    top(a, "高架の計画が未定", 160, CORAL, seg(u, 0.45, 0.6))
    note(a, SKETCH, 60, 1046)
    return a


def joban_nippori(j, u):
    return joban_plan(u) if j == 4 else joban_map(u, j)
