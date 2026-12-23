"""高松と松山、瀬戸大橋。根拠は projects/_ideas/takamatsu-matsuyama/research/findings.md。"""

from kit import *

GIKAI = "第87回帝国議会 貴族院の会議録（1945年6月9日）"
NEN = "愛媛県史の年表 ／ 香川県立図書館の年表"
ROUTE_C = f"道と船の網で計算：{OSM}"
S_25 = "2025年の人口　総務省統計局「令和7年国勢調査」人口等基本集計"

WORKS = {
    "takamatsu-high-court": dict(
        probe="H",
        title="四国で人口1位は松山市なのに、なぜ高等裁判所は高松市にある？",
        sub="四国 ｜ 高松市と松山市",
        head="なぜ高松に裁判所？",
        lines=[
            ("人口1位は松山市なのに、なぜ、四国の高等裁判所は高松にある？", "人口1位は松山市|なぜ裁判所は高松？", C_PREF),
            ("四国をまとめる国の役所に、裁判所の場所を、合わせたからです。", "四国のまとめ役に|場所を合わせた", GIKAI),
            ("ところが、まとめ役の役所は、はじめは松山にありました。", "まとめ役の役所は|はじめは松山", NEN),
            ("1945年の4月に、まとめ役は、高松へ移りました。", "1945年4月|松山から高松へ", NEN),
            ("5年前の人口は、4つの県庁の街で、大きな差が無かったのです。", "1940年の人口は|ほぼ横並び", "高松市、松山市、高知市、徳島県の統計"),
            ("では、四国の電波や通信の役所は、高松と松山、どちらにある？", "四国の通信の役所|どちらの街？", "総務省組織令"),
        ],
        basis=[
            "7 (2025 年 松山 497,067、高松 406,893)、1 (高松高等裁判所)",
            "5. 裁判所は「協議会のある場所に一致させる」(1945-06-09 の司法大臣の答弁)",
            "3. 四国のまとめ役は、最初は松山に置かれた (1943-07-01 四国地方行政協議会)",
            "4. 1945 年 4 月 21 日、まとめ役が高松へ移った (3 つの資料で日付が一致)",
            "7 (1940 年 徳島 119,581、松山 117,534、高松 111,207、高知 106,644)。population.csv で一致",
            "1 と 6 (四国総合通信局は松山。概要欄で答える)",
        ],
        note="裁判所の答弁は、親の点検で会議録を開き直せていない。公開の前に会議録の原文を見る。",
        description=f"""2025年の国勢調査で、四国でいちばん人の多い市は松山市の49万7067人、2番目は高松市の40万6893人です。高等裁判所は高松市にあります。

戦争中の1943年、四国の4つの県をまとめる「四国地方行政協議会」は、はじめ松山に置かれ、1945年4月21日に高松へ移りました。同じ年の6月、当時の司法大臣は帝国議会で、控訴院（いまの高等裁判所にあたる裁判所）の場所を、協議会のある場所に合わせると答えています。協議会が高松へ移った理由は、この動画では扱っていません。

1940年の人口は、徳島市11万9581人、松山市11万7534人、高松市11万1207人、高知市10万6644人でした。総務省の四国総合通信局は、松山市にあります。

出典・素材
裁判所の場所　帝国議会会議録検索システム、第87回帝国議会 貴族院 裁判所構成法戦時特例中改正法律案特別委員会 第1号 https://teikokugikai-i.ndl.go.jp/
協議会の移転　香川県立図書館の年表 https://www.library.pref.kagawa.lg.jp/know/local/local_2033-21 、愛媛県史の年表
1940年の人口　高松市統計年報、松山市統計書、高知市「国勢調査の概要」、徳島県の国勢調査の表
{S_25}
{S_PREF}""",
    ),
    "if-no-seto-bridge": dict(
        probe="G",
        title="もしも瀬戸大橋が無かったら、高松から岡山まで車で何時間？",
        sub="香川県と岡山県 ｜ 瀬戸内海",
        head="橋が無いと何時間？",
        lines=[
            ("もしも、瀬戸大橋が無かったら、高松から岡山まで、車で何時間？", "瀬戸大橋が無いと|高松から何時間？", C_PREF),
            ("計算では、3時間16分。橋があれば、1時間9分です。", "橋なし3時間16分|橋あり1時間9分", ROUTE_C),
            ("高松と岡山は、まっすぐ測ると、37キロしか離れていません。", "まっすぐなら|37キロ", C_PREF),
            ("昔の連絡船は、2じかん近く。橋の列車は、1時間弱です。", "連絡船は2時間近く|列車は1時間弱", "昭和63年度 運輸白書"),
            ("橋が開いて半年、列車の客は、前の年の船の3.1倍でした。", "列車に乗った人は|前の年の船の3.1倍", "昭和63年度 運輸白書"),
            ("では、松山から広島は、橋が無いと、時間が変わるでしょうか？", "松山から広島は|橋が無いと変わる？", ROUTE_C),
        ],
        basis=[
            "9. 橋がないと、高松の近さはどれだけ減る？",
            "9 (橋があると 1 時間 9 分、橋を消すと 3 時間 16 分)",
            "9 (直線 高松から岡山 37 km)",
            "9 (連絡船で 2 時間近く、直通列車で 1 時間弱。昭和 63 年度運輸白書)",
            "9 (開通から 9 月まで 594 万人、前の年の宇高連絡船 194 万人の 3.1 倍)",
            "9 (松山から広島は橋を消しても 2 時間 47 分で同じ。概要欄で答える)",
        ],
        note="",
        description=f"""いまの道路と車を載せる船の航路から、本州と四国をつなぐ3つの橋のルートだけを消して、高松から岡山まで車で行く時間を計算しました。橋があると1時間9分、無いと3時間16分です。道の速さは仮の値で、昔の再現ではありません。いまは高松と宇野の間に車を載せる船が無いので、橋が無いときの時間は、昔より長めに出ます。

昭和63年度の運輸白書によると、岡山と高松の間は、連絡船で2時間近く、瀬戸大橋の直通列車で1時間弱でした。1988年4月の開通から9月までの鉄道の利用は594万人で、前の年の連絡船の3.1倍です。

松山から広島は、どちらの計算でも船で渡るので、2時間47分のまま変わりません。

出典・素材
道と航路　{S_OSM}
昭和63年度 運輸白書 https://www.mlit.go.jp/hakusyo/transport/shouwa63/ind000202/003.html
{S_PREF}""",
    ),
}

