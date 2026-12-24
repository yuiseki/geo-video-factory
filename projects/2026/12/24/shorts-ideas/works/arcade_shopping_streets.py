"""屋根のある商店街の話。根拠は projects/_ideas/arcade-shopping-streets/research/findings.md。"""

from kit import *

C_ROOF = f"屋根の線：{OSM}"
S_LIST = "屋根のある商店街の数　全国アーケード商店街一覧・全蓋式編（2021年4月更新、個人のサイト）を集計 http://tamagazou.machinami.net/zengai.htm\n人口　総務省統計局「令和2年国勢調査」"
WESTERN = "滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県".split()

WORKS = {
    "arcade-west": dict(
        title="屋根のあるアーケード商店街は、なぜ西日本に多い？",
        sub="全国の商店街 ｜ 東と西の比べ",
        head="なぜ西に多い？",
        lines=[
            ("屋根のあるアーケード商店街は、なぜ、西日本に多いのでしょうか？", "アーケード商店街|なぜ西日本に多い？", f"全国アーケード商店街一覧（2021年）を集計 ／ {C_PREF}"),
            ("夏の強い日ざしから、お客と品物を、守るためかもしれません。", "強い日ざしから|お客と品物を守る", "辻原万規彦ほかの論文（1999年、2005年）の説 ／ 画：模式図"),
            ("100万人あたりの数は、西日本が、東日本の、およそ5倍です。", "人口あたりの数は|西が東の約5倍", "全国アーケード商店街一覧（2021年）を集計 ／ 国勢調査、境界データ"),
            ("雨よけとは、言い切れません。1位の香川は、雨の少ない県です。", "1位の香川県は|雨が少ない", "気象庁の平年値（1991〜2020年、高松と東京） ／ 全国アーケード商店街一覧"),
            ("昭和10年の調査で、西の商店街の3割あまりに布の日よけがありました。", "昭和10年の調査で|西は3割に日よけ", "1935年の商工省などの調査（辻原万規彦ほか 1999年）から計算"),
            ("では、日本でいちばん長いアーケードは、何メートルでしょうか？", "日本でいちばん|長いのは何m？", "画：模式図"),
        ],
        basis=["まとめ (西日本に多い)", "5. 西に多かった理由 (仮説。日照、商品の日焼け)", "4. 人口あたり 東 2.36、西 12.29", "4. 香川 28.4 が 1 位 / trivia 2 章 高松 約 1,150 mm、東京 約 1,598 mm", "5. 西 152 のうち 55 (36%)、東 145 のうち 9 (6%)", "3. いちばん長い物 (別の回で答える)"],
        note="理由は研究者の説で、確定していない。2021年の一覧は個人のサイト。",
        description=f"""道の全部を覆う屋根がある商店街は、人口100万人あたり、東日本に約2.4件、西日本に約12.3件ありました。2021年の一覧の750件を数えた値で、一覧には漏れがあるかもしれません。滋賀、京都、奈良、和歌山から西を西日本としています。

西に多い理由は、はっきり決まっていません。動画では、夏の日ざしから人と品物を守る布の日よけが、西で早く広まったという研究者の説を紹介しました。西日本の中では、雨の少ない県ほど件数が多い傾向です。1935年の調査では、西の152の商店街のうち55、東の145のうち9に、日よけがありました。

出典・素材
{S_LIST}
雨の量　気象庁の平年値（1991〜2020年）
布の日よけ　辻原万規彦ほか、日本建築学会計画系論文集 https://doi.org/10.3130/aija.64.215_3 https://doi.org/10.3130/aija.70.85_4
{S_PREF}""",
    ),
    "longest-arcade": dict(
        title="日本でいちばん長いアーケード商店街は、何メートル？",
        sub="高松と大阪と佐世保 ｜ 屋根の長さ",
        head="日本一は何m？",
        lines=[
            ("日本でいちばん長いアーケード商店街は、何メートルでしょうか？", "日本一長い屋根の|商店街は何m？", "画：模式図"),
            ("枝分かれも足すと、香川県の高松の、およそ2800メートルです。", "枝も全部足すと|高松の約2800m", f"{C_ROOF} から計算"),
            ("まっすぐな1本なら、大阪の天神橋筋の、およそ1700メートルです。", "まっすぐ1本なら|大阪の約1700m", f"{C_ROOF} から計算"),
            ("屋根が切れない長さなら、長崎の佐世保の、およそ960メートルです。", "屋根が切れない|佐世保の約960m", "中小機構の資料 ／ © OpenStreetMap contributors と空中写真"),
            ("高松の兵庫町の商店街は、昔、お城の堀のふちの、町でした。", "高松の商店街は|お城の堀のふち", "高松兵庫町商店街、高松市の資料 ／ 画：模式図"),
            ("あなたの街の商店街は、昔、何の道だったのでしょうか？", "あなたの街の|商店街は昔は何？", "画：模式図"),
        ],
        basis=["3. いちばん長い物", "3. 物差し 1 高松中央商店街 約 2,804 m", "3. 物差し 2 天神橋筋 約 1,674 m", "3. 物差し 3 佐世保 公表 960 m、測って約 957 m", "7. 道はもとは何だったか (高松の兵庫町)", "7. 道はもとは何だったか"],
        note="順位は測れた屋根の中での話。仙台の中心は測れていない。",
        description=f"""「日本一長いアーケード」は、測り方で答えが変わります。枝分かれを全部足すと高松中央商店街の約2.8km、まっすぐな1本では大阪の天神橋筋商店街の約1.7km、屋根が一度も切れない長さでは佐世保の三ヶ町と四ヶ町の約960mでした。

OpenStreetMapに描かれた屋根と空中写真から測れた商店街の中での答えです。仙台の中心の商店街などは測れていません。すき間が30m以内なら続きとみなし、すき間の長さは足していません。天神橋筋は商店街としては約2.6kmとされ、ここでは屋根のある部分だけを足しました。

出典・素材
屋根の線　{S_OSM}
佐世保　中小企業基盤整備機構 https://machi.smrj.go.jp/machi/closeup/town/090306sasebo.html
高松の兵庫町　https://www.hyougomachi.com/about/
空中写真　{S_GSI}""",
    ),
}


