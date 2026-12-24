"""路面電車が残った街。根拠は projects/_ideas/surviving-tram-cities/research/findings.md。"""

from kit import *

C_MLIT = "国土交通省 道路局の資料（日本交通計画協会の調べ）"
C_HIRO = "IATSS Review 34巻2号（国際交通安全学会）"
C_NAGA = "長崎電気軌道 100年史"

WORKS = {
    "tram-117": dict(
        title="路面電車が走る街、いちばん多い時はいくつあった？",
        sub="全国の路面電車 ｜ 1932年と2025年",
        head="最多の時は、いくつ？",
        lines=[
            ("路面電車が走る街。日本でいちばん多かった時は、いくつあったでしょうか？", "路面電車が走る街|最多はいくつ？", "模式図"),
            ("答えは、117の街です。1932年のことでした。", "1932年に|117の街", C_MLIT),
            ("2025年には、23の街になりました。5分の1です。", "2025年には|23の街", C_MLIT),
            ("線路も、1746キロから、221キロになりました。", "線路は1746kmから|221kmへ", C_MLIT),
            ("国の役所も、大きな街では、路面電車をはずす方針でした。", "国の方針も|路面電車をはずす", "国会会議録 1972年7月20日 自治省の説明"),
            ("では、広島の路面電車は、なぜ、残ったのでしょうか？", "広島の路面電車は|なぜ残った？", "模式図"),
        ],
        basis=["1", "1 (1932 年 117 都市)", "1 (2025 年 8 月 23 都市。117 の 19.7%)", "1 (約 1,745.8 km から約 221 km)", "3 (1972-07-20 衆議院 地方行政委員会 小委員会。大都市の財政再建計画の第一)", "問い。もう 1 本で答える"],
        note="23 都市、約 221 km は 2025 年 8 月の数。公開のときに新しい数が出ていれば直す",
        description=f"""路面電車が走る街がいちばん多かったのは1932年で、117都市でした。2025年8月には23都市です。線路の長さも、約1,745.8kmから約221kmになりました。

市町村の境を越えるたびに1都市と数え、東京の特別区は全体で1つとした数です。法律で「軌道」とされた路線の長さで、道の上の区間と、専用の敷地の区間の両方を含みます。以前は、1932年を65都市、1,479kmとする数もよく使われていました。1972年の国会では、大都市の交通の立て直しの第一として、路面電車を計画的に撤去し、地下鉄の整備を基本にすると説明されています。

出典・素材
街の数と長さ　国土交通省 道路局 https://www.mlit.go.jp/road/sisaku/lrt/lrt_index.html
数え方　日本交通計画協会 https://www.jtpa.or.jp/contents2/lrt/019.html
国の方針　国会会議録 1972年7月20日 https://kokkai.ndl.go.jp/txt/106904747X00119720720/4""",
    ),
    "hiroshima-tram": dict(
        title="広島の路面電車は、なぜ消えずに残った？",
        sub="広島市 ｜ 1963〜1971年",
        head="なぜ残った？",
        lines=[
            ("全国で次々に消えた路面電車が、広島では、なぜ残ったのでしょう？", "広島の路面電車|なぜ残った？", "模式図"),
            ("線路の上から、もう一度、自動車を締め出したことが、大きかったのです。", "線路の上から|車を締め出した", f"{C_HIRO} ／ 模式図"),
            ("線路に車が入ると、電車の時速は、12キロから5キロに落ちました。", "車が入ると|時速12kmが5kmに", "やさしい交通のフォーラム講演資料（2026年）"),
            ("そのころ、電車の客は、1年で656万人ほど減りました。", "1968年には|客が約656万人減", C_HIRO),
            ("その3年後、広島は、線路への車の乗り入れを、また禁止しました。", "1971年に|全国初の復活", C_HIRO),
            ("あなたの街の大通りにも、昔、路面電車が走っていたでしょうか？", "あなたの街にも|走っていた？", "模式図"),
        ],
        basis=["2、4", "4 の広島", "4 の広島 (時速 12 km から 5 km は講演資料)", "4 の広島 (1968 年、約 656 万人減。遅さが減った原因とは書いていないので、並べて言うだけにする)", "4 の広島 (1971 年 12 月、全国で初めて乗り入れ禁止が復活)", "問い"],
        note="根拠の資料は、広島電鉄の見方で書かれている。時速の数は 2026 年の講演資料だけ",
        description=f"""広島では、1963年に、路面電車の線路に自動車が入れるようになりました。講演の資料によると、電車の時速は12kmから5kmに落ちました。1968年には、利用者が年間で約656万人減りました。減った理由が、電車の遅さだけとは言えません。広島県の警察はヨーロッパを視察し、1971年12月に、線路への車の乗り入れ禁止を、全国で初めて復活させました。

車を締め出したことだけが、残った理由とは言い切れません。京都のように、車の乗り入れを一部でやめても、廃止になった街があります。

出典・素材
広島の経過　IATSS Review 34巻2号（国際交通安全学会） https://iatss.or.jp/entry_img/34-2-06.pdf
電車の速さ　市民フォーラムの講演資料（2026年） https://www.yasashii-transport.net/12hiroshima/forum/Keynote_speech.pdf
京都の経過　国会会議録 1975年7月4日 https://kokkai.ndl.go.jp/txt/107503830X02319750704/71""",
    ),
    "nagasaki-bus": dict(
        title="長崎の路面電車の会社は、なぜバスをやめて電車を残した？",
        sub="長崎市 ｜ 長崎電気軌道の1971年",
        head="なぜバスをやめた？",
        lines=[
            ("長崎の路面電車の会社は、なぜ、バスをやめて電車を残したのでしょう？", "バスをやめて|電車を残した？", "模式図"),
            ("電車の黒字では、バスの赤字を、支えられなくなりそうだったからです。", "電車は黒字|バスは赤字", C_NAGA),
            ("会社は1971年に、バスの仕事を、別の会社にゆずりました。", "1971年にバスを|別の会社へ", C_NAGA),
            ("そのころ、全国の街では、路面電車のほうが、次々に消えていました。", "全国の街では|電車が消えた", "44の街を比べた結果（廃止の年は各種の年表から）"),
            ("電車にしぼった長崎。1年に1512万人が、乗っています。", "2024年度の客は|1512万人", "国土交通省 九州運輸局の資料"),
            ("もしも、あなたが社長なら、電車とバス、どちらを残しますか？", "あなたが社長なら|どちらを残す？", "模式図"),
        ],
        basis=["4 の長崎", "4 の長崎 (バス事業の赤字を電車の黒字で補えなくなる見通し)", "4 の長崎 (1971 年、長崎自動車へ譲渡)", "2 (消えた 27 の街のうち、1961〜75 年が 22)", "7 (2024 年度 1,512 万人)", "問い"],
        note="2024 年度の人数は、公開のときに新しい年度が出ていれば直す",
        description="""長崎の路面電車を走らせる長崎電気軌道は、昔はバスも走らせていました。バスの赤字を電車の黒字で補えなくなる見通しになり、1971年にバスの事業を長崎自動車へゆずり、電車で会社を立て直しました。2024年度の路面電車の利用者は1,512万人です。1965年度は2,742万人でした。

1960年に路面電車が走っていた44の街を比べると、すべて消えた街は27あり、そのうち22の街では、1961年から1975年のあいだに最後の電車が走りました。

出典・素材
会社の経過　長崎電気軌道 100年史 https://naga-den.com/files/libs/133/201604121453101807.pdf
利用者　国土交通省 九州運輸局 https://wwwtb.mlit.go.jp/kyushu/content/000369684.pdf""",
    ),
}


