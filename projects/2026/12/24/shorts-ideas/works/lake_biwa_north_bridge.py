"""琵琶湖大橋の予想の台数と、北の 2.9 km の橋。根拠は projects/_ideas/lake-biwa-north-bridge/research/findings.md。"""

from kit import *

C_CALC = f"{OSM} の道から計算"
C_WIDE = f"湖の幅：{OSM} から計算 ／ 県：国勢調査"
S_ROAD = f"道の時間と湖の幅　{S_OSM} から計算"

WORKS = {
    "biwa-bridge-706": dict(
        title="琵琶湖大橋を渡る車、造る前の予想は1日に何台だった？",
        sub="滋賀県 ｜ 琵琶湖大橋",
        head="予想は1日何台？",
        lines=[
            ("琵琶湖大橋を渡る車。造る前の予想は、1日に何台だったでしょうか？", "琵琶湖大橋の車|予想は1日何台？", "模式図"),
            ("最初の年の予想は、1日に、たったの706台でした。", "最初の年の予想は|1日706台", "関西土木スタイル（阪神高速先進技術研究所）"),
            ("ところが、およそ50年後には、1日に3万3千台あまりが渡りました。", "およそ50年後は|3万3千台あまり", "KURU KURAの記事（道路公社の数字、2012年度）"),
            ("706台と比べると、およそ48倍です。", "706台と比べると|およそ48倍", "最初の年の予想と、2012年度の台数から計算"),
            ("橋があるのは、琵琶湖の幅が、およそ1キロまで狭くなる所です。", "橋がある所は|幅がおよそ1キロ", C_WIDE),
            ("もしも、琵琶湖の北に橋を架けたら、街と街は、近くなるでしょうか？", "もしも北に橋を|架けたら近い？", C_PREF),
        ],
        basis=["前提", "7 節 計画の初年度の交通量 706 台", "7 節 平成 24 年度 33,582 台 (706 台と同じ年の比べ方ではない)", "33,582 ÷ 706 = 47.6", "2 節 琵琶湖大橋の所は約 1.13 km", "もう 1 本で答える"],
        note="",
        description=f"""滋賀県の琵琶湖大橋は、1964年9月に開通しました。計画では、最初の年に渡る車は1日706台の見込みでした。2012年度（平成24年度）には、1日33,582台が渡っています。

706台は最初の年の予想、33,582台は約50年後の実際の台数で、同じ年を比べたものではありません。開通した年の実際の台数は、資料が見つかっていません。橋の所の湖の幅は約1.1kmで、水の上を通る橋の長さは約1.3kmです。

出典・素材
予想の台数　阪神高速先進技術研究所「関西土木スタイル」（参考文献に滋賀県土木部の建設記念誌） https://kansai-doboku-style.com/post-1496/
2012年度の台数　KURU KURA の記事（道路公社の数字を引用） https://kurukura.jp/article/64536-20250319-50/
湖の幅　{S_OSM} から計算
{S_PREF}""",
    ),
    "biwa-north-bridge": dict(
        title="もしも琵琶湖の北に2.9キロの橋を架けたら、街は何分近くなる？",
        sub="滋賀県 ｜ 琵琶湖の北の端",
        head="何分近くなる？",
        lines=[
            ("もしも、琵琶湖の北に2.9キロの橋を架けたら、街は何分近くなる？", "北に2.9kmの橋|何分近くなる？", C_WIDE),
            ("0分です。42組の街で計算しても、近くなりませんでした。", "42組の街で計算|どれも0分", C_CALC),
            ("橋の両側が、どちらも、湖の北の端の、山のそばだからです。", "橋の両側は|どちらも山のそば", "模式図"),
            ("真ん中の橋なら、高島と彦根の間は、76分が24分です。", "真ん中なら|76分が24分に", C_CALC),
            ("ただし、長さはおよそ19キロ。東京湾アクアラインを超えます。", "真ん中の橋は19km|アクアラインより長い", "滋賀県議会 会議録（2024年6月28日） ／ 東日本高速道路"),
            ("あなたの街に、橋を1つ架けるなら、どことどこを、結ぶでしょうか？", "橋を1つ架けるなら|どことどこ？", "模式図"),
        ],
        basis=["2 節 塩津湾の口 2.90 km", "2 節 42 組の街でどれも 0 分", "2 節 両側とも湖の北の端の山側だから", "4 節 高島市役所から彦根駅 76 分が 24 分 (80 km/h の橋)", "6 節 県の例は新旭町と彦根市を結ぶ約 19 km。アクアライン 15.1 km", "次の問い"],
        note="同じ問いの長編が、ほかのチャンネルで 2026-12-20 に出ている。題を「なぜ北に橋が無い」に変えない。",
        description=f"""琵琶湖の北では、塩津湾の口の幅が2.9kmまで狭くなります。橋をかけたとして、湖のまわりの42組の街の時間を計算しましたが、どの組も1分も縮まりませんでした。橋の両側が、湖の北の端の山側だからです。

湖の真ん中の、高島市新旭町と彦根市を結ぶ約19kmの線は、滋賀県が2022年度の調査で仮に置いた例です。時間は、道の種類ごとに仮の速さを置いた計算で、信号や渋滞は入れていません。橋は時速80kmで走るとしました。カーナビの時間とは比べていません。東京湾アクアラインは15.1kmで、海の下のトンネルも含む長さです。

出典・素材
{S_ROAD}
約19kmの例　滋賀県議会 会議録（2024年6月28日 一般質問） https://www.shigaken-gikai.jp/
東京湾アクアラインの長さ　東日本高速道路株式会社
{S_PREF}""",
    ),
}
BRIDGE = [(135.9225, 35.1235), (135.9365, 35.1185)]
NORTH = [(136.1556, 35.4535), (136.1871, 35.4491)]
MID = [(136.062, 35.360), (136.245, 35.283)]
TAKASHIMA, HIKONE = (136.036, 35.353), (136.263, 35.272)
LAKE = fit(135.83, 34.96, 136.33, 35.55, (30, 60, 950, 1050))


