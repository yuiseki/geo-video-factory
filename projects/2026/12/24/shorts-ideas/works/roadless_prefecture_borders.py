"""県境を越える道の数。根拠は projects/_ideas/roadless-prefecture-borders/research/findings.md と pairs.csv。"""

from kit import *

C_ROAD = f"道：{OSM} ／ 県の形：国勢調査の境界データ"
C_COUNT = f"道の数と長さ：{OSM}・国土数値情報から計算"
S_ROAD = f"道の形　{S_OSM}（2026年8月31日時点）\n県境の線　国土数値情報（行政区域、国土交通省）を加工 https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2021.html"
HOW = "数えたのは、一般の車が通れる舗装の道です。県境に沿って何度も出入りする道や、行き止まりの道は除き、100m以内の近い道は1つにまとめました。地図のデータから計算した、おおよその値です。"

WORKS = {
    "saitama-roads": dict(
        title="埼玉県から東京都へ行く道は、全部で何本ある？",
        sub="埼玉県 ｜ となりの都と県へ行く道",
        head="道は全部で何本？",
        lines=[
            ("埼玉県から東京都へ行く車の道は、全部で何本あるでしょうか？", "埼玉から東京へ|車の道は何本？", C_ROAD),
            ("地図で数えると、およそ200本。全国の県境で、いちばんです。", "およそ200本で|全国の1位", C_ROAD),
            ("ところが、埼玉県から山梨県へ行く道は、1本しかありません。", "山梨県へは|たった1本", C_ROAD),
            ("長野県へ行く舗装の道は、0本です。県境は、10キロほどです。", "長野県へは|舗装の道が0本", C_ROAD),
            ("県境の長さで割ると、東京へは、700メートルほどごとに1本です。", "東京との境は|約700mに1本", C_COUNT),
            ("では、道が無い県境は、いちばん長い所で、何キロ続くでしょうか？", "道が無い県境|何キロ続く？", "模式図"),
        ],
        basis=["計算", "計算 (埼玉県と東京都 200 か所。86 組で最多)", "計算 (埼玉県と山梨県 1、雁坂トンネル)", "計算 (埼玉県と長野県 0、県境 10.5 km。未舗装の市道 1 本は通行止め)",
               "pairs の県境 147.2 km / 200 本 = 0.74 km", "計算 (もう 1 本で答える)"],
        note="",
        description=f"""埼玉県と東京都の県境を越える車の道を、地図のデータで数えると、およそ200本でした。陸で接する86組の都道府県の中で、いちばん多い数です。同じ埼玉県でも、山梨県へは雁坂トンネルを通る国道140号の1本、長野県へは舗装の道が0本です。

長野県との間には、舗装されていない市道が1本ありますが、2026年12月の時点で通行止めです。{HOW}

出典・素材
{S_ROAD}
長野県との間の市道　秩父市 https://city.chichibu.lg.jp/9446.html
{S_PREF}""",
    ),
    "ishikawa-gifu-winter": dict(
        title="石川県と岐阜県の間は、なぜ冬に車で直接行けない？",
        sub="石川県〜岐阜県 ｜ 白山のふもと",
        head="なぜ冬に行けない？",
        lines=[
            ("石川県と岐阜県の間は、なぜ、冬に車で直接行けない？", "となりの県なのに|なぜ冬は行けない？", C_PREF),
            ("2つの県をつなぐ道は1本だけで、その道が、雪で閉まるからです。", "道は1本だけ|雪で閉まる", f"白山白川郷ホワイトロード公式サイト ／ {OSM}"),
            ("その道が、白山の近くを越える、白山白川郷ホワイトロードです。", "ホワイトロード|33.3キロの山道", "白山白川郷ホワイトロード公式サイト ／ 模式図"),
            ("通り抜けられるのは、6月から11月10日ごろまでです。", "通れるのは6月から|11月10日ごろまで", "白山白川郷ホワイトロード公式サイト"),
            ("道が閉まると、両側の道のりは、32キロから100キロに延びます。", "閉まると約100km|3倍の遠回り", C_COUNT),
            ("あなたの県にも、となりの県へ行く道が、少ない所はありますか？", "あなたの県にも|道が少ない県境は？", C_PREF),
        ],
        basis=["前提", "石川県と岐阜県 (「結ぶ唯一の道路」)、計算 (1 本)", "trivia 6 章 (全長 33.3 km)", "石川県と岐阜県 (例年 6 月上旬から中旬に始まり 11 月 10 日まで)",
               "計算 (31.8 km から 100.5 km)", "見た人への問い"],
        note="冬 (11月中旬〜6月上旬) の公開が合う。通り抜けの始まりの日は年で変わるので確かめる。",
        description=f"""石川県と岐阜県を直接つなぐ車の道は、白山白川郷ホワイトロードの1本だけです。1977年に開通した全長33.3kmの有料の山道で、冬の間は雪で閉まります。通り抜けられるのは、例年6月上旬から中旬ごろから、11月10日までです。夜も閉まります。

道が閉まると、石川県側と岐阜県側の間の道のりは、約32kmから約100kmに延びます。舗装の道だけをたどった、いちばん短い道のりの計算です。{HOW}

出典・素材
道の長さと期間　白山白川郷ホワイトロード https://hs-whiteroad.jp/faq
{S_ROAD}
{S_PREF}""",
    ),
    "longest-roadless": dict(
        title="車の道が1本も無い県境は、いちばん長い所で何キロ続く？",
        sub="全国の県境 ｜ 舗装の道で計算",
        head="何キロ続く？",
        lines=[
            ("車の道が無い県境は、いちばん長い所で、何キロ続くでしょうか？", "道が無い県境|何キロ続く？", "模式図"),
            ("静岡県の北の、南アルプスの県境で、およそ127キロです。", "約127キロ|南アルプス", C_ROAD),
            ("南アルプスの127キロは、林道まで数えても、変わりませんでした。", "林道まで数えても|127キロのまま", f"{C_COUNT} ／ 模式図"),
            ("2番目は、北アルプス。3番目は、谷川岳から尾瀬のあたりです。", "2番目は北アルプス|3番目は谷川岳〜尾瀬", C_COUNT),
            ("長野県と静岡県の間は、地図で数えても、道が2本だけです。", "長野と静岡の境|93キロに道は2本", C_ROAD),
            ("反対に、埼玉県と東京都の間には、道が何本あると思いますか？", "埼玉と東京の間|道は何本？", C_PREF),
        ],
        basis=["計算", "計算 (127.3 km。長野県と静岡県 77.8、山梨県と静岡県 49.5)", "計算 (「林道や通行制限の道でも切ると、1 番は 127.3 km のまま」)", "計算 (123.8 km、118.2 km)",
               "計算 (93.3 km に 2 本)", "計算 (もう 1 本で答える)"],
        note="青崩峠トンネル (長野〜静岡) が開通すると、2本が3本になる。公開の前に確かめる。",
        description=f"""舗装された車の道が1本も越えない県境を、地図のデータで測りました。いちばん長いのは南アルプスで、長野県と静岡県の境の兵越峠から、山梨県と静岡県の境の山伏峠まで、約127kmです。2番目は北アルプスの約124km、3番目は谷川岳から尾瀬の約118kmでした。舗装されていない林道や、通行が制限された道まで数えても、南アルプスの長さは変わりません。その数え方では、2番目は谷川岳から尾瀬の約100kmです。

県境の長さは、地図の細かさで変わるので、おおよその値です。長野県と静岡県の間の道は、地図の上の数で、車が通れるかを現地で確かめたものではありません。{HOW}

出典・素材
{S_ROAD}
{S_PREF}""",
    ),
}


