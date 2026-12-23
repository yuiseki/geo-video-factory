"""県庁が無くなった街。根拠は projects/_ideas/former-prefectural-capitals/research/findings.md。"""

import csv

from kit import *

C_KEN = "県庁の移り変わり：内務省『地方沿革略譜』（1882年）ほか"
S_KEN = """県庁の移り変わり　内務省図書局『地方沿革略譜』（1882年） https://dl.ndl.go.jp/pid/784650
府県の数　内閣統計局『府県及北海道境域沿革一覧』（1910年） https://dl.ndl.go.jp/pid/762898"""

WORKS = {
    "eleven-in-a-day": dict(
        probe="H2",
        title="明治9年8月21日、いまは県庁の無い11の街から、なぜ県庁が消えた？",
        sub="全国の県庁 ｜ 1876年",
        head="なぜ1日で消えた？",
        lines=[
            ("明治9年8月21日、なぜ11の街から、県庁が消えた？", "1日で県庁が|11の街から消えた", C_PREF),
            ("国がその日に、府県をまとめる、大きな合併をしたからです。", "国が府県を|まとめたから", C_KEN),
            ("その年の初めに62あった府県は、いちばん少ない38まで減りました。", "府県の数は|62から38へ", "府県の数：内閣統計局『府県及北海道境域沿革一覧』"),
            ("松本、浜松、姫路、久留米も、県庁が無くなった街です。", "松本・浜松・姫路|久留米なども", C_KEN),
            ("ほかに、徳島や高松など4つの街も県庁を失い、後で戻りました。", "ほかの4つの街には|後で県庁が戻った", "県庁：『地方沿革略譜』 ／ 府県の数：『府県及北海道境域沿革一覧』"),
            ("では、昔は県庁があったのに、いまは無い街は、いくつあるでしょうか？", "昔は県庁があった|街はいくつ？", "模式図"),
        ],
        basis=[
            "「府県の数」の節 (1 日で失ったのは 11 の街)。towns.csv で数え直した", "「府県の数」の節 (1876 年の初め 62、8 月 21 日 38)、towns.csv の「廃県」", "「府県の数」の節",
            "「府県の数」の節 (11 の街の名)", "「府県の数」の節 (同じ日に徳島、高松、鳥取、宮崎も失い、後で戻った。画の数は 1888 年 46、北海道を足して 47)", "「答え」の節 (45。別の回で答える)",
        ],
        note="同じ日に徳島、高松、鳥取、宮崎も県庁を失い、後で戻った。11 は、いまも県庁が無い街だけの数。",
        description=f"""1876年（明治9年）8月21日、国が府県をまとめる大きな合併をして、11の街から県庁が無くなりました。磐城平、若松、鶴岡、米沢、熊谷、敦賀、松本、浜松、豊岡、姫路、久留米です。

徳島、高松、鳥取、宮崎も同じ日に県庁を失いましたが、後で県ができて戻ったので、11には入れていません。磐城平はいまのいわき市、若松はいまの会津若松市です。府県の数は、この年の初めの62から38へ減り、その後に増えて、北海道を合わせて47になりました。

出典・素材
{S_KEN}
{S_PREF}""",
    ),
    "forty-five-towns": dict(
        title="昔は県庁があったのに、いまは無い街は全国にいくつ？",
        sub="全国の県庁 ｜ 1871年の末から",
        head="県庁が消えた街は？",
        lines=[
            ("昔は県庁があったのに、いまは無い街は、全国にいくつあるでしょうか？", "昔は県庁があった|街はいくつ？", "模式図"),
            ("45です。仮の県庁があった街も、1つと数えました。", "答えは45|仮の県庁も数えた", C_KEN),
            ("浜松、堺、姫路のような大きな街にも、県庁がありました。", "浜松・堺・姫路にも|県庁があった", C_KEN),
            ("いちばん短いのは行徳で、お寺を借りた県庁が、74日でした。", "最短は千葉の行徳|お寺で74日", "『流山町誌』（1920年）ほか ／ 模式図"),
            ("45の街で、県庁が5年を超えて続いたのは、栃木と堺だけでした。", "5年を超えたのは|栃木と堺だけ", C_KEN),
            ("あなたの街には、昔、県庁があったでしょうか？", "あなたの街にも|県庁があった？", C_PREF),
        ],
        basis=[
            "「数え方」の節", "「答え」の節 (45。仮だけの行徳を除くと 44)。towns.csv で数え直した", "towns.csv (浜松、堺、姫路)、「街のいまの大きさ」の節",
            "「県庁があった期間」の節 (行徳 74 日)、「答え」の節の流山町誌", "「県庁があった期間」の節 (栃木 4,410 日、堺 3,324 日。ほかの 43 は 5 年に届かない)", "「答え」の節",
        ],
        note="数え方で数は変わる。1871 年 11 月より前の、藩をそのまま県にした約 300 県は数えない。",
        description=f"""1871年（明治4年）の末に府県がまとめられた後、県庁が実際に開き、いまは県庁が無い街を数えました。答えは45です。仮の県庁だけだった行徳（いまの市川市）を除くと44になります。

いまの市町村で1つと数えました。同じ市の中で移った所、予定だけで開かなかった街、一度失って後で戻った街は入れていません。1871年7月に藩をそのまま県にした約300の県も入れていません。期間は、県が置かれた日から数えました。お寺の画は模式図です。

出典・素材
{S_KEN}
行徳の仮の県庁　『流山町誌』（1920年） https://dl.ndl.go.jp/pid/965151
{S_PREF}""",
    ),
}


