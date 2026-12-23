"""本線の名前を失った線路。根拠は projects/_ideas/demoted-main-lines/research/findings.md。"""

from kit import *

C_GAZ = "官報の告示など ／ 国勢調査の境界データ"
C_SHU = "周南市公式note ／ 模式図"
C_RAIL = "線路：国土数値情報（鉄道） ／ 国勢調査の境界"
S_RAIL = "線路の形　国土数値情報（鉄道、国土交通省）を加工、CC BY 4.0 https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2025.html"

WORKS = {
    "lost-names": dict(
        title="「本線」の名前を失った国の鉄道は、日本にいくつある？",
        sub="全国 ｜ 元は東海道本線や山陽本線だった線路",
        head="いくつある？",
        lines=[
            ("東海道本線のような、本線の名前を失った線路は、日本にいくつある？", "本線の名前を失った|線路はいくつ？", C_PREF),
            ("国の鉄道の記録をたどると、少なくとも12の区間が見つかりました。", "少なくとも|12の区間", C_GAZ),
            ("本線の列車が、新しく造った線路や、別の道すじへ移ったためです。", "列車の道すじが|別の線路へ移った", "模式図"),
            ("12のうち7つは、御殿場線や大村線のように、別の名前で残っています。", "7つは別の名前で|残っている", C_GAZ),
            ("4つは、線路がなくなり、1つは、あとから本線に戻りました。", "4つは廃止|1つは本線に戻った", C_GAZ),
            ("では、山口県で本線に戻った線路は、なぜ戻ったと思いますか？", "山口県の線路は|なぜ本線に戻った？", C_PREF),
        ],
        basis=["数え方", "(ア) 本線の名前を失った 12 の区間 (少なくとも 12)", "(ア) 本線の通り道が別の線路へ移った区間という数え方", "(ア) いまの内訳 (別の名前で残る 7)", "(ア) いまの内訳 (廃止 4、本線に戻った 1)", "なぜ柳井まわりが戻ったか (もう 1 本で答える)"],
        note="12は「少なくとも」。柳ヶ瀬線と池北線は二次資料による。肥薩線は2020年の豪雨から一部が止まっている。",
        description="""国の鉄道で、本線の通り道が別の線路へ移り、線路の名前から「本線」が外れた区間を数えると、少なくとも12ありました。1909年の線路名の最初の一覧と、その後の官報の告示をたどって数えたもので、10は告示で、2つは地元の観光サイトなどの資料で確かめました。私鉄と、新幹線の開業で別の会社に移った区間は、数えていません。

別の名前で残る7つは、奈良線の一部、肥薩線の一部、吉都線、御殿場線、佐世保線、大村線、岩徳線です。肥薩線は、2020年7月の豪雨の後、一部で列車が止まっています。廃止された4つは、上山田線、天北線、柳ヶ瀬線、池北線です。山口県の柳井を通る線路は、一度名前が柳井線になり、1944年に山陽本線へ戻りました。

出典・素材
線路の名前　官報の鉄道省告示など（国立国会図書館デジタルコレクション） https://dl.ndl.go.jp/pid/2958828
柳ヶ瀬線　長浜の観光サイト https://webnagahama.com/yanagase-tunnel
池北線　りくべつ鉄道 https://rikubetsu-railway.jimdofree.com/
""" + S_PREF,
    ),
    "yanai": dict(
        title="山口県の山陽本線は、なぜ近道をやめて遠回りに戻った？",
        sub="山口県 ｜ 岩国駅と周南市の間",
        head="なぜ遠回りに？",
        lines=[
            ("山口県の山陽本線は、なぜ近道をやめて、遠回りに戻った？", "山陽本線はなぜ|遠回りに戻った？", C_RAIL),
            ("線路を2本に増やすとき、遠回りの方が、早く工事ができたからです。", "線路を2本にするのに|遠回りが早かった", C_SHU),
            ("近道の方には、3キロを超える、長いトンネルがありました。", "近道には|3km超のトンネル", C_SHU),
            ("遠回りの方は、22キロほど長いですが、海の近くの平らな所です。", "海の近くは平ら|差は約22キロ", f"{C_GSI} ／ 国土数値情報"),
            ("近道が本線だったのは10年ほどで、その後は、岩徳線になりました。", "近道が本線なのは|約10年だけ", "官報の告示"),
            ("きっぷの値段を決める距離は、近道と遠回りの、どちらだと思いますか？", "きっぷの距離は|近道？遠回り？", C_RAIL),
        ],
        basis=["なぜ柳井まわりが戻ったか", "なぜ柳井まわりが戻ったか (周南市公式 note)", "同上 (3 km を超える欽明路トンネルをもう 1 本掘る必要)", "前と後の距離と高さ (公表 65.4 km と 43.7 km、最高 54 m と 96 m)", "(ア) 7 と 10 (1934 年 12 月 1 日〜1944 年 10 月 11 日)", "trivia 9 (短い岩徳線の距離で計算)。答えは概要欄"],
        note="きっぷの答えは概要欄に書いた。公開の前に、JR西日本の決まりが変わっていないか確かめる。",
        description="""山口県の岩国駅と櫛ケ浜駅の間には、海沿いの柳井を通る65.4kmの線路と、内陸の玖珂を通る43.7kmの線路があります。1934年12月に近い方の線路が山陽本線になりましたが、1944年10月に、柳井を通る線路が山陽本線に戻りました。近い方の線路は、岩徳線という名前です。

周南市の公共交通の会議のコラムによると、線路を2本に増やすとき、近い方では、3kmを超える欽明路トンネルをもう1本掘る必要がありました。平らで工事の期間が短い、柳井の側が選ばれました。

岩国駅より東と、櫛ケ浜駅より西を通して乗るきっぷは、柳井を通る列車に乗っても、短い岩徳線の距離で計算されます。

出典・素材
戻った理由ときっぷ　周南市公式note「JR岩徳線はもともと山陽本線って知ってた？」（2023年6月） https://shunan-city.note.jp/
名前が変わった日　官報 1934年11月1日と1944年10月11日（国立国会図書館デジタルコレクション） https://dl.ndl.go.jp/pid/2958828
""" + f"{S_RAIL}\n土地の高さ　{S_GSI}\n{S_PREF}",
    ),
}

