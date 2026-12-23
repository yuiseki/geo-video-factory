"""日本の半島の混み具合。根拠は projects/_ideas/emptiest-peninsula/research/findings.md。"""

from kit import *

C_POP = "人口：大正9年と令和2年の国勢調査から計算"
C_NOW = "人口：令和2年国勢調査から計算"
S_POP = """人口　総務省統計局「大正9年国勢調査」第33表、「令和2年国勢調査」250mメッシュ（e-Stat）を加工 https://www.e-stat.go.jp/
昔の村の形　国土数値情報（行政区域、1920年）を加工
半島の一覧　国土地理院・海上保安庁「地名集日本」 https://web1.gsi.go.jp/common/000238259.pdf"""

WORKS = {
    "sadamisaki-boso": dict(
        probe="E1",
        title="100年前、四国の佐田岬半島は、なぜ房総半島より混んでいた？",
        sub="愛媛県と千葉県 ｜ 1920年と2020年",
        head="なぜ混んでいた？",
        lines=[
            ("100年前、四国の佐田岬半島は、なぜ房総半島より混んでいた？", "100年前の佐田岬は|なぜ混んでいた？", "半島の形：国勢調査の境界データ"),
            ("船が足だった時代に、どこも海のすぐそばだったからかもしれません。", "船の時代|どこも海のそば", "半島の形：国勢調査の境界データ ／ 理由は推測"),
            ("当時の佐田岬半島は、1キロ四方に、およそ360人でした。", "佐田岬半島は|約360人", C_POP),
            ("房総半島は230人。佐田岬半島は、その1.6倍です。", "房総半島は約230人|佐田岬が1.6倍", C_POP),
            ("いまは、房総半島が470人、佐田岬半島が110人。", "100年後の2020年|順番が逆に", C_POP),
            ("では、日本でいちばんすいている半島は、どこでしょうか？", "いちばん|すいている半島は？", C_PREF),
        ],
        basis=[
            "4 節 (1920 年の佐田岬は房総より混んでいた)", "2 節の表 (海から 2 km 以内の土地が 97%)、理由は推測 (4 節の「先と付け根の差が小さかった」、idea.md 5 章の仮説)",
            "4 節 (358.8 人)。原表の村の値を読み直して一致", "4 節 (226.7 人)、親の点検 (およそ 1.6 倍)。原表の郡の値を読み直して一致",
            "親の点検 (113.7 人と 472.2 人)", "2 節 (知床。別の回で答える)",
        ],
        note="理由は推測。1920 年の値は、国勢調査の原表 (第 33 表) の画像で、使った郡と村の数字を読み直した。",
        description=f"""100年前の1920年、四国の細長い佐田岬半島は、東京のとなりの房総半島より混んでいました。1km四方あたりの人数は、佐田岬半島が約360人、房総半島が約230人です。2020年は、約110人と約470人で、順番が入れ替わりました。

半島の付け根には公式の線が無いので、両側の湾の奥を結ぶ線で切って計算しました。1920年の人口は、線で割れる村を面積で割り振ったので、佐田岬半島の値には約12%の幅があります。混んでいた理由は推測です。佐田岬半島は、土地の97%が海から2km以内にあります。

出典・素材
{S_POP}
{S_PREF}""",
    ),
    "shiretoko-six": dict(
        title="日本でいちばんすいている半島には、1キロ四方に何人が住む？",
        sub="全国27の半島 ｜ 混み具合くらべ",
        head="1キロ四方に何人？",
        lines=[
            ("日本でいちばんすいている半島には、1キロ四方に何人が住む？", "すいている半島|1km四方に何人？", C_PREF),
            ("およそ6人です。答えは、北海道の知床半島でした。", "約6人|北海道の知床半島", C_NOW),
            ("知床半島の、先のほうの5分の1には、住む人がいません。", "いちばん先は|住む人が0人", C_NOW),
            ("いちばん混んでいるのは、三浦半島で、およそ3200人です。", "三浦半島は|約3200人", C_NOW),
            ("100年前も、いちばんすいていた半島は、知床半島でした。", "100年前も|1位は知床半島", C_POP),
            ("では、100年前に房総半島より混んでいた、四国の細長い半島は？", "房総より混んでいた|四国の細長い半島は？", C_PREF),
        ],
        basis=[
            "2 節", "2 節 (知床 6.1 人、27 の半島の最少)", "3 節 (知床の先の 5 分の 1 は 0 人)", "2 節 (三浦 3,191 人)",
            "4 節 (1920 年も知床が最少、約 9 人。線で割れる村を全部足しても約 20 人で、2 番目より少ない)", "4 節 (佐田岬。別の回で答える)。四国の高縄半島も 1920 年は房総より混んでいた (rank1920.csv の 378.9 人) ので「細長い」と限る",
        ],
        note="",
        description=f"""全国の27の半島を同じ物差しで並べ、1km四方あたりの人数を比べました。いちばんすいているのは北海道の知床半島で、2020年に約6人です。いちばん混んでいるのは神奈川県の三浦半島で、約3200人です。

半島は、国土地理院と海上保安庁の「地名集日本」に「半島」の名前で載る物から選びました。付け根には公式の線が無いので、両側の湾の奥を結ぶ線で切りました。線を少し動かしても、知床半島の1位はほとんど変わりません。人の数だけなら、2020年は宮城県の牡鹿半島がいちばん少なくなります。

出典・素材
{S_POP}
{S_PREF}""",
    ),
}


