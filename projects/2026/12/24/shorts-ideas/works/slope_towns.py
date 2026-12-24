"""坂の多い市。根拠は projects/_ideas/slope-towns/research/findings.md と rank_N160_s20_t10.csv。"""

from kit import *

C_SLOPE = f"道：{OSM} ／ {C_GSI} ／ 人口：国勢調査"
S_SLOPE = f"""道と階段　{S_OSM}
標高　国土地理院の標高タイルを加工 https://maps.gsi.go.jp/development/ichiran.html
人口　総務省統計局「令和2年国勢調査」 https://www.e-stat.go.jp/"""
HOW = "人口10万人以上の市と東京23区に、坂の町として知られる小さな市を足した289の市と区を比べました。住む人の家のまわり500メートル四方で、車の通る道のうち、勾配10％以上（100メートルで10メートル以上のぼる）の長さの割合です。人の多い所ほど多く選ぶ形で場所を抜き出して計算したので、2〜3ポイントの誤差があります。町や村は調べていません。"

WORKS = {
    "slope-rank": dict(
        title="坂の町の長崎市、急な坂の多さは日本で何位？",
        sub="長崎県長崎市 ｜ 289の市と区で比べた",
        head="坂の町は何位？",
        lines=[
            ("坂の町といえば長崎市。急な坂の多さは、日本で何位でしょうか？", "坂の町の長崎市|日本で何位？", C_SLOPE),
            ("289の市と区で、僅差の4位。1位は、熱海市でした。", "2位と僅差の4位|1位は熱海市", C_SLOPE),
            ("熱海市では、家のまわりの道の、37パーセントが、急な坂です。", "熱海市の道は|37％が急な坂", C_SLOPE),
            ("急な坂とは、100メートル進むと、10メートル以上のぼる道のことです。", "急な坂とは|100mで10mのぼる", SKETCH),
            ("でも、階段の長さなら、長崎市は、2位の横須賀市の2倍です。", "階段の長さは|2位の2倍で断トツ", C_SLOPE),
            ("では、坂で有名な函館市は、道の何パーセントが、急な坂でしょう？", "坂で有名な函館市|急な坂は何％？", C_SLOPE),
        ],
        basis=["結果 (長崎市は4位)", "結果 (1位熱海市。2位伊東市、3位小樽市とは差が付かない)", "結果 (36.9％)", "方法 (勾配10％以上)", "結果 (1マスあたり階段304m、横須賀市142m)", "結果 (1.2％。別の回)"],
        note="2位の伊東市、3位の小樽市、4位の長崎市は、誤差の範囲で並ぶ。階段の長さは48市区での比べで、OpenStreetMapの書き込みによる。",
        description=f"""住む人の家のまわりで、急な坂の道が多い市は、1位が熱海市（36.9％）、2位が伊東市（20.1％）、3位が小樽市（19.9％）、4位が長崎市（19.2％）でした。2位から4位は、誤差の範囲で並んでいます。階段の長さは、上位の40市と主な市の48市区で比べ、長崎市がいちばん長く、2位の横須賀市の2倍を超えました。

{HOW}

出典・素材
{S_SLOPE}""",
    ),
    "hakodate-flat": dict(
        title="坂で有名な函館市、急な坂の道は何パーセント？",
        sub="北海道函館市 ｜ 坂の街を測る",
        head="急な坂は何％？",
        lines=[
            ("坂で有名な函館市では、道の何パーセントが、急な坂なのでしょうか？", "坂で有名な函館市|急な坂は何％？", C_SLOPE),
            ("たったの1パーセントほどです。函館市は、ほとんどが平らな街でした。", "たった1％ほど|ほとんど平らな街", C_SLOPE),
            ("有名な坂は、函館山のふもとに、集まっているからです。", "有名な坂は|函館山のふもとに", f"陸の形と{C_GSI}"),
            ("坂の多い西の地区に住む人は、函館市の人の、およそ4パーセントです。", "坂の地区に住むのは|市民の約4％", "人口：2020年の国勢調査（500mの升目）"),
            ("坂の街の神戸市でも、7パーセント。横浜市と同じくらいです。", "神戸市は7％|横浜市と同じくらい", C_SLOPE),
            ("では、日本でいちばん急な坂の多い市は、どこでしょうか？", "急な坂が一番多い|市はどこ？", C_SLOPE),
        ],
        basis=["結果 (函館市)", "結果 (1.2％、誤差の幅0.7〜1.9)", "結果 (坂で有名な西部地区)", "結果 (10,866人、4.4％)", "結果 (神戸市7.3％、横浜市8.5％、区間が重なる)", "結果 (別の回)"],
        note="",
        description=f"""函館市で、住む人の家のまわりの道のうち、勾配10％以上の急な坂は約1.2％でした。坂で有名な元町や末広町、弥生町、船見町のあたりに住む人は約1万1千人で、市全体の約4.4％です。多くの人は、平らな五稜郭や湯の川の側に住んでいます。神戸市は7.3％、横浜市は8.5％で、差は誤差の範囲です。

{HOW}

出典・素材
{S_SLOPE}""",
    ),
}


