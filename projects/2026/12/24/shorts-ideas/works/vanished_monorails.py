"""消えたモノレール。根拠は projects/_ideas/vanished-monorails/research/findings.md と monorails.csv。"""

from kit import *

C_HIMEJI = "姫路市の記録（ひめじの読み物）"
C_LIST = "大阪府「日本のモノレールの歴史」、国土交通省の廃止の一覧"
# 名前, 長さ km, 園へ向かう, 道路の一部として助けた, 経度, 緯度, 消えた (monorails.csv)
ROWS = [("上野", 0.3, 1, 0, 139.77, 35.715, 1), ("犬山", 1.2, 1, 0, 136.95, 35.391, 1), ("よみうりランド", 3.0, 1, 0, 139.517, 35.624, 1),
        ("東山公園", 0.5, 1, 0, 136.978, 35.157, 1), ("東京", 17.8, 0, 0, 139.757, 35.6, 0), ("向ヶ丘遊園", 1.1, 1, 0, 139.569, 35.614, 1),
        ("ドリームランド", 5.3, 1, 0, 139.51, 35.37, 1), ("姫路", 1.6, 0, 0, 134.683, 34.827, 1), ("湘南", 6.6, 0, 0, 139.5, 35.33, 0),
        ("北九州", 8.8, 0, 1, 130.88, 33.85, 0), ("千葉", 15.2, 0, 1, 140.13, 35.62, 0), ("大阪", 28.0, 0, 1, 135.52, 34.8, 0),
        ("スカイレール", 1.3, 0, 0, 132.593, 34.427, 1), ("多摩", 16.0, 0, 1, 139.42, 35.68, 0), ("ディズニー", 5.0, 1, 0, 139.88, 35.63, 0),
        ("ゆいレール", 17.0, 0, 1, 127.7, 26.22, 0)]  # fmt: skip
assert len(ROWS) == 16 and sum(r_[6] for r_ in ROWS) == 8 and sum(r_[2] for r_ in ROWS) == 7
assert all(r_[6] for r_ in ROWS if r_[1] < 2) and sum(r_[1] < 2 for r_ in ROWS) == 6

