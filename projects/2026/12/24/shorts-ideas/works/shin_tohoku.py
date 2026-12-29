"""「東北新幹線は、なぜ、そこを通る？」の 3 本。根拠は projects/_ideas/shin-tohoku/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from line_shapes import C_MAP, C_RAIL, S_RAIL, beside, coach, shape
from why_shapes import rail, stations, top

C_DIET78 = "国会会議録（1978年）"
C_DIET84 = "国会会議録（1984年）"
C_COM = "鉄道コム（2025年）"
C_NORI = "乗りものニュース（2018年）"
C_TOO = "東奥日報（2010年）"
C_AOMORI = "青森県「よくわかる青森県」"

WORKS = {
    "ueno": dict(
        title="東北新幹線は、なぜ上野公園の下を通らない？",
        sub="東京都台東区 ｜ 東北新幹線 上野駅",
        head="なぜ公園の下でない？",
        lines=[
            ("東北新幹線は、なぜ、上野公園の下を通らない？", "東北新幹線はなぜ|公園の下を通らない？", f"{C_RAIL} ／ 公園：{OSM} ／ {C_GSI}"),
            ("上野に新幹線の駅を造るため、道すじを変えたと、国鉄が国会で説明しています。", "上野に駅を造るため|道すじを変えた", f"{C_DIET78} ／ {C_RAIL} ／ 公園：{OSM}"),
            ("1971年の計画では、新幹線は、上野公園の真下を、通り抜けるはずでした。", "1971年の計画は|上野公園の真下", f"{C_COM} ／ {C_DIET78} ／ 公園：{OSM}"),
            ("当時の都知事も、公園の下を通ることに反発し、上野駅を通る道すじを、提案しました。", "当時の都知事も反発|上野駅を通る案を提案", f"{C_COM} ／ 模式図"),
            ("上野駅には、新幹線のホームを置く土地が無く、ホームは地下に造られました。", "置く土地が無くて|ホームは地下に", f"{C_COM} ／ {C_DIET78} ／ 模式図"),
            ("あなたの町の公園の下には、何か、通っていますか？", "あなたの町の公園|下に何か通ってる？", "模式図"),
        ],
        basis=["1. 上野公園", "1. 上野公園 (国会会議録「上野駅を新設するためにルートを振りまして、上野公園の下を通らないルートに変更」)",
               "1. 上野公園 (鉄道コム「上野公園直下を通って」、国会会議録「一番当初の計画、四十六年度実施計画」)", "1. 上野公園 (鉄道コム「直下を新幹線が通ることに対し反発。新幹線を上野駅経由ルートとするよう提案」)",
               "1. 上野公園 (鉄道コム「新幹線ホームを設置する土地がないこと」「地下に設けることで解決」、国会会議録「地下四階」)", "見た人への問い"],
        note="理由を 1 つに決めつけない (国鉄は駅の新設、鉄道コムは都知事の反発と東京駅のホーム不足も挙げる)。1971 年の計画の線は模式図。深さと勾配は、使える資料が無いので言わない。",
        description=f"""東北新幹線は、上野公園の下ではなく、上野駅の下を通ります。

1971年に認可された計画では、新幹線は上野駅に止まらず、上野公園の真下を通り抜けるはずでした。1978年の国会で、国鉄の新幹線建設局長は、上野駅を新設するために、公園の下を通らない道すじに変えたと説明しています。鉄道コムの記事は、台東区が駅を求めていたこと、当時の都知事が公園の下を通ることに反発したこと、東京駅のホームが足りなくなることも挙げています。上野駅には新幹線のホームを置く土地が無く、ホームは地下に造られました。

1971年の計画の白い点線は模式図で、正確な位置ではありません。地下のホームの図も模式図です。

