"""消えた大きな湖と、2 番目に大きい湖。根拠は projects/_ideas/vanished-lakes/research/findings.md。"""

from kit import *

C_LAKE = "江戸末期湖沼データセット（CODH）・国土地理院の面積調から計算"
C_MAP = "昔の湖の形：CODH ／ 県の形：国勢調査の境界データ"
C_SIZE = f"昔の湖：CODH ／ 諏訪湖：国土地理院・{OSM}"
S_LAKE = f"""昔の湖の形　「江戸末期湖沼データセット」（ROIS-DS人文学オープンデータ共同利用センター、CC BY 4.0、doi:10.20676/00000467）を加工
いまの湖の広さ　国土地理院「令和8年全国都道府県市区町村別面積調」 ／ 小さい湖は {S_OSM}
{S_PREF}"""

WORKS = {
    "big-lakes-gone": dict(
        title="江戸時代の終わりにあった大きな湖、いくつ消えた？",
        sub="全国 ｜ 1平方キロより大きい湖",
        head="いくつ消えた？",
        lines=[
            ("江戸時代の終わりにあった大きな湖は、いくつ消えたでしょうか？", "昔の大きな湖|いくつ消えた？", C_MAP),
            ("1平方キロを超える154の湖のうち、およそ40が消えました。", "154の湖のうち|およそ40が消えた", C_LAKE),
            ("消えた湖でいちばん大きいのは、琵琶湖のとなりの、ダイナカノコです。", "いちばん大きいのは|滋賀県の大中の湖", C_SIZE),
            ("理由が分かる33のうち、28は、水を抜いて田畑などにしました。", "33のうち28は|水を抜いて田畑などに", "水土の礎・農業農村工学会誌などから集計 ／ 模式図"),
            ("時期が分かる湖の3分の2は、戦争が終わったあとに消えています。", "3分の2は|戦後に消えた", "水土の礎・農業農村工学会誌などから集計"),
            ("では、日本で2番目に大きかった湖は、どうなったでしょうか？", "2番目に大きい湖は|どうなった？", "模式図"),
        ],
        basis=["前提 (1 節の数え方)", "1 節 154 のうち 41 (lakes.csv を数え直した。幅 36 から 43 なので、およそ 40)", "親の点検 消えた湖で最も大きいのは大中の湖 13.61 km2。いまの諏訪湖は 12.81 km2 (lakes.csv)", "3 節 33 のうち 28 は干拓", "2 節 時期の分かる 33 のうち 22 は 1945 年より後", "もう 1 本で答える"],
        note="",
        description=f"""江戸時代の終わりから明治の地図の時代に、1平方kmより大きかった湖と沼は154ありました。そのうち41が消え、17は半分より小さくなりました。4つに1つが消えたことになります。

いまの水面が、昔の10%より小さくなった湖を「消えた」と数えました。海とつながる潟は入れ、人工の湖、江戸時代のため池、北方領土の湖は入れていません。数え方を変えると、消えた数は36〜43になります。消えた理由が分かる33のうち28が、水を抜いて田畑などにする干拓でした。消えた時期が分かる33のうち22は、1945年より後です。いちばん大きかった大中の湖は、滋賀県の琵琶湖のとなりにあり、1968年までに干拓されました。広さは13.6平方kmで、いまの諏訪湖（12.8平方km）より少し広い湖でした。

出典・素材
{S_LAKE}
消えた時期と理由　水土の礎 https://suido-ishizue.jp/ 、農業農村工学会誌88巻6号 ほか""",
    ),
    "second-largest-lake": dict(
        title="日本で2番目に大きい湖は、なぜ霞ヶ浦になった？",
        sub="秋田県の八郎潟と、茨城県の霞ヶ浦",
        head="なぜ2位に？",
        lines=[
            ("日本で2番目に大きい湖は、なぜ茨城の霞ヶ浦になったのでしょうか？", "日本で2番目の湖|なぜ霞ヶ浦に？", C_PREF),
            ("2番目だった秋田県の八郎潟が、田んぼに変わったからです。", "2番目の八郎潟が|田んぼになった", C_MAP),
            ("昔の八郎潟は221平方キロ。霞ヶ浦より広い湖でした。", "昔の広さは|八郎潟が上だった", C_LAKE),
            ("八郎潟は、いちばん深くても4.7メートルの、浅い湖でした。", "いちばん深くても|4.7メートル", "大潟村百科事典 ／ 模式図"),
            ("湖として残ったのは、昔の、およそ8分の1です。", "残った湖は|昔の8分の1", C_LAKE),
            ("あなたの街に、昔は湖だった田んぼは、ないでしょうか？", "あなたの街にも|昔は湖の田んぼ？", "模式図"),
        ],
        basis=["trivia.md 2 (昔は八郎潟が 2 位、霞ヶ浦が 3 位。いまは霞ヶ浦が 2 位)", "lakes.csv 八郎潟 (干拓、全面の干陸は 1966)", "lakes.csv 220.76 と 186.49", "lake-suwa-depth の発見 7 最大の深さ 4.7 m (大潟村百科事典)", "lakes.csv 27.75 / 220.76 = 0.126", "次の問い"],
        note="",
        description=f"""日本の湖の広さは、いま1位が琵琶湖、2位が霞ヶ浦です。江戸時代の終わりには、秋田県の八郎潟が2位でした。八郎潟の水を抜いて農地にする工事が進み、1966年に湖の底がすべて陸になって、大潟村の広い田んぼができました。

昔の広さは、江戸時代の終わりごろの湖の形から計算して、八郎潟221平方km、霞ヶ浦186平方kmです。いま湖として残るのは八郎潟調整池の27.75平方kmで、田んぼのまわりの水路などは入れていません。いまの霞ヶ浦は168.2平方kmです。霞ヶ浦は、北浦などを入れない「西浦」の広さで比べました。干拓は、食べ物を作るための国の仕事でした。

出典・素材
{S_LAKE}
八郎潟の深さと干拓　大潟村百科事典 https://www.vill.ogata.akita.jp/encyclopedia/history/2-2.html
湖の形（いま）　{S_OSM}""",
    ),
}


