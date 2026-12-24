"""列車が走らなかった鉄道。根拠は projects/_ideas/railways-never-opened/research/findings.md と trial/lines.csv。"""

from kit import *

C_SUM = "自治体、国会、会計検査院の資料などを集計（一部は二次資料）"
C_YOBUKO = "会計検査院「平成13年度決算検査報告」"
C_TAKA = "高森町の案内（日本で最も美しい村連合）"
# 土台がほぼ出来た長さ km と、区間の真ん中あたりの経度、緯度
ROWS = [("美幸線", 57.5, 142.60, 44.72), ("名羽線", 22.9, 142.0, 44.31), ("興浜線", 20.5, 142.86, 44.66), ("白糠線", 0, 143.6, 43.25),
        ("芦別線", 12.6, 142.17, 43.57), ("佐久間線", 6.7, 137.82, 34.92), ("中津川線", 1.56, 137.78, 35.48), ("阪本線", 20.26, 135.71, 34.28),
        ("今福線", 3.0, 132.16, 34.88), ("岩日北線", 16.6, 131.95, 34.31), ("油須原線", 10.3, 130.85, 33.61), ("呼子線", 15.1, 129.92, 33.51),
        ("高千穂線", 9.0, 131.22, 32.77)]  # fmt: skip
assert len(ROWS) == 13 and round(sum(v[1] for v in ROWS)) == 196

