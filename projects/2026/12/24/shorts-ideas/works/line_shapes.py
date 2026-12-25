"""道すじの形。根拠は projects/_ideas/line-shapes/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *

C_RAIL = "線路：国土数値情報（鉄道）"
C_MAP = f"{C_RAIL} ／ {C_GSI}"
C_DIET = "帝国議会会議録（1926年2月19日、衆議院）"
C_WARD = f"{C_RAIL} ／ 国勢調査の境界"
C_JCCA = "建設コンサルタンツ協会「丸ノ内線」講演録"
S_RAIL = "線路の形　国土数値情報（鉄道、国土交通省）を加工、CC BY 4.0 https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2025.html"

WORKS = {
    "ofunato": dict(
        title="岩手県の大船渡線は、なぜまっすぐの3.2倍も遠回りする？",
        sub="岩手県 ｜ 大船渡線",
        head="なぜ3.2倍も？",
        lines=[
            ("岩手県の大船渡線には、なぜ、3.2倍も遠回りする所がある？", "岩手県の大船渡線|なぜ3.2倍遠回り？", C_MAP),
            ("答えは、北にある、いくつもの町や村を、回ったからです。", "答えは北の町や村|順に回ったから", f"{C_DIET} ／ {C_GSI}"),
            ("千厩まで、まっすぐなら8キロ。線路は、26キロあります。", "まっすぐなら約8km|線路は約26km", f"{C_RAIL}から計測"),
            ("もとの計画は、まっすぐ。でも、客と荷物の多い道すじを選びました。", "元の計画はまっすぐ|客と荷物の多い道へ", f"{C_DIET} ／ {C_GSI}"),
            ("鉄道省も国会で、四角の三辺を回る形だと、説明しました。", "1926年の国会の記録|「四角ノ三邊」", C_DIET),
            ("では、東京で、3.9倍も遠回りする地下鉄は、何線でしょう？", "3.9倍遠回りする|東京の地下鉄は？", C_WARD),
        ],
        basis=["1. 大船渡線 (trial/01_paths.py で 3.21 倍)", "1. 大船渡線 (八田嘉明の答弁「他ノ幾多ノ町村ニ關係ノアル地點ヲ迂囘シタ方ガ、利益デアル」)", "1. 大船渡線 (直線 8.1 km、線路 26.1 km)",
               "1. 大船渡線 (答弁「眞直グニ四角ノ一邊ヲ通過シテ行ク」「旅客貨物ノ數計ガ多イ」)", "1. 大船渡線 (答弁「丁度四角ノ三邊ヲ廻ッテ」)", "5. 丸ノ内線 (同じ日の丸ノ内線が答える)"],
        note="丸ノ内線の回より先に出す。政治家が曲げた、とは言わない。",
        description=f"""岩手県の大船渡線は、陸中門崎駅から北の摺沢駅へ回り、千厩駅へ南下します。まっすぐ結ぶと約8.1kmの2つの駅の間に、線路は約26.1kmあります。3.2倍は、この2つの駅の間の値です。

1926年の国会で、鉄道省の八田嘉明は、もとは千厩をまっすぐ通る予定の線だったこと、距離は遠くなり工事の費用も高くなるが、旅客と貨物が多いので、ほかの町や村を回るほうが利益になると判断したことを説明しました。このとき、線の形を「四角ノ三邊ヲ廻ッテ」と表しています。選んだときの完全な書類は、焼けて残っていないとも話しています。

元の計画の線は、2つの駅をまっすぐ結んだ模式図です。

