"""下関と関門海峡。根拠は projects/_ideas/yamaguchi-no-big-city/research/findings.md。"""

from kit import *

BOJ = "日本銀行下関支店の沿革"
MOJI = "門司税関「門司港と門司税関の軌跡」"
S_25 = "2025年の人口　総務省統計局「令和7年国勢調査」人口等基本集計"

WORKS = {
    "shimonoseki-strait": dict(
        probe="E",
        title="本州の西の玄関なのに、山口県にはなぜ大都市が無い？",
        sub="山口県下関市 ｜ 関門海峡",
        head="なぜ大都市が無い？",
        lines=[
            ("本州の西の玄関なのに、山口県には、なぜ大都市が無い？", "本州の西の玄関|なぜ大都市が無い？", C_PREF),
            ("海峡の向こうに、北九州という大きな街が、できたからかもしれません。", "海峡の向こうに|北九州ができた", C_PREF),
            ("下関駅から20キロに約100万人。77%は福岡県。", "20キロに100万人|77%は福岡県側", f"2020年国勢調査 250mメッシュ ／ {C_PREF}"),
            ("1920年、下関市と門司市の差は、189人でした。", "1920年の差は|たった189人", "1920年国勢調査"),
            ("でも九州の側には、石炭の鉄道と、製鉄所が、できていました。", "向こう岸に|石炭の鉄道と製鉄所", "アジア成長研究所の論文（片山憲一、2014年）"),
            ("もしも、下関と北九州が1つの市なら、日本で何番目の大きさ？", "もしも1つの市なら|日本で何番目？", f"2025年国勢調査 ／ {C_PREF}"),
        ],
        basis=[
            "1. 前提 (人口 100 万人以上の 34 道府県で 1 位の市がいちばん小さい)。親の点検で一致",
            "答えの要約 (海峡の大きな街は、向こう岸の北九州にできた。仮説として言う)",
            "3. 海峡の両岸 (995,865 人、福岡県側 77%)。親の点検 996,594 人、77.2%",
            "3 (下関市 72,300 人、門司市 72,111 人。長崎県の資料でも一致)",
            "3 (筑豊の石炭を運ぶ鉄道と、1901 年の八幡製鉄所は九州側にできた)",
            "2025 年 237,611 + 903,592 = 1,141,203 人。広島市 1,171,915 と仙台市 1,096,146 の間で 12 番目 (概要欄で答える)",
        ],
        note="",
        description=f"""2025年の国勢調査で、山口県でいちばん人の多い下関市は23万7611人です。人口が100万人以上の34道府県（東京都をのぞく）の中で、1番の市の人口がいちばん小さい県でした。

下関駅から半径20キロの円に、2020年は99万6千人が住み、77%は福岡県の側でした。1920年の下関市は7万2300人、門司市は7万2111人です。北九州に街ができたことが、山口県に大都市が無い理由だというのは、推測です。県庁が下関に無いことや、工場の街が分かれていることも、関わっているかもしれません。

下関市と北九州市の人口を足すと114万1203人で、広島市と仙台市の間、12番目になります。東京23区は1つと数えました。

出典・素材
{S_25}
20キロの円の人口　総務省統計局「令和2年国勢調査」地域メッシュ統計（e-Stat）を加工
1920年の人口　長崎県「都市人口ランキング」 https://www.pref.nagasaki.jp/uploads/2013/07/1372911713.pdf
鉄道と製鉄所　片山憲一「北九州地域における交通と都市の発展 前編」 https://shiten.agi.or.jp/shiten/201403/shiten201403_26-36.pdf
{S_PREF}""",
    ),
    "boj-shimonoseki": dict(
        probe="D",
        title="日本銀行の西日本で2番目の支店は、なぜ下関にできた？",
        sub="山口県下関市 ｜ 明治26年",
        head="なぜ下関に？",
        lines=[
            ("日本銀行の、西日本で2番目の支店は、なぜ、下関にできた？", "日本銀行の支店|なぜ下関に？", BOJ),
            ("本当は、向かいの門司の予定でした。でも、まだ街が無かったのです。", "本当は門司の予定|でも街が無かった", BOJ),
            ("1884年ごろの門司は、塩を作る、小さな村でした。", "門司は塩を作る村|人口2653人", MOJI),
            ("開店から5年。街が育った門司へ、支店は、引っ越しました。", "5年後に|門司へ引っ越し", BOJ),
            ("1901年の門司は、入った貿易船の数で、日本一でした。", "1901年の門司|貿易の船が日本一", MOJI),
            ("では、日本銀行の支店は、そのあと下関に、戻ったでしょうか？", "支店はそのあと|下関に戻った？", BOJ),
        ],
        basis=[
            "3. 銀行 (1893 年、大阪に次ぐ西日本で 2 番目の支店)",
            "3. 銀行 (計画は最初から門司。門司に市街地がまだ無く)",
            "3. 港 (1884 年ごろ 2,653 人、塩田のある寒村)",
            "3. 銀行 (1898 年、当初の計画どおり門司へ)",
            "3. 港 (1901 年 門司 3,395 隻、下関 1,229 隻。この年から 3 年続けて全国 1 位)",
            "3. 銀行 (いまの下関支店は 1947 年に改めて開いた。概要欄で答える)",
        ],
        note="",
        description=f"""1893年（明治26年）、日本銀行の西部支店が、いまの下関に開きました。大阪に次いで、西日本で2番目の支店です。計画は最初から門司でしたが、門司にはまだ市街地が無く、同じ経済圏の下関に、当分のあいだ置かれました。1898年に、計画どおり門司へ移ります。いまの下関支店は、1947年に改めて開いたものです。

門司税関の記念誌によると、門司は1884年ごろ、4つの村と町を合わせて2653人でした。1901年に入港した貿易船は、門司が3395隻、下関が1229隻です。建物、船、塩田の絵は模式図です。

出典・素材
日本銀行の支店　日本銀行下関支店「沿革」 https://www3.boj.or.jp/shimonoseki/shiten/enkaku.html
門司の港　門司税関「門司港と門司税関の軌跡」 https://www.customs.go.jp/moji/moji_history/moji_history.html""",
    ),
}

