"""八代海ぞいをやめた九州新幹線と、岡山の 1 本に集まる四国の鉄道。根拠は projects/_ideas/geoai-routes/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from line_shapes import C_MAP, C_RAIL, S_RAIL, coach
from why_shapes import top

C_OSHIMA = "大島洋志『地質と調査』143号（2015年）"
C_HABA = "羽場良和 JREA（1982年）"

WORKS = {
    "yatsushiro": dict(
        title="九州新幹線は、なぜ海ぞいをやめて、山の中を通る？",
        sub="熊本県 ｜ 九州新幹線 新八代から新水俣",
        head="なぜ山の中を通る？",
        lines=[
            ("九州新幹線は、なぜ、海ぞいをやめて、山の中を通る？", "九州新幹線|なぜ海ぞいをやめた？", C_MAP),
            ("海ぞいの温泉を守り、弱い岩の場所を、短く抜けるためです。", "海ぞいの温泉を守る|弱い岩は短く抜ける", f"{C_OSHIMA} ／ {C_GSI}"),
            ("熊本県の、しんやつしろと、新水俣の間は、はじめ、八代海にそった案でした。", "はじめの案は|八代海の海ぞい", f"{C_OSHIMA} ／ 白い線は在来線の形"),
            ("でも、海ぞいには、日奈久温泉があります。工事の影響を、避けることにしました。", "海ぞいに日奈久温泉|工事の影響を避ける", f"{C_OSHIMA} ／ {C_GSI}"),
            ("山の中にも、弱い岩や、水をためた、石灰岩の洞くつがあります。", "山の中にも|弱い岩と水の洞くつ", f"{C_OSHIMA} ／ 模式図"),
            ("そこで、弱い岩は、まっすぐ横切って短く。良い岩の中を、長く走らせました。", "弱い岩は短く横切る|良い岩の中を長く", f"{C_OSHIMA} ／ 模式図"),
            ("できた線路は、約43キロ。およそ8割が、トンネルです。", "線路は約43km|約8割がトンネル", f"{C_RAIL} ／ トンネル：{OSM}"),
            ("あなたの町の線路は、海ぞいと、山の中の、どちらを通りますか？", "地元の線路は|海ぞい？ 山の中？", "模式図"),
        ],
        basis=["1. 八代", "1. 八代 (大島「①日奈久温泉への影響を避ける」「不良地質区間はなるべく短くする」)", "1. 八代 (大島「新幹線路線は当初八代海沿いの路線が考えられていた」)",
               "1. 八代 (大島「日奈久温泉への影響を避ける」)", "1. 八代 (大島「蛇紋岩等の不良地山」「石灰岩の洞穴水に遭遇することは極力避ける」)",
               "1. 八代 (大島「走向に直交させ，良好な地質の部分で走向に平行させる」)", "1. 八代 (線路 42.8 km、トンネル 82%)", "見た人への問い"],
        note="理由の出典は、路線選びを主導した本人の記事 1 つ。海ぞいの案の線は、在来線の形を借りた模式図。約 43 km は線の形から測った値で、営業キロではない。",
        description=f"""九州新幹線は、熊本県の新八代駅と新水俣駅の間で、海から離れた山の中を通ります。

はじめは、八代海にそった道すじが考えられていました。路線選びを主導した大島洋志さんは、海ぞいから球磨川までの広い範囲で考え直したと書いています。日奈久温泉への影響を避けること、弱い岩の場所を短く抜けること、石灰岩の洞くつの水を避けることなどに気を配って、いまの道すじが選ばれました。

約43kmは、国土数値情報の線路の形から計算した長さで、営業キロとは違います。トンネルの割合は、OpenStreetMapの印から計算しました。海ぞいの案の白い線は、在来線の形を借りた模式図です。

