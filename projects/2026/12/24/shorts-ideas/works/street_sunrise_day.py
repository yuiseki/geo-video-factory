"""道の正面から朝日が昇る日の 2 本。根拠は projects/_ideas/street-sunrise-day/research/findings.md と trial/out/precise.csv。"""

from kit import *

CALC = "太陽の位置と、標高（地理院タイル）から計算"
S_SUN = f"""太陽の位置　天体の暦 JPL DE421 で計算し、国立天文台の暦と照合
標高　国土地理院 標高タイルを加工 https://maps.gsi.go.jp/development/ichiran.html
道の位置　{S_OSM}"""
SUN = CORAL
HILL = "#33483f"

WORKS = {
    "heiwa-odori": dict(
        title="広島の平和大通りの正面から朝日が昇るのは、何月何日？",
        sub="広島市 ｜ 道の向きと太陽を計算",
        head="何月何日の朝？",
        lines=[
            ("広島の平和大通りの正面から、朝日が昇るのは、何月何日？", "平和大通りの正面|朝日は何月何日？", "絵は模式図"),
            ("冬は、2月14日ごろです。朝7時12分に、昇ります。", "2月14日ごろ|朝7時12分", f"{CALC} ／ 2027年の値"),
            ("2月の朝日が昇る場所は、毎日、少しずつ左へ、動きます。", "昇る場所は毎日|少しずつ左へ", f"{CALC} ／ 絵は模式図"),
            ("東の山が、朝日を5日遅らせます。山が無ければ、9日です。", "山が無ければ9日|5日おそくなる", f"{CALC} ／ 絵は模式図"),
            ("ただ、2月の広島で、快晴の日は、平年で2日もありません。", "2月の広島の快晴|平年で2日も無い", "気象庁の平年値（1991〜2020年）"),
            ("では、平和大通りの正面に、秋の朝日が来るのは、何月何日？", "秋にもう1回|何月何日？", "絵は模式図"),
        ],
        basis=["発見の並び 1", "結果 2 平和大通り 東の区間 02-14 7:12:15", "太陽が道の幅に収まる日数の目安 (1 日 0.42 度、北へ)", "結果 2 平らな地平線なら 02-09。東 11.9 km の山 (2.43 度) で 02-14", "findings 気象庁の平年値、広島の 2 月の快晴の日 1.6 日", "precise.csv 2027-10-29 (答えは出さない)"],
        note="2月14日の前に公開すると合う。7時12分は2027年の値なので、ほかの年に出すなら直す。並木で隠れる場所がある。車道に立って見ることを勧めない",
        description=f"""広島の平和大通りのうち、平和大橋から鶴見橋までの東の区間は、真東から南へおよそ18度かたむいています。平和大橋のそばから見て、朝日がこの道の正面に来る日を計算すると、2027年は2月14日の7時12分でした。太陽の真ん中が、山の上に出る時刻です。ほかの年は、日付が1日、時刻が1分ほど変わることがあります。前後の数日も、朝日は広い道の幅の中に昇ります。

東の山が無ければ2月9日ですが、太陽が山の上に出るまで待つ分だけ、5日おそくなります。平和大通りは途中で少し曲がっていて、西の区間では2月22日になります。並木は計算に入れていないので、木で見えない場所があります。見るときは歩道や橋の上の安全な所から。太陽を直接見つめないでください。

2月の広島の快晴の日は、平年で1.6日です。雲が少しある朝でも、朝日が見えることはあります。

出典・素材
{S_SUN}
快晴の日数　気象庁の平年値（1991〜2020年、広島）""",
    ),
    "shijo-dori": dict(
        title="京都の四条通は東西の道なのに、なぜ春分の朝日が正面に来ない？",
        sub="京都市 ｜ 道の向きと太陽を計算",
        head="なぜ正面に来ない？",
        lines=[
            ("京都の四条通は東西の道なのに、なぜ春分の朝日が正面に来ない？", "東西の道なのに|なぜ正面に来ない？", "絵は模式図"),
            ("東の山から顔を出すころには、太陽が、右へずれているからです。", "山から出るころには|右へずれている", f"{CALC} ／ 絵は模式図"),
            ("四条通の向きは、真東から、0.3度しか、ずれていません。", "真東からのずれは|0.3度だけ", f"道：{OSM}"),
            ("東の山は、道から見て、2度ほどの高さまで、空を隠しています。", "東の山が空を|2度ほど隠す", f"{CALC} ／ 絵は模式図"),
            ("朝日が正面に来るのは、春分の3日ほどあと、3月24日ごろです。", "春分の3日後|3月24日ごろ", f"{CALC} ／ 2027年の値"),
            ("あなたの街のまっすぐな道では、朝日は、いつ正面に来ますか？", "あなたの街の道|朝日はいつ正面？", "絵は模式図"),
        ],
        basis=["発見の並び 4", "発見の並び 4 (山の高さの分だけ日がずれる)", "precise.csv 四条通 方位 89.66 度", "precise.csv 地平線の仰角 1.81 度 (5.1 km 先、標高 194 m)", "結果 2 四条通 朝日 03-24、平らなら 03-21", "問い"],
        note="3月21日の前に公開すると合う。2027年の値。夕日は3月22日で、春分とほぼ合う",
        description=f"""京都の四条通（西大路から鴨川まで）の向きは、真東から0.3度しかずれていません。平らな土地なら、春分の日のころ、朝日は道の正面から昇ります。ところが、京都の東には山があり、太陽が顔を出すまでに右（南）へずれます。西大路のそばから見て、朝日が正面に来る日を計算すると、2027年は3月24日でした。ほかの年は、3月23日になることもあります。

見る場所が変わると、1日か2日ずれます。建物の高さの一部は推定です。

出典・素材
{S_SUN}""",
    ),
}


