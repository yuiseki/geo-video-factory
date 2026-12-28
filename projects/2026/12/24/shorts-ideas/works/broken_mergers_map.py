"""実現しなかった合併。根拠は projects/_ideas/broken-mergers-map/research/findings.md。"""

import csv

from kit import *
from moving import merger_count

C_KM = "面積：平成12年国勢調査 ／ 協議会：総務省の一覧"
C_CALC = "総務省の合併協議会の一覧から計算"
S_MER = """合併の話し合いの会（法定協議会）　総務省「合併協議会設置の状況」 https://www.soumu.go.jp/gapei/gapei3.html
面積　総務省統計局「平成12年国勢調査」（e-Stat）
2000年の市町村の形　国土数値情報（行政区域）を加工"""

WORKS = {
    "widest-city": dict(
        probe="G3",
        title="もしも実現しなかった合併が全部まとまっていたら、日本一広い市は？",
        sub="平成の合併 ｜ もしもの計算",
        head="日本一広い市は？",
        lines=[
            ("もしも、実現しなかった合併が全部まとまっていたら、日本一広い市は？", "合併が全部できたら|日本一広い市は？", "模式図"),
            ("北海道の釧路市で、広さは、およそ2960平方キロです。", "答えは釧路市|約2960平方km", C_KM),
            ("いまの日本一は、岐阜県の高山市。およそ2180平方キロ。", "いまの日本一は|岐阜県の高山市", C_KM),
            ("もしもの釧路市は、神奈川県を全部合わせたよりも、広くなります。", "もしもの釧路市は|神奈川県より広い", C_KM),
            ("実際の釧路市は、阿寒ちょうと音別ちょうの、2つの町と一緒になりました。", "実際は|阿寒町と音別町と", C_KM),
            ("では、全部の合併がまとまっていたら、日本の市町村は、いくつになる？", "全部まとまったら|市町村はいくつ？", C_CALC),
        ],
        basis=[
            "数え方の決まり、B 節", "C 節 (2,961 km2。釧路市、釧路町、白糠町、阿寒町、音別町、鶴居村)。what_if.csv で足し直して 2,960.6", "C 節と親の点検 (高山市 2,179.35 km2)",
            "C 節 (神奈川県 2,415 km2)", "councils.csv (2005-01-31 設置の釧路市・阿寒町・音別町が「実現」)、what_if.csv の今の市町村名", "B 節 (1,382。別の回で答える)",
        ],
        note="面積は 2000 年の国勢調査の表の値。国土地理院の公表値とは少しずれる。",
        description=f"""平成の合併で、話し合いの会ができたのに、その顔ぶれでは実現しなかった組み合わせが、もしも全部まとまっていたら、日本でいちばん広い市はどこになるのかを計算しました。答えは、釧路市、釧路町、阿寒町、鶴居村、白糠町、音別町の組で、約2,961km2です。いまの1位の高山市は約2,179km2です。

国の一覧に載った法定協議会だけを数えました。同じ街が2つ以上の組に入っていた時は、数の多い組を先に置いています。面積は2000年の国勢調査の表の値で、国土地理院の値とは少し違います。「もしも」の計算で、合併したほうがよかったという意味ではありません。

出典・素材
{S_MER}
{S_PREF}""",
    ),
    "how-many-cities": dict(
        title="もしも実現しなかった合併が全部まとまっていたら、市町村はいくつ？",
        sub="平成の合併 ｜ 全国の市町村",
        head="市町村はいくつ？",
        lines=[
            ("もしも、実現しなかった合併が全部まとまっていたら、市町村はいくつになる？", "合併が全部できたら|市町村はいくつ？", C_CALC + " ／ 形：国土数値情報"),
            ("1382です。いまより、336も少なくなります。", "1718が|1382に減る", C_CALC + " ／ 形：国土数値情報"),
            ("合併を話し合う会は、国の一覧に、899もありました。", "話し合いの会は|全国で899", C_CALC),
            ("そのうち614の会は、話し合った顔ぶれのとおり、1つになりました。", "614の会は|1つになった", C_CALC),
            ("埼玉県では、63ある市町村が、39まで減る計算です。", "埼玉県は|63から39に", C_CALC + " ／ 形：国土数値情報"),
            ("あなたの街には、合併の話が、あったでしょうか？", "あなたの街にも|合併の話は？", C_PREF),
        ],
        basis=[
            "数え方の決まり", "B 節 (1,718 から 1,382、336 減)。what_if.csv で数え直した", "A 節 (899)。councils.csv で数え直した", "A 節 (614)", "B 節 (埼玉県 63 から 39)。what_if.csv で数え直した", "I 節",
        ],
        note="1,718 は、東京 23 区と北方領土の村を入れない市町村の数。",
        description=f"""平成の合併では、合併を話し合う会（法定協議会）が、国の一覧に899載りました。そのうち614は、いま1つの市町村にまとまっています。実現しなかった組み合わせも全部まとまっていたら、市町村の数は1,718から1,382に減る計算です。

一覧に載っていない会は数えていません。同じ街が2つ以上の組に入っていた時は、数の多い組を先に置いています。置く順番を変えると、答えは1,382から1,406の間で動きます。東京23区は市町村に数えていません。「もしも」の計算で、合併したほうがよかったという意味ではありません。

出典・素材
{S_MER}
{S_PREF}""",
    ),
}


