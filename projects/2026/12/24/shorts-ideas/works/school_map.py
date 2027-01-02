"""「習った日本地図」のショート: 学校で習った数や順位が、いまは違う回。台本と根拠は projects/_ideas/school-map/。"""

from kit import *
import coastline_walk as isles
import vanished_lakes as lakes_
from coastline_walk import C_SHIMA, S_SHIMA
from vanished_lakes import C_LAKE, S_LAKE

C_CODH = "市町村の形：歴史的行政区域データセットβ版（CODH）"
C_SHORT = "市町村の形：CODH"
C_COUNT = "総務省「市町村数の変遷」"
S_COUNT = """総務省「市町村数の変遷と明治・昭和の大合併の特徴」 https://www.soumu.go.jp/gapei/gapei2.html
総務省「市町村合併」（いまの数） https://www.soumu.go.jp/kouiki/kouiki.html
市町村の形　『歴史的行政区域データセットβ版』（CODH作成、CC BY 4.0、doi:10.20676/00000447）と、国土数値情報（行政区域、国土交通省）を加工 https://geoshape.ex.nii.ac.jp/city/"""
STEPS = [(1975, 3257), (1985, 3253), (1995, 3234), (1999, 3232), (2006, 1821), (2010, 1727), (2014, 1718), (2026, 1718)]
TONES = [mix(GREEN, BG, 0.25), GREEN, mix(GREEN, WHITE, 0.22), WATER, mix(WATER, WHITE, 0.2), mix(WATER, BG, 0.25), BROWN, mix(BROWN, BG, 0.3)]

WORKS = {
    "how-many-towns": dict(
        title="昭和50年の日本に3257あった市町村は、いまいくつ？",
        sub="日本の市町村 ｜ 昭和50年といま",
        head="いまはいくつ？",
        lines=[
            ("昭和50年の日本に3257あった市町村は、いまいくつ？", "昭和50年は3257|いまはいくつ？", f"{C_COUNT} ／ {C_SHORT}"),
            ("答えは1718。ほぼ半分です。", "答えは1718|ほぼ半分", f"総務省「市町村合併」 ／ {C_SHORT}"),
            ("大きく減ったのは、1999年からのおよそ10年間です。", "1999年から|10年で大きく減った", C_COUNT),
            ("いちばん減ったのは新潟県。112が、30になりました。", "いちばん減った|新潟県", C_CODH),
            ("大阪府は、44が43。1つしか減っていません。", "大阪府は|1つ減っただけ", C_CODH),
            ("あなたが習った町の名前は、いまの地図にありますか？", "習った町の名前|いまの地図にある？", C_CODH),
        ],
        basis=["findings.md 1 (1975年4月 3,257)", "findings.md 1 (1,718、52.7%)", "findings.md 1 (1999年3月 3,232 → 2010年3月 1,727)",
               "findings.md 2 (1975年10月 112 → 30、減った数で1位)", "findings.md 2 (44 → 43、減った数で最少)", "次の問い"],
        note="数は市町村だけで、東京の23区と北方領土の6村を入れない。合併の良し悪しは言わない。公開の前に、総務省の「本日の市町村数」が1,718のままかを見る。",
        description=f"""昭和50年（1975年）4月に3,257あった市町村は、いま1,718です。大きく減ったのは、1999年3月の3,232から2010年3月の1,727までの間で、「平成の大合併」と呼ばれています。

数は市町村だけで、東京の23区と、北方領土の6村は入れていません。新潟県と大阪府の数は、1975年10月と2023年1月の市町村の形から数えました。最後の地図の赤は、市・町・村の字を除いた名前が、同じ都道府県の市町村の名前に残っていない所です。町の名前として残っている所もあります。

出典・素材
{S_COUNT}""",
    ),
    "lake-number-two": dict(
        title="昭和30年に日本で2番目だった湖は、なぜほとんど消えた？",
        sub="日本で2番目に大きい湖 ｜ 昭和30年",
        head="琵琶湖の次は？",
        lines=[
            ("昭和30年に日本で2番目だった湖は、なぜほとんど消えた？", "昔の2番目の湖|なぜ消えた？", C_PREF),
            ("秋田県の八郎潟です。水を抜いて、田んぼにしました。", "秋田県の八郎潟|田んぼになった", lakes_.C_MAP),
            ("昔の広さは221平方キロ。霞ヶ浦より広い湖でした。", "昔の広さは|霞ヶ浦より広い", C_LAKE),
            ("いちばん深い所でも、4.7メートルの浅い湖でした。", "いちばん深くても|4.7メートル", "大潟村百科事典 ／ 模式図"),
            ("湖として残ったのは、昔の、およそ8分の1です。", "残った湖は|昔の8分の1", C_LAKE),
            ("いまの2番目は霞ヶ浦。あなたは、どちらで習いましたか？", "いまは霞ヶ浦|どちらで習った？", f"{C_LAKE}"),
        ],
        basis=["見た人への問い", "findings.md 3 (国の干拓、1957年に着工、1966年に全面が陸)", "findings.md 3 (220.76 と 186.49)", "findings.md 3 (4.7 m)", "findings.md 3 (27.75 ÷ 220.76 = 0.126)", "findings.md 3 (いまの2位は霞ヶ浦)"],
        note="vanished-lakes/second-largest-lake と同じ話なので、どちらか1本だけ出す。教科書に何と書いてあったかは確かめていないので、言わない。",
        description=lakes_.WORKS["second-largest-lake"]["description"],
    ),
    "islands-6852": dict(
        title="6852と習った日本の島の数は、なぜ2倍に増えた？",
        sub="日本の島の数 ｜ 1987年と2023年",
        head="島の数は6852？",
        lines=[
            ("6852と習った日本の島の数は、なぜ2倍に増えた？", "島の数は6852|なぜ2倍に？", f"県の形：国勢調査の境界データ ／ {C_SHIMA}"),
            ("地図が細かくなり、小さな島まで数えられたからです。", "地図が細かくなり|小さな島も数えた", C_SHIMA),
            ("2023年の発表では、1万4125になりました。", "2023年の数は|1万4125", C_SHIMA),
            ("数えたのは、まわりの長さが100メートル以上の島です。", "数えたのは|まわり100m以上", C_SHIMA),
            ("あなたは、日本の島をいくつと習いましたか？", "あなたは|いくつと習った？", "模式図"),
        ],
        basis=["findings.md 4 (1987年、海上保安庁、6,852)", "findings.md 4 (測量技術の進歩による地図表現の詳細化)", "findings.md 4 (14,125、2023年2月28日)", "findings.md 4 (周囲0.1km以上)", "見た人への問い"],
        note="coastline-walk/island-count と同じ話なので、どちらか1本だけ出す。6852は1987年の発表なので、それより前に習った人には合わない。",
        description=isles.WORKS["island-count"]["description"],
    ),
}


