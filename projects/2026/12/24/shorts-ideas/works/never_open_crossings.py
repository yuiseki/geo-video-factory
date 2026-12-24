"""開かずの踏切。根拠は projects/_ideas/never-open-crossings/research/findings.md と open-crossings.csv。"""

from kit import *

C_KARTE = "国土交通省「踏切道安全通行カルテ」を集計"
C_MAP = f"国土交通省のカルテを集計 ／ 線路：{OSM}"
S_KARTE = """踏切の数と遮断時間　国土交通省「踏切道安全通行カルテ」（2026年3月末の版）を集計・加工
　関東の一覧 https://www.ktr.mlit.go.jp/ktr_content/content/000951761.pdf
　全国の数 https://www.mlit.go.jp/road/sisaku/fumikiri/fu_03.html"""
S_DEF = "開かずの踏切の決まりと2007年の数　国土交通省 https://www.mlit.go.jp/kisha/kisha07/06/060420_.html"
DEF = "開かずの踏切は、いちばん混む1時間に、合わせて40分以上閉まる踏切のことです。閉まる時間と列車の数は、2021年9月末の時点の値です。"

WORKS = {
    "how-many": dict(
        title="開かずの踏切は、全国にいくつ残っている？",
        sub="全国 ｜ 1時間に40分以上閉まる踏切",
        head="いくつ残ってる？",
        lines=[
            ("なかなか開かない、開かずの踏切は、全国にいくつ残っているでしょうか？", "開かずの踏切は|いくつ残っている？", "模式図"),
            ("国の調べでは、539か所。その後、10か所が外れました。", "2021年に539か所|5年で10か所が外れた", C_KARTE),
            ("半分より多い、288か所が、東京都に集まっています。", "東京都に|288か所", C_MAP),
            ("東京のとなりの千葉県は2か所だけで、32の県は、ゼロです。", "千葉県は2か所|32県は0か所", C_KARTE),
            ("東京や大阪など、5つの都府県だけで、ほとんどを占めています。", "5つの都府県で|全体の95%", C_KARTE),
            ("では、線路が2本しかない踏切でも、開かなくなると思いますか？", "線路が2本でも|開かなくなる？", "模式図"),
        ],
        basis=["1 定義と数", "1 (2021 年 10 月公表の 539。2026 年 12 月までに 10 か所が外れた)", "2 (東京 288、53 %)", "2 (千葉 2、32 県は 0)", "2 (東京 288、大阪 81、神奈川 76、埼玉 38、兵庫 30 で 513、95 %)", "4 (もう 1 本で答える)"],
        note="国が新しい数を出したら直す。2021年の後に新しく40分を超えた踏切は公表されていない。",
        description=f"""{DEF}

2021年に国が公表した数は539か所でした。その後、2026年12月までに、踏切がなくなったり、閉まる時間が短くなったりした所が10か所あります。新しく増えた数は公表されていないので、残りはおよそ530か所とみられます。

都府県ごとの数は、東京都288、大阪府81、神奈川県76、埼玉県38、兵庫県30で、合わせて95%です。地図の点の位置は、踏切の名前と町名で合わせたので、となりの踏切とずれる所があります。踏切の決まりを守って、安全に渡ってください。

出典・素材
{S_KARTE}
{S_DEF}
線路の形　{S_OSM}
{S_PREF}""",
    ),
    "two-tracks": dict(
        title="開かずの踏切は、なぜ線路が2本でもできる？",
        sub="全国 ｜ 開かずの踏切539か所",
        head="なぜ2本でも？",
        lines=[
            ("開かずの踏切は、なぜ、線路が2本だけの所でも、できるのでしょう？", "線路が2本だけでも|なぜ開かない？", "模式図"),
            ("線路の数よりも、1日に通る列車の数が、大きく効くからです。", "効くのは|列車の数", f"{C_KARTE} ／ 模式図"),
            ("1日600本を超える踏切は、ほとんどが、開かずの踏切でした。", "1日600本を超えると|ほとんどが開かない", C_KARTE),
            ("開かずの踏切の10か所のうち7か所は、線路が2本だけの踏切です。", "10か所のうち7か所は|線路が2本だけ", C_KARTE),
            ("いちばん長い所では、混む1時間のうち、2分しか開きません。", "1時間に58分閉まる|開くのは2分", C_KARTE),
            ("では、こんなに困る踏切が、なぜ、なかなかなくならないのでしょうか？", "困るのに|なぜなくならない？", "模式図"),
        ],
        basis=["4 なぜそこに集まるか", "4 (効くのは 1 日の列車の数)", "4 (600〜799 本 298/333、89 %。800 本以上 63/63)", "4 (383/539、71 %)", "3 (58 分が 5 か所)", "5 (もう 1 本で答える)"],
        note="割合は、国がカルテを作った踏切の中での値。全国の普通の踏切には当てはめない。",
        description=f"""{DEF}

国がカルテを作った踏切のうち、開かずの踏切の割合は、1日の列車が200本未満で2%、200〜399本で10%、400〜599本で37%、600〜799本で89%、800本以上で100%でした。539か所のうち383か所（71%）は、線路が2本の踏切です。

カルテがあるのは、交通量や事故などの理由で選ばれた踏切です。この割合は、全国の踏切には当てはまりません。58分閉まる所は5か所あり、1か所だけが日本一ではありません。

出典・素材
{S_KARTE}
{S_DEF}""",
    ),
    "why-remain": dict(
        title="開かずの踏切は、なぜ東京でもなかなかなくならない？",
        sub="東京都・埼玉県 ｜ 踏切をなくす工事",
        head="なぜ残っている？",
        lines=[
            ("開かずの踏切は、なぜ、東京でも、なかなかなくならないのでしょうか？", "開かずの踏切は|なぜなくならない？", C_MAP),
            ("線路を高架や地下へ移すには、両側の土地と、長い年月が要るからです。", "両側の土地と|長い年月が要る", "国土交通省の評価書（案） ／ 模式図"),
            ("小田急線の下北沢のあたりは、計画から54年かかりました。", "下北沢のあたりは|計画から54年", "国土交通省の事例集 ／ 模式図"),
            ("国が調べた数は、14年の間に、50減っただけでした。", "14年間で|50減っただけ", "国土交通省"),
            ("埼玉県の北本市では、閉まる時間が、半分より短くなりました。", "北本市の踏切は|43分から20分へ", C_KARTE),
            ("列車の速さに合わせて閉まるからです。あなたの町の踏切は？", "速さに合わせて閉まる|あなたの町の踏切は？", f"{C_KARTE} ／ 模式図"),
        ],
        basis=["5 なぜ無くならないか", "5 (用地取得の難航、事業期間 20 年以上の例)、細目要綱 第 6 条の側道", "6 (1964 年度に決定、2018 年度に終わり)", "1 (2007 年 589、2021 年 539。2016 年は 532)", "6 (石戸、高崎線。43 分から 20 分)", "6 (賢い踏切)"],
        note="評価書は2026年12月の時点で案。公開の前に確定版を見る。",
        description=f"""{DEF}

踏切をなくすために線路を高架や地下へ移すには、線路の両側の土地が要り、地域との話し合いにも時間がかかります。小田急線の代々木上原駅と梅ヶ丘駅の間は、1964年度に計画が決まり、事業が終わったのは2018年度です。54年は、計画の決定から事業の終わりまでの年月で、工事だけの期間ではありません。踏切は、それより早い2013年3月になくなりました。

国が公表した数は、2007年が589、2016年が532、2021年が539です。なくなった踏切と、新しく加わった踏切の差し引きの数で、調べ方が3回とも同じかは確かめていません。

北本市の高崎線の石戸踏切は、列車の速さや、駅に止まるかどうかに合わせて閉める時間を変える仕組みで、混む1時間に閉まる時間が43分から20分になりました。

出典・素材
{S_KARTE}
{S_DEF}
進まない理由　国土交通省 政策レビュー評価書（案、2026年12月） https://www.mlit.go.jp/seisakutokatsu/hyouka/content/002050289.pdf
下北沢のあたり　国土交通省の事例集 https://www.mlit.go.jp/toshi/content/001359076.pdf
線路の形　{S_OSM}
{S_PREF}""",
    ),
}