出典・素材
第85回国会 衆議院 地方行政委員会 会議録（1978年） https://kokkai.ndl.go.jp/txt/108504720X00419781020/85
鉄道コム（2025年） https://tetsudo.com/column/1294
{S_RAIL}
公園と池の形　{S_OSM}
土地の高さ　{S_GSI}""",
    ),
    "saikyo": dict(
        title="埼玉の新幹線は、なぜ地下でなく高架を走り、隣に埼京線がある？",
        sub="埼玉県南部 ｜ 東北新幹線と埼京線",
        head="なぜ高架で隣どうし？",
        lines=[
            ("埼玉の新幹線は、なぜ、地下でなく高架を走り、隣に、埼京線がある？", "地下でなく高架|なぜ隣に埼京線？", C_MAP),
            ("地盤のせいで高架に変え、隣に、通勤の線も造ると、合意したからです。", "地盤で地下を断念|通勤の線も造ると合意", f"{C_NORI} ／ 模式図"),
            ("はじめは、埼玉を、約11キロの地下トンネルで、抜ける計画でした。", "はじめの計画は|約11kmのトンネル", f"{C_NORI} ／ {C_MAP}"),
            ("しかし国鉄は、地盤の沈下で、トンネルは難しいと判断します。", "しかし国鉄の判断は|地盤の沈下で難しい", f"{C_NORI} ／ 模式図"),
            ("高架に、沿線は強く反対し、国鉄は、通勤の線を並べることなどで、合意しました。", "沿線は高架に反対|通勤の線などで合意", f"{C_NORI} ／ {C_RAIL}から計測"),
            ("国鉄は、通勤の輸送が限界だったことも、理由に挙げています。", "東北線と高崎線の|通勤も限界だった", f"{C_DIET84} ／ 模式図"),
            ("あなたの町の新幹線の隣には、何が走っていますか？", "あなたの町の新幹線|隣に何が走ってる？", "模式図"),
        ],
        basis=["2. 埼玉の高架と埼京線", "2. 埼玉の高架と埼京線 (乗りものニュース 1 ページと 2 ページ)", "2. 埼玉の高架と埼京線 (乗りものニュース「全長約11kmの地下トンネル（南埼玉トンネル）を建設する計画」)",
               "2. 埼玉の高架と埼京線 (乗りものニュース「1973（昭和48）年、国鉄は地盤沈下が進んでいて…難しいと判断」)",
               "2. 埼玉の高架と埼京線 (乗りものニュース「沿線の自治体や住民が強く反対」「新線（現在の埼京線）を建設することや…合意」、赤羽から大宮まで線の形から 18.1 km)",
               "2. 埼玉の高架と埼京線 (国会会議録「東北、高崎線の中距離通勤について輸送力の限界に達している」)", "見た人への問い"],
        note="速度の話はしない (route-curves/omiya と重なる)。「見返りだけで埼京線ができた」とは言わない。トンネルの計画の位置は目安。約 18 km は赤羽から大宮まで線の形から測った値で、東京都の区間を含む。",
        description=f"""埼玉県の南部では、東北新幹線が高架を走り、すぐ隣に埼京線があります。

はじめの計画では、埼玉県内の区間に、約11kmの地下トンネルを掘るはずでした。乗りものニュースの記事によると1973年、国鉄は、地盤の沈下が進んでいてトンネルを造るのは難しいと判断し、高架に変えました。沿線の自治体や住民は強く反対しました。その後、新幹線に並べて通勤の線（埼京線）を造ることや、騒音を低く抑えることなどで、国鉄と沿線の自治体が合意しました。国鉄は1984年の国会で、東北線と高崎線の通勤の輸送が限界に達していたことも、理由に挙げています。

赤羽駅から大宮駅までの約18kmは、国土数値情報の線路の形から測った値で、営業キロとは違います。地図では、見やすいように2本の線の間を広げています。トンネルの計画の位置は目安で、地面と電車の図は模式図です。

