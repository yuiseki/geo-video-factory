"""民放のテレビ局の数の 3 本。根拠は projects/_ideas/tv-stations-by-prefecture/research/findings.md と trial/out/prefs.csv。"""

import csv

from kit import *

CSV = IDEAS / "tv-stations-by-prefecture/trial/out/prefs.csv"
MIC = "総務省 令和2年版 情報通信白書"
S_MIC = "視聴できる民放の数　総務省「令和2年版 情報通信白書」 https://www.soumu.go.jp/johotsusintokei/whitepaper/ja/r02/html/nd251820.html"
HOW = "数えたのは、その県を放送の区域に入れている、民放の地上波のテレビ局です。NHK、BS、ケーブルテレビは入れていません。"
D81, D88 = "1981年6月2日 国会会議録", "1988年4月26日 国会会議録"
S81 = "1981年の申請の数　国会会議録検索システム https://kokkai.ndl.go.jp/txt/109414816X01219810602/85"

WORKS = {
    "one-station": dict(
        title="民放のテレビ局が1つしか無い県は、いくつある？",
        sub="全国のテレビ局 ｜ 民放の地上波",
        head="1局だけの県は？",
        lines=[
            ("民放のテレビ局が、1つしか無い県は、いくつあるでしょうか？", "民放が1つだけの県|いくつある？", "絵は模式図"),
            ("2つだけです。四国の徳島県と、九州の佐賀県です。", "2つだけ|徳島県と佐賀県", f"{MIC} ／ {C_PREF}"),
            ("2局の県は3つ。福井県、山梨県、宮崎県です。", "2局は3つの県|福井 山梨 宮崎", f"{MIC} ／ {C_PREF}"),
            ("人口だけでは決まりません。徳島県と同じくらいの高知県は、3局です。", "人口が近い高知県|こちらは3局", f"{MIC} ／ 1985年国勢調査"),
            ("徳島県では、ケーブルテレビの普及率が、全国1位です。", "徳島県のケーブル|普及率は全国1位", "総務省「ケーブルテレビの現状」令和8年12月版"),
            ("徳島県と佐賀県は、なぜ、1局のままなのでしょうか？", "なぜ1局の|ままなのか？", "絵は模式図"),
        ],
        basis=["1 数え方", "1 1 局 2 県 (徳島、佐賀)", "1 2 局 3 県", "3 人口と局の数 (1985 年: 徳島 83.5 万人、高知 84.0 万人)", "4 ケーブルテレビ 徳島県 92.3% で 1 位 (自主放送あり、令和7年度末)", "4 (別の回で答える)"],
        note="局の数と普及率は、公開の前に変わっていないか確かめる",
        description=f"""民放のテレビ局が1つしか無い県は、徳島県と佐賀県の2つです。2つの県は、福井県、山梨県、宮崎県。1985年の人口は、徳島県が83万5千人、高知県が84万人とほぼ同じですが、高知県には3局あります。徳島県のケーブルテレビの普及率は92.3パーセント（自主放送を行うもの、令和7年度末）で、全国1位です。

{HOW}

出典・素材
{S_MIC}
ケーブルテレビの普及率　総務省「ケーブルテレビの現状」 https://www.soumu.go.jp/main_content/001038393.pdf
人口　総務省統計局「国勢調査」（e-Stat）
{S_PREF}""",
    ),
    "zero-or-180": dict(
        title="徳島県と佐賀県には、なぜ民放のテレビ局が1つしか無い？",
        sub="徳島県と佐賀県 ｜ 昭和の国会の記録",
        head="なぜ1局だけ？",
        lines=[
            ("徳島県と佐賀県には、なぜ、民放のテレビ局が1つしか無い？", "徳島県と佐賀県|なぜ1局だけ？", C_PREF),
            ("徳島県では会社がまとまらず、佐賀県には、希望する会社が無かったのです。", "まとまらない徳島|希望が無い佐賀", "昭和の国会会議録"),
            ("1981年、徳島県への申し込みは、180件でした。", "1981年、徳島県に|180件の申し込み", D81),
            ("同じころ、佐賀県の新しい局への申し込みは、0件でした。", "1981年、佐賀県に|申し込みは0件", D81),
            ("佐賀県では、となりの電波で、4局か5局が見えた、という説明です。", "国の説明では|隣の4〜5局が見えた", f"{D88} ／ {C_PREF}"),
            ("あなたの県では、民放のテレビ局は、いくつ映りますか？", "あなたの県では|いくつ映る？", "絵は模式図"),
        ],
        basis=["1、4", "4 徳島 1986 年「一本化…機運が出てきていない」、佐賀 1981 年と 1982 年「申請がございません」", "4 1981-06-02 徳島地区が 180 件", "4 1981-06-02 佐賀地区 申請なし", "4 1988-04-26 放送行政局長「福岡県とか熊本とか…四波ないし五波」", "問い"],
        note="180 件がまとまらなかった中身は、公的な資料に無い。個々の会社の話にしない",
        description=f"""徳島県と佐賀県には、国が2つめの民放テレビ局の枠を用意したことがあります。1981年の国会での説明では、申請は徳島が180件、佐賀は0件でした。徳島では、申請した人たちが1つの会社にまとまらず、佐賀では、福岡県や熊本県から電波が届いて4局か5局が見えるので、強い希望が無い、と説明されています。

{HOW}

出典・素材
{S81}
徳島県の説明（1986年）　国会会議録検索システム https://kokkai.ndl.go.jp/txt/110404816X00619860403/109
佐賀県の説明（1988年）　国会会議録検索システム https://kokkai.ndl.go.jp/txt/111214816X00919880426/72
{S_MIC}
{S_PREF}""",
    ),
    "no-head-office": dict(
        title="民放のテレビ局の本社が1つも無い県は、いくつある？",
        sub="全国のテレビ局 ｜ 民放の地上波",
        head="本社が無い県は？",
        lines=[
            ("民放のテレビ局の本社が、1つも無い県は、いくつあるでしょうか？", "本社が無い県は|いくつある？", "絵は模式図"),
            ("1つだけです。関東の、茨城県です。", "1つだけ|茨城県", f"民放連の会員名簿（2026年7月） ／ {C_PREF}"),
            ("それでも茨城県では、東京にある民放が、5局も見られます。", "それでも5局|見られる", MIC),
            ("茨城県の人のおよそ半分は、東京タワーから見通せる場所に住んでいます。", "半分の人は|塔から見通せる", f"建物を入れない計算（標高：地理院タイル） ／ {C_PREF}"),
            ("茨城県にも、県の局を作る枠がありましたが、開きませんでした。", "県の局の枠は|あったが開かず", "1988年4月13日 国会会議録"),
            ("では、民放のテレビ局が1つしか無い県は、いくつあるでしょうか？", "1局だけの県は|いくつある？", "絵は模式図"),
        ],
        basis=["1 県内に本社のある局", "1 0 は茨城県だけ", "1、10 茨城: 対象 5、本社 0", "tokyo-tower-reach の計算 茨城 50% (2020 年の人口、地上 300 m)", "7 割り当てがあって開かなかったのは徳島、佐賀、茨城", "別の回で答える"],
        note="会員名簿は 2026 年 7 月 1 日のもの。茨城には民放のラジオ局がある",
        description=f"""県内に本社のある民放のテレビ局が1つも無いのは、茨城県だけです（2026年7月の日本民間放送連盟の会員名簿で確認）。それでも、東京の5つの局が、関東の広い範囲を放送の区域にしているので、茨城県でも見られます。茨城県には、民放のラジオ局はあります。

{HOW}東京タワーからの見通しは、地上300メートルから、地形だけで計算しました。中継局からの電波は入れていません。

出典・素材
{S_MIC}
茨城県の枠　国会会議録検索システム https://kokkai.ndl.go.jp/txt/111204816X00419880413/264
標高　国土地理院 標高タイルを加工　人口　総務省統計局「令和2年国勢調査」
{S_PREF}""",
    ),
}


