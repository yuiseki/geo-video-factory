"""東京からいちばん近い無人の広い土地と、丹沢の話。根拠は projects/_ideas/nearest-empty-land-tokyo/research/findings.md。"""

from kit import *

C_MESH = "国勢調査の250mメッシュから計算"
S_MESH = "人口　総務省統計局「令和2年国勢調査」250mメッシュ（e-Stat）を加工"
TOKYO = (139.7671, 35.6812)
TANZAWA = (139.1703, 35.5052)
relief("tanzawa-wide", 138.55, 34.85, 140.4, 36.2, high=1600)

WORKS = {
    "yamanote-empty": dict(
        title="山手線の内側が丸ごと入る無人の土地、東京駅から何キロ？",
        sub="東京駅から ｜ いちばん近い無人の土地",
        head="何キロ先にある？",
        lines=[
            ("山手線の内側が丸ごと入る無人の土地は、東京駅から何キロ？", "山手線が丸ごと入る|無人の土地は何km先", f"線路：{OSM}"),
            ("同じ広さの丸が入るのは、57キロ先の、神奈川県の丹沢です。", "東京駅から57km|神奈川県の丹沢", f"国勢調査から計算 ／ 地理院タイルを加工 ／ {OSM}"),
            ("小さな無人の土地なら、江東区の若洲や、羽田空港にもあります。", "小さな土地なら|東京湾にもある", f"{C_MESH}（広さは円で測る）"),
            ("東京駅から50キロの中には、およそ3400万人が、住んでいます。", "50kmの中に|約3400万人が住む", C_MESH),
            ("丹沢の無人の丸の中で、平らな土地は、わずか1.4パーセントです。", "丹沢の丸の中で|平らな土地は1.4%", "国土地理院の標高タイルから計算（傾き8度未満）"),
            ("あなたの家から、いちばん近い無人の山は、何キロ先でしょうか？", "あなたの家から|無人の山は何km？", "画：模式図"),
        ],
        basis=["答え", "答え 丹沢、東京駅から丸の中心まで 57.4 km", "広さを変えたときの答え 若洲 8.5 km、羽田空港 13.3〜14.0 km", "広さを変えたときの答え / 親の点検 (3,412 万人。約 3,400 万人とする)", "なぜ丹沢か 傾き 8 度未満 0.85 km² (1.4 %)", "答え"],
        note="",
        description=f"""山手線の内側（約62.5平方キロ）と同じ広さの丸が、誰も住んでいない陸地にすっぽり入る所を、東京駅から近い順に探しました。答えは神奈川県の丹沢で、東京駅から丸の真ん中まで57.4kmです。2020年の国勢調査の250mのます目で、人口が0の所を無人としました。

細長くつながった無人の土地まで数えると、埼玉県の荒川の河川敷や、千葉県の房総の山のほうが先に来ます。動画では、山手線の内側と同じ広さの丸が入ることを条件にしています。丹沢には山小屋があります。東京駅から50kmの中の人口は、数え方で少し変わるので、約3400万人としました。

出典・素材
{S_MESH}
山手線の形　{S_OSM}
標高と傾き　{S_GSI}""",
    ),
    "tanzawa-coral": dict(
        title="神奈川県の丹沢の山から、なぜサンゴの化石が出る？",
        sub="神奈川県の丹沢 ｜ 約1700万年前から",
        head="なぜ山にサンゴ？",
        lines=[
            ("神奈川県の丹沢の山から、なぜ、サンゴの化石が出るのでしょうか？", "丹沢の山から|なぜサンゴの化石？", "神奈川県の資料 ／ 画：模式図"),
            ("丹沢は、1700万年ほど前、南の海の海底火山だったからです。", "約1700万年前は|南の海の海底火山", "神奈川県「丹沢の概要」 ／ 画：模式図"),
            ("海底火山は、地面の動きで北へ運ばれ、本州に、ぶつかりました。", "北へ運ばれて|本州にぶつかる", "神奈川県「丹沢の概要」 ／ 県の形：国勢調査"),
            ("およそ100万年前には、伊豆半島もぶつかり、丹沢は高くなりました。", "伊豆もぶつかり|丹沢は高くなった", "神奈川県「丹沢の概要」 ／ 画：模式図"),
            ("丹沢の山では、貝や、オウムガイの化石も、見つかっています。", "貝やオウムガイも|見つかっている", "神奈川県「丹沢の概要」 ／ 画：模式図"),
            ("あなたの街から見える山は、昔、どこにあったのでしょうか？", "あなたの街の山は|昔どこにあった？", "画：模式図"),
        ],
        basis=["trivia 6 章 丹沢の化石", "trivia 6 章 約 1,700 万年前は太平洋の海底火山", "なぜ丹沢か (海底火山が本州に衝突)", "なぜ丹沢か (約 100 万年前の伊豆半島の衝突)", "trivia 6 章 貝やサンゴやオウムガイの化石", "なぜ丹沢か"],
        note="",
        description=f"""神奈川県の丹沢の山からは、サンゴ、貝、オウムガイの化石が見つかります。丹沢は、約1700万年前に南の海にあった海底火山が、地面の動きに乗って北へ運ばれ、本州にぶつかってできた山です。約100万年前には伊豆半島もぶつかり、丹沢はさらに高くなりました。

火山の場所と動いた道筋、断面の画は模式図で、正確な位置や大きさではありません。

出典・素材
丹沢の成り立ちと化石　神奈川県 https://www.pref.kanagawa.jp/docs/f4y/02yama/about_tanzawa.html
{S_PREF}""",
    ),
}


