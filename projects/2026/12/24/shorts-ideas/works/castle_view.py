"""天守からの眺めの 2 本。根拠は projects/_ideas/castle-view/research/findings.md と trial/out/viewshed_*.json。"""

from kit import *

SRC = REPO / "tmp/.cache/castle-view/rasters"
DATA = HERE / "out/data/castle-view-seen.npz"
CALC = "天守からの見通しの計算"
B_PLT = "建物：PLATEAU、国土地理院、OpenStreetMap"
S_BLD = f"""建物の形　国土地理院 最適化ベクトルタイル
建物の高さ　国土交通省 PLATEAU（CC BY 4.0）、{S_OSM}、無い所は推定
標高　国土地理院 標高タイルを加工"""
OLD = ("hirosaki", "maruoka", "matsumoto", "inuyama", "hikone", "himeji", "matsue", "bitchu_matsuyama", "marugame", "matsuyama", "uwajima", "kochi")

WORKS = {
    "roads-from-keep": dict(
        title="松本城の天守から、なぜ城下町の地面はほとんど見えない？",
        sub="長野県松本市 ｜ 天守からの眺め",
        head="なぜ見えない？",
        lines=[
            ("松本城の天守から、なぜ、城下町の地面が、あまり見えないのでしょう？", "松本城の天守から|なぜ見えない？", "絵は模式図"),
            ("高いビルより先に、低い家の並びが、道や庭を、隠しているからです。", "低い家の並びが|道や庭を隠す", f"{CALC} ／ {B_PLT}"),
            ("計算では、まわり4キロで見える地面は、5.5パーセントだけです。", "見える地面は|5.5％だけ", f"{CALC} ／ {B_PLT}"),
            ("もしも、建物を全部、2階建てに縮めても、6.7パーセントです。", "全部2階建てでも|6.7％", f"{CALC} ／ {B_PLT}"),
            ("建物をすべて消すと、見える地面は、33パーセントに増えます。", "建物をすべて消すと|33％", f"{CALC} ／ {B_PLT}"),
            ("では、天守から見える遠くの景色も、ビルで隠れたのでしょうか？", "では遠くの景色も|ビルで隠れた？", "絵は模式図"),
        ],
        basis=["結果 1", "結果 1 の発見 (隠しているのは家並み)", "結果 1 松本城 5.5%", "結果 1 松本城 6.7% (高さを 7 m で頭打ち)", "結果 1 松本城 33.2%", "結果 2 (別の回で答える)"],
        note="計算に木を入れていない",
        description=f"""松本城の天守のいちばん上の階の高さから、いまの建物と地形で見通しを計算しました。天守から半径4キロの、建物の無い地面（道、庭、田畑、川）のうち、見えるのは5.5パーセント。すべての建物の高さを2階建てほど（7メートル）までに縮めても6.7パーセントで、建物をすべて消すと33.2パーセントでした。

木は計算に入れていません。2階建ての場合は、いまの建物の形のまま高さだけを縮めたもので、江戸時代の町の再現ではありません。

出典・素材
{S_BLD}
天守の高さ　松本市 https://www.city.matsumoto.nagano.jp/soshiki/134/3918.html""",
    ),
    "lost-mountains": dict(
        title="大阪城の天守から、ビルで遠くが見えなくなった方角は何割？",
        sub="大阪城と江戸時代からの天守",
        head="遠くは何割消えた？",
        lines=[
            ("大阪城の天守から、ビルで遠くが見えなくなった方角は、何割でしょうか？", "大阪城の天守から|遠くは何割消えた？", "絵は模式図"),
            ("計算では、44パーセントの方角で、遠くが見えなくなりました。", "4割を超える|44％の方角", f"{CALC} ／ {B_PLT}"),
            ("名古屋城では、30パーセント。おもに、南の平野が隠れました。", "名古屋城は30％|南が隠れた", f"{CALC} ／ {B_PLT}"),
            ("ところが、昔から残る12の天守では、最大2.3パーセントです。", "昔からの12天守|多くても2.3％", f"{CALC} ／ {B_PLT}"),
            ("松本市は、建物の高さの上限を、お城の高さに合わせました。", "松本市の上限は|お城と同じ高さ", "松本市の景観計画 ／ 絵は模式図"),
            ("では、12の天守で、いちばん広く見わたせるのは、どのお城でしょうか？", "いちばん広く|見わたせるのは？", "絵は模式図"),
        ],
        basis=["結果 2", "結果 2 大阪城 43.6% (4 km より先の地形がどこも見えない方角。山とは限らない)", "結果 2 名古屋城 29.8% (120〜240 度。計算の標高を読み直すと、隠れた方角の地形はほとんどが 100 m 未満の平野と海)", "結果 2 現存 12 天守 0〜2.3%", "結果 2、trivia の眺望と高さの規制 (2008 年、29.4 m。中央西地区は 45 m まで緩和)", "結果 4 (答えは出さない)"],
        note="規制が眺めを守った原因とは言い切らない。44% と 30% は『遠くの地形』の割合で、『山』の割合ではない",
        description=f"""天守の高さから360度を見わたして、4キロより先の土地が、いまの建物でどこも見えなくなった方角の割合を計算しました。山の方角だけでなく、平野や海の方角も数えています。大阪城は43.6パーセント、名古屋城は29.8パーセント。江戸時代から残る12の天守は、0から2.3パーセントでした。

名古屋城は木造で復元する案の高さです。木は入れていません。建物の高さの一部は推定です。松本市の高さの上限には、45メートルまで緩める地区があります。上限があるから眺めが残った、と確かめたものではありません。

出典・素材
松本市の高さの上限　松本市景観計画 https://www.city.matsumoto.nagano.jp/uploaded/life/97477_310027_misc.pdf
{S_BLD}""",
    ),
}