def climb(a, x0, y0, x1, y1, color=GREY):
    """坂の断面。"""
    poly(a, [(x0, y0), (x1, y1), (1080, y1), (1080, 1080), (x0, 1080), (0, 1080), (0, y0)], color)


def bike(a, x, y, deg, s=1.0, u=0.0, color=WHITE):
    """自転車。(x, y) は車輪の下の真ん中。"""
    c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    at = lambda px, py: (x + s * (px * c + py * n), y + s * (-px * n + py * c))  # noqa: E731
    w = max(4, int(9 * s))
    for d in (-52, 52):
        ring(a, *at(d, -34), 32 * s, color, w)
        t = u * 40
        line(a, [at(d - 28 * math.cos(t), -34 - 28 * math.sin(t)), at(d + 28 * math.cos(t), -34 + 28 * math.sin(t))], color, 4, halo=False)
    for p in ([(-52, -34), (-12, -82), (40, -82), (52, -34)], [(-52, -34), (4, -34), (40, -82)], [(-12, -82), (4, -34)], [(-18, -100), (4, -100)]):
        line(a, [at(*v) for v in p], color, w, halo=False)
    line(a, [at(-6, -108), at(22, -168), at(42, -100)], CORAL, int(20 * s), halo=False)
    dot(a, *at(30, -200), 25 * s, color, 0)


@lru_cache(1)
def hako():
    d = json.loads((HERE / "out/data/hakodate-neck.json").read_text())
    return {k: [np.array(q) for q in v] for k, v in d.items()}


def hako_map(cam):
    a = blank()
    a[:] = rgb(mix(WATER, BG, 0.55))
    rings_on(a, cam, hako()["land"], LAND, 1, GREY, 4)
    rings_on(a, cam, hako()["hill"], GREEN)
    return a


