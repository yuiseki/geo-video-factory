"""長い道路トンネル。根拠は projects/_ideas/longest-road-tunnels/research/findings.md。"""

from kit import *

D = HERE / "out/data"
C_KURIKO = f"道：{OSM} ／ {C_GSI}"
C_DIET = "国会会議録 衆議院建設委員会（1962年3月14日） ／ 模式図"
C_LEN = "長さ：国土交通省の点検結果 ／ 模式図"
S_KURIKO = "栗子峠の歴史　国土交通省 山形河川国道事務所 https://www.thr.mlit.go.jp/yamagata/road/banseitairo/"
S_DIET = "1962年3月14日 衆議院建設委員会　国会会議録検索システム https://kokkai.ndl.go.jp/txt/104004149X01119620314/41"
S_LEN = "トンネルの長さ　国土交通省 道路メンテナンス年報の点検結果 https://www.mlit.go.jp/road/sisaku/yobohozen/yobohozen_maint_r07.html"
S_LAW = "5000m以上のトンネルの決まり　道路法46条3項、対象の一覧 https://www.mlit.go.jp/common/001133573.pdf"

relief("kuriko", 140.10, 37.78, 140.42, 37.94, high=1500)

WORKS = {
    "lower-each-time": dict(
        title="福島と山形を結ぶトンネルは、なぜどんどん低い所へ移った？",
        sub="福島県〜山形県 ｜ 栗子峠",
        head="なぜ低くなった？",
        lines=[
            ("福島と山形を結ぶトンネルは、なぜ、どんどん低い所へ移ったのでしょう？", "福島と山形の峠道|なぜ低くなった？", "模式図"),
            ("雪の深い山の上を避けて、冬も車が通れるようにするためです。", "雪の深い所を避け|冬も通れる道へ", "国土交通省 山形河川国道事務所 ／ 模式図"),
            ("昭和のはじめの道は、冬の5か月のあいだ、通行止めでした。", "高さ約880m|冬の5か月は通行止め", C_KURIKO),
            ("道の高さは、620メートル、440メートルと下がりました。", "約620m、約440mと|半分の高さに", C_KURIKO),
            ("低い所を抜くほど、トンネルは長くなります。はじめの10倍です。", "低いほど長い|はじめの10倍に", C_KURIKO),
            ("では、昔の人は、なぜ、はじめから長いトンネルにしなかったのでしょうか？", "なぜはじめから|長く掘らなかった？", "模式図"),
        ],
        basis=["3. 栗子峠の 4 回", "3 (1966 年「900 メートルから 600 メートルまで下げる」、通年で通れるようになった)", "3 (自分の値 883 m、二代目は冬 5 か月の交通止め)",
               "3 (623 m、442 m)", "3 (876 m と 8,972 m。10.2 倍)", "3 の「長さを止めていた物」(もう 1 本で答える)"],
        note="",
        description=f"""福島市と山形県米沢市の間の栗子峠では、1881年、1937年、1966年、2017年と、トンネルを造り直してきました。道のいちばん高い所は、1937年の道が約880m、1966年の道が約620m、2017年の道が約440mです。1881年と1937年のトンネルは、ほぼ同じ高さにありました。

高さは、同じ2つの地点の間の道を、いまの地図の線と標高データで測った値です。旧道の線は、いまの地図に残る道から引いた目安です。トンネルの長さは、1881年が876m、2017年が8,972mです。1966年の道は、2つのトンネルに分かれています。断面の図は、高さを強調しています。

出典・素材
{S_KURIKO}
道の形　{S_OSM}
標高　{S_GSI}（標高タイル）を加工""",
    ),
    "exhaust": dict(
        title="昔の道路トンネルは、なぜ長くできなかった？",
        sub="全国の道路トンネル ｜ 1960年代",
        head="なぜ短かった？",
        lines=[
            ("昔の道路のトンネルは、なぜ、長くできなかったのでしょうか？", "昔の道路トンネル|なぜ短かった？", "模式図"),
            ("掘れなかったのではなく、車の排気ガスが、中にたまるからです。", "掘る技術ではなく|排気ガスが問題", C_DIET),
            ("国の道路局長は、国会で、掘るだけなら長くても掘れると答えました。", "掘るだけなら|長くても掘れる", C_DIET),
            ("トンネルが2倍長くなると、空気を入れ替える力は、4倍も8倍も要ります。", "長さが2倍なら|換気は4倍、8倍", C_DIET),
            ("福島と山形の間では、5キロを超える1本をやめて、2本に分けました。", "5キロ超の1本を|2本に分けた", C_DIET),
            ("では、いま日本でいちばん長い道路のトンネルは、どこにあるでしょうか？", "いちばん長い|道路トンネルは？", "模式図"),
        ],
        basis=["3 の「長さを止めていた物」", "3 (1962-03-14 と 1962-04-13 の答弁)", "3 (「幾ら長くても掘れるのでありますが」)",
               "3 (「その二乗、三乗に比例した換気装置が要る」。2 の二乗は 4、三乗は 8)", "3 (5,300 m 以上の 1 本の案、2,376 m と 2,675 m)", "1 (もう 1 本で答える)"],
        note="",
        description=f"""1962年の国会で、建設省の道路局長は、福島と山形の間の栗子峠のトンネルについて、1本なら5300m以上になること、掘るだけなら長くても掘れること、鉄道と違って排気の問題があることを説明しました。経費などの問題で、2,376mと2,675mの2本に分けて造られ、1966年に開通しました。

局長は、トンネルが長くなるほど「二乗、三乗に比例した換気装置が要る」と述べています。長さが2倍なら、二乗で4倍、三乗で8倍です。2017年には、同じ峠に8,972mのトンネルが開通しました。

出典・素材
{S_DIET}
{S_KURIKO}""",
    ),
    "longest-in-tokyo": dict(
        title="日本でいちばん長い道路トンネルは、なぜ山でなく東京にある？",
        sub="東京都 ｜ 首都高速 山手トンネル",
        head="なぜ東京にある？",
        lines=[
            ("日本でいちばん長い道路トンネルは、なぜ、山でなく東京にあるのでしょうか？", "いちばん長いのに|なぜ東京にある？", "模式図"),
            ("街の環境を考えて、高速道路のほとんどを、地下に通したからです。", "街の環境を考えて|道をほぼ地下に", "建設コンサルタンツ協会の資料 ／ 模式図"),
            ("山手トンネルは、およそ18キロ。渋谷や新宿の下を通ります。", "山手トンネル|約18キロ", f"長さ：国土交通省 ／ {OSM} ／ 国勢調査の境界"),
            ("山を抜くトンネルの1位は、群馬と新潟の間の関越トンネルです。", "山の1位は関越|約11キロ", C_LEN),
            ("2011年には、関越のほうが、155メートルだけ長かったのです。", "2011年は関越が1位|差は155メートル", "土木学会関東支部新潟会（2011年2月の順位）"),
            ("では、山のトンネルに、5000メートルの少し手前が多いのは、なぜでしょうか？", "5000mの少し手前|なぜ多い？", "模式図"),
        ],
        basis=["1. いま長い道路トンネル", "5 (山手: 都市計画の段階で環境への配慮から、ほぼ全面が地下)", "1 (18.2 km)、線は OSM",
               "1 (関越 11,055 m)", "1 (関越 11,055 m、山手 10,900 m)", "6 (もう 1 本で答える)"],
        note="東京外環の工事中の区間が開通すると、順位が変わるかもしれない。公開の前に確かめる。",
        description=f"""日本でいちばん長い道路トンネルは、首都高速中央環状線の山手トンネルで、約18.2kmです。都市計画の段階で、環境への配慮から、ほぼ全線を地下に通すことが選ばれました。山を抜くトンネルでは、群馬県と新潟県の間の関越トンネル（11,055m）が1位です。

山手トンネルは3回に分けて開通し、2015年3月に全線がつながって1位になりました。2011年2月の時点では10,900mで、関越トンネルとの差は155mでした。高速道路と、海の下のトンネルも入れた順位です。一般の車が走れない専用のトンネルは入れていません。街と山の絵は模式図です。

出典・素材
山手トンネルの長さ　国土交通省「道に関する各種データ集」 http://mlit.go.jp/road/soudan/soudan_10c_02.html
地下にした理由　建設コンサルタンツ協会 https://www.jcca.or.jp/infra70n/files/PJNO_04.pdf
2011年の順位　土木学会関東支部新潟会 https://jsce-niigata.com/introduction/article/025/art025.html
{S_LEN}
トンネルの形　{S_OSM}
{S_PREF}""",
    ),
    "just-under-5000": dict(
        title="静岡と山梨の間のトンネルは、なぜ4999メートル？",
        sub="静岡県〜山梨県 ｜ 樽峠トンネル",
        head="なぜ4999m？",
        lines=[
            ("静岡と山梨の間のトンネルは、なぜ4999メートル？", "静岡と山梨の間|なぜ4999メートル？", C_LEN),
            ("5000メートルから、通れる車に制限が付くためかもしれません。", "5000メートルから|車に制限が付く？", "道路法46条3項 ／ 長さとの関わりは推測"),
            ("5000メートル以上だと、危険な物を運ぶ車を、止められる決まりです。", "危険物を運ぶ車を|止められる決まり", "道路法46条3項 ／ 模式図"),
            ("4900メートル台のトンネルは、大阪や福井にもあります。", "4900m台は|少なくとも4本", f"長さ：国土交通省 ／ {OSM} ／ 国勢調査の境界"),
            ("ところが、5000メートルから先は、しばらく1本も見つかりません。", "5000〜5399mは|点検の記録に0本", "国土交通省の点検結果（令和元〜7年度）を集計"),
            ("長さを決めた理由の資料は、見つかっていません。偶然だと思いますか？", "理由の資料はない|偶然だと思う？", "模式図"),
        ],
        basis=["1 (樽峠 4,999 m)", "6. 5,000 m の手前 (つながりは仮説)", "6 (道路法 46 条 3 項)",
               "1、6 (樽峠 4,999、箕面 4,994、荒島第2 4,988。点検結果の表の えりも黄金 4,941)", "6 (5,000〜5,399 m は 0 本。次は寒風山 5,432 m)", "6 (管理者の資料は見つからない)"],
        note="5000mを避けて長さを決めた、という話は仮説。長さを決めた道路会社の資料が見つかったら直す。",
        description=f"""静岡県と山梨県の間の樽峠トンネルは4,999mです。4,900m台の道路トンネルは、ほかに箕面トンネル（大阪、4,994m）、荒島第2トンネル（福井、4,988m）、えりも黄金トンネル（北海道、4,941m）などがあります。上り線と下り線は1本に数えました。

道路法では、長さ5,000m以上のトンネルなどで、危険物を積む車の通行を禁止したり制限したりできます。この決まりを避けて長さを決めたというのは、数字の並びからの推測です。道路の管理者が理由を書いた資料は見つかっていません。国の点検結果（令和元〜7年度）を集計すると、5,000m以上5,400m未満のトンネルは0本でした。

出典・素材
{S_LEN}
{S_LAW}
荒島第2トンネルの長さ　国土交通省 近畿地方整備局の発表（2022年9月28日）
トンネルの位置　{S_OSM}
{S_PREF}""",
    ),
}


