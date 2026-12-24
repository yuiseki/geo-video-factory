"""東京から宮崎と福岡への時間、もしも宮崎に新幹線が通ったら。根拠は projects/_ideas/farthest-capital-by-time/research/findings.md。"""

from kit import *

C_NOW = "2025〜2026年の時刻を調べた値"
C_LINE = f"新幹線の形：{OSM} ／ ほかの線は目安"
C_KEN = "宮崎県の調査報告書（2024年）"
S_KEN = "宮崎県「東九州新幹線等調査報告書」（2024年） https://www.pref.miyazaki.lg.jp/documents/93881/93881_20241204124252-1.pdf"
TOKYO, MIYA, FUKU, KAGO = (139.767, 35.681), (131.432, 31.916), (130.42, 33.59), (130.5416, 31.5838)
KOKURA, OITA, YATSU = (130.8828, 33.8868), (131.6067, 33.2331), (130.6345, 32.5169)

WORKS = {
    "miyazaki-fukuoka": dict(
        title="宮崎は東京から福岡とほぼ同じ距離なのに、なぜ鉄道で9時間近くかかる？",
        sub="東京から九州へ ｜ 新幹線と特急",
        head="なぜ9時間近く？",
        lines=[
            ("東京から福岡とほぼ同じ距離の宮崎は、鉄道でなぜ時間がかかる？", "福岡とほぼ同じ距離|なぜ宮崎は遠い？", C_PREF),
            ("新幹線が、宮崎を通らずに、鹿児島へ行ってしまうからです。", "新幹線は|宮崎を通らない", C_LINE),
            ("東京からの直線は、宮崎も福岡も、およそ880キロです。", "直線はどちらも|およそ880キロ", "直線の距離：自分で計算"),
            ("新幹線で行ける福岡は、5時間ほど。宮崎は、9時間ちかくです。", "福岡は5時間|宮崎は9時間近く", C_NOW),
            ("宮崎へは、鹿児島で乗り換えて、2時間ほど、引き返すのです。", "鹿児島で乗り換え|2時間引き返す", C_LINE),
            ("もしも、宮崎に新幹線が通ったら、何時間、縮むでしょうか？", "宮崎に新幹線なら|何時間縮む？", SKETCH),
        ],
        basis=["直線の距離と時間", "那覇を除いた順位 / いま", "直線の距離と時間 (878 km と 887 km)", "times.csv 2026 (福岡 300 分、宮崎 523 分)。if-all-planned-shinkansen の計算では宮崎 515 分。どちらも「9時間近く」",
               "いま (鹿児島中央 13:55 発、宮崎 16:04 着)", "同じ企画の miyazaki-shinkansen へつなぐ"],
        note="所要時間は2025年3月と2026年3月の時刻の値 (福岡は終電の値)。公開の前に、鉄道会社の時刻表で取り直す。",
        description=f"""東京駅からの直線の距離は、宮崎県庁が約878km、福岡県庁が約887kmで、ほとんど同じです。ところが鉄道の時間は、福岡が約5時間、宮崎は9時間近くです。宮崎へは、新幹線で鹿児島中央まで行き、特急で北へ引き返すのが早い道です。

宮崎は、東京を朝7時21分に出る2026年3月の乗り継ぎ（8時間43分）、福岡は2025年3月の時刻の値です。便によって時間は変わります。特急の線は、駅を結んだ目安です。

出典・素材
時刻　特急きりしま https://jr-group.jp/kirishima-timetable 、東京からの所要時間 https://taabohsroom.com/tokyo_prefectural_capital_railroad
新幹線の線路の形　{S_OSM}
{S_PREF}""",
    ),
    "miyazaki-shinkansen": dict(
        title="もしも宮崎に新幹線が通ったら、小倉まで何分で着く？",
        sub="宮崎県の計算 ｜ 東九州の新幹線",
        head="小倉まで何分？",
        lines=[
            ("もしも、宮崎に新幹線が通ったら、小倉まで何分で着くでしょう？", "宮崎に新幹線なら|小倉まで何分？", C_PREF),
            ("大分を通る線なら、79分。宮崎県が出した計算です。", "大分を通る線なら|79分", f"{C_KEN} ／ 線は目安"),
            ("2018年には、平均で、299分かかっていました。", "2018年の平均は|299分", C_KEN),
            ("およそ5時間が、1時間あまり。3時間40分も、縮みます。", "3時間40分も|短くなる", C_KEN),
            ("熊本のほうから入る、別の道すじでは、103分になります。", "熊本から入る線は|103分", f"{C_KEN} ／ 線は目安"),
            ("もしも選べるなら、大分まわりと熊本まわり、どちらにしますか？", "大分と熊本|どちらを通す？", C_KEN),
        ],
        basis=["雑学 17 (S16)", "雑学 17 (79 分、日豊本線ルート)", "昔より遅くなった所 (299 分、2018 年の平均的な値)", "299 - 79 = 220 分",
               "雑学 17 (103 分、新八代ルート)", "問いかけ"],
        note="if-all-planned-shinkansen の Shorts と続けて出さない (答えの違う計算なので)。",
        description=f"""宮崎県は、東九州に新幹線ができた場合の時間を計算しています。宮崎から小倉までは、大分を通る「日豊本線ルート」で79分、熊本県の新八代から入る「新八代ルート」で103分です。調査がくらべた2018年の平均は299分でした。

県の計算の値で、建設が決まったわけではありません。地図の線は、駅のある街を結んだ目安で、計画の線の位置ではありません。

出典・素材
{S_KEN}
{S_PREF}""",
    ),
}