@lru_cache(1)
def roofs():
    return json.loads((HERE / "out/data/arcade-shopping-streets-roofs.json").read_text())


@lru_cache(1)
def rates():
    rows = (CACHE.parent / "arcade-shopping-streets/pref_table.csv").read_text().splitlines()[1:]
    return {r.split(",")[0]: float(r.split(",")[3]) for r in rows}


def arcade(a, u, roof=1.0, cy=440, walk=True):
    """商店街を正面から見た絵。奥へ続く店と、丸い屋根。"""
    vx, vy = 490, cy + 160  # 奥の点
    poly(a, [(40, 1080), (940, 1080), (vx + 60, vy + 60), (vx - 60, vy + 60)], HIGH)
    for side in (-1, 1):
        for k in range(4):
            q0, q1 = 0.72**k, 0.72 ** (k + 1)
            x0, x1 = vx + side * 450 * q0, vx + side * 450 * q1
            t0, t1 = vy - 210 * q0, vy - 210 * q1
            b0, b1 = vy + 470 * q0, vy + 470 * q1
            poly(a, [(x0, t0), (x1, t1), (x1, b1), (x0, b0)], (LAND, "#5d5b62")[k % 2])
            c = (MINT, CORAL, ICE, WHITE)[k]
            poly(a, [(x0, t0 + 190 * q0), (x1, t1 + 190 * q1), (x1, t1 + 270 * q1), (x0, t0 + 270 * q0)], c)
    n = 6
    for k in range(n - 1, -1, -1):  # 奥から手前へ、屋根の骨
        g = seg(roof, (n - 1 - k) / n, (n - k) / n)
        if g <= 0:
            continue
        q = 0.72**k
        t = np.linspace(math.pi, 2 * math.pi, 60)
        p = np.stack([vx + 450 * q * np.cos(t), vy - 210 * q + 270 * q * np.sin(t)], 1)
        if k < n - 1 and g > 0.5:
            q2 = 0.72 ** (k + 1)
            p2 = np.stack([vx + 450 * q2 * np.cos(t), vy - 210 * q2 + 270 * q2 * np.sin(t)], 1)
            poly(a, np.vstack([p, p2[::-1]]), WATER, 0.75)
        line(a, p, WHITE, max(4, round(16 * q)), g, halo=False)
    if walk:
        for i, (x, s) in enumerate(((330, 1.5), (600, 1.2), (470, 0.8))):
            person(a, x + 14 * math.sin(u * 9 + i), 1010 - 200 * (1.5 - s) + 22 * u * s, s, (ICE, CORAL, WHITE)[i] if i < 2 else "#5d5b62")


