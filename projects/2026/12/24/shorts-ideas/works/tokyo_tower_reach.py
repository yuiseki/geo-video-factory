"""東京タワーの電波の 3 本。根拠は projects/_ideas/tokyo-tower-reach/research/findings.md と、その見通しの計算。"""

from kit import *
from moving import tower_height

SRC = REPO / "tmp/.cache/tokyo-tower-reach/mesh_reach.parquet"
PROF = IDEAS / "tokyo-tower-reach/trial/out/profiles.json"
DATA = HERE / "out/data/tokyo-tower-reach-mesh.npz"
TT = (139.74543, 35.65858)
CALC = "建物を入れない計算（標高：地理院タイル）"
POP = "2020年国勢調査"
RED = CORAL
S_CALC = f"""標高　国土地理院 標高タイルを加工 https://maps.gsi.go.jp/development/ichiran.html
人口　総務省統計局「令和2年国勢調査」250mメッシュ（e-Stat）を加工
{S_PREF}"""
RULE = "送る高さは地上300メートル、受ける高さは屋根のアンテナの10メートルとし、地形だけで計算しました。ビルや木は入れていません。人口は2020年のもので、東京タワーがテレビの電波を送っていたころの人数ではありません。"
SHINJUKU, NAKANO = (139.6925, 35.6893), (139.664, 35.7075)