# ---- 計算 (trial/viewshed.py と同じ方法。1 度だけ)
@lru_cache(1)
def seen():
    if not DATA.exists():
        import sys

        sys.path.insert(0, str(IDEAS / "castle-view/trial"))
        from castles import CASTLES

        out = {}
        for key in ("matsumoto", "nagoya", "osaka", *OLD):
            c, meta = CASTLES[key], json.loads((SRC / f"{key}.json").read_text())
            z = np.load(SRC / f"{key}.npz")
            dem, bh, far = np.nan_to_num(z["dem"]), np.nan_to_num(z["bh"]), np.nan_to_num(z["far"])
            eye = meta["dem_at_centre"] + c["base"] + c["tenshu"] - 5
            t = np.radians(np.arange(3600) / 10)[:, None]
            drop = lambda d: d * d / (2 * 6371000) * 0.87  # noqa: E731

            def pick(g, res, d):
                i, k = np.floor(800 - np.cos(t) * d / res).astype(int), np.floor(np.sin(t) * d / res + 800).astype(int)
                return g[np.clip(i, 0, 1599), np.clip(k, 0, 1599)]

            dn, df = np.arange(10, 3995, 2.5), np.arange(4000, 39950, 50.0)
            g, h, gf = pick(dem, 5, dn), pick(bh, 5, dn), pick(far, 50, df)
            tf = np.maximum.accumulate((gf - drop(df) - eye) / df, 1)[:, -1]
            far_any = []
            for cap in (999, 7, 0):
                ts = (g + np.minimum(h, cap) - drop(dn) - eye) / dn
                prev = np.concatenate([np.full((3600, 1), -9.0), np.maximum.accumulate(ts, 1)[:, :-1]], 1)
                s = (g - drop(dn) - eye) / dn >= prev - 1e-9
                far_any.append(tf >= ts.max(1) - 1e-9)
                m = h <= 0
                if key == "matsumoto":  # まわり 1 km の地図
                    y, x = np.mgrid[997.5:-1000:-5, -997.5:1000:5]
                    d = np.hypot(x, y)
                    a = (np.degrees(np.arctan2(x, y)) * 10).round().astype(int) % 3600
                    out[f"map{cap}"] = s[a, np.clip(((d - 10) / 2.5).astype(int), 0, len(dn) - 1)]
            out[f"lost_{key}"] = far_any[2] & ~far_any[0]
            if key == "matsumoto":
                out["bh"] = bh[600:1000, 600:1000].astype("f4")
        DATA.parent.mkdir(parents=True, exist_ok=True)
        tmp = DATA.with_suffix(f".{id(out)}.npz")
        np.savez_compressed(tmp, **out)
        tmp.replace(DATA)
    z = np.load(DATA)
    return {k: z[k] for k in z.files}


