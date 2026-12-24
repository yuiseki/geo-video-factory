"""閉じたスキー場の斜面と、リフトの力。根拠は projects/_ideas/vanished-ski-resorts/research/findings.md。"""

from kit import *

C_SHINSHU = "信州大学 環境報告書 2019"
C_KURE = "呉羽正昭 (2014) スキー研究 11-1"
C_KIRI = "霧降高原の公式の案内"

WORKS = {
    "slope-forest": dict(
        title="閉じたスキー場は、なぜ森に戻る所と草原の所がある？",
        sub="長野県佐久市と栃木県日光市",
        head="なぜ森と草原に？",
        lines=[
            ("閉じたスキー場は、なぜ、森に戻る所と、草原の所がある？", "閉じたスキー場|なぜ森と草原に？", C_SHINSHU),
            ("草より先に、木の芽が育つかどうかが、分かれ目の1つだからです。", "草より先に|木の芽が育ったか", C_SHINSHU),
            ("長野県の、たてしなでは、14年ほどで、カラマツの林になりました。", "長野県の蓼科は|14年ほどで林に", f"{C_SHINSHU} ／ 「森林技術」2018年11月号"),
            ("閉じた次の年が、ちょうど、カラマツの種の、当たり年でした。", "閉じた次の年が|種の当たり年", C_SHINSHU),
            ("栃木県の霧降高原では、毎年、草を刈って、草原を守ります。", "栃木県の霧降高原は|草を刈って守る", C_KIRI),
            ("スキー場は、4割近くが閉じました。リフトの力も、4割減った？", "4割近くが閉じた|リフトの力も4割減？", C_KURE),
        ],
        basis=[
            "6. 消えた斜面",
            "6. 理由の1つとして。蓼科: 草より先に芽が定着した。北海道の 7 か所でも、草の種類で木の入りやすさが違う",
            "6. 蓼科アソシエイツスキー場 1997 年に閉鎖。2011 年 8 月の写真ですでに林",
            "6. 翌年がカラマツの豊作の年",
            "6. 霧降高原: 毎年秋に刈り払いをして草原を保つ",
            "1. 763 のうち 284 (37 %)。答えは lift-capacity で答える",
        ],
        note="14年は1つの例。「何年で森に戻る」とは言わない。草のまま20年、30年と続く跡地もある。",
        description=f"""閉じたスキー場の斜面が、その後どうなったかの話です。長野県佐久市の蓼科アソシエイツスキー場は、1997年に閉じました。次の年がカラマツの種の豊作の年で、草より先に芽が育ち、2011年の写真では林になっています。

14年は1つの例で、どこでも同じ年数で森に戻るわけではありません。草が先に茂った所では、20年、30年と草原のままの跡地もあります。栃木県日光市の霧降高原は、2004年にスキー場を閉じ、毎年秋に草を刈って草原を守っています。

出典・素材
信州大学 環境報告書2019「森林回復からスキー場跡地の変遷を見る」 https://www.shinshu-u.ac.jp/guidance/publication/summary/2019/kankyou2019/pdf/35.pdf
日本森林技術協会「森林技術」2018年11月号 https://jafta.or.jp/contents/shinringijuts/20_month11_detail.html
霧降高原 http://kirifuri-kogen.jp/guidance.html
呉羽正昭 (2014) スキー研究 11-1 https://doi.org/10.14845/jskisciences.11.1_27""",
    ),
    "lift-capacity": dict(
        title="スキー場は4割近く閉じたのに、なぜリフトの力は1割しか減らない？",
        sub="2012年までに開いた763か所",
        head="なぜ1割だけ減った？",
        lines=[
            ("スキー場は4割近く閉じたのに、なぜ、リフトの力は1割しか減らない？", "4割近く閉じたのに|リフトの力は1割減", C_KURE),
            ("閉じたスキー場には、小さな所が、多かったからです。", "閉じた所には|小さな所が多い", C_KURE),
            ("763か所のうち、284か所が、閉鎖か休業。", "763か所のうち|284が閉鎖か休業", C_KURE),
            ("でも、リフトが運べる人の数で見ると、12パーセントだけです。", "リフトが運べる人は|12%だけ", C_KURE),
            ("閉じた所の高さの差は、平均で、続いた所の6割でした。", "上と下の高さの差|333mと197m", C_KURE),
            ("あなたが初めて滑ったスキー場は、残っているでしょうか？", "初めて滑った所は|残っている？", C_KURE),
        ],
        basis=[
            "1. 5. 呉羽 2014 (2012 年まで)",
            "5. 高低差の平均は営業 333 m、閉鎖と休業 197 m",
            "1. 763 か所のうち、閉鎖 241、休業 43、合わせて 284 (37 %)",
            "5. 閉鎖と休業は、数で 37 %、リフトの輸送力で 12 %",
            "5. 高低差の平均 197 m / 333 m = 59 %。画に 2 つの数字",
            "問い",
        ],
        note="2012年までの数。雪が関係ないとは言わない。",
        description="""2012年までに日本で開いたスキー場763か所を調べた、呉羽正昭さんの論文の数字です。閉鎖が241か所、休業が43か所で、合わせて284か所、37パーセントでした。

リフトの力は、リフトが1時間に運べる人の数の合計です。閉鎖と休業の所の分は、その12パーセントでした。高低差は、いちばん高い所と低い所の差の平均です。2012年までの数字で、そのあとに閉じた所は入っていません。閉じた理由は所によって違い、雪の少なさを挙げる所もあります。

出典・素材
呉羽正昭 (2014)「日本におけるスキー場の閉鎖・休業にみられる地域的傾向」スキー研究 11-1 https://doi.org/10.14845/jskisciences.11.1_27""",
    ),
}