TAKA, MATSU, KOCHI, TOKU = (134.0466, 34.3428), (132.7657, 33.8392), (133.5311, 33.5589), (134.5548, 34.0703)
OKA, HIRO = (133.9177, 34.6555), (132.4553, 34.3853)
SHIKOKU = fit(132.0, 32.68, 134.85, 34.6, (20, 320, 960, 1060))
SETO = fit(133.55, 34.22, 134.45, 34.78, (20, 120, 960, 1010))
BRIDGE = [(133.8105, 34.4640), (133.8110, 34.4250), (133.8180, 34.3850), (133.8230, 34.3560)]


def court(a, x, y, s=1.0, color=WHITE):
    """てんびんを載せた裁判所。"""
    line(a, [(x, y - 330 * s), (x, y - 215 * s)], color, max(int(12 * s), 4))
    line(a, [(x - 75 * s, y - 315 * s), (x + 75 * s, y - 315 * s)], color, max(int(12 * s), 4))
    for d in (-75, 75):
        poly(a, [(x + (d - 38) * s, y - 262 * s), (x + (d + 38) * s, y - 262 * s), (x + (d + 20) * s, y - 238 * s), (x + (d - 20) * s, y - 238 * s)], color)
        line(a, [(x + d * s, y - 315 * s), (x + d * s, y - 262 * s)], color, max(int(5 * s), 2), halo=False)
    poly(a, [(x - 160 * s, y - 150 * s), (x + 160 * s, y - 150 * s), (x, y - 225 * s)], color)
    for i in range(5):
        box(a, x + (-135 + 60 * i) * s, y - 142 * s, x + (-105 + 60 * i) * s, y - 22 * s, color)
    box(a, x - 165 * s, y - 24 * s, x + 165 * s, y, color)


def flagpole(a, x, y, s, u, color=CORAL):
    """まとめ役の旗。"""
    line(a, [(x, y), (x, y - 230 * s)], WHITE, max(int(12 * s), 5))
    w = 8 * math.sin(u * 22)
    poly(a, [(x + 5, y - 228 * s), (x + 175 * s, y - 218 * s + w), (x + 175 * s, y - 118 * s + w), (x + 5, y - 122 * s)], color)


