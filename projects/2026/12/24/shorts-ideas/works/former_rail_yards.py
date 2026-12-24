"""国鉄の操車場の跡。根拠は projects/_ideas/former-rail-yards/research/findings.md。"""

import csv

from kit import *

SRC = IDEAS / "former-rail-yards/research"
C_READ = f"空中写真と {OSM} から計算 ／ 選んだ42か所"
C_MISATO = "三郷市の資料 ／ 模式図"
USE = {"街": CORAL, "線路": MINT, "工場と倉庫": ICE, "空き地と草木": GREEN}

WORKS = {
    "yards-now": dict(
        title="国鉄の大きな操車場42か所、街に変わったのはいくつ？",
        sub="全国の操車場の跡 ｜ 1970年代と2020年代",
        head="街になったのは？",
        lines=[
            ("貨車を並べた、国鉄の操車場42か所。街になったのは、いくつ？", "国鉄の操車場|街になったのは？", "模式図"),
            ("この動画で選んだ42か所のうち、街が主役になったのは、12か所です。", "42か所のうち|街は12か所", C_READ),
            ("いちばん多いのは、線路や貨物の駅のままの所で、およそ3分の2です。", "線路のままが|およそ3分の2", f"空中写真と {OSM} から計算 ／ 県の形：国勢調査"),
            ("長さおよそ4キロの武蔵野操車場は、新三郷ららシティなどの街になりました。", "武蔵野操車場は|ららシティなどに", "形：1970年代の空中写真（国土地理院）から ／ 三郷市の資料"),
            ("残る2か所は、工場と倉庫の、キタカミと、草木の多い岩見沢です。", "北上は工場と倉庫|岩見沢は草木", C_READ),
            ("あなたの街の、細長くて大きな土地。昔は、何だったでしょうか？", "細長い大きな土地|昔は何だった？", "模式図"),
        ],
        basis=["1 (42 か所)", "2 (街 12)。main_use.csv で数え直した", "2 (線路 28。境目で 24〜30 に動くので、親の点検のとおり語りは「およそ 3 分の 2」、28 は画に出す)。main_use.csv で数え直した", "1 (読み取り 4.4 km、三郷市 約 4.5 km)、2 の主な所 (三郷市)", "2 (北上、岩見沢)", "問い"],
        note="線路が主の数は、境目の 6 か所の分け方で 24〜30 に動く。42 か所の元の一覧は二次資料なので「この動画で選んだ」と言う",
        description=f"""操車場は、貨車を行き先ごとに並べ替えた、広い線路の束です。国鉄の大きな操車場から42か所を選び、跡がいま何に使われているかを、同じ物差しで数えました。街が主役の所は12、線路や貨物の駅が主役の所は28、工場と倉庫が1、草木の土地が1でした。

42か所は、1970年代の空中写真で、長さ1km以上、幅100m以上の構内が見えた所です。候補の選び方で、数は少し動きます。いちばん広い使い道で、1か所を1つに分けました。境目に近い所が6つあり、分け方によって、線路が主役の所は24〜30か所、街が主役の所は10〜15か所に動きます。武蔵野操車場の長さ（約4.4km）は、空中写真からの読み取りです。

出典・素材
構内の形　{S_GSI}（空中写真）から読み取り
いまの使い道　{S_OSM} と空中写真から計算
武蔵野操車場の跡　三郷市 https://www.city.misato.lg.jp/soshiki/syogaigakusyu/shogaigakushu/4/digitalmuseum/6/321.html
{S_PREF}""",
    ),
    "misato-platforms": dict(
        title="埼玉の新三郷駅は、なぜ上りと下りのホームが300mも離れていた？",
        sub="埼玉県三郷市 ｜ 1999年まで",
        head="なぜ300mも離れた？",
        lines=[
            ("埼玉の新三郷駅は、なぜ上りと下りが、300メートルも離れていた？", "上りと下りが|300mも離れていた", "国会会議録 1996年3月1日 ／ 模式図"),
            ("2つのホームの間に、武蔵野操車場という、貨車の基地があったからです。", "ホームの間に|貨車の操車場", C_MISATO),
            ("国会では、ヘビが何かをのみこんだような形、といわれました。", "国会での例えは|物をのんだヘビ", "国会会議録 1996年3月1日 ／ 模式図"),
            ("操車場は、1974年に開き、10年たらずで止まりました。", "使われたのは|10年たらず", "三郷市の資料"),
            ("1999年、新三郷駅のホームは、1か所にまとまりました。", "1999年に|ホームは1か所へ", C_MISATO),
            ("では、全国の操車場の跡は、みんな、まちに変わったのでしょうか？", "全国の操車場の跡|みんな街になった？", "模式図"),
        ],
        basis=["7 (国会 約 300 m)", "7、2 の主な所", "7 (1996-03-01 の会議録)", "4 (1974 年開業、1984 年停止は三郷市の頁。9 年 4 か月)", "7 (1999 年、三郷市の頁)", "問い。もう 1 本で答える"],
        note="",
        description="""埼玉県三郷市の新三郷駅は、1999年まで、上りと下りのホームが離れていました。間に、貨車を並べ替える武蔵野操車場があったからです。国会では、約300m離れていて、ヘビが何か物をのみ込んだような形、と紹介されました。操車場は1974年に開き、1984年に使われなくなりました。跡地には、2008年に新三郷ららシティができました。

画の線路の数と、ホームの大きさは模式図です。

出典・素材
新三郷駅と武蔵野操車場　三郷市 https://www.city.misato.lg.jp/soshiki/syogaigakusyu/shogaigakushu/4/digitalmuseum/6/321.html
300mとヘビの例え　国会会議録 1996年3月1日 https://kokkai.ndl.go.jp/txt/113605271X00219960301/136""",
    ),
}


