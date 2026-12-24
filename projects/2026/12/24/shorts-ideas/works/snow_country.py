"""雪国。根拠は projects/_ideas/snow-country/research/findings.md。範囲の形は out/data/snow-country.json。"""

from kit import *

C_JMA = "降る雪の深さの合計：気象庁の平年値（1991〜2020年）"
S_JMA = "雪　気象庁「過去の気象データ」平年値（1991〜2020年） https://www.data.jma.go.jp/stats/etrn/"
C_AREA = "豪雪地帯：国土数値情報（国土交通省）を加工"
S_AREA = "豪雪地帯の範囲　国土交通省「国土数値情報（豪雪地帯データ）」2016年度版を加工 https://nlftp.mlit.go.jp/ksj/"

WORKS = {
    "sapporo-snow": dict(
        title="札幌に1年に降る雪は、合わせて何メートル？",
        sub="北海道札幌市 ｜ 197万人の雪の街",
        head="足すと何メートル？",
        lines=[
            ("札幌に1年に降る雪を、全部足すと、何メートルになるのでしょう？", "札幌に降る雪を|全部足すと何m？", C_JMA),
            ("4メートル79センチです。毎日の、新しい雪を足した高さです。", "4m79cm|毎日の新しい雪の合計", C_JMA),
            ("東京は、1年に8センチ。札幌の雪は、およそ60倍です。", "東京は8cm|札幌は約60倍", C_JMA),
            ("もっと降る街もあります。青森市は、5メートル67センチです。", "青森市はもっと多い|5m67cm", C_JMA),
            ("カナダの大都市モントリオールは、2メートル10センチで、半分以下です。", "モントリオールは|札幌の半分以下", "札幌：気象庁 ／ モントリオール：カナダ環境省"),
            ("では札幌で、雪がいちばん深く積もる日は、何センチになるでしょう？", "一番深い日の雪は|何cm？", C_JMA),
        ],
        basis=["結果 (世界の雪の多い都市の比べ)", "結果 (札幌479cm。別の役が読んだ値とも一致)", "結果 (東京8cm。479÷8は約60)", "結果 (青森567cm)", "結果 (モントリオール210cm、1981〜2010年)", "highest-towns の雑学の候補 (札幌の最深積雪の平年値97cm)"],
        note="最後の問いの答えは97センチ。ロシア、北欧、中国東北部の街とは比べていないので、世界一とは言わない。",
        description=f"""気象庁の平年値で、札幌に1年に降る雪の深さの合計は479センチです。毎日の新しい積雪を足した高さで、地面に積もっている雪の深さではありません。同じ平年値で、青森は567センチ、東京は8センチです。モントリオールの210センチは、カナダの1981〜2010年の平年値で、日本の数字とは期間も測り方も少し違います。家や人の絵は模式図です。

出典・素材
{S_JMA}
モントリオール　カナダ環境・気候変動省 Canadian Climate Normals 1981-2010 https://climate.weather.gc.ca/climate_normals/
{S_PREF}""",
    ),
    "shizuoka-snow": dict(
        title="暖かい静岡県に、なぜ雪の多い「豪雪地帯」がある？",
        sub="静岡県 ｜ 国が決めた豪雪地帯",
        head="静岡に豪雪地帯？",
        lines=[
            ("暖かい静岡県に、なぜ、国が決めた豪雪地帯があるのでしょう？", "暖かい静岡県に|なぜ豪雪地帯？", SKETCH),
            ("静岡県の北の端が、とても高い、南アルプスだからかもしれません。", "北の端は|南アルプスの高い山", f"山の形は模式図 ／ {C_GSI}"),
            ("場所は、静岡市の旧井川村と、浜松市の旧みさくぼちょうです。", "旧井川村と|旧水窪町の2か所", C_AREA),
            ("旧井川村の土地の半分は、標高1700メートルより、高い所です。", "旧井川村の半分は|標高1700mより上", C_GSI),
            ("豪雪地帯は、全国で合わせると、日本の土地の、およそ半分です。", "豪雪地帯は|日本の土地の約半分", C_AREA),
            ("では、豪雪地帯に住む人は、日本の、何人に1人でしょうか？", "豪雪地帯に住む人|何人に1人？", "2020年の国勢調査"),
        ],
        basis=["結果 (意外な場所)", "推測 (範囲の標高の最高は約3,170m。理由を書いた資料は未確認)", "結果 (旧井川村と旧水窪町)", "この作品で計測 (範囲の形とz12の標高タイルで、真ん中の値が1,719m、1,700mより上が51.1％)", "結果 (50.7％。国土交通省の50.8％と一致)", "結果 (14.3％、7人に1人)"],
        note="最後の問いの答えは7人に1人。旧井川村の標高の真ん中の値は、この作品のために地理院の標高タイルで測った。",
        description=f"""国が法律で決めた「豪雪地帯」は、静岡県にも2か所あります。静岡市葵区の旧井川村と、浜松市天竜区の旧水窪町（みさくぼちょう）です。2か所に住む人は、2020年で合わせて約2100人でした。どちらも南アルプスとそのまわりの山の中です。指定された理由を書いた資料は確かめていないので、高い山だからというのは推測です。旧井川村の範囲を国土地理院の標高で測ると、真ん中の値は約1720メートルでした。全国では、豪雪地帯は国土の50.7％を占めます。

出典・素材
{S_AREA}
標高　国土地理院の標高タイルを加工 https://maps.gsi.go.jp/development/ichiran.html
人口　総務省統計局「令和2年国勢調査」 https://www.e-stat.go.jp/
{S_PREF}""",
    ),
}


