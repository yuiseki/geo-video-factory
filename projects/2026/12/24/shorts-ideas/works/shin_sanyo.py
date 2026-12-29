"""「山陽新幹線は、なぜその道すじになった？」の 3 本 (広島の手前、関門、筑豊)。根拠は projects/_ideas/shin-sanyo/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from line_shapes import C_MAP, C_RAIL, S_RAIL, coach
from why_shapes import rail, stations, top

C_OYO = "「応用地質」（1971年）"
C_ZEN = "全地連の機関誌（2015年）"  # 全国地質調査業協会連合会
C_DOBOKU = "「土木学会誌」（1974年）"
S_OYO = "日本応用地質学会「応用地質」12巻1号「山陽新幹線、岡山博多間の路線地質概要」（1971年） https://www.jstage.jst.go.jp/article/jjseg1960/12/1/12_1_51/_pdf/-char/ja"
S_ZEN = "全国地質調査業協会連合会の機関誌 通巻143号（2015年） https://zenchiren.or.jp/jgca_geo-se/pdf/jgca143.pdf"
S_DOBOKU = "土木学会「土木学会誌」1974年12月号「新関門トンネル工事の概要」 http://library.jsce.or.jp/jsce/open/00034/59-13/59-13-16888.pdf"

WORKS = {
    "hiroshima": dict(
        title="山陽新幹線は、広島の手前で、なぜ南へ大きく回る？",
        sub="広島県 ｜ 山陽新幹線 三原〜広島",
        head="なぜ南へ回る？",
        lines=[
            ("山陽新幹線は、広島の手前で、なぜ、南へ大きく回る？", "広島の手前で|なぜ南へ回る？", C_MAP),
            ("国鉄の記録によると、長いトンネルを、途中からも掘れる場所に、通すためです。", "長いトンネルを|途中からも掘るため", f"{C_OYO} ／ 模式図"),
            ("三原と広島を、まっすぐ結んだ線より、最大で約6キロ、南を通ります。", "まっすぐ結ぶ線より|最大で約6km南", f"{C_RAIL}から計算 ／ {C_GSI}"),
            ("広島へ下る安芸トンネルは、およそ13キロ。斜めの穴を3本足し、5つに分けて掘りました。", "安芸トンネル約13km|5つに分けて掘った", f"{C_OYO} ／ {C_ZEN} ／ 模式図"),
            ("地下水や、鉱山の権利への影響を、避けられることも、理由でした。", "地下水と鉱山の権利|影響を避けられる", f"{C_OYO} ／ 模式図"),
            ("あなたなら、近い道と、早く完成する道の、どちらを選びますか？", "近い道？|早く完成する道？", "模式図"),
        ],
        basis=["1. hiroshima", "1. hiroshima (応用地質「工期上必要となる斜坑が好都合であることから現ルートに決定された」、機関誌「工期短縮のための作業坑の設置が可能で」)",
               "1. hiroshima (線の形から、直線からの離れは最大 6.3 km)", "1. hiroshima (応用地質「13,040mの長大トンネル」、機関誌「３つの斜坑を擁する５工区に分割施工」)",
               "1. hiroshima (応用地質「被圧帯水層鉱区権への影響を避けられること」)", "見た人への問い"],
        note="理由の資料は 2 つとも国鉄の技術者か元国鉄の人が書いた物で、共通の筆者がいる。在来線の急な坂を避けるためだけ、とは言わない。南へ回った理由が書いてあるのは、西条盆地から広島までの区間。",
        description=f"""山陽新幹線は、三原駅から東広島駅を通って広島駅へ向かう途中で、南へ大きく回ります。

国鉄の技術者の記録によると、西条盆地から広島までの間は、いくつもの道すじを比べて決められました。選ばれたのは、最短より長くても、工事を早めるための斜めの作業用トンネル（斜坑）を置きやすい、盆地の南側を回る道でした。地下水の層や、鉱山の権利への影響を避けられることも、理由に挙げられています。およそ13kmの安芸トンネルは、3つの斜坑を使い、5つの区間に分けて掘られました。

約6kmは、国土数値情報の線路の形から測った値です。三原駅と広島駅を結ぶ直線からの離れで、いちばん大きい所を示しています。営業キロとは違います。直線は比べるための線で、計画された道すじではありません。トンネルと地下水の図は模式図です。

