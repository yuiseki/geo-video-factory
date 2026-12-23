"""お城の堀のいま。根拠は projects/_ideas/castle-moats-today/research/findings.md。"""

from kit import *

C_MOAT = "堀の形：地理院「明治期の低湿地」を加工"
C_HIRO = f"{C_MOAT} ／ 線路：{OSM}"
C_MAL = "田中誠二ほか「日本医史学雑誌」55-1（2009年）"
S_MOAT = """明治の堀の形　国土地理院「明治期の低湿地」を加工 https://www.gsi.go.jp/bousaichiri/lc_meiji.html"""
S_TRAM = "路面電車と堀　広島電鉄「広電の歴史」 https://hiroden.co.jp/company/outline/history01.html"

WORKS = {
    "hikone-garbage": dict(
        probe="H3",
        title="彦根城の外堀は、なぜ家庭のごみで埋められた？",
        sub="滋賀県彦根市 ｜ 戦後のお堀",
        head="なぜごみで埋めた？",
        lines=[
            ("彦根城の外堀は、なぜ家庭のごみで埋められたのでしょうか？", "彦根城の外堀は|なぜごみで埋めた？", C_MOAT),
            ("蚊がうつす病気、マラリアを防ぐためでした。", "マラリアを|防ぐため", C_MAL + " ／ 模式図"),
            ("1948年、彦根市の患者は、873人でした。", "1948年の彦根市|患者は873人", C_MAL),
            ("次の年から、町の家庭のごみを集めて、外堀を順番に埋めていきました。", "1949年から|順番に埋めた", C_MAL + " ／ 模式図"),
            ("そのとき、病気を防ぐか、お城の堀を残すかで、議論になりました。", "病気を防ぐか|堀を残すか", C_MAL + " ／ 模式図"),
            ("では、広島の路面電車は、なぜお城の堀の跡を走っているのでしょうか？", "広島の路面電車は|なぜ堀の跡を？", C_HIRO),
        ],
        basis=[
            "「埋めた理由」の節の病気 (彦根城の外堀)", "同じ節 (マラリア対策)", "同じ節 (1948 年に 873 人、滋賀県の約 4 割)", "同じ節 (1949 年から、年度ごとに範囲を決め、家庭の塵芥で埋めた)",
            "同じ節 (「防疫か，史跡か」)", "広島電鉄の記述 (別の回で答える)",
        ],
        note="患者は 1954 年に 0 になったが、堀を埋めた効き目かは意見が分かれる。「埋めたら病気が消えた」と言わない。",
        description=f"""滋賀県の彦根城の外堀は、戦後にマラリアを防ぐために埋められました。1948年の彦根市の患者は873人で、滋賀県の約4割でした。1949年から、年度ごとに範囲を決めて、家庭から集めたごみで埋めました。

患者は1954年に0人になりました。ただし、堀を埋めたことが決め手だったのかには、疑問も出ています。地図の赤い所は、明治の地図にあって、いまは堀の水面が無い所です（細い水路になった所も入ります）。道路づくりなど、ほかの理由で埋めた所も入っています。計算では、明治の堀の長さの約66%がいまも残っています。

出典・素材
マラリアと外堀　田中誠二ほか、日本医史学雑誌55-1（2009年） http://jshm.or.jp/journal/55-1/15.pdf
{S_MOAT}
広島の線路といまの水面　{S_OSM}""",
    ),
    "hiroshima-tram": dict(
        title="広島の路面電車は、なぜお城の堀の跡を走っている？",
        sub="広島県広島市 ｜ 広島城の外堀",
        head="なぜ堀の跡を走る？",
        lines=[
            ("広島の路面電車は、なぜお城の堀の跡を走っているのでしょうか？", "広島の路面電車は|なぜ堀の跡を？", C_HIRO),
            ("土地を買うお金を、おさえるためでした。", "土地を買うお金を|おさえるため", "広島電鉄「広電の歴史」 ／ 模式図"),
            ("電車の会社は、埋めた堀の土地をゆずってほしいと、広島市に頼みました。", "堀を埋めた土地を|市に頼んだ", "広島電鉄「広電の歴史」 ／ 模式図"),
            ("広島市が聞き入れて、1912年に、路面電車が走り始めました。", "1912年11月|電車が走り始めた", "広島電鉄「広電の歴史」 ／ 模式図"),
            ("明治の地図にある堀は、8.1キロ。残っているのは、およそ2割です。", "堀は8.1km|残るのは約2割", C_HIRO),
            ("あなたの街のお城の堀は、いま、何になっているでしょうか？", "あなたの街の堀は|いま何に？", "模式図"),
        ],
        basis=[
            "「線路」の節の広島城", "同じ節 (用地費がかさみ、採算に合わないので、堀の埋立地の払い下げを市に要望)", "同じ節", "同じ節 (市が聞き入れ、1912 年 11 月 23 日開業)",
            "堀の長さの節 (広島城 8.1 km、残る 21%)。summary の表で読み直した", "跡の使われ方の節",
        ],
        note="堀を埋めた理由には、汚水と悪臭、道路と宅地づくりもある。全部の路線が堀の跡ではない。",
        description=f"""広島の路面電車の一部は、広島城の外堀を埋めた跡を走っています。電車の会社は、土地を買うと費用がかさむので、工事費を負担する代わりに、埋めた堀の土地を払い下げてほしいと広島市に頼みました。市が聞き入れ、1912年11月23日に開業しました。

外堀を埋めた理由には、汚水とにおいの対策、道路と宅地づくりもありました。路面電車の全部の線が堀の跡を走るわけではありません。明治の地図にある堀は計算で約8.1km、いまも水面があるのは約21%です。電車とお金の画は模式図です。

出典・素材
{S_TRAM}
{S_MOAT}
線路といまの水面　{S_OSM}""",
    ),
}


