"""広島を避けた古代の山陽道、佐賀の 18 回の曲がり、塩田から武雄へ移った長崎街道。根拠は projects/_ideas/old-west/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from route_curves import smooth
from why_shapes import top

C_CASTLE = "広島城「しろうや！広島城」No.43"
C_CHOKO = "鍋島報效会 徴古館「佐賀城下あれこれ」"
C_KKEI = "九州地方計画協会「九州技報」第5号"
C_BUNKA = "文化庁の委託調査（2025年）"
C_EDO = "道：江戸主要街道データセット ／ © OpenStreetMap ／ 地理院タイル"
C_OLD = f"水面：{OSM} ／ {C_GSI}"
C_E2 = "道：CODH ／ © OpenStreetMap ／ 地理院タイル"  # 資料の名前と並べるときの短い形
C_O2 = "© OpenStreetMap ／ 地理院タイル"
S_CODH = "江戸時代の街道の線　江戸主要街道データセット（ROIS-DS人文学オープンデータ共同利用センター）を加工、CC BY 4.0 doi:10.20676/00000452"
S_POST = "宿場の位置　江戸宿場データセット（ROIS-DS人文学オープンデータ共同利用センター）、CC BY 4.0 doi:10.20676/00000477"
S_WATER = f"川と濠の形　{S_OSM}"
S_DEM = f"標高　{S_GSI}（標高タイル）を加工"
ABOUT = "道の位置は目安"

WORKS = {
    "hiroshima": dict(
        title="古代の山陽道は、なぜ広島の中心を避けて北へ回った？",
        sub="広島県 ｜ 奈良・平安時代の山陽道",
        head="なぜ北へ回った？",
        lines=[
            ("古代の山陽道は、なぜ広島の中心を避けて北へ回った？", "古代の山陽道は|なぜ北へ回った？", C_OLD),
            ("太田川の河口の地盤が、まだ不安定だったためと考えられています。", "河口の地盤が不安定|だったと考えられる", f"{C_CASTLE} ／ {C_O2}"),
            ("古代の道は、府中から、へさかや大町を通ったとされます。", "府中から戸坂、大町|伴を通ったとされる", f"{C_CASTLE} ／ {C_O2}"),
            ("中世に海ぞいの町が育ち、道も海ぞいへ移ったとされます。", "中世に町が育ち|道は海ぞいへ", f"{C_CASTLE} ／ {C_O2}"),
            ("江戸時代のサイゴク街道は、城下町の中を貫いていました。", "江戸時代の西国街道|城下町を貫いた", f"{C_CASTLE} ／ {C_E2}"),
            ("あなたの町の大きな道は、昔も同じ場所でしたか？", "あなたの町の道|昔も同じ場所？", SKETCH),
        ],
        basis=["1. 広島",
               "1. 広島 (広島城「当時の太田川河口部の地盤がまだ不安定だったためと考えられます」)",
               "1. 広島 (広島城「府中、中山、戸坂を経て太田川を渡り、大町、伴、大塚を経て石内、利松に至り、さらに平良へ通じたと考えられています」)",
               "1. 広島 (広島城「都市的な集落が発展したため、これらの集落を経由するルートが発達し、次第に海沿いを通るようになったとされます」)",
               "1. 広島 (広島城「江戸時代の広島城下には、城下の南方を西国街道が東西に貫いていました」、線は江戸主要街道データセット)",
               "見た人への問い"],
        note="理由を書いた資料は広島城の 1 件だけなので「考えられています」を外さない。城下に道を通した人と時期は諸説あり、言わない。古代の道は資料の地名を結んだ模式の線。",
        description=f"""奈良・平安時代の山陽道は、いまの広島市の中心のあたりを避けて、北へ大きく回っていたと考えられています。

広島城の資料は、その理由を、当時の太田川の河口の地盤がまだ不安定だったためと考えられる、と説明しています。道は、役所の跡や発掘調査などから、府中、中山、戸坂を通って太田川を渡り、大町、伴、石内を経て平良へ通じていたと復元されています。中世には、河口や海ぞいに町のような集落が育ち、道もしだいに海ぞいを通るようになったとされます。江戸時代の西国街道は、広島の城下町を東西に貫いていました。城下に道が通った時期には、いくつかの説があります。

