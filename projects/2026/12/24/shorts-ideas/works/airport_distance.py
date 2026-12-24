"""大分空港、引っ越した 7 つの空港、県庁からいちばん遠い空港。根拠は projects/_ideas/airport-distance/research/findings.md。"""

from kit import *

relief("oita", 131.2, 33.05, 132.1, 33.75, high=1500)
C_ROAD = f"道のり：{OSM} から計算"
C_OITA = f"{C_ROAD} ／ {C_GSI}"
S_ROAD = f"道　{S_OSM}\n県庁の位置　デジタル庁 アドレス・ベース・レジストリを加工（CC BY 4.0）"
S_POP = "人口　令和2年国勢調査（総務省統計局、e-Stat）を加工"

WORKS = {
    "oita-airport": dict(
        title="大分空港は、なぜ大分の街から60キロも離れている？",
        sub="大分空港 ｜ 別府湾の向こう側",
        head="なぜ60キロも？",
        lines=[
            ("大分空港は、なぜ大分の街から、60キロも離れているのでしょう？", "大分空港は|なぜ街から遠い？", C_OITA),
            ("街なかの昔の空港では、滑走路を、延ばせなかったからです。", "街なかでは|延ばせなかった", "大分空港の年表 ／ 模式図"),
            ("昔の滑走路は、1080メートル。両はしが、川でした。", "滑走路の両はしが|川だった", "大分空港の年表 ／ 模式図"),
            ("海ぞいに移った空港の滑走路は、3000メートルに延びました。", "海ぞいへ移って|約3倍の長さに", "大分空港の年表"),
            ("ただし、街へ行く道は、別府湾を、ぐるりと回ります。", "街への道は|別府湾をぐるり", C_OITA),
            ("では、街から引っ越した空港の跡には、何があるのでしょうか？", "引っ越した空港|跡には何がある？", SKETCH),
        ],
        basis=["県庁までの道のり 63.8 km、案内の約 60 km", "街の中から移った空港 / 大分 (延長が不可能)", "同 (1,080 m、大分川と裏川)",
               "同 (2,000 m で開港、1988 年に 3,000 m)", "sites.csv (道のり 63.8 km、直線 28.8 km)", "同じ企画の airport-traces へつなぐ"],
        note="",
        description=f"""大分空港は1971年に、大分市の街なかから、国東半島の海ぞいへ移りました。昔の空港の滑走路は1,080mで、両はしが大分川と裏川にはさまれ、延ばせませんでした。いまの空港は2,000mで開港し、1988年に3,000mになりました。

64kmは、空港から大分県庁までの、時間が短い道のりの計算値です。空港の案内では、大分市の街まで約60kmです。まっすぐ結ぶと約29kmです。

出典・素材
空港の歴史　大分空港の年表 https://oita-airport.jp/about/chronicle.html
{S_ROAD}
標高　{S_GSI}（標高タイル）を加工""",
    ),
    "airport-traces": dict(
        title="広島や鹿児島の街から引っ越した7つの空港、跡のまわりに何人が住む？",
        sub="引っ越した7つの空港 ｜ 昔といま",
        head="跡に何人が住む？",
        lines=[
            ("街から引っ越した7つの空港。跡のまわりに、何人が住むでしょうか？", "7つの空港の跡|まわりに何人？", SKETCH),
            ("滑走路の跡から3キロの中に、合わせて、およそ62万人です。", "跡から3キロに|およそ62万人", "人口：令和2年国勢調査を加工"),
            ("新しい7つの空港のまわりは、合わせても、3万人たらずです。", "新しい空港は|3万人足らず", "人口：令和2年国勢調査を加工"),
            ("広島、鹿児島、大分など、県庁のある街の空港でした。", "県庁のある街から|引っ越した7つ", C_PREF),
            ("大きなジェット機には、昔の街なかの滑走路が、短かったのです。", "大きなジェット機|には短い滑走路", "国土交通省の資料"),
            ("みなさんの街の空港は、県庁から、何キロ離れていますか？", "あなたの空港は|県庁から何キロ？", SKETCH),
        ],
        basis=["街の中から移った空港", "親の点検 (約 62 万人)", "親の点検 (3 万人足らず)", "街の中から移った空港の 7 つ",
               "遠近を分けるもの (旧滑走路 1,080〜1,800 m、中小型ジェット 2,000 m、大型 2,500 m)", "問いかけ"],
        note="",
        description=f"""県庁のある街の中から引っ越した7つの空港（広島、鹿児島、熊本、大分、高松、秋田、岡山）で、滑走路の真ん中から3kmの中に住む人を数えました。跡のまわりは合わせて約62万人、新しい空港のまわりは3万人足らずです。

人口は2020年の値です。空港が移ったあとに増えた家も入っていて、引っ越したころの人口ではありません。引っ越した空港は、この7つのほかにもあります。滑走路の長さのめやすは、中小型のジェット機で2,000m、大型で2,500mです。昔の7つは、いちばん長くて1,800mでした。

出典・素材
{S_POP}
滑走路のめやす　国土交通省の資料 https://www.mlit.go.jp/kokudokeikaku/iten/information/council/shuto-research/kotsu_kentou/c_060423.html
昔の空港の位置　国土地理院の空中写真から読み取り
{S_PREF}""",
    ),
    "farthest-airport": dict(
        title="日本でいちばん県庁から遠い空港は、県庁まで何キロ？",
        sub="離島を除く57の空港 ｜ 道のり",
        head="県庁まで何キロ？",
        lines=[
            ("県庁からいちばん遠い空港は、何キロ、離れているでしょうか？", "県庁から最も遠い|空港は何キロ？", SKETCH),
            ("北海道の中標津空港です。札幌まで、およそ394キロ。", "中標津空港から|札幌まで394キロ", f"{C_ROAD} ／ 県の形：国勢調査の境界データ"),
            ("ところが、中標津の町なかまでは、たったの4キロです。", "ところが町までは|たった4キロ", "北海道 釧路建設管理部 ／ 模式図"),
            ("遠いのは、空港ではなく、札幌のほうだったのです。", "遠いのは空港より|札幌のほう", C_ROAD),
            ("反対に、福岡空港と那覇空港は、県庁まで5キロほどです。", "福岡と那覇は|県庁まで約5キロ", f"{C_ROAD} ／ {SKETCH}"),
            ("では、群馬県の県庁から、いちばん近い空港は、どこでしょうか？", "群馬県庁に|最も近い空港は？", C_PREF),
        ],
        basis=["どの空港を測ったか (57 空港)", "遠い順: 中標津 393.9 km", "いちばん遠い空港は、町には近い (市街地まで 4 km)", "同",
               "近い順: 福岡 5.1、那覇 5.5 (1 位は断定しない)", "群馬県庁は羽田まで 131.2 km (概要欄に書く)"],
        note="",
        description=f"""離島の空港を除いた57の空港で、同じ都道府県の県庁（北海道は道庁）までの道のりを測りました。いちばん遠いのは中標津空港の約394km、近いのは福岡空港と那覇空港の約5kmです。福岡と那覇の差は小さく、測り方で入れ替わります。

道のりは、時間がいちばん短い経路の計算値です。中標津の市街地までの4kmは、北海道の案内の値です。最後の問いの答えは、この57の空港の中では羽田空港で、群馬県庁から道のりで約131kmです。

出典・素材
空港の一覧　国土交通省 https://www.mlit.go.jp/koku/15_bf_000310.html
中標津空港　北海道 釧路建設管理部 https://www.kushiro.pref.hokkaido.lg.jp/kk/kkk/kuko/about.html
{S_ROAD}
{S_PREF}""",
    ),
}