@lru_cache(2)
def moat(name):
    z = np.load(REPO / f"tmp/.cache/castle-moats-today/masks/{name}.npz")
    return z["m"] > 0, z["lab"], int(z["x0"]), int(z["y0"])


@lru_cache(1)
def tram():
    """広島の路面電車の線路 (ズーム 16 の画素)。"""
    import pandas as pd
    import shapely

    d = pd.read_parquet(REPO / "tmp/.cache/castle-moats-today/osm_line.parquet", columns=["castle", "railway", "way"])
    r_ = 20037508.342789244
    got = []
    for g in shapely.from_wkb(d[(d.castle == "広島城") & (d.railway == "tram")].way.to_numpy()):
        for p in getattr(g, "geoms", [g]):
            c = np.asarray(p.coords)[:, :2]
            got.append(np.c_[(c[:, 0] + r_) / (2 * r_), (r_ - c[:, 1]) / (2 * r_)] * 256 * 2**16)
    return got


@lru_cache(1)
def area(name):
    ys, xs = np.nonzero(moat(name)[0])
    return xs.min(), ys.min(), xs.max(), ys.max()


def moats(name, u, box_=(70, 200, 920, 900), kept=ICE, lost=ICE, q=1.0):
    """明治の堀。残る所と消えた所を色で分ける。画と、ズーム 16 の画素を画面へ直す関数を返す。"""
    m, lab, x0, y0 = moat(name)
    b = area(name)
    k = min((box_[2] - box_[0]) / (b[2] - b[0]), (box_[3] - box_[1]) / (b[3] - b[1])) * (1 + 0.05 * u)
    ox, oy = (box_[0] + box_[2]) / 2 - k * (b[0] + b[2]) / 2, (box_[1] + box_[3]) / 2 - k * (b[1] + b[3]) / 2
    a = blank()
    a[:] = rgb(LAND)
    w = np.float32([[k, 0, ox], [0, k, oy]])
    for on, c in ((m & (lab == 0), kept), (m & (lab != 0), lost)):
        z = cv2.warpAffine(on.astype(np.float32), w, (1080, 1080), flags=cv2.INTER_LINEAR)[..., None] * (q if c != kept else 1.0)
        a[:] = (a * (1 - z) + np.array(rgb(c), np.float32) * z).astype(np.uint8)
    return a, lambda p: (np.asarray(p, float) - (x0, y0)) * k + (ox, oy)


