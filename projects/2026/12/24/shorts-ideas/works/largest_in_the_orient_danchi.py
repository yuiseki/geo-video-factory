"""「東洋一」と呼ばれた団地。根拠は projects/_ideas/largest-in-the-orient-danchi/research/findings.md。"""

from kit import *

C_MAP = "県の形：国勢調査の境界データ"
C_12 = "当時の雑誌、国会会議録、自治体の資料から数えた"
C_ITA = "板橋区公文書館"
S_UR = "戸数　UR都市機構「UR団地100」https://www.ur-net.go.jp/rd_portal/pnf/danchi100/"
S_ITA = "高島平団地　板橋区公文書館 https://www.city.itabashi.tokyo.jp/kusei/shiryo/koubunsho/ichiran/1009240.html"
S_HK = "香港の彩虹邨　香港政府 https://www.info.gov.hk/gia/general/202205/25/P2022052500331.htm"
S_KOKKAI = "国会会議録検索システム（国立国会図書館）https://kokkai.ndl.go.jp/"

# 場所 (おおよそ)。findings.md の2節と trial/sites.py
SITES = {
    "香里": (135.6555, 34.7905), "ひばりが丘": (139.5385, 35.7465), "常盤平": (139.9555, 35.7993), "ふじみ野": (139.513, 35.8755),
    "赤羽": (139.7125, 35.7815), "草加松原": (139.7955, 35.8438), "武里": (139.77, 35.942), "花見川": (140.095, 35.6883),
    "高島平": (139.659, 35.7885), "みさと": (139.8598, 35.8571), "辰巳台": (140.152, 35.517), "習志野台": (140.0493, 35.7222),
}  # fmt: skip
TOKYO = (139.767, 35.681)