出典・素材
大島洋志「新幹線の地形・地質調査とそれをもとにした計画・設計・施工」『地質と調査』143号（2015年） https://zenchiren.or.jp/jgca/pdf/jgca143.pdf
{S_RAIL}
トンネルの位置　{S_OSM}
土地の高さ　{S_GSI}""",
    ),
    "okayama": dict(
        title="四国の鉄道は、なぜ岡山の1本の線路に集まる？",
        sub="岡山県と四国 ｜ 瀬戸大橋へ向かう線路",
        head="なぜ岡山の1本に？",
        lines=[
            ("四国の鉄道は、なぜ、岡山の、1本の線路に集まる？", "四国の鉄道は|なぜ岡山の1本に？", C_MAP),
            ("瀬戸大橋への線路を、岡山から新しく造らず、もとからある宇野線に、つないだからです。", "新しく造らず|宇野線につないだ", f"{C_HABA} ／ {C_RAIL}"),
            ("もしも、岡山駅のすぐ南が通れなくなると、508の駅が、本州の線路から離れます。", "岡山駅の南が止まると|508駅が離れる", f"{C_RAIL}から計算、路面電車も数える"),
            ("青函トンネルが通れない場合に、離れるのは、421駅。岡山のほうが、多いんです。", "青函トンネルなら|421駅", f"{C_RAIL}から計算、路面電車も数える"),
            ("岡山から橋まで、別の線路を造る案も、ありました。でも、お金が多くかかります。", "別の線路の案は|お金が多くかかる", f"{C_HABA} ／ 白い線は模式図"),
            ("そこで、宇野線の茶屋町駅から、瀬戸大橋へ、線路をのばしました。", "茶屋町駅から|瀬戸大橋へ", f"{C_HABA} ／ {C_RAIL}"),
            ("岡山駅のすぐ南には、線路が1本だけの所が、1キロ以上あります。", "駅のすぐ南に|1本だけの線路", f"線路の本数：{OSM}"),
            ("あなたの町へ入る線路は、何本ありますか？", "あなたの町へ入る|線路は何本？", "模式図"),
        ],
        basis=["2. 岡山", "2. 岡山 (羽場「茶屋町駅を瀬戸大橋線の起点とすることとし」)", "2. 岡山 (508 駅)", "2. 岡山 (421 駅)",
               "2. 岡山 (羽場「岡山起点とする全く独立したル－ト案」「工事費・用地費とも大きい」)", "2. 岡山 (羽場「宇野線茶屋町駅に接続する案」)",
               "2. 岡山 (1.36 km)", "見た人への問い"],
        note="「日本でいちばん」とは言わない (在来線だけで数えると関門が 1 位)。駅の数は、300 m までの乗り換えをつなぎ、同じ乗換駅をまとめ、路面電車の停留場を含む。線路の本数は 2026 年 8 月の OSM の形。",
        description=f"""四国と本州を結ぶ鉄道は、瀬戸大橋を渡る1つの道すじだけです。その線路は、岡山駅のすぐ南で、宇野線の1つの区間に集まります。

瀬戸大橋へ向かう線路には、岡山駅から独立した線路を造る案と、宇野線の茶屋町駅につなぐ案がありました。独立した線路は工事と土地の費用が大きく、宇野線の設備を強くすれば足りるとして、茶屋町駅につなぐ案になりました。

508駅と421駅は、その区間が通れないときに、本州の線路からつながらなくなる駅の数です。300mまでの歩きの乗り換えはつながるとし、同じ乗換駅は1つに数え、路面電車の停留場を含みます。停留場を除くと、417駅と372駅です。バスや船は考えていません。別の線路の案の白い線は模式図です。