@lru_cache(1)
def towns():
    rows = list(csv.DictReader((IDEAS / "former-prefectural-capitals/trial/towns.csv").open()))
    got = {r["town"]: (float(r["lon"]), float(r["lat"]), "1876-08-21" in r["spells"].split(";")[-1].split("~")[-1]) for r in rows}
    assert len(got) == 45 and sum(v[2] for v in got.values()) == 11
    return got


ELEVEN = fit(129.6, 31.0, 141.9, 40.6, (30, 170, 950, 1010))


def office(a, x, y, s=1.0, color=HIGH, name=None):
    """明治の県庁舎。y は足もと。"""
    box(a, x - 150 * s, y - 130 * s, x + 150 * s, y, color)
    poly(a, [(x - 175 * s, y - 128 * s), (x + 175 * s, y - 128 * s), (x + 120 * s, y - 185 * s), (x - 120 * s, y - 185 * s)], GREY)
    box(a, x - 34 * s, y - 245 * s, x + 34 * s, y - 180 * s, color)
    poly(a, [(x - 48 * s, y - 243 * s), (x + 48 * s, y - 243 * s), (x, y - 300 * s)], GREY)
    for d in (-110, -62, 62, 110):
        box(a, x + (d - 14) * s, y - 95 * s, x + (d + 14) * s, y - 45 * s, BG)
    box(a, x - 24 * s, y - 80 * s, x + 24 * s, y, BG)
    if name:
        put(a, x, y + 55 * s, name, 84, WHITE)


def temple(a, x, y, s=1.0):
    box(a, x - 190 * s, y - 40 * s, x + 190 * s, y, GREY)
    box(a, x - 150 * s, y - 190 * s, x + 150 * s, y - 40 * s, BROWN)
    for d in (-90, 0, 90):
        box(a, x + (d - 32) * s, y - 165 * s, x + (d + 32) * s, y - 40 * s, HIGH)
    poly(a, [(x - 250 * s, y - 180 * s), (x + 250 * s, y - 180 * s), (x + 170 * s, y - 250 * s), (x + 90 * s, y - 340 * s), (x - 90 * s, y - 340 * s), (x - 170 * s, y - 250 * s)], EDGE)
    box(a, x - 100 * s, y - 356 * s, x + 100 * s, y - 336 * s, GREY)


