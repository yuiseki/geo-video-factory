"""「大阪、京都、神戸の線路は、なぜその形？」の 3 本。根拠は projects/_ideas/rail-kansai/README.md。線は同じ場所の trial/ で取り出す。"""

from kit import *
from line_shapes import C_MAP, C_RAIL, S_RAIL, coach, shape
from why_shapes import rail, stations, top

C_NORI26 = "乗りものニュース（2026年）"
C_NORI20 = "乗りものニュース（2020年）"
C_HIRAKATA = "枚方南支部「枚方の名勝」（2003年）"
C_RITS = "合田氏の論考（立命館大学のサイト、2002年）"
C_ASAHI = "大阪市旭区「京阪電車史話」"
C_KANSAI = "関西経済連合会の機関誌（2009年）"
C_HOBI = "鉄道ホビダス"
C_HYOGO = "兵庫県「石屋川水系河川整備基本方針」"
C_COM = "鉄道コム"
C_RIVER = f"川：{OSM}"

WORKS = {
    "keihan-curves": dict(
        title="京阪電車は、なぜカーブだらけ？",
        sub="大阪府と京都府 ｜ 京阪本線",
        head="なぜカーブだらけ？",
        lines=[
            ("大阪と京都を結ぶ京阪電車は、なぜ、カーブだらけ？", "京阪電車は|なぜカーブだらけ？", C_MAP),
            ("昔の京街道と、道ぞいの集落を、なぞるように造られたからです。", "京街道と集落を|なぞって造られた", f"{C_NORI26} ／ {C_HIRAKATA} ／ 模式図"),
            ("京阪は、道路の上に敷くのが原則の、軌道という決まりで、造られました。", "道路の上に敷くのが|原則の「軌道」", f"{C_HIRAKATA} ／ 模式図"),
            ("線路の曲がりを全部足すと、天満橋から淀までで、およそ4周分です。", "曲がりを全部足すと|淀までで約4周分", f"{C_MAP} ／ 角度は線から計算"),
            ("川の向こうのJR京都線は、新大阪から京都まで足しても、およそ2周分です。", "対岸のJR京都線は|約2周分", f"{C_MAP} ／ 角度は線から計算"),
            ("あなたの町に、昔の街道をなぞって曲がる線路は、ありますか？", "街道をなぞる線路|あなたの町にもある？", "模式図"),
        ],
        basis=["京阪のカーブ", "京阪のカーブ (乗りものニュース「集落を縫うように走るためカーブが多く」、枚方南支部「街道筋の上を通る軌道が多く」)",
               "京阪のカーブ (枚方南支部「道路上に敷設することを原則とする」)", "線の形から、天満橋〜淀の向きの変わりの合計 1419 度 = 3.9 周 (trial/01_paths.py)",
               "線の形から、新大阪〜京都の向きの変わりの合計 666 度 = 1.9 周 (trial/01_paths.py)", "見た人への問い"],
        note="道路と線路を共用した割合は、資料で数え方が違うので言わない。蒲生と守口の間は 1933 年までにまっすぐに直されていて、測った角度は、直したあとの線の値。角度の合計は測り方で変わる (京阪 3.6〜4.3 周、JR 1.8〜2.0 周)。",
        description=f"""大阪と京都を結ぶ京阪本線は、カーブの多い路線です。

京阪は、道路の上に敷くことを原則とする「軌道」の決まりで造られました。昔の京街道の道すじと、道ぞいの集落をたどったため、カーブが多くなりました。大阪に近い蒲生と守口の間は、昭和のはじめに、曲がった線路からまっすぐな高架に造り直されています。

「4周分」「2周分」は、国土数値情報の線から計算した概算です。線路の向きを200mごとに比べ、右の曲がりも左の曲がりも足して、360度で割りました。京阪本線の天満橋から淀までが約1420度、JR京都線の新大阪から京都までが約670度です。測る間隔を変えると、値は少し変わります。街道と集落の図は模式図です。

出典・素材
乗りものニュース（2026年） https://trafficnews.jp/post/659489
枚方南支部「枚方の街を創った京阪電車」（2003年） https://shoai.ne.jp/hirakata-s/meisyou-f030708
「大正から昭和初期における京阪電気鉄道の事業拡張戦略」（2002年） https://www.ritsumei.ac.jp/~yamai/8kisei/gouda.pdf
{S_RAIL}
土地の高さ　{S_GSI}""",
    ),
    "osaka-terminals": dict(
        title="大阪の私鉄は、なぜ街の中心の手前で止まった？",
        sub="大阪市 ｜ 京阪電車 天満橋",
        head="なぜ手前で止まった？",
        lines=[
            ("大阪の私鉄は、なぜ街の中心の手前で止まった？", "大阪の私鉄はなぜ|中心の手前で止まる？", f"{C_RAIL} ／ {C_RIVER}"),
            ("大阪市が、市内に私鉄を入れない方針を取ったからです。", "市内の電車は市が営む|私鉄は入れない方針", f"{C_NORI20} ／ 模式図"),
            ("京阪電車は、街の中のこうらいばしを起点にする計画でした。", "京阪電車の計画は|街の中の高麗橋", f"{C_ASAHI} ／ {C_RAIL} ／ {C_RIVER}"),
            ("ところが大阪市に反対され、手前の天満橋を起点にします。", "大阪市が反対し|手前の天満橋に", f"{C_ASAHI} ／ {C_RAIL} ／ {C_RIVER}"),
            ("京阪が街の中の淀屋橋に乗り入れたのは、開業の53年後でした。", "淀屋橋に届いたのは|開業の53年後", f"{C_KANSAI} ／ {C_RAIL} ／ {C_RIVER}"),
            ("あなたの町の私鉄は、街の中心まで入っていますか？", "あなたの町の私鉄は|中心まで入ってる？", "模式図"),
        ],
        basis=["私鉄の終点",
               "私鉄の終点 (乗りものニュース「すべて大阪市直接これを経営する」「大阪市内に民間鉄道会社を乗り入れさせない方針を決定」)",
               "私鉄の終点 (大阪市旭区「起点は高麗橋になっていたが」)",
               "私鉄の終点 (大阪市旭区「大阪市の反対に遭い、市電と競合しない天満橋を不本意ながら起点と」)",
               "私鉄の終点 (関西経済連合会「1963年には京阪の淀屋橋駅乗り入れ」、大阪市旭区「明治 43 年 (1910) 4 月」に開業。1963 - 1910 = 53)",
               "見た人への問い"],
        note="「私鉄は環状線の内側に入れなかった」は誤りなので言わない。終点の決まり方は会社ごとに違い、はっきり言えるのは京阪だけ。高麗橋と、計画の線、街の中心の輪の位置は目安。",
        description=f"""大阪では、1903年に大阪市の路面電車が走り始めました。市は、市内の電車は市が直接営むと決議し、民間の鉄道会社を市内に乗り入れさせない方針を取りました。私鉄は、市電と乗りかえのできる場所まで進み、街の中心へは市電が客を運びました。

京阪電車は、街の中の高麗橋を大阪の起点にする計画でしたが、大阪市の反対に遭い、市電と競合しない天満橋を起点にして、1910年に開業しました。街の中の淀屋橋に乗り入れたのは、1963年です。

終点の場所の決まり方は、会社ごとに違います。この動画で理由を説明しているのは、京阪電車の天満橋です。

地図の線路は、国土数値情報の線から描いた概算です。高麗橋、計画の線、「街の中心」の輪の位置は目安です。川の形は、いまの地図のものです。

出典・素材
乗りものニュース（2020年） https://trafficnews.jp/post/97400
大阪市旭区「京阪電車史話」 https://www.city.osaka.lg.jp/asahi/cmsfiles/contents/0000174/174707/P096-097.pdf
関西経済連合会の機関誌（2009年2月号）
{S_RAIL}
川の形　{S_OSM}""",
    ),
    "ashiya-river": dict(
        title="JR神戸線は、なぜ芦屋で川の下をくぐる？",
        sub="兵庫県芦屋市 ｜ JR神戸線 芦屋川",
        head="なぜ川の下をくぐる？",
        lines=[
            ("JR神戸線は、なぜ芦屋で川の下をくぐる？", "JR神戸線はなぜ|川の下をくぐる？", f"{C_MAP} ／ {C_RIVER}"),
            ("芦屋川が、まわりの土地より高い所を流れる天井川だからです。", "芦屋川は|土地より高い天井川", f"{C_HYOGO} ／ {C_HOBI} ／ 模式図"),
            ("天井川は、土砂がたまって川底が高くなった川です。", "堤防の間に土砂|川底が高くなった", f"{C_HOBI} ／ 模式図"),
            ("橋で越える坂は、当時の蒸気機関車では登れなかったとされます。", "橋で越えると坂|登れなかったとされる", f"{C_HOBI} ／ 模式図"),
            ("そこで川の下を掘り、1874年に大阪と神戸がつながりました。", "川の下にトンネル|1874年に開通", f"{C_HYOGO} ／ 模式図"),
            ("日本で最初の鉄道トンネルも、石屋川の下をくぐる物でした。", "日本初の鉄道トンネル|石屋川の下だった", f"{C_COM} ／ {C_MAP} ／ {C_RIVER}"),
        ],
        basis=["芦屋",
               "芦屋 (兵庫県「天井川となっていた芦屋川・住吉川・石屋川」)",
               "芦屋 (鉄道ホビダス「堤防を作り流れを固定した結果、川底に土砂が堆積」)",
               "芦屋 (鉄道ホビダス「当時の蒸気機関車の性能では登ることができず」。資料 1 つだけなので「とされます」)",
               "芦屋 (兵庫県「1874（明治 7）年に神戸・大阪間に開通」「河道の下にトンネルを掘り、線路が敷かれた」)",
               "芦屋 (鉄道コム「これが日本初の鉄道トンネルとなりました」、兵庫県「日本で最初の鉄道トンネル」)"],
        note="「機関車が登れなかった」と書いた資料は 1 つだけ。芦屋川のトンネルは線路を増やしたときに無くなり、川のほうが橋で線路を渡る形になっている。石屋川のトンネルも残っていない。川の水害の話はしない。",
        description=f"""JR神戸線は、芦屋駅の西で、芦屋川の下をくぐります。

芦屋川は、川底がまわりの土地より高い「天井川」です。堤防で流れを固定した川に、土砂がたまって、川底が高くなりました。橋で越えると坂ができ、当時の蒸気機関車の性能では登れなかったため、トンネルを掘ったとされます（鉄道ホビダスの記事による説明です）。大阪と神戸の間の鉄道は、1874年に開通しました。同じ路線の石屋川のトンネルは1871年に完成し、日本で最初の鉄道トンネルになりました。

芦屋川のトンネルは、のちに線路を増やしたときに無くなり、川が橋で線路の上を渡る形に変わっています。石屋川のトンネルも残っていません。

地図の線路は、国土数値情報の線から描いた概算です。川と坂の断面の図は模式図で、高さと傾きを大きく描いています。

出典・素材
鉄道ホビダス https://rail.hobidas.com/feature/457098/
兵庫県「石屋川水系河川整備基本方針」 http://web.pref.hyogo.lg.jp/ks13/documents/115ishiyakawa.pdf
鉄道コム https://www.tetsudo.com/column/160/
{S_RAIL}
川の形　{S_OSM}
土地の高さ　{S_GSI}""",
    ),
}