WORKS = {
    "himeji-station-in-building": dict(
        probe="B2",
        title="姫路のモノレールは、なぜビルの中に駅があった？",
        sub="兵庫県姫路市 ｜ 1966年のモノレール",
        head="なぜビルの中に駅？",
        lines=[
            ("姫路市のモノレールは、なぜ、ビルの中に、駅があったのでしょうか？", "姫路のモノレール|なぜビルの中に駅？", C_HIMEJI),
            ("市の記録では、道路の真ん中に造れず、道ぞいのビルに駅を入れたからです。", "道路の真ん中に造れず|ビルに駅を入れた", C_HIMEJI),
            ("道路に造る案は、当時の建設大臣に、断られたと伝わっています。", "道路に造る案は|断られたと伝わる", C_HIMEJI),
            ("ビルの3階と4階が駅で、その上は、人が住む部屋でした。", "3階と4階が駅|上は住宅だった", C_HIMEJI),
            ("モノレールが止まる前の支出は、収入の、およそ10倍でした。", "止まる前の支出は|収入の約10倍", "1985年4月19日 衆議院運輸委員会の会議録"),
            ("では、日本で消えたモノレールは、全部で、いくつあるでしょうか？", "日本で消えた|モノレールはいくつ？", C_LIST),
        ],
        basis=["なぜ国は助けたか、姫路市の記録", "同じ (道路の真ん中に造る案は通らなかった) / 雑学 4 章", "同じ (市の読み物が伝える話。大臣の側の記録は見ていない)", "雑学 4 章 (1、2 階が店、3、4 階が駅、5〜10 階が公団の住宅)",
               "なぜ消えたか、姫路 (収入 1,900 万円、支出 1 億 8,000 万円)", "数 (8 本。もう 1 本で答える)"],
        note="大臣に断られた話は、姫路市の読み物だけが根拠。「伝わる」を外さない。",
        description=f"""1966年に開業した姫路市のモノレールには、ビルの中に大将軍（だいしょうぐん）駅がありました。姫路市の記録によると、市は道路の真ん中に線を造りたかったものの、当時の建設大臣に断られ、道路ぞいにビルを建てて駅を入れたと伝えています。1階と2階が店、3階と4階が駅、5階から10階が住宅でした。ビルは2017年に解体を終えました。

大臣の側の記録は確かめていません。支出と収入は、国会で説明された、1974年に休止する前の数字です（収入1,900万円、支出1億8,000万円）。ビルの絵は模式図です。

出典・素材
モノレールの記録　姫路市 https://www.city.himeji.lg.jp/himemono/0000005782.html
収入と支出　国会会議録 1985年4月19日 衆議院運輸委員会 https://kokkai.ndl.go.jp/txt/110203830X01019850419/6""",
    ),
    "monorails-lost-count": dict(
        title="日本を走った16本のモノレールのうち、消えたのはいくつ？",
        sub="日本のモノレール ｜ 1957年から",
        head="いくつ消えた？",
        lines=[
            ("日本を走ったモノレールは、16本。そのうち、いくつ消えたでしょうか？", "モノレール16本|いくつ消えた？", "免許などを受けた路線、2026年 ／ 大阪府と国土交通省の一覧"),
            ("消えたのは、8本。ちょうど半分です。", "消えたのは8本|ちょうど半分", C_LIST),
            ("遊園地や動物園などへ向かう7本は、6本が消えました。", "園へ向かう7本は|6本が消えた", C_LIST),
            ("2キロより短い6本は、全部、消えています。", "2キロより短い6本は|全部消えた", C_LIST),
            ("道路の一部として、国が助けた5本は、1本も消えていません。", "国が助けた5本は|1本も消えていない", "国の補助の資料（都市と交通 06号）、国会会議録"),
            ("消えた姫路のモノレールは、なぜ、ビルの中に駅があったのでしょうか？", "姫路のモノレール|なぜビルの中に駅？", C_HIMEJI),
        ],
        basis=["数え方 / 数", "数 (16 本、消えた 8 本) / 親の点検", "数 (7 本のうち 6 本) / monorails.csv", "数 (2 km より短い 6 本) / monorails.csv", "数 / なぜ国は助けたか (5 本は 0 本)", "なぜ国は助けたか (もう 1 本で答える)"],
        note="「国が助けたから残った」「短いから消えた」と、原因のようには書かない。5本はどれも8キロより長い通勤と通学の足でもある。",
        description=f"""鉄道や軌道の許しを受けて客を運んだモノレールは、2026年の時点で16本を数えました。消えたのは、上野、犬山、よみうりランド、東山公園、向ヶ丘遊園、ドリームランド、姫路、スカイレールの8本です。1つの会社の路線網を1本と数え、園の中だけの乗り物、博覧会の間だけの物、新交通システムは入れていません。

園へ向かう7本のうち、残ったのはディズニーリゾートラインです。長さや国の助けは、並べて比べた物で、消えた原因だと示す物ではありません。

出典・素材
モノレールの一覧　大阪府（資料提供 日本モノレール協会） https://www.pref.osaka.lg.jp/o130090/toshikotsu/monorail/monohistory1.html
廃止の日と長さ　国土交通省「鉄軌道の廃止実績」 https://www.mlit.go.jp/statistics/details/content/001737586.pdf
国の助け　「都市と交通」06号 http://jtpa.or.jp/contents/pdf/toshi06.pdf
{S_PREF}""",
    ),
}


def mono(a, x, y, s=1.0, color=MINT):
    """桁にまたがるモノレール 2 両。x は真ん中、y は桁の上の面。"""
    for k in (-1, 1):
        c = x + k * 118 * s
        box(a, c - 112 * s, y - 105 * s, c + 112 * s, y + 18 * s, color)
        for i in range(3):
            box(a, c - 92 * s + 66 * s * i, y - 84 * s, c - 42 * s + 66 * s * i, y - 36 * s, BG)


