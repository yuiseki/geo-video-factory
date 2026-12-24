"""いちばん高い所にある街。根拠は projects/_ideas/highest-towns/research/findings.md。"""

from kit import *

C_TOWN = f"人口：2020年の国勢調査 ／ {C_GSI}"
S_TOWN = """人口　総務省統計局「令和2年国勢調査」 https://www.e-stat.go.jp/
標高　国土地理院の標高タイルを加工 https://maps.gsi.go.jp/development/ichiran.html"""
S_JMA = "気温　気象庁「過去の気象データ」平年値（1991〜2020年） https://www.data.jma.go.jp/stats/etrn/"

WORKS = {
    "highest-town": dict(
        title="日本でいちばん高い所にある街は、標高何メートル？",
        sub="全国の街を標高で並べた",
        head="一番高い街は？",
        lines=[
            ("日本でいちばん高い所にある街は、標高何メートルなのでしょう？", "日本で一番高い街|標高何メートル？", C_TOWN),
            ("およそ1170メートルです。群馬県にある、草津温泉の街でした。", "およそ1170m|群馬県の草津温泉", C_TOWN),
            ("千人より多くの人が、集まって住む街を、全国で比べた結果です。", "千人以上が集まる|街だけで比べた", C_TOWN),
            ("平均気温は7.6度で、北海道の札幌市より、寒い街です。", "平均気温7.6度|札幌市より寒い", "気温：気象庁の平年値（1991〜2020年）"),
            ("標高1000メートルより上に住む人は、日本の2000人に1人だけです。", "1000mより上には|2000人に1人", C_TOWN),
            ("では、標高1000メートルより上に、住む人が、いちばん多い県は？", "1000mより上の人|一番多い県は？", C_TOWN),
        ],
        basis=["結果 (街の一覧)", "結果 (草津 約1,170m)", "方法と結果 (4,106人。1km2に1,000人以上の所が続くまとまり)", "雑学の候補 (草津7.6度、札幌9.2度)", "結果 (63,497人)", "結果 (長野県。1,000mより上の人の約6割)"],
        note="hot-spring-town-ranking も草津が主役なので、続けて出さない。",
        description=f"""人が1平方キロあたり1000人以上の濃さで続いて住み、合わせて1000人を超える所を「街」と数えると、いちばん高いのは群馬県の草津温泉の街でした。住む人は約4100人、その真ん中の人の家の標高が約1170メートルです。1平方キロあたり300人まで条件をゆるめても、1位は草津で変わりません。もっと小さな集落なら、さらに高い所にもあります。標高1000メートルより上に住む人は、全国で約6万3千人です。山の絵は模式図です。

出典・素材
{S_TOWN}
{S_JMA}
{S_PREF}""",
    ),
    "besshi-town": dict(
        title="標高1000メートルの山に、なぜ1万2千人の町があった？",
        sub="愛媛県新居浜市 ｜ 旧別子",
        head="山の上の大きな町",
        lines=[
            ("愛媛県の標高1000メートルの山に、なぜ、1万2千人もいたのでしょう？", "標高1000mの山に|なぜ1万2千人？", "出典：別子銅山記念館"),
            ("銅が、とれたからです。別子銅山で働く人たちの、町でした。", "銅がとれたから|別子銅山の町", "出典：別子銅山記念館"),
            ("いちばん多いころの人数で、谷に散らばる集落の、合計です。", "谷に散らばる|集落の合計", "出典：別子銅山記念館"),
            ("千人以上の街でいちばん高い、草津温泉の人口の、およそ3倍です。", "千人以上で最も高い|草津温泉の約3倍", "出典：別子銅山記念館 ／ 2020年の国勢調査"),
            ("1916年、銅を掘る本部は、低いトーナルへ、移りました。", "1916年に本部が|低い東平へ移った", "出典：別子銅山記念館"),
            ("では、岩手県の山の上にあった松尾鉱山には、何人が住んでいたでしょう？", "岩手県の松尾鉱山|何人の町だった？", C_PREF),
        ],
        basis=["昔の街 (旧別子、標高約1,000〜1,300m)", "昔の街 (別子銅山記念館「大規模な山岳都市」)", "昔の街のまとめと親の点検 (散らばる集落の合計)", "結果 (草津4,106人。12,000人は約2.9倍)", "昔の街 (1916年に東平、約750mへ)", "昔の街 (松尾鉱山15,000人)"],
        note="highest-town の答え (草津) が台詞3に出るので、highest-town より後に出す。東平の読みは「とうなる」。",
        description=f"""愛媛県新居浜市の山の中、標高およそ1000から1300メートルの所に、別子銅山の町がありました。別子銅山記念館によると、最盛期の人口は約1万2千人です。これは谷に散らばる集落の合計で、草津温泉の約4100人（人が続いて住む街のまとまり）とは、数え方が同じではありません。1916年に採鉱の本部は、標高およそ750メートルの東平（とうなる）へ移りました。山と町の絵は模式図です。

出典・素材
別子銅山記念館 https://besshidozan-museum.jp/about
松尾鉱山　観光庁 多言語解説文データベース https://www.mlit.go.jp/tagengo-db/R1-01090.html
{S_TOWN}
{S_PREF}""",
    ),
    "kusatsu-winter": dict(
        title="草津温泉の宿は、なぜ昔、冬になると閉まった？",
        sub="群馬県草津町 ｜ 冬住みのならわし",
        head="冬は宿が休み？",
        lines=[
            ("草津温泉の宿は、なぜ昔、冬になると、閉まったのでしょうか？", "草津温泉の宿は|なぜ冬に閉めた？", SKETCH),
            ("雪でお客が来ないので、多くの人が、ふもとの村へ降りたといわれています。", "雪で客が来ない|ふもとへ降りた", "出典：中之条町の博物館の展示を伝える記事"),
            ("宿を閉じたのは、旧暦の10月から4月まで、半年間といわれています。", "「冬住み」という|半年の暮らし", "出典：中之条町の博物館の展示を伝える記事"),
            ("冬に村へ降りる暮らしは、1897年まで、続いたといわれています。", "1897年まで|続いたという", "出典：中之条町の博物館の展示を伝える記事"),
            ("草津は山の上の街で、雪が、1メートル近く積もる冬もあります。", "山の上の草津|雪は1m近く積もる", "雪：気象庁の平年値（1991〜2020年）"),
            ("では、草津の街で働く人の、何割が、宿や食堂の仕事でしょう？", "働く人の何割が|宿や食堂の仕事？", "2020年の国勢調査"),
        ],
        basis=["街ができた理由 2 (旧暦10月8日に宿を閉じる)", "街ができた理由 2 (湯治客が雪で来なくなる。記事による) / 親の点検 (多くの人が降りた、と言う)", "街ができた理由 2 (旧暦10月8日から4月8日)", "親の点検 (記事の「1897（明治30）年まで」と一致)", "雑学の候補 (最深積雪の平年値99cm)", "街ができた理由 1 (宿泊と飲食49.7％)"],
        note="冬住みは、博物館の企画展を伝える記事までで、町誌や図録は読んでいない。「冬住み」の読みは確かめていないので、台詞では言わず、字だけ出す。最後の答えは約5割。",
        description=f"""標高およそ1200メートルの草津温泉では、旧暦の10月8日に宿を閉じ、多くの人がふもとの村へ降りて冬を過ごし、旧暦の4月8日に戻る「冬住み」という暮らしがあったといわれています。1897（明治30）年まで続いたと伝えられています。全員が降りたかどうかは確かめていません。草津の、1年でいちばん雪が深い日の積雪の平年値は99センチです。絵はすべて模式図です。

出典・素材
冬住み　中之条町歴史と民俗の博物館の企画展を伝える記事（2024年） https://kitakan-navi.jp/archives/204453
雪　気象庁「過去の気象データ」平年値（1991〜2020年） https://www.data.jma.go.jp/stats/etrn/
働く人　総務省統計局「令和2年国勢調査」 https://www.e-stat.go.jp/""",
    ),
}


