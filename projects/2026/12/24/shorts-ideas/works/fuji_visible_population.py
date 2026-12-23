"""富士山が見える範囲の 3 本。根拠は projects/_ideas/fuji-visible-population/research/findings.md と、その見通しの計算。"""

from kit import *

SRC = REPO / "tmp/.cache/fuji-visible-population/viewshed_z11_k0.13.npz"
DATA = HERE / "out/data/fuji-visible-population-lines.npz"
FUJI = (138.72742, 35.36064)
BOX = (135.0, 33.0, 141.4, 38.2)  # 見える範囲の画の範囲
CALC = "建物を入れない計算（標高：地理院タイル）"
POP = "2020年国勢調査の人口"
S_CALC = f"""標高　国土地理院 標高タイルを加工 https://maps.gsi.go.jp/development/ichiran.html
人口　総務省統計局「令和2年国勢調査」1kmメッシュ（e-Stat）を加工
{S_PREF}"""
RULE = "山頂の剣ヶ峰と、立った人の目の高さ1.5メートルのあいだを、地形がさえぎるかどうかで計算しました。地球の丸みと、空気で光が曲がる分も入れています。建物、木、天気は考えていません。"
TO = {"ise": (136.7095, 34.4875), "aikawa": (139.3217, 35.529), "nachi": (135.849, 33.694)}
KIHO = (135.92, 33.80)