出典・素材
{S_OYO}
{S_ZEN}
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "kanmon": dict(
        title="山陽新幹線の海底トンネルは、なぜ在来線のトンネルと別の場所を通る？",
        sub="山口県と福岡県 ｜ 関門海峡",
        head="なぜ別の場所？",
        lines=[
            ("山陽新幹線の海底トンネルは、なぜ、在来線のトンネルと、別の場所を通る？", "新幹線と在来線|なぜ別の場所？", C_MAP),
            ("国鉄の記録によると、海峡の地質が、別の場所のほうが、良かったことが、大きな理由です。", "海峡の地質が|別の場所は良かった", f"{C_OYO} ／ 模式図"),
            ("在来線は大瀬戸を、新幹線は、その北東の、はやともの瀬戸を通ります。", "在来線は大瀬戸|新幹線は早鞆瀬戸", f"{C_ZEN} ／ {C_MAP}"),
            ("海底の区間を短くすることや、市街地を避けることも、条件でした。", "海底は短く|市街地は避ける", f"{C_DOBOKU} ／ 模式図"),
            ("トンネルの長さは、在来線が約3.6キロ、新幹線は、約18.7キロです。", "在来線 約3.6km|新幹線 約18.7km", f"{C_OYO} ／ {C_DOBOKU}"),
            ("あなたは、海や川の下を通るトンネルを、通ったことがありますか？", "海や川の下を|通ったことはある？", "模式図"),
        ],
        basis=["2. kanmon", "2. kanmon (応用地質「海峡部の地質条件が,現在線付近より国道沿いルートの方が良好であることが大きな要因となっている」)",
               "2. kanmon (機関誌「関門海峡の直下大瀬戸に山陽線関門トンネル」「その北東の早鞆瀬戸」)", "2. kanmon (土木学会誌「海底部横断延長を可能な限り短くする」「既成市街地域を極力避ける」)",
               "2. kanmon (応用地質「約3.6kmの関門トンネル」、土木学会誌「その延長18.713 km」)", "見た人への問い"],
        note="地質だけが理由とは言わない。在来線のトンネルとの干渉を避けたという説は、筆者の想像と断ってあるので使わない。3 つの資料は、どれも国鉄か元国鉄の人が書いた物。",
        description=f"""関門海峡の下には、在来線の関門トンネルと、山陽新幹線の新関門トンネルが、別の場所を通っています。

国鉄の技術者の記録によると、海峡の地質は、在来線の付近より、北東の早鞆瀬戸を通る国道トンネル沿いのほうが良好でした。これが、新幹線が東側を通る大きな理由です。海底の区間をできるだけ短くすること、市街地をできるだけ避けること、両端で在来線とつながる駅を置くこと、新幹線の基準を満たすことなども、道すじを選ぶときの条件でした。

在来線の関門トンネルは約3.6km、新関門トンネルは完成時の記録で18.713kmです。

地図の線路は、国土数値情報の線から描いた概算です。地質、海底、市街地の図は模式図で、実際の位置や深さを表していません。

出典・素材
{S_OYO}
{S_DOBOKU}
{S_ZEN}
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "chikuho": dict(
        title="山陽新幹線は、なぜ炭鉱の跡が残る筑豊を横切る？",
        sub="福岡県 ｜ 山陽新幹線 小倉〜博多",
        head="なぜ筑豊を横切る？",
        lines=[
            ("山陽新幹線は、なぜ、炭鉱の跡が残る、筑豊を横切る？", "炭鉱の跡が残る|筑豊をなぜ横切る？", C_MAP),
            ("国鉄の記録によると、こくらと博多を結ぶには、どこを通っても、避けられなかったからです。", "どこを通っても|避けられなかった", f"{C_OYO} ／ 模式図"),
            ("石炭を掘った跡は、地面が沈むおそれがあり、なるべく避ける方針でした。", "掘った跡は沈むので|避ける方針だった", f"{C_ZEN} ／ 模式図"),
            ("それでも避けられず、こくらと博多を、ほぼ直線に結ぶ道が、最適とされました。", "ほぼ直線に結ぶ道が|最適とされた", f"{C_OYO} ／ {C_MAP}"),
            ("避けられない所では、陥没のおそれがある浅い空洞を、徹底的に埋めました。", "浅い空洞は|徹底的に埋めた", f"{C_ZEN} ／ 模式図"),
            ("あなたの町の線路は、まっすぐですか？何かをよけて、曲がっていますか？", "あなたの町の線路は|まっすぐ？ 曲がる？", "模式図"),
        ],
        basis=["3. chikuho", "3. chikuho (応用地質「小倉と博多を結ぶ際は,どこを通しても避けられないのが実情であった」)", "3. chikuho (機関誌「沈下の危険性があった」「これらを極力避けることを前提とした」)",
               "3. chikuho (応用地質「小倉と博多をほぼ直線に結んだルートを最適とした」。線の形から、線路 56.2 km、直線 54.2 km)", "3. chikuho (機関誌「陥没の可能性のある浅所の古洞は徹底的に充填し」)", "見た人への問い"],
        note="炭田の範囲は資料に無いので、地図に塗らない。「まっすぐ」と言い切らず「ほぼ直線」と言う。危険が続いているような言い方はしない。直線の道が最適とされたと直接書いているのは、応用地質の 1 本だけ。",
        description=f"""山陽新幹線は、小倉駅と博多駅の間で、かつて石炭を掘った筑豊を横切ります。

石炭を掘った跡の空洞は、陥没したり、地面が沈んだりするおそれがあるため、国鉄は、できるだけ避けて道すじを選ぶ方針でした。しかし、国鉄の技術者の記録によると、小倉と博多を結ぶには、どこを通っても避けられず、検討の結果、ほぼ直線に結ぶ道が最適とされました。避けられなかった所では、陥没のおそれがある浅い空洞を、徹底的に埋めました。

小倉駅から博多駅まで、線路は約56km、2つの駅を結ぶ直線は約54kmです。どちらも国土数値情報の線の形から測った値で、営業キロとは違います。筑豊の文字の位置は目安です。空洞と道すじの図は模式図で、実際の位置を表していません。

出典・素材
{S_OYO}
{S_ZEN}
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
}

