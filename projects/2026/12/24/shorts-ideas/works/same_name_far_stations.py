"""同じ名前の駅。根拠は projects/_ideas/same-name-far-stations/research/findings.md。"""

import csv
from collections import defaultdict

from PIL import ImageDraw
from kit import *

C_N02 = "国土数値情報（鉄道 2025年度）を加工"
C_MAP = f"{C_N02} ／ 県の形：国勢調査"
S_N02 = "駅の位置　国土数値情報（鉄道データ 2025年度、国土交通省）を加工"
COUNT = "会社の正式な駅名の漢字が同じ駅を、2025年末の時点で数えました。800m以内の同じ名前の駅は1つにまとめ、路面電車の停留場は入れていません。距離は直線です。"

WORKS = {
    "far-twins": dict(
        title="同じ名前なのに遠く離れた駅、全国にいくつある？",
        sub="全国の駅 ｜ 10km以上離れた同じ名前",
        head="同じ名前の駅は？",
        lines=[
            ("同じ名前なのに、遠く離れている駅。全国に、いくつあるでしょうか？", "同じ名前の駅|いくつある？", C_N02),
            ("10キロ以上離れた、同じ名前の駅。名前の数は355です。", "10km以上離れた|同じ名前は355", C_MAP),
            ("いちばん駅の数が多い名前は、高田。全国に、6つの駅があります。", "最多は「高田」|全国に6駅", C_MAP),
            ("熊本と北海道の池田駅が最も遠く、約1580キロです。", "池田と池田は|およそ1580km", C_N02),
            ("同じ市の中なのに、別の場所にある、同じ名前の駅も、10組あります。", "同じ市の中にも|別の駅が10組", C_N02),
            ("あなたがよく使う駅にも、同じ名前の遠い駅が、あるでしょうか？", "あなたの駅にも|遠い双子がある？", "模式図"),
        ],
        basis=["数えた結果 (福島は 561 km)", "数えた結果 (355、800 駅)。same-names.csv で数え直した", "多い名前 (高田 6 駅)", "遠い組 (池田 1,582 km)。座標から計算し直して 1,581 km", "近いのに別の駅は 10 組、10 組とも同じ市の中", "問い"],
        note="数は 2025 年末の時点。公開のときに、2026 年の開業と廃止で変わっていないかを見る",
        description=f"""同じ名前なのに、10km以上離れている駅を、全国で数えました。名前は355、駅の数は800です。いちばん多い名前は「高田」の6駅、いちばん遠い組は「池田」で、熊本市と北海道池田町の約1,580kmです。

{COUNT}読み方が違っても、漢字が同じなら同じ名前としました。地図の線は、それぞれの名前で、いちばん離れた2駅を結びました。

出典・素材
{S_N02}
{S_PREF}""",
    ),
    "kashiwa-hara": dict(
        title="漢字は同じ「柏原」駅、読み方はいくつある？",
        sub="大阪・兵庫・滋賀 ｜ 同じ漢字の駅",
        head="「柏原」の読み方は？",
        lines=[
            ("カシワの木の、カシワに、原っぱのハラ。この駅の読み方は、いくつ？", "同じ漢字の駅|読み方はいくつ？", C_N02),
            ("3つです。大阪はかしわら。兵庫はかいばら。滋賀はかしわばら。", "大阪・兵庫・滋賀|読み方は3つ", C_N02),
            ("3つとも近畿地方の駅で、いちばん遠い2駅でも、123キロです。", "3つとも近畿地方|最も遠くて123km", C_MAP),
            ("100年ほど前の旅の本も、この駅名を、いちばん面倒だと書きました。", "昔の旅の本にも|「面倒なのは柏原」", "谷口梨花『汽車の窓から』（国立国会図書館）"),
            ("漢字が同じで、読み方が違う駅名は、全国におよそ80あります。", "漢字は同じ|読み方が違う約80", "駅めぐりの一覧と国土数値情報から計算"),
            ("では、高い田んぼと書く駅。読み方は、いくつあるでしょうか？", "「高田」の駅|読み方はいくつ？", C_N02),
        ],
        basis=["読みの違い (柏原)", "読みの違い (3 駅とも違う)", "same-names.csv (柏原の遠い組 123.0 km)", "100 年前から残る同じ名前 (コマ 187)", "読みの違い (少なくとも 81、OSM で 80。「約 80」)", "読みの違い (高田は 3 通り)。答えは言わない"],
        note="3 駅の読みは、公開の前に各社の駅の案内でもう一度見る。『汽車の窓から』の引用は自動の読み取りなので、国立国会図書館の画像 (コマ 187) で確かめる",
        description=f"""「柏原」という漢字の駅は3つあり、3つとも読み方が違います。大阪府柏原市は「かしわら」、兵庫県丹波市は「かいばら」、滋賀県米原市は「かしわばら」です。いちばん離れた2駅は、直線で123kmです。

{COUNT}漢字が同じで読み方が違う駅の名前は、同じ名前の駅が2つ以上ある360の名前のうち、約80でした。

出典・素材
{S_N02}
読み方の数　駅めぐり「同じ駅名」 https://ekimeguri.jp/onaji-ekimei と突き合わせて計算
昔の旅の本　谷口梨花『汽車の窓から』博文館（国立国会図書館デジタルコレクション） https://dl.ndl.go.jp/pid/1915562
{S_PREF}""",
    ),
    "two-shiroishi": dict(
        title="札幌の白石駅は、なぜ宮城の白石駅と同じ名前？",
        sub="宮城県白石市と札幌市 ｜ 明治のはじめ",
        head="なぜ同じ「白石」？",
        lines=[
            ("札幌のしろいし駅は、なぜ、宮城のしろいし駅と同じ名前なのでしょう？", "札幌の白石と宮城|なぜ同じ名前？", C_N02),
            ("明治のはじめ、宮城のしろいしの人たちが、札幌へ移り住んだからです。", "宮城の白石の人が|札幌へ移った", "札幌市白石区の資料 ／ 県の形：国勢調査"),
            ("2つの駅は、およそ570キロも離れています。", "2つの白石駅は|およそ570km", C_N02),
            ("移ってきた人のふるさとの名前を、開拓使の役人が、村に付けました。", "ふるさとの名前が|村の名前に", "札幌市白石区の資料"),
            ("札幌のしろいし駅は2つ。JRと地下鉄で、1.8キロ離れます。", "札幌には2つ|JRと地下鉄", C_N02),
            ("あなたの街の名前は、だれかのふるさとから、来たのでしょうか？", "あなたの街の名前|どこから来た？", "模式図"),
        ],
        basis=["なぜ同じ名前になったか 2", "2 (札幌市白石区、『駅名の起源』)", "same-names.csv の座標から計算 (565.6 km)", "2 (札幌市白石区: 岩村判官がふるさとの名を取って命名)", "近い組 (白石 1.8 km、札幌市)", "問い"],
        note="",
        description=f"""札幌の「白石」は、宮城県の白石から移り住んだ人たちの、ふるさとの名前です。明治のはじめに、仙台藩の白石の人たちが札幌へ移り、開拓使の岩村判官が「白石村」と名付けました。2つの白石駅は、直線で約570km離れています。

札幌市には、JRの白石駅と、地下鉄の白石駅があり、約1.8km離れています。移住の年は、資料によって1年の違いがあります。画の村と人は、イメージです。

出典・素材
白石村の由来　札幌市白石区 https://www.city.sapporo.jp/shiroishi/s213/21287.html
札幌鉄道局『駅名の起源』（国立国会図書館デジタルコレクション） https://dl.ndl.go.jp/pid/1029473
{S_N02}
{S_PREF}""",
    ),
}


