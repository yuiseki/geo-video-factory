"""街の中心と駅: 金沢、熊本、新潟。根拠は projects/_ideas/city-centre-moved/research/findings.md。
画の塔は、地価公示の地点の値段。out/data/city-centre-moved-points.json に取り出してある。"""

from kit import *

CHI = "国土数値情報 地価公示（国土交通省）を加工"
EIICHI = "渋沢栄一伝記資料 第9巻"
S_CHI = "土地の値段　「国土数値情報（地価公示データ）」（国土交通省）を加工して作成 https://nlftp.mlit.go.jp/ksj/"

WORKS = {
    "kanazawa-top-land": dict(
        probe="E",
        title="金沢でいちばん高い土地は、なぜ片町から金沢駅前へ移った？",
        sub="石川県金沢市 ｜ 土地の値段",
        head="なぜ駅前へ？",
        lines=[
            ("金沢でいちばん高い土地は、なぜ、片町から、駅前へ移った？", "金沢の高い土地|なぜ駅前へ？", CHI),
            ("駅前が上がったからではなく、片町が、もっと下がったからです。", "駅前は上がらず|片町が大きく下落", CHI),
            ("5年で、駅前は12%、片町は28%下がりました。", "駅前は12%下落|片町は28%下落", CHI),
            ("金沢に新幹線が来たのは2015年。入れ替わりは、7年前です。", "新幹線が来る|7年も前だった", CHI),
            ("2026年には、駅前の値段は、片町の1.7倍になりました。", "2026年は駅前が|片町の1.7倍", CHI),
            ("あなたの街で、いちばん高い土地は、駅前でしょうか？", "あなたの街の高い土地|駅前にある？", CHI),
        ],
        basis=[
            "1. 動いた 11 の街 (金沢 1.92 km → 0.21 km、2008 年)",
            "3. 両方下がり、駅前の下がり方が小さかった",
            "3 (金沢 -12%、片町 -28%。2003 年 74 万円と 85 万円、2008 年 65 万円と 61 万円を読み直した)",
            "4. (金沢は開業 2015 年の 7 年前に動いた)",
            "pairs.csv (2026 年 本町 123 万円、片町 2 丁目 73 万 5 千円、1.67 倍)",
            "問いかけ",
        ],
        note="",
        description=f"""国が毎年調べる「地価公示」の地点で、金沢市のいちばん高い土地を追いかけました。1983年は片町にあり、2008年に、金沢駅の近くの本町の地点が抜きました。2003年から2008年に、本町は1平方メートル74万円から65万円へ、片町は85万円から61万円へ下がっています。

2026年は、本町が123万円、片町の同じ場所の比べでは73万5千円です。香林坊には96万5千円の地点もあります。調べる地点は街の全部ではありません。画の塔の高さは、その地点の値段です。

出典・素材
{S_CHI}""",
    ),
    "kumamoto-far-station": dict(
        probe="E",
        title="熊本市の街の中心は、新幹線の熊本駅から何キロ離れている？",
        sub="熊本県熊本市 ｜ 駅と街の中心",
        head="駅から何キロ？",
        lines=[
            ("熊本市の街の中心は、熊本駅から、何キロ離れている？", "熊本の街の中心|駅から何キロ？", CHI),
            ("いちばん高い土地で測ると、まっすぐで、2.4キロです。", "まっすぐ2.4キロ|高い土地で測った", CHI),
            ("その値段は、駅前でいちばん高い土地の、およそ10倍です。", "中心の値段は|駅前の約10倍", CHI),
            ("2011年に新幹線が来ても、中心は、動きませんでした。", "新幹線が来ても|中心は動かない", CHI),
            ("駅から離れていた36の街で、駅前へ動いたと言えるのは、11です。", "36の街のうち|動いたと言える11", CHI),
            ("金沢、鹿児島、名古屋。中心が駅前へ動いたのは、どの街？", "駅前へ動いたのは|どの街？", CHI),
        ],
        basis=[
            "5. 動かなかった街 (熊本 2.47 → 2.39 km)",
            "5 (2.39 km)。親の点検 2.41 km",
            "5 (248 万円と 24.7 万円)",
            "4 (熊本、鹿児島は来ても動かない)。verdict.csv shinkansen 2011",
            "答え (64 の街、1983 年に 500 m より遠かった 36 のうち 11)",
            "1 と 5 (金沢と名古屋は動いた、鹿児島は離れたまま。概要欄で答える)",
        ],
        note="",
        description=f"""国が毎年調べる「地価公示」で、いちばん高い地点を「街の中心」と見なしました。2026年の熊本市では下通にあり、熊本駅からまっすぐ2.4キロです。1平方メートル248万円で、駅から500メートル以内のいちばん高い地点は24万7千円でした。

三大都市の近郊をのぞく64の街のうち、1983年に中心が駅から500メートルより遠かったのは36。2026年までに駅前へ動いたと言えるのは11で、22は離れたままです。残る3つは、調べる地点が加わった影響かもしれないので、分けました。金沢と名古屋は駅前へ動き、鹿児島は離れたままです。

出典・素材
{S_CHI}""",
    ),
    "niigata-station-bridge": dict(
        probe="A",
        title="新潟駅は、なぜ街の中心から見て信濃川の向こう側にできた？",
        sub="新潟県新潟市 ｜ 明治時代の駅",
        head="なぜ川の向こう？",
        lines=[
            ("新潟駅は、なぜ、街の中心から見て、信濃川の向こう側？", "新潟駅はなぜ|信濃川の向こう側？", EIICHI),
            ("川に鉄道の橋をかけると、とても、お金がかかったからです。", "鉄道の橋には|大きなお金がかかる", EIICHI),
            ("街の人が、駅を嫌ったのではありません。街の中に欲しかったのです。", "駅を嫌ったのではない|街に欲しかった", EIICHI),
            ("1899年に、駅はバンダイバシの近くに置くと、決まります。", "1899年|万代橋の近くに決定", EIICHI),
            ("89年後、いちばん高い土地は、古町から駅の側へ移ります。", "89年後に|駅の側が高くなった", CHI),
            ("あなたの街の駅は、なぜ、その場所にできたのでしょうか？", "あなたの街の駅|なぜその場所？", EIICHI),
        ],
        basis=[
            "8. 駅はなぜ街の中心から離れて造られたか / 新潟",
            "8 (信濃川の橋に莫大な費用がかかるため、対岸に置かれた)",
            "8 (市民は市内に大きな駅を望んだ。住民が鉄道を嫌った話の反対)",
            "8 (1899 年に万代橋の近くへの設置を決議)",
            "1 (新潟 1.85 → 0.22 km、1988 年)。1988 - 1899 = 89",
            "問いかけ",
        ],
        note="",
        description=f"""明治の新潟の人たちは、街の中に大きな駅ができることを望んでいました。けれども信濃川に鉄道の橋をかけるには莫大な費用がかかり、駅は対岸に置かれます。会社は1899年（明治32年）に、万代橋の近くに駅を置くことを決議しました。

国が毎年調べる「地価公示」の地点では、1988年に、駅の近くの東大通が、古町を抜いて新潟市でいちばん高くなりました。川、橋、街の絵は模式図です。

出典・素材
明治の駅の話　『渋沢栄一伝記資料』第9巻 https://eiichi.shibusawa.or.jp/denkishiryo/digital/main/index.php?DK090005k_text
{S_CHI}""",
    ),
}