def takamatsu_high_court(j, u):
    if j == 0:
        cam = drift(SHIKOKU, u, 0.05)
        a = land(cam)
        city(a, cam, "愛媛県", "松山市", MINT)
        city(a, cam, "香川県", "高松市", CORAL)
        m, t = xy(cam, MATSU), xy(cam, TAKA)
        court(a, t[0] - 10, t[1] - 5, 0.7)
        put(a, t[0] - 40, t[1] + 85, "高松", 130, WHITE)
        put(a, m[0] + 90, m[1] + 100, "松山", 130, WHITE)
        put(a, m[0] + 60, m[1] - 90, "1位", 130, MINT, seg(u, 0.03, 0.15))
        put(a, 60, 90, "四国の裁判所", 116, WHITE, 1, "l")
        ask(a, 860, 830, 300, WHITE, seg(u, 0.35, 0.5), u)
        return a
    if j in (2, 3):
        cam = drift(SHIKOKU, u, 0.05)
        a = land(cam)
        m, t = xy(cam, MATSU), xy(cam, TAKA)
        for p in ("徳島県", "香川県", "愛媛県", "高知県"):
            pref(a, cam, p, GREEN, seg(u, 0.05, 0.3) if j == 2 else 1)
        q = 0 if j == 2 else seg(u, 0.15, 0.5)
        p = m + (t - m) * q
        if j == 3:
            line(a, [m, t], WHITE, 10, 1, DASH)
        dot(a, *m, 20, WHITE)
        dot(a, *t, 20, WHITE)
        flagpole(a, p[0], p[1] - 10 - 110 * math.sin(math.pi * q), 1.0, u)
        put(a, m[0] + 90, m[1] + 100, "松山", 130, WHITE)
        put(a, t[0] - 40, t[1] + 95, "高松", 130, WHITE)
        put(a, 490, 110, "はじめは松山" if j == 2 else "1945年4月", 130, WHITE)
        return a
    a = blank()
    if j == 1:
        put(a, 490, 120, "同じ街に置く", 150, WHITE)
        line(a, [(30, 900), (950, 900)], GREY, 10, halo=False)
        flagpole(a, 640, 895, 2.0, u)
        q = seg(u, 0.1, 0.5)
        court(a, -200 + 540 * q, 895, 1.35, MINT)
        put(a, 330, 985, "裁判所", 104, MINT, seg(u, 0.35, 0.5))
        put(a, 760, 985, "まとめ役", 104, CORAL)
    elif j == 4:
        put(a, 490, 110, "1940年の人口", 130, WHITE)
        rows = [("徳島", 119581, "12.0万", GREY), ("松山", 117534, "11.8万", MINT), ("高松", 111207, "11.1万", CORAL), ("高知", 106644, "10.7万", GREY)]
        vbars(a, u, rows, top=420, size=58, word=92, width=170, end=0.45)
        x = 60 + 840 * ((u * 1.5) % 1)
        if u > 0.45:
            line(a, [(60, 540), (900, 540)], WHITE, 6, 1, DASH, halo=False)
            dot(a, x, 540, 16, WHITE)
    else:
        for i in range(3):  # 電波の塔
            f = (u * 2 + i / 3) % 1
            ring(a, 490, 330, 60 + 330 * f, mix(ICE, BG, f), 12)
        line(a, [(400, 720), (490, 330), (580, 720)], WHITE, 16)
        for i in range(4):
            y, w = 420 + 85 * i, 24 + 20 * i
            line(a, [(490 - w, y), (490 + w, y)], WHITE, 10, halo=False)
        dot(a, 490, 330, 26, ICE)
        on = int(u * 7) % 2
        for i, n in enumerate(("高松", "松山")):
            x = 250 + 480 * i
            box(a, x - 200, 780, x + 200, 1000, mix(MINT, BG, 0.35) if on == i else LAND)
            put(a, x, 890, n, 150, WHITE)
        ask(a, 830, 500, 330, WHITE, 1, u)
    return a


def clock(a, x, y, r_, minutes, color):
    """進んだ分だけ塗られていく時計。"""
    dot(a, x, y, r_, LAND, 0)
    for k in range(4):
        m = min(60, max(0, minutes - 60 * k))
        if m > 0:
            t = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi * m / 60, 80)
            c = mix(color, BG, 0.45 - 0.15 * k)
            poly(a, np.vstack([[(x, y)], np.stack([x + r_ * np.cos(t), y + r_ * np.sin(t)], 1)]), c)
    ring(a, x, y, r_, WHITE, 10)
    t = -math.pi / 2 + 2 * math.pi * (minutes % 60) / 60
    line(a, [(x, y), (x + r_ * 0.82 * math.cos(t), y + r_ * 0.82 * math.sin(t))], WHITE, 12)
    t = -math.pi / 2 + 2 * math.pi * minutes / 720
    line(a, [(x, y), (x + r_ * 0.5 * math.cos(t), y + r_ * 0.5 * math.sin(t))], WHITE, 16)


