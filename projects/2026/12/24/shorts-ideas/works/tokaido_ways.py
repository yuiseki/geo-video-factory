"""東海道の道すじの「なぜ」。根拠は projects/_ideas/tokaido-ways/README.md。線は同じ場所の trial/01_paths.py で取り出す。"""

from kit import *
from why_shapes import top

C_ROAD = "道：江戸主要街道データセット（CODH）"
C_TOKAIDO = f"{C_ROAD} ／ {C_GSI}"
C_PASS = f"道：{OSM}・CODH ／ 地理院タイル"
C_MUGEN = "日本建設業連合会"
C_FUJIEDA = "藤枝市の観光協会"
C_SHIZUOKA = "静岡市「明治のトンネル」"
C_BRIT = "ブリタニカ国際大百科事典"
C_FUJI = "富士市の博物館の紀要（2017年）"
C_HAMA = "浜松市「文化財情報 vol.13」"
C_NDL = "国立国会図書館「東海道の難所をめぐる」"
S_CODH = "東海道の線　江戸主要街道データセット（ROIS-DS人文学オープンデータ共同利用センター）を加工、CC BY 4.0 doi:10.20676/00000452"
S_POST = "宿場の位置　江戸宿場データセット（ROIS-DS人文学オープンデータ共同利用センター）、CC BY 4.0 doi:10.20676/00000477"
S_DEM = f"標高　{S_GSI}（標高タイル）を加工"
ABOUT = "道の位置は目安"

