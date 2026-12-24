"""まっすぐな線路。根拠は projects/_ideas/longest-straight-rails/research/findings.md。"""

from kit import *

C_RAIL = "線路：国土数値情報（鉄道） ／ 国勢調査の境界"
C_HIST = "鉄道省『日本鉄道史』上篇 ／ 模式図"
S_RAIL = "線路の形　国土数値情報（鉄道、国土交通省）を加工、CC BY 4.0 https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2025.html"
S_HIST = "鉄道の歴史　鉄道省『日本鉄道史』上篇（1921年、国立国会図書館デジタルコレクション）"
HOW = "まっすぐな区間は、線路の一続きが、幅40mのまっすぐな帯に入る、いちばん長い所を測ったものです。測り方で長さと順位は変わります。"

WORKS = {
    "muroran": dict(
        title="日本でいちばん長いまっすぐな線路は、何キロ続く？",
        sub="北海道 ｜ 室蘭本線",
        head="何キロまっすぐ？",
        lines=[
            ("日本でいちばん長いまっすぐな線路は、何キロ続くのでしょうか？", "日本一まっすぐな線路|何キロ続く？", "模式図"),
            ("北海道の、苫小牧を通る室蘭本線で、およそ29キロです。", "室蘭本線|沼ノ端〜白老", C_RAIL),
            ("新幹線でいちばん長いまっすぐは、宮城県にあり、27キロほどです。", "新幹線の最長は|宮城県の約27キロ", "線路：国土数値情報（鉄道）から計測"),
            ("海の近くの平らな土地で、線路の下は、高くても10メートルほどです。", "平らな土地を走る|高さ10mまで", f"{C_GSI} ／ 模式図"),
            ("前後のまっすぐな区間もつなぐと、62キロで、曲がるのは2回だけです。", "約62キロの間に|曲がるのは2回", C_RAIL),
            ("では、東京でいちばん長いまっすぐな線路は、何線でしょうか？", "東京でいちばん|まっすぐな線路は？", "模式図"),
        ],
        basis=["まっすぐな区間の長さ", "まっすぐな区間の長さ (測った値 29.35 km、公表の 28.736 km。どちらも丸めると 29)", "まっすぐな区間の長さ (同じ測り方で、室蘭本線 29.35 km、東北新幹線 白石蔵王〜仙台 26.85 km)", "室蘭本線 (白老〜沼ノ端で 2〜10 m)",
               "室蘭本線 (直線 3 本、合わせて約 62 km、曲がりは 2 回)", "まっすぐな区間の長さ (もう 1 本で答える)"],
        note="",
        description=f"""日本でいちばん長いまっすぐな線路は、北海道の室蘭本線、沼ノ端駅と白老駅の間にあり、長さは28.7kmと公表されています。線路のデータから同じ方法で測って比べると、室蘭本線は約29.4km、新幹線でいちばん長い東北新幹線の白石蔵王駅と仙台駅の間は約26.8kmでした。

この鉄道は、石炭を運ぶことをおもな目的に計画されました。計画の文書には、平らな土地を通ることが書かれていますが、まっすぐにした理由をそのまま書いた記録は見つかっていません。この一帯は、鉄道ができる前から、アイヌの人々が暮らしてきた土地です。

{HOW}

出典・素材
公表の長さ　日本記録認定協会 https://japaneserecords.org/japanese-records/7024/
{S_RAIL}
{S_HIST}
土地の高さ　{S_GSI}
{S_PREF}""",
    ),
    "oyama": dict(
        title="栃木県の小山駅から出る2つの線は、なぜ片方だけ曲がっている？",
        sub="栃木県 ｜ 東北本線と両毛線",
        head="なぜ片方だけ？",
        lines=[
            ("栃木県の小山駅から出る2つの線は、なぜ片方だけ曲がっているのでしょうか？", "小山駅から2つの線|なぜ片方だけ曲がる？", C_RAIL),
            ("まっすぐな線は遠くへ行く道、曲がる線は町を結ぶ道だったようです。", "遠くを目指した線と|町をつないだ線", C_HIST),
            ("東北本線は、宇都宮まで、まっすぐな線とほぼ同じ長さです。", "東北本線は|ほぼまっすぐ", "線路：国土数値情報（鉄道）から計測"),
            ("両毛線は、栃木を通って佐野まで、まっすぐより3割ほど長くなります。", "両毛線は|3割ほど長い", "線路：国土数値情報（鉄道）から計測"),
            ("両毛線は、桐生や足利などの町を結ぶために、願い出た鉄道でした。", "桐生・足利・佐野|栃木を結ぶ", "鉄道省『日本鉄道史』上篇 ／ 国土数値情報（鉄道）"),
            ("あなたの町の線路は、まっすぐですか？それとも、曲がっていますか？", "あなたの町の線路は|まっすぐ？曲がる？", "模式図"),
        ],
        basis=["東北本線と両毛線", "東北本線と両毛線 (井上勝の上申、両毛鉄道の出願)", "計算 (小山〜宇都宮 1.03 倍)", "計算 (小山〜佐野 1.32 倍)", "東北本線と両毛線 (1886 年 11 月の出願)", "見た人への問い"],
        note="小山は「おやま」。",
        description=f"""栃木県の小山駅からは、まっすぐな東北本線と、曲がりの多い両毛線が出ています。東北本線の道すじは、鉄道局長の井上勝が1884年に出した文書で、2つの案から選ばれました。遠くまで行く幹線が、途中の1つの地方のために回り道をしない方がよい、という考えが書かれています。工事の費用が安いことも、理由に挙がっていました。

両毛線のもとになった両毛鉄道は、桐生、足利、佐野、栃木を通って小山へ行く線として、1886年に願い出たものです。両毛線の曲がりには、北側の山の影響もあるかもしれません。長さは、小山駅から宇都宮駅と佐野駅までの線路を、まっすぐな距離と比べたものです。

出典・素材
{S_HIST}
{S_RAIL}
{S_PREF}""",
    ),
    "chuo": dict(
        title="東京の中央線は、なぜ立川までまっすぐ？",
        sub="東京都 ｜ 中央線",
        head="なぜまっすぐ？",
        lines=[
            ("東京の中央線は、なぜ、立川まで、ほとんどまっすぐなのでしょうか？", "東京の中央線は|なぜまっすぐ？", C_RAIL),
            ("行き先が、もっと遠い八王子と甲府だったから、と考えられています。", "行き先が遠い|八王子と甲府だから", "青木栄一の推定（新地理） ／ 模式図"),
            ("まっすぐな線路は、東中野の近くから、24キロほど続きます。", "東中野〜立川|約24キロ", C_RAIL),
            ("昔からの道の、甲州街道に沿っても、坂のきつさは、ほぼ同じでした。", "甲州街道の側と|坂はほぼ同じ", f"{C_GSI} ／ {OSM}"),
            ("ただ、なぜこの線に決めたのか、当時の記録は、見つかっていません。", "決めた理由の記録は|見つかっていない", "青木栄一「新地理」 ／ 模式図"),
            ("では、日本でいちばん長いまっすぐな線路は、どこにあるでしょうか？", "日本一まっすぐな線路|どこにある？", C_PREF),
        ],
        basis=["中央線", "中央線 (青木栄一の推定、新地理 54-1)", "まっすぐな区間の長さ (24.25 km)", "中央線 計算 (最大 9.9‰ と 10.6‰)", "中央線 (青木 1982「どのような経過で採択されたのかは結局わからない」)", "もう 1 本で答える"],
        note="理由は推定。「考えられています」を外さない。",
        description=f"""東京の中央線は、東中野駅の近くから立川駅の近くまで、約24kmのまっすぐな線路が続きます。新宿と立川の間は1889年4月に開業しました。

この道すじを選んだ理由の記録は見つかっていません。地理学者の青木栄一は、行き先が八王子と甲府だったこと、昔からの甲州街道に沿っても工事の難しさは同じだったことから、まっすぐな線が選ばれたと推定しています。地面の高さから計算した坂のきつさも、1kmで最大9.9mと10.6mで、ほぼ同じでした。今の地面の高さで計算した値です。

{HOW}

出典・素材
青木栄一の論文　新地理 29-4（1982年） https://www.jstage.jst.go.jp/article/newgeo1952/29/4/29_4_1/_article/-char/ja/
青木栄一の論文　新地理 54-1（2006年） https://www.jstage.jst.go.jp/article/newgeo1952/54/1/54_1_1/_pdf
{S_RAIL}
甲州街道　{S_OSM}
土地の高さ　{S_GSI}
{S_HIST}
{S_PREF}""",
    ),
}


