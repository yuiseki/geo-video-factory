"""上野と東京の間、横浜駅、横須賀線を「なぜ？」で問うショート 3 本。根拠は projects/_ideas/rail-yamanote/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from line_shapes import C_MAP, S_RAIL, coach
from why_shapes import rail, stations, top

C_BOTH = "国土数値情報、地理院の標高を加工"
C_ASAHI = "朝日新聞"
C_SANKEI = "産経新聞"
C_MONEY = "マネーポストWEB"
C_THINK = "新宿歴史コラム"
C_HAMA = "横浜都市発展記念館"
C_YURIN = "有隣堂『有鄰』"
C_NORI = "乗りものニュース（2023年）"
C_MAPPLE = "昭文社 まっぷるウェブ（2021年）"

WORKS = {
    "ueno-tokyo": dict(
        title="上野と東京の間の線路は、なぜなかなかつながらなかった？",
        sub="東京都 ｜ 山手線 上野と東京の間",
        head="なぜ切れていた？",
        lines=[
            ("上野と東京の間の線路は、なぜ、なかなかつながらなかった？", "上野と東京の間は|なぜ切れていた？", C_MAP),
            ("家が建てこんだ街の中で、線路の土地を買うのが、難しかったからです。", "家が建てこんだ街|土地を買うのが難しい", f"{C_ASAHI} ／ {C_SANKEI} ／ 模式図"),
            ("そこで先に、街の西側を回って、あかばねと品川をつなぐ線路ができました。", "先に西側を回る|線路ができた", f"{C_ASAHI} ／ {C_BOTH}"),
            ("1914年に東京駅が開業しても、上野との間は、切れたままでした。", "東京駅ができても|上野とは切れたまま", f"{C_SANKEI} ／ {C_BOTH}"),
            ("1925年、高架の線路で、ようやくつながります。上野駅ができて、42年後でした。", "高架でつながった|上野駅から42年後", f"{C_MONEY} ／ {C_SANKEI} ／ {C_BOTH}"),
            ("山手線の輪の、最後のすき間は、家が建てこんだ、街の中の区間でした。", "輪の最後のすき間は|街の中の区間", f"{C_MONEY} ／ {C_THINK} ／ {C_BOTH}"),
        ],
        basis=["1. 上野と東京", "1. 上野と東京 (朝日「すでに市街地で、土地の買収が難しく」、産経「用地買収は容易ではない」)", "1. 上野と東京 (朝日「1885年、山手線の原形となる「品川線」が品川―赤羽間で開業した」)",
               "1. 上野と東京 (産経「開業は着工から６年９カ月の大正３（１９１４）年」、つながったのは 1925 年)", "1. 上野と東京 (マネーポスト「用地買収問題を高架化で解決し、ついに1925年（大正14年）11月」。上野駅は産経の明治 16 年、1883 年。引き算で 42 年)",
               "1. 上野と東京 (マネーポスト「最後まで残った人口密集地の新橋～上野間」)。答えの念押し"],
        note="急ぐ必要が薄れたという説は、産経の談話 1 つだけなので言わない。反対運動が理由とも言わない。産経は東京駅の遅れに財政難と日露戦争も挙げている (概要欄に書いた)。線はどの年もいまの線路の形。",
        description=f"""上野駅は1883年に、東京駅は1914年に開業しました。けれども、2つの駅の間の線路がつながり、山手線が輪になったのは、1925年11月のことです。

上野と新橋の間は、江戸時代から家が建てこんだ市街地で、線路の土地を買うのが難しい場所でした。そこで先に、街の西側を回って品川と赤羽をつなぐ線路が、1885年に開業しました。東京駅の開業が遅れた理由には、国の財政難や日露戦争も挙げられています。

地図の線路は、国土数値情報のいまの線路の形で描いた概算です。昔の線路の細かい位置とは違うところがあります。家の並ぶ図は模式図です。

