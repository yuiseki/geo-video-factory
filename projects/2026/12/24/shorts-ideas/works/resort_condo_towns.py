"""湯沢町と熱海市のリゾートマンション。根拠は projects/_ideas/resort-condo-towns/research/findings.md。"""

import csv

from kit import *

C_SEG = "瀬口哲夫 (1995) 都市計画 199"
C_DIET = "国会会議録 1989年3月23日 衆議院"
C_BOOK = "湯沢町教育委員会「大好き湯沢」"

WORKS = {
    "yuzawa-atami": dict(
        title="新潟県の湯沢町は、なぜ熱海よりリゾートマンションの部屋が多かった？",
        sub="新潟県湯沢町と静岡県熱海市 ｜ 1989年末",
        head="なぜ熱海より多かった？",
        lines=[
            ("新潟の湯沢町は、なぜ熱海より、リゾートマンションの部屋が多かった？", "新潟県の湯沢町|なぜ熱海より多い？", f"{C_SEG} ／ {C_PREF}"),
            ("湯沢町のリゾートマンションは、いっとうが、とても大きいからです。", "湯沢町は|1棟が大きい", C_SEG),
            ("部屋は平均で、湯沢町が232、熱海市は106でした。", "1棟の部屋の数|232と106", f"{C_SEG} (1989年末)"),
            ("建物の数は逆で、熱海市が80、湯沢町は41です。", "建物の数は逆に|熱海が80棟で上", f"{C_SEG} (1989年末)"),
            ("6階以上が22もあるのに、町のはしご車は、5階まででした。", "6階以上が22棟|はしご車は5階まで", C_DIET),
            ("では、湯沢町の最初のマンションは、新幹線の何年前でしたか？", "湯沢町の最初の1棟|新幹線の何年前？", C_BOOK),
        ],
        basis=[
            "1. 物差し C: 1989 年末 湯沢町 9,498 戸、熱海市 8,481 戸。1992 年末、1996 年末も湯沢町が 1 位",
            "1. 1 棟あたりは湯沢町 232 戸、熱海市 106 戸",
            "1. 1989 年",
            "1. 1989 年末 湯沢町 41 棟、熱海市 80 棟",
            "はしご車: 1989 年 3 月 23 日の衆議院地方行政委員会",
            "答えは yuzawa-first で答える",
        ],
        note="同じ会社が同じ決まりで数えた1989、1992、1996年末の比べ。国の調査の表には湯沢町が載らない。",
        description=f"""リゾートマンションとして売り出された部屋の数を、同じ会社が同じ決まりで数えた資料の話です。1989年末は、新潟県湯沢町が41棟で9498戸、静岡県熱海市が80棟で8481戸でした。1992年末と1996年末も、部屋の数は湯沢町、建物の数は熱海市が上です。

いまの数ではありません。戸建ての別荘も入れて数えると、ほかの町が上に来ます。はしご車の話は、1989年の国会で取り上げられた、その時の様子です。

出典・素材
瀬口哲夫 (1995)「リゾートマンション開発が地方行財政に与えた影響に関する研究」都市計画 199
瀬口・河合 (1997) 都市計画論文集 32 https://www.jstage.jst.go.jp/article/journalcpij/32/0/32_403/_pdf
国会会議録 https://kokkai.ndl.go.jp/txt/111404720X00319890323/362
{S_PREF}""",
    ),
    "yuzawa-first": dict(
        title="新潟県湯沢町のリゾートマンションは、新幹線の何年前にできた？",
        sub="新潟県湯沢町 ｜ 1975年から1993年",
        head="新幹線の何年前？",
        lines=[
            ("湯沢町のリゾートマンションは、新幹線の、何年前にできたでしょうか？", "湯沢町の最初の1棟|新幹線の何年前？", C_BOOK),
            ("7年前です。最初のいっとうは、1975年に完成しました。", "答えは7年前|最初は1975年", C_BOOK),
            ("上越新幹線が開業する前に、もう、9つが建っていました。", "新幹線の開業前に|もう9棟", C_BOOK),
            ("1988年からの6年で、いっきに、37も建った。", "1988年から6年で|37棟が建った", C_BOOK),
            ("リゾートマンションの部屋は、町に住む世帯の、およそ4倍になりました。", "マンションの部屋は|世帯のおよそ4倍", f"{C_BOOK} (1998年) ／ 国勢調査 (2020年)"),
            ("あなたの街で、いちばん高い建物は、いつ、できたでしょうか？", "あなたの街で一番の|高い建物はいつ？", C_BOOK),
        ],
        basis=[
            "2. いつ建ったか",
            "2. 最初の 1 棟は 1975 年。上越新幹線は 1982 年",
            "2. 1981 年までに 9 棟",
            "2. 1988 年から 1993 年の 6 年に 37 棟",
            "1. 14,695 戸 (1998 年)、3,583 世帯 (2020 年)。4.1 倍",
            "問い",
        ],
        note="新幹線やリゾート法が建てさせたとは言わない。部屋と世帯は年がそろっていない。最初の1棟は苗場地区で、越後湯沢駅のそばではないので「越後湯沢」と言わない。",
        description=f"""新潟県湯沢町の58棟を、完成した年で数えました。最初の1棟は苗場地区に1975年にでき、上越新幹線が開業した1982年の7年前です。1981年までに9棟、1988年から1993年の6年に37棟が完成しました。

部屋の数は1998年の1万4695戸で、一部にホテルとして使う棟も入ります。世帯の数は2020年の国勢調査の3583世帯で、年がそろっていません。部屋の多くは、休みの日などに使う物です。

出典・素材
湯沢町教育委員会「大好き湯沢」 https://www.town.yuzawa.lg.jp/material/files/group/14/daisuki_yuzawa_2.pdf
総務省 令和2年国勢調査""",
    ),
}
ATAMI, YUZAWA = (139.07, 35.10), (138.82, 36.93)


