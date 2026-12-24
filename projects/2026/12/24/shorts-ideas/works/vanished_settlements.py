"""人がいなくなった集落の、見込みと、その後と、引っ越し。根拠は projects/_ideas/vanished-settlements/research/findings.md。"""

from kit import *

C_24 = "国土交通省「過疎地域等における集落の状況」調査（2024年）"
C_TAKI = "日本財団図書館 農山漁村集落の再編の報告書（2001年）"
S_24 = "集落の調査　国土交通省 令和6年度の報告書 https://www.mlit.go.jp/kokudoseisaku/content/001903318.pdf\n前の回の調査　総務省 https://www.soumu.go.jp/main_content/000678497.pdf"
S_TAKI = "滝の移転　日本財団図書館「国土保全等の観点からの農山漁村集落の維持・再編に関する調査研究報告書」https://nippon.zaidan.info/seikabutsu/2001/00563/contents/00006.htm"

WORKS = {
    "ten-year-forecast": dict(
        title="10年以内に無くなると見られた499の集落、5年で人が去ったのは何か所？",
        sub="全国の集落 ｜ 国の調査",
        head="何か所が無人に？",
        lines=[
            ("無くなると見られた499の集落。5年で、いくつが無人に？", "10年以内に無くなる|499集落の5年後は", C_24),
            ("無人になった集落は、63です。8つのうち、1つでした。", "無人になったのは|63の集落", C_24),
            ("無くなると見ていたのは、住む人ではなく、役所の担当者でした。", "見込みを答えたのは|役所の担当者", C_24),
            ("逆に、続くと見られていた集落も、108、無人になりました。", "続くと見られた|108集落も無人に", C_24 + "（過疎地域）"),
            ("ただ、続くと見られた集落は何万もあり、割合では、わずかです。", "続く集落は何万も|割合ではわずか", "模式図"),
            ("無人になった集落の田んぼは、そのあと、どうなるのでしょうか？", "そのあと田んぼは|どうなる？", "模式図"),
        ],
        basis=["2節 2019年の答え 499", "2節 63 (12.6%) / 親の点検", "2節 見込みは役所の担当者の答え", "2節 逆向き 250のうち108", "2節 弱い所「存続」は数万", "6節 (次の作品 fields-after で答える)"],
        note="10年はまだたっていない。見込みが外れたとは言っていない",
        description=f"""国は、全国の市町村に、集落がこの先どうなりそうかを聞いています。2019年に「10年以内に無くなる可能性がある」と答えられた499の集落のうち、2024年までに人がいなくなったのは63（12.6%）でした。ほかに13の集落は、まわりの集落とまとまるなどの再編がありました。

10年はまだたっていないので、見込みが当たったか外れたかは分かりません。108は、過疎地域で2019年から2024年に無人になった250の集落のうち、前の回に「当面存続」と答えられていた数です。調査は、市町村が答えた範囲の数です。

出典・素材
{S_24}""",
    ),
    "fields-after": dict(
        title="人がいなくなった集落で、なぜ田んぼや畑の手入れが続いている？",
        sub="全国の集落 ｜ その後",
        head="なぜ手入れが続く？",
        lines=[
            ("無人になった集落で、なぜ、田んぼや畑の手入れが続いているのでしょうか？", "無人になった集落|なぜ手入れが続く？", "模式図"),
            ("引っ越した人たちが、元の集落へ通う所が、あるからです。", "引っ越した人が|通う所がある", "山形県、島根県などの集落の報告から ／ 模式図"),
            ("無人になった296の集落のうち、102で、手入れは良好でした。", "296集落のうち|102は手入れ良好", C_24),
            ("島根県益田市の集落には、8世帯ほどが、農作業に通っています。", "島根県益田市では|約8世帯が通う", "中国新聞 2026年3月24日 ／ " + "県の形：国勢調査の境界データ"),
            ("みんなが離れた京都市の集落に、また人が住み始めた例もあります。", "京都市では|また人が住んだ", "国勢調査の小地域 ／ 模式図"),
            ("あなたの家族が昔住んでいた所は、いま、どんな景色でしょうか？", "家族の昔の家は|どんな景色？", "模式図"),
        ],
        basis=["6節 跡地の管理", "6節 滝、岩栃、旧A村", "6節 296のうち良好102 (34.5%)", "6節 島根県益田市の岩栃 約8世帯", "6節 大原大見町 1973年に離村、2020年の国勢調査で人が住む", "(問いだけ)"],
        note="集落の名前と場所は、画面でも台詞でも出していない",
        description=f"""2019年から2024年に人がいなくなった296の集落のうち、102（34.5%）は、跡地の手入れが「良好」と答えられました。やや荒れた所は68、荒れた所は38、答えが無かった所は88です。引っ越した人が通って、田畑や道の手入れを続ける集落が、各地で報告されています。

京都市左京区には、1973年に全員が離れたあと、2020年の国勢調査で、また人が住んでいる集落があります。集落の数は、市町村が国の調査に答えた範囲のものです。

出典・素材
{S_24}
島根県の例　中国新聞 https://chugoku-np.co.jp/articles/-/804492
山形県の例　日本村落研究学会 https://jars.smoosy.atlas.jp/files/6561
京都市の集落の歩み　https://kanran-sha.net/archives/952
京都市の人口　令和2年国勢調査（総務省統計局、e-Stat）
{S_PREF}""",
    ),
    "move-together": dict(
        title="山形県の雪深い山の集落は、なぜ全員で引っ越した？",
        sub="山形県小国町 ｜ 1970年",
        head="なぜ全員で？",
        lines=[
            ("山形県の滝という集落は、なぜ、全員で引っ越したのでしょう？", "山形県の滝の人は|なぜ全員で移った？", C_PREF),
            ("5メートル以上の雪で、冬は、町の中心へ出られなかったからです。", "5m以上の雪で|冬は出られない", C_TAKI + " ／ 模式図"),
            ("滝から町の中心まで28キロ。冬は、途中で一泊することも。", "町まで28キロ|冬は途中で一泊も", C_TAKI + " ／ 模式図"),
            ("4戸は移りたくないと答えましたが、話し合って、36戸で移りました。", "話し合いの末|36戸の全部で", C_TAKI),
            ("それでも夏になると、10戸が滝へ戻って、暮らしました。", "夏になると|10戸が戻った", C_TAKI + " ／ 模式図"),
            ("36戸の引っ越し先、町の中と県の外、どちらが多かったでしょう？", "引っ越した先は|町の中？県の外？", C_TAKI),
        ],
        basis=["5節 小国町の滝", "5節 冬は雪5m以上で孤立", "5節 28 km / trivia 6章 途中で一泊", "trivia 6章 4戸が移転を望まず、全戸で移る / 5節 36戸", "6節 移転の後も10戸が夏に戻り", "5節 町内12、県内11、県外13 (概要欄に書いた)"],
        note="5行目の答えは県外 (13戸)。町内は12戸",
        description=f"""山形県小国町の滝では、1970年に36戸がそろって引っ越しました。冬は5メートル以上の雪で孤立し、町の中心までは28キロありました。町は、豪雪と水害のあとに117の集落を調べ、10の集落の70戸が移っています。

最後の問いの答えは「県の外」で13戸です。町の中は12戸、県の中のほかの町は11戸でした。移ったあとも、夏は10戸が戻り、2001年の報告の時には7戸が春から秋まで暮らしていました。雪と家の絵は模式図です。

出典・素材
{S_TAKI}
{S_PREF}""",
    ),
}