@lru_cache(None)
def data(name):
    return json.loads((HERE / f"out/data/longest-straight-rails-{name}.json").read_text())


def coach(a, x, y, s=1.0, color=CORAL):
    """横から見た電車 1 両。y は車輪の下。"""
    box(a, x - 165 * s, y - 150 * s, x + 165 * s, y - 22 * s, color)
    for i in range(5):
        box(a, x - 145 * s + 60 * s * i, y - 126 * s, x - 100 * s + 60 * s * i, y - 78 * s, BG)
    for d in (-110, -62, 62, 110):
        dot(a, x + d * s, y - 17 * s, 17 * s, mix(GREY, WHITE, 0.5), 3)


def rails(a, y, u):
    """横に走る線路。枕木が流れる。"""
    for i in range(-1, 14):
        x = 90 * i - (u * 500) % 90
        box(a, x, y - 6, x + 44, y + 44, BROWN)
    for d in (0, 30):
        line(a, [(0, y + d), (1080, y + d)], GREY, 12, halo=False)


def ahead(a, u, y0=360, color=GREY):
    """運転席から見た、地平線まで続くまっすぐな線路。"""
    box(a, 0, y0, 1080, 1080, GREEN)
    for i in range(12):
        t = ((i + u * 5) % 12) / 12
        y = y0 + (1080 - y0) * t ** 2.2
        w = 20 + 400 * t ** 2.2
        box(a, 490 - w, y, 490 + w, y + 3 + 26 * t ** 2.2, BROWN)
    for s in (-1, 1):
        poly(a, [(490 + 6 * s, y0), (490 + 330 * s, 1080), (490 + 290 * s, 1080), (490 + 2 * s, y0)], color)