# ---- 絵
def keep(a, x, y, s=1.0, color=WHITE, tiers=4):
    """天守。x は真ん中、y は石垣の足もと。"""
    poly(a, [(x - 150 * s, y), (x + 150 * s, y), (x + 112 * s, y - 95 * s), (x - 112 * s, y - 95 * s)], BROWN)
    y -= 95 * s
    w = 104 * s
    for i in range(tiers):
        h = 62 * s
        box(a, x - w, y - h, x + w, y, color)
        for k in range(-2, 3):
            if abs(k) * 34 * s < w - 14 * s:
                box(a, x + k * 34 * s - 8 * s, y - h * 0.72, x + k * 34 * s + 8 * s, y - h * 0.3, BG)
        y -= h
        w2 = w * 0.78
        poly(a, [(x - w - 34 * s, y + 6 * s), (x + w + 34 * s, y + 6 * s), (x + w2, y - 34 * s), (x - w2, y - 34 * s)], "#2f8f78")
        y -= 30 * s
        w = w2
    poly(a, [(x - w - 12 * s, y), (x + w + 12 * s, y), (x + 22 * s, y - 52 * s), (x - 22 * s, y - 52 * s)], "#2f8f78")
    return y


def town_map(cap, u, grow=(0.0, 0.45)):
    """松本城のまわり 1 km。見える地面が、城から外へ光っていく。"""
    z = seen()
    m, bh = z[f"map{cap}"], z["bh"]
    im = np.full((400, 400, 3), rgb(LAND), np.uint8)
    if cap:
        im[bh > 0] = rgb("#555b6d")
    y, x = np.mgrid[997.5:-1000:-5, -997.5:1000:5]
    d = np.hypot(x, y)
    lit = m & (d < 1420 * seg(u, *grow))
    if cap:
        lit &= bh <= 0
    im[lit] = rgb(MINT)
    k = 1 + 0.06 * u
    n = int(400 / k / 2)
    c = im[200 - n : 200 + n, 200 - n : 200 + n]
    return cv2.resize(c, (1080, 1080), interpolation=cv2.INTER_LINEAR)


def tag(a, x0, y0, x1, y1):
    box(a, x0, y0, x1, y1, BG)