@lru_cache(1)
def table():
    d = defaultdict(list)
    for x in csv.DictReader(open(IDEAS / "same-name-far-stations/research/same-names.csv")):
        d[x["駅名"]].append((float(x["経度"]), float(x["緯度"]), float(x["最も遠い組km"])))
    return d


@lru_cache(1)
def pairs():
    out = []
    for v in table().values():
        if v[0][2] >= 10:
            p = [(math.hypot((a[0] - b[0]) * 0.81, a[1] - b[1]), a[:2], b[:2]) for a in v for b in v]
            out.append(max(p)[1:])
    return sorted(out)


@lru_cache(300)
def ink_mask(msg, size):
    x0, y0, x1, y1 = r.font(size).getbbox(msg, anchor="lm")
    im = Image.new("L", (int(x1) + 4, int(y1 - y0) + 8))
    ImageDraw.Draw(im).text((0, 4 - y0), msg, fill=255, font=r.font(size), anchor="lm")
    return np.asarray(im, float)[..., None] / 255


def ink(a, x, y, msg, size, color=BG, q=1.0):
    """明るい板の上に、縁取りの無い字を置く。x, y は真ん中。"""
    if q <= 0:
        return
    m = ink_mask(msg, size) * q
    h, w = m.shape[:2]
    x, y = int(x - w / 2), int(y - h / 2)
    a[y : y + h, x : x + w] = (a[y : y + h, x : x + w] * (1 - m) + np.array(rgb(color)) * m).astype(np.uint8)
    LOG.append((msg, size, x + 4, y + 4, x + w - 4, y + h - 4))


