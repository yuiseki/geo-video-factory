"""日本の市町村の飛び地。根拠は projects/_ideas/enclaves-of-japan/research/findings.md と trivia.md。
点の位置は out/data/enclaves-of-japan-points.json (research/exclaves_land.csv から写した)。"""

import json

from kit import *

C_LAND = "市町村の形：国勢調査の境界データ"
S_KITA = "北山村の歩み　北山村役場 https://www.vill.kitayama.wakayama.jp/about/index.html"
S_OGAKI = "大垣市の合併　総務省統計局（e-Stat）https://www.e-stat.go.jp/municipalities/cities/absorption-separation-of-municipalities/21202"
S_N03 = "もう1つの地図　国土交通省 国土数値情報（行政区域、2021年）https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2021.html"

WORKS = {
    "wakayama-two": dict(
        title="和歌山県の飛び地は、北山村のほかにいくつある？",
        sub="和歌山県の飛び地 ｜ 県の外にある県",
        head="飛び地はいくつ？",
        lines=[
            ("和歌山県の飛び地で有名な、北山村。ほかにも、飛び地はあるでしょうか？", "北山村のほかに|飛び地はある？", C_LAND),
            ("もう1つあります。となりの新宮市の一部も、県の飛び地です。", "もう1つある|新宮市の一部", C_LAND),
            ("北山村は、村がまるごと、三重県と奈良県に、囲まれています。", "北山村は|村がまるごと飛び地", C_LAND),
            ("明治の初め、村の人が、新宮と同じ県を望んだと、伝わります。", "村の人が|和歌山県を望んだ", "北山村役場 ／ 模式図"),
            ("新宮市の飛び地から、和歌山県の本体までは、450メートルです。", "新宮市の飛び地は|県の本体まで450m", "境界データから計算 ／ " + C_LAND),
            ("あなたの県には、となりの県に囲まれた飛び地が、あるでしょうか？", "あなたの県にも|飛び地はある？", "模式図"),
        ],
        basis=["前提", "都道府県の飛び地 和歌山県は北山村と新宮市の2つ", "北山村 三重県熊野市、奈良県下北山村と十津川村に囲まれる", "trivia 1871年 北山村役場の説明", "新宮市の飛び地 本体まで0.45km", "(問いだけ)"],
        note="長編 (enclaves-of-japan) が 2027-01-06 公開の予定。答えが重なるので、出す順に注意。新宮市の飛び地の人数は少ないので出していない",
        description=f"""和歌山県には、県の本体から陸で離れた部分が2つあります。1つは北山村で、面積は48.15km²です。もう1つは新宮市の熊野川町の一部で、10.4km²です。どちらも三重県と奈良県に囲まれています。2020年の国勢調査の境界のデータで計算しました。

北山村役場によると、1871年の廃藩置県で新宮が和歌山県に入った時、北山の村民が同じ県に入ることを望みました。北山村は木を筏に組んで新宮へ運ぶ仕事で、新宮と深くつながっていました。新宮市の飛び地ができた理由は、確かめられていません。

出典・素材
{S_KITA}
{S_PREF}""",
    ),
    "count-337": dict(
        title="日本の市町村の飛び地は、全部でいくつある？",
        sub="全国の飛び地 ｜ 地図で数える",
        head="全部でいくつ？",
        lines=[
            ("市や町の一部が離れた、飛び地。日本に、いくつあるでしょうか？", "市町村の飛び地|日本にいくつ？", "模式図"),
            ("国勢調査の地図で数えると、市町村の飛び地は、337か所。", "国勢調査の地図で|337か所", "国勢調査の境界データから計算"),
            ("国土交通省の地図では、238か所。100か所ほど違います。", "国土交通省の地図で|238か所", "国土数値情報「行政区域」から計算"),
            ("地図ごとに、小さな飛び地を、描いたり、描かなかったりするからです。", "小さな飛び地の|描き方が違う", "2つの境界データを比べた ／ 模式図"),
            ("1平方キロより大きい飛び地なら、どちらの地図でも、23か所です。", "大きい飛び地は|どちらも23か所", "2つの境界データから計算 ／ " + C_LAND),
            ("あなたの街の地図に、離れた所にある飛び地は、あるでしょうか？", "あなたの街に|飛び地はある？", "模式図"),
        ],
        basis=["前提", "市区町村の飛び地の数 337か所", "N03で238か所", "両者の差は小さな飛び地にある", "1km2以上の23か所は両方で一致", "(問いだけ)"],
        note="長編 (enclaves-of-japan) が 2027-01-06 公開の予定。政令市は1つと数えた",
        description=f"""役所のある部分から、ほかの市区町村の陸で隔てられた部分を飛び地として数えました。2020年の国勢調査の境界のデータでは337か所、国土交通省の国土数値情報（2021年）では238か所です。両方の地図で飛び地になるのは168か所でした。島や、川の水面で切れただけの部分は入れていません。

数の差は、小さな飛び地にあります。1km²以上の23か所は、2つの地図で同じでした。飛び地を持つのは150の市区町村です（国勢調査の地図）。政令指定都市は、区ではなく市で1つと数えました。

出典・素材
{S_PREF}
{S_N03}""",
    ),
    "ogaki-three": dict(
        title="岐阜県の大垣市は、なぜ3つに分かれている？",
        sub="岐阜県大垣市 ｜ 離れた3つの部分",
        head="なぜ3つに？",
        lines=[
            ("岐阜県の大垣市は、なぜ、3つに、分かれているのでしょうか？", "岐阜県の大垣市は|なぜ3つに？", C_LAND),
            ("大垣市が、となり合っていない2つの町と、合併したからです。", "となりではない町と|合併した", "総務省統計局 ／ " + C_LAND),
            ("2006年に、上石津町と墨俣町が、大垣市に入りました。", "2006年に|2つの町が入った", "総務省統計局 ／ " + C_LAND),
            ("飛び地の上石津は、市役所がある部分の、1.5倍も広い土地です。", "上石津の広さは|市役所側の1.5倍", "境界データから計算"),
            ("飛び地のほうが広い市町村は、北海道の日高町など、全国に4つです。", "飛び地が広い市町村|全国に4つ", "国勢調査の境界データから計算"),
            ("あなたの街は、となりの町と合併して、広くなった街でしょうか？", "あなたの街は|合併した街？", "模式図"),
        ],
        basis=["前提", "trivia 2006年3月27日に上石津町と墨俣町を編入", "trivia 同上 (e-Stat)", "上石津123.56km2、本体79.80km2 (1.55倍)", "本体より広い飛び地を持つ市町村は4つ", "(問いだけ)"],
        note="長編 (enclaves-of-japan) が 2027-01-06 公開の予定。間の町が合併に加わらなかった理由は調べていないので言っていない",
        description=f"""大垣市は2006年3月27日に、上石津町と墨俣町を編入しました。どちらの町も、それまでの大垣市とは陸でつながっていません。いまの大垣市は、市役所のある部分（79.8km²）、上石津（123.6km²）、墨俣（3.3km²）の3つに分かれています。

飛び地のほうが、役所のある部分より広い市町村は4つ見つかりました。北海道の日高町と伊達市、岐阜県の大垣市、長野県の南箕輪村です。広さは2020年の国勢調査の境界のデータで計算しました。

出典・素材
{S_OGAKI}
{S_PREF}""",
    ),
}
WAKA = "和歌山県"
KII = {WAKA: MINT, "三重県": LAND, "奈良県": mix(LAND, WHITE, 0.12)}


