"""製鉄所の土地のスペースワールド、バブルの前後のテーマパーク。根拠は projects/_ideas/vanished-theme-parks/research/findings.md。"""

import csv

from kit import *

DIMMED = "#6b6872"
C_DIET = "国会会議録 1996年5月17日 衆議院商工委員会"
C_JOB = "国会会議録、日本経済新聞、日本製鉄の年表"
C_SITE = f"{OSM} ／ 敷地の形はいまの店の区画"
C_LIST = "この企画の61か所の一覧 (2026年12月)"
C_LISTM = f"一覧：この企画 ／ {C_PREF}"

WORKS = {
    "steel-to-space": dict(
        probe="C1",
        title="北九州のスペースワールドは、なぜ製鉄所の土地にできた？",
        sub="福岡県北九州市 ｜ 1990年に開園",
        head="なぜ製鉄所の土地に？",
        lines=[
            ("北九州のスペースワールドは、なぜ、製鉄所の土地にできたのでしょうか？", "スペースワールド|なぜ製鉄所の土地に？", "国会会議録、日本経済新聞"),
            ("製鉄所の仕事が減って、会社が、新しい仕事を探していたからです。", "製鉄の仕事が減り|新しい仕事を探した", C_JOB),
            ("会社の人は、10年で2万4500人減ったと、国会で言われました。", "働く人は10年で|2万4500人減", C_DIET),
            ("1990年、空いた三角の土地に、宇宙の遊園地ができました。", "空いた三角の土地に|宇宙の遊園地", C_SITE),
            ("遊園地が閉じたあと、同じ三角の土地は、大きな店になりました。", "同じ三角の土地が|今度は大きな店に", C_SITE),
            ("では、同じころにできたテーマパークは、いくつ残っているでしょうか？", "同じころの仲間は|いくつ残った？", C_LIST),
        ],
        basis=[
            "なぜ一斉にできたか (工場の後の仕事)、parks.csv のスペースワールドの行",
            "国会 1996-05-17 (設備を廃棄した跡地に造った)、日経 2018-01-01 (遊休地、多角化路線の象徴)、日本製鉄 八幡の年表 (1987年 複合経営の中期ビジョン、1988年 高炉が一基に)",
            "国会 1996-05-17: 6万3800人から3万9300人へ、2万4500人 (1986年3月から1996年3月)",
            "parks.csv 1990-04-22 開園。三角の土地は 06_aerial_1.png とOSMの区画",
            "parks.csv 2018-01-01 閉園、大きな店。親の点検の 3 つの姿",
            "答えは parks-left で答える (61 か所のうち 29)",
        ],
        note="2万4500人は会社全体の数で、北九州だけではない。国会で議員が述べた数なので「国会で」と付けた。",
        description=f"""北九州市のスペースワールドは、製鉄所の設備がなくなった土地に、1990年に開いたテーマパークです。2017年の終わりに営業を終え、跡地は大きな店になりました。

2万4500人は、1986年3月から1996年3月に、新日本製鉄の会社全体で減った人数として、国会で議員が述べた数です。北九州市だけの数ではありません。三角の形は、いまの店の区画です。昔の敷地と細かい所は違うことがあります。

出典・素材
国会会議録　1996年5月17日 衆議院商工委員会 https://kokkai.ndl.go.jp/txt/113604461X01019960517/36
日本経済新聞　2018年1月1日
日本製鉄 九州製鉄所八幡地区の年表 https://www.nipponsteel.com/works/kyushu/yawata/history/history5.html
地図　{S_OSM}""",
    ),
    "parks-left": dict(
        title="バブルの前後に開いたテーマパーク61か所、いくつ残った？",
        sub="1983年から1999年に開いた61か所",
        head="いくつ残っている？",
        lines=[
            ("バブルの前後に開いたテーマパークは、いくつ残っているでしょうか？", "バブルの前後に開園|いくつ残った？", C_LIST),
            ("調べた61か所では、29か所が続いていました。およそ半分です。", "61か所のうち|29か所が続く", C_LISTM),
            ("閉じた28か所のうち、22は、2009年までの12年間でした。", "閉じた28のうち|22がこの12年", C_LIST),
            ("昔の日本がテーマの所は、10か所のうち、9か所が残りました。", "テーマが昔の日本|10のうち9が残る", C_LIST),
            ("ニュージーランドがテーマの村は、4か所とも、閉じました。", "ニュージーランドは|4か所とも閉園", C_LIST),
            ("あなたが子どもの頃に行った遊園地は、いくつ残っていますか？", "あなたが行った所は|いくつ残っている？", C_LIST),
        ],
        basis=[
            "決め方 (1983-04-01 から 1999-12-31)",
            "答え: 61 か所。残った 29、一部だけ 3、閉じた 28、休業中 1",
            "開いた年と、続いた長さ: 閉じた 28 のうち 22 が 1998 から 2009 年",
            "テーマ: 昔の日本 9/10 (休業中の 1 か所を除く)",
            "テーマ: ニュージーランド村は 4 か所すべて閉じた",
            "問い",
        ],
        note="2026年12月24日の時点の数。伊勢の休業中の1か所と、有田の計画は、公開の直前に見直す。61のうち14は二次資料だけ。",
        description=f"""1983年4月から1999年の終わりまでに開いたテーマパークを61か所調べ、2026年12月の時点で続いているかを数えました。続いているのは29か所、一部だけ残るのが3か所、閉じたのが28か所、休業中が1か所です。名前や会社が変わって続く所も「残った」に入れました。

全国の全部の名簿は見つかっていないので、小さな所の漏れがあります。「日本のテーマパークの半分」という意味ではありません。昔の日本がテーマの所は、休業中の1か所を除いて数えました。

出典・素材
各施設の公式サイト、国会会議録、新聞、自治体の資料から作った一覧
{S_PREF}""",
    ),
}


