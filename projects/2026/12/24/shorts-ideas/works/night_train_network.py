"""夜行列車で朝に着けた街。根拠は projects/_ideas/night-train-network/research/findings.md。"""

import csv

from kit import *

C_TT = "時刻表の転記から集計（夜18時〜翌1時に出て、朝4時〜9時に着く街）"
C_TT2 = "時刻表の転記から集計（1973年7月と2005年2月） ／ 列車はおもな幹線の本数"
K74 = "国会会議録（1974年3月15日 衆議院）"
S_TT = """昔の時刻　個人の転記サイト「時刻表置き場」https://tabletrain.blog.fc2.com/ から集計
2026年の時刻　JR西日本 https://www.jr-odekake.net/railroad/train/sunriseseto_izumo/pdf/jikokuhyo.pdf"""

WORKS = {
    "night-cities": dict(
        probe="",
        title="東京か大阪から夜行列車で朝に着ける県庁の街は、いくつある？",
        sub="全国の夜行列車 ｜ 1973年と2026年",
        head="いくつある？",
        lines=[
            ("東京か大阪から、夜行列車で朝に着ける県庁の街は、いくつある？", "夜行列車で朝に着く街|いくつある？", "模式図"),
            ("2026年の時点で5つです。50年ほど前は、29でした。", "1973年は29の街|2026年は5つ", f"{C_TT} ／ 県の形：国勢調査の境界データ"),
            ("5つの街へは、サンライズという1組の寝台列車が、運んでくれます。", "運ぶのは1組|サンライズだけ", "JR西日本の時刻表（2026年12月）"),
            ("2005年までに、列車は6割以上減りました。でも街は3割ほどです。", "列車は6割以上減った|街は3割ほど", C_TT2),
            ("街の数が大きく減ったのは、そのあとです。21が、5になりました。", "2005年のあとに|21から5へ", C_TT),
            ("国鉄は、なぜ、新幹線の夜行列車を、走らせなかったのでしょうか？", "新幹線の夜行列車は|なぜ無かった？", "模式図"),
        ],
        basis=["数え方", "題の答え (1973 年 7 月 29、2026 年 12 月 5)", "題の答え (サンライズ瀬戸と出雲)", "本数が減った順 (114 から 40 で 65 %、29 から 21 で 28 %)", "題の答え (21 から 5)", "新幹線の夜行の計画 (night-shinkansen で答える)"],
        note="昔の時刻は個人の転記。公開の前に、元の時刻表と照合するのが望ましい。last-train-reach の Shorts と近い時期に出さない。",
        description=f"""東京か大阪を夜18時から翌1時までに出て、翌朝4時から9時までに乗り換えなしで着ける、都道府県庁のある街を数えました。1973年7月は29、1987年1月は25、2005年2月は21、2026年12月は5（東京、横浜、静岡、岡山、高松）です。高松は1973年の29には入っていません。

毎日走る特急、急行、定期の快速だけで、季節の列車と夜行の普通列車は入れていません。東京と大阪も、相手の街から朝に着ければ数えました。境目の時刻を変えると、数は少し変わります。夜行列車の本数は、おもな幹線で1973年7月の114本から、2005年2月の40本になりました。昔の時刻は、個人が時刻表から書き写した資料によります。

出典・素材
{S_TT}
{S_PREF}""",
    ),
    "night-shinkansen": dict(
        probe="",
        title="国鉄は、なぜ新幹線の夜行列車を走らせなかった？",
        sub="東京から博多 ｜ 1970年代の計画",
        head="なぜ夜行は無かった？",
        lines=[
            ("国鉄は、なぜ、新幹線の夜行列車を、走らせなかったのでしょうか？", "新幹線の夜行列車|なぜ走らなかった？", "線路：国土数値情報（鉄道） ／ 国勢調査の境界"),
            ("夜の騒音と振動、それに、夜に線路を直す時間が、理由でした。", "夜の騒音と|線路を直す時間", "国会会議録（1977年4月26日 衆議院）"),
            ("ただ、国鉄は、いつかは、やらなければいけない、と話していました。", "国鉄の人の話|いつかはやる", K74),
            ("東京から博多までの6時間半は、夜行を選ぶ長さだ、と考えたのです。", "東京から博多まで|6時間半", K74),
            ("2026年の夏、岐阜羽島駅で6時間休む新幹線が走りました。", "2026年の夏|岐阜羽島で6時間休む", "マイナビニュース、鉄道コムの記事"),
            ("新幹線で夜を越すなら、あなたは、どこへ行きたいですか？", "新幹線で夜を越すなら|どこへ行く？", "模式図"),
        ],
        basis=["新幹線の夜行の計画", "新幹線の夜行の計画 (1977-04-26 の総裁の答弁)", "新幹線の夜行の計画 (1974-03-15 の答弁) / 親の点検", "新幹線の夜行の計画 (6 時間半)", "いまの動き (2026-08-08 の東海道ルミエールエクスプレス)", "問いかけ"],
        note="年末年始に近いと話題に合う (2026 年末にも夜通し走る新幹線の予定)。年が明けたら 4 行目の後の動きを確かめる。",
        description=f"""国鉄は、1975年の博多開業のころ、新幹線の夜行列車を考えていました。1974年の国会で、常務理事は「当然いつかの時期にはやらなければいけない」と話しています。しかし、夜の騒音と振動、夜の保守の時間を理由に、走らせませんでした。

2026年8月8日には、東京を22時に出て、新大阪に翌朝6時59分に着く新幹線が走りました。岐阜羽島駅で約6時間停まる、特別な列車です。毎日の列車ではありません。

出典・素材
国会会議録検索システム https://kokkai.ndl.go.jp/txt/107204209X01019740315/35
同 https://kokkai.ndl.go.jp/txt/108003830X01619770426/102
2026年の列車　マイナビニュース https://news.mynavi.jp/article/20260622-4615857
同　鉄道コム https://www.tetsudo.com/news/4305/
線路の形　国土数値情報（鉄道、国土交通省）を加工、CC BY 4.0 https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2025.html
{S_PREF}""",
    ),
}
NOW = ("東京", "横浜", "静岡", "岡山", "高松")