def if_no_seto_bridge(j, u):
    if j in (0, 2):
        cam = drift(SETO, u, 0.05)
        a = land(cam, {"香川県": GREEN, "岡山県": GREEN})
        t, o, b = xy(cam, TAKA), xy(cam, OKA), xy(cam, BRIDGE)
        if j == 0:
            q = seg(u, 0.3, 0.55)
            line(a, b, WHITE, 20)
            if q > 0:
                line(a, b, CORAL, 20, 1, DASH)
                m = b.mean(0)
                cross(a, *m, 75, CORAL, q)
            put(a, 40, b[0][1] - 85, "瀬戸大橋", 100, WHITE, 1, "l")
            put(a, 60, 120, "橋が無いと？", 140, WHITE, 1, "l")
        else:
            line(a, [t, o], WHITE, 16, max(seg(u, 0.05, 0.4), 0.01))
            if u > 0.4:
                run(a, np.array([t, o]), (u * 1.8) % 1, MINT)
            put(a, 60, 120, "まっすぐ", 130, WHITE, 1, "l")
            put(a, 60, 985, "37キロ", 160, MINT, seg(u, 0.25, 0.4), "l")
        pin(a, t, "高松", 45, 45, 130)
        pin(a, o, "岡山", 45, -30, 130)
        return a
    a = blank()
    if j == 1:
        q = seg(u, 0.05, 0.48)
        for i, (n, m, c, s) in enumerate((("橋なし", 196, CORAL, "3時間16分"), ("橋あり", 69, MINT, "1時間9分"))):
            y = 290 + 480 * i
            clock(a, 235, y, 175, m * max(q, 0.01), c)
            put(a, 450, y - 95, n, 116, WHITE, 1, "l")
            put(a, 450, y + 65, s, 106, c, seg(u, 0.38, 0.5), "l")
        for i in range(3):
            x = (-120 + 420 * i + 900 * u) % 1300 - 120
            car(a, x, 1040, 0.6, WHITE)
        note(a, "本州と四国の3ルートの橋を消した", 60, 530)
    elif j == 3:
        waves(a, 480, u, bottom=560)
        x = 60 + 740 * seg(u, 0, 1.0)
        ship(a, x, 485 + 6 * math.sin(u * 20), 1.0)
        put(a, 60, 85, "連絡船", 112, WHITE, 1, "l")
        put(a, 930, 255, "2時間近く", 130, CORAL, seg(u, 0.08, 0.2), "r")
        y = 960
        for i in range(8):
            line(a, [(60 + 125 * i, y), (60 + 125 * i, 1080)], GREY, 14, halo=False)
        line(a, [(0, y), (1080, y)], GREY, 16, halo=False)
        f = min(1, 2 * max(u - 0.45, 0) / 1.0)
        for i in range(3):
            xx = 40 + 740 * f - 165 * i
            box(a, xx - 75, y - 80, xx + 80, y - 8, WHITE)
            box(a, xx - 75, y - 30, xx + 80, y - 18, MINT)
            for k in range(3):
                box(a, xx - 58 + 45 * k, y - 66, xx - 28 + 45 * k, y - 40, BG)
        put(a, 60, 630, "橋の列車", 112, WHITE, 1, "l")
        put(a, 930, 790, "1時間弱", 125, MINT, seg(u, 0.5, 0.62), "r")
    elif j == 4:
        put(a, 490, 110, "半年で乗った人", 120, WHITE)
        vbars(a, u, [("前年の船", 194, "194万", GREY), ("列車", 594, "594万", MINT)], top=400, width=290, size=150, word=112, end=0.45)
        put(a, 270, 340, "3.1倍", 170, MINT, seg(u, 0.42, 0.55))
        if u > 0.5:
            f = (u * 3) % 1
            y = 880 - 480 * f
            box(a, 570, y - 8, 860, y + 8, WHITE)
    else:
        cam = drift(fit(132.2, 33.7, 133.1, 34.5, (30, 60, 950, 1040)), u, 0.05)
        a = land(cam)
        m, h = xy(cam, MATSU), xy(cam, HIRO)
        p = np.array([m, (m + h) / 2 + [40, 0], h])
        line(a, p, WHITE, 10, 1, DASH)
        s = cut(p, 0, max(0.02, u))[-1]
        ship(a, s[0], s[1] + 20, 0.8)
        pin(a, m, "松山", 45, 45, 130)
        pin(a, h, "広島", 45, -45, 130)
        put(a, 40, 985, "変わる？", 130, WHITE, 1, "l")
    return a
