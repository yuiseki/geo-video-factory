"""稲毛の昔の浜と、東京湾と大阪湾の海水浴場。根拠は projects/_ideas/vanished-beaches/research/findings.md。"""

import csv

from kit import *

C_SEA = f"海岸線：{OSM} ／ 昔の浜：空中写真から読み取り"
C_LIST = "「観光施設便覧」1961年版の名簿"
C_LISTM = f"{C_LIST} ／ 海岸線：{OSM}"

WORKS = {
    "inage-beach": dict(
        probe="C3",
        title="千葉市の稲毛海水浴場の跡は、なぜ海から2.4キロも離れている？",
        sub="千葉市稲毛区 ｜ 明治から昭和",
        head="なぜ海から2.4km？",
        lines=[
            ("稲毛海水浴場の跡は、なぜ、海から2.4キロも遠いのでしょうか？", "稲毛の海水浴場の跡|なぜ海から遠い？", C_SEA),
            ("沖の海が埋め立てられて、大きな街になったからです。", "沖を埋め立てて|海が街になった", "千葉市の資料"),
            ("昔の波打ちぎわは、いまの、国道14号のあたりです。", "昔の波打ちぎわは|国道14号のあたり", C_SEA),
            ("昔の浜から、広い海までは、まっすぐ測って、およそ2.4キロ。", "昔の浜から広い海|およそ2.4km", C_SEA),
            ("昭和51年、街の先に、砂を運んで、浜を造りました。", "昭和51年に新しい浜|砂は人が運んだ", "千葉市の資料"),
            ("東京湾と大阪湾の海水浴場は、いくつ、陸の中になったでしょうか？", "東京湾と大阪湾で|いくつ陸になった？", C_LIST),
        ],
        basis=[
            "4. いまの海までの距離: 稲毛 約 2.4 km (beaches.csv 2443 m)",
            "3. 終わりの年の根拠: 埋め立ては 1961 年から",
            "beaches.csv: 渚はいまの国道 14 号のあたり",
            "4. 広い海まで 約 2.4 km",
            "6. 人の造った浜: いなげの浜 1976 年、日本初の人工海浜、砂 75 万立方メートル",
            "答えは bays-beaches で答える (28 のうち 17)",
        ],
        note="「広い海まで」を外さない。近くには約430mの所に水路がある。いなげの浜では泳げるので「稲毛では泳げない」と言わない。",
        description=f"""千葉市の稲毛には、1888年に開いた海水浴場がありました。1961年から沖の埋め立てが進み、昔の浜は街の中になりました。

2.4キロは、昔の浜から、東京湾の広い海までの直線の距離です。近くの水路までなら、もっと短くなります。昔の浜の線は、1945〜50年ごろの空中写真から読み取った見当です。沖には、1976年に造られた人工の砂浜「いなげの浜」があります。

出典・素材
千葉市稲毛区 https://www.city.chiba.jp/inage/somu/villa.html
千葉市 稲毛海浜公園 https://www.city.chiba.jp/toshi/koenryokuchi/ryokusei/rinyu-aru-youhinnkouji.html
昔の浜の線　{S_GSI}（1945〜50年ごろの空中写真）を見て作成
海岸線　{S_OSM}""",
    ),
    "bays-beaches": dict(
        title="東京湾と大阪湾の海水浴場28か所、陸の中になったのはいくつ？",
        sub="1961年版の名簿に載る28か所",
        head="いくつ陸になった？",
        lines=[
            ("東京湾と大阪湾の海水浴場は、いくつ、陸の中になりましたか？", "2つの湾の海水浴場|いくつ陸になった？", C_LIST),
            ("1961年の名簿に載る28か所のうち、17か所です。", "名簿の28か所で|17か所が陸の中", C_LIST),
            ("東京湾では、16か所のうち、12か所の浜が、陸の中です。", "東京湾は|16のうち12", C_LISTM),
            ("大阪湾では、12か所のうち、5か所の浜が、陸の中です。", "大阪湾は|12のうち5", C_LISTM),
            ("甲子園の浜では、埋め立ての前に、水の汚れで、泳げなくなりました。", "甲子園の浜は|水の汚れで閉じた", "甲子園浜の資料、国会会議録"),
            ("あなたの街から、いちばん近い、泳げる海は、何キロ先でしょうか？", "あなたの街から|泳げる海まで何km", C_LIST),
        ],
        basis=[
            "3. 母集団は 1961 年版の名簿",
            "1. 答え: 28 か所のうち 17 か所は陸の中。親の点検で一致",
            "3. 東京湾の内側 16 か所。陸の中 12",
            "3. 大阪湾 12 か所。陸の中 5",
            "5 の b: 香櫨園、甲子園、芦屋の 3 か所は、埋め立ての前に水の汚れで閉じた",
            "問い",
        ],
        note="「名簿に載る28か所」を外さない。湾にあった全部の海水浴場ではない。木更津の1か所は確かめられず、画では灰色。夏の前に出すのもよい。",
        description=f"""1961年版の「観光施設便覧」の名簿に載る、東京湾と大阪湾の海水浴場28か所を追いました。17か所は、泳いだ浜が、いまは陸の中にあります。4か所は、浜は残りますが海水浴場は終わりました。6か所は泳げる浜が続いているか、砂を足して戻りました。東京湾の1か所（木更津）は確かめられず、画では灰色にしました。

名簿に載る所の数で、2つの湾にあった全部の海水浴場ではありません。名簿は数年遅れることがあり、1961年に全部が開いていたという意味でもありません。点の位置は、資料と昔の空中写真から決めた見当です。

出典・素材
日本観光協会「観光施設便覧」1961年版ほか 国立国会図書館 https://dl.ndl.go.jp/pid/1692706
甲子園浜の歴史 http://npo-koshienhama.com/history.html
昔の浜の位置　{S_GSI}（1945〜50年ごろの空中写真）を見て作成
海岸線　{S_OSM}""",
    ),
}
SHORE = [(140.052 + x / 940 * 0.04, 35.644 - y / 867 * 0.03) for x, y in ((300, -130), (425, 0), (560, 135), (690, 250), (800, 370), (940, 555), (1090, 770))]
BEACH = (140.08109, 35.63516)


