"""まだ全部つながらない国道。根拠は projects/_ideas/longest-unfinished-road/research/findings.md。"""

from kit import *

C_SAI = "国土交通省の再評価の資料 ／ 確かめた369件で比べた"
C_HIRO = "国土交通省・広島市の資料 ／ 模式図"
S_SAI = "年数と長さ　国土交通省 事業評価（再評価） https://www.mlit.go.jp/road/ir/ir-hyouka/r7sai.html\n対象の事業　国土交通省 令和8年度 予算の箇所表 https://www.mlit.go.jp/road/ir/ir-yosan/r8yhai.html"
HOW = "国が直接造る国道と高速道路のうち、令和8年度の予算が付き、国の資料で事業の始まりの年度を確かめられた369件で比べました。確かめられていない事業と、都道府県が造る国道は入っていません。"

WORKS = {
    "sixty-two-years": dict(
        title="まだ全部つながっていない国道、いちばん長いのは何年目？",
        sub="国が造る国道 ｜ 369件で比べた",
        head="つながるまで何年？",
        lines=[
            ("まだ全部つながっていない国道で、いちばん長いものは、何年目でしょうか？", "全部つながる前の道|いちばん長くて何年？", C_SAI),
            ("広島市の西広島バイパスで、2026年度に、62年目です。", "西広島バイパス|2026年度で62年目", "国土交通省の再評価の資料 ／ 国勢調査の境界データ"),
            ("全部で19キロほどの道の、17キロは、もう車が走っています。", "約19キロのうち|17キロは走れる", C_HIRO),
            ("残りは、街の真ん中の2.3キロ。土地は、全部そろっています。", "残りは2.3キロ|土地はそろった", C_HIRO),
            ("この2.3キロを高架にする計画は、30年ほどあとに決まったものです。", "高架の計画は|約30年あとに決定", "国土交通省・広島市の資料"),
            ("では、国が造っている途中の国道は、ふつう、何年目でしょうか？", "造っている国道は|ふつう何年目？", C_SAI),
        ],
        basis=["2. 答え", "2 (昭和 40 年度の事業化、2026 年度は 62 年目)", "2 (17.1 / 19.4 km)", "2、4 の 1 (2.3 km、用地 100%)",
               "2 の弱い所 (都市計画は平成 6 年度。1994 - 1965 = 29 年)", "3 (もう 1 本で答える)"],
        note="年度が替わると何年目かが1つ増える。西広島バイパスの工事の進みと、ほかの古い事業が見つかっていないかを、公開の前に確かめる。",
        description=f"""国が造る国道で、まだ車が走れない区間が残る事業のうち、確かめた範囲でいちばん長いのは、国道2号の西広島バイパスでした。1965年度に事業が始まり、2026年度は62年目です。計画の19.4kmのうち、17.1kmが開通しています。

62年間ずっと工事をしていたわけではありません。残る2.3kmは、いまの国道2号の上に造る高架の道で、都市計画に入ったのは1994年度です。いまの国道2号は、これまでどおり車が走れます。全部の区間を走れて、4車線にするなどの工事だけが残る国道は、別に数えました。

{HOW}

出典・素材
{S_SAI}
西広島バイパス　国土交通省 広島国道事務所 https://www.cgr.mlit.go.jp/hirokoku/west_enshinsite/
{S_PREF}""",
    ),
    "median-twenty": dict(
        title="国が造っている途中の国道は、ふつう何年目？",
        sub="国が造る国道 ｜ 369件",
        head="ふつう何年目？",
        lines=[
            ("国が造っている途中の国道は、ふつう、何年目でしょうか？", "造っている国道は|ふつう何年目？", C_SAI),
            ("369件の真ん中は、2026年度で、20年目でした。", "2026年度の真ん中|20年目", C_SAI),
            ("始まってから50年を過ぎた国道も、42件あります。", "50年を過ぎた道が|42件", C_SAI),
            ("その42件のうち26件は、もう全部の区間を、車が走れます。", "42件のうち26件は|全部走れる", C_SAI),
            ("道を広げる工事や、立体の交差点を造る工事が、続いているのです。", "車線を増やす工事や|立体交差が残る", "国土交通省の再評価の資料 ／ 模式図"),
            ("あなたの街のバイパスは、いつ始まった道か、知っていますか？", "あなたの街の道は|いつ始まった？", "模式図"),
        ],
        basis=["3. 年数の分布", "3 (中央値 20 年目。ledger.csv で数え直した)", "3 (51 年目以上 42 件)", "3 (51 年目以上のうち組 B が 26 件)",
               "0 (組 B は 4 車線化などが残る事業)、4 の岐大バイパスと trivia 3 章 (立体化が残る)", "見た人への問い"],
        note="年度が替わると何年目かが1つ増える。",
        description=f"""国が造っている途中の国道369件を、事業が始まった年度の順に並べると、真ん中は2026年度で20年目でした。50年を過ぎた事業は42件で、そのうち26件は、計画の全部の区間を車が走れます。4車線にする工事や、立体の交差点を造る工事などが残っています。

いちばん長いのは、岐阜県の国道21号の岐大バイパスで67年目です。全線を車が走れて、立体化の工事が残っています。完成までの年数ではなく、2026年度が何年目に当たるかを数えた値です。年度を確かめられていない事業には新しいものが多いとみられ、真ん中の値は、実際より長めに出ているかもしれません。

{HOW}

出典・素材
{S_SAI}""",
    ),
    "tunnel-waiting": dict(
        title="長野県に完成したトンネルは、なぜ車が通れない？",
        sub="長野県千曲市 ｜ 国道18号",
        head="なぜ通れない？",
        lines=[
            ("長野県に、できたのに車が通れないトンネルがあるのは、なぜでしょうか？", "できたトンネルを|なぜ車が通れない？", "国勢調査の境界データ ／ 模式図"),
            ("トンネルの前と後ろの道が、まだ工事中だからです。", "前後の道が|まだ工事中", "国土交通省 関東地方整備局の資料 ／ 模式図"),
            ("道を造る場所から、昔の人の暮らしの跡が、たくさん見つかりました。", "工事の場所から|昔の暮らしの跡", "国土交通省 関東地方整備局の資料 ／ 模式図"),
            ("掘って調べて、記録に残す。その調査に、時間がかかります。", "掘って調べて|記録に残す時間", "国土交通省 関東地方整備局の資料 ／ 模式図"),
            ("愛媛県の国道では、大きな古墳を守るために、道の場所を変えました。", "愛媛県の国道は|古墳をよけた", "国土交通省 四国地方整備局の資料 ／ 模式図"),
            ("あなたの街の道が曲がっている所は、何をよけているのでしょうか？", "あなたの街の道は|何をよけている？", "模式図"),
        ],
        basis=["5. 出来ているのに使われていない物 (稲荷山トンネル)", "5 (前後の道が工事中)", "5 (「多くの遺構・遺物が出土したことにより調査に時間を要している」)", "5 (同じ文)",
               "4 の 8 (川之江三島バイパス、宇摩向山古墳を避けてルートを変更)", "見た人への問い"],
        note="稲荷山トンネルがまだ通れないことを、公開の直前に必ず確かめる。開通していたら出さない。",
        description=f"""長野県千曲市の国道18号バイパス（坂城更埴バイパスの延伸）の稲荷山トンネルは、長さ174mです。2018年11月に貫通し、2024年度に舗装まで終わりましたが、2026年の時点で確かめた国の資料では、前後の道が工事中です。国の資料は、埋蔵文化財の調査で多くの遺構や遺物が出て、調査に時間がかかっていると説明しています。開通の時期は公表されていません。

愛媛県の国道11号の川之江三島バイパスは、国の史跡の宇摩向山古墳を避けるために、2018年に道の場所を変えました。土の中の絵と、古墳の絵は模式図で、実際の形ではありません。

出典・素材
稲荷山トンネル　国土交通省 再評価 https://www.mlit.go.jp/road/ir/ir-hyouka/r6sai/2_r6_036.pdf
川之江三島バイパス　国土交通省 四国地方整備局 https://www.skr.mlit.go.jp/kokai/project_evaluation/r6/1st/pdf/04-1-1.pdf
{S_PREF}""",
    ),
}


