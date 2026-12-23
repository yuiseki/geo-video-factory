"""東京の高さ 31 m の話。根拠は projects/_ideas/tokyo-31m-what-if/research/ の findings.md と trivia.md。"""

from kit import *

C_PLT = "国土交通省 PLATEAU の建物の高さと階数から計算"
S_PLT = "建物の高さと階数　国土交通省 PLATEAU 建築物モデル（東京23区、2025年度）を加工"
HEIGHTS = (24, 96, 31, 150, 45, 12, 205, 28, 62, 31, 120, 38)  # 街並みの模式図 (m)

WORKS = {
    "tokyo-31m": dict(
        title="もしも東京のビルが31メートルまでなら、床はどれだけ減る？",
        sub="東京23区 ｜ 1970年までの高さ制限",
        head="どれだけ減る？",
        lines=[
            ("もしも東京のビルが31メートルまでなら、床はどれだけ減る？", "もしも東京のビルが|31mまでなら？", "画：模式図"),
            ("23区にある床の、およそ8分の1が、無くなります。", "23区の床の|約8分の1が消える", C_PLT),
            ("千代田区では、床の38パーセントが、31メートルより上にあります。", "千代田区は38%|杉並区は1%", C_PLT),
            ("いちばん多く消えるのは、会社ではなく、マンションなどの床です。", "いちばん消えるのは|マンションなどの床", f"{C_PLT}（渋谷区を除く）"),
            ("消えた床を街の外側に建てても、広がりは、1キロから2キロほどです。", "街の広がりは|1〜2kmだけ", f"{C_PLT} ／ 区の形：国勢調査"),
            ("では、昔の東京のビルは、なぜ31メートルでそろっていた？", "昔のビルはなぜ|31mでそろう？", "画：模式図"),
        ],
        basis=["題の問い", "結果 (1) 85.9 km2、12.5 %", "結果 (1) 千代田区 38.3 %、杉並区 1.1 %", "結果 (1) 共同住宅 33.1 km2、事務所 30.2 km2", "結果 (3) (b) 伸びは 0.94 km から 1.9 km", "百尺の由来 (別の回で答える)"],
        note="",
        description=f"""東京では1970年まで、住居地域の外の建物の高さは31mまでに制限されていました（1963年からは例外の地区もあります）。もしもその線がいまも残っていたら、23区の床の約12.5%、約86平方キロが消える計算です。数え方を変えると、9.5%から13.3%の間で動きます。

消えた床を、23区の外側に同じような密度の街を足して補うと、23区を円とみなした半径は約0.9kmから1.9km伸びます。床の量だけの計算で、道路や鉄道、働く場所は考えていません。用途ごとの広さは渋谷区を除いた値です。建物の高さには屋上の機械室なども含まれます。

出典・素材
{S_PLT}
高さ制限の廃止　国会会議録 1970年3月5日 参議院建設委員会 https://kokkai.ndl.go.jp/txt/106314149X00419700305/4
{S_PREF}""",
    ),
    "why-31m": dict(
        title="昔の東京のビルは、なぜ高さ31メートルでそろっていた？",
        sub="東京のビル ｜ 1919年から1970年",
        head="なぜそろっていた？",
        lines=[
            ("昔の東京のビルは、なぜ、高さ31メートルで、そろっていた？", "昔の東京のビル|なぜ31mでそろう？", "画：模式図"),
            ("1919年に、法律が住宅地の外を百尺までとしたからです。", "1919年の法律が|百尺までと決めた", "東京都『東京の都市づくり通史』"),
            ("百という数は、きりがよいだけで、物理的な根拠は、無かったそうです。", "百はきりのよい数|根拠は無かった", "都市計画論文集 40巻3号（2005年）にある、法律を作った一人の言葉"),
            ("1931年に、百尺は31メートルに、変わりました。", "1931年に百尺が|31mに変わった", "都市計画論文集 40巻3号（2005年）"),
            ("31メートルを超えるビルには、いまは、非常用エレベーターが必要です。", "31mの線は|いまの法律にもある", "建築基準法 第34条（e-Gov法令検索） ／ 画：模式図"),
            ("もしもこの制限が残っていたら、東京の床は、どれだけ減る？", "制限が残っていたら|床はどれだけ減る？", "画：模式図"),
        ],
        basis=["trivia 百尺の由来", "trivia 百尺の由来 1919 年の市街地建築物法", "trivia 百尺の由来 (内田祥三、論文の本文)", "trivia 百尺の由来 1931 年の改正", "trivia 31 m の線は今も法律にある", "結果 (1) (別の回で答える)"],
        note="",
        description="""1919年（大正8年）の市街地建築物法は、建物の高さを、住居地域で65尺まで、その外で100尺までと決めました。1931年の改正で、65尺は20m、100尺は31mに書き換えられています。100尺は約30.3mです。

法律を作った一人の内田祥三は、100という数はきりのよい数で、物理的な根拠は無いと述べたと、2005年の論文が伝えています。

高さの制限は1970年の改正で廃止されました。同じ改正で、31mを超える建物には原則として非常用エレベーターが必要になりました。例外の決まりもあります。消防法も、31mを超える建物を高層建築物としています。

出典・素材
1919年の法律　東京都『東京の都市づくり通史』 https://www.toshiseibi.metro.tokyo.lg.jp/keikaku_chousa_singikai/pdf/tokyotoshizukuri/2_01.pdf
百尺の由来　諸星・加藤、都市計画論文集 40巻3号 https://doi.org/10.11361/journalcpij.40.3.265
いまの決まり　建築基準法 https://laws.e-gov.go.jp/law/325AC0000000201 ／ 消防法 https://laws.e-gov.go.jp/law/323AC1000000186""",
    ),
}