@lru_cache(None)
def data(name):
    return json.loads((HERE / f"out/data/roadless-prefecture-borders-{name}.json").read_text())


def border(a, cam, key, color, w=14):
    for p in data("pairs")[key]["line"]:
        if len(p) > 1:
            line(a, xy(cam, p), color, w, halo=False)


def gate(a, x, y, s, q, color=CORAL):
    """道をふさぐ遮断の棒。q で下りる。"""
    box(a, x - 15 * s, y - 150 * s, x + 15 * s, y, GREY)
    t = math.radians(80 * (1 - q))
    e = (x + 270 * s * math.cos(t), y - 120 * s - 270 * s * math.sin(t))
    line(a, [(x, y - 120 * s), e], color, int(26 * s))
    line(a, [(x, y - 120 * s), e], WHITE, int(12 * s), dash=(30 * s, 34 * s), halo=False)


def flakes(a, u, n=110, y1=1080, seed=2):
    for x, y, s in np.random.default_rng(seed).random((n, 3)):
        dot(a, 1080 * x + 16 * math.sin(8 * u + 9 * s), (y1 * (y + u * (0.4 + 0.5 * s))) % y1, 5 + 6 * s, WHITE, 0)


KANTO = fit(138.65, 35.45, 140.0, 36.35, (40, 120, 950, 1000))