@lru_cache(1)
def points():
    return json.loads((HERE / "out/data/city-centre-moved-points.json").read_text())


def towers(a, cam, name, y0, y1, q, top, lit, h=520, w=26):
    """地価公示の地点を、値段の高さの塔で描く。lit は {地点の番号の判定: 色}。値段は y0 年から y1 年へ動く。"""
    d = points()[name]
    p0 = np.array(d[str(y0)])
    p1 = np.array(d[str(y1)])
    rows = []
    for x, y, v in p1:
        k = np.argmin(np.hypot(p0[:, 0] - x, p0[:, 1] - y))
        near = np.hypot(p0[k, 0] - x, p0[k, 1] - y) < 0.0004
        v0 = p0[k, 2] if near else v
        rows.append((y, x, v0 + (v - v0) * q))
    for y, x, v in sorted(rows, reverse=True):
        s = xy(cam, (x, y))
        if not (-20 < s[0] < 1100 and 0 < s[1] < 1090):
            continue
        c = next((c for (lx, ly), c in lit if math.hypot(lx - x, ly - y) < 0.0009), GREY)
        t = h * v / top
        k = w if c != GREY else w * 0.62
        poly(a, [(s[0] - k, s[1]), (s[0], s[1] + k * 0.5), (s[0], s[1] - t + k * 0.5), (s[0] - k, s[1] - t)], mix(c, BG, 0.25))
        poly(a, [(s[0] + k, s[1]), (s[0], s[1] + k * 0.5), (s[0], s[1] - t + k * 0.5), (s[0] + k, s[1] - t)], mix(c, BG, 0.05))
        poly(a, [(s[0] - k, s[1] - t), (s[0], s[1] - t + k * 0.5), (s[0] + k, s[1] - t), (s[0], s[1] - t - k * 0.5)], mix(c, WHITE, 0.35))