出典・素材
羽場良和「本四備讃線について」JREA 1982年8月号（転載） https://ktymtskz.my.coocan.jp/project/honsi.htm
{S_RAIL}
線路の本数　{S_OSM}
土地の高さ　{S_GSI}""",
    ),
}

relief("gr-yatsushiro", 130.20, 32.12, 130.90, 32.62, high=1200)
relief("gr-hinagu2", 130.48, 32.36, 130.72, 32.57, high=700)
relief("gr-shikoku2", 131.6, 32.2, 135.4, 35.7, high=2000)
relief("gr-hokkaido", 138.6, 40.6, 146.6, 45.9, high=2000)
relief("gr-bisan2", 133.45, 34.18, 134.30, 34.90, high=900)
relief("gr-station", 133.88, 34.63, 133.95, 34.68, high=300)
HINAGU = (130.58161, 32.43577)  # 日奈久温泉駅 (国土数値情報)


@lru_cache(1)
def got():
    d = json.loads((HERE / "out/data/geoai-routes.json").read_text())
    for k in ("shin", "coast"):
        d[k] = np.array(d[k])
    return d


# ---- 九州新幹線
def spring(a, x, y, u, s=1.0, color=ICE):
    """温泉の印。湯船から湯気が 3 本のぼる。"""
    t = np.linspace(0, math.pi, 40)
    line(a, np.stack([x - 62 * s * np.cos(t), y + 46 * s * np.sin(t)], 1), color, round(13 * s))
    for i in (-1, 0, 1):
        v = np.linspace(0, 1, 24)
        line(a, np.stack([x + 30 * s * i + 8 * s * np.sin(v * 7 + u * 22 + i), y + 18 * s - 82 * s * v], 1), color, round(9 * s))


def south(u, j):
    """新八代から新水俣までの地図。"""
    d = got()
    cam = drift(fit(130.38, 32.195, 130.70, 32.53, (60, 250, 940, 1020)), u, 0.04)
    a = ground("gr-yatsushiro", cam)
    m, c, h = xy(cam, d["shin"]), xy(cam, d["coast"]), xy(cam, HINAGU)
    if j == 0:
        line(a, m, CORAL, 28)
        run(a, m, u, WHITE)
        ask(a, *xy(cam, (130.515, 32.42)), 260, WHITE, 1, u)
        top(a, "なぜ山の中へ？", 160)
    elif j == 1:
        line(a, c, WHITE, 16, 1, DASH, False)
        spring(a, h[0] - 95, h[1], u, 1.0)
        line(a, m, CORAL, 30, 0.05 + 0.95 * seg(u, 0.05, 0.6))
        if u > 0.6:
            run(a, m, (u - 0.6) / 0.4, WHITE)
        top(a, "温泉を守る", 175, ICE, seg(u, 0.1, 0.25))
    elif j == 2:
        line(a, c, WHITE, 26, 0.05 + 0.95 * seg(u, 0.3, 0.8), DASH, False)
        put(a, *xy(cam, (130.44, 32.42)), "八代海", 110, ICE)
        top(a, "はじめは海ぞい", 150)
        note(a, "白い線は模式図", 60, 640)
    else:  # 6: トンネル
        line(a, m, WHITE, 16)
        n = len(d["tunnels"])
        q = seg(u, 0.05, 0.5)
        for i, t in enumerate(sorted(d["tunnels"], key=lambda t: -t[0][1])):
            if q * n > i:
                line(a, xy(cam, np.array(t)), CORAL, 34)
        if u > 0.5:
            run(a, m, (u - 0.5) / 0.5, WHITE)
        put(a, 60, 470, "トンネル", 100, CORAL, 1, "l")
        put(a, 60, 600, "約8割", 150, CORAL, seg(u, 0.35, 0.5), "l")
        number(a, u, 43, "km", 108, 165, WHITE, pre="約", start=0.0, end=0.3)
    pin(a, m[0], "新八代", -40, 0, 92, WHITE, 1, 24)
    pin(a, m[-1], "新水俣", 45, 10, 92, WHITE, 1, 24)
    return a


def hinagu(u):
    d = got()
    cam = drift(fit(130.53, 32.405, 130.65, 32.505, (60, 250, 940, 1020)), u, 0.06)
    a = ground("gr-hinagu2", cam)
    line(a, xy(cam, d["coast"]), WHITE, 18, 1, DASH, False)
    line(a, xy(cam, d["shin"]), CORAL, 30, 0.03 + 0.97 * seg(u, 0.45, 0.95))
    h = xy(cam, HINAGU)
    pulse(a, h, u, ICE, 60)
    dot(a, *h, 22, WHITE)
    spring(a, h[0] - 150, h[1] - 20, u, 1.5)
    put(a, h[0] - 60, h[1] + 150, "日奈久温泉", 120, WHITE)
    top(a, "温泉を避ける", 165, CORAL, seg(u, 0.5, 0.62))
    return a


def cave(u):
    """山の断面。弱い岩と、水をためた洞くつ。"""
    a = blank()
    poly(a, [(0, 1080), (0, 620), (190, 420), (380, 330), (560, 260), (760, 350), (930, 460), (1080, 600), (1080, 1080)], mix(GREEN, BG, 0.3))
    k = seg(u, 0.05, 0.3)
    poly(a, [(180, 1080), (300, 380), (420, 320), (330, 1080)], BROWN, k)
    for i in range(int(16 * k)):  # ひび
        x, y = 285 + 13 * (i % 5) + 3 * i, 470 + 36 * i
        if y < 1050:
            line(a, [(x, y), (x + 34, y + 20), (x + 20, y + 44)], BG, 6, halo=False)
    q = seg(u, 0.4, 0.65)
    if q > 0:
        t = np.linspace(0, 2 * math.pi, 80)
        rr = 1 + 0.13 * np.sin(t * 5) + 0.06 * np.cos(t * 9)
        c = np.stack([715 + 185 * q * rr * np.cos(t), 700 + 150 * q * rr * np.sin(t)], 1)
        poly(a, c, BG)
        lv = 700 + 20 + 5 * math.sin(u * 30)
        w = c.copy()
        w[:, 1] = np.maximum(w[:, 1], lv)
        poly(a, w, ICE)
    put(a, 60, 120, "弱い岩", 110, BROWN, k, "l")
    put(a, 930, 120, "水の洞くつ", 98, ICE, q, "r")
    p = np.array([(0, 760), (1080, 760)], float)
    line(a, p, CORAL, 24, 0.03 + 0.97 * seg(u, 0.05, 0.9), DASH, False)
    note(a, SKETCH, 60, 1046)
    return a


BAND = np.array([(330, 230), (520, 230), (880, 1080), (690, 1080)], float)  # 上から見た弱い岩の帯


def cross_short(u):
    """上から見た図。弱い岩の帯は直角に、良い岩の中は帯にそって。"""
    a = blank()
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
    poly(a, BAND, BROWN)
    d = np.array([360, 850]) / math.hypot(360, 850)  # 帯の向き
    n = np.array([d[1], -d[0]])  # 帯に直角
    mid = np.array([520, 455], float)
    s, e = mid - n * 170 + d * 0, mid + n * 170
    way = np.vstack([s - d * 300 + n * 0, s - d * 60, s, e, e + d * 70, e + d * 640])
    for _ in range(4):  # 角を丸める
        way = np.vstack([way[:1], np.stack([way[:-1] * 0.75 + way[1:] * 0.25, way[:-1] * 0.25 + way[1:] * 0.75], 1).reshape(-1, 2), way[-1:]])
    line(a, way, CORAL, 34, 0.04 + 0.96 * seg(u, 0.05, 0.75))
    k = seg(u, 0.2, 0.35)
    if 0.25 < u < 0.6:
        ring(a, *mid, 130, WHITE, 10)
    put(a, 60, 640, "弱い岩は", 92, WHITE, k, "l")
    put(a, 60, 760, "短く", 150, WHITE, k, "l")
    if u > 0.75:
        run(a, way, (u - 0.75) / 0.25, WHITE)
    top(a, "良い岩を長く", 165, CORAL, seg(u, 0.5, 0.65))
    note(a, "上から見た模式図", 60, 1046)
    return a


def sea_or_hill(u):
    """見た人への問い。海ぞいの電車と、トンネルの電車。"""
    a = blank()
    box(a, 0, 230, 1080, 610, mix(WATER, BG, 0.45))
    waves(a, 470, u, WATER, 12, 610)
    box(a, 0, 560, 1080, 610, GREY)
    f = (u * 1.2) % 1
    coach(a, (120 + 800 * f, 565), (160 + 800 * f, 565), 1.25, CORAL)
    box(a, 0, 625, 1080, 1080, mix(GREEN, BG, 0.3))
    for x in (170, 560, 900):
        mountain(a, x, 1080, 620, 400, mix(GREEN, BG, 0.05))
    box(a, 0, 850, 1080, 1010, BG)
    box(a, 0, 1000, 1080, 1016, GREY)
    f = 1 - (u * 1.2 + 0.4) % 1
    coach(a, (120 + 800 * f, 1000), (160 + 800 * f, 1000), 1.25, MINT)
    put(a, 60, 310, "海ぞい？", 120, WHITE, 1, "l")
    put(a, 60, 745, "山の中？", 120, WHITE, seg(u, 0.25, 0.4), "l")
    top(a, "あなたの町は？", 145)
    return a


def yatsushiro(j, u):
    if j in (0, 1, 2, 6):
        return south(u, j)
    return {3: hinagu, 4: cave, 5: cross_short, 7: sea_or_hill}[j](u)


# ---- 岡山と四国
OKAYAMA, CHAYA, KOJIMA, UTAZU = (133.91703, 34.66552), (133.8256, 34.57578), (133.8079, 34.4638), (133.81426, 34.30712)


@lru_cache(4)
def way(name, lo, hi):
    """切れた先の線のうち、名前と km の範囲が合う物を 1 本につなぐ。"""
    got_ = [x for x in got()["okayama"]["lines"] if x["line"] == name and x["a"] >= lo and x["b"] <= hi]
    return np.vstack([np.array(x["path"]) for x in sorted(got_, key=lambda x: x["a"])])


def network(a, cam, side, reach, color, w=9):
    """切れた所から reach km までの線と駅を光らせる。残りは灰色。返すのは光った駅の数。"""
    d = got()[side]
    for x in d["lines"]:
        line(a, xy(cam, np.array(x["path"])), color if x["a"] <= reach else GREY, w + 3 if x["a"] <= reach else w, halo=False)
    n = 0
    for s in d["stations"]:
        if s["km"] <= reach:
            n += 1
            dot(a, *xy(cam, s["at"]), 8, color, 0)
    return n


def apart(u, side):
    """1 か所が通れないときに離れる駅を、近い順に数える。"""
    if side == "okayama":
        cam, name = drift(fit(132.35, 32.72, 134.80, 34.72, (50, 290, 950, 1040)), u, 0.02), "gr-shikoku2"
        at, word, total = OKAYAMA, "岡山", 508
    else:
        cam, name = drift(fit(139.3, 41.0, 145.7, 45.55, (50, 260, 950, 1040)), u, 0.02), "gr-hokkaido"
        at, word, total = (140.36, 41.35), "青函トンネル", 421
    a = ground(name, cam)
    far = got()[side]["stations"][-1]["km"]
    q = seg(u, 0.12, 0.55)
    n = network(a, cam, side, far * q * 1.001 if q else -1, CORAL if side == "okayama" else ICE)
    p = xy(cam, at)
    cross(a, *p, 42, WHITE, seg(u, 0, 0.1), 16)
    put(a, p[0] + (70 if side == "okayama" else 60), p[1] + (0 if side == "okayama" else 20), word, 88, WHITE, 1, "l")
    assert q < 1 or n == total, (side, n)
    put(a, 490, 125, f"{n}駅", 210, CORAL if side == "okayama" else ICE)
    return a


def strait(u, j):
    """岡山から瀬戸大橋までの地図。"""
    cam = drift(fit(133.62, 34.285, 134.08, 34.685, (50, 250, 950, 1030)), u, 0.04)
    a = ground("gr-bisan2", cam)
    uno, bridge = xy(cam, way("宇野線", 0, 15)), xy(cam, way("本四備讃線", 14.7, 44.2))
    o, c = xy(cam, OKAYAMA), xy(cam, CHAYA)
    if j == 1:
        line(a, uno, CORAL, 30)
        line(a, bridge, MINT, 30, 0.03 + 0.97 * seg(u, 0.35, 0.8))
        put(a, *((o + c) / 2 + (70, 30)), "宇野線", 105, CORAL, 1, "l")
        top(a, "宇野線につないだ", 140, WHITE, seg(u, 0.5, 0.62))
        if u > 0.8:
            run(a, np.vstack([uno, bridge]), (u - 0.8) / 0.2, WHITE)
    elif j == 4:
        line(a, uno, HIGH, 14)
        k = xy(cam, KOJIMA)
        t = np.linspace(0, 1, 50)[:, None]
        new = o * (1 - t) + k * t + np.array([[75, 0]]) * np.sin(np.pi * t)
        line(a, new, WHITE, 26, 0.03 + 0.97 * seg(u, 0.05, 0.45), DASH, False)
        cross(a, *new[25], 80, CORAL, seg(u, 0.62, 0.74))
        top(a, "別の線路の案", 160, WHITE)
        note(a, "白い線は模式図", 930, 1040, "r")
    else:
        line(a, uno, CORAL, 26)
        line(a, bridge, MINT, 34, 0.03 + 0.97 * seg(u, 0.1, 0.7))
        pulse(a, c, u, WHITE, 52)
        put(a, *(xy(cam, (133.80, 34.385)) + (50, 0)), "瀬戸大橋", 105, MINT, seg(u, 0.45, 0.6), "l")
        if u > 0.7:
            run(a, bridge, (u - 0.7) / 0.3, WHITE)
        top(a, "茶屋町から橋へ", 150, WHITE)
    pin(a, o, "岡山", 45, 0, 100, WHITE, 1, 26)
    if j != 4:
        put(a, *xy(cam, (133.97, 34.305)), "四国", 110, WHITE)
        pin(a, c, "茶屋町", -45, 0, 100, WHITE, 1, 26)
    return a


def single(u):
    """岡山駅のすぐ南。線路が 1 本の所と、2 本の所。"""
    t = np.array(got()["tracks"])
    cam = drift(fit(133.893, 34.6445, 133.9235, 34.6675, (60, 270, 940, 1020)), u, 0.05)
    a = ground("gr-station", cam)
    m = xy(cam, np.vstack([[OKAYAMA], t[:, :2]]))
    i = int(np.flatnonzero(t[:, 2] == 1)[-1]) + 1
    for s in (-13, 13):  # 2 本の所
        line(a, m[i:] + (s, 0), GREY, 12)
    line(a, m[: i + 1], CORAL, 30, 0.04 + 0.96 * seg(u, 0.1, 0.5))
    if u > 0.5:
        run(a, m[: i + 1], (u - 0.5) / 0.5, WHITE)
    pin(a, m[0], "岡山駅", -45, 0, 105, WHITE, 1, 30)
    pin(a, m[-1], "大元駅", -45, 0, 95, WHITE, 1, 26)
    top(a, "線路は1本", 185, CORAL, seg(u, 0.25, 0.4))
    put(a, 60, 640, "1km以上", 108, CORAL, seg(u, 0.45, 0.58), "l")
    return a


def how_many(u):
    """見た人への問い。町へ入る線路が 1 本、2 本、3 本と増える。"""
    a = blank()
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.4))
    c = np.array([490, 680], float)
    k = min(int(u * 3), 2)
    for i, e in enumerate(((-20, 900), (1100, 860), (560, 245))[: k + 1]):
        p = np.array([e, c], float)
        line(a, p, CORAL if i == 0 else WHITE, 26, 0.05 + 0.95 * seg(u * 3 - i, 0.05, 0.6))
        run(a, p, (u * 3 + i * 0.3) % 1, WHITE)
    for x, y in ((-150, 40), (-50, -40), (60, 50), (150, -20), (0, 130)):
        house(a, c[0] + x, c[1] + y, 0.95)
    top(a, "線路は何本？", 170)
    note(a, SKETCH, 60, 1046)
    return a


def okayama(j, u):
    if j == 0:
        cam = drift(fit(132.35, 32.72, 134.80, 34.72, (50, 260, 950, 1040)), u, 0.03)
        a = ground("gr-shikoku2", cam)
        far = got()["okayama"]["stations"][-1]["km"]
        for x in got()["okayama"]["lines"]:  # 遠い所から岡山へ、光が集まる
            near = abs(x["a"] / far - (1 - (u * 1.3) % 1)) < 0.12
            line(a, xy(cam, np.array(x["path"])), WHITE if near else CORAL, 14 if near else 10, halo=False)
        p = xy(cam, OKAYAMA)
        pulse(a, p, u, WHITE, 52)
        pin(a, p, "岡山", 65, 0, 110, WHITE, 1, 24)
        top(a, "なぜ1本に？", 175)
        return a
    if j in (1, 4, 5):
        return strait(u, j)
    if j in (2, 3):
        return apart(u, "okayama" if j == 2 else "seikan")
    return single(u) if j == 6 else how_many(u)