WORKS = {
    "fuji-share": dict(
        title="富士山が見える場所に、日本人の何割が住んでいる？",
        sub="富士山 ｜ 地形で見通しを計算",
        head="何割が見える？",
        lines=[
            ("富士山が見える場所に、日本人の何割が、住んでいるでしょうか？", "富士山が見える|日本人の何割？", "絵は模式図"),
            ("地形だけで計算すると、およそ3割。3877万人です。", "およそ3割|3877万人", f"{CALC} ／ {POP}"),
            ("東京都は93パーセント。ただし、ビルや木が無ければの話です。", "東京都は93％|ビルが無ければ", f"{CALC} ／ {POP}"),
            ("いっぽう、名古屋市と大阪市は、計算では、0パーセントでした。", "名古屋市と大阪市|どちらも0％", f"{CALC} ／ {C_PREF}"),
            ("それでも、富士山が見える場所は、計算では20の都府県にあります。", "見える場所は|20の都府県", f"{CALC} ／ {C_PREF}"),
            ("では、富士山が見えるいちばん遠い場所は、何キロ先でしょうか？", "いちばん遠いのは|何キロ先？", "絵は模式図"),
        ],
        basis=["前提の問い", "結果 3,877 万人、30.7%", "結果 都府県ごと 東京都 93.0%", "結果 大都市 名古屋市 0%、大阪市 0%", "結果 見える陸地がある都府県 20", "結果 最も遠い地点 (別の回で答える)"],
        note="都府県の 20 は、光の曲がり方を変えると 19〜21 になる (京都府が境目)",
        description=f"""富士山の山頂が見える場所に住む人を、地形だけで計算すると、3877万人、日本の人口の30.7パーセントでした。計算の条件を変えても、31から33パーセントほどです。

{RULE}見える場所がある都府県の数は、条件によって19から21まで変わります。京都府と和歌山県で見えるのは、人の住んでいない山の上だけです。

出典・素材
{S_CALC}""",
    ),
    "ise-and-aikawa": dict(
        title="208キロも離れた伊勢市から、なぜ富士山が見える？",
        sub="伊勢市と愛川町 ｜ 建物を入れずに計算",
        head="遠いのに見える",
        lines=[
            ("富士山から208キロも離れた伊勢市で、なぜ、富士山が見えるのでしょうか？", "208キロ先の伊勢市|なぜ見える？", C_PREF),
            ("あいだの山が、富士山よりずっと低くて、頂上を隠さないからです。", "あいだの山が|頂上を隠さない", CALC),
            ("ところが、56キロ先の神奈川県愛川町からは、見えません。", "56キロの愛川町|計算では見えない", f"{CALC} ／ {C_PREF}"),
            ("手前にある丹沢の山が、富士山の頂上を、隠しているからです。", "手前の丹沢が|頂上を隠す", CALC),
            ("埼玉県の秩父市も、計算では、人が住む場所からは見えません。", "埼玉県秩父市も|見えない", f"{CALC} ／ 絵は模式図"),
            ("あなたの街と富士山のあいだには、どんな山が、ありますか？", "あなたの街との|あいだの山は？", "絵は模式図"),
        ],
        basis=["結果 遠いのに見える町 伊勢市 75% (208 km)", "見通しの断面を計算し直した (途中の高い土地は 1,496 m まで。どこも視線より下)", "結果 近いのに見えない町 愛川町 55.8 km、0%", "計算し直した。40.3 km 先の標高 1,576 m が隠す (丹沢)", "結果 秩父市 78.8 km、0%", "問い"],
        note="伊勢市で見えるのは、人口の割合で 75%。町の名前を下げる言い方をしない",
        description=f"""富士山から208キロ離れた三重県伊勢市では、地形だけの計算で、人口の75パーセントが住む場所から山頂が見えます。いっぽう、56キロの神奈川県愛川町と、79キロの埼玉県秩父市では、人が住む場所のどこからも見えない、という計算になりました。愛川町では、富士山から40キロほどの所にある丹沢の山が、山頂を隠します。

{RULE}距離は、町に住む人の場所の真ん中の値です。

出典・素材
{S_CALC}""",
    ),
    "fuji-farthest": dict(
        title="富士山が見えるいちばん遠い場所は、何キロ先？",
        sub="富士山 ｜ 地形で見通しを計算",
        head="どこまで見える？",
        lines=[
            ("富士山が見えるいちばん遠い場所は、富士山から何キロ先でしょうか？", "いちばん遠いのは|何キロ先？", "絵は模式図"),
            ("322キロ先です。和歌山県、那智勝浦ちょうの山の上です。", "322キロ先|和歌山県の山の上", f"{CALC} ／ {C_PREF}"),
            ("地球は丸いので、322キロ先では、地面が7キロも沈んでいます。", "地球の丸みで|7キロ沈む", CALC),
            ("それでも、高さ884メートルの山からは、頂上だけ見えます。", "884メートルの山|頂上だけ見える", f"{CALC} ／ 絵は模式図"),
            ("人が住む場所では、三重県のきほうちょうが最も遠く、309キロです。", "人が住む場所では|三重県の紀宝町", f"{CALC} ／ {C_PREF}"),
            ("では、富士山が見えるいちばん北の県は、どこでしょうか？", "いちばん北の|県はどこ？", "絵は模式図"),
        ],
        basis=["前提の問い", "結果 322.3 km、標高 884 m", "方法の式 d^2/(2R)×(1-0.13) を 322.3 km で計算 (7.1 km)", "結果 標高 884 m。見える点で山頂だけ見える", "結果 紀宝町 309.4 km", "問い (計算では福島県。光の曲がりが強い条件では山形県の 1 点)"],
        note="最遠の撮影の記録 322.9 km は二次資料だけなので、台詞では言っていない",
        description=f"""富士山の山頂が見える、いちばん遠い場所を地形から計算すると、322.3キロ先の和歌山県那智勝浦町、標高884メートルの山の上でした。人が住む場所では、309キロ先の三重県紀宝町がいちばん遠くなりました。

{RULE}地球の丸みで沈む7キロは、光が曲がる分を引いた値です。

出典・素材
{S_CALC}""",
    ),
}


# ---- 計算の結果から、画に要る分だけ取り出す (1 度だけ)
@lru_cache(1)
def lines():
    if not DATA.exists():
        z = np.load(SRC)
        d, H, V = z["d"], z["H"], z["vis_top_1.5"]
        la0, lo0 = math.radians(FUJI[1]), math.radians(FUJI[0])

        def polar(lon, lat):
            lo, la = np.radians(lon) - lo0, np.radians(lat)
            t = np.degrees(np.arctan2(np.sin(lo) * np.cos(la), math.cos(la0) * np.sin(la) - math.sin(la0) * np.cos(la) * np.cos(lo))) % 360
            h = np.sin((la - la0) / 2) ** 2 + math.cos(la0) * np.cos(la) * np.sin(lo / 2) ** 2
            return np.round(t / 0.02).astype(int) % 18000, 2 * 6371000 * np.arcsin(np.sqrt(h))

        w, s, e, n = BOX
        y = np.linspace(merc((w, n))[1], merc((w, s))[1], 1300)
        lat = np.linspace(n, s, 1300)  # 緯度の刻みは等間隔。画では縦を伸ばして重ねる
        lon = np.linspace(w, e, 1500)
        del y
        LO, LA = np.meshgrid(lon, lat)
        i, D = polar(LO, LA)
        k = np.clip(np.searchsorted(d, D), 0, 5999)
        out = dict(map=((V[i, k] & (H[i, k] > 0)) & (D < 340000)), land=H[i, k] > 0)
        for name, p in TO.items():
            i, D = polar(*np.array(p))
            m = d <= D
            q = np.linspace(0, D, 700)
            g = [H[int(i)][m][(d[m] >= a) & (d[m] < b)] for a, b in zip(q[:-1], q[1:])]
            out[name] = np.array([x.max() if len(x) else 0 for x in g], "f4")
            out[name + "_km"] = D / 1000
        DATA.parent.mkdir(parents=True, exist_ok=True)
        tmp = DATA.with_suffix(f".{id(out)}.npz")
        np.savez_compressed(tmp, **out)
        tmp.replace(DATA)
    z = np.load(DATA)
    return {k: z[k] for k in z.files}