WORKS = {
    "tower-reach": dict(
        title="東京タワーからまっすぐ見通せる家は、何キロ先まである？",
        sub="東京タワー ｜ 建物を入れずに計算",
        head="どこまで届く？",
        lines=[
            ("東京タワーからまっすぐ見通せる家は、何キロ先まで、あるでしょうか？", "東京タワーから|何キロ先まで？", "絵は模式図"),
            ("計算では、167キロ先。福島県の、ニシゴウムラです。", "およそ167キロ先|福島県の西郷村", f"{CALC} ／ {C_PREF}"),
            ("見通せる場所には、いまの人口で、およそ3400万人が住んでいます。", "見通せる場所に|約3400万人", f"{CALC} ／ {POP}"),
            ("ところが、70キロほどの小田原市は、ほとんど見通せません。", "近い小田原市は|ほぼ見通せない", CALC),
            ("小田原市で見通せる人は、千人に1人ほど。丘のかげに入るからです。", "千人に1人だけ|丘のかげに入る", f"{CALC} ／ {POP}"),
            ("もしも東京タワーがもっと低かったら、見通せる人は、何人減るでしょうか？", "もしもタワーが|低かったら？", "絵は模式図"),
        ],
        basis=["前提の問い", "見通しの結果 西郷村 166.7 km", "見通しの結果 3,408 万人 (約 3,400 万人)", "陰の町 小田原市 0.1% (市の人の真ん中で 67 km、小田原駅まで 69.7 km)", "小田原市 0.12%。小田原駅への断面では 56 km 先の丘が隠す", "高さの効き目 (別の回で答える)"],
        note="電波は山を回り込むので、見通せない町でもテレビは映った。『映らない』とは言わない",
        description=f"""東京タワーの電波を送る高さから、まっすぐ見通せる場所を地形で計算しました。人が住む場所でいちばん遠いのは、およそ167キロ先の福島県西郷村。見通せる場所に住む人は、およそ3400万人です。神奈川県小田原市は、およそ70キロと近いのに、見通せる人は0.1パーセントほどでした。

{RULE}電波は山を少し回り込むので、見通せない町でも、テレビが映らないという意味ではありません。

出典・素材
{S_CALC}""",
    ),
    "half-tower": dict(
        title="もしも東京タワーが173メートルだったら、見通せる人は何人減る？",
        sub="東京タワー ｜ 建物を入れずに計算",
        head="もしも低かったら",
        lines=[
            ("もしも東京タワーが173メートルなら、見通せる人は、何人減る？", "もしも173mなら|何人減る？", f"{CALC} ／ {POP}"),
            ("いまの人口で、380万人ほど、横浜市ひとつ分が減ります。", "およそ380万人|減ってしまう", f"{CALC} ／ {POP}"),
            ("たとえば、北の栃木県の宇都宮市は、ほぼ見通せなくなります。", "宇都宮市は|88％から1％へ", f"{CALC} ／ {POP}"),
            ("地球が丸いので、塔が低いと、遠い町は、かげに入るからです。", "地球が丸いから|遠くの町は隠れる", "絵は模式図"),
            ("東京スカイツリーの高さなら、逆に350万人ほど、増えます。", "スカイツリーなら|約350万人増える", f"{CALC} ／ {POP}"),
            ("では、東京タワーの近くなのに、テレビが映りにくい街は、なぜあった？", "近くなのに|映りにくい街は？", "絵は模式図"),
        ],
        basis=["高さの効き目 (地上 173 m は 1950 年代の塔に近い高さ)", "3,408 万人と 3,031 万人の差 378 万人", "宇都宮市 88% と 1.1% (減る人数がいちばん多いのは神奈川県の 142 万人なので、『大きく減るのは栃木県』とは言わない)", "計算の方法 (地球の丸み)", "スカイツリー 3,756 万人 (約 350 万人増)", "新宿の障害 (別の回で答える)"],
        note="横浜市の人口は、同じ 250 m メッシュの合計で 377.9 万人。減る 378 万人とほぼ同じ",
        description=f"""東京タワーのアンテナの高さを、地上300メートルから173メートルに下げて、まっすぐ見通せる場所に住む人を計算しました。およそ3400万人から3000万人へ、およそ380万人減ります。173メートルは、東京タワーの前にあったテレビ塔に近い高さです。東京スカイツリーは、海抜600メートルから送ると置きました。

{RULE}

出典・素材
{S_CALC}""",
    ),
    "shinjuku-shadow": dict(
        title="新宿に高層ビルが建つと、なぜ中野区のテレビが映りにくくなった？",
        sub="東京都新宿区と中野区 ｜ 昭和",
        head="なぜ映らない？",
        lines=[
            ("新宿に高いビルが建つと、なぜ、中野区のテレビが映りにくくなった？", "新宿に高層ビル|なぜ中野区が？", "絵は模式図"),
            ("東京タワーから来る電波を、新宿の高層ビルが、さえぎったからです。", "東京タワーの電波を|ビルがさえぎる", C_PREF),
            ("当時の国会では、影響は15万4千世帯と、紹介されました。", "1981年の国会で|15万4千世帯", "1981年6月3日 衆議院逓信委員会"),
            ("中野区では、およそ半分にあたる、6万5千世帯でした。", "中野区では|およそ半分", "1981年6月3日 衆議院逓信委員会"),
            ("1972年の国会でも、細長い影の心配が、出ていました。", "1972年の国会で|帯のような影", f"1972年5月24日 衆議院の会議録 ／ {C_PREF}"),
            ("東京のテレビの電波は、2013年に、どこから送るようになったでしょうか？", "2013年に電波は|どこへ移った？", "絵は模式図"),
        ],
        basis=["映らない所", "映らない所 (新宿の超高層ビル群の障害)、地図の位置", "映らない所 15 万 4 千世帯 (NHK の調査として紹介)", "映らない所 中野区は約半数の 6 万 5,300 世帯", "映らない所 1972-05-24「非常に長い帯状の難視聴地帯」", "東京スカイツリーへ 2013-05-31"],
        note="スカイツリーを建てた理由は、新宿のビルだけではない。答えの回を作るときも、そう言わない",
        description=f"""東京タワーから中野区へ向かう線の上に、新宿の高層ビルが並んでいます。1981年6月3日の衆議院逓信委員会では、NHKの調査として、新宿の超高層ビル群による受信の障害が15万4千世帯、中野区では約半数の6万5300世帯と紹介されました。1972年の国会でも、中野や杉並に「非常に長い帯状の難視聴地帯」ができる、という心配が出ていました。

影の帯は、位置と向きを示す目安で、当時の調査の範囲ではありません。

出典・素材
1981年の質問　国会会議録検索システム https://kokkai.ndl.go.jp/txt/109404816X01219810603/116
1972年の質問　国会会議録検索システム https://kokkai.ndl.go.jp/txt/106804816X01819720524/77
{S_PREF}""",
    ),
}


@lru_cache(1)
def mesh():
    """人が住むメッシュを 0.01 度の升にまとめ、2 つの高さで見通せる人の割合を置く。"""
    if not DATA.exists():
        import duckdb

        q = duckdb.sql(f"""select floor((lon-138)/0.01)::int x, floor((lat-34.5)/0.01)::int y, sum(pop) p,
            coalesce(sum(pop) filter (m_tt300>=0),0) hi, coalesce(sum(pop) filter (m_tt173>=0),0) lo
            from '{SRC}' where lon between 138 and 141.2 and lat between 34.5 and 37.4 and pop>0 group by 1,2""").fetchnumpy()
        DATA.parent.mkdir(parents=True, exist_ok=True)
        tmp = DATA.with_suffix(f".{id(q)}.npz")
        np.savez_compressed(tmp, **{k: np.asarray(v, "f4") for k, v in q.items()})
        tmp.replace(DATA)
    z = np.load(DATA)
    return {k: z[k] for k in z.files}