# 名前, 経度, 緯度, いま (0 別の名前で残る、1 廃止、2 本線に戻った)。画面の点の場所は区間の真ん中あたり
LOST = [("天北線", 142.2, 45.1, 1), ("池北線", 143.75, 43.45, 1), ("御殿場線", 138.93, 35.31, 0), ("奈良線", 135.77, 34.97, 0), ("柳ヶ瀬線", 136.15, 35.58, 1),
        ("柳井線", 132.1, 33.96, 2), ("岩徳線", 132.0, 34.1, 0), ("上山田線", 130.73, 33.58, 1), ("佐世保線", 129.95, 33.2, 0), ("大村線", 129.95, 32.98, 0), ("肥薩線", 130.7, 32.15, 0), ("吉都線", 130.95, 31.93, 0)]  # fmt: skip
KIND = (MINT, CORAL, WHITE)


@lru_cache(None)
def data():
    return json.loads((HERE / "out/data/demoted-main-lines-xy.json").read_text())


def coach(a, x, y, s=1.0, color=MINT):
    """横から見た電車 1 両。y は車輪の下。"""
    box(a, x - 165 * s, y - 150 * s, x + 165 * s, y - 22 * s, color)
    for i in range(5):
        box(a, x - 145 * s + 60 * s * i, y - 126 * s, x - 100 * s + 60 * s * i, y - 78 * s, BG)
    for d in (-110, -62, 62, 110):
        dot(a, x + d * s, y - 17 * s, 17 * s, mix(GREY, WHITE, 0.5), 3)