@lru_cache(1)
def paths():
    d = json.loads((HERE / "out/data/airport-distance-paths.json").read_text())
    return {k: np.array(v) for k, v in d.items()}


def runway(a, x0, x1, y, h=70, color=GREY):
    """上から見た滑走路。"""
    box(a, x0, y - h / 2, x1, y + h / 2, color)
    for x in np.arange(x0 + 30, x1 - 45, 80):
        box(a, x, y - 5, x + 42, y + 5, WHITE)


def oita_airport(j, u):
    ap, town_ = paths()["大分"][0], paths()["大分"][-1]
    if paths()["大分"][0][1] < 33.4:
        ap, town_ = town_, ap
    cam = drift(fit(131.38, 33.16, 131.86, 33.56, (40, 130, 940, 1000)), u, 0.05)
    if j in (0, 4):
        a = ground("oita", cam)
        p, q = xy(cam, ap), xy(cam, town_)
        if j == 0:
            plane(a, p[0], p[1] - 40 - 30 * math.sin(u * 6), 1.0, 12)
            put(a, p[0] - 30, p[1] + 65, "大分空港", 104)
            pin(a, q, "大分の街", 0, 80, 104)
            ask(a, 560, 560, 330, WHITE, seg(u, 0.05, 0.2), u)
            return a
        w = xy(cam, paths()["大分"])
        w = w if np.hypot(*(w[0] - p)) < np.hypot(*(w[-1] - p)) else w[::-1]
        line(a, w, CORAL, 18, seg(u, 0.05, 0.5))
        if u > 0.5:
            run(a, w, (u - 0.5) * 2, WHITE)
        line(a, [p, q], ICE, 10, seg(u, 0.5, 0.65), DASH)
        pin(a, p, "大分空港", -10, -80, 92)
        pin(a, q, "大分の街", 0, 80, 92)
        put(a, 60, 420, "64km", 170, CORAL, seg(u, 0.3, 0.45), "l")
        put(a, 930, 640, "直線29km", 92, ICE, seg(u, 0.62, 0.74), "r")
        return a
    if j in (1, 2):
        a = blank()
        box(a, 0, 260, 1080, 830, LAND)
        for i, x in enumerate((60, 200, 340, 480, 620, 760, 900)):
            house(a, x + 20, 400, 0.75)
            house(a, x + 20, 800, 0.75)
        for x in (90, 860):  # 両はしの川
            s = np.linspace(260, 830, 40)
            k = 14 * np.sin(s / 50 + u * 18)
            poly(a, np.vstack([np.stack([x - 62 + k, s], 1), np.stack([x + 62 + k, s], 1)[::-1]]), WATER)
        runway(a, 175, 775, 580)
        if j == 1:
            t = seg(u, 0.1, 0.5)
            arrow(a, (300, 580), (300 - 180 * t - 20, 580), CORAL, 20, 1)
            arrow(a, (650, 580), (650 + 180 * t + 20, 580), CORAL, 20, 1)
            for x in (90, 860):
                cross(a, x, 580, 62 + 5 * math.sin(u * 20), CORAL, seg(u, 0.45, 0.58))
            put(a, 490, 140, "昔の大分空港", 116)
            put(a, 490, 950, "延ばせない", 150, CORAL, seg(u, 0.5, 0.65))
        else:
            plane(a, 230 + 480 * u, 580, 0.75)
            put(a, 100, 580, "川", 116, ICE)
            put(a, 850, 580, "川", 116, ICE)
            number(a, u, 1080, "m", 130, 210)
            put(a, 490, 950, "昔の滑走路", 116)
        return a
    if j == 3:
        a = blank()
        for i, (n, v, c, t) in enumerate((("昔の空港", 1080, GREY, 0.0), ("開港の時", 2000, "#2f8f78", 0.15), ("1988年", 3000, "#2f8f78", 0.32))):
            q = seg(u, t, t + 0.18)
            y = 190 + 300 * i
            put(a, 60, y - 60, n, 84, WHITE, 1, "l")
            x1 = 60 + 860 * v / 3000 * max(q, 0.02)
            runway(a, 60, x1, y + 62, 92, c)
            put(a, 930, y - 60, f"{v:,}m", 130, MINT if i else WHITE, seg(q, 0.6, 1), "r")
        f = seg(u, 0.45, 1.0)
        plane(a, 130 + 720 * f, 850 - 90 * seg(u, 0.8, 1), 0.7, 14 * seg(u, 0.8, 1))
        return a
    a = blank()
    box(a, 0, 760, 1080, 1080, LAND)
    q = seg(u, 0.1, 0.45)
    runway(a, 60, 920, 850, 110)
    plane(a, 300 + 900 * q, 640 - 420 * q, 1.5, 24)
    put(a, 490, 990, "空港の跡", 120)
    ask(a, 490, 430, 420, MINT, seg(u, 0.4, 0.55), u)
    return a