def mosquito(a, x, y, s, u):
    f = 60 * math.sin(u * 70)
    for d in (-1, 1):
        poly(a, [(x, y - 10 * s), (x + d * 90 * s, y - (80 + 0.3 * f) * s), (x + d * 120 * s, y - (40 + 0.3 * f) * s)], ICE)
        for i in range(3):
            line(a, [(x + (i - 1) * 16 * s, y), (x + (i - 1) * 40 * s + d * 40 * s, y + 40 * s), (x + (i - 1) * 40 * s + d * 55 * s, y + 95 * s)], WHITE, 5, halo=False)
    line(a, [(x, y - 25 * s), (x, y + 85 * s)], WHITE, max(4, int(26 * s)), halo=False)
    dot(a, x, y - 42 * s, 26 * s, WHITE, 0)
    line(a, [(x, y - 60 * s), (x, y - 120 * s)], WHITE, 5, halo=False)


def streetcar(a, x, y, s=1.0, color=MINT):
    """路面電車。y は線路の上。"""
    box(a, x - 200 * s, y - 190 * s, x + 200 * s, y - 30 * s, color)
    box(a, x - 215 * s, y - 205 * s, x + 215 * s, y - 185 * s, HIGH)
    for i in range(6):
        box(a, x + (-180 + 62 * i) * s, y - 165 * s, x + (-134 + 62 * i) * s, y - 105 * s, BG)
    for d in (-120, 120):
        dot(a, x + d * s, y - 22 * s, 24 * s, WHITE, 5)
    line(a, [(x, y - 205 * s), (x + 60 * s, y - 290 * s)], WHITE, 7, halo=False)


def castle(a, x, y, s=1.0):
    poly(a, [(x - 190 * s, y), (x + 190 * s, y), (x + 140 * s, y - 90 * s), (x - 140 * s, y - 90 * s)], GREY)
    for i, w in enumerate((130, 100, 70)):
        b = y - (90 + 95 * i) * s
        box(a, x - w * s, b - 60 * s, x + w * s, b, WHITE)
        poly(a, [(x - (w + 38) * s, b - 55 * s), (x + (w + 38) * s, b - 55 * s), (x + (w - 25) * s, b - 98 * s), (x - (w - 25) * s, b - 98 * s)], EDGE)


def ditch(a, u, fill=0.0, stuff=CORAL):
    """堀の断面。fill は埋まった割合。"""
    box(a, 0, 560, 1080, 1080, BROWN)
    poly(a, [(130, 560), (850, 560), (750, 900), (230, 900)], BG)
    top = 600
    if fill < 1:
        t = np.linspace(0, 1, 60)
        y = top + 7 * np.sin(t * 20 + u * 25)
        poly(a, np.vstack([np.stack([145 + 690 * t, y], 1), [(750, 900), (230, 900)]]), WATER)
    if fill > 0:
        y = 900 - 340 * fill
        d = 100 * (900 - y) / 340
        poly(a, [(230 - d, y), (750 + d, y), (750, 900), (230, 900)], stuff)


def tram_lines(a, to, q=1.0, w=9):
    for p in tram():
        line(a, to(p), MINT, w, q, halo=False)