def roads_from_keep(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 900, 1080, 1080, "#2c3a36")
        keep(a, 270, 900, 1.45)
        e = (330, 370)
        for i, x in enumerate((560, 720, 880)):
            q = seg(u, 0.05 + 0.1 * i, 0.3 + 0.1 * i)
            line(a, [e, (e[0] + (x - e[0]) * max(q, 0.01), e[1] + (885 - e[1]) * max(q, 0.01))], MINT, 10, dash=DASH, halo=False)
        ask(a, 760, 420, 400, WHITE, 1, u)
        put(a, 700, 985, "城下町の地面", 100, WHITE, seg(u, 0.35, 0.5))
        return a
    if j == 1:
        a = blank()
        box(a, 0, 880, 1080, 1080, "#2c3a36")
        keep(a, 170, 880, 0.95, tiers=4)
        e = np.array((215, 500))
        for i, x in enumerate((450, 660, 870)):
            house(a, x, 880, 1.05)
            top = np.array((x + 5, 880 - 140))
            hit = e + (top - e) * (880 - e[1]) / (top[1] - e[1])
            q = seg(u, 0.08 + 0.16 * i, 0.22 + 0.16 * i)
            if q > 0:
                line(a, [e, e + (top - e) * q], MINT, 8, halo=False)
            if q >= 1:
                r0, r1 = x + 66, min(hit[0], x + 140 if i < 2 else 975)
                box(a, r0, 880, r1, 906, CORAL)
        dot(a, *e, 16, MINT)
        if u > 0.5:
            pulse(a, (450 + 210 * (int(u * 12) % 3), 815), u * 3, CORAL, 105)
        put(a, 560, 160, "家のうしろは", 112, WHITE)
        put(a, 560, 310, "見えない", 150, CORAL, seg(u, 0.4, 0.52))
        put(a, 560, 975, "隠れた道や庭", 84, CORAL, seg(u, 0.5, 0.62))
        note(a, x=22, y=1025)
        return a
    if j in (2, 4):
        cap = 999 if j == 2 else 0
        a = town_map(cap, u, (0.02, 0.5))
        keep(a, 530, 610, 0.34)
        tag(a, 0, 0, 1080, 205)
        put(a, 40, 105, "5.5％" if j == 2 else "33％", 162, MINT, 1, "l")
        put(a, 945, 110, "見える地面", 84, WHITE, 1, "r")
        tag(a, 0, 975, 1080, 1080)
        note(a, "％はまわり4キロ、地図はまわり1キロ", 40, 1028)
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.12, 0.45)
        rng = np.random.default_rng(3)
        for i in range(8):
            h0 = [150, 420, 130, 300, 560, 140, 380, 170][i]
            h = h0 + (min(h0, 130) - h0) * q
            x = 95 + 112 * i
            building(a, x, 640, 88, h, "#59627a", lit=ICE if rng.random() < 0.5 else None)
        line(a, [(40, 640), (940, 640)], GREY, 8, halo=False)
        if q > 0:
            line(a, [(40, 505), (40 + 900 * q, 505)], MINT, 8, dash=DASH, halo=False)
        put(a, 60, 745, "いま", 84, WHITE, 1, "l")
        put(a, 60, 905, "2階建て", 84, WHITE, 1, "l")
        if u > 0.45:
            building(a, 95 + 112 * (int(u * 20) % 8), 640, 88, 130, "#7a86a6", lit=ICE)
        for y, v, c, s in ((745, 5.5, GREY, 0), (905, 6.7, MINT, 0.45)):
            g = seg(u, s, s + 0.2) if s else 1
            box(a, 400, y - 45, 400 + 34 * v * max(g, 0.02), y + 45, c)
            put(a, 945, y, f"{v}％", 112, c if c != GREY else WHITE, g, "r")
        note(a, "棒の長さは見える地面の割合")
        return a
    a = blank()
    for i, (x, w, h) in enumerate(((180, 420, 330), (480, 560, 460), (820, 520, 380))):
        mountain(a, x, 800, w, h, "#3d6b55" if i % 2 else GREEN)
    for i in range(6):
        q = seg(u, 0.1 + 0.07 * i, 0.3 + 0.07 * i)
        building(a, 420 + 105 * i, 900, 92, 30 + (190 + 90 * (i * 7 % 3)) * q, "#59627a")
    keep(a, 170, 900, 0.9)
    box(a, 0, 900, 1080, 1080, "#2c3a36")
    ask(a, 640, 230, 330, WHITE, 1, u)
    return a


def wheel(a, x, y, r_, key, q=1.0, w=60, lost=CORAL, ok=MINT):
    """天守のまわり 360 度。遠くが隠れた方角だけ色を変える。北が上。q は時計回りに描けた割合。"""
    m = seen()[f"lost_{key}"]
    n = 720
    for i in range(int(n * q)):
        t0, t1 = math.radians(i / 2 - 90.05), math.radians(i / 2 - 89.4)
        c = lost if m[i * 5 : i * 5 + 5].mean() > 0.5 else ok
        p = [(x + k * math.cos(t), y + k * math.sin(t)) for k, t in ((r_, t0), (r_, t1), (r_ - w, t1), (r_ - w, t0))]
        cv2.fillPoly(a, [np.round(np.float32(p) * 16).astype(np.int32)], rgb(c), cv2.LINE_8, 4)


