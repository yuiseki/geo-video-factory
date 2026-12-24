"""国道を番号順に走る、いちばん短い国道、海の上の国道58号。根拠は projects/_ideas/national-routes-in-order/research/findings.md。"""

from kit import *

D = HERE / "out/data"
C_NENPO = "長さ：国土交通省「道路統計年報 2025」"
C_RUN = "国土交通省「道路統計年報 2025」と OpenStreetMap から計算"
C_MAP = f"国道：{OSM} ／ 県の形：国勢調査の境界データ"
S_NENPO = "国道の長さ　国土交通省「道路統計年報 2025」表26（2024年3月31日時点） https://www.mlit.go.jp/road/ir/ir-data/tokei-nen/2025/nenpo02.html"
S_LAW = "起点と終点　一般国道の路線を指定する政令 https://laws.e-gov.go.jp/law/340CO0000000058"

WORKS = {
    "in-order-all": dict(
        title="もしも国道を1号から番号順に全部走ったら、地球を何周する？",
        sub="全国の国道 ｜ 459本",
        head="番号順に走ったら？",
        lines=[
            ("もしも、国道を番号順に全部走ったら、地球を何周するでしょうか？", "国道を番号順に|地球を何周する？", C_MAP),
            ("いちばん早く着く道でつなぐと、およそ4周、16万キロです。", "地球およそ4周|約16万キロ", C_RUN),
            ("国道を走るより、次の国道へ向かう移動のほうが、長くなります。", "国道を走るより|移動のほうが長い", C_RUN),
            ("沖縄で終わる国道の、次の番号が、北海道で始まることもあります。", "沖縄の次の番号が|北海道で始まる", C_MAP),
            ("番号を気にせず、賢い順番で走れば、2周もかかりません。", "賢い順番なら|2周もかからない", C_RUN),
            ("では、日本でいちばん短い国道は、何メートルでしょうか？", "いちばん短い国道|何メートル？", C_NENPO),
        ],
        basis=["確かめた事実 (459 路線)", "合計の幅 (約 16 万 km、4.00〜4.13 周)", "計算の結果 (つなぎ 98,929 km、国道 66,557 km)",
               "計算の結果 (390→391 那覇市→釧路市 3,265 km)", "計算の結果 (賢い順番 1.83 周)", "trivia 17 (もう 1 本で答える)"],
        note="「次の国道へは、いちばん早く着く道で行く」と数えた値。最も短い道で行くと約3.7周。概要欄に書いた。",
        description=f"""国道1号から507号まで、459本の国道を番号順に走ると何キロになるかを計算しました。国道そのものが約6万7000km、次の国道へ向かう移動が約9万9000km、合わせて約16万kmで、地球およそ4周です。

次の国道へは、高速道路やフェリーも使って、いちばん早く着く道で行くことにしました。距離がいちばん短い道で行くと、およそ3.7周です。国道の長さには、ほかの国道と重なる区間や、海の上の区間も入ります。賢い順番の値は、順番も走る向きも自由にして、計算で見つけたいちばん短いもので約7万3000km、およそ1.8周です。地図の線は、移動の始まりと終わりを直線で結んだものです。

出典・素材
{S_NENPO}
{S_LAW}
国道の形　{S_OSM}
{S_PREF}""",
    ),
    "shortest-route": dict(
        title="日本でいちばん短い国道は、何メートル？",
        sub="兵庫県神戸市 ｜ 国道の長さ",
        head="何メートルの国道？",
        lines=[
            ("日本でいちばん短い国道は、何メートルでしょうか？", "日本でいちばん短い|国道は何メートル？", "模式図"),
            ("神戸港の国道174号で、およそ190メートルです。", "神戸港の174号|約190メートル", C_NENPO),
            ("2番目は、山口県の岩国空港から始まる国道です。", "2番目は岩国空港|360メートル", C_NENPO),
            ("港や空港は、国道の出発点にできるので、短い国道も生まれます。", "港や空港から|国道が始められる", "国土交通省「道の相談室」 ／ 模式図"),
            ("東京から青森までの4号は、174号の4000倍を超えます。", "4号は約840キロ|174号の4000倍超", f"長さ：国土交通省「道路統計年報 2025」 ／ {OSM}"),
            ("では、海の上まで数えると、いちばん長い国道は、なんごうでしょうか？", "海の上も数えたら|いちばん長いのは？", "模式図"),
        ],
        basis=["trivia 17", "trivia 17 (年報 189 m)", "trivia 17 (189号 360 m)", "trivia 18 (港や飛行場は起点の条件の 1 つ)",
               "trivia 3 (838.7 km。838.7 / 0.189 = 4,437 倍)", "trivia 3 (もう 1 本で答える)"],
        note="",
        description=f"""日本でいちばん短い国道は、神戸港から始まる国道174号で、道路統計年報では189mです。2番目は岩国空港の189号で360m、3番目は東京港の130号で480mです。

国道の起点になれる場所は法律で決まっていて、重要な港や飛行場もその1つです。4号の長さは838.7km（ほかの国道と重なる区間を含む総延長）です。港と道の絵は模式図です。

出典・素材
{S_NENPO}
国道の条件　国土交通省「道の相談室」 https://www.mlit.go.jp/road/soudan/soudan_01a_03.html
国道の形　{S_OSM}
{S_PREF}""",
    ),
    "route58-sea": dict(
        title="沖縄へ行く国道58号は、なぜ7割が海の上？",
        sub="鹿児島市〜那覇市 ｜ 国道58号",
        head="なぜ海の上に国道？",
        lines=[
            ("沖縄へ行く国道58号は、なぜ、7割が海の上なのでしょうか？", "沖縄への国道58号|なぜ海の上？", C_MAP),
            ("種子島や奄美大島の道も、1本の国道にまとめたからです。", "3つの島の道を|1本の国道にした", C_MAP),
            ("およそ880キロのうち、610キロほどが、海の上です。", "約880キロのうち|約610キロが海", C_NENPO),
            ("海も数えると、東京から青森までの4号より長く、日本一です。", "海も数えると|4号を抜いて1位", C_NENPO),
            ("新潟県の350号も、佐渡島を通って、海を2回渡ります。", "海を渡る国道24本|佐渡島を通る道も", f"本数：国土交通省「道路統計年報 2025」 ／ {OSM}"),
            ("では、あなたの家の近くの国道は、どこで始まって、どこで終わりますか？", "近くの国道は|どこからどこまで？", "模式図"),
        ],
        basis=["trivia 3 (609.5 / 881.9 km、69 %)", "政令の別表 (鹿児島市、西之表市、名瀬市、瀬戸内町、国頭村、那覇市)", "trivia 3", "trivia 3 (4号 838.7 km)",
               "trivia 4、5", "見た人への問い"],
        note="",
        description=f"""鹿児島市から那覇市までの国道58号は、総延長881.9kmのうち609.5km、およそ7割が海の上です。種子島、奄美大島、沖縄本島の道を、1本の国道として指定しているためです。

海の上も数えると、4号の838.7kmを抜いて日本一長い国道になります。実際に車が走れる長さでは、4号が一番です。海上区間がある国道は24本で、合わせて1,953kmです。地図の海の上の線は、島の道の端を直線で結んだものです。

出典・素材
{S_NENPO}
{S_LAW}
国道の形　{S_OSM}
{S_PREF}""",
    ),
}