@lru_cache(1)
def yards():
    use = {x["name"]: x["main_use"] for x in csv.DictReader(open(SRC / "main_use.csv"))}
    ring = json.loads((REPO / "tmp/.cache/former-rail-yards/yards.json").read_text())
    return {n: (np.array(ring[n]["ring"]), use[n]) for n in use}


def wagon(a, x, y, s=1.0, color=CORAL):
    box(a, x - 62 * s, y - 62 * s, x + 62 * s, y - 14 * s, color)
    for d in (-36, 36):
        dot(a, x + d * s, y - 8 * s, 12 * s, WHITE, 3)


def fan(a, u, y0=540, gap=86, n=7, move_=True):
    """左の 1 本が広がり、右の 1 本へ戻る線路の束。貨車が 1 両ずつ分かれて入る。"""
    paths = []
    for i in range(n):
        d = (i - (n - 1) / 2) * gap
        paths.append(np.array([(-40, y0), (90, y0), (300, y0 + d), (720, y0 + d), (930, y0), (1100, y0)], float))
        line(a, paths[-1], GREY, 9, halo=False)
    if move_:
        for k in range(9):
            f = u * 1.15 - 0.09 * k + 0.32
            if 0 < f < 1:
                x, y = cut(paths[(k * 3 + 1) % n], 0, f)[-1]
                wagon(a, x, y + 6, 0.95, (CORAL, MINT, ICE)[k % 3])


def platform(a, x, y, name, color, w=300):
    box(a, x - w / 2, y - 26, x + w / 2, y + 26, HIGH)
    put(a, x, y - 92, name, 88, color)


