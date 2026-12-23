"""地下街の話。根拠は projects/_ideas/underground-malls/research/findings.md。"""

import csv

from kit import *

C_MLIT = "国土交通省の地下街の一覧（2024年3月末）から数えた値"
S_MLIT = "地下街の一覧　国土交通省「地下街の耐震対策状況について」令和5年度末 https://www.mlit.go.jp/toshi/content/001751289.pdf"

WORKS = {
    "underground-2001": dict(
        title="大きな地下街は、なぜ新しく造られなくなった？",
        sub="全国の地下街 ｜ 1950年代から2014年",
        head="なぜ止まった？",
        lines=[
            ("大きな地下街は、なぜ、新しく造られなくなったのでしょうか？", "大きな地下街は|なぜ造られない？", "画：模式図"),
            ("国が厳しく抑え、造るお金も、重くなったからかもしれません。", "国が厳しく抑えて|お金も重くなった", "国土交通省の資料 ／ 天神地下街の年史 ／ 画：模式図"),
            ("1973年の国の通達が、地下街を、厳しく抑えました。", "1973年の通達で|厳しく抑えられた", "国土交通省「地下街の安心避難対策ガイドライン」"),
            ("地下街がいちばん多く開いたのは、その前の、1960年代でした。", "いちばん多いのは|1960年代の24か所", C_MLIT),
            ("一覧にある大きな地下街は、2001年に開いた広島が、最後です。", "大きな地下街は|2001年の広島が最後", "国土交通省の一覧（2024年3月末） ／ 広さは二次資料を含む"),
            ("では、東京の地下街で、お店の広さは、全体の何割でしょうか？", "東京の地下街で|お店は何割？", "画：模式図"),
        ],
        basis=["5. なぜ減ったか", "5. 費用が重い (仮説の節。天神の 160 億円と 218 億円)", "5. 1973年7月の 4 省庁の通達", "3. 1960年代 24 か所", "3. 1 万平方メートル以上は 2001年4月の広島が最後", "4. 東京の地下街は、店より駐車場の方が広い (別の回で答える)"],
        note="国の一覧は2024年3月末まで。そのあとの開業は確かめていない。広さは二次資料を含む。",
        description=f"""国土交通省の2024年3月末の一覧にある77か所を、開いた年と広さで並べました。いちばん多く開いたのは1960年代の24か所です。延べ1万平方メートル以上で新しく開いた地下街は、2001年4月の広島の紙屋町シャレオが最後でした。

1972年の大阪のデパートの火災のあと、1973年の国の通達で新しい地下街は厳しく抑えられました。通達は2001年に廃止されましたが、一覧では大きな地下街は戻っていません。費用が重いことなどが理由と考えられますが、1つには決められません。小さな地下街は2014年まで開いています。福岡の天神地下街は2005年に南へ延びました。広さは二次資料を含みます。

出典・素材
{S_MLIT}
通達のいきさつ　国土交通省「地下街の安心避難対策ガイドライン」 https://www.mlit.go.jp/toshi/content/001365723.pdf
費用　天神地下街の40年史 https://tenchika.com/assets/pdf/service/ayumi40.pdf""",
    ),
    "underground-parking": dict(
        title="東京の地下街で、お店の広さは全体の何割？",
        sub="東京の地下街 ｜ 13か所の合計",
        head="お店は何割？",
        lines=[
            ("東京の地下街で、お店の広さは、全体の何割でしょうか？", "東京の地下街で|お店は何割？", "画：模式図"),
            ("お店は2割ほどです。いちばん広いのは、駐車場で、およそ4割です。", "お店は約2割|駐車場は約4割", "東京都の地下街の一覧（13か所）を合計した値"),
            ("駐車場は、お店の、およそ1.9倍の広さがあります。", "駐車場の広さは|お店の約1.9倍", "東京都の地下街の一覧（13か所）を合計した値"),
            ("全国でも、少なくとも17の地下街が、駐車場と一緒に造られました。", "全国でも17か所は|駐車場と一緒", "国の一覧の77か所を、市や会社の資料で調べた値"),
            ("新潟市の地下街は、お店の収益で、建設費をまかなう考えでした。", "お店の収益で|建設費をまかなう", "新潟市「西堀ローサの概要」 ／ 画：模式図"),
            ("あなたの街の地下街の、さらに下には、何があるでしょうか？", "あなたの街の|地下街の下は何？", "画：模式図"),
        ],
        basis=["4. 東京の地下街は、店より駐車場の方が広い", "4. 駐車場 42%、店舗 22%", "4. 駐車場は店の 1.9 倍", "4. 駐車場と一体: 少なくとも 17 か所", "4. 新潟市の資料「建設費の捻出が課題」「地下商店街の収益で賄う」", "4. なぜ造られたか"],
        note="",
        description=f"""東京都の一覧にある地下街13か所を足すと、延べ約22万6千平方メートルのうち、駐車場が42%、お店が22%、地下の道が20%でした。残りは機械室などです。一覧には、いまは無い2か所も入っていますが、小さいので割合は変わりません。

国の一覧の77か所のうち、駐車場と一体で造られたと資料で確かめられたのは17か所です。確かめられていない所もあるので、「少なくとも」と言っています。新潟市の西堀ローサは、2025年3月に店の営業を終えました。

出典・素材
東京の広さ　東京都の地下街の一覧（オープンデータ）を合計
{S_MLIT}
新潟　新潟市「西堀ローサの概要」 https://www.city.niigata.lg.jp/business/shoko/nishiborichika/chika_arikata.files/1-3_shisetsu.pdf""",
    ),
}