def floor(a, cam):
    box(a, 0, 0, 1080, 1080, LAND)
    for i in range(-14, 15):
        x = cam[3] + (i / 180) * cam[2]
        y = cam[4] + (i / 180) * cam[2]
        cv2.line(a, (int(x), 0), (int(x), 1080), rgb(EDGE), 2, cv2.LINE_AA)
        cv2.line(a, (0, int(y)), (1080, int(y)), rgb(EDGE), 2, cv2.LINE_AA)


HON, KATA = (136.649977, 36.577132), (136.653064, 36.561357)
KANA = fit(136.632, 36.553, 136.672, 36.588, (60, 440, 920, 1060))


def kanazawa_top_land(j, u):
    lit = [(HON, MINT), (KATA, CORAL)]
    if j in (0, 1):
        cam = drift(KANA, u, 0.05)
        a = blank()
        floor(a, cam)
        q = seg(u, 0.3, 0.75) if j == 0 else seg(u, 0.05, 0.5)
        towers(a, cam, "金沢市", 2003, 2008, q, 850000, lit, 330)
        h, k = xy(cam, HON), xy(cam, KATA)
        put(a, h[0] - 60, h[1] + 45, "駅前", 124, MINT, 1, "r")
        put(a, k[0] + 60, k[1] - 10, "片町", 124, CORAL, 1, "l")
        if j == 0:
            put(a, 490, 110, "いちばん高い土地", 112, WHITE)
        else:
            put(a, 490, 110, "どちらも下がった", 112, WHITE)
        if j == 0 and 850 - 240 * q > 740 - 90 * q:  # 抜かれるまでは、片町がいちばん高い
            ring(a, k[0], k[1] - 330 * (850 - 240 * q) / 850, 50 + 7 * math.sin(u * 22), WHITE, 9)
        else:
            ring(a, h[0], h[1] - 330 * (740 - 90 * q) / 850, 50 + 7 * math.sin(u * 22), WHITE, 9)
        note(a, "塔の高さ：地点の値段")
        return a
    a = blank()
    if j == 2:
        put(a, 490, 110, "2003年から2008年", 100, WHITE)
        line(a, [(40, 330), (940, 330)], GREY, 8, halo=False)
        for x, n, v, c in ((270, "駅前", 12, MINT), (710, "片町", 28, CORAL)):
            q = seg(u, 0.05, 0.48)
            y = 330 + 440 * v / 28 * q
            box(a, x - 130, 334, x + 130, max(y, 336), c)
            put(a, x, 245, n, 116, WHITE)
            put(a, x, y + 105, f"-{v * q:.0f}%", 170, c)
            if u > 0.5:
                d = 24 * ((u * 4) % 1)
                poly(a, [(x - 50, y - 70 + d), (x + 50, y - 70 + d), (x, y - 25 + d)], BG)
    elif j == 3:
        years(a, u, [(2003, "2003年", "片町が上"), (2008, "2008年", "駅前が上"), (2015, "2015年", "新幹線")], y=560, end=0.55, size=100, word=68)
        x = -200 + 1050 * seg(u, 0.45, 1)
        poly(a, [(x - 400, 930), (x + 90, 930), (x + 190, 985), (x + 170, 1010), (x - 400, 1010)], WHITE)
        for i in range(6):
            box(a, x - 370 + 75 * i, 945, x - 325 + 75 * i, 970, BG)
        box(a, 0, 988, max(x + 160, 1), 998, MINT)
        line(a, [(0, 1024), (1080, 1024)], GREY, 9, halo=False)
        put(a, 490, 110, "7年前だった", 140, WHITE)
    elif j == 4:
        cam = drift(KANA, u, 0.05)
        floor(a, cam)
        towers(a, cam, "金沢市", 2008, 2026, seg(u, 0.05, 0.5), 1230000, [(HON, MINT), ((136.6530, 36.5610), CORAL)], 340)
        h, k = xy(cam, HON), xy(cam, KATA)
        put(a, h[0] - 60, h[1] + 45, "駅前", 124, MINT, 1, "r")
        put(a, k[0] + 60, k[1] + 10, "片町", 124, CORAL, 1, "l")
        put(a, 930, 160, "1.7倍", 230, MINT, seg(u, 0.4, 0.55), "r")
        note(a, "塔の高さ：地点の値段")
    else:
        line(a, [(30, 930), (950, 930)], GREY, 10, halo=False)
        k = int(u * 8) % 4
        for i in range(4):
            x, on = 150 + 225 * i, i == k
            building(a, x, 926, 150, (300, 420, 350, 260)[i], MINT if on else LAND, BG if on else None)
        put(a, 490, 120, "いちばん高いのは？", 98, WHITE)
        ask(a, 490, 340, 300, WHITE, 1, u)
    return a