@lru_cache(1)
def built():
    rows = csv.DictReader((IDEAS / "resort-condo-towns/research/yuzawa-1998.csv").open())
    return sorted(int(r_["完成年"]) for r_ in rows)


def tower(a, x, y, w, h, c, u=0.0):
    building(a, x, y, w, h, c, mix(c, WHITE, 0.6), u)


def flakes(a, u, n=30):
    for i in range(n):
        dot(a, (i * 137 + 30 * math.sin(u * 5 + i)) % 1080, (i * 89 + u * 420) % 1080, 5 + i % 4, WHITE, 0)


def yuzawa_atami(j, u):
    a = blank()
    if j == 0:
        cam = drift(fit(137.4, 34.5, 140.9, 37.6, (30, 60, 960, 1010)), u, 0.05)
        a = land(cam, {"新潟県": mix(ICE, BG, 0.45), "静岡県": mix(CORAL, BG, 0.45)})
        for p, name, c, dy, t0 in ((YUZAWA, "湯沢町", ICE, -90, 0.03), (ATAMI, "熱海市", CORAL, 95, 0.15)):
            q = seg(u, t0, t0 + 0.12)
            x, y = xy(cam, p)
            dot(a, x, y, 26 * q + 0.1, c)
            ring(a, x, y, 26 + 44 * ((u * 2) % 1), WHITE, 5)
            put(a, x - 20, y + dy, name, 130, c, q)
        ask(a, 830, 560, 330, WHITE, seg(u, 0.3, 0.45), u)
        return a
    if j == 1:
        box(a, 0, 900, 1080, 1080, LAND)
        mountain(a, 760, 900, 760, 430, mix(GREEN, BG, 0.5), snow=True)
        tower(a, 330, 900, 400, 640 * seg(u, 0.03, 0.4) + 2, ICE, u)
        tower(a, 800, 900, 150, 270 * seg(u, 0.1, 0.35) + 2, CORAL, u)
        put(a, 330, 985, "湯沢町", 112, ICE)
        put(a, 800, 985, "熱海市", 112, CORAL)
        put(a, 490, 130, "1棟が大きい", 150, WHITE, seg(u, 0.35, 0.5))
        flakes(a, u, 24)
        return a
    if j == 2:
        for x0, n, c, name, t0 in ((60, 232, ICE, "湯沢町", 0.03), (560, 106, CORAL, "熱海市", 0.25)):
            m = round(n * seg(u, t0, t0 + 0.24))
            for i in range(m):
                x, y = x0 + 31 * (i % 12), 890 - 31 * (i // 12)
                tw = 0.5 + 0.5 * math.sin(u * 14 + i * 1.7)
                box(a, x, y - 24, x + 24, y, mix(c, WHITE, 0.5 * (tw > 0.85)))
            put(a, x0 + 185, 945, name, 84, c)
            put(a, x0 + 185, 170 if n > 200 else 460, f"{m}", 220, c)
        put(a, 745, 170, "1棟の部屋", 84, WHITE)
        line(a, [(40, 900), (945, 900)], GREY, 8, halo=False)
        note(a, "四角1つが1部屋。平均", 60, 1050)
        return a
    if j == 3:
        for y0, n, c, name, t0 in ((90, 80, CORAL, "熱海市", 0.03), (620, 41, ICE, "湯沢町", 0.27)):
            m = round(n * seg(u, t0, t0 + 0.22))
            put(a, 60, y0 + 60, name, 116, c, 1, "l")
            put(a, 930, y0 + 60, f"{m}棟", 180, c, 1, "r")
            for i in range(m):
                x, y = 80 + 43.5 * (i % 20), y0 + 240 + 82 * (i // 20) + 3 * math.sin(u * 18 + i)
                building(a, x, y, 32, 66, c)
        return a
    if j == 4:
        box(a, 0, 940, 1080, 1080, LAND)
        n = 10
        for i in range(n):
            y = 940 - 72 * (i + 1)
            c = ICE if i < 5 else mix(CORAL, BG, 0.15)
            box(a, 540, y, 890, y + 66, c)
            for k in range(5):
                on = (k * 3 + i + int(u * 6)) % 5
                box(a, 565 + 64 * k, y + 16, 605 + 64 * k, y + 50, WHITE if on == 0 else mix(c, BG, 0.45))
        box(a, 60, 850, 330, 915, CORAL)  # はしご車
        box(a, 330, 810, 410, 915, CORAL)
        box(a, 350, 825, 400, 865, ICE)
        for x in (120, 250, 365):
            dot(a, x, 920, 30, GREY)
        q = seg(u, 0.1, 0.5)
        p0, p1 = np.array([130, 845.0]), np.array([130, 845.0]) + (np.array([520, 590.0]) - [130, 845]) * max(q, 0.05)
        d = np.array([-14, -21.0])
        for s in (-1, 1):
            line(a, [p0 + s * d * 0.8, p1 + s * d * 0.8], WHITE, 10, halo=False)
        for k in range(1, 14):
            if k / 14 < max(q, 0.05):
                m = p0 + (np.array([520, 590.0]) - p0) * k / 14
                line(a, [m - d * 0.8, m + d * 0.8], WHITE, 7, halo=False)
        b = int(u * 8) % 2
        dot(a, 370, 798, 14, CORAL if b else WHITE)
        put(a, 60, 130, "はしご車は5階まで", 100, WHITE, 1, "l")
        put(a, 60, 440, "5階", 160, ICE, seg(u, 0.4, 0.55), "l")
        put(a, 60, 280, "6階以上22棟", 72, CORAL, seg(u, 0.05, 0.2), "l")
        return a
    box(a, 0, 850, 1080, 1080, LAND)
    mountain(a, 300, 850, 760, 480, mix(GREEN, BG, 0.5), snow=True)
    tower(a, 780, 850, 180, 300, ICE, u)
    line(a, [(0, 905), (1080, 905)], GREY, 10, halo=False)
    train(a, -300 + 1500 * u, 900, 0, 1.2)
    ask(a, 780, 330, 330, WHITE, 1, u)
    put(a, 60, 110, "最初の1棟", 140, WHITE, 1, "l")
    put(a, 490, 1000, "新幹線の何年前？", 112, MINT, seg(u, 0.2, 0.35))
    flakes(a, u, 30)
    return a


def yuzawa_first(j, u):
    a = blank()
    if j == 0:
        box(a, 0, 850, 1080, 1080, LAND)
        mountain(a, 760, 850, 800, 520, mix(GREEN, BG, 0.5), snow=True)
        tower(a, 240, 850, 210, 470, ICE, u)
        line(a, [(0, 905), (1080, 905)], GREY, 10, halo=False)
        train(a, 1250 - 1500 * u, 900, 0, 1.2)
        ask(a, 620, 330, 360, WHITE, seg(u, 0.1, 0.25), u)
        put(a, 60, 110, "新潟県湯沢町", 130, WHITE, 1, "l")
        put(a, 490, 1000, "どちらが先に来た？", 100, MINT, seg(u, 0.35, 0.5))
        flakes(a, u, 30)
        return a
    if j == 1:
        q = seg(u, 0.15, 0.5)
        line(a, [(130, 690), (850, 690)], GREY, 14, halo=False)
        line(a, [(130, 690), (130 + 720 * max(q, 0.01), 690)], MINT, 24, halo=False)
        for k in range(8):
            dot(a, 130 + 720 * k / 7, 690, 20 if k / 7 <= q + 0.01 else 12, MINT if k / 7 <= q + 0.01 else GREY)
        tower(a, 150, 640, 130, 230 * seg(u, 0.02, 0.15) + 2, ICE, u)
        put(a, 180, 795, "1975年", 112, ICE)
        put(a, 795, 795, "1982年", 112, WHITE, q)
        put(a, 795, 905, "新幹線", 92, WHITE, q)
        put(a, 200, 905, "最初の棟", 84, ICE)
        train(a, 1250 - 460 * q, 640, 0, 0.9)
        put(a, 490, 190, "7年前", 270, MINT, seg(u, 0.35, 0.5))
        line(a, [(0, 1010), (1080, 1010)], LAND, 6, halo=False)
        run(a, np.array([(0, 1010), (1080, 1010)]), (u * 1.2) % 1, ICE, 0.06)
        return a
    if j == 2:
        box(a, 0, 850, 1080, 1080, LAND)
        n = 9 * seg(u, 0.05, 0.5)
        for i in range(9):
            q = min(1, max(0, n - i))
            if q > 0:
                tower(a, 100 + 98 * i, 850, 82, (210, 260, 180, 300, 240, 330, 200, 280, 230)[i] * q + 1, ICE, u)
        put(a, 60, 180, f"{int(n + 1e-6)}棟", 270, ICE, 1, "l")
        put(a, 60, 375, "新幹線が来る前", 104, WHITE, seg(u, 0.1, 0.25), "l")
        line(a, [(0, 960), (1080, 960)], GREY, 12, 1, DASH, halo=False)
        put(a, 490, 1020, "1981年まで", 88, WHITE, seg(u, 0.4, 0.55))
        person(a, 980 - 900 * u, 950, 0.9, CORAL)
        flakes(a, u, 26)
        return a
    if j == 3:
        ys = built()
        x = lambda y: 90 + 44.5 * (y - 1975)  # noqa: E731
        box(a, x(1988) - 22, 330, x(1993) + 22, 850, mix(CORAL, BG, 0.75))
        f, n = 1974 + 20 * seg(u, 0.05, 0.5), 0
        pile = {}
        for y in ys:
            pile[y] = pile.get(y, 0) + 1
            if y <= f:
                on = 1988 <= y <= 1993
                n += on
                box(a, x(y) - 18, 850 - 33 * pile[y] + 3, x(y) + 18, 850 - 33 * (pile[y] - 1), CORAL if on else ICE)
        line(a, [(60, 850), (930, 850)], GREY, 9, halo=False)
        put(a, 60, 155, f"{n}棟", 230, CORAL, 1, "l")
        put(a, 930, 175, "6年で", 120, WHITE, seg(u, 0.4, 0.5), "r")
        put(a, 125, 915, "1975", 84)
        put(a, x(1982), 1000, "1982 新幹線", 72, MINT)
        put(a, x(1988) + 85, 915, "1988〜93", 84, CORAL)
        run(a, np.array([(x(1975), 868), (x(1993), 868)]), (u * 1.3) % 1, WHITE, 0.05)
        return a
    if j == 4:
        vbars(a, u, [("世帯", 3583, "3583", GREY), ("部屋", 14695, "14695", ICE)], 840, 380, 270, 150, 100, 0.03, 0.5)
        put(a, 60, 110, "およそ4倍", 170, MINT, seg(u, 0.45, 0.58), "l")
        for k in range(8):
            q = seg(u, 0.27 + 0.03 * k, 0.32 + 0.03 * k)
            for i in range(4):
                if q and (k * 3 + i + int(u * 7)) % 5:
                    box(a, 610 + 62 * i, 790 - 54 * k, 646 + 62 * i, 818 - 54 * k, mix(ICE, BG, 0.35))
        note(a, "世帯は2020年、部屋は1998年", 60, 1035)
        return a
    box(a, 0, 880, 1080, 1080, LAND)
    for i, (x, h) in enumerate(((90, 220), (220, 330), (350, 260), (780, 300), (900, 210))):
        tower(a, x, 880, 105, h, GREY, u)
    tower(a, 565, 880, 170, 600 + 12 * math.sin(u * 8), MINT, u)
    ask(a, 260, 340, 330, WHITE, 1, u)
    put(a, 490, 110, "いちばん高い建物", 108)
    put(a, 490, 980, "いつできた？", 124, MINT, seg(u, 0.2, 0.35))
    car(a, 1100 - 1250 * u, 1060, 0.6, CORAL)
    return a
