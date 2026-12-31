"""東海道新幹線の「なぜ、その道すじになった？」。根拠は projects/_ideas/shin-tokai/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from line_shapes import C_MAP, C_RAIL, S_RAIL, coach
from why_shapes import rail, stations, top

C_JSCE = "土木学会誌（1964年10月）"
C_JGCA = "全国地質調査業協会連合会「地質と調査」（2015年）"
C_TYK = "東洋経済オンライン（2016年）"
C_MLIT = "国土交通政策研究所の資料（2016年）"
C_LAKE = f"湖：{OSM}"
S_JSCE = "土木学会誌 49巻10号「東海道新幹線 線路選定」（1964年） http://library.jsce.or.jp/jsce/open/00034/49-10/49-10-14999.pdf"

WORKS = {
    "numazu": dict(
        title="東海道新幹線は、なぜ沼津の先で海から離れて山すそを通る？",
        sub="静岡県 ｜ 東海道新幹線 三島から新富士",
        head="なぜ山すそを通る？",
        lines=[
            ("東海道新幹線は、なぜ沼津の先で山すそを通る？", "沼津の先で|なぜ山すそへ？", C_MAP),
            ("海岸と山の間に、深くて軟らかい地盤があったからです。", "海岸と山の間に|深く軟らかい地盤", f"{C_JSCE} ／ {C_MAP}"),
            ("線路を通せるのは、海ぞいの砂のうえか、山すそだけでした。", "通せるのは|砂の上か山すそ", f"{C_JSCE} ／ 模式図"),
            ("海岸は波風と塩の害が心配で、山すそが選ばれました。", "海岸は波風と塩の害|山すそを選んだ", f"{C_JSCE} ／ 模式図"),
            ("山すそでも、谷では軟らかい地盤が深さ50メートルに及びました。", "谷を渡る所では|深さ50mの軟弱地盤", f"{C_JGCA} ／ 模式図"),
            ("あなたの町の線路は、海ぞいですか？山すそですか？", "あなたの町の線路は|海ぞい？ 山すそ？", "模式図"),
        ],
        basis=["1. 沼津",
               "1. 沼津 (学会誌 1964「愛鷹山麓と千本松原の砂洲との間に深い軟弱地帯がある」)",
               "1. 沼津 (学会誌 1964「線路は砂洲上かまたは山麓を通す以外になく」)",
               "1. 沼津 (学会誌 1964「海岸は台風期に風波はげしく塩害が考えられるので山麓案を採用し」)",
               "1. 沼津 (地質と調査「谷を横断する部分で深さ 50m にも及ぶおぼれ谷（軟弱地盤）に遭遇」)",
               "見た人への問い"],
        note="「軟らかい地盤を完全に避けた」とは言わない。軟らかい地盤の色は、2 つの線路の間を塗った目安で、地質図ではない。",
        description=f"""東海道新幹線は、三島駅から新富士駅の間で、海ぞいの東海道線から離れ、愛鷹山の山すそを通ります。

国鉄の担当者が1964年に書いた記録によると、愛鷹山の山すそと、海岸の砂の高まりとの間には、深く軟らかい地盤が広がっていました。線路を通せるのは、砂の上か山すそだけでした。海岸は、台風の時期の激しい波風と塩の害が考えられるため、山すその案が選ばれました。

山すそでも、軟らかい地盤をすべて避けられたわけではありません。谷を渡る所では、軟らかい地盤が深さ50mに及び、橋の基礎の工事で苦労したと、地質調査の専門誌に書かれています。

新幹線と東海道線は、いちばん離れる所で約2.4km離れています。国土数値情報の線の形から測った値で、営業キロとは違います。軟らかい地盤の色は、2つの線路の間を塗った目安です。断面の図は模式図です。

