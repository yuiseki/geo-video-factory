"""川の向こう側に残った県境。根拠は projects/_ideas/river-stranded-borders/research/findings.md。"""

from kit import *

DATA = HERE / "out/data"
FUK, SAGA = mix(MINT, LAND, 0.72), LAND
C_KURUME = f"国土交通省 筑後川河川事務所 ／ 川：{OSM}"
C_BORDER = f"境：国勢調査の境界データ ／ 川：{OSM}"
C_TORIDE = "取手市の資料"


@lru_cache(None)
def area(name, piece):
    """川の向こう側の土地の輪、昔の川すじ、いまの水面。昔の川すじは、土地の縁のうち、いまの川から離れた所。"""
    d = json.loads((DATA / f"river-stranded-borders-{name}.json").read_text())
    ring_ = np.array(d["pieces"][piece][0])
    now = np.vstack([cut(g, 0, 1) if len(g) < 2 else np.vstack([np.linspace(p, q, 8) for p, q in zip(g, g[1:])]) for g in map(np.array, d["line"])])
    k, near = np.array([0.83, 1.0]), 0.0022
    if name == "tone":  # 小堀の輪は、いまの川の中を下流へ細長く延びるので、向こう側の土地だけにする
        ring_, near = ring_[ring_[:, 0] < 140.0868], 0.0006
    far = np.array([np.hypot(*((now - p) * k).T).min() for p in ring_]) > near
    i = next(i for i in range(len(far)) if far[i] and not far[i - 1])
    r2, f2 = np.roll(ring_, -i, 0), np.roll(far, -i)
    old = r2[: np.nonzero(f2)[0].max() + 1]
    return ring_, old, [np.array(g) for g in d["water"]]


def river_map(cam, name, piece, fills, q=1.0, wet=1.0):
    ring_, old, water_ = area(name, piece)
    a = land(cam, fills, edge=None)
    if q > 0:
        poly(a, xy(cam, ring_), MINT, q)
    rings_on(a, cam, water_, WATER, wet)
    return a


def bend(a, q, w=64, flow=0.0):
    """曲がった川が、まっすぐになる模式図。q は まっすぐの割合。"""
    t = np.linspace(0, 1, 90)
    x = 60 + 880 * t
    y = 800 - 460 * np.exp(-(((t - 0.5) / 0.2) ** 2)) * 1.0
    line(a, np.stack([x, y], 1), mix(WATER, LAND, 0.75 * q), w)
    if q > 0:
        line(a, [(60, 800), (60 + 880 * q, 800)], WATER, w, halo=False)
    p = np.stack([x, y], 1) if q < 0.5 else np.array([(60, 800), (940, 800)])
    for k in range(4):
        run(a, p, (flow + k / 4) % 1, ICE, 0.04, 10)