def road(a, u, sx=490.0, sy=470.0, horizon=560, hill=0, glow=True, town=True, sun=True, hx=490):
    """道のまん中から見た一点透視。太陽 (sx, sy) は山と地面のうしろ。hill は山の高さ (画面)。"""
    v = (490, horizon)
    if sun:
        if glow:
            for i, k in enumerate((150, 112, 82)):
                dot(a, sx, sy, k + 6 * math.sin(u * 16 + i), mix(BG, SUN, 0.13 + 0.14 * i), 0)
        dot(a, sx, sy, 56, SUN, 0)
    if hill:
        x = np.linspace(0, 1080, 60)
        y = horizon - hill * (0.9 + 0.1 * np.cos((x - hx) / 90)) * np.exp(-(((x - hx) / 900) ** 2))
        poly(a, [*zip(x, y), (1080, 1080), (0, 1080)], HILL)
    box(a, 0, horizon, 1080, 1080, "#2c3a36")
    poly(a, [(v[0] - 16, v[1]), (v[0] + 16, v[1]), (900, 1080), (80, 1080)], "#4a4d5a")
    for i in range(7):  # 中央の線。近いほど長い
        p, q = ((i + (u * 1.5) % 1) / 7) ** 2.2, ((i + (u * 1.5) % 1 + 0.45) / 7) ** 2.2
        y0, y1 = v[1] + 520 * p, v[1] + 520 * min(q, 1)
        w0, w1 = 1 + 13 * p, 1 + 13 * min(q, 1)
        poly(a, [(490 - w0, y0), (490 + w0, y0), (490 + w1, y1), (490 - w1, y1)], WHITE)
    if town:
        for s in (-1, 1):
            for i, (z0, z1, h) in enumerate(((0.10, 0.16, 330), (0.17, 0.27, 430), (0.29, 0.5, 340), (0.54, 1.0, 400))):
                X = lambda z: 490 + s * (16 + 470 * z)  # noqa: E731
                T = lambda z: v[1] - h * z  # noqa: E731
                B = lambda z: v[1] + 520 * z  # noqa: E731
                c = "#59627a" if (i + (s > 0)) % 2 else "#6b7590"
                poly(a, [(X(z0), T(z0)), (X(z1), T(z1)), (X(z1), B(z1)), (X(z0), B(z0))], c)


def day(a, x, y, big, small="", s=1.0, color=CORAL, q=1.0):
    """日めくりの暦。"""
    if q <= 0:
        return
    box(a, x - 150 * s, y - 150 * s, x + 150 * s, y + 150 * s, HIGH)
    box(a, x - 150 * s, y - 150 * s, x + 150 * s, y - 72 * s, color)
    put(a, x, y - 111 * s, small, max(56, round(60 * s)), WHITE)
    put(a, x, y + 40 * s, big, round(170 * s), WHITE)


