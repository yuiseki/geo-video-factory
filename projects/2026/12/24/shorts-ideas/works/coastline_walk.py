"""海岸線の長さと島の数。根拠は projects/_ideas/coastline-walk/research/findings.md と trivia.md。"""

from kit import *

C_KOKU = "国土交通省「河川データブック」"
S_KOKU = "国土交通省「河川データブック」 https://www.mlit.go.jp/river/toukei_chousa/kasen_db/pdf/2026/7-1-1.pdf"
C_SEN = f"海岸線の長さ：{OSM} から計算"
S_SEN = f"海岸線の計算　{S_OSM}"
C_SHIMA = "国土地理院「我が国の島の数」(2023年)"
S_SHIMA = "国土地理院「我が国の島を数えました」 https://www.gsi.go.jp/kihonjohochousa/pressrelease20230228.html"

WORKS = {
    "coast-days": dict(
        title="日本の海岸線を全部歩くと、何日かかる？",
        sub="日本の海岸線 ｜ 1日30キロ歩くと",
        head="全部歩くと何日？",
        lines=[
            ("日本の海岸線を、島も入れて全部歩くと、何日かかるのでしょうか？", "日本の海岸線|全部歩くと何日？", C_PREF),
            ("毎日30キロ歩いて、1176日。3年あまりかかります。", "毎日30km歩いて|1176日", f"海岸線の長さ：{C_KOKU}"),
            ("長さは、およそ3万5000キロ。地球1周の、9割近くです。", "全部で3万5千km|地球1周の9割近く", C_KOKU),
            ("ところが、もっと細かい地図で測ると、4万2000キロに伸びます。", "細かい地図だと|4万2千kmに伸びる", f"{C_KOKU} ／ {OSM}"),
            ("あらい世界地図では、6500キロ。ぎざぎざが消えるからです。", "あらい世界地図は|6500kmしかない", "Natural Earth（1億1000万分の1） ／ 県の形：国勢調査の境界データ"),
            ("では、北海道と長崎県、海岸線が長いのは、どちらでしょうか？", "海岸線が長いのは|北海道？長崎県？", C_PREF),
        ],
        basis=["歩く / 総延長", "歩く (35,268kmで1,176日、約3.2年)", "総延長 (35,268km) / 物差しで変わる長さ (赤道1周 約40,075km)",
               "総延長 (42,378km)", "縮尺の違う地図で測る (6,475km)", "都道府県の順位は物差しで入れ替わる (別の回)"],
        note="国の数字は令和6年3月末。新しい版が出ていないかを見る。",
        description=f"""国土交通省の数字では、日本の海岸線の長さは約3万5268キロです（2024年3月末。北方領土と尖閣諸島を含む）。1日30キロずつ歩くと1176日かかります。実際には、崖や船でしか行けない島もあるので、続けて歩けるわけではありません。

海岸線の長さは、地図の細かさで変わります。OpenStreetMapの線では約4万2378キロ（北方四島はほとんど入っていません）、1億1000万分の1の世界地図では約6475キロでした。動画のあらい日本地図は、形を簡単にした模式図です。

出典・素材
{S_KOKU}
{S_SEN}
世界地図　Natural Earth https://www.naturalearthdata.com/
{S_PREF}""",
    ),
    "nagasaki-coast": dict(
        title="小さな長崎県の海岸線は、なぜ北海道より長い？",
        sub="長崎県と北海道 ｜ 海岸線の長さ",
        head="長崎県のほうが長い",
        lines=[
            ("小さな長崎県の海岸線は、なぜ、北海道より長いのでしょうか？", "小さな長崎県が|北海道より長い", C_PREF),
            ("長崎県には、島がたくさんあって、海岸が、ぎざぎざだからです。", "島がたくさん|海岸はぎざぎざ", C_PREF),
            ("長崎県の島は、1479。日本でいちばん多い県です。", "長崎県の島は1479|日本でいちばん", C_SHIMA),
            ("100メートルの物差しで測ると、長崎県が、500キロほど長くなりました。", "100mの物差しでは|長崎県の勝ち", C_SEN),
            ("でも、1キロの物差しでは逆転します。小さな入り江を飛ばすからです。", "1kmの物差しでは|北海道が逆転", C_SEN),
            ("では、日本の島の数が、2倍に増えたのは、なぜでしょうか？", "日本の島の数|なぜ2倍に増えた？", C_PREF),
        ],
        basis=["都道府県の順位は物差しで入れ替わる", "雑学: 島の数 / いちばんぎざぎざな県 (長崎1.35、北海道1.08)", "雑学: 島の数 (長崎1,479、北海道1,473)",
               "順位 (100m: 長崎3,675km、北海道3,169km。差506km)", "順位 (1km: 北海道2,551km、長崎1,959km)", "雑学: 島の数 (別の回)"],
        note="使った地図には北方四島の海岸線が入っていない。国の統計で北方領土を含めると、北海道が1位になる。概要欄に書いてある。",
        description=f"""海岸線の長さは、測る物差しの長さで変わります。OpenStreetMapの海岸線を100メートルの物差しで測ると、長崎県は約3675キロ、北海道は約3169キロ。1キロの物差しでは、長崎県が約1959キロ、北海道が約2551キロで、順位が入れ替わりました。

使った地図には、北方四島の海岸線がほとんど入っていません。北方領土を含む国の統計では、北海道が1位です。

出典・素材
{S_SEN}
島の数　{S_SHIMA}
{S_PREF}""",
    ),
    "island-count": dict(
        title="日本の島の数は、なぜ6852から2倍に増えた？",
        sub="日本の島 ｜ 1987年と2023年",
        head="なぜ2倍に増えた？",
        lines=[
            ("日本の島の数は、なぜ6852から、2倍に増えたのでしょう？", "日本の島の数|なぜ2倍に増えた？", C_PREF),
            ("地図が細かくなって、小さな島まで、数えられるようになったからです。", "地図が細かくなり|小さな島も数えた", C_SHIMA),
            ("6852は、1987年に発表された数です。", "前の数は6852|1987年の発表", C_SHIMA),
            ("2023年の発表では、1万4125になりました。", "2023年の数は|1万4125", C_SHIMA),
            ("数えたのは、まわりの長さが、100メートル以上ある陸地だけです。", "数えたのは|まわり100m以上", C_SHIMA),
            ("では、島の海岸線も全部歩くと、何日かかるでしょうか？", "島も全部歩くと|何日かかる？", C_PREF),
        ],
        basis=["雑学: 島の数", "雑学: 島の数 (測量技術の進歩による地図表現の詳細化)", "雑学: 島の数 (海上保安庁、1987年)", "雑学: 島の数 (14,125、2023年2月28日)",
               "雑学: 島の数 (120,729の陸地のうち周囲0.1km以上)", "歩く (別の回)"],
        note="",
        description=f"""国土地理院は2023年2月に、日本の島の数を14,125と発表しました。それまで使われてきた6,852は、1987年に海上保安庁が発表した数です。差は、測量の技術が進んで、地図が細かく描かれるようになったためと説明されています。

数えたのは、国の地図に描かれた約12万の陸地のうち、周囲の長さが0.1キロ以上の物です。湖の中の島は入りません。動画の島の絵は模式図です。

出典・素材
{S_SHIMA}
{S_PREF}""",
    ),
}


