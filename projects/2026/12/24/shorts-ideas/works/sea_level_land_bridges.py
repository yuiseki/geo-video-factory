"""海面が下がったときの日本地図。根拠は projects/_ideas/sea-level-land-bridges/research/findings.md。"""

from kit import *

SEA = "海の深さ：GEBCO_2026 から計算"
W, N, RES = 122.0, 50.0, 1 / 240
S_SEA = """海の底の地形　GEBCO Bathymetric Compilation Group 2026 (2026) The GEBCO_2026 Grid. doi:10.5285/4f68d5c7-45eb-f999-e063-7086abc036fa（1マス約460m。航海には使えません）"""

WORKS = {
    "sado-200m": dict(
        probe="G1",
        title="もしも海面が200m下がったら、佐渡島は本州と歩いてつながる？",
        sub="佐渡島と本州 ｜ もしもの計算",
        head="歩いて渡れる？",
        lines=[
            ("もしも海面が200メートル下がったら、佐渡島は、本州と歩いてつながる？", "200m下がったら|佐渡島は歩ける？", SEA),
            ("つながりません。どこを通っても、230メートルの海があります。", "つながらない|途中に230mの海", SEA + " ／ 模式図"),
            ("本州と四国と九州は、20メートル下がるだけで、1つの島になります。", "本州・四国・九州は|20mで1つの島", SEA + " ／ 関門海峡は国の資料"),
            ("本州と北海道も、およそ140メートル下がれば、つながります。", "本州と北海道は|約140mでつながる", SEA + " ／ 津軽海峡：青森県史など"),
            ("沖縄本島が九州とつながるのは、780メートル下がったときです。", "沖縄本島は|780mでつながる", SEA),
            ("では、日本で最初に大陸とつながるのは、どこでしょうか？", "最初に大陸と|つながるのは？", SEA),
        ],
        basis=[
            "答えの節 (本州と佐渡島 230 m)", "答えの節 (230 m、音波で測った値。佐渡市の資料は 200 m 以上)", "答えの節 (本州と四国 19 m、本州と九州 約 12〜14 m)",
            "答えの節 (津軽海峡 136 m、JR 北海道と青森県史は約 140 m)", "答えの節 (九州と奄美大島、沖縄島 780 m)", "答えの節 (北海道 約 60 m。別の回で答える)",
        ],
        note="もしもの計算で、海面が下がるという予測ではない。",
        description=f"""もしも海面が下がったら、日本の島はどうつながるのかを、海の底の地形のデータで計算しました。佐渡島と本州の間は、いちばん浅い道すじでも約230mの深さがあり、海面が200m下がっても歩いては渡れません。

本州と四国は約19m、本州と九州は12〜14m（国の資料の航路の深さ）、本州と北海道は136m（公的な資料では約140m）、九州と沖縄島は780mでつながる計算です。佐渡島のほかにも、奥尻島や伊豆大島など、200mではつながらない島があります。「もしも」の計算で、海面が下がるという予測ではありません。断面の図は模式図です。

出典・素材
{S_SEA}
関門海峡の深さ　国土交通省 関門航路事務所の記事 http://jiti.co.jp/graph/page1402/0218k
津軽海峡の深さ　青森県史 https://kenshi-archives.pref.aomori.lg.jp/il/meta_pub/G0000004txt_ARCH1-1-1-1
{S_PREF}""",
    ),
    "continent-first": dict(
        title="もしも海面が下がったら、日本で最初に大陸とつながるのはどこ？",
        sub="日本と大陸 ｜ もしもの計算",
        head="最初につながるのは？",
        lines=[
            ("もしも海面が下がったら、日本で最初に大陸とつながるのは、どこでしょうか？", "海面が下がったら|最初につながるのは？", "模式図"),
            ("北海道です。およそ60メートルで、サハリンと大陸に、つながります。", "答えは北海道|約60mで陸続き", SEA),
            ("韓国に近い九州は、およそ130メートル下がるまで、つながりません。", "韓国に近い九州は|約130m", SEA + " ／ 対馬海峡：第四紀の論文"),
            ("北海道の北の宗谷海峡は、深さが30から70メートルしかありません。", "宗谷海峡は|30〜70mと浅い", "宗谷海峡の深さ：海上保安庁 ／ 模式図"),
            ("氷河期のマンモスも、サハリンを通って、北海道へ来たと考えられています。", "マンモスも|サハリンから来た", "北海道デジタルミュージアム ／ 模式図"),
            ("では、200メートル下がっても、本州とつながらない島は、どこでしょう？", "200m下がっても|離れたままの島は？", SEA),
        ],
        basis=[
            "答えの節", "答えの節 (北海道とサハリン 58 m、サハリンと大陸はそれより浅い)、親の点検 (約 60 m と丸める)", "答えの節 (対馬と朝鮮半島 126 m、論文 130 m)、親の点検 (約 130 m と丸める)",
            "答えの節 (海上保安庁は 30〜70 m と書く)", "動物と人の証拠 (マンモス。4 万 5,000〜2 万年前にサハリンを通って来た)", "答えの節 (佐渡島 230 m。別の回で答える)",
        ],
        note="もしもの計算。対馬海峡と津軽海峡のどちらが先に閉じるかは言わない。",
        description=f"""もしも海面が下がったら、日本のどこが最初に大陸とつながるのかを、海の底の地形のデータで計算しました。北海道は約60mで、サハリンを通って大陸とつながります。九州や本州がつながるのは、約130m下がったときです。

計算の値は、北海道とサハリンの間が58m、対馬と朝鮮半島の間が126mです。どちらも海の底の深さに推定の値が多いので、丸めて言いました。対馬海峡は、論文では約130mとされています。氷河期の地面の上下は、計算に入れていません。「もしも」の計算で、海面が下がるという予測ではありません。

出典・素材
{S_SEA}
宗谷海峡の深さ　海上保安庁 https://www1.kaiho.mlit.go.jp/KAN1/soudan/kaikyo.html
対馬海峡の深さ　Oba ほか 1991 https://doi.org/10.1029/91PA00560
マンモスの道　北海道デジタルミュージアム https://hokkaido-digital-museum.jp/hokkaido/nature
{S_PREF}""",
    ),
}