def lost_mountains(j, u):
    if j == 0:
        a = blank()
        for i, (x, w, h) in enumerate(((120, 460, 300), (430, 560, 420), (800, 600, 350))):
            mountain(a, x, 800, w, h, "#3d6b55" if i % 2 else GREEN)
        for i in range(5):
            q = seg(u, 0.05 + 0.08 * i, 0.3 + 0.08 * i)
            x = (80, 200, 700, 820, 930)[i]
            building(a, x, 900, 104, 40 + (330 + 110 * (i % 2)) * q, "#59627a")
        box(a, 0, 900, 1080, 1080, "#2c3a36")
        keep(a, 450, 900, 1.2)
        put(a, 450, 985, "大阪城", 110, WHITE)
        ask(a, 500, 200, 330, WHITE, 1, u)
        return a
    if j in (1, 2):
        a = blank()
        key, name, v = ("osaka", "大阪城", 44) if j == 1 else ("nagoya", "名古屋城", 30)
        q = seg(u, 0.02, 0.5)
        ring(a, 490, 520, 385, LAND, 70)
        wheel(a, 490, 520, 420, key, q, 72)
        t = math.radians(u * 360 * 1.5 - 90)
        line(a, [(490 + 230 * math.cos(t), 520 + 230 * math.sin(t)), (490 + 335 * math.cos(t), 520 + 335 * math.sin(t))], GREY, 10, halo=False)
        put(a, 490, 400, name, 100, WHITE)
        put(a, 490, 560, f"{round(v * q)}％", 210, CORAL)
        put(a, 60, 1005, "隠れた方角", 74, CORAL, 1, "l")
        put(a, 940, 1005, "遠くが見える", 74, MINT, 1, "r")
        put(a, 490, 50, "北", 64, WHITE)
        return a
    if j == 3:
        a = blank()
        for i, k in enumerate(OLD):
            q = seg(u, 0.03 * i, 0.03 * i + 0.15)
            x, y = 145 + 230 * (i % 4), 330 + 225 * (i // 4)
            ring(a, x, y, 82, LAND, 26)
            wheel(a, x, y, 95, k, q, 26)
            keep(a, x, y + 42, 0.24, tiers=3)
        put(a, 60, 110, "最大でも", 92, WHITE, 1, "l")
        put(a, 940, 110, "2.3％", 170, MINT, seg(u, 0.4, 0.52), "r")
        note(a, "輪は360度。色の違う所が隠れた方角", 60, 985)
        t = int(u * 24) % 12
        ring(a, 145 + 230 * (t % 4), 330 + 225 * (t // 4), 106, WHITE, 5)
        return a
    if j == 4:
        a = blank()
        box(a, 0, 880, 1080, 1080, "#2c3a36")
        top = keep(a, 240, 880, 1.05) - 52 * 1.05
        q = seg(u, 0.05, 0.35)
        for i, h in enumerate((300, 200, 360, 250)):
            g = seg(u, 0.25 + 0.08 * i, 0.5 + 0.08 * i)
            building(a, 530 + 118 * i, 880, 98, 30 + (h - 30) * g, "#7a86a6" if int(u * 12) % 4 == i else "#59627a", lit=ICE)
        line(a, [(60, top), (60 + 890 * max(q, 0.01), top)], MINT, 14, dash=DASH)
        put(a, 490, 120, "29.4m", 220, MINT, seg(u, 0.1, 0.3))
        put(a, 700, 285, "ここまで", 92, WHITE, seg(u, 0.3, 0.42))
        put(a, 240, 965, "松本城", 92, WHITE)
        note(a, x=940, y=1015, anchor="r")
        return a
    a = blank()
    n = int(u * 12)
    for i in range(12):
        x, y = 130 + 235 * (i % 4), 420 + 260 * (i // 4)
        keep(a, x, y, 0.62, WHITE if i == n else "#8b8f9c", tiers=3)
    ask(a, 490, 120, 230, WHITE, 1, u)
    return a