@lru_cache(None)
def data():
    d = json.loads((HERE / "out/data/vanished-lakes-lakes.json").read_text())
    return d["rows"], {k: [np.array(g) for g in v] for k, v in d["shapes"].items()}


def km(name, x, y, k, now=False):
    """湖の形を km の物差しで置く。k は 1 km あたりの画素。"""
    g = data()[1][name]
    lon, lat = np.vstack(g).mean(0)
    if now:
        g = [p for n, p in lakes() if n == now]
    return [np.stack([x + (p[:, 0] - lon) * 111.32 * math.cos(math.radians(lat)) * k, y - (p[:, 1] - lat) * 110.95 * k], 1) for p in g]


def paddy(a, y0, u, rows=5, base=GREEN):
    """奥へ細くなる田んぼ。"""
    box(a, 0, y0, 1080, 1080, base)
    for i in range(1, rows + 1):
        y = y0 + (1080 - y0) * (i / rows) ** 1.7
        line(a, [(0, y), (1080, y)], mix(GREEN, WHITE, 0.45), 7, halo=False)
    for i in range(-7, 8):
        line(a, [(540 + 48 * i, y0), (540 + 230 * i, 1080)], mix(GREEN, WHITE, 0.45), 6, halo=False)
    for i in range(14):
        x = 60 + 75 * i
        s = 6 * math.sin(u * 16 + i)
        for d in (-12, 0, 12):
            line(a, [(x + d * 0.4, 1050), (x + d + s, 1000)], MINT, 6, halo=False)


def spots(a, cam, u, reveal):
    """154 の湖の丸。消えた湖は、reveal が進むと赤くなる。"""
    gone = 0
    for n, p, old, now, cls, at in sorted((r_ for r_ in data()[0] if r_[5]), key=lambda r_: -r_[2]):
        x, y = xy(cam, at)
        size = max(9, 3.1 * math.sqrt(old))
        if cls == "消えた":
            gone += 1
            q = seg(reveal, gone / 41 - 0.05, gone / 41 + 0.02)
            dot(a, x, y, size + 6 * q, mix(ICE, CORAL, q), 4)
        else:
            dot(a, x, y, size, ICE, 4)