WORKS = {
    "called-toyo-ichi": dict(
        title="「東洋一」と呼ばれた団地は、日本にいくつある？",
        sub="昭和の団地 ｜ 当時の記録を集める",
        head="東洋一は、いくつ？",
        lines=[
            ("とうよういちと、呼ばれた団地は、日本に、いくつあるのでしょうか？", "東洋一の団地|日本にいくつ？", "模式図"),
            ("見つかっただけで、12か所。当時の雑誌や国会の記録で数えました。", "見つかっただけで|12か所", C_12),
            ("そのうち11か所は、東京駅から40キロの中に、集まっています。", "11か所は|東京から40km以内", C_12 + " ／ " + C_MAP),
            ("残りの1か所は、大阪の、こうり団地。火薬工場の跡です。", "残りの1か所は|大阪の香里団地", "枚方市 ／ " + C_MAP),
            ("香港には、もっと大きい、7435戸の団地がありました。", "香港の団地は|もっと大きかった", "香港政府 ／ 草加市"),
            ("では、日本でいちばん大きい団地は、どこにあるでしょうか？", "日本一の団地は|どこにある？", "模式図"),
        ],
        basis=["前提", "1節 少なくとも12か所", "1節 11か所が東京駅から40kmの中", "2節の1、6節 香里", "7節 彩虹邨7,435戸、4節 草加松原5,926戸", "(次の作品 takashimadaira で答える)"],
        note="香里は「こうり」と読む。台詞の読みを確かめた",
        description=f"""完成したころに「東洋一」「東洋最大」と書かれたり、あとの公的な資料でそう呼ばれたりした団地を数えました。見つかったのは12か所です。埼玉県に4、千葉県に4、東京都に3、大阪府に1か所あります。調べた資料は公団の団地に寄っているので、ほかにもあるかもしれません。

となり合う2つの団地が1つの名で呼ばれた所は、1か所と数えました。工事を始めた時だけ呼ばれた2か所も入っています。香港の彩虹邨は7,435戸で、1964年に全部ができました。同じころの日本一、草加松原団地は5,926戸です。戸数だけの比べ方で、部屋の広さは比べていません。

出典・素材
呼び名　{S_KOKKAI}、国立国会図書館デジタルコレクション、草加市、枚方市など
{S_HK}
{S_UR}
{S_PREF}""",
    ),
    "takashimadaira": dict(
        title="東京の高島平団地は、なぜ日本一の大きさになった？",
        sub="東京都板橋区 ｜ 1万170戸",
        head="なぜ日本一に？",
        lines=[
            ("東京の高島平団地は、なぜ、日本一の大きさになったのでしょうか？", "高島平団地は|なぜ日本一に？", OSM),
            ("計画の途中で、5階建てを、14階建てに変えたからです。", "5階建てから|14階建てへ", C_ITA + " ／ 模式図"),
            ("はじめの計画は、4890戸。日本一には、足りません。", "はじめは4890戸|日本一ではない", C_ITA + " ／ UR都市機構"),
            ("それが3年足らずで、1万170戸の計画に、ふくらみました。", "3年足らずで|1万170戸に", C_ITA),
            ("建つ前は、広い田んぼ。1坪2万1千円で、買い取りました。", "建つ前は田んぼ|1坪2万1千円", C_ITA + " ／ 模式図"),
            ("あなたの街でいちばん大きい団地は、何階建てでしょうか？", "あなたの街の団地|何階建て？", "模式図"),
        ],
        basis=["4節 高島平10,170戸", "5節 5階建て中心から14階建て中心へ", "5節 はじめの計画 4,890戸、草加松原5,926戸より少ない", "5節 1966年12月から1969年7月", "6節 1963年12月に36万坪を1坪2万1千円", "(問いだけ)"],
        note="日本一は戸数で比べた時",
        description=f"""東京都板橋区の高島平団地は、1972年に入居が始まりました。戸数は10,170戸で、日本の団地でいちばん多い数です。1966年12月に認められた計画は、5階建てを中心にした4,890戸でした。1969年7月に、14階建てを中心にした10,170戸に変わっています。

はじめの計画のままなら、草加松原団地（5,926戸）、武里団地（6,119戸）、花見川団地（7,081戸）より少ない戸数です。土地は1963年に、日本住宅公団が水田を買い取りました。戸建てや道まで含めて造った街（ニュータウン）は、団地の順位に入れていません。

出典・素材
最初の地図　{S_OSM}
{S_ITA}
{S_UR}""",
    ),
    "number-one-race": dict(
        title="昭和の「日本一大きい団地」は、10年で何回入れかわった？",
        sub="昭和の団地 ｜ 1962〜72年",
        head="何回入れかわった？",
        lines=[
            ("昭和の日本一大きい団地は、10年で、何回、入れかわった？", "日本一の団地|10年で何回交代？", "模式図"),
            ("3回です。埼玉の草加松原から、東京の高島平へ移りました。", "日本一の交代は|3回", "UR都市機構の戸数を比べた"),
            ("埼玉県の武里団地は、193戸の差で、日本一になりました。", "武里団地は|193戸の差", "風土記埼玉 ／ 草加市"),
            ("前の日本一と武里団地は、同じ東武線で、11キロの近さです。", "2つの日本一は|11キロの近さ", C_MAP + " ／ 線は駅を結ぶ目安"),
            ("最後の高島平団地は、その前の日本一より、3千戸も多い。", "高島平団地は|3千戸も多い", "UR都市機構 ／ 板橋区公文書館"),
            ("あなたが子どものころ、いちばん近くにあった団地は、どこでしょうか？", "子どものころの|近くの団地は？", "模式図"),
        ],
        basis=["4節 本当の一番の移り変わり", "4節 草加松原1962、武里1966、花見川1968、高島平1972", "4節 差は193戸", "4節 約11km、同じ東武伊勢崎線の沿線", "3節 10,170 - 7,081 = 3,089戸", "(問いだけ)"],
        note="1962年より前は、香里、常盤平、高根台が数え方で入れかわるので、草加松原から数えた",
        description=f"""1962年に入居が始まった草加松原団地（埼玉県草加市、5,926戸）から、武里団地（埼玉県春日部市、1966年、6,119戸）、花見川団地（千葉市、1968年、7,081戸）、高島平団地（東京都板橋区、1972年、10,170戸）へ、日本一は3回入れかわりました。

順番は、入居が始まった年で比べています。1962年より前は、香里、常盤平、高根台の3つの団地がほぼ同じ大きさで、数え方によって順位が変わるため、入れていません。URの資料は2016年に、高島平団地を「現在も最大戸数を誇る」と書いています。

出典・素材
{S_UR}
武里団地の戸数　「風土記埼玉」（1977年）
{S_ITA}
{S_PREF}""",
    ),
}


