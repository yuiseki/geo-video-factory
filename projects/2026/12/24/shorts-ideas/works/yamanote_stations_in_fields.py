"""山手線の駅の昔。根拠は projects/_ideas/yamanote-stations-in-fields/research/findings.md。"""

import csv

from kit import *

C_LAND = "1880年ごろの土地：農研機構の研究者のデータベース"
C_RING = f"{C_LAND} ／ 線路：国土数値情報"
C_1885 = "明治18年東京府統計書（国立国会図書館）から計算"
C_HIST = "鉄道省『日本鉄道史』（国立国会図書館）"
S_LAND = "1880年ごろの土地　「明治時代初期土地利用・被覆デジタルデータベース」（農研機構の研究者による、CC BY 4.0）を加工 https://github.com/HabsNiaes/habs_luccdb"
S_LINE = "線路と駅　国土数値情報（鉄道データ 2025年度、国土交通省）を加工"
S_1885 = "1885年の乗客　明治18年東京府統計書（国立国会図書館デジタルコレクション） https://dl.ndl.go.jp/pid/806565"
S_JR = "2024年度の乗客　JR東日本 https://www.jreast.co.jp/company/data/passenger/"

WORKS = {
    "yamanote-outside": dict(
        title="山手線の駅、明治のはじめに町の外だった場所はいくつ？",
        sub="山手線 ｜ 1880年ごろの地図",
        head="町の外は、いくつ？",
        lines=[
            ("いまの山手線の駅のうち、明治のはじめに町の外だった場所は、いくつ？", "山手線の駅の場所|町の外はいくつ？", "線路：国土数値情報 ／ 県の形：国勢調査"),
            ("28駅のうち、16駅の場所は、畑や、林などでした。", "28駅のうち16駅|畑や田んぼや林", C_RING),
            ("いまの池袋駅のまわりは、8割以上が、畑や林などでした。", "池袋のまわりは|8割以上が町の外", C_LAND),
            ("1885年に開いた渋谷駅や新宿駅も、町の外にできました。", "渋谷も新宿も|町の外にできた", "1880年ごろと1909年ごろの地図から推定"),
            ("町の中に線路を通すと、60万円以上も、高くつくからでした。", "町の中を通すと|60万円以上高い", f"1881年の見積もり ／ {C_HIST}"),
            ("では、できた年の新宿駅に、1日に来た客は、何人でしょうか？", "できた年の新宿駅|1日に何人？", "模式図"),
        ],
        basis=["親の点検 (答えの軸は 16 駅)", "1 (1880 年ごろ、半径 500 m、5 割。17 駅から墓地の日暮里を外して 16)。landuse.csv で数え直した", "1 (池袋 86%)", "1 (1885 年に開いた 4 駅は、できたころも町の外)", "4 (1881 年の報告、60 万から 90 万円高い)", "問い。もう 1 本で答える"],
        note="",
        description=f"""いまの山手線の駅から半径500mの土地を、1880年ごろの地図のデータで調べました。畑、田、林、草地が半分以上だった場所は、28駅のうち16駅で、田端から大崎まで途切れずに並びます。池袋駅のまわりは86%でした。

30駅のうち、1971年にできた西日暮里駅と、2020年にできた高輪ゲートウェイ駅は入れていません。多くの駅は、1880年より後にできました。日暮里は、墓地が畑や空き地に数えられていたので外しました。土地のデータの精度は検証されていないので、目安の数です。60万円は、1881年の鉄道局長の報告にある60万〜90万円です。

出典・素材
{S_LAND}
線路の費用　鉄道省『日本鉄道史 上篇』（国立国会図書館デジタルコレクション） https://dl.ndl.go.jp/pid/960214
{S_LINE}
{S_PREF}""",
    ),
    "shinjuku-first-year": dict(
        title="新宿駅ができた年、1日に乗った人は何人？",
        sub="新宿駅 ｜ 1885年と2024年度",
        head="はじめは何人？",
        lines=[
            ("新宿駅ができた年、1日に乗った人は、何人だったでしょう？", "できた年の新宿駅|1日に何人？", "模式図"),
            ("1日に、およそ43人でした。1885年のことです。", "1885年の新宿駅|1日およそ43人", C_1885),
            ("同じ年にできた渋谷駅はおよそ21人、目黒駅は13人です。", "渋谷はおよそ21人|目黒は13人", C_1885),
            ("それが、1930年には、1日に7万人が乗る駅になりました。", "1930年には|1日に7万人", "昭和5年東京府統計書 ／ 私鉄との連絡の客を含む"),
            ("いまは、JRだけで1日に67万人。1万5000倍です。", "2024年度は67万人|1万5000倍", "JR東日本の資料から計算（JRに乗った人だけ）"),
            ("では、大きな池袋駅は、いつ、どうしてできたのでしょうか？", "では、池袋駅は|どうしてできた？", "模式図"),
        ],
        basis=["3", "3 (13,123 人を 306 日で割って 42.9 人)。passengers.csv で割り直した", "3 (渋谷 6,438 / 306 = 21.0、目黒 3,818 / 291 = 13.1)", "3 (71,555 人、連絡の客を含む)", "3 (666,809 人。42.9 人の 15,548 倍)", "問い。もう 1 本で答える"],
        note="2024 年度の数は、公開のときに新しい年度が出ていれば確かめ直す。目黒の開業日 (3 月 16 日) は、鉄道の年表で照合していない",
        description=f"""1885年（明治18年）に開いた新宿駅の、はじめの年の乗客は13,123人でした。開いてからの306日で割ると、1日に約43人です。同じ年の渋谷駅は1日に約21人、目黒駅は約13人でした。

2024年度に新宿駅からJRに乗った人は、1日に666,809人で、約1万5000倍です。私鉄と地下鉄の人は入っていません。1930年の71,555人は、私鉄との連絡の客と見られる数を含みます。

出典・素材
{S_1885}
1930年の乗客　昭和5年東京府統計書（国立国会図書館デジタルコレクション） https://dl.ndl.go.jp/pid/1448245
{S_JR}""",
    ),
    "ikebukuro-late": dict(
        title="池袋駅は、なぜ目白駅の代わりにできた？",
        sub="池袋駅と目白駅 ｜ 1885〜1903年",
        head="なぜ目白でなく池袋？",
        lines=[
            ("線路が分かれる場所は、なぜ、目白ではなく、池袋になったのでしょう？", "線路の分かれ目は|なぜ池袋に？", "模式図"),
            ("目白の近くでは、線路が、監獄のそばを通ってしまうからかもしれません。", "目白で分けると|監獄のそばに", "豊島区の企画展の発表（2004年） ／ 模式図"),
            ("はじめの計画では、田端から来る線路は、目白駅につなぐはずでした。", "はじめの計画は|田端から目白へ", f"{C_HIST} ／ 線路：国土数値情報"),
            ("1901年に、つなぐ場所が、まだ駅の無い池袋に変わりました。", "1901年に|池袋へ変わった", f"{C_HIST} ／ 線路：国土数値情報"),
            ("できた年の池袋駅の旅客収入は、当時の山手線10駅で最下位でした。", "はじめの年の収入|10駅で最下位", "日本鉄道年報 明治36年 ／ 池袋は4月からの9か月分"),
            ("いまの池袋駅は、JR東日本で、何番目に客の多い駅でしょうか？", "いまの池袋駅は|何番目に多い？", "模式図"),
        ],
        basis=["6", "6 (豊島区広報課 2004-07-28 の発表。別の説も概要欄に書く)", "6 (『日本鉄道史 中篇』296 頁)", "6 (1901 年 11 月に変更、1903 年 4 月 1 日に開業)", "3 の 1903 年 (池袋 2,030 円、10 駅で最も少ない。9 か月分で、12 か月に直しても最下位)", "3 のいま (2 番目)。答えは概要欄"],
        note="池袋に変わった理由は、豊島区の企画展の発表文だけで確かめた。図録か区史の本文を見られれば、言い方を強められる",
        description=f"""1885年に山手線のもとになる線路が開いたとき、池袋に駅はありませんでした。田端から来る線路は目白駅につなぐ計画でしたが、1901年に池袋へ変わり、1903年に池袋駅が開きました。

変わった理由について、豊島区の郷土資料館は2004年に、もとの案では巣鴨監獄のすぐ近くを通るため、いまの案が出たと発表しました。目白駅が掘割の中の狭い駅だったから、という説もあります。『日本鉄道史』は理由を書いていません。1903年の池袋駅の旅客収入は2,030円で、旅客を扱う10駅で最も少ない額でした。池袋は4月からの9か月分ですが、12か月分に直しても最下位です。2024年度の池袋駅の乗客は、JR東日本で新宿に次ぐ2番目です。

出典・素材
計画の変更　鉄道省『日本鉄道史 中篇』（国立国会図書館デジタルコレクション） https://dl.ndl.go.jp/pid/960215
変わった理由　豊島区 https://www.city.toshima.lg.jp/129/bunka/bunka/shiryokan/zuroku/005892.html
1903年の収入　日本鉄道年報 明治36年（国立国会図書館デジタルコレクション） https://dl.ndl.go.jp/pid/805524
{S_JR}
{S_LINE}
{S_PREF}""",
    ),
}