@lru_cache(1)
def seas():
    return json.loads((HERE / "out/data/vanished-beaches-sea.json").read_text())


@lru_cache(1)
def beaches():
    return [r_ for r_ in csv.DictReader((IDEAS / "vanished-beaches/research/beaches.csv").open()) if r_["名簿"] == "1961"]


def sea_map(name, cam, color=WATER):
    a = blank()
    box(a, 0, 0, 1080, 1080, LAND)
    for g in seas()[name]:
        poly(a, xy(cam, g["o"]), color)
        for h in g["i"]:
            poly(a, xy(cam, h), LAND)
    return a


def parasol(a, x, y, s, c=CORAL, tilt=0.0):
    t = np.linspace(math.pi, 2 * math.pi, 40)
    top = (x + 40 * s * math.sin(tilt), y - 210 * s)
    line(a, [(x, y), top], WHITE, max(5, int(11 * s)), halo=False)
    arc_ = np.stack([top[0] + 125 * s * np.cos(t), top[1] + 40 * s + 95 * s * np.sin(t)], 1)
    poly(a, arc_, c)
    for k in (0, 2, 4):
        e = arc_[int(k * 7.8) : int((k + 1) * 7.8) + 1]
        poly(a, np.vstack([e, [(top[0], top[1] - 55 * s)]]), WHITE)


def swim(a, x, y, s, u, c=CORAL):
    """浮き輪の人。"""
    y += 9 * math.sin(u * 20 + x)
    dot(a, x, y - 48 * s, 25 * s, WHITE, 0)
    cv2.ellipse(a, (int(x), int(y)), (int(58 * s), int(24 * s)), 0, 0, 360, rgb(c), max(6, int(20 * s)), cv2.LINE_AA)