@lru_cache(None)
def data(name):
    return json.loads((HERE / f"out/data/never-open-crossings-{name}.json").read_text())


def coach(a, x, y, s=1.0, color=MINT):
    """横から見た電車 1 両。y は車輪の下。"""
    box(a, x - 165 * s, y - 150 * s, x + 165 * s, y - 22 * s, color)
    for i in range(5):
        box(a, x - 145 * s + 60 * s * i, y - 126 * s, x - 100 * s + 60 * s * i, y - 78 * s, BG)
    for d in (-110, -62, 62, 110):
        dot(a, x + d * s, y - 17 * s, 17 * s, mix(GREY, WHITE, 0.5), 3)


def gate(a, x, y, u, q=1.0, s=1.0):
    """警報機と遮断機。q で棒が下りる。"""
    t = math.radians(78 * (1 - q))
    b = (x + 40 * s, y - 130 * s)
    e = (b[0] + 620 * s * math.cos(t), b[1] - 620 * s * math.sin(t))
    line(a, [b, e], CORAL, int(26 * s))
    line(a, [b, e], WHITE, int(14 * s), dash=(42 * s, 46 * s), halo=False)
    box(a, x - 13 * s, y - 430 * s, x + 13 * s, y, GREY)
    box(a, x + 20 * s, y - 175 * s, x + 62 * s, y, GREY)
    for d in (-1, 1):
        line(a, [(x - 80 * s, y - (400 + 50 * d) * s), (x + 80 * s, y - (400 - 50 * d) * s)], WHITE, int(24 * s))
    k = int(u * 12) % 2
    for i, d in enumerate((-50, 50)):
        dot(a, x + d * s, y - 290 * s, 32 * s, CORAL if (i == k and q > 0.3) else LAND, 6)