relief("rk-keihan", 135.28, 34.60, 135.98, 35.12, high=700)
relief("rk-hirakata", 135.53, 34.72, 135.76, 34.91, high=400)
relief("rk-ashiya", 135.25, 34.70, 135.35, 34.77, high=300)
relief("rk-hanshin", 135.15, 34.64, 135.42, 34.82, high=700)


def along(p, f):
    """線の上の割合 f の点と、少し先の点 (電車の向き)。"""
    f = min(max(f, 0.01), 0.985)
    return cut(p, 0, f)[-1], cut(p, 0, f + 0.012)[-1]


def smooth(p, n=160, k=90):
    """折れ線の角を丸める (模式図の線)。"""
    p = np.array(p, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    q = np.stack([np.interp(np.linspace(0, d[-1], n), d, p[:, i]) for i in (0, 1)], 1)
    for _ in range(k):
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return q


def country(a):
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))


# ---- 京阪のカーブ
def spiral(a, x, y, turns, color, q, u, size=150):
    """曲がりの合計を、ぐるぐる回る線で見せる。1 周で 1 巻き。"""
    t = np.linspace(0, turns * 2 * math.pi, 300)
    d = 30 + (size - 30) * t / (4 * 2 * math.pi)
    p = np.stack([x + d * np.sin(t), y - d * np.cos(t)], 1)
    line(a, p, color, 16, max(q, 0.02))
    if q >= 1:
        run(a, p, (u * 2.2) % 1, WHITE, 0.08)