@lru_cache(None)
def data(name):
    return json.loads((D / f"longest-road-tunnels-{name}.json").read_text())


OLD, MID, NEW = CORAL, WHITE, MINT  # 1937 年まで、1966 年、2017 年の道


def smoke(a, x, y, s, t, color=GREY):
    """もくもくと上がる排気。t は時の進み。"""
    for i in range(5):
        k = (t + i / 5) % 1
        dot(a, x - 60 * k * s, y - 90 * k * s, (10 + 26 * k) * s, mix(color, BG, k * 0.7), 0)


def snow(a, u, y1=520, n=90, seed=1):
    r_ = np.random.default_rng(seed)
    for x, y, s in r_.random((n, 3)):
        dot(a, 1080 * x + 14 * math.sin(9 * u + 9 * s), (y1 * (y + u * (0.5 + s))) % y1, 5 + 5 * s, WHITE, 0)


def portal(a, x, y, s=1.0, color=GREY):
    """正面から見たトンネルの口。y は道の高さ。"""
    for w, h, c in ((330, 330, color), (260, 262, "#050608")):
        t = np.linspace(math.pi, 0, 50)
        k = w * s
        poly(a, np.vstack([[(x - k, y)], np.stack([x + k * np.cos(t), y - 110 * s - (h - 0) * s * np.sin(t)], 1), [(x + k, y)]]), c)
    poly(a, [(x - 250 * s, y), (x + 250 * s, y), (x + 30 * s, y - 190 * s), (x - 30 * s, y - 190 * s)], LAND)