@lru_cache(1)
def snow():
    d = json.loads((HERE / "out/data/snow-country.json").read_text())
    return {k: [np.array(g) for g in v] for k, v in d.items()}


def flakes(a, u, n=46, seed=2, top=0, bottom=1080, x0=0, x1=1080, color=WHITE):
    """降る雪。"""
    g = np.random.default_rng(seed)
    x, y, r, v = g.uniform(x0, x1, n), g.uniform(0, 1, n), g.uniform(5, 11, n), g.integers(1, 3, n)
    for i in range(n):
        yy = top + (bottom - top) * ((y[i] + v[i] * u * 0.8) % 1)
        dot(a, x[i] + 20 * math.sin(6 * u + i), yy, r[i], color, 0)


def pile(a, x0, x1, y, h, color=None):
    """積もった雪。h は画素。"""
    if h >= 2:
        box(a, x0, y - h, x1, y, color or mix(WHITE, BG, 0.25))


def flats(a, x, y, floors, s=120, w=230):
    """階の分かる建物。1 階は 3m = s 画素。"""
    box(a, x - w / 2, y - floors * s, x + w / 2, y, GREY)
    for f in range(floors):
        for k in (-1, 1):
            box(a, x + k * w / 4 - 32, y - f * s - s * 0.78, x + k * w / 4 + 32, y - f * s - s * 0.28, BG)
        line(a, [(x - w / 2, y - f * s), (x + w / 2, y - f * s)], BG, 5, halo=False)


def sapporo_snow(j, u):
    a = blank()
    if j == 0:
        cam = drift(look("北海道", area=(60, 250, 960, 1040)), u, 0.08)
        a = land(cam, {"北海道": mix(WHITE, BG, 0.3)})
        p = xy(cam, (141.35, 43.06))
        pulse(a, p, u, CORAL, 55)
        dot(a, *p, 20, CORAL)
        flakes(a, u, 60)
        put(a, p[0] + 60, p[1] - 90, "札幌", 170, WHITE, 1, "l")
        put(a, 60, 130, "全部足すと", 130, WHITE, 1, "l")
        ask(a, 880, 300, 230, WHITE, seg(u, 0.2, 0.35), u)
        return a
    if j == 1:
        s, y0 = 125, 1000  # 1m = 125 画素
        box(a, 0, y0, 1080, 1080, GREEN)
        q = seg(u, 0.03, 0.55)
        flats(a, 250, y0, 2, 3 * s, 300)  # 1 階 3m
        pile(a, 450, 1080, y0, 4.79 * s * q)
        for k in range(1, 5):
            if 4.79 * q > k:
                line(a, [(450, y0 - k * s), (1080, y0 - k * s)], GREY, 6, halo=False)
        person(a, 880, y0 - 4.79 * s * q, 1.7 * s / 142, CORAL)  # 身長 1.7m
        flakes(a, u, 34, 3, 0, 900)
        put(a, 40, 130, "4m79cm", 162, ICE, seg(u, 0.35, 0.5), "l")
        note(a, SKETCH, 60, 1040)
        return a
    if j == 2:
        put(a, 490, 110, "1年に降る雪の合計", 100, WHITE)
        vbars(a, u, [("東京", 8, "8cm", CORAL), ("札幌", 479, "479cm", ICE)], top=370, size=140, word=130, width=280, end=0.5)
        put(a, 265, 480, "約60倍", 130, WHITE, seg(u, 0.55, 0.7))
        flakes(a, u, 22, 5, 220, 870, 560, 960)
        return a
    if j == 3:
        cam = drift(look("青森県", area=(60, 330, 960, 1050)), u, 0.08)
        a = land(cam, {"青森県": mix(WHITE, BG, 0.3)})
        flakes(a, u, 50, 7)
        p = xy(cam, (140.74, 40.82))
        pulse(a, p, u, CORAL, 55)
        dot(a, *p, 20, CORAL)
        put(a, p[0], p[1] + 150, "青森市", 140, WHITE)
        put(a, 490, 170, "5m67cm", 205, ICE, seg(u, 0.1, 0.25))
        return a
    if j == 4:
        hbars(a, u, [("札幌", 479, "479cm", ICE), ("モントリオール", 210, "210cm", CORAL)], 250, 400, h=170, size=92, word=68, end=0.5)
        flakes(a, u, 26, 8, 0, 1080)
        return a
    y0 = 960
    box(a, 0, y0, 1080, 1080, GREEN)
    h = 250 + 110 * math.sin(u * 9)
    pile(a, 0, 1080, y0, h)
    person(a, 640, y0, 4.4, CORAL)
    arrow(a, (240, y0 - 10), (240, y0 - h), BG, 22, 1)
    flakes(a, u, 40, 9, 0, 900)
    put(a, 50, 150, "何cm積もる", 140, WHITE, 1, "l")
    ask(a, 870, 330, 240, WHITE, 1, u)
    note(a, SKETCH, 60, 1024)
    return a