@lru_cache(1)
def data():
    d = json.loads((HERE / "out/data/yamanote-stations-in-fields-line.json").read_text())
    return np.array(d["loop"]), {k: np.array(v) for k, v in d["sta"].items()}


@lru_cache(1)
def outside():
    rows = csv.DictReader(open(IDEAS / "yamanote-stations-in-fields/trial/out/landuse.csv"))
    skip = ("西日暮里", "高輪ゲートウェイ", "日暮里")
    got = [x["駅"] for x in rows if x["半径"] == "500" and float(x["農地と林"]) >= 50 and x["駅"] not in skip]
    assert len(got) == 16
    return got


def field(a, x, y, w, h, u, kind=0):
    """畑。畝の線が並ぶ。"""
    box(a, x, y, x + w, y + h, (mix(BROWN, BG, 0.35), GREEN)[kind])
    for i in range(int(w // 34)):
        k = x + 17 + 34 * i
        line(a, [(k, y + 10), (k, y + h - 10)], (GREEN, mix(GREEN, WHITE, 0.3))[kind], 9, halo=False)


def station(a, x, y, s=1.0, name=""):
    """木の駅舎。"""
    box(a, x - 130 * s, y - 105 * s, x + 130 * s, y, HIGH)
    poly(a, [(x - 165 * s, y - 100 * s), (x + 165 * s, y - 100 * s), (x + 95 * s, y - 190 * s), (x - 95 * s, y - 190 * s)], BROWN)
    box(a, x - 30 * s, y - 72 * s, x + 30 * s, y, BG)
    for d in (-85, 85):
        box(a, x + d * s - 24 * s, y - 72 * s, x + d * s + 24 * s, y - 30 * s, mix(BROWN, BG, 0.4))
    if name:
        put(a, x, y - 250 * s, name, round(104 * max(s, 0.85)), WHITE)


def steam(a, x, y, s, u):
    """蒸気機関車と客車 1 両。右へ走る。"""
    box(a, x - 60 * s, y - 80 * s, x + 90 * s, y - 28 * s, GREY)
    box(a, x - 100 * s, y - 125 * s, x - 35 * s, y - 28 * s, GREY)
    box(a, x + 52 * s, y - 125 * s, x + 76 * s, y - 78 * s, GREY)
    box(a, x - 270 * s, y - 110 * s, x - 118 * s, y - 28 * s, CORAL)
    for i in range(3):
        box(a, x - 255 * s + 47 * s * i, y - 96 * s, x - 226 * s + 47 * s * i, y - 66 * s, HIGH)
    for d in (-240, -150, -75, -10, 55):
        dot(a, x + d * s, y - 16 * s, 17 * s, WHITE, 4)
    for i in range(4):
        f = (u * 5 + i / 4) % 1
        dot(a, x + 64 * s - 130 * s * f, y - 135 * s - 110 * s * f, (12 + 26 * f) * s, mix(HIGH, BG, f), 0)


def loop_map(u, zoom=0.04):
    cam = drift(fit(139.695, 35.612, 139.785, 35.742, (120, 110, 880, 1000)), u, zoom)
    return cam, land(cam)


def yamanote_outside(j, u):
    loop, sta = data()
    if j in (0, 1):
        cam, a = loop_map(u)
        p = xy(cam, loop)
        line(a, p, WHITE if j == 0 else GREY, 15)
        out = outside()
        order = [n for n in sta if n in out]
        for n, c in sta.items():
            on = j == 1 and n in out and u > 0.02 + 0.028 * order.index(n)
            dot(a, *xy(cam, c), 26 if on else 13, GREEN if on else WHITE, 6)
            if on:
                ring(a, *xy(cam, c), 26, WHITE, 5)
        c = p.mean(0)
        if j == 0:
            run(a, np.vstack([p, p[:1]]), u, CORAL, 0.12, 16)
            put(a, c[0], c[1] - 60, "山手線", 130, WHITE)
            put(a, c[0], c[1] + 110, "町の外は？", 100, MINT, seg(u, 0.3, 0.45))
        else:
            number(a, u, 16, "駅", c[1], 190, MINT, x=c[0], end=0.48)
            put(a, c[0], c[1] + 190, "28駅のうち", 84, WHITE)
            pulse(a, xy(cam, sta[order[int(u * 15.99)]]), u, WHITE, 40)
        return a
    if j == 2:
        a = blank()
        cells(a, u, 100, 86, GREEN, dim=GREY, x0=60, y0=330, w=680, end=0.5, round_=False)
        put(a, 60, 120, "池袋のまわり", 120, WHITE, 1, "l")
        put(a, 60, 250, "1880年ごろ", 84, GREY, 1, "l")
        put(a, 862, 560, "86%", 96, MINT, seg(u, 0.4, 0.55))
        put(a, 850, 700, "町の外", 64, WHITE, seg(u, 0.4, 0.55))
        k = int(u * 40) % 86
        x, y = 60 + 68 * (k % 10), 330 + 68 * (k // 10)
        box(a, x + 18, y + 18, x + 50, y + 50, MINT)
        return a
    if j == 3:
        a = blank()
        for i in range(3):
            field(a, 20 + 330 * i, 690, 310, 330, u, i % 2)
        line(a, [(0, 660), (1080, 660)], GREY, 13, halo=False)
        station(a, 260, 640, 1.05, "渋谷")
        station(a, 720, 640, 1.05, "新宿")
        steam(a, -60 + 1200 * u, 690, 0.9, u)
        put(a, 490, 130, "1885年", 190, MINT)
        return a
    if j == 4:
        a = blank()
        put(a, 60, 120, "町の中を通すと", 104, WHITE, 1, "l")
        number(a, u, 60, "万円以上", 330, 260, CORAL, pre="+", end=0.45)
        for i in range(7):
            building(a, 130 + 118 * i, 690, 84, 110 + 34 * (i * 3 % 4), GREY)
        line(a, [(60, 704), (930, 704)], CORAL, 16, max(0.02, seg(u, 0.05, 0.5)))
        put(a, 60, 800, "町の外なら安い", 104, WHITE, seg(u, 0.4, 0.55), "l")
        for i in range(7):
            tree(a, 130 + 118 * i, 985, 0.8)
        line(a, [(60, 1000), (930, 1000)], MINT, 16, max(0.02, seg(u, 0.4, 0.9)))
        return a
    a = blank()
    field(a, 0, 880, 1080, 180, u, 0)
    station(a, 490, 800, 1.7)
    put(a, 490, 190, "新宿駅", 170, WHITE)
    ask(a, 860, 470, 300, MINT, 1, u)
    line(a, [(0, 845), (1080, 845)], GREY, 13, halo=False)
    steam(a, 1100 * u, 872, 0.8, u)
    return a


def shinjuku_first_year(j, u):
    a = blank()
    if j == 0:
        field(a, 0, 850, 1080, 230, u, 1)
        station(a, 400, 780, 1.8)
        put(a, 490, 170, "できた年の新宿駅", 110, WHITE)
        for i in range(4):
            person(a, 1080 - 330 * u - 90 * i - 40, 790, 1.0, (WHITE, ICE)[i % 2])
        line(a, [(0, 812), (1080, 812)], GREY, 13, halo=False)
        put(a, 830, 420, "何人？", 120, MINT)
        return a
    if j == 1:
        n = round(43 * seg(u, 0, 0.45))
        for i in range(43):
            row, k = divmod(i, 11)
            if i < n:
                person(a, 95 + 79 * k, 590 + 142 * row - 6 * max(0, math.sin(u * 26 - i * 0.7)), 0.85, (HIGH, ICE, MINT)[i % 3])
        number(a, u, 43, "人", 260, 340, CORAL, pre="")
        put(a, 60, 90, "1日に", 90, WHITE, 1, "l")
        return a
    if j == 2:
        vbars(a, u, [("新宿", 43, "43人", MINT), ("渋谷", 21, "21人", CORAL), ("目黒", 13, "13人", ICE)], top=330, size=120, word=110, end=0.6)
        put(a, 490, 110, "1885年、1日に", 104, WHITE)
        person(a, 190 + 600 * u, 880, 0.75, WHITE)
        return a
    if j == 3:
        put(a, 490, 120, "1930年", 170, WHITE)
        number(a, u, 7, "万人", 400, 400, MINT, end=0.4)
        for i in range(70):
            q = seg(u, 0.006 * i, 0.006 * i + 0.05)
            if q:
                row, k = divmod(i, 14)
                person(a, 70 + 65 * k, 715 + 78 * row - 5 * max(0, math.sin(u * 24 - i)), 0.52, (HIGH, ICE, GREY)[i % 3])
        return a
    if j == 4:
        box(a, 560, 1010 - 760 * seg(u, 0.05, 0.5), 900, 1010, MINT)
        box(a, 80, 1006, 420, 1010, CORAL)
        put(a, 250, 920, "43人", 120, CORAL)
        put(a, 250, 780, "1885年", 92, WHITE)
        put(a, 730, 420, "67万人", 96, WHITE, seg(u, 0.4, 0.55))
        put(a, 730, 170, "2024年度", 92, WHITE)
        put(a, 270, 280, "1万5000", 118, WHITE, seg(u, 0.55, 0.7))
        put(a, 270, 440, "倍", 170, WHITE, seg(u, 0.55, 0.7))
        dot(a, 730, 1010 - 760 * u * seg(u, 0.05, 0.5), 17, WHITE)
        return a
    for i in range(6):
        building(a, 90 + 160 * i, 800, 130, (330, 470, 260, 420, 300, 390)[i], (GREY, LAND)[i % 2], mix(HIGH, BG, 0.5 + 0.4 * math.sin(u * 10 + i)))
    put(a, 490, 170, "池袋駅", 200, WHITE)
    line(a, [(0, 905), (1080, 905)], GREY, 13, halo=False)
    train(a, 60 + 860 * u, 900, 0, 1.0, ICE)
    ask(a, 490, 590, 360, MINT, 1, u)
    return a


def ikebukuro_late(j, u):
    a = blank()
    main = np.array([(330, 1090), (330, 700), (330, 380), (330, -20)], float)
    if j == 0:
        line(a, main, WHITE, 18)
        for y, n, c in ((330, "池袋", MINT), (760, "目白", CORAL)):
            d = np.array([(960, y - 170), (700, y - 130), (480, y - 60), (330, y)], float)
            line(a, d, c, 16, 1.0 if y == 330 else max(0.02, seg(u, 0.1, 0.5)), None if y == 330 else DASH)
            dot(a, 330, y, 34, c)
            put(a, 170, y, n, 130, c)
            run(a, d, u, c)
        ask(a, 740, 560, 300, WHITE, 1, u)
        return a
    if j == 1:
        line(a, main, WHITE, 18)
        d = np.array([(1000, 440), (760, 520), (520, 660), (330, 800)], float)
        line(a, d, CORAL, 16, max(0.02, seg(u, 0.05, 0.45)), DASH)
        dot(a, 330, 800, 34, CORAL)
        put(a, 170, 800, "目白", 120, CORAL)
        for i in range(9):  # 高い塀
            box(a, 560 + 44 * i, 760, 598 + 44 * i, 930, HIGH)
        box(a, 550, 745, 958, 768, BROWN)
        put(a, 755, 1000, "監獄", 110, WHITE)
        cross(a, 640, 590, 70, CORAL, seg(u, 0.5, 0.65))
        put(a, 640, 160, "そばを通る", 116, WHITE)
        run(a, d, u, WHITE)
        return a
    if j in (2, 3):
        _, sta = data()
        loop, _ = data()
        cam = drift(fit(139.69, 35.695, 139.80, 35.75, (30, 230, 960, 860)), u, 0.05)
        a = land(cam)
        m, i, t = (xy(cam, sta[n]) for n in ("目白", "池袋", "田端"))
        west = xy(cam, loop)
        line(a, west, mix(GREY, BG, 0.4), 10)
        spine = np.array([xy(cam, sta[n]) for n in ("新大久保", "高田馬場", "目白", "池袋")])
        up = spine[-1] + (spine[-1] - spine[-2]) * 3
        line(a, np.vstack([spine, [up]]), WHITE, 15)
        north = np.array([xy(cam, sta[n]) for n in ("田端", "駒込", "巣鴨", "大塚")])
        plan = np.vstack([north, [m]])
        real = np.vstack([north, [i]])
        if j == 2:
            line(a, plan, CORAL, 15, max(0.02, seg(u, 0.1, 0.6)), DASH)
            pin(a, m, "目白", 40, 80, 120, CORAL, 1, 28)
            pulse(a, m, u, CORAL)
            put(a, 60, 120, "はじめの計画", 120, WHITE, 1, "l")
        else:
            line(a, plan, mix(CORAL, BG, 0.5), 9, 1, DASH)
            line(a, real, MINT, 17, max(0.02, seg(u, 0.1, 0.5)))
            pin(a, i, "池袋", -45, -30, 120, MINT, seg(u, 0.3, 0.45), 30)
            pin(a, m, "目白", 40, 80, 92, CORAL, 1, 22)
            put(a, 60, 120, "1901年", 170, WHITE, 1, "l")
            run(a, real, seg(u, 0.5, 1), WHITE)
        pin(a, t, "田端", 0, -85, 104, WHITE, 1, 24)
        return a
    if j == 4:
        rows = [("新宿", 41170), ("品川", 39270), ("渋谷", 24604), ("目黒", 9722), ("目白", 9341), ("板橋", 6964), ("巣鴨", 3749), ("大崎", 3535), ("大塚", 2246), ("池袋", 2030)]
        for k, (n, v) in enumerate(rows):
            q = seg(u, 0.04 * k, 0.04 * k + 0.12)
            y = 210 + 86 * k
            c = CORAL if n == "池袋" else GREY
            put(a, 60, y, n, 70, c if n == "池袋" else WHITE, 1, "l")
            box(a, 230, y - 27, 230 + max(690 * v / 41170 * q, 3), y + 27, c)
        put(a, 490, 95, "1903年の旅客収入", 96, WHITE)
        put(a, 640, 950, "最下位", 150, CORAL, seg(u, 0.5, 0.65))
        ring(a, 144, 984, 86 + 7 * math.sin(u * 20), CORAL, 8)
        return a
    for k in range(5):
        h = (300, 430, 560, 430, 300)[k]
        box(a, 60 + 180 * k, 1000 - h, 220 + 180 * k, 1000, mix(MINT, LAND, 0.5 + 0.5 * math.sin(u * 12 - k)))
        put(a, 140 + 180 * k, 930, "？", 110, WHITE)
    put(a, 490, 140, "池袋駅は、何番目？", 100, WHITE)
    ask(a, 490, 320, 200, WHITE, 1, u)
    return a