def front(a, x, y, s, u=0.0):
    """正面を向いた車。"""
    box(a, x - 60 * s, y - 60 * s, x + 60 * s, y - 14 * s, CORAL)
    poly(a, [(x - 50 * s, y - 60 * s), (x + 50 * s, y - 60 * s), (x + 36 * s, y - 100 * s), (x - 36 * s, y - 100 * s)], mix(CORAL, WHITE, 0.45))
    for d in (-1, 1):
        dot(a, x + 40 * s * d, y - 38 * s, 11 * s, WHITE, 0)
        box(a, x + d * 44 * s - 10 * s, y - 16 * s, x + d * 44 * s + 10 * s, y, GREY)


def slope(x):
    """模式図の山の輪郭。"""
    return 900 - 640 * np.exp(-(((x - 490) / 250) ** 2)) - 60 * np.exp(-(((x - 210) / 110) ** 2))


def massif(a, color=GREEN, white=0.0):
    x = np.linspace(0, 1080, 200)
    y = slope(x)
    poly(a, np.vstack([np.stack([x, y], 1), [(1080, 1080), (0, 1080)]]), color)
    if white > 0:
        k = y < 260 + 330 * white
        if k.any():
            poly(a, np.vstack([np.stack([x[k], y[k]], 1), [(x[k][-1], 260 + 330 * white), (x[k][0], 260 + 330 * white)]]), WHITE)


