"""東京の水のために移った家と、清里の開拓。根拠は projects/_ideas/dam-submerged-homes/research/findings.md。"""

from kit import *

C_TOKYO = "東京都水道局・所沢市・東大和デジタルアーカイブの資料から集計"
S_TOKYO = "ダムと貯水池で移った家の数　東京都水道局「主なダム・貯水池の工期・費用等」 https://www.waterworks.metro.tokyo.lg.jp/suigen/antei/02"

WORKS = {
    "tokyo-water-homes": dict(
        title="東京の水道の水のために、引っ越した家は何軒？",
        sub="東京の水源 ｜ ダムと貯水池",
        head="移った家は何軒？",
        lines=[
            ("東京の水道の水のために、引っ越した家は、何軒あるでしょうか？", "東京の水のために|移った家は何軒？", "模式図"),
            ("数えられた9つのダムと貯水池で、合わせて2573軒です。", "9つのダムなどで|2573軒", C_TOKYO),
            ("いちばん多いのは、奥多摩湖をつくった、おごうちダムの945軒です。", "いちばん多いのは|奥多摩湖の945軒", C_TOKYO + f" ／ 県の形：国勢調査の境界データ"),
            ("2番目は、群馬県にある、やんばダムの、470軒です。", "2番目は群馬県の|八ッ場の470軒", "東京都水道局の資料"),
            ("埼玉県の狭山湖では、織物の村の、282軒が移りました。", "狭山湖では|織物の村の282軒", "所沢市の資料 ／ 模式図"),
            ("では、奥多摩湖の村の人たちが開いた、有名な高原は、どこ？", "村の人が開いた|有名な高原は？", "模式図"),
        ],
        basis=["前提", "計算 2,573 戸 (tokyo_water_dams.csv を足し直した。0 戸の 2 か所を除くと 9 か所)", "小河内ダム 945 世帯", "東京の水のために移った家 八ッ場 470、下久保 321", "山口貯水池 (狭山湖) 282 戸、trivia.md 8 (織物で暮らしていた。所沢市)", "もう 1 本で答える"],
        note="小河内の 945 は世帯の数。画と概要欄に断りを入れた。",
        description=f"""東京の水道の水源になったダムと貯水池のために移った家を、公の資料で数えられる範囲で足しました。9か所で2,573軒です。

内訳は、小河内（奥多摩湖）945、八ッ場470、下久保321、山口（狭山湖）282、草木230、村山（多摩湖）162、滝沢112、浦山50、矢木沢1です。小河内は世帯の数です。八ッ場、下久保、草木、滝沢、浦山、矢木沢の6つは、ほかの県の水道や、洪水を減らす役目もあわせ持つダムで、東京だけのために造られたのではありません。資料によって数が違うダムもあります。奈良俣ダムと渡良瀬貯水池は、東京都の表で0軒です。

出典・素材
{S_TOKYO}
狭山湖　所沢市 https://www.city.tokorozawa.saitama.jp/iitokoro/shokai/symbol/sayamakonorekishi.html
多摩湖　東大和デジタルアーカイブ https://h-yamatoarchive.sakura.ne.jp/omeka/items/show/1785
ダムの位置　{S_OSM}
{S_PREF}""",
    ),
    "kiyosato-okutama": dict(
        title="山梨県の清里高原を開いたのは、なぜ東京のダムの村の人？",
        sub="奥多摩湖と清里 ｜ 1938年",
        head="なぜ東京から？",
        lines=[
            ("山梨県の清里を開いたのは、なぜ、東京のダムの村の人でしょうか？", "清里高原を開いた|なぜ東京の村の人？", "模式図"),
            ("奥多摩湖をつくるために、住んでいた村が、湖になるからでした。", "住んでいた村が|奥多摩湖になる", "とうきゅう環境財団の助成研究 ／ 模式図"),
            ("1938年の春、28軒が、清里へ移りました。", "1938年の春|28軒が清里へ", "八ヶ岳清里アーカイブの年表 ／ 模式図"),
            ("東京の奥多摩湖から清里まで、まっすぐ測って、およそ56キロです。", "奥多摩湖から清里|およそ56キロ", C_PREF),
            ("開拓地に学校を建てるお金は、東京市の、ダムの事務所が出しました。", "開拓地の学校には|東京市のお金", "八ヶ岳清里アーカイブの年表 ／ 模式図"),
            ("あなたの街の水道の水は、どこの湖から、来ているでしょうか？", "あなたの街の水は|どこの湖から？", "模式図"),
        ],
        basis=["idea.md 題 6。前提は findings.md 小河内ダム", "小河内ダム (谷を選んだ経緯と移転先の一覧)", "清里への 28 戸の入植 (1938-04-17)", "trial/04_places.py の式で計算し直した (小河内ダムと清里駅のあたり、56 km)", "trivia.md 6 (分教場の資金 8,000 円を東京市の小河内貯水池建設事務所が出した)", "次の問い"],
        note="tokyo-water-homes の次に出すと、問いがつながる。",
        description=f"""山梨県の清里の開拓は、奥多摩湖（小河内ダム）に沈む村から移った人たちが始めました。1938年（昭和13年）4月17日に、28軒が八ヶ岳のふもとへ入りました。開拓地の分教場を建てるお金8,000円は、東京市の小河内貯水池建設事務所が出しています。

奥多摩湖のために移ったのは、小河内村、丹波山村、小菅村を合わせて945世帯です。1938年末の移転先の一覧でいちばん多いのは、となりの氷川村（いまの奥多摩町）の65軒で、清里へ移ったのは一部の人たちでした。ダムは戦争をはさんで1957年に完成しました。56kmは、小河内ダムと清里駅のあたりを結ぶ直線の距離です。

出典・素材
清里の開拓　八ヶ岳清里アーカイブ 年表 https://kiyosato3545.com/timeline
移転先の一覧　とうきゅう環境財団の助成研究「多摩川をめぐる住民運動史に関する調査研究」 https://foundation.tokyu.co.jp/wp-content/uploads/2024/10/G148.pdf
945世帯　東京都 広報東京都
{S_PREF}""",
    ),
}