def sign(a, x, y, name, sub="", w=400, color=GREEN, size=150):
    """駅名の札。"""
    h = w * 0.56
    for d in (-0.32, 0.32):
        box(a, x + d * w - 9, y + h / 2, x + d * w + 9, y + h / 2 + 70, GREY)
    box(a, x - w / 2, y - h / 2, x + w / 2, y + h / 2, HIGH)
    box(a, x - w / 2, y + h * 0.27, x + w / 2, y + h * 0.4, color)
    ink(a, x, y - h * 0.12, name, size)
    if sub:
        put(a, x, y - h / 2 - 62, sub, 76, WHITE)


def far_twins(j, u):
    if j == 0:
        a = blank()
        sign(a, 255, 420, "福島", "福島県")
        sign(a, 725, 420, "福島", "大阪市")
        arrow(a, (490, 700), (70, 700), CORAL, 15, seg(u, 0.1, 0.45))
        arrow(a, (490, 700), (910, 700), CORAL, 15, seg(u, 0.1, 0.45))
        put(a, 490, 850, "同じ名前、いくつ？", 100, WHITE)
        train(a, 100 + 780 * u, 696, 0, 0.7, ICE)
        return a
    if j == 1:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        n = int(355 * seg(u, 0, 0.5))
        for i in range(n):
            p, q = pairs()[(i * 97) % 355]
            line(a, [xy(cam, p), xy(cam, q)], mix(LAND, MINT, 0.6), 2, halo=False)
        for i in range(n):
            for p in pairs()[(i * 97) % 355]:
                dot(a, *xy(cam, p), 5, WHITE, 0)
        number(a, u, 355, "", 190, 280, MINT, x=310, end=0.5)
        put(a, 320, 380, "の名前", 110, WHITE)
        note(a, "路面電車の停留場は除く")
        return a
    if j == 2:
        cam = drift(fit(129.2, 32.2, 140.9, 37.8, (60, 300, 920, 960)), u, 0.05)
        a = land(cam)
        for i, p in enumerate(sorted(table()["高田"])):
            q = seg(u, 0.05 + 0.07 * i, 0.12 + 0.07 * i)
            if q:
                dot(a, *xy(cam, p[:2]), 26 * q, CORAL)
                ring(a, *xy(cam, p[:2]), 40 + 9 * math.sin(u * 20 + i), CORAL, 6)
        put(a, 60, 150, "高田", 210, WHITE, 1, "l")
        number(a, u, 6, "駅", 160, 270, CORAL, x=720, end=0.45)
        note(a, "路面電車の停留場は除く")
        return a
    if j == 3:
        a = blank()
        sign(a, 255, 270, "池田", "熊本市")
        sign(a, 725, 270, "池田", "北海道")
        number(a, u, 1580, "km", 660, 300, CORAL, pre="", end=0.5)
        put(a, 90, 520, "およそ", 80, WHITE, 1, "l")
        line(a, [(60, 880), (930, 880)], GREY, 9, halo=False)
        train(a, 110 + 760 * u, 876, 0, 0.9, ICE)
        return a
    if j == 4:
        a = blank()
        put(a, 60, 120, "同じ市の中", 110, WHITE, 1, "l")
        names = ("石川", "平野", "御影", "市場", "長田", "白石", "尼崎", "野々市", "志井", "春日井")
        for i, n in enumerate(names):
            q = seg(u, 0.05 * i, 0.05 * i + 0.1)
            x, y = 60 + 300 * (i % 3), 260 + 185 * (i // 3)
            if q:
                box(a, x, y, x + 275, y + 150, mix(BG, HIGH, q))
                box(a, x, y + 122, x + 275, y + 150, GREEN if int(u * 20) % 10 != i else CORAL)
                ink(a, x + 137, y + 62, n, 84, BG, q)
        number(a, u, 10, "組", 895, 230, MINT, x=660, end=0.5)
        return a
    a = blank()
    sign(a, 490, 330, "？", "あなたの駅", 560, GREEN, 230)
    for i in range(3):
        q = 0.5 + 0.5 * math.sin(u * 14 - i * 1.6)
        sign(a, 180 + 310 * i, 780, "？", "", 270, mix(GREEN, MINT, q), 130)
    put(a, 490, 995, "同じ名前の遠い駅は？", 90, WHITE)
    return a


THREE = [((135.62302, 34.58703), "大阪", "かしわら"), ((135.07713, 35.1272), "兵庫", "かいばら"), ((136.40233, 35.3446), "滋賀", "かしわばら")]


def kashiwa_hara(j, u):
    if j == 0:
        a = blank()
        sign(a, 490, 440, "柏原", "", 800, GREEN, 300)
        for i in range(3):
            ask(a, 200 + 290 * i, 890 + 20 * math.sin(u * 16 + i * 2), 230, (MINT, CORAL, ICE)[i], seg(u, 0.12 * i, 0.12 * i + 0.12), u)
        put(a, 490, 120, "何と読む？", 130, WHITE)
        return a
    if j == 1:
        a = blank()
        for i, (_, n, y) in enumerate(THREE):
            q = seg(u, (0.12, 0.42, 0.68)[i], (0.2, 0.5, 0.76)[i])
            t = 190 + 320 * i
            box(a, 50, t - 130, 930, t + 130, LAND)
            put(a, 90, t, n, 110, WHITE, 1, "l")
            put(a, 900, t, y, 104, (MINT, CORAL, ICE)[i], q, "r")
            box(a, 50, t + 122, 50 + 880 * seg(u, 0.02 + 0.28 * i, 0.3 + 0.28 * i), t + 130, (MINT, CORAL, ICE)[i])
        return a
    if j == 2:
        cam = drift(fit(134.6, 34.2, 136.8, 35.75, (50, 250, 940, 960)), u, 0.05)
        a = land(cam)
        p = [xy(cam, t[0]) for t in THREE]
        line(a, [p[1], p[2]], WHITE, 10, max(0.02, seg(u, 0.35, 0.6)), DASH)
        for i, (q, (_, n, y)) in enumerate(zip(p, THREE)):
            pin(a, q, y, 0, 80, 84, (MINT, CORAL, ICE)[i], seg(u, 0.08 * i, 0.08 * i + 0.1), 24)
        number(a, u, 123, "km", 140, 230, WHITE, start=0.35, end=0.5)
        return a
    if j == 3:
        a = blank()
        poly(a, [(90, 220), (470, 270), (470, 900), (90, 850)], HIGH)
        poly(a, [(890, 220), (510, 270), (510, 900), (890, 850)], HIGH)
        poly(a, [(470, 270), (510, 270), (510, 900), (470, 900)], BROWN)
        for i in range(5):
            q = seg(u, 0.06 * i, 0.06 * i + 0.12)
            x = 415 - 66 * i
            line(a, [(x, 330), (x, 330 + 450 * max(q, 0.01))], GREY, 12, halo=False)
        for i, c in enumerate("面倒"):
            ink(a, 760, 420 + 190 * i, c, 170, mix(CORAL, BG, 0.3), seg(u, 0.55, 0.7))
        for i, c in enumerate("柏原"):
            ink(a, 590, 420 + 190 * i, c, 130, BG, seg(u, 0.35, 0.5))
        put(a, 490, 110, "100年ほど前の旅の本", 88, WHITE)
        x = 415 - 66 * (int(u * 15) % 5)
        dot(a, x, 830, 14, CORAL, 0)
        return a
    if j == 4:
        a = blank()
        number(a, u, 80, "", 330, 400, MINT, pre="約", end=0.45)
        put(a, 490, 620, "漢字は同じ、読みは別", 90, WHITE)
        for i in range(80):
            q = seg(u, 0.006 * i, 0.006 * i + 0.06)
            x, y = 75 + 44 * (i % 20), 730 + 74 * (i // 20)
            if q:
                box(a, x - 18, y - 24, x + 18, y + 24, HIGH)
                box(a, x - 18, y + 10, x + 18, y + 18, CORAL if int(u * 40) % 20 == i % 20 else GREEN)
        return a
    a = blank()
    quiz(a, u, ["たかだ", "たかた", "そのほか"], 470, 210, 120, 600)
    put(a, 490, 170, "高田", 260, MINT)
    return a


def two_shiroishi(j, u):
    miyagi, jr, sub = (140.62627, 38.0032), (141.41407, 43.05476), (141.39571, 43.04635)
    if j == 0:
        a = blank()
        sign(a, 255, 420, "白石", "札幌市", color=CORAL)
        sign(a, 725, 420, "白石", "宮城県")
        ask(a, 490, 800, 360, WHITE, 1, u)
        for i in range(2):
            box(a, 55 + 470 * i, 640, 55 + 470 * i + 400 * seg(u, 0.05, 0.6), 654, (CORAL, GREEN)[i])
        return a
    if j == 1:
        cam = drift(fit(137.6, 37.2, 145.6, 44.6, (40, 100, 950, 1010)), u, 0.04)
        a = land(cam, {"宮城県": GREEN})
        p, q = xy(cam, miyagi), xy(cam, jr)
        m = [(p[0] + 190, (p[1] + q[1]) / 2)]
        t = np.linspace(0, 1, 60)[:, None]
        path = (1 - t) ** 2 * p + 2 * t * (1 - t) * np.array(m[0]) + t**2 * q
        line(a, path, WHITE, 9, max(0.02, seg(u, 0.1, 0.7)), DASH)
        for k in range(5):
            f = seg(u, 0.1, 0.85) - 0.07 * k
            if 0.01 < f:
                person(a, *cut(path, 0, f)[-1], 0.62, WHITE)
        pin(a, p, "宮城の白石", -40, 0, 84, WHITE, 1, 22)
        pin(a, q, "札幌", -40, -10, 110, CORAL, 1, 22)
        return a
    if j == 2:
        a = blank()
        number(a, u, 570, "km", 380, 380, CORAL)
        put(a, 90, 160, "およそ", 90, WHITE, 1, "l")
        put(a, 60, 700, "宮城", 110, WHITE, 1, "l")
        put(a, 930, 700, "札幌", 110, WHITE, 1, "r")
        line(a, [(60, 880), (930, 880)], GREY, 12, halo=False)
        dot(a, 70, 880, 24, GREEN)
        dot(a, 920, 880, 24, CORAL)
        train(a, 130 + 710 * u, 876, 0, 0.95, ICE)
        return a
    if j == 3:
        a = blank()
        mountain(a, 250, 640, 640, 330, mix(GREEN, BG, 0.35))
        mountain(a, 760, 640, 560, 260, mix(GREEN, BG, 0.5))
        box(a, 0, 636, 1080, 1080, mix(LAND, BG, 0.4))
        for i in range(5):
            q = seg(u, 0.05 * i, 0.05 * i + 0.14)
            if q:
                house(a, 120 + 175 * i, 760, 0.95 * q, HIGH, BROWN)
        for i in range(8):
            person(a, 90 + 108 * i, 1010 + 7 * math.sin(u * 22 + i), 0.95, (HIGH, ICE)[i % 2])
        t = seg(u, 0.4, 0.6)
        if t:
            box(a, 240, 100, 740, 330, mix(BG, HIGH, t))
            ink(a, 490, 215, "白石村", 150, BG, t)
        return a
    if j == 4:
        a = blank()
        put(a, 60, 120, "札幌市の中に", 104, WHITE, 1, "l")
        sign(a, 255, 420, "白石", "", 380, CORAL)
        sign(a, 725, 420, "白石", "", 380, ICE)
        put(a, 255, 680, "JR", 120, CORAL)
        put(a, 725, 680, "地下鉄", 120, ICE)
        number(a, u, 1.8, "km", 900, 210, WHITE, form=".1f", end=0.45, x=490)
        line(a, [(80, 1025), (900, 1025)], GREY, 8, halo=False)
        dot(a, 80 + 820 * u, 1025, 18, MINT)
        return a
    a = blank()
    for i in range(5):
        house(a, 110 + 190 * i, 960, 1.1, HIGH, (CORAL, GREEN, ICE)[i % 3])
        arrow(a, (110 + 190 * i, 520 + 30 * math.sin(u * 12 + i)), (110 + 190 * i, 730), MINT, 12, seg(u, 0.08 * i, 0.08 * i + 0.2))
    ask(a, 490, 340, 330, WHITE, 1, u)
    put(a, 490, 110, "街の名前は、どこから？", 84, WHITE)
    return a