def bore(a, h, color, q=1.0, w=30):
    """高さ h (画面の y) で山を抜く線。両側は坂道。"""
    x = np.linspace(0, 1080, 400)
    y = np.maximum(slope(x), h)
    line(a, np.stack([x, y], 1), color, w, q)
    return x[slope(x) < h]


def profile(a, i, q, color, w=14):
    """道の断面。横は距離、縦は標高 (0 から 1000 m)。トンネルの中は太くする。"""
    r_ = data("kuriko")[i]
    d, h, t = np.array(r_["d"]), np.array(r_["h"]), np.array(r_["t"]) > 0
    d = d / d[-1]
    p = np.stack([110 + 820 * d, 940 - 0.76 * h], 1)
    line(a, p, color, w, q)
    k = np.flatnonzero(t & (d <= q))
    for g in np.split(k, np.flatnonzero(np.diff(k) > 1) + 1):
        if len(g) > 1:
            line(a, p[g], color, w + 16, halo=False)
    return p


def axis(a):
    for h in (0, 500):
        line(a, [(60, 940 - 0.76 * h), (940, 940 - 0.76 * h)], LAND, 4, halo=False)
    note(a, "標高 0m。高さを強調", 60, 985)


def lower_each_time(j, u):
    if j == 0:
        a = blank()
        massif(a)
        for i, (h, c) in enumerate(((400, OLD), (590, MID), (760, NEW))):
            bore(a, h, c, seg(u, 0.05 + 0.2 * i, 0.3 + 0.2 * i))
        put(a, 60, 1000, "福島", 100, WHITE, 1, "l")
        put(a, 940, 1000, "山形", 100, WHITE, 1, "r")
        ask(a, 830, 190, 300, WHITE, seg(u, 0.4, 0.55), u)
        return a
    if j == 1:
        a = blank()
        massif(a, GREEN, 0.55)
        bore(a, 760, NEW)
        snow(a, u, 560)
        car(a, 60 + 900 * u, 772, 0.8)
        put(a, 200, 130, "雪", 170, WHITE)
        put(a, 490, 930, "冬も通れる", 130, MINT, seg(u, 0.35, 0.5))
        return a
    if j == 2:
        a = blank()
        axis(a)
        p = profile(a, 0, seg(u, 0, 0.45), OLD)
        k = p[np.argmin(p[:, 1])]
        put(a, k[0], 170, "約880m", 170, OLD, seg(u, 0.3, 0.45))
        snow(a, u, 900, 60)
        cross(a, 250, 800, 60, CORAL, seg(u, 0.5, 0.62))
        put(a, 640, 760, "冬は5か月", 100, WHITE, seg(u, 0.5, 0.62))
        put(a, 640, 870, "通行止め", 100, WHITE, seg(u, 0.55, 0.67))
        return a
    if j == 3:
        a = blank()
        axis(a)
        profile(a, 0, 1, mix(OLD, BG, 0.35), 8)
        profile(a, 1, seg(u, 0, 0.3), MID)
        p = profile(a, 2, seg(u, 0.3, 0.6), NEW)
        put(a, 60, 110, "約880m", 100, OLD, 1, "l")
        put(a, 490, 230, "約620m", 130, MID, seg(u, 0.15, 0.3))
        put(a, 490, 850, "約440m", 160, NEW, seg(u, 0.45, 0.6))
        if u > 0.6:
            run(a, p, (u - 0.6) / 0.4, WHITE)
        return a
    if j == 4:
        cam = drift(fit(140.15, 37.81, 140.38, 37.905, (40, 330, 940, 760)), u, 0.05)
        a = ground("kuriko", cam)
        for i, c in ((0, OLD), (2, NEW)):
            r_ = data("kuriko")[i]
            p, t = xy(cam, r_["xy"]), np.array(r_["t"]) > 0
            line(a, p, mix(c, BG, 0.3), 7)
            k = np.flatnonzero(t)
            line(a, p[k[0] : k[-1] + 1], c, 26, seg(u, 0.05 + i * 0.12, 0.2 + i * 0.15))
        put(a, 60, 110, "876m", 130, OLD, 1, "l")
        put(a, 60, 240, "はじめ", 80, WHITE, 1, "l")
        put(a, 940, 860, "8972m", 170, NEW, seg(u, 0.35, 0.5), "r")
        put(a, 940, 1000, "2017年", 90, WHITE, seg(u, 0.35, 0.5), "r")
        return a
    a = blank()
    portal(a, 490, 930, 1.35)
    front(a, 490, 760 + 230 * u, 0.6 + 1.6 * u)
    ask(a, 490, 420, 300, WHITE, 1, u)
    return a


