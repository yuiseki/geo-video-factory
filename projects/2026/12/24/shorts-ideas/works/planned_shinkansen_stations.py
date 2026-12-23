"""断られた新幹線の駅と、あとから造られた駅。根拠は projects/_ideas/planned-shinkansen-stations/research/findings.md。"""

from kit import *

K82 = "国会会議録（1982年2月27日 衆議院）"
K83 = "国会会議録（1983年10月6日 参議院）"
U82 = "https://kokkai.ndl.go.jp/txt/109605267X00219820227/247"
U83 = "https://kokkai.ndl.go.jp/txt/110013830X00119831006/241"
MADE = [("新富士", "東海道"), ("掛川", "東海道"), ("三河安城", "東海道"), ("新尾道", "山陽"), ("東広島", "山陽"), ("厚狭", "山陽")]

WORKS = {
    "twelve-refused": dict(
        probe="",
        title="国鉄が断っていた新幹線の12の駅、そのあといくつできた？",
        sub="東海道・山陽新幹線 ｜ 国鉄の時代",
        head="いくつできた？",
        lines=[
            ("国鉄が断っていた新幹線の12の駅は、そのあと、いくつできた？", "国鉄が断った12の駅|いくつできた？", K82),
            ("少なくとも6つ、できました。掛川駅や、東広島駅などです。", "少なくとも6つ|掛川 東広島など", f"{K82} ほか ／ 線路：{OSM}"),
            ("国鉄の総裁は、駅の要望を、聞く耳を持たずに断ったそうです。", "国鉄の総裁|「聞く耳持たぬ」", K82),
            ("駅が増えると、列車の着く時間が、おそくなるからです。", "駅が増えると|着く時間がおそい", f"{K82} ／ 模式図"),
            ("ところが1988年の同じ日に、5つの駅が開業しました。", "1988年の同じ日に|5駅が開業", "国会会議録（1990年4月27日 衆議院）"),
            ("では、新幹線が1つの駅にとまると、何分おそくなるでしょうか？", "1つの駅にとまると|何分おそい？", "模式図"),
        ],
        basis=["国鉄に届いていた要望 (12 駅)", "国鉄に届いていた要望 (名が確かな 11 駅のうち 6 駅)", "国鉄に届いていた要望 (総裁の答弁) / 親の点検", "国鉄に届いていた要望 (到達時分がおくれる)", "shinkansen-station-offset の findings.md「地元がお金を出した駅」(1988-03-13)", "1 駅とまると何分おそくなるか (one-stop で答える)"],
        note="12 の駅のうち、名前が会議録で確かめられたのは 11。語りは「少なくとも」。",
        description=f"""1982年2月27日の国会で、国鉄の総裁は、東海道新幹線と山陽新幹線だけで12の駅の要望があり、「ちょっと聞く耳持たぬ」ように断ってきたと話しました。同じ答えの中で、場合によっては相談に乗る姿勢に変えた、とも述べています。

12の駅のうち、名前を会議録で確かめられたのは11です。このうち6つが、あとで駅になりました。新富士、掛川、三河安城、新尾道、東広島の5駅は1988年3月13日、厚狭駅は1999年の開業です。

出典・素材
国会会議録検索システム {U82}
同 https://kokkai.ndl.go.jp/txt/111805268X00219900427/89
運輸白書（昭和61年度） https://www.mlit.go.jp/hakusyo/transport/shouwa61/ind000401/001.html
線路の形　{S_OSM}
{S_PREF}""",
    ),
    "one-stop": dict(
        probe="",
        title="新幹線が1つの駅にとまると、何分おそくなる？",
        sub="全国の新幹線 ｜ とまる時間",
        head="何分おそくなる？",
        lines=[
            ("新幹線が1つの駅にとまると、列車は、何分おそくなるでしょうか？", "1つの駅にとまると|何分おそくなる？", "模式図"),
            ("国鉄は、5分から8分くらい、と国会で答えています。", "国鉄の答えは|5分から8分", K83),
            ("とまる時間のほかに、速さを落として、また上げる時間がかかります。", "速さを落として|また上げるから", "模式図"),
            ("うしろの速い列車を待つと、10分から15分、おそくなるとされました。", "速い列車を待つと|10分から15分", K83),
            ("いまの車両なら、計算では、3分から4分ほどで済みます。", "いまの車両なら|3分から4分", f"計算値（平らでまっすぐな線路、1分とまる場合） ／ {K83}"),
            ("東京から新大阪まで、途中の全部の駅にとまると、何分増えるでしょう？", "途中の15駅に全部|とまると何分？", "模式図"),
        ],
        basis=["1 駅とまると何分おそくなるか", "1 駅とまると何分おそくなるか (1983-10-06 の答弁)", "1 駅とまると何分おそくなるか (計算の考え方)", "1 駅とまると何分おそくなるか (十分ないし十五分)", "1 駅とまると何分おそくなるか (2.9〜3.8 分)", "東海道新幹線の途中の駅は 15 (品川から京都)"],
        note="3〜4 分は、地図動画の制作側の計算。概要欄に条件あり。",
        description=f"""新幹線が1つの駅にとまると、国鉄は1983年10月6日の国会で「五分から八分ぐらい」おそくなると答えました。うしろの速い列車に追い越される場合は「十分ないし十五分」です。当時の車両の話です。

いまの車両の3〜4分は、この動画の計算です。時速270kmまで約3分で加速し、駅に1分とまる場合で、2.9〜3.8分になりました。平らでまっすぐな線路と仮定し、時刻表の余裕の時間は入れていません。追い越しを待つと、計算では6〜9分ほどです。速さの図は模式図です。

出典・素材
国会会議録検索システム {U83}
加速の値　鉄道コム https://tetsudo.com/column/1462""",
    ),
    "station-price": dict(
        probe="",
        title="新幹線の駅を町に1つ造るには、いくらかかる？",
        sub="全国の新幹線 ｜ あとからできた駅",
        head="駅1つ、いくら？",
        lines=[
            ("新幹線の駅を、町に1つ造るには、いくらかかるでしょうか？", "新幹線の駅を1つ|いくらで造れる？", "模式図"),
            ("あとからできた4つの駅では、90億円から、140億円ほどでした。", "あとの4つの駅では|90億〜140億円", "神奈川県の事例集（それぞれの工事の時の金額）"),
            ("あとからできた12の駅のうち、10の駅は、地元がお金を出しました。", "12駅のうち10駅は|地元がお金を出した", "国会会議録・神奈川県の事例集などから集計"),
            ("宮城のくりこま高原駅では、10の町と村が、18億円を出しました。", "くりこま高原駅は|10町村で18億円", "宮城県公文書館だより 第43号"),
            ("長野県の千曲市は、250億円以上とされて、駅をあきらめました。", "千曲市の駅は|250億円以上で断念", "信濃毎日新聞（2017年12月5日） ／ 模式図"),
            ("もし、あなたの町に新幹線の駅ができるなら、いくら出せますか？", "あなたの町の駅に|いくら出せる？", "模式図"),
        ],
        basis=["あとから造られた駅 (厚狭 91、本庄早稲田 115、新富士 133、三河安城 137)", "あとから造られた駅 (同じ 4 駅の額)", "あとから造られた駅 (12 のうち 10)", "あとから造られた駅 (くりこま高原、県 20 億円と 10 町村 18 億円)", "題の答え (b) 千曲", "問いかけ"],
        note="",
        description=f"""開業したあとの新幹線に足された駅の費用を並べました。厚狭駅が約91億円、本庄早稲田駅が約115億円、新富士駅が約133億円、三河安城駅が約137億円です。工事の年が違い、物価はそろえていません。ほかに、くりこま高原駅は46億円の見込みで、もっと安い駅もあります。

あとから足された駅は12で、三島駅と品川駅を除く10駅は、地元が費用を負担する駅です。数えたのは、この動画の制作側です。くりこま高原駅は、県が20億円、9つの町と1つの村が18億円を負担する合意でした。千曲市の駅は、線路の傾きをゆるめる工事が必要で、駅を含めて安くても250億〜350億円とされ、地元の同盟会は2018年に解散しました。

出典・素材
神奈川県 事例集 https://www.pref.kanagawa.jp/docs/r8s/documents/jireishoukai.html
宮城県公文書館だより 第43号 https://www.pref.miyagi.jp/documents/16030/dayori43.pdf
信濃毎日新聞 2017年12月5日（ウェブアーカイブ） https://web.archive.org/web/20171214181112/http://www.shinmai.co.jp/news/nagano/20171205/KT171205ASI000006000.php
千曲市（ウェブアーカイブ） https://web.archive.org/web/20180820142048/http://www.city.chikuma.lg.jp/docs/2018022800025/""",
    ),
}