def tram(a, x, y, s=1.0, color=MINT, ghost=0.0):
    """路面電車 1 両。x は真ん中、y は線路。ghost で背景に溶ける。"""
    c = mix(color, BG, ghost)
    w = mix(HIGH, BG, ghost)
    line(a, [(x - 40 * s, y - 158 * s), (x + 5 * s, y - 205 * s), (x + 50 * s, y - 158 * s)], w, max(2, round(7 * s)), halo=False)
    box(a, x - 150 * s, y - 158 * s, x + 150 * s, y - 140 * s, w)
    box(a, x - 160 * s, y - 142 * s, x + 160 * s, y - 24 * s, c)
    box(a, x - 160 * s, y - 62 * s, x + 160 * s, y - 50 * s, w)
    for i in range(5):
        if i != 2:
            box(a, x - 142 * s + 58 * s * i, y - 126 * s, x - 96 * s + 58 * s * i, y - 76 * s, BG)
    box(a, x - 24 * s, y - 126 * s, x + 22 * s, y - 28 * s, w)
    for d in (-90, 90):
        dot(a, x + d * s, y - 16 * s, 19 * s, w, 0)


def bus(a, x, y, s=1.0, color=CORAL):
    box(a, x - 170 * s, y - 165 * s, x + 170 * s, y - 28 * s, color)
    for i in range(5):
        box(a, x - 152 * s + 63 * s * i, y - 142 * s, x - 100 * s + 63 * s * i, y - 88 * s, BG)
    for d in (-105, 105):
        dot(a, x + d * s, y - 26 * s, 29 * s, WHITE, 6)