def flakes(a, u, n=46, seed=2, top=0, bottom=1080, color=WHITE):
    """降る雪。"""
    g = np.random.default_rng(seed)
    x, y, r, v = g.uniform(0, 1080, n), g.uniform(0, 1, n), g.uniform(5, 11, n), g.integers(1, 3, n)
    for i in range(n):
        yy = top + (bottom - top) * ((y[i] + v[i] * u * 0.8) % 1)
        dot(a, (x[i] + 26 * math.sin(6 * u + i)) % 1080, yy, r[i], color, 0)


def steam(a, x, y, s=1.0, u=0.0):
    """湯気 3 本。"""
    for k in (-1, 0, 1):
        t = np.linspace(0, 1, 14)
        line(a, np.stack([x + k * 46 * s + 17 * s * np.sin(7 * t + 16 * u + k), y - 130 * s * t], 1), WHITE, max(4, int(13 * s)), halo=False)


def peak_y(x):
    """街のある高原と、そのふもと。"""
    return np.interp(x, [0, 330, 620, 1080], [960, 900, 520, 470])


def slope(a, color=GREEN):
    x = np.linspace(0, 1080, 100)
    poly(a, np.vstack([np.stack([x, peak_y(x)], 1), [(1080, 1080), (0, 1080)]]), color)