def visible(a, cam, q=1.0):
    """見える土地をミントで重ねる。富士山から外へ広がる。"""
    m = lines()["map"].astype(np.uint8) * 255
    w, s, e, n = BOX
    # 緯度を等間隔に取った画なので、細い帯ごとに置く
    out = np.zeros((1080, 1080), np.uint8)
    for k in range(13):
        la0, la1 = n - (n - s) * k / 13, n - (n - s) * (k + 1) / 13
        p, r_ = xy(cam, (w, la0)), xy(cam, (e, la1))
        t = np.float32([[(r_[0] - p[0]) / 1500, 0, p[0]], [0, (r_[1] - p[1]) / 100, p[1]]])
        strip = cv2.warpAffine(m[100 * k : 100 * k + 100], t, (1080, 1080), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT)
        out = np.maximum(out, strip)
    y, x = np.mgrid[0:1080, 0:1080]
    f = xy(cam, FUJI)
    out[np.hypot(x - f[0], y - f[1]) > 1400 * q] = 0
    k = (out / 255.0)[..., None]
    a[:] = (a * (1 - k) + np.array(rgb(MINT)) * k).astype(np.uint8)


def peak(a, p, s=1.0):
    mountain(a, p[0], p[1] + 34 * s, 130 * s, 84 * s, "#6f8fae", True)


def section(name, u, flip=False, start=0.0, end=0.45, top=230, base=800):
    """富士山 (左) から町 (右) までの本当の断面。地球の丸みの分だけ下げる。高さは強調してある。"""
    z = lines()
    h, D = z[name], float(z[name + "_km"])
    d = np.linspace(0, D, len(h))
    drop = d * d / (2 * 6371 / 0.87)
    v = np.maximum(h, 0) / 1000 - drop
    lo, hi = min(v.min(), -0.1), 3.78
    X = lambda k: 190 + 720 * k / D  # noqa: E731
    Y = lambda k: base - (base - top) * (k - lo) / (hi - lo)  # noqa: E731
    a = blank()
    left = d < min(16, D * 0.2)  # 富士山の向こう側は、手前の形を裏返して描く
    x0 = X(0)
    poly(a, [*zip(X(d), Y(v)), (X(D), 1080), (0, 1080), (0, Y(v[left][-1]) + 40), *zip((2 * x0 - X(d[left]))[::-1], Y(v[left])[::-1])], GREEN)
    box(a, X(D), Y(v[-1]), 1080, 1080, GREEN)
    sea = h <= 0
    for i in np.flatnonzero(sea[:-1]):
        box(a, X(d[i]) - 1, Y(v[i]), X(d[i + 1]) + 1, Y(v[i]) + 34, "#5a9fc4")
    k = d < 9
    snow = k & (h > 2500)
    poly(a, [*zip(X(d[snow]), Y(v[snow])), *zip((2 * x0 - X(d[snow]))[::-1], Y(v[snow])[::-1])], WHITE)
    e = np.array((X(D), Y(v[-1] + 0.0)))
    t = np.array((X(0), Y(3.776)))
    return a, e, t, X, Y, d, v