@lru_cache(1)
def depth():
    """いまの陸を 0、海を深さ (m) にした格子。1 度目だけ GEBCO から切り出す。"""
    f = HERE / "out/data/sea-level-land-bridges-depth.npy"
    if not f.exists():
        import rasterio
        from rasterio.windows import from_bounds

        g = REPO / "tmp/.cache/sea-level-land-bridges/gebco"
        read = []
        for name in ("elev", "tid"):
            with rasterio.open(g / f"{name}.tif") as s:
                read.append(s.read(1, window=from_bounds(W, 23.0, 150.0, N, s.transform)))
        d = np.where(read[1] == 0, 0, np.maximum(1, -read[0].astype(int))).astype(np.int16)
        f.parent.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(f".{id(d)}.npy")
        np.save(tmp, d)
        tmp.replace(f)
    return np.load(f, mmap_mode="r")


@lru_cache(4)
def tone():
    return np.array([rgb(LAND), rgb(BROWN), rgb(BG), rgb("#20323d")], np.uint8)


def sea(cam, level):
    """海面を level m 下げた地図。灰はいまの陸、茶は海の底が陸になった所。"""
    d = depth()
    # カメラの逆算: 経度は 1 次、緯度は細かい表から引く
    x0, x1 = xy(cam, [(130, 36), (140, 36)])[:, 0]
    px = (np.arange(1620) + 0.5) / 1.5
    lon = 130 + (px - x0) * 10 / (x1 - x0)
    la = np.linspace(20, 58, 4000)
    yy = xy(cam, np.stack([np.full(4000, 135.0), la], 1))[:, 1]
    lat = np.interp(px, yy[::-1], la[::-1])
    ix = np.clip(((lon - W) / RES).astype(int), 0, d.shape[1] - 1)
    iy = np.clip(((N - lat) / RES).astype(int), 0, d.shape[0] - 1)
    v = np.asarray(d[iy[0] : iy[-1] + 1])[iy - iy[0]][:, ix]
    k = np.where(v == 0, 0, np.where(v <= level, 1, 3))
    return cv2.resize(tone()[k], (1080, 1080), interpolation=cv2.INTER_AREA).copy()