def beam(a, y, x0=0, x1=1080, posts=(150, 490, 830), foot=960, w=34):
    for x in posts:
        box(a, x - 24, y, x + 24, foot, GREY)
    box(a, x0, y, x1, y + w, GREY)


def tower(a, x, floors=10, y=990, h=74, w=360, lit=0.0):
    """10 階建てのビル。lit は 3 階と 4 階の明るさ。"""
    for i in range(floors):
        top = y - h * (i + 1)
        c = mix(HIGH, MINT, lit) if i in (2, 3) else HIGH
        box(a, x - w / 2, top, x + w / 2, top + h - 6, c)
        if i not in (2, 3):
            for k in range(5):
                box(a, x - w / 2 + 24 + 66 * k, top + 16, x - w / 2 + 66 + 66 * k, top + 48, mix(HIGH, BG, 0.6))
    return y - h * 4, y - h * 2


def himeji_station_in_building(j, u):
    a = blank()
    if j == 0:
        top, bottom = tower(a, 490)
        y = bottom - 40
        box(a, 0, y, 1080, y + 30, GREY)
        x = -260 + 1500 * ((u * 1.05) % 1)
        mono(a, x, y, 0.95)
        for k in (0, 1):  # ビルの壁で、中に入った車両を隠す
            box(a, 310 + 320 * k, top, 350 + 320 * k, bottom - 6, HIGH)
        put(a, 490, 110, "姫路市", 130, WHITE)
        ask(a, 830, 430, 340, WHITE, seg(u, 0.2, 0.35), u)
        return a
    if j == 1:
        box(a, 0, 960, 1080, 1080, LAND)
        box(a, 60, 960, 560, 990, GREY)
        for i in range(3):
            car(a, 60 + (170 * i + 360 * u) % 480, 962, 0.62, WHITE)
        q, g = seg(u, 0.05, 0.25), seg(u, 0.35, 0.6)
        c = mix(CORAL, LAND, 0.4 * q)
        box(a, 290, 620, 330, 960, c)
        box(a, 200, 600, 420, 640, c)
        cross(a, 310, 740, 105, CORAL, q, 28)
        if g > 0:
            for i in range(int(10 * g + 0.01)):
                y = 960 - 62 * (i + 1)
                box(a, 630, y, 930, y + 57, MINT if i in (2, 3) else HIGH)
            if g > 0.95:
                put(a, 780, 805, "駅", 104, WHITE, seg(u, 0.55, 0.65))
        put(a, 60, 130, "道路の真ん中", 110, CORAL, 1, "l")
        put(a, 940, 265, "道ぞいのビル", 110, MINT, seg(u, 0.4, 0.52), "r")
        note(a)
        return a
    if j == 2:
        poly(a, [(330, 960), (650, 960), (560, 330), (420, 330)], LAND)
        for i in range(6):
            t = ((i + u * 2) % 6) / 6
            y = 350 + 600 * t * t
            box(a, 490 - 4 - 6 * t, y, 490 + 4 + 6 * t, y + 16 + 40 * t, WHITE)
        for y, s in ((930, 1.0), (640, 0.62), (450, 0.38)):
            box(a, 490 - 22 * s, y - 210 * s, 490 + 22 * s, y, GREY)
            box(a, 490 - 120 * s, y - 235 * s, 490 + 120 * s, y - 195 * s, GREY)
        for i in range(2):
            t = ((u * 1.2 + i / 2) % 1) ** 2
            car(a, 490 + (1 - 2 * i) * (45 + 85 * t), 370 + 590 * t, 0.2 + 0.75 * t, WHITE)
        g = seg(u, 0.3, 0.45)
        put(a, 490, 150, "道路に造る案", 140, WHITE)
        if g > 0:
            k = 1 + 0.5 * (1 - g)
            box(a, 490 - 330 * k, 560 - 130 * k, 490 + 330 * k, 560 + 130 * k, CORAL)
            box(a, 490 - 305 * k, 560 - 105 * k, 490 + 305 * k, 560 + 105 * k, BG)
            put(a, 490, 560, "断られたと伝わる", 70, CORAL, g)
        note(a, "模式図。姫路市の読み物による")
        return a
    if j == 3:
        top, bottom = tower(a, 300, lit=seg(u, 0.1, 0.3), y=1010, h=88, w=420)
        x = -200 + 520 * seg(u, 0.25, 0.55)
        box(a, 0, bottom - 42, 510, bottom - 12, GREY)
        mono(a, x, bottom - 42, 0.85, WHITE)
        put(a, 545, (top + bottom) / 2 - 6, "3・4階 駅", 92, MINT, seg(u, 0.15, 0.3), "l")
        put(a, 545, top - 270, "上は住宅", 98, WHITE, seg(u, 0.5, 0.62), "l")
        put(a, 545, bottom + 85, "下は店", 98, GREY, seg(u, 0.35, 0.47), "l")
        for i in range(5):
            if u > 0.55 and (int(u * 14) + i) % 3:
                box(a, 114 + 66 * i, top - 88 * (1 + i % 5) + 16, 156 + 66 * i, top - 88 * (1 + i % 5) + 48, MINT)
        return a
    if j == 4:
        vbars(a, u, [("収入", 0.19, "1900万円", MINT), ("支出", 1.8, "1億8000万円", CORAL)], top=370, size=92, word=110, end=0.45, width=230)
        put(a, 60, 120, "約10倍", 190, CORAL, seg(u, 0.4, 0.5), "l")
        if u > 0.45:
            for k in range(3):
                y = 850 - ((u * 900 + 170 * k) % 500)
                ring(a, 715, y, 30, WHITE, 8)
        return a
    cam = drift(JAPAN, u, 0.05)
    a = land(cam)
    put(a, 60, 130, "消えたのは？", 130, WHITE, 1, "l")
    n = int(16 * seg(u, 0, 0.45) + 0.01)
    for i, r_ in enumerate(sorted(ROWS, key=lambda v: v[4])[:n]):
        p = xy(cam, (max(r_[4], 129.6), max(r_[5], 31.2)))
        dot(a, *p, 15 + 6 * math.sin(u * 24 + i), MINT)
    ask(a, 800, 820, 330, WHITE, 1, u)
    return a