@lru_cache(1)
def points():
    return json.load(open(Path(__file__).resolve().parent.parent / "out/data/enclaves-of-japan-points.json"))


def ring_c(pref_, name, i=0):
    return town(pref_, name)[i].mean(0)


def kii(cam):
    """和歌山県と、その2つの飛び地を同じ色で塗る。"""
    a = land(cam, KII)
    city(a, cam, WAKA, "北山村", MINT, 1, EDGE)
    rings_on(a, cam, town(WAKA, "新宮市")[1:2], MINT, 1, EDGE, 4)
    return a


def wakayama_two(j, u):
    near = fit(135.62, 33.66, 136.12, 34.09, (0, 60, 980, 1020))
    if j == 0:
        cam = drift(look(WAKA, area=(30, 190, 900, 1000)), u, 0.05)
        a = land(cam, KII)
        city(a, cam, WAKA, "北山村", CORAL)
        p = xy(cam, ring_c(WAKA, "北山村"))
        pulse(a, p, u, WHITE, 62)
        put(a, 490, 105, "和歌山県の飛び地", 114, WHITE)
        put(a, min(p[0], 760), p[1] - 115, "北山村", 104, CORAL)
        put(a, 60, 960, "ほかにもある？", 124, WHITE, seg(u, 0.2, 0.35), "l")
        return a
    if j == 1:
        cam = drift(move(look(WAKA, area=(30, 190, 900, 1000)), near, seg(u, 0, 0.3)), u, 0.05)
        a = kii(cam)
        rings_on(a, cam, town(WAKA, "新宮市")[1:2], CORAL, 1, WHITE, 5)
        s, k = xy(cam, ring_c(WAKA, "新宮市", 1)), xy(cam, ring_c(WAKA, "北山村"))
        pulse(a, s, u, WHITE, 95)
        if u > 0.25:
            put(a, k[0], k[1], "北山村", 84, WHITE)
            put(a, s[0] - 110, s[1] - 10, "新宮市の一部", 92, CORAL, 1, "r") if s[0] > 700 else put(a, s[0], s[1] + 150, "新宮市の一部", 100, CORAL)
        put(a, 60, 130, "もう1つある", 150, WHITE, 1, "l")
        return a
    if j == 2:
        a = blank()
        box(a, 0, 190, 1080, 1080, KII["三重県"])
        poly(a, [(0, 190), (700, 190), (560, 420), (250, 560), (330, 800), (150, 1080), (0, 1080)], mix(LAND, WHITE, 0.3))
        g = town(WAKA, "北山村")[0]
        p = (g - g.mean(0)) * [0.83, -1] * 5200 + [490, 600]
        p = np.vstack([p, p[:1]])
        poly(a, p, MINT)
        line(a, p, WHITE, 9)
        run(a, p, u, CORAL, 0.18, 18)
        put(a, 490, 95, "村がまるごと飛び地", 100, WHITE)
        put(a, 490, 600, "北山村", 124, WHITE)
        put(a, 60, 300, "奈良県", 116, WHITE, 1, "l")
        put(a, 930, 930, "三重県", 116, WHITE, 1, "r")
        note(a, "まわりの県は模式図", 60, 1020)
        return a
    if j == 3:
        a = blank()
        box(a, 0, 0, 1080, 1080, mix(BG, ICE, 0.25))
        poly(a, [(0, 520), (180, 260), (380, 460), (600, 230), (820, 440), (1080, 280), (1080, 640), (0, 640)], GREEN)
        box(a, 0, 620, 1080, 1080, WATER)
        x = 60 + 660 * u
        for i in range(8):
            line(a, [(x - 40 + 0, 800 + 13 * i), (x + 300, 800 + 13 * i)], BROWN if i % 2 else HIGH, 13, halo=False)
        for i, c in enumerate((WHITE, MINT)):
            person(a, x + 60 + 150 * i, 805 + 5 * math.sin(u * 20 + i), 1.6, c)
            line(a, [(x + 95 + 150 * i, 690), (x + 145 + 150 * i, 900)], HIGH, 8)
        for i in range(5):
            y = 680 + 85 * i
            q = (u * 900 + 210 * i) % 1200 - 120
            line(a, [(q, y), (q + 130, y)], ICE, 6, halo=False)
        put(a, 490, 110, "筏で新宮へ木を運ぶ", 100, WHITE)
        put(a, 490, 985, "新宮と同じ県に", 126, MINT, seg(u, 0.35, 0.5))
        return a
    if j == 4:
        g = town(WAKA, "新宮市")
        cam = drift(fit(135.83, 33.835, 135.93, 33.93, (0, 60, 980, 1020)), u, 0.07)
        a = land(cam, KII)
        rings_on(a, cam, g[1:2], CORAL, 1, WHITE, 5)
        big = max(shapes("prefs")[WAKA], key=len)
        d = np.linalg.norm((g[1][:, None] - big[None]) * [0.83, 1], axis=2)
        i, k = np.unravel_index(d.argmin(), d.shape)
        p, e = xy(cam, g[1][i]), xy(cam, big[k])
        m = (p + e) / 2
        ring(a, *m, 62 + 10 * math.sin(u * 22), WHITE, 10)
        line(a, [p, p + (e - p) * seg(u, 0.1, 0.3)], WHITE, 14)
        c = xy(cam, ring_c(WAKA, "新宮市", 1))
        put(a, min(max(c[0], 330), 650), c[1] - 40, "飛び地", 130, WHITE)
        put(a, 60, 960, "和歌山県", 110, WHITE, 1, "l")
        put(a, 930, 115, f"{450 * seg(u, 0.05, 0.45):.0f}m", 210, MINT, 1, "r")
        return a
    a = blank()
    patch(a, 270, 640, 235, MINT, 3)
    patch(a, 720, 640, 235, LAND, 5, EDGE)
    patch(a, 725, 640, 70 + 14 * math.sin(u * 18), MINT, 8, WHITE)
    put(a, 270, 640, "県", 170, WHITE)
    ring(a, 725, 640, 130 + 12 * math.sin(u * 22), CORAL, 9)
    put(a, 490, 120, "あなたの県にも", 124, WHITE)
    put(a, 490, 285, "飛び地はある？", 126, MINT, seg(u, 0.1, 0.25))
    return a