def three():
    """室蘭本線の直線 3 本 (早来の側から)。"""
    g = [x for x in data("top") if x["line"].startswith("室蘭線") and x["b"][0] < 141.72 and x["a"][0] < 141.83]
    g.sort(key=lambda x: -x["a"][0])
    return g


def muroran(j, u):
    if j == 0:
        a = blank()
        ahead(a, u, 420)
        put(a, 490, 200, "何キロ？", 210, WHITE)
        return a
    if j == 1:
        cam = drift(fit(141.05, 42.3, 141.95, 42.95, (40, 60, 950, 1010)), u, 0.05)
        a = land(cam)
        for p in data("hokkaido")["muroran"]:
            line(a, xy(cam, p), GREY, 9, halo=False)
        g = data("top")[0]
        line(a, xy(cam, g["pts"]), CORAL, 26, seg(u, 0.05, 0.4))
        put(a, 490, 170, "約29km", 220, CORAL, seg(u, 0.3, 0.45))
        pin(a, xy(cam, (141.695, 42.672)), "沼ノ端", 20, -90, 96)
        pin(a, xy(cam, (141.357, 42.556)), "白老", 60, 100, 100)
        if u > 0.4:
            run(a, xy(cam, g["pts"]), (u - 0.4) / 0.6, WHITE)
        return a
    if j == 2:
        a = blank()
        hbars(a, u, [("室蘭本線", 29.35, "約29km", CORAL), ("東北新幹線", 26.85, "約27km", MINT)], y0=200, step=420, h=150, size=112, word=76, end=0.45)
        for i, (v, c) in enumerate(((29.35, WHITE), (26.85, WHITE))):
            f = min(1, u * 1.05)
            coach(a, 220 + (870 * v / 29.35 - 330) * f, 200 + 420 * i + 235, 0.55, c)
        note(a, "どちらも同じ方法で測った長さ")
        return a
    if j == 3:
        a = blank()
        waves(a, 860, u, WATER)
        poly(a, [(330, 1080), (330, 850), (1080, 830), (1080, 1080)], GREEN)
        poly(a, [(0, 1080), (330, 850), (330, 1080)], BROWN)
        rails_y = 790
        for i in range(9):
            x = 350 + 90 * i
            box(a, x, rails_y + 6, x + 46, rails_y + 48, BROWN)
        line(a, [(335, rails_y), (1080, rails_y)], GREY, 12, halo=False)
        coach(a, 560 + 200 * u, rails_y - 6, 0.8, CORAL)
        put(a, 490, 170, "高さ", 130, WHITE)
        put(a, 490, 370, "2〜10m", 230, MINT, seg(u, 0.15, 0.3))
        note(a)
        return a
    if j == 4:
        cam = drift(fit(141.1, 42.3, 141.95, 42.95, (40, 60, 950, 1010)), u, 0.05)
        a = land(cam)
        g = three()
        for i, x in enumerate(g):
            line(a, xy(cam, x["pts"]), (MINT, CORAL, ICE)[i], 24, seg(u, 0.1 * i, 0.12 + 0.1 * i))
        for i in range(2):
            p = xy(cam, g[i]["b"])
            q = seg(u, 0.3 + 0.08 * i, 0.4 + 0.08 * i)
            if q > 0:
                dot(a, *p, 24, WHITE)
                pulse(a, p, u, WHITE, 50)
                put(a, p[0] + 10, p[1] + 120, f"{i + 1}回目", 90, WHITE, q)
        put(a, 60, 130, "約62km", 200, WHITE, seg(u, 0.15, 0.3), "l")
        return a
    a = blank()
    rng = np.random.default_rng(4)
    for i in range(9):
        box(a, 10 + 120 * i, 760 - 180 - 260 * rng.random(), 110 + 120 * i, 760, mix(LAND, WHITE, 0.1 + 0.15 * (i % 2)))
    box(a, 0, 760, 1080, 1080, LAND)
    rails(a, 860, u)
    coach(a, 100 + 700 * u, 850, 1.0, CORAL)
    put(a, 490, 150, "東京なら何線？", 128, WHITE)
    return a