def scale(a, x, y0, y1, u, color=WHITE):
    line(a, [(x, y0), (x, y1)], color, 12, halo=False)
    for i in range(6):
        y = y0 + (y1 - y0) * i / 5
        line(a, [(x, y), (x + 40, y)], color, 9, halo=False)


def highest_town(j, u):
    a = blank()
    if j == 0:
        mountain(a, 640, 1080, 900, 800, GREEN, snow=True)
        scale(a, 90, 1040, 300, u)
        f = 0.5 + 0.45 * math.sin(u * 9)
        for i, (x, y) in enumerate(((410, 900), (540, 720), (700, 640), (800, 830))):
            house(a, x, y + 6 * math.sin(u * 18 + i), 1.0)
        arrow(a, (270, 1030 - 700 * f), (150, 1030 - 700 * f), CORAL, 22, 1)
        put(a, 60, 120, "標高は？", 160, WHITE, 1, "l")
        note(a, SKETCH, 930, 1024, "r")
        return a
    if j == 1:
        cam = drift(look("群馬県", area=(60, 330, 940, 1000)), u, 0.08)
        a = land(cam, {"群馬県": GREEN})
        p = xy(cam, (138.5985, 36.6218))
        pulse(a, p, u, CORAL, 60)
        dot(a, *p, 20, CORAL)
        put(a, p[0] + 60, p[1] + 105, "草津", 140, WHITE, 1, "l")
        put(a, *xy(cam, (139.1, 36.78)), "群馬県", 96, WHITE)
        number(a, u, 1170, "m", 150, 260, CORAL, end=0.35, unit_size=170)
        return a
    if j == 2:
        put(a, 60, 130, "1000人より多い街", 104, WHITE, 1, "l")
        slope(a)
        g = np.random.default_rng(5)
        for i in range(24):
            x, k = g.uniform(640, 960), g.uniform(0, 1)
            if i / 24 < seg(u, 0, 0.6) + 0.05:
                house(a, x, 600 + 330 * k, 0.55 + 0.3 * k)
        for i, x in enumerate((90, 250)):
            house(a, x, 985, 0.7, GREY, GREY)
        cross(a, 170, 760, 80, CORAL, seg(u, 0.55, 0.7))
        put(a, 170, 600, "小さい", 100, CORAL, seg(u, 0.55, 0.7))
        ring(a, 800, 760, 260 + 8 * math.sin(u * 20), MINT, 9)
        put(a, 640, 350, "約4100人", 140, MINT, seg(u, 0.3, 0.45))
        return a
    if j == 3:
        put(a, 490, 100, "1年の平均気温", 110, WHITE)
        vbars(a, u, [("草津", 7.6, "7.6度", MINT), ("札幌市", 9.2, "9.2度", GREY), ("東京", 15.8, "15.8度", CORAL)], top=340, size=112, word=100, end=0.55)
        flakes(a, u, 20, 4, 200, 860)
        return a
    if j == 4:
        g = 45  # 45 x 45 = 2025 個の点から 2000 個
        q = seg(u, 0.35, 0.5)
        n = int(2000 * min(1, 0.1 + u * 3))
        for i in range(n):
            a[330 + 15 * (i // g) : 338 + 15 * (i // g), 60 + 19 * (i % g) : 69 + 19 * (i % g)] = rgb(GREY)
        x, y = 60 + 19 * 22 + 4, 330 + 15 * 20 + 4
        dot(a, x, y, 13 + 20 * q, CORAL)
        ring(a, x, y, 70 + 14 * math.sin(u * 22), CORAL, 11)
        put(a, 490, 130, "2000人に1人", 150, CORAL, seg(u, 0.1, 0.2))
        return a
    cam = drift(look("長野県", "群馬県", "山梨県", "岐阜県", "静岡県", area=(60, 60, 920, 1020)), u, 0.08)
    names = ("長野県", "群馬県", "山梨県", "岐阜県", "静岡県", "栃木県")
    on = int(u * 18) % 6
    a = land(cam, {n: GREEN if i == on else HIGH for i, n in enumerate(names)})
    put(a, 60, 120, "1000mより上", 120, WHITE, 1, "l")
    put(a, 250, 940, "何県", 170, WHITE)
    ask(a, 560, 940, 200, WHITE, 1, u)
    return a


def tunnel(a, x, y, s=1.0):
    """銅山の坑道の入口。"""
    line(a, [(x - 80 * s, y), (x - 80 * s, y - 130 * s), (x + 80 * s, y - 130 * s), (x + 80 * s, y)], BROWN, int(30 * s), halo=False)
    box(a, x - 66 * s, y - 116 * s, x + 66 * s, y, BG)


def besshi_town(j, u):
    a = blank()
    if j == 0:
        mountain(a, 560, 1080, 1100, 860, GREEN)
        g = np.random.default_rng(8)
        for i in range(26):
            k = g.uniform(0.25, 0.8)
            house(a, 560 + g.uniform(-1, 1) * 480 * k, 260 + 760 * k + 5 * math.sin(u * 16 + i), 0.5 + 0.35 * k)
        put(a, 40, 110, "1万2千人", 150, CORAL, 1, "l")
        ask(a, 870, 320, 260, WHITE, seg(u, 0.2, 0.35), u)
        note(a, SKETCH, 60, 1024)
        return a
    if j == 1:
        poly(a, [(0, 1080), (0, 640), (300, 420), (560, 330), (1080, 560), (1080, 1080)], GREEN)
        tunnel(a, 560, 900, 1.9)
        line(a, [(560, 900), (1080, 1010)], GREY, 14, halo=False)
        f = (u * 1.3) % 1
        x, y = 580 + 420 * f, 895 + 88 * f
        poly(a, [(x - 60, y - 75), (x + 60, y - 75), (x + 44, y - 12), (x - 44, y - 12)], GREY)
        for d in (-32, 0, 32):
            dot(a, x + d, y - 84, 24, CORAL, 0)
        for d in (-28, 28):
            dot(a, x + d, y, 15, WHITE, 0)
        for i in range(3):
            person(a, 110 + 130 * i, 960 + 8 * math.sin(u * 24 + 2 * i), 1.1)
        put(a, 60, 150, "別子銅山", 170, WHITE, 1, "l")
        put(a, 940, 330, "銅", 200, CORAL, 1, "r")
        note(a, SKETCH, 60, 1040)
        return a
    if j == 2:
        a[:] = rgb(mix(GREEN, BG, 0.25))
        line(a, [(490, 1080), (520, 860), (450, 640), (540, 400), (500, 300)], WATER, 40, halo=False)
        for t in np.linspace(0, 1, 12):
            y = 300 + 780 * ((t + u * 0.8) % 1)
            x = np.interp(y, [300, 400, 640, 860, 1080], [500, 540, 450, 520, 490])
            line(a, [(x, y), (x, min(y + 26, 1080))], ICE, 7, halo=False)
        for i, (x, y) in enumerate(((220, 470), (780, 520), (230, 760), (800, 800), (330, 980), (690, 1000))):
            if seg(u, 0.05 * i, 0.05 * i + 0.1) > 0 or i == 0:
                for d, e in ((-75, 0), (0, -35), (75, 5)):
                    house(a, x + d, y + e, 0.62)
                ring(a, x, y - 45, 150 + 6 * math.sin(u * 18 + i), MINT, 6)
        put(a, 490, 140, "合計1万2千人", 142, CORAL, 1)
        note(a, SKETCH, 930, 250, "r")
        return a
    if j == 3:
        vbars(a, u, [("旧別子", 12000, "12000人", CORAL), ("草津温泉", 4106, "4106人", MINT)], base=840, top=300, size=130, word=112, width=250, end=0.5)
        for i in range(3):
            person(a, 185 + 80 * i, 810 + 8 * math.sin(u * 22 + i), 0.75, BG)
        person(a, 710, 820 + 8 * math.sin(u * 22), 0.75, BG)
        put(a, 710, 440, "約3倍", 130, WHITE, seg(u, 0.5, 0.65))
        note(a, "数え方は違う（旧別子は集落の合計）", 60, 1028)
        return a
    if j == 4:
        poly(a, [(0, 1080), (0, 400), (260, 400), (560, 800), (1080, 800), (1080, 1080)], GREEN)
        for x in (60, 170):
            house(a, x, 402, 0.8, GREY, GREY)
        for x in (680, 800, 920):
            house(a, x, 802, 0.95)
        f = seg(u, 0.05, 0.9)
        p = (np.interp(f, [0, 0.15, 0.75, 1], [230, 290, 560, 640]), np.interp(f, [0, 0.15, 0.75, 1], [400, 430, 795, 802]))
        person(a, p[0], p[1], 1.1, CORAL)
        put(a, 60, 150, "1916年", 180, WHITE, 1, "l")
        put(a, 790, 480, "東平", 170, MINT, seg(u, 0.25, 0.4))
        put(a, 790, 610, "とうなる", 76, WHITE, seg(u, 0.25, 0.4))
        note(a, SKETCH, 60, 1024)
        return a
    cam = drift(look("岩手県", area=(330, 60, 930, 1020)), u, 0.08)
    a = land(cam, {"岩手県": GREEN})
    p = xy(cam, (140.94, 39.94))
    pulse(a, p, u, CORAL, 60)
    dot(a, *p, 20, CORAL)
    put(a, 40, 150, "松尾鉱山", 140, WHITE, 1, "l")
    put(a, *xy(cam, (141.45, 39.45)), "岩手県", 100, WHITE)
    put(a, 60, 830, "何人", 190, WHITE, 1, "l")
    ask(a, 160, 560, 260, WHITE, 1, u)
    return a


def kusatsu_winter(j, u):
    a = blank()
    if j == 0:
        slope(a, mix(WHITE, BG, 0.3))
        off = seg(u, 0.15, 0.5)
        for i, (x, y) in enumerate(((650, 640), (790, 620), (930, 650), (700, 820), (850, 830))):
            q = seg(off, i / 6, i / 6 + 0.2)
            house(a, x, y, 1.15, mix(HIGH, GREY, q), mix(CORAL, GREY, q))
        flakes(a, u, 40)
        put(a, 50, 130, "草津温泉", 160, WHITE, 1, "l")
        ask(a, 260, 520, 330, WHITE, seg(u, 0.2, 0.35), u)
        note(a, SKETCH, 60, 1024)
        return a
    if j == 1:
        slope(a)
        for i, x in enumerate((700, 850, 980)):
            house(a, x, peak_y(x) + 14, 1.0, GREY, GREY)
        for i, x in enumerate((60, 170)):
            house(a, x, peak_y(x) + 12, 0.95)
        for i in range(5):
            f = np.clip(seg(u, 0.02, 0.95) * 1.25 - 0.09 * i, 0, 1)
            x = 660 - 430 * f + 34 * i * (1 - f) + 30 * i * f
            person(a, x, float(peak_y(x)) + 8 + 5 * abs(math.sin(u * 40 + i)), 0.85, CORAL if i == 0 else WHITE)
        put(a, 60, 700, "ふもとの村", 100, WHITE, seg(u, 0.35, 0.5), "l")
        put(a, 940, 260, "宿は休み", 120, ICE, 1, "r")
        note(a, SKETCH, 930, 1024, "r")
        return a
    if j == 2:
        put(a, 490, 120, "冬住み", 200, WHITE)
        c = (490, 640)
        for m in range(12):
            t0, t1 = math.radians(-90 + 30 * m + 2), math.radians(-90 + 30 * m + 28)
            month = m + 1
            winter = month >= 10 or month <= 3
            q = seg(u, 0.05, 0.4) * 6
            order = (month - 10) % 12
            on = winter and q > order
            t = np.linspace(t0, t1, 8)
            pts = np.vstack([np.stack([c[0] + 350 * np.cos(t), c[1] + 350 * np.sin(t)], 1), np.stack([c[0] + 205 * np.cos(t[::-1]), c[1] + 205 * np.sin(t[::-1])], 1)])
            poly(a, pts, ICE if on else HIGH)
        t = math.radians(-90 + 270 + 180 * min(1, u * 1.05))
        dot(a, c[0] + 278 * math.cos(t), c[1] + 278 * math.sin(t), 26, CORAL)
        put(a, *c, "半年", 160, ICE, seg(u, 0.3, 0.45))
        return a
    if j == 3:
        number(a, u, 1897, "年", 230, 320, MINT, form=".0f", start=-1, end=0.0, x=490, unit_size=170)
        put(a, 490, 460, "明治30年まで続いたという", 74, WHITE)
        for i in range(4):
            q = seg(u, 0.2 + 0.12 * i, 0.3 + 0.12 * i)
            x = 170 + 215 * i
            house(a, x, 900, 1.5, mix(GREY, HIGH, q), mix(GREY, CORAL, q))  # 閉めていた宿が、冬も開くようになる
            if q > 0.5:
                steam(a, x, 700, 0.75, u)
        line(a, [(40, 902), (940, 902)], GREEN, 20, halo=False)
        flakes(a, u, 26, 6, 520, 880)
        note(a)
        return a
    if j == 4:
        q = seg(u, 0.05, 0.45)
        s = 380  # 1m ぶんの画素
        y0 = 960
        box(a, 0, y0, 1080, 1080, GREEN)
        box(a, 0, y0 - 0.99 * s * q, 1080, y0, mix(WHITE, BG, 0.25))
        person(a, 560, y0, 4.4, CORAL)
        line(a, [(200, y0), (200, y0 - 0.99 * s * max(q, 0.02))], BG, 18, halo=False)
        number(a, u, 99, "cm", 165, 260, ICE, start=0.05, end=0.45, x=400, unit_size=150)
        flakes(a, u, 40, 9, 0, 940)
        note(a, SKETCH, 930, 1024, "r")
        return a
    for i in range(10):
        x, y = 110 + 190 * (i % 5), 730 + 280 * (i // 5)
        on = i == int(u * 14) % 10
        person(a, x, y + 8 * math.sin(u * 20 + i), 1.25, CORAL if on else GREY)
    put(a, 60, 150, "宿や食堂は", 150, WHITE, 1, "l")
    put(a, 60, 340, "何割", 190, WHITE, 1, "l")
    ask(a, 640, 330, 240, WHITE, 1, u)
    return a