def biwa(cam):
    return land(cam, {"滋賀県": "#5d5b62"})


def bridge(a, u, y=640, cars=3, speed=1.0):
    """水の上の、真ん中が高い橋と、走る車。"""
    waves(a, y + 190, u)
    x = np.linspace(-20, 1100, 90)
    f = y - 90 * np.exp(-(((x - 540) / 260) ** 2))
    for k in range(60, 1080, 160):
        yy = float(np.interp(k, x, f))
        box(a, k - 14, yy, k + 14, y + 215, GREY)
    line(a, np.stack([x, f], 1), HIGH, 34, halo=False)
    for i in range(cars):
        k = (u * speed + i / cars) % 1 * 1240 - 80
        car(a, k, float(np.interp(k, x, f)) - 12, 0.75, [CORAL, MINT, ICE][i % 3])
    waves(a, y + 205, u + 0.1, mix(WATER, BG, 0.15))


def biwa_bridge_706(j, u):
    if j == 0:
        a = blank()
        bridge(a, u, 690, 2, 0.7)
        put(a, 490, 130, "琵琶湖大橋", 160, WHITE)
        put(a, 400, 390, "1日", 190, MINT, seg(u, 0.05, 0.2), "r")
        put(a, 430, 390, "？台", 190, WHITE, seg(u, 0.15, 0.3), "l")
        return a
    if j == 1:
        a = blank()
        bridge(a, u, 760, 1, 0.8)
        put(a, 490, 120, "最初の年の予想", 116, WHITE)
        number(a, u, 706, "台", 370, 380, MINT, end=0.35)
        return a
    if j == 2:
        a = blank()
        bridge(a, u, 760, 7, 1.1)
        put(a, 490, 120, "およそ50年後", 124, WHITE)
        number(a, u, 33582, "台", 360, 280, CORAL, end=0.45)
        return a
    if j == 3:
        a = blank()
        put(a, 490, 120, "48倍", 220, MINT, seg(u, 0.2, 0.35))
        n = 1 + int(47 * seg(u, 0.02, 0.5))
        for i in range(48):
            x, y = 90 + 114 * (i % 8), 370 + 115 * (i // 8)
            c = MINT if i == 0 else CORAL if i < n else LAND
            car(a, x + (6 * math.sin(u * 30 + i) if i < n else 0), y, 0.52, c)
        note(a, "最初の年の予想と、2012年度の台数", 60, 1030)
        return a
    if j == 4:
        cam = drift(move(LAKE, fit(135.88, 35.08, 135.99, 35.17, (40, 60, 950, 1050)), seg(u, 0.1, 0.5)), u, 0.04)
        a = biwa(cam)
        line(a, xy(cam, BRIDGE), MINT, 22)
        c = xy(cam, np.mean(BRIDGE, 0))
        pulse(a, c, u, WHITE, 100)
        put(a, 60, 110, "琵琶湖大橋", 130, WHITE, 1, "l")
        put(a, 490, 950, "湖の幅 約1km", 136, MINT, seg(u, 0.45, 0.58))
        return a
    cam = drift(LAKE, u, 0.06)
    a = biwa(cam)
    p = xy(cam, NORTH)
    line(a, xy(cam, BRIDGE), GREY, 14)
    pulse(a, p.mean(0), u, CORAL, 62)
    line(a, p, CORAL, 18)
    put(a, 60, 110, "もしも北に橋を", 116, WHITE, 1, "l")
    ask(a, 800, 800, 330, WHITE, seg(u, 0.1, 0.25), u)
    put(a, *xy(cam, (136.09, 35.27)), "琵琶湖", 110, ICE)
    return a


def clock(a, x, y, r_, minutes, color):
    """分だけ塗った時計。"""
    dot(a, x, y, r_, LAND, 0)
    t = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi * min(minutes, 60) / 60, 100)
    if minutes > 0.5:
        poly(a, np.vstack([[(x, y)], np.stack([x + r_ * np.cos(t), y + r_ * np.sin(t)], 1)]), color)
    ring(a, x, y, r_, WHITE, 10)
    e = t[-1]
    line(a, [(x, y), (x + r_ * 0.82 * math.cos(e), y + r_ * 0.82 * math.sin(e))], WHITE, 14, halo=False)