KYU = fit(129.3, 31.0, 132.2, 34.1, (90, 130, 900, 1010))


def curve(cam, *pts):
    """点をなめらかに結ぶ線 (画面の座標)。"""
    p = np.array(pts, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, 30)[:, None]
        a, b, c, d = p[i - 1 : i + 3]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return xy(cam, np.vstack(out))


@lru_cache(1)
def rail():
    return np.vstack([between("東海道", "東京", "新大阪"), between("山陽", "新大阪", "博多"), between("九州", "博多", "鹿児島中央")])


NIPPO = [KOKURA, (131.19, 33.61), OITA, (131.9, 32.96), (131.67, 32.58), (131.44, 32.1), MIYA]
YATSUSHIRO = [KOKURA, FUKU, (130.69, 32.79), YATSU, (130.76, 32.21), (131.0, 31.98), MIYA]


def miyazaki_fukuoka(j, u):
    wide = fit(129.2, 30.9, 140.6, 36.6, (40, 200, 940, 930))
    if j == 0:
        cam = drift(wide, u, 0.04)
        a = land(cam)
        for i, (n, p, c) in enumerate((("福岡", FUKU, ICE), ("宮崎", MIYA, CORAL))):
            line(a, xy(cam, arc(TOKYO, p)[0]), c, 12, seg(u, 0.0, 0.35), DASH)
        pin(a, xy(cam, FUKU), "福岡", 0, -80, 116, ICE)
        pin(a, xy(cam, MIYA), "宮崎", 60, 60, 116, CORAL)
        pin(a, xy(cam, TOKYO), "東京", -10, -80, 104)
        ask(a, 800, 800, 300, CORAL, seg(u, 0.3, 0.45), u)
        put(a, 490, 110, "距離はほぼ同じ", 108)
        return a
    if j in (1, 4):
        cam = drift(KYU, u, 0.05)
        a = land(cam, {"宮崎県": "#6d4a4c"})
        t = xy(cam, rail())
        t = t[(t[:, 0] > -300) & (t[:, 0] < 1500)]
        line(a, t, ICE, 18, seg(u, 0.0, 0.45) if j == 1 else 1)
        m, k = xy(cam, MIYA), xy(cam, KAGO)
        pin(a, m, "宮崎", 45, -60 if j == 4 else 0, 116, CORAL)
        pin(a, k, "鹿児島", -10, 85, 104)
        if j == 1:
            pin(a, xy(cam, FUKU), "福岡", -10, -80, 104)
            put(a, 930, 390, "新幹線", 116, ICE, 1, "r")
            if u > 0.45:
                run(a, t, (u - 0.45) / 0.55, WHITE, 0.06)
                pulse(a, m, u)
        else:
            w = curve(cam, KAGO, (130.77, 31.73), (131.06, 31.73), (131.3, 31.84), MIYA)
            q = seg(u, 0.1, 0.5)
            line(a, w, CORAL, 20, q)
            if u > 0.5:
                run(a, w, (u - 0.5) * 2)
            put(a, 930, 540, "＋2時間", 130, CORAL, seg(u, 0.25, 0.4), "r")
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.0, 0.45)
        for i, (n, c) in enumerate((("福岡", ICE), ("宮崎", CORAL))):
            y = 520 + 330 * i
            put(a, 60, y - 100, "東京", 92, WHITE, 1, "l")
            put(a, 930, y - 100, n, 120, c, 1, "r")
            line(a, [(80, y), (900, y)], EDGE, 10, halo=False)
            line(a, [(80, y), (80 + 820 * max(q, 0.01) * (0.99 if i else 1), y)], c, 22, halo=False)
            dot(a, 80, y, 22, WHITE)
            dot(a, 80 + 820 * ((u * 1.4) % 1), y, 20, WHITE)
        number(a, u, 880, "km", 190, 270, WHITE, pre="約")
        return a
    if j == 3:
        a = blank()
        for i, (n, h, t, c) in enumerate((("福岡", 5.0, "5時間", ICE), ("宮崎", 8.72, "9時間近く", CORAL))):
            y = 120 + 470 * i
            f = min(u / 0.5 * 8.72, h)
            put(a, 60, y, n, 120, WHITE, 1, "l")
            box(a, 60, y + 230, 60 + 860 * h / 9, y + 300, LAND)
            box(a, 60, y + 230, 60 + 860 * f / 9, y + 300, c)
            train(a, min(max(60 + 860 * f / 9 - 80, 170), 800), y + 228, 0, 0.72, c)
            put(a, 930, y, t, 124, c, seg(u, 0.5 * h / 8.72 - 0.05, 0.5 * h / 8.72 + 0.05), "r")
        x = 60 + 860 * u
        line(a, [(60, 1000), (930, 1000)], GREY, 8, halo=False)
        dot(a, x, 1000, 18, WHITE)
        return a
    a = blank()
    box(a, 0, 760, 1080, 1080, LAND)
    line(a, [(0, 770), (1080, 770)], GREY, 16, halo=False)
    train(a, 260 + 440 * u, 760, 0, 1.6, CORAL)
    put(a, 490, 910, "もしも宮崎に新幹線", 96)
    put(a, 340, 300, "何時間", 200, WHITE)
    ask(a, 850, 300, 260, CORAL, seg(u, 0.1, 0.25), u)
    return a