@lru_cache(1)
def geo():
    """2000 年の形: 釧路の組、高山市になった組、埼玉県の「もしも」の組といまの市町村。1 度目だけ作る。"""
    f = HERE / "out/data/broken-mergers-map-shapes.json"
    if not f.exists():
        import geopandas as gpd
        import shapely

        g = gpd.read_parquet(REPO / "tmp/.cache/broken-mergers-map/muni2000.parquet")
        g = g.to_crs(4326) if g.crs else g
        w = list(csv.DictReader((IDEAS / "broken-mergers-map/trial/out/what_if.csv").open()))
        by = {c: list(p) for c, p in g.groupby("old_code").geometry}

        def merge(codes, tol):
            z = shapely.union_all([shapely.make_valid(q) for c in codes for q in by[c]]).buffer(0.0004).buffer(-0.0004)
            ps = [q for q in getattr(z, "geoms", [z]) if q.geom_type == "Polygon" and q.area > 2e-5]
            return [np.asarray(shapely.simplify(q, tol).exterior.coords)[:, :2].round(5).tolist() for q in ps]

        def group(rows, key):
            got = {}
            for r_ in rows:
                got.setdefault(r_[key], []).append(r_["old_code"])
            return got

        sai = [r_ for r_ in w if r_["pref"] == "埼玉県"]
        names = {r_["old_code"]: r_["old_name"] for r_ in w}
        out = dict(
            kushiro={names[c]: merge([c], 0.001) for c in group(w, "unit")["新47"]},
            takayama=merge(next(v for k, v in group(w, "now_name").items() if k == "高山市"), 0.001),
            now=[merge(v, 0.0006) for v in group(sai, "now_code").values()],
            what=[merge(v, 0.0006) for v in group(sai, "unit").values()],
            new=[k.startswith("新") for k in group(sai, "unit")],
        )
        assert len(out["now"]) == 63 and len(out["what"]) == 39
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(out, ensure_ascii=False))
    return json.loads(f.read_text())


def flat(gs):
    return [np.array(g) for g in gs]


def kushiro(only=None):
    return [np.array(q) for n, g in geo()["kushiro"].items() if only is None or n in only for q in g]


EASTH = fit(142.9, 42.5, 145.9, 44.4, (30, 170, 950, 960))


def side(a, geoms, x, y, k, color, q=1.0):
    """形を、1 km を k px で、x, y を真ん中に置く。"""
    b = bounds(geoms)
    c, m = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), math.cos(math.radians((b[1] + b[3]) / 2))
    for g in geoms:
        poly(a, (g - c) * [111.2 * m * k, -111.2 * k] + [x, y], color, q)