def arcade_west(j, u):
    if j == 0:
        cam = drift(fit(129.4, 30.9, 142.2, 41.6, (20, 60, 960, 1040)), u, 0.05)
        top = max(rates().values())
        a = land(cam, {p: mix(LAND, MINT if p in WESTERN else ICE, seg(u, -0.3, 0.35) * min(1, 0.2 + v / top * 1.3)) for p, v in rates().items()})
        put(a, 60, 120, "アーケード商店街", 108, WHITE, 1, "l")
        put(a, 60, 250, "西に多い", 130, MINT, 1, "l")
        ask(a, 800, 780, 320, WHITE, 1, u)
        note(a, "色が明るいほど、人口あたりの数が多い", 940, 1035, "r")
        return a
    if j == 1:
        a = blank()
        dot(a, 800, 170, 95, CORAL, 0)
        for i in range(9):
            t = math.radians(100 + 13 * i)
            d = 130 + 20 * math.sin(u * 20 + i)
            line(a, [(800 + d * math.cos(t), 170 + d * math.sin(t)), (800 + (d + 70) * math.cos(t), 170 + (d + 70) * math.sin(t))], CORAL, 14, halo=False)
        q = seg(u, 0.1, 0.4)
        for i in range(7):  # 屋根に当たって止まる日ざし
            x = 130 + 105 * i
            f = (u * 2.2 + i * 0.17) % 1
            line(a, [(x + 160 - 90 * f, 300 + 170 * f), (x + 125 - 90 * f, 365 + 170 * f)], CORAL, 11, halo=False)
        line(a, [(80, 570), (80 + 820 * q, 570)], WHITE, 34)
        for x in (110, 870):
            line(a, [(x, 570), (x, 960)], GREY, 18, halo=False)
        box(a, 0, 960, 1080, 1080, LAND)
        for i, x in enumerate((230, 380)):
            person(a, x + 12 * math.sin(u * 8 + i), 955, 1.5, ICE)
        box(a, 540, 850, 820, 955, BROWN)
        for i in range(5):
            dot(a, 575 + 52 * i, 832, 30, (MINT, WHITE)[i % 2], 3)
        put(a, 60, 120, "日ざしよけ", 104, WHITE, 1, "l")
        note(a, "模式図 理由は研究者の説")
        return a
    if j == 2:
        cam = drift(JAPAN, u, 0.05)
        q = seg(u, 0.05, 0.4)
        a = land(cam, {p: mix(LAND, MINT if p in WESTERN else ICE, q) for p in rates()})
        put(a, 60, 170, "西 12.3件", 140, MINT, seg(u, 0.2, 0.35), "l")
        put(a, 930, 920, "東 2.4件", 140, ICE, seg(u, 0.35, 0.5), "r")
        note(a, "人口100万人あたり、一覧にある数")
        return a
    if j == 3:
        a = blank()
        put(a, 60, 120, "1年に降る雨", 104, WHITE, 1, "l")
        vbars(a, u, [("高松", 1150, "1150mm", MINT), ("東京", 1598, "1598mm", ICE)], base=880, top=360, width=230, size=110, word=100, end=0.45)
        for i in range(26):
            x = (i * 137) % 900 + 60
            y = (i * 211 + u * 1500) % 760 + 200
            if (240 < x < 330 or 690 < x < 760) and y > 250:
                line(a, [(x, y), (x - 8, y + 34)], WHITE, 6, halo=False)
        return a
    if j == 4:
        a = blank()
        put(a, 490, 95, "布の日よけがあった割合", 78, WHITE)
        for name, n, c, y0 in (("西", 18, MINT, 190), ("東", 3, ICE, 610)):  # 50 のうち 18 (36%) と 3 (6%)
            q = seg(u, 0.05, 0.45)
            for i in range(50):
                px, py = 95 + 61 * (i % 10), y0 + 70 * (i // 10)
                box(a, px - 23, py, px + 23, py + 36, LAND)
                if i < n and q * n > i + 0.5:
                    b = 4 * math.sin(u * 16 + i)
                    poly(a, [(px - 29, py - 10), (px + 29, py - 10), (px + 23, py + 12 + b), (px - 23, py + 12 + b)], c)
            put(a, 810, y0 + 50, name, 120, WHITE)
            put(a, 835, y0 + 210, f"{n * 2}%", 140, c, seg(u, 0.3, 0.45))
        note(a, "昭和10年（1935年）の調査から計算")
        return a
    a = blank()
    y = 610
    q = seg(u, 0, 0.75)
    box(a, 0, y + 150, 1080, y + 230, HIGH)
    for i in range(14):
        x = 30 + i * 100 - 260 * u
        box(a, x - 40, y, x + 40, y + 150, (LAND, "#5d5b62")[i % 2])
        box(a, x - 40, y + 20, x + 40, y + 52, (MINT, CORAL, ICE)[i % 3])
    line(a, [(-10, y - 20), (1090, y - 20)], WHITE, 30)
    arrow(a, (60, y + 330), (930, y + 330), MINT, 18, q)
    put(a, 490, 250, "何メートル？", 150, WHITE)
    note(a)
    return a


def draw_roofs(a, cam, key, u, end=0.5, color=MINT):
    rs = roofs()[key]
    c = np.mean(np.vstack(rs), 0)
    rs = sorted(rs, key=lambda g: np.hypot(*(np.mean(g, 0) - c)))
    n = len(rs)
    for i, g in enumerate(rs):
        line(a, xy(cam, np.array(g)), WHITE, 34, seg(u, end * i / n, end * (i + 1) / n), halo=False)
    for i, g in enumerate(rs):
        line(a, xy(cam, np.array(g)), color, 22, seg(u, end * i / n, end * (i + 1) / n), halo=False)


def longest_arcade(j, u):
    if j == 0:
        a = blank()
        arcade(a, u, 0.4 + 0.6 * seg(u, 0, 0.4))
        f = seg(u, 0.1, 0.7)
        line(a, [(490, 1040), (490, 1040 - 390 * max(f, 0.02))], CORAL, 18)
        put(a, 490, 250, "何メートル？", 150, WHITE, seg(u, 0.05, 0.2))
        return a
    if j == 1:
        cam = drift(fit(134.0462, 34.3348, 134.0558, 34.3472, (60, 110, 560, 1000)), u, 0.05)
        a = blank()
        draw_roofs(a, cam, "takamatsu", u)
        for p in (0.62, 0.8, 0.95):
            if u > p - 0.12:
                run(a, xy(cam, np.array(max(roofs()["takamatsu"], key=len))), (u - p + 0.12) / 0.12)
        put(a, 940, 400, "高松", 150, WHITE, 1, "r")
        put(a, 940, 560, "約2800m", 130, MINT, seg(u, 0.3, 0.45), "r")
        note(a, "屋根の線。測れた中で最長")
        return a
    if j == 2:
        cam = drift(fit(135.5055, 34.694, 135.5165, 34.7165, (40, 60, 420, 1010)), u, 0.04)
        a = blank()
        draw_roofs(a, cam, "tenjin", u)
        put(a, 940, 330, "大阪", 130, WHITE, 1, "r")
        put(a, 940, 480, "天神橋筋", 104, WHITE, 1, "r")
        put(a, 940, 660, "約1700m", 140, MINT, seg(u, 0.3, 0.45), "r")
        for k in range(3):  # 歩く人の列
            person(a, 600 + 120 * k + 90 * u, 960, 1.1, (ICE, WHITE, CORAL)[k])
        return a
    if j == 3:
        a = blank()
        put(a, 490, 130, "約960m", 190, MINT, seg(u, 0.3, 0.45))
        for y, name, gaps, c in ((400, "佐世保は切れない", (), MINT), (740, "大阪は道で切れる", ((0.16, 0.21), (0.5, 0.55), (0.6, 0.65)), ICE)):
            put(a, 60, y - 90, name, 84, WHITE, 1, "l")
            box(a, 60, y + 60, 940, y + 150, LAND)
            q = seg(u, 0.05, 0.5)
            t = 0.0
            for g0, g1 in [*gaps, (1, 1)]:
                if q > t:
                    line(a, [(60 + 880 * t, y + 30), (60 + 880 * min(g0, q), y + 30)], c, 40, halo=False)
                t = g1
            for g0, g1 in gaps:
                box(a, 60 + 880 * g0, y + 60, 60 + 880 * g1, y + 150, HIGH)
            person(a, 90 + 800 * u, y + 148, 0.62, WHITE)
        note(a, "模式図。大阪の切れ目は道の幅")
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.35, 0.6)
        waves(a, 800, u, WATER, 10)
        poly(a, [(0, 800), (330, 800), (400, 1080), (0, 1080)], BROWN)  # お城の側
        for i in range(5):
            for k in range(3):
                box(a, 20 + 66 * i, 812 + 84 * k, 78 + 66 * i, 886 + 84 * k, "#85705f")
        box(a, 60, 610, 300, 800, HIGH)
        poly(a, [(20, 615), (340, 615), (270, 520), (90, 520)], "#5d5b62")
        box(a, 110, 420, 250, 522, HIGH)
        poly(a, [(70, 425), (290, 425), (180, 320)], "#5d5b62")
        box(a, 640, 800, 1080, 1080, BROWN)
        for i in range(3):
            house(a, 720 + 125 * i, 800, 0.85, HIGH, CORAL)
        put(a, 490, 130, "堀のふちの町", 120, WHITE)
        put(a, 500, 930, "堀", 130, ICE, 1 - q)
        if q > 0:  # 堀が道になり、屋根が掛かる
            box(a, 330, 800, 640, 1080, HIGH, q)
            t = np.linspace(math.pi, 2 * math.pi, 50)
            line(a, np.stack([485 + 160 * np.cos(t), 720 + 150 * np.sin(t)], 1), MINT, 24, q)
            person(a, 485, 960, 1.2, "#5d5b62")
        put(a, 700, 430, "いまは商店街", 84, MINT, seg(u, 0.6, 0.72))
        note(a)
        return a
    a = blank()
    arcade(a, u, 1)
    k = int(u * 12) % 3
    for i, w in enumerate(("川", "堀", "街道")):
        put(a, 230 + 260 * i, 560, w, 130, MINT if i == k else WHITE)
    ask(a, 490, 800, 260, WHITE, 1, u)
    return a