WORKS = {
    "utsunoya": dict(
        title="静岡県の宇津ノ谷峠には、なぜ時代の違う道とトンネルが何本も並ぶ？",
        sub="静岡県 ｜ 東海道の宇津ノ谷峠",
        head="なぜ道が何本も？",
        lines=[
            ("静岡県の宇津ノ谷峠には、なぜ、時代の違う道やトンネルが、何本も並んでいる？", "宇津ノ谷峠には|なぜ道が何本も？", C_PASS),
            ("東西を結ぶ大事な峠で、時代に合わせて、道を作り直してきたからです。", "東西を結ぶ峠の道|時代ごとに作り直し", f"{C_MUGEN} ／ 模式図"),
            ("1590年、豊臣秀吉の大軍には、細い山道では足りず、新しい道ができました。", "1590年 秀吉の大軍|山道では足りない", f"{C_MUGEN} ／ {C_PASS}"),
            ("明治9年には、日本で初めての、有料トンネルが開通しました。", "明治9年に開通|日本初の有料トンネル", f"{C_SHIZUOKA} ／ 模式図"),
            ("車が増えると、トンネルは低く、長くなります。昭和34年には、844メートル。", "車の時代のトンネル|低く、長く、844m", f"{C_FUJIEDA} ／ {C_MUGEN} ／ 模式図"),
            ("平成のトンネルは、881メートル。峠には、道が6本、トンネルが4本残りました。", "残る道は6本|トンネルは4本", f"{C_FUJIEDA} ／ {C_PASS}"),
            ("あなたの町にも、古い道と新しい道が、並んでいる場所はありますか？", "古い道と新しい道|並ぶ場所はある？", SKETCH),
        ],
        basis=["1. 宇津ノ谷峠", "1. 宇津ノ谷峠 (MUGEN「古くから日本の東西を結ぶ要衝」「時代の発展にあわせ道がつくられてきた」)", "1. 宇津ノ谷峠 (MUGEN「蔦の細道では大軍の進行に不足として、峠の北側に新しく道がつくられた」)",
               "1. 宇津ノ谷峠 (静岡市「日本初の有料トンネルとして開通」、明治9年)", "1. 宇津ノ谷峠 (藤枝市の観光協会「交通の増大に対応するため」「標高の低い位置に建設」、MUGEN 昭和34年 844m)",
               "1. 宇津ノ谷峠 (藤枝市の観光協会「主要な道路６本と４つのトンネルが現存」、MUGEN 平成7年 881m)", "見た人への問い"],
        note="1930 年開通のトンネルは、資料で「大正のトンネル」とも「昭和第一トンネル」とも呼ばれるので、画面では年で書く。蔦の細道の始まりの年代は言わない。",
        description=f"""静岡市と藤枝市の境にある宇津ノ谷峠には、時代の違う6本の道と、4本のトンネルが残っています。日本の東西を結ぶ大事な峠で、時代の必要に合わせて、道が作り直されてきました。

1590年、豊臣秀吉の小田原攻めのとき、それまでの「蔦の細道」では大軍が通るのに足りず、峠の北側に新しい道が作られました。1876年（明治9年）には、日本初の有料トンネルが開通しました。その後、自動車の時代と交通の増え方に合わせて、1930年、1959年、1995年にトンネルが開通しました。長さは順に227m、844m、881mです。

地図の道の位置は目安です。山の断面は模式図で、トンネルの長さや高さの比は、実際とは違います。

出典・素材
日本建設業連合会中部支部『MUGEN』vol.18「宇津ノ谷峠」 https://www.nikkenren.com/about/pdf/tyuubu/Mugen2015_vol.18.pdf
藤枝市の観光協会「宇津ノ谷峠」 https://fujieda.gr.jp/wp-content/themes/fkanko/img/pamphlet/utsunoya-touge.pdf
静岡市「宇津ノ谷集落／明治のトンネル」 https://www.city.shizuoka.lg.jp/s5984/s005526.html
峠の道とトンネルの線　{S_OSM}
{S_CODH}
{S_DEM}""",
    ),
    "ukishima": dict(
        title="東海道は、沼津から吉原にかけて、なぜ海ぞいの砂丘の上を通る？",
        sub="静岡県 ｜ 東海道の沼津から吉原",
        head="なぜ砂丘の上を？",
        lines=[
            ("東海道は、沼津から吉原にかけて、なぜ、海ぞいの砂丘の上を通る？", "沼津から吉原の道|なぜ砂丘の上？", C_TOKAIDO),
            ("道のすぐ北に、低い湿地が広がっていて、そこを避けたからです。", "北には低い湿地|そこを避けた", f"{C_BRIT} ／ 道：CODH ／ 地理院タイル"),
            ("湿地の名前は、浮島ヶ原。東西におよそ15キロ、南北は平均2.5キロです。", "湿地は浮島ヶ原|東西に約15km", f"{C_FUJI} ／ 道：CODH ／ 地理院タイル"),
            ("浮島ヶ原の高さは、平均で、海抜5メートル以下。砂丘のほうが、高い場所です。", "湿地は海抜5m以下|砂丘のほうが高い", f"{C_FUJI} ／ {C_GSI}"),
            ("湿地の北の、山のすそにも、ネガタ街道という、別の古い道がありました。", "北の山すそにも道|根方街道", f"{C_BRIT} ／ 道：CODH ／ 地理院タイル"),
            ("南の砂丘に東海道、北の山すそにネガタ街道。湿地は、2つの道の間でした。", "砂丘と山すその道|湿地はその間", f"{C_BRIT} ／ {C_GSI}"),
            ("あなたの町の古い道は、高い所と低い所、どちらを通っていますか？", "あなたの町の古い道|高い所？ 低い所？", SKETCH),
        ],
        basis=["2. 浮島ヶ原", "2. 浮島ヶ原 (ブリタニカ「東海道は南の砂丘上を通り低湿地を避けていた」)", "2. 浮島ヶ原 (紀要「東西約 15㎞、南北平均約 2.5㎞」)",
               "2. 浮島ヶ原 (紀要「海抜平均 5 ｍ以下の低湿地」、砂丘の高さは標高タイルの断面)", "2. 浮島ヶ原 (ブリタニカ「愛鷹山麓に沿う根方街道が東西の交通路」)", "2. 浮島ヶ原 (ブリタニカ、標高タイルの断面)", "見た人への問い"],
        note="理由を書いた資料は百科事典の 1 件。三島から沼津の区間は含めない。高潮の話はしない。",
        description=f"""江戸時代の東海道は、沼津から吉原にかけて、駿河湾にそった砂丘の上を通っていました。すぐ北に浮島ヶ原という低い湿地が広がっていて、東海道はその湿地を避けていた、と百科事典に書かれています。

浮島ヶ原の低地は、東西に約15km、南北に平均約2.5km、高さは平均で海抜5m以下です。湿地の北の、愛鷹山の山すそには、根方街道という別の道がありました。

地図の東海道の位置は目安です。湿地の範囲と根方街道の線は、標高から描いた目安で、正確な位置ではありません。断面は、沼津市と富士市の間の1か所の標高を、高さを強調して描きました。盛り土など、人が変えた地形も含みます。

出典・素材
ブリタニカ国際大百科事典 小項目事典「浮島ヶ原」（コトバンク） https://kotobank.jp/word/%E6%B5%AE%E5%B3%B6%E3%83%B6%E5%8E%9F-34354
藤村翔「浮島沼西岸・沖田遺跡の調査からみた湖沼利用の推移」（富士市の博物館の紀要、2017年） https://museum.city.fuji.shizuoka.jp/report/fujimura%20kiyou2017.pdf
{S_CODH}
{S_POST}
{S_DEM}""",
    ),
    "hime": dict(
        title="1707年の大地震の後、大名行列はなぜ浜名湖の北の道へ押し寄せた？",
        sub="静岡県と愛知県 ｜ 東海道と姫街道",
        head="なぜ北の道へ？",
        lines=[
            ("1707年の大地震の後、大名行列は、なぜ、浜名湖の北の道へ押し寄せた？", "1707年の大地震の後|なぜ北の道へ？", f"道：CODH・{OSM} ／ {C_GSI}"),
            ("津波で、東海道のアライの宿場が、被害を受けたからです。", "津波で東海道の|新居宿が被害", f"{C_HAMA} ／ {C_GSI}"),
            ("東海道は、浜名湖の南で、今切の渡しという船に乗り、アライへ渡る道でした。", "今切の渡しで船に|渡った先が新居", f"{C_NDL} ／ {C_GSI}"),
            ("湖の北には、姫街道という別の道がありました。見付から御油まで、北の岸を回ります。", "北には姫街道|見付から御油まで", f"{C_HAMA} ／ {C_GSI}"),
            ("地震の前、姫街道を使う人は、少なくなっていました。", "地震の前の姫街道|使う人は減っていた", f"{C_HAMA} ／ {C_GSI}"),
            ("ところが、地震の後は、大名行列をはじめ、多くの人が、一挙に姫街道へ押し寄せました。", "地震の後は一挙に|大名行列も北へ", f"{C_HAMA} ／ {C_GSI}"),
            ("あなたの町の近くにも、昔の人が選んだ、もう1つの道がありますか？", "あなたの町にも|もう1つの道はある？", SKETCH),
        ],
        basis=["3. 姫街道", "3. 姫街道 (浜松市「津波によって新居宿が被害を受けると」)", "3. 姫街道 (国立国会図書館「船に乗るも馬鹿乗らぬも馬鹿」といわれた今切の渡し)",
               "3. 姫街道 (浜松市「見付宿から御油宿まで、浜名湖の北岸を迂回する東海道の脇往還」)", "3. 姫街道 (浜松市「東海道の往来が盛んとなると、本坂通の利用者は少なくなっていきました」)", "3. 姫街道 (浜松市「大名行列を始め多くの人々が一挙に本坂通に押し寄せ」)", "見た人への問い"],
        note="「女性が関所を避けたから」とは言わない (気賀にも関所がある)。名前の由来には触れない。津波の被害は、資料にある「新居宿が被害を受けた」までを言い、被害の大きさは言わない。",
        description=f"""1707年（宝永4年）の大地震の後、東海道を通っていた大名行列などが、浜名湖の北を回る道へ一挙に押し寄せました。津波で、東海道の新居宿（静岡県湖西市）が被害を受けたためです。

東海道は、浜名湖の南で「今切の渡し」という船に乗り、舞阪から新居へ渡る道でした。浜名湖の北には、見付宿（静岡県磐田市）から御油宿（愛知県豊川市）まで、北の岸を回る別の道がありました。本坂通とも呼ばれ、姫街道という名前で呼び始めたのは、幕末ごろからといわれています。浜松市の資料によると、渡しの船が安定して東海道の行き来が盛んになると、この道を使う人は少なくなっていました。地震の後、人びとが押し寄せ、その後しばらくはにぎわったといいます。

地図の道の位置は目安です。姫街道の線は、地図で「姫街道」と名前の付いた道をつなぎ、名前の無い区間は近くの道で補いました。

出典・素材
浜松市「文化財情報 vol.13」 https://www.city.hamamatsu.shizuoka.jp/bunkazai/info/info_13.html
国立国会図書館「東海道の難所をめぐる」 https://www.ndl.go.jp/landmarks/column/tokaido
姫街道の線と湖の形　{S_OSM}
{S_CODH}
{S_POST}
{S_DEM}""",
    ),
}

