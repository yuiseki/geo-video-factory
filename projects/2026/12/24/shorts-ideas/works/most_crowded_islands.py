"""混み合った離島の 1 位、軍艦島の混み具合。根拠は projects/_ideas/most-crowded-islands/research/findings.md。"""

from kit import *

C_CENSUS = f"令和2年国勢調査を加工 ／ {OSM}"
C_BUILT = f"令和2年国勢調査・地理院タイルを加工 ／ {OSM}"
C_MINE = "専修大学の論文（1960年の人口）"
S_CENSUS = "人口　令和2年国勢調査（総務省統計局、e-Stat）を加工"
S_MINE = "軍艦島の人口と埋め立て　専修大学の論文 http://www.senshu-u.ac.jp/~off1009/PDF/smr566D.pdf"

WORKS = {
    "crowded-first": dict(
        title="日本でいちばん混み合う離島は、なぜ計り方を変えると入れ替わる？",
        sub="100人以上が住む離島 ｜ 2020年",
        head="なぜ1位が変わる？",
        lines=[
            ("日本でいちばん混み合う離島は、なぜ、計り方で、入れ替わるのでしょう？", "混み合う離島|なぜ1位が変わる？", C_CENSUS),
            ("島によって、家の並ぶ土地の割合が、大きく違うからです。", "家の並ぶ土地が|島で違うから", C_BUILT),
            ("島の広さで割ると、1位は、愛知県の日間賀島です。", "島の広さで割ると|1位は日間賀島", C_CENSUS),
            ("家並みの広さで割ると、兵庫県の坊勢島が、1位になります。", "家並みだけなら|1位は坊勢島", C_BUILT),
            ("坊勢島は山が多く、家並みは、島の9パーセントほどなのです。", "坊勢島の家並みは|島の約9%", f"{C_BUILT} ／ {SKETCH}"),
            ("では、昔の軍艦島は、日間賀島の何倍、混んでいたでしょう？", "昔の軍艦島は|何倍混んでいた？", C_CENSUS),
        ],
        basis=["1 と 2 の順位", "2 (日間賀島は 38%、坊勢島は 9% が家並み)", "1 (日間賀島 2,206 人/km2)",
               "2 (坊勢島 7,457。建物の 5 割以上が家並みに入る 111 島で)", "2 (9%、山が多い)", "4 (答えは gunkanjima)"],
        note="家並みの1位は、並べる島のしぼり方で変わりうる。「本当の1位は坊勢島」とは言わない。",
        description=f"""2020年に100人以上が住み、本土と橋でつながっていない自然の島をくらべました。島の全部の広さで割ると、1位は日間賀島（1平方キロに約2,200人）、2位は隣の篠島、3位は坊勢島です。

家並みだけで計ると、坊勢島が1平方キロに約7,500人で1位、日間賀島は約5,000人です。家並みは、地図の建物が集まった所を自分で囲んだ範囲です。建物の半分以上が家並みに入る111の島で並べました。島のしぼり方を変えると、1位が変わることもあります。日間賀島の家並みは、島の約38%です。

出典・素材
{S_CENSUS}
家並み　国土地理院 地理院タイル（建物）を加工
島の形　{S_OSM}""",
    ),
    "gunkanjima": dict(
        title="昔の軍艦島の混み具合は、いま日本一混み合う離島の何倍だった？",
        sub="長崎県 軍艦島（端島） ｜ 1960年",
        head="何倍混んでいた？",
        lines=[
            ("昔の軍艦島は、いちばん混み合う離島の、何倍、混んでいたでしょうか？", "昔の軍艦島は|何倍混んでいた？", OSM),
            ("40倍近くです。2020年に1位の、日間賀島とくらべました。", "日間賀島の|40倍近く", f"{C_MINE} ／ 令和2年国勢調査"),
            ("250メートル四方ほどの広さに、5000人あまりが、暮らしていました。", "250m四方ほどに|5000人あまり", f"{C_MINE} ／ {SKETCH}"),
            ("軍艦島は、炭鉱のために、6回も埋め立てて、広げた島でした。", "炭鉱のために|6回も広げた", f"専修大学の論文 ／ {SKETCH}"),
            ("1974年に炭鉱が閉じると、住む人は、島を離れました。", "1974年に閉山|みんな島を離れた", "国会の会議録（2016年12月8日）"),
            ("みなさんの街が、軍艦島と同じ混み具合なら、何人が住むでしょうか？", "あなたの街なら|何人になる？", SKETCH),
        ],
        basis=["4", "4 (83,600 / 2,206 = 37.9。人口が 5,151 人なら 37.1。どちらも「40倍近く」)", "4 (0.063 km2 = 約 251 m 四方、5,267 人)", "雑学 6 章 (6 回埋め立て)", "islands-now-uninhabited の主張 15 (1974 年に閉山)、本企画 6", "問いかけ"],
        note="1960年の人口は論文の5,267人。国勢調査を5,151人とする資料もある (その場合は約37倍)。",
        description=f"""軍艦島（長崎県の端島）は、1960年に0.063平方キロの島に5,267人が住んでいました。1平方キロに約83,600人の計算です。2020年に、橋で本土とつながっていない離島でいちばん混み合う日間賀島（愛知県、約2,200人）の、およそ38倍です。

人口は論文の数字で、国勢調査の数を5,151人とする資料もあり、その場合は約37倍です。1960年と2020年という、違う年をくらべています。

出典・素材
{S_MINE}
閉山　国会の会議録 https://kokkai.ndl.go.jp/txt/119204773X00320161208/41
{S_CENSUS}
島の形　{S_OSM}""",
    ),
}