@lru_cache(1)
def malls():
    r = csv.DictReader(open(IDEAS / "underground-malls/trial/malls.csv"))
    return sorted((int(x["open_ym"][:4]) + (int(x["open_ym"][5:7]) - 1) / 12, float(x["area_m2"]), x["name"]) for x in r)


def under(a, u, depth=2, deck=1.0, shops=True, y0=360):
    """道の下の断面。上は道、1 段目は店、2 段目は駐車場。"""
    box(a, 0, y0, 1080, 1080, BROWN)
    box(a, 0, y0 - 14, 1080, y0 + 24, GREY)
    for i, (x, h) in enumerate(((70, 200), (190, 280), (800, 250), (930, 190))):
        building(a, x, y0 - 14, 100, h, LAND)
    for i in range(2):
        car(a, (340 + 420 * i + 560 * u) % 1200 - 60, y0 - 12, 0.8, (CORAL, ICE)[i])
    w = 830 * deck
    if w < 4:
        return
    box(a, 490 - w / 2, y0 + 90, 490 + w / 2, y0 + 340, BG)
    if shops:
        for i in range(5):
            x = 145 + 172 * i
            if abs(x - 490) < w / 2 - 60:
                box(a, x - 66, y0 + 160, x + 66, y0 + 340, HIGH)
                box(a, x - 72, y0 + 140, x + 72, y0 + 182, (MINT, CORAL, ICE)[i % 3])
        for i in range(3):
            x = 180 + (240 * i + 330 * u) % 640
            if abs(x - 490) < w / 2 - 40:
                person(a, x, y0 + 338, 0.8, "#5d5b62")
    if depth > 1:
        box(a, 490 - w / 2, y0 + 390, 490 + w / 2, y0 + 600, BG)


def coins(a, x, y, n, u, w=74):
    for i in range(int(n)):
        cy = y - 24 * i
        cv2.ellipse(a, (round(x), round(cy)), (w, 22), 0, 0, 360, rgb(MINT), -1, cv2.LINE_AA)
        cv2.ellipse(a, (round(x), round(cy)), (w, 22), 0, 0, 360, rgb("#2f8f78"), 5, cv2.LINE_AA)