def big_lakes_gone(j, u):
    if j in (0, 1):
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        spots(a, cam, u, 0 if j == 0 else seg(u, 0.05, 0.6))
        if j == 0:
            put(a, 60, 120, "昔の大きな湖", 132, WHITE, 1, "l")
            ask(a, 270, 420, 340, WHITE, seg(u, 0.1, 0.25), u)
            k = [r_[5] for r_ in data()[0] if r_[5]][int(u * 24) % 40]
            pulse(a, xy(cam, k), u, WHITE, 36)
        else:
            put(a, 60, 130, "154の湖", 130, ICE, 1, "l")
            put(a, 60, 330, "約40", 240, CORAL, seg(u, 0.15, 0.3), "l")
            put(a, 60, 510, "が消えた", 110, CORAL, seg(u, 0.25, 0.4), "l")
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.02, 0.3)
        for g in km("大中の湖", 270, 540, 62):
            poly(a, g, mix(ICE, CORAL, seg(u, 0.25, 0.5)), q)
        suwa = max((g for n, g in lakes() if n == "諏訪湖"), key=len)
        c = suwa.mean(0)
        poly(a, np.stack([735 + (suwa[:, 0] - c[0]) * 111.32 * math.cos(math.radians(c[1])) * 62, 540 - (suwa[:, 1] - c[1]) * 110.95 * 62], 1), ICE, q)
        put(a, 60, 110, "消えた湖で1位", 124, WHITE, 1, "l")
        put(a, 270, 850, "大中の湖", 108, CORAL, seg(u, 0.1, 0.25))
        put(a, 735, 850, "諏訪湖", 108, ICE)
        put(a, 490, 980, "いまの諏訪湖より広い", 88, WHITE, seg(u, 0.35, 0.5))
        ring(a, 270, 540, 232 + 9 * math.sin(u * 24), WHITE, 7)
        return a
    if j == 3:
        a = blank()
        paddy(a, 560, u)
        q = 1 - seg(u, 0.05, 0.6)
        if q > 0:
            b = a.copy()
            waves(b, 560 + 540 * (1 - q), u, WATER)
            a[:] = b
        put(a, 490, 170, "28 / 33", 220, MINT, seg(u, 0.1, 0.25))
        put(a, 490, 420, "田畑などに", 130, WHITE, seg(u, 0.35, 0.5))
        return a
    if j == 4:
        a = blank()
        # 時期の分かる 33 の湖。1945 年より前と後
        put(a, 60, 110, "消えた時期", 124, WHITE, 1, "l")
        for i in range(33):
            after = i < 22
            x = (505 + 105 * (i % 4)) if after else (110 + 105 * ((i - 22) % 3))
            y = 860 - 105 * (i // 4 if after else (i - 22) // 3)
            q = seg(u, 0.05 + 0.012 * i, 0.09 + 0.012 * i)
            if q > 0:
                dot(a, x, y + 6 * math.sin(u * 14 + i), 44 * q, CORAL if after else GREY, 0)
        line(a, [(415, 230), (415, 920)], WHITE, 8, dash=DASH, halo=False)
        put(a, 215, 985, "戦争まで", 72, GREY)
        put(a, 680, 985, "1945年より後", 78, CORAL)
        put(a, 210, 330, "11", 140, GREY, seg(u, 0.4, 0.5))
        put(a, 870, 215, "22", 160, CORAL, seg(u, 0.35, 0.45))
        return a
    a = blank()
    for x, h, w, n in ((490, 330, 260, "1"), (205, 230, 260, "2"), (775, 160, 260, "3")):
        box(a, x - w / 2, 900 - h, x + w / 2, 900, HIGH if n != "2" else CORAL)
        put(a, x, 900 - h / 2, n, 140, WHITE)
        if n != "2":
            t = np.linspace(0, 2 * math.pi, 60)
            poly(a, np.stack([x + 105 * np.cos(t), 900 - h - 45 + 40 * np.sin(t) + 5 * math.sin(u * 14 + x)], 1), ICE)
    ask(a, 205, 510, 260, WHITE, 1, u)
    put(a, 490, 130, "大きさ2位の湖は？", 104, WHITE)
    put(a, 490, 985, "消えた？残った？", 108, MINT, seg(u, 0.25, 0.4))
    return a


def second_largest_lake(j, u):
    if j == 0:
        cam = drift(move(fit(138.6, 34.8, 141.4, 37.2, (40, 60, 950, 1050)), fit(140.05, 35.80, 140.75, 36.28, (40, 200, 950, 1000)), seg(u, 0.05, 0.5)), u, 0.04)
        a = land(cam, {"茨城県": "#5d5b62"})
        for n, g in lakes():
            if n == "霞ヶ浦（西浦）":
                poly(a, xy(cam, g), ICE)
        put(a, 60, 120, "2番目に大きい湖", 112, WHITE, 1, "l")
        put(a, *(xy(cam, (140.38, 36.03)) + [0, 40]), "霞ヶ浦", 130, WHITE, seg(u, 0.35, 0.5))
        ask(a, 830, 330, 280, WHITE, seg(u, 0.4, 0.55), u)
        return a
    if j == 1:
        cam = drift(fit(139.80, 39.78, 140.22, 40.16, (40, 80, 950, 1040)), u, 0.05)
        a = land(cam)
        for g in data()[1]["八郎潟"]:
            poly(a, xy(cam, g), mix(ICE, GREEN, seg(u, 0.15, 0.55)))
        for n, g in lakes():
            if n == "八郎潟調整池":
                poly(a, xy(cam, g), ICE)
        o = xy(cam, data()[1]["八郎潟"][0]).mean(0)
        put(a, 490, 120, "秋田県の八郎潟", 128, WHITE)
        put(a, o[0], o[1] - 20, "湖" if u < 0.35 else "田んぼ", 200, WHITE)
        return a
    if j == 2:
        a = blank()
        k = 13.5
        q = seg(u, 0.02, 0.35)
        for x, n, c in ((270, "八郎潟", CORAL), (735, "霞ヶ浦", ICE)):
            for g in km(n, x, 520, k):
                poly(a, g, c, q)
        put(a, 270, 130, "八郎潟", 124, CORAL)
        put(a, 735, 130, "霞ヶ浦", 124, ICE)
        put(a, 270, 850, "221", 160, CORAL, seg(u, 0.2, 0.35))
        put(a, 735, 850, "186", 160, ICE, seg(u, 0.3, 0.45))
        put(a, 490, 1000, "平方km", 80, WHITE)
        x = 270 if (u * 3) % 1 < 0.5 else 735
        ring(a, x, 520, 225 + 10 * math.sin(u * 24), WHITE, 7)
        return a
    if j == 3:
        a = blank()
        box(a, 0, 400, 1080, 1080, BROWN)
        poly(a, [(70, 400), (910, 400), (860, 400 + 4.7 * 100), (120, 400 + 4.7 * 100)], ICE)
        line(a, [(80 + 64 * i, 402 + 6 * math.sin(u * 24 + i)) for i in range(14)], WHITE, 7, halo=False)
        for i in range(2):
            person(a, 300, 866 - 170 * i, 170 / 142)
        ship(a, 760 - 130 * u, 402 + 5 * math.sin(u * 20), 0.9)
        arrow(a, (450, 408), (450, 866), CORAL, 22, seg(u, 0.1, 0.4))
        put(a, 680, 640, "4.7m", 190, CORAL, seg(u, 0.2, 0.35))
        put(a, 490, 140, "浅い湖だった", 140, WHITE)
        note(a, "人の絵は1.7m", 60, 1010)
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.05, 0.5)
        for g in km("八郎潟", 300, 580, 19):
            poly(a, g, mix(ICE, GREEN, q))
        for g in km("八郎潟", 300, 580, 19, "八郎潟調整池"):
            poly(a, g, ICE)
        for i in range(8):
            x, y = 660 + 150 * (i % 2), 330 + 135 * (i // 2)
            on = i == 0 or q < 0.12 * i
            box(a, x - 62, y - 55, x + 62, y + 55, ICE if on else GREEN)
        if u > 0.5:
            pulse(a, (660, 330), u, WHITE, 90)
        put(a, 490, 120, "残った湖は8分の1", 108, WHITE, seg(u, 0.2, 0.35))
        put(a, 735, 910, "緑は陸など", 100, GREEN, seg(u, 0.4, 0.5))
        return a
    a = blank()
    paddy(a, 620, u, 5)
    b = a.copy()
    y = 760 - 140 * math.sin(u * 7)
    waves(b, y, u, WATER)
    cv2.addWeighted(b, 0.7, a, 0.3, 0, a)
    for x in (150, 830):
        house(a, x, 622, 0.95)
    put(a, 60, 140, "あなたの街の田んぼ", 100, WHITE, 1, "l")
    put(a, 60, 300, "昔は湖？", 170, ICE, seg(u, 0.1, 0.25), "l")
    return a