@lru_cache(1)
def loop():
    p = np.array(json.loads((IDEAS / "nearest-empty-land-tokyo/trial/out/yamanote_shape.json").read_text())["yamanote"])
    return np.vstack([p, p[:1]])


@lru_cache(1)
def fitted():
    p = np.array(json.loads((IDEAS / "nearest-empty-land-tokyo/trial/out/yamanote_shape.json").read_text())["fit"])
    return np.vstack([p, p[:1]])


def coral(a, x, y, s=1.0, color=CORAL, u=0.0):
    """枝サンゴ。"""

    def limb(p, t, n, w):
        if n == 0:
            dot(a, *p, w * 0.75, color, 0)
            return
        e = (p[0] + 74 * s * 0.8 ** (4 - n) * math.cos(t), p[1] - 74 * s * 0.8 ** (4 - n) * math.sin(t))
        line(a, [p, e], color, max(3, round(w)), halo=False)
        for d in (-0.42, 0.42):
            limb(e, t + d + 0.05 * math.sin(u * 14 + n), n - 1, w * 0.8)

    for t in (1.1, 1.57, 2.04):
        limb((x, y), t, 4, 26 * s)


def nautilus(a, x, y, s=1.0, color=HIGH, turn=0.0):
    t = np.linspace(0, 2.35 * math.pi, 120)
    r_ = s * 150 * np.exp(0.24 * (t - t[-1]))
    q = np.stack([x + r_ * np.cos(t + turn), y + r_ * np.sin(t + turn)], 1)
    poly(a, q, color)
    line(a, q, "#5d5b62", max(4, round(11 * s)), halo=False)
    for i in range(50, 118, 7):
        line(a, [q[i], (x + (q[i][0] - x) * 0.45, y + (q[i][1] - y) * 0.45)], CORAL, max(4, round(9 * s)), halo=False)


def shell(a, x, y, s=1.0, color=ICE):
    t = np.linspace(math.radians(200), math.radians(340), 40)
    p = np.stack([x + 150 * s * np.cos(t), y + 60 * s + 190 * s * np.sin(t)], 1)
    poly(a, np.vstack([[(x, y + 100 * s)], p]), color)
    for k in range(1, 7):
        e = p[round(k * 39 / 7)]
        line(a, [(x, y + 95 * s), e], "#5d5b62", max(4, round(8 * s)), halo=False)