def saitama_roads(j, u):
    if j == 0:
        cam = drift(KANTO, u, 0.05)
        a = land(cam, {"埼玉県": MINT, "東京都": HIGH})
        border(a, cam, "埼玉県-東京都", CORAL, 14)
        put(a, *xy(cam, (139.3, 36.02)), "埼玉県", 120, WHITE)
        put(a, *xy(cam, (139.45, 35.69)), "東京都", 110, WHITE)
        put(a, 490, 960, "何本？", 170, WHITE, seg(u, 0.1, 0.25))
        return a
    if j == 1:
        cam = drift(fit(139.0, 35.6, 139.95, 36.0, (40, 330, 950, 900)), u, 0.05)
        a = land(cam, {"埼玉県": mix(MINT, BG, 0.45), "東京都": mix(HIGH, BG, 0.45)})
        g = sorted(data("pairs")["埼玉県-東京都"]["pts"])
        n = len(g) * seg(u, 0.02, 0.45)
        for i, p in enumerate(g):
            if i < n:
                dot(a, *xy(cam, p), 10, CORAL, 2)
        k = int((u * 1.3 % 1) * len(g))
        dot(a, *xy(cam, g[k]), 20, WHITE)
        number(a, u, 200, "本", 160, 280, CORAL, pre="約", end=0.45)
        return a
    if j == 2:
        a = blank()
        for i, (n, k, c) in enumerate((("東京", 200, GREY), ("山梨", 1, CORAL))):
            y = 210 + 480 * i
            put(a, 60, y, n, 120, WHITE, 1, "l")
            if k > 1:
                for m in range(200):
                    x = 64 + 34.6 * (m % 25)
                    box(a, x, y + 80 + 34 * (m // 25), x + 26, y + 104 + 34 * (m // 25), c)
            else:
                q = seg(u, 0.1, 0.4)
                box(a, 64, y + 120, 64 + 870 * q, y + 240, LAND)
                line(a, [(64, y + 180), (64 + 870 * max(q, 0.01), y + 180)], WHITE, 7, dash=(40, 30), halo=False)
                car(a, 64 + 100 + 670 * ((u * 1.2) % 1) * q, y + 200, 0.9)
                put(a, 940, y, "1本", 190, c, seg(u, 0.3, 0.45), "r")
        put(a, 940, 210, "約200本", 120, WHITE, 1, "r")
        return a
    if j == 3:
        cam = drift(fit(138.45, 35.72, 139.25, 36.25, (40, 80, 950, 900)), u, 0.05)
        a = land(cam, {"埼玉県": mix(MINT, BG, 0.4), "長野県": HIGH})
        border(a, cam, "埼玉県-長野県", CORAL, 26)
        for k, p in enumerate(((138.727, 35.9), (138.72, 35.945), (138.70, 35.985))):
            x = xy(cam, p)
            mountain(a, x[0], x[1] + 40, 120, 110 * seg(u, 0.05 * k, 0.1 + 0.05 * k), GREEN, True)
        put(a, *xy(cam, (138.53, 35.98)), "長野県", 100, WHITE)
        put(a, *xy(cam, (139.0, 36.03)), "埼玉県", 110, WHITE)
        put(a, 490, 940, "0本", 230, CORAL, seg(u, 0.25, 0.4))
        return a
    if j == 4:
        a = blank()
        box(a, 0, 330, 1080, 560, mix(MINT, BG, 0.45))
        box(a, 0, 580, 1080, 810, mix(HIGH, BG, 0.35))
        line(a, [(0, 570), (1080, 570)], CORAL, 14, halo=False)
        for i in range(4):
            x = 130 + 240 * i
            box(a, x - 32, 330, x + 32, 810, LAND)
            line(a, [(x, 330), (x, 810)], WHITE, 5, dash=(30, 24), halo=False)
            f = (u * 1.5 + 0.27 * i) % 1
            y = 330 + 480 * (f if i % 2 else 1 - f)
            car(a, x, y + 30, 0.55)
        put(a, 60, 250, "埼玉県", 100, WHITE, 1, "l")
        put(a, 60, 890, "東京都", 100, WHITE, 1, "l")
        q = seg(u, 0.2, 0.45)
        arrow(a, (490, 640), (490 - 118 * q, 640), CORAL, 13)
        arrow(a, (490, 640), (490 + 118 * q, 640), CORAL, 13)
        put(a, 600, 100, "約700mに1本", 130, CORAL, seg(u, 0.3, 0.45))
        note(a)
        return a
    a = blank()
    for i, (x, h) in enumerate(((120, 380), (360, 520), (620, 560), (880, 430))):
        mountain(a, x, 960, 460, h, GREEN, True)
    line(a, [(120, 575), (360, 435), (620, 395), (880, 525)], CORAL, 18, 0.1 + 0.9 * u, DASH)
    put(a, 490, 170, "何キロ？", 200, WHITE)
    return a


HOKURIKU = fit(136.2, 35.95, 137.5, 37.0, (40, 120, 950, 1000))


def ishikawa_gifu_winter(j, u):
    if j == 0:
        cam = drift(look("石川県", "岐阜県", area=(60, 60, 940, 1010)), u, 0.05)
        a = land(cam, {"石川県": MINT, "岐阜県": HIGH})
        border(a, cam, "石川県-岐阜県", CORAL, 18)
        flakes(a, u)
        put(a, *xy(cam, (136.75, 36.75)), "石川県", 120, WHITE)
        put(a, *xy(cam, (137.05, 35.75)), "岐阜県", 120, WHITE)
        ask(a, 800, 230, 330, WHITE, seg(u, 0.15, 0.3), u)
        return a
    if j == 1:
        cam = drift(fit(136.64, 36.12, 136.98, 36.40, (40, 60, 950, 1020)), u, 0.05)
        a = land(cam, {"石川県": mix(MINT, BG, 0.3), "岐阜県": HIGH})
        border(a, cam, "石川県-岐阜県", CORAL, 14)
        g = data("white")
        line(a, xy(cam, g[0] + g[3]), GREY, 22, seg(u, 0.02, 0.35))
        x = xy(cam, (136.8376, 36.2633))
        cross(a, *x, 80, CORAL, seg(u, 0.45, 0.6), 26)
        flakes(a, u, int(150 * seg(u, 0.3, 0.6)) + 1)
        put(a, 200, 150, "石川県", 110, WHITE)
        put(a, 800, 870, "岐阜県", 110, WHITE)
        put(a, x[0], x[1] - 190, "1本だけ", 160, WHITE, seg(u, 0.1, 0.25))
        return a
    if j == 2:
        a = blank()
        mountain(a, 700, 1080, 1100, 860, GREEN, True)
        z = np.array([(0, 1000), (600, 940), (230, 840), (740, 760), (330, 670), (780, 590), (1080, 640)], float)
        line(a, z, GREY, 46, seg(u, 0, 0.4))
        f = 0.05 + 0.9 * u
        c = cut(z, 0, min(f, seg(u, 0, 0.4) or 0.01))[-1]
        car(a, c[0], c[1] + 14, 1.0)
        put(a, 60, 130, "33.3km", 190, MINT, seg(u, 0.2, 0.35), "l")
        put(a, 60, 290, "山を越える道", 92, WHITE, 1, "l")
        return a
    if j == 3:
        a = blank()
        on = (6, 7, 8, 9, 10, 11)
        n = 1 + int(11.99 * seg(u, 0, 0.5))
        for m in range(1, 13):
            x, y = 165 + 215 * ((m - 1) % 4), 380 + 230 * ((m - 1) // 4)
            if m <= n:
                ok = m in on
                box(a, x - 98, y - 100, x + 98, y + 100, LAND)
                if m == 11:
                    box(a, x - 98, y - 100, x - 98 + 65, y + 100, mix(MINT, BG, 0.25))
                elif m == 6:
                    box(a, x - 60, y - 100, x + 98, y + 100, mix(MINT, BG, 0.25))
                elif ok:
                    box(a, x - 98, y - 100, x + 98, y + 100, mix(MINT, BG, 0.25))
                put(a, x, y, f"{m}月", 92, WHITE)
        flakes(a, u, 60, 1080)
        put(a, 490, 130, "通れるのは約5か月", 104, MINT, seg(u, 0.4, 0.52))
        return a
    if j == 4:
        a = blank()
        hbars(a, u, [("開くと", 31.8, "約32km", MINT), ("閉まると", 100.5, "約100km", CORAL)], y0=200, step=420, h=180, size=108, word=84, end=0.5)
        f = (u * 1.1) % 1
        car(a, 140 + 130 * f, 410, 1.1, WHITE)
        car(a, 140 + 710 * f, 830, 1.1, WHITE)
        return a
    cam = drift(JAPAN, u, 0.05)
    a = land(cam)
    names = [n for n in shapes("prefs") if n not in ("北海道", "沖縄県")]
    for k in range(3):
        i = (int(u * 7) * 3 + k * 15) % len(names)
        pref(a, cam, names[i], MINT, 0.9)
    water(a, cam)
    put(a, 330, 230, "何本？", 200, WHITE)
    return a


def longest_roadless(j, u):
    if j == 0:
        a = blank()
        for x, h in ((60, 420), (300, 560), (560, 640), (840, 520), (1040, 420)):
            mountain(a, x, 1080, 520, h, GREEN, True)
        p = [(60, 640), (300, 505), (560, 425), (840, 545), (1040, 645)]
        line(a, p, CORAL, 20, 0.05 + 0.95 * u, DASH)
        cross(a, 560, 850, 100, CORAL, seg(u, 0.2, 0.35))
        car(a, 80 + 340 * seg(u, 0, 0.35), 960, 1.1)
        put(a, 490, 170, "何キロ？", 200, WHITE)
        return a
    if j == 1:
        cam = drift(fit(137.35, 34.55, 139.25, 36.1, (40, 60, 950, 1010)), u, 0.05)
        a = land(cam, {"長野県": HIGH, "山梨県": mix(MINT, BG, 0.45), "静岡県": mix(WATER, WHITE, 0.15)})
        g = data("gaps")[0][1]
        p = np.vstack([np.array(g[0][0])[::-1], np.array(g[1][0])[::-1]])
        line(a, xy(cam, p), CORAL, 26, seg(u, 0.05, 0.45))
        for n, q in (("長野", (137.9, 35.8)), ("山梨", (138.62, 35.62)), ("静岡", (138.15, 34.95))):
            put(a, *xy(cam, q), n, 110, WHITE)
        put(a, 490, 940, "約127km", 200, CORAL, seg(u, 0.3, 0.45))
        if u > 0.45:
            run(a, xy(cam, p), (u - 0.45) / 0.55, WHITE)
        return a
    if j == 2:
        a = blank()
        box(a, 0, 0, 1080, 540, mix(GREEN, BG, 0.45))
        box(a, 0, 540, 1080, 1080, mix(GREEN, BG, 0.65))
        for i in range(8):
            tree(a, 40 + 140 * i, 330 + 60 * (i % 2), 0.7)
            tree(a, 40 + 140 * i, 860 + 60 * (i % 2), 0.7)
        line(a, [(0, 540), (1080, 540)], CORAL, 22, dash=DASH, halo=False)
        for i, x in enumerate((110, 360, 610, 860)):
            y0, y1 = (240, 440) if i % 2 else (850, 640)
            line(a, [(x, y0), (x, y1)], BROWN, 60, halo=False)
            f = seg(u, 0.06 * i, 0.3 + 0.06 * i)
            car(a, x, y0 + (y1 - y0) * f * 0.8 + 25 + 5 * math.sin(u * 30 + i), 0.55)
            cross(a, x, y1, 38, CORAL, seg(u, 0.28 + 0.06 * i, 0.36 + 0.06 * i), 16)
        put(a, 490, 120, "林道を入れても", 124, WHITE)
        put(a, 490, 965, "127kmのまま", 140, CORAL, seg(u, 0.35, 0.48))
        x = 1080 * ((u * 1.3) % 1)
        dot(a, x, 540, 18, WHITE)
        return a
    if j == 3:
        a = blank()
        hbars(a, u, [("南アルプス", 127.3, "127km", CORAL), ("北アルプス", 123.8, "124km", WHITE), ("谷川岳〜尾瀬", 118.2, "118km", GREY)], y0=140, step=320, h=130, size=100, word=72, end=0.5)
        for i, v in enumerate((127.3, 123.8, 118.2)):
            if u > 0.5:
                dot(a, 60 + 870 * v / 127.3 * ((u - 0.5) * 2), 140 + 320 * i + 121, 17, BG, 0)
        return a
    if j == 4:
        cam = drift(fit(137.45, 34.85, 138.65, 35.85, (40, 60, 950, 1010)), u, 0.05)
        a = land(cam, {"長野県": HIGH, "静岡県": mix(WATER, WHITE, 0.15)})
        border(a, cam, "長野県-静岡県", CORAL, 22)
        for i, p in enumerate(data("pairs")["長野県-静岡県"]["pts"]):
            x = xy(cam, p)
            q = seg(u, 0.25 + 0.1 * i, 0.38 + 0.1 * i)
            dot(a, *x, 24 * q, WHITE) if q else None
            pulse(a, x, u, WHITE, 40) if q >= 1 else None
        put(a, *xy(cam, (137.95, 35.62)), "長野県", 120, WHITE)
        put(a, *xy(cam, (138.2, 35.1)), "静岡県", 120, WHITE)
        put(a, 60, 110, "道は2本", 170, WHITE, seg(u, 0.4, 0.52), "l")
        return a
    a = blank()
    box(a, 60, 120, 920, 480, mix(MINT, BG, 0.35))
    box(a, 60, 560, 920, 920, mix(HIGH, BG, 0.3))
    put(a, 300, 230, "埼玉県", 130, WHITE)
    put(a, 300, 820, "東京都", 130, WHITE)
    n = 1 + int(u * 22) % 7
    for i in range(n):
        x = 130 + 120 * i
        box(a, x - 24, 330, x + 24, 700, LAND)
        line(a, [(x, 330), (x, 700)], WHITE, 5, dash=(26, 22), halo=False)
    ask(a, 780, 520, 420, WHITE, 1, u)
    return a
