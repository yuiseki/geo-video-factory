"""「なぜ、そこで曲がる？ 向きを変える？ ゆっくり走る？」の新幹線 3 本。根拠は projects/_ideas/route-curves/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from line_shapes import C_MAP, C_RAIL, S_RAIL, coach
from why_shapes import rail, stations, top

C_EXCITE = "乗りものニュース（2024年）"
C_NORI26 = "乗りものニュース（2026年）"
C_NORI23 = "乗りものニュース（2023年）"
C_MYNAVI = "マイナビニュース（2018年）"

WORKS = {
    "tokuyama": dict(
        title="山陽新幹線は、徳山駅の前後でなぜ急なカーブを曲がる？",
        sub="山口県周南市 ｜ 山陽新幹線 徳山駅",
        head="なぜ急カーブ？",
        lines=[
            ("山陽新幹線は、徳山駅の前後で、なぜ、急なカーブを曲がる？", "徳山駅の前後で|なぜ急カーブ？", C_MAP),
            ("街の中の徳山駅を通るように、道すじを引き直したからです。", "徳山駅を通るよう|道すじを引き直した", f"{C_EXCITE} ／ {C_MAP}"),
            ("はじめの計画では、新幹線は、市街地から離れた、新しい駅を通るはずでした。", "はじめの計画は|街から離れた新駅", f"{C_EXCITE} ／ 模式図"),
            ("ところが、市が大きく反発し、在来線の徳山駅に、新幹線の駅も造ることになります。", "市が大きく反発|徳山駅に造ることに", f"{C_EXCITE} ／ 模式図"),
            ("徳山駅へ向けて引き直した線は、カーブが、基準に収まりませんでした。", "引き直した線は|基準に収まらない", f"{C_EXCITE} ／ 模式図"),
            ("カーブの半径は、基準の4000メートルに対して、1600メートルです。", "基準は半径4000m|徳山は1600m", f"{C_EXCITE} ／ 模式図"),
            ("あなたの町の、いちばん近い新幹線の駅は、街の中と外の、どちらにありますか？", "近くの新幹線の駅|街の中？ 街の外？", "模式図"),
        ],
        basis=["1. 徳山", "1. 徳山 (乗りものニュース「山陽本線の徳山駅へ向けてルートを引き直すことになった」)", "1. 徳山 (乗りものニュース「市街地から離れた場所に設置した新駅を通る計画でした」)",
               "1. 徳山 (乗りものニュース「市は大きく反発し、最終的に山陽本線の徳山駅に新幹線の駅も建設することになった」)", "1. 徳山 (乗りものニュース「曲線の半径をこの基準にはどうしても収めることができず」)",
               "1. 徳山 (乗りものニュース「半径1600mという急曲線」、基準 4000 m)", "見た人への問い"],
        note="理由を書いた資料は乗りものニュースの 1 本だけ。通過の速度は資料で食い違うので言わない。はじめの計画の線の位置は資料に無く、模式図でだけ見せる。",
        description=f"""山陽新幹線は、山口県の徳山駅の前後で、新幹線としては急なカーブを曲がります。

乗りものニュースの記事によると、はじめの計画では、新幹線は徳山駅を通らず、市街地から離れた場所の新しい駅を通るはずでした。これに市が大きく反発し、在来線の徳山駅に新幹線の駅も造ることになりました。徳山駅へ向けて道すじを引き直したため、カーブの半径は、基準の4000mに収まらず、1600mになりました。

地図の線路は、国土数値情報の線から描いた概算です。はじめの計画の線、街、2つのカーブを比べた図は模式図で、実際の位置を表していません。