DAMS = {"小河内": (139.050, 35.790, 945), "八ッ場": (138.713, 36.558, 470), "下久保": (139.022, 36.133, 321), "狭山湖": (139.405, 35.777, 282),
        "草木": (139.373, 36.543, 230), "多摩湖": (139.425, 35.764, 162), "滝沢": (138.898, 35.958, 112), "浦山": (139.051, 35.954, 50)}  # fmt: skip


def tap(a, u, x=250, y=420, s=1.0):
    """水道の蛇口と落ちるしずく。"""
    box(a, x - 190 * s, y - 45 * s, x + 90 * s, y + 45 * s, GREY)
    poly(a, [(x + 30 * s, y - 45 * s), (x + 110 * s, y - 45 * s), (x + 150 * s, y), (x + 150 * s, y + 130 * s), (x + 60 * s, y + 130 * s), (x + 60 * s, y + 45 * s)], GREY)
    box(a, x - 30 * s, y - 120 * s, x + 5 * s, y - 45 * s, GREY)
    box(a, x - 105 * s, y - 150 * s, x + 80 * s, y - 110 * s, CORAL)
    for i in range(3):
        f = (u * 2.4 + i / 3) % 1
        yy = y + (160 + 420 * f) * s
        dot(a, x + 105 * s, yy, 24 * s, ICE, 0)
        poly(a, [(x + 82 * s, yy - 8 * s), (x + 128 * s, yy - 8 * s), (x + 105 * s, yy - 52 * s)], ICE)


def valley(a, u, level=None):
    """山に囲まれた谷の村。level は水面の高さ (画面の y)。"""
    mountain(a, 130, 1080, 900, 800, GREEN)
    mountain(a, 930, 1080, 900, 860, mix(GREEN, BG, 0.25))
    box(a, 250, 900, 800, 1080, BROWN)
    for i in range(3):
        house(a, 380 + 150 * i, 902, 0.9)
    if level is not None:
        b = a.copy()
        waves(b, level, u)
        cv2.addWeighted(b, 0.72, a, 0.28, 0, a)