# ---- 市町村の地図
@lru_cache(None)
def towns(year, rough):
    """[(県, 名前, 色の番号, いま名前が残っているか, 輪の列)]。rough は全国を描くときの粗い形。"""
    d = json.loads((HERE / "out/data/school-map-shapes.json").read_text())
    now = {(p, n[:-1]) for p, n, _, _ in d["2023"]}
    out = []
    for i, (p, n, north, rings) in enumerate(d[year]):
        got = []
        for g in rings:
            g = np.array(g)
            if rough:
                if np.ptp(g, 0).max() < 0.02:
                    continue
                g = cv2.approxPolyDP(np.float32(g - g[0]), 0.004, True)[:, 0] + g[0]
            if len(g) > 2:
                got.append(g)
        if got:
            tone = (sum(map(ord, p + n)) * 7 + i) % len(TONES)
            out.append((p, n, tone, (p, n[:-1]) in now or n[-1] == "区", got))
    return out


def mosaic(a, cam, year, q=1.0, only=None, color=None, w=1):
    """市町村を 1 つずつ違う色で塗る。q は北東から現れた割合。"""
    if q <= 0:
        return
    for p, n, tone, stays, gs in towns(year, cam[2] < 220):
        if only and p != only:
            continue
        x, y = gs[0][0]
        if q < 1 and ((146 - x) / 24 * 0.5 + (46 - y) / 22 * 0.5) > q:
            continue
        rings_on(a, cam, gs, color(stays, tone) if color else TONES[tone], 1, BG if only else None, w)


def swap(u, cam, t, only=None, w=1):
    """1975 年の地図から、2023 年の地図へ溶けて変わる。"""
    a, b = land(cam), land(cam)
    mosaic(a, cam, "1975", 1, only, None, w)
    if t <= 0:
        return a
    mosaic(b, cam, "2023", 1, only, None, w)
    return cv2.addWeighted(b, t, a, 1 - t, 0)


