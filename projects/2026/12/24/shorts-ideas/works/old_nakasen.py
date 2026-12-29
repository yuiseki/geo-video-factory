"""埼玉の中山道の曲がり、木曽谷の 2 本目の道、熊野古道の伊勢路の分かれ道。根拠は projects/_ideas/old-nakasen/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from route_curves import smooth
from why_shapes import top

C_QUA = "日本第四紀学会「自然を楽しむハンドブック」"
C_CODH = "道：江戸主要街道データセット（CODH）"
C_LINE = f"{C_CODH} ／ {C_GSI}"
C_BOOK = "日本第四紀学会の本"
C_SHORT = "道：江戸主要街道データセット（CODH） ／ 地理院タイル"
C_KOKU = "國學院大學「古代東山道と神坂」"
C_JSCE = "土木学会「土木史研究」（1994年）"
C_TSUMA = "妻籠宿公式ウェブサイト"
C_TOGE = "日本地理学会 E-journal GEO（2026年）"
C_MIHAMA = "三重県御浜町「風伝峠」"
C_MAP = "東紀州地域振興公社の地図（2023年）"
S_CODH = "江戸時代の街道の線　江戸主要街道データセット（ROIS-DS人文学オープンデータ共同利用センター）を加工、CC BY 4.0 doi:10.20676/00000452"
S_POST = "宿場の位置　江戸宿場データセット（ROIS-DS人文学オープンデータ共同利用センター）、CC BY 4.0 doi:10.20676/00000477"
S_DEM = f"標高　{S_GSI}（標高タイル）を加工"
S_QKA = "東紀州地域振興公社「熊野古道伊勢路 南部」ルートマップ（2023年） https://qkamura.or.jp/cms/booklet/51260030/20260928205845.pdf"
ABOUT = "道の位置は目安"

WORKS = {
    "omiya-plateau": dict(
        title="埼玉の中山道は、なぜ細かく曲がっている？",
        sub="埼玉県 ｜ 江戸時代の中山道",
        head="なぜ細かく曲がる？",
        lines=[
            ("埼玉県の中山道は、浦和から桶川にかけて、なぜ、細かく曲がっている？", "埼玉の中山道は|なぜ細かく曲がる？", C_LINE),
            ("日本第四紀学会の本によると、細長い谷を、避けたからです。", "学会の本によると|細長い谷を避けた", f"{C_BOOK} ／ {C_SHORT}"),
            ("江戸時代の中山道は、大宮台地という、高い土地の上を通っていました。", "江戸時代の中山道は|大宮台地の上", f"{C_BOOK} ／ {C_SHORT}"),
            ("台地の上は、水害に遭いにくく、起伏もゆるやかで、歩きやすかったそうです。", "水害に遭いにくく|歩きやすい台地", f"{C_QUA} ／ 模式図"),
            ("でも、台地には谷が入りこんでいて、横切ると、上り下りが増えてしまいます。", "谷を横切ると|上り下りが増える", f"{C_BOOK} ／ {C_SHORT}"),
            ("だから中山道は、谷をよけながら、少しずつ曲がって進む、というわけです。", "谷をよけながら|少しずつ曲がる", f"{C_BOOK} ／ {C_SHORT}"),
            ("あなたの町の古い道も、谷をよけて、曲がっていませんか？", "あなたの町の古い道|谷をよけている？", SKETCH),
        ],
        basis=["1. 埼玉の中山道", "1. 埼玉の中山道 (ハンドブック「中山道のルートは，台地中の細長い谷を避けて，細かく曲がっている」)", "1. 埼玉の中山道 (ハンドブック「大宮台地と呼ばれる台地の上を通っています」)",
               "1. 埼玉の中山道 (ハンドブック「台地の上は水害に遭いにくい上に，緩やかな起伏なので歩きやすかった」)", "1. 埼玉の中山道 (ハンドブック「もし谷を横切ると高低差が生じる」)。断面は標高タイルと街道の線",
               "1. 埼玉の中山道 (ハンドブック「それを避けて道がつけられているのです」)", "見た人への問い"],
        note="理由を書いた資料は、1 人の研究者の説明 1 つだけなので、2 行目で「日本第四紀学会の本によると」と言う。本は浦和から桶川を約 30 km と書くが、線で測ると約 18 km なので、距離は言わない。題の似た「大宮」の新幹線の回 (route-curves) とは、公開日を離す。",
        description=f"""江戸時代の中山道は、埼玉県の浦和宿から桶川宿にかけて、細かく曲がりながら続いていました。

日本第四紀学会の「自然を楽しむハンドブック」は、中山道が大宮台地の上を通る理由を、水害に遭いにくく、起伏がゆるやかで歩きやすかったためと説明しています。さらに、台地には細長い谷が刻まれていて、谷を横切ると高低差が生じるので、谷を避けて細かく曲がっている、としています。この道は、中山道と呼ばれる前からあったと思われる、とも書かれています。

細長い地図は、曲がりが見えるように、横の幅を3倍に強調しました。断面は、街道の線と、浦和と桶川をまっすぐ結んだ線の標高を、標高タイルから測って描いた物です。高さを強調していて、盛り土など、人が変えた地形も含みます。道の位置は目安です。

