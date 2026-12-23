"""いちばん若い 1 キロ四方と、子どものいない 1 キロ四方。根拠は projects/_ideas/youngest-town/research/findings.md。
マスの値は out/data/youngest-town-kushiro.json (2020 年国勢調査 1 km メッシュ)。"""

from kit import *

MESH = "2020年国勢調査 1kmメッシュ"
S_MESH = "年齢と人口　総務省統計局「令和2年国勢調査」地域メッシュ統計（e-Stat）を加工"

WORKS = {
    "youngest-1km": dict(
        probe="F",
        title="日本でいちばん若い1キロ四方に住む人は、平均何歳？",
        sub="日本の1キロ四方 ｜ 2020年の国勢調査",
        head="平均何歳？",
        lines=[
            ("日本でいちばん若い、1キロ四方に住む人は、平均何歳？", "いちばん若い1キロ四方|平均何歳？", f"{MESH} ／ {C_PREF}"),
            ("300人以上の所で、17.8歳。北海道の釧路市です。", "平均17.8歳|北海道の釧路市", f"{MESH} ／ {C_PREF}"),
            ("そこには、釧路高専と、学生の寮があります。", "そこにあるのは|高専と学生の寮", f"{MESH} ／ 施設の名前：{OSM}"),
            ("住んでいる人の88%が、15歳から19歳でした。", "337人のうち88%が|15歳から19歳", MESH),
            ("ななめ隣の1キロ四方は56.1歳。38歳も違います。", "ななめ隣は56.1歳|38歳の差", MESH),
            ("では、住む人がいちばん若い都道府県は、どこでしょうか？", "いちばん若い都道府県|どこ？", f"{MESH} ／ {C_PREF}"),
        ],
        basis=[
            "結果 (最も若い 1 km、人口 300 人以上)",
            "結果 (17.8 歳、337 人)。parquet で読み直し一致",
            "結果 (釧路高専と鶴翔寮のマス)",
            "parquet で計算 (15〜19 歳 297 人 ÷ 337 人 = 88.1%)",
            "結果 (隣は 56.1 歳) と 04_out.txt (17.8 と 56.1、差 38.3)。マスは北西と南東のななめ隣",
            "結果 (都道府県では沖縄が最も若い。概要欄で答える)",
        ],
        note="",
        description=f"""2020年の国勢調査を、日本全国を1キロ四方に区切った「地域メッシュ」で見ました。300人以上が住む所の中で、平均年齢がいちばん低いのは、北海道釧路市の、釧路工業高等専門学校と学生寮のある1キロ四方で、17.8歳です。337人のうち297人が15歳から19歳でした。2番目は京都府舞鶴市、3番目は高知県南国市で、どちらも高専のある所です。

ななめ隣の1キロ四方は平均56.1歳でした。同じ調査から計算すると、都道府県でいちばん若いのは沖縄県です。

出典・素材
{S_MESH}
施設の名前　{S_OSM}
{S_PREF}""",
    ),
    "no-children-1km": dict(
        probe="F",
        title="700人以上が住むのに、なぜ子どもが1人もいない1キロ四方がある？",
        sub="日本の1キロ四方 ｜ 2020年の国勢調査",
        head="なぜ子どもが0人？",
        lines=[
            ("700人以上が住むのに、なぜ、子どもが1人もいない場所がある？", "700人以上が住む|なぜ子どもが0人？", MESH),
            ("北海道のナヨロに、自衛隊の駐屯地が、あるからと考えられます。", "北海道の名寄市|自衛隊の駐屯地", f"{MESH} ／ 施設の名前：{OSM}"),
            ("65歳以上も0人。反対に20代が、63%です。", "65歳以上も0人|20代が63%", MESH),
            ("国勢調査は、ふだん寝起きしている場所で、人を数えます。", "国勢調査は|ふだん住む所で数える", MESH),
            ("北海道の上富良野や、茨城の百里でも、20代が6割を超えます。", "上富良野と百里でも|20代が6割を超える", f"{MESH} ／ 施設の名前：{OSM}"),
            ("あなたの家のまわりには、何歳くらいの人が、多いでしょうか？", "あなたの家のまわり|何歳が多い？", MESH),
        ],
        basis=[
            "結果 (駐屯地のマス)。名寄市 756 人、0〜14 歳 0 人を parquet で確かめた",
            "結果 (名寄の基地のマス) と 03_out.txt (陸上自衛隊名寄駐屯地)",
            "parquet で計算 (65 歳以上 0 人、20〜29 歳 473 人 ÷ 756 人 = 62.6%)",
            "章の案 6 (国勢調査はふだん住む場所で数える)",
            "結果 と parquet (上富良野町 67.0%、小美玉市 百里基地 63.1%)",
            "問いかけ",
        ],
        note="findings.md の朝霞駐屯地 (1,069 人) は使わない。同じマスの東京都の側に子どもが住んでいる。",
        description=f"""2020年の国勢調査を、日本全国を1キロ四方に区切った「地域メッシュ」で見ました。北海道名寄市の、陸上自衛隊名寄駐屯地のある1キロ四方には756人が住み、15歳より下の子どもと、65歳以上の人は0人でした。20代は473人で、63%です。

国勢調査は、ふだん住んでいる場所で人を数えます。駐屯地の中で暮らす隊員が、そこに住む人として数えられていると考えられます。同じような所は、北海道の上富良野町や、茨城県小美玉市の百里基地にもあり、20代はそれぞれ67%と63%でした。動画の建物の絵は模式図です。

出典・素材
{S_MESH}
施設の名前　{S_OSM}
{S_PREF}""",
    ),
}

