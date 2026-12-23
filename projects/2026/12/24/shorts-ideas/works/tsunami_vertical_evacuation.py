"""津波や高潮から逃げる高い所の話。根拠は projects/_ideas/tsunami-vertical-evacuation/research/trivia.md。"""

from kit import *

C_CAO = "内閣府「津波避難施設の整備数」"
S_CAO = "津波避難施設の数　内閣府 https://www.bousai.go.jp/jishin/tsunami/hinan/pdf/01_r709gaiyou.pdf https://www.bousai.go.jp/jishin/tsunami/hinan/pdf/02_r709sankou1.pdf"
C_NAVI = "静岡県「しずおか文化財ナビ 中新田命山」"

WORKS = {
    "inochiyama": dict(
        title="静岡県の袋井市には、なぜ江戸時代に人が造った山がある？",
        sub="静岡県袋井市 ｜ 江戸時代の命山",
        head="なぜ山を造った？",
        lines=[
            ("静岡県の袋井市には、なぜ、江戸時代に人が造った山がある？", "静岡県の袋井市|なぜ人が山を造った？", "画：模式図"),
            ("たかしおが来たとき、村の人が登って、命を守るためです。", "高潮のときに登り|命を守るため", f"{C_NAVI} ／ 画：模式図"),
            ("1680年のたかしおで、300人がおぼれたと、記録にあります。", "1680年の高潮|300人が犠牲に", f"{C_NAVI}（古文書の記述）"),
            ("そのあと、村の真ん中に造った山は、いのちやまと呼ばれます。", "村の真ん中の山|命山（いのちやま）", f"{C_NAVI} ／ 画：模式図"),
            ("発掘で、17世紀の終わりごろの山らしいと、分かりました。", "2002年の発掘で|17世紀末の山らしい", f"{C_NAVI} ／ 画：模式図"),
            ("では、津波から逃げるためのタワーは、全国に、いくつあるでしょうか？", "津波避難タワーは|全国にいくつ？", "画：模式図"),
        ],
        basis=["命山", "命山 高潮のときに逃げるため", "命山 1680 年。人数は古文書の記述", "命山 村の中央に土を盛った築山", "命山 2002 年の発掘で 17 世紀末の築造の可能性が高い", "避難タワーの数 (別の回で答える)"],
        note="",
        description="""静岡県袋井市には、大野命山と中新田命山という、江戸時代に造られた小さな山があります。延宝8年（1680年）の高潮で大きな被害が出たあと、次の高潮のときに村の人が登って逃げられるように、村の中央に土を盛って造られました。300人という犠牲者の数は、古文書の記述です。

2002年の発掘調査で、17世紀の終わりごろに造られた可能性が高いことが確かめられました。画は模式図で、山の形や高さ、村のようすは実際と異なります。

出典・素材
静岡県「しずおか文化財ナビ 中新田命山」 https://www.pref.shizuoka.jp/kankosports/bunkageijutsu/bunkazai/1002825/1041003/1041889/1004977/1021219.html""",
    ),
    "evac-towers": dict(
        title="津波から逃げるためのタワーは、全国にいくつある？",
        sub="津波避難タワー ｜ 2025年9月の数",
        head="いくつある？",
        lines=[
            ("津波から逃げるための、高いタワーは、全国に、いくつあるでしょうか？", "津波避難タワーは|全国にいくつ？", "画：模式図"),
            ("2025年で、タワーや高台は、594か所あります。", "タワーと高台で|594か所", f"{C_CAO}（2025年9月）"),
            ("津波のとき逃げこめるビルは、およそ1万5千とうあります。", "逃げこめるビルは|1万5168棟", f"{C_CAO}（2025年9月）"),
            ("タワーなどが最も多いのは、静岡県の145か所です。", "いちばん多いのは|静岡県の145か所", f"{C_CAO}（2025年9月） ／ 県の形：国勢調査"),
            ("静岡県の吉田ちょうでは、逃げこむビルより、タワーなどが多いのです。", "静岡県の吉田町は|ビルよりタワー", f"{C_CAO}（2023年4月）"),
            ("海の近くへ行ったとき、いちばん近くの高い所は、どこでしょうか？", "いちばん近い|高い所はどこ？", "画：模式図"),
        ],
        basis=["避難タワーの数", "避難タワーの数 2025 年 9 月 594", "避難ビルの数 15,168 棟", "都道府県別 静岡 145、高知 127", "市町村別 2023 年 4 月 吉田町 ビル 12、タワー等 15", "問いかけ"],
        note="",
        description=f"""内閣府のまとめでは、2025年9月の時点で、津波避難タワー等は全国に594か所、津波避難ビルは1万5168棟あります。「タワー等」には、人が土を盛って造った高台なども含まれます。都道府県別では、静岡県が145、高知県が127です。

静岡県吉田町は、2023年4月の時点で、津波避難ビルが12棟、タワー等が15か所でした。町ごとに、建物の高さや土地の形に合わせて、逃げる場所を用意しています。海の近くへ出かけるときは、自治体の地図で避難場所を確かめておくと安心です。

出典・素材
{S_CAO}
吉田町の数　内閣府 https://www.bousai.go.jp/jishin/tsunami/hinan/pdf/04_r504sankou3.pdf
{S_PREF}""",
    ),
    "inamura-fire": dict(
        title="「稲むらの火」の本当の話で、火はなぜ津波のあとに燃えた？",
        sub="和歌山県広川町 ｜ 1854年の津波",
        head="なぜあとに燃えた？",
        lines=[
            ("いなむらの火の本当の話では、なぜ、津波のあとに火が燃えた？", "「稲むらの火」は|なぜ津波のあと？", "画：模式図"),
            ("暗やみの中で、逃げ遅れた人に、高台への道を、知らせるためです。", "暗やみの中で|高台への道を示す", "内閣府「広報ぼうさい」 ／ 気象庁 ／ 画：模式図"),
            ("教科書にのった物語では、津波が来る前に、火をつけます。", "物語では|津波の前に火をつける", "内閣府「広報ぼうさい」 ／ 画：模式図"),
            ("1854年、和歌山県で、はまぐちごりょうが火をつけました。", "1854年 和歌山県|濱口梧陵が火をつけた", "内閣府「特集 津波防災の日」 ／ 県の形：国勢調査"),
            ("ごりょうは、自分のお金で、600メートルの堤防を造りました。", "自分のお金で|約600mの堤防", "内閣府「特集 津波防災の日」 ／ 画：模式図"),
            ("あなたの街に、昔の人が残した、逃げるための目印は、ありますか？", "あなたの街に|昔の目印はある？", "画：模式図"),
        ],
        basis=["稲むらの火", "稲むらの火 逃げ遅れた村人を高台の広八幡神社へ導いた", "稲むらの火 物語と史実は違う", "稲むらの火 1854 年、広村", "稲むらの火 私財で約 600 m の堤防", "問いかけ"],
        note="",
        description=f"""「稲むらの火」は、1937年から10年間、小学5年生の国語の教科書にのった物語です。物語では、津波が来る前に高台の稲の束へ火をつけて村人を集めます。元になった史実では、津波が来たあとの暗やみで、濱口梧陵が田んぼの稲むらに火をつけ、逃げ遅れた人を高台の神社へ導きました。

1854年の安政南海地震のときの、いまの和歌山県広川町での出来事です。梧陵はその後、私財で高さ5m、全長約600mの堤防を約4年かけて築きました。この堤防は、1946年の昭和南海地震の津波で、住まいの大部分を守ったとされています。

出典・素材
内閣府「特集 津波防災の日」 https://www.bousai.go.jp/kohou/kouhoubousai/h26/76/special_01.html
内閣府「広報ぼうさい」 https://www.bousai.go.jp/kyoiku/kyokun/kyoukunnokeishou/pdf/kouhou026_14-15.pdf
気象庁 https://www.jma.go.jp/jma/kishou/books/tsunami/inamura/p2.html
{S_PREF}""",
    ),
}