def loco(a, x, y, s=1.0, color=ICE, cars=1):
    """右向きの新幹線。x は先頭、y はレール。"""
    for i in range(1, cars):
        o = x - (385 + 8 + 240 * (i - 1)) * s
        box(a, o - 230 * s, y - 112 * s, o, y - 16 * s, color)
        box(a, o - 230 * s, y - 44 * s, o, y - 34 * s, WATER)
        for k in range(3):
            box(a, o - (210 - 66 * k) * s, y - 92 * s, o - (170 - 66 * k) * s, y - 62 * s, BG)
    t = np.linspace(0, 1, 20)
    nose = np.stack([x - 170 * s * (1 - t), y - (112 - 92 * t**2.2) * s], 1)
    poly(a, np.vstack([[(x - 385 * s, y - 16 * s), (x - 385 * s, y - 112 * s)], nose, [(x - 8 * s, y - 16 * s)]]), color)
    box(a, x - 385 * s, y - 44 * s, x - 20 * s, y - 34 * s, WATER)
    for k in range(3):
        box(a, x - (365 - 62 * k) * s, y - 92 * s, x - (325 - 62 * k) * s, y - 62 * s, BG)
    poly(a, [(x - 150 * s, y - 98 * s), (x - 112 * s, y - 92 * s), (x - 96 * s, y - 72 * s), (x - 150 * s, y - 72 * s)], BG)