出典・素材
第51回帝国議会 衆議院 予算委員第七分科 第6号（1926年2月19日） https://teikokugikai-i.ndl.go.jp/txt/005113618X00619260219/45
{S_RAIL}
土地の高さ　{S_GSI}
{S_PREF}""",
    ),
    "marunouchi": dict(
        title="丸ノ内線は、なぜ池袋から新宿まで3.9倍も遠回りする？",
        sub="東京都 ｜ 地下鉄丸ノ内線",
        head="なぜ3.9倍も？",
        lines=[
            ("池袋から新宿まで、丸ノ内線は、なぜ3.9倍も遠回りする？", "丸ノ内線は池袋〜新宿|なぜ3.9倍遠回り？", C_WARD),
            ("答えは、2つの駅から、それぞれ都心へ、人を運ぶ線だからです。", "答えは2つの駅から|都心へ人を運ぶから", f"{C_JCCA} ／ {C_RAIL}"),
            ("まっすぐ結ぶと、4.3キロ。線路は、16.7キロあります。", "まっすぐなら4.3km|線路は16.7km", f"{C_RAIL}から計測"),
            ("戦後の山手線は、池袋の近くで、定員の3倍の混雑でした。", "1940年代の山手線|混雑は定員の3倍", f"{C_JCCA} ／ 模式図"),
            ("1925年の計画では、終点は、池袋でなく大塚でした。", "1925年の計画では|終点は大塚だった", f"{C_JCCA} ／ {C_RAIL}"),
            ("では、山手線が、丸くなく、縦に長いのは、なぜでしょうか？", "では、山手線は|なぜ縦に長い？", C_WARD),
        ],
        basis=["5. 丸ノ内線 (trial/01_paths.py で 3.89 倍)", "5. 丸ノ内線 (講演録 図4「郊外私鉄・国鉄のターミナル駅から都心方向への輸送力増強が課題」)", "5. 丸ノ内線 (直線 4.3 km、線路 16.7 km)",
               "5. 丸ノ内線 (講演録 1.(4)「山手線池袋駅〜大塚駅間の混雑率は300%」)", "5. 丸ノ内線 (講演録 1.(1) 1925 年の内務省告示第 56 号)", "6. 山手線 (次の日の山手線が答える)"],
        note="大船渡線の回の後に出す。最後の問いは山手線の回が答える。",
        description=f"""東京の地下鉄丸ノ内線は、池袋駅と新宿駅の間で、東京駅や銀座駅を通るUの字の形をしています。まっすぐ結ぶと約4.3km、線路の形から測ると約16.7kmです。東京地下鉄の公表では、この区間は16.9kmです。

郊外の電車が集まる池袋駅と新宿駅から、それぞれ都心へ向かう人を運ぶことが、この線の役目でした。1940年代、池袋駅から都心へ向かう鉄道は山手線だけで、池袋駅と大塚駅の間の混雑率は300%に達していました。もとになった1925年の計画は、新宿から都心を通り、大塚で終わる線でした。1946年の計画で、池袋を通る形に変わりました。

1925年の計画の線は、いまの丸ノ内線の形を使った模式図です。混雑の図も模式図です。