def widest_city(j, u):
    if j == 0:
        a = blank()
        q = 0.5 - 0.5 * math.cos(u * 9)
        for i in range(3):
            for k in range(3):
                x, y = 490 + (i - 1) * (190 + 50 * q), 640 + (k - 1) * (190 + 50 * q)
                box(a, x - 92, y - 92, x + 92, y + 92, MINT if (i + k) % 2 else mix(MINT, BG, 0.35))
        put(a, 490, 110, "日本一広い市は？", 110, WHITE)
        ask(a, 490, 640, 420, WHITE, 1, u)
        note(a, x=60, y=1035)
        return a
    if j == 1:
        cam = drift(EASTH, u, 0.05)
        a = land(cam)
        for i, (n, g) in enumerate(geo()["kushiro"].items()):
            rings_on(a, cam, flat(g), MINT, seg(u, 0.03 + 0.05 * i, 0.1 + 0.05 * i), "#2f8f78" if u < 0.5 else MINT, 4)
        put(a, *xy(cam, (144.15, 43.13)), "釧路市", 130, WHITE)
        put(a, 490, 100, "もしもの合併", 100, WHITE)
        put(a, 490, 950, f"約{2960 * max(seg(u, 0.05, 0.48), 0.02):,.0f}km²", 155, MINT)
        return a
    if j == 2:
        cam = drift(look("岐阜県", area=(60, 200, 930, 1000)), u, 0.05)
        a = land(cam, {"岐阜県": GREY})
        rings_on(a, cam, flat(geo()["takayama"]), CORAL, seg(u, 0.0, 0.15))
        put(a, *xy(cam, (137.25, 36.15)), "高山市", 130, WHITE)
        put(a, 490, 100, "いまの日本一", 110, WHITE)
        put(a, 490, 950, f"約{2180 * max(seg(u, 0.05, 0.48), 0.02):,.0f}km²", 155, CORAL)
        return a
    if j == 3:
        a = blank()
        k = 5.6
        q = seg(u, 0.05, 0.3)
        kan = [g for g in shapes("prefs-fine")["神奈川県"][:1]]
        side(a, kushiro(), 250, 440, k * (1 + 0.03 * u), MINT)
        side(a, kan, 720, 440, k, ICE, q)
        put(a, 250, 130, "釧路市", 110, MINT)
        put(a, 720, 130, "神奈川県", 100, ICE)
        put(a, 250, 810, "約2960", 130, WHITE)
        put(a, 720, 810, "約2420", 130, WHITE, q)
        put(a, 490, 960, "km²（同じ縮尺）", 84, WHITE)
        if u > 0.45:
            g = kushiro()
            b = bounds(g)
            c, m = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), math.cos(math.radians((b[1] + b[3]) / 2))
            for r_ in g:
                line(a, (r_ - c) * [111.2 * m * k, -111.2 * k] + [250 + 470 * seg(u, 0.5, 0.95), 440], WHITE, 6, halo=False)
        return a
    if j == 4:
        cam = drift(EASTH, u, 0.05)
        a = land(cam)
        q = seg(u, 0.05, 0.3)
        rings_on(a, cam, kushiro(), mix(MINT, BG, 0.6), 1 - 0.6 * q, EDGE, 4)
        for i, n in enumerate(("釧路市", "阿寒町", "音別町")):
            rings_on(a, cam, kushiro((n,)), CORAL, seg(u, 0.08 * i, 0.12 + 0.12 * i))
        put(a, *xy(cam, (144.05, 43.42)), "阿寒町", 88, WHITE, seg(u, 0.1, 0.2))
        put(a, *xy(cam, (143.75, 42.98)), "音別町", 88, WHITE, seg(u, 0.2, 0.3), "r")
        put(a, *xy(cam, (144.5, 42.85)), "釧路市", 100, WHITE)
        put(a, 490, 110, "実際の釧路市", 120, CORAL)
        put(a, 490, 960, "3つが1つに", 130, WHITE, seg(u, 0.4, 0.52))
        return a
    a = blank()
    put(a, 490, 120, "市町村の数", 140, WHITE)
    for i in range(80):
        r_, c = divmod(i, 10)
        x, y = 90 + 88 * c, 290 + 88 * r_
        dot(a, x, y, 22 + 9 * math.sin(u * 16 + i * 0.7), MINT if (i * 7 + int(u * 12)) % 11 == 0 else LAND, 0)
    ask(a, 490, 600, 480, WHITE, 1, u)
    return a