def shed(a, u, rows, gone, q, y0=300, step=190, cols=4):
    for i, name in enumerate(rows):
        x, y = 145 + 230 * (i % cols), y0 + step * (i // cols)
        c = mix(MINT, LAND, q if gone[i] else 0)
        mono(a, x + (5 * math.sin(u * 18 + i) if not gone[i] else 0), y, 0.42, c)
        box(a, x - 108, y + 8, x + 108, y + 24, GREY if not gone[i] else mix(GREY, LAND, q))


def monorails_lost_count(j, u):
    if j == 0:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        n = int(16 * seg(u, 0.02, 0.4) + 0.01)
        for i, r_ in enumerate(sorted(ROWS, key=lambda v: v[4])[:n]):
            p = xy(cam, (max(r_[4], 129.6), max(r_[5], 31.2)))
            dot(a, *p, 15 + 5 * math.sin(u * 24 + i), MINT)
        put(a, 60, 150, "16本", 230, MINT, 1, "l")
        put(a, 60, 350, "いくつ消えた？", 104, WHITE, seg(u, 0.3, 0.42), "l")
        note(a, "沖縄の点は、九州の南に寄せた")
        return a
    if j == 1:
        a = blank()
        rows = sorted(ROWS, key=lambda v: -v[6])
        g = [seg(u, 0.05 + 0.05 * i, 0.12 + 0.05 * i) for i in range(16)]
        for i, r_ in enumerate(rows):
            x, y = 145 + 230 * (i % 4), 480 + 160 * (i // 4)
            c = mix(MINT, LAND, g[i]) if r_[6] else MINT
            mono(a, x + (0 if r_[6] else 7 * math.sin(u * 18 + i)), y, 0.42, c)
            box(a, x - 108, y + 8, x + 108, y + 24, GREY)
            if r_[6]:
                cross(a, x, y - 18, 42, CORAL, g[i], 14)
        put(a, 490, 190, "8本", 320, CORAL)
        return a
    if j == 2:
        a = blank()
        x0, y0, r_ = 250, 640, 190  # 観覧車
        poly(a, [(x0, y0), (x0 - 130, 960), (x0 - 90, 960)], GREY)
        poly(a, [(x0, y0), (x0 + 130, 960), (x0 + 90, 960)], GREY)
        ring(a, x0, y0, r_, WHITE, 12)
        for k in range(8):
            t = u * 2 + k * math.pi / 4
            p = (x0 + r_ * math.cos(t), y0 + r_ * math.sin(t))
            line(a, [(x0, y0), p], GREY, 6, halo=False)
            dot(a, *p, 26, (MINT, CORAL)[k % 2])
        for i in range(7):
            y = 330 + 108 * i
            gone = i < 6
            q = seg(u, 0.1 + 0.055 * i, 0.17 + 0.055 * i) if gone else 0
            mono(a, 720, y, 0.42, mix(MINT, LAND, q))
            box(a, 612, y + 8, 828, y + 22, GREY)
            if gone:
                cross(a, 720, y - 18, 38, CORAL, q, 13)
        put(a, 490, 120, "7本のうち6本", 140, CORAL)
        return a
    if j == 3:
        a = blank()
        rows = sorted(ROWS, key=lambda v: v[1])
        for i, r_ in enumerate(rows):
            y = 330 + 40 * i
            q = seg(u, 0.03 + 0.02 * i, 0.15 + 0.02 * i)
            box(a, 60, y, 60 + max(860 * r_[1] / 28 * q, 2), y + 28, CORAL if r_[6] else MINT)
        x = 60 + 860 * 2 / 28
        line(a, [(x, 290), (x, 980)], WHITE, 6, seg(u, 0.35, 0.5), (16, 14))
        put(a, 60, 110, "2キロより短い", 116, WHITE, 1, "l")
        put(a, 60, 235, "6本とも消えた", 116, CORAL, seg(u, 0.4, 0.52), "l")
        k = int(u * 24) % 6
        ring(a, 60 + 860 * rows[k][1] / 28 + 36, 344 + 40 * k, 16, WHITE, 6)
        put(a, 930, 560, "緑は残る線", 84, MINT, 1, "r")
        return a
    if j == 4:
        a = blank()
        box(a, 0, 900, 1080, 1010, LAND)
        for i in range(9):
            x = (140 * i - u * 700) % 1260 - 120
            box(a, x, 950, x + 70, 962, WHITE)
        beam(a, 640, posts=(110, 300, 490, 680, 870), foot=900)
        for i in range(5):
            g = seg(u, 0.05 + 0.07 * i, 0.13 + 0.07 * i)
            if g > 0:
                ring(a, 110 + 190 * i, 770, 62 * g, MINT, 12)
                dot(a, 110 + 190 * i, 770, 30 * g, MINT, 0)
        mono(a, -200 + 1300 * u, 640, 1.15)
        car(a, 200 + 560 * ((u * 1.6) % 1), 990, 0.8, WHITE)
        put(a, 490, 140, "5本", 220, MINT)
        put(a, 490, 340, "消えた線は 0", 130, WHITE, seg(u, 0.35, 0.48))
        return a
    a = blank()
    top, bottom = tower(a, 330)
    y = bottom - 40
    box(a, 0, y, 1080, y + 30, GREY)
    mono(a, 1250 - 1500 * ((u * 1.05) % 1), y, 0.95, CORAL)
    for k in (0, 1):
        box(a, 150 + 320 * k, top, 190 + 320 * k, bottom - 6, HIGH)
    put(a, 490, 110, "ビルの中に駅？", 124, WHITE)
    ask(a, 780, 440, 380, WHITE, seg(u, 0.15, 0.3), u)
    return a