def clock(a, x, y, rad, turn, share=0.0, color=CORAL):
    """時計。turn は針の回り (1 で 1 周)。share は色を付ける割合 (60 分のうち)。"""
    dot(a, x, y, rad, HIGH, 0)
    if share > 0.002:
        z = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi * share, 60)
        poly(a, np.vstack([[(x, y)], np.stack([x + rad * 0.93 * np.cos(z), y + rad * 0.93 * np.sin(z)], 1)]), color)
    for i in range(12):
        e = math.pi / 6 * i
        dot(a, x + rad * 0.84 * math.cos(e), y + rad * 0.84 * math.sin(e), max(5, rad * 0.04), BG, 0)
    e = -math.pi / 2 + 2 * math.pi * turn
    line(a, [(x, y), (x + rad * 0.74 * math.cos(e), y + rad * 0.74 * math.sin(e))], BG, max(8, int(rad * 0.08)), halo=False)
    dot(a, x, y, rad * 0.07, BG, 0)


def station(a, x, y, s=1.0, color=HIGH):
    """高架の駅。x は真ん中、y は地面。"""
    for d in (-300, -100, 100, 300):
        box(a, x + (d - 18) * s, y - 150 * s, x + (d + 18) * s, y, GREY)
    box(a, x - 380 * s, y - 180 * s, x + 380 * s, y - 145 * s, GREY)
    box(a, x - 330 * s, y - 330 * s, x + 330 * s, y - 310 * s, color)
    poly(a, [(x - 370 * s, y - 325 * s), (x + 370 * s, y - 325 * s), (x + 300 * s, y - 390 * s), (x - 300 * s, y - 390 * s)], CORAL)
    for d in (-280, 0, 280):
        box(a, x + (d - 9) * s, y - 325 * s, x + (d + 9) * s, y - 180 * s, color)