def meter(a, level, top=180, bottom=900, full=250, x=900):
    """右の物差し。海面が何 m 下がったか。"""
    line(a, [(x, top), (x, bottom)], GREY, 12, halo=False)
    y = top + (bottom - top) * min(level / full, 1)
    line(a, [(x, y), (x, bottom)], ICE, 26, halo=False)
    poly(a, [(x - 22, y), (x - 66, y - 26), (x - 66, y + 26)], WHITE)


SADO = fit(137.75, 36.95, 139.65, 38.55, (30, 60, 950, 1020))
ALL = fit(127.8, 30.3, 146.5, 46.6, (30, 60, 950, 1030))


def sado_200m(j, u):
    if j == 0:
        q = seg(u, 0.05, 0.9)
        cam = drift(SADO, u, 0.05)
        a = sea(cam, 200 * q)
        city(a, cam, "新潟県", "佐渡市", MINT)
        put(a, 60, 320, "佐渡島", 120, MINT, 1, "l")
        put(a, 700, 900, "本州", 120, WHITE)
        put(a, 60, 110, f"海面 −{200 * q:.0f}m", 130, ICE, 1, "l")
        ask(a, *xy(cam, (138.72, 37.86)), 260, CORAL, seg(u, 0.35, 0.5), u)
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0, 0.35)
        x = np.array([0, 150, 260, 420, 560, 700, 830, 1080])
        y = np.array([250, 250, 420, 690, 905, 720, 420, 250])
        t = np.linspace(0, 1080, 300)
        g = np.interp(t, x, y)
        g = np.convolve(np.pad(g, 12, "edge"), np.ones(25) / 25, "valid")
        s = 300 + 520 * q
        waves(a, s, u, WATER, 9, 1080)
        poly(a, np.vstack([np.stack([t, g], 1), [(1080, 1080), (0, 1080)]]), BROWN)
        poly(a, np.vstack([np.stack([t[t < 150], g[t < 150] - 0], 1), [(150, 330), (0, 330)]]), MINT)
        put(a, 40, 160, "佐渡島", 100, MINT, 1, "l")
        put(a, 940, 160, "本州", 100, WHITE, 1, "r")
        line(a, [(150, 300), (900, 300)], GREY, 7, dash=DASH, halo=False)
        put(a, 500, 480, f"海面 −{200 * q:.0f}m", 92, ICE)
        put(a, 500, 985, "深さ230m", 160, WHITE, seg(u, 0.4, 0.55))
        pulse(a, (548, s + 24), u, CORAL, 60)
        note(a, x=950, y=600, anchor="r")
        return a
    if j == 2:
        cam = drift(fit(129.3, 31.0, 137.2, 36.2, (30, 130, 950, 1000)), u, 0.05)
        q = seg(u, 0.1, 0.5)
        a = sea(cam, 20 * q)
        put(a, 60, 120, f"−{20 * q:.0f}m", 190, ICE, 1, "l")
        for name, p in (("本州", (134.3, 35.05)), ("四国", (133.5, 33.7)), ("九州", (131.05, 32.7))):
            put(a, *xy(cam, p), name, 100, MINT if q == 1 else WHITE)
        put(a, 640, 900, "1つの島", 150, MINT, seg(u, 0.55, 0.68))
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.05, 0.5)
        s = 330 + 470 * q
        waves(a, s, u, WATER, 9)
        t = np.linspace(0, 1080, 200)
        g = 330 + 470 * np.clip(np.sin(np.clip((t - 210) / 660, 0, 1) * math.pi), 0, 1) ** 0.6
        poly(a, np.vstack([np.stack([t, g - 40], 1), [(1080, 1080), (0, 1080)]]), BROWN)
        box(a, 0, 260, 210, 330, LAND)
        box(a, 870, 260, 1080, 330, LAND)
        put(a, 40, 85, "本州", 100, WHITE, 1, "l")
        put(a, 940, 85, "北海道", 100, WHITE, 1, "r")
        w = seg(u, 0.5, 0.98)
        x = 150 + 720 * w
        person(a, x, float(np.interp(x, t, g)) - 42, 1.1, MINT)
        put(a, 500, 880, "約140m", 190, ICE, seg(u, 0.3, 0.45))
        note(a, x=60, y=1040)
        return a
    if j == 4:
        a = blank()
        rows = (("四国", 20, MINT), ("北海道", 140, MINT), ("佐渡島", 230, ICE), ("沖縄本島", 780, CORAL))
        top, k = 190, 0.92
        line(a, [(40, top), (940, top)], ICE, 9, halo=False)
        for i, (name, v, c) in enumerate(rows):
            q = seg(u, 0.02 + 0.1 * i, 0.12 + 0.12 * i)
            x = 150 + 225 * i
            box(a, x - 75, top, x + 75, top + max(v * k * q, 4), c)
            put(a, x, 100, name, 60, WHITE)
            if i < 3:
                put(a, x, top + v * k + 70, f"{v}m", 80, c, seg(q, 0.7, 1))
        put(a, 500, 960, "780m", 210, CORAL, seg(u, 0.45, 0.58))
        y = top + 780 * k * seg(u, 0.5, 1)
        dot(a, 825, y, 24, WHITE)
        return a
    cam = drift(ALL, u, 0.06)
    a = sea(cam, 45 * seg(u, 0, 1))
    put(a, 60, 120, "大陸", 120, WHITE, 1, "l")
    for i, (x, y) in enumerate([(142.0, 45.6), (128.9, 35.0), (130.9, 32.4)]):
        put(a, *xy(cam, (x, y)), "？", 190, (MINT, CORAL, ICE)[i], 1 if int(u * 9) % 3 == i or u > 0.9 else 0.35)
    put(a, 650, 1000, "どこが最初？", 100, WHITE, seg(u, 0.2, 0.32))
    return a