@lru_cache(1)
def ages():
    return np.array(json.loads((HERE / "out/data/longest-unfinished-road-years.json").read_text()))


def digger(a, x, y, s=1.0, t=0.0, color=CORAL):
    """土を掘る機械。t で腕が動く。"""
    box(a, x - 90 * s, y - 34 * s, x + 70 * s, y, GREY)
    for d in (-72, 52):
        dot(a, x + d * s, y - 17 * s, 17 * s, GREY, 0)
    box(a, x - 80 * s, y - 100 * s, x + 50 * s, y - 40 * s, color)
    box(a, x - 5 * s, y - 165 * s, x + 50 * s, y - 95 * s, mix(color, WHITE, 0.45))
    k = 22 * math.sin(t)
    p = [(x + 45 * s, y - 90 * s), (x + 140 * s, y - (205 + k) * s), (x + 225 * s, y - (95 + 1.8 * k) * s)]
    line(a, p, color, int(20 * s))
    e = p[-1]
    poly(a, [(e[0] - 40 * s, e[1]), (e[0] + 22 * s, e[1] - 8 * s), (e[0] + 14 * s, e[1] + 48 * s), (e[0] - 28 * s, e[1] + 44 * s)], GREY)


def deck(a, x0, x1, y, color=GREY, legs=140, h=34, step=150):
    """高架の道。"""
    for x in np.arange(x0 + 40, x1 - 20, step):
        box(a, x - 16, y, x + 16, y + legs, mix(color, BG, 0.35))
    box(a, x0, y - h, x1, y, color)