@lru_cache(1)
def forms():
    """半島の形 (先端からの km、東と北が正)、250 m の点と、根元から何番目の 5 分の 1 か。1 度目だけ作る。"""
    f = HERE / "out/data/emptiest-peninsula-forms.json"
    if not f.exists():
        import shapely

        keep = pickle.loads((REPO / "tmp/.cache/emptiest-peninsula/keep.pkl").read_bytes())
        got = {}
        for n in ("佐田岬", "房総", "知床", "三浦"):
            k = keep[n]
            p = np.asarray(shapely.simplify(k["P"], 0.08).exterior.coords)[:, :2]
            part = np.minimum((k["dist"] / k["LEN"] * 5).astype(int), 4)
            m = k["M"][k["M"]["pop"] > 0]
            got[n] = dict(ring=p.round(2).tolist(), cells=np.c_[k["cx"], part].round(2).tolist() if n == "知床" else [], tip=list(k["tip"]),
                          homes=m[["x", "y"]].to_numpy().round(2).tolist() if n == "知床" else [])  # fmt: skip
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(got, ensure_ascii=False))
    return json.loads(f.read_text())


def shape(a, name, x, y, k, color, q=1.0):
    """半島の形を、x, y を真ん中に、1 km を k px で置く。座標を画面に直す関数を返す。"""
    p = np.array(forms()[name]["ring"])
    c = (p.min(0) + p.max(0)) / 2
    to = lambda v: (np.asarray(v, float) - c) * [k, -k] + [x, y]  # noqa: E731
    poly(a, to(p), color, q)
    return to