def patch(a, x, y, s, color, seed=0, edge=None):
    r = np.random.default_rng(seed).uniform(0.78, 1.1, 14)
    t = np.linspace(0, 2 * np.pi, 15)[:-1]
    p = np.stack([x + s * r * np.cos(t), y + s * r * np.sin(t)], 1)
    poly(a, p, color)
    if edge:
        line(a, np.vstack([p, p[:1]]), edge, 7, halo=False)


def count_337(j, u):
    if j == 0:
        a = blank()
        patch(a, 300, 640, 270, MINT, 3)
        patch(a, 740, 640, 255, LAND, 5, EDGE)
        q = seg(u, 0.05, 0.35)
        patch(a, 440 + 300 * q, 640, 74, MINT, 8, WHITE)
        building(a, 260, 720, 90, 170, GREY, HIGH)
        put(a, 260, 790, "役所", 84, WHITE)
        put(a, 740, 800, "飛び地", 104, MINT, q)
        put(a, 490, 120, "離れた所にある市", 112, WHITE)
        ring(a, 440 + 300 * q, 640, 112 + 10 * math.sin(u * 22), CORAL, 9)
        put(a, 490, 975, "日本にいくつ？", 124, WHITE, seg(u, 0.35, 0.5))
        return a
    if j == 1:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        q = seg(u, 0.03, 0.48)
        p = points()
        o = np.random.default_rng(1).permutation(len(p))
        for i, k in enumerate(o):
            if i < len(p) * q:
                x, y = xy(cam, p[k][:2])
                dot(a, x, y, 15 if int(u * 40) % 12 == i % 12 else 9, MINT if int(u * 40) % 12 == i % 12 else CORAL, 0)
        put(a, 60, 165, f"{337 * q:.0f}", 290, MINT, 1, "l")
        put(a, 60, 345, "か所", 120, WHITE, 1, "l")
        note(a, "島は数えない", 930, 1015, "r")
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.05, 0.48)
        vbars(a, u, [("国勢調査", 337, "337", MINT), ("国交省", 238, "238", CORAL)], base=850, top=350, size=150, word=104, width=300, start=-0.4, end=0.48)
        y = 850 - 500 * 238 / 337
        put(a, 490, 105, "約100か所の差", 124, WHITE, q)
        if q == 1:
            y1 = 340 + (y - 350) * (0.5 + 0.5 * math.sin(u * 22)) * 0.4
            arrow(a, (490, y1), (490, y1 + 120), WHITE, 18)
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.1, 0.3)
        for x, seen, t in ((255, 1, "地図A"), (725, 0, "地図B")):
            box(a, x - 210, 260, x + 210, 800, WATER)
            patch(a, x - 20, 540, 175, LAND, 5, EDGE)
            patch(a, x - 60, 480, 56, MINT, 8)
            for i, (dx, dy) in enumerate(((50, 470), (70, 600), (-70, 630), (0, 560))):
                if seen:
                    dot(a, x + dx, dy, 15 * q + 4 * abs(math.sin(u * 20 + i)) + 1, CORAL)
            line(a, [(x - 210, 260), (x + 210, 260), (x + 210, 800), (x - 210, 800), (x - 210, 260)], GREY, 7)
            put(a, x, 870, t, 104, WHITE)
        put(a, 490, 120, "小さな飛び地は？", 112, WHITE)
        put(a, 255, 985, "描く", 116, CORAL, q)
        put(a, 725, 985, "描かない", 116, WHITE, seg(u, 0.35, 0.5))
        return a
    if j == 4:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        q = seg(u, 0.03, 0.48)
        big = sorted((p for p in points() if p[2] >= 1), key=lambda p: -p[1])
        for i, p in enumerate(big):
            k = seg(q * len(big), i, i + 1)
            if k > 0:
                x, y = xy(cam, p[:2])
                dot(a, x, y, 10 + 1.1 * math.sqrt(p[2]) * k, CORAL)
                if int(u * 23) == i:
                    ring(a, x, y, 60, WHITE, 7)
        put(a, 60, 165, f"{len(big) * q:.0f}", 290, MINT, 1, "l")
        put(a, 60, 345, "か所", 120, WHITE, 1, "l")
        put(a, 930, 960, "1km²以上", 124, WHITE, 1, "r")
        return a
    a = blank()
    box(a, 60, 240, 920, 900, WATER)
    patch(a, 330, 590, 230, MINT, 3)
    patch(a, 720, 560, 180, LAND, 6, EDGE)
    patch(a, 730, 560, 52, MINT, 8, WHITE)
    x, y = 500 + 260 * math.sin(u * 7), 560 + 90 * math.sin(u * 11)
    line(a, [(x + 75, y + 75), (x + 170, y + 170)], HIGH, 32)
    ring(a, x, y, 112, HIGH, 20)
    put(a, 490, 120, "あなたの街の地図", 112, WHITE)
    put(a, 490, 985, "飛び地はある？", 126, MINT, seg(u, 0.1, 0.25))
    return a