relief("tw-utsunoya", 138.270, 34.905, 138.338, 34.965, zoom=14, high=500)
relief("tw-ukishima", 138.56, 34.98, 138.98, 35.30, zoom=13, high=1000)
relief("tw-hime", 137.18, 34.50, 137.99, 35.05, zoom=12, high=700)


@lru_cache(1)
def paths():
    return json.loads((HERE / "out/data/tw-paths.json").read_text())


@lru_cache(None)
def way(name):
    return np.array(paths()[name], float)


def post(name):
    return np.array(paths()["posts"][name], float)


def part(p, a, b):
    """線のうち、2 つの宿場のいちばん近い点の間だけ (a から b の向き)。"""
    i, j = (int(np.argmin(np.hypot(*(p - post(n)).T))) for n in (a, b))
    return p[i : j + 1] if i <= j else p[j : i + 1][::-1]


def grow(u, a, b):
    return 0.03 + 0.97 * seg(u, a, b)


# ---- 宇津ノ谷峠
def pass_lines():
    """6 本の道 (名前, 線の列, 色)。古い順。"""
    d = paths()
    old = way("utsunoya")
    tunnels = sorted((q for q in d["route1"] if q[0][1] > 34.925 and q[-1][1] > 34.925), key=len)
    assert len(tunnels) == 2, len(tunnels)
    return [np.array(d["tsuta"][0]), old, np.array(d["meiji"][0]), np.array(d["taisho"][0]), *(np.array(t) for t in tunnels)]