def keihan_near(u):
    """曲がりの多い、寝屋川から樟葉のあたり。"""
    cam = drift(fit(135.605, 34.758, 135.690, 34.868, (60, 230, 930, 1030)), u, 0.04)
    a = ground("rk-hirakata", cam)
    k, st = xy(cam, rail("rk-keihan")), stations("rk-keihan")
    k = k[(k[:, 1] > -200) & (k[:, 1] < 1280)]
    line(a, k, CORAL, 32)
    coach(a, *along(k, 0.12 + 0.76 * u), 0.85, WHITE)
    pin(a, xy(cam, st["枚方市"]), "枚方市", -95, -50, 110, WHITE, 1, 26)
    pin(a, xy(cam, st["樟葉"]), "樟葉", 70, 30, 110, WHITE, 1, 26)
    pin(a, xy(cam, st["香里園"]), "香里園", 70, 20, 110, WHITE, 1, 26)
    top(a, "なぜカーブだらけ？", 150)
    return a


def keihan_map(u, j):
    if j == 0:
        return keihan_near(u)
    cam = drift(fit(135.49, 34.685, 135.77, 34.99, (60, 270, 930, 1000)), u, 0.03)
    a = ground("rk-keihan", cam)
    k, jr = xy(cam, rail("rk-keihan")), xy(cam, rail("rk-jr"))
    if j == 3:
        q = seg(u, 0.03, 0.6)
        line(a, k, CORAL, 24, 0.03 + 0.97 * q)
        spiral(a, 800, 800, 3.9, CORAL, q, u)
        if u > 0.6:
            run(a, k, (u - 0.6) / 0.4, WHITE)
        top(a, "合わせて約4周", 165, CORAL, seg(u, 0.45, 0.58))
    else:
        q = seg(u, 0.03, 0.6)
        line(a, k, mix(CORAL, BG, 0.25), 16)
        line(a, jr, MINT, 24, 0.03 + 0.97 * q)
        spiral(a, 800, 800, 3.9, CORAL, 1, u)
        spiral(a, 230, 480, 1.9, MINT, q, u)
        if u > 0.6:
            run(a, jr, (u - 0.6) / 0.4, WHITE)
        put(a, 230, 640, "約2周", 96, MINT, seg(u, 0.5, 0.62))
        put(a, 800, 995, "約4周", 96, CORAL)
        top(a, "川の向こうのJR", 160, MINT, seg(u, 0.1, 0.22))
    if j != 4:
        pin(a, k[0], "天満橋", 60, 30, 105, WHITE, 1, 24)
        pin(a, k[-1], "淀", 60, 20, 115, WHITE, 1, 24)
    else:
        pin(a, jr[0], "新大阪", -30, -72, 72, WHITE, 1, 22)
        pin(a, jr[-1], "京都", -95, -10, 96, WHITE, 1, 22)
    return a


