"""ニュータウンと鉄道。根拠は projects/_ideas/newtowns-without-rail/research/findings.md。"""

from kit import *

C_AICHI = "愛知県「桃花台線のあり方に関する提言」（2005年）"
C_OPEN = "国土交通省「主な大規模ニュータウン」と、鉄道の開業の年から計算"
S_AICHI = "桃花台線のあり方に関する提言（愛知県、2005年） https://www.pref.aichi.jp/uploaded/attachment/2638.pdf"
S_LIST = "国土交通省「主な大規模ニュータウン」 https://www.mlit.go.jp/totikensangyo/totikensangyo_tk2_000065.html"

WORKS = {
    "tokadai-15-years": dict(
        title="愛知の桃花台ニュータウンの鉄道は、なぜ15年で終わった？",
        sub="愛知県小牧市 ｜ 1991〜2006年",
        head="なぜ15年で？",
        lines=[
            ("愛知のトオカダイニュータウンの鉄道は、なぜ15年で終わったのでしょう？", "桃花台の鉄道は|なぜ15年で終わった？", "模式図"),
            ("乗る人が、見込みの1割に、届かなかったことが、大きな理由です。", "乗る人が|見込みの1割未満", C_AICHI),
            ("1日に2万9千人の見込みが、実際は、2600人ほどでした。", "見込み2万9343人|実際は2627人", C_AICHI),
            ("鉄道が開いた次の年に、JRの駅へ行くバスも、走り始めました。", "開業の次の年に|JRの駅へのバス", C_AICHI),
            ("街の人口の計画も、5万4千人から、4万人に減りました。", "街の人口の計画も|5万4千人から4万人", C_AICHI),
            ("来るはずの鉄道が走っていないニュータウンは、ほかにもあるでしょうか？", "鉄道が走っていない|ニュータウンは？", "模式図"),
        ],
        basis=["2 (1991 年 3 月 25 日から 2006 年 9 月 30 日で、15 年 6 か月)", "4 (9.0%)", "4 (29,343 人に対して 2,627 人)", "4 (平成 4 年度に JR 高蔵寺駅行きのバス)", "4 (54,000 人から 40,000 人)", "問い。もう 1 本で答える"],
        note="",
        description=f"""愛知県小牧市の桃花台ニュータウンには、1991年3月に桃花台線が開き、2006年9月に運行を終えました。1997年度の利用は1日2,627人で、特許を申請した時の見込み（1日29,343人）の9.0%でした。

理由は1つではありません。愛知県の提言は、街の計画の人口が54,000人から40,000人に見直されたことや、開業の翌年度にJR高蔵寺駅へのバスが開通して利用が減ったことも挙げています。街には、2020年に約2万1千人が暮らしていました。車両の画はイメージです。

出典・素材
{S_AICHI}
運行の終わり　愛知県 https://www.pref.aichi.jp/soshiki/kotsu/0000006608.html
2020年の人口　令和2年国勢調査（総務省統計局）から計算""",
    ),
    "newtowns-promised": dict(
        title="来るはずの鉄道が走っていないニュータウンはいくつある？",
        sub="全国の大きなニュータウン ｜ 鉄道の計画",
        head="鉄道が来ない街は？",
        lines=[
            ("来るはずだった鉄道が、走っていないニュータウンは、いくつあるでしょう？", "来るはずの鉄道が|走っていない街は？", "模式図"),
            ("国や県や市の資料で、確かめられた街だけでも、4つあります。", "公の資料で確認|少なくとも4つ", "愛知県・国土交通省・京都市の資料"),
            ("愛知のトオカダイ、こうぞうじ、シダミ。京都の、らくさいです。", "桃花台・高蔵寺|志段味・洛西", "国土交通省・京都市の資料 ／ 県の形：国勢調査"),
            ("4つの街に住む人は、あわせて、およそ11万人です。", "4つの街の人口|およそ11万人", "令和2年国勢調査から計算"),
            ("京都のらくさいには、地下鉄を期待して入居した人も、多いといいます。", "洛西では地下鉄を|期待した人も", "京都市「洛西ニュータウンまちづくりビジョン」（2006年）"),
            ("では、予定の鉄道が来た街は、何年くらい、待ったのでしょうか？", "鉄道が来た街は|何年待った？", "模式図"),
        ],
        basis=["2", "2 (300 ha 以上で 3 つ、100 ha 以上まで広げて洛西。少なくとも 4 つ)", "2 (4 つの街の名)", "2 (108,518 人)。towns.csv と wider.csv で足し直した", "2 (京都市 2006 年の資料 33 頁)", "問い。もう 1 本で答える"],
        note="数は下限。市原市の国分寺台と藤沢市の湘南ライフタウンの資料が見つかれば増える。洛西の地下鉄の扱いを、公開のときに確かめる",
        description=f"""鉄道が通る予定を国や県や市の資料で確かめられて、2026年の時点で、街を通る鉄道が走っていないニュータウンを数えました。桃花台（愛知県小牧市）、高蔵寺（春日井市）、志段味（名古屋市）、洛西（京都市）の4つです。桃花台は、一度できた鉄道が2006年に終わりました。

4つは、確かめられた分だけの数です。広さ300ha以上の64の街を調べて3つを見つけ、100ha以上まで広げて洛西を加えました。小さい街は、同じ深さで調べていません。高蔵寺ニュータウンの南の端の近くには、昔からJR高蔵寺駅があります。志段味では、専用の高架を走るガイドウェイバスが、一般の道路に下りて走ります。4つの街の人口は、2020年に合わせて約10万8,500人です。

出典・素材
桃花台と高蔵寺　{S_AICHI}
志段味　1992年の運輸政策審議会答申（国土交通省） https://www.mlit.go.jp/tetudo/content/001420210.pdf
洛西　京都市「洛西ニュータウンまちづくりビジョン」 https://www.city.kyoto.lg.jp/nisikyo/cmsfiles/contents/0000152/152248/vision_honsatu.pdf
人口　令和2年国勢調査（総務省統計局）
{S_LIST}
{S_PREF}""",
    ),
    "narita-42-years": dict(
        title="成田ニュータウンは、予定の鉄道を何年待った？",
        sub="千葉県成田市 ｜ 1968〜2010年",
        head="何年待った？",
        lines=[
            ("成田空港に近い成田ニュータウンは、予定の鉄道を、何年待ったでしょうか？", "成田ニュータウン|鉄道を何年待った？", "模式図"),
            ("42年です。街づくりが始まってから、駅ができるまでの年数です。", "1968年から|42年待った", "国土交通省と京成電鉄の資料"),
            ("できたのは、成田湯川駅。成田空港へ向かう線の、駅です。", "できた駅は|成田湯川駅", "京成電鉄の資料 ／ 模式図"),
            ("つくば駅は、37年。東京の多摩ニュータウンは、8年でした。", "つくばは37年|多摩は8年", C_OPEN),
            ("早い街もあります。東京の高島平は、2年で、駅ができました。", "東京の高島平は|2年で駅ができた", C_OPEN),
            ("あなたの街の駅は、街ができる前から、ありましたか？", "あなたの街の駅は|街より先？後？", "模式図"),
        ],
        basis=["5", "5 (1968 年から、2010 年 7 月 17 日の成田湯川駅まで)", "5 (京成電鉄の成田湯川駅の頁)", "5 と opened.csv (つくば 1968〜2005、多摩 1966〜1974)", "opened.csv (高島平 1966〜1968)", "問い"],
        note="つくば、多摩、高島平の開業の年は、鉄道会社の資料で 1 度確かめる",
        description=f"""成田ニュータウンの事業は1968年に始まり、予定された鉄道の成田湯川駅は、42年後の2010年7月17日に開きました。

待った年数は、街づくりの事業が始まった年から、駅が開いた年までの差です。人が住み始めた年からではありません。成田ニュータウンの端の近くには、昔からの成田駅があり、初めての駅というわけではありません。同じ数え方で、筑波研究学園都市のつくば駅は37年（1968〜2005年）、多摩ニュータウンの京王永山駅は8年（1966〜1974年）、高島平駅は2年（1966〜1968年）でした。

出典・素材
{S_LIST}
成田湯川駅　京成電鉄 https://www.keisei.co.jp/keisei/tetudou/accessj/narita-yukawa.php""",
    ),
}
TOWNS = {"桃花台": (136.98475, 35.2994), "高蔵寺": (137.04786, 35.28398), "志段味": (137.02482, 35.24511), "洛西": (135.675, 34.9626)}