def slope(a, x, y, w, h, c, s, q=1.0):
    """山 (三角) と、頂上からふもとへ広がる斜面。y はふもと。"""
    poly(a, [(x - w / 2, y), (x, y - h), (x + w / 2, y)], c)
    t = np.linspace(0, 1, 30)
    mid = x + 0.05 * w * np.sin(t * 5)
    half = w * (0.02 + 0.13 * t)
    py = y - h * 0.93 * (1 - t)
    poly(a, np.vstack([np.stack([mid - half, py], 1), np.stack([mid + half, py], 1)[::-1]]), s, q)


def lift(a, p0, p1, u, n=6, s=1.0, move_=True):
    """リフト。p0 がふもと、p1 が頂上。"""
    p0, p1 = np.array(p0, float), np.array(p1, float)
    for f in (0.08, 0.36, 0.64, 0.92):
        q = p0 + (p1 - p0) * f
        line(a, [q, q + [0, 95 * s]], GREY, max(5, int(12 * s)), halo=False)
    line(a, [p0, p1], GREY, max(4, int(7 * s)), halo=False)
    for k in range(n):
        q = p0 + (p1 - p0) * ((k / n + (u if move_ else 0)) % 1)
        line(a, [q, q + [0, 40 * s]], WHITE, max(3, int(5 * s)), halo=False)
        box(a, q[0] - 20 * s, q[1] + 40 * s, q[0] + 20 * s, q[1] + 58 * s, CORAL)


def skier(a, x, y, s, c=CORAL):
    """左下へ滑る人。"""
    line(a, [(x - 62 * s, y + 26 * s), (x + 62 * s, y - 14 * s)], ICE, max(4, int(9 * s)), halo=False)
    line(a, [(x, y), (x + 16 * s, y - 34 * s), (x - 6 * s, y - 70 * s)], c, max(6, int(24 * s)), halo=False)
    line(a, [(x - 4 * s, y - 60 * s), (x - 46 * s, y - 30 * s)], WHITE, max(3, int(9 * s)), halo=False)
    dot(a, x - 14 * s, y - 98 * s, 20 * s, WHITE, 0)


def snow(a, u, n=36):
    for i in range(n):
        dot(a, (i * 137 + 30 * math.sin(u * 5 + i)) % 1080, (i * 89 + u * 420) % 1080, 5 + i % 4, WHITE, 0)


def grass(a, x, y, s, u, c=GREEN):
    g = 8 * s * math.sin(u * 14 + x)
    for d in (-22, -11, 0, 11, 22):
        line(a, [(x + d * 0.4 * s, y), (x + d * s + g, y - (62 - abs(d)) * s)], c, max(4, int(8 * s)), halo=False)