def yards_now(j, u):
    if j == 0:
        a = blank()
        fan(a, u)
        put(a, 490, 130, "操車場", 170, WHITE)
        put(a, 490, 960, "42か所", 170, MINT, seg(u, 0.4, 0.55))
        return a
    if j == 1:
        a = blank()
        put(a, 60, 130, "42か所のうち", 90, WHITE, 1, "l")
        cells(a, u, 42, 12, CORAL, cols=7, x0=60, y0=230, w=560, end=0.5)
        number(a, u, 12, "", 480, 250, CORAL, x=805, end=0.5)
        put(a, 800, 700, "街", 170, WHITE, seg(u, 0.4, 0.5))
        k = int(u * 24) % 12
        ring(a, 60 + 80 * (k % 7 + 0.5), 230 + 80 * (k // 7 + 0.5), 38, WHITE, 6)
        return a
    if j == 2:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        for i, (p, k) in enumerate(yards().values()):
            q = seg(u, 0.01 * i, 0.01 * i + 0.08)
            if q:
                dot(a, *xy(cam, p.mean(0)), (19 if k == "線路" else 12) * q, MINT if k == "線路" else GREY)
        put(a, 300, 170, "線路のまま", 100, WHITE)
        number(a, u, 28, "か所", 330, 220, MINT, x=310)
        return a
    if j == 3:
        a = blank()
        p, _ = yards()["武蔵野"]
        c = p.mean(0)
        q = (p - c) * [math.cos(math.radians(c[1])), -1]
        v = np.linalg.svd(q, full_matrices=False)[2][0]
        v = v * np.sign(v[0])
        q = np.stack([q @ v, q @ np.array([-v[1], v[0]])], 1)
        q = q * 900 / np.ptp(q[:, 0])
        q = q - [(q[:, 0].min() + q[:, 0].max()) / 2, 0] + [495, 460]
        t = seg(u, 0.4, 0.75)
        poly(a, q, mix(MINT, CORAL, t))
        x0, x1 = q[:, 0].min(), q[:, 0].max()
        arrow(a, (490, 620), (x0, 620), WHITE, 11, seg(u, 0.05, 0.3))
        arrow(a, (490, 620), (x1, 620), WHITE, 11, seg(u, 0.05, 0.3))
        put(a, 490, 710, "およそ4km", 130, WHITE, seg(u, 0.15, 0.3))
        put(a, 490, 170, "武蔵野操車場", 130, WHITE)
        for i in range(8):
            s = seg(u, 0.42 + 0.05 * i, 0.55 + 0.05 * i)
            if s:
                building(a, 110 + 110 * i, 1010, 84, (110 + 48 * (i * 5 % 3)) * s, CORAL)
        return a
    if j == 4:
        a = blank()
        line(a, [(490, 90), (490, 1000)], EDGE, 6, halo=False)
        put(a, 245, 170, "北上", 170, ICE)
        put(a, 735, 170, "岩見沢", 150, MINT)
        for i, x in enumerate((110, 245, 380)):
            h = 260 * seg(u, 0.06 * i, 0.06 * i + 0.25)
            poly(a, [(x - 62, 860), (x - 62, 860 - h), (x + 62, 860 - h * 0.65), (x + 62, 860)], ICE)
            box(a, x - 22, 790, x + 22, 860, BG)
        for i in range(6):
            tree(a, 560 + 72 * i, 860 - 40 * (i % 2), max(0.02, 1.6 * seg(u, 0.35 + 0.05 * i, 0.5 + 0.05 * i)) + 0.03 * math.sin(u * 20 + i))
        put(a, 245, 950, "工場と倉庫", 80, WHITE)
        put(a, 735, 950, "草木", 100, WHITE, seg(u, 0.35, 0.5))
        return a
    a = blank()
    for i in range(6):
        house(a, 100 + 158 * i, 330, 0.9)
        house(a, 100 + 158 * i, 960, 0.9)
    p = [(40, 660), (260, 520), (720, 480), (950, 540), (740, 690), (280, 740)]
    poly(a, p, mix(LAND, MINT, 0.35 + 0.3 * math.sin(u * 14)))
    line(a, p + p[:1], WHITE, 9, max(0.02, seg(u, 0, 0.6)), DASH)
    ask(a, 490, 600, 260, WHITE, 1, u)
    put(a, 490, 110, "昔は何だった？", 120, WHITE)
    return a


def misato_platforms(j, u):
    a = blank()
    if j in (0, 1):
        up = np.array([(-20, 540), (120, 540), (300, 250), (690, 250), (860, 540), (1100, 540)], float)
        dn = np.array([(-20, 580), (120, 580), (300, 880), (690, 880), (860, 580), (1100, 580)], float)
        if j == 1:
            for i in range(6):
                y = 370 + 78 * i
                q = seg(u, 0.05 * i, 0.05 * i + 0.2)
                line(a, [(250, y), (250 + 490 * max(q, 0.01), y)], GREY, 9, halo=False)
                for k in range(3):
                    if q > 0.9:
                        wagon(a, 300 + (130 * k + 60 * i + 260 * u) % 390, y + 6, 0.8, (CORAL, ICE)[(i + k) % 2])
        line(a, up, WHITE, 13)
        line(a, dn, WHITE, 13)
        platform(a, 495, 205 if j == 0 else 195, "上り", MINT)
        box(a, 345, 900, 645, 952, HIGH)
        put(a, 495, 1005, "下り", 88, MINT)
        run(a, up[::-1], u, MINT)
        run(a, dn, u, MINT)
        if j == 0:
            for y in (290, 840):
                arrow(a, (290 + 60, 565), (350, y), CORAL, 13, seg(u, 0.15, 0.4))
            put(a, 620, 565, "300m", 190, CORAL, seg(u, 0.2, 0.35))
        else:
            box(a, 235, 500, 745, 640, BG, 0.8 * seg(u, 0.4, 0.5))
            put(a, 490, 568, "操車場", 150, CORAL, seg(u, 0.4, 0.5))
        return a
    if j == 2:
        x = np.linspace(30, 900, 200)
        y = 560 + 26 * np.sin(x / 70 - u * 16)
        b = 40 + 190 * np.exp(-(((x - 470) / 170) ** 2)) * seg(u, 0.1, 0.4)
        b = b * np.clip((x - 20) / 180, 0.1, 1)
        poly(a, np.vstack([np.stack([x, y - b], 1), np.stack([x, y + b], 1)[::-1]]), GREEN)
        hx, hy = x[-1], y[-1]
        dot(a, hx, hy, 66, GREEN, 0)
        dot(a, hx + 14, hy - 26, 13, WHITE, 0)
        dot(a, hx + 18, hy - 26, 6, BG, 0)
        line(a, [(hx + 58, hy + 10), (hx + 100, hy + 10 + 12 * math.sin(u * 40))], CORAL, 9, halo=False)
        put(a, 470, 560, "操車場", 120, WHITE, seg(u, 0.35, 0.5))
        put(a, 490, 170, "物をのみこんだヘビ", 100, WHITE)
        put(a, 470, 300, "上り", 84, MINT, seg(u, 0.4, 0.55))
        put(a, 470, 850, "下り", 84, MINT, seg(u, 0.4, 0.55))
        note(a)
        return a
    if j == 3:
        years(a, u, [(1974, "1974年", "開く"), (1984, "1984年", "止まる")], y=690, end=0.5)
        number(a, u, 10, "年たらず", 240, 290, CORAL)
        wagon(a, 130 + 720 * u, 676, 1.1, ICE)
        return a
    if j == 4:
        t = seg(u, 0.15, 0.55)
        yu, yd = 330 + 190 * t, 880 - 240 * t
        for i in range(6):
            line(a, [(250, 370 + 78 * i), (740, 370 + 78 * i)], GREY, max(1, round(9 * (1 - t))), halo=False) if t < 0.95 else None
        for y in (yu + 48, yd - 48):
            line(a, [(-20, y), (1100, y)], WHITE, 13)
        for y, n, d in ((yu, "上り", -82), (yd, "下り", 82)):
            box(a, 330, y - 26, 660, y + 26, HIGH)
            put(a, 495, y + d, n, 92, MINT, 1 if d > 0 or u > 0.1 else 0)
        for i in range(5):
            s = seg(u, 0.5 + 0.05 * i, 0.68 + 0.05 * i)
            if s:
                building(a, 90 + 200 * i, 1050, 120, 190 * s + 20 * (i % 2), (CORAL, ICE)[i % 2])
        put(a, 60, 110, "1999年", 150, WHITE, 1, "l")
        return a
    fan(a, u, 440, 76)
    for i in range(6):
        house(a, 100 + 158 * i, 900, 0.9 + 0.05 * math.sin(u * 16 + i))
    ask(a, 490, 440, 420, WHITE, 1, u)
    put(a, 490, 990, "みんな街になった？", 100, WHITE)
    return a