出典・素材
{S_JSCE}
全国地質調査業協会連合会「地質と調査」143号（2015年） https://zenchiren.or.jp/jgca/pdf/jgca143.pdf
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "hamanako": dict(
        title="東海道新幹線は、なぜ浜名湖を南の端の近くで渡る？",
        sub="静岡県 ｜ 東海道新幹線 浜名湖",
        head="なぜ湖の南を渡る？",
        lines=[
            ("東海道新幹線は、なぜ浜名湖を南の端の近くで渡る？", "浜名湖の南の端|なぜここを渡る？", f"{C_MAP} ／ {C_LAKE}"),
            ("漁業や港の計画と、ぶつかるのを避けたからです。", "漁業と港の計画|ぶつかるのを避けた", f"{C_JSCE} ／ 模式図"),
            ("新幹線は、東海道線のすぐ山側に寄せて湖を渡りました。", "東海道線の|すぐ山側に寄せた", f"{C_JSCE} ／ {C_RAIL} ／ {C_LAKE}"),
            ("東洋経済の記事によると、最初は1キロ北をまたぐ計画でした。", "最初の計画は|1km北をまたぐ橋", f"{C_TYK} ／ 模式図"),
            ("でも、カキやウナギの養殖への補償が莫大になったといいます。", "カキ・ノリ・ウナギ|補償のお金が莫大に", f"{C_TYK} ／ 模式図"),
            ("あなたなら、この湖のどこを渡りますか？", "あなたなら|湖のどこを渡る？", "模式図"),
        ],
        basis=["2. 浜名湖",
               "2. 浜名湖 (学会誌 1964「港湾計画・漁業との競合を避け」)",
               "2. 浜名湖 (学会誌 1964「東海道線の山側に接近して横断する」)",
               "2. 浜名湖 (東洋経済「当初の計画では、新幹線は在来線の1km北を通り」「大規模な高架橋で一気にまたぐはずだった」)",
               "2. 浜名湖 (東洋経済「牡蠣や海苔の養殖地」「養鰻業も盛んで」「補償金が莫大な金額」)",
               "見た人への問い"],
        note="「ウナギのせい」と 1 つに絞らない。1 km 北の橋と補償金の話は東洋経済の記事だけなので、記事の名前を言う。いちばん南を渡るのは東海道線なので、新幹線を「いちばん南」と言わない。最初の計画の線は模式図で、地図には描かない。",
        description=f"""東海道新幹線は、静岡県の浜名湖を、海に近い南の端のあたりで渡ります。

国鉄の担当者が1964年に書いた記録によると、港の計画や漁業とぶつかるのを避けて、東海道線の山側に近づけて渡ることにしました。東洋経済オンラインの記事は、最初の計画では在来線の1km北を通り、大規模な高架橋で湖をまたぐはずだったと伝えています。浜名湖はカキやノリの養殖地で、周辺ではウナギの養殖も盛んでした。業者が求める補償金が莫大になり、この計画は取りやめになったとしています。

地図の線路は、国土数値情報の線から描いた概算です。最初の計画の線は、正確な位置を示す資料が無いため、模式図にしました。

出典・素材
{S_JSCE}
東洋経済オンライン（2016年5月） https://toyokeizai.net/articles/-/119697?page=2
{S_RAIL}
湖の形　{S_OSM}
土地の高さ　{S_GSI}""",
    ),
    "shinagawa": dict(
        title="東海道新幹線は、なぜ品川の先で曲がりくねる？",
        sub="東京都 ｜ 東海道新幹線 品川から多摩川",
        head="なぜ曲がりくねる？",
        lines=[
            ("東海道新幹線は、なぜ品川の先で曲がりくねる？", "品川の先で|なぜ曲がりくねる？", C_MAP),
            ("貨物線に沿わせて、新しく買う土地を減らしたからです。", "貨物線に沿わせて|買う土地を減らした", f"{C_JSCE} ／ {C_MAP}"),
            ("貨物線を土地の端に寄せて、空いた所に新幹線を通しました。", "貨物線を端に寄せて|空いた所に新幹線", f"{C_MLIT} ／ 模式図"),
            ("土地があかない約2キロは、貨物線の真上に高架橋を造りました。", "土地が空かない約2km|貨物線の真上に高架", f"{C_MLIT} ／ 模式図"),
            ("2つの線路は、多摩川まで、どこも50メートル以内です。", "品川から多摩川まで|どこも50m以内", f"{C_RAIL}から計算 ／ {C_GSI}"),
            ("あなたの町に、古い線路に沿って曲がる道はありますか？", "古い線路に沿って|曲がる道はある？", "模式図"),
        ],
        basis=["5. 品川",
               "5. 品川 (学会誌 1964「品鶴線沿いに直上高架または併設の形にして用地買収を極力少なくする」)",
               "5. 品川 (国土交通政策研究所「品鶴線全線を在来用地一杯に移設し、殆ど増用地なしで」)",
               "5. 品川 (国土交通政策研究所「大井町から馬込にかけての約２㎞では用地が生み出されず、品鶴線路の上の直上高架となった」)",
               "5. 品川 (線の形から、20 m ごとに測って最大 48 m)",
               "見た人への問い"],
        note="話は品川から多摩川まで。武蔵小杉のカーブの理由とカーブの半径は、資料が足りないので言わない。",
        description=f"""東海道新幹線は、品川駅から多摩川までの間で、何度も曲がります。

この区間には、もとから品鶴線という貨物線がありました。国鉄の担当者が1964年に書いた記録によると、新幹線は品鶴線に沿って、横に並べるか、真上に高架を造る形にして、買う土地をできるだけ少なくしました。国土交通政策研究所の資料は、品鶴線を用地いっぱいに寄せて新幹線の場所を作り、土地が空かない大井町から馬込にかけての約2kmでは、品鶴線の上の高架にしたと伝えています。品鶴線の線路は、横須賀線の電車が走る線路になりました。

品川駅から多摩川までの2つの線路の間隔は、国土数値情報の線の形から20mごとに測った値です。いちばん離れる所で約48mでした。データの線は概算で、実際の間隔とは少し違うことがあります。断面の図は模式図です。

出典・素材
{S_JSCE}
国土交通省 国土交通政策研究所「新幹線の工期」（2016年） https://www.mlit.go.jp/pri/results/gaiyou/pdf/160825.pdf
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
}

relief("st-numazu", 138.55, 35.02, 139.00, 35.32, high=1200)
relief("st-hamana", 137.30, 34.58, 137.82, 34.90, high=500)
relief("st-shina", 139.58, 35.48, 139.80, 35.66, high=80)


def along(p, f):
    """線の上の割合 f の点と、少し先の点 (電車の向き)。"""
    f = min(max(f, 0.01), 0.985)
    return cut(p, 0, f)[-1], cut(p, 0, f + 0.012)[-1]


# ---- 沼津の先
SOFT = (138.722, 138.822)  # 軟らかい地盤の目安を塗る範囲 (経度)。2 つの線路の間


def numazu_map(u, j):
    new, old = rail("st-numazu-new"), rail("st-numazu-old")
    cam = drift(fit(138.655, 35.055, 138.920, 35.225, (60, 270, 920, 990)), u, 0.04)
    a = ground("st-numazu", cam)
    n, o = xy(cam, new), xy(cam, old)
    if j == 1:
        p, q = (g[(g[:, 0] > SOFT[0]) & (g[:, 0] < SOFT[1])] for g in (new, old))
        area = xy(cam, np.vstack([p + (0, -0.0035), q[::-1] + (0, 0.0025)]))
        poly(a, area, BROWN, 0.9 * seg(u, 0.1, 0.35))
    line(a, o, MINT, 16)
    line(a, n, CORAL, 28)
    bulge = n[int(np.argmin(np.abs(new[:, 0] - 138.752)))]
    if j == 0:
        coach(a, *along(n, u), 0.8, WHITE)
        top(a, "なぜ山すそへ？", 165)
    else:
        run(a, n, u, WHITE)
        put(a, bulge[0] + 60, bulge[1] - 250, "軟らかい地盤", 105, WHITE, seg(u, 0.25, 0.4))
        arrow(a, bulge + (60, -185), bulge + (85, 70), WHITE, 16, seg(u, 0.35, 0.5))
        top(a, "間は通せない", 165, CORAL, seg(u, 0.45, 0.6))
        note(a, "茶色は軟らかい地盤の目安", 60, 1046)
    pin(a, n[0], "三島", 10, -150, 100, WHITE, 1, 24)
    pin(a, n[-1], "新富士", 10, -150, 100, WHITE, 1, 24)
    pin(a, xy(cam, stations("st-numazu-old")["沼津"]), "沼津", 10, 85, 100, MINT, 1, 24)
    put(a, 300, 810, "東海道線", 84, MINT)
    return a


SEA, SAND, FOOT = 640, 235, 810  # 断面の海の高さ、砂の高まりの真ん中、山すその位置


def cross_section(u, storm=0.0):
    """南 (左) が海、右が山の断面。砂の高まり、軟らかい地盤、山すその順に並ぶ。"""
    a = blank()
    x = np.linspace(0, 1080, 200)
    waves(a, SEA + 40, u, WATER, 14 + 22 * storm)
    y = SEA + 60 - 110 * np.exp(-(((x - SAND) / 75) ** 2)) + 210 * seg_(x, 200, 90)
    hill = 640 - 330 * np.clip((x - 700) / 380, 0, 1) ** 1.15
    poly(a, np.vstack([np.stack([x, np.minimum(y, 1080)], 1)[x > 90], [(1080, 1080), (90, 1080)]]), GREY)
    poly(a, np.vstack([[(310, 640), (740, 640)], [(700, 800), (620, 930), (480, 960), (370, 860)]]), BROWN)
    poly(a, np.vstack([np.stack([x, hill], 1)[x >= 690], [(1080, 1080), (600, 1080), (690, 800)]]), GREEN)
    return a


def seg_(x, x0, x1):
    """x0 で 0、x1 で 1 になる坂 (海の底へ下がる形)。"""
    return np.clip((x - x0) / (x1 - x0), 0, 1)


def side_train(a, x, y, s=1.0, color=CORAL):
    """こちらへ向かって来る電車の正面。y は足もと。"""
    box(a, x - 38 * s, y - 84 * s, x + 38 * s, y - 8 * s, color)
    box(a, x - 26 * s, y - 70 * s, x + 26 * s, y - 40 * s, BG)
    box(a, x - 46 * s, y - 8 * s, x + 46 * s, y, WHITE)


def numazu_section(u, j):
    storm = 1.0 if j == 3 else 0.0
    a = cross_section(u, storm)
    yf = 640 - 330 * ((FOOT - 700) / 380) ** 1.15
    if j == 2:
        put(a, 525, 790, "軟らかい", 84, WHITE)
        put(a, 525, 880, "地盤", 84, WHITE)
        for x, y, w, t, dx in ((SAND, 585, "砂の上", 0.15, 0), (FOOT, yf, "山すそ", 0.45, 0)):
            k = seg(u, t, t + 0.12)
            if k > 0:
                side_train(a, x, y, 1.25 * k, CORAL)
                pulse(a, (x, y - 55), u, WHITE, 90)
                put(a, x + dx, y - 215, w, 120, WHITE, k)
        top(a, "通せるのは2か所", 150, WHITE, seg(u, 0.4, 0.55))
    else:
        for i in range(22):  # 吹きつける波しぶき
            t = (u * 5 + i * 0.381) % 1
            dot(a, 40 + 330 * t, 640 - (130 + 9 * i) * 4 * t * (1 - t) * 0.6 - 60 * t, 14 * (1 - 0.6 * t), ICE, 0)
        for i in range(4):  # 風
            x = 40 + 620 * ((u * 3 + i * 0.27) % 1)
            line(a, [(x, 300 + 45 * i), (x + 130, 300 + 45 * i)], GREY, 10, halo=False)
        cross(a, SAND, 535, 85, CORAL, seg(u, 0.3, 0.42), 28)
        put(a, 60, 880, "波風と塩", 120, WHITE, seg(u, 0.1, 0.25), "l")
        k = seg(u, 0.55, 0.7)
        if k > 0:
            side_train(a, FOOT, yf, 1.35 * k, CORAL)
            pulse(a, (FOOT, yf - 58), u, WHITE, 95)
        top(a, "山すそを選んだ", 160, CORAL, seg(u, 0.6, 0.72))
    note(a, "模式図。左が海、右が山", 60, 1046)
    return a


def valley(u):
    """山すその谷。軟らかい土が深くたまった所を橋で渡る。"""
    a = blank()
    box(a, 0, 470, 1080, 1080, GREEN)
    x = np.linspace(210, 770, 80)
    depth = 470 + 480 * np.sin(np.pi * (x - 210) / 560) ** 0.8
    poly(a, np.vstack([np.stack([x, depth], 1), [(770, 470), (210, 470)]]), BROWN)
    k = seg(u, 0.1, 0.5)
    for x0 in (330, 650):  # 橋の足
        d = 470 + 480 * math.sin(math.pi * (x0 - 210) / 560) ** 0.8
        box(a, x0 - 17, 400, x0 + 17, 400 + (d - 400) * k, HIGH)
    box(a, 0, 380, 1080, 408, HIGH)
    coach(a, (-60 + 1200 * u, 392), (-50 + 1200 * u, 392), 1.0, CORAL)
    arrow(a, (490, 500), (490, 500 + 430 * max(k, 0.12)), WHITE, 16)
    put(a, 700, 700, f"{max(1, round(50 * k))}m", 118, WHITE, 1, "l")
    top(a, "深さ50m", 190, CORAL, seg(u, 0.4, 0.52))
    note(a, SKETCH, 60, 1046)
    return a


def numazu(j, u):
    if j < 2:
        return numazu_map(u, j)
    if j < 4:
        return numazu_section(u, j)
    if j == 4:
        return valley(u)
    a = blank()  # 見た人への問い。海ぞいの線と、山すその線
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
    for x0, h in ((130, 170), (380, 230), (650, 200), (930, 240)):
        mountain(a, x0, 470, 380, h, GREEN)
    waves(a, 900, u, WATER, 14)
    t = np.linspace(0, 1, 80)
    up_ = np.stack([1080 * t, 540 + 25 * np.sin(6 * t)], 1)
    low = np.stack([1080 * t, 820 + 25 * np.sin(5 * t + 1)], 1)
    for p, c, f in ((up_, CORAL, u), (low, MINT, 1 - u)):
        line(a, p, c, 20)
        g, g2 = along(p, f)
        coach(a, g, g2 if c == CORAL else g + (g - g2), 0.9, WHITE)
    put(a, 300, 640, "山すそ", 130, CORAL)
    put(a, 300, 980, "海ぞい", 130, MINT)
    ask(a, 800, 655, 150, WHITE, 1, u)
    top(a, "どちらを通る？", 160)
    note(a, SKETCH, 930, 1046, "r")
    return a


# ---- 浜名湖
def hamana_map(u, j):
    new, old = rail("st-hamana-new"), rail("st-hamana-old")
    st = stations("st-hamana-old")
    near = j == 2
    box_ = (137.5965, 34.6846, 137.6110, 34.6952) if near else (137.485, 34.645, 137.680, 34.808)
    cam = drift(fit(*box_, (40, 270, 930, 990)), u, 0.05)
    a = ground("st-hamana", cam)
    water(a, cam)
    n, o = xy(cam, new), xy(cam, old)
    if near:
        line(a, o, MINT, 15, halo=False)
        line(a, n, CORAL, 15, halo=False)
        n = n[(n[:, 0] > -60) & (n[:, 0] < 1140)]
        run(a, n[::-1], (u * 1.4) % 1, WHITE)
        s = xy(cam, st["弁天島"])
        pin(a, s, "弁天島駅", -40, 80, 105, WHITE, 1, 20)
        put(a, 940, 575, "新幹線", 115, CORAL, seg(u, 0.1, 0.22), "r")
        put(a, 40, 900, "東海道線", 105, MINT, seg(u, 0.2, 0.32), "l")
        put(a, 640, 400, "浜名湖", 100, ICE)
        top(a, "すぐ山側", 185, CORAL, seg(u, 0.4, 0.52))
        note(a, "線は地図からの概算。島は省略", 60, 1046)
        return a
    line(a, o, MINT, 14)
    line(a, n, CORAL, 28)
    coach(a, *along(n, 0.12 + 0.6 * u), 0.8, WHITE)
    pulse(a, xy(cam, (137.598, 34.691)), u, WHITE, 90)
    put(a, *xy(cam, (137.575, 34.742)), "浜名湖", 130, WHITE)
    top(a, "なぜ南の端？", 175)
    return a


def rafts(a, x, y, n=4, c=BROWN, u=0.0, s=1.0):
    """養殖の棚 (並んだ杭と横木)。"""
    y = y + 4 * math.sin(u * 20 + x)
    for i in range(n):
        line(a, [(x + 44 * i * s, y - 34 * s), (x + 44 * i * s, y + 34 * s)], c, 11, halo=False)
    for d in (-16, 16):
        line(a, [(x - 16 * s, y + d * s), (x + (44 * n - 28) * s, y + d * s)], c, 9, halo=False)


TOP_L, LOW_L = 520, 850  # 模式図の、1 km 北の線と、東海道線のすぐ北の線 (画面の y)


def plan(u, dy=0.0):
    """上から見た湖の模式図。左右が岸、下が海の側。"""
    a = blank()
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.3))
    y = np.linspace(230, 1080, 60)
    left = 150 + 45 * np.sin(y / 90) + 130 * np.clip((y - 780) / 260, 0, 1)
    right = 930 + 35 * np.sin(y / 110 + 1) - 130 * np.clip((y - 780) / 260, 0, 1)
    poly(a, np.vstack([np.stack([left, y], 1), np.stack([right, y], 1)[::-1]]), WATER)
    for i in range(7):  # 水面のきらめき
        x0, y0 = 300 + (i * 173) % 480, 300 + (i * 97) % 640
        d = 26 * math.sin(u * 9 + i)
        line(a, [(x0 + d, y0), (x0 + d + 60, y0)], mix(WATER, WHITE, 0.75), 5, halo=False)
    return a


def hamanako(j, u):
    if j in (0, 2):
        return hamana_map(u, j)
    if j == 1:
        a = blank()
        waves(a, 640, u, WATER, 12)
        for x0, y0 in ((90, 760), (330, 830), (140, 920)):
            rafts(a, x0, y0, 4, BROWN, u)
        ship(a, 250 + 40 * math.sin(u * 5), 640, 1.15, WHITE, MINT)
        box(a, 690, 560, 1080, 1080, GREY)  # 岸壁とクレーン
        k = seg(u, 0.35, 0.6)
        box(a, 830, 560 - 230 * k, 856, 562, HIGH)
        if k > 0:
            line(a, [(700, 560 - 225 * k), (930, 560 - 225 * k)], HIGH, 18, halo=False)
            line(a, [(735, 560 - 225 * k), (735, 560 - 110 * k)], HIGH, 7, halo=False)
        put(a, 250, 390, "漁業", 150, MINT, seg(u, 0.12, 0.25))
        put(a, 815, 690, "港の", 120, WHITE, seg(u, 0.4, 0.55))
        put(a, 815, 820, "計画", 120, WHITE, seg(u, 0.4, 0.55))
        top(a, "ぶつかるのを避けた", 140, CORAL, seg(u, 0.55, 0.7))
        note(a, SKETCH, 60, 1046)
        return a
    if j == 3:
        a = plan(u)
        line(a, [(0, LOW_L), (1080, LOW_L)], MINT, 20)
        q = seg(u, 0.05, 0.5)
        line(a, [(0, TOP_L), (1080, TOP_L)], WHITE, 34, 0.05 + 0.95 * q, DASH, False)
        if q >= 1:
            coach(a, *along(np.array([(0, TOP_L), (1080, TOP_L)], float), (u - 0.5) / 0.5), 1.0, WHITE)
        arrow(a, (290, LOW_L - 25), (290, TOP_L + 30), WHITE, 16, seg(u, 0.35, 0.55))
        put(a, 660, 690, "1km北", 170, WHITE, seg(u, 0.4, 0.52))
        put(a, 490, LOW_L + 75, "東海道線", 90, MINT)
        put(a, 490, TOP_L - 130, "最初の計画", 110, WHITE, seg(u, 0.1, 0.22))
        top(a, "湖をまたぐ橋", 165)
        note(a, "模式図。計画の線の位置は目安", 60, 1046)
        return a
    if j == 4:
        a = plan(u)
        line(a, [(0, 600), (1080, 600)], GREY, 24, 1, DASH, False)
        for i, (w, x0) in enumerate((("カキ", 220), ("ノリ", 490), ("ウナギ", 770))):
            k = seg(u, 0.08 + 0.12 * i, 0.18 + 0.12 * i)
            if k > 0:
                rafts(a, x0 - 70, 475, 4, BROWN, u, k)
                put(a, x0, 370, w, 105, WHITE, k)
        n = int(24 * seg(u, 0.45, 0.85))  # 積み上がる補償のお金
        for i in range(n):
            x0, y0 = 240 + 125 * (i % 5), 915 - 40 * (i // 5)
            dot(a, x0, y0, 46, ICE, 5)
            put_yen(a, x0, y0)
        cross(a, 490, 600, 80, CORAL, seg(u, 0.75, 0.87), 28)
        top(a, "補償のお金が莫大", 145, CORAL, seg(u, 0.5, 0.62))
        note(a, "模式図。養殖の場所は目安", 60, 1046)
        return a
    a = plan(u)  # 見た人への問い。どこを渡るか
    k = min(int(u * 3), 2)
    for i, y in enumerate((380, 630, 880)):
        on = i == k
        line(a, [(0, y), (1080, y)], CORAL if on else GREY, 26 if on else 12, 1, None if on else DASH, False)
    coach(a, *along(np.array([(0, 380 + 250 * k), (1080, 380 + 250 * k)], float), u * 3 - k), 1.0, WHITE)
    ask(a, 490, 505 if k != 0 else 755, 200, WHITE, 1, u)
    top(a, "どこを渡る？", 175)
    note(a, SKETCH, 60, 1046)
    return a


def put_yen(a, x, y):
    """硬貨の真ん中の穴。"""
    dot(a, x, y, 14, WATER, 0)


# ---- 品川から多摩川
def shina_map(u, j):
    new, old = rail("st-shina-new"), rail("st-shina-old")
    i, k_ = (int(np.argmin(np.abs(p[:, 0] - 139.6700) + (p[:, 1] < 35.57))) for p in (new, old))
    cam = drift(fit(139.662, 35.574, 139.746, 35.634, (60, 280, 920, 980)), u, 0.04)
    a = ground("st-shina", cam)
    n, o = xy(cam, new), xy(cam, old)
    part, was = n[: i + 1], o[: k_ + 1]
    if j == 0:
        line(a, [part[0], part[-1]], WHITE, 12, 1, DASH, False)
        line(a, n, CORAL, 28)
        coach(a, *along(part, u), 0.8, WHITE)
        top(a, "なぜ曲がりくねる？", 145)
        note(a, "点線は両端を結ぶ直線", 60, 250)
    elif j == 1:
        line(a, o, MINT, 46)
        if u > 0.3:
            line(a, n, CORAL, 18, 0.03 + 0.97 * seg(u, 0.3, 0.75), None, False)
        if u > 0.75:
            run(a, part, (u - 0.75) / 0.25, WHITE)
        else:
            run(a, was, u / 0.75, WHITE)
        put(a, 60, 420, "貨物線", 130, MINT, seg(u, 0.05, 0.18), "l")
        put(a, 60, 560, "新幹線", 130, CORAL, seg(u, 0.35, 0.48), "l")
        top(a, "貨物線をなぞった", 150, WHITE, seg(u, 0.5, 0.64))
    else:
        line(a, o, MINT, 42)
        line(a, n, CORAL, 16, halo=False)
        run(a, part, (u * 1.6) % 1, WHITE)
        number(a, u, 50, "m以内", 470, 210, WHITE, start=0.1, end=0.45, x=330, unit_size=90)
        top(a, "どこも離れない", 160, CORAL, seg(u, 0.4, 0.55))
        note(a, "線の形から測った値", 60, 620)
    pin(a, n[0], "品川", 0, -80, 115, WHITE, 1, 26)
    pin(a, part[-1], "多摩川", 60, 85, 115, WHITE, 1, 26)
    return a


def freight(a, x, y, s=1.0):
    """貨物列車の正面 (箱のコンテナ)。y は足もと。"""
    box(a, x - 62 * s, y - 150 * s, x + 62 * s, y - 20 * s, MINT)
    for d in (-34, 0, 34):
        box(a, x + d * s - 5 * s, y - 138 * s, x + d * s + 5 * s, y - 32 * s, mix(MINT, BG, 0.6))
    box(a, x - 74 * s, y - 20 * s, x + 74 * s, y, HIGH)


def town_edge(a, x0, x1, y):
    """線路の用地の両わきの家並み。"""
    for x in (x0, x1):
        house(a, x, y, 1.15)


def shina_section(u, j):
    a = blank()
    y = 840
    box(a, 0, y, 1080, 1080, mix(GREEN, BG, 0.4))
    jig = 3 * math.sin(u * 50)
    if j == 2:
        box(a, 190, y - 6, 890, y + 22, GREY)  # もとの線路の用地
        k = seg(u, 0.12, 0.42)
        freight(a, 540 - 185 * k, y - 6 + jig / 2, 1.5)
        q = seg(u, 0.5, 0.68)
        if q > 0:
            side_train(a, 715, y - 6 + jig / 2, 2.5 * q, CORAL)
        arrow(a, (620, 480), (380, 480), MINT, 18, k)
        put(a, 355, 385, "貨物線", 105, MINT)
        put(a, 725, 565, "新幹線", 105, CORAL, seg(u, 0.6, 0.72))
        put(a, 540, y + 75, "貨物線の土地", 90, WHITE)
        top(a, "空いた所に新幹線", 150, CORAL, seg(u, 0.45, 0.6))
        town_edge(a, 90, 985, y)
    else:
        box(a, 370, y - 6, 710, y + 22, GREY)
        freight(a, 540, y - 6 + jig / 2, 1.5)
        k = seg(u, 0.1, 0.45)
        for x in (400, 680):  # 真上の高架
            box(a, x - 18, y - 6 - 330 * k, x + 18, y - 6, HIGH)
        if k > 0:
            box(a, 350, y - 346 * k, 730, y - 310 * k, HIGH)
        q = seg(u, 0.5, 0.65)
        if q > 0:
            side_train(a, 540, y - 346 + jig / 2, 2.1 * q, CORAL)
        for x in (90, 245, 835, 985):
            house(a, x, y, 1.05)
        put(a, 190, 390, "約2km", 120, WHITE, seg(u, 0.05, 0.18))
        put(a, 870, 440, "新幹線", 84, CORAL, seg(u, 0.6, 0.72))
        put(a, 540, y + 75, "貨物線", 90, MINT)
        top(a, "貨物線の真上", 165, CORAL, seg(u, 0.42, 0.55))
    note(a, "線路を正面から見た模式図", 60, 1046)
    return a


def shinagawa(j, u):
    if j in (0, 1, 4):
        return shina_map(u, j)
    if j in (2, 3):
        return shina_section(u, j)
    a = blank()  # 見た人への問い。古い線路に沿う道
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
    t = np.linspace(0, 1, 120)
    old = np.stack([1080 * t, 620 + 130 * np.sin(2 * np.pi * t)], 1)
    line(a, old, GREY, 40, halo=False)
    for f in np.linspace(0.02, 0.97, 30):  # 枕木
        g, g2 = along(old, f)
        d = (g2 - g) / np.hypot(*(g2 - g))
        nrm = np.array([-d[1], d[0]])
        line(a, [g - nrm * 34, g + nrm * 34], BROWN, 12, halo=False)
    road = old + (0, 120)
    line(a, road, HIGH, 60, halo=False)
    line(a, road, WHITE, 6, 1, DASH, False)
    g, _ = along(road, u)
    car(a, *(g + (0, 6)), 0.9)
    for x0, y0 in ((760, 420), (930, 440), (120, 1000), (290, 1020), (640, 960), (170, 430)):
        house(a, x0, y0, 0.8)
    ask(a, 460, 380, 220, WHITE, 1, u)
    top(a, "沿って曲がる道は？", 145)
    note(a, SKETCH, 930, 1046, "r")
    return a