出典・素材
日本第四紀学会「自然を楽しむハンドブック」 https://quaternary.jp/old/publication/handbook.pdf
{S_CODH}
{S_POST}
{S_DEM}""",
    ),
    "kiso-second-road": dict(
        title="古代の都は、なぜ木曽谷に2本目の道を開いた？",
        sub="岐阜県と長野県 ｜ 奈良時代の道",
        head="なぜ2本目の道？",
        lines=[
            ("古代のミヤコは、なぜ、キソダニに、2本目の道を開いた？", "古代の都はなぜ|木曽谷に2本目の道？", f"模式の線 ／ {C_GSI}"),
            ("もとからあったトウサンドウの、峠越えが、とても険しかったからです。", "もとの道、東山道は|峠がとても険しい", f"{C_JSCE} ／ {C_GSI}"),
            ("それが、美濃と信濃の境の、ミサカ峠。標高は、1569メートルです。", "美濃と信濃の境|神坂峠は1569m", f"{C_TOGE} ／ {C_GSI}"),
            ("歴史書のショクニホンギにも、道が険しく、行き来が大変だ、と書かれています。", "続日本紀の記録|行き来が大変な道", C_KOKU),
            ("そこで713年、キソダニを通るキソジが、開かれました。", "713年に開通|木曽谷の吉蘇路", f"{C_TSUMA} ／ {C_GSI}"),
            ("ミサカ峠の道も残り、平安時代には、ふもとの駅に、馬が30頭置かれました。", "峠の道も残った|ふもとの駅に馬30頭", f"{C_KOKU} ／ 模式図"),
            ("あなたの町にも、険しい峠をよける、もう1本の道が、ありますか？", "険しい峠をよける|もう1本の道はある？", SKETCH),
        ],
        basis=["2. 木曽谷の道", "2. 木曽谷の道 (土木史研究「きわめて険阻な道であったので、岐蘇路(木曽路)の開通が企てられた」)", "2. 木曽谷の道 (E-journal GEO「古代の神坂峠（1,569 m）」)",
               "2. 木曽谷の道 (國學院大學「径道険隘、往還艱難」)", "2. 木曽谷の道 (妻籠宿「和銅6年（713）である」)", "2. 木曽谷の道 (國學院大學「信濃国阿知の駅馬は30疋であり」、延喜式)", "見た人への問い"],
        note="江戸時代の中山道とは別の道。画面の 2 本は模式の線。「都が東山道を木曽へ移した」「木曽の道は楽だった」とは言わない (土木史研究は、木曽の道もまた険しかったと書く)。越後の情勢という別の理由は概要欄に書く。続日本紀の記事を和銅 7 年とする資料もある。",
        description=f"""奈良時代の713年、美濃と信濃を結ぶ「吉蘇路」が、木曽谷に開かれました。それまでの東山道は、標高1569mの神坂峠を越える険しい道で、歴史書の『続日本紀』にも、道が険しく行き来が難しい、と記されています。

理由は峠の険しさだけではなく、越後国の情勢の変化で、そこへの近道が要ったため、とする資料もあります。土木学会の論文は、木曽の道もまた険しかったと書いています。神坂峠の道はその後も使われ、平安時代の『延喜式』では、信濃側の阿知の駅に馬が30疋置かれていました。702年の「岐蘇山道」の記録を、同じ道と見るかどうかは、意見が分かれています。

地図の2本の線は、資料に出てくる地名を結んだ模式の線です。古代の道の正確な位置は分かっていません。江戸時代の中山道とは別の道です。峠の断面は、この模式の線の標高を、高さを強調して描きました。