def yamanote_empty(j, u):
    near = fit(139.68, 35.605, 139.80, 35.745, (180, 230, 800, 990))
    wide = fit(138.98, 35.34, 139.96, 35.80, (20, 230, 960, 860))
    if j == 0:
        cam = drift(near, u, 0.05)
        a = blank()
        p = xy(cam, loop())
        poly(a, p, MINT, 0.22 + 0.06 * math.sin(u * 16))
        line(a, p, MINT, 26, seg(u, 0, 0.35))
        run(a, p, (u * 1.2) % 1, WHITE, 0.05, 14)
        put(a, 490, 110, "山手線の内側", 124, WHITE)
        put(a, 490, 620, "何キロ？", 170, WHITE, seg(u, 0.25, 0.4))
        return a
    if j == 1:
        cam = drift(move(near, wide, seg(u, 0, 0.25)), u, 0.04)
        a = ground("tanzawa-wide", cam)
        q = seg(u, 0.2, 0.5)
        k = loop() * (1 - q) + fitted() * q if len(loop()) == len(fitted()) else loop() + (np.mean(fitted(), 0) - np.mean(loop(), 0)) * q
        t, z = xy(cam, TOKYO), xy(cam, TANZAWA)
        line(a, [t, t + (z - t) * max(q, 0.01)], WHITE, 12, 1, DASH)
        poly(a, xy(cam, k), CORAL, 0.6)
        line(a, xy(cam, k), WHITE, 7, halo=False)
        pin(a, t, "東京駅", 0, -90, 96, WHITE, seg(u, 0.15, 0.3))
        put(a, z[0] + 20, z[1] - 150, "丹沢", 130, WHITE, seg(u, 0.4, 0.52))
        put(a, 490, 940, "57km", 230, CORAL, seg(u, 0.4, 0.55))
        note(a, "山手線の内側と同じ広さの丸が入る陸地", y=60)
        return a
    if j == 2:
        a = blank()
        X = lambda km: 90 + 790 * km / 60  # noqa: E731
        y = 640
        q = seg(u, 0, 0.5)
        line(a, [(60, y), (940, y)], GREY, 12, halo=False)
        line(a, [(X(0), y), (X(0) + (X(57.4) - X(0)) * max(q, 0.01), y)], WHITE, 18, halo=False)
        for km, name, area, dy, c in ((0, "東京駅", 0, 110, WHITE), (8.5, "若洲", 1, -190, MINT), (13.6, "羽田空港", 5, 250, ICE), (57.4, "丹沢", 62.5, -260, CORAL)):
            g = seg(q, km / 60 - 0.05, km / 60 + 0.04)
            r_ = 21 * math.sqrt(area) if area else 18
            dot(a, X(km), y, r_ * g, c, 5)
            if km:
                d = -1 if dy < 0 else 1
                line(a, [(X(km), y + d * r_), (X(km), y + dy - d * 66)], c, 6, g, halo=False)
            put(a, X(km) if km != 13.6 else 330, y + dy, name, 96, c, g)
        put(a, 60, 120, "東京駅からの距離", 96, WHITE, 1, "l")
        for km in (0, 20, 40, 60):
            put(a, X(km), 985, f"{km}", 72, GREY)
            line(a, [(X(km), y + 6), (X(km), y + 26)], GREY, 6, halo=False)
        pulse(a, (X(8.5), y), u, MINT, 44) if u > 0.5 else None
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0, 0.5)
        for i in range(34):  # 1 人が 100 万人
            if q * 34 > i:
                person(a, 95 + 87 * (i % 10), 600 + 125 * (i // 10) - 7 * abs(math.sin(u * 14 + i)), 0.72, MINT if i % 2 else ICE)
        put(a, 490, 120, "東京駅から50km", 116, WHITE)
        number(a, u, 3400, "万人", 320, 215, MINT, end=0.45, pre="約", form=".0f")
        note(a, "絵の1人が100万人", y=1035)
        return a
    if j == 4:
        a = blank()
        mountain(a, 230, 960, 500, 640, GREEN)
        line(a, [(230 + 25, 320), (480, 960)], WHITE, 14, seg(u, 0.05, 0.3))
        box(a, 0, 960, 1080, 1080, LAND)
        put(a, 940, 170, "平らな土地", 110, WHITE, 1, "r")
        number(a, u, 1.4, "%", 370, 270, CORAL, ".1f", x=655, unit_size=130)
        box(a, 480, 940, 494, 960, CORAL)
        for i in range(4):  # 斜面を転がる石
            f = (u * 1.3 + i / 4) % 1
            dot(a, 262 + 222 * f, 300 + 640 * f, 17, HIGH)
        put(a, 720, 800, "急な山", 84, WHITE)
        note(a)
        return a
    a = blank()
    for x, w, h in ((150, 560, 330), (520, 800, 520), (930, 600, 380)):
        mountain(a, x, 760, w, h, GREEN)
    box(a, 0, 760, 1080, 1080, LAND)
    house(a, 180, 900, 1.4, HIGH, CORAL)
    arrow(a, (300, 830), (300 + 420, 670), WHITE, 20, seg(u, 0.05, 0.5))
    ask(a, 560, 430, 380, WHITE, 1, u)
    put(a, 540, 990, "何キロ先？", 140, WHITE)
    return a


def tanzawa_coral(j, u):
    if j == 0:
        a = blank()
        mountain(a, 490, 960, 960, 640, GREEN)
        box(a, 0, 960, 1080, 1080, "#3c6d50")
        coral(a, 490, 900, 1.25, CORAL, u)
        ask(a, 170, 330, 330, WHITE, seg(u, 0.15, 0.3), u)
        put(a, 600, 110, "丹沢の山", 130, WHITE)
        return a
    if j == 1:
        a = blank()
        waves(a, 250, u, WATER, 16)
        mountain(a, 490, 960, 720, 430, "#5d5b62")
        box(a, 0, 960, 1080, 1080, BROWN)
        for i in range(9):  # 火口から上がる噴煙と泡
            f = (u * 1.5 + i / 9) % 1
            dot(a, 490 + 60 * math.sin(i * 2.4 + f * 5), 520 - 250 * f, 16 + 26 * f, mix(CORAL, ICE, f), 0)
        poly(a, [(455, 530), (525, 530), (560, 700), (520, 650), (480, 740), (440, 640)], CORAL)
        for i, x in enumerate((120, 250, 770, 900)):
            coral(a, x, 965, 0.55, (MINT, CORAL)[i % 2], u)
        put(a, 490, 110, "約1700万年前", 124, WHITE, seg(u, 0.05, 0.2))
        put(a, 760, 400, "海底火山", 100, WHITE, seg(u, 0.25, 0.4))
        note(a)
        return a
    if j == 2:
        cam = drift(fit(135.2, 29.6, 142.2, 37.2, (40, 60, 940, 1010)), u, 0.04)
        a = land(cam, {"神奈川県": mix(LAND, CORAL, seg(u, 0.62, 0.75))})
        q = seg(u, 0.05, 0.62)
        p0, p1 = xy(cam, (139.6, 30.6)), xy(cam, (139.17, 35.45))
        p = p0 + (p1 - p0) * q
        arrow(a, p0, p0 + (p1 - p0) * 0.94, WHITE, 16, max(q, 0.06))
        if q < 1:
            mountain(a, p[0], p[1] + 45, 190, 120, CORAL)
        else:
            pulse(a, p1, u, CORAL, 60)
        put(a, 490, 760, "南の海から", 88, WHITE, 1, "r")
        put(a, p1[0] - 90, p1[1] - 190, "本州", 110, WHITE)
        note(a, "動いた道すじは模式図")
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.1, 0.55)
        waves(a, 800, u, WATER, 10)
        poly(a, [(0, 690), (330, 690), (420, 1080), (0, 1080)], BROWN)  # 本州
        h = 230 + 250 * q
        mountain(a, 420, 820, 420, h, GREEN)
        poly(a, [(210, 818), (630, 818), (620, 1080), (300, 1080)], BROWN)
        x = 930 - 170 * q
        poly(a, [(x - 170, 780), (x - 60, 690), (x + 90, 690), (x + 260, 800), (x + 260, 1080), (x - 150, 1080)], "#85705f")
        arrow(a, (x + 60, 930), (x - 120, 930), WHITE, 22)
        put(a, 120, 780, "本州", 92, WHITE)
        put(a, 420, 760 - h - 10 if h < 480 else 270, "丹沢", 120, WHITE)
        put(a, x + 30, 620, "伊豆", 110, CORAL)
        arrow(a, (640, 480), (640, 300), MINT, 22, seg(u, 0.2, 0.5))
        put(a, 490, 110, "約100万年前", 124, WHITE)
        note(a)
        return a
    if j == 4:
        a = blank()
        poly(a, [(60, 280), (500, 200), (920, 270), (960, 760), (700, 900), (220, 890), (40, 700)], "#85705f")
        nautilus(a, 280, 500, 1.15 * seg(u, 0.05, 0.25) + 0.01, HIGH, 0.12 * math.sin(u * 10))
        shell(a, 700, 480, 1.1 * seg(u, 0.2, 0.4) + 0.01)
        coral(a, 610, 885, 0.7 * seg(u, 0.35, 0.55) + 0.01, CORAL, u)
        put(a, 285, 730, "オウムガイ", 84, WHITE, seg(u, 0.15, 0.3))
        put(a, 740, 680, "貝", 100, WHITE, seg(u, 0.3, 0.45))
        put(a, 490, 110, "丹沢の化石", 124, WHITE)
        note(a)
        return a
    a = blank()
    q = 0.5 + 0.5 * math.sin(u * 9)
    mountain(a, 490, 760, 860, 470, mix("#5d5b62", GREEN, q))
    waves(a, 760, u, WATER, 16)
    k = int(u * 9) % 3
    for i, w in enumerate(("海の底", "南の島", "陸")):
        put(a, (190, 545, 850)[i], 900, w, 104, MINT if i == k else WHITE)
    ask(a, 490, 190, 280, WHITE, 1, u)
    return a