NORTH = fit(138.6, 42.2, 146.0, 48.6, (20, 40, 960, 1050))
KOREA = fit(127.2, 32.3, 132.2, 36.6, (20, 40, 960, 1050))


def mammoth(a, x, y, s=1.0, color=BROWN, t=0.0):
    for i, dx in enumerate((-95, -45, 55, 105)):
        k = 12 * math.sin(t + i * 1.7)
        line(a, [(x + dx * s, y - 120 * s), (x + (dx + k) * s, y)], color, int(38 * s), halo=False)
    e = lambda cx, cy, rx, ry: [(x + (cx + rx * math.cos(q)) * s, y + (cy + ry * math.sin(q)) * s) for q in np.linspace(0, 6.283, 50)]  # noqa: E731
    poly(a, e(0, -185, 155, 100), color)
    poly(a, e(-20, -255, 75, 60), color)
    poly(a, e(150, -240, 72, 80), color)
    line(a, [(x + 205 * s, y - 225 * s), (x + 232 * s, y - 130 * s), (x + 215 * s, y - 50 * s)], color, int(30 * s), halo=False)
    q = np.linspace(0.2, 2.5, 20)
    line(a, np.stack([x + (225 + 62 * np.sin(q)) * s, y + (-120 - 62 * np.cos(q)) * s], 1), HIGH, int(16 * s), halo=False)
    dot(a, x + 172 * s, y - 262 * s, 8 * s, WHITE, 0)
    poly(a, e(112, -225, 30, 48), mix(color, BG, 0.3))