@lru_cache(1)
def count(col="taisho"):
    """都道府県の正式な名前 → 局の数。"""
    full = {n.rstrip("都府県") if n != "北海道" else n: n for n in shapes("prefs")}
    full |= {"京都": "京都府"}
    got = {full[r["pref"]]: int(r[col]) for r in csv.DictReader(open(CSV))}
    assert len(got) == 47
    return got


def tv(a, x, y, s=1.0, screen=MINT, noise=0.0, u=0.0):
    """昔のテレビ。y は足もと。noise で砂あらしになる。"""
    for k in (-1, 1):
        line(a, [(x, y - 190 * s), (x + 75 * k * s, y - 275 * s)], GREY, max(4, round(8 * s)), halo=False)
        line(a, [(x + 85 * k * s, y - 20 * s), (x + 100 * k * s, y)], BROWN, max(5, round(14 * s)), halo=False)
    box(a, x - 145 * s, y - 195 * s, x + 145 * s, y - 15 * s, BROWN)
    x0, y0, x1, y1 = x - 125 * s, y - 178 * s, x + 70 * s, y - 32 * s
    box(a, x0, y0, x1, y1, screen)
    if noise > 0:
        n = 9
        g = np.random.default_rng(int(u * 40)).random((n, n + 3))
        for i in range(n):
            for k in range(n + 3):
                if g[i, k] < noise:
                    box(a, x0 + (x1 - x0) * k / (n + 3), y0 + (y1 - y0) * i / n, x0 + (x1 - x0) * (k + 1) / (n + 3), y0 + (y1 - y0) * (i + 1) / n, WHITE if g[i, k] < noise / 2 else "#4a4d5a")
    for i in range(2):
        dot(a, x + 108 * s, y - (145 - 55 * i) * s, 15 * s, HIGH, 0)