@lru_cache(1)
def towns29():
    base = IDEAS / "night-train-network/trial"
    at = {x["c"]: (float(x["x"]), float(x["y"])) for x in csv.DictReader(open(base / "capital-xy.csv"))}
    got = {x["県庁所在地"] for x in csv.DictReader(open(base / "out/capitals.csv")) if x["年月"] == "1973/07"}
    assert len(got) == 29 and set(NOW) - got == {"高松"}
    return [(n, at[n]) for n in sorted(got, key=lambda n: -at[n][1])] + [("高松", at["高松"])]


def sky(a, u, top=0, bottom=1080):
    """夜空と月。"""
    rng = np.random.default_rng(4)
    for i in range(46):
        x, y = rng.uniform(10, 1070), rng.uniform(top, bottom)
        dot(a, x, y, 2.5 + 2 * abs(math.sin(u * 9 + i)), GREY, 0)


def moon(a, x, y, s=1.0):
    dot(a, x, y, 80 * s, HIGH, 0)
    dot(a, x + 36 * s, y - 22 * s, 70 * s, BG, 0)


def coach(a, x, y, s=1.0, color=WATER, lit=HIGH, n=2):
    """寝台列車の客車。x は右の端、y はレール。"""
    for i in range(n):
        o = x - i * 330 * s
        box(a, o - 320 * s, y - 175 * s, o, y - 26 * s, color)
        box(a, o - 320 * s, y - 60 * s, o, y - 48 * s, WHITE)
        for k in range(4):
            for h in (-158, -108):
                box(a, o + (-296 + 76 * k) * s, y + h * s, o + (-246 + 76 * k) * s, y + (h + 36) * s, lit)
        for k in (-270, -220, -100, -50):
            dot(a, o + k * s, y - 17 * s, 17 * s, GREY, 0)