def people(a, cam, which, color=MINT, q=1.0, less=None):
    """見通せる人が住む升を塗る。less を渡すと、塔が低いと消える升をその色にする。"""
    z = mesh()
    p0 = xy(cam, np.stack([138 + z["x"] * 0.01, 34.5 + (z["y"] + 1) * 0.01], 1))
    p1 = xy(cam, np.stack([138 + (z["x"] + 1) * 0.01, 34.5 + z["y"] * 0.01], 1))
    t = xy(cam, TT)
    on = z[which] / z["p"] > 0.5
    d = np.hypot(*(p0 - t).T)
    for (x0, y0), (x1, y1), s, low, dd in zip(p0, p1, on, z["lo"] / z["p"] > 0.5, d):
        if s and dd < 1500 * q and -10 < x0 < 1090 and -10 < y0 < 1090:
            a[max(int(y0), 0) : max(int(y1) + 1, 0), max(int(x0), 0) : max(int(x1) + 1, 0)] = rgb(less if less and not low else color)


def tower(a, x, y, h, color=RED, u=None):
    """東京タワー。y は足もと。u を渡すと、頂上から電波の輪が出る。"""
    w = h * 0.2
    f = lambda k: w * (1 - k) ** 1.9 + h * 0.012  # noqa: E731
    k = np.linspace(0, 0.78, 14)
    t = max(3, round(h / 55))
    for s in (-1, 1):
        line(a, [(x + s * f(i), y - h * i) for i in k], color, t, halo=False)
    for i in range(12):
        c = color if i % 4 < 2 else WHITE
        for s in (-1, 1):
            line(a, [(x + s * f(k[i]), y - h * k[i]), (x - s * f(k[i + 1]), y - h * k[i + 1])], c, max(2, t // 2), halo=False)
    for p, ww in ((0.38, 1.7), (0.68, 2.2)):
        box(a, x - f(p) * ww, y - h * (p + 0.045), x + f(p) * ww, y - h * p, WHITE)
    line(a, [(x, y - h * 0.76), (x, y - h)], WHITE, t, halo=False)
    if u is not None:
        for i in range(3):
            g = (u * 2.5 + i / 3) % 1
            c = mix(MINT, BG, g)
            for s in (-1, 1):
                m = np.linspace(-0.6, 0.6, 20)
                line(a, [(x + s * (30 + 150 * g) * math.cos(v), y - h + (30 + 150 * g) * math.sin(v)) for v in m], c, 9, halo=False)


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


def tower_reach(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 850, 1080, 1080, "#2c3a36")
        tower(a, 210, 852, 700, u=u)
        q = seg(u, 0.05, 0.6)
        x = 420 + 500 * q
        line(a, [(215, 160), (x, 770)], MINT, 10, dash=DASH)
        house(a, min(x, 890), 852, 0.8)
        ask(a, 690, 330, 400, WHITE, 1, u)
        put(a, 490, 960, "何キロ先？", 150, WHITE)
        return a
    if j in (1, 2):
        c0 = fit(138.9, 34.9, 141.0, 37.25, (60, 60, 930, 1020))
        cam = drift(c0, u, 0.05)
        a = land(cam, {"福島県": "#4a4d5a"} if j == 1 else None)
        t, s = xy(cam, TT), xy(cam, (140.0578, 37.1365))
        if j == 1:
            q = seg(u, 0.05, 0.42)
            line(a, [t, t + (s - t) * max(q, 0.02)], MINT, 15)
            tower(a, t[0], t[1] + 15, 170)
            dot(a, *s, 22, MINT)
            put(a, s[0] - 40, s[1] + 20, "西郷村", 110, WHITE, seg(u, 0.35, 0.47), "r")
            put(a, 940, 930, "167km", 190, MINT, seg(u, 0.25, 0.4), "r")
            put(a, t[0] - 60, t[1] + 60, "東京タワー", 84, WHITE, 1, "r")
        else:
            people(a, cam, "hi", q=seg(u, 0, 0.45))
            tower(a, t[0], t[1] + 15, 170)
            number(a, u, 3400, "万人", y=150, size=230, form=".0f")
            put(a, 60, 1000, "緑：見通せる家のある所", 64, MINT, 1, "l")
        return a
    if j == 3:
        # 小田原駅への本当の断面
        a = blank()
        v = json.loads(PROF.read_text())["小田原駅"]
        h, D = np.maximum(np.array(v["profile_m"], float), 0), v["km"]
        d = np.linspace(0, D, len(h))
        # 丸い地球の上で、塔から見たまっすぐな線が直線になるように下げる (4/3 倍の半径)
        g = h - d * d * 1e6 / (2 * 6371000 * 4 / 3)
        X, Y = (lambda k: 130 + 740 * k / D), (lambda k: 660 - 1.0 * k)  # noqa: E731
        poly(a, [*zip(X(d), Y(g)), (X(D), Y(g[-1])), (1080, Y(g[-1])), (1080, 1080), (0, 1080), (0, Y(g[0]))], GREEN)
        q = seg(u, 0.05, 0.42)
        e, t = np.array((X(D), Y(g[-1] + 10))), np.array((X(0), Y(318)))
        i = np.argmax(np.where((d > 5) & (d < D - 1), (g - 318) / np.maximum(d, 0.1), -9e9))
        p = np.array((X(d[i]), Y(g[i])))
        line(a, [t, t + (p - t) * max(q, 0.02)], CORAL, 13)
        tower(a, 130, Y(g[0]) + 4, 335)
        house(a, e[0], e[1] + 18, 0.6)
        cross(a, *p, 42, CORAL, seg(u, 0.42, 0.52))
        if q >= 1:
            pulse(a, p, u, CORAL, 74)
        put(a, 640, 180, "丘のかげ", 180, CORAL, seg(u, 0.4, 0.52))
        put(a, 940, 1015, "小田原市", 92, WHITE, 1, "r")
        put(a, 60, 1020, "高さを強調した断面", 46, WHITE, 1, "l")
        put(a, 60, 760, "東京タワー", 76, WHITE, 1, "l")
        return a
    if j == 4:
        a = blank()
        n = 1000
        q = seg(u, 0.0, 0.4)
        for i in range(n):
            x, y = 75 + 22.2 * (i % 40), 300 + 25.5 * (i // 40)
            if i < n * q:
                box(a, x - 7, y - 8, x + 7, y + 8, "#4a4d5a" if i != 534 else MINT)
        put(a, 490, 130, "千人に1人", 175, MINT, seg(u, 0.05, 0.2))
        if u > 0.35:
            pulse(a, (75 + 22.2 * 14, 300 + 25.5 * 13), u, MINT, 52)
        note(a, "小田原市で、東京タワーを見通せる人", 60, 985)
        return a
    a = blank()
    box(a, 0, 850, 1080, 1080, "#2c3a36")
    h = 380 + 160 * math.cos(u * 9)
    tower(a, 250, 852, 700, "#4a4d5a")
    tower(a, 250, 852, h, u=u)
    for i in range(5):
        person(a, 560 + 95 * i, 960, 0.95, MINT if i < 1 + 4 * (h - 220) / 320 else GREY)
    ask(a, 720, 400, 430, WHITE, 1, u)
    return a


def half_tower(j, u):
    if j in (0, 1):  # 数字と地図の形が一緒に動く冒頭 (moving.py)
        return tower_height(j, u, tower)
    if j == 0:
        a = blank()
        box(a, 0, 900, 1080, 1080, "#2c3a36")
        k = 760 / 333
        tower(a, 270, 902, 760, "#4a4d5a" if u > 0.3 else RED)
        q = seg(u, 0.1, 0.35)
        if q > 0:
            tower(a, 270, 902, 760 - (760 - 173 * k) * q, u=u)
        put(a, 940, 760, "173m", 200, RED, seg(u, 0.2, 0.35), "r")
        ask(a, 700, 380, 430, WHITE, 1, u)
        put(a, 270, 985, "東京タワー", 100, WHITE)
        return a
    if j in (1, 2):
        wide, near = fit(138.75, 34.95, 140.95, 36.95, (30, 190, 950, 1010)), fit(139.35, 35.55, 140.4, 36.85, (60, 190, 930, 1010))
        cam = drift(wide if j == 1 else move(wide, near, seg(u, 0, 0.3)), u, 0.05)
        a = land(cam)
        people(a, cam, "hi", less=CORAL if j == 2 or u > 0.2 else MINT)
        t = xy(cam, TT)
        tower(a, t[0], t[1] + 15, 130)
        if j == 1:
            box(a, 0, 0, 1080, 215, BG)
            number(a, u, 380, "万人減る", y=110, size=200, color=CORAL, unit_size=110)
            put(a, 60, 1000, "色が変わる：見通せなくなる所", 60, CORAL, 1, "l")
        else:
            n = xy(cam, (139.8836, 36.5551))
            box(a, 0, 0, 1080, 215, BG)
            put(a, 60, 110, "88％", 170, MINT, 1, "l")
            arrow(a, (440, 115), (590, 115), WHITE, 18, seg(u, 0.25, 0.4))
            put(a, 940, 110, "1％", 210, CORAL, seg(u, 0.35, 0.48), "r")
            put(a, n[0], n[1] - 95, "宇都宮市", 104, WHITE)
            pulse(a, n, u, WHITE, 62)
        return a
    if j == 3:
        a = blank()
        R = 1500
        c = np.array((170.0, 780 + R))
        f = lambda deg, h=0: c + np.array((math.sin(math.radians(deg)), -math.cos(math.radians(deg)))) * (R + h)  # noqa: E731
        poly(a, [*[f(k) for k in np.linspace(-15, 40, 120)], (1080, 1080), (0, 1080)], GREEN)
        lo = 1 - seg(u, 0.1, 0.4)
        h = 230 + 300 * lo
        tower(a, *f(0), 530, "#4a4d5a")
        tower(a, *f(0), h)
        top = f(0, h)
        # 塔の先から丸い地面にふれる線
        k = math.degrees(math.acos(R / (R + h)))
        g = f(k)
        end = g + (g - top) / np.hypot(*(g - top)) * 900
        line(a, [top, end], MINT, 11)
        e = f(28.5)
        house(a, e[0] - 10, e[1] + 12, 0.75, HIGH, MINT if k > 28 else CORAL)
        put(a, 640, 160, "塔が低いと", 120, WHITE)
        put(a, 640, 310, "かげに入る", 140, CORAL, seg(u, 0.35, 0.48))
        for i in range(3):
            b = f(7 + 6 * i)
            house(a, b[0] - 6, b[1] + 8, 0.5, WHITE if int(u * 12) % 3 == i else HIGH, MINT)
        note(a, "模式図。丸みを強調", 60, 1015)
        return a
    if j == 4:
        a = blank()
        box(a, 0, 900, 1080, 1080, "#2c3a36")
        k = 800 / 634
        q = seg(u, 0.02, 0.4)
        tower(a, 200, 902, 333 * k)
        x, h = 470, 634 * k * max(q, 0.03)
        poly(a, [(x - 44, 900), (x + 44, 900), (x + 17, 900 - h * 0.74), (x - 17, 900 - h * 0.74)], ICE)
        for p, w in ((0.55, 40), (0.7, 32)):
            box(a, x - w, 900 - h * (p + 0.035), x + w, 900 - h * p, WHITE)
        line(a, [(x, 900 - h * 0.72), (x, 900 - h)], WHITE, 13, halo=False)
        for i in range(3):
            g = (u * 2.5 + i / 3) % 1
            ring(a, x, 900 - h, 20 + 120 * g, mix(MINT, BG, g), 8)
        put(a, 780, 400, "＋350", 170, MINT, seg(u, 0.35, 0.48))
        put(a, 780, 560, "万人", 130, WHITE, seg(u, 0.35, 0.48))
        put(a, 180, 975, "東京タワー", 72, WHITE)
        put(a, 680, 975, "スカイツリー", 72, WHITE)
        return a
    a = blank()
    box(a, 0, 850, 1080, 1080, "#2c3a36")
    tower(a, 190, 852, 620, u=u)
    tv(a, 700, 850, 1.7, "#4a4d5a", 0.75, u)
    ask(a, 640, 230, 330, WHITE, 1, u)
    put(a, 490, 960, "近いのに映りにくい", 98, WHITE)
    return a


def shadow(a, cam, q, color="#8b5a5a"):
    """新宿のビルの向こうへ伸びる帯。"""
    if q <= 0:
        return
    t, s = xy(cam, TT), xy(cam, SHINJUKU)
    d = (s - t) / np.hypot(*(s - t))
    n = np.array([-d[1], d[0]])
    w = 46
    e = s + d * 640 * q
    poly(a, [s + n * w, e + n * w * 2.2, e - n * w * 2.2, s - n * w], color, 0.75)


def shinjuku_shadow(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 870, 1080, 1080, "#2c3a36")
        q = seg(u, 0.02, 0.4)
        for i, h in enumerate((420, 560, 480)):
            building(a, 130 + 125 * i, 872, 108, max(h * q, 30), "#59627a", lit=ICE)
        tv(a, 750, 870, 1.35, MINT if q < 0.6 else "#4a4d5a", 0.8 * seg(u, 0.25, 0.4), u)
        ask(a, 740, 300, 330, WHITE, 1, u)
        put(a, 255, 960, "新宿", 120, WHITE)
        put(a, 750, 960, "中野区", 120, WHITE)
        return a
    if j in (1, 4):
        cam = drift(fit(139.59, 35.625, 139.79, 35.755, (30, 180, 950, 950)), u, 0.05)
        a = land(cam)
        for w in ("新宿区", "渋谷区", "港区", "千代田区", "杉並区", "練馬区", "豊島区", "文京区", "目黒区", "世田谷区", "中央区", "板橋区", "北区", "品川区"):
            city(a, cam, "東京都", w, LAND, 1, EDGE)
        city(a, cam, "東京都", "中野区", "#2f8f78", 1, EDGE)
        if j == 4:
            city(a, cam, "東京都", "杉並区", "#2f6f60", 1, EDGE)
        t, s = xy(cam, TT), xy(cam, SHINJUKU)
        shadow(a, cam, seg(u, 0.4, 0.6) if j == 1 else seg(u, 0.05, 0.5))
        if j == 1:
            q = seg(u, 0.05, 0.4)
            line(a, [t, t + (s - t) * max(q, 0.02)], MINT, 16)
            if q >= 1:
                run(a, [t, s], u * 4 % 1, WHITE)
        for i, h in enumerate((90, 130, 105)):
            building(a, s[0] - 42 + 42 * i, s[1] + 40, 38, h, "#8f9bbb", lit=BG)
        tower(a, t[0], t[1] + 20, 190)
        put(a, t[0] + 60, t[1] + 90, "東京タワー", 84, WHITE)
        put(a, s[0] + 80, s[1] - 20, "新宿", 104, WHITE, 1, "l")
        n = xy(cam, (139.655, 35.722))
        put(a, n[0] + 20, n[1] - 30, "中野区", 104, WHITE)
        if j == 4:
            put(a, 60, 100, "帯のような影", 130, CORAL, seg(u, 0.3, 0.45), "l")
            g = xy(cam, (139.62, 35.695))
            put(a, g[0] - 40, g[1] + 40, "杉並区", 96, WHITE)
        note(a, "帯は、影の向きの目安", 60, 1025)
        return a
    if j == 2:
        a = blank()
        number(a, u, 15.4, "万世帯", y=170, size=270, form=".1f", color=CORAL)
        for i in range(12):
            x, y = 130 + 238 * (i % 4), 545 + 235 * (i // 4)
            q = seg(u, 0.04 * i, 0.04 * i + 0.08)
            tv(a, x, y, 0.68, "#4a4d5a" if q > 0.5 else MINT, 0.8 * q, u + i)
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.05, 0.5)
        for i in range(20):
            x, y = 130 + 180 * (i % 5), 370 + 165 * (i // 5)
            on = i < 10 * q
            house(a, x, y + 30, 1.0, HIGH if not on else "#6b6470", CORAL if on else MINT)
            if on and int(u * 30) % 10 == i:
                ring(a, x, y - 25, 92, WHITE, 8)
        put(a, 490, 130, "中野区の半分", 150, CORAL, seg(u, 0.1, 0.3))
        put(a, 490, 990, "6万5300世帯", 120, WHITE, seg(u, 0.3, 0.45))
        return a
    a = blank()
    box(a, 0, 870, 1080, 1080, "#2c3a36")
    tower(a, 190, 872, 560)
    q = 0.5 - 0.5 * math.cos(u * 8)
    arrow(a, (340, 480), (400 + 170 * q, 480), MINT, 22)
    ask(a, 790, 470, 480, WHITE, 1, u)
    put(a, 190, 960, "東京タワー", 74, WHITE)
    put(a, 740, 960, "どこへ？", 120, WHITE)
    return a