def tube(a, x0, x1, y, h=210):
    """横から見たトンネル。"""
    box(a, x0, y - h, x1, y, "#050608")
    line(a, [(x0, y), (x1, y)], GREY, 12, halo=False)
    line(a, [(x0, y - h), (x1, y - h)], GREY, 12, halo=False)


def exhaust(j, u):
    if j == 0:
        a = blank()
        portal(a, 490, 880, 1.3)
        for i in range(3):
            smoke(a, 400 + 90 * i, 640, 1.8, (u * 1.6 + i * 0.3) % 1)
        front(a, 490, 960, 1.9)
        ask(a, 830, 190, 300, WHITE, seg(u, 0.1, 0.25), u)
        return a
    if j == 1:
        a = blank()
        box(a, 0, 250, 1080, 1080, GREEN)
        tube(a, 0, 1080, 780, 330)
        k = seg(u, 0.05, 0.75)
        rng = np.random.default_rng(4)
        for x, y, s in rng.random((90, 3)):
            if s < k:
                dot(a, 1080 * x + 25 * math.sin(6 * u + 9 * y), 470 + 200 * y * y + 20, 20 + 34 * s, mix(GREY, "#050608", 0.35), 0)
        for i in range(4):
            x = (i * 300 + u * 420) % 1200 - 60
            car(a, x, 772, 1.0)
        put(a, 490, 130, "排気ガスがたまる", 112, WHITE)
        return a
    if j == 2:
        a = blank()
        box(a, 330, 700, 650, 1080, BROWN)
        box(a, 290, 660, 690, 720, mix(BROWN, WHITE, 0.25))
        person(a, 490, 690, 1.7)
        box(a, 60, 90, 930, 400, HIGH)
        poly(a, [(430, 395), (550, 395), (490, 470)], HIGH)
        put(a, 490, 180, "掘るだけなら", 110, WHITE)
        put(a, 490, 310, "掘れる", 150, MINT, seg(u, 0.25, 0.4))
        for i in range(5):
            line(a, [(700 + 30 * i, 560 - 12 * i), (700 + 30 * i, 560 + 12 * i + 60 * abs(math.sin(u * 25 + i)))], ICE, 10, halo=False)
        put(a, 490, 960, "1962年", 120, WHITE)
        return a
    if j == 3:
        a = blank()
        for i, (n, x, name) in enumerate(((1, 200, "長さ1倍"), (4, 640, "長さ2倍"))):
            q = seg(u, 0.05 + 0.25 * i, 0.3 + 0.25 * i)
            tube(a, x - 110 * (i + 1), x + 110 * (i + 1), 900, 90)
            car(a, x - 70 + 140 * u, 896, 0.5)
            put(a, x, 990, name, 90, WHITE)
            for k in range(n):
                fx, fy = x + (0 if n == 1 else 125 * (1 if k % 2 else -1)), 640 - (0 if k < 2 else 250)
                if q * n > k:
                    ring(a, fx, fy, 110, GREY, 12)
                    for b in range(3):
                        t = u * 14 + b * 2.094
                        poly(a, [(fx, fy), (fx + 95 * math.cos(t), fy + 95 * math.sin(t)), (fx + 95 * math.cos(t + 0.7), fy + 95 * math.sin(t + 0.7))], MINT)
        put(a, 490, 110, "空気を入れ替える力", 100, WHITE)
        put(a, 200, 420, "1", 160, MINT)
        put(a, 640, 210, "4倍、8倍", 100, MINT, seg(u, 0.5, 0.62))
        return a
    if j == 4:
        a = blank()
        x = np.linspace(0, 1080, 200)
        for base, up in ((540, 0), (1040, 1)):
            q = seg(u, 0.3, 0.45) if up else 1
            if q <= 0:
                continue
            y = base - 330 * np.exp(-(((x - 270) / 170) ** 2)) - 330 * np.exp(-(((x - 760) / 170) ** 2)) - (150 if not up else 0) * np.exp(-(((x - 515) / 170) ** 2))
            poly(a, np.vstack([np.stack([x, y], 1), [(1080, base), (0, base)]]), GREEN if up else mix(GREEN, BG, 0.45), q)
            if up:
                line(a, [(0, base - 45), (1080, base - 45)], GREY, 10)
                line(a, [(120, base - 45), (440, base - 45)], MINT, 36, seg(u, 0.4, 0.55))
                line(a, [(600, base - 45), (930, base - 45)], MINT, 36, seg(u, 0.5, 0.65))
                car(a, 60 + 880 * ((u * 1.3) % 1), base - 32, 0.6)
            else:
                line(a, [(60, base - 45), (1000, base - 45)], CORAL, 36, seg(u, 0, 0.2))
        put(a, 490, 95, "1本で5キロ超", 120, CORAL)
        cross(a, 515, 440, 90, CORAL, seg(u, 0.25, 0.35))
        put(a, 515, 880, "2本", 150, MINT, seg(u, 0.55, 0.68))
        return a
    a = blank()
    quiz(a, u, ["山の中", "海の下", "街の下"], 260, 270, 140)
    return a