def heiwa_odori(j, u):
    a = blank()
    if j == 0:
        road(a, u, 490, 600 - 110 * seg(u, 0, 0.9), hill=60)
        ask(a, 490, 230, 360, WHITE, 1, u)
        put(a, 490, 960, "平和大通り", 140, WHITE)
        return a
    if j == 1:
        road(a, u, 490, 640 - 190 * seg(u, 0.02, 0.6), hill=60)
        put(a, 490, 150, "2月14日", 220, WHITE, seg(u, 0.02, 0.15))
        put(a, 490, 960, "7時12分", 170, CORAL, seg(u, 0.4, 0.52))
        return a
    if j == 2:
        n = min(8, int(u * 13))
        x = lambda i: 860 - 92.5 * i  # noqa: E731
        for i in range(n + 1):
            dot(a, x(i), 445, 40, mix(BG, SUN, 0.35), 0)
        road(a, u, x(n), 445 + 6 * math.sin(u * 40), hill=60, town=False)
        put(a, 490, 150, f"2月{10 + n}日", 210, WHITE)
        arrow(a, (860, 720), (860 - 740 * max(seg(u, 0.05, 0.65), 0.1), 720), MINT, 20)
        put(a, 490, 890, "毎朝、左へ", 140, MINT)
        note(a)
        return a
    if j == 3:
        for y0, h, d, c, t in ((0, 0, "9日", GREY, 0.02), (540, 130, "14日", CORAL, 0.35)):
            q = seg(u, t, t + 0.35)
            g = y0 + 440
            dot(a, 330, g + 60 - (110 + h) * q, 60, SUN, 0)
            if h:
                poly(a, [(0, g), (60, g - 60), (330, g - h), (620, g - 40), (700, g)], GREEN)
            box(a, 0, g, 1080, y0 + 540, "#2c3a36")
            house(a, 880, g, 0.8)
            put(a, 60, y0 + 90, "山が無い" if not h else "山がある", 92, WHITE, 1, "l")
            put(a, 945, y0 + 190, "2月" + d, 128, WHITE if not h else CORAL, seg(u, t + 0.1, t + 0.22), "r")
        ring(a, 330, 540 + 440 + 60 - 240 * seg(u, 0.35, 0.7), 74 + 10 * math.sin(u * 22), SUN, 6)
        put(a, 490, 1000, "5日おそくなる", 100, MINT, seg(u, 0.6, 0.72))
        note(a, x=940, y=505, anchor="r")
        return a
    if j == 4:
        put(a, 490, 120, "2月の広島の快晴", 120, WHITE)
        cells(a, u, 28, 1, color=SUN, cols=7, x0=130, y0=430, w=720, start=0.05, end=0.2)
        w = 720 / 7
        dot(a, 130 + 1.5 * w, 430 + w / 2, w * 0.36 * 0.6 * seg(u, 0.2, 0.35), SUN, 0)
        for i in range(2):
            ring(a, 130 + (i + 0.5) * w, 430 + w / 2, w * 0.44 + 9 * math.sin(u * 24 + i), SUN, 7)
        put(a, 490, 320, "1.6日", 210, MINT, seg(u, 0.12, 0.3))
        note(a, "丸1つが1日、28日分")
        return a
    road(a, u, 490, 470, hill=60)
    k = int(u * 9)
    day(a, 490, 270, "？", f"{9 + k % 3}月", 1.35, MINT)
    put(a, 490, 960, "秋の朝日は？", 130, WHITE)
    return a


@lru_cache(1)
def kyoto():
    """四条通のまわりの道 (線の真ん中、向き、長さ)。"""
    f = HERE / "out/data/street-sunrise-day-kyoto.json"
    if not f.exists():
        import duckdb

        q = duckdb.sql(f"""select round(lon,6), round(lat,6), round(a180,2), round(len_m,1) from '{REPO}/tmp/.cache/grid-off-north/segments.parquet'
            where lon between 135.749 and 135.773 and lat between 34.9945 and 35.0125""").fetchall()
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(f".{id(q)}.tmp")
        tmp.write_text(json.dumps(q))
        tmp.replace(f)
    return np.array(json.loads(f.read_text()))