def eleven_in_a_day(j, u):
    if j == 0:
        cam = drift(ELEVEN, u, 0.05)
        a = land(cam)
        for i, (n, (x, y, one)) in enumerate(t for t in towns().items() if t[1][2]):
            p = xy(cam, (x, y))
            gone = seg(u, 0.3 + 0.04 * i, 0.36 + 0.04 * i)
            pulse(a, p, u + i, CORAL, 30)
            dot(a, *p, 24 * (1 - gone) + 1, CORAL)
        put(a, 60, 100, "明治9年8月21日", 112, WHITE, 1, "l")
        put(a, 60, 290, "11の街", 170, CORAL, 1, "l")
        note(a, "いまも県庁が無い街だけ", 60, 420)
        put(a, 490, 960, "県庁が消えた", 120, WHITE, seg(u, 0.3, 0.42))
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.1, 0.5)
        for i, x in enumerate((180, 490, 800)):
            office(a, x + (490 - x) * 0.0, 560, 0.85 * (1 - 0.85 * q) + 0.02 if i != 1 else 0.85 + 0.35 * q, HIGH if i == 1 else mix(HIGH, BG, 0.4))
        arrow(a, (190, 690), (400, 690), CORAL, 18, q)
        arrow(a, (790, 690), (580, 690), CORAL, 18, q)
        put(a, 490, 110, "府県の合併", 150, WHITE)
        put(a, 490, 850, "県庁も1つに", 140, CORAL, seg(u, 0.4, 0.52))
        x = 60 + 860 * u
        line(a, [(60, 985), (930, 985)], LAND, 14, halo=False)
        dot(a, x, 985, 20, WHITE, 0)
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.08, 0.48)
        put(a, 490, 170, f"{62 - 24 * q:.0f}", 290, MINT)
        for i in range(62):
            r_, c = divmod(i, 10)
            x, y = 95 + 88 * c, 400 + 88 * r_
            off = i >= 62 - 24 * q
            box(a, x - 34, y - 34, x + 34, y + 34, mix(CORAL, BG, 0.7) if off else MINT)
        k = int(u * 38 * 1.5) % 38
        ring(a, 95 + 88 * (k % 10), 400 + 88 * (k // 10), 26, WHITE, 6)
        put(a, 490, 1000, "府県の数", 96, WHITE)
        return a
    if j == 3:
        cam = drift(fit(129.6, 32.0, 141.6, 39.2, (30, 170, 950, 1000)), u, 0.05)
        a = land(cam)
        for n, (x, y, one) in towns().items():
            if one:
                dot(a, *xy(cam, (x, y)), 13, GREY)
        for i, (n, dx, dy) in enumerate((("松本", 0, -80), ("浜松", 0, 85), ("姫路", 0, -80), ("久留米", 25, 90))):
            p = xy(cam, towns()[n][:2])
            q = seg(u, 0.02 + 0.13 * i, 0.12 + 0.13 * i)
            pin(a, p, n, dx, dy, 100, WHITE, q)
            if q == 1:
                pulse(a, p, u, CORAL, 40)
        put(a, 60, 110, "県庁が消えた街", 118, CORAL, 1, "l")
        return a
    if j == 4:
        a = blank()
        put(a, 60, 110, "府県の数", 120, WHITE, 1, "l")
        rows = [(1876.0, 62), (1876.6, 38), (1883.4, 47), (1888.9, 46), (1890, 47)]
        X = lambda t: 150 + 640 * (t - 1876) / 14  # noqa: E731
        Y = lambda v: 880 - 620 * v / 65  # noqa: E731
        line(a, [(110, 880), (900, 880)], GREY, 7, halo=False)
        p = [(X(1876), Y(62)), (X(1876.6), Y(62)), (X(1876.6), Y(38)), (X(1880), Y(38)), (X(1880), Y(39)), (X(1881), Y(39)), (X(1881), Y(41)), (X(1883.4), Y(41)), (X(1883.4), Y(47)), (X(1890), Y(47))]
        assert rows[1][1] == 38
        line(a, [p[0], p[2], (X(1883.4), Y(47)), (X(1890), Y(47))], MINT, 20, max(seg(u, 0.0, 0.48), 0.02))
        put(a, X(1876) + 60, Y(62) - 20, "62", 110, WHITE, 1, "l")
        put(a, X(1876.6) + 60, Y(38) + 90, "38", 130, CORAL, seg(u, 0.2, 0.3), "l")
        put(a, 800, Y(47) - 130, "47", 210, MINT, seg(u, 0.45, 0.58))
        pulse(a, (X(1890), Y(47)), u, WHITE, 34)
        put(a, 560, 750, "徳島・高松・鳥取・宮崎", 62, WHITE, seg(u, 0.1, 0.2))
        put(a, 200, 960, "明治9年", 80, WHITE)
        put(a, 800, 960, "いま", 80, WHITE)
        return a
    return ask_office(u)


def ask_office(u):
    a = blank()
    put(a, 490, 110, "昔は県庁があった", 110, WHITE)
    box(a, 0, 900, 1080, 1080, LAND)
    q = 0.5 + 0.5 * math.cos(u * 10)
    office(a, 490, 900, 2.0, mix(HIGH, BG, 0.25 + 0.65 * q))
    ask(a, 490, 560, 420, MINT, 1, u)
    put(a, 490, 990, "いまは無い", 110, WHITE)
    return a


def forty_five_towns(j, u):
    if j == 0:
        a = blank()
        for i in range(6):
            r_, c = divmod(i, 3)
            q = 0.5 + 0.5 * math.sin(u * 11 + i * 1.3)
            office(a, 180 + 310 * c, 560 + 380 * r_, 0.85, mix(HIGH, BG, 0.25 + 0.6 * q))
        put(a, 490, 110, "県庁が消えた街は？", 98, WHITE)
        ask(a, 490, 610, 460, MINT, 1, u)
        return a
    if j == 1:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        for i, (n, (x, y, _)) in enumerate(sorted(towns().items(), key=lambda t: t[1][0])):
            if u > 0.01 * i:
                dot(a, *xy(cam, (x, y)), 14 + 3 * math.sin(u * 20 + i), CORAL, 3)
        put(a, 60, 200, f"{max(45 * seg(u, 0, 0.46), 1):.0f}", 330, MINT, 1, "l")
        put(a, 60, 420, "の街", 130, WHITE, 1, "l")
        return a
    if j == 2:
        cam = drift(fit(133.4, 33.3, 139.2, 36.6, (30, 230, 950, 950)), u, 0.05)
        a = land(cam)
        for i, (n, dx, dy) in enumerate((("浜松", 0, 95), ("堺", 0, 95), ("姫路", 0, -95))):
            p = xy(cam, towns()[n][:2])
            q = seg(u, 0.02 + 0.14 * i, 0.12 + 0.14 * i)
            pin(a, p, n, dx, dy, 130, WHITE, q, 26)
            if q == 1:
                pulse(a, p, u, CORAL, 50)
        put(a, 490, 110, "昔は県庁があった", 110, WHITE)
        return a
    if j == 3:
        a = blank()
        box(a, 0, 640, 1080, 690, LAND)
        temple(a, 260, 640, 0.95)
        q = seg(u, 0.05, 0.48)
        put(a, 720, 380, f"{max(74 * q, 1):.0f}日", 200, CORAL)
        put(a, 720, 560, "仮の県庁", 100, WHITE)
        for i in range(74):
            r_, c = divmod(i, 19)
            s = 46
            box(a, 62 + s * c, 740 + s * r_, 62 + s * c + 36, 740 + s * r_ + 36, CORAL if i < 74 * q else LAND)
        k = int(u * 74) % 74
        ring(a, 80 + 46 * (k % 19), 758 + 46 * (k // 19), 26, WHITE, 5)
        put(a, 60, 120, "千葉県の行徳", 130, WHITE, 1, "l")
        note(a, x=60, y=1000)
        return a
    if j == 4:
        a = blank()
        hbars(a, u, [("栃木", 12, "約12年", MINT), ("堺", 9, "約9年", MINT), ("真ん中の街", 3.4, "約3年", GREY)], y0=290, step=250, word=88, size=110)
        put(a, 60, 100, "県庁があった長さ", 112, WHITE, 1, "l")
        x = 60 + 870 * 5 / 12
        line(a, [(x, 215), (x, 930)], CORAL, 7, dash=DASH, halo=False)
        dot(a, x, 215 + 715 * u, 15, CORAL, 0)
        put(a, x, 985, "5年", 88, CORAL)
        return a
    cam = drift(JAPAN, u, 0.05)
    a = land(cam)
    p = [xy(cam, (x, y)) for x, y, _ in towns().values()]
    for i, v in enumerate(p):
        dot(a, *v, 9, GREY, 0)
    pulse(a, p[int(u * 14) * 7 % 45], u, CORAL, 44)
    put(a, 60, 130, "あなたの街は？", 125, WHITE, 1, "l")
    ask(a, 240, 440, 340, MINT, 1, u)
    return a