def pass_map(u, s=0.05):
    cam = drift(fit(138.2965, 34.9235, 138.3145, 34.9405, (40, 230, 960, 1060)), u, s)
    return cam, ground("tw-utsunoya", cam)


CX = 490  # 断面の真ん中
LEVEL = [(300, 480, "1876年"), (420, 600, "1930年"), (760, 780, "1959年"), (900, 930, "1995年")]  # 画面の幅、画面の高さ、開通。長さの比は実際と違う


def section_hill(a):
    y = np.linspace(330, 1080, 60)
    half = list(zip(np.interp(y, [330, 360, *(v[1] for v in LEVEL), 1080], [0, 60, *(v[0] / 2 for v in LEVEL), 560]), y))
    poly(a, [(CX + x, y) for x, y in half] + [(CX - x, y) for x, y in half[::-1]], mix(GREEN, BG, 0.25))
    return np.array([(CX - x, y) for x, y in half[::-1]] + [(CX + x, y) for x, y in half[1:]], float)


def bore(a, i, color, q=1.0):
    m, y, _ = LEVEL[i]
    p = np.array([(CX - m / 2, y), (CX + m / 2, y)], float)
    line(a, p, BG, 46, 1, halo=False)
    line(a, p, color, 30, max(q, 0.02), halo=False)
    return p