出典・素材
乗りものニュース（2018年） https://trafficnews.jp/post/80459 と https://trafficnews.jp/post/80459/2
第101回国会 衆議院 運輸委員会 会議録（1984年） https://kokkai.ndl.go.jp/txt/110103830X01519840718/40
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "aomori": dict(
        title="東北新幹線は、なぜ青森駅に入らない？",
        sub="青森県青森市 ｜ 東北新幹線 新青森駅",
        head="なぜ入らない？",
        lines=[
            ("東北新幹線は、なぜ、青森駅に入らない？", "東北新幹線はなぜ|青森駅に入らない？", C_MAP),
            ("青森駅に入ると、列車の向きを変えないと、北海道へ進めないからです。", "青森駅に入ると|向きを変えることに", f"{C_TOO} ／ 模式図"),
            ("地図で見ると、青森駅の線路は、どれも南から入り、海の手前で終わります。", "線路はどれも南から|海の手前で終わる", C_MAP),
            ("国鉄は、速いまま、北海道へつなぐため、西へ約3.5キロの、石江を推しました。", "速いまま北海道へ|西へ約3.5kmの石江", f"{C_TOO} ／ {C_RAIL}から計測"),
            ("青森市は、青森駅を望み、約6年の議論のすえ、1980年に、石江に決まります。", "約6年の議論のすえ|1980年に石江に決定", f"{C_TOO} ／ {C_AOMORI}"),
            ("あなたの町の近くに、行き止まりの形の駅は、ありますか？", "行き止まりの駅|近くにある？", "模式図"),
        ],
        basis=["3. 青森駅", "3. 青森駅 (東奥日報「青森駅ではスイッチバック（進行方向の反転）が必要」)", "3. 青森駅 (国土数値情報の奥羽線、津軽線、青い森鉄道線の形)",
               "3. 青森駅 (東奥日報「高速度を保って北海道につなぎ」「当初から石江案を最有力」、駅の間は直線で 3.5 km)", "3. 青森駅 (東奥日報「約6年に及ぶ駅舎位置議論」「石江案で決着したのは…80（同55）年」)", "見た人への問い"],
        note="「市民が追い出した」「土地が安いから」とは言わない。「技術的に不可能」は当時の国鉄の見方で、県の資料は「不可能に近い」。約 3.5 km は 2 つの駅の間の直線。",
        description=f"""東北新幹線は、青森駅ではなく、西に約3.5km離れた新青森駅を通ります。

東奥日報の連載によると、国鉄は、石江（新青森駅の場所）、青森駅、操車場の3つの案を県に示しました。青森駅では列車の向きを変える必要があり、国鉄は、高い速度を保ったまま北海道へつなぐことなどを考えて、はじめから石江をいちばんの候補にしていました。青森県の資料も、地盤や線の形を調べた結果、青森駅への併設は不可能に近いと考えられたと書いています。青森市は青森駅への併設を求め、約6年の議論のすえ、1980年に石江に決まりました。

約3.5kmは、国土数値情報の駅の位置から測った、2つの駅の間の直線の長さです。電車と線路の図は模式図です。

出典・素材
東奥日報「東北新幹線全線開業／証言」（2010年） https://web.archive.org/web/20110320072315/http://www.toonippo.co.jp/kikaku/shinkansen/rensai-syougen/1119.html
青森県「平成21年度版 よくわかる青森県」（2010年） https://web.archive.org/web/2012id_/http://www.pref.aomori.lg.jp/soshiki/kikaku/kikaku/files/h21yokuwakaru-2-4.pdf
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
}

relief("sh-ueno", 139.725, 35.675, 139.825, 35.755, high=120)
relief("sh-saikyo", 139.48, 35.72, 139.88, 35.98, high=200)
relief("sh-aomori", 140.60, 40.74, 140.84, 40.92, high=600)
relief("sh-aomori-wide", 139.70, 40.40, 141.80, 41.60, high=1500)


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


def tunnel(a, y, x0=0, x1=1080, h=62, color=HIGH):
    """地下のトンネルの断面。"""
    box(a, x0, y - h, x1, y + h, color)
    box(a, x0, y - h + 14, x1, y + h - 14, BG)


# ---- 上野公園

@lru_cache(1)
def ueno_lines():
    """実際の線 (秋葉原のあたりから日暮里の先まで) と、1971 年の計画の模式の線。"""
    p = rail("sh-ueno")
    new = p[(p[:, 1] > 35.690) & (p[:, 1] < 35.7345)]
    i = int(np.argmin(abs(new[:, 1] - 35.7070)))  # 御徒町のあたりまでは同じ
    k = int(np.argmin(np.hypot(new[:, 0] - 139.7709, new[:, 1] - 35.7277)))  # 地上に出る所も同じ
    mid = smooth([new[i], (139.7748, 35.7105), (139.7731, 35.7165), (139.7722, 35.7225), new[k]])
    return new, np.vstack([new[:i], mid, new[k + 1 :]]), mid


def ueno_map(u, j):
    new, old, mid = ueno_lines()
    cam = drift(fit(139.7620, 35.7045, 139.7835, 35.7275, (60, 270, 900, 1000)), u, 0.04)
    a = ground("sh-ueno", cam)
    g = shape("sh-ueno-park")
    for q in g["park"]:
        poly(a, xy(cam, q), GREEN)
    for q in g["water"]:
        poly(a, xy(cam, q), WATER)
    n, o, m, s = xy(cam, new), xy(cam, old), xy(cam, mid), xy(cam, stations("sh-ueno")["上野"])
    put(a, xy(cam, (139.7690, 35.7190))[0], xy(cam, (139.7690, 35.7190))[1], "上野公園", 96, WHITE, 1, "r")
    if j == 0:
        line(a, n, CORAL, 30)
        run(a, n, u, WHITE)
        pulse(a, s, u, WHITE, 60)
        top(a, "なぜ公園の下でない？", 150)
    elif j == 1:
        line(a, o, GREY, 20, 1, DASH, False)
        line(a, n, CORAL, 32, 0.05 + 0.95 * seg(u, 0.05, 0.6))
        if u > 0.6:
            run(a, n, (u - 0.6) / 0.4, WHITE)
        pulse(a, s, u, WHITE, 60)
        top(a, "駅の下へ変えた", 160, CORAL, seg(u, 0.3, 0.45))
    else:
        line(a, o, WHITE, 28, 0.05 + 0.95 * seg(u, 0.05, 0.6), DASH, False)
        if u > 0.6:
            run(a, o, (u - 0.6) / 0.4, CORAL, 0.1, 16)
        top(a, "1971年の計画", 165)
    pin(a, s, "上野駅", 70, 10, 115, WHITE if j < 2 else GREY, 1, 28)
    if j:
        note(a, "点線は計画の模式図。位置は目安", 60, 1046)
    return a


def ueno(j, u):
    if j < 3:
        return ueno_map(u, j)
    a = blank()
    if j == 3:  # 公園の断面。真下の点線から、右の駅の下へ
        box(a, 0, 600, 1080, 1080, mix(BROWN, BG, 0.45))
        box(a, 0, 590, 660, 625, GREEN)
        box(a, 660, 590, 1080, 625, GREY)
        for x0, s in ((90, 1.3), (230, 1.6), (520, 1.5)):
            tree(a, x0, 592, s)
        building(a, 850, 592, 230, 190, HIGH)
        person(a, 380, 592, 1.5, WHITE)
        put(a, 330, 690, "上野公園", 88, WHITE)
        put(a, 850, 690, "上野駅", 88, WHITE)
        ring(a, 330, 850, 82, HIGH, 14)
        cross(a, 330, 850, 80, CORAL, seg(u, 0.12, 0.27), 26)
        arrow(a, (450, 850), (720, 850), WHITE, 24, seg(u, 0.45, 0.65))
        k = seg(u, 0.6, 0.75)
        if k > 0:
            dot(a, 850, 850, 82 * k, CORAL, 0)
            pulse(a, (850, 850), u, WHITE, 88)
        for i in range(3):  # 反発の声
            t = (u * 3 + i / 3) % 1
            ring(a, 380, 415, 40 + 75 * t, mix(CORAL, BG, t), 10)
        top(a, "都知事も反発", 170, CORAL, seg(u, 0.05, 0.2))
    elif j == 4:  # 駅の地下
        box(a, 0, 470, 1080, 1080, mix(BROWN, BG, 0.45))
        box(a, 0, 462, 1080, 480, GREY)
        building(a, 300, 462, 420, 170, HIGH)
        for x0 in (610, 760, 900):
            building(a, x0, 462, 120, 130 + 40 * (x0 == 760), GREY)
        for i in range(3):  # 地下 1 階から 3 階
            y = 500 + 95 * i
            q = seg(u, 0.08 + 0.1 * i, 0.18 + 0.1 * i)
            if q > 0:
                box(a, 90, y, 90 + 340 * q, y + 78, HIGH)
                box(a, 100, y + 10, 90 + 340 * q - 10, y + 68, BG)
        tunnel(a, 900, h=95)
        box(a, 60, 958, 930, 982, GREY)
        f = seg(u, 0.35, 0.85)
        x = 1250 - 760 * f
        for d in (-190, 0, 190):
            coach(a, (x + d, 950), (x + d + 10, 950), 1.05, CORAL)
        put(a, 715, 640, "地下4階", 122, WHITE, seg(u, 0.35, 0.5))
        pulse(a, (490, 900), u, WHITE, 118) if f >= 1 else None
        top(a, "ホームは地下へ", 160, CORAL, seg(u, 0.1, 0.25))
    else:
        box(a, 0, 600, 1080, 1080, mix(BROWN, BG, 0.45))
        box(a, 0, 590, 1080, 625, GREEN)
        for x0, s in ((110, 1.5), (860, 1.7)):
            tree(a, x0, 592, s)
        person(a, 300, 592, 1.2, MINT)
        person(a, 690, 592, 1.2, WHITE)
        tunnel(a, 900, h=80)
        x = -150 + 1400 * ((u * 1.3) % 1)
        coach(a, (x, 948), (x + 10, 948), 1.0, CORAL)
        ask(a, 490, 440, 280, WHITE, 1, u)
        top(a, "公園の下には？", 165)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 埼玉の高架と埼京線
def viaduct(a, y=560, base=900, x1=1080, color=HIGH, legs=True):
    if legs:
        for x0 in range(70, int(x1), 190):
            box(a, x0 - 18, y, x0 + 18, base, GREY)
    box(a, 0, y, x1, y + 34, color)


def saikyo_map(u, j):
    p, q = rail("sh-ueno"), rail("sh-saikyo")
    i = int(np.argmin(np.hypot(*(p - q[0]).T)))
    e = int(np.argmin(np.hypot(*(p - q[-1]).T)))
    cam = drift(fit(139.615, 35.777, 139.735, 35.908, (60, 290, 900, 990)), u, 0.04)
    a = ground("sh-saikyo", cam)
    whole = xy(cam, p)
    m = whole[i : e + 1] if i < e else whole[e : i + 1][::-1]
    side = beside(m, -30)  # 隣の埼京線。見やすいように離して描く
    line(a, whole, HIGH, 12)
    if j == 0:
        line(a, m, CORAL, 24)
        line(a, side, MINT, 24)
        run(a, m, u, WHITE)
        run(a, side, 0.75 * u, WHITE)
        top(a, "なぜ隣どうし？", 165)
        put(a, 930, 560, "新幹線", 110, CORAL, 1, "r")
        put(a, 60, 700, "埼京線", 110, MINT, 1, "l")
    elif j == 2:
        r_ = [c for c in p if c[1] > 35.8045 and c[1] < 35.9060]  # 荒川の北
        g = xy(cam, r_)
        g = cut(g, 0, 11 / 12.6)
        line(a, g, WHITE, 32, 0.05 + 0.95 * seg(u, 0.05, 0.5), DASH, False)
        if u > 0.5:
            run(a, g, ((u - 0.5) * 2) % 1, CORAL, 0.14, 16)
        put(a, 930, 560, "地下", 150, WHITE, seg(u, 0.35, 0.5), "r")
        number(a, u, 11, "km", 130, 200, CORAL, pre="約", start=0.05, end=0.45)
        note(a, "トンネルの位置は目安", 60, 1046)
    else:
        line(a, m, CORAL, 24)
        line(a, side, MINT, 26, 0.05 + 0.95 * seg(u, 0.4, 0.8))
        if u > 0.8:
            run(a, side, (u - 0.8) / 0.2, WHITE)
        run(a, m, (u * 1.4) % 1, WHITE)
        put(a, 930, 560, "新幹線", 110, CORAL, 1, "r")
        put(a, 60, 700, "通勤の線", 105, MINT, seg(u, 0.45, 0.6), "l")
        top(a, "約18km 並ぶ", 165, MINT, seg(u, 0.6, 0.75))
    pin(a, m[0], "赤羽", 75, 10, 110, WHITE, 1, 26)
    pin(a, m[-1], "大宮", 75, 10, 110, WHITE, 1, 26)
    if j in (0, 4):
        note(a, "2本の間は広げて描いた", 60, 1046)
    return a


def saikyo(j, u):
    if j in (0, 2, 4):
        return saikyo_map(u, j)
    a = blank()
    if j == 1:  # 正面から見た断面。地下をやめて、高架を 2 つ並べる
        box(a, 0, 800, 1080, 1080, mix(BROWN, BG, 0.45))
        ring(a, 490, 935, 92, HIGH, 14)
        dot(a, 490, 935, 84, BG, 0)
        cross(a, 490, 935, 80, CORAL, seg(u, 0.1, 0.22), 26)
        for i, (x, c, name, t0) in enumerate(((290, CORAL, "新幹線", 0.22), (690, MINT, "通勤の線", 0.6))):
            k = seg(u, t0, t0 + 0.18)
            if k > 0:
                y = 800 - 190 * k
                box(a, x - 40, y, x + 40, 800, GREY)
                box(a, x - 170, y - 34, x + 170, y, HIGH)
                g = 0.55 + 0.45 * seg(u, t0 + 0.05, 1)  # 近づいて来る電車
                b = y - 40
                box(a, x - 105 * g, b - 210 * g, x + 105 * g, b, c)
                box(a, x - 80 * g, b - 180 * g, x + 80 * g, b - 100 * g, BG)
                for d in (-65, 65):
                    dot(a, x + d * g, b - 45 * g, 17 * g, WHITE, 0)
                put(a, x, 300, name, 90, c, seg(k, 0.4, 1))
        top(a, "地下から高架へ", 160, CORAL, seg(u, 0.22, 0.35))
    elif j == 3:
        d = 110 * seg(u, 0.05, 0.75)  # 沈む地面
        x = np.linspace(0, 1080, 90)
        y = 520 + d * np.exp(-(((x - 500) / 300) ** 2))
        line(a, [(0, 520), (1080, 520)], GREY, 12, 1, DASH, False)
        poly(a, np.vstack([np.stack([x, y], 1), [(1080, 1080), (0, 1080)]]), mix(BROWN, BG, 0.35))
        for x0 in (160, 380, 620, 840):
            house(a, x0, 520 + d * math.exp(-(((x0 - 500) / 300) ** 2)) + 6, 1.05, HIGH)
        way = np.stack([x, y + 320], 1)
        line(a, way, HIGH, 130, halo=False)
        line(a, way, BG, 102, halo=False)
        for x0 in (250, 750):
            w = 14 * math.sin(u * 30)
            arrow(a, (x0, 650 + w), (x0, 745 + w), CORAL, 18, seg(u, 0.2, 0.5))
        cross(a, 500, 830 + d * 0.8, 85, CORAL, seg(u, 0.6, 0.75), 28)
        top(a, "地盤が沈む", 180, CORAL, seg(u, 0.1, 0.25))
    elif j == 5:
        box(a, 0, 880, 1080, 930, GREY)
        x = -500 + 850 * seg(u, 0, 0.35)
        for d in (0, 330, 660):  # 満員の電車
            box(a, x + d, 480, x + d + 315, 850, HIGH)
            box(a, x + d + 20, 530, x + d + 295, 700, BG)
            for i in range(6):
                dot(a, x + d + 48 + 44 * i, 625 + 12 * (i % 2) + 4 * math.sin(u * 40 + i), 25, ICE, 0)
                box(a, x + d + 26 + 44 * i, 655, x + d + 70 + 44 * i, 700, ICE)
        for i in range(10):  # ホームの人が増える
            if u > 0.25 + 0.05 * i:
                person(a, 80 + 92 * i, 995 - 5 * abs(math.sin(u * 20 + i)), 1.0, MINT if i % 2 else WHITE)
        put(a, 490, 380, "東北線と高崎線", 105, WHITE)
        top(a, "通勤も限界", 180, CORAL, seg(u, 0.3, 0.45))
        note(a, SKETCH, 930, 1046, "r")
        return a
    else:
        box(a, 0, 900, 1080, 1080, mix(GREEN, BG, 0.35))
        viaduct(a, 620, 900)
        f = (u * 1.2) % 1
        coach(a, (-100 + 1280 * f, 614), (-90 + 1280 * f, 614), 1.4, CORAL)
        car(a, 1150 - 1300 * ((u * 1.1 + 0.3) % 1), 1000, 1.0, MINT)
        for x0 in (165, 735):
            house(a, x0, 902, 0.9)
        ask(a, 490, 380, 240, WHITE, 1, u)
        top(a, "隣には何が？", 170)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 青森駅
def aomori_map(u, j):
    st = stations("sh-ou")
    new = np.vstack([rail("sh-aomori"), rail("sh-hokkaido")])
    if j == 3:
        cam = drift(fit(140.42, 40.70, 141.18, 41.20, (60, 300, 930, 1000)), u, 0.03)
        a = ground("sh-aomori-wide", cam)
        n, s = xy(cam, new), xy(cam, st["新青森"])
        n = n[(n[:, 1] > 200) & (n[:, 0] > -60) & (n[:, 0] < 1200)]
        line(a, n, CORAL, 28, 0.05 + 0.95 * seg(u, 0.02, 0.5))
        if u > 0.5:
            coach(a, *along(n, (u - 0.5) / 0.5), 0.8, WHITE)
        b = xy(cam, st["青森"])
        pin(a, s, "石江", -45, 45, 115, CORAL, 1, 28)
        pin(a, b, "青森駅", 40, -30, 100, WHITE, 1, 22)
        put(a, 330, 330, "北海道へ", 100, WHITE, seg(u, 0.35, 0.5), "l")
        top(a, "速いまま北海道へ", 150, CORAL, seg(u, 0.15, 0.3))
        return a
    if j == 0:
        cam = drift(fit(140.672, 40.795, 140.765, 40.862, (60, 280, 930, 1000)), u, 0.04)
    else:
        cam = drift(fit(140.700, 40.803, 140.765, 40.846, (60, 280, 930, 1000)), u, 0.04)
    a = ground("sh-aomori", cam)
    n, s, b = xy(cam, new), xy(cam, st["新青森"]), xy(cam, st["青森"])
    ways = [xy(cam, rail("sh-ou")), xy(cam, rail("sh-tsugaru"))[::-1], xy(cam, rail("sh-aoimori"))]
    if j == 0:
        for w in ways:
            line(a, w, HIGH, 14)
        line(a, n, CORAL, 30)
        v = n[(n[:, 0] > -40) & (n[:, 0] < 1120) & (n[:, 1] > -40) & (n[:, 1] < 1120)]
        run(a, v, u, WHITE)
        pulse(a, b, u, WHITE, 64)
        pin(a, s, "新青森駅", 40, 90, 105, CORAL, 1, 28)
        pin(a, b, "青森駅", 0, -115, 120, WHITE, 1, 28)
        top(a, "なぜ入らない？", 170)
        return a
    line(a, n, GREY, 12)
    for w in ways:
        line(a, w, HIGH, 10)
    for i, w in enumerate(ways):
        v = w[(w[:, 0] > -150) & (w[:, 0] < 1230) & (w[:, 1] < 1230)]
        c = (MINT, ICE, WHITE)[i]
        q = seg(u, 0.03 + 0.12 * i, 0.4 + 0.12 * i)
        if q > 0:
            line(a, v, c, 22, max(q, 0.03))
        if u > 0.66:
            run(a, v, ((u - 0.66) * 3) % 1, CORAL, 0.08)
    k = seg(u, 0.5, 0.62)
    if k > 0:  # 線路の終わり
        line(a, [b + (-75 * k, -34), b + (75 * k, -34)], CORAL, 26)
    pin(a, b, "青森駅", 75, 45, 115, WHITE, 1, 26)
    put(a, 700, 350, "海", 150, ICE)
    top(a, "行き止まり", 180, CORAL, seg(u, 0.5, 0.62))
    return a


STUB_IN = smooth([(1080, 960), (760, 960), (500, 760), (500, 420)])  # 模式図。上が海、右下が東京、左下が北海道へ
STUB_OUT = smooth([(500, 420), (500, 760), (240, 960), (-40, 960)])


def stub_train(a, p, q, s=1.0, front=1):
    """線の上の電車。front が 1 なら q の側が先頭 (赤)。"""
    d = np.subtract(q, p) / max(1e-6, np.hypot(*np.subtract(q, p)))
    n = np.array([-d[1], d[0]])
    f = lambda x, y: np.asarray(p, float) + d * x * s * front + n * y * s  # noqa: E731
    poly(a, [f(-120, -32), f(70, -32), f(125, 0), f(70, 32), f(-120, 32)], WHITE)
    poly(a, [f(50, -32), f(70, -32), f(125, 0), f(70, 32), f(50, 32)], CORAL)


def aomori(j, u):
    if j in (0, 2, 3):
        return aomori_map(u, j)
    a = blank()
    if j == 1:
        waves(a, 260, u, WATER, 10, 340)
        box(a, 0, 330, 1080, 1080, mix(GREEN, BG, 0.4))
        line(a, STUB_IN, HIGH, 26, halo=False)
        line(a, STUB_OUT, HIGH, 26, halo=False)
        line(a, [(420, 385), (580, 385)], CORAL, 26)
        put(a, 620, 520, "青森駅", 115, WHITE, 1, "l")
        put(a, 930, 760, "東京から", 84, WHITE, 1, "r")
        put(a, 40, 740, "北海道へ", 84, WHITE, 1, "l")
        put(a, 170, 292, "海", 84, WHITE)
        if u < 0.5:
            stub_train(a, *along(STUB_IN, 0.05 + 0.73 * seg(u, 0, 0.42)), 1.0)
        else:
            stub_train(a, *along(STUB_OUT, 0.21 + 0.70 * seg(u, 0.55, 1)), 1.0)
        if 0.38 < u < 0.6:
            pulse(a, cut(STUB_IN, 0, 0.79)[-1], u * 2, CORAL, 96)
        top(a, "向きを変える", 170, CORAL, seg(u, 0.38, 0.5))
    elif j == 4:
        y, x0, x1 = 660, 170, 800
        line(a, [(60, y), (930, y)], GREY, 12, halo=False)
        q = seg(u, 0.15, 0.7)
        line(a, [(x0, y), (x0 + (x1 - x0) * max(q, 0.01), y)], CORAL, 26, halo=False)
        for i in range(7):
            dot(a, x0 + (x1 - x0) * i / 6, y, 16, CORAL if q >= i / 6 else GREY)
        put(a, x0, y + 110, "1974年", 105, WHITE)
        put(a, x1, y + 110, "1980年", 105, CORAL, seg(q, 0.85, 1))
        put(a, x0, y + 225, "国鉄が打診", 74, WHITE)
        put(a, x1, y + 225, "石江に決定", 74, CORAL, seg(q, 0.85, 1))
        on = int(u * 8) % 2
        put(a, 230, 420, "青森駅", 120, WHITE if on == 0 and q < 1 else GREY)
        put(a, 740, 420, "石江", 130, WHITE if on == 1 and q < 1 else CORAL if q >= 1 else GREY)
        put(a, 520, 420, "か", 84, WHITE)
        run(a, [(x0, y), (x1, y)], (u * 1.5) % 1, WHITE)
        top(a, "約6年の議論", 175, WHITE)
        return a
    else:
        box(a, 0, 230, 1080, 1080, mix(GREY, BG, 0.8))
        for i, c in enumerate((CORAL, MINT, WHITE)):
            y = 640 + 150 * i
            line(a, [(0, y), (800, y)], HIGH, 18, halo=False)
            box(a, 800, y - 60, 830, y + 14, CORAL)
            f = abs(1 - (u * 1.4 + 0.33 * i) % 1 * 2)
            coach(a, (60 + 620 * (1 - f), y - 8), (70 + 620 * (1 - f), y - 8), 1.1, c)
        ask(a, 490, 400, 260, WHITE, 1, u)
        top(a, "行き止まりの駅は？", 150)
    note(a, SKETCH, 60, 1046)
    return a