def city_line(a, y, u, n=9):
    for i in range(n):
        building(a, 60 + 120 * i, y, 100, 170 + 47 * ((i * 5) % 7), mix(GREY, BG, 0.25 + 0.1 * (i % 3)))


def longest_in_tokyo(j, u):
    if j == 0:
        a = blank()
        mountain(a, 230, 560, 430, 380, GREEN)
        for i in range(4):
            building(a, 600 + 100 * i, 560, 84, 220 + 70 * ((i * 3) % 4), GREY)
        box(a, 0, 560, 1080, 1080, LAND)
        q = seg(u, 0.05, 0.4)
        line(a, [(60, 760), (60 + 330 * q, 760)], GREY, 44, halo=False)
        line(a, [(520, 760), (520 + 480 * q, 760)], MINT, 44, halo=False)
        put(a, 230, 640, "山", 110, WHITE)
        put(a, 740, 640, "東京", 110, WHITE)
        ask(a, 490, 920, 250, WHITE, seg(u, 0.35, 0.5), u)
        return a
    if j == 1:
        a = blank()
        city_line(a, 560, u)
        for i in range(5):
            tree(a, 90 + 205 * i, 566, 0.75)
        box(a, 0, 560, 1080, 1080, BROWN)
        y = 470 + 370 * seg(u, 0.1, 0.45)
        tube(a, 0, 1080, y + 50, 150)
        for i in range(4):
            car(a, (i * 290 + u * 500) % 1200 - 60, y + 46, 0.85)
        put(a, 490, 980, "地下へ", 130, MINT, seg(u, 0.4, 0.55))
        return a
    if j == 2:
        cam = drift(fit(139.60, 35.585, 139.80, 35.755, (60, 60, 940, 1010)), u, 0.05)
        a = land(cam)
        for n in ("目黒区", "渋谷区", "新宿区", "品川区", "中野区", "豊島区", "板橋区"):
            city(a, cam, "東京都", n, HIGH if n in ("目黒区", "渋谷区", "新宿区") else LAND, 1, EDGE)
        p = xy(cam, data("yamate"))
        p = p if p[0][1] > p[-1][1] else p[::-1]
        line(a, p, MINT, 22, seg(u, 0.05, 0.45))
        if u > 0.45:
            run(a, p, (u - 0.45) / 0.55, WHITE)
        for n, q in (("新宿", (139.715, 35.7)), ("渋谷", (139.705, 35.664)), ("目黒", (139.665, 35.633))):
            put(a, *xy(cam, q), n, 92, WHITE)
        put(a, 950, 890, "約18km", 170, MINT, seg(u, 0.3, 0.45), "r")
        note(a, "高速道路も入れた1位。2015年に全線開通", 60, 1035)
        return a
    if j == 3:
        a = blank()
        k = 860 / 18.2
        for y, n, v, c, t in ((420, "山手", 18.2, WHITE, 0.0), (900, "関越", 11.06, MINT, 0.15)):
            q = seg(u, t, t + 0.35)
            put(a, 60, y - 250, n, 110, WHITE, 1, "l")
            box(a, 60, y - 60, 60 + k * v * q, y + 40, c)
            car(a, 60 + 90 + (k * v - 180) * ((u * 1.4) % 1), y + 34, 0.8)
        mountain(a, 60 + k * 11.06 / 2, 838, 500, 190, GREEN)
        put(a, 940, 170, "約18km", 130, WHITE, 1, "r")
        put(a, 940, 650, "約11km", 130, MINT, seg(u, 0.35, 0.5), "r")
        return a
    if j == 4:
        a = blank()
        for y, n, v, c in ((330, "関越", 11055, MINT), (640, "山手", 10900, WHITE)):
            put(a, 60, y - 110, n, 110, WHITE, 1, "l")
            box(a, 60, y - 40, 60 + 850 * v / 11055 * seg(u, 0, 0.3), y + 80, c)
        x = 60 + 850 * 10900 / 11055
        pulse(a, (x + 8, 660), u, CORAL, 60) if u > 0.35 else None
        put(a, 490, 880, "差は155m", 180, CORAL, seg(u, 0.35, 0.48))
        put(a, 940, 90, "2011年", 110, WHITE, 1, "r")
        return a
    a = blank()
    mountain(a, 490, 760, 900, 520, GREEN, True)
    q = seg(u, 0, 0.5)
    line(a, [(100, 700), (100 + 760 * q, 700)], MINT, 40)
    line(a, [(890, 600), (890, 800)], CORAL, 16)
    put(a, 760, 890, "5000m", 130, CORAL)
    ask(a, 490, 420, 300, WHITE, 1, u)
    return a