ROAD = smooth([(-40, 900), (170, 850), (240, 610), (450, 560), (520, 800), (740, 780), (760, 500), (930, 430), (1120, 350)])
VILLAGES = ((365, 510), (150, 1000), (630, 930), (890, 620))


def keihan_road(u, asks=False):
    a = blank()
    country(a)
    line(a, ROAD, BROWN, 62, halo=False)
    for i, (x, y) in enumerate(VILLAGES):
        for dx, dy in ((-55, 0), (45, 25)):
            house(a, x + dx, y + dy, 0.62)
    if asks:
        line(a, ROAD, WHITE, 16)
        coach(a, *along(ROAD, 0.06 + 0.9 * u), 0.8, CORAL)
        ask(a, 620, 520, 260, WHITE, 1, u)
        top(a, "あなたの町にも？", 160)
    else:
        q = seg(u, 0.1, 0.6)
        line(a, ROAD, CORAL, 22, max(q, 0.02))
        if u > 0.6:
            coach(a, *along(ROAD, (u - 0.6) / 0.4), 0.8, WHITE)
        put(a, 60, 330, "京街道", 110, WHITE, 1, "l")
        top(a, "街道をなぞった", 160, CORAL, seg(u, 0.35, 0.5))
    note(a, SKETCH, 930, 1046, "r")
    return a


def keihan_street(u):
    """道路の上を走る電車 (模式図)。"""
    a = blank()
    for i in range(7):
        house(a, 70 + 160 * i, 560, 1.05, HIGH if i % 2 else ICE, BROWN)
    box(a, 0, 560, 1080, 940, mix(GREY, BG, 0.55))
    box(a, 0, 560, 1080, 578, GREY)
    box(a, 0, 922, 1080, 940, GREY)
    q = seg(u, 0.02, 0.35)
    for y in (735, 770):
        line(a, [(0, y), (1080, y)], CORAL, 14, max(q, 0.02), halo=False)
    x = -150 + 1000 * seg(u, 0.15, 1.0)
    coach(a, (x, 765), (x + 10, 765), 2.0, WHITE)
    for x0, s in ((180, 1), (560, -1), (900, 1)):
        person(a, x0 + 60 * s * u, 915, 0.85, MINT)
    top(a, "道路の上の電車", 160, CORAL, seg(u, 0.25, 0.4))
    note(a, SKETCH, 60, 1010)
    return a