@lru_cache(4)
def outline(name, tol=0.0):
    """県の海岸も県境も含む輪。tol (度) で形を簡単にする。"""
    out = []
    for g in shapes("prefs-fine")[name]:
        c = cv2.approxPolyDP(np.float32(g - g[0]), tol, True)[:, 0] + g[0] if tol else g
        if len(c) > 2:
            out.append(c)
    return out


def edges(a, cam, geoms, color, w=6, f=1.0):
    for g in geoms:
        if len(g) > 3:
            q = xy(cam, np.vstack([g, g[:1]]))
            line(a, cut(q, 0, f) if f < 1 else q, color, w, halo=False)


def walker(a, x, y, s, u, color=WHITE):
    """歩く人。足を交互に出す。"""
    k = 34 * math.sin(u * 60) * s
    dot(a, x, y - 190 * s, 30 * s, color, 0)
    line(a, [(x, y - 155 * s), (x, y - 80 * s)], color, max(4, int(40 * s)), halo=False)
    for d in (k, -k):
        line(a, [(x, y - 80 * s), (x + d, y)], color, max(4, int(20 * s)), halo=False)


@lru_cache(1)
def rough():
    """目のあらい世界地図のような日本。4 つの大きな島を、かどの少ない形にする。"""
    m = np.zeros((2200, 2200), np.uint8)
    for g in shapes("prefs").values():
        for q in g[:3]:
            cv2.fillPoly(m, [np.round((np.asarray(q) - [128, 30]) * [120, 130]).astype(np.int32)], 255)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    out = []
    for c in sorted(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[::-1][:4]:
        out.append(cv2.approxPolyDP(c, 28, True)[:, 0] / [120, 130] + [128, 30])
    return out


def coast_days(j, u):
    if j == 0:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        lit = seg(u, 0.05, 0.8)
        for g in coast():
            edges(a, cam, [g], MINT, 7, max(lit, 0.02))
        walker(a, 150 + 260 * u, 330, 0.95, u)
        ask(a, 800, 830, 330, WHITE, seg(u, 0.2, 0.35), u)
        return a
    if j == 1:
        a = blank()
        number(a, u, 1176, "日", 260, 350, MINT, end=0.45, unit_size=150)
        put(a, 490, 520, "3年と2か月あまり", 108, WHITE, seg(u, 0.5, 0.65))
        waves(a, 900, u)
        poly(a, [(0, 850), (1080, 850), (1080, 925), (0, 905)], BROWN)
        walker(a, 80 + 800 * u, 855, 1.0, u)
        put(a, 80, 700, "1日30km", 92, GREY, 1, "l") if u > 0.28 else None
        return a
    if j == 2:
        a = blank()
        dot(a, 490, 560, 330, WATER, 0)
        for r_ in (0.35, 0.75):
            t = np.linspace(0, 2 * math.pi, 90)
            line(a, np.stack([490 + 330 * r_ * np.cos(t), 560 + 330 * np.sin(t)], 1), mix(WATER, ICE, 0.25), 6, halo=False)
        for y in (-0.5, 0, 0.5):
            x = 330 * math.sqrt(1 - y * y)
            line(a, [(490 - x, 560 + 330 * y), (490 + x, 560 + 330 * y)], mix(WATER, ICE, 0.25), 6, halo=False)
        q = 0.88 * seg(u, 0.05, 0.5)
        t = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi * max(q, 0.01), 160)
        p = np.stack([490 + 400 * np.cos(t), 560 + 400 * np.sin(t)], 1)
        line(a, p, MINT, 34)
        dot(a, *p[-1], 30 + 5 * math.sin(u * 25), WHITE)
        put(a, 490, 500, "3万5千km", 170, WHITE, seg(u, 0.25, 0.4))
        put(a, 490, 680, "地球1周の9割近く", 88, MINT, seg(u, 0.5, 0.62))
        return a
    if j == 3:
        a = blank()
        put(a, 490, 110, "同じ日本の海岸線", 92, WHITE)
        hbars(a, u, [("国の数字", 35268, "3万5千km", GREY), ("細かい地図", 42378, "4万2千km", MINT)], 270, 330, h=130, size=94, word=68, end=0.55)
        x = np.linspace(40, 940, 200)
        k = 6 + 30 * seg(u, 0.3, 0.7)
        line(a, np.stack([x, 965 + k * np.sin(x / 9) * np.sin(x / 37 + u * 4)], 1), MINT, 9, halo=False)
        return a
    if j == 4:
        q = seg(u, 0.1, 0.45)
        a = blank()
        cam = drift(JAPAN, u, 0.04)
        if q < 1:
            for g in shapes("prefs").values():
                rings_on(a, cam, g, LAND, 1 - q)
        rings_on(a, cam, rough(), mix(CORAL, BG, 0.45), max(q, 0.01))
        for g in rough():
            line(a, xy(cam, np.vstack([g, g[:1]])), CORAL, 12, max(q, 0.02))
        put(a, 30, 530, "6500km", 140, CORAL, seg(u, 0.35, 0.5), "l")
        put(a, 940, 930, "あらい地図", 96, WHITE, seg(u, 0.5, 0.62), "r")
        note(a)
        return a
    a = blank()
    f = u * 2 % 1
    for k, (p, x) in enumerate((("北海道", 240), ("長崎県", 730))):
        c = fit(*bounds(shapes("prefs-fine")[p][:1] if k == 0 else [np.array([(128.55, 32.55), (130.4, 34.75)])]), (x - 215, 250, x + 215, 760))
        rings_on(a, c, [g for g in shapes("prefs-fine")[p] if xy(c, g)[:, 0].min() > (0 if k == 0 else 490)], LAND, 1)
        edges(a, c, [g for g in shapes("prefs-fine")[p] if xy(c, g)[:, 0].min() > (0 if k == 0 else 490)], MINT, 6, max(f, 0.02))
        put(a, x, 150, p, 130, WHITE)
    ask(a, 490, 880, 300, WHITE, 1, u)
    return a