SHIMO, MOJIKO = (130.9222, 33.9500), (130.9617, 33.9450)
KITA = "北九州市"


def circle(x, y, r_, t0=0.0, t1=1.0):
    t = np.linspace(2 * math.pi * t0, 2 * math.pi * t1, 120)
    return np.stack([x + r_ * np.cos(t), y + r_ * np.sin(t)], 1)


def mill(a, x, y, s, u, color=CORAL):
    """高炉と煙突の工場。"""
    for i, h in enumerate((330, 270, 380)):
        x0 = x + (-120 + 105 * i) * s
        box(a, x0 - 20 * s, y - h * s, x0 + 20 * s, y, color)
        for k in range(3):
            f = (u * 1.7 + k / 3 + i * 0.2) % 1
            dot(a, x0 + 60 * f * s, y - (h + 15 + 110 * f) * s, (15 + 24 * f) * s, mix(GREY, BG, 0.3 + 0.6 * f), 0)
    box(a, x - 175 * s, y - 130 * s, x + 170 * s, y, color)
    for i in range(5):
        box(a, x + (-150 + 65 * i) * s, y - 90 * s, x + (-112 + 65 * i) * s, y - 45 * s, BG)


def bank(a, x, y, s=1.0, color=WHITE, name=True):
    """丸屋根の銀行。"""
    cv2.ellipse(a, (int(x), int(y - 250 * s)), (int(75 * s), int(85 * s)), 0, 180, 360, rgb(WATER), -1, cv2.LINE_AA)
    box(a, x - 90 * s, y - 252 * s, x + 90 * s, y - 215 * s, color)
    box(a, x - 190 * s, y - 216 * s, x + 190 * s, y - 180 * s, color)
    for i in range(6):
        box(a, x + (-175 + 64 * i) * s, y - 181 * s, x + (-145 + 64 * i) * s, y - 20 * s, color)
    box(a, x - 200 * s, y - 22 * s, x + 200 * s, y, color)
    if name:
        put(a, x, y - 105 * s, "銀行", max(round(105 * s), 56), WHITE)