WORKS = {
    "never-ran-total": dict(
        title="線路の土台まで造ったのに、列車が走らなかった鉄道は全部で何キロ？",
        sub="全国の鉄道 ｜ 国鉄の新しい路線",
        head="全部で何キロ？",
        lines=[
            ("土台まで造って、列車が走らなかった鉄道は、全部で何キロでしょうか？", "列車が走らない鉄道|全部で何キロ？", "模式図"),
            ("調べられた範囲で、およそ200キロ。全国に、13本ありました。", "およそ200キロ|全国に13本", C_SUM),
            ("最長は、北海道のびこうせん。57.5キロの土台ができました。", "北海道の美幸線|57.5キロの土台", "枝幸町の博物館「枝幸研究6」"),
            ("多くは1980年度から、利用が少ない線の工事が止まったのです。", "多くは1980年度から|工事が止まった", "運輸白書 昭和56年版"),
            ("でも、引き受ける会社ができた路線は、工事を進めて、開業しました。", "引き受ける会社が|できた線は開業", "運輸白書 昭和56年版、国会会議録"),
            ("使わなかった線路の土台は、こわすのに、いくらかかるでしょうか？", "線路の土台を壊すと|いくらかかる？", "模式図"),
        ],
        basis=["数え方", "1 節 (13 本、約 196 km。「資料で追えた分で約 200 km」)", "1 節、美幸線 (枝幸町の資料)", "国の数字 (運輸白書、1 日 4,000 人未満の路線) / lines.csv (13 本のうち 11 本は 1980 年か 1981 年、白糠線と芦別線は 1972 年に止まった)", "4 節 (止まったのに走った線は 7 本で約 286 km)", "6 節、呼子線 (もう 1 本で答える)"],
        note="長さの約3割（5本、57.6キロ）は二次資料だけ。「約200キロ」には必ず「調べられた範囲で」を付ける。",
        description=f"""国鉄と日本鉄道建設公団が戦後に工事をして、最後まで開業しなかった地方の新しい路線を数えました。線路の土台（盛り土、橋、トンネルなど）がほぼできた長さは、13本で約196キロです。戦争で止まった線、貨物の線、新幹線、私鉄は入れていません。

13本のうち、白糠線と芦別線の工事は、1972年に止まっていました。

長さの約3割は、公的な資料でなく、二次資料の数字です。長さの分からない線は0として数えたので、数え漏れもありえます。丸の場所は区間の真ん中あたりで、大きさは長さを表します。

出典・素材
美幸線　枝幸町「枝幸研究6」 https://www.esashi.jp/files/00000200/00000209/6-02.pdf
工事が止まった事情　運輸白書 昭和56年版 https://www.mlit.go.jp/hakusyo/transport/shouwa56/ind030303/frame.html
ほかの路線　会計検査院、国会会議録、浜田市の資料、日本建築学会技術報告集 30巻75号など
{S_PREF}""",
    ),
    "yobuko-demolition": dict(
        title="使わなかった鉄道の跡を3億円で売るのに、なぜ7億円もかかった？",
        sub="佐賀県唐津市 ｜ 呼子線の跡",
        head="なぜ7億円も？",
        lines=[
            ("鉄道の跡を、3億円で売るのに、なぜ、7億円もかかった？", "3億円で売る土地に|なぜ7億円？", C_YOBUKO),
            ("高い橋や、もりどなどを、取りのぞく工事が、必要だったからです。", "橋や盛り土を|取りのぞく工事", C_YOBUKO),
            ("よぶこ線は、唐津からよぶこへ向かう、およそ15キロの鉄道でした。", "唐津から呼子へ|約15キロの鉄道", f"{C_YOBUKO} ／ 線：{OSM}"),
            ("土台はできたのに、工事が止まり、列車は一度も走りませんでした。", "土台はできた|列車は走らない", C_YOBUKO),
            ("よぶこ線の跡のうち、およそ3キロは、農業の道に変わりました。", "跡の約3キロは|農業の道に", C_YOBUKO),
            ("あなたの街にも、使われなかった橋やトンネルが、残っているでしょうか？", "あなたの街にも|使われない橋はある？", "模式図"),
        ],
        basis=["6 節、呼子線 / 親の点検 (約 3 億 79 万円、約 7 億円)", "6 節 (高架橋や盛り土の撤去など)", "1 節、呼子線 (西唐津〜呼子 15.1 km)", "1 節、呼子線 (土台がほぼ出来た 15.1 km)", "5 節 (旧呼子町 約 1.9 km と旧鎮西町 約 1 km は農道)", "問いだけ"],
        note="約10億1652万円は、無償で譲った分も入れた全体の費用。3億円と並べて「3.4倍」と言わない。",
        description=f"""佐賀県の呼子線は、西唐津と呼子を結ぶ予定だった約15.1キロの鉄道です。線路の土台ができたところで工事が止まり、開業しませんでした。跡の土地のうち約12.2キロは、唐津市へ約3億79万円で売られました。そのための高い橋や盛り土の撤去などに、約7億円かかりました。残りは2つの町へ無償で譲られ、約3キロが農道になりました。

地図の線は、OpenStreetMap に残る跡の線で、一部だけです。橋の絵は模式図です。

出典・素材
費用と跡地　会計検査院「平成13年度決算検査報告」 https://report.jbaudit.go.jp/org/h13/2001-h13-0699-0.htm
線の形　{S_OSM}
{S_PREF}""",
    ),
    "takamori-tunnel-water": dict(
        title="熊本県の高森町では、なぜ鉄道のトンネルが水源になった？",
        sub="熊本県高森町 ｜ 高森トンネル",
        head="なぜ水源になった？",
        lines=[
            ("熊本県高森町では、なぜ、鉄道のトンネルが、水源になった？", "鉄道のトンネルが|なぜ水源に？", "模式図"),
            ("トンネルを掘っている途中で、大量の水が、噴き出したからです。", "掘る途中で|大量の水が出た", C_TAKA),
            ("噴き出した水は、1分間に、36トンもありました。", "1分間に|36トンの水", C_TAKA),
            ("家のお風呂なら、1分間で、およそ180杯分になる量です。", "お風呂なら|1分で約180杯", "お風呂1杯を200リットルとした計算"),
            ("鉄道は完成せず、列車の代わりに、水が、町を支えています。", "列車は来なかった|水が町を支える", C_TAKA),
            ("あなたの家の水道の水は、どこから、流れてくるのでしょうか？", "あなたの家の水|どこから来る？", "模式図"),
        ],
        basis=["5 節 (高千穂線の高森トンネル、水源と公園)", "雑学 6 章 (入り口から約 2 km の所で水が噴き出した)", "雑学 6 章 (毎分 36 トン)", "計算: 36,000 L ÷ 200 L = 180", "1 節、高千穂線 (掘った約 2 km) / 5 節 (いまは町の水源)", "問いだけ"],
        note="",
        description=f"""熊本県の高森町と宮崎県の高千穂町を結ぶ鉄道のために掘られていた高森トンネルで、入り口から約2キロの所から、毎分36トンの水が噴き出しました。鉄道は完成せず、トンネルの水は町の水源になりました。

お風呂の数は、1杯を200リットルとして計算しました。トンネルと山の絵は模式図です。

出典・素材
高森トンネル　高森町の案内（日本で最も美しい村連合） https://utsukushii-mura.jp/villages/takamori/""",
    ),
}