def block(a, x, y, s=1.0, color=HIGH, u=0.0):
    """団地の棟。横に長い。"""
    box(a, x - 105 * s, y - 190 * s, x + 105 * s, y, color)
    for i in range(4):
        for k in range(5):
            on = (i * 3 + k + int(u * 8)) % 4
            box(a, x - 92 * s + 38 * s * k, y - 176 * s + 45 * s * i, x - 66 * s + 38 * s * k, y - 150 * s + 45 * s * i, mix(BG, ICE, 0.25 if on else 0.8))


def viaduct(a, y, color=GREY):
    box(a, 0, y, 1080, y + 34, color)
    for i in range(6):
        box(a, 70 + 185 * i, y + 34, 110 + 185 * i, y + 230, mix(color, BG, 0.3))


def coach(a, x, y, s=1.0, color=CORAL):
    """バス。"""
    box(a, x - 170 * s, y - 165 * s, x + 170 * s, y - 28 * s, color)
    for i in range(5):
        box(a, x - 152 * s + 63 * s * i, y - 142 * s, x - 100 * s + 63 * s * i, y - 88 * s, BG)
    for d in (-105, 105):
        dot(a, x + d * s, y - 26 * s, 29 * s, WHITE, 6)


def tokadai_15_years(j, u):
    a = blank()
    if j == 0:
        for i in range(4):
            block(a, 130 + 250 * i, 620, 1.05, HIGH, u)
        viaduct(a, 660)
        q = seg(u, 0.55, 0.85)
        train(a, 150 + 720 * u, 656, 0, 1.1, mix(CORAL, BG, 0.75 * q))
        put(a, 490, 150, "15年で終わった", 118, WHITE)
        put(a, 490, 985, "桃花台の鉄道", 124, CORAL)
        return a
    if j == 1:
        cells(a, u, 100, 9, CORAL, dim=GREY, x0=60, y0=290, w=720, end=0.45, round_=False)
        put(a, 60, 110, "見込みの", 130, WHITE, 1, "l")
        number(a, u, 9, "%", 130, 230, CORAL, x=770, end=0.45)
        k = int(u * 99.9)
        box(a, 60 + 72 * (k % 10) + 24, 290 + 72 * (k // 10) + 24, 60 + 72 * (k % 10) + 48, 290 + 72 * (k // 10) + 48, WHITE)
        return a
    if j == 2:
        vbars(a, u, [("見込み", 29343, "2万9343人", GREY), ("実際", 2627, "2627人", CORAL)], top=300, size=88, word=110, width=300, end=0.5)
        put(a, 490, 100, "1日の客・1997年度", 98, WHITE)
        for k in range(5):
            person(a, 60 + (880 * u + 180 * k) % 880, 878, 0.55, WHITE)
        return a
    if j == 3:
        viaduct(a, 360)
        train(a, 80 + 420 * u, 356, 0, 0.95, GREY)
        box(a, 0, 850, 1080, 950, mix(LAND, BG, 0.3))
        line(a, [(0, 900), (1080, 900)], HIGH, 7, 1, DASH, False)
        for i in range(3):
            block(a, 170 + 320 * i, 800, 0.72, LAND, u)
        coach(a, 60 + 800 * u, 868, 1.35)
        put(a, 490, 120, "JRの駅へ行くバス", 108, CORAL)
        put(a, 490, 1005, "1992年度から", 84, WHITE)
        return a
    if j == 4:
        t = seg(u, 0.2, 0.5)
        n = 54 - 14 * t
        for i in range(54):
            row, k = divmod(i, 9)
            x, y = 100 + 97 * k, 490 + 105 * row
            on = i < n
            house(a, x, y, 0.55, HIGH if on else LAND, CORAL if on else LAND)
        v = round(n) * 1000
        put(a, 60, 110, "人口の計画", 104, WHITE, 1, "l")
        put(a, 60, 280, f"{v // 10000}万{'' if v % 10000 == 0 else str(v % 10000 // 1000) + '千'}人", 190, MINT if t < 1 else CORAL, 1, "l")
        person(a, 60 + 860 * u, 1052, 0.42, WHITE)
        return a
    for i in range(4):
        block(a, 130 + 250 * i, 560, 0.95, HIGH, u)
        q = 0.5 + 0.5 * math.sin(u * 13 - i * 1.5)
        put(a, 130 + 250 * i, 270, "？", 170, mix(LAND, WHITE, q))
    viaduct(a, 640)
    line(a, [(0, 632), (1080, 632)], CORAL, 10, max(0.02, seg(u, 0, 0.9)), DASH)
    put(a, 490, 970, "ほかにもある？", 126, WHITE)
    return a


def newtowns_promised(j, u):
    if j == 0:
        a = blank()
        for i in range(4):
            block(a, 130 + 250 * i, 560, 1.0, HIGH, u)
        for y in (720, 800):
            line(a, [(0, y), (1080, y)], CORAL, 13, max(0.02, seg(u, 0.02, 0.7)), DASH)
        for i in range(12):
            if u > i / 16:
                box(a, 30 + 90 * i, 690, 56 + 90 * i, 830, mix(BROWN, BG, 0.3))
        put(a, 490, 130, "鉄道が来るはず", 126, WHITE)
        put(a, 490, 960, "いくつある？", 150, MINT)
        return a
    if j == 1:
        a = blank()
        number(a, u, 4, "つ", 260, 420, CORAL, end=0.3)
        for i in range(4):
            q = seg(u, 0.08 * i, 0.08 * i + 0.15)
            if q:
                block(a, 130 + 245 * i, 760, 1.0 * q, HIGH, u)
                line(a, [(30 + 245 * i, 820), (230 + 245 * i, 820)], CORAL, 14, q, DASH)
        put(a, 490, 950, "少なくとも", 130, WHITE, seg(u, 0.35, 0.5))
        return a
    if j == 2:
        cam = drift(fit(135.35, 34.55, 137.45, 35.7, (40, 240, 950, 950)), u, 0.04)
        a = land(cam, {"愛知県": mix(GREEN, LAND, 0.4), "京都府": mix(GREEN, LAND, 0.4)})
        off = {"桃花台": (-210, -70), "高蔵寺": (50, -230), "志段味": (0, 100), "洛西": (0, 100)}
        t = {"桃花台": 0.2, "高蔵寺": 0.36, "志段味": 0.5, "洛西": 0.72}
        for n, p in TOWNS.items():
            q = seg(u, t[n], t[n] + 0.1)
            if q:
                c = xy(cam, p)
                if n == "高蔵寺":
                    line(a, [c, c + [30, -170]], WHITE, 6, q)
                dot(a, *c, 24 * q, CORAL)
                put(a, *(c + np.array(off[n])), n, 100, WHITE, q)
        put(a, 60, 110, "4つの街", 140, WHITE, 1, "l")
        put(a, *(xy(cam, (137.1, 34.72)) + [0, 0]), "愛知", 88, ICE)
        return a
    if j == 3:
        a = blank()
        number(a, u, 11, "万人", 230, 340, MINT, pre="", end=0.45)
        put(a, 60, 60, "およそ", 80, WHITE, 1, "l")
        rows = [("高蔵寺", 40284, "4.0万"), ("志段味", 25313, "2.5万"), ("洛西", 21752, "2.2万"), ("桃花台", 21169, "2.1万")]
        for i, (n, v, t) in enumerate(rows):
            y = 510 + 145 * i
            q = seg(u, 0.1 * i + 0.05, 0.1 * i + 0.25)
            put(a, 60, y, n, 84, WHITE, 1, "l")
            box(a, 350, y - 40, 350 + max(340 * v / 40284 * q, 3), y + 40, CORAL)
            put(a, 930, y, t, 84, WHITE, seg(q, 0.6, 1), "r")
        dot(a, 60 + 870 * u, 1035, 10, WHITE, 0)
        return a
    if j == 4:
        a = blank()
        for i in range(3):
            block(a, 180 + 310 * i, 590, 1.1, HIGH, u)
        box(a, 0, 600, 1080, 1080, mix(BROWN, BG, 0.45))
        line(a, [(0, 600), (1080, 600)], GREEN, 16, halo=False)
        line(a, [(0, 800), (1080, 800)], BG, 140, halo=False)
        q = 0.35 + 0.3 * math.sin(u * 12)
        train(a, 100 + 760 * u, 852, 0, 0.95, mix(ICE, BG, q))
        put(a, 490, 960, "地下鉄を期待した", 104, WHITE)
        put(a, 490, 170, "京都の洛西", 150, ICE)
        return a
    a = blank()
    t = -math.pi / 2 + u * 4 * math.pi
    dot(a, 490, 500, 330, HIGH, 0)
    dot(a, 490, 500, 296, BG, 0)
    for k in range(12):
        c, s = math.cos(k * math.pi / 6), math.sin(k * math.pi / 6)
        line(a, [(490 + 250 * c, 500 + 250 * s), (490 + 280 * c, 500 + 280 * s)], WHITE, 12, halo=False)
    line(a, [(490, 500), (490 + 230 * math.cos(t), 500 + 230 * math.sin(t))], MINT, 18, halo=False)
    line(a, [(490, 500), (490 + 150 * math.cos(t / 12), 500 + 150 * math.sin(t / 12))], WHITE, 22, halo=False)
    dot(a, 490, 500, 26, CORAL)
    put(a, 490, 90, "予定の鉄道が来た街", 100, WHITE)
    put(a, 490, 940, "何年待った？", 150, MINT)
    return a


def narita_42_years(j, u):
    a = blank()
    if j == 0:
        plane(a, 120 + 760 * u, 330 - 150 * u, 1.7, 11, WHITE)
        for i in range(4):
            block(a, 130 + 245 * i, 830, 1.1, HIGH, u)
        line(a, [(0, 842), (1080, 842)], GREEN, 16, halo=False)
        put(a, 490, 540, "成田ニュータウン", 112, WHITE)
        put(a, 490, 960, "鉄道を何年待った？", 100, MINT)
        return a
    if j == 1:
        number(a, u, 42, "年", 260, 430, CORAL, end=0.45)
        for i in range(43):
            q = seg(u, 0.01 * i, 0.01 * i + 0.03)
            x = 75 + 20 * i
            box(a, x - 7, 700 - (70 if i in (0, 42) else 34), x + 7, 700, CORAL if q else LAND)
        put(a, 200, 820, "1968年", 110, WHITE)
        put(a, 780, 820, "2010年", 110, WHITE, seg(u, 0.4, 0.5))
        put(a, 200, 940, "街づくり", 84, ICE)
        put(a, 780, 940, "駅", 84, ICE, seg(u, 0.4, 0.5))
        dot(a, 75 + 840 * u, 730, 13, WHITE)
        return a
    if j == 2:
        p = np.array([(-30, 830), (250, 800), (520, 690), (760, 560), (1100, 520)], float)
        line(a, p, MINT, 20)
        block(a, 250, 640, 1.1, HIGH, u)
        block(a, 480, 560, 0.9, HIGH, u)
        q = cut(p, 0, 0.45)[-1]
        dot(a, *q, 34, CORAL)
        put(a, q[0], q[1] + 150, "成田湯川駅", 116, WHITE)
        run(a, p, u, WHITE)
        plane(a, 790, 390 - 40 * u, 1.2, 20, WHITE)
        put(a, 660, 130, "成田空港へ", 104, ICE)
        arrow(a, (820, 640), (930, 610), ICE, 16, seg(u, 0.2, 0.5))
        note(a)
        return a
    if j == 3:
        hbars(a, u, [("成田", 42, "42年", CORAL), ("つくば", 37, "37年", ICE), ("多摩", 8, "8年", MINT)], 150, 300, h=120, size=130, word=104, end=0.5)
        train(a, 120 + 720 * u, 1035, 0, 0.6, ICE)
        return a
    if j == 4:
        number(a, u, 2, "年", 260, 430, MINT, end=0.25)
        for i in range(5):
            building(a, 110 + 190 * i, 800, 150, 320 * seg(u, 0.05 * i, 0.05 * i + 0.25), HIGH, mix(ICE, BG, 0.5))
        line(a, [(0, 812), (1080, 812)], GREY, 13, halo=False)
        train(a, -80 + 1120 * u, 890, 0, 0.8, MINT)
        put(a, 490, 985, "東京の高島平", 120, WHITE)
        return a
    for i, (n, c) in enumerate((("駅が先？", MINT), ("街が先？", CORAL))):
        y = 320 + 400 * i
        on = int(u * 6) % 2 == i
        box(a, 60, y - 170, 930, y + 170, mix(c, BG, 0.6) if on else LAND)
        put(a, 640, y, n, 130, WHITE)
        if i == 0:
            train(a, 215, y + 45, 0, 0.6, ICE)
        else:
            block(a, 230, y + 100, 1.0, HIGH, u)
    put(a, 490, 80, "あなたの街は？", 110, WHITE)
    ask(a, 490, 985, 150, WHITE, 1, u)
    return a