def highland(a, u, houses=0):
    """八ヶ岳のふもと。"""
    for x, h, w in ((140, 470, 460), (370, 620, 520), (640, 540, 480), (880, 430, 430)):
        mountain(a, x, 800, w, h, mix(GREEN, WHITE, 0.18), True)
    poly(a, [(0, 740), (1080, 690), (1080, 1080), (0, 1080)], GREEN)
    for x in (70, 180, 900, 985):
        tree(a, x, 800, 0.8, mix(GREEN, BG, 0.35))


def tokyo_water_homes(j, u):
    if j == 0:
        a = blank()
        tap(a, u, 280, 430, 1.35)
        put(a, 60, 120, "東京の水道の水", 120, WHITE, 1, "l")
        ask(a, 760, 560, 380, WHITE, seg(u, 0.05, 0.2), u)
        return a
    if j == 1:
        a = blank()
        number(a, u, 2573, "軒", 190, 300, MINT, end=0.45)
        n = int(103 * seg(u, 0, 0.5))
        for i in range(103):  # 1 つの家が 25 軒
            x, y = 88 + 61 * (i % 15), 470 + 78 * (i // 15)
            on = i < n
            house(a, x, y - (7 * abs(math.sin(u * 12 + i)) if on else 0), 0.33, HIGH if on else LAND, CORAL if on else LAND)
        note(a, "1つの家の絵は25軒 ／ 小河内は世帯の数")
        return a
    if j == 2:
        cam = drift(fit(138.35, 35.40, 140.05, 36.95, (20, 60, 960, 1050)), u, 0.05)
        a = land(cam, {"東京都": "#5d5b62"})
        for i, (n, (x, y, v)) in enumerate(DAMS.items()):
            q = seg(u, 0.03 * i, 0.03 * i + 0.12)
            dot(a, *xy(cam, (x, y)), 2.1 * math.sqrt(v) * max(q, 0.01), CORAL if n == "小河内" else ICE)
        o = xy(cam, (139.05, 35.79))
        pulse(a, o, u, WHITE, 82)
        put(a, 60, 110, "945軒", 220, MINT, seg(u, 0.25, 0.4), "l")
        put(a, o[0], o[1] + 150, "奥多摩湖", 112, WHITE, seg(u, 0.1, 0.25))
        put(a, *xy(cam, (139.80, 35.69)), "東京", 100, WHITE)
        return a
    if j == 3:
        a = blank()
        hbars(a, u, [("奥多摩湖", 945, "945", CORAL), ("八ッ場ダム", 470, "470", ICE), ("下久保ダム", 321, "321", ICE)], 130, 300, h=130, size=124, word=88, end=0.5)
        x = 60 + 870 * ((u * 1.6) % 1)
        dot(a, x, 1010, 16, WHITE)
        line(a, [(60, 1010), (930, 1010)], GREY, 5, halo=False)
        dot(a, x, 1010, 16, WHITE)
        return a
    if j == 4:
        a = blank()
        put(a, 60, 110, "狭山湖", 124, WHITE, 1, "l")
        put(a, 940, 110, "282軒", 124, MINT, seg(u, 0.1, 0.22), "r")
        # はた織りの台。横糸が 1 段ずつ増える
        box(a, 150, 230, 190, 1000, BROWN)
        box(a, 790, 230, 830, 1000, BROWN)
        box(a, 120, 230, 860, 280, BROWN)
        box(a, 120, 900, 860, 950, BROWN)
        for i in range(25):
            line(a, [(220 + 22.5 * i, 280), (220 + 22.5 * i, 900)], GREY, 4, halo=False)
        n = 4 + int(u * 14)
        for k in range(n):
            box(a, 215, 870 - 30 * k, 765, 896 - 30 * k, [CORAL, HIGH, ICE][k % 3])
        f = abs(((u * 14) % 2) - 1)
        x, y = 240 + 500 * f, 850 - 30 * n
        poly(a, [(x - 75, y), (x - 40, y - 20), (x + 40, y - 20), (x + 75, y), (x + 40, y + 20), (x - 40, y + 20)], WHITE)
        note(a, SKETCH, 60, 1025)
        return a
    a = blank()
    highland(a, u)
    put(a, 60, 110, "有名な高原は？", 124, WHITE, 1, "l")
    ask(a, 490, 830, 340, WHITE, seg(u, 0.05, 0.2), u)
    for i in range(3):
        person(a, -60 + 330 * u + 95 * i, 1010 - 9 * abs(math.sin(u * 22 + i)), 1.0, HIGH)
    return a


def kiyosato_okutama(j, u):
    if j == 0:
        a = blank()
        highland(a, u)
        put(a, 60, 110, "清里高原", 165, WHITE, 1, "l")
        put(a, 940, 990, "東京の村の人", 116, MINT, seg(u, 0.25, 0.4), "r")
        for i in range(4):
            person(a, 940 - 420 * u + 85 * i, 880 - 9 * abs(math.sin(u * 22 + i)), 1.0, HIGH)
        ask(a, 880, 125, 190, WHITE, seg(u, 0.4, 0.55), u)
        return a
    if j == 1:
        a = blank()
        valley(a, u, 1090 - 440 * seg(u, 0.05, 0.75))
        put(a, 490, 120, "村が湖になる", 140, WHITE)
        put(a, 490, 540, "奥多摩湖", 160, ICE, seg(u, 0.5, 0.65))
        note(a)
        return a
    if j == 2:
        a = blank()
        highland(a, u)
        n = int(28 * seg(u, 0.05, 0.5))
        for i in range(28):
            x, y = 110 + 126 * (i % 7), 800 + 82 * (i // 7)
            if i < n:
                house(a, x, y, 0.5)
        put(a, 60, 110, "28軒", 180, MINT, seg(u, 0.2, 0.35), "l")
        put(a, 940, 110, "1938年", 100, WHITE, 1, "r")
        k = int(u * 14) % 28
        if u > 0.5:
            pulse(a, (110 + 126 * (k % 7), 772 + 82 * (k // 7)), u, WHITE, 46)
        return a
    if j == 3:
        cam = drift(fit(138.25, 35.45, 139.95, 36.15, (20, 200, 960, 900)), u, 0.05)
        a = land(cam, {"東京都": "#5d5b62", "山梨県": mix(LAND, GREEN, 0.5)})
        p, q = xy(cam, (139.05, 35.79)), xy(cam, (138.446, 35.920))
        s = seg(u, 0.1, 0.5)
        arrow(a, p, q, MINT, 18, s)
        run(a, [p, q], (u * 2) % 1, WHITE)
        pin(a, p, "奥多摩湖", 45, -50, 96, WHITE)
        pin(a, q, "清里", 0, -95, 116, WHITE, seg(u, 0.35, 0.5))
        put(a, 940, 160, "およそ56km", 150, MINT, seg(u, 0.4, 0.52), "r")
        put(a, *xy(cam, (138.65, 35.60)), "山梨県", 100, GREY)
        put(a, *xy(cam, (139.50, 35.66)), "東京都", 100, GREY)
        return a
    if j == 4:
        a = blank()
        poly(a, [(0, 860), (1080, 860), (1080, 1080), (0, 1080)], GREEN)
        q = seg(u, 0.05, 0.5)
        h = 300 * q
        box(a, 220, 860 - h, 760, 860, HIGH)
        if q > 0.95:
            poly(a, [(170, 562), (810, 562), (690, 440), (290, 440)], CORAL)
            box(a, 440, 730, 540, 860, BG)
            for x in (290, 370, 580, 660):
                box(a, x, 620, x + 50, 690, BG)
            line(a, [(490, 440), (490, 330)], GREY, 8, halo=False)
            w = 9 * math.sin(u * 26)
            poly(a, [(494, 332), (590, 345 + w), (494, 390)], MINT)
        for i in range(4):
            person(a, 120 + 95 * i + 60 * u, 985 - 11 * abs(math.sin(u * 20 + i)), 0.72, WHITE)
        put(a, 490, 110, "開拓地の学校", 140, WHITE)
        put(a, 490, 245, "東京市が8000円", 116, MINT, seg(u, 0.45, 0.58))
        note(a)
        return a
    a = blank()
    tap(a, u, 250, 420, 1.2)
    put(a, 60, 120, "あなたの街の水", 120, WHITE, 1, "l")
    waves(a, 850, u)
    put(a, 745, 640, "どこ？", 170, MINT, seg(u, 0.1, 0.25))
    put(a, 720, 960, "湖？川？", 120, WHITE, seg(u, 0.35, 0.5))
    return a