def slab(a, x, y, w, floors, color=GREY, lit=HIGH, u=0.0, fh=30):
    """横に長い団地の棟。floors は階の数。"""
    h = fh * floors
    box(a, x - w / 2, y - h, x + w / 2, y, color)
    n = max(2, int(w // 40))
    for f in range(int(floors)):
        for i in range(n):
            q = x - w / 2 + w * (i + 0.5) / n
            on = (i * 7 + f * 3 + int(u * 9)) % 5
            box(a, q - w / n * 0.28, y - fh * f - fh * 0.75, q + w / n * 0.28, y - fh * f - fh * 0.25, lit if on else mix(color, BG, 0.5))


def crown(a, x, y, s=1.0, color=HIGH):
    poly(a, [(x - 60 * s, y), (x - 70 * s, y - 70 * s), (x - 30 * s, y - 35 * s), (x, y - 88 * s), (x + 30 * s, y - 35 * s), (x + 70 * s, y - 70 * s), (x + 60 * s, y)], color)


def called_toyo_ichi(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 920, 1080, 1080, LAND)
        for i in range(4):
            slab(a, 130 + 240 * i, 920, 200, 5, GREY, HIGH, u + i * 0.2, 48)
            crown(a, 130 + 240 * i, 665 - 10 * abs(math.sin(u * 13 + i)), 0.8, HIGH)
        put(a, 490, 140, "東洋一の団地", 145, WHITE)
        put(a, 490, 400, "いくつ？", 220, MINT, seg(u, 0.1, 0.25))
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.05, 0.48)
        put(a, 250, 165, f"{12 * q:.0f}", 270, MINT)
        put(a, 420, 200, "か所", 130, WHITE, 1, "l")
        for i, n in enumerate(SITES):
            k = seg(12 * q, i, i + 1)
            x, y = 165 + 325 * (i % 3), 420 + 190 * (i // 3)
            if k > 0:
                slab(a, x, y, 250, 3, GREY, MINT if int(u * 14) % 12 == i else HIGH, u, 24 * k)
                put(a, x, y + 52, n, 60, WHITE, k)
        return a
    if j == 2:
        cam = drift(fit(139.25, 35.32, 140.3, 36.05, (0, 0, 980, 1050)), u, 0.05)
        a = land(cam)
        c = xy(cam, TOKYO)
        r1 = np.hypot(*(xy(cam, (TOKYO[0], TOKYO[1] + 40 / 111)) - c))
        ring(a, *c, max(12, r1 * seg(u, 0.02, 0.35)), CORAL, 9)
        put(a, 60, 105, "東京駅から40km", 112, WHITE, 1, "l")
        for i, (n, p) in enumerate(list(SITES.items())[1:]):
            k = seg(u, 0.2 + 0.025 * i, 0.26 + 0.025 * i)
            x, y = xy(cam, p)
            if k > 0:
                slab(a, x, y + 18, 66, 2, HIGH, "#2f8f78", u, 20 * k)
                if int(u * 24) % 11 == i:
                    ring(a, x, y, 50, WHITE, 6)
        dot(a, *c, 18, CORAL)
        put(a, c[0], c[1] + 70, "東京駅", 84, CORAL)
        put(a, 930, 940, "11か所", 180, MINT, seg(u, 0.4, 0.5), "r")
        return a
    if j == 3:
        cam = drift(look("大阪府", area=(330, 60, 940, 1020)), u, 0.05)
        a = land(cam)
        city(a, cam, "大阪府", "枚方市", MINT)
        x, y = xy(cam, SITES["香里"])
        pulse(a, (x, y), u, WHITE, 70)
        put(a, 60, 110, "香里団地", 140, WHITE, 1, "l")
        q = seg(u, 0.45, 0.6)
        if q < 0.5:
            box(a, 70, 820, 420, 960, BROWN)
            for i in range(3):
                box(a, 105 + 110 * i, 640, 150 + 110 * i, 820, BROWN)
                f = (u * 2 + i / 3) % 1
                dot(a, 128 + 110 * i + 30 * f, 620 - 110 * f, 18 + 22 * f, mix(GREY, WHITE, 0.6 * (1 - f)), 0)
            put(a, 60, 1005, "火薬の工場", 92, WHITE, 1, "l")
        else:
            for i in range(2):
                slab(a, 150 + 205 * i, 930, 185, 5, GREY, HIGH, u, 44)
            put(a, 60, 1005, "いまは団地", 92, MINT, 1, "l")
        return a
    if j == 4:
        a = blank()
        put(a, 60, 110, "1964年の団地", 116, WHITE, 1, "l")
        for x, n, name, c, t in ((250, 5926, "日本一", HIGH, 0.0), (720, 7435, "香港", CORAL, 0.2)):
            q = seg(u, t, t + 0.28)
            slab(a, x, 900, 350, 14 * n / 7435, GREY, c, u, 38 * q)
            put(a, x, 965, name, 104, WHITE)
            put(a, x, 890 - 38 * 14 * n / 7435 * q - 75, f"{n * q:,.0f}", 130, c)
        return a
    a = blank()
    box(a, 0, 920, 1080, 1080, LAND)
    slab(a, 490, 920, 860, 11, GREY, HIGH, u, 46)
    ask(a, 490, 680, 440, WHITE, 1, u)
    put(a, 490, 165, "日本一はどこ？", 128, WHITE)
    crown(a, 490, 405 - 12 * abs(math.sin(u * 12)), 1.4, MINT)
    return a


@lru_cache(1)
def opening():
    """最初の場面の地図。openings_data.py が作る。"""
    return json.loads((HERE / "out/data/opening-takashima.json").read_text())


def takashimadaira(j, u):
    if j == 0:
        cam = drift(fit(139.6533, 35.7815, 139.6668, 35.7905, (10, 330, 970, 1000)), u, 0.05)
        a = blank()
        d = opening()
        rings_on(a, cam, [np.array(g) for g in d["other"]], LAND, 1)
        for g in d["road"]:
            line(a, xy(cam, np.array(g)), GREY, 6, halo=False)
        n = len(d["danchi"])
        for i, g in enumerate(sorted(d["danchi"], key=lambda g: g[0][0])):
            rings_on(a, cam, [np.array(g)], mix(MINT, WHITE, 0.8 * (abs(i / n - (u * 1.5) % 1.1) < 0.05)), 1, BG, 2)
        put(a, 60, 120, "高島平団地", 150, WHITE, 1, "l")
        put(a, 60, 270, "なぜ日本一？", 110, MINT, 1, "l")
        note(a, "緑は高島平2・3丁目の大きな建物", 940, 1035, "r")
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.2, 0.48)
        n = 5 + 9 * q
        box(a, 0, 960, 1080, 1080, LAND)
        slab(a, 620, 960, 560, n, GREY, HIGH, u, 48)
        line(a, [(280, 960), (280, 960 - 48 * n)], MINT, 14)
        put(a, 140, 700, f"{n:.0f}", 190, MINT)
        put(a, 140, 860, "階建て", 80, WHITE)
        put(a, 490, 125, "計画を変えた", 140, WHITE)
        note(a)
        return a
    if j in (2, 3):
        a = blank()
        rows = [("草加松原", 5926), ("武里", 6119), ("花見川", 7081)]
        q = seg(u, 0.05, 0.45)
        v = 4890 * q if j == 2 else 4890 + 5280 * q
        put(a, 60, 110, "高島平", 104, MINT if j == 3 else CORAL, 1, "l")
        put(a, 930, 105, f"{v:,.0f}", 150, MINT if j == 3 else CORAL, 1, "r")
        k = 870 / 10170
        box(a, 60, 205, 60 + max(v * k, 4), 325, MINT if j == 3 else CORAL)
        for i, (n, w) in enumerate(rows):
            y = 420 + 210 * i
            put(a, 60, y, n, 84, WHITE, 1, "l")
            put(a, 930, y, f"{w:,}", 92, GREY, 1, "r")
            box(a, 60, y + 55, 60 + w * k * (seg(u, 0.1 * i, 0.1 * i + 0.2) if j == 2 else 1), y + 125, GREY)
        x = 60 + v * k
        if q == 1:
            line(a, [(x, 205), (x, 205 + 760 * seg(u, 0.5, 0.75))], WHITE, 7)
            dot(a, x, 205 + 760 * (0.5 + 0.5 * math.sin(u * 20)) * seg(u, 0.5, 0.75), 16, WHITE)
        return a
    if j == 4:
        a = blank()
        box(a, 0, 0, 1080, 1080, mix(BG, ICE, 0.35))
        box(a, 0, 430, 1080, 1080, mix(BG, GREEN, 0.7))
        for r_ in range(5):
            for c in range(5):
                x0, y0 = 14 + 194 * c, 445 + 122 * r_
                box(a, x0, y0, x0 + 182, y0 + 108, mix(WATER, GREEN, 0.4))
                for k in range(5):
                    x = x0 + 22 + 34 * k
                    line(a, [(x, y0 + 96), (x + 8 * math.sin(u * 16 + k + c), y0 + 44)], MINT, 7, halo=False)
        put(a, 490, 110, "建つ前は田んぼ", 124, WHITE)
        put(a, 490, 290, "1坪", 120, WHITE, seg(u, 0.25, 0.35))
        q = seg(u, 0.3, 0.5)
        put(a, 490, 650, f"{21000 * q:,.0f}円", 190, WHITE, 1 if q > 0 else 0)
        return a
    a = blank()
    box(a, 0, 960, 1080, 1080, LAND)
    n = 8.5 + 5 * math.sin(u * 9)
    slab(a, 680, 960, 480, round(n), GREY, HIGH, u, 48)
    line(a, [(400, 960), (400, 960 - 48 * n)], MINT, 14)
    put(a, 200, 660, "何階？", 116, MINT)
    ask(a, 200, 400, 300, WHITE, 1, u)
    put(a, 490, 110, "あなたの街の団地", 112, WHITE)
    return a


RACE = [("草加松原", 1962, 5926), ("武里", 1966, 6119), ("花見川", 1968, 7081), ("高島平", 1972, 10170)]


def number_one_race(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 930, 1080, 1080, LAND)
        for i in range(4):
            slab(a, 130 + 240 * i, 930, 205, (5, 6, 7, 10)[i], GREY, HIGH, u + i * 0.2, 42)
        k = (u * 3) % 4 if u < 1 else 3
        i = int(k)
        f = seg(k - i, 0.5, 1)
        x = 130 + 240 * min(i + f, 3)
        h = 42 * ((5, 6, 7, 10)[i] * (1 - f) + (5, 6, 7, 10)[min(i + 1, 3)] * f)
        crown(a, x, 915 - h - 60 * math.sin(math.pi * f), 1.15, MINT)
        put(a, 490, 120, "日本一が入れかわる", 98, WHITE)
        put(a, 380, 320, "何回？", 210, WHITE, seg(u, 0.05, 0.2))
        return a
    if j == 1:
        a = blank()
        put(a, 60, 135, "3回", 230, MINT, 1, "l")
        put(a, 930, 150, "日本一の交代", 72, WHITE, 1, "r")
        for i, (n, y0, w) in enumerate(RACE):
            q = seg(u, 0.05 + 0.1 * i, 0.15 + 0.1 * i)
            y = 335 + 190 * i
            if q > 0:
                put(a, 60, y, f"{y0}年", 72, GREY, q, "l")
                put(a, 930, y, n, 96, WHITE, q, "r")
                box(a, 60, y + 58, 60 + 870 * w / 10170 * q, y + 112, MINT if i == 3 else HIGH)
        k = min(int(u * 7), 3)
        if u > 0.45:
            k = int(u * 12) % 4
            ring(a, 905, 420 + 190 * k, 20, WHITE, 6)
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.02, 0.4)
        for i, (n, w, c) in enumerate((("草加松原", 5926, HIGH), ("武里", 6119, MINT))):
            y = 190 + 310 * i
            put(a, 60, y, n, 110, WHITE, 1, "l")
            put(a, 930, y, f"{w * q:,.0f}", 130, c, 1, "r")
            box(a, 60, y + 75, 60 + 870 * w / 6300 * q, y + 170, c)
        x0, x1 = 60 + 870 * 5926 / 6300, 60 + 870 * 6119 / 6300
        k = seg(u, 0.42, 0.5)
        if k > 0:
            line(a, [(x0, 360), (x0, 690)], WHITE, 6)
            line(a, [(x1, 575), (x1, 690)], WHITE, 6)
            box(a, x0, 575, x1, 670, CORAL if int(u * 14) % 2 else WHITE)
            put(a, 930, 850, "差は193戸", 180, CORAL, k, "r")
        return a
    if j == 3:
        cam = drift(fit(139.60, 35.76, 139.96, 36.02, (0, 0, 980, 1050)), u, 0.05)
        a = land(cam)
        city(a, cam, "埼玉県", "草加市", mix(LAND, WHITE, 0.2), 1, EDGE)
        city(a, cam, "埼玉県", "春日部市", mix(LAND, WHITE, 0.2), 1, EDGE)
        p = xy(cam, np.array([(139.80, 35.77), (139.8035, 35.829), (139.7995, 35.8437), (139.7905, 35.89), (139.776, 35.93), (139.7733, 35.943), (139.752, 35.98), (139.735, 36.02)]))
        line(a, p, GREY, 14)
        run(a, p, 0.1 + 0.75 * u, WHITE, 0.12, 14)
        s, t = xy(cam, SITES["草加松原"]), xy(cam, SITES["武里"])
        for q, n, c in ((s, "草加松原", HIGH), (t, "武里", MINT)):
            slab(a, q[0], q[1] + 25, 120, 3, c, "#2f8f78", u, 24)
            put(a, q[0] - 95, q[1], n, 96, WHITE, 1, "r")
        k = seg(u, 0.1, 0.45)
        arrow(a, s + [85, -20], s + [85, -20] + (t - s + [0, 40]) * 1.0, CORAL, 16, k)
        put(a, 930, (s[1] + t[1]) / 2 - 10, f"{11 * k:.0f}km", 180, CORAL, 1, "r")
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.05, 0.45)
        box(a, 0, 900, 1080, 1080, LAND)
        for x, w, n, c, k in ((250, 7081, "花見川", HIGH, 1), (720, 10170, "高島平", MINT, q)):
            slab(a, x, 900, 340, 14 * w / 10170, GREY, c, u, 42 * k)
            put(a, x, 970, n, 104, WHITE)
        put(a, 250, 415, "7,081", 116, HIGH)
        put(a, 720, max(245, 830 - 588 * q), f"{10170 * q:,.0f}", 150, MINT)
        put(a, 60, 100, "3千戸の差", 140, CORAL, seg(u, 0.48, 0.58), "l")
        if u > 0.48:
            y = 900 - 588 * 7081 / 10170
            line(a, [(420, y), (420 + 480 * seg(u, 0.5, 0.8), y)], CORAL, 9)
        return a
    a = blank()
    box(a, 0, 0, 1080, 1080, mix(BG, ICE, 0.3))
    box(a, 0, 850, 1080, 1080, mix(BG, GREEN, 0.7))
    for i in range(3):
        slab(a, 170 + 320 * i, 850, 290, 5, GREY, HIGH, u + 0.2 * i, 62)
    for i in range(3):
        y = 1010 - 26 * abs(math.sin(u * 16 + i * 1.3))
        person(a, 170 + 210 * i, y, 1.0, (MINT, CORAL, WHITE)[i])
    dot(a, 830, 990 - 90 * abs(math.sin(u * 14)), 30, CORAL)
    put(a, 490, 130, "子どものころの団地", 98, WHITE)
    ask(a, 490, 380, 280, WHITE, 1, u)
    return a