OYAMA = fit(139.5, 36.2, 140.02, 36.62, (40, 100, 950, 1010))
ST = {"小山": (139.8059, 36.3128), "宇都宮": (139.8986, 36.5590), "栃木": (139.7307, 36.3715), "佐野": (139.5790, 36.3163), "足利": (139.4486, 36.3313), "桐生": (139.3331, 36.4113)}


def north():
    p = np.array(data("oyama")["tohoku"][4])
    return p[(p[:, 1] >= 36.31) & (p[:, 1] <= 36.562)]


def west(x):
    p = np.array(data("oyama")["ryomo"][0])
    return p[p[:, 0] >= x]


def oyama(j, u):
    if j == 0:
        cam = drift(OYAMA, u, 0.05)
        a = land(cam, {"栃木県": HIGH})
        line(a, xy(cam, north()), CORAL, 24, seg(u, 0, 0.45))
        line(a, xy(cam, west(139.575)), MINT, 24, seg(u, 0, 0.45))
        pin(a, xy(cam, ST["小山"]), "小山", 90, 90, 130, WHITE, 1, 24)
        put(a, *(xy(cam, (139.72, 36.52))), "東北本線", 96, CORAL, seg(u, 0.1, 0.25))
        put(a, *(xy(cam, (139.62, 36.43))), "両毛線", 110, MINT, seg(u, 0.1, 0.25))
        if u > 0.45:
            f = (u - 0.45) / 0.55
            run(a, xy(cam, north()), f, WHITE)
            run(a, xy(cam, west(139.575)), f, WHITE)
        return a
    if j == 1:
        a = blank()
        box(a, 0, 330, 1080, 400, LAND)
        line(a, [(60, 330), (920, 330)], CORAL, 22, seg(u, 0, 0.3))
        coach(a, 200 + 560 * u, 318, 0.8, CORAL)
        put(a, 490, 110, "遠くの東北へ", 124, CORAL)
        x = np.linspace(60, 920, 120)
        p = np.stack([x, 790 + 75 * np.sin((x - 60) / 860 * 3 * math.pi)], 1)
        line(a, p, MINT, 22, seg(u, 0.1, 0.4))
        for i, k in enumerate((20, 60, 100)):
            for d in (-60, 0, 60):
                house(a, p[k][0] + d * 0.95, p[k][1] - 24, 0.55, WHITE)
            pulse(a, p[k], u + 0.2 * i, WHITE, 36)
        run(a, p, u, CORAL)
        put(a, 490, 545, "途中の町へ", 124, MINT)
        note(a)
        return a
    if j in (2, 3):
        a = blank()
        n, k, c, w = (("宇都宮", 1.03, CORAL, "＋3%"), ("佐野", 1.32, MINT, "約3割増し"))[j - 2]
        p = north() if j == 2 else west(139.575)
        m = xy(fit(*(p.min(0) - 0.01), *(p.max(0) + 0.01), (150, 330, 760, 900) if j == 2 else (80, 470, 900, 820)), p)
        q = seg(u, 0.02, 0.4)
        line(a, [m[0], m[-1]], WHITE, 10, 1, DASH, False)
        line(a, m, c, 26, q)
        s = max(m, key=lambda z: z[0]) if j == 3 else max(m, key=lambda z: z[1])
        e = min(m, key=lambda z: z[0]) if j == 3 else min(m, key=lambda z: z[1])
        dot(a, *s, 26, WHITE)
        dot(a, *e, 26, WHITE)
        if j == 2:
            put(a, s[0] - 200, s[1], "小山", 120, WHITE)
            put(a, e[0] - 250, e[1] + 20, n, 120, WHITE)
        else:
            put(a, s[0] - 60, s[1] + 130, "小山", 120, WHITE)
            put(a, e[0] + 60, e[1] + 130, n, 120, WHITE)
        put(a, 490, 160, w, 200 if j == 2 else 180, c, seg(u, 0.25, 0.4))
        if u > 0.4:
            run(a, m, (u - 0.4) / 0.6, WHITE)
        return a
    if j == 4:
        cam = drift(fit(139.28, 36.2, 139.9, 36.6, (60, 100, 930, 1000)), u, 0.05)
        a = land(cam, {"栃木県": HIGH})
        line(a, xy(cam, west(139.33)), MINT, 22)
        for i, (n, dx, dy) in enumerate((("桐生", 70, -95), ("足利", 0, 110), ("佐野", 0, -100), ("栃木", 0, -100), ("小山", 0, 110))):
            q = seg(u, 0.08 * i, 0.12 + 0.08 * i)
            if q > 0:
                pin(a, xy(cam, ST[n]), n, dx, dy, 104, WHITE, q, 22)
        f = (u * 1.2) % 1
        run(a, xy(cam, west(139.33)), f, CORAL)
        put(a, 490, 170, "町をつなぐ線", 130, CORAL, seg(u, 0.3, 0.45))
        return a
    a = blank()
    line(a, [(60, 380), (920, 380)], CORAL, 24)
    coach(a, 180 + 600 * u, 366, 0.9, CORAL)
    x = np.linspace(60, 920, 140)
    p = np.stack([x, 830 + 90 * np.sin((x - 60) / 860 * 4 * math.pi)], 1)
    line(a, p, MINT, 24)
    run(a, p, u, WHITE)
    put(a, 490, 130, "まっすぐ？", 140, CORAL)
    put(a, 490, 600, "曲がる？", 140, MINT)
    return a