def skyline(a, u, k=3.2, base=940, cut_=0.0, above=CORAL, below=GREY):
    """高さ 31 m の線と街並み。cut_ が 1 で、線より上が消える。1 m が k 画素。"""
    y31 = base - 31 * k
    for i, h in enumerate(HEIGHTS):
        x, w = 45 + 82 * i, 68
        t = base - h * k
        if h > 31:
            lift = 260 * cut_
            c = mix(above, BG, cut_)
            if cut_ < 0.98:
                box(a, x - w / 2, t - lift, x + w / 2, y31 - lift, c)
                for m in range(int((y31 - t) // 40)):
                    box(a, x - 20, t - lift + 14 + 40 * m, x + 20, t - lift + 32 + 40 * m, mix(c, BG, 0.4))
        box(a, x - w / 2, max(t, y31), x + w / 2, base, below)
        for m in range(int((base - max(t, y31)) // 34)):
            box(a, x - 22, max(t, y31) + 12 + 34 * m, x + 22, max(t, y31) + 26 + 34 * m, BG)
    box(a, 0, base, 1080, 1080, LAND)
    return y31


def row31(a, u, base=930, h=430, n=6, rise=1.0, tint=HIGH):
    """高さのそろった昔のビル。"""
    for i in range(n):
        q = seg(rise, i / n * 0.6, i / n * 0.6 + 0.4)
        w = 900 / n
        x0, t = 45 + w * i, base - h * q
        box(a, x0 + 5, t, x0 + w - 5, base, (tint, "#c9b8ae")[i % 2])
        box(a, x0 - 1, t, x0 + w + 1, t + 20, "#5d5b62")
        for k in range(int((h * q - 90) // 50)):
            for m in range(3):
                c = CORAL if (i * 5 + k * 3 + m + int(u * 6)) % 11 == 0 else "#5d5b62"
                box(a, x0 + 24 + (w - 48) / 3 * m + 4, t + 44 + 50 * k, x0 + 24 + (w - 48) / 3 * (m + 1) - 4, t + 74 + 50 * k, c)
    box(a, 0, base, 1080, 1080, LAND)


def tokyo_31m(j, u):
    if j == 0:
        a = blank()
        y = skyline(a, u)
        line(a, [(0, y), (1080, y)], MINT, 12, max(seg(u, 0.1, 0.45), 0.01))
        put(a, 60, y - 60, "31m", 110, MINT, seg(u, 0.1, 0.25), "l")
        put(a, 490, 130, "もしも31mまで", 124, WHITE)
        for i in range(2):
            car(a, (200 + 520 * i + 420 * u) % 1100, 1040, 0.8, (CORAL, ICE)[i])
        return a
    if j == 1:
        a = blank()
        y = skyline(a, u, cut_=seg(u, 0.05, 0.45))
        line(a, [(0, y), (1080, y)], MINT, 12)
        put(a, 490, 200, "約 1/8", 270, CORAL, seg(u, 0.25, 0.42))
        for i in range(8):
            q = seg(u, 0.35 + 0.02 * i, 0.45 + 0.02 * i)
            if q > 0:
                box(a, 92 + 102 * i, 420 + 6 * math.sin(u * 16 + i), 92 + 102 * i + 86 * max(q, 0.02), 520 + 6 * math.sin(u * 16 + i), CORAL if i == 0 else GREY)
        put(a, 490, 620, "23区の床", 100, WHITE, seg(u, 0.4, 0.5))
        return a
    if j == 2:
        a = blank()
        put(a, 490, 90, "31mより上にある床", 96, WHITE)
        rows = [("千代田", 38.3, "38%", CORAL), ("港", 35.3, "35%", GREY), ("新宿", 20.9, "21%", GREY), ("杉並", 1.1, "1%", MINT)]
        vbars(a, u, rows, base=880, top=350, width=170, size=92, word=88)
        for i in range(3):
            person(a, 154 + 222 * i, 870 - 9 * abs(math.sin(u * 16 + i)), 0.9, BG)
        return a
    if j == 3:
        a = blank()
        put(a, 490, 100, "消える床の広さ", 108, WHITE)
        rows = [("マンション", 33.1, "33km²", MINT), ("事務所", 30.2, "30km²", GREY)]
        hbars(a, u, rows, y0=290, step=330, h=130, size=120, word=84)
        for i in range(4):
            person(a, 150 + 150 * i, 470 - 8 * abs(math.sin(u * 16 + i)), 0.85, BG)
        return a
    if j == 4:
        cam = drift(fit(139.45, 35.45, 140.05, 35.92, (30, 130, 950, 960)), u, 0.04)
        a = land(cam)
        c = (139.7528, 35.6852)
        p0 = xy(cam, around(c, 14.47))
        q = seg(u, 0.25, 0.5)
        poly(a, xy(cam, around(c, 14.47 + 1.9 * q)), CORAL, 0.75)
        poly(a, p0, "#5d5b62")
        line(a, p0, WHITE, 8, halo=False)
        put(a, 490, 540, "23区の広さ", 84, WHITE)
        m = xy(cam, c)
        put(a, 490, 100, "広がりは1〜2km", 116, CORAL, seg(u, 0.35, 0.48))
        for t in (0.3, 1.9, 3.5, 5.1):
            r0 = np.hypot(*(p0[0] - m))
            d = np.array([math.cos(t), math.sin(t)])
            arrow(a, m + d * r0 * 0.72, m + d * r0 * (0.98 + 0.03 * math.sin(u * 20)), WHITE, 13, seg(u, 0.2, 0.35))
        note(a, "23区を円とみなした図", y=1035)
        return a
    a = blank()
    row31(a, u, 930, 470)
    line(a, [(20, 455), (960, 455)], MINT, 14, max(seg(u, 0, 0.35), 0.01))
    put(a, 490, 350, "31m", 150, MINT)
    ask(a, 490, 170, 230, WHITE, 1, u)
    return a


def why_31m(j, u):
    if j == 0:
        a = blank()
        row31(a, u, 930, 560, 5, 0.45 + 0.55 * seg(u, 0, 0.25))
        line(a, [(20, 362), (960, 362)], MINT, 14, max(seg(u, 0.15, 0.45), 0.01))
        ask(a, 490, 190, 300, WHITE, seg(u, 0.1, 0.25), u)
        put(a, 490, 1005, "昔の東京のビル", 96, WHITE)
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.1, 0.45)
        box(a, 0, 960, 1080, 1080, LAND)
        for i in range(3):
            h = 330 + 200 * min(1.25, 0.6 + q)
            building(a, 480 + 190 * i, 960, 150, min(h + 60 * i, 580), GREY, ICE)
        box(a, 370, 330, 960, 372, CORAL)
        put(a, 660, 250, "ここまで", 110, CORAL, seg(u, 0.3, 0.45))
        box(a, 150, 375, 230, 960, HIGH)  # ものさし
        for i in range(11):
            y = 960 - 58.5 * i
            line(a, [(150, y), (150 + (80 if i % 5 == 0 else 45), y)], "#5d5b62", 8, halo=False)
        dot(a, 190, 960 - 585 * q, 26, CORAL)
        put(a, 60, 110, "1919年", 150, WHITE, 1, "l")
        put(a, 190, 300, "百尺", 130, MINT, seg(u, 0.2, 0.35))
        for i in range(2):
            person(a, 640 + (150 * i + 260 * u) % 300, 1040 - 7 * abs(math.sin(u * 22 + i)), 0.8, (ICE, WHITE)[i])
        note(a, "尺は昔の長さ。百尺は約30m", y=1025)
        return a
    if j == 2:
        a = blank()
        g = 0.5 + 0.5 * seg(u, 0, 0.15)
        put(a, 490, 330 + 8 * math.sin(u * 16), "100", 430, MINT, g)
        put(a, 490, 640, "きりのよい数", 140, WHITE, seg(u, 0.15, 0.3))
        q = seg(u, 0.45, 0.6)
        box(a, 60, 780, 60 + 860 * max(q, 0.01), 970, LAND)
        put(a, 90, 875, "物理的な根拠", 104, WHITE, q, "l")
        cross(a, 850, 875, 62 + 4 * math.sin(u * 22), CORAL, seg(u, 0.55, 0.68), 24)
        return a
    if j == 3:
        a = blank()
        put(a, 490, 110, "1931年", 150, WHITE)
        k = 21.5
        for x, m, name, c, t in ((260, 30.3, "百尺", ICE, 0.0), (700, 31, "31m", MINT, 0.3)):
            q = seg(u, t, t + 0.22)
            box(a, x - 75, 930 - m * k * max(q, 0.02), x + 75, 930, c)
            for i in range(int(m * q)):
                y = 930 - k * (i + 1)
                line(a, [(x - 75, y), (x - 75 + (70 if (i + 1) % 10 == 0 else 34), y)], BG, 6, halo=False)
            put(a, x + (170 if x < 400 else 0), 860 if x < 400 else 1000, name, 130, c, seg(q, 0.3, 0.8)) if x > 400 else put(a, x, 1000, name, 130, c, seg(q, 0.3, 0.8))
        arrow(a, (375, 600 + 5 * math.sin(u * 18)), (590, 600 + 5 * math.sin(u * 18)), WHITE, 26, seg(u, 0.25, 0.45))
        return a
    if j == 4:
        a = blank()
        box(a, 0, 980, 1080, 1080, LAND)
        box(a, 260, 170, 620, 980, GREY)
        for i in range(9):
            for m in (0, 2):
                box(a, 285 + 110 * m, 200 + 86 * i, 365 + 110 * m, 246 + 86 * i, ICE if (i + m) % 3 else WHITE)
        box(a, 392, 185, 488, 980, BG)  # エレベーターの通り道
        q = 0.5 - 0.5 * math.cos(u * 8)
        y = 880 - 640 * q
        line(a, [(440, 185), (440, y)], WHITE, 6, halo=False)
        box(a, 400, y, 480, y + 96, CORAL)
        person(a, 440, y + 92, 0.55, WHITE)
        line(a, [(150, 560), (940, 560)], MINT, 14, max(seg(u, 0, 0.25), 0.01))
        put(a, 940, 480, "31m", 130, MINT, seg(u, 0.05, 0.2), "r")
        put(a, 935, 710, "非常用", 96, WHITE, seg(u, 0.2, 0.35), "r")
        put(a, 940, 90, "31mを超えるビル", 96, WHITE, 1, "r")
        note(a, "模式図。例外の決まりもある", y=1035)
        return a
    a = blank()
    y = skyline(a, u)
    f = 0.5 + 0.5 * math.sin(u * 10)
    box(a, 0, 300, 1080, y, BG, 0.75 * f)
    line(a, [(0, y), (1080, y)], MINT, 12)
    put(a, 490, 120, "31mより上は？", 124, WHITE)
    ask(a, 490, 470, 380, WHITE, 1, u)
    return a