def shimonoseki_strait(j, u):
    if j == 0:
        cam = drift(look("山口県", area=(30, 330, 960, 1010)), u, 0.06)
        a = land(cam, {"山口県": MINT})
        put(a, 60, 130, "山口県", 200, WHITE, 1, "l")
        x = xy(cam, SHIMO)
        pulse(a, x, u, CORAL)
        put(a, 490, 670, "大都市は？", 150, WHITE, seg(u, 0.3, 0.45))
        return a
    if j in (1, 2, 5):
        base = fit(130.62, 33.70, 131.22, 34.20, (30, 30, 960, 1050))
        cam = drift(base, u, 0.06)
        a = land(cam)
        q = seg(u, 0.15, 0.4) if j == 1 else 1
        city(a, cam, "山口県", "下関市", MINT)
        city(a, cam, "福岡県", KITA, CORAL, q)
        s = xy(cam, SHIMO)
        k = xy(cam, (130.86, 33.84))
        if j == 1:
            put(a, 660, 270, "下関", 150, WHITE)
            put(a, k[0] + 10, k[1], "北九州", 160, WHITE, q)
            pulse(a, s + [25, 0], u, WHITE)
        elif j == 2:
            rad = 20 / (111.32 * math.cos(math.radians(33.95))) * cam[2]
            g = seg(u, 0.03, 0.3)
            if g > 0.02:
                poly(a, circle(*s, rad * g), WHITE, 0.16)
                ring(a, *s, rad * g, WHITE, 10)
            dot(a, *s, 20, WHITE)
            put(a, 490, 110, "20キロに100万人", 108, WHITE, seg(u, 0.12, 0.27))
            put(a, s[0], s[1] + 230, "77%", 270, WHITE, seg(u, 0.4, 0.55))
            f = (u * 2) % 1
            if u > 0.35:
                ring(a, *s, rad * f, mix(WHITE, LAND, f), 6)
        else:
            f = 0.5 + 0.5 * math.sin(u * 16)
            city(a, cam, "山口県", "下関市", ICE, f)
            city(a, cam, "福岡県", KITA, ICE, f)
            put(a, 490, 130, "もしも1つの市", 130, WHITE)
            put(a, 490, 900, "何番目？", 190, WHITE)
        return a
    a = blank()
    if j == 3:
        put(a, 490, 110, "1920年", 180, WHITE)
        vbars(a, u, [("下関市", 72300, "72,300", MINT), ("門司市", 72111, "72,111", CORAL)], top=600, width=300, size=104, word=112, end=0.35, together=True)
        q = seg(u, 0.35, 0.5)
        if q > 0:
            put(a, 490, 330, "差 189人", 190, WHITE, q)
            x = 130 + 640 * ((u * 2) % 1)
            box(a, x, 445, x + 80, 457, WHITE)
    else:
        waves(a, 900, u)
        poly(a, [(0, 860), (260, 860), (330, 1080), (0, 1080)], GREEN)
        poly(a, [(420, 1080), (480, 860), (1080, 860), (1080, 1080)], GREEN)
        house(a, 90, 858, 0.95)
        house(a, 205, 858, 0.95)
        q = seg(u, 0.35, 0.55)
        if q > 0:
            mill(a, 760, 858 + 500 * (1 - q), 1.05, u)
            poly(a, [(420, 1080), (480, 860), (1080, 860), (1080, 1080)], GREEN)
        x = 1150 - 560 * seg(u, 0, 0.9)
        for i in range(4):  # 石炭の貨車
            box(a, x + 118 * i, 925, x + 104 + 118 * i, 985, GREY)
            for k in range(3):
                dot(a, x + 22 + 30 * k + 118 * i, 922, 20, BG, 0)
            for k in (24, 80):
                dot(a, x + k + 118 * i, 992, 13, WHITE, 0)
        put(a, 200, 650, "下関", 130, MINT)
        put(a, 60, 130, "石炭と鉄", 190, WHITE, 1, "l")
        put(a, 850, 330, "北九州の側", 104, CORAL, seg(u, 0.1, 0.25))
        note(a, x=60, y=1030)
    return a