def track_base(a, y, gone=0.0, u=0.0):
    """線路の無い高い橋。gone は左から取りのぞいた割合。"""
    for i in range(6):
        x = 90 + 175 * i
        if (i + 0.6) / 6 > gone:
            box(a, x - 26, y, x + 26, 900, GREY)
    x0 = 1080 * gone
    box(a, x0, y - 44, 1080, y + 6, mix(GREY, WHITE, 0.25))


def never_ran_total(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 900, 1080, 1080, GREEN)
        track_base(a, 560)
        for i in range(3):
            x = (380 * i + 260 * u) % 1180 - 60
            tree(a, 1080 - x, 960, 1.0)
        put(a, 490, 150, "何キロ？", 210, WHITE)
        ask(a, 490, 400, 210, CORAL, seg(u, 0.2, 0.35), u)
        put(a, 490, 720, "列車が来ない", 120, WHITE, seg(u, 0.1, 0.22))
        note(a)
        return a
    if j == 1:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        for i, (n, km, x, y) in enumerate(sorted(ROWS, key=lambda v: -v[3])):
            q = seg(u, 0.02 + 0.03 * i, 0.1 + 0.03 * i)
            if q > 0:
                p = xy(cam, (x, y))
                r_ = max(9, 7.2 * math.sqrt(km)) * q
                dot(a, *p, r_, CORAL)
                ring(a, *p, r_ + 10 + 6 * math.sin(u * 20 + i), CORAL, 4)
        number(a, u, 200, "", y=170, size=190, x=300, color=CORAL, pre="約")
        put(a, 60, 340, "キロ", 130, WHITE, 1, "l")
        put(a, 940, 920, "13本", 170, WHITE, seg(u, 0.35, 0.47), "r")
        return a
    if j == 2:
        cam = drift(fit(140.2, 42.6, 145.6, 45.6, (30, 190, 950, 980)), u, 0.05)
        a = land(cam)
        p = xy(cam, (142.60, 44.72))
        e = [xy(cam, (142.52, 44.47)), xy(cam, (142.58, 44.94))]
        line(a, e, CORAL, 24, seg(u, 0.05, 0.4))
        pulse(a, p, u, WHITE, 96)
        put(a, 60, 110, "美幸線", 150, WHITE, 1, "l")
        number(a, u, 57.5, "km", y=880, size=250, color=CORAL, form=".1f", x=560)
        note(a, "線は目安の位置", 60, 1030)
        return a
    if j == 3:
        a = blank()
        put(a, 490, 160, "1980年度", 200, WHITE)
        q = seg(u, 0.25, 0.45)
        rows = 5
        for i in range(rows):
            y = 370 + 125 * i
            f = min(u / 0.3, 1) * (0.35 + 0.1 * ((i * 2) % 5))
            line(a, [(60, y), (920, y)], LAND, 20, halo=False)
            line(a, [(60, y), (60 + 860 * max(f, 0.01), y)], mix(MINT, GREY, q), 34, halo=False)
            if q > 0:
                cross(a, 60 + 860 * f + 40, y, 34 + 3 * math.sin(u * 22 + i), CORAL, q, 14)
        note(a)
        return a
    if j == 4:
        a = blank()
        for i, (name, ok) in enumerate((("会社ができた", 1), ("できなかった", 0))):
            y = 430 + 430 * i
            q = seg(u, 0.05 + 0.25 * i, 0.25 + 0.25 * i)
            put(a, 60, y - 230, name, 116, MINT if ok else GREY, 1, "l")
            box(a, 0, y, 1080, y + 22, GREY)
            for x in range(20, 1080, 90):
                box(a, x, y + 22, x + 40, y + 48, BROWN if ok else LAND)
            if ok:
                x = -120 + 1500 * ((u * 0.9) % 1)
                for k in range(3):
                    box(a, x - 230 * k - 215, y - 125, x - 230 * k, y - 8, MINT)
                    for m in range(3):
                        box(a, x - 230 * k - 190 + 62 * m, y - 100, x - 230 * k - 148 + 62 * m, y - 55, BG)
            elif q > 0:
                tree(a, 760, y + 6, 0.9 * q)
                tree(a, 880, y + 6, 1.1 * q)
                put(a, 330, y - 85, "列車は来ない", 96, WHITE, q)
        note(a)
        return a
    a = blank()
    box(a, 0, 900, 1080, 1080, BROWN)
    track_base(a, 620)
    sw = 22 * math.sin(u * 14)
    box(a, 700, 200, 726, 600, WHITE)  # 橋の上のクレーンと、鉄の球
    line(a, [(712, 210), (470, 210)], WHITE, 18, halo=False)
    line(a, [(475, 210), (475 + sw, 470)], WHITE, 6, halo=False)
    dot(a, 475 + sw, 500, 46, CORAL)
    put(a, 60, 110, "いくらかかる？", 124, WHITE, 1, "l")
    ask(a, 250, 380, 300, WHITE, seg(u, 0.2, 0.35), u)
    note(a)
    return a