def continent_first(j, u):
    if j == 0:
        a = blank()
        waves(a, 560 + 230 * u, u, WATER, 10)
        poly(a, [(0, 500), (230, 500), (330, 620), (430, 900), (560, 900), (640, 620), (720, 500), (1080, 500), (1080, 1080), (0, 1080)], BROWN)
        box(a, 0, 480, 230, 510, GREEN)
        box(a, 720, 480, 1080, 510, GREEN)
        put(a, 60, 400, "大陸", 120, WHITE, 1, "l")
        put(a, 930, 400, "日本", 120, WHITE, 1, "r")
        put(a, 490, 110, "海面が下がったら", 108, ICE)
        arrow(a, (490, 520), (490, 540 + 230 * u), ICE, 16)
        ask(a, 490, 330, 230, CORAL, 1, u)
        note(a, x=60, y=1030)
        return a
    if j == 1:
        q = seg(u, 0.05, 0.5)
        cam = drift(move(ALL, NORTH, seg(u, 0, 0.3)), u, 0.04)
        a = sea(cam, 60 * q)
        pref(a, cam, "北海道", MINT)
        put(a, 60, 120, f"−{60 * q:.0f}m", 190, ICE, 1, "l")
        g = seg(u, 0.3, 0.42)
        put(a, *xy(cam, (142.9, 43.35)), "北海道", 120, WHITE, g)
        put(a, 940, 330, "サハリン", 90, WHITE, g, "r")
        arrow(a, xy(cam, (142.1, 45.2)), xy(cam, (142.5, 46.9)), CORAL, 18, seg(u, 0.55, 0.85))
        return a
    if j == 2:
        cam = drift(KOREA, u, 0.05)
        q = seg(u, 0.05, 0.5)
        a = sea(cam, 128 * q)
        put(a, *xy(cam, (128.55, 35.9)), "韓国", 110, WHITE)
        put(a, *xy(cam, (130.95, 33.45)), "九州", 110, WHITE)
        put(a, *xy(cam, (129.75, 34.35)), "対馬", 84, WHITE, 1, "l")
        put(a, 60, 960, "約130m" if q == 1 else f"−{130 * q:.0f}m", 190, ICE, 1, "l")
        return a
    if j == 3:
        a = blank()
        waves(a, 330, u, WATER, 10)
        t = np.linspace(0, 1080, 300)
        d = np.interp(t, [0, 170, 300, 450, 600, 760, 900, 1080], [-40, -40, 60, 130, 175, 110, -40, -40])
        d = np.convolve(np.pad(d, 12, "edge"), np.ones(25) / 25, "valid")
        poly(a, np.vstack([np.stack([t, 330 + d * 1.6], 1), [(1080, 1080), (0, 1080)]]), BROWN)
        put(a, 40, 180, "北海道", 100, MINT, 1, "l")
        put(a, 940, 180, "サハリン", 100, WHITE, 1, "r")
        ship(a, 260 + 480 * u, 334 + 5 * math.sin(u * 26), 0.8)
        put(a, 500, 740, "30〜70m", 200, ICE, seg(u, 0.35, 0.5))
        put(a, 500, 920, "宗谷海峡", 110, WHITE)
        note(a, x=60, y=1030)
        return a
    if j == 4:
        a = blank()
        box(a, 0, 780, 1080, 1080, HIGH)
        for i in range(26):
            x = (i * 197 - u * 260 * (1 + i % 3)) % 1080
            dot(a, x, (i * 131 + u * 620) % 760 + 10, 6 + i % 4, WHITE, 0)
        mountain(a, 200, 780, 520, 250, GREY, True)
        mammoth(a, 760 - 430 * u * 0.55, 830, 1.35, BROWN, u * 40)
        mammoth(a, 300 - 200 * u * 0.55, 800, 0.62, BROWN, u * 44 + 1)
        put(a, 490, 110, "マンモスの道", 130, WHITE)
        put(a, 490, 950, "サハリン → 北海道", 98, WHITE, seg(u, 0.35, 0.5))
        return a
    cam = drift(fit(128.0, 31.0, 142.5, 41.5, (30, 60, 950, 1030)), u, 0.05)
    a = sea(cam, 200 * seg(u, 0, 0.5))
    put(a, 60, 120, f"−{200 * seg(u, 0, 0.5):.0f}m", 190, ICE, 1, "l")
    ask(a, 560, 700, 420, CORAL, seg(u, 0.1, 0.25), u)
    put(a, 60, 960, "離れたままの島", 110, WHITE, seg(u, 0.35, 0.5), "l")
    return a
