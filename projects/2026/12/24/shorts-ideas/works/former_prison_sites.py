"""宮崎の四角い公園と、駅から離れた刑務所。根拠は projects/_ideas/former-prison-sites/research/findings.md。"""

import csv

from kit import *

C_MIYA = f"{OSM} ／ 塀：国土地理院の空中写真から読み取り"
C_LIST = "明治43年の監獄の名簿、法務省の各施設の頁"
C_LISTM = f"{C_LIST} ／ {C_PREF}"
C_DIET = "国会会議録 1968年2月28日、1978年3月30日"

WORKS = {
    "miyazaki-park": dict(
        probe="D3",
        title="宮崎駅の近くの公園は、なぜ四角い？",
        sub="宮崎県宮崎市 ｜ 宮崎中央公園",
        head="なぜ公園が四角い？",
        lines=[
            ("宮崎駅の近くの公園は、なぜ、四角い形をしているのでしょうか？", "宮崎駅の近く|なぜ四角い公園？", C_MIYA),
            ("四角い塀に囲まれた、刑務所の跡に、造られたからです。", "四角い塀に囲まれた|刑務所の跡だから", C_LIST),
            ("昔の塀の線は、いまの公園の南側と、ほとんど重なります。", "昔の塀の線と|公園の南側が重なる", C_MIYA),
            ("その場所は、宮崎駅から、まっすぐ測って、400メートルほどです。", "宮崎駅から|およそ400m", f"距離：{OSM} から計算"),
            ("昭和51年に、刑務所は、駅から9キロ先へ、移りました。", "昭和51年に引っ越し|駅から約9km", C_LIST),
            ("では、昔の刑務所は、なぜ、駅から遠くへ引っ越したのでしょうか？", "昔の刑務所は|なぜ遠くへ移った？", C_LIST),
        ],
        basis=[
            "3. 公園 7 の中に宮崎。sites.csv 宮崎: 宮崎中央公園、科学技術館",
            "3. 8. 塀が消えても、敷地の形が残る",
            "8. 宮崎: 塀の線が、いまの公園の区画とほぼ重なる。pair-miyazaki.png と OSM の公園の形では、重なるのは南側",
            "sites.csv 宮崎: station_km_before 0.4",
            "sites.csv 宮崎: left 1976、station_km_after 9.2",
            "答えは prisons-moved で答える",
        ],
        note="塀の線は空中写真からの読み取り。塀と重なるのは公園の南側だけ。駅は約400m離れるので「となり」と言わない。",
        description=f"""宮崎駅の近くにある宮崎中央公園は、1976年（昭和51年）まで刑務所があった場所です。昔の空中写真に写る四角い塀の線を、いまの公園に重ねると、南側の区画とほとんど同じ所にあります。公園の北側は、この塀の外です。

駅からの距離は、いまの宮崎駅からの直線の距離です。昔の塀の線は、空中写真から読み取った見当です。

出典・素材
法務省 宮崎刑務所ほか各施設の案内 https://www.moj.go.jp/kyousei1/
「現行法令輯覧 明治43年」国立国会図書館 https://dl.ndl.go.jp/pid/787419
昔の塀の線　{S_GSI}（空中写真）を見て作成
公園、道、線路　{S_OSM}""",
    ),
    "prisons-moved": dict(
        title="昔の刑務所は、なぜ駅から遠くへ引っ越した？",
        sub="明治43年の名簿に載る56か所",
        head="なぜ遠くへ移った？",
        lines=[
            ("昔の刑務所は、なぜ、駅から遠くへ、引っ越したのでしょうか？", "昔の刑務所は|なぜ遠くへ移った？", C_LIST),
            ("戦後は、街が大きくなり、市が、その土地を使いたいと求めたからです。", "戦後は街が広がり|市が土地を求めた", C_DIET),
            ("明治の名簿に載る56か所のうち、40か所が、別の場所へ移った。", "明治の名簿56のうち|40か所が移った", C_LISTM),
            ("駅からの距離は、真ん中のあたいで、1.8キロから7.2キロになった。", "駅からの距離は|1.8km → 7.2km", f"{C_LIST} ／ {OSM}"),
            ("跡地43か所のうち、25か所は、公園や役所などに変わった。", "跡地43のうち25が|公園や学校や役所", C_LIST),
            ("あなたの街の大きな公園は、昔、何だったのでしょうか？", "あなたの街の公園は|昔、何だった？", C_LIST),
        ],
        basis=[
            "1. 2. 動いた所と、駅からの距離",
            "5. 1978 年、矯正局長: 305 庁のうち約 50 庁が移転の要請を受けている。1968 年、国有財産局長の説明: 市が移転先の土地と建物を用意し、跡地と交換したいという市の言い分",
            "1. 56 か所のうち 40 か所が動いた",
            "2. 前の場所が分かる 39 か所で、中央値は 1.8 km から 7.2 km へ (いまの駅から)",
            "3. 公園、文化施設、役所、体育施設、学校、病院の合計は 25。敷地は 43",
            "問い",
        ],
        note="「どこも、もとは町はずれだった」とは言わない。街の中に造られた所も多い。要請の証言は戦後のもの。戦前に移った18か所の理由には使わない。",
        description=f"""明治43年（1910年）の名簿に載る監獄56か所を追いました。40か所が別の場所へ移り、10か所は同じ場所でいまの刑務所として続いています。4か所は引き継ぐ所がなく終わり、2か所は資料で決められませんでした。

1978年の国会で、法務省の矯正局長は、305の施設のうち、およそ50が移転の要請を受けていると答えています。1968年の国会では、市が移転先を用意して跡地と交換したいという例が説明されました。どちらも戦後の話で、戦前に移った所の理由は、まとめて確かめていません。

距離は、前の場所が分かる39か所の、いまの代表の駅からの直線の距離の中央値です。最初から街の中に造られた所もあり、どこも町はずれだったという意味ではありません。

出典・素材
「現行法令輯覧 明治43年」国立国会図書館 https://dl.ndl.go.jp/pid/787419
法務省 各施設の案内 https://www.moj.go.jp/kyousei1/
国会会議録 1978年3月30日 https://kokkai.ndl.go.jp/txt/108414889X00519780330/61
国会会議録 1968年2月28日 https://kokkai.ndl.go.jp/txt/105814103X00219680228/81
駅の位置　{S_OSM}
{S_PREF}""",
    ),
}
NEAR = fit(131.4325, 31.9120, 131.4367, 31.9150, (40, 210, 940, 1020))