def shores(a, u, left=True, right=True):
    """海峡をはさんで、左に下関、右に門司。"""
    waves(a, 880, u)
    poly(a, [(0, 840), (380, 840), (420, 1080), (0, 1080)], GREEN)
    poly(a, [(560, 1080), (600, 840), (1080, 840), (1080, 1080)], GREEN)
    if left:
        put(a, 195, 950, "下関", 130, WHITE)
    if right:
        put(a, 780, 950, "門司", 130, WHITE)


def boj_shimonoseki(j, u):
    a = blank()
    if j == 0:
        shores(a, u, right=False)
        q = seg(u, 0.0, 0.15)
        bank(a, 210, 838, 0.9)
        put(a, 490, 130, "1893年に開店", 140, WHITE)
        ask(a, 720, 500, 420, MINT, seg(u, 0.25, 0.4), u)
        return a
    if j == 1:
        shores(a, u)
        f = seg(u, 0.1, 0.35)
        g = seg(u, 0.5, 0.75)
        x = 210 + 560 * (f - g)
        bank(a, x, 838 - 190 * math.sin(math.pi * (f - g)), 0.85, WHITE)
        put(a, 490, 130, "予定は門司", 170, WHITE)
        put(a, 780, 330, "街が無い", 124, CORAL, seg(u, 0.5, 0.65))
        if u > 0.5:
            cross(a, 780, 640, 90 + 8 * math.sin(u * 20), CORAL, seg(u, 0.5, 0.62))
        return a
    if j == 2:
        box(a, 0, 430, 1080, 1080, BROWN)
        for r_ in range(3):  # 塩田の升目と、塩の山
            for c in range(4):
                x, y = 40 + 235 * c, 470 + 195 * r_
                box(a, x, y, x + 210, y + 165, mix(WATER, HIGH, 0.35 + 0.3 * abs(math.sin(u * 5 + c + r_))))
                q = seg(u, 0.03 * (c + 4 * r_), 0.03 * (c + 4 * r_) + 0.2)
                poly(a, [(x + 105 - 70 * q, y + 140), (x + 105 + 70 * q, y + 140), (x + 105, y + 140 - 95 * q)], WHITE)
        person(a, 60 + 860 * ((u * 0.8) % 1), 660, 0.9, BG)
        number(a, u, 2653, "人", 270, 220, end=0.4)
        put(a, 490, 70, "1884年ごろの門司", 84, WHITE)
        return a
    if j == 3:
        shores(a, u)
        for i in range(6):
            q = seg(u, 0.04 * i, 0.04 * i + 0.15)
            if q > 0:
                house(a, 640 + 62 * i, 838, 0.55 * q)
        f = seg(u, 0.25, 0.65)
        x = 210 + 540 * f
        y = 900 if 0.02 < f < 0.98 else 838
        if 0.02 < f < 0.98:
            ship(a, x, 905, 1.1)
            bank(a, x, 800, 0.5, WHITE, False)
        else:
            bank(a, x, y, 0.85)
        put(a, 490, 130, "1898年に門司へ", 120, WHITE)
        arrow(a, (330, 420), (660, 420), MINT, 24, seg(u, 0.1, 0.3))
        return a
    if j == 4:
        put(a, 490, 110, "1901年の貿易船", 120, WHITE)
        for i, (n, v, c) in enumerate((("門司", 3395, MINT), ("下関", 1229, GREY))):
            y = 280 + 340 * i
            q = seg(u, 0.03 + 0.2 * i, 0.28 + 0.2 * i)
            put(a, 60, y, n, 130, WHITE, 1, "l")
            put(a, 930, y, f"{v * max(q, 0.02):,.0f}隻", 150, c, 1, "r")
            k = v / 400 * q  # 船 1 つが 400 隻
            for m in range(math.ceil(k)):
                ship(a, 105 + 98 * m, y + 200 + 7 * math.sin(u * 20 + m), 0.36, WHITE, c)
        put(a, 490, 960, "門司が日本一", 124, MINT, seg(u, 0.5, 0.62))
        return a
    shores(a, u)
    x = 490 + 290 * math.sin(u * 9)
    bank(a, x, 760, 0.7, WHITE)
    put(a, 490, 130, "下関に戻った？", 130, WHITE)
    ask(a, 490, 380, 280, MINT, 1, u)
    return a