def shizuoka_snow(j, u):
    a = blank()
    if j == 0:
        dot(a, 830, 250, 120, CORAL, 0)
        for i in range(12):
            t = math.radians(30 * i + 60 * u)
            line(a, [(830 + 150 * math.cos(t), 250 + 150 * math.sin(t)), (830 + 200 * math.cos(t), 250 + 200 * math.sin(t))], CORAL, 16, halo=False)
        poly(a, [(0, 1080), (0, 700), (400, 640), (1080, 760), (1080, 1080)], mix(GREEN, BG, 0.35))
        for r in range(4):  # 茶畑の畝
            y = 770 + 90 * r
            for x in range(-60, 1100, 120):
                dot(a, x + 40 * (r % 2) + 10 * math.sin(u * 8 + r), y, 62, GREEN, 0)
            box(a, 0, y, 1080, y + 60, GREEN)
        put(a, 50, 160, "静岡県", 190, WHITE, 1, "l")
        put(a, 50, 420, "豪雪？", 200, ICE, seg(u, 0.2, 0.35), "l")
        note(a)
        return a
    if j == 1:
        x = [0, 120, 260, 360, 470, 560, 680, 800, 940, 1080]
        y = [560, 330, 470, 290, 520, 480, 700, 800, 890, 910]
        poly(a, list(zip(x, y)) + [(1080, 1080), (0, 1080)], GREEN)
        for (px, py), (lx, ly), (rx, ry) in (((120, 330), (60, 445), (183, 393)), ((360, 290), (293, 412), (408, 390))):
            poly(a, [(px, py), (rx, ry), (px + 12, ry + 20), (px - 15, ry + 5), (lx, ly)], WHITE)
        poly(a, [(960, 895), (1080, 900), (1080, 1080), (930, 1080)], WATER)
        house(a, 860, 850, 0.9)
        flakes(a, u, 34, 3, 0, 480, 0, 520)
        put(a, 940, 150, "南アルプス", 130, WHITE, 1, "r")
        put(a, 940, 330, "3000m級", 112, ICE, seg(u, 0.35, 0.5), "r")
        put(a, 300, 900, "静岡県", 130, WHITE)
        note(a, SKETCH, 60, 1024)
        return a
    if j == 2:
        cam = drift(look("静岡県", area=(30, 200, 950, 1040)), u, 0.07)
        a = land(cam, {"静岡県": GREEN})
        for i, g in enumerate(snow()["shizuoka"][::-1]):
            q = seg(u, 0.1 + 0.25 * i, 0.2 + 0.25 * i)
            if q > 0:
                rings_on(a, cam, [g], ICE, q, WHITE, 6)
        c = [xy(cam, tuple(g.mean(0))) for g in snow()["shizuoka"]]
        c.sort(key=lambda p: p[0])
        for i, p in enumerate(c):
            pulse(a, p, u + 0.2 * i, CORAL, 90)
        put(a, 40, 790, "旧水窪町", 116, WHITE, seg(u, 0.35, 0.45), "l")
        put(a, 940, 120, "旧井川村", 116, WHITE, seg(u, 0.1, 0.2), "r")
        return a
    if j == 3:
        put(a, 490, 120, "標高1700mより上", 108, WHITE)
        mountain(a, 490, 1000, 860, 720, GREEN)
        q = seg(u, 0.1, 0.5)
        # 面積のちょうど半分になる高さで、三角の上を塗る (上の三角の面積が全体の 1/2)
        k = math.sqrt(0.5) * q
        if k > 0.02:
            poly(a, [(490, 280), (490 + 430 * k, 280 + 720 * k), (490 - 430 * k, 280 + 720 * k)], ICE)
        flakes(a, u, 40, 4, 200, 1000)
        put(a, 490, 660, "半分", 200, WHITE, seg(u, 0.45, 0.6))
        note(a)
        return a
    if j == 4:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        q = seg(u, 0.05, 0.35)
        rings_on(a, cam, snow()["all"], ICE, max(q, 0.01))
        rings_on(a, cam, snow().get("all_holes", []), LAND, 1)
        flakes(a, u, 40, 6)
        put(a, 60, 170, "約半分", 210, ICE, seg(u, 0.3, 0.45), "l")
        return a
    for i in range(15):
        x, y = 110 + 185 * (i % 5), 560 + 215 * (i // 5)
        on = i == int(u * 14) % 15
        person(a, x, y + 6 * math.sin(u * 20 + i), 1.05, ICE if on else GREY)
    flakes(a, u, 26, 5)
    put(a, 60, 130, "豪雪地帯の人", 120, WHITE, 1, "l")
    put(a, 60, 300, "何人に1人", 130, WHITE, 1, "l")
    ask(a, 850, 280, 210, WHITE, 1, u)
    return a