@lru_cache(None)
def spots(n, w):
    """1 km 四方に n 人を散らす場所 (0〜w)。"""
    g = np.random.default_rng(7)
    c = math.ceil(math.sqrt(n))
    p = np.array([(i % c, i // c) for i in range(c * c)], float)[g.permutation(c * c)[:n]]
    return (p + 0.5 + g.uniform(-0.22, 0.22, p.shape)) * w / c


def square(a, x, y, w, n, color, q=1.0, r_=6):
    """1 km 四方の土地と、そこに住む n 人の点。"""
    box(a, x, y, x + w, y + w, LAND)
    for i, (dx, dy) in enumerate(spots(n, w)):
        if i < n * q:
            dot(a, x + dx, y + dy, r_, color, 0)


def sadamisaki_boso(j, u):
    if j == 0:
        a = blank()
        k = 7.0 * (1 + 0.04 * u)
        shape(a, "佐田岬", 260, 330, k, MINT)
        shape(a, "房総", 650, 600, k, GREY)
        put(a, 60, 130, "佐田岬半島", 110, MINT, 1, "l")
        put(a, 650, 620, "房総半島", 110, WHITE)
        ask(a, 210, 720, 380, MINT, seg(u, 0.15, 0.3), u)
        line(a, [(60, 985), (60 + 20 * k, 985)], WHITE, 10)
        put(a, 80 + 20 * k, 985, "20km", 60, WHITE, 1, "l")
        return a
    if j == 1:
        a = blank()
        to = shape(a, "佐田岬", 490, 520, 21 * (1 + 0.03 * u), MINT)
        put(a, 60, 120, "どこも海のそば", 128, WHITE, 1, "l")
        put(a, 60, 260, "佐田岬半島", 90, MINT, 1, "l")
        ship(a, 90 + 520 * u, 400 + 5 * math.sin(u * 30), 0.55)
        ship(a, 900 - 430 * u, 790 + 5 * math.sin(u * 30 + 2), 0.75)
        ship(a, 330 + 300 * u, 910 + 5 * math.sin(u * 30 + 4), 0.6)
        assert to
        return a
    if j == 2:
        a = blank()
        put(a, 60, 110, "1920年 佐田岬半島", 94, WHITE, 1, "l")
        q = seg(u, 0.02, 0.48)
        square(a, 60, 210, 560, 360, MINT, q, 8)
        put(a, 340, 850, "1km四方", 90, WHITE)
        put(a, 795, 460, f"{360 * max(q, 0.02):.0f}", 180, MINT)
        put(a, 795, 610, "人", 110, MINT)
        put(a, 795, 320, "約", 90, WHITE)
        for i in range(8):
            person(a, 110 + 110 * i, 1040 - 12 * abs(math.sin(u * 20 + i)), 0.75, MINT)
        return a
    if j == 3:
        a = blank()
        put(a, 60, 100, "1920年", 130, WHITE, 1, "l")
        q = seg(u, 0.0, 0.4)
        square(a, 40, 340, 430, 360, MINT, 1, 6)
        square(a, 510, 340, 430, 230, ICE, q, 6)
        put(a, 255, 260, "佐田岬半島", 80, MINT)
        put(a, 725, 260, "房総半島", 80, ICE)
        put(a, 255, 850, "360人", 120, WHITE)
        put(a, 725, 850, f"{230 * max(q, 0.02):.0f}人", 120, WHITE)
        put(a, 490, 985, "佐田岬が1.6倍", 120, MINT, seg(u, 0.5, 0.63))
        x = 40 + 430 * u
        line(a, [(x, 340), (x, 770)], WHITE, 4, halo=False)
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.05, 0.5)
        y = lambda v: 870 - 640 * v / 500  # noqa: E731
        line(a, [(200, 870), (800, 870)], GREY, 7, halo=False)
        for x, t in ((200, "1920年"), (760, "2020年")):
            line(a, [(x, 870), (x, 180)], EDGE, 6, halo=False)
            put(a, x, 950, t, 84, WHITE)
        for name, v0, v1, c, dy in (("佐田岬半島", 360, 110, MINT, 0), ("房総半島", 230, 470, ICE, 0)):
            p = np.array([(200, y(v0)), (760, y(v1))])
            line(a, p, c, 20, max(q, 0.01))
            dot(a, *p[0], 24, c)
            put(a, 175, y(v0) + dy, v0, 84, c, 1, "r")
            if q == 1:
                dot(a, *p[1], 24 + 5 * math.sin(u * 25), c)
            put(a, 795, y(v1), f"{v1}", 100, c, seg(u, 0.48, 0.58), "l")
        put(a, 235, y(130), "佐田岬半島", 80, MINT, 1, "l")
        put(a, 430, y(470) - 60, "房総半島", 80, ICE, seg(u, 0.4, 0.5))
        note(a, "1km四方あたりの人数", 490, 1025, "m")
        return a
    cam = drift(JAPAN, u, 0.05)
    a = land(cam)
    names = (("房総", (140.1, 35.3)), ("能登", (137.0, 37.3)), ("紀伊", (135.8, 34.0)), ("津軽", (140.5, 41.1)), ("佐田岬", (132.2, 33.4)), ("知床", (145.1, 44.1)), ("大隅", (130.9, 31.3)))
    for i, (_, p) in enumerate(names):
        pulse(a, xy(cam, p), u + i, MINT if int(u * 14) % len(names) == i else GREY, 34)
    put(a, 60, 150, "どこの半島？", 140, WHITE, 1, "l")
    ask(a, 250, 500, 330, MINT, 1, u)
    return a


def shiretoko_six(j, u):
    if j == 0:
        a = blank()
        w = 640
        poly(a, [(170, 330), (810, 330), (810, 970), (170, 970)], LAND)
        for i in range(1, 8):
            line(a, [(170 + 80 * i, 330), (170 + 80 * i, 970)], EDGE, 2, halo=False)
            line(a, [(170, 330 + 80 * i), (810, 330 + 80 * i)], EDGE, 2, halo=False)
        put(a, 490, 110, "すいている半島", 128, WHITE)
        put(a, 490, 255, "1km × 1km", 84, MINT)
        ask(a, 490, 640, 440, MINT, 1, u)
        for i, (dx, dy) in enumerate(((60, 90), (560, 120), (80, 540), (580, 560))):
            tree(a, 170 + dx, 330 + dy + 40, 0.8 + 0.08 * math.sin(u * 12 + i))
        assert w
        return a
    if j == 1:
        cam = drift(fit(143.2, 42.8, 146.2, 45.0, (40, 250, 940, 1050)), u, 0.06)
        a = land(cam)
        to = np.array(forms()["知床"]["ring"])
        lo, la = forms()["知床"]["tip"]
        ring_ = np.stack([lo + to[:, 0] / (111.195 * math.cos(math.radians(la))), la + to[:, 1] / 111.195], 1)
        poly(a, xy(cam, ring_), MINT, seg(u, 0, 0.12))
        put(a, 490, 960, "知床半島", 130, MINT, seg(u, 0.35, 0.48))
        number(a, u, 6, "人", y=190, size=300, end=0.2, pre="約", unit_size=150)
        return a
    if j == 2:
        a = blank()
        f = forms()["知床"]
        c = np.array(f["cells"])
        p = np.array(f["ring"])
        m = (p.min(0) + p.max(0)) / 2
        k = 12.0
        to = lambda v: (np.asarray(v, float)[:, :2] - m) * [k, -k] + [470, 570]  # noqa: E731
        now = min(4, int(u / 0.11))
        for i in range(5):
            s = c[c[:, 2] == i]
            col = CORAL if i == 4 and now == 4 else (mix(LAND, GREY, 0.55) if i % 2 else LAND)
            for x, y in to(s):
                a[max(int(y) - 2, 0) : int(y) + 2, max(int(x) - 2, 0) : int(x) + 2] = rgb(col)
        h = to(f["homes"])
        for i, (x, y) in enumerate(h):
            dot(a, x, y, 5 + 2 * math.sin(u * 20 + i), MINT, 0)
        put(a, 60, 120, "知床半島", 120, WHITE, 1, "l")
        put(a, 60, 930, "緑の点は人の住む所", 64, MINT, 1, "l")
        t = to(c[c[:, 2] == 4]).mean(0)
        pulse(a, t, u, WHITE, 105 * max(seg(u, 0.44, 0.52), 0.05))
        put(a, 300, 330, "0人", 210, CORAL, seg(u, 0.45, 0.56))
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.0, 0.48)
        put(a, 235, 110, "知床半島", 90, WHITE)
        put(a, 725, 110, "三浦半島", 90, CORAL)
        square(a, 30, 190, 410, 6, MINT, 1, 9)
        square(a, 480, 190, 490, 3200, CORAL, q, 3)
        put(a, 235, 700, "6人", 130, MINT)
        put(a, 725, 780, "約3200人", 104, CORAL, seg(u, 0.4, 0.5))
        put(a, 490, 950, "どちらも1km四方", 100, WHITE)
        line(a, [(480 + 490 * u, 190), (480 + 490 * u, 680)], WHITE, 4, halo=False)
        return a
    if j == 4:
        a = blank()
        put(a, 490, 110, "いちばんすいている", 100, WHITE)
        put(a, 490, 250, "半島の1位", 100, WHITE)
        for i, y in enumerate((1920, 2020)):
            q = seg(u, 0.03 + 0.25 * i, 0.2 + 0.25 * i)
            x = 255 + 470 * i
            box(a, x - 210, 380, x + 210, 380 + 560 * max(q, 0.01), LAND)
            put(a, x, 460, f"{y}年", 110, WHITE, q)
            if q > 0.6:
                shape(a, "知床", x, 670, 3.6 + 0.12 * math.sin(u * 14 + i), MINT)
            put(a, x, 870, "知床半島", 88, MINT, q)
        return a
    cam = drift(fit(131.4, 32.5, 135.0, 34.6, (30, 120, 950, 1000)), u, 0.06)
    a = land(cam, {p: mix(LAND, MINT, 0.35 + 0.15 * math.sin(u * 14)) for p in ("愛媛県", "高知県", "徳島県", "香川県")})
    put(a, 60, 140, "四国の細長い半島", 108, WHITE, 1, "l")
    ask(a, 520, 590, 420, WHITE, 1, u)
    return a