def maps(u, few, q, area):
    """局の数で塗った地図。few は {局の数: 色}。"""
    cam = drift(area, u, 0.05)
    a = land(cam)
    for p, n in count().items():
        if n in few:
            pref(a, cam, p, few[n], q, EDGE)
    water(a, cam)
    return a, cam


def one_station(j, u):
    if j == 0:
        a = blank()
        tv(a, 490, 640, 2.6, "#2f8f78", 0, u)
        put(a, 420, 370, f"{1 + int(u * 11) % 6}局", 210, WHITE)
        ask(a, 890, 850, 270, WHITE, 1, u)
        put(a, 40, 870, "1局だけの県は", 88, WHITE, 1, "l")
        return a
    if j in (1, 2):
        a, cam = maps(u, {1: MINT} if j == 1 else {1: "#2f8f78", 2: ICE}, seg(u, 0.05, 0.3), fit(129.4, 31.0, 140.2, 38.0, (30, 100, 950, 1000)))
        if j == 1:
            t, s = xy(cam, centre("徳島県")), xy(cam, centre("佐賀県"))
            put(a, 60, 190, "2つ", 280, MINT, seg(u, 0.1, 0.25), "l")
            put(a, t[0] + 60, t[1] + 100, "徳島県", 116, WHITE, seg(u, 0.25, 0.4))
            put(a, s[0] + 40, s[1] - 130, "佐賀県", 116, WHITE, seg(u, 0.4, 0.55))
            pulse(a, t if u % 0.2 < 0.1 else s, u, WHITE, 60)
        else:
            put(a, 40, 150, "3つ", 230, ICE, seg(u, 0.1, 0.25), "l")
            for i, (p, dx, dy) in enumerate((("福井県", 40, -90), ("山梨県", 20, 90), ("宮崎県", 210, 10))):
                c = xy(cam, centre(p))
                put(a, c[0] + dx, c[1] + dy, p, 104, WHITE, seg(u, 0.2 + 0.12 * i, 0.32 + 0.12 * i))
        return a
    if j == 3:
        a = blank()
        for x, name, n, pop, c in ((250, "徳島県", 1, "83.5万人", MINT), (690, "高知県", 3, "84.0万人", ICE)):
            put(a, x, 110, name, 130, WHITE)
            put(a, x, 235, pop, 84, GREY)
            for i in range(n):
                q = seg(u, 0.15 + 0.12 * i, 0.27 + 0.12 * i)
                if q > 0:
                    k = 1.06 if int(u * 9) % 3 == i else 1.0
                    tv(a, x - (45 if n == 3 else 0), 1000 - 205 * i, 0.68 * q * k, c, 0, u)
        put(a, 470, 330, "1985年の人口", 60, GREY)
        put(a, 250, 640, "1局", 180, MINT, seg(u, 0.2, 0.32))
        put(a, 965, 640, "3局", 124, ICE, seg(u, 0.4, 0.52), "r")
        return a
    if j == 4:
        a = blank()
        put(a, 60, 120, "普及率", 100, WHITE, 1, "l")
        put(a, 940, 125, "92％", 230, MINT, seg(u, 0.25, 0.4), "r")
        rows = [("徳島県", 92.3, "1位", MINT), ("大阪府", 85.4, "85％", GREY), ("全国", 51.7, "52％", GREY)]
        hbars(a, u, rows, y0=320, step=245, h=105, size=112, word=88, start=0, end=0.55)
        run(a, [(60, 428), (60 + 868, 428)], u * 2 % 1, WHITE)
        return a
    a = blank()
    for i, (n, x) in enumerate((("徳島県", 265), ("佐賀県", 715))):
        tv(a, x, 640, 1.45, MINT if int(u * 8) % 2 == i else "#2f8f78", 0, u)
        put(a, x - 40, 490, "1局", 118, WHITE)
        put(a, x, 740, n, 120, WHITE)
    ask(a, 490, 170, 330, WHITE, 1, u)
    put(a, 490, 930, "なぜ増えない？", 124, WHITE)
    return a