@lru_cache(1)
def site():
    return json.loads((HERE / "out/data/vanished-theme-parks-yahata.json").read_text())


@lru_cache(1)
def parks():
    rows = csv.DictReader((IDEAS / "vanished-theme-parks/trial/parks.csv").open())
    return [r for r in rows if r["list"] == "A"]


def works_(a, x, y, s, u, smoke=1.0, color=GREY):
    """製鉄所: 高炉と煙突と、のこぎり屋根の工場。"""
    for i, (dx, h) in enumerate(((-170, 330), (-95, 410), (-20, 360))):
        if smoke > 0.02:
            for k in range(4):
                t = (u * 1.6 + k / 4 + i * 0.13) % 1
                dot(a, x + (dx + 90 * t) * s, y - (h + 30 + 130 * t) * s, (18 + 34 * t) * s * smoke, mix(GREY, BG, 0.35 + 0.5 * t), 0)
        poly(a, [(x + (dx - 20) * s, y), (x + (dx + 20) * s, y), (x + (dx + 13) * s, y - h * s), (x + (dx - 13) * s, y - h * s)], color)
        box(a, x + (dx - 15) * s, y - (h - 25) * s, x + (dx + 15) * s, y - (h - 50) * s, CORAL)
    for k in range(3):
        x0 = x + (20 + 80 * k) * s
        poly(a, [(x0, y), (x0 + 80 * s, y), (x0 + 80 * s, y - 130 * s), (x0, y - 190 * s)], mix(color, BG, 0.3))
        box(a, x0 + 18 * s, y - 80 * s, x0 + 60 * s, y - 40 * s, BG)
    box(a, x - 215 * s, y - 95 * s, x + 25 * s, y, mix(color, BG, 0.45))


def rocket(a, x, y, s, color=MINT):
    poly(a, [(x - 42 * s, y), (x + 42 * s, y), (x + 42 * s, y - 220 * s), (x + 24 * s, y - 295 * s), (x, y - 330 * s), (x - 24 * s, y - 295 * s), (x - 42 * s, y - 220 * s)], WHITE)
    for d in (-1, 1):
        poly(a, [(x + d * 40 * s, y - 120 * s), (x + d * 95 * s, y - 10 * s), (x + d * 95 * s, y + 20 * s), (x + d * 40 * s, y - 10 * s)], color)
    dot(a, x, y - 210 * s, 21 * s, ICE, 6)
    box(a, x - 42 * s, y - 105 * s, x + 42 * s, y - 85 * s, color)