def underground_2001(j, u):
    if j == 0:
        a = blank()
        under(a, u, 1, 1)
        ask(a, 490, 880, 330, WHITE, seg(u, 0.15, 0.3), u)
        return a
    if j == 1:
        a = blank()
        under(a, u, 1, 1 - 0.35 * seg(u, 0.05, 0.4))
        q = seg(u, 0.1, 0.35)
        for side in (-1, 1):  # 両側から抑える手
            x = 490 + side * (415 - 145 * q)
            box(a, min(x, x + side * 60), 440, max(x, x + side * 60), 710, CORAL)
            arrow(a, (x + side * 220, 575), (x + side * 80, 575), CORAL, 24)
        coins(a, 490, 1010, 1 + 9 * seg(u, 0.4, 0.8), u, 120)
        put(a, 190, 900, "費用", 110, WHITE, seg(u, 0.4, 0.5))
        put(a, 200, 790, "国の抑え", 88, CORAL, seg(u, 0.15, 0.3))
        return a
    if j == 2:
        a = blank()
        x0 = 150
        q = seg(u, 0, 0.2)
        poly(a, [(x0, 90 + 80 * (1 - q)), (830, 90 + 80 * (1 - q)), (830, 1030), (x0, 1030)], HIGH)
        put(a, 490, 230, "国の通達", 130, WHITE)
        for i in range(6):
            line(a, [(230, 380 + 84 * i), (230 + (520 - 90 * (i % 3 == 2)) * seg(u, 0.05 * i, 0.05 * i + 0.2), 380 + 84 * i)], GREY, 20, halo=False)
        put(a, 490, 560, "1973年", 230, CORAL, seg(u, 0.12, 0.3))
        g = seg(u, 0.45, 0.55)
        if g > 0:  # 印を押す
            k = 1.6 - 0.6 * g
            ring(a, 660, 880, 118 * k, CORAL, 14)
            put(a, 660, 880, "抑制", 92, CORAL, g)
        pulse(a, (660, 880), u, CORAL, 142) if u > 0.6 else None
        return a
    if j == 3:
        a = blank()
        n = [11, 24, 21, 3, 4, 8, 6]
        names = ["50", "60", "70", "80", "90", "00", "10"]
        put(a, 940, 90, "開いた地下街の数", 88, WHITE, 1, "r")
        for i, v in enumerate(n):
            q = seg(u, 0.07 * i, 0.07 * i + 0.12)
            x, c = 112 + 126 * i, MINT if i == 1 else GREY
            h = 23 * v * q
            box(a, x - 46, 880 - h, x + 46, 880, c)
            put(a, x, 935, names[i], 76, WHITE)
            put(a, x, 880 - h - (80 if i == 1 else 56), v, 130 if i == 1 else 84, c, seg(q, 0.6, 1))
        line(a, [(40, 880), (940, 880)], GREY, 7, halo=False)
        line(a, [(345, 415), (345, 880)], CORAL, 9, seg(u, 0.5, 0.65), DASH)  # 70 の棒の中の 1973 年
        for i in range(3):
            person(a, 238, 860 - 150 * i - 9 * abs(math.sin(u * 15 + i)), 0.8, BG)
        put(a, 455, 480, "1973年の通達", 84, CORAL, seg(u, 0.6, 0.7), "l")
        note(a, "西暦の下2けた。10年ごと", y=1035)
        return a
    if j == 4:
        a = blank()
        X = lambda t: 75 + 830 * (t - 1955) / 60  # noqa: E731
        q = seg(u, 0, 0.5)
        now = 1955 + 60 * q
        for i, (t, s, name) in enumerate(malls()):
            if t <= now:
                r_ = 0.42 * math.sqrt(s / math.pi)
                y = 330 + (i * 197) % 380
                last = "シャレオ" in name
                dot(a, X(t), 520 if last else y, r_, MINT if last else ICE if t < 2001.3 else WHITE, 4)
        line(a, [(50, 850), (930, 850)], GREY, 8, halo=False)
        for v in (1960, 1980, 2001):
            put(a, X(v), 910, v, 80, MINT if v == 2001 else WHITE)
        dot(a, X(now), 850, 18, WHITE)
        g = seg(u, 0.45, 0.58)
        line(a, [(X(2001.25), 850), (X(2001.25), 560)], MINT, 8, g, halo=False)
        put(a, 930, 170, "2001年 広島", 120, MINT, g, "r")
        note(a, "丸の広さ＝延べ面積。大きい＝1万㎡以上")
        if g > 0.9:
            pulse(a, (X(2001.25), 520), u, MINT, 56)
        return a
    a = blank()
    under(a, u, 2, 1)
    ask(a, 490, 855, 230, WHITE, 1, u)
    return a