def slope_forest(j, u):
    a = blank()
    if j == 0:
        slope(a, 260, 860, 640, 560, mix(GREEN, BG, 0.45), HIGH)
        slope(a, 760, 860, 640, 560, mix(GREEN, BG, 0.45), HIGH)
        box(a, 0, 855, 1080, 1080, LAND)
        for k in range(3):
            q = seg(u, 0.15 + 0.08 * k, 0.3 + 0.08 * k)
            tree(a, 262 + 20 * math.sin(k * 3), 560 + 130 * k, (0.75 + 0.25 * k) * q + 0.01)
            grass(a, 750 + 14 * k, 560 + 130 * k, (0.8 + 0.3 * k) * q + 0.01, u, MINT)
        put(a, 230, 965, "森", 150, WHITE, seg(u, 0.2, 0.35))
        put(a, 750, 965, "草原", 150, MINT, seg(u, 0.3, 0.45))
        ask(a, 510, 280, 330, WHITE, seg(u, 0.05, 0.2), u)
        return a
    if j == 1:
        box(a, 0, 700, 1080, 1080, BROWN)
        line(a, [(500, 330), (500, 1040)], GREY, 8, 1, DASH)
        f = seg(u, 0.08, 0.6)
        for i in range(3):
            tree(a, 110 + 140 * i, 712, 2.3 * f * (0.8 + 0.1 * i) + 0.02)
            grass(a, 110 + 140 * i, 1020 - 300 + 5, 0.4 * f + 0.01, u, MINT)
        for i in range(8):
            grass(a, 555 + 50 * i, 712, 2.6 * f + 0.02, u + i, MINT)
        tree(a, 850, 712, 0.35 * f + 0.01)
        put(a, 250, 840, "木が先", 128)
        put(a, 745, 840, "草が先", 128)
        put(a, 250, 975, "森へ", 116, GREEN, seg(u, 0.4, 0.55))
        put(a, 745, 975, "草原の所も", 88, MINT, seg(u, 0.5, 0.65))
        put(a, 490, 170, "どちらが先に育つ？", 100)
        note(a, SKETCH, 60, 1045) if u < 0.4 else None
        return a
    if j == 2:
        slope(a, 490, 940, 1150, 660, mix(GREEN, BG, 0.45), HIGH)
        f = seg(u, 0.08, 0.5)
        for i in range(24):
            t = (i // 4 + 0.6) / 6
            q = seg(f, 0.02 * i, 0.02 * i + 0.5)
            x = 490 + 57 * math.sin(t * 5) + (i % 4 - 1.5) * 250 * t * 0.31 * 1.1
            tree(a, x, 360 + 570 * t, (0.35 + 0.75 * t) * q + 0.01)
        put(a, 60, 150, f"{int(14 * f)}年" if f < 1 else "14年", 230, MINT, 1, "l")
        person(a, 60 + 900 * u, 950, 1.1, CORAL)
        put(a, 490, 1010, "カラマツの林に", 108, WHITE, seg(u, 0.45, 0.6))
        return a
    if j == 3:
        tree(a, 210, 760, 4.4)
        tree(a, 830, 760, 3.6)
        box(a, 0, 750, 1080, 1080, BROWN)
        for i in range(46):  # 舞い落ちる種
            t = (u * 1.3 + i * 0.0217 * 7) % 1
            x = 120 + (i * 83) % 800 + 40 * math.sin(t * 9 + i)
            y = 330 + 430 * t
            poly(a, [(x - 13, y), (x, y - 9), (x + 13, y), (x, y + 9)], HIGH)
        for i in range(13):
            tree(a, 90 + 68 * i, 830, 0.75 * seg(u, 0.35 + 0.02 * i, 0.55 + 0.02 * i) + 0.01, MINT)
        put(a, 490, 145, "種の当たり年", 150, MINT, seg(u, 0.08, 0.22))
        put(a, 490, 960, "閉じた次の年", 120)
        return a
    if j == 4:
        poly(a, [(0, 600), (380, 420), (1080, 640), (1080, 1080), (0, 1080)], mix(GREEN, BG, 0.35))
        x = 100 + 780 * seg(u, 0.05, 0.75)
        for r_ in range(3):
            for i in range(15):
                gx, gy = 50 + 70 * i + 25 * (r_ % 2), 690 + 105 * r_
                grass(a, gx, gy, 0.45 if gx < x else 1.35, u, MINT)
        person(a, x, 880, 1.9, CORAL)
        s = 0.5 * math.sin(u * 38)
        line(a, [(x + 10, 770), (x + 95, 850 + 25 * s)], HIGH, 12, halo=False)
        line(a, [(x + 95, 850 + 25 * s), (x + 165, 860 + 45 * s)], WHITE, 14, halo=False)
        put(a, 60, 130, "霧降高原", 150, WHITE, 1, "l")
        put(a, 60, 295, "毎年秋に草を刈る", 104, MINT, seg(u, 0.2, 0.35), "l")
        return a
    slope(a, 490, 900, 1100, 560, mix(ICE, BG, 0.65), WHITE)
    box(a, 0, 895, 1080, 1080, LAND)
    lift(a, (80, 800), (450, 340), u * 0.8)
    t = (u * 1.2) % 1
    skier(a, 520 + 60 * math.sin(t * 12), 460 + 400 * t, 1.0)
    ask(a, 800, 330, 330, WHITE, 1, u)
    put(a, 60, 110, "リフトの力も", 124, WHITE, 1, "l")
    put(a, 490, 985, "4割減った？", 140, MINT, seg(u, 0.2, 0.35))
    return a


def lift_capacity(j, u):
    a = blank()
    if j == 0:
        slope(a, 490, 1080, 1250, 640, mix(ICE, BG, 0.65), WHITE)
        lift(a, (60, 940), (440, 480), u * 0.7)
        t = (u * 1.1) % 1
        skier(a, 540 + 70 * math.sin(t * 12), 560 + 480 * t, 1.1)
        put(a, 60, 120, "閉じた数は4割近く", 104, CORAL, 1, "l")
        put(a, 60, 270, "リフトの力は1割減", 104, MINT, seg(u, 0.25, 0.4), "l")
        ask(a, 830, 560, 340, WHITE, seg(u, 0.45, 0.58), u)
        snow(a, u, 20)
        return a
    if j == 1:
        box(a, 0, 870, 1080, 1080, LAND)
        slope(a, 640, 875, 620, 560, mix(ICE, BG, 0.6), WHITE)
        lift(a, (400, 800), (620, 380), u * 0.8, 6, 0.8)
        for i, x in enumerate((95, 215, 335)):
            q = seg(u, 0.25 + 0.1 * i, 0.38 + 0.1 * i)
            slope(a, x, 875, 150, 150, mix(mix(ICE, BG, 0.6), LAND, q * 0.6), mix(WHITE, GREY, q))
            cross(a, x, 800, 48, CORAL, q, 18)
        put(a, 215, 965, "小さな所", 92, CORAL)
        put(a, 660, 965, "大きな所", 92, WHITE)
        put(a, 490, 150, "小さな所が閉じた", 112, WHITE, seg(u, 0.35, 0.5))
        snow(a, u, 22)
        return a
    if j == 2:
        n = round(284 * seg(u, 0.05, 0.5))
        for i in range(763):
            x, y = 62 + 26.2 * (i % 34), 405 + 27 * (i // 34)
            on = i < n
            c = CORAL if on else mix(ICE, BG, 0.35)
            poly(a, [(x - 10, y + 10), (x, y - 11), (x + 10, y + 10)], c)
        put(a, 60, 145, f"{n}か所", 210, CORAL, 1, "l")
        put(a, 60, 305, "763か所のうち", 84, WHITE, 1, "l")
        k = int(u * 60) % 34
        ring(a, 62 + 26.2 * k, 405 + 27 * (k % 23), 26, WHITE, 5)
        return a
    if j == 3:
        q = seg(u, 0.05, 0.5)
        for i in range(100):
            x, y = 105 + 84 * (i % 10), 415 + 61 * (i // 10)
            on = i < 12 * q
            person(a, x, y + 26 + 3 * math.sin(u * 20 + i), 0.5, CORAL if on else mix(ICE, BG, 0.3))
        put(a, 60, 145, f"{round(12 * q)}%", 240, CORAL, 1, "l")
        put(a, 60, 318, "リフトが運べる人の数", 72, WHITE, seg(u, 0.15, 0.3), "l")
        note(a, "リフトの力の合計を100人で表した", 60, 1040)
        return a
    if j == 4:
        k = 1.45
        for x, h, c, name, t0 in ((290, 333, MINT, "続いた所", 0.03), (720, 197, CORAL, "閉じた所", 0.28)):
            q = seg(u, t0, t0 + 0.22)
            slope(a, x, 850, 400, h * k * q + 2, mix(ICE, BG, 0.6), WHITE)
            put(a, x, 850 - h * k - 85, f"{h}m", 170, c, seg(u, t0 + 0.12, t0 + 0.24))
            put(a, x, 930, name, 100)
        line(a, [(60, 850), (930, 850)], GREY, 9, halo=False)
        t = (u * 1.3) % 1
        skier(a, 300 + 25 * math.sin(t * 14), 460 + 380 * t, 0.65)
        skier(a, 725 + 18 * math.sin(t * 14), 640 + 200 * t, 0.5, CORAL) if u > 0.5 else None
        note(a, "平均の値", 60, 1035)
        return a
    box(a, 0, 700, 1080, 1080, WHITE)
    for i in range(5):
        tree(a, 90 + 190 * i, 705, 1.3)
    x = 900 - 800 * seg(u, 0, 1)
    skier(a, x, 860, 2.0, CORAL)
    skier(a, x + 210, 880, 1.2, MINT)
    line(a, [(x + 330, 905), (1080, 905)], ICE, 9, halo=False)
    put(a, 490, 140, "初めて滑った所", 124)
    put(a, 490, 320, "残っている？", 140, MINT, seg(u, 0.2, 0.35))
    snow(a, u, 40)
    return a