def hikone_garbage(j, u):
    if j == 0:
        a, to = moats("彦根城", u, (90, 220, 900, 860), ICE, CORAL, 0.35 + 0.65 * abs(math.cos(u * 6)))
        put(a, 490, 100, "彦根城の堀", 130, WHITE)
        put(a, 60, 950, "残る堀", 96, ICE, 1, "l")
        put(a, 930, 950, "消えた堀", 96, CORAL, 1, "r")
        return a
    if j == 1:
        a = blank()
        waves(a, 700, u, WATER, 10)
        for i in range(5):
            mosquito(a, 170 + 170 * i + 26 * math.sin(u * 13 + i * 2), 470 + 70 * (i % 2) + 24 * math.cos(u * 17 + i), 0.75, u + i * 0.1)
        put(a, 490, 170, "マラリア", 210, CORAL)
        put(a, 490, 870, "蚊がうつす病気", 124, WHITE)
        note(a, x=60, y=1020)
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.03, 0.48)
        put(a, 490, 190, f"{max(873 * q, 1):.0f}人", 270, CORAL)
        n = 88
        for i in range(n):
            r_, c = divmod(i, 15)
            if i < n * q:
                person(a, 74 + 59 * c, 480 + 92 * r_ - 5 * abs(math.sin(u * 20 + i)), 0.6, CORAL)
        put(a, 490, 1015, "1人＝約10人", 72, GREY)
        return a
    if j == 3:
        a = blank()
        f = 0.05 + 0.9 * seg(u, 0.05, 0.9)
        ditch(a, u, f)
        for i in range(7):
            t = (u * 2.2 + i / 7) % 1
            x, y = 260 + 78 * i, 170 + t * (700 - 340 * f)
            if y < 880 - 340 * f:
                box(a, x - 24, y - 24, x + 24, y + 24, HIGH)
                line(a, [(x - 24, y), (x + 24, y)], BROWN, 6, halo=False)
        put(a, 490, 90, "家庭のごみ", 130, WHITE)
        put(a, 490, 985, "1949年から", 130, WHITE)
        note(a, x=950, y=520, anchor="r")
        return a
    if j == 4:
        a = blank()
        t = 0.13 * math.sin(u * 9)
        line(a, [(490, 330), (490, 860)], GREY, 24, halo=False)
        poly(a, [(330, 880), (650, 880), (590, 820), (390, 820)], GREY)
        l, r_ = np.array([490 - 300 * math.cos(t), 340 - 300 * math.sin(t)]), np.array([490 + 300 * math.cos(t), 340 + 300 * math.sin(t)])
        line(a, [l, r_], WHITE, 20, halo=False)
        for p, k in ((l, 0), (r_, 1)):
            line(a, [p, p + [-120, 270]], GREY, 6, halo=False)
            line(a, [p, p + [120, 270]], GREY, 6, halo=False)
            box(a, p[0] - 145, p[1] + 265, p[0] + 145, p[1] + 290, WHITE)
            if k:
                castle(a, p[0], p[1] + 265, 0.52)
            else:
                mosquito(a, p[0], p[1] + 200, 0.62, u)
        put(a, 490, 110, "どちらを選ぶ？", 130, WHITE)
        put(a, 225, 780, "病気を防ぐ", 84, CORAL)
        put(a, 755, 780, "堀を残す", 84, ICE)
        note(a, x=60, y=1000)
        return a
    a, to = moats("広島城", u, (90, 230, 900, 880), ICE, ICE)
    tram_lines(a, to, 1, 12)
    put(a, 490, 100, "広島の路面電車", 124, MINT)
    ask(a, 490, 560, 360, WHITE, 1, u)
    put(a, 490, 970, "青い所が明治の堀", 92, ICE)
    return a