relief("ss-hiroshima", 132.20, 33.95, 133.35, 34.85, high=1000)
relief("ss-kanmon", 130.74, 33.77, 131.12, 34.11, high=600)
relief("ss-chikuho", 130.10, 33.36, 131.20, 34.14, high=1000)


def ahead(p, f):
    """線の上の割合 f の点と、少し先の点 (電車の向き)。"""
    f = min(max(f, 0.01), 0.98)
    return cut(p, 0, f)[-1], cut(p, 0, f + 0.012)[-1]


def smooth(p, n=160):
    """折れ線の角を丸める (模式図の線)。"""
    p = np.array(p, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    q = np.stack([np.interp(np.linspace(0, d[-1], n), d, p[:, i]) for i in (0, 1)], 1)
    for _ in range(140):
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return q


def bow(p):
    """両端を結ぶ直線からいちばん離れた点と、その点から直線へ下ろした足 (画面の座標)。"""
    d = (p[-1] - p[0]) / np.hypot(*(p[-1] - p[0]))
    foot = p[0] + ((p - p[0]) @ d)[:, None] * d
    i = int(np.argmax(np.hypot(*(p - foot).T)))
    return p[i], foot[i]


# ---- 広島の手前
def hiroshima_map(u, j):
    cam = drift(fit(132.474, 34.15, 133.081, 34.62, (90, 280, 900, 980)), u, 0.04)
    a = ground("ss-hiroshima", cam)
    m = xy(cam, rail("ss-hiroshima"))
    line(a, [m[0], m[-1]], WHITE, 12, 1, DASH, False)
    line(a, m, CORAL, 30)
    if j == 0:
        coach(a, *ahead(m, 0.04 + 0.92 * u), 0.75, WHITE)
        top(a, "なぜ南へ？", 180)
    else:
        far, foot = bow(m)
        arrow(a, foot, far, MINT, 16, seg(u, 0.1, 0.35))
        pulse(a, far, u, WHITE, 50)
        put(a, far[0] + 20, far[1] + 150, "約6km 南", 150, MINT, seg(u, 0.2, 0.35))
        run(a, m, u, WHITE)
        top(a, "最短より長い道", 160, CORAL, seg(u, 0.45, 0.6))
    pin(a, m[-1], "広島", 0, -110, 115, WHITE, 1, 28)
    pin(a, m[0], "三原", 0, -110, 115, WHITE, 1, 28)
    if j == 0:
        pin(a, xy(cam, stations("ss-hiroshima")["東広島"]), "東広島", 0, -105, 95, WHITE, 1, 24)
    note(a, "点線は2駅を結ぶ直線", 60, 1046)
    return a


def bore(a, y0, y1, faces, q, color, w=44):
    """x=60〜920 のトンネル。faces の割合の所から、両側へ q だけ掘り進む。"""
    at_ = lambda f: np.array([60 + 860 * f, y0 + (y1 - y0) * f])  # noqa: E731
    line(a, [at_(0), at_(1)], HIGH, w, halo=False)
    edges = [0, *((s + t) / 2 for s, t in zip(faces, faces[1:])), 1]
    for f, lo, hi in zip(faces, edges, edges[1:]):
        if q > 0.01:
            line(a, [at_(f - (f - lo) * q), at_(f + (hi - f) * q)], color, w - 14, halo=False)
    return at_


def hiroshima_faces(u):
    a = blank()
    for y, name, faces, c, slow in ((560, "両端から", (0, 1), GREY, 0.4), (970, "途中からも", (0, 0.25, 0.5, 0.75, 1), CORAL, 1.0)):
        poly(a, [(20, y + 50), (20, y - 60), (240, y - 170), (500, y - 210), (760, y - 180), (960, y - 60), (960, y + 50)], mix(GREEN, BG, 0.35))
        at_ = lambda f, y=y: (60 + 860 * f, y)  # noqa: E731
        if slow == 1.0:
            for f in (0.25, 0.5, 0.75):
                p = at_(f)
                line(a, [(p[0] + 110, y - 165), p], ICE, 20, seg(u, 0.05, 0.25), halo=False)
        bore(a, y, y, faces, seg(u, 0.2, 1.0) * slow, WHITE if slow < 1 else c)
        put(a, 60, y - 255, name, 92, WHITE if slow < 1 else c, 1, "l")
    top(a, "途中からも掘る", 160, CORAL, seg(u, 0.15, 0.3))
    note(a, SKETCH, 930, 1046, "r")
    return a


def hiroshima_section(u):
    """西の広島 (左、低い) から東の盆地 (右、高い) までの断面。トンネルは広島へ下る。"""
    a = blank()
    poly(a, [(0, 1080), (0, 860), (90, 830), (230, 560), (400, 470), (560, 540), (700, 450), (840, 560), (930, 650), (1080, 650), (1080, 1080)], mix(GREEN, BG, 0.4))
    at_ = lambda f: np.array([70 + 860 * f, 890 - 200 * f])  # noqa: E731
    ground_y = lambda x: float(np.interp(x, [0, 90, 230, 400, 560, 700, 840, 930, 1080], [860, 830, 560, 470, 540, 450, 560, 650, 650]))  # noqa: E731
    for i, f in enumerate((0.25, 0.5, 0.75)):
        p = at_(f)
        x = p[0] + 75
        line(a, [(x, ground_y(x)), p], ICE, 22, max(0.03, seg(u, 0.08 + 0.1 * i, 0.22 + 0.1 * i)), halo=False)
    line(a, [at_(0), at_(1)], HIGH, 48, halo=False)
    for i in range(5):
        q = seg(u, 0.4 + 0.08 * i, 0.55 + 0.08 * i)
        if q > 0.02:
            line(a, [at_(0.2 * i + 0.012), at_(0.2 * i + 0.012 + 0.176 * q)], CORAL if i % 2 == 0 else MINT, 34, halo=False)
    f = seg(u, 0.05, 0.98)
    run(a, np.array([at_(1), at_(0)]), max(f, 0.02), WHITE, 0.08)
    put(a, 60, 1005, "広島", 90, WHITE, 1, "l")
    put(a, 950, 800, "盆地", 90, WHITE, 1, "r")
    put(a, 420, 945, "約13km", 140, CORAL, seg(u, 0.05, 0.18), "l")
    put(a, 60, 330, "斜めの穴 3本", 100, ICE, seg(u, 0.25, 0.38), "l")
    top(a, "5つに分けて掘る", 150, CORAL, seg(u, 0.5, 0.62))
    note(a, SKETCH, 930, 262, "r")
    return a


ROUND = smooth([(1000, 420), (800, 420), (610, 880), (370, 880), (180, 420), (0, 420)])


def hiroshima_avoid(u):
    """上から見た模式図。地下水の層と鉱山を、線がよけて通る。"""
    a = blank()
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
    t = np.linspace(0, 2 * math.pi, 90)
    wob = 1 + 0.05 * np.sin(5 * t + u * 10)
    for y, c in ((430, WATER), (690, BROWN)):
        poly(a, np.stack([490 + 205 * wob * np.cos(t), y + 105 * wob * np.sin(t)], 1), c)
    put(a, 490, 430, "地下水", 105, WHITE)
    put(a, 490, 690, "鉱山", 105, WHITE)
    line(a, ROUND, CORAL, 30, max(0.03, seg(u, 0.02, 0.55)))
    if u > 0.55:
        coach(a, *ahead(ROUND, 0.05 + 0.9 * (u - 0.55) / 0.45), 0.9, WHITE)
    top(a, "影響を避ける", 170, CORAL, seg(u, 0.35, 0.5))
    note(a, "模式図。実際の位置ではない", 60, 1046)
    return a


def hiroshima(j, u):
    if j in (0, 2):
        return hiroshima_map(u, j)
    if j == 1:
        return hiroshima_faces(u)
    if j == 3:
        return hiroshima_section(u)
    if j == 4:
        return hiroshima_avoid(u)
    a = blank()  # 見た人への問い
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
    p0, p1 = (100, 640), (890, 640)
    near = np.array([p0, p1], float)
    long = np.stack([np.linspace(100, 890, 120), 640 + 260 * np.sin(np.linspace(0, np.pi, 120))], 1)
    line(a, near, HIGH, 34, halo=False)
    line(a, long, HIGH, 34, halo=False)
    line(a, near, WHITE, 24, max(0.03, 0.72 * u))  # 近い道は、まだ工事の途中
    line(a, long, CORAL, 24, max(0.03, seg(u, 0, 0.6)))
    if u > 0.6:
        coach(a, *ahead(long, (u - 0.6) / 0.4), 0.9, MINT)
    for p in (p0, p1):
        dot(a, *p, 34, WHITE)
    put(a, 490, 530, "近い道", 125, WHITE)
    put(a, 490, 1000, "早く完成する道", 105, CORAL)
    ask(a, 490, 345, 220, WHITE, 1, u)
    top(a, "どちらを選ぶ？", 165)
    note(a, SKETCH, 60, 262)
    return a


# ---- 関門
def kanmon_map(u, j):
    near = j == 2
    cam = drift(fit(130.905, 33.895, 130.99, 33.975, (90, 330, 890, 1000)) if near else fit(130.876, 33.88, 130.98, 34.01, (150, 280, 800, 1000)), u, 0.04)
    a = ground("ss-kanmon", cam)
    n, o = xy(cam, rail("ss-kanmon")), xy(cam, rail("ss-kanmon-old"))
    for k in ("north", "south"):
        line(a, xy(cam, rail(f"ss-kanmon-{k}")), GREY, 14)
    line(a, o, WHITE, 26, 1 if j == 0 else max(0.03, seg(u, 0.02, 0.3)))
    if j == 0 or u > 0.4:
        line(a, n, CORAL, 30, 1 if j == 0 else seg(u, 0.4, 0.75))
    if j == 0:
        run(a, o, (u * 2) % 1, MINT, 0.25)
        coach(a, *ahead(n, 0.03 + 0.94 * u), 0.7, WHITE)
        pin(a, n[0], "新下関", 60, -20, 100, WHITE, 1, 24)
        pin(a, n[-1], "小倉", -20, -90, 100, WHITE, 1, 24)
        put(a, *(xy(cam, (130.975, 33.918)) + (45, 0)), "新幹線", 105, CORAL, 1, "l")
        put(a, *(xy(cam, (130.921, 33.930)) - (30, 0)), "在来線", 105, WHITE, 1, "r")
        top(a, "なぜ別の場所？", 165)
        return a
    pin(a, o[0], "下関", -45, 25, 92, WHITE, 1, 24)
    pin(a, o[-1], "門司", -45, 25, 92, WHITE, 1, 24)
    if u > 0.3:
        run(a, o, ((u - 0.3) * 2) % 1, MINT, 0.2)
    if u > 0.75:
        run(a, n, (u - 0.75) / 0.25, WHITE)
    put(a, *(xy(cam, (130.923, 33.925)) - (20, 0)), "大瀬戸", 120, WHITE, seg(u, 0.05, 0.17), "r")
    cross_ = xy(cam, (130.965, 33.968))  # 新幹線が海峡を渡る所
    if u > 0.5:
        pulse(a, cross_, u, WHITE, 60)
    put(a, cross_[0] - 85, cross_[1] + 15, "早鞆瀬戸", 115, CORAL, seg(u, 0.42, 0.54), "r")
    top(a, "2つの瀬戸", 170, WHITE)
    return a


CRACKS = np.random.default_rng(7).uniform((40, 640), (440, 1000), (16, 2))


def kanmon_rock(u):
    """海底の断面を 2 つ並べる。左が在来線の付近、右が北東側。"""
    a = blank()
    box(a, 0, 620, 480, 1080, mix(BROWN, BG, 0.45))
    box(a, 500, 620, 1080, 1080, mix(GREEN, BG, 0.15))
    for x, y in CRACKS:  # 弱い所の印
        line(a, [(x - 34, y - 30), (x - 6, y + 4), (x + 2, y - 14), (x + 32, y + 28)], BG, 10, halo=False)
    x = np.linspace(0, 1080, 160)
    poly(a, np.vstack([np.stack([x, 440 + 14 * np.sin(x / 46 + u * 26)], 1), [(1080, 620), (0, 620)]]), WATER)
    box(a, 480, 400, 500, 1080, BG)
    q = seg(u, 0.35, 0.8)
    line(a, [(500, 850), (500 + 580 * max(q, 0.02), 850)], WHITE, 70, halo=False)
    if u > 0.8:
        coach(a, (500 + 480 * (u - 0.8) / 0.2, 905), (520 + 480 * (u - 0.8) / 0.2, 905), 0.8, CORAL)
    put(a, 240, 320, "在来線付近", 84, WHITE)
    put(a, 730, 320, "別の場所", 100, CORAL)
    put(a, 730, 700, "より良い地質", 88, WHITE, seg(u, 0.2, 0.35))
    top(a, "海峡の地質", 175, WHITE)
    note(a, "地質の違いを示す模式図", 60, 1046)
    return a


def kanmon_terms(u):
    a = blank()
    # 上: 海底の区間を短く (断面)
    w = 380 - 170 * seg(u, 0.1, 0.35)  # 海の幅の半分
    box(a, 0, 400, 1080, 600, mix(GREEN, BG, 0.3))
    x = np.linspace(490 - w, 490 + w, 90)
    poly(a, np.vstack([np.stack([x, 418 + 8 * np.sin(x / 30 + u * 26)], 1), [(490 + w - 40, 505), (490 - w + 40, 505)]]), WATER)
    line(a, [(0, 555), (1080, 555)], HIGH, 26, halo=False)
    line(a, [(490 - w, 555), (490 + w, 555)], CORAL, 26, halo=False)
    run(a, np.array([(0, 555), (1080, 555)], float), (u * 1.6) % 1, WHITE)
    put(a, 490, 318, "海底は短く", 120, CORAL)
    # 下: 市街地を避ける (上から見た図)
    box(a, 0, 640, 1080, 1080, mix(GREEN, BG, 0.45))
    for i in range(5):
        for k in range(2):
            box(a, 300 + 78 * i, 850 + 78 * k, 356 + 78 * i, 906 + 78 * k, HIGH)
    t = np.linspace(0, 1, 120)
    k = seg(u, 0.45, 0.7)
    way = np.stack([1080 * t, 925 - 130 * k * np.exp(-(((t - 0.45) / 0.3) ** 4))], 1)
    line(a, way, CORAL, 28)
    put(a, 490, 710, "市街地は避ける", 105, WHITE, seg(u, 0.4, 0.5))
    if u > 0.7:
        run(a, way, (u - 0.7) / 0.3, WHITE)
    top(a, "ほかの条件も", 165, WHITE)
    note(a, SKETCH, 60, 1046)
    return a


def kanmon_length(u):
    a = blank()
    for y, km, name, c, q in ((520, 3.6, "在来線 約3.6km", WHITE, seg(u, 0.02, 0.2)), (860, 18.713, "新幹線 約18.7km", CORAL, seg(u, 0.25, 0.6))):
        x1 = 60 + 860 * km / 18.713 * max(q, 0.02)
        put(a, 60, y - 125, name, 112, c, 1, "l")
        box(a, 60, y - 40, 920, y + 40, mix(HIGH, BG, 0.6))
        box(a, 60, y - 40, x1, y + 40, c)
        if q >= 1:
            f = (u * 2.4) % 1
            dot(a, 60 + (x1 - 60) * f, y, 24, BG, 0)
    top(a, "約5倍の長さ", 180, CORAL, seg(u, 0.6, 0.72))
    note(a, "棒の長さは同じ縮尺", 60, 1046)
    return a


def kanmon(j, u):
    if j in (0, 2):
        return kanmon_map(u, j)
    if j == 1:
        return kanmon_rock(u)
    if j == 3:
        return kanmon_terms(u)
    if j == 4:
        return kanmon_length(u)
    a = blank()  # 見た人への問い
    poly(a, [(0, 1080), (0, 560), (150, 560), (270, 760), (770, 760), (890, 560), (1080, 560), (1080, 1080)], mix(GREEN, BG, 0.35))
    x = np.linspace(152, 888, 120)
    poly(a, np.vstack([np.stack([x, 590 + 10 * np.sin(x / 46 + u * 26)], 1), [(770, 760), (270, 760)]]), WATER)
    ship(a, 330 + 260 * u, 590, 0.8)
    way = smooth([(-40, 800), (200, 900), (880, 900), (1120, 800)])
    line(a, way, BG, 120, halo=False)
    line(a, way + (0, 40), GREY, 14, halo=False)
    p, q = ahead(way, (u * 1.3) % 1)
    coach(a, p + (0, 48), q + (0, 48), 0.9, CORAL)
    ask(a, 870, 370, 230, WHITE, 1, u)
    put(a, 380, 370, "海や川の下", 120, WHITE)
    top(a, "通ったことは？", 165)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 筑豊
def chikuho_map(u, j):
    cam = drift(fit(130.421, 33.588, 130.883, 33.89, (120, 370, 880, 850)), u, 0.04)
    a = ground("ss-chikuho", cam)
    m = xy(cam, rail("ss-chikuho"))
    if j == 3:
        line(a, [m[0], m[-1]], WHITE, 12, max(0.03, seg(u, 0.02, 0.25)), DASH, False)
        line(a, m, CORAL, 30, max(0.03, seg(u, 0.2, 0.6)))
        if u > 0.6:
            run(a, m, (u - 0.6) / 0.4, WHITE)
        put(a, 940, 800, "線路 約56km", 100, CORAL, seg(u, 0.45, 0.57), "r")
        put(a, 940, 920, "直線 約54km", 100, WHITE, seg(u, 0.25, 0.37), "r")
        top(a, "ほぼ直線", 185, CORAL, seg(u, 0.5, 0.62))
        note(a, "点線は2駅を結ぶ直線", 60, 1046)
    else:
        line(a, m, CORAL, 30)
        coach(a, *ahead(m, 0.03 + 0.94 * u), 0.75, WHITE)
        put(a, *xy(cam, (130.76, 33.655)), "筑豊", 180, MINT)
        top(a, "なぜ横切る？", 180)
        note(a, "筑豊の文字の位置は目安", 60, 1046)
    pin(a, m[0], "小倉", 0, -100, 115, WHITE, 1, 28)
    pin(a, m[-1], "博多", 0, -110, 115, WHITE, 1, 28)
    return a


SEAMS = [(490, 340, 95), (400, 500, 100), (590, 570, 100), (450, 690, 100), (560, 810, 90)]  # 掘った跡 (模式図)
WAYS = [smooth([(890, 600), (720, 330), (260, 330), (90, 600)]), np.stack([np.linspace(890, 90, 160), np.full(160, 600.0)], 1), smooth([(890, 600), (720, 840), (260, 780), (90, 600)])]


def chikuho_ways(u):
    a = blank()
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.4))
    for x, y, r_ in SEAMS:
        t = np.linspace(0, 2 * math.pi, 60)
        w = r_ * (1 + 0.09 * np.sin(3 * t + x))
        poly(a, np.stack([x + 1.25 * w * np.cos(t), y + 0.8 * w * np.sin(t)], 1), BROWN)
    for i, way in enumerate(WAYS):
        q = seg(u, 0.03 + 0.25 * i, 0.25 + 0.25 * i)
        if q > 0:
            line(a, way, WHITE, 18, max(q, 0.03))
            hit = way[len(way) // 2]
            cross(a, *hit, 52, CORAL, seg(q, 0.55, 0.8), 20)
    if u > 0.78:
        run(a, WAYS[1], (u - 0.78) / 0.22, MINT)
    for x, name in ((890, "小倉"), (90, "博多")):
        dot(a, x, 600, 34, WHITE)
        put(a, x + (30 if x < 500 else -30), 725, name, 105, WHITE)
    put(a, 490, 960, "石炭を掘った跡", 92, WHITE)
    top(a, "避けられない", 170, CORAL, seg(u, 0.3, 0.42))
    note(a, SKETCH, 60, 262)
    return a


def chikuho_cave(u, filled):
    """地面の下の空洞の断面。前半は地面が沈む絵、後半は空洞を埋めて線路を通す絵。"""
    a = blank()
    x = np.linspace(0, 1080, 200)
    sink = 0 if filled else 95 * seg(u, 0.3, 0.75)
    top_y = 600 + sink * np.exp(-(((x - 490) / 210) ** 2))
    poly(a, np.vstack([np.stack([x, top_y], 1), [(1080, 1080), (0, 1080)]]), mix(BROWN, BG, 0.4))
    line(a, np.stack([x, top_y], 1), GREEN, 26, halo=False)
    t = np.linspace(0, 2 * math.pi, 80)
    hole = np.stack([490 + 330 * np.cos(t), 795 + sink * 0.6 + 55 * np.sin(t)], 1)
    poly(a, hole, BG)
    q = seg(u, 0.05, 0.5) if filled else 0
    if q > 0:  # 下から埋まっていく
        poly(a, np.stack([hole[:, 0], np.maximum(hole[:, 1], 850 - 110 * q)], 1), MINT)
    if filled:
        line(a, [(490, 600), (490, 745)], ICE, 26, max(0.03, seg(u, 0, 0.1)), halo=False)
        line(a, [(0, 575), (1080, 575)], GREY, 16, halo=False)
        if u > 0.5:
            f = (u - 0.5) / 0.5
            coach(a, (-120 + 1200 * f, 566), (0 + 1200 * f, 566), 1.3, CORAL)
        put(a, 490, 940, "空洞を埋める", 120, MINT)
        top(a, "徹底的に埋めた", 160, MINT, seg(u, 0.3, 0.42))
    else:
        for x0 in (150, 330, 650, 830):
            tree(a, x0, float(np.interp(x0, x, top_y)), 0.95)
        arrow(a, (490, 370), (490, 560 + sink), CORAL, 26, max(0.2, seg(u, 0.05, 0.3)))
        for k in range(10):  # 空洞へ落ちる土
            t_ = (u * 3 + k * 0.37) % 1
            dot(a, 300 + 42 * k, 755 + sink * 0.6 + 70 * t_, 9, BROWN, 0)
        put(a, 490, 985, "石炭を掘った跡", 115, WHITE)
        top(a, "避ける方針", 180, CORAL, seg(u, 0.55, 0.68))
    note(a, SKETCH, 930, 262, "r")
    return a


def chikuho(j, u):
    if j in (0, 3):
        return chikuho_map(u, j)
    if j == 1:
        return chikuho_ways(u)
    if j in (2, 4):
        return chikuho_cave(u, j == 4)
    a = blank()  # 見た人への問い
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
    straight = np.stack([np.linspace(-40, 1120, 160), np.full(160, 520.0)], 1)
    t = np.linspace(0, 1, 160)
    bent = np.stack([-40 + 1160 * t, 990 - 190 * np.exp(-(((t - 0.46) / 0.17) ** 2))], 1)
    dot(a, 494, 960, 85, WATER, 0)
    line(a, straight, GREY, 20, halo=False)
    line(a, bent, GREY, 20, halo=False)
    f = 0.04 + 0.9 * ((u * 1.3) % 1)
    coach(a, *ahead(straight, f), 0.9, WHITE)
    coach(a, *ahead(bent, f), 0.9, CORAL)
    put(a, 60, 350, "まっすぐ？", 125, WHITE, 1, "l")
    put(a, 60, 680, "曲がる？", 125, CORAL, 1, "l")
    ask(a, 870, 350, 230, WHITE, 1, u)
    top(a, "あなたの町では？", 155)
    note(a, SKETCH, 930, 1046, "r")
    return a