KST, KSH = (130.6891, 32.7898), (130.709143, 32.802449)
KUMA = fit(130.676, 32.778, 130.722, 32.816, (60, 390, 920, 1060))


def bullet(a, x, y, s=1.0):
    poly(a, [(x - 420 * s, y - 80 * s), (x + 60 * s, y - 80 * s), (x + 190 * s, y - 24 * s), (x + 170 * s, y), (x - 420 * s, y)], WHITE)
    for i in range(6):
        box(a, x + (-390 + 72 * i) * s, y - 62 * s, x + (-348 + 72 * i) * s, y - 38 * s, BG)
    box(a, x - 420 * s, y - 24 * s, x + 170 * s, y - 14 * s, MINT)


def kumamoto_far_station(j, u):
    a = blank()
    if j in (0, 1, 3):
        cam = drift(KUMA, u, 0.05)
        floor(a, cam)
        ys = (2008, 2026) if j == 3 else (2026, 2026)
        towers(a, cam, "熊本市", *ys, seg(u, 0.1, 0.5), 2480000, [(KSH, MINT)], 330)
        s, c = xy(cam, KST), xy(cam, KSH)
        dot(a, *s, 26, CORAL)
        put(a, s[0], s[1] + 90, "熊本駅", 112, CORAL)
        put(a, 940, c[1] + 130, "街の中心", 96, MINT, 1, "r")
        if j == 0:
            put(a, 60, 120, "何キロ？", 190, WHITE, 1, "l")
            line(a, [s, c], WHITE, 12, max(seg(u, 0.2, 0.9), 0.01), DASH)
        elif j == 1:
            line(a, [s, c], WHITE, 16)
            run(a, np.array([s, c]), (u * 1.6) % 1, WHITE)
            number(a, u, 2.4, "キロ", 150, 240, WHITE, ".1f", end=0.4, x=400)
        else:
            put(a, 60, 120, "2011年", 180, WHITE, 1, "l")
            bullet(a, s[0] - 900 + 900 * seg(u, 0.05, 0.5), s[1] - 30, 0.55)
            pulse(a, c - [0, 330 * (190 + 58 * seg(u, 0.1, 0.5)) / 248], u, WHITE)
        if j != 1:
            note(a, "塔：土地の値段", 940, 1015, "r")
        return a
    if j == 2:
        put(a, 490, 110, "同じ広さの値段", 120, WHITE)
        q = seg(u, 0.05, 0.5)
        base = 900
        for i in range(10):
            k = min(1, max(0, 10 * q - i))
            if k > 0:
                box(a, 540, base - 68 * i - 62 * k, 830, base - 68 * i, MINT)
        box(a, 150, base - 62, 440, base, CORAL)
        line(a, [(60, base + 4), (920, base + 4)], GREY, 8, halo=False)
        put(a, 295, 975, "駅前", 112, WHITE)
        put(a, 685, 975, "中心", 112, WHITE)
        put(a, 290, 560, "10倍", 200, MINT, seg(u, 0.4, 0.55))
        if u > 0.5:
            k = int(u * 20) % 10
            box(a, 540, base - 68 * k - 62, 830, base - 68 * k, mix(MINT, WHITE, 0.6))
    elif j == 4:
        put(a, 60, 120, "駅前へ動いた街", 116, WHITE, 1, "l")
        cells(a, u, 36, 11, cols=9, y0=230, w=860, end=0.45, round_=False)
        number(a, u, 11, "/ 36", 800, 300, end=0.45)
        note(a, "1983〜2026年 三大都市の近郊をのぞく")
        if u > 0.45:
            i = int(u * 24) % 11
            s = 860 / 9
            ring(a, 70 + s * (i % 9 + 0.5), 230 + s * (i // 9 + 0.5), 52, WHITE, 8)
    else:
        quiz(a, u, ["金沢", "鹿児島", "名古屋"], y0=340, step=240, size=150, head="中心が駅前へ")
    return a


def river(a, u, y0=430, y1=700):
    """斜めに流れる信濃川の模式図。"""
    p = [(0, y0 + 40), (1080, y0 - 40), (1080, y1 - 40), (0, y1 + 40)]
    poly(a, p, WATER)
    for i in range(7):
        x = (150 * i + 260 * u) % 1080
        y = y0 + 60 + (i * 53) % (y1 - y0 - 110)
        line(a, [(x, y), (x + 90, y - 7)], ICE, 6, halo=False)


def old_town(a, y, q=1.0):
    for i in range(7):
        house(a, 100 + 130 * i, y + 14 * (i % 2), 0.95 * q, HIGH, CORAL)


def depot(a, x, y, s=1.0, color=MINT):
    box(a, x - 170 * s, y - 120 * s, x + 170 * s, y, color)
    poly(a, [(x - 200 * s, y - 118 * s), (x + 200 * s, y - 118 * s), (x + 130 * s, y - 190 * s), (x - 130 * s, y - 190 * s)], mix(color, BG, 0.35))
    box(a, x - 35 * s, y - 80 * s, x + 35 * s, y, BG)
    dot(a, x, y - 150 * s, 26 * s, WHITE, 0)
    line(a, [(x, y - 150 * s), (x, y - 168 * s)], BG, 5, halo=False)
    line(a, [(x, y - 150 * s), (x + 12 * s, y - 146 * s)], BG, 5, halo=False)


def niigata_station_bridge(j, u):
    a = blank()
    if j in (0, 2, 3):
        box(a, 0, 0, 1080, 1080, LAND)
        river(a, u)
        old_town(a, 370)
        put(a, 490, 130, {0: "街の中心", 2: "駅が欲しい", 3: "1899年"}[j], 150, WHITE)
        if j == 0:
            put(a, 60, 560, "信濃川", 130, ICE, 1, "l")
            depot(a, 640, 950, 1.1)
            put(a, 60, 900, "新潟駅", 130, MINT, 1, "l")
            ask(a, 840, 560, 260, WHITE, seg(u, 0.25, 0.4), u)
        elif j == 2:
            q = seg(u, 0.1, 0.4)
            y = 960 - 560 * q
            depot(a, 490, y, 0.9, mix(MINT, GREY, 0.35 * (1 - q)))
            line(a, [(490, 965), (490, y + 25)], WHITE, 12, 1, DASH)
            for i in range(6):
                x = 100 + 60 * i if i < 3 else 740 + 60 * (i - 3)
                person(a, x, 455 - 14 * abs(math.sin(u * 22 + i)), 0.7, WHITE)
            put(a, 490, 880, "嫌ったのではない", 104, WHITE, seg(u, 0.45, 0.6))
        else:
            box(a, 280, 392, 350, 740, BROWN)
            for i in range(7):
                line(a, [(280, 420 + 48 * i), (350, 420 + 48 * i)], HIGH, 5, halo=False)
            put(a, 390, 565, "万代橋", 124, WHITE, 1, "l")
            q = seg(u, 0.25, 0.42)
            if q > 0:
                depot(a, 490, 950 - 160 * (1 - q), 1.05)
            if u > 0.42:
                ring(a, 490, 870, 150 + 150 * ((u * 2.5) % 1), mix(WHITE, LAND, (u * 2.5) % 1), 8)
            person(a, 315, 420 + 330 * ((u * 0.9) % 1), 0.6, WHITE)
        note(a)
        return a
    if j == 1:
        put(a, 490, 130, "鉄道の橋", 190, WHITE)
        waves(a, 860, u)
        n = 8
        for i in range(n):  # 橋脚と橋げたが、お金を積んで伸びる
            q = seg(u, 0.05 + 0.085 * i, 0.14 + 0.085 * i)
            x = 75 + 122 * i
            if q > 0:
                box(a, x - 16, 700, x + 16, 700 + 250 * q, GREY)
                line(a, [(x - 61, 690), (x - 61 + 122 * q, 690)], CORAL, 26, halo=False)
                line(a, [(x - 61, 600), (x, 690)], CORAL, 10, q, halo=False)
                line(a, [(x + 61, 600), (x, 690)], CORAL, 10, q, halo=False)
                for k in range(int(1 + 4 * q)):
                    cv2.ellipse(a, (x, 540 - 22 * k), (44, 16), 0, 0, 360, rgb(HIGH), -1, cv2.LINE_AA)
                    cv2.ellipse(a, (x, 540 - 22 * k), (44, 16), 0, 0, 360, rgb(BROWN), 3, cv2.LINE_AA)
        put(a, 490, 330, "大きなお金", 130, HIGH, seg(u, 0.35, 0.5))
        note(a)
    elif j == 4:
        cam = drift(fit(139.030, 37.903, 139.075, 37.934, (60, 400, 920, 1040)), u, 0.05)
        floor(a, cam)
        f, s = (139.044786, 37.9227847), (139.060142, 37.9140519)
        q = seg(u, 0.1, 0.5)
        towers(a, cam, "新潟市", 1984, 1988, q, 2100000, [(f, CORAL), (s, MINT)], 320)
        p, k = xy(cam, f), xy(cam, s)
        put(a, p[0], p[1] + 85, "古町", 124, CORAL)
        put(a, k[0], k[1] + 85, "駅の側", 124, MINT)
        put(a, 60, 120, "1988年", 180, WHITE, 1, "l")
        ring(a, k[0], k[1] - 320 * (1.27 + 0.83 * q) / 2.1, 48 + 7 * math.sin(u * 22), WHITE, 9)
        note(a, "塔の高さ：地点の値段")
    else:
        line(a, [(0, 940), (1080, 940)], GREY, 12, halo=False)
        for i in range(24):
            x = (48 * i - 130 * u) % 1100
            line(a, [(x, 952), (x, 985)], BROWN, 14, halo=False)
        depot(a, 490, 934, 1.9)
        f = (u * 1.3) % 1
        for i in range(3):
            box(a, -420 + 1500 * f + 150 * i, 850, -280 + 1500 * f + 150 * i, 925, CORAL)
            box(a, -400 + 1500 * f + 150 * i, 865, -300 + 1500 * f + 150 * i, 892, WHITE)
        ask(a, 490, 310, 420, WHITE, 1, u)
    return a