出典・素材
野焼計史ほか「戦後の苦難の中で建設され、東京都心の大発展を導いた地下鉄丸ノ内線」建設コンサルタンツ協会 https://www.jcca.or.jp/infra70n/files/PJNO_02.pdf
{S_RAIL}
{S_PREF}""",
    ),
}

relief("ofunato-wide", 141.12, 38.83, 141.48, 39.09, high=900)
OFUNATO = fit(141.222, 38.912, 141.362, 39.001, (90, 350, 900, 850))
TOKYO = fit(139.688, 35.668, 139.782, 35.738, (90, 200, 900, 960))
WARDS = "千代田区 中央区 港区 新宿区 文京区 台東区 墨田区 江東区 品川区 目黒区 渋谷区 中野区 豊島区 北区 荒川区 板橋区 練馬区 杉並区 世田谷区 大田区".split()


@lru_cache(None)
def data(name):
    got = json.loads((HERE / f"out/data/line-shapes-{name}.json").read_text())
    return np.array(got["path"]), got.get("stations")


def unrolled(p, q, x, y, length):
    """線を、長さを変えずに、q が 1 へ進むほど横一線に伸ばす。p は画面の座標、length は伸びきった長さ。"""
    n = 400
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    t = np.linspace(0, s[-1], n)
    p = np.stack([np.interp(t, s, p[:, k]) for k in (0, 1)], 1) * length / s[-1]
    d = np.diff(p, axis=0)
    turn = np.unwrap(np.arctan2(d[:, 1], d[:, 0])) * (1 - q)
    step = np.hypot(d[:, 0], d[:, 1]) * (1 - q) + length / (n - 1) * q
    out = np.vstack([[(0, 0)], np.cumsum(np.stack([np.cos(turn), np.sin(turn)], 1) * step[:, None], 0)])
    lo, hi = out.min(0), out.max(0)
    return out - [(lo[0] + hi[0]) / 2 - x, (lo[1] + hi[1]) / 2 - y]


def lengths(name, u, line_km, straight_km, texts):
    """線路をほどいて、まっすぐな距離と同じ縮尺で並べる。"""
    a = blank()
    p = data(name)[0]
    m = xy(OFUNATO if name == "ofunato" else TOKYO, p)
    q = seg(u, 0.12, 0.55)
    w = 860
    put(a, 60, 110, "まっすぐ", 84, MINT, 1, "l")
    put(a, 930, 110, texts[0], 130, MINT, 1, "r")
    line(a, [(60, 230), (60 + w * straight_km / line_km, 230)], MINT, 34)
    put(a, 60, 400, "線路", 84, CORAL, 1, "l")
    put(a, 930, 400, texts[1], 150, CORAL, seg(u, 0.35, 0.5), "r")
    k = unrolled(m, q, 490, 740, w)
    line(a, k, CORAL, 26)
    dot(a, *k[0], 24, WHITE)
    dot(a, *k[-1], 24, WHITE)
    if u > 0.55:
        run(a, k, (u - 0.55) / 0.45, WHITE)
    note(a, "2本の線は同じ縮尺")
    return a


def ofunato(j, u):
    p, st = data("ofunato")
    if j == 2:
        return lengths("ofunato", u, 26.1, 8.1, ("約8km", "約26km"))
    if j == 5:
        return tokyo_question(u)
    cam = drift(OFUNATO, u, 0.04)
    m = xy(cam, p)
    if j == 4:
        a = ground("ofunato-wide", cam)
        a = np.round(a * 0.45 + blank() * 0.55).astype(np.uint8)
        line(a, m, CORAL, 16)
        s = np.array([m[0], (m[0][0], 420), (m[-1][0], 420), m[-1]])
        line(a, [s[0], s[3]], GREY, 10, 1, DASH, False)
        line(a, s, WHITE, 26, seg(u, 0.08, 0.55))
        for i, t in enumerate((0.2, 0.36, 0.5)):
            c = (s[i] + s[i + 1]) / 2
            put(a, c[0] + (85, 0, -85)[i], c[1] + (0, 90, 0)[i], str(i + 1), 130, WHITE, seg(u, t, t + 0.1))
        put(a, 490, 170, "四角の三辺", 170, WHITE, seg(u, 0.35, 0.5))
        if u > 0.55:
            run(a, s, (u - 0.55) / 0.45, CORAL)
        return a
    a = ground("ofunato-wide", cam)
    if j in (0, 3):
        line(a, [m[0], m[-1]], MINT, 16, 1, DASH)
    if j == 0:
        line(a, m, CORAL, 22, seg(u, 0.0, 0.6) * 0.75 + 0.25)
        put(a, 490, 150, "3.2倍？", 230, CORAL)
        if u > 0.6:
            run(a, m, (u - 0.6) / 0.4, WHITE)
    elif j == 1:
        line(a, m, CORAL, 22)
        put(a, 490, 150, "町や村を回る", 150, WHITE, seg(u, 0.15, 0.3))
        for i, (n, dx, dy) in enumerate((("陸中松川", 0, 0), ("猊鼻渓", 0, 0), ("柴宿", 0, 0), ("摺沢", 30, -70))):
            q = seg(u, 0.1 + 0.12 * i, 0.22 + 0.12 * i)
            if q > 0:
                c = xy(cam, st[n])
                pin(a, c, n if dy else "", dx, dy, 120, WHITE, q, 24)
                pulse(a, c, u + 0.1 * i, WHITE, 44)
        if u > 0.55:
            run(a, m, (u - 0.55) / 0.45, WHITE)
    else:
        mid = (m[0] + m[-1]) / 2
        put(a, mid[0], mid[1] - 80, "元の計画", 84, MINT)
        line(a, m, CORAL, 24, seg(u, 0.3, 0.75))
        put(a, 490, 150, "客と荷物が多い", 130, CORAL, seg(u, 0.45, 0.6))
        run(a, [m[0], m[-1]], u / 0.3 if u < 0.3 else 1, WHITE)
        if u > 0.75:
            run(a, m, (u - 0.75) / 0.25, WHITE)
    pin(a, m[0], "陸中門崎", 0, 90, 90, WHITE, 1, 26)
    pin(a, m[-1], "千厩", 0, 95, 120, WHITE, 1, 26)
    if j == 3:
        note(a, "元の計画の線は模式図", 60, 1022)
    return a


def city_map(cam, ring_color=GREY, w=12):
    a = blank()
    for n in WARDS:
        rings_on(a, cam, town("東京都", n), LAND, 1, EDGE, 3)
    if ring_color:
        line(a, xy(cam, data("yamanote")[0]), ring_color, w, halo=False)
    return a


def tokyo_question(u):
    cam = drift(TOKYO, u, 0.05)
    a = city_map(cam, None)
    m = xy(cam, data("marunouchi")[0])
    line(a, [m[0], m[-1]], MINT, 16, 1, DASH)
    line(a, m, CORAL, 24, 0.2 + 0.8 * seg(u, 0, 0.8))
    dot(a, *m[0], 26, WHITE)
    dot(a, *m[-1], 26, WHITE)
    put(a, 560, 130, "何線？", 220, WHITE)
    pulse(a, m[0], u, WHITE, 50)
    pulse(a, m[-1], u, WHITE, 50)
    return a


def ends(a, m):
    pin(a, m[0], "池袋", -40, 0, 104, WHITE, 1, 26)
    pin(a, m[-1], "新宿", 0, 100, 120, WHITE, 1, 26)


def marunouchi(j, u):
    p, st = data("marunouchi")
    if j == 2:
        return lengths("marunouchi", u, 16.7, 4.3, ("4.3km", "16.7km"))
    if j == 3:
        a = blank()
        box(a, 50, 330, 930, 850, LAND)
        box(a, 80, 370, 900, 800, mix(LAND, WHITE, 0.12))
        for x in (190, 330, 650, 790):
            dot(a, x, 880, 42, GREY, 6)
        line(a, [(0, 928), (1080, 928)], GREY, 12, halo=False)
        n = 12 + round(24 * seg(u, 0.1, 0.5))
        for i in range(n):
            row, c = divmod(i, 12)
            s = 6 * math.sin(u * 30 + i * 1.7)
            person(a, 125 + 66 * c + 22 * (row % 2) + s, 545 + 122 * row, 0.86, (MINT, CORAL, CORAL)[row])
        put(a, 490, 165, f"定員の{1 + round(2 * seg(u, 0.1, 0.5))}倍", 200, CORAL)
        note(a, "池袋〜大塚の混雑を表す模式図")
        return a
    if j == 5:
        ring_ = data("yamanote")[0]
        cam = drift(fit(*ring_.min(0), *ring_.max(0), (120, 250, 860, 1000)), u, 0.04)
        a = city_map(cam, MINT, 26)
        m = xy(cam, ring_)
        c, r0 = (m.min(0) + m.max(0)) / 2, np.ptp(m[:, 1]) / 2
        t = np.linspace(0, 2 * math.pi, 120)
        line(a, np.stack([c[0] + r0 * np.cos(t), c[1] + r0 * np.sin(t)], 1), WHITE, 9, 1, DASH, False)
        run(a, m, u, WHITE)
        put(a, 490, 130, "なぜ縦長？", 180, WHITE)
        return a
    cam = drift(TOKYO, u, 0.04)
    a = city_map(cam)
    m = xy(cam, p)
    if j == 0:
        line(a, [m[0], m[-1]], MINT, 16, 1, DASH)
        line(a, m, CORAL, 24, seg(u, 0, 0.6) * 0.75 + 0.25)
        put(a, 600, 110, "3.9倍？", 200, CORAL)
        if u > 0.6:
            run(a, m, (u - 0.6) / 0.4, WHITE)
        ends(a, m)
    elif j == 1:
        k = int(np.argmin(np.hypot(*(p - st["東京"]).T)))
        line(a, m, CORAL, 24)
        c = m[k]
        q = seg(u, 0.05, 0.2)
        dot(a, *c, 26 + 40 * q, WHITE)
        put(a, c[0] - 70, c[1] - 100, "都心", 130, WHITE, q, "r")
        for d in (m[: k + 1], m[k:][::-1]):
            for i in range(5):
                f = (u * 1.3 + i / 5) % 1
                dot(a, *cut(d, 0, max(f, 0.001))[-1], 16, WHITE)
        ends(a, m)
    else:
        i = int(np.argmin(np.hypot(*(p - st["新大塚"]).T)))
        o = xy(cam, (139.7289, 35.7315))
        old = np.vstack([m[i:][::-1], [o]])
        line(a, m[: i + 1], CORAL, 14, 1, DASH, False)
        line(a, old, MINT, 26, seg(u, 0.05, 0.6))
        pin(a, m[-1], "新宿", 0, 100, 120, WHITE, 1, 26)
        pin(a, m[0], "池袋", -40, 0, 96, GREY, 1, 20)
        put(a, 500, 590, "1925年の計画", 84, MINT, seg(u, 0.1, 0.25))
        q = seg(u, 0.5, 0.62)
        pin(a, o, "大塚", 40, -70, 140, WHITE, q, 28)
        if u > 0.6:
            pulse(a, o, u, WHITE, 54)
            run(a, old, (u - 0.6) / 0.4, WHITE)
        note(a, "計画の線は模式図", 60, 1036)
    return a