def street(a, y, u=0.0):
    box(a, 0, y - 6, 1080, y + 70, mix(LAND, BG, 0.4))
    line(a, [(0, y), (1080, y)], GREY, 10, halo=False)


def skyline(a, y, u, c=LAND):
    for i in range(6):
        building(a, 90 + 170 * i, y, 130, (250, 340, 190, 310, 230, 280)[i], c, mix(HIGH, BG, 0.6))


def tram_117(j, u):
    a = blank()
    if j == 0:
        skyline(a, 720, u)
        street(a, 740)
        tram(a, -100 + 1100 * u, 742, 1.7, MINT)
        put(a, 490, 170, "路面電車の街", 140, WHITE)
        ask(a, 490, 920, 200, WHITE, 1, u)
        return a
    if j in (1, 2):
        n = 117 * seg(u, 0, 0.45) if j == 1 else 117 - 94 * seg(u, 0.1, 0.5)
        for i in range(117):
            k = (i * 47) % 117
            x, y = 75 + 68 * (i % 13), 470 + 66 * (i // 13)
            on = k < n
            box(a, x - 27, y - 25, x + 27, y + 17, MINT if on else mix(LAND, BG, 0.45))
            for d in (-15, 0, 15):
                box(a, x + d - 5, y - 18, x + d + 5, y - 6, BG)
            for d in (-14, 14):
                dot(a, x + d, y + 20, 5, HIGH if on else LAND, 0)
        i = int(u * 116.9)
        ring(a, 75 + 68 * (i % 13), 468 + 66 * (i // 13), 38, WHITE, 5)
        put(a, 60, 85, "1932年" if j == 1 else "2025年", 120, WHITE, 1, "l")
        v = round(n) if j == 1 else max(23, round(n))
        put(a, 640, 270, f"{v}", 300, MINT if j == 1 else CORAL, 1, "r")
        put(a, 660, 320, "の街", 130, WHITE, 1, "l")
        return a
    if j == 3:
        for y, n, v, t, c in ((330, "1932年", 1745.8, "1746km", MINT), (720, "2025年", 221, "221km", CORAL)):
            q = seg(u, 0.02 if v > 999 else 0.35, 0.35 if v > 999 else 0.5)
            put(a, 60, y - 130, n, 84, WHITE, 1, "l")
            put(a, 930, y - 130, t, 130, c, seg(q, 0.6, 1), "r")
            w = 870 * v / 1745.8
            for d in (-26, 26):
                line(a, [(60, y + d), (60 + max(w * q, 4), y + d)], c, 12, halo=False)
            for k in range(int(w * q // 36)):
                box(a, 70 + 36 * k, y - 44, 84 + 36 * k, y + 44, BROWN)
        tram(a, 120 + 740 * u, 1010, 0.72, ICE)
        line(a, [(0, 1012), (1080, 1012)], GREY, 7, halo=False)
        return a
    if j == 4:
        q = seg(u, 0.1, 0.6)
        street(a, 640)
        tram(a, 490 + 40 * math.sin(u * 5), 640, 1.9, MINT, 0.75 * q)
        cross(a, 490, 480, 170, CORAL, seg(u, 0.35, 0.5), 30)
        box(a, 0, 790, 1080, 1080, mix(BROWN, BG, 0.5))
        line(a, [(0, 910), (1080, 910)], BG, 130, halo=False)
        train(a, -80 + 1100 * u, 960, 0, 1.0, ICE)
        put(a, 490, 120, "1972年の国の方針", 104, WHITE)
        put(a, 490, 1015, "地下鉄を基本に", 84, ICE, seg(u, 0.5, 0.65))
        return a
    skyline(a, 700, u)
    street(a, 720)
    tram(a, 200 + 560 * u, 722, 1.6, MINT)
    put(a, 490, 150, "広島の路面電車", 124, WHITE)
    put(a, 490, 920, "なぜ残った？", 140, MINT)
    ask(a, 860, 380, 220, WHITE, 1, u)
    return a


def hiroshima_tram(j, u):
    a = blank()
    if j == 0:
        for i in range(4):
            q = seg(u, 0.1 + 0.1 * i, 0.2 + 0.1 * i)
            tram(a, 180 + 310 * (i % 3), 400 + (0 if i < 3 else 0), 0.8, GREY, 0.85 * q) if i < 3 else None
        put(a, 490, 120, "ほかの街では消えた", 96, GREY)
        street(a, 850)
        tram(a, 420 + 140 * u, 852, 2.0, MINT)
        put(a, 490, 990, "広島は、なぜ？", 124, WHITE)
        return a
    if j in (1, 4):
        # 真上から見た道。真ん中が線路
        box(a, 120, 0, 860, 1080, mix(LAND, BG, 0.35))
        box(a, 350, 0, 630, 1080, mix(MINT, BG, 0.72))
        for x in (390, 470, 510, 590):
            line(a, [(x, 0), (x, 1080)], GREY, 7, halo=False)
        t = seg(u, 0.15, 0.55)
        for i in range(5):
            side = -1 if i % 2 else 1
            x = 490 + side * (40 + 185 * t)
            y = (1180 - 230 * i - 420 * u) % 1180 - 50
            box(a, x - 42, y - 78, x + 42, y + 78, CORAL)
            box(a, x - 32, y - 46, x + 32, y - 14, BG)
            box(a, x - 32, y + 24, x + 32, y + 46, BG)
        if j == 1:
            y = 1180 - 900 * seg(u, 0.3, 1)
            box(a, 400, y - 170, 580, y + 170, MINT)
            box(a, 418, y - 150, 562, y - 100, BG)
            box(a, 440, y - 70, 540, y + 130, mix(MINT, HIGH, 0.6))
            put(a, 490, 140, "線路から車を外へ", 108, WHITE)
        else:
            put(a, 490, 130, "1971年", 170, WHITE)
            for x in (350, 630):
                line(a, [(x, 0), (x, 1080)], WHITE, 12, max(0.02, seg(u, 0.1, 0.6)), DASH)
            q = seg(u, 0.3, 0.45)
            if q:
                ring(a, 490, 600, 170 * q, CORAL, 34)
                line(a, [(490 - 118 * q, 600 - 118 * q), (490 + 118 * q, 600 + 118 * q)], CORAL, 30, halo=False)
            put(a, 490, 920, "全国で初の復活", 124, WHITE, seg(u, 0.5, 0.65))
        return a
    if j == 2:
        for y, v, c, t in ((420, 12, MINT, 0.0), (880, 5, CORAL, 0.35)):
            street(a, y)
            tram(a, 130 + 780 * (v / 12) * seg(u, 0, 1) * 0.95, y + 2, 0.95, c)
            put(a, 60, y - 280, "車無し" if v == 12 else "車あり", 84, WHITE, 1, "l")
            put(a, 930, y - 280, f"時速{v}km", 112, c, seg(u, t, t + 0.12), "r")
        for i in range(3):
            car(a, 480 + 170 * i + 25 * math.sin(u * 9 + i), 890, 0.8, GREY)
        return a
    if j == 3:
        number(a, u, 656, "万人減", 250, 300, CORAL, end=0.45)
        for i in range(48):
            row, k = divmod(i, 12)
            gone = i % 3 == 0
            q = seg(u, 0.1 + 0.012 * i, 0.25 + 0.012 * i) if gone else 0
            if q < 1:
                person(a, 85 + 74 * k + 160 * q, 580 + 142 * row, 0.82, mix(GREY if gone else HIGH, BG, q))
        put(a, 60, 80, "1968年の1年で、およそ", 80, WHITE, 1, "l")
        run(a, np.array([(40, 1035), (930, 1035)]), u, CORAL)
        return a
    skyline(a, 690, u, GREY)
    street(a, 710)
    tram(a, 1000 * u, 712, 1.5, MINT, 0.45 + 0.35 * math.sin(u * 9))
    put(a, 490, 150, "あなたの街の大通り", 100, WHITE)
    ask(a, 490, 910, 240, WHITE, 1, u)
    return a


def nagasaki_bus(j, u):
    a = blank()
    if j == 0:
        street(a, 480)
        tram(a, 300 + 260 * u, 482, 1.6, MINT)
        street(a, 930)
        bus(a, 300 + 500 * u, 934, 1.4)
        put(a, 60, 110, "電車は残し", 112, MINT, 1, "l")
        put(a, 60, 610, "バスをやめた", 112, CORAL, 1, "l")
        ask(a, 870, 160, 200, WHITE, 1, u)
        return a
    if j == 1:
        line(a, [(60, 560), (930, 560)], GREY, 9, halo=False)
        h, d = 250 * seg(u, 0.02, 0.3), 330 * seg(u, 0.3, 0.75)
        box(a, 130, 560 - h, 410, 560, MINT)
        box(a, 570, 560, 850, 560 + max(d, 3), CORAL)
        tram(a, 270, 560 - h - 4, 0.8, MINT)
        bus(a, 710, 552, 0.8)
        put(a, 270, 450, "黒字", 110, WHITE, seg(u, 0.2, 0.3))
        put(a, 710, 670, "赤字", 110, WHITE, seg(u, 0.4, 0.5))
        put(a, 270, 650, "電車", 120, MINT)
        put(a, 710, 330, "バス", 120, CORAL)
        put(a, 490, 110, "もう支えられない", 110, WHITE, seg(u, 0.55, 0.7))
        dot(a, 60 + 870 * u, 560, 13, WHITE)
        note(a, y=1020)
        return a
    if j == 2:
        put(a, 490, 130, "1971年", 200, WHITE)
        for x, n in ((230, "電車の会社"), (750, "バス会社")):
            building(a, x, 640, 280, 290, LAND)
            put(a, x, 740, n, 76, WHITE)
        t = seg(u, 0.1, 0.6)
        street(a, 960)
        bus(a, 210 + 560 * t + 14 * u, 964, 1.0)
        arrow(a, (390, 500), (590, 500), CORAL, 20, seg(u, 0.1, 0.5))
        return a
    if j == 3:
        for i in range(27):
            row, k = divmod(i, 7)
            q = seg(u, 0.03 * i * 0.9, 0.03 * i * 0.9 + 0.1) if i < 22 else 0
            tram(a, 110 + 125 * k, 480 + 150 * row, 0.36, MINT, 0.82 * q)
        ring(a, 110 + 125 * (int(u * 21.9) % 7), 445 + 150 * (int(u * 21.9) // 7), 62, WHITE, 6)
        put(a, 60, 110, "消えた街の多くが", 100, WHITE, 1, "l")
        put(a, 60, 270, "1961〜75年", 160, CORAL, 1, "l")
        return a
    if j == 4:
        number(a, u, 1512, "万人", 260, 330, MINT)
        street(a, 900)
        tram(a, 150 + 640 * u, 902, 1.9, MINT)
        for i in range(8):
            person(a, 90 + 112 * i, 1040, 0.62, (HIGH, ICE)[i % 2])
        put(a, 490, 470, "2024年度の客", 96, WHITE)
        return a
    on = int(u * 6) % 2
    for i, (f, n, c) in enumerate(((tram, "電車", MINT), (bus, "バス", CORAL))):
        y = 300 + 370 * i
        box(a, 60, y - 150, 930, y + 160, mix(c, BG, 0.65) if on == i else LAND)
        f(a, 270, y + 105, 1.15, c)
        put(a, 690, y + 10, n, 170, WHITE)
    put(a, 490, 80, "社長なら、どっち？", 100, WHITE)
    ask(a, 490, 940, 190, WHITE, 1, u)
    return a