def utsunoya(j, u):
    if j in (0, 2, 5):
        cam, a = pass_map(u)
        w = [xy(cam, p) for p in pass_lines()]
        if j == 0:
            for i, p in enumerate(w):
                line(a, p, MINT if i < 2 else CORAL, 14 if i < 2 else 24, grow(u, 0.0, 0.25 + 0.06 * i))
            run(a, w[1], u, WHITE)
            run(a, w[4], (u * 1.7) % 1, WHITE, 0.15)
            top(a, "なぜ何本も？", 170)
        elif j == 2:
            line(a, w[0], GREY, 16, 1, DASH, False)
            line(a, w[1], MINT, 26, grow(u, 0.3, 0.65))
            put(a, w[0][len(w[0]) // 2][0] + 20, w[0][:, 1].mean() + 60, "細い山道", 84, WHITE, 1)
            put(a, 300, 440, "新しい道", 96, MINT, seg(u, 0.45, 0.6))
            if u > 0.5:
                f = (u - 0.5) / 0.5
                for i in range(14):  # 新しい道を進む大軍
                    g = f * 1.0 - 0.028 * i
                    if g > 0:
                        dot(a, *cut(w[1], 0, max(g, 0.002))[-1], 15, WHITE, 3)
            else:
                run(a, w[0], u * 2, WHITE, 0.1)
            top(a, "1590年", 190)
        else:
            for i, p in enumerate(w):
                q = seg(u, 0.05 + 0.09 * i, 0.13 + 0.09 * i)
                if q > 0:
                    line(a, p, MINT if i < 2 else CORAL, 16 if i < 2 else 26, q)
            n = min(6, 1 + int(max(0, u - 0.05) / 0.09))
            put(a, 60, 130, f"道{n}本", 150, MINT, 1, "l")
            put(a, 60, 290, "トンネル4本", 104, CORAL, seg(u, 0.55, 0.68), "l")
            if u > 0.6:
                run(a, w[5], (u - 0.6) / 0.4, WHITE, 0.15)
        note(a, ABOUT, 60, 1046)
        return a
    if j in (1, 4):
        a = blank()
        skin = section_hill(a)
        if j == 1:
            line(a, skin, MINT, 18, grow(u, 0.0, 0.3), halo=False)
            for i, (m, y, name) in enumerate(LEVEL):
                q = seg(u, 0.25 + 0.13 * i, 0.38 + 0.13 * i)
                if q > 0:
                    p = bore(a, i, CORAL, q)
                    if i < 2:
                        put(a, CX + m / 2 + 50, y - 5, name, 92, WHITE, q, "l")
                    else:
                        put(a, CX, y - 68, name, 92, WHITE, q)
                    run(a, p, (u * 2 + 0.2 * i) % 1, WHITE, 0.15)
            top(a, "時代ごとに作り直し", 105)
        else:
            line(a, skin, HIGH, 10, halo=False)
            bore(a, 0, GREY)
            bore(a, 1, GREY)
            put(a, CX + 240, 600, "227m", 105, WHITE, 1, "l")
            p = bore(a, 2, CORAL, grow(u, 0.15, 0.5))
            f = seg(u, 0.5, 1.0)
            car(a, *(p[0] + (p[1] - p[0]) * (0.08 + 0.84 * f) + (0, 22)), 0.55, WHITE)
            arrow(a, (CX - 330, 420), (CX - 330, 640), WHITE, 18, seg(u, 0.05, 0.3))
            number(a, u, 844, "m", 125, 200, CORAL, start=0.15, end=0.5)
        note(a, "模式図。長さの比は実際と違う", 60, 1046)
        return a
    if j == 3:
        a = blank()
        poly(a, [(0, 1080), (0, 560), (200, 360), (490, 250), (800, 380), (1080, 600), (1080, 1080)], mix(GREEN, BG, 0.25))
        box(a, 0, 940, 1080, 1080, mix(BROWN, BG, 0.3))
        t = np.linspace(math.pi, 2 * math.pi, 60)
        for r_, c in ((300, CORAL), (230, BG)):  # れんがの口
            arch = np.stack([490 + r_ * np.cos(t), 700 + r_ * np.sin(t)], 1)
            poly(a, np.vstack([arch, [(490 + r_, 940), (490 - r_, 940)]]), mix(c, BG, 0.2) if c == CORAL else c)
        for k in range(1, 14):
            t0 = math.pi * (1 + k / 14)
            line(a, [(490 + 232 * math.cos(t0), 700 + 232 * math.sin(t0)), (490 + 298 * math.cos(t0), 700 + 298 * math.sin(t0))], BG, 5, halo=False)
        f = seg(u, 0.0, 1.0)
        for i in range(4):  # 奥へ歩く人。遠いほど小さい
            g = (f * 1.1 + i / 4) % 1
            s = 1.7 - 1.25 * g
            person(a, 490 + (150 - 90 * i) * (1 - g), 1010 - 230 * g, s, mix(WHITE, BG, 0.55 * g))
        k = seg(u, 0.35, 0.5)
        if k > 0:  # 通行料の硬貨
            dot(a, 170, 700 - 14 * math.sin(u * 20), 92 * k, BROWN, 6)
            put(a, 170, 700 - 14 * math.sin(u * 20), "有料", 84, WHITE, k)
        top(a, "日本初の有料", 150, CORAL, seg(u, 0.15, 0.3))
        note(a, SKETCH, 60, 1046)
        return a
    a = blank()
    box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
    t = np.linspace(0, 1, 100)
    old = np.stack([40 + 1000 * t, 560 + 110 * np.sin(t * 15)], 1)
    new = np.array([(40, 860), (1040, 860)], float)
    line(a, old, BROWN, 30, halo=False)
    line(a, new, HIGH, 60, halo=False)
    line(a, new, GREY, 8, 1, DASH, False)
    x, y = cut(old, 0, 0.05 + 0.6 * u)[-1]
    person(a, x, y, 0.95)
    car(a, 100 + 860 * ((u * 1.5) % 1), 866, 1.1)
    ask(a, 820, 380, 250, WHITE, seg(u, 0.2, 0.35), u)
    top(a, "古い道と新しい道", 120)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 浮島ヶ原
@lru_cache(1)
def lowland():
    """東海道の北の低い土地の輪と、北の山すそ (標高 12 m に届く所) の線。標高タイルから取った目安。"""
    saved = HERE / "out/data/tw-lowland.json"
    if not saved.exists():
        g, lon, lat = Dem(13).grid(138.68, 35.09, 138.87, 35.21)
        road = way("ukishima")
        road = road[np.argsort(road[:, 0])]
        south, north = [], []
        for x in np.arange(138.700, 138.8451, 0.003):
            i = int(np.argmin(np.abs(lon - x)))
            y = float(np.interp(x, road[:, 0], road[:, 1]))
            c = np.nanmedian(g[:, max(i - 8, 0) : i + 9], 1)
            k = (lat > y + 0.008) & (c > 12)
            south.append((float(x), y + 0.0028))
            north.append((float(x), float(lat[k].min())))
        n = np.array(north)
        n[:, 1] = np.convolve(np.pad(n[:, 1], 3, "edge"), np.ones(7) / 7, "valid")
        # 断面: 東経 138.74 度のまわり、東西約 700 m の中央の値。海岸から北へ
        i = np.abs(lon - 138.74) < 0.004
        y0 = float(np.interp(138.74, road[:, 0], road[:, 1]))
        ys = np.arange(y0 - 0.010, y0 + 0.0341, 0.0004)
        prof = [float(np.nan_to_num(np.nanmedian(np.where(np.isnan(b := g[np.abs(lat - y) < 0.0003][:, i]), 0, b)))) for y in ys]
        saved.write_text(json.dumps(dict(south=south, north=n.tolist(), section=[[float((y - y0) * 110.95), h] for y, h in zip(ys, prof)])))
    d = json.loads(saved.read_text())
    return {k: np.array(v) for k, v in d.items()}


def shore_map(u, wet=0.0, road_q=1.0, s=0.05):
    cam = drift(fit(138.665, 35.06, 138.885, 35.225, (40, 260, 950, 1000)), u, s)
    a = ground("tw-ukishima", cam)
    d = lowland()
    if wet > 0:
        poly(a, xy(cam, np.vstack([d["south"], d["north"][::-1]])), WATER, wet)
    p = xy(cam, part(way("ukishima"), "沼津", "吉原"))
    line(a, p, CORAL, 26, road_q)
    for n, dx, dy in (("沼津", 0, 80), ("原", 0, 80), ("吉原", 0, -80)):
        pin(a, xy(cam, post(n)), n, dx, dy, 100, WHITE, 1, 22)
    return cam, a, p


def shore_section(u, j):
    """標高タイルの断面。横は約 4.9 km、縦は 1 m を 15 px に強調。"""
    a = blank()
    sec = lowland()["section"]
    x = 30 + (sec[:, 0] - sec[0, 0]) / (sec[-1, 0] - sec[0, 0]) * 1050
    y0, k = 900, 15.0
    y = y0 - np.minimum(sec[:, 1], 45) * k
    waves(a, y0, u, WATER, 10)
    land_ = sec[:, 1] > 0.3
    i0 = int(np.argmax(land_))
    poly(a, np.vstack([[(x[i0] - 30, 1080)], np.stack([x[i0:], y[i0:]], 1), [(x[-1], 1080)]]), mix(BROWN, BG, 0.25))
    at = lambda d: np.array([np.interp(d, sec[:, 0], x), np.interp(d, sec[:, 0], y)])  # noqa: E731
    near = np.where(np.abs(sec[:, 0]) < 0.35)[0]
    dune = np.array([x[near][np.argmax(sec[near, 1])], y[near].min()])
    wet = (sec[:, 0] > 0.35) & (sec[:, 0] < 1.8)
    line(a, np.stack([x[wet], y[wet] - 8], 1), ICE, 22, grow(u, 0.0, 0.35), halo=False)
    for i, q in enumerate(np.stack([x[wet], y[wet]], 1)[2::5]):  # 湿地のあし
        sway = 9 * math.sin(u * 20 + i)
        line(a, [q - (0, 12), q + (sway, -62)], GREEN, 7, halo=False)
    person(a, dune[0], dune[1] - 2, 0.62 + 0.02 * math.sin(u * 22), CORAL)
    return a, at, dune


def ukishima(j, u):
    if j == 0:
        cam, a, p = shore_map(u, 0, grow(u, 0, 0.2))
        run(a, p, u, WHITE)
        top(a, "なぜ海ぞいに？", 160)
        put(a, 270, 900, "駿河湾", 96, ICE)
    elif j == 1:
        cam, a, p = shore_map(u, 0.85 * seg(u, 0.05, 0.35))
        run(a, p, u, WHITE)
        put(a, *(xy(cam, (138.770, 35.148))), "低い湿地", 105, WHITE, seg(u, 0.25, 0.4))
        top(a, "湿地を避けた", 165, CORAL, seg(u, 0.5, 0.65))
    elif j == 2:
        cam, a, p = shore_map(u, 0.85)
        d = lowland()
        lo, hi = xy(cam, d["south"]), xy(cam, d["north"])
        c = (lo[len(lo) // 2] + hi[len(hi) // 2]) / 2
        q = seg(u, 0.25, 0.5)
        mid = lambda i: (lo[i] + hi[i]) / 2  # noqa: E731
        arrow(a, c, mid(2), WHITE, 13, q)
        arrow(a, c, mid(-3), WHITE, 13, q)
        number(a, u, 15, "km", 130, 160, WHITE, pre="約", start=0.2, end=0.5, x=290)
        put(a, 930, 135, "浮島ヶ原", 88, ICE, 1, "r")
        run(a, p, u, WHITE)
    elif j == 4:
        cam, a, p = shore_map(u, 0.85)
        n = xy(cam, lowland()["north"])
        line(a, n[::-1], MINT, 24, grow(u, 0.25, 0.65), DASH)
        put(a, 520, float(n[:, 1].mean()) - 130, "根方街道", 115, MINT, seg(u, 0.4, 0.55))
        run(a, p, u, WHITE)
        top(a, "北にも古い道", 160)
    if j in (0, 1, 2, 4):
        note(a, ABOUT if j == 0 else "道と湿地の範囲は目安", 60, 1046)
        return a
    if j == 3:
        a, at, dune = shore_section(u, j)
        put(a, dune[0] + 10, dune[1] - 150, "砂丘", 100, CORAL, 1)
        put(a, at(1.1)[0], at(1.1)[1] - 130, "湿地", 100, ICE, seg(u, 0.1, 0.25))
        put(a, 50, 948, "海", 84, WHITE, 1, "l")
        put(a, at(1.1)[0] + 50, 935, "海抜5m以下", 100, WHITE, seg(u, 0.3, 0.45))
        top(a, "砂丘のほうが高い", 120, CORAL, seg(u, 0.55, 0.7))
        note(a, "標高の断面。高さを強調", 60, 1046)
        return a
    if j == 5:
        a, at, dune = shore_section(u, j)
        q = seg(u, 0.3, 0.45)
        foot = at(2.05)
        if q > 0:
            person(a, foot[0], foot[1], 0.62 * q, MINT)
        put(a, dune[0] + 30, dune[1] - 160, "東海道", 100, CORAL, 1)
        put(a, foot[0] + 0, foot[1] - 210, "根方街道", 100, MINT, q)
        put(a, at(1.1)[0], 935, "湿地", 100, ICE, seg(u, 0.55, 0.7))
        put(a, 50, 948, "海", 84, WHITE, 1, "l")
        top(a, "湿地をはさむ2本", 120)
        note(a, "標高の断面。高さを強調、道の位置は目安", 60, 1046)
        return a
    a = blank()  # 見た人への問い。高い道と低い道
    t = np.linspace(0, 1, 90)
    hi = np.stack([1080 * t, 620 - 90 * np.sin(np.pi * t)], 1)
    poly(a, np.vstack([hi, [(1080, 1080), (0, 1080)]]), mix(GREEN, BG, 0.3))
    waves(a, 900, u, WATER, 12)
    low = np.array([(0, 870), (1080, 870)], float)
    line(a, low, HIGH, 34, halo=False)
    line(a, hi, CORAL, 30, halo=False)
    f = 0.06 + 0.8 * u
    person(a, *cut(hi, 0, f)[-1], 1.0)
    person(a, *cut(low, 0, 0.9 - 0.5 * u)[-1], 1.0)
    put(a, 60, 690, "高い道", 96, CORAL, 1, "l")
    put(a, 60, 800, "低い道", 96, WHITE, 1, "l")
    ask(a, 800, 400, 220, WHITE, seg(u, 0.2, 0.35), u)
    top(a, "どちらを通る？", 150)
    note(a, SKETCH, 60, 1046)
    return a


# ---- 姫街道
KIGA, SEKI = (137.6486, 34.8062), (137.5613, 34.6947)  # 気賀関所と、新居関所


def hime_map(u, near=False):
    cam = drift(fit(137.525, 34.660, 137.645, 34.760, (40, 260, 950, 1010)) if near else fit(137.305, 34.60, 137.87, 34.90, (30, 260, 950, 1010)), u, 0.04)
    a = ground("tw-hime", cam)
    water(a, cam)
    return cam, a, xy(cam, part(way("hamana"), "見付", "御油")), xy(cam, way("hime"))


def barrier(a, p, color, q=1.0, s=1.0):
    """関所の門。p は足もとの真ん中。"""
    if q <= 0:
        return
    s *= q
    x, y = p
    poly(a, [(x - 88 * s, y - 88 * s), (x + 88 * s, y - 88 * s), (x + 58 * s, y - 132 * s), (x - 58 * s, y - 132 * s)], BROWN)
    box(a, x - 64 * s, y - 90 * s, x + 64 * s, y, color)
    for d in (-24, 24):  # 閉じた 2 枚の扉
        box(a, x + d * s - 21 * s, y - 72 * s, x + d * s + 21 * s, y, BROWN)


def hime(j, u):
    if j == 6:
        a = blank()  # 見た人への問い。池の両側の 2 本の道
        box(a, 0, 230, 1080, 1080, mix(GREEN, BG, 0.35))
        t = np.linspace(0, 2 * math.pi, 80)
        poly(a, np.stack([500 + 240 * np.cos(t), 650 + 130 * np.sin(t)], 1), WATER)
        t = np.linspace(0, 1, 90)
        for sgn, c, k in ((1, CORAL, 1.0), (-1, MINT, 1.0)):
            w = np.stack([40 + 960 * t, 650 + sgn * 220 * np.sin(np.pi * t)], 1)
            line(a, w, c, 26, halo=False)
            person(a, *cut(w, 0, min(max(0.05 + 0.85 * u * k, 0.02), 1))[-1], 0.9)
        ask(a, 500, 650, 210, WHITE, 1, u)
        top(a, "もう1つの道は？", 145)
        note(a, SKETCH, 60, 1046)
        return a
    cam, a, s, n = hime_map(u, j == 2)
    lake = (137.585, 34.755)
    if j == 0:
        line(a, s, GREY, 16)
        line(a, n, CORAL, 28, grow(u, 0, 0.3))
        run(a, n, u, WHITE)
        put(a, *(xy(cam, (137.60, 34.863))), "姫街道", 110, CORAL)
        put(a, *(xy(cam, (137.64, 34.655))), "東海道", 100, WHITE)
        top(a, "なぜ北の道へ？", 160)
    elif j == 1:
        line(a, s, GREY, 18)
        line(a, n, CORAL, 26)
        g = xy(cam, SEKI)
        pulse(a, g, u, HIGH, 70)
        dot(a, *g, 26, HIGH, 6)
        put(a, g[0] - 30, g[1] + 115, "新居宿", 110, WHITE, seg(u, 0.1, 0.25))
        run(a, n, u, WHITE)
        top(a, "津波で被害", 170, CORAL, seg(u, 0.3, 0.45))
    elif j == 2:
        e, w = xy(cam, post("舞阪")), xy(cam, SEKI)
        i, k = (int(np.argmin(np.hypot(*(s - q).T))) for q in (e, w))
        line(a, s[: i + 1], CORAL, 26)
        line(a, s[k:], CORAL, 26)
        line(a, [e, w], WHITE, 14, 1, DASH, False)
        b = e + (w - e) * (0.1 + 0.8 * u)
        pin(a, e, "舞阪", 0, 95, 105, WHITE, 1, 24)
        pin(a, w, "新居", 0, 95, 105, WHITE, 1, 24)
        ship(a, b[0], b[1] + 4 * math.sin(u * 30), 0.75)
        put(a, *(xy(cam, (137.60, 34.735))), "浜名湖", 100, ICE)
        top(a, "今切の渡し", 170)
    elif j == 3:
        line(a, s, GREY, 14)
        line(a, n, CORAL, 30, grow(u, 0.0, 0.6))
        if u > 0.6:
            run(a, n, (u - 0.6) / 0.4, WHITE)
        put(a, *(xy(cam, lake)), "浜名湖", 84, ICE)
        top(a, "湖の北を回る", 160, CORAL, seg(u, 0.3, 0.45))
    elif j == 4:
        line(a, s, WHITE, 20)  # 地震の前。人は南の東海道を行く
        line(a, n, GREY, 14)
        for i in range(40):
            f = (u * 1.1 + 0.025 * i) % 1
            dot(a, *(cut(s, 0, max(f, 0.01))[-1] + (0, 8 * math.sin(i * 2.4))), 13, WHITE, 3)
        f = (u * 0.9) % 1
        dot(a, *cut(n, 0, max(f, 0.01))[-1], 13, GREY, 3)
        put(a, *(xy(cam, (137.60, 34.863))), "姫街道", 100, GREY)
        put(a, *(xy(cam, (137.64, 34.655))), "東海道", 100, WHITE)
        top(a, "北の道は静か", 160)
    else:
        line(a, s, GREY, 14)
        line(a, n, CORAL, 24)
        for i in range(46):  # 北の道へ集まる人
            f = u * 1.25 - 0.018 * i
            if 0 < f < 1:
                dot(a, *(cut(n, 0, f)[-1] + (0, 9 * math.sin(i * 2.4))), 14, WHITE, 3)
        put(a, *(xy(cam, (137.60, 34.863))), "大名行列も", 110, WHITE, seg(u, 0.4, 0.55))
        top(a, "一挙に北の道へ", 150, CORAL)
    if j != 2:
        for name, dx, dy in (("見付", 0, 85), ("御油", 0, 85)):
            pin(a, xy(cam, post(name)), name, dx, dy, 96, WHITE, 1, 22)
    note(a, ABOUT, 60, 1046)
    return a