def keihan_curves(j, u):
    if j in (0, 3, 4):
        return keihan_map(u, j)
    if j == 2:
        return keihan_street(u)
    return keihan_road(u, j == 5)


# ---- 大阪の私鉄の終点
KORAI = (135.5085, 34.6893)  # 高麗橋 (目安)
MIDDLE = (135.5030, 34.6830)  # 街の中心の輪の真ん中 (目安)


def osaka_ground(cam):
    """川だけの地図。大阪の中心は平らなので、標高は塗らない。"""
    a = blank()
    box(a, 0, 0, 1080, 1080, LAND)
    rings_on(a, cam, [np.array(g) for g in shape("rk-water")["osaka"]], WATER)
    return a


def part(name, a_, b_):
    """線のうち、駅 a_ から駅 b_ まで。"""
    p, st = rail(name), stations(name)
    i, k = (int(np.argmin(np.hypot(*(p - np.array(st[s])).T))) for s in (a_, b_))
    return p[i : k + 1]


def osaka_wide(u):
    cam = drift(fit(135.474, 34.657, 135.535, 34.711, (60, 230, 930, 950)), u, 0.03)
    a = osaka_ground(cam)
    m = xy(cam, MIDDLE)
    rad = abs(xy(cam, (MIDDLE[0] + 1.1 / 91.5, MIDDLE[1]))[0] - m[0])
    dot(a, *m, rad, mix(CORAL, BG, 0.55), 0)
    ring(a, *m, rad + 8 * math.sin(u * 20), CORAL, 10)
    put(a, m[0], m[1] - 48, "街の", 92, WHITE)
    put(a, m[0], m[1] + 48, "中心", 92, WHITE)
    q = seg(u, 0.0, 0.5)
    for name, color in (("rk-hankyu-umeda", HIGH), ("rk-hanshin-umeda", HIGH), ("rk-kintetsu", HIGH), ("rk-nankai", HIGH)):
        p = xy(cam, rail(name))
        line(a, p, color, 18)
        run(a, p, 0.4 + 0.6 * q, WHITE, 0.12)
    k = xy(cam, part("rk-keihan", "天満橋", "守口市"))[::-1]
    line(a, k, CORAL, 24)
    run(a, k, 0.5 + 0.5 * q, WHITE, 0.08)
    pin(a, xy(cam, rail("rk-hankyu-umeda")[-1]), "梅田", 45, 10, 92, WHITE, 1, 22)
    dot(a, *xy(cam, rail("rk-hanshin-umeda")[-1]), 22, WHITE)
    pin(a, xy(cam, rail("rk-nankai")[-1]), "難波", -45, 10, 92, WHITE, 1, 22)
    pin(a, xy(cam, rail("rk-kintetsu")[-1]), "上本町", 0, -78, 92, WHITE, 1, 22)
    pin(a, k[-1], "天満橋", 10, 82, 92, WHITE, 1, 26)
    pulse(a, k[-1], u, CORAL, 52)
    top(a, "中心の手前で止まる", 140)
    note(a, "1963年より前の終点。輪の位置は目安", 60, 1046)
    return a


def osaka_rule(u):
    """市の中は市電だけ、という方針 (模式図)。"""
    a = blank()
    c = np.array([490.0, 650.0])
    dot(a, *c, 275, LAND, 0)
    ring(a, *c, 275, MINT, 16)
    t = np.linspace(0, 2 * math.pi, 120)
    track = np.stack([c[0] + 175 * np.cos(t), c[1] + 175 * np.sin(t)], 1)
    line(a, track, MINT, 12, halo=False)
    for k in range(3):
        f = (u * 1.1 + k / 3) % 1
        dot(a, *cut(track, 0, max(f, 0.01))[-1], 30, MINT)
    put(a, *(c - (0, 45)), "市電", 120, WHITE)
    put(a, *(c + (0, 60)), "市が営む", 62, MINT)
    q = 0.75 * seg(u, 0.05, 0.4) + 0.25 * abs(math.sin(u * 9)) * (u > 0.4)
    for deg in (40, 145, 215, 325):  # 外から来る私鉄は、ふちで止まる
        d = np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))])
        far, near = c + d * 620, c + d * 320
        line(a, [far, near], GREY, 14, halo=False)
        dot(a, *(far + (near - far) * q), 36, CORAL)
        k = seg(u, 0.4, 0.5)
        if k > 0:
            n = np.array([-d[1], d[0]])
            line(a, [c + d * 283 - n * 70 * k, c + d * 283 + n * 70 * k], CORAL, 26)
    put(a, 490, 300, "私鉄", 110, CORAL)
    top(a, "私鉄は入れない", 165, CORAL, seg(u, 0.35, 0.48))
    note(a, "模式図。市電の開業は1903年", 60, 1046)
    return a