KUSHIRO, NEXT = (144.25625, 43.020833), (144.26875, 43.0125)
NAYORO = (142.44375, 44.3875)


@lru_cache(1)
def grid():
    return json.loads((HERE / "out/data/youngest-town-kushiro.json").read_text())


def tile(a, cam, p, color, k=0.94):
    """1 km のマスを 1 つ塗る。"""
    w, h = 0.0125 / 2 * k, 1 / 120 / 2 * k
    b = xy(cam, [(p[0] - w, p[1] - h), (p[0] + w, p[1] + h)])
    box(a, b[0][0], b[1][1], b[1][0], b[0][1], color)


def student(a, x, y, s=1.0, color=MINT):
    """帽子をかぶった学生。"""
    person(a, x, y, s, color)
    poly(a, [(x - 36 * s, y - 136 * s), (x, y - 156 * s), (x + 36 * s, y - 136 * s), (x, y - 118 * s)], WHITE)


def youngest_1km(j, u):
    if j == 0:
        cam = drift(JAPAN, u, 0.07)
        a = land(cam)
        for i in range(6):  # 日本のあちこちの升目が光る
            names = ("北海道", "岩手県", "長野県", "兵庫県", "高知県", "熊本県")
            x = xy(cam, centre(names[i]))
            on = int(u * 12) % 6 == i
            box(a, x[0] - 24, x[1] - 24, x[0] + 24, x[1] + 24, MINT if on else GREY)
        put(a, 60, 140, "1キロ四方", 170, WHITE, 1, "l")
        put(a, 60, 340, "平均何歳？", 150, MINT, seg(u, 0.25, 0.4), "l")
        return a
    if j == 1:
        cam = drift(look("北海道", area=(30, 330, 950, 1040)), u, 0.07)
        a = land(cam, {"北海道": GREY})
        city(a, cam, "北海道", "釧路市", GREEN)
        water(a, cam)
        x = xy(cam, KUSHIRO)
        box(a, x[0] - 16, x[1] - 16, x[0] + 16, x[1] + 16, MINT)
        pulse(a, x, u, WHITE)
        put(a, x[0] - 60, x[1] + 110, "釧路", 130, WHITE)
        number(a, u, 17.8, "歳", 180, 290, MINT, ".1f", end=0.4)
        note(a, "300人以上が住む1キロ四方で比べた")
        return a
    if j == 4:
        z = drift(fit(144.195, 42.972, 144.33, 43.055, (20, 60, 960, 1050)), u, 0.06)
        a = land(z)
        for lon, lat, n, _ in grid():
            tile(a, z, (lon, lat), EDGE)
        tile(a, z, KUSHIRO, MINT)
        tile(a, z, NEXT, CORAL, 0.94 * max(seg(u, 0.1, 0.25), 0.02))
        k, n = xy(z, KUSHIRO), xy(z, NEXT)
        put(a, k[0] - 60, k[1] - 130, "17.8歳", 150, MINT, 1, "r")
        put(a, n[0] - 60, n[1] + 140, "56.1歳", 180, CORAL, seg(u, 0.2, 0.35), "l")
        pulse(a, n if u > 0.3 else k, u, WHITE, 66)
        put(a, 490, 960, "38歳の差", 150, WHITE, seg(u, 0.5, 0.62))
        return a
    if j == 5:
        cam = drift(JAPAN, u, 0.07)
        a = land(cam)
        pick = ("北海道", "東京都", "愛知県", "滋賀県", "福岡県", "宮城県", "広島県")
        pref(a, cam, pick[int(u * 14) % 7], MINT)
        water(a, cam)
        put(a, 60, 140, "いちばん若い", 124, WHITE, 1, "l")
        put(a, 60, 300, "都道府県", 150, WHITE, 1, "l")
        ask(a, 780, 850, 330, MINT, 1, u)
        return a
    a = blank()
    if j == 2:
        line(a, [(30, 940), (950, 940)], GREY, 10, halo=False)
        building(a, 260, 936, 380, 340, GREY, HIGH)
        building(a, 740, 936, 340, 440, GREEN, MINT if int(u * 8) % 2 else HIGH)
        put(a, 260, 520, "高専", 150, WHITE)
        put(a, 740, 420, "寮", 170, MINT, seg(u, 0.15, 0.3))
        put(a, 490, 130, "釧路高専", 170, WHITE)
        for i in range(5):
            f = (u * 0.9 + i / 5) % 1
            student(a, 60 + 860 * f, 1035 - 6 * abs(math.sin(u * 30 + i)), 0.8)
    else:
        number(a, u, 88, "%", 170, 220, end=0.42, x=270)
        q = 88 * seg(u, 0.03, 0.42)
        for i in range(50):
            x, y = 96 + 87.5 * (i % 10), 470 + 138 * (i // 10)
            on = 2 * i < q
            person(a, x, y - (7 * abs(math.sin(u * 20 + i)) if on else 0), 0.78, MINT if on else LAND)
        put(a, 935, 200, "15〜19歳", 88, WHITE, seg(u, 0.2, 0.35), "r")
    return a


AGES = (("0", 0), ("15", 105), ("20", 473), ("30", 136), ("40", 42), ("65", 0))


def gate(a, x, y, s=1.0):
    """駐屯地の門と建物。"""
    for i in range(3):
        building(a, x + (-260 + 260 * i) * s, y, 220 * s, (240 + 40 * (i % 2)) * s, GREEN, HIGH)
    for d in (-1, 1):
        box(a, x + (d * 110 - 24) * s, y - 150 * s, x + (d * 110 + 24) * s, y + 40 * s, HIGH)
    box(a, x - 420 * s, y - 40 * s, x - 134 * s, y + 40 * s, GREY)
    box(a, x + 134 * s, y - 40 * s, x + 420 * s, y + 40 * s, GREY)


def no_children_1km(j, u):
    a = blank()
    if j == 0:
        p = [(140, 700), (490, 520), (840, 700), (490, 900)]  # ななめから見た 1 キロ四方
        poly(a, p, GREEN)
        line(a, p + [p[0]], WHITE, 9)
        for i in range(36):
            q = seg(u, 0.008 * i, 0.008 * i + 0.05)
            r_, c = divmod(i, 6)
            x, y = 490 + (c - r_) * 54, 582 + (c + r_) * 28
            if q > 0:
                person(a, x, y + 20 - 5 * abs(math.sin(u * 18 + i)), 0.46 * q, WHITE)
        put(a, 490, 120, "756人が住む", 150, WHITE)
        put(a, 490, 330, "子ども 0人", 160, CORAL, seg(u, 0.35, 0.5))
        put(a, 490, 985, "1キロ四方", 92, GREY)
        return a
    if j == 1:
        cam = drift(look("北海道", area=(30, 60, 800, 660)), u, 0.05)
        a = land(cam, {"北海道": GREY})
        city(a, cam, "北海道", "名寄市", MINT)
        water(a, cam)
        box(a, 0, 690, 1080, 1080, BG)
        x = xy(cam, NAYORO)
        pulse(a, x, u, WHITE)
        put(a, x[0] + 70, x[1] - 60, "名寄", 130, WHITE, 1, "l")
        line(a, [(0, 1000), (1080, 1000)], GREY, 10, halo=False)
        q = seg(u, 0.1, 0.35)
        gate(a, 490, 960 + 330 * (1 - q), 0.95)
        for i in range(4):
            person(a, -160 + 1000 * u + 70 * i, 1062 - 6 * abs(math.sin(u * 40 + i)), 0.6, MINT)
        return a
    if j == 2:
        put(a, 60, 120, "20代が63%", 170, MINT, seg(u, 0.35, 0.5), "l")
        for i, (n, v) in enumerate(AGES):
            x = 110 + 152 * i
            h = 560 * v / 473 * seg(u, 0.04 * i, 0.04 * i + 0.28)
            c = CORAL if v == 0 else MINT if n == "20" else GREY
            box(a, x - 58, 880 - max(h, 6), x + 58, 880, c)
            if v == 0:
                put(a, x, 790 + 6 * math.sin(u * 20), "0", 150, CORAL)
            put(a, x, 945, n, 84, WHITE)
        line(a, [(30, 884), (950, 884)], GREY, 7, halo=False)
        note(a, "下の数字：その歳から上", 940, 1020, "r")
        return a
    if j == 3:
        line(a, [(30, 960), (950, 960)], GREY, 10, halo=False)
        put(a, 490, 120, "ふだん住む所", 150, WHITE)
        building(a, 260, 956, 380, 560, GREEN, HIGH)
        box(a, 60, 330, 460, 400, BG)
        put(a, 260, 340, "寝起き", 124, MINT)
        house(a, 770, 956, 2.0, HIGH, GREY)
        put(a, 770, 600, "実家など", 104, GREY)
        n = 0
        for i in range(6):
            q = seg(u, 0.05 + 0.07 * i, 0.12 + 0.07 * i)
            n += q > 0.9
            person(a, 120 + 56 * i, 950, 0.75, MINT if q > 0.9 else GREY)
        put(a, 640, 420, f"{n}人", 170, MINT)
        f = (u * 1.4) % 1
        ring(a, 260, 880, 60 + 170 * f, mix(MINT, BG, f), 7)
        return a
    if j == 4:
        put(a, 490, 110, "20代の割合", 130, WHITE)
        rows = (("上富良野", 67), ("百里", 63))
        for i, (n, v) in enumerate(rows):
            y = 330 + 360 * i
            q = seg(u, 0.05 + 0.2 * i, 0.28 + 0.2 * i)
            put(a, 60, y - 20, n, 124, WHITE, 1, "l")
            put(a, 930, y - 20, f"{v * max(q, 0.02):.0f}%", 130, MINT, 1, "r")
            for k in range(10):
                on = k < v / 10 * q
                person(a, 105 + 86 * k, y + 235 - (6 * abs(math.sin(u * 20 + k)) if on else 0), 0.95, MINT if on else LAND)
        return a
    line(a, [(30, 940), (950, 940)], GREY, 10, halo=False)
    for i in range(5):
        house(a, 130 + 180 * i, 936, 1.15, HIGH, MINT if int(u * 10) % 5 == i else GREY)
    for i, s in enumerate((0.5, 0.75, 0.95, 1.0, 0.85)):
        person(a, 130 + 180 * i, 1040 - 8 * abs(math.sin(u * 20 + i)), 0.72 * s, WHITE)
    put(a, 490, 130, "何歳が多い？", 150, WHITE)
    put(a, 490, 460, f"{5 + int(u * 9.9) * 10 % 90}歳？", 260, GREY)
    return a