出典・素材
土木学会「交通路の変遷について（その2）」土木史研究 第14号（1994年） https://www.jstage.jst.go.jp/article/journalhs1990/14/0/14_0_331/_pdf/-char/ja
國學院大學「補論2：古代東山道と神坂」 https://www2.kokugakuin.ac.jp/frontier/publication/h14-uno.html
妻籠宿公式ウェブサイト https://tsumago.jp/learn
神坂峠の標高　日本地理学会 E-journal GEO 21巻1号（2026年） https://www.jstage.jst.go.jp/article/ejgeo/21/1/21_56/_pdf
{S_DEM}""",
    ),
    "kumano-fork": dict(
        title="熊野古道の伊勢路は、なぜ花の窟で2本に分かれる？",
        sub="三重県と和歌山県 ｜ 昔のお参りの道",
        head="なぜ2本に分かれる？",
        lines=[
            ("熊野古道の伊勢路は、なぜ、ハナノイワヤで、2本に分かれる？", "熊野古道の伊勢路|なぜ2本に分かれる？", C_LINE),
            ("めざす神社が違うからです。海側は新宮へ、山側は本宮へ、向かいます。", "めざす神社が違う|速玉大社と本宮大社", f"{C_MIHAMA} ／ 道：CODH ／ 地理院タイル"),
            ("海側の道は、浜街道。七里御浜にそって、新宮まで、およそ22キロです。", "海側は浜街道|新宮まで約22km", f"{C_MAP} ／ 道：CODH ／ 地理院タイル"),
            ("山側の道は、本宮道。山の中を、最短距離で、直接、本宮へ向かいます。", "山側は本宮道|本宮へ最短で向かう", f"{C_MIHAMA} ／ 道：CODH ／ 地理院タイル"),
            ("そのかわり、峠が続きます。バンゼ峠の高さは、415メートル。", "そのかわり峠が続く|万才峠は415m", f"{C_MAP} ／ 模式図"),
            ("歩く人向けの地図では、ハナノイワヤから本宮まで、およそ49キロです。", "花の窟から本宮まで|歩いて約49km", f"{C_MAP} ／ 道：CODH ／ 地理院タイル"),
            ("あなたなら、平らな浜の道と、峠を越える道、どちらを歩きますか？", "浜の道と峠の道|どちらを歩く？", SKETCH),
        ],
        basis=["3. 熊野古道の伊勢路", "3. 熊野古道の伊勢路 (御浜町「熊野速玉大社が座す新宮へと向かう「浜街道」」「直接熊野本宮大社に向かう「本宮道」」)", "3. 熊野古道の伊勢路 (ルートマップの浜街道 北 10.3 km と南 11.4 km の合計 21.7 km)",
               "3. 熊野古道の伊勢路 (御浜町「内陸の山側を通って最短距離で直接熊野本宮大社に向かう」)", "3. 熊野古道の伊勢路 (ルートマップの標高: 横垣峠 305 m、風伝峠 257 m、万才峠 415 m)",
               "3. 熊野古道の伊勢路 (ルートマップの花の窟〜志古 35.9 km と志古〜本宮 13.5 km の合計 49.4 km)", "見た人への問い"],
        note="本宮道は江戸主要街道データセットに無いので、ルートマップの地名を結んだ模式の線。川の増水を避けたという説は、資料が無いので言わない。約 22 km と約 49 km は、いま歩く人向けの地図の値。",
        description=f"""伊勢神宮と熊野三山を結ぶ熊野古道の伊勢路は、三重県熊野市の花の窟で、2本に分かれます。行き先が違うためです。海側の「浜街道」は、七里御浜にそって、新宮の熊野速玉大社へ向かいます。山側の「本宮道」は、山の中を通って、最短距離で直接、熊野本宮大社へ向かいます。

約22kmと約49kmは、東紀州地域振興公社の歩く人向けの地図にある区間の長さを足した値です。昔の道の長さとは違うことがあります。峠の高さは、横垣峠305m、風伝峠257m、万才峠415mです。

地図の浜街道は、江戸時代の街道の線のデータです。本宮道は、地図に名前のある峠や集落を結んだ模式の線で、正確な位置ではありません。山側の道の高さの図は、峠の標高と距離から描いた模式図です。