@lru_cache(1)
def coast():
    """日本の外まわりの線 (県境を消した物)。大きい順に 60。"""
    m = np.zeros((2600, 2600), np.uint8)
    s, o = np.array([145.0, -170.0]), np.array([128.5, 46.0])
    for g in shapes("prefs").values():
        for q in g:
            p = np.round((np.asarray(q) - o) * s).astype(np.int32)
            cv2.fillPoly(m, [p], 255)
            cv2.polylines(m, [p], True, 255, 3)
    cs = sorted(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[::-1][:60]
    return [cv2.approxPolyDP(c, 1.2, True)[:, 0] / s + o for c in cs]


NAGA = fit(128.5, 32.5, 130.45, 34.75, (40, 40, 950, 1040))


def nagasaki_coast(j, u):
    if j == 0:
        a = blank()
        hok = shapes("prefs")["北海道"]
        nag = shapes("prefs")["長崎県"]
        k = 1 + 0.03 * u  # 2 つを同じ縮尺で並べる
        for g, (lon, lat), (x, y), c in ((hok, (142.9, 43.5), (370, 640), LAND), (nag, (129.6, 33.35), (840, 385), MINT)):
            for q in g:
                p = (np.asarray(q) - [lon, lat]) * [111 * math.cos(math.radians(lat)), -111] * 1.32 * k + [x, y]
                poly(a, p, c)
                edges_px(a, p, c if c == MINT else GREY)
        put(a, 370, 640, "北海道", 150, WHITE)
        put(a, 940, 80, "長崎県", 120, MINT, 1, "r")
        ask(a, 840, 830, 300, WHITE, seg(u, 0.2, 0.35), u)
        return a
    if j == 1:
        cam = drift(NAGA, u, 0.06)
        a = land(cam)
        pref(a, cam, "長崎県", HIGH)
        edges(a, cam, outline("長崎県"), MINT, 7, max(seg(u, 0, 0.7), 0.02))
        for i, (n, p) in enumerate((("対馬", (129.45, 34.4)), ("壱岐", (129.72, 33.80)), ("五島", (128.80, 32.88)))):
            put(a, *(xy(cam, p) + [70 if i < 2 else 0, 0 if i < 2 else 85]), n, 110, WHITE, seg(u, 0.3 + 0.12 * i, 0.4 + 0.12 * i), "l" if i < 2 else "m")
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0, 0.45)
        for i in range(int(1479 * q)):  # 島 1 つに点 1 つ
            x, y = 40 + (i % 51) * 18, 430 + (i // 51) * 19.5
            box(a, x, y, x + 12, y + 12, MINT)
        number(a, u, 1479, "島", 135, 240, MINT, end=0.45, unit_size=130)
        put(a, 40, 366, "都道府県で1位", 84, WHITE, seg(u, 0.55, 0.68), "l")
        k = int(u * 40) % 1479 * 37 % 1479
        dot(a, 46 + (k % 51) * 18, 436 + (k // 51) * 19.5, 16, WHITE)
        return a
    if j in (3, 4):
        a = blank()
        put(a, 490, 110, ("100m" if j == 3 else "1km") + "の物差しで測る", 92, WHITE)
        rows = [("長崎県", 3675, "3675km", MINT), ("北海道", 3169, "3169km", GREY)] if j == 3 else [("長崎県", 1959, "1959km", MINT), ("北海道", 2551, "2551km", GREY)]
        hbars(a, u, rows, 250, 270, h=110, size=120, word=96, end=0.5)
        x = np.linspace(40, 940, 361)
        y = 920 + 55 * np.sin(x / 13) * np.sin(x / 41)
        line(a, np.stack([x, y], 1), WATER, 12, halo=False)
        n = 40 if j == 3 else 5  # 細かい物差しと、入り江を飛ばす長い物差し
        k = np.linspace(0, 360, n + 1).astype(int)
        q = np.stack([x[k], y[k]], 1)
        line(a, cut(q, 0, max(seg(u, 0.1, 0.85), 0.01)), CORAL, 11)
        for v in q[: int(1 + n * seg(u, 0.1, 0.85))]:
            dot(a, *v, 12 if j == 3 else 18, CORAL)
        note(a, "線は模式図 ／ 北方領土は入らない", 60, 1022)
        return a
    return island_scene(u, 1)


def edges_px(a, p, c, w=3):
    cv2.polylines(a, [np.round(p * 16).astype(np.int32)], True, rgb(c), w, cv2.LINE_AA, 4)


@lru_cache(1)
def isles():
    """模式図の島。(x, y, 大きさ, 形)。大きい島が先。"""
    g = np.random.default_rng(7)
    out = []
    for n in range(4000):
        s = 95 if n < 60 else 46 if n < 400 else 17
        x, y = g.uniform(60, 920), g.uniform(330, 1000)
        if all(math.hypot(x - v[0], y - v[1]) > s + v[2] + 6 for v in out):
            t = np.linspace(0, 2 * math.pi, 14)[:-1]
            r_ = s * g.uniform(0.6, 1.0, 13)
            out.append((x, y, s, np.stack([r_ * np.cos(t), r_ * np.sin(t)], 1)))
        if len(out) > 90:
            break
    return out


def island_scene(u, mode):
    """海に浮かぶ島。mode 0 は大きい島だけ、1 は小さい島が増えていく。"""
    a = blank()
    waves(a, 270, u)
    big = [v for v in isles() if v[2] > 40]
    small = [v for v in isles() if v[2] <= 40]
    for x, y, s, p in big:
        poly(a, p + [x, y + 4 * math.sin(u * 14 + x)], GREEN)
    n = int(len(small) * (seg(u, 0.05, 0.8) if mode else 0))
    for x, y, s, p in small[:n]:
        poly(a, p + [x, y + 4 * math.sin(u * 14 + x)], CORAL)
    put(a, 330, 130, "島の数", 160, WHITE)
    ask(a, 800, 140, 260, WHITE, 1, u)
    return a


def island_count(j, u):
    if j == 0:
        a = blank()
        waves(a, 560, u)
        for i in range(8):
            q = seg(u, 0.08 * i, 0.08 * i + 0.1)
            x, y = 130 + 235 * (i % 4), 700 + 220 * (i // 4)
            if i < 4 or q > 0:
                k = 1 if i < 4 else q
                poly(a, [(x - 90 * k, y), (x + 90 * k, y), (x + 50 * k, y - 60 * k), (x - 20 * k, y - 95 * k), (x - 60 * k, y - 50 * k)], GREEN if i < 4 else CORAL)
        put(a, 330, 200, "6852", 220, WHITE)
        put(a, 340, 390, "の2倍に", 120, CORAL, seg(u, 0.35, 0.5))
        ask(a, 830, 280, 300, WHITE, 1, u)
        return a
    if j == 1:
        a = blank()
        waves(a, 230, u)
        for x, y, s, p in isles():
            if s > 40:
                poly(a, p + [x, y], GREEN)
        gx, gy, gr = 230 + 520 * (0.5 - 0.5 * math.cos(u * 7)), 640 + 120 * math.sin(u * 7), 235
        dot(a, gx, gy, gr, mix(WATER, ICE, 0.2), 0)  # 虫めがねの中だけ、小さい島が見える
        for x, y, s, p in isles():
            if math.hypot(x - gx, y - gy) < gr - s - 8:
                poly(a, p * 1.15 + [x, y], GREEN if s > 40 else CORAL)
        ring(a, gx, gy, gr, WHITE, 18)
        line(a, [(gx + gr * 0.72, gy + gr * 0.72), (gx + gr * 1.2, gy + gr * 1.2)], WHITE, 34)
        put(a, 490, 120, "小さな島も見える", 112, WHITE, seg(u, 0.25, 0.4))
        note(a)
        return a
    if j == 2:
        a = blank()
        put(a, 60, 130, "1987年", 150, WHITE, 1, "l")
        number(a, u, 6852, "島", 400, 320, MINT, end=0.4, unit_size=140)
        waves(a, 880, u)
        ship(a, 120 + 700 * u, 880, 1.6)
        put(a, 940, 640, "海上保安庁", 100, WHITE, seg(u, 0.5, 0.65), "r")
        return a
    if j == 3:
        a = blank()
        vbars(a, u, [("1987年", 6852, "6852", GREY), ("2023年", 14125, "1万4125", CORAL)], top=250, size=150, word=112, width=290, end=0.5)
        put(a, 265, 330 + 8 * math.sin(u * 20), "約2倍", 140, WHITE, seg(u, 0.55, 0.7))
        return a
    if j == 4:
        a = blank()
        waves(a, 300, u)
        t = np.linspace(0, 2 * math.pi, 60)
        p = np.stack([400 + 260 * np.cos(t) * (1 + 0.12 * np.sin(3 * t)), 640 + 190 * np.sin(t) * (1 + 0.1 * np.cos(4 * t))], 1)
        poly(a, p, GREEN)
        q = seg(u, 0.05, 0.5)
        line(a, cut(p, 0, max(q, 0.02)), CORAL, 20)
        run(a, p, q if q < 1 else (u * 2) % 1, WHITE)
        tree(a, 400, 700, 1.1, mix(GREEN, WHITE, 0.25))
        poly(a, [(780, 900), (900, 900), (865, 850), (815, 850)], GREY)
        cross(a, 840, 870, 62, CORAL, seg(u, 0.55, 0.68))
        put(a, 490, 150, "まわり100m以上", 116, WHITE, seg(u, 0.15, 0.3))
        put(a, 830, 760, "小さい", 84, WHITE, seg(u, 0.5, 0.62))
        note(a)
        return a
    a = blank()
    waves(a, 820, u)
    poly(a, [(60, 850), (920, 850), (760, 620), (640, 560), (420, 420), (330, 520), (170, 640)], GREEN)
    p = np.array([(60, 850), (170, 640), (330, 520), (420, 420), (640, 560), (760, 620), (920, 850)], float)
    f = (u * 0.9 + 0.05) % 1
    x, y = cut(p, 0, f)[-1]
    line(a, cut(p, 0, f), CORAL, 16)
    walker(a, x, y, 0.8, u)
    put(a, 60, 150, "何日", 220, WHITE, 1, "l")
    ask(a, 700, 170, 300, WHITE, 1, u)
    return a