@lru_cache(None)
def data(name):
    return json.loads((D / f"national-routes-in-order-{name}.json").read_text())


ALL = fit(123.8, 24.0, 146.0, 45.6, (40, 60, 950, 1030))


def shield(a, x, y, s, num, q=1.0, color=WATER):
    """国道の標識 (角の丸い逆三角形) と番号。s は幅。"""
    if q <= 0.02:
        return
    s *= q
    c = [(x - s * 0.40, y - s * 0.32), (x + s * 0.40, y - s * 0.32), (x, y + s * 0.40)]
    for r_, col in ((0.135, WHITE), (0.105, color)):
        for p in c:
            dot(a, *p, s * r_, col, 0)
        for p, w in zip(c, c[1:] + c[:1]):
            line(a, [p, w], col, max(2, round(2 * s * r_)), halo=False)
        poly(a, c, col)
    if q > 0.9:
        put(a, x, y - s * 0.1, num, int(s * (0.36 if len(str(num)) < 3 else 0.31)), WHITE)


def net(cam, key="net", color=GREY, w=3):
    a = land(cam)
    for p in data("net"):
        line(a, xy(cam, p), color, w, halo=False)
    return a


@lru_cache(1)
def base():
    return net(ALL)


def legs(a, f0, f1, color=MINT):
    """番号順の移動の線 (始まりと終わりを直線で結ぶ)。"""
    g = data("legs")
    n0, n1 = f0 * len(g), f1 * len(g)
    for i, (_, p, q, _) in enumerate(g):
        if n0 <= i < n1:
            line(a, xy(ALL, [p, q]), color if n1 - i < 25 else mix(color, BG, 0.45), 5 if n1 - i < 25 else 2, halo=False)