def miyazaki_shinkansen(j, u):
    cam = drift(KYU, u, 0.05)
    if j in (0, 1, 4):
        a = land(cam, {"宮崎県": "#6d4a4c"})
        m, k = xy(cam, MIYA), xy(cam, KOKURA)
        if j == 1:
            w = curve(cam, *NIPPO[::-1])
            line(a, w, MINT, 20, seg(u, 0.05, 0.45))
            pin(a, xy(cam, OITA), "大分", -60, 0, 104, WHITE, seg(u, 0.2, 0.35))
        elif j == 4:
            w = curve(cam, *YATSUSHIRO[::-1])
            line(a, curve(cam, *NIPPO), EDGE, 14)
            line(a, w, ICE, 20, seg(u, 0.05, 0.45))
            pin(a, xy(cam, (130.69, 32.79)), "熊本", -60, 0, 104, WHITE, seg(u, 0.2, 0.35))
        else:
            w = np.array([m, k])
            line(a, w, CORAL, 14, seg(u, 0.0, 0.4), DASH)
            ask(a, 490, 540, 400, WHITE, seg(u, 0.1, 0.25), u)
        if u > 0.45:
            run(a, w, (u - 0.45) / 0.55)
        pin(a, m, "宮崎", 45, 40, 112)
        pin(a, k, "小倉", 60, -30, 112)
        if j:
            put(a, 60, 960, "79分" if j == 1 else "103分", 190, MINT if j == 1 else ICE, seg(u, 0.35, 0.48), "l")
        return a
    a = blank()
    if j == 2:
        number(a, u, 299, "分", 300, 330, CORAL)
        put(a, 490, 90, "宮崎から小倉", 100)
        line(a, [(0, 770), (1080, 770)], GREY, 16, halo=False)
        train(a, 200 + 560 * u, 760, 0, 1.25, CORAL)
        put(a, 490, 900, "2018年の特急など", 96)
        return a
    if j == 3:
        q = seg(u, 0.25, 0.5)
        put(a, 60, 90, "2018年の平均", 92, WHITE, 1, "l")
        put(a, 930, 210, "299分", 150, CORAL, 1, "r")
        box(a, 60, 300, 930, 420, CORAL)
        put(a, 60, 540, "もしも新幹線なら", 92, WHITE, 1, "l")
        box(a, 60, 620, 60 + 870 * (1 - (1 - 79 / 299) * q), 740, MINT)
        put(a, 930, 680, "79分", 150, MINT, q, "r")
        put(a, 490, 920, "3時間40分短い", 128, WHITE, seg(u, 0.5, 0.62))
        dot(a, 60 + 870 * u, 1030, 14, GREY, 0)
        return a
    quiz(a, u, ("大分まわり", "熊本まわり"), 400, 300, 116, 640, "宮崎の新幹線")
    put(a, 60, 900, "79分か、103分か", 110, GREY, 1, "l")
    return a