SEVEN = {"広島": (132.4144, 34.3670), "鹿児島": (130.5570, 31.5543), "熊本": (130.7651, 32.8079), "大分": (131.6275, 33.2526),
         "高松": (134.0696, 34.2939), "秋田": (140.0656, 39.7), "岡山": (133.9360, 34.5910)}  # fmt: skip


def crowd(a, n, y0, color, cols=11, step=84, dy=112, s=0.72):
    for i in range(n):
        person(a, 75 + step * (i % cols), y0 + dy * (i // cols), s, color)


def airport_traces(j, u):
    a = blank()
    if j == 0:
        box(a, 0, 700, 1080, 1080, LAND)
        for i, (x, h) in enumerate(((90, 300), (230, 420), (750, 380), (890, 270))):
            building(a, x, 700, 116, h, GREY)
        runway(a, 60, 920, 800, 100)
        q = seg(u, 0.05, 0.6)
        plane(a, 330 + 300 * q, 560 - 330 * q, 1.4, 22)
        put(a, 490, 950, "空港の跡に何人？", 112)
        ask(a, 490, 500, 300, MINT, seg(u, 0.35, 0.5), u)
        return a
    if j == 1:
        n = int(62 * seg(u, 0.0, 0.5))
        crowd(a, n, 480, GREY)
        if n == 62:
            person(a, 75 + 84 * (int(u * 40) % 11), 480 + 112 * (int(u * 9) % 5), 0.72, MINT)
        put(a, 490, 90, "7つの跡のまわり", 100)
        number(a, u, 62, "万人", 250, 240)
        note(a, "1人 = 1万人", 930, 1035, "r")
        return a
    if j == 2:
        q = seg(u, 0.0, 0.3)
        put(a, 60, 90, "昔の空港の跡", 92, WHITE, 1, "l")
        put(a, 930, 210, "62万人", 150, GREY, 1, "r")
        box(a, 60, 310, 930, 440, GREY)
        put(a, 60, 580, "新しい空港", 92, WHITE, 1, "l")
        box(a, 60, 800, 60 + 870 * 2.7 / 62 * max(q, 0.05), 930, MINT)
        put(a, 930, 700, "3万人足らず", 150, MINT, seg(u, 0.2, 0.35), "r")
        plane(a, 200 + 640 * u, 865, 0.8)
        return a
    if j == 3:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        names = list(SEVEN)
        for i, n in enumerate(names):
            q = seg(u, 0.03 + 0.1 * i, 0.12 + 0.1 * i)
            if q > 0:
                dot(a, *xy(cam, SEVEN[n]), 22 * q, MINT)
        k = min(int((u - 0.03) / 0.1), 6) if u < 0.8 else int((u - 0.8) * 34) % 7
        pulse(a, xy(cam, SEVEN[names[max(k, 0)]]), u, CORAL, 34)
        for i, n in enumerate(names):
            x, y, w = (60, 110 + 118 * i, "l") if i < 4 else (930, 690 + 118 * (i - 4), "r")
            put(a, x, y, n, 100, MINT if i == k else WHITE, seg(u, 0.03 + 0.1 * i, 0.12 + 0.1 * i), w)
        return a
    if j == 4:
        for i, (n, v, c) in enumerate((("昔の7つ", 1800, CORAL), ("中小型機", 2000, GREY), ("大型機", 2500, GREY))):
            q = seg(u, 0.14 * i, 0.14 * i + 0.16)
            y = 80 + 310 * i
            put(a, 60, y, n, 84, WHITE, 1, "l")
            runway(a, 60, 60 + 870 * v / 2500 * max(q, 0.03), y + 175, 84, c)
            if q > 0.6:
                put(a, 930, y, f"{v:,}m", 120, c if i == 0 else WHITE, seg(q, 0.6, 1), "r")
        x = 150 + 700 * seg(u, 0.45, 1)
        plane(a, x, 875, 0.75)
        note(a, "昔の7つは最長の物。ジェット機はめやす", y=1010)
        return a
    box(a, 0, 780, 1080, 1080, LAND)
    building(a, 170, 780, 190, 330, HIGH)
    put(a, 190, 870, "県庁", 104)
    x = 640 + 110 * u
    plane(a, x, 660 - 50 * u, 1.35, 12)
    put(a, 770, 870, "空港", 104)
    line(a, [(110, 970), (880, 970)], MINT, 16, seg(u, 0.05, 0.5), DASH)
    put(a, 490, 230, "何キロ？", 190 + int(8 * math.sin(u * 14)) // 4 * 2, MINT)
    return a


def farthest_airport(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 800, 1080, 1080, LAND)
        building(a, 160, 800, 190, 380, HIGH)
        put(a, 160, 890, "県庁", 104)
        put(a, 820, 890, "空港", 104)
        plane(a, 790, 730 - 14 * math.sin(u * 10), 1.3)
        arrow(a, (660, 990), (290, 990), MINT, 18, seg(u, 0.05, 0.6))
        put(a, 490, 170, "いちばん遠い", 130)
        ask(a, 490, 480, 340, MINT, 1, u)
        return a
    if j == 1:
        cam = drift(fit(139.7, 41.4, 145.9, 45.6, (30, 260, 945, 1010)), u, 0.05)
        a = land(cam)
        w = xy(cam, paths()["中標津"])
        end = xy(cam, (141.347, 43.064))
        w = w[::-1] if np.hypot(*(w[0] - end)) < np.hypot(*(w[-1] - end)) else w
        line(a, w, MINT, 16, seg(u, 0.1, 0.5))
        if u > 0.5:
            run(a, w, (u - 0.5) * 2)
        pin(a, w[0], "中標津空港", -10, -80, 84)
        pin(a, end, "札幌", -20, -80, 92)
        number(a, u, 394, "km", 130, 240)
        return a
    if j == 2:
        a = blank()
        box(a, 0, 780, 1080, 1080, LAND)
        for i, x in enumerate((620, 750, 880)):
            house(a, x, 780, 1.0, HIGH, CORAL)
        for x in (520, 455):
            tree(a, x, 780, 0.9)
        runway(a, 40, 400, 840, 60)
        plane(a, 190 + 560 * seg(u, 0.1, 1), 610 - 60 * math.sin(math.pi * u), 1.1, 8)
        put(a, 190, 940, "空港", 104)
        put(a, 750, 940, "町なか", 104)
        number(a, u, 4, "km", 250, 330)
        note(a, x=930, y=1040, anchor="r")
        return a
    if j == 3:
        a = blank()
        put(a, 60, 120, "空港 → 町なか", 96, WHITE, 1, "l")
        put(a, 930, 240, "4km", 170, MINT, 1, "r")
        box(a, 60, 190, 60 + 870 * 4 / 394, 300, MINT)
        put(a, 60, 500, "空港 → 札幌", 96, WHITE, 1, "l")
        q = seg(u, 0.05, 0.5)
        box(a, 60, 760, 60 + 870 * q, 870, CORAL)
        put(a, 930, 640, f"{394 * q:.0f}km", 190, CORAL, 1, "r")
        car(a, 130 + 720 * seg(u, 0.05, 1), 990, 0.9, GREY)
        return a
    if j == 4:
        a = blank()
        for i, (n, v, c) in enumerate((("福岡空港", "福岡県庁", 5.1), ("那覇空港", "沖縄県庁", 5.5))):
            y = 330 + 470 * i
            q = seg(u, 0.05 + 0.2 * i, 0.3 + 0.2 * i)
            put(a, 60, y - 210, n, 100, WHITE, 1, "l")
            line(a, [(130, y), (790, y)], EDGE, 14, halo=False)
            line(a, [(130, y), (130 + 660 * max(q, 0.01), y)], MINT, 22, halo=False)
            building(a, 850, y + 70, 120, 200, HIGH)
            plane(a, 150 + 640 * ((u * 1.3 + 0.1 * i) % 1), y - 5, 0.8)
            put(a, 440, y + 110, "約5km", 140, MINT, q)
        return a
    cam = drift(look("群馬県", area=(130, 260, 850, 960)), u, 0.06)
    a = land(cam, {"群馬県": MINT})
    p = xy(cam, (139.06, 36.391))
    dot(a, *p, 24, CORAL)
    put(a, p[0], p[1] - 85, "群馬県庁", 104)
    t = u * 2 * math.pi
    plane(a, 480 + 330 * math.cos(t), 330 - 90 * math.sin(t), 1.2, 0)
    put(a, 490, 110, "近い空港は？", 140)
    ask(a, 490, 850, 220, WHITE, seg(u, 0.2, 0.35), u)
    return a