def globe(a, x, y, s, u, laps, color=MINT, q=1.0):
    """丸い地球と、まわりを laps 周する線。"""
    dot(a, x, y, s, WATER, 0)
    for k in (-0.55, 0, 0.55):
        h = s * math.sqrt(1 - k * k)
        line(a, [(x - h, y + s * k), (x + h, y + s * k)], mix(WATER, WHITE, 0.25), 4, halo=False)
    for k in (0.35, 0.8):
        t = np.linspace(0, 2 * np.pi, 80)
        line(a, np.stack([x + s * k * np.cos(t), y + s * np.sin(t)], 1), mix(WATER, WHITE, 0.25), 4, halo=False)
    n = laps * max(q, 0.01)
    t = np.linspace(0, n, max(3, int(80 * n)))
    r_ = s * (1.14 + 0.115 * t)
    p = np.stack([x + r_ * np.sin(2 * np.pi * t), y - r_ * np.cos(2 * np.pi * t)], 1)
    line(a, p, color, 15, halo=False)
    dot(a, *p[-1], 24, WHITE)
    f = (u * 3) % 1
    if q >= 1:
        dot(a, *cut(p, 0, max(f, 0.01))[-1], 18, WHITE)


def road(a, y, x0=0, x1=1080, h=150, u=0.0):
    """上から見た道。白い点線が流れる。"""
    box(a, x0, y - h / 2, x1, y + h / 2, LAND)
    for i in range(-1, int((x1 - x0) / 110) + 1):
        x = x0 + 110 * i + (u * 440) % 110
        box(a, max(x, x0), y - 6, min(x + 60, x1), y + 6, WHITE)


def crane(a, x, y, s=1.0, color=CORAL):
    """港の荷物を上げ下げする機械。"""
    for d in (-60, 60):
        line(a, [(x + d * s, y), (x + d * s, y - 230 * s)], color, int(16 * s))
    line(a, [(x - 200 * s, y - 230 * s), (x + 130 * s, y - 230 * s)], color, int(20 * s))
    line(a, [(x, y - 330 * s), (x - 190 * s, y - 232 * s)], color, int(9 * s))
    line(a, [(x, y - 330 * s), (x, y - 230 * s)], color, int(14 * s))
    line(a, [(x - 150 * s, y - 228 * s), (x - 150 * s, y - 130 * s)], WHITE, int(7 * s))
    box(a, x - 185 * s, y - 130 * s, x - 115 * s, y - 85 * s, MINT)