def lost_names(j, u):
    if j == 0:
        cam = drift(JAPAN, u, 0.06)
        a = land(cam)
        water(a, cam)
        for i, (_, x, y, _) in enumerate(LOST):
            if int(u * 14 + i * 5) % 4 == 0:
                pulse(a, xy(cam, (x, y)), u + 0.1 * i, WHITE, 40)
        put(a, 60, 170, "いくつ？", 200, WHITE, 1, "l")
        return a
    if j == 1:
        cam = drift(JAPAN, u, 0.06)
        a = land(cam)
        water(a, cam)
        for i, (_, x, y, _) in enumerate(LOST):
            q = seg(u, 0.035 * i, 0.08 + 0.035 * i)
            if q > 0:
                dot(a, *xy(cam, (x, y)), 20 * q, CORAL)
        k = int(u * 14) % 12
        pulse(a, xy(cam, LOST[k][1:3]), u, WHITE, 50)
        number(a, u, 12, "区間", 180, 300, CORAL, end=0.45)
        return a
    if j == 2:
        a = blank()
        x = np.linspace(60, 920, 160)
        old = np.stack([x, 640 - 230 * np.sin((x - 60) / 860 * math.pi)], 1)
        line(a, old, GREY, 22)
        line(a, [(60, 640), (920, 640)], CORAL, 26, seg(u, 0.12, 0.4))
        for p in ((60, 640), (920, 640)):
            dot(a, *p, 26, WHITE)
        put(a, 490, 270, "前の本線", 120, WHITE)
        put(a, 490, 780, "新しい本線", 140, CORAL, seg(u, 0.25, 0.4))
        if u < 0.4:
            i = int(159 * u / 0.4)
            coach(a, *old[i], 0.6, WHITE)
        else:
            coach(a, 150 + 680 * (u - 0.4) / 0.6, 630, 0.7, CORAL)
        note(a)
        return a
    if j in (3, 4):
        a = blank()
        want = (0,) if j == 3 else (1, 2)
        g = [r for r in LOST if r[3] in want]
        g.sort(key=lambda r: (r[3], r[0] != "御殿場線", r[0] != "大村線"))
        for i, (n, _, _, k) in enumerate(g):
            q = seg(u, 0.05 * i, 0.12 + 0.05 * i)
            if j == 3:
                x, y, w = 250 + 480 * (i % 2), 370 + 165 * (i // 2), 225
            else:
                x, y, w = (250 + 480 * (i % 2), 400 + 200 * (i // 2), 225) if k == 1 else (490, 830, 300)
            box(a, x - w, y - 66, x + w, y + 66, mix(LAND, BG, 1 - q))
            put(a, x, y, n if k < 2 else "柳井線", 100, KIND[k], q)
        i = int(u * 9) % len(g)
        if j == 3:
            xx, yy = 250 + 480 * (i % 2), 370 + 165 * (i // 2)
            line(a, [(xx - 225, yy + 66), (xx + 225, yy + 66)], MINT, 9, halo=False)
            put(a, 490, 160, "7つが残る", 190, MINT)
        else:
            put(a, 490, 170, "4つが廃止", 190, CORAL)
            put(a, 490, 715, "1つは本線へ", 100, WHITE, seg(u, 0.3, 0.42))
            if u > 0.35:
                z = 190 + 600 * ((u - 0.35) / 0.65)
                coach(a, z, 1040, 0.62, WHITE)
            line(a, [(60, 1042), (920, 1042)], GREY, 9, halo=False)
        return a
    cam = drift(look("山口県", area=(50, 120, 930, 960)), u, 0.05)
    a = land(cam, {"山口県": HIGH})
    p = xy(cam, data()["岩国-櫛ケ浜|前"]["xy"])
    line(a, p, CORAL, 18)
    run(a, p, u, WHITE)
    put(a, 60, 160, "山口県", 150, WHITE, 1, "l")
    ask(a, 780, 230, 330, WHITE, seg(u, 0.1, 0.25), u)
    return a


YAMA = fit(131.76, 33.86, 132.3, 34.24, (40, 100, 950, 1000))


def yanai(j, u):
    far, near = data()["岩国-櫛ケ浜|前"], data()["岩国-櫛ケ浜|後"]
    if j in (0, 5):
        cam = drift(YAMA, u, 0.05)
        a = land(cam, {"山口県": HIGH})
        f, n = xy(cam, far["xy"]), xy(cam, near["xy"])
        line(a, n, MINT, 20)
        line(a, f, CORAL, 24 if j == 0 else 20)
        put(a, *xy(cam, (131.99, 34.17)), "近道", 130, MINT)
        put(a, *xy(cam, (132.19, 33.95)), "遠回り", 130, CORAL)
        if j == 0:
            run(a, f, u, WHITE)
            pin(a, f[0], "岩国", -20, -90, 110, WHITE, 1, 22)
        else:
            k = int(u * 6) % 2
            run(a, (n, f)[k], (u * 6) % 1, WHITE)
            put(a, 490, 940, "どちらの距離？", 128, WHITE, seg(u, 0.1, 0.25))
        return a
    if j == 1:
        a = blank()
        for i, (n, c, v) in enumerate((("遠回り", CORAL, 1.0), ("近道", MINT, 0.42))):
            y = 430 + 400 * i
            put(a, 60, y - 130, n, 120, c, 1, "l")
            q = seg(u, 0.05, 0.6) * v
            for d in (0, 70):
                if d == 0:
                    line(a, [(60, y), (930, y)], GREY, 14, halo=False)
                else:
                    line(a, [(60, y + d), (930, y + d)], LAND, 14, halo=False)
                    line(a, [(60, y + d), (60 + 870 * max(q, 0.01), y + d)], c, 16, halo=False)
            dot(a, 60 + 870 * q, y + 70, 22, WHITE)
        s = (u * 1.6) % 1
        coach(a, 200 + 600 * s, 426, 0.5, WHITE)
        put(a, 930, 300, "早い", 150, WHITE, seg(u, 0.4, 0.55), "r")
        put(a, 490, 110, "線路を2本に", 150, WHITE)
        note(a, "2本目の線路の工事。模式図")
        return a
    if j == 2:
        a = blank()
        mountain(a, 490, 880, 1100, 640, GREEN)
        box(a, 0, 880, 1080, 1080, BROWN)
        box(a, 130, 770, 850, 870, BG)
        line(a, [(0, 866), (1080, 866)], GREY, 10, halo=False)
        coach(a, (u * 1500) % 1400 - 200, 864, 0.6, MINT)
        q = seg(u, 0.35, 0.95)
        box(a, 130, 930, 850, 1030, mix(BROWN, BG, 0.35))
        box(a, 130, 930, 130 + 240 * q, 1030, BG)
        dot(a, 130 + 240 * q, 980, 36, CORAL)
        put(a, 610, 980, "もう1本？", 88, WHITE, seg(u, 0.35, 0.5))
        put(a, 490, 160, "3km超", 210, CORAL, seg(u, 0.1, 0.25))
        return a
    if j == 3:
        a = blank()
        for i, (d, c, n) in enumerate(((far, CORAL, "遠回り 65.4km"), (near, MINT, "近道 43.7km"))):
            y0 = 520 + 450 * i
            s, h = np.array(d["s"]), np.array(d["h"])
            q = seg(u, 0.05 + 0.1 * i, 0.4 + 0.1 * i)
            k = s <= s[-1] * max(q, 0.02)
            x = 60 + 870 * s[k] / 65
            y = y0 - 2.5 * h[k]
            poly(a, np.vstack([np.stack([x, y], 1), [(x[-1], y0), (60, y0)]]), c)
            line(a, [(50, y0), (940, y0)], GREY, 6, halo=False)
            put(a, 60, y0 - 310, n, 110, c, 1, "l")
            if q >= 1:
                f = (u * 2.2) % 1
                m = int(f * (len(x) - 1))
                dot(a, x[m], y[m], 20, WHITE)
        note(a, "線路の横の土地の高さ。縦を拡大")
        return a
    if j == 4:
        a = blank()
        x0, x1 = 60, 930
        def at(y):
            return x0 + (x1 - x0) * (y - 1925) / 30
        q = 1925 + 30 * seg(u, 0, 0.6)
        for s, e, c in ((1925, 1934.9, CORAL), (1934.9, 1944.8, MINT), (1944.8, 1955, CORAL)):
            if q > s:
                box(a, at(s), 470, at(min(e, q)), 610, c)
        put(a, 490, 180, "約10年", 230, MINT, seg(u, 0.3, 0.45))
        for y, n in ((1934.9, "1934年"), (1944.8, "1944年")):
            if q > y:
                line(a, [(at(y), 440), (at(y), 660)], WHITE, 8, halo=False)
                put(a, at(y) - (40 if y < 1940 else -40), 720, n, 92, WHITE)
        put(a, 490, 380, "近道が本線", 92, WHITE, seg(u, 0.3, 0.45))
        box(a, 0, 1010, 1080, 1022, GREY)
        coach(a, 180 + 620 * u, 1010, 0.85, MINT)
        return a