def underground_parking(j, u):
    if j == 0:
        a = blank()
        under(a, u, 1, 1)
        put(a, 490, 890, "お店は何割？", 150, WHITE, seg(u, 0.1, 0.25))
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0, 0.45)
        t = -math.pi / 2
        for name, v, c, on in (("駐車場", 0.418, CORAL, 0.35), ("お店", 0.222, MINT, 0.05), ("地下の道", 0.198, ICE, 0), ("ほか", 0.162, GREY, 0)):
            e = t + 2 * math.pi * v * q
            z = np.linspace(t, e, 80)
            poly(a, np.vstack([[(490, 540)], np.stack([490 + 440 * np.cos(z), 540 + 440 * np.sin(z)], 1)]), c)
            m = (t + e) / 2
            x, y = 490 + 262 * math.cos(m), 540 + 262 * math.sin(m)
            g = seg(u, 0.38, 0.5)
            if name in ("駐車場", "お店"):
                put(a, x, y - 60, name, 96, WHITE, g)
                put(a, x, y + 55, f"{v * 100:.0f}%", 140, WHITE, g)
            elif name == "地下の道":
                put(a, x + 20, y, "道 20%", 84, WHITE, g)
            t = e
        ring(a, 490, 540, 450 + 6 * math.sin(u * 18), WHITE, 6)
        return a
    if j == 2:
        a = blank()
        rows = [("お店", 50109, "1", MINT), ("駐車場", 94258, "1.9倍", CORAL)]
        vbars(a, u, rows, base=880, top=440, width=290, size=150, word=110)
        if u > 0.5:
            car(a, 715, 790 - 10 * abs(math.sin(u * 16)), 1.2, ICE)
            car(a, 715, 660 - 10 * abs(math.sin(u * 16 + 1)), 1.2, WHITE)
            person(a, 265, 865 - 8 * abs(math.sin(u * 15)), 1.2, BG)
        put(a, 60, 120, "広さの比べ", 104, WHITE, 1, "l")
        return a
    if j == 3:
        a = blank()
        k = 17 * seg(u, 0.05, 0.5)
        for i in range(77):
            x, y = 85 + 81 * (i % 11), 380 + 92 * (i // 11)
            box(a, x - 32, y - 32, x + 32, y + 32, CORAL if i < k else LAND)
            if i < k:
                car(a, x, y + 22 + 3 * math.sin(u * 18 + i), 0.31, WHITE)
        put(a, 60, 110, "全国の77か所", 84, WHITE, 1, "l")
        put(a, 60, 255, "駐車場つき", 92, CORAL, 1, "l")
        put(a, 930, 230, f"{round(k)}", 220, CORAL, 1, "r")
        note(a, "資料で確かめられた数", y=1040)
        return a
    if j == 4:
        a = blank()
        under(a, u, 2, 1, True, 330)
        for i in range(3):
            car(a, 200 + 170 * i, 918, 1.0, (CORAL, ICE, WHITE)[i])
        for i in range(6):  # 店のお金が、下の駐車場へ落ちる
            f = (u * 1.6 + i / 6) % 1
            x = 145 + 138 * i
            dot(a, x, 560 + 230 * f, 24, MINT)
        coins(a, 800, 912, 1 + 5 * seg(u, 0.1, 0.8), u, 70)
        put(a, 490, 1000, "お店の収益で建てる", 92, WHITE, seg(u, 0.25, 0.4))
        return a
    a = blank()
    under(a, u, 2, 1)
    k = int(u * 9) % 3
    for i, w in enumerate(("車", "電車", "水")):
        put(a, 200 + 290 * i, 855, w, 130, MINT if i == k else WHITE)
    ask(a, 490, 170, 230, WHITE, 1, u)
    return a