def in_order_all(j, u):
    if j == 0:
        a = base().copy()
        legs(a, 0, u * 0.9)
        shield(a, 270, 280, 400, max(1, int(data("legs")[min(457, int(u * 0.9 * 458))][0])))
        return a
    if j == 1:
        a = blank()
        globe(a, 340, 590, 170, u, 4, q=seg(u, 0.05, 0.5))
        put(a, 725, 420, "約", 130, WHITE)
        put(a, 800, 590, "4周", 200, MINT, seg(u, 0.2, 0.3))
        put(a, 490, 120, "約16万キロ", 150, WHITE, seg(u, 0.5, 0.62))
        return a
    if j == 2:
        a = blank()
        hbars(a, u, [("国道", 66557, "6万7千km", ICE), ("移動", 98929, "9万9千km", MINT)], y0=230, step=400, h=170, size=120, word=110)
        for i, (v, y) in enumerate(((66557, 230), (98929, 630))):
            x = 60 + 870 * v / 98929
            car(a, 60 + (x - 60) * ((u * 1.5 + 0.4 * i) % 1) * 0.86 + 90, y + 210, 1.0, CORAL)
        return a
    if j == 3:
        a = base().copy()
        n, k = xy(ALL, (127.68, 26.21)), xy(ALL, (144.38, 42.98))
        c = (n + k) / 2 + np.array([110, 90])
        t = np.linspace(0, 1, 60)[:, None]
        p = (1 - t) ** 2 * n + 2 * t * (1 - t) * c + t * t * k
        q = seg(u, 0.1, 0.5)
        line(a, p, MINT, 14, q)
        if q >= 1:
            run(a, p, (u - 0.5) * 2.2 % 1)
        shield(a, 180, 700, 250, 390)
        shield(a, 700, 130, 250, 391, seg(u, 0.35, 0.5))
        put(a, 610, 880, "3265キロ", 160, MINT, seg(u, 0.5, 0.6))
        return a
    if j == 4:
        a = blank()
        globe(a, 255, 460, 120, u, 4, CORAL, seg(u, 0, 0.3))
        globe(a, 735, 460, 120, u, 1.83, MINT, seg(u, 0.25, 0.5))
        put(a, 255, 130, "番号順", 100, WHITE)
        put(a, 735, 130, "賢い順番", 100, WHITE)
        put(a, 255, 850, "約4周", 130, CORAL, seg(u, 0.25, 0.35))
        put(a, 735, 850, "約1.8周", 116, MINT, seg(u, 0.45, 0.55))
        return a
    a = blank()
    road(a, 800, 300, 680, 170, u)
    shield(a, 490, 330, 460, "？")
    for x, d in ((300, 1), (680, -1)):
        k = 10 * math.sin(u * 20) * d
        line(a, [(x + k, 660), (x + k, 940)], CORAL, 16)
    arrow(a, (490, 965), (310, 965), WHITE, 12)
    arrow(a, (490, 965), (670, 965), WHITE, 12)
    return a


def shortest_route(j, u):
    if j == 0:
        a = blank()
        road(a, 640, 0, 1080, 230, u)
        q = seg(u, 0, 0.4)
        for x in (490 - 330 * q, 490 + 330 * q):
            line(a, [(x, 480), (x, 800)], CORAL, 18)
        car(a, 150 + 700 * u, 640, 1.2, MINT)
        put(a, 490, 890, "何メートル？", 140, WHITE)
        shield(a, 490, 240, 380, "？")
        return a
    if j == 1:
        a = blank()
        waves(a, 800, u, bottom=1080)
        box(a, 330, 770, 1080, 1080, LAND)
        ship(a, 165, 805, 0.95)
        crane(a, 470, 770, 0.75, GREY)
        line(a, [(420, 900), (420 + 480 * seg(u, 0.1, 0.45), 900)], MINT, 40, halo=False)
        car(a, 480 + 330 * ((u * 1.4) % 1), 900, 0.6)
        shield(a, 790, 560, 270, 174)
        number(a, u, 190, "m", 190, 330, pre="約", end=0.45)
        return a
    if j == 2:
        a = blank()
        hbars(a, u, [("神戸港", 189, "約190m", MINT), ("岩国空港", 360, "360m", WHITE), ("東京港", 480, "480m", GREY)], y0=130, step=320, h=110, size=110, word=92)
        plane(a, 100 + 1000 * u, 545 - 60 * u, 0.7, 4)
        return a
    if j == 3:
        a = blank()
        waves(a, 830, u)
        box(a, 300, 800, 1080, 1080, LAND)
        crane(a, 430, 800, 0.9)
        ship(a, 150 + 20 * math.sin(u * 5), 840, 0.8)
        box(a, 0, 95, 1080, 215, mix(LAND, WHITE, 0.12))
        for i in range(-1, 11):
            x = 110 * i + (u * 500) % 110
            box(a, x, 150, x + 60, 160, WHITE)
        put(a, 60, 300, "大きな道", 92, WHITE, 1, "l")
        line(a, [(800, 810), (800, 215)], MINT, 80, seg(u, 0.1, 0.45), halo=False)
        put(a, 690, 900, "港が出発点", 110, WHITE)
        shield(a, 800, 520, 250, 174, seg(u, 0.4, 0.55))
        car(a, 800, 790 - 480 * seg(u, 0.6, 1), 0.8)
        return a
    if j == 4:
        cam = drift(EAST, u, 0.05)
        a = land(cam)
        g = data("lines")["4"]
        q = seg(u, 0.05, 0.5)
        lo, hi = 35.68, 40.83
        for p in g:
            p = [x for x in p if x[1] <= lo + (hi - lo) * q]
            if len(p) > 1:
                line(a, xy(cam, p), MINT, 13, halo=False)
        put(a, *(xy(cam, (139.77, 35.68)) + [-60, 20]), "東京", 92, WHITE, 1, "r")
        put(a, *(xy(cam, (140.75, 40.82)) + [50, -40]), "青森", 92, WHITE, 1, "l")
        shield(a, 230, 260, 330, 4)
        put(a, 60, 560, "4000", 180, MINT, seg(u, 0.5, 0.6), "l")
        put(a, 60, 720, "倍を超える", 84, WHITE, seg(u, 0.55, 0.65), "l")
        return a
    a = blank()
    waves(a, 700, u, h=20)
    line(a, [(0, 720), (1080, 720)], WHITE, 14, dash=(60, 45), halo=False)
    ship(a, 200 + 560 * u, 690, 1.3)
    shield(a, 490, 300, 430, "？")
    put(a, 490, 900, "何号？", 170, WHITE)
    return a