def hills(a, u=0.0, snow=False, sky=None):
    if sky:
        box(a, 0, 0, 1080, 1080, sky)
    for x, w, h, c in ((190, 760, 430, 0.45), (800, 820, 500, 0.6), (480, 700, 330, 0.75)):
        mountain(a, x, 720, w, h, mix(BG, GREEN, c), snow)
    box(a, 0, 715, 1080, 1080, WHITE if snow else mix(BG, GREEN, 0.7))


def paddies(a, u, y=760, grown=1.0):
    """田んぼ。稲が風にゆれる。"""
    for r_ in range(3):
        y0 = y + 100 * r_
        for c in range(4):
            x0 = 30 + 240 * c
            box(a, x0, y0, x0 + 222, y0 + 84, mix(WATER, GREEN, 0.4))
            for k in range(7):
                x = x0 + 20 + 30 * k
                line(a, [(x, y0 + 74), (x + 7 * math.sin(u * 16 + k + c), y0 + 74 - 48 * grown)], MINT, 6, halo=False)


def hamlets(a, u, n_dark, total=499, q=1.0, y0=300):
    """小さな家の升目。n_dark 個だけ明かりが消える。"""
    for i in range(total):
        x, y = 42 + 36.5 * (i % 25), y0 + 35 * (i // 25)
        dark = (i * 197) % total < n_dark
        c = CORAL if dark else HIGH
        box(a, x - 10, y - 4, x + 10, y + 10, c)
        poly(a, [(x - 14, y - 4), (x + 14, y - 4), (x, y - 16)], c)
    k = int(u * 40) * 197 % total
    box(a, 42 + 36.5 * (k % 25) - 5, y0 + 35 * (k // 25), 42 + 36.5 * (k % 25) + 5, y0 + 35 * (k // 25) + 10, BG)


def ten_year_forecast(j, u):
    if j == 0:
        a = blank()
        hamlets(a, u, 0)
        put(a, 60, 125, "499の集落", 150, WHITE, 1, "l")
        ask(a, 490, 660, 460, WHITE, seg(u, 0.35, 0.5), u)
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.05, 0.45)
        put(a, 60, 150, f"{63 * q:.0f}", 260, CORAL, 1, "l")
        put(a, 930, 200, "499のうち", 100, WHITE, 1, "r")
        for i in range(8):
            x, y = 150 + 225 * (i % 4), 640 + 290 * (i // 4)
            dark = i == 5 and u > 0.45
            house(a, x, y, 1.35, LAND if dark else HIGH, CORAL if dark else "#2f8f78")
            if not dark and (int(u * 14) + i) % 5:
                box(a, x + 34, y - 72, x + 62, y - 44, MINT)
        if u > 0.45:
            ring(a, 375, 850, 125 + 5 * math.sin(u * 22), CORAL, 10)
        note(a, "8つのうち1つ", 60, 1015)
        return a
    if j == 2:
        a = blank()
        building(a, 230, 960, 330, 520, GREY, HIGH)
        put(a, 230, 370, "役所", 130, WHITE)
        person(a, 560, 960, 2.0, MINT)
        q = seg(u, 0.1, 0.25)
        if q > 0:
            box(a, 440, 130, 950, 480, HIGH)
            poly(a, [(560, 478), (640, 478), (575, 580)], HIGH)
            put(a, 695, 220, "10年以内に", 84, WHITE, q)
            put(a, 695, 370, "無くなる", 104, CORAL, seg(u, 0.3, 0.4))
        for i in range(2):
            house(a, 740 + 160 * i, 960, 0.9)
            if int(u * 8) % 2 == i:
                box(a, 765 + 160 * i, 905, 785 + 160 * i, 925, MINT)
        line(a, [(20, 962), (960, 962)], GREY, 8, halo=False)
        return a
    if j == 3:
        a = blank()
        put(a, 60, 110, "続くと見られた集落", 100, WHITE, 1, "l")
        q = seg(u, 0.05, 0.48)
        number(a, u, 108, "が無人に", y=330, size=300, color=CORAL, start=0.05, end=0.48, unit_size=100)
        for i in range(108):
            x, y = 60 + 51 * (i % 18), 610 + 72 * (i // 18)
            on = i >= 108 * q
            c = HIGH if on else CORAL
            box(a, x - 15, y - 6, x + 15, y + 15, c)
            poly(a, [(x - 21, y - 6), (x + 21, y - 6), (x, y - 24)], c)
        k = int(u * 30) * 31 % 108
        ring(a, 60 + 51 * (k % 18), 607 + 72 * (k // 18), 31, WHITE, 5)
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.0, 0.5)
        n = int(60 * q) + 1
        for r_ in range(n):
            for c in range(72):
                x, y = 20 + 13 * c, 1035 - 13 * r_
                box(a, x, y, x + 8, y + 8, mix(HIGH, BG, 0.35))
        for i in range(11):
            box(a, 475 + 13 * (i % 4) - 1, 645 + 13 * (i // 4), 484 + 13 * (i % 4), 654 + 13 * (i // 4), CORAL)
        put(a, 60, 120, "続く集落は、何万も", 100, WHITE, 1, "l")
        pulse(a, (498, 662), u, CORAL, 52)
        put(a, 498, 800, "無人になった分", 92, CORAL, seg(u, 0.5, 0.62))
        note(a)
        return a
    a = blank()
    hills(a, u, sky=mix(BG, ICE, 0.35))
    paddies(a, u)
    house(a, 760, 740, 1.3, LAND, GREY)
    ask(a, 270, 330, 400, WHITE, 1, u)
    put(a, 715, 470, "田んぼは", 116, WHITE)
    return a


def fields_after(j, u):
    if j == 0:
        a = blank()
        hills(a, u, sky=mix(BG, ICE, 0.35))
        for x in (150, 330):
            house(a, x, 745, 1.25, LAND, GREY)
        paddies(a, u)
        put(a, 490, 115, "住む人は0なのに", 116, WHITE)
        ask(a, 700, 480, 380, WHITE, seg(u, 0.3, 0.45), u)
        return a
    if j == 1:
        a = blank()
        box(a, 0, 0, 1080, 1080, mix(BG, ICE, 0.35))
        mountain(a, 760, 640, 620, 430, mix(BG, GREEN, 0.6))
        box(a, 0, 635, 1080, 1080, mix(BG, GREEN, 0.6))
        for i, h in enumerate((300, 390, 260)):
            building(a, 90 + 120 * i, 660, 100, h, GREY, HIGH)
        house(a, 800, 660, 1.2, HIGH, GREY)
        line(a, [(0, 760), (1080, 760)], GREY, 90, halo=False)
        car(a, 60 + 720 * seg(u, 0.0, 0.85), 780, 1.7)
        put(a, 210, 175, "いまの家", 104, WHITE)
        put(a, 745, 130, "元の集落", 116, MINT)
        for k in range(8):
            x = 60 + 120 * k
            line(a, [(x, 1010), (x + 9 * math.sin(u * 16 + k), 900)], MINT, 12, halo=False)
        note(a, x=60, y=1030)
        return a
    if j == 2:
        a = blank()
        number(a, u, 102, "/ 296", y=140, size=230, x=490, start=0.05, end=0.5, unit_size=130)
        cells(a, u, 296, 102, MINT, LAND, cols=20, x0=50, y0=290, w=880, start=0.05, end=0.5, round_=False)
        k = int(u * 34) % 102
        if u > 0.5:
            s = 44
            ring(a, 50 + s * (k % 20 + 0.5), 290 + s * (k // 20 + 0.5), 28, WHITE, 6)
        note(a, "四角1つが1つの集落", 60, 1000)
        return a
    if j == 3:
        cam = drift(look("島根県", area=(60, 330, 920, 960)), u, 0.05)
        a = land(cam)
        city(a, cam, "島根県", "益田市", MINT)
        put(a, 60, 110, "島根県 益田市", 116, WHITE, 1, "l")
        for i in range(8):
            q = seg(u, 0.1 + 0.05 * i, 0.16 + 0.05 * i)
            if q > 0:
                car(a, 130 + 225 * (i % 4), 920 + 105 * (i // 4) + 5 * math.sin(u * 20 + i), 1.05 * q, (CORAL, ICE, HIGH)[i % 3])
        put(a, 900, 260, "約8世帯", 160, MINT, seg(u, 0.4, 0.5), "r")
        return a
    if j == 4:
        q = seg(u, 0.4, 0.55)
        a = blank()
        hills(a, u, sky=mix(BG, ICE, 0.12 + 0.2 * q))
        for i, x in enumerate((170, 480, 790)):
            on = i == 1 and q > 0
            house(a, x, 930, 1.7, HIGH if on else LAND, CORAL if on else GREY)
            if on:
                box(a, x + 45, 930 - 95, x + 85, 930 - 55, MINT)
                for k in range(3):
                    f = (u * 2 + k / 3) % 1
                    dot(a, x + 60 + 20 * f, 690 - 130 * f, 14 + 16 * f, mix(GREY, WHITE, 0.6 * (1 - f)), 0)
        put(a, 60, 120, "2020年" if q > 0.5 else "1973年", 190, MINT if q > 0.5 else WHITE, 1, "l")
        put(a, 60, 280, "また人が住んだ" if q > 0.5 else "みんなが離れた", 104, WHITE, 1, "l")
        dot(a, 880, 230 - 60 * u, 60, CORAL, 0)
        return a
    a = blank()
    k = 6 * math.sin(u * 8)
    box(a, 90, 150 + k, 890, 800 + k, HIGH)
    box(a, 130, 190 + k, 850, 760 + k, mix(BG, ICE, 0.35))
    mountain(a, 620, 620 + k, 440, 300, mix(BG, GREEN, 0.75))
    box(a, 130, 610 + k, 850, 760 + k, mix(BG, GREEN, 0.75))
    house(a, 330, 700 + k, 1.6)
    for i in range(3):
        person(a, 560 + 95 * i, 730 + k, (1.1, 1.0, 0.7)[i], (WHITE, MINT, ICE)[i])
    put(a, 490, 930, "いまの景色は？", 130, WHITE)
    return a


def flakes(a, u, n=60, bottom=1080):
    for i in range(n):
        x = (i * 137 + 40 * math.sin(u * 5 + i)) % 1080
        y = (i * 211 + u * 900) % bottom
        dot(a, x, y, 6 + i % 5, WHITE, 0)


def move_together(j, u):
    if j == 0:
        cam = drift(look("山形県", area=(150, 120, 840, 1030)), u, 0.05)
        a = land(cam)
        city(a, cam, "山形県", "小国町", MINT)
        flakes(a, u, 45)
        x, y = xy(cam, (139.75, 38.05))
        put(a, x, y, "小国町", 100, WHITE)
        put(a, 60, 110, "山形県", 130, WHITE, 1, "l")
        for i in range(3):
            house(a, 610 + 130 * i + 220 * seg(u, 0.35, 1.0), 960, 0.95)
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.05, 0.45)
        px = 130  # 1 メートル
        box(a, 0, 980, 1080, 1080, BROWN)
        house(a, 330, 980, 3.6)
        person(a, 610, 980, 1.7 * px / 142, CORAL)
        h = 5 * px * q
        if h > 5:
            poly(a, [(0, 980 - h), (1080, 980 - h), (1080, 980), (0, 980)], WHITE, 0.62)
        flakes(a, u, 60, 1000)
        arrow(a, (820, 980), (820, 970 - 5 * px * q), CORAL, 18)
        put(a, 700, 190, "5m以上", 200, CORAL, seg(u, 0.35, 0.45))
        note(a, x=60, y=1030)
        return a
    if j == 2:
        a = blank()
        hills(a, u, True)
        p = np.array([(110, 960), (260, 900), (420, 940), (590, 860), (730, 900), (880, 820)], float)
        line(a, p, GREY, 26)
        f = 0.5 * seg(u, 0.05, 0.4) + 0.5 * seg(u, 0.7, 1.0)
        house(a, 110, 900, 0.9)
        building(a, 890, 790, 130, 230, GREY, HIGH)
        run(a, p, f, CORAL, 0.2, 18)
        put(a, 60, 110, "28キロ", 200, WHITE, 1, "l")
        put(a, 130, 715, "滝", 110, MINT)
        put(a, 850, 500, "町の中心", 92, WHITE)
        if 0.38 < u:
            dot(a, 830, 130, 62, HIGH, 0)
            dot(a, 804, 112, 56, BG, 0)
            put(a, 500, 740, "途中で一泊", 100, ICE, seg(u, 0.4, 0.5))
        flakes(a, u, 40)
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.4, 0.5)
        put(a, 60, 120, "36戸の話し合い", 116, WHITE, 1, "l")
        out = 1100 * seg(u, 0.72, 1.12)
        for i in range(36):
            x, y = 95 + 155 * (i % 6), 340 + 135 * (i // 6)
            no = i in (8, 15, 22, 31)
            house(a, x + out * (1 if q == 1 else 0) * 0.45, y - 6 * abs(math.sin(u * 13 + i)), 0.72, HIGH, CORAL if no and q < 0.5 else "#2f8f78")

        return a
    if j == 4:
        a = blank()
        hills(a, u, sky=mix(BG, ICE, 0.45))
        dot(a, 880, 300 + 10 * math.sin(u * 9), 80, CORAL, 0)
        put(a, 60, 120, "夏は10戸", 180, WHITE, 1, "l")
        for i in range(10):
            q = seg(u, 0.05 + 0.04 * i, 0.1 + 0.04 * i)
            x, y = 100 + 190 * (i % 5), 860 + 170 * (i // 5)
            house(a, x, y, 1.05, HIGH if q > 0.5 else LAND, CORAL if q > 0.5 else GREY)
            if q > 0.5 and (int(u * 12) + i) % 4:
                box(a, x + 26, y - 55, x + 48, y - 33, MINT)
        return a
    a = blank()
    quiz(a, u, ["町の中", "県の外"], y0=430, step=320, size=150, head="36戸の引っ越し先")
    return a
