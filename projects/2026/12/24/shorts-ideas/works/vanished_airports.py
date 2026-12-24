"""引っ越した空港のあと。根拠は projects/_ideas/vanished-airports/research/findings.md。"""

from kit import *

C_OITA = f"滑走路：国土地理院の空中写真から読んだ位置 ／ 川と道：{OSM}"
C_ISHI = "九州地方計画協会「新石垣空港整備事業について」"
RUN = np.array([(131.62183, 33.25469), (131.63372, 33.25041)])


@lru_cache(1)
def oita():
    d = json.loads((HERE / "out/data/vanished-airports-oita.json").read_text())
    ura = [np.array(g) for n, g in d["ura"] if n == "裏川"]
    return dict(roads=[np.array(g) for g in d["roads"]], water=[np.array(g) for g in d["water"]], ura=ura,
                park=[np.array(g) for n, g in d["park"] if n and ("津留" in n or "裏川" in n)])  # fmt: skip


@lru_cache(1)
def straight():
    """裏川のうち、滑走路と平行にまっすぐ流れる約 1.1 km。"""
    p = np.vstack([np.vstack([np.linspace(a, b, 12) for a, b in zip(g, g[1:])]) for g in oita()["ura"]])
    k = np.array([0.836, 1.0])
    d = (RUN[1] - RUN[0]) * k
    size = np.hypot(*d)
    d = d / size
    v = (p - RUN[0]) * k
    along, off = v @ d, v @ np.array([-d[1], d[0]])
    m = (along > -0.0002) & (along < size + 0.0004) & (off > 0) & (off < 0.0012)
    s = p[m][np.argsort(along[m])]
    return s[[0, -1]] if len(s) < 3 else s


WORKS = {
    "oita-straight-river": dict(
        probe="A3",
        title="大分市の裏川は、なぜ1キロあまりもまっすぐ流れている？",
        sub="大分県大分市 ｜ 裏川",
        head="なぜまっすぐ？",
        lines=[
            ("大分市の裏川は、なぜ、1キロあまりも、まっすぐなのでしょうか？", "大分市の裏川|なぜまっすぐ？", C_OITA),
            ("昔の大分空港の、滑走路に沿わせて、掘られたからかもしれません。", "昔の大分空港の|滑走路に沿う川", C_OITA),
            ("滑走路の中心と、川のあいだは、およそ60メートルです。", "滑走路の中心から|約60メートル", f"{C_OITA}"),
            ("1960年代の空中写真に、まっすぐな川は、まだありません。", "1960年代の写真に|この川は無い", "国土地理院の空中写真をもとにした絵"),
            ("空港は1971年に移り、跡は細長い公園になりました。", "空港は1971年まで|跡地は細長い公園に", "大分空港の資料 ／ 国土地理院の空中写真"),
            ("あなたの街の、まっすぐな道や川も、昔の滑走路の、なごりでしょうか？", "あなたの街にも|まっすぐな場所はある？", "模式図"),
        ],
        basis=["街に残る形、大分 (約 1.1 km を平行に流れる)", "街に残る形、大分 / 親の点検 (平行なのは確かめた事実。滑走路に合わせて掘ったというのは推測で、工事の資料は無い)", "街に残る形、大分 (中心線から約 60 m)", "街に残る形、大分 (1960 年代の写真に川は無い)",
               "18 か所の年と長さ (1957〜1971 年) / 親の点検 (滑走路の帯は細長い公園)", "問いだけ。街に残る形"],
        note="裏川の付け替えの年と工事の資料は見つかっていない。動画では、掘った年と、掘った理由を言っていない。",
        description=f"""大分市を流れる裏川には、約1.1キロにわたって、まっすぐな区間があります。そのすぐ横には、1957年から1971年まで大分空港がありました。滑走路の中心の線と川は約60メートル離れて、平行に並びます。1960年代の空中写真に、このまっすぐな川は写っていません。

川が掘られた年と工事の記録は、確かめられていません。滑走路に沿わせて掘ったというのは、位置と向きからの推測です。滑走路の位置は、昔の空中写真から読み取りました。まわりの道と川は、いまの形です。

出典・素材
昔の空中写真　国土地理院（地理院タイル）をもとに作図
空港の年　大分空港 https://oita-airport.jp/about/chronicle.html
川、道、公園の形　{S_OSM}
{S_PREF}""",
    ),
    "ishigaki-short-runway": dict(
        title="石垣島の昔の空港は、なぜ短い滑走路でもジェット機が飛べた？",
        sub="沖縄県石垣島 ｜ 昔の石垣空港",
        head="短い滑走路でなぜ？",
        lines=[
            ("昔の石垣空港は、なぜ、短い滑走路で、ジェット機が飛べた？", "短い滑走路なのに|なぜジェット機？", C_ISHI),
            ("一部の路線で、飛行機の重さを、抑えて飛ばしていたからです。", "一部の路線で|重さを抑えていた", C_ISHI),
            ("滑走路は1500メートル。めやすの2000メートルに、足りません。", "滑走路は1500m|めやすは2000m", "国土交通省の検討資料（国内線の中小型ジェットのめやす）"),
            ("ジェット機は、1979年から34年間、飛び続けました。", "1979年から|34年間飛び続けた", C_ISHI),
            ("2013年に開いた新しい空港の滑走路は、2000メートルです。", "新しい空港は|2000メートル", f"大阪航空局 ／ {C_PREF}"),
            ("引っ越した空港18か所で、昔も2000メートルあった所は、いくつ？", "引っ越した空港18か所|2000mはいくつ？", "国と空港の資料から、確かめられた18か所"),
        ],
        basis=["なぜ移ったのか、石垣", "いまの旅客機は降りられるか、反例の石垣 / 雑学 7 章 (一部の路線では重さを制限)", "18 か所の年と長さ、石垣 / 国の検討資料 (中小型ジェット 2,000 m)",
               "なぜ移ったのか、石垣 (1979 年から) / moves.csv (2013 年まで)", "18 か所の年と長さ (2013 年) / moves.csv (今 2,000 m)", "18 か所の年と長さ (2,000 m に届く所は 0。概要欄で答える)"],
        note="",
        description=f"""2013年まで使われた昔の石垣空港は、滑走路が1,500メートルでした。1979年からジェット機が飛びましたが、一部の路線では重さを制限していました。国の検討資料では、国内線の中小型のジェット機のめやすは2,000メートルです。重さを減らせば、より短くても離着陸できると注があります。

最後の問いの答えは0です。場所を移したことを確かめられた18か所の、昔の滑走路の最後の長さで数えました。いちばん長いのは広島の1,800メートルでした。全国を数え尽くした数ではありません。

出典・素材
石垣空港　九州地方計画協会「新石垣空港整備事業について」 https://k-keikaku.or.jp/ ／ 大阪航空局 http://ocab.mlit.go.jp/about/jurisdiction/ishigaki
滑走路のめやす　国土交通省 https://www.mlit.go.jp/kokudokeikaku/iten/information/council/shuto-research/kotsu_kentou/c_060423.html
{S_PREF}""",
    ),
}