地図の古代の道は、資料の地名を結んだ模式の線で、位置は目安です。青く塗った低い土地は、いまの標高が4mより低い所で、埋め立てた土地も含みます。古代の海岸線や地盤を表す物ではありません。中世の家の絵の位置と数も模式図です。

出典・素材
広島市文化財団 広島城「しろうや！広島城」No.43（2015年） https://hiroshimacastle.jp/rijo/wp-content/themes/rijo-castle/assets/pdf/magazine/shirouya43.pdf
{S_CODH}
{S_POST}
{S_WATER}
{S_DEM}""",
    ),
    "saga": dict(
        title="長崎街道は、なぜ佐賀の町で18回も曲がる？",
        sub="佐賀県佐賀市 ｜ 江戸時代の長崎街道",
        head="なぜ18回も曲がる？",
        lines=[
            ("長崎街道は、なぜ、佐賀の町で、18回も曲がる？", "長崎街道は佐賀で|なぜ18回も曲がる？", C_EDO),
            ("佐賀の博物館、チョウコカンの説明では、旅人の道が、武士の町を避けたからです。", "博物館の説明では|武士の町を避けた", f"{C_CHOKO} ／ {SKETCH}"),
            ("江戸時代、佐賀城のまわりには武士の町があり、その外側を、町人の町が囲んでいました。", "城のまわりは武士の町|外側に町人の町", f"{C_CHOKO} ／ {SKETCH}"),
            ("旅人は、必ず、町人の町を通る決まり。城下のおよそ4キロで、道は18回曲がりました。", "旅人は町人の町だけ|約4kmで18回", f"{C_CHOKO} ／ {C_E2}"),
            ("実際に通った名古屋の商人は、城は道から見えないと、書き残しています。", "通った商人の記録|城は道から見えない", f"{C_CHOKO} ／ {C_E2}"),
            ("あなたの町の古い道にも、直角に曲がるカドが、ありますか？", "あなたの町の古い道|直角の角はある？", SKETCH),
        ],
        basis=["2. 佐賀 (徴古館「曲がり角が城下内だけで18ヵ所」)", "2. 佐賀 (徴古館「旅人が通行する街道は武家地を避けて設定された結果、18回も曲折を重ねる複雑なルートになっています」)", "2. 佐賀 (徴古館「佐賀城の周囲には武家地があり、町人地はその外側を囲むように配置されていました」)",
               "2. 佐賀 (徴古館「必ず町人地内を通行するようにと定められていた」「途中の4㎞は佐賀城下を東西に通過」)", "2. 佐賀 (徴古館「御城は通り筋よりは見えず」、吉田重房)", "見た人への問い"],
        note="理由は徴古館の説明で、ほかの資料では裏付けていない。「敵を防ぐため」とも「敵を防ぐためではない」とも言わない。18 は徴古館の数え方で、地図の線の直角に近い曲がりは 20 か所なので、画面で角に番号を振らない。",
        description=f"""江戸時代の長崎街道は、佐賀の城下を東西に通るおよそ4kmの間に、18か所も曲がり角がありました。

佐賀市の博物館、徴古館の説明によると、佐賀城のまわりには武士の町（武家地）があり、その外側を囲むように町人の町がありました。旅人は町人の町を通るように定められていて、街道は武士の町を避けて決められたため、何度も曲がる道になりました。徴古館は、城から一定の距離を保つねらいがあったとも言われている、とも書いています。曲がる理由には、ほかの説明もあります。

18か所は徴古館の数え方です。地図の線は江戸主要街道データセットの線で、道の位置は目安です。この線では、向きが60度以上変わる所が、城下の中心の約3.8kmに20か所ありました（線の形から測った値）。武士の町と町人の町の図は模式図で、実際の形や広さではありません。