def inage_beach(j, u):
    a = blank()
    if j == 0:
        box(a, 0, 800, 1080, 1080, LAND)
        for i, (x, h) in enumerate(((70, 420), (215, 560), (860, 480), (1010, 620))):
            building(a, x, 800, 125, h, GREY)
        box(a, 0, 850, 1080, 960, "#5d5b62")
        for k in range(8):
            x = (k * 160 - u * 500) % 1280 - 100
            box(a, x, 898, x + 80, 910, WHITE)
        parasol(a, 480, 800, 1.7)
        car(a, 1150 - 1300 * u, 945, 0.95, MINT)
        ask(a, 690, 300, 330, WHITE, seg(u, 0.12, 0.26), u)
        put(a, 490, 1015, "街の中が海水浴場の跡", 84, WHITE, seg(u, 0.25, 0.4))
        return a
    if j == 1:
        q = seg(u, 0.12, 0.55)
        waves(a, 640, u)
        poly(a, [(0, 590), (220, 590), (330, 1080), (0, 1080)], LAND)
        edge = 220 + 560 * q
        poly(a, [(215, 590), (edge, 590), (edge + 60, 1080), (300, 1080)], BROWN)
        parasol(a, 120, 590, 0.75)
        for i in range(6):
            x = 300 + 85 * i
            building(a, x, 590, 66, (190, 300, 150, 330, 240, 170)[i] * seg(edge, x + 20, x + 110) + 1, GREY)
        if q < 0.4:
            swim(a, 520, 640, 1.1, u)
        swim(a, 905, 640, 0.9, u, MINT)
        put(a, 490, 140, "海が街になった", 128, MINT, seg(u, 0.45, 0.6))
        put(a, 500, 870, "埋め立てた土", 100, WHITE, seg(u, 0.3, 0.45))
        note(a)
        return a
    near = fit(140.052, 35.6135, 140.096, 35.646, (0, 60, 1000, 1020))
    if j in (2, 3):
        cam = drift(near, u + (j - 2), 0.04)
        a = sea_map("inage", cam)
        old = xy(cam, SHORE)
        gone = np.vstack([old, xy(cam, [(140.13, 35.57), (140.0, 35.57), (140.0, 35.66)])])
        if j == 2:
            poly(a, gone, WATER, 1 - seg(u, 0.5, 0.75))
            line(a, old, CORAL, 16, seg(u, 0.05, 0.4))
            put(a, 930, 130, "昔の波打ちぎわ", 104, CORAL, seg(u, 0.15, 0.3), "r")
            p = xy(cam, BEACH)
            pulse(a, p, u, WHITE, 40)
            put(a, 350, 660, "海だった", 130, ICE, seg(u, 0.25, 0.4) * (1 - seg(u, 0.55, 0.7)))
            put(a, 380, 660, "埋め立ての街", 124, WHITE, seg(u, 0.68, 0.8))
            return a
        line(a, old, CORAL, 10)
        p = xy(cam, BEACH)
        q = p + (xy(cam, (140.0615, 35.6200)) - p) * 1.0
        f = seg(u, 0.05, 0.45)
        line(a, [p, q], MINT, 16, f)
        run(a, np.array([p, q]), (u * 1.3) % 1 if u > 0.45 else 0, WHITE, 0.05)
        dot(a, *p, 24, CORAL)
        put(a, p[0] + 40, p[1] - 75, "昔の浜", 100, WHITE)
        put(a, 640, 850, f"{2.4 * f:.1f}km" if f < 1 else "2.4km", 200, MINT)
        put(a, 170, 1000, "広い海", 92, ICE)
        return a
    if j == 4:
        waves(a, 700, u)
        q = seg(u, 0.1, 0.55)
        poly(a, [(0, 640), (180, 640), (180 + 440 * q, 700 + 20 * q), (200 + 560 * q, 1080), (0, 1080)], HIGH)
        x0 = 830 - 330 * seg(u, 0, 0.3) + 250 * seg(u, 0.6, 1)
        ship(a, x0 + 90, 720 + 7 * math.sin(u * 22), 1.1, WHITE, CORAL)
        if 0.12 < u < 0.62:
            for k in range(26):  # 降ろす砂
                t = (u * 4 + k * 0.137) % 1
                dot(a, x0 - 80 - 210 * t + 30 * math.sin(k * 5), 620 + 110 * t * t - 130 * t * (1 - t) * 2, 9, HIGH, 0)
        parasol(a, 130, 690, 1.0 * seg(u, 0.6, 0.72) + 0.01, CORAL)
        parasol(a, 330, 730, 0.8 * seg(u, 0.68, 0.8) + 0.01, MINT)
        put(a, 60, 130, "昭和51年", 180, WHITE, 1, "l")
        put(a, 60, 300, "人が造った砂浜", 116, MINT, seg(u, 0.4, 0.55), "l")
        return a
    waves(a, 620, u)
    for i in range(7):
        swim(a, 110 + 125 * i, 720 + 95 * (i % 2), 0.95, u, (CORAL, MINT)[i % 2])
    put(a, 60, 150, "いくつが", 150, WHITE, 1, "l")
    put(a, 60, 340, "陸になった？", 150, MINT, seg(u, 0.15, 0.3), "l")
    put(a, 490, 960, "2つの湾の海水浴場", 96, WHITE, seg(u, 0.35, 0.5))
    return a


BAY = {"tokyo": fit(139.6, 35.2, 140.16, 35.72, (40, 60, 960, 1040)), "osaka": fit(134.99, 34.38, 135.5, 34.76, (30, 230, 950, 960))}