def gauge(a, y, lo=4900, hi=5500, step=100):
    x = lambda v: 80 + 850 * (v - lo) / (hi - lo)  # noqa: E731
    line(a, [(40, y), (960, y)], GREY, 12, halo=False)
    for v in range(lo, hi + 1, step):
        line(a, [(x(v), y - 22), (x(v), y + 22)], GREY, 8, halo=False)
    return x


def just_under_5000(j, u):
    if j == 0:
        a = blank()
        portal(a, 490, 960, 1.4)
        box(a, 180, 60, 800, 290, WATER)
        number(a, u, 4999, "m", 175, 200, WHITE, ".0f", end=0.4)
        front(a, 490, 800 + 200 * u, 0.7 + 1.5 * u)
        return a
    if j == 1:
        a = blank()
        box(a, 0, 620, 1080, 1080, LAND)
        box(a, 690, 380, 1080, 620, mix(CORAL, BG, 0.55))
        line(a, [(690, 330), (690, 800)], CORAL, 20)
        x = 100 + 575 * seg(u, 0, 0.45)
        line(a, [(60, 660), (x, 660)], MINT, 50, halo=False)
        put(a, 690, 240, "5000m", 160, CORAL)
        put(a, 835, 500, "制限", 120, WHITE)
        put(a, 400, 830, "4999mで止めた？", 100, MINT, seg(u, 0.4, 0.55))
        pulse(a, (683, 660), u, WHITE, 52)
        return a
    if j == 2:
        a = blank()
        portal(a, 760, 830, 0.75)
        line(a, [(0, 836), (1080, 836)], GREY, 14, halo=False)
        x = 60 + 230 * seg(u, 0, 0.4)
        box(a, x, 640, x + 60, 806, CORAL)
        box(a, x - 190, 660, x - 10, 780, WHITE)
        for d in (-150, -60, 35):
            dot(a, x + d, 806, 26, GREY, 6)
        poly(a, [(x - 100, 672), (x - 62, 768), (x - 138, 768)], CORAL)
        t = math.radians(80 - 80 * seg(u, 0.25, 0.45))
        line(a, [(440, 836), (440, 640)], WHITE, 22)
        line(a, [(440, 660), (440 + 250 * math.cos(t), 660 - 250 * math.sin(t))], CORAL, 26)
        dot(a, 440, 620, 34, CORAL if int(u * 12) % 2 else mix(CORAL, BG, 0.6))
        put(a, 490, 150, "5000m以上", 150, WHITE)
        put(a, 490, 310, "危険物の車を制限", 112, CORAL, seg(u, 0.35, 0.5))
        return a
    if j == 3:
        cam = drift(fit(131.5, 33.2, 145.6, 45.2, (60, 60, 940, 1010)), u, 0.05)
        a = land(cam)
        rows = (("静岡 4999m", (138.45, 35.15), (60, -20)), ("大阪 4994m", (135.5, 34.87), (-20, 130)), ("福井 4988m", (136.62, 35.94), (-60, -90)), ("北海道 4941m", (143.31, 42.08), (-60, 90)))
        for i, (n, p, (dx, dy)) in enumerate(rows):
            pin(a, xy(cam, p), n, dx, dy, 84, WHITE, seg(u, 0.1 * i, 0.12 + 0.1 * i), 22)
        k = int(u * 12) % 4
        pulse(a, xy(cam, rows[k][1]), u, MINT, 42)
        return a
    if j == 4:
        a = blank()
        x = gauge(a, 560)
        for i, v in enumerate((4941, 4988, 4994, 4999)):
            dot(a, x(v), 560 - 62 - (0, 0, 62, 124)[i], 27 * max(0.01, seg(u, 0.03 * i, 0.08 + 0.03 * i)), MINT)
        dot(a, x(5432), 498, 27, WHITE)
        q = seg(u, 0.2, 0.45)
        box(a, x(5000) + 8, 430, x(5000) + 8 + (x(5400) - x(5000)) * q, 550, mix(CORAL, BG, 0.5))
        put(a, x(5200), 300, "0本", 220, CORAL, seg(u, 0.35, 0.48))
        for v in (5000, 5400):
            put(a, x(v), 650, f"{v}m", 84, WHITE)
        put(a, x(4960) + 20, 780, "4900m台", 92, MINT)
        note(a, "目もりは4900mから")
        s = x(5000) + (x(5400) - x(5000)) * ((u * 1.6) % 1)
        line(a, [(s, 440), (s, 540)], WHITE, 8, halo=False)
        return a
    a = blank()
    portal(a, 490, 980, 1.2)
    put(a, 490, 130, "4999m", 200, MINT)
    f = abs(math.cos(u * 14))
    x = np.linspace(0, 2 * np.pi, 60)
    poly(a, np.stack([490 + 150 * max(f, 0.08) * np.cos(x), 430 + 150 * np.sin(x)], 1), HIGH)
    if f > 0.5:
        put(a, 490, 430, "？", 170, WHITE)
    put(a, 490, 720, "偶然？", 150, WHITE, seg(u, 0.4, 0.55))
    return a