WORKS = {
    "kurume-nagatoishi": dict(
        probe="A1",
        title="佐賀県側にあるのに、なぜこの町は福岡県久留米市？",
        sub="筑後川 ｜ 福岡県と佐賀県の境",
        head="なぜ福岡県のまま？",
        lines=[
            ("筑後川の佐賀県側にあるのに、長門石は、なぜ福岡県なのでしょうか？", "佐賀県側の長門石|なぜ福岡県？", C_BORDER),
            ("昔の筑後川が、長門石の外側を、大きく回っていたからです。", "昔の筑後川は|外側を回っていた", C_BORDER),
            ("およそ400年前の工事で、筑後川の大きな曲がりが、短くなりました。", "約400年前の工事で|曲がりを短くした", C_KURUME),
            ("でも、県の境は、昔の川の形のまま、残りました。", "川は動いた|県境は残った", C_BORDER),
            ("2020年、長門石には、5965人が暮らしていました。", "川の向こうの長門石|2020年に5965人", "人口：2020年国勢調査（町丁の合計）"),
            ("あなたの街の境目にも、昔の川の形が、隠れているでしょうか？", "あなたの街の境目|昔の川かも？", "模式図"),
        ],
        basis=["全国の数え方 / 筑後川の理由は 3 通り", "筑後川の理由は 3 通り、理由 1 (長門石のほうへ大きく蛇行)", "理由 1 と親の点検 (年は割れるので「約 400 年前」)",
               "全国の数 (stranded.csv の久留米市 201.41 ha、縁の 98 % が昔の川の跡)", "全国の数 (町丁の合計 5,965 人)", "問いだけ。全国の数え方で、ほかにも例がある"],
        note="長編を作るかどうかの判定に使う 1 本。佐賀県側の福岡県は長門石だけではないので、固定コメントなどで「ここだけ」と書かない。",
        description=f"""福岡県久留米市の長門石（ながといし）は、筑後川をはさんで佐賀県の側にあります。筑後川は昔、長門石の外側を大きく曲がって流れていました。江戸時代のはじめごろの工事で曲がりは短くなりましたが、県の境は昔の川の形のまま残りました。

工事の年は資料によって1601年から1619年まで分かれるので、「およそ400年前」としました。筑後川の佐賀県側にある福岡県の土地は、長門石のほかにもあります。人口は2020年の国勢調査の町丁を合計した数です。昔の川すじは、土地の縁の形から描いた目安です。

出典・素材
筑後川の工事　国土交通省 筑後川河川事務所 https://www.qsr.mlit.go.jp/chikugo/archives/kozuichisui/chikugochisui/index1.html
土地の境と人口　総務省統計局「令和2年国勢調査」（e-Stat）を加工
川の形　{S_OSM}
{S_PREF}""",
    ),
    "toride-ohori": dict(
        title="茨城県の小堀は、なぜ利根川の千葉県側にある？",
        sub="利根川 ｜ 茨城県取手市",
        head="なぜ川の向こう側？",
        lines=[
            ("茨城県のおおほりは、なぜ、利根川の千葉県側にあるのでしょうか？", "茨城県の小堀|なぜ千葉県側？", C_BORDER),
            ("明治から大正の工事で、利根川の新しい流れが、町を分けたからです。", "利根川の工事で|町が分かれた", f"{C_TORIDE} ／ 川：{OSM}"),
            ("川が動いても、県の境は、ひとりでには動きません。", "川が動いても|県境は動かない", "地方自治法 第7条 ／ 模式図"),
            ("1914年、おおほりの人たちは、渡し船を始めました。", "1914年|住民が渡し船を開始", C_TORIDE),
            ("1999年には、取手市の循環バスも、走り始めました。", "1999年|循環バスも走る", C_TORIDE),
            ("では、川に合わせて、県境のほうを動かした街は、あるでしょうか？", "県境のほうを|動かした街はある？", "模式図"),
        ],
        basis=["ほかの川の証拠、利根川", "ほかの川の証拠、利根川 (明治 40 年から大正 9 年)", "境を直した例と、手続き (地方自治法第 7 条)",
               "ほかの川の証拠、利根川 (大正 3 年)", "暮らし (平成 11 年に循環バス)", "境を直した例 (深谷市と太田市、2010 年。動画では答えない)"],
        note="渡し船の運航の日と料金は、公開の前に取手市のページで確かめる (動画では運航中とは言っていない)。",
        description=f"""茨城県取手市の小堀（おおほり）は、利根川をはさんで千葉県の側にあります。1907年から1920年の利根川の改修工事で、町が川の両側に分かれました。1914年に住民が渡し船を始め、1967年に町営になり、1999年からは循環バスも走りました。

県をまたぐ市町村の境は、川が動いても自動では変わりません。関係する自治体の議会の議決と申請が要ります。埼玉県深谷市と群馬県太田市のように、2010年に境を動かした例もあります。

出典・素材
小堀の渡し　取手市 https://www.city.toride.ibaraki.jp/mizutomidori/bunkakatsudo/kanko/kankomesho/ohorinowatashi.html
境を変える手続き　地方自治法 第7条
土地の境　総務省統計局「令和2年国勢調査」境界データ（e-Stat）を加工
川の形　{S_OSM}
{S_PREF}""",
    ),
}

NAGA = fit(130.473, 33.3105, 130.505, 33.340, (60, 170, 930, 900))
NAGA_WIDE = fit(130.40, 33.25, 130.58, 33.40, (0, 0, 980, 1080))
OHORI = fit(140.0575, 35.875, 140.092, 35.892, (30, 330, 950, 900))