def bays_beaches(j, u):
    a = blank()
    if j == 0:
        box(a, 0, 700, 1080, 1080, HIGH)
        waves(a, 880, u, WATER, 12)
        for i in range(5):
            parasol(a, 120 + 190 * i, 800, 1.05, (CORAL, MINT)[i % 2], 0.25 * math.sin(u * 8 + i))
        put(a, 60, 140, "東京湾と大阪湾", 124, WHITE, 1, "l")
        put(a, 60, 320, "いくつが陸に？", 124, MINT, seg(u, 0.12, 0.28), "l")
        swim(a, 700, 970, 1.0, u)
        return a
    if j == 1:
        n = 17 * seg(u, 0.08, 0.5)
        for i in range(28):
            x, y = 125 + 122 * (i % 7), 455 + 150 * (i // 7)
            on = i < n
            box(a, x - 52, y + 4, x + 52, y + 62, LAND if on or i == 27 else WATER)
            if on:
                building(a, x, y + 6, 58, 80, CORAL)
            elif i == 27:  # 木更津は確かめられない
                put(a, x, y - 40, "？", 84, GREY)
            else:
                parasol(a, x, y + 6, 0.38 + 0.02 * math.sin(u * 20 + i), MINT)
        put(a, 60, 160, f"{round(n)}か所", 230, CORAL, 1, "l")
        put(a, 60, 330, "28か所のうち", 84, WHITE, seg(u, 0.05, 0.2), "l")
        note(a, "灰色の1か所は、確かめられなかった", 60, 1040)
        return a
    if j in (2, 3):
        name, bay = (("tokyo", "東京湾"), ("osaka", "大阪湾"))[j - 2]
        cam = drift(BAY[name], u, 0.05)
        a = sea_map(name, cam)
        rows = [r_ for r_ in beaches() if r_["湾"] == bay]
        rows.sort(key=lambda r_: -float(r_["緯度"]))
        n = 0
        for i, r_ in enumerate(rows):
            q = seg(u, 0.04 + 0.03 * i, 0.12 + 0.03 * i)
            on = r_["分類"] == "A"
            n += on and q > 0.5
            if q > 0:
                p = xy(cam, (float(r_["経度"]), float(r_["緯度"])))
                dot(a, *p, (25 if on else 18) * q, CORAL if on else GREY if r_["分類"] == "不明" else MINT)
                if on:
                    ring(a, *p, 25 + 26 * ((u * 2 + i * 0.13) % 1), CORAL, 4)
        if j == 2:
            put(a, 60, 150, f"{n}か所", 180, CORAL, 1, "l")
            put(a, 60, 290, "16のうち", 92, WHITE, 1, "l")
            put(a, *xy(cam, (139.87, 35.49)), "東京湾", 108, ICE)
            put(a, 940, 790, "赤は陸の中", 72, CORAL, seg(u, 0.4, 0.55), "r")
            put(a, 940, 890, "緑は浜がある", 72, MINT, seg(u, 0.4, 0.55), "r")
            put(a, 940, 990, "灰色は不明", 72, WHITE, seg(u, 0.4, 0.55), "r")
        else:
            put(a, 60, 130, f"{n}か所", 180, CORAL, 1, "l")
            put(a, 940, 150, "12のうち", 84, WHITE, 1, "r")
            put(a, *xy(cam, (135.2, 34.5)), "大阪湾", 124, ICE)
            put(a, 60, 1000, "赤は陸の中、緑は浜がある", 72, WHITE, seg(u, 0.4, 0.55), "l")
        return a
    if j == 4:
        q = seg(u, 0.15, 0.6)
        box(a, 0, 560, 1080, 720, HIGH)
        waves(a, 700, u, mix(WATER, BROWN, 0.75 * q))
        for i in range(24):  # にごり
            dot(a, (i * 97 + u * 160) % 1080, 770 + (i * 61) % 280, 9 + (i % 4) * 5, mix(BROWN, BG, 0.35), 0) if i < 24 * q else None
        for i in range(4):
            if q < 0.2 + 0.2 * i:
                swim(a, 170 + 215 * i, 800, 1.0, u)
        parasol(a, 170, 640, 0.95, MINT)
        parasol(a, 830, 640, 0.95, MINT)
        cross(a, 490, 830, 130, CORAL, seg(u, 0.55, 0.7), 34)
        put(a, 490, 150, "甲子園の浜", 150)
        put(a, 490, 330, "先に水が汚れた", 116, CORAL, seg(u, 0.3, 0.45))
        return a
    box(a, 0, 780, 640, 1080, LAND)
    waves(a, 850, u)
    poly(a, [(0, 780), (600, 780), (740, 1080), (0, 1080)], LAND)
    house(a, 170, 780, 1.6)
    swim(a, 860, 860, 1.2, u)
    p = np.array([(300, 700), (560, 600), (840, 740)], float)
    t = np.linspace(0, 1, 50)[:, None]
    c = (1 - t) ** 2 * p[0] + 2 * t * (1 - t) * p[1] + t**2 * p[2]
    line(a, c, MINT, 14, 1, DASH)
    run(a, c, (u * 1.4) % 1, WHITE, 0.08)
    put(a, 490, 330, "何km？", 250, WHITE)
    put(a, 490, 120, "いちばん近い泳げる海", 88, MINT, seg(u, 0.2, 0.35))
    return a