@lru_cache(1)
def isles():
    """島の形と家並みを、島の真ん中からのメートルにしたもの。"""
    d = json.loads((HERE / "out/data/most-crowded-islands-shapes.json").read_text())
    out = {}
    for n, v in d.items():
        g = np.array(v["g"][0])
        c = (g.min(0) + g.max(0)) / 2
        k = np.array([111320 * math.cos(math.radians(c[1])), -110950])
        out[n] = [[(np.array(q) - c) * k for q in v[s]] for s in "gb"]
    return out


def island(a, name, x, y, m, color=GREEN, built=None, q=1.0, only=1):
    """島を (x, y) に置く。m は 1 px が何メートルか。built は家並みの色。"""
    g, b = isles()[name]
    for p in g[:only]:
        poly(a, p / m + [x, y], color)
    if built:
        for p in b:
            poly(a, p / m + [x, y], built, q)


def crowded_first(j, u):
    a = blank()
    s = 1 + 0.05 * u
    if j == 0:
        a[:] = mix(WATER, BG, 0.5)
        island(a, "日間賀島", 270, 600, 4.2 / s, mix(GREEN, BG, 0.1))
        island(a, "坊勢島", 740, 620, 4.2 / s, mix(GREEN, BG, 0.1))
        on = int(u * 6) % 2
        for i, x in enumerate((250, 730)):
            put(a, x, 600, "1位？", 150, MINT if on == i else GREY)
        put(a, 490, 110, "混み合う離島", 140)
        put(a, 490, 960, "なぜ入れ替わる？", 112)
        return a
    if j == 1:
        a[:] = mix(WATER, BG, 0.5)
        q = seg(u, 0.05, 0.45)
        island(a, "日間賀島", 260, 530, 4.0 / s, GREEN, HIGH, q)
        island(a, "坊勢島", 730, 530, 4.0 / s, GREEN, HIGH, q)
        put(a, 490, 95, "家並みの割合", 120, HIGH)
        put(a, 250, 800, "日間賀島", 92)
        put(a, 730, 830 - 30, "坊勢島", 92)
        put(a, 250, 940, "38%", 160, HIGH, seg(u, 0.3, 0.45))
        put(a, 730, 940, "9%", 160, HIGH, seg(u, 0.35, 0.5))
        return a
    if j == 2:
        rows = [("日間賀島", 2206, "2206人", MINT), ("篠島", 1742, "1742人", GREY), ("坊勢島", 997, "997人", GREY)]
        put(a, 490, 85, "1平方キロに住む人", 100)
        hbars(a, u, rows, 250, 280, h=100, size=124, word=92, end=0.5)
        dot(a, 60 + 870 * u, 1035, 13, MINT, 0)
        return a
    if j == 3:
        put(a, 490, 90, "家並み1平方キロに", 100)
        vbars(a, u, [("坊勢島", 7457, "7500人", MINT), ("日間賀島", 5021, "5000人", GREY)], 835, 330, 300, 140, 104)
        note(a, "建物の半分以上が家並みに入る111島で", 60, 1025)
        n = int(7 * seg(u, 0.0, 0.5))
        for i in range(n):
            house(a, 160 + 105 * (i % 3) + (0 if i < 6 else 105), 825 - 130 * (i // 3) + (4 * math.sin(u * 24 + i) if u > 0.5 else 0), 0.62, HIGH, CORAL)
        return a
    if j == 4:
        waves(a, 830, u)
        x = np.array([20, 120, 210, 330, 430, 540, 640, 760, 880, 960])
        y = np.array([850, 700, 640, 360, 300, 420, 340, 560, 760, 850])
        t = np.linspace(20, 960, 200)
        from numpy import interp
        poly(a, np.stack([t, interp(t, x, y)], 1), GREEN)
        for i, k in enumerate((330, 420, 520, 620, 700)):
            tree(a, k, interp(k, x, y) + 40, 0.7, "#2f8f78")
        for i in range(5):
            q = seg(u, 0.05 + 0.08 * i, 0.15 + 0.08 * i)
            if q > 0:
                house(a, 115 + 52 * i, 830 - 40 * (i % 2), 0.55 * q)
        waves(a, 840, u)
        put(a, 60, 110, "坊勢島の家並み", 116, WHITE, 1, "l")
        put(a, 930, 960, "島の約9%", 170, HIGH, seg(u, 0.35, 0.5), "r")
        return a
    waves(a, 760, u)
    block(a, 490, 770, 1.0)
    waves(a, 775, u)
    put(a, 490, 110, "昔の軍艦島", 150)
    put(a, 350, 940, "何倍", 200, MINT)
    ask(a, 760, 930, 230, WHITE, seg(u, 0.1, 0.25), u)
    return a


def block(a, x, y, s=1.0, lit=99):
    """海の上にビルが並ぶ島 (模式図)。"""
    poly(a, [(x - 430 * s, y - 60 * s), (x + 430 * s, y - 60 * s), (x + 400 * s, y + 40 * s), (x - 400 * s, y + 40 * s)], EDGE)
    for i, (d, h, w) in enumerate(((-350, 170, 100), (-240, 290, 100), (-130, 240, 92), (-20, 340, 110), (100, 280, 100), (210, 230, 92), (320, 150, 100))):
        building(a, x + d * s, y - 58 * s, w * s, h * s, GREY if i < lit else LAND, HIGH if i < lit else None)


def gunkanjima(j, u):
    a = blank()
    if j == 0:
        waves(a, 860, u)
        block(a, 490, 870, 1.0 + 0.04 * u)
        waves(a, 875, u)
        put(a, 490, 110, "昔の軍艦島", 160)
        put(a, 370, 320, "何倍", 180, MINT, seg(u, 0.05, 0.15))
        ask(a, 730, 320, 230, MINT, seg(u, 0.05, 0.15), u)
        return a
    if j == 1:
        number(a, u, 40, "倍近く", 190, 330, CORAL)
        q = seg(u, 0.05, 0.5)
        put(a, 250, 990, "日間賀島", 92)
        put(a, 720, 990, "軍艦島", 104)
        h = 540 * q
        box(a, 160, 925 - 540 * 2206 / 83600, 340, 925, MINT)
        box(a, 600, 925 - h, 840, 925, CORAL)
        line(a, [(40, 925), (940, 925)], GREY, 7, halo=False)
        put(a, 250, 840, "2200人", 92, MINT)
        put(a, 720, 925 - max(h - 90, 60), "8万人", 104, WHITE, seg(u, 0.35, 0.5))
        note(a, "1平方キロの人数", 60, 480)
        if u > 0.5:
            dot(a, 620 + 200 * (u * 2 - 1), 905, 14, WHITE, 0)
        return a
    if j == 2:
        x0, y0, w = 190, 330, 600
        box(a, x0, y0, x0 + w, y0 + w, LAND)
        n = 529 * seg(u, 0.0, 0.5)
        for i in range(529):
            if i < n:
                c = MINT if u > 0.5 and (i * 7 + int(u * 40)) % 23 == 0 else HIGH
                dot(a, x0 + 13 + 26 * ((i * 97) % 529 % 23), y0 + 13 + 26 * ((i * 97) % 529 // 23), 9, c, 0)
        line(a, [(x0, y0 - 26), (x0 + w, y0 - 26)], WHITE, 8, halo=False)
        put(a, 490, 90, "5000人あまり", 140, MINT)
        put(a, 490, 235, "約250m", 104)
        note(a, "点1つ = 10人", 490, 985, "m")
        return a
    if j == 3:
        a[:] = mix(WATER, BG, 0.35)
        g = isles()["端島"][0][0]
        k = min(int(u / 0.085), 6)
        for i in range(k, -1, -1):  # 6 回広げて、いまの形になる
            f = 0.55 + 0.45 * i / 6
            poly(a, g / (0.62 - 0.02 * u) * f + [490, 590], mix("#2f8f78", HIGH, i / 6))
        put(a, 490, 120, "6回の埋め立て", 130)
        put(a, 490, 600, f"{k}回" if k else "もと", 200, WHITE)
        note(a, "いまの島の形。昔の範囲は模式図", 60, 1020)
        return a
    if j == 4:
        waves(a, 800, u)
        n = 7 * (1 - seg(u, 0.1, 0.5))
        block(a, 440, 810, 0.85, math.ceil(n - 0.01))
        waves(a, 815, u)
        for i in range(2):
            f = (u * 0.9 + 0.35 * i)
            ship(a, 560 + 420 * f, 860 + 80 * i, 0.8)
        put(a, 490, 150, "1974年", 230)
        put(a, 490, 350, "炭鉱が閉じる", 116, CORAL, seg(u, 0.2, 0.35))
        return a
    box(a, 0, 780, 1080, 1080, LAND)
    q = seg(u, 0.1, 0.6)
    for i, x in enumerate((110, 260, 410, 560, 710, 860)):
        h = 90 + (240 + 60 * ((i * 5) % 4)) * q
        if q < 0.05:
            house(a, x, 780, 0.9)
        else:
            building(a, x, 780, 124, h, GREY, HIGH)
    put(a, 60, 120, "あなたの街なら", 100, WHITE, 1, "l")
    ask(a, 900, 125, 150, MINT, 1, u)
    n = int(12 * (0.3 + 0.7 * q))
    for i in range(n):
        person(a, 65 + 78 * i, 985 - 9 * abs(math.sin(u * 14 + i)), 0.8, MINT)
    return a