@lru_cache(1)
def yobuko():
    return [np.array(g) for n, g in json.loads((HERE / "out/data/railways-never-opened-yobuko.json").read_text()) if n == "呼子線跡"]


def yobuko_demolition(j, u):
    if j == 0:
        a = blank()
        vbars(a, u, [("売る値段", 3, "3億円", MINT), ("費用", 7, "7億円", CORAL)], top=440, size=150, word=84, end=0.5, width=260)
        put(a, 60, 120, "鉄道の跡", 130, WHITE, 1, "l")
        ask(a, 265, 380, 250, WHITE, seg(u, 0.45, 0.6), u)
        return a
    if j == 1:
        a = blank()
        box(a, 0, 900, 1080, 1080, BROWN)
        g = 0.05 + 0.8 * seg(u, 0.1, 0.95)
        track_base(a, 520, g)
        x = 1080 * g
        for i in range(7):  # くずれた石
            dot(a, x - 40 - 34 * i, 890 - 12 * (i % 3), 20 + 5 * (i % 3), GREY)
        k = 26 * math.sin(u * 30)
        base = min(x - 20, 880)
        box(a, base - 210, 820, base - 40, 890, CORAL)  # ショベルカー
        for d in (-190, -125, -60):
            dot(a, base + d, 895, 22, WHITE, 5)
        line(a, [(base - 90, 820), (base - 40, 640 + k / 2), (base + 40, 590 + k)], CORAL, 26, halo=False)
        put(a, 490, 150, "取りのぞく工事", 126, WHITE)
        put(a, 490, 340, "約7億円", 170, CORAL, seg(u, 0.3, 0.42))
        note(a)
        return a
    if j == 2:
        cam = drift(fit(129.80, 33.40, 130.06, 33.60, (30, 170, 950, 960)), u, 0.05)
        a = land(cam)
        s, e = (129.9425, 33.4931), (129.8936, 33.543)
        p = xy(cam, np.array([s, (129.9417, 33.5273), (129.9322, 33.5325), (129.9136, 33.5367), e]))
        line(a, p, GREY, 12, 1, DASH)
        for g in yobuko():
            line(a, xy(cam, g), CORAL, 20)
        run(a, p, (u * 1.5) % 1, WHITE, 0.08, 14)
        pin(a, p[0], "西唐津", 45, 20, 110, WHITE)
        pin(a, p[-1], "呼子", -45, -10, 120, WHITE)
        number(a, u, 15, "km", y=170, size=230, color=CORAL, pre="約")
        note(a, "点線は目安の道筋")
        return a
    if j == 3:
        a = blank()
        box(a, 0, 900, 1080, 1080, GREEN)
        track_base(a, 560)
        for i in range(12):
            x = 50 + 90 * i
            poly(a, [(x - 13, 516), (x + 13, 516), (x + 9 * math.sin(u * 15 + i), 516 - 60 * seg(u, 0.03 * i, 0.3 + 0.03 * i) - 2)], GREEN)
        put(a, 490, 150, "列車は 0本", 185, CORAL, seg(u, 0.25, 0.4))
        put(a, 490, 330, "土台はできた", 130, WHITE)
        for i in range(2):
            x = (u * 420 + 560 * i) % 1200 - 60
            car(a, x, 975, 0.8, WHITE)
        note(a)
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.1, 0.45)
        line(a, [(80, 330), (920, 330)], GREY, 44, halo=False)
        line(a, [(80, 330), (80 + 840 * 2.9 / 15.1 * max(q, 0.02), 330)], MINT, 44, halo=False)
        put(a, 490, 130, "約3キロが農道", 134, MINT)
        put(a, 940, 440, "全部で約15キロ", 84, GREY, 1, "r")
        box(a, 0, 560, 1080, 1080, mix(GREEN, BG, 0.4))
        for i in range(9):
            for k in range(4):
                if k != 1:
                    y = 610 + 125 * k
                    h = 34 + 6 * math.sin(u * 16 + i + k)
                    poly(a, [(60 + 118 * i - 26, y), (60 + 118 * i + 26, y), (60 + 118 * i, y - h)], GREEN)
        box(a, 0, 660, 1080, 790, GREY)
        x = -120 + 1240 * u
        box(a, x - 95, 640, x + 20, 740, CORAL)  # トラクター
        box(a, x + 20, 675, x + 95, 740, CORAL)
        box(a, x - 78, 655, x - 5, 695, BG)
        dot(a, x - 50, 748, 44, WHITE)
        dot(a, x + 68, 762, 28, WHITE)
        return a
    a = blank()
    box(a, 0, 900, 1080, 1080, LAND)
    for i in range(5):
        house(a, 110 + 190 * i, 990, 0.95)
    box(a, 0, 600, 1080, 650, GREY)
    for x in (150, 490, 830):
        box(a, x - 28, 650, x + 28, 900, GREY)
    q = 0.5 + 0.5 * math.sin(u * 16)
    line(a, [(0, 590), (1080, 590)], mix(BG, CORAL, q), 10, 1, DASH, halo=False)
    ask(a, 490, 400, 330, WHITE, seg(u, 0.15, 0.3), u)
    put(a, 490, 130, "あなたの街の橋", 124, WHITE)
    note(a)
    return a