def kurume_nagatoishi(j, u):
    fills = {"福岡県": FUK, "佐賀県": SAGA}
    if j in (0, 1, 3):
        cam = drift(move(NAGA_WIDE, NAGA, seg(u, 0, 0.35)) if j == 0 else NAGA, u, 0.05)
        ring_, old, _ = area("chikugo", "長門石")
        a = river_map(cam, "chikugo", "長門石", fills)
        o = xy(cam, old)
        c = xy(cam, ring_).mean(0)
        if j == 1:
            line(a, o, WATER, 110, seg(u, 0.05, 0.5), halo=False)
            if u > 0.4:
                for k in range(3):
                    run(a, o, (u * 1.6 + k / 3) % 1, ICE, 0.06, 12)
            put(a, *c, "長門石", 110, WHITE)
            put(a, 60, 130, "昔の筑後川", 110, ICE, seg(u, 0.3, 0.45), "l")
        elif j == 3:
            line(a, o, WATER, 110, 1 - seg(u, 0.05, 0.4) if u < 0.4 else 0, halo=False)
            line(a, o, CORAL, 18, seg(u, 0.25, 0.65))
            if u > 0.6:
                run(a, o, (u * 2.2) % 1, WHITE, 0.08, 14)
            put(a, *c, "福岡県", 120, WHITE)
            put(a, 60, 130, "佐賀県", 110, WHITE, 1, "l")
            put(a, 60, 960, "県の境", 120, CORAL, seg(u, 0.45, 0.6), "l")
        else:
            put(a, 60, 130, "佐賀県側", 120, WHITE, seg(u, 0.2, 0.32), "l")
            put(a, 940, 930, "福岡県", 110, WHITE, seg(u, 0.2, 0.32), "r")
            put(a, *c, "長門石", 110, WHITE, seg(u, 0.32, 0.44))
            if u > 0.44:
                line(a, np.vstack([xy(cam, ring_), xy(cam, ring_)[:1]]), WHITE, 8 + round(5 * (1 + math.sin(u * 26))), halo=False)
        return a
    if j == 2:
        a = blank()
        bend(a, seg(u, 0.25, 0.6), flow=u * 1.4)
        put(a, 490, 130, "約400年前", 170, WHITE)
        put(a, 490, 620, "長門石", 100, MINT)
        note(a, y=1000)
        return a
    if j == 4:
        a = blank()
        waves(a, 900, u)
        box(a, 0, 780, 1080, 905, FUK)
        for i in range(6):
            q = seg(u, 0.05 + 0.06 * i, 0.15 + 0.06 * i)
            if q > 0:
                house(a, 110 + 152 * i, 790, 1.15 * q, HIGH if i % 2 else WHITE, MINT)
        number(a, u, 5965, "人", y=400, size=270)
        put(a, 490, 170, "長門石", 120, WHITE)
        for i in range(5):  # 歩く人
            person(a, (u * 260 + 210 * i) % 1060 - 20, 865, 0.6, WHITE)
        return a
    a = blank()
    t = np.linspace(0, 1, 120)
    p = np.stack([490 + 250 * np.sin(t * 9) * (0.4 + 0.6 * t), 190 + 840 * t], 1)
    w = seg(u, 0.35, 0.7)
    line(a, p, mix(BG, WATER, w), 120, halo=False)
    line(a, p, CORAL, 16, seg(u, 0, 0.4), DASH)
    for k in range(3):
        if w > 0.5:
            run(a, p, (u * 1.4 + k / 3) % 1, ICE, 0.05, 10)
    for x, y in ((170, 420), (820, 380), (180, 800), (850, 780)):
        house(a, x, y, 1.2)
    put(a, 60, 110, "あなたの街", 110, WHITE, 1, "l")
    ask(a, 490, 560, 420, WHITE, seg(u, 0.3, 0.45), u)
    return a


def boat(a, x, y, s=1.0):
    poly(a, [(x - 150 * s, y - 50 * s), (x + 170 * s, y - 50 * s), (x + 120 * s, y + 20 * s), (x - 110 * s, y + 20 * s)], CORAL)
    for k in (-80, -10, 60):
        person(a, x + k * s, y - 46 * s, 0.75 * s)