def loco(a, x, y, s=1.0, color=ICE, n=1, lit=BG):
    """右向きの新幹線。x は先頭、y はレール。"""
    for i in range(1, n + 1):
        o = x - (393 + 240 * (i - 1)) * s
        box(a, o - 232 * s, y - 112 * s, o, y - 16 * s, color)
        box(a, o - 232 * s, y - 44 * s, o, y - 34 * s, WATER)
        for k in range(3):
            box(a, o - (210 - 66 * k) * s, y - 92 * s, o - (170 - 66 * k) * s, y - 62 * s, lit)
    t = np.linspace(0, 1, 20)
    nose = np.stack([x - 170 * s * (1 - t), y - (112 - 92 * t**2.2) * s], 1)
    poly(a, np.vstack([[(x - 385 * s, y - 16 * s), (x - 385 * s, y - 112 * s)], nose, [(x - 8 * s, y - 16 * s)]]), color)
    box(a, x - 385 * s, y - 44 * s, x - 20 * s, y - 34 * s, WATER)
    for k in range(3):
        box(a, x - (365 - 62 * k) * s, y - 92 * s, x - (325 - 62 * k) * s, y - 62 * s, lit)
    poly(a, [(x - 150 * s, y - 98 * s), (x - 112 * s, y - 92 * s), (x - 96 * s, y - 72 * s), (x - 150 * s, y - 72 * s)], BG)


def track(a, y):
    line(a, [(0, y), (1080, y)], GREY, 14, halo=False)


def night_cities(j, u):
    if j == 0:
        a = blank()
        sky(a, u, 0, 760)
        moon(a, 800, 190, 1.4)
        box(a, 0, 905, 1080, 1080, LAND)
        track(a, 905)
        coach(a, 560 + 620 * u, 900, 1.25, WATER, HIGH, 4)
        put(a, 60, 140, "夜に出て", 130, WHITE, 1, "l")
        put(a, 60, 310, "朝に着く街", 130, WHITE, 1, "l")
        put(a, 490, 550, "いくつある？", 140, MINT, seg(u, 0.15, 0.3))
        return a
    if j == 1:
        cam = drift(fit(129.4, 31.6, 142.0, 41.4, (30, 60, 960, 1030)), u, 0.05)
        a = land(cam)
        q = seg(u, 0.42, 0.58)
        k = 0
        for i, (n, p) in enumerate(towns29()):
            g = seg(u, 0.01 + 0.008 * i, 0.06 + 0.008 * i)
            keep = n in NOW
            if n == "高松":
                g = q
                if q <= 0:
                    continue
            dot(a, *xy(cam, p), 23 * max(g, 0.05), mix(CORAL, MINT if keep else DIM_, q), 5)
            if keep and q > 0.5:
                pulse(a, xy(cam, p), u + k, WHITE, 36)
            k += 1
        put(a, 60, 130, f"{29 - round(24 * q)}", 280, CORAL if q < 0.5 else MINT, 1, "l")
        put(a, 60, 345, "1973年" if q < 0.5 else "2026年", 112, WHITE, 1, "l")
        return a
    if j == 2:
        a = blank()
        sky(a, u, 0, 420)
        track(a, 420)
        coach(a, 700 + 330 * u, 415, 1.15, CORAL, HIGH, 3)
        moon(a, 860, 110, 0.9)
        put(a, 60, 110, "サンライズ", 140, WHITE, 1, "l")
        for i, n in enumerate(("東京", "横浜", "静岡", "岡山", "高松")):
            x, y = (180, 490, 800, 335, 645)[i], 590 if i < 3 else 790
            on = int(u * 10) % 5 == i
            q = seg(u, 0.05 + 0.08 * i, 0.15 + 0.08 * i)
            box(a, x - 140, y - 80, x + 140, y + 80, mix(LAND, MINT, 0.65) if on else LAND)
            put(a, x, y, n, 116, WHITE, q)
        put(a, 490, 975, "1組の列車で5つの街", 92, MINT)
        return a
    if j == 3:
        a = blank()
        put(a, 490, 95, "1973年から2005年", 100, WHITE)
        for y, name, v, t, c, s in ((270, "夜行列車", 0.65, "-65％", CORAL, 0.02), (640, "朝に着ける街", 0.28, "-28％", MINT, 0.22)):
            q = seg(u, s, s + 0.26)
            put(a, 60, y, name, 88, WHITE, 1, "l")
            box(a, 60, y + 85, 930, y + 215, c)
            x = 930 - 870 * v * q
            box(a, x, y + 85, 930, y + 215, LAND)
            line(a, [(x, y + 75), (x, y + 225)], WHITE, 8, halo=False)
            put(a, 940, y, t, 120, c, q, "r")
        coach(a, 200 + 900 * u, 1040, 0.62, WATER, HIGH, 2)
        return a
    if j == 4:
        a = blank()
        put(a, 940, 90, "朝に着ける街", 110, WHITE, 1, "r")
        pts = [(1973, 29), (1987, 25), (2005, 21), (2026, 5)]
        x = lambda v: 110 + 760 * (v - 1973) / 53  # noqa: E731
        y = lambda n: 850 - 20 * n  # noqa: E731
        line(a, [(60, 852), (940, 852)], GREY, 8, halo=False)
        p = [(x(v), y(n)) for v, n in pts]
        q = max(seg(u, 0.02, 0.5), 0.01)
        line(a, p, CORAL, 18, q, halo=False)
        for i, ((v, n), c) in enumerate(zip(pts, p)):
            g = seg(u, 0.02 + 0.14 * i, 0.12 + 0.14 * i)
            dot(a, *c, 24 * max(g, 0.05), WHITE)
            put(a, c[0], c[1] - 85, n, 150 if i > 1 else 104, MINT if i == 3 else WHITE, g)
        for v in (1973, 2005, 2026):
            put(a, x(v), 915, v, 80, GREY)
        pulse(a, p[3], u, MINT, 42) if u > 0.5 else None
        note(a, "2005年と2026年の間は目安", y=1015)
        return a
    a = blank()
    sky(a, u, 0, 800)
    moon(a, 190, 190, 1.3)
    box(a, 0, 880, 1080, 1080, LAND)
    track(a, 880)
    loco(a, 700 + 420 * u, 875, 1.2, ICE, 3, HIGH)
    put(a, 620, 200, "新幹線の夜行", 100, WHITE)
    put(a, 490, 480, "なぜ無かった？", 128, CORAL)
    return a