def tracks(a, y, n=2, gap=70):
    for i in range(n):
        yy = y + gap * i
        for k in range(14):
            box(a, 80 * k, yy + 4, 80 * k + 36, yy + 24, BROWN)
        line(a, [(0, yy), (1080, yy)], GREY, 10, halo=False)


def scene(a, u, n=2):
    box(a, 0, 610, 1080, 610 + 90 * n, LAND)
    tracks(a, 660, n, 80)
    coach(a, (u * 2600) % 1700 - 300, 662, 1.25, MINT)
    coach(a, 1300 - (u * 2100 + 500) % 1700, 662 + 80, 1.25, ICE)
    gate(a, 110, 1010, u)
    person(a, 820, 1060, 1.3)
    person(a, 910, 1060, 1.0)


def points(a, cam, n=None, r=10, color=CORAL, pref_=None):
    g = sorted((p for p in data("pts") if pref_ is None or p[2] == pref_), key=lambda p: p[0])
    for i, p in enumerate(g):
        if n is None or i < n * len(g):
            dot(a, *xy(cam, p[:2]), r, color, 2)
    return g


def how_many(j, u):
    if j == 0:
        a = blank()
        scene(a, u)
        put(a, 490, 170, "いくつ？", 210, WHITE)
        return a
    if j == 1:
        a = blank()
        n = 539 * seg(u, 0.02, 0.5)
        for i in range(539):
            if i < n:
                x, y = 66 + 31.6 * (i % 28), 385 + 30 * (i // 28)
                gone = i >= 529 and u > 0.62 and int(u * 24) % 2
                box(a, x, y, x + 22, y + 22, BG if gone else WHITE if i >= 529 and u > 0.6 else CORAL)
        number(a, u, 539, "か所", 190, 270, CORAL, end=0.5)
        note(a, "白は、2026年12月までに外れた10か所", 60, 1025)
        return a
    if j == 2:
        cam = drift(fit(139.3, 35.5, 139.95, 35.87, (40, 100, 950, 1000)), u, 0.06)
        a = land(cam, {"東京都": HIGH})
        for p in data("rails"):
            line(a, xy(cam, p), GREY, 4, halo=False)
        g = points(a, cam, seg(u, 0, 0.45), 12, CORAL, "東京都")
        pulse(a, xy(cam, g[int(u * 11) * 23 % len(g)][:2]), u, WHITE, 50)
        put(a, 60, 120, "東京都", 120, WHITE, 1, "l")
        number(a, u, 288, "か所", 920, 230, CORAL, end=0.45)
        return a
    if j == 3:
        cam = drift(JAPAN, u, 0.05)
        zero = set(shapes("prefs")) - {p[2] for p in data("pts")}
        k = seg(u, 0.25, 0.5)
        a = land(cam, {**{p: mix(LAND, WATER, 0.9 * k) for p in zero}, "千葉県": CORAL})
        water(a, cam)
        p = xy(cam, (140.15, 35.5))
        pulse(a, p, u, CORAL, 70)
        put(a, 60, 150, "32県は0", 170, ICE, seg(u, 0.3, 0.45), "l")
        put(a, 60, 340, "千葉県は2", 130, CORAL, seg(u, 0.05, 0.2), "l")
        return a
    if j == 4:
        a = blank()
        g = (("東京", 288), ("大阪", 81), ("神奈川", 76), ("埼玉", 38), ("兵庫", 30))
        for i, (n, v) in enumerate(g):
            y = 300 + 155 * i
            q = seg(u, 0.04 * i, 0.25 + 0.04 * i)
            put(a, 60, y, n, 100, WHITE, 1, "l")
            w = 420 * v / 288 * q
            box(a, 390, y - 50, 390 + w, y + 50, CORAL if i == 0 else MINT)
            put(a, 410 + w, y, str(v), 100, WHITE, seg(q, 0.7, 1), "l")
            dot(a, 390 + w * ((u * 2 + 0.2 * i) % 1), y, 12, WHITE)
        put(a, 490, 120, "5つで95%", 170, CORAL, seg(u, 0.35, 0.5))
        return a
    a = blank()
    scene(a, u)
    put(a, 490, 170, "線路は2本", 190, WHITE)
    ask(a, 860, 420, 220, CORAL, 1, u)
    return a


def two_tracks(j, u):
    if j == 0:
        a = blank()
        scene(a, u)
        put(a, 490, 170, "線路は2本", 190, WHITE)
        return a
    if j == 1:
        a = blank()
        for i in range(2):
            y = 520 + 330 * i
            box(a, 0, y, 1080, y + 70, LAND)
            tracks(a, y + 14, 1)
        f = u * 1500
        coach(a, f % 1500 - 220, 532, 1.0, GREY)
        for k in range(4):
            coach(a, (f + 400 * k) % 1600 - 220, 862, 1.0, CORAL)
        put(a, 60, 300, "少ない", 100, WHITE, 1, "l")
        put(a, 60, 655, "多い", 100, CORAL, 1, "l")
        put(a, 490, 130, "列車の数", 190, CORAL, seg(u, 0.05, 0.2))
        note(a)
        return a
    if j == 2:
        a = blank()
        g = ((2, "〜199"), (10, "200〜"), (37, "400〜"), (89, "600〜"), (100, "800〜"))
        for i, (v, n) in enumerate(g):
            x = 145 + 172 * i
            q = seg(u, 0.05 * i, 0.25 + 0.05 * i)
            c = CORAL if v > 50 else GREY
            box(a, x - 68, 860 - 560 * v / 100 * q, x + 68, 860, c)
            put(a, x, 860 - 560 * v / 100 - 55, f"{v}%", 66, c, seg(q, 0.6, 1))
            put(a, x, 915, n, 58, WHITE)
        line(a, [(50, 860), (930, 860)], GREY, 6, halo=False)
        put(a, 490, 110, "開かない割合", 124, WHITE)
        note(a, "1日の列車の数（本）。国が調べた踏切だけ")
        for x in (661, 833):
            if u > 0.45:
                ring(a, x, 640, 46 + 26 * math.sin(u * 30), WHITE, 7)
        return a
    if j == 3:
        a = blank()
        for i in range(10):
            x, y = 150 + 170 * (i % 5), 480 + 270 * (i // 5)
            q = seg(u, 0.03 * i, 0.1 + 0.03 * i)
            if q <= 0:
                continue
            two = i < 7
            box(a, x - 74, y - 110, x + 74, y + 110, mix(MINT, BG, 0.55) if two else LAND)
            for d in ((-24, 24) if two else (-48, -16, 16, 48)):
                line(a, [(x + d, y - 100), (x + d, y + 100)], WHITE, 9, halo=False)
            if two:
                f = (u * 2 + 0.13 * i) % 1
                box(a, x - 24 - 13, y - 90 + 130 * f, x - 24 + 13, y - 40 + 130 * f, CORAL)
        put(a, 490, 170, "7割は線路2本", 140, MINT, seg(u, 0.25, 0.4))
        note(a, "緑は線路が2本、灰色はほか")
        return a
    if j == 4:
        a = blank()
        c, r0 = (490, 560), 330
        t = np.linspace(0, 2 * math.pi * 58 / 60 * max(0.01, seg(u, 0, 0.45)), 120)
        poly(a, np.vstack([[c], np.stack([c[0] + r0 * np.sin(t), c[1] - r0 * np.cos(t)], 1)]), CORAL)
        if u > 0.45:
            t = np.linspace(2 * math.pi * 58 / 60, 2 * math.pi, 10)
            poly(a, np.vstack([[c], np.stack([c[0] + r0 * np.sin(t), c[1] - r0 * np.cos(t)], 1)]), MINT)
        ring(a, *c, r0 + 10, WHITE, 10)
        h = 2 * math.pi * u * 2
        line(a, [c, (c[0] + 290 * math.sin(h), c[1] - 290 * math.cos(h))], WHITE, 14)
        put(a, 490, 660, "58分", 230, WHITE, seg(u, 0.1, 0.25))
        put(a, 490, 110, "開くのは2分", 150, MINT, seg(u, 0.45, 0.58))
        return a
    a = blank()
    scene(a, u)
    put(a, 490, 170, "なぜ残る？", 180, WHITE)
    return a


def why_remain(j, u):
    if j == 0:
        cam = drift(fit(139.3, 35.5, 139.95, 35.87, (40, 100, 950, 1000)), u, 0.08)
        a = land(cam, {"東京都": HIGH})
        for p in data("rails"):
            line(a, xy(cam, p), GREY, 4, halo=False)
        g = points(a, cam, None, 12)
        for k in range(3):
            pulse(a, xy(cam, g[(int(u * 9) * 61 + 97 * k) % len(g)][:2]), u, WHITE, 60)
        put(a, 60, 120, "東京都", 120, WHITE, 1, "l")
        put(a, 490, 900, "なぜ残る？", 180, WHITE, seg(u, 0.05, 0.2))
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.15, 0.5)
        box(a, 0, 940, 1080, 1080, LAND)
        for i in range(5):
            for s in (-1, 1):
                x = 490 + s * (190 + 95 * i)
                if i < 2 and q > 0.3 + 0.3 * i:
                    box(a, x - 46, 916, x + 46, 940, MINT)
                else:
                    house(a, x, 940, 0.62, HIGH)
        y = 940 - 380 * q
        if q > 0.02:
            for x in (400, 580):
                box(a, x - 22, y, x + 22, 940, GREY)
            box(a, 330, y - 26, 650, y + 10, GREY)
        for x, c in ((410, CORAL), (570, ICE)):
            box(a, x - 58, y - 190 + 5 * math.sin(u * 40), x + 58, y - 26, c)
            box(a, x - 42, y - 170, x + 42, y - 110, BG)
        put(a, 490, 130, "土地と年月", 180, MINT, seg(u, 0.05, 0.2))
        arrow(a, (490, 880), (490 - 270 * seg(u, 0.5, 0.65), 880), MINT, 16) if u > 0.52 else None
        arrow(a, (490, 880), (490 + 270 * seg(u, 0.5, 0.65), 880), MINT, 16) if u > 0.52 else None
        note(a, "緑は、広げる分の土地。模式図")
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.05, 0.5)
        line(a, [(90, 560), (890, 560)], GREY, 14, halo=False)
        line(a, [(90, 560), (90 + 800 * max(q, 0.01), 560)], CORAL, 26)
        dot(a, 90, 560, 24, WHITE)
        dot(a, 90 + 800 * q, 560, 24, WHITE)
        put(a, 60, 660, "計画決定", 88, WHITE, 1, "l")
        put(a, 930, 660, "事業完了", 88, WHITE, seg(u, 0.4, 0.5), "r") if u > 0.4 else None
        number(a, u, 54, "年", 260, 380, CORAL, start=0.05, end=0.5)
        box(a, 0, 790, 1080, 1080, BROWN)
        box(a, 0, 850, 1080, 1010, BG)
        coach(a, (u * 1700) % 1500 - 200, 1008, 0.95, MINT)
        return a
    if j == 3:
        a = blank()
        for x, v, n, t in ((185, 589, "2007年", 0), (490, 532, "2016年", 0.08), (795, 539, "2021年", 0.15)):
            q = seg(u, t, t + 0.3)
            box(a, x - 125, 890 - v * 0.95 * q, x + 125, 890, CORAL if v == 539 else GREY)
            put(a, x, 960, n, 84, WHITE)
            put(a, x, 640, str(v), 140, WHITE, seg(q, 0.7, 1))
        line(a, [(60, 890), (920, 890)], GREY, 7, halo=False)
        if u > 0.45:
            y0, y1 = 890 - 589 * 0.95, 890 - 539 * 0.95
            line(a, [(60, y0), (920, y0)], WHITE, 7, dash=DASH, halo=False)
            dot(a, 795, y0 + (y1 - y0) * ((u * 4) % 1), 13, WHITE)
        put(a, 490, 170, "−50か所", 190, MINT, seg(u, 0.4, 0.52))
        return a
    if j == 4:
        a = blank()
        for x, v, n, c, t in ((260, 43, "前", GREY, 0), (720, 20, "後", MINT, 0.2)):
            q = seg(u, t, t + 0.25)
            put(a, x, 190, n, 130, WHITE)
            ring(a, x, 540, 205, GREY, 8)
            z = np.linspace(0, 2 * math.pi * v / 60 * max(q, 0.01), 90)
            poly(a, np.vstack([[(x, 540)], np.stack([x + 200 * np.sin(z), 540 - 200 * np.cos(z)], 1)]), c)
            h = 2 * math.pi * u * 2
            line(a, [(x, 540), (x + 170 * math.sin(h), 540 - 170 * math.cos(h))], WHITE, 10)
            put(a, x, 860, f"{v}分", 180, c if v == 20 else WHITE, seg(q, 0.6, 1))
        arrow(a, (430, 340), (560, 340), WHITE, 16)
        note(a, "混む1時間に閉まる時間")
        return a
    a = blank()
    scene(a, u)
    put(a, 490, 170, "何分待つ？", 180, WHITE)
    return a