def how_many_towns(j, u):
    cam = drift(JAPAN, u, 0.05)
    if j == 0:
        a = land(cam)
        mosaic(a, cam, "1975", 0.55 + 0.75 * seg(u, 0, 0.55))
        put(a, 60, 110, "昭和50年", 130, WHITE, 1, "l")
        put(a, 60, 280, "3257", 220, MINT, 1, "l")
        ask(a, 800, 800, 330, WHITE, seg(u, 0.5, 0.62), u)
        return a
    if j == 1:
        a = swap(u, cam, seg(u, 0.1, 0.6))
        put(a, 60, 110, "いま", 130, WHITE, 1, "l")
        k = seg(u, 0.02, 0.45)
        put(a, 60, 280, round(3257 + (1718 - 3257) * k), 220, CORAL, 1, "l")
        put(a, 690, 900, "ほぼ半分", 120, WHITE, seg(u, 0.5, 0.65))
        return a
    if j == 2:
        a = blank()
        px = lambda y: 90 + (y - 1975) / 51 * 820
        py = lambda n: 900 - n / 3500 * 600
        line(a, [(80, 900), (930, 900)], GREY, 6, halo=False)
        box(a, px(1999), 290, px(2010), 900, mix(BG, CORAL, 0.3))
        p = np.array([(px(y), py(n)) for y, n in STEPS])
        f = seg(u, 0, 0.6)
        line(a, cut(p, 0, max(f, 0.02)), MINT, 18)
        dot(a, *cut(p, 0, max(f, 0.02))[-1], 24 + 4 * math.sin(u * 24), WHITE)
        put(a, 60, 110, "市町村の数", 120, WHITE, 1, "l")
        put(a, 90, 435, "3257", 120, MINT, 1, "l")
        put(a, 925, 500, "1718", 120, CORAL, seg(u, 0.55, 0.68), "r")
        put(a, px(1975) - 20, 965, "1975", 84, GREY, 1, "l")
        put(a, px(2004.5), 965, "1999〜2010", 84, CORAL)
        return a
    if j in (3, 4):
        name, view, n0, n1 = (("新潟県", (137.6, 36.7, 139.95, 38.6), 112, 30), ("大阪府", (135.05, 34.25, 135.78, 35.08), 44, 43))[j - 3]
        cam = drift(fit(*view, ((230, 330, 950, 1040) if j == 3 else (120, 330, 950, 1040))), u, 0.04)
        t = seg(u, 0.3, 0.65)
        a = swap(u, cam, t, name, 3)
        put(a, 60, 110, name, 140, WHITE, 1, "l")
        put(a, 60, 290, n0, 190, MINT, 1, "l")
        q = seg(u, 0.45, 0.6)
        if q > 0:
            arrow(a, (430, 290), (540, 290), WHITE, 18, q)
            put(a, 575, 290, n1, 190, CORAL, q, "l")
        return a
    a = land(cam)
    k = seg(u, 0.05, 0.6)
    mosaic(a, cam, "1975", 1, None, lambda stays, t: TONES[t % 3] if stays else mix(TONES[t % 3], CORAL, k))
    put(a, 60, 110, "習った町の名前", 110, WHITE, 1, "l")
    put(a, 60, 270, "いまある？", 150, CORAL, seg(u, 0.1, 0.22), "l")
    put(a, 950, 830, "赤は", 92, CORAL, seg(u, 0.4, 0.52), "r")
    put(a, 950, 950, "消えた名前", 92, CORAL, seg(u, 0.4, 0.52), "r")
    return a


def lake_number_two(j, u):
    if j == 0:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        biwa, old = np.array([136.1, 35.33]), np.array([140.0, 39.95])
        pulse(a, xy(cam, old), u, CORAL, 62)
        for at, c in ((biwa, ICE), (old, CORAL)):
            dot(a, *xy(cam, at), 26, c)
        pin(a, xy(cam, biwa), "1位 琵琶湖", -40, 190, 92, ICE)
        put(a, 60, 110, "昭和30年", 130, WHITE, 1, "l")
        put(a, 60, 260, "2位の湖は", 120, CORAL, 1, "l")
        ask(a, 330, 470, 280, CORAL, 1, u)
        return a
    if j < 5:
        return lakes_.second_largest_lake(j, u)
    a = blank()
    for x, n, c, now, word in ((270, "八郎潟", CORAL, None, "昔の2位"), (735, "霞ヶ浦", ICE, "霞ヶ浦（西浦）", "いまの2位")):
        on = (u * 3) % 1 < 0.5 if now is None else (u * 3) % 1 >= 0.5
        for g in lakes_.km(n, x, 540, 13.5, now or False):
            poly(a, g, c)
        if on:
            ring(a, x, 540, 228, WHITE, 8)
        put(a, x, 830, n, 124, c)
        put(a, x, 950, word, 88, WHITE)
    put(a, 490, 150, "どちらで習った？", 112, WHITE)
    return a


def islands_6852(j, u):
    if j == 0:
        cam = drift(fit(128.4, 32.5, 130.3, 34.0, (40, 200, 950, 1040)), u, 0.06)
        a = land(cam, {"長崎県": GREEN})
        put(a, 60, 120, "島の数", 130, WHITE, 1, "l")
        put(a, 60, 290, "6852", 230, MINT, 1, "l")
        put(a, 60, 920, "2倍に？", 170, CORAL, seg(u, 0.4, 0.52), "l")
        return a
    if j in (1, 2, 3):
        return isles.island_count((1, 3, 4)[j - 1], u)
    a = blank()
    waves(a, 760, u)
    for i, (x, n, c) in enumerate(((255, "6852", MINT), (715, "1万4125", CORAL))):
        y = 800 + 8 * math.sin(u * 14 + i * 2)
        poly(a, [(x - 190, y), (x + 190, y), (x + 120, y - 110), (x + 20, y - 190), (x - 80, y - 120)], GREEN)
        put(a, x, 500, n, 128, c)
    put(a, 490, 150, "いくつと習った？", 112, WHITE)
    ask(a, 490, 940, 190, WHITE, 1, u)
    return a