def mound(a, x, y, w=420, h=260, color=GREEN):
    """人が造った、上の平らな山。"""
    t = np.linspace(-1, 1, 60)
    p = np.stack([x + w / 2 * t, y - h * np.clip(1.35 * (1 - np.abs(t) ** 1.8), 0, 1)], 1)
    poly(a, np.vstack([p, [(x + w / 2, y), (x - w / 2, y)]]), color)


def tower(a, x, y, s=1.0, color=CORAL, who=3, u=0.0):
    """避難タワー。4 本の足と、上の床。"""
    for d in (-95, -32, 32, 95):
        line(a, [(x + d * s, y), (x + d * s, y - 330 * s)], GREY, max(4, round(15 * s)), halo=False)
    for k in range(4):  # 折り返しの階段
        y0, y1 = y - 82 * k * s, y - 82 * (k + 1) * s
        d = 95 if k % 2 else -95
        line(a, [(x + d * s, y0), (x - d * s, y1)], HIGH, max(4, round(12 * s)), halo=False)
    box(a, x - 125 * s, y - 350 * s, x + 125 * s, y - 322 * s, color)
    for d in (-120, -60, 0, 60, 120):
        line(a, [(x + d * s, y - 350 * s), (x + d * s, y - 392 * s)], color, max(3, round(6 * s)), halo=False)
    line(a, [(x - 120 * s, y - 392 * s), (x + 120 * s, y - 392 * s)], color, max(3, round(7 * s)), halo=False)
    for i in range(who):
        person(a, x + (-70 + 70 * i) * s, y - 350 * s - 5 * abs(math.sin(u * 12 + i)) * s, 0.62 * s, WHITE)