def how_many_cities(j, u):
    if j in (0, 1):  # 数字と地図の形が一緒に動く冒頭 (moving.py)
        return merger_count(j, u)
    if j == 0:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        k = int(u * 20)
        names = list(shapes("prefs"))
        for i in range(6):
            pref(a, cam, names[(k * 5 + i * 8) % 47], MINT, 0.8)
        water(a, cam)
        put(a, 60, 120, "市町村の数は？", 128, WHITE, 1, "l")
        ask(a, 250, 430, 360, WHITE, 1, u)
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.08, 0.48)
        put(a, 60, 110, "もしもの市町村", 110, WHITE, 1, "l")
        put(a, 490, 330, f"{1718 - 336 * q:,.0f}", 320, MINT)
        k = 870 / 1718
        box(a, 60, 560, 930, 660, CORAL)
        box(a, 60, 560, 60 + (1718 - 336 * q) * k, 660, MINT)
        put(a, 60, 740, "いま 1,718", 100, WHITE, 1, "l")
        put(a, 930, 900, "336 減る", 150, CORAL, seg(u, 0.4, 0.52), "r")
        x = 60 + 870 * u
        line(a, [(x, 545), (x, 675)], WHITE, 6, halo=False)
        return a
    if j == 2:
        a = blank()
        n = int(899 * seg(u, 0, 0.48))
        for i in range(899):
            r_, c = divmod(i, 31)
            on = i < n
            dot(a, 50 + 29.6 * c, 300 + 24 * r_, 9 + (2 * math.sin(u * 20 + i) if on else 0), ICE if on else LAND, 0)
        put(a, 490, 150, f"{max(n, 1)}の会", 230, WHITE)
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0, 0.48)
        for i in range(899):
            r_, c = divmod(i, 31)
            dot(a, 50 + 29.6 * c, 300 + 24 * r_, 9 + (2 * math.sin(u * 20 + i) if i < 614 else 0), MINT if i < 614 * q else mix(ICE, BG, 0.55), 0)
        put(a, 490, 150, f"{614 * max(q, 0.01):.0f}が1つに", 160, MINT)
        return a
    if j == 4:
        g = geo()
        cam = drift(look("埼玉県", area=(40, 230, 940, 830)), u, 0.05)
        a = blank()
        q = seg(u, 0.12, 0.45)
        for i, z in enumerate(g["now"]):
            rings_on(a, cam, flat(z), LAND, 1, WHITE, 3)
        if q > 0:
            b = a.copy()
            for new, z in zip(g["new"], g["what"]):
                rings_on(b, cam, flat(z), MINT if new else LAND, 1, BG, 6)
            cv2.addWeighted(b, q, a, 1 - q, 0, a)
        put(a, 490, 120, "埼玉県の市町村", 120, WHITE)
        put(a, 490, 930, f"63 → {63 - 24 * q:.0f}", 220, MINT)
        k = [z for new, z in zip(g["new"], g["what"]) if new]
        if u > 0.5:
            rings_on(a, cam, flat(k[int((u - 0.5) * 24) % len(k)]), WHITE, 0.8)
        return a
    a = blank()
    for i, x in enumerate((150, 490, 830)):
        d = (490 - x) * 0.28 * (0.5 + 0.5 * math.sin(u * 7))
        c = (MINT, ICE, CORAL)[i]
        dot(a, x + d, 640, 190, mix(c, BG, 0.45), 0)
        house(a, x + d - 60, 690, 0.8, HIGH, c)
        house(a, x + d + 60, 720, 0.8, HIGH, c)
    put(a, 490, 130, "あなたの街は？", 125, WHITE)
    ask(a, 490, 330, 240, WHITE, 1, u)
    put(a, 490, 950, "合併の話はあった？", 100, WHITE)
    return a