OG = ("岐阜県", "大垣市")


def ogaki(a, cam, colors, edge=WHITE):
    for g, c in zip(town(*OG), colors):
        rings_on(a, cam, [g], c, 1, edge, 5)


def ogaki_three(j, u):
    cam = drift(fit(136.375, 35.2, 136.70, 35.435, (20, 170, 960, 920)), u, 0.05)
    cs = [xy(cam, g.mean(0)) for g in town(*OG)]
    if j == 0:
        a = land(cam)
        ogaki(a, cam, (MINT,) * 3)
        for i, c in enumerate(cs):
            k = seg(u, 0.1 + 0.12 * i, 0.2 + 0.12 * i)
            if k > 0:
                put(a, *(c if i < 2 else c + [0, -90]), str(i + 1), 150, WHITE, k)
        pulse(a, cs[int(u * 6) % 3], u, CORAL, 95)
        put(a, 490, 110, "岐阜県の大垣市", 128, WHITE)
        put(a, 930, 930, "なぜ3つ？", 150, WHITE, seg(u, 0.35, 0.5), "r")
        return a
    if j == 1:
        a = land(cam)
        q = seg(u, 0.15, 0.45)
        ogaki(a, cam, (mix(BROWN, MINT, q), MINT, mix(BROWN, MINT, q)))
        for i in (0, 2):
            d = cs[i] - cs[1]
            arrow(a, cs[1] + d * 0.12, cs[1] + d * (0.15 + 0.75 * max(q, 0.05)), CORAL, 20)
        put(a, 490, 110, "離れた町と合併", 128, WHITE)
        put(a, 930, 930, "間はほかの町", 116, WHITE, seg(u, 0.4, 0.55), "r")
        k = (u * 2) % 1
        dot(a, *(cs[1] + (cs[0] - cs[1]) * (0.15 + 0.75 * k)), 15, WHITE)
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.05, 0.4)
        put(a, 490, 130, "2006年", 200, MINT)
        for i, (g, c, n) in enumerate(zip(town(*OG), (CORAL, MINT, HIGH), ("上石津", "大垣", "墨俣"))):
            m = g.mean(0)
            p = (g - m) * [0.816, -1] * 3000
            at = np.array([(230, 610), (610, 560), (865, 560)][i], float)
            at = at + ((-60 * (1 - q), 0) if i == 0 else (60 * (1 - q), 0) if i == 2 else (0, 0))
            poly(a, p + at + [0, 6 * math.sin(u * 15 + i)], c)
            put(a, min(at[0], 830), 855 if i != 2 else 700, n, 104, c)
        put(a, 490, 1000, "3つで1つの市に", 104, WHITE, seg(u, 0.35, 0.5))
        return a
    if j == 3:
        a = blank()
        vbars(a, u, [("市役所側", 79.8, "80km²", MINT), ("上石津", 123.6, "124km²", CORAL)], base=870, top=340, size=136, word=108, width=290, start=0.02, end=0.45)
        put(a, 490, 115, "飛び地のほうが広い", 100, WHITE)
        if u > 0.45:
            y = 870 - 530 * 79.8 / 123.6
            line(a, [(560, y), (560 + 310 * seg(u, 0.45, 0.75), y)], WHITE, 10)
            put(a, 715, 730, "1.5倍", 124, WHITE, seg(u, 0.55, 0.65))
            dot(a, 560 + 310 * ((u * 3) % 1), y, 17, WHITE)
        return a
    if j == 4:
        a = blank()
        put(a, 60, 110, "全国に4つ", 140, WHITE, 1, "l")
        k = 870 / 563.9
        for i, (n, e, m) in enumerate((("日高町", 563.9, 428.3), ("伊達市", 274.0, 171.5), ("大垣市", 123.6, 79.8), ("南箕輪村", 20.28, 20.15))):
            q = seg(u, 0.02 + 0.11 * i, 0.15 + 0.11 * i)
            y = 260 + 200 * i
            put(a, 60, y, n, 84, WHITE, max(q, 0.02), "l")
            if q > 0:
                box(a, 60, y + 55, 60 + max(e * k * q, 4), y + 92, CORAL)
                box(a, 60, y + 96, 60 + max(m * k * q, 4), y + 133, MINT)
        put(a, 930, 560, "飛び地", 84, CORAL, 1, "r")
        put(a, 930, 670, "役所の側", 84, MINT, 1, "r")
        i = int(u * 12) % 4
        dot(a, 28, 260 + 200 * i, 15, WHITE)
        return a
    a = blank()
    q = 0.5 - 0.5 * math.cos(u * 12)
    for x, c, s in ((250, MINT, 4), (730, CORAL, 9)):
        d = (90 * q) * (1 if x < 400 else -1)
        patch(a, x + d, 660, 235, c, s)
        for i in range(4):
            house(a, x + d - 80 + 150 * (i % 2), 640 + 130 * (i // 2), 0.8, HIGH, "#2f8f78")
    put(a, 490, 130, "あなたの街は？", 130, WHITE)
    put(a, 490, 310, "合併した？", 140, MINT, seg(u, 0.08, 0.2))
    return a