def slope_rank(j, u):
    a = blank()
    if j == 0:
        for k in (3, 2, 1, 0):  # 坂に並ぶ家
            y = 1150 - 180 * k
            poly(a, [(0, y), (980, y - 330), (1080, y - 360), (1080, 1080), (0, 1080)], mix(GREEN, BG, 0.1 + 0.17 * (3 - k)))
            for i in range(6):
                x = 90 + 165 * i + 40 * (k % 2)
                if k and x < (780 if k == 1 else 940):
                    house(a, x, y - 0.337 * x + 14, 0.72)
        put(a, 330, 130, "長崎市", 180, WHITE)
        put(a, 500, 930, "何位", 210, WHITE)
        ask(a, 850, 930, 220, WHITE, 1, u)
        return a
    if j == 1:
        put(a, 490, 90, "急な坂の道の割合", 92, WHITE)
        hbars(a, u, [("1位 熱海市", 36.9, "37％", CORAL), ("2位 伊東市", 20.1, "20％", GREY), ("3位 小樽市", 19.9, "20％", GREY), ("4位 長崎市", 19.2, "19％", MINT)],
              205, 218, h=74, size=110, word=84, end=0.55)  # fmt: skip
        arrow(a, (1040, 844), (945 + 12 * math.sin(u * 22), 844), MINT, 20, 1)
        note(a, "2位から4位は、誤差の範囲で並ぶ", 60, 1026)
        return a
    if j == 2:
        climb(a, 120, 1000, 900, 560, GREEN)
        f = seg(u, 0, 0.95)
        t = math.degrees(math.atan2(440, 780))
        for i in range(4):
            house(a, 270 + 165 * i, 1000 - 0.564 * (150 + 165 * i) + 24, 0.7)
        bike(a, 170 + 560 * f, 972 - 316 * f, t, 0.95, u)
        number(a, u, 37, "％", 220, 340, CORAL, end=0.4, x=390)
        put(a, 940, 900, "熱海市", 130, WHITE, 1, "r")
        note(a)
        return a
    if j == 3:
        climb(a, 90, 900, 890, 820, GREEN)  # 100m で 10m (実物の比)
        q = seg(u, 0.05, 0.5)
        line(a, [(90, 900), (90 + 800 * max(q, 0.02), 900)], WHITE, 14)
        line(a, [(890, 900), (890, 900 - 80 * seg(u, 0.4, 0.6))], CORAL, 20)
        bike(a, 150 + 640 * seg(u, 0, 0.95), 894 - 64 * seg(u, 0, 0.95), 5.7, 1.2, u)
        put(a, 330, 990, "100m", 130, WHITE)
        put(a, 970, 985, "10m", 165, CORAL, seg(u, 0.45, 0.6), "r")
        put(a, 60, 160, "急な坂＝", 130, WHITE, 1, "l")
        put(a, 60, 330, "10％以上", 150, CORAL, seg(u, 0.5, 0.65), "l")
        return a
    if j == 4:
        n = 14
        for i in range(n):  # 階段
            x, y = 40 + 68 * i, 1010 - 46 * i
            if i / n < seg(u, 0, 0.5) + 0.08:
                box(a, x, y, 1080, y + 48, mix(GREY, BG, 0.15 + 0.05 * (i % 2)))
                box(a, x, y, 1080, y + 9, WHITE)
        f = seg(u, 0.05, 0.95) * (n - 2)
        i = int(f)
        person(a, 74 + 68 * i + 68 * max(0, (f - i) * 2 - 1), 1010 - 46 * i - 46 * min(1, (f - i) * 2), 1.0, CORAL)
        put(a, 40, 130, "長崎市の階段", 124, WHITE, 1, "l")
        put(a, 40, 340, "2倍", 260, MINT, seg(u, 0.4, 0.55), "l")
        put(a, 40, 500, "2位の横須賀市の", 60, WHITE, seg(u, 0.4, 0.55), "l")
        note(a, "48の市と区で比べた", 40, 590)
        return a
    cam = drift(fit(140.694, 41.744, 140.795, 41.821, (20, 20, 960, 1050)), u, 0.06)
    a = hako_map(cam)
    put(a, *xy(cam, (140.76, 41.795)), "函館市", 170, WHITE)
    put(a, 470, 830, "何％", 190, WHITE)
    ask(a, 840, 840, 260, WHITE, 1, u)
    return a