DIM_ = "#5d5b62"


def worker(a, x, y, s, f, c=CORAL):
    """線路を直す人。"""
    person(a, x, y, s, c)
    box(a, x - 30 * s, y - 150 * s, x + 30 * s, y - 132 * s, HIGH)
    t = -0.9 + 0.7 * math.sin(f)
    p = (x + 24 * s, y - 70 * s)
    e = (p[0] + 100 * s * math.cos(t), p[1] + 100 * s * math.sin(t))
    line(a, [p, e], HIGH, max(6, int(10 * s)), halo=False)
    dot(a, *e, 15 * s, GREY, 0)


@lru_cache(1)
def tokaido_sanyo():
    """東京から博多までの線路。projects/_ideas/line-shapes/trial/01_paths.py で取り出す。"""
    return np.array(json.loads((HERE / "out/data/line-shapes-tokaido-sanyo.json").read_text())["path"])


def night_shinkansen(j, u):
    if j == 0:
        cam = drift(fit(129.6, 32.6, 140.6, 37.0, (50, 380, 930, 960)), u, 0.05)
        a = land(cam)
        p = xy(cam, tokaido_sanyo())
        line(a, p, ICE, 20)
        pin(a, p[0], "東京", 0, 95, 110, WHITE, 1, 24)
        pin(a, p[-1], "博多", 0, -85, 110, WHITE, 1, 24)
        moon(a, 850, 940, 0.9)
        run(a, p, u * 0.95, WHITE)
        put(a, 490, 110, "夜の新幹線", 150, WHITE)
        put(a, 490, 270, "なぜ無かった？", 128, CORAL)
        return a
    if j == 1:
        a = blank()
        line(a, [(490, 40), (490, 1040)], GREY, 8, halo=False)
        put(a, 245, 110, "騒音と振動", 84, CORAL)
        put(a, 730, 110, "線路を直す", 84, MINT, seg(u, 0.35, 0.48))
        house(a, 345, 860, 1.6)
        for i in range(4):
            f = (u * 2 + i / 4) % 1
            t = np.linspace(-0.55, 0.55, 30)
            c = (50, 800)
            rr = 60 + 190 * f
            line(a, np.stack([c[0] + rr * np.cos(t), c[1] + rr * np.sin(t)], 1), mix(CORAL, BG, f * 0.8), 14, halo=False)
        for x in (20, 65):
            box(a, x, 740, x + 35, 860, ICE)
        line(a, [(0, 866), (478, 866)], GREY, 10, halo=False)
        put(a, 245, 330, "夜", 200, WHITE)
        put(a, 730, 330, "夜", 200, WHITE)
        for x, d in ((610, 0), (800, 1.7)):
            worker(a, x, 860, 1.7, u * 26 + d)
        line(a, [(502, 866), (1080, 866)], GREY, 16, halo=False)
        for i in range(8):
            box(a, 520 + 70 * i, 874, 556 + 70 * i, 896, BROWN)
        return a
    if j == 2:
        a = blank()
        s = 7 * math.sin(u * 16)
        box(a, 60, 90 + s, 920, 590 + s, WHITE)
        poly(a, [(400, 588 + s), (540, 588 + s), (480, 680 + s)], WHITE)
        put(a, 490, 205 + s, "いつかは", 150, MINT)
        put(a, 490, 365 + s, "やらなければ", 130, WHITE, seg(u, 0.12, 0.25))
        put(a, 490, 500 + s, "いけない", 130, WHITE, seg(u, 0.22, 0.35))
        person(a, 490, 1050, 2.6, HIGH)
        put(a, 490, 975, "国鉄の常務理事", 92, WHITE)
        return a
    if j == 3:
        a = blank()
        sky(a, u, 0, 1080)
        put(a, 490, 170, "6時間半", 230, MINT)
        p = np.array([(120, 720), (860, 720)], float)
        t = np.linspace(0, 1, 60)
        c = np.stack([120 + 740 * t, 720 - 330 * np.sin(math.pi * t)], 1)
        line(a, c, GREY, 8, 1, DASH, halo=False)
        f = min(max(u * 1.05, 0.001), 1)
        m = cut(c, 0, f)[-1]
        moon(a, *m, 0.75)
        line(a, p, GREY, 16, halo=False)
        line(a, p, ICE, 20, f, halo=False)
        for x, n in ((120, "東京"), (860, "博多")):
            dot(a, x, 720, 30, WHITE)
            put(a, x, 830, n, 130, WHITE)
        put(a, 490, 985, "眠って行ける長さ", 100, WHITE, seg(u, 0.4, 0.55))
        return a
    if j == 4:
        a = blank()
        sky(a, u, 0, 380)
        put(a, 60, 105, "2026年の夏", 116, WHITE, 1, "l")
        put(a, 490, 300, "6時間休む", 180, MINT, seg(u, 0.25, 0.4))
        y = 640
        line(a, [(110, y), (870, y)], GREY, 16, halo=False)
        for x, n, t in ((120, "東京", "夜10時"), (560, "岐阜羽島", "ひと休み"), (870, "新大阪", "朝7時前")):
            dot(a, x, y, 28, MINT if n == "岐阜羽島" else WHITE)
            if n == "岐阜羽島":
                put(a, 500, y + 95, n, 96, MINT)
            else:
                put(a, x, y + 215, n, 96, WHITE)
                put(a, x, y + 320, t, 84, ICE)
        f = seg(u, 0.0, 0.28) * 0.58 + seg(u, 0.75, 1.0) * 0.42
        loco(a, 230 + 700 * f, y - 24, 0.55, ICE, 0)
        if 0.28 < u < 0.78:
            ring(a, 560, y, 50 + 8 * math.sin(u * 24), MINT, 9)
        return a
    a = blank()
    box(a, 60, 60, 920, 560, HIGH)
    box(a, 100, 100, 880, 520, BG)
    rng = np.random.default_rng(7)
    for i in range(14):  # 窓の外を流れる街の明かり
        w = rng.uniform(60, 120)
        x = (rng.uniform(0, 1100) - u * 900) % 1000 + 60
        x0, x1 = max(x, 100), min(x + w, 880)
        if x1 > x0:
            box(a, x0, 520 - rng.uniform(60, 190), x1, 520, LAND if i % 2 else mix(LAND, HIGH, 0.3))
    moon(a, 740, 210, 0.9)
    box(a, 60, 780, 920, 960, WATER)
    box(a, 60, 700, 330, 800, WHITE)
    dot(a, 250, 690, 62, HIGH, 0)
    poly(a, [(300, 790), (380, 690), (820, 700), (920, 790)], CORAL)
    put(a, 490, 330, "どこへ行く？", 140, WHITE)
    for i in range(3):
        f = (u * 1.2 + i / 3) % 1
        put(a, 330 + 60 * i, 640 - 70 * f, "z", 80, WHITE)
    return a