出典・素材
公益財団法人鍋島報效会 徴古館「佐賀城下あれこれ 第6回」（2020年） https://nabeshima.or.jp/main.php/5093.html
{S_CODH}
{S_POST}
{S_WATER}
{S_DEM}""",
    ),
    "shiota": dict(
        title="佐賀県の長崎街道は、なぜ塩田から武雄へ道を移した？",
        sub="佐賀県 ｜ 江戸時代の長崎街道",
        head="なぜ道を移した？",
        lines=[
            ("佐賀県の長崎街道は、なぜ、シオタから武雄へ道を移した？", "長崎街道はなぜ|塩田から武雄へ？", C_EDO),
            ("シオタを流れる塩田川が、たびたびあふれたからです。", "塩田川が|たびたびあふれた", f"{C_BUNKA} ／ {SKETCH}"),
            ("もとの道は、小田からシオタを通り、嬉野へ向かいました。", "もとの道は|小田、塩田、嬉野", f"{C_KKEI} ／ {C_O2}"),
            ("六角川を渡ることも、もとの道の難点でした。", "六角川を渡るのも|もとの道の難点", f"{C_KKEI} ／ {C_O2}"),
            ("峠を切り開いて武雄へ切り替えたのは、1705年とされます。", "峠を開き武雄へ|1705年とされる", f"{C_KKEI} ／ {C_BUNKA} ／ 道：CODH"),
            ("あなたの町に、川を避けて付け替えた道はありますか？", "川を避けて|付け替えた道はある？", SKETCH),
        ],
        basis=["3. 塩田",
               "3. 塩田 (文化庁の委託調査「塩田川の度重なる氾濫で」)",
               "3. 塩田 (九州技報「塩田経由を武雄経由に変更」、文化庁の委託調査の小田と嬉野)",
               "3. 塩田 (九州技報「北方町付近の六角川渡河と塩田川氾濫の難点を避けるため」)",
               "3. 塩田 (九州技報「三坂峠開削の所謂・塚崎道の整備」、文化庁の委託調査「宝永2年（1705）からは、小田〜北方〜塚崎（武雄）〜嬉野の新道に切り替わる」)",
               "見た人への問い"],
        note="切り替えの年は資料で違うので「1705年とされます」を外さない。塩田の道も脇道として残ったので「捨てた」と言わない。六角川の近くは近年も水害があったので、大雨の時期と水害の直後には出さない。",
        description=f"""江戸時代の長崎街道は、佐賀県の小田（江北町）と嬉野の間で、塩田を通る道から、武雄を通る道へ切り替わりました。

もとの道には、塩田川がたびたびあふれることと、北方のあたりで六角川を渡ることの、2つの難点がありました。それを避けるため、三坂峠を切り開いて、武雄（当時の塚崎）を通る道が整えられました。切り替えの年は、文化庁の委託調査では1705年（宝永2年）とされていますが、資料によって違います。

武雄を通る道の線は江戸主要街道データセットの線で、道の位置は目安です。塩田を通るもとの道は、線のデータが無いので、小田、塩田、嬉野を結んだ模式の線です。三坂峠の位置は地図に示していません。川の形はいまの物で、江戸時代の流れとは違う所があります。川があふれる図は模式図です。