def osaka_near(u, j):
    cam = drift(fit(135.4985, 34.6805, 135.5325, 34.7020, (60, 270, 930, 1010)), u, 0.03)
    a = osaka_ground(cam)
    k = xy(cam, part("rk-keihan", "天満橋", "守口市"))[::-1]  # 京都のほうから天満橋へ
    ko, yo = xy(cam, KORAI), xy(cam, stations("rk-keihan-in")["淀屋橋"])
    inn = xy(cam, rail("rk-keihan-in"))
    k = k[k[:, 0] < 1300]
    if j == 2:
        plan = np.vstack([k, [ko]])
        line(a, plan, WHITE, 20, 0.05 + 0.95 * seg(u, 0.02, 0.55), DASH, False)
        if u > 0.55:
            run(a, plan, (u - 0.55) / 0.45, CORAL)
        pulse(a, ko, u, CORAL, 56)
        pin(a, ko, "高麗橋", 0, 128, 135, WHITE, 1, 30)
        top(a, "計画は街の中まで", 150, WHITE)
        note(a, "橋と計画の線の位置は目安", 60, 1046)
    elif j == 3:
        line(a, [k[-1], ko], GREY, 16, 1, DASH, False)
        line(a, k, CORAL, 28, 0.05 + 0.95 * seg(u, 0.02, 0.4))
        dot(a, *ko, 26, GREY)
        cross(a, *ko, 70, CORAL, seg(u, 0.15, 0.3), 24)
        put(a, ko[0], ko[1] + 130, "高麗橋", 100, GREY)
        if u > 0.4:
            run(a, k, (u - 0.4) / 0.6, WHITE)
            pulse(a, k[-1], u, WHITE, 60)
        pin(a, k[-1], "天満橋", 60, 85, 135, WHITE, 1, 30)
        top(a, "手前の天満橋に", 160, CORAL, seg(u, 0.35, 0.48))
        note(a, "橋の位置は目安", 60, 1046)
    else:
        line(a, k, HIGH, 22)
        line(a, inn, CORAL, 32, 0.05 + 0.95 * seg(u, 0.05, 0.5))
        if u > 0.5:
            run(a, inn, ((u - 0.5) * 2.4) % 1, WHITE, 0.2)
        pin(a, inn[0], "天満橋", 40, 90, 105, WHITE, 1, 26)
        pin(a, yo, "淀屋橋", 0, 124, 125, WHITE, 1, 30)
        pulse(a, yo, u, CORAL, 56)
        number(a, u, 53, "年後", 905, 200, CORAL, x=600)
        top(a, "1963年", 200, WHITE)
    return a


def osaka_ask(u):
    a = blank()
    country(a)
    for i, h in enumerate((140, 230, 330, 270, 170)):
        building(a, 640 + 78 * i, 880, 64, h, HIGH)
    line(a, [(0, 905), (1080, 905)], GREY, 18, halo=False)
    f = 0.5 - 0.5 * math.cos(u * 2 * math.pi)
    coach(a, (90 + 560 * f, 893), (100 + 560 * f, 893), 1.4, CORAL)
    put(a, 780, 985, "街の中心", 96, WHITE)
    ask(a, 330, 520, 300, WHITE, 1, u)
    top(a, "中心まで入ってる？", 145)
    note(a, SKETCH, 60, 1046)
    return a


def osaka_terminals(j, u):
    if j == 0:
        return osaka_wide(u)
    if j == 1:
        return osaka_rule(u)
    return osaka_ask(u) if j == 5 else osaka_near(u, j)