@lru_cache(1)
def miya():
    return json.loads((HERE / "out/data/former-prison-sites-miyazaki.json").read_text())


@lru_cache(1)
def sites():
    return list(csv.DictReader((IDEAS / "former-prison-sites/research/sites.csv").open()))


def wall(a, x, y, w, h, color=GREY, gate=True):
    """れんが積みの塀。左上 (x, y)。"""
    box(a, x, y, x + w, y + h, color)
    dark = mix(color, BG, 0.4)
    n = max(2, int(h // 34))
    for i in range(1, n):
        line(a, [(x, y + h * i / n), (x + w, y + h * i / n)], dark, 4, halo=False)
    for i in range(n):
        for k in range(int(w // 78) + 1):
            gx = x + 78 * k + (39 if i % 2 else 0)
            if x < gx < x + w:
                line(a, [(gx, y + h * i / n), (gx, y + h * (i + 1) / n)], dark, 4, halo=False)
    if gate:
        g = min(120, w * 0.2)
        box(a, x + w / 2 - g / 2, y + h * 0.25, x + w / 2 + g / 2, y + h, dark)


def base(u):
    d = miya()
    cam = drift(NEAR, u, 0.06)
    a = blank()
    for p in d["roads"]:
        line(a, xy(cam, p), LAND, 11, halo=False)
    for p in d["rail"]:
        line(a, xy(cam, p), GREY, 8, halo=False)
    return a, cam, d


def miyazaki_park(j, u):
    if j == 0:
        a, cam, d = base(u)
        q = seg(u, 0, 0.25)
        for g in d["park"]:
            poly(a, xy(cam, g), GREEN, q)
        c = xy(cam, d["wall"]).mean(0)
        for i in range(8):
            tree(a, c[0] - 220 + 147 * (i % 4), c[1] - 40 + 270 * (i // 4), 1.0 * q + 0.01)
        ask(a, *c, 300, WHITE, seg(u, 0.25, 0.4), u)
        put(a, 60, 110, "宮崎駅の近く", 126, WHITE, 1, "l")
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.45, 0.65)
        box(a, 0, 840, 1080, 1080, mix(LAND, GREEN, 0.5 * q))
        for i, x in enumerate((230, 490, 750)):  # 棟の屋根
            box(a, x - 95, 480, x + 95, 760, mix(GREY, BG, 0.45 + 0.5 * q))
            poly(a, [(x - 115, 482), (x + 115, 482), (x, 400)], mix(GREY, BG, 0.3 + 0.65 * q))
        wall(a, 60, 600 + 300 * q, 870, 245 * (1 - q) + 2, GREY) if q < 0.98 else None
        for i in range(6):
            tree(a, 110 + 155 * i, 850, 1.7 * seg(u, 0.55 + 0.03 * i, 0.7 + 0.03 * i) + 0.01)
        put(a, 490, 150, "四角い刑務所" if q < 0.5 else "公園になった", 116, WHITE if q < 0.5 else MINT)
        if q > 0.9:
            for k in range(3):
                person(a, (200 + 260 * k + 330 * u) % 900 + 60, 990, 0.85, (CORAL, WHITE, MINT)[k])
        else:
            t = (u * 2.2) % 1
            dot(a, 90 + 810 * t, 580, 15, CORAL)
        note(a, "建物は模式図", 60, 1035)
        return a
    if j == 2:
        a, cam, d = base(u)
        q = seg(u, 0.4, 0.6)
        for g in d["park"]:
            poly(a, xy(cam, g), GREEN, q)
        w = xy(cam, d["wall"])
        ring_ = np.vstack([w, w[:1]])
        line(a, ring_, CORAL, 20, max(0.01, seg(u, 0.03, 0.38)))
        run(a, ring_, (u * 1.4) % 1, WHITE, 0.05)
        put(a, *(w.mean(0) + [0, -50]), "昔の塀", 116, CORAL, seg(u, 0.1, 0.25))
        put(a, *(w.mean(0) + [0, 90]), "公園の南側", 92, WHITE, q)
        put(a, 60, 110, "ほとんど重なる", 124, WHITE, seg(u, 0.55, 0.7), "l")
        return a
    if j == 3:
        a = blank()
        box(a, 0, 790, 1080, 1080, LAND)
        wall(a, 660, 580, 270, 210)
        box(a, 60, 600, 300, 790, HIGH)
        poly(a, [(30, 605), (330, 605), (270, 520), (90, 520)], CORAL)
        put(a, 180, 700, "駅", 120)
        train(a, 1200 - 500 * u, 1040, 0, 0.8)
        q = seg(u, 0.05, 0.5)
        x = 310 + 350 * q
        line(a, [(310, 870), (x + 1, 870)], MINT, 16, halo=False)
        person(a, x, 880, 0.9)
        number(a, u, 400, "m", 230, 260, MINT, start=0.05)
        put(a, 790, 500, "刑務所", 100)
        put(a, 390, 975, "歩いても近い", 96, WHITE, seg(u, 0.55, 0.7))
        return a
    if j == 4:
        a = blank()
        x = lambda km: 110 + 82 * km  # noqa: E731
        line(a, [(x(0), 620), (930, 620)], GREY, 14, halo=False)
        for k in range(0, 10):
            line(a, [(x(k), 600), (x(k), 640)], GREY, 6, halo=False)
        q = seg(u, 0.1, 0.5)
        km = 0.4 + 8.8 * q
        line(a, [(x(0), 620), (x(km), 620)], MINT, 24, halo=False)
        dot(a, x(0), 620, 30, WHITE)
        wall(a, x(km) - 75, 470, 150, 125)
        put(a, x(0) + 25, 730, "駅", 112)
        put(a, 830, 730, "9km", 112, MINT, seg(u, 0.4, 0.5))
        put(a, 60, 130, "昭和51年", 170, WHITE, 1, "l")
        put(a, 60, 310, "およそ9km先へ", 112, MINT, seg(u, 0.45, 0.6), "l")
        line(a, [(0, 990), (1080, 990)], GREY, 9, halo=False)
        train(a, -150 + 1250 * u, 985, 0, 1.0)
        return a
    a = blank()
    box(a, 0, 800, 1080, 1080, LAND)
    t = 40 * math.sin(u * 5)
    wall(a, 330 + t, 560, 540, 240)
    for k in range(3):
        line(a, [(290 + t - 40 * k, 610 + 70 * k), (200 + t - 40 * k, 610 + 70 * k)], WHITE, 14, halo=False)
    ask(a, 600 + t, 330, 330, WHITE, 1, u)
    put(a, 490, 940, "なぜ遠くへ移った？", 100, MINT, seg(u, 0.2, 0.35))
    return a


def prisons_moved(j, u):
    a = blank()
    if j == 0:
        box(a, 0, 780, 1080, 1080, LAND)
        box(a, 60, 590, 280, 780, HIGH)
        poly(a, [(35, 595), (305, 595), (250, 520), (90, 520)], CORAL)
        put(a, 170, 690, "駅", 116)
        x = 330 + 220 * seg(u, 0.05, 0.9)
        wall(a, x, 590, 370, 190)
        for k in range(3):
            line(a, [(x - 20 - 18 * k, 640 + 50 * k), (x - 80 - 18 * k, 640 + 50 * k)], WHITE, 11, halo=False)
        ask(a, 700, 350, 340, WHITE, seg(u, 0.12, 0.26), u)
        put(a, 60, 130, "昔の刑務所", 130, WHITE, 1, "l")
        put(a, 490, 930, "どんどん遠くへ", 116, MINT, seg(u, 0.4, 0.55))
        return a
    if j == 1:
        box(a, 0, 800, 1080, 1080, LAND)
        for i, (x, h) in enumerate(((70, 300), (180, 430), (290, 250), (690, 270), (800, 460), (915, 340))):
            q = seg(u, 0.03 + 0.05 * i, 0.15 + 0.05 * i)
            if q > 0:
                building(a, x, 800, 98, h * q, GREY)
        wall(a, 355, 640, 270, 160, mix(GREY, BROWN, 0.6))
        for k in range(3):
            person(a, 250 + 240 * k, 985 + 8 * math.sin(u * 22 + k), 1.25, (MINT, WHITE, MINT)[k])
        put(a, 490, 170, "この土地を使いたい", 100, MINT, seg(u, 0.4, 0.55))
        put(a, 490, 560, "刑務所", 84)
        note(a, "戦後の引っ越しの例", 60, 1035)
        return a
    if j == 2:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        rows = sorted(sites(), key=lambda r_: float(r_["lat"] or 0))
        n = m = 0
        for r_ in rows:
            on = r_["status"] == "動いた"
            m += 1
            q = seg(u, 0.02 + 0.0078 * m, 0.08 + 0.0078 * m)
            n += on and q > 0.5
            if q > 0 and r_["lat"]:
                p = xy(cam, (float(r_["lon"]), float(r_["lat"])))
                dot(a, *p, (17 if on else 13) * q, CORAL if on else GREY)
                if on and u > 0.5:
                    ring(a, *p, 17 + 22 * ((u * 2 + m * 0.11) % 1), CORAL, 3)
        put(a, 60, 150, f"{n}か所", 190, CORAL, 1, "l")
        put(a, 60, 300, "56か所のうち", 84, WHITE, 1, "l")
        return a
    if j == 3:
        x = lambda km: 110 + 100 * km  # noqa: E731
        q = seg(u, 0.12, 0.5)
        km = 1.8 + 5.4 * q
        line(a, [(x(0), 640), (930, 640)], GREY, 14, halo=False)
        for k in range(9):
            line(a, [(x(k), 618), (x(k), 662)], GREY, 6, halo=False)
        line(a, [(x(0), 640), (x(km), 640)], MINT, 24, halo=False)
        dot(a, x(0), 640, 30, WHITE)
        wall(a, x(km) - 90, 470, 180, 145)
        put(a, 60, 175, f"{km:.1f}km" if 0 < q < 1 else ("1.8km" if q == 0 else "7.2km"), 240, MINT, 1, "l")
        put(a, 60, 345, "駅からの距離", 92, WHITE, 1, "l")
        put(a, x(0) + 15, 745, "駅", 112)
        note(a, "39か所の真ん中の値。いまの駅から", 60, 1035)
        line(a, [(0, 955), (1080, 955)], GREY, 9, halo=False)
        train(a, -150 + 1250 * u, 950, 0, 0.9)
        return a
    if j == 4:
        n = 25 * seg(u, 0.05, 0.5)
        for i in range(43):
            cx, cy = 105 + 85 * (i % 10), 440 + 135 * (i // 10)
            on = i < n
            box(a, cx - 36, cy - 48, cx + 36, cy + 48, mix(GREEN, BG, 0.25) if on else LAND)
            if on:
                b = 0.05 * math.sin(u * 16 + i)
                tree(a, cx, cy + 40, 0.52 + b) if i % 3 != 2 else building(a, cx, cy + 40, 44, 72, MINT)
        put(a, 60, 130, f"{round(n)}か所", 190, MINT, 1, "l")
        put(a, 60, 285, "43か所のうち", 84, WHITE, 1, "l")
        put(a, 490, 985, "公園、学校、役所など", 88, WHITE, seg(u, 0.5, 0.65))
        return a
    box(a, 0, 770, 1080, 1080, GREEN)
    q = 0.5 - 0.5 * math.cos(u * 9)
    for i in range(6):
        tree(a, 85 + 165 * i, 790 + 30 * (i % 2), 2.0, mix(GREEN, WHITE, 0.12))
    line(a, [(170, 700), (810, 700), (810, 950), (170, 950), (170, 700)], WHITE, 12, 1, DASH)
    for k in range(3):
        person(a, 260 + 200 * k + 60 * math.sin(u * 4 + k), 910, 0.95, (CORAL, MINT, WHITE)[k])
    ask(a, 490, 330, 330 + 20 * q, WHITE, 1, u)
    put(a, 490, 1015, "昔は何だった？", 104, WHITE, seg(u, 0.2, 0.35))
    return a