NEAR = fit(131.6185, 33.2465, 131.637, 33.2585, (10, 200, 965, 960))
WIDE = fit(131.60, 33.232, 131.655, 33.272, (0, 0, 980, 1080))


def town_map(cam, park=False):
    d = oita()
    a = land(cam, edge=None)
    rings_on(a, cam, d["water"], WATER)
    for g in d["roads"]:
        q = xy(cam, g)
        if (q.max(0) > -40).all() and (q.min(0) < 1120).all():
            cv2.polylines(a, [np.round(q * 16).astype(np.int32)], False, rgb(mix(LAND, GREY, 0.32)), 5, cv2.LINE_AA, 4)
    if park:
        rings_on(a, cam, d["park"], GREEN, 0.7)
    return a


def oita_straight_river(j, u):
    if j in (0, 1):
        cam = drift(move(WIDE, NEAR, seg(u, 0, 0.3)) if j == 0 else NEAR, u, 0.05)
        a = town_map(cam)
        for g in oita()["ura"]:
            line(a, xy(cam, g), WATER, 40, halo=False)
        p = xy(cam, straight())
        line(a, p, ICE, 40, seg(u, 0.15, 0.4) if j == 0 else 1, halo=False)
        if j == 0:
            put(a, 60, 120, "裏川", 150, ICE, 1, "l")
            put(a, 940, 930, "1キロあまり", 130, WHITE, seg(u, 0.4, 0.52), "r")
            if u > 0.4:
                run(a, p, (u * 2.4) % 1, WHITE, 0.12, 14)
        else:
            e = xy(cam, RUN)
            line(a, e, GREY, 58, seg(u, 0.05, 0.35), halo=True)
            line(a, e, WHITE, 6, seg(u, 0.05, 0.35), (34, 26), halo=False)
            d = e[1] - e[0]
            f = (u * 1.25) % 1
            if u > 0.3:
                plane(a, *(e[0] + d * f), 1.25, -math.degrees(math.atan2(d[1], d[0])), WHITE)
            put(a, 60, 120, "裏川", 120, ICE, 1, "l")
            put(a, 940, 930, "昔の大分空港", 125, WHITE, seg(u, 0.2, 0.32), "r")
        return a
    if j == 2:
        a = blank()
        box(a, 0, 760, 1080, 1080, BROWN)
        box(a, 60, 735, 400, 765, GREY)
        poly(a, [(560, 755), (960, 755), (900, 900), (620, 900)], BG)
        poly(a, [(578, 800), (942, 800), (900, 900), (620, 900)], WATER)
        x = np.linspace(580, 940, 60)
        line(a, np.stack([x, 800 + 7 * np.sin(x / 26 + u * 30)], 1), ICE, 9, halo=False)
        plane(a, 230, 655, 1.35, 0)
        q = seg(u, 0.1, 0.45)
        line(a, [(230, 540), (230 + 530 * q, 540)], MINT, 14)
        for k in (230, 230 + 530 * q):
            line(a, [(k, 505), (k, 575)], MINT, 14)
        number(a, u, 60, "メートル", y=350, size=290, pre="約")
        put(a, 230, 960, "昔の滑走路", 84, WHITE)
        put(a, 760, 975, "裏川", 110, ICE)
        note(a, "昔の滑走路といまの川を重ねた模式図", y=80)
        return a
    if j == 3:
        a = blank()
        put(a, 490, 120, "1960年代", 170, WHITE)
        tone = [mix(GREY, BG, v) for v in (0.35, 0.45, 0.55)]
        box(a, 60, 250, 920, 940, WHITE)
        box(a, 80, 270, 900, 920, tone[2])
        for i in range(8):
            for k in range(6):
                box(a, 86 + 102 * i, 276 + 107 * k, 178 + 102 * i, 373 + 107 * k, tone[(i * 5 + k * 3) % 3])
        line(a, [(170, 480), (820, 780)], WHITE, 40, halo=False)
        line(a, [(240, 370), (880, 665)], CORAL, 12, seg(u, 0.25, 0.5), DASH)
        put(a, 330, 850, "川は無い", 120, CORAL, seg(u, 0.4, 0.52))
        s = 100 + 800 * ((u * 1.3) % 1)  # 写真の上を動く虫めがね
        ring(a, s, 380 + 0.46 * (s - 240) + 20 * math.sin(u * 9), 74, WHITE, 12)
        note(a, "写真をもとにした絵")
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.35, 0.65)
        poly(a, [(60, 900), (920, 900), (760, 640), (220, 640)], mix(GREY, mix(GREEN, BG, 0.45), q))
        for k in range(5):
            y = 660 + 50 * k
            box(a, 482, y, 498, y + 24, mix(WHITE, mix(GREEN, BG, 0.45), q))
        for i, (x, y, s) in enumerate(((290, 700, 0.8), (690, 700, 0.8), (230, 790, 1.1), (750, 790, 1.1), (180, 885, 1.4), (800, 885, 1.4))):
            g = seg(u, 0.4 + 0.04 * i, 0.55 + 0.04 * i)
            if g > 0:
                tree(a, x, y, s * g)
        for i in range(3):
            if q > 0.5:
                person(a, 400 + 90 * i + 25 * math.sin(u * 9 + i), 860, 0.6)
        plane(a, 300 + 900 * u, 620 - 420 * u, 1.5, 22)
        put(a, 60, 130, "1971年", 190, WHITE, 1, "l")
        put(a, 490, 980, "細長い公園に", 120, MINT, seg(u, 0.5, 0.62))
        return a
    a = blank()
    for i in range(5):
        for k in range(5):
            x, y = 110 + 190 * i, 190 + 190 * k
            if abs((x - 60) * 0.75 + 130 - y) > 70:
                box(a, x - 62, y - 62, x + 62, y + 62, LAND)
    p = np.array([(40, 120), (960, 810)], float)
    line(a, p, GREY, 74, halo=True)
    line(a, p, WHITE, 8, 1, (40, 30), halo=False)
    plane(a, *(p[0] + (p[1] - p[0]) * ((u * 1.1) % 1)), 1.2, -36.9, mix(LAND, WHITE, 0.5 + 0.5 * math.sin(u * 12)))
    put(a, 60, 970, "あなたの街", 120, WHITE, 1, "l")
    ask(a, 770, 300, 380, WHITE, seg(u, 0.25, 0.4), u)
    return a