def sheaf(a, x, y, s=1.0, fire=0.0, u=0.0):
    """稲むら (稲の束)。fire は火の強さ。"""
    poly(a, [(x - 75 * s, y), (x + 75 * s, y), (x + 40 * s, y - 130 * s), (x, y - 175 * s), (x - 40 * s, y - 130 * s)], BROWN)
    for d in (-40, 0, 40):
        line(a, [(x + d * s, y), (x + d * 0.4 * s, y - 145 * s)], "#85705f", max(3, round(6 * s)), halo=False)
    if fire > 0:
        for i, (d, h, c) in enumerate(((-34, 170, CORAL), (32, 190, CORAL), (0, 270, CORAL), (0, 150, HIGH))):
            k = fire * s * (1 + 0.16 * math.sin(u * 34 + i * 2))
            t = np.linspace(0, 1, 24)
            w = 44 * k * np.sin(np.pi * t ** 0.65) * (0.62 if c == HIGH else 1)
            m = x + d * s + 14 * k * np.sin(t * 5 + u * 30 + i) * t
            yy = y - 90 * s - h * k * t
            poly(a, np.vstack([np.stack([m - w, yy], 1), np.stack([m + w, yy], 1)[::-1]]), c)


def inochiyama(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 880, 1080, 1080, "#3c6d50")
        q = seg(u, 0, 0.4)
        mound(a, 490, 885, 640, 60 + 330 * q)
        for i in range(3):
            person(a, 120 + 60 * i, 960 - 7 * abs(math.sin(u * 18 + i)), 1.0, (WHITE, ICE, HIGH)[i])
            f = (u * 2 + i / 3) % 1
            if q < 1:
                dot(a, 190 + 260 * f, 850 - 260 * math.sin(f * math.pi) * (0.4 + q), 16, BROWN)
        house(a, 860, 960, 1.2, HIGH, BROWN)
        ask(a, 490, 290, 340, WHITE, seg(u, 0.1, 0.25), u)
        put(a, 490, 1015, "人が造った山", 110, WHITE)
        return a
    if j == 1:
        a = blank()
        box(a, 0, 930, 1080, 1080, BROWN)
        q = seg(u, 0.05, 0.5)
        mound(a, 490, 935, 700, 480)
        for i in range(6):
            g = seg(u, 0.03 * i, 0.3 + 0.03 * i)
            x = 60 + (330 + 62 * i - 60) * g
            y = 930 - 475 * min(1, max(0, (x - 150) / 180)) ** 0.8
            person(a, x, y - 5 * abs(math.sin(u * 20 + i)), 0.85, (WHITE, ICE, HIGH)[i % 3])
        k = 880 - 170 * q  # 山の外側だけ水が上がる
        b = a.copy()
        waves(b, k, u, WATER, 14)
        cv2.addWeighted(b, 0.82, a, 0.18, 0, a)
        put(a, 490, 120, "登って命を守る", 126, MINT)
        put(a, 800, 830, "高潮", 120, WHITE, q)
        note(a)
        return a
    if j == 2:
        a = blank()
        waves(a, 700, u, WATER, 26)
        waves(a, 830, u + 0.4, mix(WATER, BG, 0.3), 22)
        put(a, 490, 170, "1680年", 210, WHITE)
        put(a, 490, 420, "高潮で300人", 150, CORAL, seg(u, 0.25, 0.42))
        note(a, "人数は古文書の記述")
        return a
    if j == 3:
        a = blank()
        box(a, 0, 330, 1080, 1080, "#3c6d50")
        for i, (x, y) in enumerate(((130, 560), (300, 480), (690, 480), (860, 570), (110, 800), (270, 950), (710, 960), (880, 820))):
            house(a, x, y, 0.9, HIGH, BROWN)
        q = seg(u, 0.05, 0.4)
        mound(a, 490, 800, 420, 40 + 230 * q, "#7fb98f")
        ring(a, 490, 700, 250 + 8 * math.sin(u * 16), MINT, 10)
        for i in range(2):
            person(a, 450 + 80 * i, 800 - (40 + 230 * q) - 5 * abs(math.sin(u * 14 + i)), 0.7, WHITE)
        put(a, 490, 130, "いのちやま", 160, WHITE)
        put(a, 490, 890, "命山", 130, MINT, seg(u, 0.3, 0.45))
        note(a)
        return a
    if j == 4:
        a = blank()
        box(a, 0, 420, 1080, 1080, BROWN)
        mound(a, 490, 425, 620, 200)
        for i in range(4):  # 積み重ねた土の層
            c = ("#85705f", "#9b8573", "#85705f", "#9b8573")[i]
            box(a, 250 + 30 * i, 470 + 130 * i, 730 - 30 * i, 600 + 130 * i, c)
        q = seg(u, 0.05, 0.5)
        y = 470 + 400 * q
        box(a, 250, 425, 730, y, BG)
        person(a, 330, y, 1.0, WHITE)
        t = 0.7 + 0.5 * math.sin(u * 26)
        line(a, [(360, y - 65), (360 + 130 * math.cos(t), y - 65 + 110 * math.sin(t))], HIGH, 12, halo=False)
        put(a, 490, 120, "2002年の発掘", 130, WHITE)
        put(a, 490, 930, "17世紀の終わりごろ", 100, MINT, seg(u, 0.35, 0.5))
        note(a, y=1042)
        return a
    a = blank()
    box(a, 0, 940, 1080, 1080, LAND)
    waves(a, 990, u, WATER, 10)
    tower(a, 280, 940, 1.6, CORAL, 3, u)
    ask(a, 720, 560, 460, WHITE, 1, u)
    return a