出典・素材
九州地方計画協会『九州技報』第5号「「長崎街道」に思う」（1989年） https://k-keikaku.or.jp/%E3%80%8C%E9%95%B7%E5%B4%8E%E8%A1%97%E9%81%93%E3%80%8D%E3%81%AB%E6%80%9D%E3%81%86/
文化庁の委託調査、TEM研究所（2025年3月） https://www.bunka.go.jp/tokei_hakusho_shuppan/tokeichosa/syokubunka_mukei_chosa/pdf/94269501_01.pdf
{S_CODH}
{S_POST}
{S_WATER}
{S_DEM}""",
    ),
}

relief("ow-hiroshima", 132.22, 34.24, 132.65, 34.58, high=800)
relief("ow-saga", 130.24, 33.20, 130.36, 33.30, zoom=14, high=300)
relief("ow-shiota", 129.90, 33.00, 130.24, 33.31, high=700)


@lru_cache(1)
def data():
    return json.loads((HERE / "out/data/old-west-paths.json").read_text())


@lru_cache(None)
def way(name):
    return np.array(data()[name], float)


def post(name):
    return np.array(data()["posts"][name], float)


def rivers(a, cam, name, color=WATER):
    """川と濠の面。中州は 1 枚の塗りから抜く。"""
    g = data()["water"][name]
    m = np.zeros(a.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.round(xy(cam, q) * 16).astype(np.int32) for q in g["rings"] + g["holes"]], 255, cv2.LINE_AA, 4)
    q = m[:, :, None] / 255
    a[:] = np.round(a * (1 - q) + np.array(rgb(color)) * q).astype(np.uint8)


def grow(u, a, b):
    return 0.03 + 0.97 * seg(u, a, b)


def walkers(a, p, u, n, color=WHITE, speed=0.35):
    """線の上を同じ間隔で歩く人の点。"""
    for i in range(n):
        dot(a, *cut(p, 0, max((u * speed + i / n) % 1, 0.003))[-1], 13, color, 3)


# ---- 広島
def hiroshima(j, u):
    if j == 5:
        a = blank()  # 見た人への問い。まっすぐな大通りと、曲がった古い道
        box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
        t = np.linspace(0, 1, 100)
        old = np.stack([-20 + 1120 * t, 860 - 330 * np.sin(np.pi * t) ** 2], 1)
        new = np.array([(-20, 890), (1100, 890)], float)
        line(a, new, HIGH, 70, halo=False)
        line(a, new, GREY, 7, 1, DASH, False)
        line(a, old, BROWN, 30, halo=False)
        for i in range(4):
            house(a, 250 + 160 * i, 800, 0.75)
        person(a, *cut(old, 0, 0.08 + 0.7 * u)[-1], 0.95)
        car(a, 60 + 900 * ((u * 1.4) % 1), 900, 1.0)
        ask(a, 830, 390, 230, WHITE, 1, u)
        top(a, "昔も同じ場所？", 150)
        note(a, SKETCH, 60, 1046)
        return a
    cam = drift(fit(132.322, 34.345, 132.553, 34.480, (30, 270, 960, 960)), u, 0.04)
    a = ground("ow-hiroshima", cam)
    if j == 1:
        m = a.copy()
        for q in data()["low"]:
            poly(m, xy(cam, q), ICE)
        k = (0.45 + 0.12 * math.sin(u * 20)) * seg(u, 0.05, 0.3)
        a[:] = np.round(a * (1 - k) + m * k).astype(np.uint8)
    rivers(a, cam, "hiroshima")
    old, new = xy(cam, smooth(way("ancient"))), xy(cam, way("saigoku"))
    old = old[old[:, 0] < 1120]
    centre_ = xy(cam, post("広島"))
    word = "模式の線。道の位置は目安"
    if j == 0:
        line(a, old, CORAL, 28, grow(u, 0, 0.22))
        run(a, old, u, WHITE)
        pulse(a, centre_, u, WHITE, 50)
        pin(a, centre_, "広島の中心", 0, 100, 100, WHITE, 1, 22)
        top(a, "なぜ北へ？", 185)
    elif j == 1:
        line(a, old, CORAL, 22)
        run(a, old, u, WHITE)
        put(a, *(xy(cam, (132.447, 34.388))), "太田川の河口", 105, WHITE, seg(u, 0.15, 0.3))
        top(a, "地盤が不安定", 160, ICE, seg(u, 0.35, 0.5))
        word = "青：いまの標高4m未満。道は目安"
    elif j == 2:
        q = grow(u, 0.0, 0.8)
        line(a, old, CORAL, 28, q)
        run(a, old, q, WHITE, 0.02)
        for (x, name, dx, dy), t in zip(((1, "府中", 0, 95), (3, "戸坂", 45, 0), (4, "大町", 30, -85), (5, "伴", 0, -90), (7, "石内", -45, 10)), (0.1, 0.25, 0.38, 0.52, 0.68)):
            pin(a, xy(cam, way("ancient")[x]), name, dx, dy, 100, WHITE, seg(u, t, t + 0.1), 20)
        top(a, "奈良・平安時代", 150)
    elif j == 3:
        line(a, old, CORAL, 20, 1, DASH)
        for i, (x, y) in enumerate(((132.500, 34.387), (132.478, 34.386), (132.452, 34.382), (132.428, 34.386), (132.405, 34.376), (132.380, 34.368))):
            k = seg(u, 0.05 + 0.07 * i, 0.17 + 0.07 * i)
            if k > 0:
                house(a, *(xy(cam, (x, y)) + (0, 30)), 0.62 * k)
        for i, x in enumerate((132.485, 132.440, 132.405)):
            p = xy(cam, (x, 34.445 if i else 34.430))
            d = 14 * math.sin(u * 18 + i)
            arrow(a, p + (0, d), p + (0, 150 + d), WHITE, 18, seg(u, 0.4 + 0.06 * i, 0.55 + 0.06 * i))
        top(a, "中世、海ぞいへ", 155)
        word = "家と矢印は模式図。道は目安"
    else:
        line(a, old, GREY, 14, 1, DASH)
        q = grow(u, 0.0, 0.5)
        line(a, new[::-1], MINT, 28, q)
        if u > 0.5:
            run(a, new[::-1], (u - 0.5) / 0.5, WHITE)
        pulse(a, centre_, u, WHITE, 50)
        pin(a, centre_, "広島の城下", 0, -110, 100, WHITE, 1, 22)
        put(a, *(xy(cam, (132.44, 34.362))), "西国街道", 115, MINT, seg(u, 0.3, 0.45))
        top(a, "江戸時代は中を通る", 135)
        word = ABOUT
    note(a, word, 60, 1046)
    return a


# ---- 佐賀
def saga_map(u, j):
    cam = drift(fit(130.2815, 33.2415, 130.3165, 33.2580, (30, 330, 950, 930)), u, 0.04)
    a = ground("ow-saga", cam)
    rivers(a, cam, "saga")
    p = xy(cam, way("saga"))[::-1]
    p = p[(p[:, 0] > -150) & (p[:, 0] < 1250)]
    c = xy(cam, (130.3005, 33.2458))
    moat = [q for q in data()["water"]["saga"]["rings"] if 130.293 < np.mean([v[0] for v in q]) < 130.309 and 33.2415 < np.mean([v[1] for v in q]) < 33.2515]
    for q in sorted(moat, key=lambda v: -abs(cv2.contourArea(np.float32((np.array(v) - v[0]) * 1e4))))[:6]:
        poly(a, xy(cam, q), ICE)
    if j == 0:
        line(a, p, CORAL, 26, grow(u, 0, 0.2))
        run(a, p, u, WHITE)
        put(a, 490, 285, "18回", 170, CORAL)
        put(a, *c, "佐賀城", 110, WHITE)
        top(a, "なぜ曲がる？", 165)
    elif j == 3:
        q = grow(u, 0.0, 0.5)
        line(a, p, CORAL, 28, q)
        if u > 0.5:
            walkers(a, p, u - 0.5, 9, speed=0.5)
        put(a, *c, "佐賀城", 100, GREY)
        number(a, u, 18, "回", 285, 190, CORAL, start=0.05, end=0.5)
        top(a, "約4kmの間に", 150)
    else:
        line(a, p, CORAL, 26)
        f = 0.2 + 0.6 * u
        e = cut(p, 0, f)[-1]
        d = c - (0, 60) - e
        line(a, [e, e + d * 0.62], WHITE, 10, 1, DASH, False)
        cross(a, *(e + d * 0.62), 34, WHITE, 1, 14)
        person(a, e[0], e[1] + 8, 0.9)
        put(a, *c, "佐賀城", 110, WHITE)
        top(a, "城は見えない", 170, WHITE)
        put(a, 490, 920, "商人の旅の記録", 92, ICE, seg(u, 0.3, 0.45))
    note(a, f"{ABOUT}。堀はいまの形", 60, 1046)
    return a


STEPS = np.array([(-20, 560), (150, 560), (150, 430), (310, 430), (310, 330), (670, 330), (670, 430), (830, 430), (830, 560), (1100, 560)], float)  # 町人の町を通る道 (模式図)


def castle(a, x, y, s=1.0):
    """石垣と、二重のやぐら。y は足もと。"""
    poly(a, [(x - 120 * s, y), (x + 120 * s, y), (x + 95 * s, y - 60 * s), (x - 95 * s, y - 60 * s)], GREY)
    for w, h0, h in ((85, 60, 50), (58, 128, 42)):
        box(a, x - w * s, y - (h0 + h) * s, x + w * s, y - h0 * s, WHITE)
        poly(a, [(x - (w + 24) * s, y - (h0 + h) * s), (x + (w + 24) * s, y - (h0 + h) * s), (x + (w - 25) * s, y - (h0 + h + 30) * s), (x - (w - 25) * s, y - (h0 + h + 30) * s)], BROWN)


def saga_town(u, j):
    a = blank()
    q = 1.0 if j == 1 else seg(u, 0.4, 0.6)  # 町人の町
    w = 1.0 if j == 1 else seg(u, 0.03, 0.2)  # 武士の町
    if q > 0:
        poly(a, np.vstack([STEPS + (0, -95), [(1100, 1080), (-20, 1080)]]), mix(BROWN, BG, 0.35), q)
    inner = [(70, 1080), (70, 650), (240, 650), (240, 520), (400, 520), (400, 420), (580, 420), (580, 520), (740, 520), (740, 650), (910, 650), (910, 1080)]
    poly(a, inner, mix(WATER, BG, 0.1), w)
    castle(a, 490, 950, 1.0)
    put(a, 490, 995, "佐賀城", 84, WHITE)
    put(a, 490, 620, "武士の町", 120, WHITE, w)
    if j == 1:
        line(a, STEPS, CORAL, 30, halo=False)
        walkers(a, STEPS, u, 7)
        f = (u * 1.6) % 1  # 武士の町へ入ろうとして戻る人
        d = 130 * (1 - abs(2 * f - 1))
        person(a, 45 + d * 0.35, 880, 0.95, CORAL)
        cross(a, 160, 820, 46, CORAL, seg(u, 0.1, 0.25), 18)
        top(a, "武士の町を避けた", 130, CORAL, seg(u, 0.35, 0.5))
    else:
        put(a, 490, 288, "町人の町", 100, WHITE, q)
        for x, y in ((90, 545), (880, 545), (225, 418), (755, 418)):
            if q > 0:
                house(a, x, y + 12, 0.62 * q)
        if q > 0.5:
            walkers(a, STEPS + (0, 35), u, 7)
        for i in range(4):  # 武士の町の人
            if w > 0.5:
                person(a, 160 + 32 * math.sin(u * 7 + i) + (0, 105, 510, 625)[i], 800 + 20 * (i % 2), 0.8, ICE)
        ring(a, 490, 860, 190 + 8 * math.sin(u * 20), WHITE, 8)
        top(a, "城のまわりは？", 150)
    note(a, SKETCH, 60, 1046)
    return a


def saga(j, u):
    if j in (0, 3, 4):
        return saga_map(u, j)
    if j < 3:
        return saga_town(u, j)
    a = blank()  # 見た人への問い。直角に曲がる道
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
    p = np.array([(-20, 890), (300, 890), (300, 640), (620, 640), (620, 420), (1100, 420)], float)
    line(a, p, HIGH, 74, halo=False)
    for x, y in ((130, 800), (450, 560), (800, 640), (470, 880), (800, 880)):
        house(a, x, y, 0.95)
    f = 0.06 + 0.8 * u
    x, y = cut(p, 0, f)[-1]
    person(a, x, y + 22, 1.05, CORAL)
    ask(a, 200, 430, 240, WHITE, 1, u)
    top(a, "直角の角はある？", 145)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 塩田と武雄
SHIOTA = (130.0596, 33.1298)


@lru_cache(1)
def old_road():
    """塩田を通るもとの道。小田、塩田、嬉野を結んだ模式の線。塩田から西は塩田川の谷にそわせた。"""
    r_ = np.array(data()["water"]["塩田川"], float)
    r_ = r_[(r_[:, 0] > post("嬉野")[0] + 0.004) & (r_[:, 0] < SHIOTA[0] - 0.008)]
    r_ = r_[np.argsort(-r_[:, 0])] + (0, 0.0025)
    return smooth(np.vstack([[post("小田"), (130.112, 33.2145), (130.090, 33.2140), (130.074, 33.200), (130.064, 33.170), SHIOTA], r_[::6], [post("嬉野")]]), 260)


def shiota_map(u, j):
    cam = drift(fit(129.972, 33.086, 130.158, 33.232, (40, 250, 950, 950)), u, 0.04)
    a = ground("ow-shiota", cam)
    rivers(a, cam, "shiota")
    old, new = xy(cam, old_road()), xy(cam, way("new"))
    shio, roku = (xy(cam, np.array(data()["water"][n], float)) for n in ("塩田川", "六角川"))
    line(a, shio, WATER, 9, halo=False)
    line(a, roku, WATER, 9, halo=False)
    names = {"小田": (0, 90), "嬉野": (45, -20)}
    word = "点線は模式の線。道の位置は目安"
    if j == 0:
        line(a, old, MINT, 18, 1, DASH)
        line(a, new, CORAL, 28, grow(u, 0, 0.25))
        run(a, new, u, WHITE)
        top(a, "なぜ移した？", 170)
    elif j == 2:
        line(a, old, MINT, 26, grow(u, 0, 0.55), DASH)
        run(a, old, min(u / 0.55, 1) if u < 0.55 else (u - 0.55) / 0.45, WHITE)
        put(a, *(xy(cam, (130.105, 33.150))), "もとの道", 110, MINT, seg(u, 0.25, 0.4))
        top(a, "塩田を通る道", 160)
    elif j == 3:
        line(a, old, MINT, 22, 1, DASH)
        line(a, roku, ICE, 20, grow(u, 0, 0.4))
        k = np.hypot(*(old[:, None] - cut(roku, 0, 1)[None]).transpose(2, 0, 1))
        c = old[np.unravel_index(np.argmin(k), k.shape)[0]]
        pulse(a, c, u, CORAL, 62)
        run(a, old, 0.05 + 0.3 * u, WHITE, 0.04)
        pin(a, xy(cam, post("北方")), "北方", -38, -10, 100, WHITE, 1, 20)
        put(a, 30, 480, "六角川", 115, ICE, 1, "l")
        top(a, "川を渡るのが難点", 140, CORAL, seg(u, 0.35, 0.5))
    else:
        line(a, old, GREY, 14, 1, DASH)
        line(a, new, CORAL, 30, grow(u, 0, 0.5))
        if u > 0.5:
            run(a, new, (u - 0.5) / 0.5, WHITE)
        top(a, "1705年とされる", 150, CORAL, seg(u, 0.45, 0.6))
    if j != 3:
        pin(a, xy(cam, SHIOTA), "塩田", 45, 55, 110, MINT if j != 4 else GREY, 1, 24)
    if j in (0, 4):
        pin(a, xy(cam, post("塚崎")), "武雄", -45, -20, 110, WHITE, 1, 24)
    for n, (dx, dy) in names.items():
        pin(a, xy(cam, post(n)), n, dx, dy, 92, WHITE, 1, 20)
    note(a, word, 60, 1046)
    return a


def shiota(j, u):
    if j in (0, 2, 3, 4):
        return shiota_map(u, j)
    a = blank()
    if j == 1:  # 川ぞいの道に、水が 2 度あふれる
        k = 0.5 - 0.5 * math.cos(u * 4 * math.pi)
        y = 890 - 190 * k
        bank_ = [(0, 760), (560, 760), (680, 930), (1080, 930), (1080, 1080), (0, 1080)]
        poly(a, bank_, mix(BROWN, BG, 0.25))
        line(a, [(0, 760), (560, 760)], HIGH, 26, halo=False)
        for x in (90, 230):
            tree(a, x, 750, 1.5)
        b = a.copy()
        waves(b, y, u, WATER, 12)
        a[:] = np.round(a * 0.25 + b * 0.75).astype(np.uint8)
        person(a, 480 - 110 * k, 748, 1.1, CORAL)
        put(a, 800, 985, "塩田川", 105, WHITE)
        put(a, 60, 700 - 210, "塩田の道", 105, MINT, 1, "l")
        arrow(a, (840, 850), (840, 640), ICE, 24, max(0.4, k))
        top(a, "たびたびあふれた", 145, ICE)
    else:  # 見た人への問い。川ぞいの古い道と、丘を通る新しい道
        box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
        t = np.linspace(0, 1, 100)
        river = np.stack([-20 + 1120 * t, 900 + 45 * np.sin(t * 9 + 0.6)], 1)
        line(a, river, WATER, 110, halo=False)
        for i in range(6):
            x, y = cut(river, 0, max((u * 0.8 + i / 6) % 1, 0.01))[-1]
            line(a, [(x - 28, y), (x + 28, y)], ICE, 7, halo=False)
        line(a, river + (0, -110), GREY, 18, 1, DASH, False)
        new = np.stack([-20 + 1120 * t, 770 - 260 * np.sin(np.pi * t) ** 2], 1)
        line(a, new, CORAL, 34, halo=False)
        person(a, *cut(new, 0, 0.08 + 0.75 * u)[-1], 1.0)
        ask(a, 490, 690, 200, WHITE, 1, u)
        top(a, "付け替えた道は？", 145)
    note(a, SKETCH, 60, 1046)
    return a