TOKYO = fit(139.32, 35.55, 139.8, 35.83, (40, 100, 950, 1000))


def chuo(j, u):
    top = [x for x in data("top") if x["line"].startswith("中央線")][0]["pts"]
    if j in (0, 2):
        cam = drift(TOKYO, u, 0.05)
        a = land(cam, {"東京都": HIGH})
        for p in data("chuo")["chuo"]:
            if len(p) != 20 or j == 0:
                line(a, xy(cam, p), GREY if j else CORAL, 14, halo=False)
        q = xy(cam, top)
        if j == 0:
            line(a, q, CORAL, 24)
            f = 0.5 - 0.5 * math.cos(2 * math.pi * u)
            run(a, q[::-1], f, WHITE)
            pin(a, q[0], "立川", 0, 110, 120, WHITE, 1, 22)
            put(a, 720, 780, "中央線", 130, CORAL)
            ask(a, 500, 280, 330, WHITE, seg(u, 0.1, 0.25), u)
        else:
            line(a, q, CORAL, 28, seg(u, 0, 0.4))
            pin(a, q[0], "立川", 0, 110, 120, WHITE, 1, 22)
            pin(a, q[-1], "東中野", -20, 110, 110, WHITE, 1, 22)
            number(a, u, 24, "km", 230, 300, CORAL, pre="約", end=0.4)
            if u > 0.4:
                run(a, q, (u - 0.4) / 0.6, WHITE)
        return a
    if j == 1:
        a = blank()
        y = 640
        box(a, 0, y + 30, 1080, 1080, LAND)
        for i in range(12):
            box(a, 85 * i + 10, y - 4, 85 * i + 54, y + 34, BROWN)
        q = seg(u, 0, 0.45)
        line(a, [(0, y), (1080, y)], GREY, 12, halo=False)
        line(a, [(930, y), (930 - 840 * max(q, 0.01), y)], CORAL, 22, halo=False)
        for n, x, t in (("新宿", 830, 0), ("八王子", 490, 0.12), ("甲府", 150, 0.35)):
            k = seg(u, t, t + 0.12)
            dot(a, x, y, 26 * max(k, 0.01), WHITE)
            put(a, x, y + 130, n, 110, WHITE, k)
        coach(a, 830 - 680 * u, y - 10, 0.8, CORAL)
        put(a, 490, 170, "行き先が遠い", 150, MINT, seg(u, 0.1, 0.25))
        note(a, "模式図。駅の間の長さの比は実際と違う")
        return a
    if j == 3:
        a = blank()
        for i, (n, m, c) in enumerate((("中央線", 9.9, CORAL), ("甲州街道", 10.6, MINT))):
            y = 430 + 470 * i
            q = seg(u, 0.05 + 0.1 * i, 0.3 + 0.1 * i)
            h = 11 * m * q
            poly(a, [(60, y), (930, y), (930, y - h)], c)
            put(a, 60, y - 250, n, 108, WHITE, 1, "l")
            put(a, 930, y - 250, f"{m}m", 116, c, seg(q, 0.6, 1), "r")
            x = 130 + 640 * u
            if i == 0:
                coach(a, x + 60, y - h * (x - 60) / 870 - 6, 0.6, WHITE)
            else:
                person(a, x, y - h * (x - 60) / 870, 0.75, WHITE)
        note(a, "1km進む間に上る高さ（最大）。縦を拡大")
        return a
    if j == 4:
        a = blank()
        for i in range(4):
            y = 940 - 150 * i
            box(a, 130, y - 110, 850, y, (BROWN, LAND, BROWN, LAND)[i])
            for k in range(3):
                box(a, 170 + 40 * k, y - 100, 184 + 40 * k, y - 10, mix(WHITE, BG, 0.2))
        t = u * 2 * math.pi * 1.6
        x, y = 560 + 210 * math.sin(t), 620 + 130 * math.sin(2 * t)
        line(a, [(x + 74, y + 74), (x + 170, y + 170)], WHITE, 34)
        disc = mix(ICE, BG, 0.35)
        dot(a, x, y, 104, disc, 0)
        for k in range(48):
            r0 = 2 * math.pi * k / 48
            dot(a, x + 104 * math.cos(r0), y + 104 * math.sin(r0), 9, WHITE, 0)
        put(a, 490, 170, "理由の記録なし", 120, CORAL, seg(u, 0.1, 0.25))
        return a
    cam = drift(JAPAN, u, 0.06)
    a = land(cam)
    water(a, cam)
    g = [x for x in data("top") if x["km"] > 11]
    k = int(u * 9) % len(g)
    for i, x in enumerate(g):
        dot(a, *xy(cam, x["a"]), 10, MINT, 2)
    put(a, 330, 230, "どこ？", 230, WHITE)
    pulse(a, xy(cam, g[(k * 7) % len(g)]["a"]), u, WHITE, 60)
    return a