def biwa_north_bridge(j, u):
    if j == 0:
        cam = drift(move(LAKE, fit(136.09, 35.38, 136.26, 35.52, (30, 60, 950, 1050)), seg(u, 0.05, 0.4)), u, 0.05)
        a = biwa(cam)
        p = xy(cam, NORTH)
        line(a, p, CORAL, 24, seg(u, 0.1, 0.45), DASH)
        put(a, 60, 110, "2.9kmの橋", 150, CORAL, 1, "l")
        ask(a, 800, 830, 330, WHITE, seg(u, 0.4, 0.55), u)
        return a
    if j == 1:
        a = blank()
        put(a, 490, 230, "0分", 380, CORAL, seg(u, 0.05, 0.2))
        n = int(42 * seg(u, 0.1, 0.5))
        k = int(u * 40) % 42
        for i in range(42):
            x, y = 100 + 130 * (i % 7), 500 + 88 * (i // 7)
            c = CORAL if i < n else LAND
            on = i == k
            line(a, [(x - 34, y), (x + 34, y)], c, 8, halo=False)
            for d in (-36, 36):
                dot(a, x + d, y, 19 if on else 14, WHITE if on else c, 0)
        note(a, "点と点は、湖のまわりの街の組", 60, 1025)
        return a
    if j == 2:
        a = blank()
        waves(a, 830, u)
        mountain(a, 90, 1080, 760, 700, GREEN)
        mountain(a, 890, 1080, 760, 740, mix(GREEN, BG, 0.2))
        q = seg(u, 0.05, 0.4)
        line(a, [(300, 745), (680, 745)], CORAL, 26, q, halo=False)
        for x in (400, 490, 580):
            if q > (x - 300) / 380:
                box(a, x - 9, 745, x + 9, 860, CORAL)
        x = 330 + 320 * abs(((u * 1.4) % 2) - 1)
        if q > 0.95:
            car(a, x, 736, 0.6, WHITE)
        for x, y in ((120, 560), (200, 700), (60, 790), (850, 540), (930, 690), (800, 760)):
            tree(a, x, y, 0.7, mix(GREEN, WHITE, 0.2))
        put(a, 60, 130, "山", 190, WHITE, seg(u, 0.35, 0.5), "l")
        put(a, 940, 130, "山", 190, WHITE, seg(u, 0.45, 0.6), "r")
        put(a, 490, 980, "湖の北の端", 116, WHITE)
        return a
    if j == 3:
        a = blank()
        put(a, 490, 110, "高島市から彦根市", 108, WHITE)
        q = seg(u, 0.3, 0.6)
        clock(a, 255, 520, 190, 16, GREY)
        ring(a, 255, 520, 215, GREY, 12)  # 1 周 (60 分) と 16 分
        clock(a, 725, 520, 190, 24 * q, MINT)
        put(a, 255, 815, "76分", 150, GREY)
        put(a, 725, 815, "24分", 150, MINT, seg(u, 0.4, 0.55))
        put(a, 255, 965, "いまの道", 88, WHITE)
        put(a, 725, 965, "橋があれば", 88, WHITE)
        x = 470 + 40 * ((u * 3) % 1)
        arrow(a, (x - 20, 520), (x + 60, 520), WHITE, 14)
        return a
    if j == 4:
        a = blank()
        hbars(a, u, [("真ん中の橋", 19, "19km", MINT), ("アクアライン", 15.1, "15km", GREY)], 230, 400, h=170, size=128, word=72, end=0.45)
        for k, w in ((0, 19), (1, 15.1)):
            f = min((u * 1.1) % 1 * 19 / w, 1)
            if u > 0.45:
                car(a, 100 + (870 * w / 19 - 90) * f, 230 + 400 * k + 210, 0.75, BG)
        return a
    a = blank()
    waves(a, 760, u)
    poly(a, [(0, 640), (270, 660), (330, 1080), (0, 1080)], GREEN)
    poly(a, [(1080, 640), (760, 660), (700, 1080), (1080, 1080)], GREEN)
    house(a, 130, 645, 1.0)
    building(a, 890, 650, 120, 260, GREY)
    q = 0.5 + 0.5 * math.sin(u * 8 - 1.5)
    line(a, [(260, 655), (770, 655)], WHITE, 18, q, DASH, halo=False)
    ask(a, 510, 440, 300, WHITE, 1, u)
    put(a, 60, 130, "橋を1つ架けるなら", 104, WHITE, 1, "l")
    put(a, 60, 260, "どことどこ？", 120, MINT, seg(u, 0.2, 0.35), "l")
    return a