出典・素材
朝日新聞「山手線、丸くなって100年」（2025年） https://asahi.com/articles/ASTBK0QL3TBKUTIL02XM.html
産経新聞「変わる東京駅 上」（2022年） https://sankei.com/article/20221013-5F3DHC7T2BP2RDAS4WVWFKYEEE
マネーポストWEB（2025年） https://moneypost.jp/1348525/0
新宿歴史コラム vol.2（2020年） https://thinkshinjuku.com/column/327/
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "yokohama": dict(
        title="今の横浜駅は、なぜ昔の横浜の街から離れている？",
        sub="神奈川県横浜市 ｜ 東海道線 横浜駅",
        head="なぜ街から離れた？",
        lines=[
            ("いまの横浜駅は、なぜ、昔の横浜の街から離れている？", "横浜駅はなぜ|昔の街から遠い？", C_MAP),
            ("曲がっていた東海道線を、まっすぐに直し、その上に駅を置いたからです。", "東海道線を直線に|その上に駅を置いた", f"{C_HAMA} ／ {C_BOTH}"),
            ("はじめの横浜駅は、いまの桜木町駅。昔の街の手前でした。", "はじめの横浜駅は|いまの桜木町駅", f"{C_HAMA} ／ {C_BOTH}"),
            ("1915年、2代目の駅は、たかしまちょう。東海道線は、駅へ寄って、曲がります。", "2代目は高島町|線路が大きく曲がる", f"{C_HAMA}、{C_YURIN} ／ {C_BOTH}"),
            ("関東大震災のあと、街を造り直すとき、国は線路を、まっすぐに直します。", "街を造り直すとき|線路をまっすぐに", f"{C_HAMA}、{C_YURIN} ／ {C_BOTH}"),
            ("3代目の横浜駅は、さくらぎちょうへ行く線との、分かれ目にできました。", "3代目の横浜駅は|線路の分かれ目に", f"{C_HAMA} ／ {C_BOTH}"),
            ("あなたの近くに、引っ越した駅は、ありますか？", "引っ越した駅は|近くにある？", "模式図"),
        ],
        basis=["2. 横浜駅", "2. 横浜駅 (ハマ発「線路が迂回しているのを再び直線化」「新しい横浜駅はこの両線の分岐点に置く」)", "2. 横浜駅 (ハマ発「当時の横浜駅は、現在と異なり、いまの桜木町駅であった」「横浜のまちに突き当たる位置で、開港場の周縁部」)",
               "2. 横浜駅 (ハマ発「１９１５（大正４）年」「市街地寄りへ迂回するルートに移し、高島町に新しく２代目の横浜駅」、有鄰「高島町に寄るために非常に湾曲」)", "2. 横浜駅 (ハマ発「鉄道省は東海道本線のルートの改良を再度はかる」、有鄰「これを直線にしてしまったほうが」)",
               "2. 横浜駅 (ハマ発「新しい横浜駅はこの両線の分岐点に置く」「１９２８（昭和３）年開業の３代目」)", "見た人への問い"],
        note="関東大震災は街の造り直しのきっかけとして 1 回だけ言う。2 つの資料は、同じ館の研究員が関わるので元が近いおそれがある。2 代目の駅へ寄る線は模式図。",
        description=f"""いまの横浜駅は、3代目の駅です。1872年にできたはじめの横浜駅は、いまの桜木町駅の場所で、港の街のすぐ手前にありました。1915年に、2代目の駅が高島町にできました。

2代目の駅へ寄るため、東海道線は大きく曲がっていました。関東大震災のあと、街を造り直すときに、国はこの線をまっすぐに直すことにしました。桜木町へ行く線も残し、2つの線の分かれ目に、1928年、3代目の横浜駅ができました。

地図の線路は、国土数値情報のいまの線路の形で描いた概算です。2代目の駅へ寄る線は、高島町の位置をもとに描いた模式図で、線の位置は目安です。「昔の街」の印は、関内のあたりに置いた目安です。いまの横浜駅から桜木町駅までは、地図の上の直線で約1.9kmです。

出典・素材
横浜都市発展記念館「ハマ発 NEWS LETTER」第7号（2006年） https://tohatsu.yokohama-history.org/hama_hatsu/haman7/2
有隣堂『有鄰』434号 座談会「横浜駅物語」 https://www.yurindo.co.jp/read/yurin/back/yurin_434/434_2.html
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "yokosuka-kosugi": dict(
        title="横須賀線は、なぜ品川から武蔵小杉へ遠回りする？",
        sub="東京都・神奈川県 ｜ 横須賀線",
        head="なぜ遠回りする？",
        lines=[
            ("横須賀線は、なぜ、品川から武蔵小杉へ、遠回りする？", "横須賀線はなぜ|武蔵小杉へ遠回り？", C_MAP),
            ("東海道線がいっぱいになり、横須賀線を、貨物列車の線路へ移したからです。", "東海道線が満杯に|貨物の線路へ移した", f"{C_NORI} ／ 模式図"),
            ("1980年までは、横須賀線も、川崎駅を通る、東海道線の線路を走っていました。", "1980年までは|川崎を通っていた", f"{C_NORI} ／ {C_BOTH}"),
            ("貨物の線路は、内陸を回るので、品川から横浜までが、約3キロ長くなります。", "貨物の線路は内陸|約3km長い", f"{C_NORI} ／ {C_BOTH}"),
            ("武蔵小杉に、横須賀線の駅ができたのは、線路を移してから、およそ30年後です。", "武蔵小杉の駅は|約30年後にできた", f"{C_MAPPLE} ／ {C_BOTH}"),
            ("あなたがよく乗る電車にも、遠回りする所が、ありますか？", "あなたの乗る電車も|遠回りしている？", "模式図"),
        ],
        basis=["3. 横須賀線", "3. 横須賀線 (乗りものニュース「東海道線のキャパオーバーを解消すべく、1980年10月のダイヤ改正で横須賀線の列車を貨物線へ迂回させる」)", "3. 横須賀線 (乗りものニュース「1980（昭和55）年10月まで横須賀線は、東京～大船間で東海道線の線路を走行」「川崎駅にも停車していた」)",
               "3. 横須賀線 (乗りものニュース「距離も約3km横須賀線の方が長い」。線の形から 22.1 km と 24.9 km)", "3. 横須賀線 (まっぷる「2010（平成22）年３月には武蔵小杉駅も開業」、1980 年から 29 年 5 か月)", "見た人への問い"],
        note="武蔵小杉の客のために回ったとは言わない。貨物の線路が内陸を通る理由は 2 つ (操車場、沿線の土地が買えない) あり、概要欄にだけ書く。",
        description=f"""品川駅と横浜駅の間で、東海道線は川崎駅を通り、横須賀線は武蔵小杉駅のほうへ遠回りします。

1980年10月までは、横須賀線も東海道線と同じ線路を走り、川崎駅に止まっていました。東海道線の列車を増やす余裕がなくなったため、横須賀線を、品鶴線という貨物列車のための線路へ移しました。武蔵小杉駅に横須賀線のホームができたのは、2010年3月です。

品鶴線が内陸を通る理由には、新鶴見操車場という大きな貨物の施設を造ったことと、東海道線の沿線で土地を買うのが難しかったことが挙げられています。

品川駅から横浜駅までは、線の形から測ると、東海道線が約22.1km、横須賀線が約24.9kmです。線の形から測った値で、営業キロとは違います。満員の線路の図は模式図です。

出典・素材
乗りものニュース（2023年） https://trafficnews.jp/post/129645
乗りものニュース（2025年） https://trafficnews.jp/post/547217
昭文社 まっぷるウェブ（2021年） https://articles.mapple.net/bk/495/?pg=2
おとなの週末Web（2026年） https://otonano-shumatsu.com/articles/532544/2
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
}