def hakodate_flat(j, u):
    if j == 0:
        a = blank()  # 海へまっすぐ下りる坂
        waves(a, 330, u, WATER, 8)
        poly(a, [(410, 420), (570, 420), (930, 1080), (50, 1080)], GREY)
        poly(a, [(0, 330), (410, 420), (50, 1080), (0, 1080)], GREEN)
        poly(a, [(1080, 330), (570, 420), (930, 1080), (1080, 1080)], GREEN)
        for i in range(7):
            f = ((i + u * 2.5) % 7) / 7
            y = 430 + 650 * f * f
            w = 6 + 26 * f
            box(a, 490 - w / 2, y, 490 + w / 2, y + 14 + 50 * f, WHITE)
        for x, y, s in ((330, 520, 0.6), (190, 720, 0.95), (650, 520, 0.6), (800, 720, 0.95)):
            tree(a, x, y, s, mix(GREEN, WHITE, 0.22))
        ship(a, 380 + 220 * u, 345, 0.6)
        put(a, 330, 130, "函館市", 180, WHITE)
        ask(a, 800, 170, 280, WHITE, seg(u, 0.2, 0.35), u)
        note(a)
        return a
    if j == 1:
        a = blank()
        cells(a, u, 100, 1, CORAL, HIGH, 10, 40, 325, 640, 0.05, 0.2)
        number(a, u, 1.2, "％", 170, 300, CORAL, form=".1f", end=0.35, x=400)
        ring(a, 40 + 32, 325 + 32, 41 + 8 * math.sin(u * 24), CORAL, 9)
        put(a, 855, 520, "平ら", 112, WHITE, seg(u, 0.5, 0.65))
        bike(a, 855, 900, 0, 1.0, u)
        line(a, [(745, 908), (965, 908)], GREEN, 14, halo=False)
        note(a, "住む人の家のまわりの道で", 60, 1015)
        return a
    if j == 2:
        cam = drift(fit(140.694, 41.744, 140.795, 41.821, (20, 20, 960, 1050)), u, 0.06)
        a = hako_map(cam)
        p = xy(cam, (140.7125, 41.7655))
        for i in range(6):  # ふもとから海へ下りる坂の向き
            t = i / 5
            s = xy(cam, (140.7065 + 0.0085 * t, 41.7675 - 0.0045 * t))
            e = xy(cam, (140.7095 + 0.0085 * t, 41.7712 - 0.0045 * t))
            line(a, [s, s + (e - s) * max(seg(u, 0.1 + 0.05 * i, 0.3 + 0.05 * i), 0.02)], CORAL, 12)
        pulse(a, p, u, CORAL, 105)
        put(a, p[0] + 150, p[1] + 110, "有名な坂", 120, CORAL, seg(u, 0.35, 0.5), "l")
        put(a, *(xy(cam, (140.704, 41.753)) + [40, 0]), "函館山", 92, WHITE)
        put(a, *xy(cam, (140.76, 41.795)), "平らな街", 130, WHITE, seg(u, 0.55, 0.7))
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.05, 0.4)
        for i in range(25):  # 25 人に 1 人 ≒ 4%
            x, y = 110 + 185 * (i % 5), 480 + 128 * (i // 5)
            on = i == 0 and q > 0.5
            person(a, x, y + (6 * math.sin(u * 22 + i) if i else 0), 0.78, CORAL if on else HIGH)
        number(a, u, 4, "％", 170, 330, CORAL, end=0.35, x=440, pre="約", unit_size=150)
        ring(a, 110, 430, 78 + 7 * math.sin(u * 24), CORAL, 9)
        return a
    if j == 4:
        a = blank()
        put(a, 490, 100, "急な坂の道の割合", 92, WHITE)
        vbars(a, u, [("函館市", 1.2, "1.2％", CORAL), ("神戸市", 7.3, "7.3％", MINT), ("横浜市", 8.5, "8.5％", GREY)], top=330, size=112, word=84, end=0.5)
        bike(a, 190, 610 + 4 * math.sin(u * 30), 0, 1.0, u)
        return a
    a = blank()
    climb(a, 60, 1010, 940, 520, GREEN)
    f = u
    bike(a, 130 + 640 * f, 978 - 357 * f, 29, 1.0, u)
    put(a, 60, 130, "日本一の", 116, WHITE, 1, "l")
    put(a, 60, 310, "坂の町は", 116, WHITE, 1, "l")
    ask(a, 810, 260, 330, WHITE, 1, u)
    return a