def strip(a, y, x0, x1, color=GREY):
    box(a, x0, y, x1, y + 40, color)
    for x in np.arange(x0 + 30, x1 - 40, 80):
        box(a, x, y + 16, x + 40, y + 24, WHITE)


def ishigaki_short_runway(j, u):
    a = blank()
    if j == 0:
        waves(a, 870, u, h=16)
        strip(a, 800, 60, 640)
        f = (u * 1.1) % 1
        x = 60 + 900 * f
        lift = max(0, x - 520)
        plane(a, x, 735 - 0.9 * lift, 1.7, min(24, lift * 0.12))
        put(a, 490, 130, "昔の石垣空港", 130, MINT)
        put(a, 350, 960, "短い滑走路", 120, WHITE)
        ask(a, 800, 400, 380, WHITE, seg(u, 0.25, 0.4), u)
        return a
    if j == 1:
        q = seg(u, 0.15, 0.5)
        strip(a, 880, 40, 700)
        lift = seg(u, 0.55, 1)
        plane(a, 380 + 330 * lift, 760 - 330 * lift, 2.3, 18 * seg(u, 0.55, 0.7))
        for i in range(6):  # 積み荷を下ろす
            g = seg(u, 0.12 + 0.06 * i, 0.24 + 0.06 * i)
            x0, y0 = 230 + 62 * (i % 3), 560 - 62 * (i // 3)
            x, y = x0 + (760 + 66 * (i % 3) - x0) * g, y0 + (960 - 62 * (i // 3) - y0) * g
            box(a, x - 27, y - 27, x + 27, y + 27, CORAL)
        put(a, 490, 170, "軽くする", 220, MINT, 0.3 + 0.7 * q)
        return a
    if j == 2:
        for i, (name, v, c) in enumerate((("昔の石垣空港", 1500, MINT), ("ジェット機のめやす", 2000, GREY))):
            q = seg(u, 0.02 + 0.22 * i, 0.24 + 0.22 * i)
            y = 110 + 440 * i
            put(a, 60, y, name, 100, WHITE, 1, "l")
            box(a, 60, y + 75, 60 + 870 * v / 2000 * max(q, 0.01), y + 265, c)
            put(a, 90, y + 170, f"{v} m", 170, WHITE, seg(q, 0.6, 1), "l")
        x = 60 + 870 * 0.75
        q = seg(u, 0.55, 0.7)
        if q > 0:
            line(a, [(x + 10, 280), (x + 10 + 200 * q, 280)], CORAL, 20, 1, DASH)
            put(a, 930, 430, "500 m 足りない", 92, CORAL, q, "r")
        plane(a, 80 + 800 * u, 940, 0.9, 0)
        return a
    if j == 3:
        put(a, 490, 160, "34年間", 260, MINT)
        q = seg(u, 0.05, 0.5)
        line(a, [(80, 760), (920, 760)], GREY, 12, halo=False)
        line(a, [(80, 760), (80 + 840 * max(q, 0.01), 760)], MINT, 20, halo=False)
        for i in range(35):
            if i / 34 <= q:
                box(a, 80 + 840 * i / 34 - 4, 730, 80 + 840 * i / 34 + 4, 790, MINT)
        put(a, 60, 880, "1979年", 110, WHITE, 1, "l")
        put(a, 940, 880, "2013年", 110, WHITE, seg(u, 0.4, 0.5), "r")
        for k in range(3):
            plane(a, (u * 900 + 380 * k) % 1200 - 100, 560 - 60 * k + 12 * math.sin(u * 14 + k), 1.2, 8)
        return a
    if j == 4:
        cam = drift(fit(124.07, 24.32, 124.35, 24.62, (30, 60, 950, 1020)), u, 0.05)
        a = land(cam, {"沖縄県": LAND})
        o, n = xy(cam, (124.1872, 24.3447)), xy(cam, (124.2458, 24.3964))
        pin(a, o, "昔", -10, 100, 110, GREY)
        arrow(a, o + [40, -36], n + [-46, 40], WHITE, 16, seg(u, 0.1, 0.35))
        pulse(a, n, u, MINT, 52)
        pin(a, n, "2013年", 0, -120, 130, MINT, seg(u, 0.3, 0.42))
        put(a, 490, 110, "新しい石垣空港", 110, WHITE)
        put(a, 40, 330, "2000 m", 170, MINT, seg(u, 0.45, 0.57), "l")
        return a
    for i in range(18):
        x, y = 60 + 310 * (i % 3), 300 + 92 * (i // 3)
        on = int(u * 40) % 18 == i
        strip(a, y, x, x + 260, MINT if on else LAND)
    put(a, 490, 110, "引っ越した空港", 120, WHITE)
    put(a, 60, 940, "18か所", 170, MINT, 1, "l")
    ask(a, 800, 900, 280, WHITE, seg(u, 0.2, 0.35), u)
    return a