ISLE = [("種子島", (130.98, 30.55)), ("奄美大島", (129.4, 28.3)), ("沖縄本島", (127.95, 26.6))]


def seventy(a, cam, q=1.0):
    """国道58号。陸は実線、海は点線で、北から南へ伸びる。"""
    g = [p if p[0][1] > p[-1][1] else p[::-1] for p in data("lines")["58"] if np.hypot(*np.subtract(p[0], p[-1])) > 0.05]
    g.sort(key=lambda p: -p[0][1])
    south = 31.6 - 5.45 * q
    for p, n in zip(g, g[1:]):
        if n[0][1] < p[-1][1] - 0.02:
            f = seg(31.6 - south, 31.6 - p[-1][1], 31.6 - n[0][1])
            line(a, xy(cam, [p[-1], n[0]]), ICE, 11, f, DASH)
    for p in g:
        p = [x for x in p if x[1] >= south]
        if len(p) > 1:
            line(a, xy(cam, p), MINT, 17)


def route58_sea(j, u):
    wide = fit(126.4, 26.0, 131.8, 32.4, (60, 60, 940, 1030))
    if j == 0:
        cam = drift(wide, u, 0.05)
        a = land(cam)
        seventy(a, cam, seg(u, 0, 0.7))
        shield(a, 190, 480, 310, 58)
        put(a, *(xy(cam, (130.55, 31.6)) + [-70, -10]), "鹿児島", 92, WHITE, 1, "r")
        put(a, *(xy(cam, (127.68, 26.21)) + [60, 0]), "沖縄", 100, WHITE, 1, "l")
        ask(a, 780, 640, 340, WHITE, seg(u, 0.3, 0.45), u)
        return a
    if j == 1:
        cam = drift(wide, u + 1, 0.05)
        a = land(cam)
        seventy(a, cam)
        for i, (n, p) in enumerate(ISLE):
            x = xy(cam, p)
            q = seg(u, 0.05 + 0.15 * i, 0.17 + 0.15 * i)
            ring(a, *x, 75 * q, CORAL, 9)
            put(a, x[0] + (-105 if i == 0 else 105), x[1], n, 100, WHITE, q, "r" if i == 0 else "l")
        f = (u * 0.9) % 1
        y = 31.4 - 5.1 * f
        k = [(130.6, 31.4), (131.0, 30.6), (129.5, 28.35), (128.1, 26.7), (127.68, 26.25)]
        s = np.interp(y, [p[1] for p in k[::-1]], [p[0] for p in k[::-1]])
        dot(a, *xy(cam, (s, y)), 17, WHITE)
        return a
    if j == 2:
        a = blank()
        x0, x1 = 60, 930
        m = x0 + (x1 - x0) * 272.4 / 881.9
        waves(a, 660, u, h=12, bottom=850)
        box(a, 0, 600, m, 850, GREEN)
        box(a, x1, 600, 1080, 850, BG)
        box(a, 0, 600, x0, 850, BG)
        put(a, (x0 + m) / 2, 940, "陸", 120, WHITE)
        put(a, (m + x1) / 2, 940, "海", 120, ICE)
        car(a, x0 + 95 + (m - x0 - 190) * ((u * 1.3) % 1), 604, 0.9)
        ship(a, m + 120 + (x1 - m - 260) * u, 665, 0.9)
        number(a, u, 610, "km", 200, 300, ICE, pre="約", end=0.45)
        put(a, 490, 425, "海の上の長さ", 84, WHITE)
        return a
    if j == 3:
        a = blank()
        big = seg(u, 0.05, 0.5)
        for x, n, land_, sea, c in ((270, 58, 272.4, 609.5, "882km"), (710, 4, 838.7, 0, "839km")):
            k = 590 / 881.9
            h1 = land_ * k * min(1, big * 2 if n == 58 else big)
            box(a, x - 120, 860 - h1, x + 120, 860, GREEN)
            h2 = sea * k * max(0, big * 2 - 1)
            box(a, x - 120, 860 - h1 - h2, x + 120, 860 - h1, WATER)
            put(a, x, 200, c, 120, MINT if n == 58 else WHITE, seg(u, 0.45, 0.6))
            put(a, x, 945, f"{n}号", 120, WHITE)
        line(a, [(60, 860), (930, 860)], GREY, 7, halo=False)
        put(a, 270, 780, "陸", 84, WHITE)
        put(a, 710, 780, "陸", 84, WHITE)
        put(a, 270, 480, "海", 84, WHITE, seg(u, 0.4, 0.5))
        put(a, 490, 75, "海も数えた長さ", 72, WHITE)
        if u > 0.6:
            y = 860 - 590 * ((u - 0.6) * 2.4 % 1)
            dot(a, 270, y, 16, WHITE)
            dot(a, 710, y, 16, WHITE)
        return a
    if j == 4:
        cam = drift(fit(137.7, 36.95, 139.4, 38.45, (60, 60, 940, 1010)), u, 0.05)
        a = land(cam, {"新潟県": HIGH})
        p = xy(cam, [(139.06, 37.92), (138.43, 38.08), (138.32, 37.98), (138.28, 37.82), (138.25, 37.17)])
        q = seg(u, 0.05, 0.5)
        line(a, p[:2], ICE, 13, seg(q, 0, 0.4), DASH)
        line(a, p[1:4], MINT, 17, seg(q, 0.4, 0.6))
        line(a, p[3:], ICE, 13, seg(q, 0.6, 1), DASH)
        ship(a, *(p[0] + (p[1] - p[0]) * ((u * 1.2) % 1) + [0, 0]), 0.55)
        put(a, *(xy(cam, (138.3, 38.03)) + [-100, -110]), "佐渡島", 110, WHITE)
        shield(a, 200, 640, 290, 350)
        put(a, 860, 120, "24本", 170, MINT, seg(u, 0.1, 0.25))
        return a
    a = blank()
    k = 30 * math.sin(u * 6)
    p = np.array([(120 + 740 * t, 820 + 90 * math.sin(t * 6.3)) for t in np.linspace(0, 1, 60)])
    line(a, p, LAND, 80)
    line(a, p, WHITE, 8, dash=(40, 30), halo=False)
    f = 0.5 + 0.42 * math.sin(u * 7)
    c = cut(p, 0, f)[-1]
    car(a, c[0], c[1] + 10, 0.9)
    for x, n in ((150, "始まり"), (830, "終わり")):
        put(a, x + 30 * (1 if x < 400 else -1), 985, n, 92, WHITE)
        dot(a, x, 820, 24, CORAL)
    shield(a, 490, 380 + k * 0.3, 520, "？")
    return a