出典・素材
三重県御浜町「熊野古道 伊勢路 風伝峠」（2024年） https://mihama-mie-townpromotion.jp/visit/1415
{S_QKA}
三重県教育委員会「熊野古道伊勢路のはなし・本宮道」 https://www.pref.mie.lg.jp/BUNKAZAI/HP/sekaiisan/4700000001.htm
本宮道の地名の位置　{S_OSM}
{S_CODH}
{S_DEM}""",
    ),
}

relief("on-kiso", 136.80, 34.90, 138.60, 36.55, high=2800)
relief("on-kumano", 135.66, 33.55, 136.26, 34.12, high=1200)


@lru_cache(1)
def paths():
    return json.loads((HERE / "out/data/on-paths.json").read_text())


@lru_cache(None)
def way(name):
    return np.array(paths()[name], float)


@lru_cache(None)
def soft(name):
    """模式の線。地名を結んで、角を丸める。"""
    p = way(name)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    q = np.stack([np.interp(np.linspace(0, d[-1], 400), d, p[:, i]) for i in (0, 1)], 1)
    for _ in range(60):
        q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return q


def grow(u, a, b):
    return 0.03 + 0.97 * seg(u, a, b)


# ---- 埼玉の中山道
STRETCH, KM = 3.0, 41.0  # 横の強調、縦 1 km の px
BW, BH = 1300, 1300


@lru_cache(1)
def axis():
    """浦和から桶川への向きと、それに直角の向き (km の平面)。"""
    o = way("omiya")[0]
    k = np.array([111.32 * math.cos(math.radians(35.93)), 110.95])
    e = (way("omiya")[-1] - o) * k
    n = np.hypot(*e)
    return o, k, e / n, n


def strip_xy(p):
    """経度と緯度を、細長い地図の下絵の座標へ。桶川が上、浦和が下。"""
    o, k, e, n = axis()
    q = (np.asarray(p, float).reshape(-1, 2) - o) * k
    return np.stack([610 + (q @ np.array([e[1], -e[0]])) * KM * STRETCH, 1120 - (q @ e) * KM], 1)


LOW, HILL = mix(WATER, BG, 0.25), mix(BROWN, BG, 0.2)


@lru_cache(1)
def strip_base():
    """高い所を茶、低い谷を青で塗った下絵。色は標高 9.5〜13.5 m の間で変わる。"""
    f = HERE / "out/data/on-strip.png"
    if not f.exists():
        o, k, e, n = axis()
        x, y = np.meshgrid((np.arange(BW) - 610) / KM / STRETCH, (1120 - np.arange(BH)) / KM)
        lon = o[0] + (x * e[1] + y * e[0]) / k[0]
        lat = o[1] + (-x * e[0] + y * e[1]) / k[1]
        g, glon, glat = Dem(13).grid(lon.min() - 0.01, lat.min() - 0.01, lon.max() + 0.01, lat.max() + 0.01)
        g = cv2.GaussianBlur(np.nan_to_num(g).astype(np.float32), (0, 0), 3)
        mx = np.interp(lon, glon, np.arange(len(glon))).astype(np.float32)
        my = np.interp(-lat, -glat, np.arange(len(glat))).astype(np.float32)
        h = cv2.remap(g, mx, my, cv2.INTER_LINEAR)
        q = np.clip((h - 9.5) / 4.0, 0, 1)[:, :, None]
        a = np.array(rgb(LOW)) * (1 - q) + np.array(rgb(HILL)) * q
        tmp = scratch(f)
        Image.fromarray(np.round(a).astype(np.uint8)).save(tmp)
        tmp.replace(f)
    return np.array(Image.open(f).convert("RGB"))


def strip(u, s=0.05):
    """細長い地図と、下絵から画面への変換。"""
    z = 1 + s * u
    m = np.float32([[z, 0, 490 - 610 * z], [0, z, 645 - 755 * z]])
    a = cv2.warpAffine(strip_base(), m, (1080, 1080), flags=cv2.INTER_LINEAR, borderValue=rgb(BG))
    return a, lambda p: strip_xy(p) * z + m[:, 2]


def omiya_strip(u, j):
    a, at = strip(u)
    p = at(way("omiya"))
    w, e = p[0], p[-1]
    if j != 1:
        line(a, [w, e], WHITE, 10, 1, DASH, False)
    line(a, p, CORAL, 26, grow(u, 0, 0.25) if j == 0 else 1)
    run(a, p, u if j == 0 else (u * 1.4) % 1, WHITE)
    t = paths()["towns"]
    for n in ("浦和", "桶川"):
        pin(a, at(t[n])[0], n, 50, 0, 92, WHITE, 1, 22)
    if j == 1:
        for x, y, q in ((255, 640, 0.15), (705, 560, 0.3)):
            put(a, x, y, "谷", 130, ICE, seg(u, q, q + 0.12))
        top(a, "細長い谷を避けた", 145, CORAL, seg(u, 0.4, 0.52))
    elif j == 5:
        top(a, "谷をよけて進む", 150, CORAL, seg(u, 0.15, 0.3))
        put(a, 235, 640, "谷", 120, ICE, 1)
        put(a, 725, 560, "谷", 120, ICE, 1)
    else:
        top(a, "なぜ曲がる？", 175)
    note(a, "横の幅を3倍に強調", 40, 1046)
    return a


PLAIN = fit(139.50, 35.825, 139.72, 36.035, (60, 240, 930, 1010))


@lru_cache(1)
def plain_base():
    """北が上の地図の下絵 (PLAIN のカメラで 1080 px)。色は細長い地図と同じで、標高 9.5〜13.5 m の間で変わる。"""
    f = HERE / "out/data/on-plain.png"
    if not f.exists():
        x0, y0 = xy(PLAIN, (139.40, 36.10))
        x1, y1 = xy(PLAIN, (139.85, 35.75))
        g, glon, glat = Dem(13).grid(139.38, 35.73, 139.87, 36.12)
        g = cv2.GaussianBlur(np.nan_to_num(g).astype(np.float32), (0, 0), 3)
        lon = 139.40 + (np.arange(1080) - x0) / (x1 - x0) * 0.45
        lat = 36.10 - (np.arange(1080) - y0) / (y1 - y0) * 0.35  # この範囲では、縦の伸びはほぼ一定
        mx, my = np.meshgrid(np.interp(lon, glon, np.arange(len(glon))), np.interp(-lat, -glat, np.arange(len(glat))))
        h = cv2.remap(g, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR)
        q = np.clip((h - 9.5) / 4.0, 0, 1)[:, :, None]
        tmp = scratch(f)
        Image.fromarray(np.round(np.array(rgb(LOW)) * (1 - q) + np.array(rgb(HILL)) * q).astype(np.uint8)).save(tmp)
        tmp.replace(f)
    return np.array(Image.open(f).convert("RGB"))


def omiya_map(u):
    z = 1.02 + 0.07 * u
    m = np.float32([[z, 0, 540 * (1 - z)], [0, z, 560 * (1 - z)]])
    a = cv2.warpAffine(plain_base(), m, (1080, 1080), flags=cv2.INTER_LINEAR, borderValue=rgb(BG), borderMode=cv2.BORDER_REPLICATE)
    at = lambda q: xy(PLAIN, q) * z + m[:, 2]  # noqa: E731
    p = at(way("omiya_long"))
    line(a, p, CORAL, 24, grow(u, 0, 0.35))
    if u > 0.35:
        run(a, p, (u - 0.35) / 0.65, WHITE)
    for n, dx in (("浦和", 45), ("大宮", 45), ("上尾", -45), ("桶川", 45)):
        pin(a, at(paths()["towns"][n]), n, dx, 0, 88, WHITE, 1, 20)
    put(a, 60, 800, "低い土地", 92, ICE, 1, "l")
    top(a, "大宮台地の上", 175, CORAL, seg(u, 0.25, 0.4))
    note(a, ABOUT, 60, 1046)
    return a


def omiya_flat(u):
    """台地と低地の模式図。"""
    a = blank()
    waves(a, 850 - 70 * seg(u, 0.1, 0.55), u * 0.8, WATER, 10)
    poly(a, [(180, 1080), (290, 560), (1080, 530), (1080, 1080)], mix(BROWN, BG, 0.2))
    line(a, [(290, 556), (1080, 526)], CORAL, 26, halo=False)
    for i in range(4):
        x = 330 + 620 * ((u * 0.6 + i / 4) % 1)
        person(a, x, 548 - (x - 290) * 30 / 790 - 5 * abs(math.sin(u * 30 + i)), 1.15, (WHITE, ICE)[i % 2])
    put(a, 640, 740, "台地の上", 130, WHITE)
    put(a, 30, 920, "低地", 84, WHITE, 1, "l")
    top(a, "水害に遭いにくい", 140, MINT, seg(u, 0.3, 0.45))
    note(a, SKETCH, 60, 1046)
    return a


@lru_cache(1)
def profiles():
    """街道の線と、両端をまっすぐ結んだ線の標高 (浦和から桶川へ)。"""
    f = HERE / "out/data/on-profiles.json"
    if not f.exists():
        r_ = way("omiya")
        _, k, _, _ = axis()
        d = np.r_[0, np.cumsum(np.hypot(*(np.diff(r_, axis=0) * k).T))]
        s = np.linspace(0, d[-1], 500)
        road = np.stack([np.interp(s, d, r_[:, i]) for i in (0, 1)], 1)
        chord = r_[0] + (r_[-1] - r_[0]) * np.linspace(0, 1, 500)[:, None]
        g, lon, lat = Dem(13).grid(139.50, 35.82, 139.72, 36.05)
        got = []
        for p in (road, chord):
            h = np.array([g[np.argmin(abs(lat - y)), np.argmin(abs(lon - x))] for x, y in p])
            got.append(np.convolve(np.pad(h, 6, "edge"), np.ones(13) / 13, "valid").tolist())
        f.write_text(json.dumps(got))
    return np.array(json.loads(f.read_text()))


def omiya_section(u):
    a = blank()
    road, chord = profiles()
    x = np.linspace(40, 960, 500)
    y = lambda h: 1010 - (h - 5) * 34  # noqa: E731
    r_, c = np.stack([x, y(road)], 1), np.stack([x, y(chord)], 1)
    poly(a, np.vstack([c, [(960, 1080), (40, 1080)]]), mix(BROWN, BG, 0.35))
    line(a, r_, CORAL, 18, 1, halo=False)
    line(a, c, WHITE, 18, grow(u, 0.0, 0.5), halo=False)
    i = int(np.argmax(road - chord))
    dot(a, *cut(c, 0, max(0.002, seg(u, 0.0, 0.5) if u < 0.5 else (u - 0.5) * 2))[-1], 24, WHITE)
    dot(a, *cut(r_, 0, max(0.002, (u * 1.2) % 1))[-1], 24, CORAL)
    k = seg(u, 0.4, 0.55)
    if k > 0:
        put(a, x[i] - 10, y(chord[i]) + 85, "谷", 120, ICE, k)
    put(a, 60, 330, "中山道", 105, CORAL, 1, "l")
    put(a, 60, 450, "まっすぐ結んだ線", 88, WHITE, 1, "l")
    top(a, "直線だと谷に下りる", 130, WHITE, seg(u, 0.4, 0.55))
    note(a, "標高の断面。高さを強調", 60, 1046)
    return a


def omiya_plateau(j, u):
    if j in (0, 1, 5):
        return omiya_strip(u, j)
    if j == 2:
        return omiya_map(u)
    if j == 3:
        return omiya_flat(u)
    if j == 4:
        return omiya_section(u)
    a = blank()  # 見た人への問い。谷の先をよける道
    box(a, 0, 230, 1080, 1080, mix(BROWN, BG, 0.3))
    for q in ([(330, 1080), (300, 860), (345, 690), (395, 690), (440, 860), (460, 1080)], [(660, 230), (690, 420), (735, 600), (780, 600), (820, 420), (850, 230)]):
        poly(a, smooth(q + q[:1])[4:-4], mix(WATER, BG, 0.2))
    road = smooth([(-20, 800), (180, 780), (300, 590), (470, 570), (620, 720), (800, 740), (900, 560), (1100, 520)])
    line(a, road, CORAL, 40, halo=False)
    person(a, *cut(road, 0, 0.08 + 0.8 * u)[-1], 1.2)
    put(a, 385, 940, "谷", 110, ICE)
    put(a, 755, 330, "谷", 110, ICE)
    ask(a, 180, 450, 260, WHITE, 1, u)
    top(a, "谷をよける道", 160)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 木曽谷の道
MISAKA = (137.6318, 35.4725)


def kiso_map(u, j):
    cam = drift(fit(137.30, 35.40, 138.12, 36.20, (40, 235, 940, 930)), u, 0.05)
    a = ground("on-kiso", cam)
    m, k = xy(cam, soft("misaka")), xy(cam, soft("kiso"))
    top_ = xy(cam, MISAKA)
    if j == 0:
        line(a, m, CORAL, 22, 1, DASH)
        line(a, k, MINT, 26, grow(u, 0.0, 0.4), DASH)
        run(a, m, u, WHITE)
        if u > 0.4:
            run(a, k, (u - 0.4) / 0.6, WHITE)
        put(a, 60, 520, "木曽谷", 125, MINT, 1, "l")
        put(a, 940, 800, "東山道", 110, CORAL, 1, "r")
        top(a, "なぜ2本目？", 180)
    elif j == 1:
        line(a, m, CORAL, 26, grow(u, 0.0, 0.5), DASH)
        if u > 0.5:
            run(a, m, (u - 0.5) * 2, WHITE)
        pulse(a, top_, u, WHITE, 60)
        put(a, 940, 690, "東山道", 120, CORAL, 1, "r")
        put(a, 270, 700, "険しい峠", 110, WHITE, seg(u, 0.2, 0.35))
        top(a, "峠が険しかった", 155, CORAL, seg(u, 0.4, 0.52))
    else:
        line(a, m, CORAL, 14, 1, DASH)
        line(a, k, MINT, 30, grow(u, 0.0, 0.5), DASH)
        if u > 0.5:
            run(a, k, (u - 0.5) * 2, WHITE)
        put(a, 60, 520, "吉蘇路", 130, MINT, seg(u, 0.2, 0.32), "l")
        put(a, 940, 800, "東山道", 100, CORAL, 1, "r")
        top(a, "713年", 210, MINT)
    note(a, "模式の線。道の位置は目安", 60, 1046)
    return a


@lru_cache(1)
def pass_section():
    """模式の線の、中津川から阿智までの標高。"""
    f = HERE / "out/data/on-misaka.json"
    if not f.exists():
        p = way("misaka")[:5]
        q = np.vstack([np.linspace(p[i], p[i + 1], 80) for i in range(4)])
        g, lon, lat = Dem(12).grid(137.40, 35.40, 137.80, 35.53)
        h = np.array([g[np.argmin(abs(lat - y)), np.argmin(abs(lon - x))] for x, y in q])
        s = np.r_[0, np.cumsum(np.hypot(*(np.diff(q, axis=0) * [90.7, 110.95]).T))]
        f.write_text(json.dumps([s.tolist(), h.tolist()]))
    return np.array(json.loads(f.read_text()))


def kiso_pass(u):
    a = blank()
    s, h = pass_section()
    i = int(np.argmin(np.hypot(*(np.vstack([np.linspace(way("misaka")[n], way("misaka")[n + 1], 80) for n in range(4)]) - MISAKA).T)))
    h = cv2.GaussianBlur(h.astype(np.float32).reshape(1, -1), (0, 0), 3).ravel()
    p = np.stack([20 + 1040 * s / s[-1], 1010 - h * 0.36], 1)
    poly(a, np.vstack([[(-5, 1080), (-5, p[0, 1])], p, [(1085, p[-1, 1]), (1085, 1080)]]), mix(GREEN, BG, 0.25))
    line(a, p, CORAL, 12, 1, DASH, False)
    f = 0.03 + (i / len(p) - 0.03) * seg(u, 0.0, 0.75)
    person(a, p[int(f * len(p))][0], p[int(f * len(p))][1], 0.9 + 0.04 * math.sin(u * 40))
    dot(a, *p[i], 20, WHITE)
    pulse(a, p[i], u, WHITE, 40)
    put(a, p[i][0], p[i][1] - 90, "神坂峠", 110, WHITE)
    put(a, 40, 930, "美濃", 100, WHITE, 1, "l")
    put(a, 940, 930, "信濃", 100, WHITE, 1, "r")
    number(a, u, 1569, "m", 130, 210, CORAL, form=".0f", end=0.45)
    note(a, "標高の断面。高さを強調", 60, 1046)
    return a


def kiso_book(u):
    a = blank()
    box(a, 110, 240, 870, 1000, HIGH)
    for x in (110, 490, 870):
        line(a, [(x, 240), (x, 1000)], GREY, 8, halo=False)
    for x, word, mean, q0 in ((680, "径道険隘", "道が険しい", 0.0), (300, "往還艱難", "行き来が大変", 0.3)):
        for i, c in enumerate(word):
            put(a, x, 340 + 145 * i, c, 140, WHITE, seg(u, q0 + 0.04 * i, q0 + 0.04 * i + 0.08) if q0 or i else 1)
        put(a, x, 935, mean, 60, CORAL, seg(u, q0 + 0.25, q0 + 0.35))
    x = 680 if u < 0.42 else 300  # 読んでいる所を示す線
    f = (u / 0.42) if u < 0.42 else (u - 0.42) / 0.58
    line(a, [(x + 100, 275), (x + 100, 275 + 590 * min(1, f))], CORAL, 12, halo=False)
    top(a, "続日本紀", 170)
    return a


def horse(a, x, y, s=1.0, color=BROWN, step=0.0):
    """右向きの馬。y は足もと。"""
    for i, dx in enumerate((-42, -28, 28, 42)):
        d = 9 * math.sin(step + i * 1.7)
        line(a, [(x + dx * s, y - 50 * s), (x + (dx + d) * s, y)], color, max(4, int(10 * s)), halo=False)
    poly(a, [(x - 55 * s, y - 88 * s), (x + 40 * s, y - 88 * s), (x + 70 * s, y - 140 * s), (x + 86 * s, y - 146 * s), (x + 118 * s, y - 112 * s), (x + 106 * s, y - 100 * s),
             (x + 82 * s, y - 108 * s), (x + 58 * s, y - 46 * s), (x - 52 * s, y - 42 * s)], color)  # fmt: skip
    line(a, [(x - 54 * s, y - 84 * s), (x - 76 * s, y - 40 * s)], color, max(4, int(9 * s)), halo=False)


def kiso_horses(u):
    a = blank()
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.4))
    n = 30 * seg(u, 0.05, 0.5)
    for i in range(30):
        if i < max(n, 1):
            horse(a, 105 + 150 * (i % 6), 510 + 118 * (i // 6), 0.68, BROWN if (i * 7) % 3 else GREY, u * 34 + i)
    put(a, 60, 315, "阿知の駅", 100, WHITE, 1, "l")
    number(a, u, 30, "頭", 125, 210, CORAL, start=0.05, end=0.5, pre="馬")
    note(a, SKETCH, 60, 1046)
    return a


def kiso_second_road(j, u):
    if j in (0, 1, 4):
        return kiso_map(u, j)
    if j == 2:
        return kiso_pass(u)
    if j == 3:
        return kiso_book(u)
    if j == 5:
        return kiso_horses(u)
    a = blank()  # 見た人への問い。峠を越える道と、よける道
    box(a, 0, 700, 1080, 1080, mix(GREEN, BG, 0.4))
    mountain(a, 520, 760, 760, 460, GREEN, True)
    over = np.array([(20, 800), (180, 725), (330, 545), (430, 440), (520, 330), (610, 440), (710, 545), (860, 725), (1060, 800)], float)
    by = smooth([(20, 800), (200, 900), (520, 945), (840, 900), (1060, 800)])
    line(a, over, CORAL, 20, 1, DASH, False)
    line(a, by, MINT, 34, halo=False)
    person(a, *cut(over, 0, 0.08 + 0.45 * u)[-1], 0.9)
    car(a, *(cut(by, 0, 0.05 + 0.85 * u)[-1] + (0, 14)), 0.95)
    ask(a, 860, 370, 240, WHITE, 1, u)
    top(a, "もう1本の道は？", 150)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 熊野古道の伊勢路
def spot(name):
    return paths()["hongu_names"][name]


HAYATAMA = (135.9835, 33.7325)


def kumano_map(u, j):
    near = j == 2
    cam = drift(fit(*((135.93, 33.71, 136.16, 33.91) if near else (135.735, 33.70, 136.165, 33.92)), (50, 270, 940, 1000)), u, 0.05)
    a = ground("on-kumano", cam)
    h, s, n = xy(cam, way("hama")), xy(cam, soft("hongu")), xy(cam, way("iseji"))
    f = xy(cam, spot("花の窟"))
    line(a, n, WHITE, 18)
    both = j in (0, 1)
    line(a, h, CORAL, 26 if j != 3 and j != 5 else 14, grow(u, 0.0, 0.3) if both else grow(u, 0, 0.5) if near else 1)
    if not near:
        line(a, s, MINT, 26, grow(u, 0.0, 0.3) if both else grow(u, 0, 0.5), DASH)
    if j == 0:
        run(a, h, u, WHITE)
        run(a, s, u, WHITE)
        pulse(a, f, u, WHITE, 52)
        put(a, 950, f[1] + 110, "花の窟", 110, WHITE, 1, "r")
        ask(a, 640, 760, 250, WHITE, 1, u)
        top(a, "なぜ2本に？", 180)
    elif j == 1:
        run(a, h, u, WHITE)
        run(a, s, u, WHITE)
        e, g = xy(cam, HAYATAMA), xy(cam, spot("熊野本宮大社"))
        pulse(a, e, u, CORAL, 46)
        pulse(a, g, u + 0.1, MINT, 46)
        dot(a, *e, 20, WHITE)
        dot(a, *g, 20, WHITE)
        put(a, e[0] - 55, e[1] + 25, "速玉大社", 105, CORAL, seg(u, 0.25, 0.37), "r")
        put(a, 40, g[1] - 110, "本宮大社", 105, MINT, seg(u, 0.55, 0.67), "l")
        top(a, "行き先が違う", 175)
    elif near:
        if u > 0.5:
            run(a, h, (u - 0.5) * 2, WHITE)
        pin(a, f, "花の窟", -50, 10, 105, WHITE, 1, 24)
        pin(a, xy(cam, HAYATAMA), "速玉大社", 45, -45, 100, WHITE, 1, 24)
        put(a, 930, 760, "七里御浜", 100, ICE, seg(u, 0.15, 0.28), "r")
        number(a, u, 22, "km", 130, 200, CORAL, pre="約", start=0.1, end=0.5)
    else:
        if u > 0.5:
            run(a, s, (u - 0.5) * 2, WHITE)
        g = xy(cam, spot("熊野本宮大社"))
        dot(a, *f, 22, WHITE)
        dot(a, *g, 22, WHITE)
        put(a, 40, g[1] - 110, "本宮大社", 100, WHITE, 1, "l")
        put(a, 950, f[1] + 110, "花の窟", 100, WHITE, 1, "r")
        if j == 3:
            put(a, 500, 815, "本宮道", 125, MINT, 1)
            top(a, "本宮へ最短", 180, MINT, seg(u, 0.35, 0.5))
        else:
            number(a, u, 49, "km", 130, 200, MINT, pre="約", start=0.1, end=0.5)
            q = xy(cam, spot("風伝峠"))
            for n_ in ("横垣峠", "風伝峠", "万才峠"):
                q = xy(cam, spot(n_))
                pulse(a, q, u, WHITE, 26)
            put(a, 500, 815, "峠が続く道", 105, WHITE, seg(u, 0.5, 0.62))
    note(a, ABOUT if near else "道の位置は目安。山側は模式の線", 60, 1046)
    return a


# 本宮道の高さ (花の窟からの km, m)。峠の値はルートマップの数字、間の低い所は図から読んだおよその値
CLIMB = [(0, 5), (5, 60), (8.4, 85), (10.3, 305), (13.8, 150), (16.2, 257), (20.5, 90), (22.7, 120), (25, 255), (28.6, 110), (31, 50), (35.9, 50), (40.3, 415), (45.7, 70), (49.4, 65)]


def kumano_climb(u):
    a = blank()
    c = np.array(CLIMB, float)
    t = np.linspace(0, 49.4, 300)
    h = np.interp(t, *c.T)
    x, y = lambda k: 45 + 900 * (1 - k / 49.4), lambda m: 930 - 1.15 * m  # 地図と同じく、花の窟が右
    p = np.stack([x(t), y(h)], 1)
    poly(a, np.vstack([[(x(0) + 200, 1080), (x(0) + 200, y(5))], p, [(-10, y(65)), (-10, 1080)]]), mix(GREEN, BG, 0.25))
    line(a, p, MINT, 20, grow(u, 0, 0.6), halo=False)
    f = max(0.02, seg(u, 0, 0.9))
    person(a, *cut(p, 0, f)[-1], 0.8 + 0.04 * math.sin(u * 40))
    for name, k, m, dx, dy, q in (("横垣峠", 10.3, 305, 90, -85, 0.1), ("風伝峠", 16.2, 257, -100, -125, 0.2), ("万才峠", 40.3, 415, 30, -120, 0.35)):
        g = seg(u, q, q + 0.1)
        if g > 0:
            put(a, x(k) + dx, y(m) + dy, name, 88, WHITE, g)
            dot(a, x(k), y(m), 14, WHITE)
    put(a, 30, 945, "本宮", 88, WHITE, 1, "l")
    put(a, 950, 1000, "花の窟", 88, WHITE, 1, "r")
    number(a, u, 415, "m", 125, 200, MINT, start=0.1, end=0.5)
    note(a, "模式図。高さを強調", 60, 1046)
    return a


def kumano_fork(j, u):
    if j == 4:
        return kumano_climb(u)
    if j < 6:
        return kumano_map(u, j)
    a = blank()  # 見た人への問い。浜の道と峠の道
    waves(a, 940, u, WATER, 12)
    poly(a, [(0, 790), (1080, 760), (1080, 900), (0, 960)], mix(BROWN, WHITE, 0.25))
    mountain(a, 270, 640, 560, 330, GREEN)
    mountain(a, 700, 640, 600, 300, mix(GREEN, BG, 0.25))
    over = np.array([(-10, 640), (230, 325), (310, 325), (480, 560), (680, 350), (730, 350), (990, 640), (1080, 640)], float)
    line(a, over, MINT, 18, 1, DASH, False)
    line(a, [(0, 868), (1080, 838)], CORAL, 22, halo=False)
    q = cut(over, 0, 0.1 + 0.75 * u)[-1]
    person(a, *q, 0.85, WHITE)
    x = 120 + 780 * u
    person(a, x, 868 - x * 30 / 1080, 1.1, WHITE)
    put(a, 60, 730, "峠の道", 92, MINT, 1, "l")
    put(a, 940, 940, "浜の道", 92, CORAL, 1, "r")
    top(a, "どちらを歩く？", 165)
    note(a, SKETCH, 60, 1046)
    return a