def hiroshima_tram(j, u):
    if j == 0:
        a, to = moats("広島城", u, (90, 230, 900, 880), ICE, ICE)
        tram_lines(a, to, 1, 12)
        for i, p in enumerate(tram()[:24:4]):
            if len(p) > 3:
                dot(a, *cut(to(p), 0, max((u * 1.5 + i / 6) % 1, 0.01))[-1], 17, WHITE)
        put(a, 60, 100, "明治の堀", 116, ICE, 1, "l")
        put(a, 930, 970, "路面電車", 116, MINT, 1, "r")
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.05, 0.45)
        for x, n, name, c in ((250, 9, "町の土地", CORAL), (720, 3, "堀の跡", MINT)):
            for i in range(n):
                if i < n * max(q, 0.12):
                    y = 780 - 52 * i
                    cv2.ellipse(a, (x, y), (130, 40), 0, 0, 360, rgb(BG), -1, cv2.LINE_AA)
                    cv2.ellipse(a, (x, y - 8), (126, 36), 0, 0, 360, rgb(c), -1, cv2.LINE_AA)
            put(a, x, 900, name, 100, WHITE)
        put(a, 490, 120, "土地を買うお金", 128, WHITE)
        arrow(a, (420, 430), (580, 600), WHITE, 20, seg(u, 0.4, 0.9))
        note(a, x=60, y=1015)
        return a
    if j == 2:
        a = blank()
        ditch(a, u, seg(u, 0.05, 0.5), HIGH)
        q = seg(u, 0.45, 0.6)
        if q > 0:
            line(a, [(140, 553), (840, 553)], WHITE, 14, q, halo=False)
        streetcar(a, -230 + 720 * seg(u, 0.55, 0.98), 545, 0.9)
        put(a, 490, 110, "埋めた堀の土地を", 112, WHITE)
        put(a, 490, 240, "市に頼んだ", 124, MINT, seg(u, 0.1, 0.22))
        note(a, x=60, y=1000)
        return a
    if j == 3:
        a = blank()
        box(a, 0, 800, 1080, 1080, LAND)
        for i in range(8):
            building(a, 70 + 140 * i - 90 * u, 800, 120, 150 + 60 * (i * 5 % 3), EDGE)
        castle(a, 790 - 50 * u, 800, 1.0)
        line(a, [(0, 850), (1080, 850)], WHITE, 12, halo=False)
        line(a, [(0, 585), (1080, 585)], GREY, 5, halo=False)
        streetcar(a, 60 + 760 * u, 850, 0.95)
        put(a, 490, 130, "1912年", 230, WHITE)
        put(a, 490, 310, "11月23日", 130, MINT)
        note(a, x=60, y=1000)
        return a
    if j == 4:
        a, to = moats("広島城", u, (150, 270, 830, 840), ICE, CORAL, seg(u, 0.05, 0.3))
        put(a, 490, 110, "堀は8.1km", 150, WHITE)
        put(a, 60, 950, "残る 約2割", 104, ICE, 1, "l")
        put(a, 930, 950, "消えた", 104, CORAL, seg(u, 0.1, 0.25), "r")
        t = 2 * math.pi * u
        ring(a, 490 + 200 * math.cos(t), 555 + 170 * math.sin(t), 70, WHITE, 8)
        return a
    a = blank()
    put(a, 490, 110, "あなたの街の堀は？", 100, WHITE)
    for i, (x, y, n) in enumerate(((250, 330, "道路"), (730, 330, "公園"), (250, 700, "住宅"), (730, 700, "学校"))):
        box(a, x - 215, y - 120, x + 215, y + 200, mix(ICE, BG, 0.45) if int(u * 12) % 4 == i else LAND)
        put(a, x, y + 135, n, 100, WHITE)
        if i == 0:
            car(a, x - 90 + 180 * u, y + 45, 1.3)
        elif i == 1:
            for d in (-90, 0, 90):
                tree(a, x + d, y + 55, 0.9)
        elif i == 2:
            house(a, x - 80, y + 50, 1.0)
            house(a, x + 80, y + 50, 1.0, HIGH, MINT)
        else:
            building(a, x, y + 55, 290, 130, HIGH)
    put(a, 490, 985, "それとも水のまま？", 98, ICE)
    return a