def sixty_two_years(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 900, 1080, 1080, LAND)
        deck(a, 0, 330, 760)
        deck(a, 660, 1080, 760)
        car(a, 60 + 170 * seg(u, 0, 0.35), 732, 0.9)
        line(a, [(340, 743), (650, 743)], CORAL, 12, dash=DASH, halo=False)
        ask(a, 495, 480, 380, WHITE, 1, u)
        put(a, 490, 150, f"{int(1 + (u * 400) % 99):02d}年目？", 180, MINT)
        return a
    if j == 1:
        cam = drift(look("広島県", area=(60, 330, 940, 1000)), u, 0.05)
        a = land(cam, {"広島県": HIGH})
        city(a, cam, "広島県", "広島市", MINT, seg(u, 0.05, 0.25))
        p = xy(cam, (132.43, 34.385))
        dot(a, *p, 20, CORAL)
        pulse(a, p, u, CORAL, 50)
        put(a, p[0] + 90, p[1] + 40, "広島市", 110, WHITE, 1, "l")
        number(a, u, 62, "年目", 170, 260, MINT, end=0.4)
        return a
    if j == 2:
        a = blank()
        x = 60 + 870 * 17.1 / 19.4
        q = 60 + (x - 60) * seg(u, 0, 0.45)
        box(a, 60, 560, 930, 720, LAND)
        box(a, 60, 560, q, 720, MINT)
        line(a, [(60, 640), (930, 640)], WHITE, 8, dash=(44, 34), halo=False)
        for i in range(4):
            c = 150 + (i * 230 + u * 420) % (x - 240)
            if c < q - 60:
                car(a, c, 640, 0.8)
        put(a, 60, 430, "走れる", 110, MINT, 1, "l")
        number(a, u, 17, "km", 200, 280, MINT, pre="約", end=0.45)
        put(a, 930, 820, "残り", 120, CORAL, seg(u, 0.4, 0.55), "r")
        line(a, [(x, 545), (x, 735)], CORAL, 14)
        note(a, "全部で約19km")
        return a
    if j == 3:
        a = blank()
        for i in range(9):
            building(a, 60 + 120 * i, 860, 96, 200 + 60 * ((i * 5) % 6), mix(GREY, BG, 0.3))
        box(a, 0, 860, 1080, 1080, LAND)
        for i in range(4):
            car(a, (i * 300 + u * 420) % 1240 - 80, 950, 1.0, MINT)
        deck(a, 0, 210, 700, WHITE, 160)
        q = seg(u, 0.1, 0.5)
        line(a, [(215, 683), (215 + 700 * q, 683)], CORAL, 30, dash=(50, 26), halo=False)
        put(a, 560, 560, "2.3km", 200, CORAL, seg(u, 0.25, 0.4))
        put(a, 490, 110, "土地は100%", 140, MINT, seg(u, 0.45, 0.6))
        return a
    if j == 4:
        a = blank()
        years(a, u, [(1965, "1965", "事業の始まり"), (1994, "1994", "高架の計画"), (2026, "2026", "62年目")], y=540, end=0.55, size=130, word=80)
        x = 130 + 720 * 29 / 61
        line(a, [(130, 930), (130 + (x - 130) * seg(u, 0.45, 0.6), 930)], CORAL, 16)
        put(a, 300, 1000, "29年", 110, CORAL, seg(u, 0.5, 0.65))
        if u > 0.6:
            dot(a, 130 + 720 * (u - 0.6) / 0.4, 540, 16, WHITE)
        return a
    a = blank()
    quiz(a, u, ["10年目", "20年目", "30年目"], 280, 260, 150)
    return a