def bore(a, x1, y=690, h=130, wet=0.0, u=0.0):
    """山と、左から x1 まで掘ったトンネルの断面。wet は水の割合。"""
    mountain(a, 560, 820, 1500, 560, GREEN)
    box(a, 0, 818, 1080, 1080, BROWN)
    box(a, 0, y - h / 2, x1, y + h / 2, BG)
    if wet > 0:
        x = np.linspace(0, x1, 60)
        top = y + h / 2 - (h - 16) * wet + 6 * np.sin(x / 30 + u * 40)
        poly(a, np.vstack([np.stack([x, top], 1), [(x1, y + h / 2), (0, y + h / 2)]]), WATER)


def takamori_tunnel_water(j, u):
    a = blank()
    if j == 0:
        mountain(a, 490, 880, 1500, 780, GREEN)
        t = np.linspace(math.pi, 2 * math.pi, 40)
        for r_, c in ((262, GREY), (205, BG)):
            poly(a, np.vstack([[(490 - r_, 880)], np.stack([490 + r_ * np.cos(t), 690 + r_ * np.sin(t)], 1), [(490 + r_, 880)]]), c)
        box(a, 0, 878, 1080, 1080, BROWN)
        waves(a, 900, u, h=10)
        poly(a, [(330, 850), (650, 850), (730, 960), (250, 960)], WATER)
        for k in range(4):
            y = 850 + 110 * ((u * 1.5 + k / 4) % 1)
            line(a, [(400, y), (580, y)], ICE, 7, halo=False)
        put(a, 490, 110, "熊本県高森町", 130, WHITE)
        ask(a, 490, 680, 300, WHITE, seg(u, 0.2, 0.35), u)
        return a
    if j == 1:
        d = seg(u, 0, 0.35)
        w = seg(u, 0.38, 0.75)
        x1 = 200 + 420 * d
        bore(a, x1, wet=0.75 * w, u=u)
        for i in range(3):
            if w < 0.3:
                person(a, x1 - 70 - 75 * i, 752 + 5 * math.sin(u * 40 + i), 0.72)
        if w > 0:
            for k in range(9):
                f = (u * 3 + k / 9) % 1
                dot(a, x1 - 240 * f, 650 + 90 * f * f + 26 * math.sin(k * 5), 15 * w, ICE, 0)
            for k in range(3):
                arrow(a, (x1 + 190, 610 + 75 * k), (x1 + 30, 640 + 45 * k), ICE, 15, w)
        put(a, 490, 130, "水が噴き出した", 126, ICE, seg(u, 0.38, 0.5))
        put(a, 490, 905, "高森トンネル", 120, WHITE)
        note(a, y=1040)
        return a
    if j == 2:
        n = int(36 * seg(u, 0.05, 0.5) + 0.01)
        for i in range(36):
            x, y = 88 + 92 * (i % 9), 560 + 112 * (i // 9) + (4 * math.sin(u * 22 + i) if i < n else 0)
            c = ICE if i < n else LAND
            dot(a, x, y + 10, 30, c, 0)
            poly(a, [(x - 27, y), (x + 27, y), (x, y - 50)], c)
        number(a, u, 36, "トン", y=250, size=340, color=ICE, end=0.5)
        put(a, 60, 80, "1分間に", 92, WHITE, 1, "l")
        return a
    if j == 3:
        q = seg(u, 0.05, 0.5)
        number(a, u, 180, "杯", y=190, size=300, color=ICE, pre="約")
        for i in range(12):
            x, y = 150 + 225 * (i % 4), 450 + 190 * (i // 4)
            g = seg(q * 12, i, i + 1)
            box(a, x - 92, y - 52, x + 92, y + 58, WHITE)
            box(a, x - 78, y - 40, x + 78, y + 44, BG)
            if g > 0:
                box(a, x - 78, y + 44 - 72 * g + 4 * math.sin(u * 24 + i), x + 78, y + 44, WATER)
        put(a, 490, 985, "1つの絵で15杯", 84, WHITE)
        return a
    if j == 4:
        mountain(a, 200, 850, 900, 560, GREEN)
        box(a, 0, 848, 1080, 1080, LAND)
        t = np.linspace(math.pi, 2 * math.pi, 30)
        for r_, c in ((112, GREY), (84, BG)):
            poly(a, np.vstack([[(210 - r_, 850)], np.stack([210 + r_ * np.cos(t), 780 + r_ * np.sin(t)], 1), [(210 + r_, 850)]]), c)
        q = seg(u, 0.1, 0.4)
        p = np.array([(210, 880), (940, 880)], float)
        line(a, p, WATER, 50, q, halo=False)
        for i, x in enumerate((480, 660, 840)):
            g = seg(u, 0.25 + 0.08 * i, 0.4 + 0.08 * i)
            house(a, x, 850, 1.2, mix(LAND, WHITE, g), mix(LAND, ICE, g))
        for k in range(4):
            if q > 0.9:
                run(a, p, (u * 1.5 + k / 4) % 1, ICE, 0.05, 11)
        put(a, 490, 140, "町の水源に", 180, ICE, seg(u, 0.2, 0.35))
        note(a)
        return a
    box(a, 220, 260, 700, 330, GREY)  # 蛇口
    box(a, 410, 170, 470, 270, GREY)
    box(a, 320, 140, 560, 185, CORAL)
    box(a, 630, 320, 710, 450, GREY)
    box(a, 0, 240, 230, 350, GREY)
    w = 26 + 4 * math.sin(u * 40)
    box(a, 670 - w, 450, 670 + w, 860, ICE)
    for k in range(4):
        y = 450 + 410 * ((u * 2.5 + k / 4) % 1)
        box(a, 670 - w, y, 670 + w, min(y + 34, 860), WHITE)
    box(a, 530, 780, 810, 1020, WHITE)
    box(a, 548, 780, 792, 1002, BG)
    box(a, 548, 1002 - 205 * (0.1 + 0.9 * u), 792, 1002, WATER)
    ask(a, 280, 660, 430, WHITE, seg(u, 0.1, 0.25), u)
    return a