def wheel(a, x, y, r0, t, color=MINT, w=12):
    """観覧車。y は軸の高さ。"""
    for d in (-1, 1):
        line(a, [(x, y), (x + d * r0 * 0.55, y + r0 * 1.3)], GREY, w + 4, halo=False)
    ring(a, x, y, r0, color, w)
    for k in range(10):
        g = t + k * math.pi / 5
        p = (x + r0 * math.cos(g), y + r0 * math.sin(g))
        line(a, [(x, y), p], mix(color, BG, 0.5), max(3, w // 3), halo=False)
    for k in range(10):
        g = t + k * math.pi / 5
        px, py = x + r0 * math.cos(g), y + r0 * math.sin(g)
        dot(a, px, py + r0 * 0.09, r0 * 0.1, (CORAL, ICE, WHITE)[k % 3], 3)
    dot(a, x, y, r0 * 0.09, WHITE, 3)


def triangle(u, fill, q=1.0, edge=None):
    d = site()
    cam = drift(fit(130.8062, 33.8695, 130.8165, 33.8775, (60, 130, 940, 1000)), u, 0.05)
    a = blank()
    box(a, 0, 0, 1080, 1080, mix(LAND, BG, 0.45))
    for p in d["roads"]:
        line(a, xy(cam, p), LAND, 9, halo=False)
    for p in d["rail"]:
        line(a, xy(cam, p), GREY, 4, halo=False)
    for g in d["site"]:
        p = xy(cam, g)
        poly(a, p, LAND)
        poly(a, p, fill, q)
        cv2.polylines(a, [np.round(p * 16).astype(np.int32)], True, rgb(edge or WHITE), 8, cv2.LINE_AA, 4)
    return a, cam


def steel_to_space(j, u):
    a = blank()
    if j == 0:
        box(a, 0, 850, 1080, 1080, LAND)
        works_(a, 270, 850, 1.15, u)
        q = seg(u, 0.1, 0.35)
        rocket(a, 725, 850 - 30 * q - 12 * math.sin(u * 14), 1.25)
        ask(a, 500, 170, 260, WHITE, seg(u, 0.3, 0.42), u)
        put(a, 270, 945, "製鉄所", 104)
        put(a, 725, 945, "宇宙の遊園地", 76, MINT)
        return a
    if j == 1:
        box(a, 0, 850, 1080, 1080, LAND)
        off = seg(u, 0.05, 0.45)
        works_(a, 290, 850, 1.25, u, 1 - off, mix(GREY, LAND, 0.75 * off))
        put(a, 250, 945, "仕事が減る", 92, CORAL, seg(u, 0.1, 0.25))
        arrow(a, (555, 610), (680, 610), WHITE, 22, seg(u, 0.42, 0.58))
        put(a, 790, 600, "？", 260, MINT, seg(u, 0.5, 0.62) * (1 - seg(u, 0.7, 0.78)))
        if u > 0.7:
            rocket(a, 800, 850 - 260 * seg(u, 0.75, 1.1) + 60, 0.85 * seg(u, 0.68, 0.8))
        put(a, 745, 945, "新しい仕事", 84, MINT, seg(u, 0.5, 0.65))
        return a
    if j == 2:
        number(a, u, 24500, "人減", 215, 190, CORAL)
        for i in range(64):
            x, y = 95 + 52 * (i % 16), 490 + 113 * (i // 16)
            gone = i >= 39
            q = seg(u, 0.1 + 0.014 * (i - 39), 0.2 + 0.014 * (i - 39)) if gone else 0
            person(a, x, y + 4 * math.sin(u * 16 + i), 0.66, mix(WHITE, LAND, q))
        put(a, 60, 945, "6万3800人 → 3万9300人", 72, WHITE, seg(u, 0.4, 0.55), "l")
        note(a, "1人の絵で約1000人。1986年から1996年", 60, 1032)
        return a
    if j == 3:
        a, cam = triangle(u, MINT, 0.75 * seg(u, 0.25, 0.5))
        x, y = xy(cam, (130.8116, 33.8730))
        if u < 0.45:
            works_(a, x - 20, y + 60, 0.72 * (1 - seg(u, 0.28, 0.4)) + 0.01, u, 1)
        else:
            q = seg(u, 0.42, 0.58)
            rocket(a, x - 95, y + 95 - 10 * math.sin(u * 16), 0.8 * q)
            wheel(a, x + 105, y + 0, 88 * q, u * 5, WHITE, 8)
        put(a, 60, 110, "1990年", 170, WHITE, seg(u, 0.1, 0.22), "l")
        put(a, 490, 985, "同じ三角の土地", 104, MINT, seg(u, 0.5, 0.65))
        return a
    if j == 4:
        a, cam = triangle(u, MINT, 0.75 * (1 - seg(u, 0.15, 0.4)), WHITE)
        for g in site()["site"]:
            poly(a, xy(cam, g), ICE, 0.75 * seg(u, 0.15, 0.4))
        x, y = xy(cam, (130.8116, 33.8730))
        q = seg(u, 0.3, 0.5)
        box(a, x - 190 * q, y + 90 - 170 * q, x + 190 * q, y + 90, WHITE)
        for k in range(6):  # 店の日よけ
            c = CORAL if k % 2 == 0 else GREY
            box(a, x + (-190 + 63.4 * k) * q, y + 90 - 170 * q, x + (-190 + 63.4 * (k + 1)) * q, y + 90 - 118 * q, c)
        box(a, x - 45 * q, y + 90 - 80 * q, x + 45 * q, y + 90, BG)
        for k in range(3):
            car(a, 1000 - (u * 700 + 330 * k) % 1000, 905, 0.75, (CORAL, MINT, GREY)[k])
        put(a, 490, 120, "いまは大きな店", 120, WHITE, seg(u, 0.35, 0.5))
        return a
    box(a, 0, 880, 1080, 1080, LAND)
    for k, (x, y, s) in enumerate(((165, 640, 115), (490, 570, 165), (815, 640, 115))):
        wheel(a, x, y, s, u * 3 + k, MINT)
    put(a, 490, 170, "いくつ残った？", 128)
    put(a, 490, 965, "61か所を調べた", 104, MINT, seg(u, 0.4, 0.55))
    return a


def parks_left(j, u):
    a = blank()
    if j == 0:
        box(a, 0, 930, 1080, 1080, LAND)
        wheel(a, 400, 560, 285, u * 3.4)
        ask(a, 830, 330, 380, WHITE, seg(u, 0.1, 0.25), u)
        put(a, 490, 1000, "調べた61か所", 104, WHITE, seg(u, 0.3, 0.45))
        return a
    if j == 1:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        n = 0
        for i, r_ in enumerate(sorted(parks(), key=lambda r_: -float(r_["lat"]))):
            on = r_["status"] in ("同じ", "名前か会社が変わった")
            q = seg(u, 0.05 + 0.006 * i, 0.12 + 0.006 * i)
            n += on and q > 0.5
            if q > 0:
                dot(a, *xy(cam, (float(r_["lon"]), float(r_["lat"]))), (17 if on else 11) * q, MINT if on else GREY)
        put(a, 60, 150, f"{n}か所" if n < 29 else "29か所", 190, MINT, 1, "l")
        put(a, 60, 300, "61か所のうち", 84, WHITE, 1, "l")
        put(a, 940, 930, "灰色は閉園など", 60, GREY, seg(u, 0.45, 0.6), "r")
        return a
    if j == 2:
        years_ = [int(r_["closed"][:4]) for r_ in parks() if r_["status"] == "閉じた"]
        x = lambda v: 95 + 24.5 * (v - 1992)  # noqa: E731
        box(a, x(1998) - 13, 330, x(2009) + 13, 850, mix(CORAL, BG, 0.72), seg(u, 0.3, 0.5))
        line(a, [(60, 850), (940, 850)], GREY, 8, halo=False)
        seen = {}
        for i, v in enumerate(sorted(years_)):
            seen[v] = seen.get(v, 0) + 1
            q = seg(u, 0.02 + 0.016 * i, 0.1 + 0.016 * i)
            y = 850 - 95 * (seen[v] - 0.5) - 260 * (1 - q)
            if q > 0:
                box(a, x(v) - 10, y - 42, x(v) + 10, y + 42, CORAL if 1998 <= v <= 2009 else GREY)
        put(a, 60, 135, "22か所", 180, CORAL, seg(u, 0.4, 0.52), "l")
        put(a, 60, 268, "28のうち", 72, WHITE, seg(u, 0.4, 0.52), "l")
        put(a, x(1998), 915, "1998", 84)
        put(a, x(2009) + 20, 915, "2009", 84)
        run(a, np.array([(x(1998), 985), (x(2009), 985)]), (u * 1.5) % 1, CORAL)
        return a
    if j == 3:
        for i in range(10):  # 昔の門
            cx, cy = 135 + 180 * (i % 5), 560 + 300 * (i // 5)
            q = seg(u, 0.04 + 0.04 * i, 0.14 + 0.04 * i)
            c = MINT if i < 9 else GREY
            c = mix(LAND, c, q)
            dy = 6 * math.sin(u * 14 + i) if i < 9 else 0
            for d in (-46, 46):
                box(a, cx + d - 10, cy - 105 + dy, cx + d + 10, cy + 30, c)
            poly(a, [(cx - 88, cy - 95 + dy), (cx + 88, cy - 95 + dy), (cx + 52, cy - 160 + dy), (cx - 52, cy - 160 + dy)], c)
            if i == 9:
                cross(a, cx, cy - 55, 60, CORAL, seg(u, 0.45, 0.58), 18)
        put(a, 60, 180, "9か所", 210, MINT, seg(u, 0.35, 0.47), "l")
        put(a, 60, 320, "10のうち", 84, WHITE, seg(u, 0.35, 0.47), "l")
        put(a, 490, 985, "昔の日本がテーマ", 92, WHITE, seg(u, 0.05, 0.2))
        return a
    if j == 4:
        box(a, 0, 780, 1080, 1080, mix(GREEN, BG, 0.45))
        for i in range(4):  # 羊
            q = seg(u, 0.32 + 0.09 * i, 0.44 + 0.09 * i)
            cx, cy = 150 + 225 * i, 720 + (3 if q > 0.5 else 10) * abs(math.sin(u * 22 + i))
            c = mix(WHITE, DIMMED, q)
            for k in (-38, -14, 18, 42):
                box(a, cx + k - 6, cy, cx + k + 6, 800, GREY)
            for dx, dy, r0 in ((-40, -18, 40), (0, -34, 46), (38, -18, 40), (0, 0, 44)):
                dot(a, cx + dx, cy + dy, r0, c, 0)
            dot(a, cx - 74, cy - 34, 27, mix(GREY, LAND, q), 0)
            dot(a, cx - 82, cy - 40, 5, BG, 0)
        put(a, 490, 210, "4か所とも", 180, CORAL, seg(u, 0.4, 0.55))
        put(a, 490, 400, "閉園", 150, WHITE, seg(u, 0.5, 0.65))
        put(a, 490, 940, "ニュージーランド", 100, WHITE)
        return a
    box(a, 0, 880, 1080, 1080, LAND)
    wheel(a, 690, 540, 215, u * 3, GREY)
    for x, s in ((190, 1.7), (330, 1.15)):
        person(a, x, 885 - 8 * abs(math.sin(u * 14 + x)), s, WHITE if s > 1.2 else MINT)
    put(a, 60, 140, "あなたが行った", 108, WHITE, 1, "l")
    put(a, 60, 270, "遊園地は？", 132, MINT, seg(u, 0.15, 0.3), "l")
    put(a, 490, 975, "いくつ残っている？", 92, WHITE, seg(u, 0.4, 0.55))
    return a