def fuji_share(j, u):
    if j == 0:
        a = blank()
        mountain(a, 490, 760, 980, 560, "#6f8fae", True)
        box(a, 0, 758, 1080, 1080, "#2c3a36")
        for i in range(11):
            on = i <= u * 14
            person(a, 70 + 86 * i, 960, 0.95, WHITE if on else GREY)
        ask(a, 490, 520, 380, MINT, 1, u)
        return a
    if j == 1:
        a = blank()
        n = 30.7 * seg(u, 0.05, 0.5)
        for i in range(100):
            person(a, 90 + 88 * (i % 10), 395 + 68 * (i // 10), 0.46, MINT if i < n else "#4a4d5a")
        number(a, u, 3877, "万人", y=150, size=230)
        t = int(u * 40) % 31
        if u > 0.5:
            person(a, 90 + 88 * (t % 10), 395 + 68 * (t // 10), 0.46, WHITE)
        note(a, "1人が、日本の人口の1％", 60, 1035)
        return a
    if j == 2:
        a = blank()
        rows = [("東京都", 93, "93％", MINT), ("埼玉県", 90, "90％", "#2f8f78"), ("千葉県", 86, "86％", "#2f8f78"), ("神奈川県", 67, "67％", "#2f8f78")]
        hbars(a, u, rows, y0=90, step=236, h=100, size=112, word=84, start=0, end=0.6)
        if u > 0.6:
            box(a, 60, 146, 60 + 870, 246, mix(MINT, WHITE, 0.25 + 0.25 * math.sin(u * 30)))
        note(a, "見える場所に住む人の割合", 60, 1025)
        return a
    if j == 3:
        cam = drift(fit(134.9, 33.6, 140.9, 37.3, (30, 90, 950, 1000)), u, 0.05)
        a = land(cam)
        visible(a, cam, seg(u, 0, 0.35))
        water(a, cam)
        peak(a, xy(cam, FUJI), 1.1)
        n, o = xy(cam, (136.9066, 35.1815)), xy(cam, (135.5022, 34.6937))
        pin(a, n, "名古屋市", -10, -80, 88, WHITE, seg(u, 0.3, 0.4))
        put(a, n[0] - 40, n[1] - 190, "0％", 170, CORAL, seg(u, 0.4, 0.5))
        pin(a, o, "大阪市", 0, 80, 88, WHITE, seg(u, 0.45, 0.55))
        put(a, o[0], o[1] + 205, "0％", 170, CORAL, seg(u, 0.55, 0.65))
        put(a, 940, 60, "緑：富士山が見える土地", 64, MINT, 1, "r")
        return a
    if j == 4:
        cam = drift(fit(135.0, 33.5, 141.2, 38.7, (40, 60, 940, 1010)), u, 0.05)
        a = land(cam)
        names = ("静岡県 山梨県 神奈川県 東京都 埼玉県 長野県 愛知県 千葉県 群馬県 岐阜県 栃木県 茨城県 富山県 三重県 新潟県 滋賀県 福島県 奈良県 和歌山県 京都府").split()
        assert len(names) == 20
        for i, p in enumerate(names):
            pref(a, cam, p, MINT, seg(u, 0.028 * i, 0.028 * i + 0.05), EDGE)
        water(a, cam)
        peak(a, xy(cam, FUJI), 1.2)
        number(a, u, 20, "都府県", y=170, size=230, end=0.5, x=345, unit_size=100, color=WHITE)
        return a
    a = blank()
    mountain(a, 210, 800, 380, 260, "#6f8fae", True)
    box(a, 0, 798, 1080, 1080, "#2c3a36")
    q = 0.25 + 0.75 * (0.5 - 0.5 * math.cos(u * 7))
    arrow(a, (230, 890), (230 + 700 * q, 890), MINT, 20)
    person(a, 230 + 700 * q, 798, 1.0)
    put(a, 490, 985, "何キロ先？", 130, WHITE)
    ask(a, 640, 330, 380, MINT, 1, u)
    return a


def ise_and_aikawa(j, u):
    z = lines()
    if j in (0, 2):
        wide = fit(136.4, 34.1, 139.7, 36.0, (60, 160, 930, 960))
        near = fit(138.55, 35.2, 139.5, 35.75, (100, 220, 880, 940))
        cam = drift(wide if j == 0 else move(wide, near, seg(u, 0, 0.3)), u, 0.05)
        a = land(cam, {"三重県": "#4a4d5a"} if j == 0 else {"神奈川県": "#4a4d5a"})
        f, t = xy(cam, FUJI), xy(cam, TO["ise" if j == 0 else "aikawa"])
        q = seg(u, 0.05, 0.4) if j == 0 else seg(u, 0.3, 0.45)
        c = MINT if j == 0 else CORAL
        line(a, [t, t + (f - t) * max(q, 0.02)], c, 16, dash=None if j == 0 else DASH)
        peak(a, f, 1.6)
        dot(a, *t, 22, c)
        if j == 0:
            put(a, t[0] + 20, t[1] + 85, "伊勢市", 110, WHITE)
            put(a, 690, 110, "208km", 180, MINT, seg(u, 0.3, 0.42))
            ask(a, 230, 390, 300, WHITE, 1, u)
        else:
            put(a, t[0] - 20, t[1] - 90, "愛川町", 110, WHITE)
            put(a, f[0] + 10, f[1] + 110, "富士山", 100, WHITE)
            put(a, 330, 150, "56km", 200, CORAL, seg(u, 0.35, 0.47))
            cross(a, *((f + t) / 2), 62, CORAL, seg(u, 0.55, 0.65))
        return a
    if j in (1, 3):
        a, e, t, X, Y, d, v = section("ise" if j == 1 else "aikawa", u)
        q = seg(u, 0.05, 0.45)
        if j == 1:
            line(a, [e, e + (t - e) * max(q, 0.02)], MINT, 13)
            if u > 0.45:
                run(a, [t, e], (u * 3) % 1, WHITE)
            house(a, e[0] - 5, e[1] + 6, 0.55)
            put(a, 590, 130, "頂上が隠れない", 116, MINT, seg(u, 0.4, 0.52))
            put(a, 60, 935, "富士山", 100, WHITE, 1, "l")
            put(a, 940, 935, "伊勢市", 100, WHITE, 1, "r")
        else:
            m = (d > 30) & (d < 50)
            i = np.flatnonzero(m)[np.argmax(((v - v[-1]) / np.maximum(d[-1] - d, 1))[m])]
            p = np.array((X(d[i]), Y(v[i])))
            line(a, [e, e + (p - e) * max(q, 0.02)], CORAL, 13)
            r0 = p + (p - e) * 0.9
            if q >= 1:
                line(a, [p, p + (r0 - p) * seg(u, 0.45, 0.6)], CORAL, 9, dash=DASH, halo=False)
            cross(a, *p, 48, CORAL, seg(u, 0.45, 0.55))
            house(a, e[0] - 5, e[1] + 6, 0.55)
            put(a, p[0] + 10, p[1] - 130, "丹沢", 150, WHITE, seg(u, 0.4, 0.5))
            put(a, 60, 935, "富士山", 100, WHITE, 1, "l")
            put(a, 940, 935, "愛川町", 100, WHITE, 1, "r")
            pulse(a, p, u, CORAL, 78)
        put(a, 940, 1035, "高さを強調した断面", 46, WHITE, 1, "r")
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.05, 0.4)
        mountain(a, 700, 800, 520, 480 * 0.78, "#6f8fae", True)
        x = 1180 - 600 * q
        mountain(a, x, 800, 900, 480, GREEN)
        mountain(a, x - 330, 800, 620, 330, "#3d6b55")
        box(a, 0, 798, 1080, 1080, "#2c3a36")
        for i in range(6):
            house(a, 90 + 160 * i, 900, 0.85, WHITE if int(u * 14) % 6 == i else HIGH)
        put(a, 490, 160, "0％", 280, CORAL, seg(u, 0.35, 0.47))
        put(a, 490, 990, "埼玉県秩父市", 110, WHITE)
        return a
    a = blank()
    mountain(a, 180, 800, 330, 250, "#6f8fae", True)
    k = int(u * 7) % 3
    for i, (w, h) in enumerate(((260, 180), (300, 330), (240, 110))):
        g = seg(u * 7 % 1, 0, 0.5) if i == k else 0
        if g:
            mountain(a, 520, 800, w, h * g, GREEN)
    box(a, 0, 798, 1080, 1080, "#2c3a36")
    house(a, 830, 800, 1.3)
    ask(a, 520, 270, 330, WHITE, 1, u)
    put(a, 180, 885, "富士山", 92, WHITE)
    put(a, 800, 885, "あなたの街", 92, WHITE)
    return a


def fuji_farthest(j, u):
    if j == 0:
        a = blank()
        mountain(a, 700, 640, 520, 400, "#6f8fae", True)
        box(a, 0, 638, 1080, 1080, "#2c3a36")
        q = seg(u, 0.05, 0.85)
        for i in range(11):
            x = 900 - 84 * i
            h = 60 if i % 5 == 0 else 34
            line(a, [(x, 800 - h), (x, 800)], MINT if (900 - x) / 840 <= q else GREY, 10, halo=False)
        line(a, [(900, 800), (900 - 840 * max(q, 0.02), 800)], MINT, 16)
        person(a, 900 - 840 * q, 720, 0.9)
        put(a, 490, 930, "何キロ先？", 160, WHITE)
        ask(a, 230, 260, 370, MINT, 1, u)
        return a
    if j in (1, 4):
        cam = drift(fit(135.3, 33.3, 139.9, 36.0, (50, 130, 940, 1000)), u, 0.05)
        p = "和歌山県" if j == 1 else "三重県"
        a = land(cam, {p: "#4a4d5a"})
        f, t = xy(cam, FUJI), xy(cam, TO["nachi"] if j == 1 else KIHO)
        if j == 4:
            city(a, cam, "三重県", "紀宝町", MINT, seg(u, 0.1, 0.3))
        q = seg(u, 0.05, 0.42)
        line(a, [f, f + (t - f) * max(q, 0.02)], MINT, 16)
        peak(a, f, 1.7)
        dot(a, *(f + (t - f) * q), 20, WHITE)
        if j == 1:
            mountain(a, t[0], t[1] + 20, 110, 80, GREEN)
            put(a, t[0] + 60, t[1] + 90, "那智勝浦町", 96, WHITE, seg(u, 0.4, 0.5), "l")
            number(a, u, 322, "km", y=200, size=250, x=370)
        else:
            put(a, t[0] + 60, t[1] + 80, "紀宝町", 110, WHITE, seg(u, 0.35, 0.47), "l")
            number(a, u, 309, "km", y=200, size=250, x=370)
            pulse(a, t, u, WHITE, 60)
        return a
    if j == 2:
        a, e, t, X, Y, d, v = section("nachi", u, top=250, base=860)
        q = seg(u, 0.1, 0.45)
        x = X(d[-1]) - 22
        line(a, [(X(0), Y(0)), (x + 30, Y(0))], GREY, 8, dash=DASH, halo=False)
        y0, y1 = Y(0), Y(v[-1] - 0.884)
        arrow(a, (x, y0), (x, y0 + (y1 - y0) * q), CORAL, 18)
        put(a, x - 60, (y0 + y1) / 2 - 20, "7km", 210, CORAL, seg(u, 0.3, 0.42), "r")
        put(a, 940, y0 - 70, "平らなら", 84, WHITE, 1, "r")
        put(a, 60, 160, "富士山", 100, WHITE, 1, "l")
        k = 0.1 + 0.8 * u
        i = int(k * (len(d) - 1))
        dot(a, X(d[i]), Y(v[i]) - 16, 16, WHITE)
        put(a, 60, 1030, "高さを強調した断面", 46, WHITE, 1, "l")
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.08, 0.45)
        # 丸い地面の向こうに、頂上だけが出る
        mountain(a, 760, 950, 640, 640, "#6f8fae", True)
        t = np.linspace(-0.6, 0.6, 80)
        poly(a, [*zip(560 + 2300 * np.sin(t), 2750 - 2300 * np.cos(t)), (1080, 1080), (0, 1080)], WATER)
        poly(a, [(0, 640), (160, 560), (330, 640), (470, 800), (520, 1080), (0, 1080)], GREEN)
        person(a, 160, 566, 0.85)
        s, g = np.array((180, 468.0)), np.array((735, 335.0))
        line(a, [s, s + (g - s) * max(q, 0.02)], MINT, 13)
        if q >= 1:
            pulse(a, (760, 335), u, MINT, 80)
        put(a, 490, 150, "頂上だけ見える", 122, MINT, seg(u, 0.42, 0.54))
        put(a, 215, 740, "884m", 140, WHITE)
        put(a, 740, 800, "富士山", 100, WHITE)
        note(a)
        return a
    a = blank()
    quiz(a, u, ["福島県", "新潟県", "山形県"], y0=330, step=235, size=130)
    put(a, 60, 130, "北の限界は？", 120, WHITE, 1, "l")
    mountain(a, 800, 1010, 260, 170, "#6f8fae", True)
    return a