def toride_ohori(j, u):
    fills = {"茨城県": FUK, "千葉県": SAGA}
    if j in (0, 1):
        cam = drift(OHORI, u, 0.05 if j else 0.09)
        ring_, old, _ = area("tone", "小堀")
        c = xy(cam, ring_).mean(0) + [20, -10]
        a = river_map(cam, "tone", "小堀", fills, wet=1.0)
        if j == 1:
            o = xy(cam, old)
            line(a, o, ICE, 60, seg(u, 0.05, 0.4), halo=False)
            for k in range(3):
                if u > 0.4:
                    run(a, o, (u * 1.6 + k / 3) % 1, WHITE, 0.06, 12)
            put(a, 60, 960, "昔の流れ", 110, ICE, seg(u, 0.12, 0.25), "l")
            put(a, 490, 170, "新しい流れ", 110, WHITE, seg(u, 0.5, 0.62))
            arrow(a, (490, 240), (490, 400), WHITE, 18, seg(u, 0.55, 0.7))
            put(a, *c, "小堀", 120, WHITE)
        else:
            put(a, 60, 120, "茨城県", 120, WHITE, 1, "l")
            put(a, 940, 960, "千葉県側", 120, WHITE, 1, "r")
            put(a, *c, "小堀", 130, WHITE, seg(u, 0.15, 0.3))
            if u > 0.25:
                line(a, np.vstack([xy(cam, ring_), xy(cam, ring_)[:1]]), WHITE, 8 + round(5 * (1 + math.sin(u * 26))), halo=False)
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.15, 0.5)
        t = np.linspace(0, 1, 90)
        p = np.stack([60 + 880 * t, 560 + 210 * np.sin(t * math.pi)], 1)
        n = np.stack([60 + 880 * t, 560 + 210 * np.sin(t * math.pi) * (1 - 2 * q)], 1)
        line(a, n, WATER, 90, halo=False)
        for k in range(4):
            run(a, n, (u * 1.4 + k / 4) % 1, ICE, 0.04, 10)
        line(a, p, CORAL, 18, 1, DASH)
        put(a, 490, 900, "県の境は動かない", 100, CORAL, seg(u, 0.45, 0.6))
        put(a, 490, 150, "川は動く", 130, ICE)
        note(a)
        return a
    if j == 3:
        a = blank()
        waves(a, 780, u)
        boat(a, 130 + 700 * u, 790 + 8 * math.sin(u * 26), 1.35)
        put(a, 490, 190, "1914年", 240, WHITE)
        put(a, 490, 400, "渡し船", 150, MINT, seg(u, 0.2, 0.32))
        return a
    if j == 4:
        a = blank()
        waves(a, 900, u)
        line(a, [(0, 760), (1080, 760)], GREY, 34, halo=False)
        for x in (150, 490, 830):
            box(a, x - 24, 775, x + 24, 1000, GREY)
        x = -40 + 760 * u
        box(a, x - 170, 555, x + 170, 720, MINT)
        for k in range(4):
            box(a, x - 145 + 76 * k, 585, x - 90 + 76 * k, 645, BG)
        for k in (-100, 100):
            dot(a, x + k, 722, 30, WHITE, 8)
        boat(a, 860 - 260 * u, 915 + 8 * math.sin(u * 26), 0.8)
        put(a, 490, 190, "1999年", 240, WHITE)
        put(a, 490, 400, "バスも走る", 140, MINT, seg(u, 0.2, 0.32))
        note(a)
        return a
    a = blank()
    t = np.linspace(0, 1, 90)
    p = np.stack([60 + 880 * t, 560 + 190 * np.sin(t * math.pi * 2)], 1)
    line(a, p, WATER, 100, halo=False)
    g = 0.5 - 0.5 * math.cos(u * 12)
    line(a, np.stack([p[:, 0], 560 + (p[:, 1] - 560) * g], 1), CORAL, 18, 1, DASH)
    put(a, 490, 130, "県境を動かす？", 120, CORAL)
    ask(a, 490, 830, 330, WHITE, 1, u)
    note(a)
    return a