# ---- 芦屋川
def loco(a, p, q, s=1.0, color=WHITE):
    """蒸気機関車。p は車輪の下の真ん中、q の向きへ進む (右向き)。"""
    d = np.subtract(q, p) / max(1e-6, np.hypot(*np.subtract(q, p)))
    n = np.array([d[1], -d[0]])
    f = lambda x, y: np.asarray(p, float) + d * x * s + n * y * s  # noqa: E731
    poly(a, [f(-100, 28), f(110, 28), f(110, 44), f(-100, 44)], CORAL)
    poly(a, [f(-30, 44), f(100, 44), f(100, 92), f(-30, 92)], color)
    poly(a, [f(-100, 44), f(-30, 44), f(-30, 128), f(-100, 128)], color)
    poly(a, [f(-108, 126), f(-20, 126), f(-20, 140), f(-108, 140)], CORAL)
    poly(a, [f(-82, 84), f(-48, 84), f(-48, 116), f(-82, 116)], BG)
    poly(a, [f(66, 90), f(88, 90), f(94, 136), f(60, 136)], color)
    for x in (-70, -10, 45, 90):
        dot(a, *f(x, 20), 20 * s, GREY, 4)


def smoke(a, x, y, u, s=1.0):
    for i in range(5):
        t = (u * 4 + i / 5) % 1
        dot(a, x - 130 * t * s, y - 110 * t * s, (12 + 30 * t) * s, mix(HIGH, BG, t * 0.8), 0)


FLOOR = 830  # まわりの土地と線路の高さ


def river_section(a, u, h=300.0, tunnel=True, sand=0.0):
    """天井川の断面。h は土手の高さ。川は手前から奥へ流れる。"""
    c, up_ = 490, FLOOR - h
    box(a, 0, FLOOR, 1080, 1080, mix(BROWN, BG, 0.55))
    poly(a, [(c - 190 - h * 0.62, FLOOR + 2), (c - 190, up_), (c - 130, up_), (c - 100, up_ + 85), (c + 100, up_ + 85),
             (c + 130, up_), (c + 190, up_), (c + 190 + h * 0.62, FLOOR + 2)], BROWN)  # fmt: skip
    x = np.linspace(c - 118, c + 118, 40)
    surf = up_ + 34 + 5 * np.sin(x / 17 + u * 40)
    poly(a, np.vstack([np.stack([x, surf], 1), [(c + 100, up_ + 85), (c - 100, up_ + 85)]]), ICE)
    if tunnel:
        w = 190 + (h - 166) * 0.62  # 線路にそって切った断面。土手は、トンネルの口の所で切り落とす
        box(a, 0, FLOOR - 166, c - w, FLOOR, BG)
        box(a, c + w, FLOOR - 166, 1080, FLOOR, BG)
        box(a, c - w, FLOOR - 150, c + w, FLOOR, mix(BROWN, BG, 0.78))
        box(a, c - w, FLOOR - 166, c + w, FLOOR - 150, GREY)
        for x in (c - w, c + w):
            box(a, x - 9, FLOOR - 166, x + 9, FLOOR, GREY)
    return up_