def shijo_dori(j, u):
    a = blank()
    if j == 0:
        q = seg(u, 0, 0.9)
        road(a, u, 600 + 60 * q, 540 - 130 * q, hill=95)
        line(a, [(490, 300), (490, 545)], WHITE, 9, dash=DASH)
        ask(a, 300, 220, 340, WHITE, 1, u)
        put(a, 490, 960, "四条通", 160, WHITE)
        return a
    if j == 1:
        q = seg(u, 0.03, 0.6)
        x0, y0, x1, y1 = 400, 700, 760, 330
        for i in range(7):
            if i / 7 < q:
                dot(a, x0 + (x1 - x0) * i / 7, y0 + (y1 - y0) * i / 7, 44, mix(BG, SUN, 0.35), 0)
        dot(a, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, 64, SUN, 0)
        x = np.linspace(0, 1080, 60)
        poly(a, [*zip(x, 480 - 25 * np.cos(x / 70) - 30 * np.cos(x / 210)), (1080, 700), (0, 700)], GREEN)
        ring(a, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, 84 + 12 * math.sin(u * 22), SUN, 7)
        # 山のうしろの太陽は、点線の丸で見せる
        if y0 + (y1 - y0) * q > 440:
            ring(a, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, 64, WHITE, 6)
        box(a, 0, 700, 1080, 1080, "#2c3a36")
        line(a, [(400, 200), (400, 720)], WHITE, 9, dash=DASH)
        poly(a, [(386, 700), (414, 700), (640, 1080), (160, 1080)], "#4a4d5a")
        put(a, 330, 130, "道の正面", 92, WHITE)
        arrow(a, (420, 830), (420 + 330 * max(q, 0.05), 830), MINT, 18)
        put(a, 700, 940, "右へずれる", 120, MINT, seg(u, 0.25, 0.4))
        note(a, x=60, y=1027)
        return a
    if j == 2:
        k = kyoto()
        s = 0.62 * (1 + 0.05 * u)
        X, Y = (k[:, 0] - 135.7605) * 111320 * math.cos(math.radians(35.0037)) * s + 490, 560 - (k[:, 1] - 35.0037) * 110950 * s
        t = np.radians(k[:, 2])
        dx, dy = np.sin(t) * k[:, 3] * s / 2, -np.cos(t) * k[:, 3] * s / 2
        for x, y, ex, ey in zip(X, Y, dx, dy):
            if -40 < x < 1120 and 230 < y < 1120:
                line(a, [(x - ex, y - ey), (x + ex, y + ey)], "#6b7590", 5, halo=False)
        q = seg(u, 0.1, 0.45)
        line(a, [(20, 562), (20 + 930 * max(q, 0.01), 559)], MINT, 18)
        if q >= 1:
            run(a, [(20, 562), (950, 559)], u * 3 % 1, WHITE)
        box(a, 0, 0, 1080, 230, BG)
        put(a, 60, 120, "0.3度", 200, MINT, seg(u, 0.25, 0.4), "l")
        put(a, 940, 125, "真東から", 78, WHITE, 1, "r")
        put(a, 490, 680, "四条通", 130, WHITE)
        return a
    if j == 3:
        g = 800
        q = seg(u, 0.05, 0.45)
        poly(a, [(480, g), (640, g - 180), (760, g - 300), (880, g - 330), (1080, g - 210), (1080, g)], GREEN)
        box(a, 0, g, 1080, 1080, "#2c3a36")
        for i in range(4):
            building(a, 250 + 75 * i, g, 60, 60, "#59627a", lit=ICE if int(u * 12) % 4 == i else None)
        person(a, 100, g, 0.9)
        e = np.array((110.0, g - 105))
        t = np.array((880.0, g - 330))
        line(a, [e, (1000, g - 105)], GREY, 8, dash=DASH, halo=False)
        line(a, [e, e + (t - e) * max(q, 0.02)], MINT, 12)
        dot(a, 1000, g - 250 - 160 * seg(u, 0.45, 1), 0.1, SUN)
        put(a, 400, 330, "およそ2度", 170, MINT, seg(u, 0.35, 0.48))
        put(a, 780, 900, "東の山", 120, WHITE)
        put(a, 180, 900, "四条通", 100, WHITE)
        note(a, "模式図。山の高さを強調", 60, 1025)
        return a
    if j == 4:
        q = seg(u, 0.05, 0.5)
        for i in range(4):
            x = 145 + 230 * i
            day(a, x, 330, str(21 + i), "3月", 0.68, MINT if (i == 3 and q >= 1) else "#6b7590" if i else CORAL)
        put(a, 145, 500, "春分", 84, CORAL)
        put(a, 835, 500, "正面", 84, MINT, seg(u, 0.45, 0.58))
        x = 145 + 690 * q
        dot(a, x, 640 - 60 * math.sin(math.pi * 3 * q) ** 2, 46 + 3 * math.sin(u * 24), SUN)
        line(a, [(60, 720), (930, 720)], GREY, 8, halo=False)
        put(a, 490, 890, "3日おそい", 190, MINT, seg(u, 0.35, 0.5))
        return a
    k = 490 + 330 * math.sin(u * 9)
    road(a, u, k, 460, hill=40)
    ask(a, 490, 210, 330, WHITE, 1, u)
    put(a, 490, 960, "あなたの街の道は？", 98, WHITE)
    return a