relief("ry-tokyo-wide", 139.50, 35.50, 139.98, 35.90, high=200)
relief("ry-yokohama", 139.575, 35.425, 139.675, 35.505, high=250)
relief("ry-kosugi-wide", 139.44, 35.38, 139.94, 35.74, high=300)
CLOSE = (139.655, 35.605, 139.825, 35.785)


def band(a):
    """見出しの後ろを暗くして、線路と字が混ざらないようにする。"""
    box(a, 0, 0, 1080, 205, BG)


def head(a, *w):
    band(a)
    top(a, *w)


# ---- 上野と東京
def tokyo_map(u, j):
    near = (139.725, 35.660, 139.815, 35.732)
    if j == 0:
        cam = drift(fit(*near, (60, 260, 940, 1010)), u, 0.05)
    elif j == 4:
        cam = move(fit(*CLOSE, (60, 240, 940, 1030)), fit(*near, (60, 260, 940, 1010)), seg(u, 0.0, 0.3))
        cam = drift(cam, u, 0.03)
    elif j == 5:
        cam = drift(fit(139.690, 35.612, 139.800, 35.745, (60, 240, 940, 1010)), u, 0.04)
    else:
        cam = drift(fit(*CLOSE, (60, 240, 940, 1030)), u, 0.04)
    a = ground("ry-tokyo-wide", cam)
    north, west, tosh, south, gap = (xy(cam, rail(f"ry-{n}")) for n in ("north", "west", "toshima", "south", "gap"))
    tokyo, ueno = south[-1], north[0]
    ring_ = np.vstack([gap, north[: int(np.argmin(np.hypot(*(north - tosh[-1]).T))) + 1], tosh[::-1],
                       west[int(np.argmin(np.hypot(*(west - tosh[0]).T))):], south])  # 東京、上野、田端、池袋、新宿、品川、東京
    if j == 2:
        line(a, north, HIGH, 16)
        line(a, south[: int(np.argmin(np.hypot(*(south - xy(cam, stations("ry-south")["新橋"])).T))) + 1], HIGH, 16)
        line(a, west, CORAL, 30, 0.04 + 0.96 * seg(u, 0.1, 0.65))
        if u > 0.65:
            run(a, west, (u - 0.65) / 0.35, WHITE)
        pin(a, west[0], "赤羽", 120, 0, 105, WHITE, 1, 24)
        pin(a, west[-1], "品川", 120, 20, 105, WHITE, 1, 24)
        pin(a, ueno, "上野", 110, 0, 105, WHITE, 1, 24)
        head(a, "1885年 西回り", 150, CORAL, seg(u, 0.1, 0.25))
        note(a, "いまの線路の形", 60, 1046)
        return a
    if j == 5:
        line(a, ring_, HIGH, 22)
        line(a, gap, CORAL, 34)
        run(a, ring_, u, WHITE, 0.08, 18)
        pulse(a, gap[len(gap) // 2], u, CORAL, 90)
        head(a, "最後は街の中", 160, CORAL, seg(u, 0.35, 0.5))
    else:
        for p in (north, west, tosh, south):
            line(a, p, HIGH, 18)
        if j == 4:
            q = seg(u, 0.3, 0.7)
            line(a, gap, CORAL, 36, q)
            if u > 0.7:
                run(a, np.vstack([south, gap[1:], north[1:]]), 0.3 + 0.5 * (u - 0.7) / 0.3, WHITE, 0.06, 18)
            head(a, "1925年", 200, CORAL, seg(u, 0.1, 0.25))
        else:
            line(a, [tokyo, ueno], CORAL, 16, 1, DASH, False)
            if j == 0:
                f = abs(math.sin(u * 7))
                run(a, south, 0.55 + 0.45 * f, WHITE, 0.08, 18)
                run(a, north[::-1], 0.55 + 0.45 * f, WHITE, 0.08, 18)
                pulse(a, (tokyo + ueno) / 2, u, CORAL, 80)
                head(a, "なぜ切れていた？", 150)
            else:
                run(a, south, (u * 1.4) % 1, WHITE, 0.12, 18)
                pulse(a, (tokyo + ueno) / 2, u, CORAL, 74)
                head(a, "1914年 東京駅", 150, WHITE, seg(u, 0.03, 0.15))
    pin(a, tokyo, "東京", 110, 20, 110, WHITE, 1, 26)
    pin(a, ueno, "上野", 110, -10, 110, WHITE, 1, 26)
    note(a, "いまの線路の形", 60, 1046)
    return a


def ueno_tokyo(j, u):
    if j != 1:
        return tokyo_map(u, j)
    a = blank()  # 家が建てこんだ街に、両側から来た線路が入れない
    box(a, 0, 230, 1080, 1080, mix(GREY, BG, 0.75))
    k = seg(u, 0.0, 0.45)
    for r_ in range(4):
        for c in range(4):
            q = seg(k * 16, r_ * 4 + c - 5, r_ * 4 + c - 1)
            if q > 0:
                house(a, 342 + 118 * c, 480 + 165 * r_, 0.72 * q, HIGH, CORAL if (r_ + c) % 3 else BROWN)
    f = seg(u, 0.1, 0.45)
    line(a, [(0, 690), (230, 690)], MINT, 30, max(f, 0.05), halo=False)
    line(a, [(1080, 690), (820, 690)], MINT, 30, max(f, 0.05), halo=False)
    s = 16 * abs(math.sin(u * 16))
    dot(a, 230 * max(f, 0.05) - s, 690, 28, WHITE)
    dot(a, 1080 - 260 * max(f, 0.05) + s, 690, 28, WHITE)
    put(a, 60, 580, "東京", 84, WHITE, 1, "l")
    put(a, 960, 580, "上野", 84, WHITE, 1, "r")
    head(a, "土地を買いにくい", 150, CORAL, seg(u, 0.4, 0.55))
    note(a, SKETCH, 60, 1046)
    return a


# ---- 横浜駅。2 代目の駅へ寄る線は、高島町の位置だけをもとに描いた模式図
TAKASHIMA = (139.62316, 35.45929)
TOWN = (139.6390, 35.4450)  # 昔の街 (関内のあたり)


@lru_cache(1)
def yoko_lines():
    """まっすぐな線と、2 代目へ寄る線。点の数をそろえ、間を動かせるようにする。"""
    p = cut(rail("ry-yoko"), 0, 1)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    t = np.linspace(0, s[-1], 400)
    new = np.stack([np.interp(t, s, p[:, i]) for i in (0, 1)], 1)
    i0, i1 = (int(np.argmin(np.hypot(*(new - q).T))) for q in ((139.6250, 35.4690), (139.6085, 35.4530)))
    # 2 つのベジエ曲線を高島町でつなぐ
    d0, d1 = new[i0] - new[i0 - 6], new[i1 + 6] - new[i1]
    d0, d1 = d0 / np.hypot(*d0), d1 / np.hypot(*d1)
    mid, dm = np.array(TAKASHIMA), np.array([-0.35, -0.94])

    def bez(a_, b, c, d, n):
        w = np.linspace(0, 1, n)[:, None]
        return (1 - w) ** 3 * a_ + 3 * (1 - w) ** 2 * w * b + 3 * (1 - w) * w**2 * c + w**3 * d

    n = i1 - i0 + 1
    h = n // 2
    way = np.vstack([bez(new[i0], new[i0] + d0 * 0.0035, mid - dm * 0.0035, mid, h), bez(mid, mid + dm * 0.0045, new[i1] - d1 * 0.0060, new[i1], n - h + 1)[1:]])
    old = new.copy()
    old[i0 : i1 + 1] = way
    return new, old


def yoko_map(u, j):
    new, old = yoko_lines()
    cam = drift(fit(139.598, 35.440, 139.650, 35.480, (50, 220, 950, 940)), u, 0.04)
    a = ground("ry-yokohama", cam)
    n, o, g = xy(cam, new), xy(cam, old), xy(cam, rail("ry-negishi"))
    st = stations("ry-negishi")
    eki, saku, taka, town_ = xy(cam, st["横浜"]), xy(cam, st["桜木町"]), xy(cam, TAKASHIMA), xy(cam, TOWN)
    branch = g[: int(np.argmin(np.hypot(*(g - saku).T))) + 1]
    fork = int(np.argmin(np.hypot(*(n - eki).T)))
    say = None
    if j == 0:
        line(a, n, HIGH, 22)
        run(a, n, u, WHITE, 0.1, 18)
        line(a, [eki, town_], CORAL, 14, seg(u, 0.1, 0.5), DASH, False)
        head(a, "なぜ離れている？", 150)
    elif j == 1:
        k = seg(u, 0.1, 0.55)
        line(a, o, GREY, 14, 1, DASH, False)
        line(a, o + (n - o) * k, CORAL, 30)
        if u > 0.55:
            run(a, n, (u - 0.55) / 0.45, WHITE, 0.1, 18)
        head(a, "まっすぐに直した", 150, CORAL, seg(u, 0.25, 0.4))
        say = "昔の線は模式図、線の位置は目安"
    elif j == 2:
        way = np.vstack([n[: fork + 1], branch])
        line(a, way, MINT, 28, 0.05 + 0.95 * seg(u, 0.0, 0.45))
        if u > 0.45:
            run(a, way, (u - 0.45) / 0.55, WHITE, 0.1, 18)
        pulse(a, saku, u, MINT, 56)
        head(a, "初代は桜木町", 160, MINT, seg(u, 0.1, 0.25))
        say = "いまの線路の形"
    elif j == 3:
        line(a, o, CORAL, 30, 0.05 + 0.95 * seg(u, 0.05, 0.6))
        if u > 0.6:
            run(a, o, (u - 0.6) / 0.4, WHITE, 0.1, 18)
        pulse(a, taka, u, CORAL, 50)
        head(a, "1915年 高島町へ", 150, WHITE, seg(u, 0.05, 0.2))
        say = "曲がった線は模式図、位置は目安"
    elif j == 4:
        k = seg(u, 0.35, 0.75)
        line(a, o, GREY, 14, 1, DASH, False)
        line(a, o + (n - o) * k, CORAL, 30)
        run(a, o + (n - o) * k, (u * 1.5) % 1, WHITE, 0.1, 18)
        head(a, "線路をまっすぐに", 150, CORAL, seg(u, 0.35, 0.5))
        say = "昔の線は模式図、線の位置は目安"
    else:
        line(a, n, CORAL, 28)
        line(a, branch, MINT, 28, 0.05 + 0.95 * seg(u, 0.05, 0.45))
        f = (u * 1.6) % 1
        run(a, n, f, WHITE, 0.1, 18)
        pulse(a, eki, u, WHITE, 60)
        head(a, "1928年 3代目", 160, WHITE, seg(u, 0.1, 0.25))
        say = "いまの線路の形"
    if j in (0, 1, 5):
        pin(a, eki, "横浜駅", -95, -45, 105, WHITE, 1, 28)
    if j in (2, 5):
        pin(a, saku, "桜木町", -80, 20, 100, WHITE, 1, 26)
    if j in (3, 4):
        pin(a, taka, "高島町", 90, 0, 105, WHITE, 1, 28)
    if j in (0, 1, 2, 3, 4):
        ring(a, *town_, 48, ICE, 10)
        dot(a, *town_, 20, ICE)
        put(a, town_[0] - (70 if j != 2 else -20), town_[1] + (0 if j != 2 else 95), "昔の街", 100, ICE, 1, "r" if j != 2 else "m")
    if say:
        note(a, say, 60, 1046)
    return a


def yokohama(j, u):
    if j < 6:
        return yoko_map(u, j)
    a = blank()  # 見た人への問い。駅が町の中から線路のそばへ動く
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
    for i, (x, y) in enumerate([(130, 560), (300, 560), (470, 560), (215, 730), (385, 730)]):
        house(a, x, y, 0.85, HIGH, CORAL if i % 2 else BROWN)
    line(a, [(0, 940), (1080, 940)], HIGH, 24, halo=False)
    run(a, [(0, 940), (1080, 940)], (u * 1.4) % 1, WHITE, 0.15, 18)
    k = seg(u, 0.15, 0.7)
    x, y = 560 + 250 * k, 640 + 250 * k
    line(a, [(560, 600), (810, 850)], WHITE, 10, 1, DASH, False)
    box(a, x - 110, y - 100, x + 110, y, MINT)
    poly(a, [(x - 140, y - 98), (x + 140, y - 98), (x, y - 175)], WHITE)
    put(a, x, y - 50, "駅", 84, WHITE)
    head(a, "引っ越した駅は？", 150)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 横須賀線
def kosugi_map(u, j):
    cam = drift(fit(139.605, 35.455, 139.765, 35.640, (60, 240, 940, 1030)), u, 0.04)
    a = ground("ry-kosugi-wide", cam)
    t, h = xy(cam, rail("ry-tokaido")), xy(cam, rail("ry-hinkaku"))
    st = stations("ry-hinkaku")
    kawa, kosu = xy(cam, stations("ry-tokaido")["川崎"]), xy(cam, st["武蔵小杉"])
    if j == 0:
        line(a, t, GREY, 16)
        line(a, h, CORAL, 30)
        run(a, h, u, WHITE, 0.08, 18)
        head(a, "なぜ遠回り？", 170)
    elif j == 2:
        line(a, h, GREY, 12, 1, DASH, False)
        line(a, t, MINT, 30, 0.05 + 0.95 * seg(u, 0.05, 0.5))
        if u > 0.5:
            run(a, t, (u - 0.5) / 0.5, WHITE, 0.08, 18)
        head(a, "1980年まで", 175, MINT, seg(u, 0.05, 0.2))
    elif j == 3:
        line(a, t, MINT, 18)
        line(a, h, CORAL, 30, 0.05 + 0.95 * seg(u, 0.05, 0.6))
        if u > 0.6:
            run(a, h, (u - 0.6) / 0.4, WHITE, 0.08, 18)
        head(a, "約3km長い", 180, CORAL, seg(u, 0.45, 0.6))
    else:
        line(a, t, GREY, 14)
        line(a, h, CORAL, 28)
        run(a, h, (u * 1.3) % 1, WHITE, 0.08, 18)
        pulse(a, kosu, u, WHITE, 40 + 30 * seg(u, 0.1, 0.3))
        head(a, "2010年に駅", 175, WHITE, seg(u, 0.2, 0.35))
    pin(a, t[0], "品川", 90, 0, 105, WHITE, 1, 26)
    pin(a, t[-1], "横浜", 90, 25, 105, WHITE, 1, 26)
    if j in (0, 3, 4):
        pin(a, kosu, "武蔵小杉", -75, -75, 100, WHITE, 1, 26)
    if j in (0, 2, 3):
        pin(a, kawa, "川崎", 90, 15, 100, WHITE, 1, 26)
    return a


def yokosuka_kosugi(j, u):
    if j in (0, 2, 3, 4):
        return kosugi_map(u, j)
    a = blank()
    if j == 1:  # 混んだ線路から、貨物の線路へ
        box(a, 0, 230, 1080, 1080, mix(GREY, BG, 0.8))
        for y in (470, 860):
            box(a, 0, y, 1080, y + 16, HIGH)
        put(a, 60, 285, "東海道線", 92, MINT, 1, "l")
        put(a, 60, 675, "貨物の線路", 92, WHITE, 1, "l")
        k = seg(u, 0.35, 0.7)
        s = 40 * math.sin(u * 9)
        for i in range(5):
            x = 60 + 230 * i + s * 0.5
            if i % 2 == 0:
                coach(a, (x, 460), (x + 10, 460), 1.15, MINT)
            else:  # 横須賀線
                y = 460 + 390 * k
                x += 260 * max(0, u - 0.7)
                coach(a, (x, y), (x + 10, y), 1.15, CORAL)
        arrow(a, (720, 510), (720, 720), CORAL, 18, seg(u, 0.3, 0.45))
        put(a, 930, 960, "横須賀線", 92, CORAL, seg(u, 0.65, 0.78), "r")
        head(a, "いっぱいで移した", 150, WHITE, seg(u, 0.05, 0.2))
        note(a, SKETCH, 60, 1046)
        return a
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))  # 見た人への問い。近道と遠回り
    w = np.linspace(0, 1, 80)
    far = np.stack([110 + 830 * w, 860 - 480 * np.sin(np.pi * w) ** 1.3], 1)
    near = np.array([(110, 860), (940, 860)], float)
    line(a, near, HIGH, 18)
    line(a, far, CORAL, 28)
    run(a, near, min(u * 1.8, 1), WHITE, 0.12, 16)
    run(a, far, u, WHITE, 0.1, 18)
    for p in near:
        dot(a, *p, 34, WHITE)
    ask(a, 525, 660, 230, WHITE, 1, u)
    head(a, "遠回りする電車は？", 140)
    note(a, SKETCH, 60, 1046)
    return a