def paper(a, x, y, s=1.0, color=WHITE, deg=0.0):
    """申請書。"""
    t = math.radians(deg)
    m = np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]]) * s
    poly(a, np.array([(-34, -46), (34, -46), (34, 46), (-34, 46)]) @ m + [x, y], color)
    for k in (-24, -6, 12):
        p = np.array([(-22, k), (22, k)]) @ m + [x, y]
        line(a, p, GREY, max(2, round(6 * s)), halo=False)


def zero_or_180(j, u):
    if j == 0:
        a, cam = maps(u, {1: MINT}, seg(u, 0.0, 0.15), fit(129.4, 31.2, 135.2, 35.6, (30, 120, 950, 980)))
        for p, dx, dy in (("徳島県", 60, 120), ("佐賀県", 50, -150)):
            c = xy(cam, centre(p))
            put(a, c[0] + dx, c[1] + dy, p, 120, WHITE)
            tv(a, c[0], c[1] + 40, 0.42, WHITE if int(u * 8) % 2 == (p == "佐賀県") else ICE)
        ask(a, 490, 180, 340, WHITE, 1, u)
        return a
    if j == 1:
        a = blank()
        line(a, [(490, 80), (490, 1000)], GREY, 6, halo=False)
        put(a, 250, 120, "徳島県", 124, WHITE)
        put(a, 730, 120, "佐賀県", 124, WHITE)
        for i in range(6):
            t = i * math.pi / 3
            d = 125 + 40 * math.sin(u * 12)
            x, y = 250 + d * math.cos(t), 500 + d * math.sin(t)
            paper(a, x, y, 1.1, WHITE, 12 * math.sin(u * 14 + i))
        box(a, 610, 420, 850, 600, BROWN)
        box(a, 660, 440, 800, 458, BG)
        put(a, 730, 530, "申し込み", 56, WHITE)
        put(a, 245, 800, "まとまらず", 84, CORAL, seg(u, 0.1, 0.25))
        put(a, 730, 800, "希望なし", 104, ICE, seg(u, 0.45, 0.6))
        note(a)
        return a
    if j == 2:
        a = blank()
        n = 180 * seg(u, 0.03, 0.48)
        for i in range(180):
            if i < n:
                x, y = 62 + 46.8 * (i % 20), 385 + 68 * (i // 20)
                paper(a, x, y, 0.6, MINT if (u > 0.48 and int(u * 90) % 180 // 6 == i // 6) else WHITE)
        number(a, u, 180, "件", y=170, size=290, end=0.48)
        return a
    if j == 3:
        a = blank()
        box(a, 250, 520, 730, 900, BROWN)
        box(a, 340, 545, 640, 580, BG)
        put(a, 490, 740, "申し込み", 104, WHITE)
        put(a, 490, 250, "0件", 330, ICE, seg(u, 0.05, 0.25))
        x = 120 + 740 * (0.5 - 0.5 * math.cos(u * 9))
        ring(a, x, 480 + 10 * math.sin(u * 30), 30, GREY, 8)
        put(a, 490, 985, "佐賀県", 110, WHITE)
        return a
    if j == 4:
        cam = drift(fit(129.5, 32.0, 131.4, 34.05, (60, 130, 930, 1000)), u, 0.05)
        a = land(cam, {"佐賀県": "#2f8f78"})
        s = xy(cam, (130.22, 33.27))
        for i, (n, p, dx, dy) in enumerate((("福岡県", (130.65, 33.6), 60, -30), ("熊本県", (130.72, 32.72), 60, 40))):
            c = xy(cam, p)
            for k in range(3):
                g = (u * 2 + k / 3 + i / 2) % 1
                v = np.linspace(-0.5, 0.5, 16) + math.atan2(*(s - c)[::-1])
                d = np.hypot(*(s - c)) * g * 0.85
                line(a, np.stack([c[0] + d * np.cos(v), c[1] + d * np.sin(v)], 1), mix(MINT, WHITE, 0.3), 10)
            dot(a, *c, 20, WHITE)
            put(a, c[0] + dx, c[1] + dy, n, 104, WHITE, 1, "l")
        put(a, s[0] - 40, s[1] + 20, "佐賀県", 108, WHITE)
        put(a, 60, 130, "4局か5局", 170, MINT, seg(u, 0.25, 0.4), "l")
        return a
    a = blank()
    tv(a, 490, 720, 2.7, "#2f8f78", 0, u)
    put(a, 415, 440, str(1 + int(u * 14) % 6), 300, WHITE)
    put(a, 40, 900, "あなたの県は", 104, WHITE, 1, "l")
    ask(a, 860, 880, 260, WHITE, 1, u)
    return a


def no_head_office(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 870, 1080, 1080, "#2c3a36")
        building(a, 300, 872, 330, 520, "#59627a", lit=ICE)
        tv(a, 300, 352, 0.75, MINT)
        k = int(u * 10) % 2
        line(a, [(720, 872), (720, 500)], GREY, 14, halo=False)
        box(a, 590, 480, 850, 640, HIGH if k else WHITE)
        put(a, 720, 560, "本社？", 72, CORAL)
        put(a, 490, 965, "テレビ局の本社", 112, WHITE)
        ask(a, 740, 250, 340, WHITE, 1, u)
        return a
    if j == 1:
        a = land(cam := drift(fit(137.8, 34.4, 141.6, 38.2, (40, 60, 940, 1010)), u, 0.05))
        pref(a, cam, "茨城県", MINT, seg(u, 0.05, 0.25), WHITE)
        water(a, cam)
        c = xy(cam, centre("茨城県"))
        put(a, 60, 170, "1つ", 280, MINT, seg(u, 0.05, 0.2), "l")
        put(a, c[0] - 30, c[1] - 160, "茨城県", 140, WHITE, seg(u, 0.2, 0.35))
        pulse(a, c, u, WHITE, 90)
        return a
    if j == 2:
        a = blank()
        for i in range(5):
            q = seg(u, 0.05 + 0.08 * i, 0.15 + 0.08 * i)
            x, y = (180, 490, 800, 335, 645)[i], (560, 560, 560, 880, 880)[i]
            tv(a, x, y, 0.95, MINT if q > 0.5 else "#4a4d5a", 0, u)
            if q > 0.5 and int(u * 15) % 5 == i:
                ring(a, x, y - 110, 175, WHITE, 8)
        put(a, 490, 140, f"{max(1, round(5 * seg(u, 0.05, 0.47)))}局", 270, MINT)
        put(a, 490, 990, "茨城県で見られる民放", 88, WHITE)
        return a
    if j == 3:
        cam = drift(fit(139.4, 35.35, 141.0, 37.0, (50, 60, 930, 1010)), u, 0.05)
        a = land(cam, {"茨城県": "#4a4d5a"})
        t = xy(cam, (139.7454, 35.6586))
        import tokyo_tower_reach as tt

        z = tt.mesh()
        lon, lat = 138.005 + z["x"] * 0.01, 34.505 + z["y"] * 0.01
        p = xy(cam, np.stack([lon, lat], 1))
        near = np.hypot(*(p - t).T) < 1300 * seg(u, 0, 0.45)
        for (x, y), on in zip(p[near], (z["hi"] / z["p"] > 0.5)[near]):
            if on and 0 < x < 1080 and 0 < y < 1080:
                box(a, x - 3.4, y - 3.4, x + 3.4, y + 3.4, "#2f8f78")
        rings_on(a, cam, shapes("prefs-fine")["茨城県"], None, 1, WHITE, 7)
        tt.tower(a, t[0], t[1] + 20, 230, u=u)
        c = xy(cam, (140.32, 36.35))
        put(a, 60, 150, "およそ半分", 160, MINT, seg(u, 0.25, 0.4), "l")
        put(a, c[0], c[1], "茨城県", 130, WHITE)
        note(a, "緑：東京タワーから見通せる家のある所", 60, 1025)
        return a
    if j == 4:
        a = blank()
        for i in range(5):
            tv(a, 130 + 180 * i, 420, 0.56, MINT)
        x0, y0, x1, y1 = 330, 520, 650, 830
        c = CORAL
        n = 7
        for k in range(n):
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1))):
                f = (k + (u * 2) % 1) / n
                g = min(f + 0.07, 1)
                line(a, [(ax + (bx - ax) * f, ay + (by - ay) * f), (ax + (bx - ax) * g, ay + (by - ay) * g)], c, 11, halo=False)
        put(a, 490, 675, "空き", 120, CORAL, 1)
        put(a, 490, 130, "茨城県の局の枠", 118, WHITE)
        put(a, 490, 950, "開かなかった", 150, CORAL, seg(u, 0.4, 0.55))
        return a
    a = blank()
    quiz(a, u, ["0", "1つ", "2つ"], y0=380, step=225, size=140)
    put(a, 60, 140, "民放が1局だけの県", 100, WHITE, 1, "l")
    return a