出典・素材
乗りものニュース（2024年、エキサイトニュース掲載） https://www.excite.co.jp/news/article/Trafficnews_135996/
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "omagari": dict(
        title="秋田新幹線「こまち」は、なぜ大曲駅で進む向きを変える？",
        sub="秋田県大仙市 ｜ 秋田新幹線 大曲駅",
        head="なぜ向きを変える？",
        lines=[
            ("秋田新幹線こまちは、なぜ、大曲駅で、進む向きを変える？", "こまちは大曲駅で|なぜ向きを変える？", C_MAP),
            ("盛岡から来る線路と、秋田へ行く線路が、駅の同じ側へ延びているからです。", "2本の線路が|駅の同じ側へ延びる", f"{C_NORI26} ／ 模式図"),
            ("地図で見ると、田沢湖線も、奥羽本線も、大曲駅から北へ延びています。", "田沢湖線も奥羽本線も|駅から北へ", C_MAP),
            ("そこで、こまちは、大曲駅で止まり、来たほうへ、逆向きに走り出します。", "大曲駅で止まり|逆向きに走り出す", f"{C_NORI26} ／ 模式図"),
            ("大曲から秋田までの、約30分は、座席が、後ろ向きになります。", "秋田までの約30分|座席は後ろ向き", f"{C_NORI26} ／ 模式図"),
            ("JR東日本によれば、新幹線が止まる駅で、向きを変えるのは、全国で大曲駅だけです。", "JR東日本によれば|全国で大曲駅だけ", f"{C_NORI26} ／ {C_PREF}"),
            ("あなたは、途中の駅で向きを変える電車に、乗ったことがありますか？", "向きを変える電車|乗ったことはある？", "模式図"),
        ],
        basis=["2. 大曲", "2. 大曲 (乗りものニュース「どちらも駅の同じ側へ延びています」)", "2. 大曲 (線の形から、駅の 1 km 先の方位は、田沢湖線が 351 度、奥羽本線の秋田方面が 321 度)",
               "2. 大曲 (乗りものニュース「大曲駅で進行方向を逆転させる必要がある」)", "2. 大曲 (乗りものニュース「大曲駅から秋田駅までの約30分間は、座席が進行方向と逆向き」)",
               "2. 大曲 (乗りものニュース「JR東日本によれば、大曲駅は新幹線停車駅として全国で唯一、スイッチバックを行う駅」)", "見た人への問い"],
        note="近道の線を造らなかった理由と、田沢湖線が開業した年は、裏付けが無いので言わない。座席が後ろ向きなのは、盛岡から秋田へ向かう列車の話。",
        description=f"""盛岡から秋田へ向かう秋田新幹線「こまち」は、秋田県の大曲駅で、進む向きを変えます。

盛岡から来る田沢湖線と、秋田へ向かう奥羽本線が、どちらも大曲駅の同じ側へ延びているためです。大曲駅から秋田駅までの約30分は、座席が進む向きと逆になります。JR東日本によれば、新幹線が止まる駅で、向きを変えるのは全国で大曲駅だけです。

地図の線路は、国土数値情報の線から描いた概算です。駅と座席の図は模式図で、線路やホームの数を省いています。

出典・素材
乗りものニュース（2026年） https://trafficnews.jp/post/717845
AERA DIGITAL（2020年） https://dot.asahi.com/articles/-/85722?page=3
{S_RAIL}
{S_PREF}
土地の高さ　{S_GSI}""",
    ),
    "omiya": dict(
        title="東北新幹線は、東京から大宮まで、なぜゆっくり走る？",
        sub="東京都と埼玉県 ｜ 東北新幹線",
        head="なぜゆっくり走る？",
        lines=[
            ("東北新幹線は、東京から大宮まで、なぜ、ゆっくり走る？", "東京から大宮まで|なぜゆっくり？", C_MAP),
            ("市街地を通るので、速度を抑えると、沿線の住民に約束したからです。", "沿線の住民と約束|速度を抑える", f"{C_MYNAVI} ／ 模式図"),
            ("線路を造るときの約束で、目的は、騒音を小さくすることでした。", "造るときの約束|騒音を抑えるため", f"{C_MYNAVI} ／ 模式図"),
            ("線路そのものも、大宮までの間、カーブを繰り返します。", "線路も大宮まで|カーブを繰り返す", f"{C_NORI23} ／ {C_MAP}"),
            ("大宮より南の最高速度は、長い間、時速110キロでした。", "大宮より南は長く|時速110km", f"{C_NORI23} ／ 模式図"),
            ("2020年に騒音対策の工事が終わり、埼玉県内は、時速130キロに上がりました。", "2020年に工事が完了|埼玉県内は時速130km", f"{C_NORI23} ／ {C_MYNAVI} ／ {C_MAP}"),
            ("あなたの町を通る電車は、速く走りますか？ゆっくり走りますか？", "あなたの町の電車は|速い？ ゆっくり？", "模式図"),
        ],
        basis=["3. 東京〜大宮", "3. 東京〜大宮 (マイナビ「市街地を通るため、計画当時から地元との間で速度、ひいては騒音を抑えることが約束され」)", "3. 東京〜大宮 (マイナビ「建設への同意を得たという経緯」)",
               "3. 東京〜大宮 (乗りものニュース「線路がクネクネとカーブを繰り返す」)", "3. 東京〜大宮 (乗りものニュース「長らく「最高速度110km/h」」)",
               "3. 東京〜大宮 (乗りものニュース「2020年に騒音対策工事が完了し、130km/hに引き上げ」、マイナビ「荒川橋梁以北の約12kmの区間」)", "見た人への問い"],
        note="約束の相手の都県は、資料で食い違うので言わない。「ずっと 110 km」「速度を上げられない」とも言わない。速度の上がった区間は、大宮駅から線路の長さで 12 km を塗った目安。",
        description=f"""東北新幹線は、東京駅から大宮駅まで、ほかの区間よりゆっくり走ります。

この区間は市街地を通るため、計画の当時から、速度と騒音を抑えることを地元と約束して、建設への同意を得ました。線路がカーブを繰り返すことも、理由に挙げられています。大宮より南の最高速度は、長い間、時速110kmでした。2020年に騒音対策の工事が終わり、埼玉県内の区間（荒川の橋より北の約12km）は、時速130kmに上がりました。

地図の線路は、国土数値情報の線から描いた概算です。色を変えた区間は、大宮駅から線の形で約12kmを測った目安で、営業キロとは違います。街と電車の図は模式図です。

出典・素材
マイナビニュース（2018年8月） https://news.mynavi.jp/article/20180817-872617/
乗りものニュース（2023年） https://trafficnews.jp/post/126350
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
}

relief("rc-tokuyama", 131.62, 33.93, 131.98, 34.20, high=700)
relief("rc-omagari-wide", 139.60, 38.90, 141.70, 40.40, high=1600)
relief("rc-omagari-near", 140.34, 39.41, 140.62, 39.60, high=500)
relief("rc-omiya", 139.30, 35.55, 140.10, 36.05, high=300)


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


# ---- 徳山駅
STRAIGHT = np.stack([np.linspace(0, 1080, 160), np.full(160, 400.0)], 1)  # はじめの計画 (模式図)
BENT = np.stack([np.linspace(0, 1080, 160), 400 + 350 * np.exp(-(((np.linspace(0, 1080, 160) - 500) / 190) ** 2))], 1)


def tokuyama_map(u, j):
    cam = drift(fit(131.735, 34.018, 131.870, 34.112, (60, 260, 930, 1000)), u, 0.04)
    a = ground("rc-tokuyama", cam)
    p, s = xy(cam, rail("rc-tokuyama")), xy(cam, stations("rc-tokuyama")["徳山"])
    p = p[(p[:, 0] > -60) & (p[:, 0] < 1140)]
    line(a, p, CORAL, 30, 1 if j == 0 else 0.05 + 0.95 * seg(u, 0.02, 0.55))
    if j == 0 or u > 0.55:
        run(a, p, u if j == 0 else (u - 0.55) / 0.45, WHITE)
    pulse(a, s, u, WHITE, 62)
    pin(a, s, "徳山駅", 105, 10, 120, WHITE, 1, 26)
    if j == 0:
        top(a, "なぜ急カーブ？", 170)
    else:
        top(a, "駅へ引き直した", 160, CORAL, seg(u, 0.3, 0.45))
    return a


def tokuyama_sketch(u, j):
    a = blank()
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
    for x0, y0, s in ((90, 330, 0.9), (960, 340, 0.9), (850, 300, 0.7), (190, 310, 0.7)):
        tree(a, x0, y0, s)
    for i, h in enumerate((90, 130, 170, 150, 190, 150, 110, 80)):  # 市街地
        building(a, 230 + 77 * i, 985, 62, h, HIGH)
    old = [(0, 750), (1080, 750)]
    line(a, old, GREY, 14, halo=False)
    at_, new = (500, 750), (500, 400)
    k = seg(u, 0.05, 0.6) if j == 4 else 0.0
    way = STRAIGHT * (1 - k) + BENT * k
    if j == 4:
        line(a, STRAIGHT, GREY, 14, 1, DASH, False)
        line(a, way, CORAL, 30)
        if u > 0.6:
            coach(a, *along(way, (u - 0.6) / 0.4), 0.9, WHITE)
    else:
        line(a, way, WHITE, 24, 0.05 + 0.95 * seg(u, 0.02, 0.45) if j == 2 else 1, DASH, False)
    if j == 2:
        if u > 0.45:
            coach(a, *along(way, (u - 0.45) / 0.55), 0.9, CORAL)
        pin(a, new, "新しい駅", 0, 95, 110, WHITE, seg(u, 0.25, 0.4), 34)
        top(a, "街から離れた駅", 155, WHITE)
        put(a, 500, 690, "徳山駅", 84, GREY)
        dot(a, *at_, 26, GREY)
    elif j == 3:
        dot(a, *new, 34, GREY)
        cross(a, *new, 95, CORAL, seg(u, 0.15, 0.3), 28)
        arrow(a, (760, 440), (590, 690), WHITE, 22, seg(u, 0.45, 0.65))
        put(a, 230, 660, "徳山駅", 120, WHITE)
        dot(a, *at_, 34, WHITE)
        pulse(a, at_, u, CORAL, 66)
        top(a, "市が大きく反発", 160, CORAL)
    else:
        dot(a, *at_, 34, WHITE)
        put(a, 690, 680, "徳山駅", 105, WHITE, 1, "l")
        top(a, "基準に収まらない", 150, CORAL, seg(u, 0.4, 0.55))
    note(a, "模式図。実際の位置ではない", 60, 1046)
    return a


def tokuyama(j, u):
    if j < 2:
        return tokuyama_map(u, j)
    if j < 5:
        return tokuyama_sketch(u, j)
    a = blank()
    if j == 5:
        top(a, "半径1600m", 190, CORAL, seg(u, 0.4, 0.55))
        s = 0.42  # 1 m あたりの px。2 つのカーブは同じ縮尺で、どちらも長さ 1.9 km
        for r_, c, q, name, at_ in ((4000, MINT, seg(u, 0.02, 0.35), "基準 4000m", (600, 930)), (1600, CORAL, seg(u, 0.35, 0.7), "徳山 1600m", (90, 400))):
            t = np.linspace(0, 1900 / r_, 80)
            arc_ = np.stack([90 + r_ * s * np.sin(t), 830 - r_ * s * (1 - np.cos(t))], 1)
            line(a, arc_, c, 28, max(q, 0.02))
            put(a, *at_, name, 100, c, seg(q, 0.2, 0.5), "m" if r_ == 4000 else "l")
            if q >= 1:
                run(a, arc_, (u * 2.2) % 1, WHITE, 0.1)
        note(a, "同じ縮尺の模式図", 60, 1046)
        return a
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
    for i, h in enumerate((130, 210, 280, 200, 140)):
        building(a, 110 + 80 * i, 800, 64, h, HIGH)
    tree(a, 700, 800, 1.3)
    tree(a, 900, 800, 1.5)
    line(a, [(0, 850), (1080, 850)], GREY, 16, halo=False)
    f = (u * 1.4) % 1
    coach(a, (-80 + 1240 * f, 838), (0 + 1240 * f, 838), 1.1, WHITE)
    on = int(u * 6) % 2
    put(a, 270, 925, "街の中", 120, CORAL if on == 0 else WHITE)
    put(a, 780, 925, "街の外", 120, CORAL if on == 1 else WHITE)
    ask(a, 760, 480, 260, WHITE, 1, u)
    top(a, "駅はどちらに？", 160)
    note(a, SKETCH, 930, 285, "r")
    return a


# ---- 大曲駅
def komachi(a, p, q, s=1.0, front=1):
    """線の上の電車。front が 1 なら q の側、-1 なら反対の側が先頭 (赤)。"""
    d = np.subtract(q, p) / max(1e-6, np.hypot(*np.subtract(q, p)))
    n = np.array([-d[1], d[0]])
    f = lambda x, y: np.asarray(p, float) + d * x * s * front + n * y * s  # noqa: E731
    poly(a, [f(-150, -34), f(105, -34), f(165, 0), f(105, 34), f(-150, 34)], WHITE)
    poly(a, [f(80, -34), f(105, -34), f(165, 0), f(105, 34), f(80, 34)], CORAL)
    for k in range(4):
        poly(a, [f(-130 + 50 * k, -14), f(-98 + 50 * k, -14), f(-98 + 50 * k, 14), f(-130 + 50 * k, 14)], BG)


def omagari_map(u, j):
    near = j == 0
    inn, out, south = (rail(f"rc-omagari-{k}") for k in ("in", "out", "south"))
    cam = drift(fit(140.405, 39.448, 140.555, 39.560, (60, 260, 930, 990)) if near else fit(140.09, 39.44, 141.16, 39.76, (90, 330, 920, 960)), u, 0.04)
    a = ground("rc-omagari-near" if near else "rc-omagari-wide", cam)
    i, o, s = xy(cam, inn), xy(cam, out), xy(cam, stations("rc-omagari-in")["大曲"])
    line(a, xy(cam, south), GREY, 12)
    if near:
        line(a, i, MINT, 28)
        line(a, o, CORAL, 28)
        vi, vo = i[(i[:, 1] > 180) & (i[:, 0] < 1080)], o[(o[:, 0] > -40) & (o[:, 1] > 180)]
        if u < 0.5:
            komachi(a, *along(vi, 0.05 + 1.9 * u), 0.62)
        else:
            komachi(a, *along(vo, 2 * (u - 0.5)), 0.62)
        put(a, 955, 765, "盛岡から", 90, MINT, 1, "r")
        put(a, 220, 900, "秋田へ", 100, CORAL)
        pin(a, s, "大曲駅", 100, 40, 120, WHITE, 1, 28)
        top(a, "なぜ向きを変える？", 150)
        return a
    line(a, i, MINT, 26, 0.05 + 0.95 * seg(u, 0.02, 0.4))
    if u > 0.36:
        line(a, o, CORAL, 26, seg(u, 0.35, 0.7))
    if u > 0.7:
        run(a, o, (u - 0.7) / 0.3, WHITE)
    pin(a, i[0], "盛岡", 0, -100, 105, WHITE, 1, 24)
    pin(a, o[-1], "秋田", 30, -100, 105, WHITE, 1, 24)
    pin(a, s, "大曲", 70, 60, 115, WHITE, 1, 28)
    pulse(a, s, u, WHITE, 56)
    put(a, 640, 660, "田沢湖線", 88, MINT, seg(u, 0.2, 0.32), "l")
    put(a, 30, 890, "奥羽本線", 88, CORAL, seg(u, 0.5, 0.62), "l")
    top(a, "どちらも北へ", 165)
    return a


FORK_IN = smooth([(1080, 420), (800, 420), (560, 640), (120, 640)])  # 模式図。左が駅、右が 2 本の線路
FORK_OUT = smooth([(120, 640), (560, 640), (800, 860), (1080, 860)])


def omagari_sketch(u, j):
    a = blank()
    box(a, 60, 690, 480, 750, GREY)  # ホーム
    put(a, 60, 540, "大曲駅", 100, WHITE, 1, "l")
    line(a, FORK_IN, MINT, 26, 1 if j == 3 else 0.05 + 0.95 * seg(u, 0.02, 0.35))
    if j == 3 or u > 0.36:
        line(a, FORK_OUT, CORAL, 26, 1 if j == 3 else seg(u, 0.35, 0.7))
    put(a, 950, 330, "盛岡から", 100, MINT, 1, "r")
    put(a, 950, 960, "秋田へ", 100, CORAL, 1, "r")
    if j == 1:
        run(a, FORK_IN, (u * 1.6) % 1, WHITE)
        if u > 0.7:
            run(a, FORK_OUT, (u - 0.7) / 0.3, WHITE)
        top(a, "駅の同じ側へ", 170, WHITE, seg(u, 0.5, 0.65))
    else:
        w = 0.78  # ホームの前で止まる所
        if u < 0.42:
            komachi(a, *along(FORK_IN, 0.05 + (w - 0.05) * seg(u, 0, 0.36)), 0.95)
        else:
            f = 1 - w + (0.86 - 1 + w) * seg(u, 0.52, 1.0)
            komachi(a, *along(FORK_OUT, f), 0.95)
        if 0.32 < u < 0.52:
            pulse(a, cut(FORK_IN, 0, w)[-1], u * 2, CORAL, 175)
        top(a, "逆向きに走り出す", 150, CORAL, seg(u, 0.45, 0.58))
    note(a, SKETCH, 60, 1046)
    return a


def omagari_seat(u):
    """右へ走る電車の中。座席は左を向く。"""
    a = blank()
    for i in range(9):  # 流れる外の景色
        x = 1180 - ((u * 2600 + i * 145) % 1300)
        line(a, [(x, 300 + 37 * (i % 4)), (x + 90, 300 + 37 * (i % 4))], GREEN, 14, halo=False)
    poly(a, [(0, 440), (880, 440), (1040, 800), (1040, 850), (0, 850)], HIGH)
    box(a, 0, 480, 800, 800, BG)
    for i in range(3):
        x = 130 + 250 * i
        y = 800 + 3 * math.sin(u * 60 + i)
        box(a, x + 55, y - 220, x + 95, y - 30, CORAL)  # 背もたれは、進む側にある
        box(a, x - 60, y - 75, x + 95, y - 30, CORAL)
        dot(a, x + 12, y - 235, 36, WHITE, 0)
        box(a, x - 18, y - 195, x + 48, y - 75, WHITE)
        box(a, x - 90, y - 105, x + 48, y - 75, WHITE)
        box(a, x - 90, y - 105, x - 62, y - 15, WHITE)
    line(a, [(0, 866), (1080, 866)], GREY, 14, halo=False)
    arrow(a, (690, 935), (940, 935), MINT, 24, seg(u, 0.05, 0.25))
    put(a, 60, 935, "電車の進む向き", 84, MINT, 1, "l")
    top(a, "約30分 後ろ向き", 160, CORAL, seg(u, 0.2, 0.35))
    note(a, SKETCH, 60, 1046)
    return a


def omagari(j, u):
    if j in (0, 2):
        return omagari_map(u, j)
    if j in (1, 3):
        return omagari_sketch(u, j)
    if j == 4:
        return omagari_seat(u)
    if j == 5:
        cam = drift(JAPAN, u, 0.06)
        a = land(cam)
        s = xy(cam, stations("rc-omagari-in")["大曲"])
        for k in range(2):
            t = (u * 3 + k / 2) % 1
            ring(a, *s, 40 + 170 * t, mix(CORAL, LAND, 1 - t), 12)
        pin(a, s, "大曲駅", -70, -20, 130, WHITE, 1, 30)
        top(a, "全国でここだけ", 165, CORAL, seg(u, 0.35, 0.5))
        return a
    a = blank()  # 見た人への問い。行って戻る電車
    line(a, [(60, 700), (930, 700)], GREY, 16, halo=False)
    f = (u * 2) % 1
    x = 230 + 530 * (1 - abs(2 * f - 1))
    komachi(a, (x, 660), (x + 10, 660), 1.2, 1 if f < 0.5 else -1)
    box(a, 60, 730, 930, 790, HIGH)
    for x0 in (180, 500, 800):
        person(a, x0, 960, 1.1, MINT)
    ask(a, 490, 420, 260, WHITE, 1, u)
    top(a, "乗ったことはある？", 145)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 東京から大宮
def omiya_map(u, j):
    p, north, st = rail("rc-omiya"), rail("rc-omiya-north"), stations("rc-omiya")
    cam = drift(fit(139.60, 35.675, 139.79, 35.915, (60, 270, 900, 1000)), u, 0.04)
    a = ground("rc-omiya", cam)
    m, nn = xy(cam, p), xy(cam, north)
    line(a, nn, HIGH, 14)
    if j == 0:
        line(a, m, CORAL, 28)
        coach(a, *along(m, 0.05 + 0.9 * u), 0.7, WHITE)
        top(a, "なぜゆっくり？", 170)
    elif j == 3:
        line(a, [m[0], m[-1]], WHITE, 12, 1, DASH, False)
        line(a, m, CORAL, 30, 0.05 + 0.95 * seg(u, 0.02, 0.6))
        if u > 0.6:
            run(a, m, (u - 0.6) / 0.4, WHITE)
        top(a, "カーブが続く", 170, CORAL, seg(u, 0.25, 0.4))
        note(a, "点線は2駅を結ぶ直線", 60, 1046)
    else:
        f = 1 - 12 / 31.3  # 大宮から線の長さで 12 km
        line(a, m, HIGH, 24)
        up_ = cut(m, f, 1)
        line(a, up_, CORAL, 34, max(0.03, seg(u, 0.1, 0.5)))
        if u > 0.5:
            run(a, up_, ((u - 0.5) * 2.5) % 1, WHITE, 0.15)
        put(a, 930, 470, "約12km", 120, CORAL, seg(u, 0.4, 0.52), "r")
        top(a, "時速130kmに", 175, CORAL, seg(u, 0.5, 0.64))
        note(a, "色の区間は目安", 60, 1046)
    pin(a, m[0], "東京", 80, 0, 110, WHITE, 1, 26)
    pin(a, m[-1], "大宮", 80 if j != 5 else -70, 10, 110, WHITE, 1, 26)
    return a


def town_line(a, x, s=1.2, color=WHITE):
    """住宅地の中の高架と電車。"""
    for x0 in range(60, 1080, 170):
        box(a, x0 - 16, 660, x0 + 16, 900, GREY)
    box(a, 0, 630, 1080, 666, HIGH)
    coach(a, (x, 640), (x + 10, 640), s, color)
    for i in range(7):
        house(a, 80 + 160 * i, 985, 0.95, HIGH if i % 2 else ICE, BROWN)


def omiya(j, u):
    if j in (0, 3, 5):
        return omiya_map(u, j)
    a = blank()
    if j == 1:
        town_line(a, 130 + 640 * u)
        k = seg(u, 0.25, 0.4)
        put(a, 490, 380, "住民との約束", 140, WHITE, k)
        top(a, "速度を抑える", 170, CORAL, seg(u, 0.1, 0.25))
    elif j == 2:
        x = 300 + 380 * u
        big = 1 - 0.65 * seg(u, 0.35, 0.75)  # 音の輪が小さくなる
        for i in range(4):
            t = (u * 4 + i / 4) % 1
            ring(a, x, 590, 60 + 300 * big * t, mix(CORAL, BG, t), 14)
        town_line(a, x)
        top(a, "騒音を小さく", 170, CORAL, seg(u, 0.35, 0.5))
    elif j == 4:
        dot(a, 490, 500, 235, WHITE, 0)
        ring(a, 490, 500, 235, CORAL, 34)
        put(a, 490, 500, "110", 230, BG)
        line(a, [(0, 900), (1080, 900)], GREY, 16, halo=False)
        coach(a, (120 + 700 * u, 888), (130 + 700 * u, 888), 1.5, WHITE)
        top(a, "長く 時速110km", 160, CORAL, seg(u, 0.05, 0.2))
    else:
        for y, v, c, w in ((560, 3.2, CORAL, "速い？"), (900, 1.0, MINT, "ゆっくり？")):
            line(a, [(0, y), (1080, y)], GREY, 16, halo=False)
            x = -100 + 1280 * ((u * v + 0.15) % 1)
            coach(a, (x, y - 12), (x + 10, y - 12), 1.3, c)
            put(a, 490, y - 235, w, 130, c)
        top(a, "あなたの町では？", 155)
    note(a, SKETCH, 60, 1046)
    return a