def evac_towers(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 900, 1080, 1080, LAND)
        waves(a, 985, u, WATER, 12)
        tower(a, 260, 900, 1.5, CORAL, 3, u)
        for i in range(2):
            person(a, 520 + 70 * i, 900 - 6 * abs(math.sin(u * 16 + i)), 1.1, (ICE, MINT)[i])
        ask(a, 770, 440, 440, WHITE, seg(u, 0.05, 0.2), u)
        put(a, 690, 110, "いくつ？", 130, WHITE)
        return a
    if j == 1:
        a = blank()
        number(a, u, 594, "か所", 240, 330, MINT, end=0.4)
        n = 594 * seg(u, 0.05, 0.45)
        for i in range(594):
            if i < n:
                x, y = 75 + 25.3 * (i % 33), 470 + 29 * (i // 33)
                d = 2 * math.sin(u * 16 + i % 33)
                box(a, x - 8, y - 9 + d, x + 8, y + 9 + d, CORAL if i % 33 % 2 else MINT)
        note(a, "四角1つが1か所", y=1035)
        return a
    if j == 2:
        a = blank()
        for x, v, name, s, c, t in ((210, 594, "タワーなど", "594", MINT, 0.0), (680, 15168, "ビル", "15,168", CORAL, 0.15)):
            k = math.sqrt(v / 15168) * 540 * seg(u, t, t + 0.35)
            box(a, x - k / 2, 850 - k, x + k / 2, 850, c)
            put(a, x, 930, name, 92, WHITE)
            put(a, x, (850 - k - 80) if c == MINT else 220, s, 130, c, seg(u, t + 0.1, t + 0.3))
        q = 540 * seg(u, 0.15, 0.5)
        for i in range(6):
            for m in range(5):
                if m * 100 + 90 < q:
                    box(a, 680 - 225 + 80 * i, 850 - 95 - 100 * m, 680 - 180 + 80 * i, 850 - 45 - 100 * m, BG if (i + m + int(u * 8)) % 4 else HIGH)
        note(a, "四角の広さ＝数")
        return a
    if j == 3:
        cam = drift(fit(132.2, 32.3, 139.4, 36.0, (30, 300, 950, 960)), u, 0.04)
        q = seg(u, 0.05, 0.3)
        a = land(cam, {"静岡県": mix(LAND, MINT, q), "高知県": mix(LAND, ICE, seg(u, 0.3, 0.45))})
        s, k = xy(cam, (138.2, 34.95)), xy(cam, (133.4, 33.45))
        put(a, s[0] - 20, s[1] - 260, "静岡県", 104, WHITE, q)
        put(a, s[0] - 20, s[1] - 140, "145", 170, MINT, q)
        put(a, k[0] + 60, k[1] - 330, "高知県", 104, WHITE, seg(u, 0.3, 0.42))
        put(a, k[0] + 60, k[1] - 215, "127", 150, ICE, seg(u, 0.3, 0.42))
        pulse(a, s, u, WHITE, 46)
        return a
    if j == 4:
        a = blank()
        put(a, 490, 110, "静岡県の吉田町", 120, WHITE)
        for r_, (n, y, w, c) in enumerate(((12, 420, "ビル", GREY), (15, 780, "タワーなど", MINT))):
            put(a, 60, y - 150, w, 96, WHITE, 1, "l")
            put(a, 940, y - 150, f"{round(n * seg(u, 0.1 + 0.15 * r_, 0.35 + 0.15 * r_))}", 150, c, 1, "r")
            for i in range(n):
                q = seg(u, 0.1 + 0.15 * r_ + 0.015 * i, 0.2 + 0.15 * r_ + 0.015 * i)
                if q > 0:
                    if r_ == 0:
                        building(a, 85 + 58 * i, y + 90, 46, 150 * max(q, 0.4), c, ICE)
                    else:
                        tower(a, 85 + 58 * i, y + 90 + 3 * math.sin(u * 18 + i), 0.36 * q + 0.01, c, 1, u)
        return a
    a = blank()
    waves(a, 860, u, WATER, 16)
    poly(a, [(330, 1080), (420, 850), (1080, 820), (1080, 1080)], LAND)
    k = int(u * 6) % 3
    tower(a, 500, 850, 0.85, CORAL if k == 0 else GREY, 1, u)
    building(a, 720, 840, 150, 330, CORAL if k == 1 else GREY, ICE)
    mountain(a, 930, 835, 300, 400, CORAL if k == 2 else GREEN)
    person(a, 420, 980 - 6 * abs(math.sin(u * 16)), 1.3, WHITE)
    ask(a, 490, 250, 380, WHITE, 1, u)
    return a


def village(a, u, water=0.0, glow=0.0):
    """夜の村と高台。"""
    poly(a, [(620, 1080), (700, 560), (1080, 520), (1080, 1080)], "#3c6d50")
    box(a, 0, 900, 700, 1080, "#5d5b62")
    if water:
        waves(a, 900 - 90 * water, u, WATER, 14)
    poly(a, [(800, 535), (1010, 520), (960, 440), (850, 445)], CORAL)  # 神社の屋根
    box(a, 840, 520, 970, 600, HIGH)


def inamura_fire(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 850, 1080, 1080, "#3c6d50")
        for i in range(4):
            sheaf(a, 150 + 230 * i, 900, 1.15, seg(u, 0.05 + 0.08 * i, 0.25 + 0.08 * i), u + i)
        ask(a, 490, 300, 400, WHITE, seg(u, 0.05, 0.2), u)
        put(a, 490, 1000, "稲むらの火", 130, WHITE)
        return a
    if j == 1:
        a = blank()
        village(a, u)
        for i in range(3):
            x = 420 + 130 * i
            sheaf(a, x, 905 - 100 * i, 0.8, 0.5 + 0.5 * seg(u, 0.05 * i, 0.15 + 0.05 * i), u + i)
        for i in range(4):  # 火を目印に、高台へ登る人
            f = (0.25 * i + u * 0.7) % 1
            x = 90 + 740 * f
            y = 890 if x < 640 else 890 - 330 * min(1, (x - 640) / 90)
            person(a, x, y - 5 * abs(math.sin(u * 18 + i)), 0.8, WHITE)
        put(a, 440, 130, "高台への道を示す", 112, MINT)
        put(a, 855, 340, "高台", 110, WHITE)
        note(a)
        return a
    if j == 2:
        a = blank()
        for y, w, order, c in ((250, "物語", ("火", "津波"), ICE), (690, "本当の話", ("津波", "火"), MINT)):
            put(a, 60, y - 90, w, 110, c, 1, "l")
            for i, k in enumerate(order):
                t = 0.1 + 0.2 * i + (0.1 if y > 500 else 0)
                q = seg(u, t, t + 0.12)
                x = 250 + 470 * i
                box(a, x - 190, y + 10, x + 190, y + 290, LAND)
                if q > 0:
                    if k == "火":
                        sheaf(a, x - 90, y + 275, 0.72, q, u)
                    else:
                        waves(a[:, int(x - 190):int(x + 190)], y + 190, u, WATER, 16, int(y + 290))
                    put(a, x + (60 if k == "火" else 0), y + 100, k, 130, WHITE, q)
            arrow(a, (448, y + 150), (522, y + 150), WHITE, 16, seg(u, 0.25, 0.4))
        return a
    if j == 3:
        cam = drift(move(fit(133.6, 33.1, 137.2, 35.6, (40, 60, 940, 1000)), fit(134.6, 33.4, 136.2, 34.7, (40, 160, 940, 1000)), seg(u, 0, 0.5)), u, 0.04)
        a = land(cam, {"和歌山県": mix(LAND, MINT, 0.35)})
        p = xy(cam, (135.17, 34.03))
        for k in (3, 2, 1):
            dot(a, *p, (22 + 8 * math.sin(u * 30)) * k, mix(CORAL, BG, 0.24 * k), 0)
        dot(a, *p, 18, HIGH)
        put(a, 490, 110, "1854年", 180, WHITE)
        put(a, p[0] + 60, p[1] + 110, "広川町", 116, WHITE, seg(u, 0.2, 0.35), "l")
        return a
    if j == 4:
        a = blank()
        waves(a, 720, u, WATER, 18)
        box(a, 480, 800, 1080, 1080, "#5d5b62")
        q = seg(u, 0.05, 0.45)
        h = 40 + 300 * q
        poly(a, [(330, 1080), (440, 860 - h), (560, 860 - h), (690, 1080)], GREEN)
        for i in range(2):
            house(a, 770 + 165 * i, 800, 1.1, HIGH, BROWN)
        for i in range(2):
            person(a, 470 + 60 * i, 860 - h - 5 * abs(math.sin(u * 20 + i)), 0.85, WHITE)
        put(a, 490, 130, "堤防 約600m", 150, MINT)
        put(a, 490, 300, "自分のお金で", 120, WHITE, seg(u, 0.25, 0.4))
        note(a)
        return a
    a = blank()
    box(a, 0, 900, 1080, 1080, "#3c6d50")
    poly(a, [(150, 900), (380, 900), (350, 420), (265, 370), (180, 420)], GREY)  # 石碑
    for i in range(4):
        q = 0.5 + 0.5 * math.sin(u * 12 - i)
        line(a, [(265, 480 + 95 * i), (265, 535 + 95 * i)], mix("#5d5b62", MINT, q), 26, halo=False)
    person(a, 500, 960 - 5 * abs(math.sin(u * 12)), 1.4, WHITE)
    ask(a, 730, 480, 420, WHITE, 1, u)
    put(a, 490, 140, "昔の人の目印", 130, WHITE)
    return a