def twelve_refused(j, u):
    if j == 0:
        a = blank()
        put(a, 490, 90, "駅を造ってほしい", 100, WHITE)
        for i in range(12):
            x, y = 150 + 226 * (i % 4), 285 + 235 * (i // 4)
            box(a, x - 88, y - 98, x + 88, y + 98, HIGH)
            for k in range(3):
                line(a, [(x - 58, y - 55 + 42 * k), (x + (58 if k < 2 else 10), y - 55 + 42 * k)], GREY, 12, halo=False)
            q = seg(u, 0.05 + 0.04 * i, 0.1 + 0.04 * i)
            cross(a, x, y, 72, CORAL, q, 20)
        put(a, 490, 985, "12の駅、その後は？", 100, WHITE, seg(u, 0.5, 0.62))
        k = int(u * 24) % 12
        ring(a, 150 + 226 * (k % 4), 285 + 235 * (k // 4), 108, WHITE, 6)
        return a
    if j == 1:
        cam = drift(fit(130.2, 32.6, 140.4, 37.2, (0, 180, 980, 900)), u, 0.05)
        a = land(cam)
        for n in ("東海道", "山陽"):
            line(a, xy(cam, between(n, *r.ENDS[n])), ICE, 10)
        ups = {"新富士": (20, 80), "掛川": (-10, 85), "三河安城": (-40, 165), "新尾道": (20, 95), "東広島": (-30, 170), "厚狭": (-20, 95)}
        for i, (n, t) in enumerate(MADE):
            p = xy(cam, r.tracks()[t]["st"][n][:2])
            q = seg(u, 0.05 + 0.06 * i, 0.13 + 0.06 * i)
            dot(a, *p, 24 * max(q, 0.05), MINT)
            if n in ("掛川", "東広島"):
                put(a, p[0] + (60 if n == "掛川" else 30), p[1] + 100, n, 110, MINT, q)
        put(a, 60, 160, "6つできた", 180, WHITE, seg(u, 0.35, 0.48), "l")
        k = MADE[int(u * 18) % 6]
        pulse(a, xy(cam, r.tracks()[k[1]]["st"][k[0]][:2]), u, WHITE, 42)
        return a
    if j == 2:
        a = blank()
        person(a, 490, 1000, 2.9, HIGH)
        box(a, 270, 860, 710, 1080, BROWN)
        s = 6 * math.sin(u * 18)
        q = seg(u, 0.05, 0.25)
        box(a, 60, 110 + s, 920, 490 + s, WHITE, max(q, 0.1))
        poly(a, [(430, 488 + s), (560, 488 + s), (500, 575 + s)], WHITE, max(q, 0.1))
        put(a, 490, 220 + s, "ちょっと", 116, MINT, q)
        put(a, 490, 375 + s, "聞く耳持たぬ", 134, CORAL, seg(u, 0.2, 0.38))
        put(a, 490, 965, "国鉄の総裁", 84, WHITE)
        return a
    if j == 3:
        a = blank()
        put(a, 60, 100, "駅が少ない", 92, WHITE, 1, "l")
        put(a, 60, 580, "駅が多い", 92, WHITE, 1, "l")
        for y in (400, 880):
            line(a, [(40, y), (940, y)], GREY, 12, halo=False)
        for x in (60, 920):
            for y in (400, 880):
                box(a, x - 12, y - 10, x + 12, y + 50, WHITE)
        for x in (275, 490, 705):
            box(a, x - 55, 885, x + 55, 910, CORAL)
            put(a, x, 960, "駅", 84, CORAL)
        f = min(u / 0.62, 1)
        loco(a, 260 + 660 * f, 400, 0.62, ICE)
        w = u * 1.02
        g = 0.0
        for i in range(4):  # 走る区間と、とまる区間を交互に
            g += min(max((w - 0.25 * i) / 0.15, 0), 1) * 0.25
        loco(a, 200 + 580 * min(g, 1), 880, 0.5, MINT)
        put(a, 930, 235, "先に着く", 110, ICE, seg(u, 0.6, 0.7), "r")
        put(a, 930, 710, "おくれる", 110, CORAL, seg(u, 0.6, 0.7), "r")
        return a
    if j == 4:
        a = blank()
        box(a, 60, 60, 480, 480, HIGH)
        box(a, 60, 60, 480, 165, CORAL)
        put(a, 270, 112, "1988年", 88, WHITE)
        put(a, 270, 255, "3月", 110, WHITE)
        put(a, 270, 395, "13日", 140, WHITE)
        put(a, 720, 200, "同じ日に", 104, WHITE)
        put(a, 720, 360, "5駅", 220, MINT)
        for i, n in enumerate(("新富士", "掛川", "三河安城", "新尾道", "東広島")):
            q = seg(u, 0.1 + 0.08 * i, 0.18 + 0.08 * i)
            x, y = (270, 720)[i % 2] if i < 4 else 490, 600 + 165 * (i // 2)
            on = u > 0.6 and int(u * 16) % 5 == i
            box(a, x - 205, y - 68, x + 205, y + 68, mix(LAND, MINT, 0.7) if on else LAND)
            put(a, x, y, n, 92, WHITE, q)
        return a
    a = blank()
    clock(a, 270, 330, 220, u * 1.4)
    put(a, 720, 330, "+？分", 190, CORAL)
    box(a, 0, 905, 1080, 1080, LAND)
    station(a, 620, 905, 0.9)
    q = seg(u, 0.05, 0.6)
    loco(a, 250 + 560 * q, 745, 0.8, ICE)
    put(a, 490, 995, "1駅とまると？", 116, WHITE)
    return a


def one_stop(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 800, 1080, 1080, LAND)
        station(a, 500, 800, 1.15)
        loco(a, 120 + 640 * seg(u, 0, 0.5), 593, 1.0, ICE)
        clock(a, 175, 175, 140, u * 1.5)
        put(a, 640, 175, "+？分", 230, CORAL)
        put(a, 490, 950, "1つの駅にとまると", 100, WHITE)
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.05, 0.42)
        clock(a, 490, 320, 270, 8 / 60 * q, 8 / 60 * q)
        put(a, 490, 760, "5〜8分", 270, CORAL)
        put(a, 490, 960, "1983年の国鉄の答え", 92, WHITE)
        dot(a, 490 + 230 * math.cos(u * 14), 320 + 230 * math.sin(u * 14), 15, MINT, 0)
        return a
    if j == 2:
        a = blank()
        put(a, 60, 90, "列車の速さ", 100, WHITE, 1, "l")
        x = np.linspace(0, 1, 200)
        v = np.interp(x, [0, 0.2, 0.42, 0.55, 0.85, 1], [1, 1, 0, 0, 1, 1])
        p = np.stack([70 + 850 * x, 780 - 480 * v], 1)
        line(a, [(70, 300), (920, 300)], GREY, 8, 1, DASH, halo=False)
        line(a, [(70, 785), (920, 785)], GREY, 9, halo=False)
        q = max(seg(u, 0.02, 0.6), 0.01)
        c = cut(p, 0, q)
        if len(c) > 2:
            poly(a, np.vstack([[(c[0][0], 300)], c, [(c[-1][0], 300)]]), CORAL, 0.35)
        line(a, c, ICE, 18, halo=False)
        dot(a, *c[-1], 24, WHITE)
        put(a, 200, 860, "落とす", 92, WHITE, seg(u, 0.1, 0.25))
        put(a, 490, 860, "とまる", 92, CORAL, seg(u, 0.25, 0.4))
        put(a, 790, 860, "上げる", 92, WHITE, seg(u, 0.4, 0.55))
        put(a, 510, 440, "おくれ", 130, CORAL, seg(u, 0.5, 0.62))
        run(a, p, (u * 1.0) % 1, MINT, 0.02) if u > 0.6 else None
        note(a, y=990)
        return a
    if j == 3:
        a = blank()
        for y in (330, 560):
            line(a, [(0, y), (1080, y)], GREY, 14, halo=False)
        box(a, 200, 375, 780, 425, LAND)
        put(a, 490, 245 - 130, "追い越しを待つと", 100, WHITE)
        loco(a, 720, 330, 1.0, MINT)
        x = -200 + 1900 * ((u * 1.6) % 1)
        loco(a, x, 560, 1.0, ICE, 3)
        put(a, 490, 750, "10〜15分", 204, CORAL, seg(u, 0.15, 0.3))
        put(a, 490, 940, "おそくなる", 120, WHITE, seg(u, 0.2, 0.35))
        return a
    if j == 4:
        a = blank()
        put(a, 60, 100, "1駅とまると", 110, WHITE, 1, "l")
        k = 870 / 8
        for y, n, lo, hi, t, c, s in ((270, "国鉄の時代", 5, 8, "5〜8分", GREY, 0.0), (620, "いまの車両", 3, 4, "3〜4分", MINT, 0.2)):
            q = seg(u, s, s + 0.25)
            put(a, 60, y, n, 76, WHITE, 1, "l")
            put(a, 940, y, t, 124, c, q, "r")
            box(a, 60, y + 95, 60 + max(k * lo * q, 4), y + 205, c)
            box(a, 60 + k * lo * q, y + 95, 60 + max(k * hi * q, 5), y + 205, mix(c, BG, 0.45))
        loco(a, 60 + 1000 * seg(u, 0.35, 1), 1000, 0.7, ICE)
        line(a, [(0, 1002), (1080, 1002)], GREY, 9, halo=False)
        return a
    a = blank()
    put(a, 170, 120, "東京", 110, WHITE)
    put(a, 760, 985, "新大阪", 104, WHITE)
    p = np.array([(90, 240), (890, 240), (890, 430), (90, 430), (90, 620), (890, 620), (890, 810), (90, 810), (90, 900)], float)
    p = np.array([(90, 230), (890, 230), (890, 440), (90, 440), (90, 650), (890, 650), (890, 860)], float)
    line(a, p, ICE, 14, halo=False)
    f = min(u * 1.02, 1) * 16
    i = int(f)
    g = (i + seg(f - i, 0.0, 0.6)) / 16
    for k in range(17):
        q = cut(p, 0, max(k / 16, 0.0005))[-1]
        dot(a, *q, 25, CORAL if 0 < k <= g * 16 + 0.01 and k < 16 else WHITE)
    x, y = cut(p, 0, max(min(g, 1), 0.0005))[-1]
    ring(a, x, y, 44, MINT, 12)
    put(a, 380, 830, "+何分？", 170, CORAL)
    return a


def station_price(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 850, 1080, 1080, LAND)
        for x in (90, 200, 860):
            house(a, x, 850, 0.8)
        station(a, 530, 850, 0.95 * max(seg(u, 0, 0.25), 0.3))
        s = 8 * math.sin(u * 16)
        box(a, 170, 90 + s, 810, 400 + s, HIGH)
        dot(a, 225, 145 + s, 18, BG, 0)
        put(a, 490, 245 + s, "？億円", 210, CORAL)
        put(a, 490, 965, "駅を1つ造るには", 110, WHITE)
        return a
    if j == 1:
        a = blank()
        put(a, 60, 85, "駅の費用（億円）", 92, WHITE, 1, "l")
        vbars(a, u, [("厚狭", 91, "91", GREY), ("本庄", 115, "115", GREY), ("新富士", 133, "133", GREY), ("安城", 137, "137", CORAL)], base=850, top=330, size=108, word=72, end=0.5)
        note(a, "本庄＝本庄早稲田駅　安城＝三河安城駅", y=1010)
        x = 40 + 225 * 3.5
        ring(a, x, 240, 118 + 6 * math.sin(u * 22), WHITE, 8) if u > 0.5 else None
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.05, 0.5)
        n = int(10 * q + 0.01)
        for i in range(12):
            x, y = 150 + 226 * (i % 4), 330 + 190 * (i // 4)
            c = MINT if i < n else LAND
            box(a, x - 90, y - 22, x + 90, y + 62, c)
            poly(a, [(x - 104, y - 20), (x + 104, y - 20), (x + 76, y - 68), (x - 76, y - 68)], mix(c, BG, 0.3))
            for d in (-52, 0, 52):
                box(a, x + d - 16, y, x + d + 16, y + 62, BG)
        put(a, 60, 140, "12駅のうち", 84, WHITE, 1, "l")
        put(a, 930, 130, f"{n}駅", 170, MINT, 1, "r")
        put(a, 490, 920, "地元がお金を出した", 100, WHITE)
        k = int(u * 20) % 10
        ring(a, 150 + 226 * (k % 4), 330 + 190 * (k // 4), 112, WHITE, 6)
        return a
    if j == 3:
        a = blank()
        put(a, 490, 90, "くりこま高原駅", 110, WHITE)
        c = (490, 560)
        for i in range(10):
            t = -math.pi / 2 + 2 * math.pi * i / 10
            p = (c[0] + 380 * math.cos(t), c[1] + 330 * math.sin(t))
            house(a, p[0], p[1] + 45, 0.62, HIGH, CORAL if i < 9 else ICE)
            f = (u * 2.2 + i * 0.1) % 1
            e = (p[0] + (c[0] - p[0]) * f * 0.62, p[1] + (c[1] - p[1]) * f * 0.62)
            dot(a, *e, 17, MINT)
        put(a, *c, "18億円", 170, MINT, seg(u, 0.1, 0.25))
        put(a, 490, 1005, "9つの町と1つの村", 92, WHITE)
        return a
    if j == 4:
        a = blank()
        put(a, 60, 105, "千曲市の駅", 110, WHITE, 1, "l")
        put(a, 490, 285, "250億円以上", 158, CORAL, seg(u, 0.2, 0.35))
        poly(a, [(0, 900), (1080, 560), (1080, 1080), (0, 1080)], GREEN)
        line(a, [(0, 895), (1080, 555)], GREY, 16, halo=False)
        line(a, [(270, 790), (810, 790)], CORAL, 10, 1, DASH)
        x = -100 + 760 * seg(u, 0, 0.9)
        for i in range(3):
            v = x - 150 * i
            t = math.atan2(-340, 1080)
            m = np.array([(v - 68, -78), (v + 68, -78), (v + 68, -12), (v - 68, -12)], float)
            co, si = math.cos(t), math.sin(t)
            q = np.stack([m[:, 0] * co - m[:, 1] * si, 895 + m[:, 0] * si + m[:, 1] * co], 1)
            poly(a, q, ICE)
        put(a, 560, 925, "線路が傾いている", 92, WHITE, seg(u, 0.4, 0.55))
        note(a, y=1040)
        return a
    a = blank()
    s = 0.5 + 0.5 * math.sin(u * 9 - 1.2)
    station(a, 690, 480, 0.68, HIGH)
    person(a, 170, 480, 2.0, MINT)
    line(a, [(0, 482), (1080, 482)], GREY, 9, halo=False)
    f = (u * 2) % 1
    x = 260 + 170 * f
    y = 300 - 110 * math.sin(math.pi * f)
    dot(a, x, y, 34, HIGH)
    put(a, 490, 640, "いくら出せる？", 130, WHITE)
    line(a, [(110, 830), (870, 830)], GREY, 18, halo=False)
    line(a, [(110, 830), (110 + 760 * max(s, 0.02), 830)], MINT, 24, halo=False)
    dot(a, 110 + 760 * s, 830, 44, WHITE)
    put(a, 90, 955, "0円", 92, WHITE, 1, "l")
    put(a, 920, 955, "もっと", 92, WHITE, 1, "r")
    return a