def median_twenty(j, u):
    g = ages()
    if j == 0:
        a = blank()
        box(a, 0, 850, 1080, 1080, LAND)
        x = 330 + 160 * u
        box(a, 0, 850, x, 900, GREY)
        line(a, [(0, 875), (x, 875)], WHITE, 8, dash=(44, 34), halo=False)
        digger(a, x + 150, 850, 1.6, u * 16)
        put(a, 440, 170, "ふつう何年？", 150, WHITE)
        ask(a, 220, 510, 330, MINT, 1, u)
        return a
    if j == 1:
        a = blank()
        n = np.array([((g > 10 * k) & (g <= 10 * k + 10)).sum() for k in range(7)])
        for k, v in enumerate(n):
            q = seg(u, 0.05 * k, 0.1 + 0.05 * k)
            x = 60 + 125 * k
            h = 480 * v / n.max() * q
            box(a, x, 900 - h, x + 108, 900, MINT if k == 1 else LAND)
        line(a, [(40, 900), (945, 900)], GREY, 7, halo=False)
        for k in (0, 2, 4, 6):
            put(a, 60 + 125 * k, 965, f"{10 * k}年" if k else "0", 84, WHITE)
        x = 60 + 125 * 1.95
        arrow(a, (x, 270), (x, 270 + 120 * seg(u, 0.35, 0.5) + 8 * math.sin(u * 20)), CORAL, 18)
        put(a, 580, 170, "真ん中は20年目", 125, MINT, seg(u, 0.35, 0.48))
        return a
    if j == 2:
        a = blank()
        c, s = 25, 35.5
        on = 42 * seg(u, 0.05, 0.45)
        for i in range(369):
            x, y = 65 + s * (i % c), 430 + s * (i // c)
            dot(a, x, y, 13, CORAL if i < on else LAND, 0)
        number(a, u, 42, "件", 200, 290, CORAL, end=0.45)
        put(a, 60, 1005, "50年を過ぎた国道", 100, WHITE, 1, "l")
        if on >= 42:
            i = int(u * 60) % 42
            ring(a, 65 + s * (i % c), 430 + s * (i // c), 17, WHITE, 5)
        return a
    if j == 3:
        a = blank()
        on = 26 * seg(u, 0.05, 0.45)
        for i in range(42):
            x, y = 125 + 122 * (i % 7), 410 + 108 * (i // 7)
            box(a, x - 54, y - 44, x + 54, y + 44, mix(MINT, BG, 0.45) if i < on else LAND)
            if i < on:
                car(a, x + 14 * math.sin(u * 14 + i), y + 34, 0.5)
        number(a, u, 26, "件", 180, 250, MINT, end=0.45)
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.05, 0.45)
        box(a, 0, 330, 1080, 460, LAND)
        box(a, 0, 480, 1080, 480 + 130 * q, mix(MINT, BG, 0.35))
        for y in (395, 545):
            if y < 480 + 130 * q:
                line(a, [(0, y), (1080, y)], WHITE, 7, dash=(50, 40), halo=False)
        for i in range(3):
            car(a, (i * 380 + u * 500) % 1200 - 60, 435, 0.9)
        if q >= 1:
            car(a, (900 - (u - 0.45) * 1400) % 1200 - 60, 590, 0.9, HIGH)
        put(a, 490, 170, "車線を増やす", 140, WHITE)
        put(a, 490, 720, "立体交差", 110, WHITE, seg(u, 0.4, 0.5))
        box(a, 0, 990, 1080, 1060, LAND)
        x = np.linspace(-0, 1080, 90)
        y = 990 - 150 * np.exp(-(((x - 540) / 250) ** 4))
        line(a, np.stack([x, y], 1), MINT, 34, seg(u, 0.45, 0.65))
        car(a, 100 + 880 * u, 1040, 0.7)
        return a
    a = blank()
    box(a, 120, 90, 860, 560, WATER)
    line(a, [(130, 100), (850, 100), (850, 550), (130, 550), (130, 100)], WHITE, 12, halo=False)
    put(a, 490, 220, "○○バイパス", 106, WHITE)
    put(a, 490, 420, f"{1960 + int(u * 180) % 65}年？", 170, MINT)
    for x in (260, 720):
        box(a, x - 18, 560, x + 18, 880, GREY)
    box(a, 0, 880, 1080, 1080, LAND)
    line(a, [(0, 980), (1080, 980)], WHITE, 8, dash=(60, 45), halo=False)
    car(a, 60 + 900 * u, 975, 1.4)
    return a


def hill(a, open_=True):
    """山を横に切った絵とトンネル。"""
    x = np.linspace(0, 1080, 150)
    y = 800 - 470 * np.exp(-(((x - 490) / 230) ** 2))
    poly(a, np.vstack([np.stack([x, y], 1), [(1080, 1080), (0, 1080)]]), GREEN)
    box(a, 0, 800, 1080, 1080, LAND)


def pots(a, k, u):
    """土の中の土器と柱の穴 (模式図)。"""
    for i, (x, y, s) in enumerate(((190, 800, 1.2), (430, 870, 0.9), (640, 790, 1.35), (860, 860, 1.0))):
        q = seg(k, 0.2 * i, 0.2 * i + 0.25)
        if q > 0:
            t = np.linspace(0, math.pi, 30)
            s *= q
            poly(a, np.vstack([np.stack([x + 75 * s * np.cos(t), y + 95 * s * np.sin(t)], 1), [(x - 48 * s, y - 30 * s), (x - 66 * s, y - 62 * s), (x + 66 * s, y - 62 * s), (x + 48 * s, y - 30 * s)]]), CORAL)
            for d in (-20, 14):
                line(a, [(x - 58 * s, y + d * s), (x + 58 * s, y + d * s)], mix(CORAL, WHITE, 0.6), max(2, int(8 * s)), halo=False)


def tunnel_waiting(j, u):
    if j == 0:
        cam = move(look("長野県", area=(60, 60, 940, 1020)), fit(137.6, 36.2, 138.7, 36.9, (40, 60, 940, 1010)), seg(u, 0, 1))
        a = land(cam, {"長野県": HIGH})
        city(a, cam, "長野県", "千曲市", MINT)
        x, y = 490, 800
        t = np.linspace(math.pi, 0, 40)
        for k, c in ((300, GREY), (225, "#050608")):
            poly(a, np.vstack([np.stack([x + k * np.cos(t), y - k * np.sin(t)], 1), [(x + k, y + 60), (x - k, y + 60)]]), c)
        q = seg(u, 0.15, 0.35)
        cross(a, x, y - 70, 110, CORAL, q)
        put(a, 490, 960, "長野県", 120, WHITE)
        return a
    if j == 1:
        a = blank()
        hill(a)
        line(a, [(300, 780), (690, 780)], "#050608", 90, halo=False)
        put(a, 490, 660, "完成", 130, MINT)
        for x, d in ((130, 1), (850, -1)):
            line(a, [(x - 130, 812), (x + 130, 812)], CORAL, 26, dash=(46, 26), halo=False)
        digger(a, 130, 800, 0.95, u * 15)
        digger(a, 800, 800, 0.95, u * 15 + 2)
        for x in (150, 830):
            put(a, x, 930, "工事中", 100, CORAL, seg(u, 0.1, 0.25))
        put(a, 490, 150, "174m", 200, WHITE, seg(u, 0.25, 0.4))
        return a
    if j == 2:
        a = blank()
        box(a, 0, 420, 1080, 1080, BROWN)
        box(a, 0, 420, 1080, 480, GREEN)
        k = seg(u, 0.05, 0.6)
        poly(a, [(60, 420), (1000, 420), (1000 - 60, 420 + 560 * k), (120, 420 + 560 * k)], mix(BROWN, BG, 0.45))
        pots(a, seg(u, 0.15, 0.75), u)
        digger(a, 230 + 380 * u, 420, 1.15, u * 18)
        put(a, 490, 110, "昔の暮らしの跡", 124, WHITE)
        note(a, SKETCH, 60, 1020)
        return a
    if j == 3:
        a = blank()
        box(a, 0, 560, 1080, 1080, BROWN)
        for i in range(4):
            line(a, [(270 * i, 560), (270 * i, 1080)], WHITE, 5, halo=False)
        line(a, [(0, 800), (1080, 800)], WHITE, 5, halo=False)
        pots(a, 1, u)
        for i, x in enumerate((250, 560)):
            b = 8 * math.sin(u * 22 + 2 * i)
            person(a, x, 690 + b, 1.3)
            line(a, [(x + 40, 610 + b), (x + 100, 680 - b)], GREY, 12)
        box(a, 640, 60, 940, 470, HIGH)
        for i in range(5):
            q = seg(u, 0.1 + 0.12 * i, 0.22 + 0.12 * i)
            line(a, [(680, 140 + 66 * i), (680 + 220 * max(q, 0.01), 140 + 66 * i)], "#2f8f78", 16, halo=False)
        put(a, 60, 170, "調べて", 140, WHITE, 1, "l")
        put(a, 60, 340, "記録する", 140, MINT, seg(u, 0.25, 0.4), "l")
        return a
    if j == 4:
        a = blank()
        box(a, 0, 0, 1080, 1080, mix(GREEN, BG, 0.55))
        for i in range(12):
            tree(a, 70 + (i * 233) % 960, 230 + (i * 389) % 800, 0.6)
        box(a, 300, 370, 680, 690, GREEN)
        box(a, 350, 415, 630, 645, mix(GREEN, WHITE, 0.25))
        x = np.linspace(-10, 1090, 120)
        q = seg(u, 0.1, 0.5)
        y = 530 + 330 * q * np.exp(-(((x - 490) / 260) ** 4))
        line(a, np.stack([x, y], 1), GREY, 84)
        line(a, np.stack([x, y], 1), WHITE, 7, dash=(44, 34), halo=False)
        f = (u * 1.2) % 1
        car(a, 1080 * f, np.interp(1080 * f, x, y) + 28, 0.9)
        put(a, 490, 300, "古墳", 130, WHITE)
        put(a, 60, 110, "愛媛県", 130, WHITE, 1, "l")
        note(a)
        return a
    a = blank()
    box(a, 0, 0, 1080, 1080, LAND)
    x = np.linspace(-10, 1090, 120)
    y = 560 + 270 * np.exp(-(((x - 490) / 230) ** 4))
    line(a, np.stack([x, y], 1), GREY, 100)
    line(a, np.stack([x, y], 1), WHITE, 8, dash=(44, 34), halo=False)
    for i, (hx, hy) in enumerate(((130, 420), (870, 420), (150, 900), (840, 960))):
        house(a, hx, hy, 1.0)
    ask(a, 490, 470, 480, WHITE, 1, u)
    car(a, 1080 * u, np.interp(1080 * u, x, y) + 34, 1.1)
    return a