def ashiya_section(u, j):
    a = blank()
    if j == 1:
        up_ = river_section(a, u, 330)
        for x, s in ((70, 0.8), (955, 0.8)):
            house(a, x, FLOOR, s)
        line(a, [(0, FLOOR), (1080, FLOOR)], GREY, 12, halo=False)
        x = -120 + 1300 * u
        coach(a, (x, FLOOR + 6), (x + 10, FLOOR + 6), 1.15, WHITE)
        k = seg(u, 0.2, 0.4)
        line(a, [(560, up_ + 85), (900, up_ + 85)], WHITE, 10, max(k, 0.02), DASH, False)
        arrow(a, (870, FLOOR - 125), (870, up_ + 95), CORAL, 18, seg(u, 0.35, 0.6))
        put(a, 930, up_ + 25, "川底", 92, ICE, k, "r")
        put(a, 490, up_ - 55, "芦屋川", 100, ICE)
        put(a, 60, 910, "まわりの土地", 84, WHITE, 1, "l")
        top(a, "天井川", 200, CORAL, seg(u, 0.4, 0.52))
        note(a, "模式図。高さを強調", 60, 1046)
        return a
    if j == 2:
        h = 90 + 170 * seg(u, 0.05, 0.9)  # 川底と堤防が、いっしょに高くなる
        up_ = river_section(a, u, h, False)
        rng = np.random.default_rng(4)
        for i in range(16):  # 積もる土砂
            t = (u * 3 + i / 16) % 1
            dot(a, 400 + 180 * rng.random(), up_ + 28 + 52 * t, 9, BROWN, 0)
        for x in (62, 918):
            house(a, x, FLOOR, 0.75)
        arrow(a, (490, FLOOR + 5), (490, up_ + 95), CORAL, 18, 1)
        put(a, 490, 915, "川底が上がる", 110, CORAL)
        top(a, "土砂がたまる", 175, WHITE)
        note(a, "模式図。高さを強調", 60, 1046)
        return a
    if j == 3:
        river_section(a, u, 330, False)
        way = smooth([(-60, FLOOR - 5), (40, FLOOR - 5), (400, 470), (580, 470), (940, FLOOR - 5), (1140, FLOOR - 5)], k=40)
        line(a, way, GREY, 18)
        f = 0.09 + 0.17 * seg(u, 0.05, 0.4) - (0.03 * abs(math.sin((u - 0.4) * 16)) if u > 0.4 else 0)
        p, q = along(way, f)
        n = np.array([q[1] - p[1], p[0] - q[0]]) / np.hypot(*(q - p))
        smoke(a, *(p + n * 150 + (45, -30)), u, 0.9)
        loco(a, p, q, 0.95)
        cross(a, 720, 420, 90, CORAL, seg(u, 0.5, 0.62), 28)
        top(a, "坂を登れない？", 170, CORAL, seg(u, 0.3, 0.45))
        put(a, 490, 915, "橋で越えると坂", 105, WHITE)
        note(a, "模式図。坂を強調", 60, 1046)
        return a
    up_ = river_section(a, u, 330)
    line(a, [(0, FLOOR), (1080, FLOOR)], GREY, 12, halo=False)
    x = -130 + 1330 * u
    if not 80 < x < 900:
        smoke(a, x + 75, FLOOR - 145, u, 0.7)
    loco(a, (x, FLOOR - 6), (x + 10, FLOOR - 6), 0.92)
    put(a, 490, up_ - 55, "芦屋川", 100, ICE)
    put(a, 490, 915, "川の下のトンネル", 105, WHITE)
    top(a, "1874年", 200, CORAL, seg(u, 0.4, 0.52))
    note(a, "模式図。高さを強調", 60, 1046)
    return a


def river(a, cam, name, w, color=ICE):
    for g in shape("rk-water")["rivers"][name]:
        line(a, xy(cam, g), color, w, halo=False)


def ashiya_map(u, j):
    w = shape("rk-water")
    if j == 0:
        cam = drift(fit(135.2895, 34.7225, 135.3145, 34.7430, (40, 260, 950, 1010)), u, 0.04)
        a = ground("rk-ashiya", cam)
        for n in ("rk-ashiya-hankyu", "rk-ashiya-hanshin"):
            line(a, xy(cam, rail(n)), GREY, 14)
        p, c = xy(cam, rail("rk-ashiya-jr")), xy(cam, w["cross"]["芦屋川"])
        p = p[(p[:, 0] > -200) & (p[:, 0] < 1280)]
        line(a, p, CORAL, 30)
        coach(a, *along(p[::-1], 0.05 + 0.9 * u), 0.8, WHITE)
        river(a, cam, "芦屋川", 40)  # 川を線路の上に描く
        pulse(a, c, u, WHITE, 80)
        put(a, 940, c[1] + 55, "JR神戸線", 92, CORAL, 1, "r")
        put(a, c[0] + 85, c[1] + 210, "芦屋川", 115, ICE, 1, "l")
        top(a, "なぜ川の下？", 175)
        return a
    cam = drift(fit(135.215, 34.690, 135.345, 34.765, (40, 330, 940, 960)), u, 0.04)
    a = ground("rk-hanshin", cam)
    p = xy(cam, rail("rk-ashiya-jr"))[::-1]
    line(a, p, CORAL, 24)
    run(a, p, u, WHITE)
    for n in ("芦屋川", "住吉川", "石屋川"):
        river(a, cam, n, 20)
    c, d = xy(cam, w["cross"]["石屋川"]), xy(cam, w["cross"]["芦屋川"])
    pulse(a, c, u, WHITE, 64)
    pin(a, c, "石屋川", 0, 175, 125, WHITE, 1, 24)
    pin(a, d, "芦屋川", 0, 150, 96, ICE, 1, 18)
    top(a, "日本で最初", 185, CORAL, seg(u, 0.1, 0.25))
    put(a, 490, 275, "山でなく川の下", 110, WHITE, seg(u, 0.5, 0.62))
    return a


def ashiya_river(j, u):
    return ashiya_map(u, j) if j in (0, 5) else ashiya_section(u, j)
