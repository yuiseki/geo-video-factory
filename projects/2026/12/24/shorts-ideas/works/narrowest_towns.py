"""細長い街。根拠は projects/_ideas/narrowest-towns/research/findings.md。形は out/data/narrowest-towns-shapes.json。"""

import json

from kit import *

C_CALC = "令和2年国勢調査の250mメッシュから計算"
C_LAND = "県の形：国勢調査の境界データ"
S_MESH = "人口　令和2年国勢調査 地域メッシュ統計（総務省統計局、e-Stat）を加工 https://www.e-stat.go.jp/gis"
S_MLIT = "由比の道と鉄道　国土交通省 富士砂防事務所「ふじあざみ」104号 https://www.cbr.mlit.go.jp/fujisabo/oshirase/fujiazami/fujiazami_104/fa10401.html"
S_DEM = "山の裾までの幅　国土地理院の標高データから計算 https://maps.gsi.go.jp/development/ichiran.html"
S_OSM_LINE = "道と線路の位置　© OpenStreetMap contributors（ODbL）https://www.openstreetmap.org/copyright"

WORKS = {
    "yui-kanbara": dict(
        title="海と山にはさまれた1万人以上の街で、いちばん細長い街の幅は何メートル？",
        sub="1万人以上の街 ｜ 長さと幅を測る",
        head="街の幅は何m？",
        lines=[
            ("海と山にはさまれた街で、いちばん細長い街の、幅は何メートル？", "海と山にはさまれた|いちばん細長い街", "模式図"),
            ("静岡県の、ゆいとかんばらの街。幅は、平均600メートル。", "静岡県の由比と蒲原|幅は平均で約600m", C_CALC + " ／ " + C_LAND),
            ("ところが街の長さは、12キロ。幅の、20倍もあります。", "長さは12km|幅の20倍", C_CALC),
            ("この街に、2万2千人が暮らし、駅が4つ、1列に並びます。", "2万2千人が暮らし|駅が4つ並ぶ", C_CALC + " ／ 駅の間隔は模式図"),
            ("街の端から端まで、歩いて、およそ2時間半。電車が便利です。", "端から端まで|歩いて2時間半", "分速80mで計算 ／ 模式図"),
            ("あなたの街は、細長い街でしょうか？それとも、丸い街でしょうか？", "あなたの街は|細長い？丸い？", "模式図"),
        ],
        basis=["前提", "答え 1位 由比と蒲原 平均の幅585m", "長さ11.9km、細さ20.4", "21,973人、駅は4つ (由比、蒲原、新蒲原、富士川)", "歩いて約149分 (分速80m)", "(問いだけ)"],
        note="条件: 1万人以上、海と山にはさまれた街、1km2に1,000人以上が続く範囲。海と山の条件を外すと、尾道から福山へ続く街が並ぶ",
        description=f"""2020年の国勢調査で、1km²に1,000人以上が住む範囲が続く所を1つの街とみなし、長さと平均の幅を測りました。1万人以上が住み、海と山にはさまれた街の中では、静岡県の由比と蒲原の街（静岡市清水区と富士市）がいちばん細長い街です。長さは11.9km、平均の幅は585m、人口は21,973人でした。

この答えは測り方で変わります。「海と山にはさまれた」は、街の中心の線の半分以上で、2km以内の片側に海、反対側に50m以上高い土地があることにしました。この条件を外すと、広島県の尾道から福山へ続く街が、ほぼ同じ細さで並びます。

出典・素材
{S_MESH}
{S_DEM}
{S_PREF}""",
    ),
    "yui-92m": dict(
        title="静岡県の由比では、なぜ高速道路と国道と鉄道が並んで走る？",
        sub="静岡市清水区由比 ｜ 海と山の間",
        head="なぜ並んで走る？",
        lines=[
            ("静岡県の由比では、なぜ、高速道路と国道と鉄道が並ぶの？", "由比の高速と国道と鉄道|なぜ並ぶ？", "模式図"),
            ("海と山の間が、いちばん狭い所で、92メートルしかないからです。", "海と山の間が|92mしかない", "国土地理院の標高データから計算"),
            ("そこに、東名高速と、国道1号と、東海道線が並びます。", "東名と国道1号と|東海道線が並ぶ", "位置：© OpenStreetMap contributors"),
            ("昔の旅人は、海のすぐそばの、狭い波打ち際を歩きました。", "昔の旅人は|波打ち際を歩いた", "国土交通省 富士砂防事務所 ／ 模式図"),
            ("東海道新幹線は、ここを通りません。裏の山を、トンネルで抜けます。", "新幹線は|裏の山をトンネルで", "模式図"),
            ("あなたの街でいちばん狭い所には、何が通っているでしょうか？", "あなたの街の|狭い所に何が通る？", "模式図"),
        ],
        basis=["前提", "いちばん狭い所 由比 92m", "いちばん狭い所 東名、国道1号、東海道本線が横切る", "国土交通省の説明 (原文)", "街はどう広がったか 東海道新幹線は多くはトンネルで通り、街に駅が無い", "(問いだけ)"],
        note="全国でいちばん狭い所ではない。地すべりや災害には触れていない",
        description=f"""静岡市清水区の由比で、海岸線から山の裾（傾き15度以上の斜面が続く所）までの幅を測ると、人が続けて住む範囲ではいちばん狭い所で92mでした。この幅の中を、東名高速道路、国道1号、東海道本線が並んで通ります。東名高速道路は、昔は海だった所を埋めて造られました。

「いちばん狭い」は由比の中での話で、全国でいちばん狭い所という意味ではありません。国土交通省は、昔の旅人がこの狭い波打ち際を徒歩で通っていたと説明しています。

出典・素材
{S_MLIT}
{S_DEM}
{S_OSM_LINE}""",
    ),
    "kobe-belt": dict(
        title="兵庫県の神戸の街は、端から端まで何キロ続く？",
        sub="神戸から続く街 ｜ 市の境を見ない",
        head="何キロ続く？",
        lines=[
            ("兵庫県の神戸の街は、市の境を気にしないと、何キロ続く？", "神戸の街は|何キロ続く？", C_LAND),
            ("114キロです。大阪の高槻市から、姫路市の先まで続きます。", "114キロ|高槻から姫路の先へ", C_CALC + " ／ " + C_LAND),
            ("その細長い帯に住む人は、608万人。神戸市の、4倍です。", "帯の人口は608万人|神戸市の4倍", "令和2年国勢調査から計算"),
            ("ただし、帯の幅は平均で6キロ。車なら10分ほどです。", "帯の幅は|平均で6キロ", C_CALC + " ／ 時速40kmで計算"),
            ("114キロの街の中は、朝から晩まで歩いても、3日かかります。", "端から端まで|歩いて3日", "分速80m、1日8時間で計算 ／ 模式図"),
            ("あなたの街は、となりの街と、どこまでつながっているでしょうか？", "あなたの街は|どこまで続く？", "模式図"),
        ],
        basis=["前提", "10万人以上の3位 高槻から姫路の先まで 114km", "6,082,428人、神戸市 約152.5万人 (国勢調査2020)", "平均の幅6.0km", "114.1km / (4.8km/時 x 8時間) = 2.97日", "(問いだけ)"],
        note="1km2に1,000人以上が続く範囲。大阪市の中心は、この帯と別のかたまりに分かれた",
        description=f"""2020年の国勢調査で、1km²に1,000人以上が住む範囲が続く所を、市の境を見ずに1つの街とみなしました。神戸の街は、大阪府高槻市から兵庫県姫路市の先まで続く帯の一部になります。長さは114km、平均の幅は6.0km、人口は6,082,428人です。

長さは、曲がりに沿った道のりです。大阪市の一部もこの帯に入っています。続くとみなす人口の決め方を変えると、長さも変わります。

出典・素材
{S_MESH}
{S_PREF}""",
    ),
}


@lru_cache(1)
def shapes_():
    return json.load(open(Path(__file__).resolve().parent.parent / "out/data/narrowest-towns-shapes.json"))


def belt(a, cam, name, color, q=1.0, west=True):
    """街の升を、西から (または東から) 順に塗る。"""
    d = shapes_()[name]
    c, (sx, sy) = np.array(d["cells"]), d["step"]
    p = xy(cam, c)
    w = xy(cam, c + [sx, sy]) - p
    o = np.argsort(c[:, 0])
    n = int(len(c) * q)
    for i in (o if west else o[::-1])[:n]:
        box(a, p[i, 0] - abs(w[i, 0]) / 2 - 0.6, p[i, 1] - abs(w[i, 1]) / 2 - 0.6, p[i, 0] + abs(w[i, 0]) / 2 + 0.6, p[i, 1] + abs(w[i, 1]) / 2 + 0.6, color)


def train(a, x, y, n=3, s=1.0, color=MINT):
    for i in range(n):
        q = x - i * 128 * s
        box(a, q - 60 * s, y - 62 * s, q + 60 * s, y, color)
        for k in range(3):
            box(a, q - 48 * s + 34 * s * k, y - 50 * s, q - 24 * s + 34 * s * k, y - 26 * s, BG)
        dot(a, q - 34 * s, y + 4 * s, 10 * s, GREY, 0)
        dot(a, q + 34 * s, y + 4 * s, 10 * s, GREY, 0)


def yui_kanbara(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 780, 1080, 1080, WATER)
        poly(a, [(0, 0), (1080, 0), (1080, 520)] + [(1080 - 90 * i, 500 + 40 * (i % 2)) for i in range(13)] + [(0, 520)], mix(BG, GREEN, 0.6))
        box(a, 0, 560, 1080, 780, LAND)
        for i in range(12):
            q = seg(u, 0.02 * i, 0.02 * i + 0.1)
            if q > 0:
                house(a, 45 + 82 * i, 735, 0.62 * q + 0.02, HIGH, MINT if int(u * 24) % 12 == i else "#2f8f78")
        waves(a, 800, u)
        put(a, 490, 130, "いちばん細長い街", 114, WHITE)
        put(a, 490, 330, "幅は何m？", 150, MINT, seg(u, 0.2, 0.35))
        put(a, 200, 960, "海", 130, ICE)
        put(a, 905, 445, "山", 100, WHITE)
        return a
    if j == 1:
        near = fit(138.525, 35.075, 138.645, 35.17, (30, 200, 950, 860))
        cam = drift(move(look("静岡県"), near, seg(u, 0.0, 0.4)), u, 0.05)
        a = land(cam)
        if u > 0.12:
            belt(a, cam, "yui", MINT, seg(u, 0.25, 0.7))
        else:
            pulse(a, xy(cam, (138.59, 35.12)), u, MINT, 70)
        put(a, 490, 110, "由比と蒲原", 160, WHITE)
        put(a, 490, 900, f"幅 平均{600 * seg(u, 0.2, 0.48):.0f}m", 150, MINT)
        note(a, "1km²に千人以上が続く範囲を街とした", 60, 1026)
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.05, 0.48)
        put(a, 60, 110, "幅の20倍", 150, WHITE, 1, "l")
        put(a, 930, 330, f"{12 * q:.0f}km", 230, MINT, 1, "r")
        x0, w = 70, 840
        box(a, x0, 560, x0 + w, 602, LAND)
        box(a, x0, 560, x0 + w * q, 602, MINT)
        k = w / 20
        n = int(20 * q)
        for i in range(n):
            box(a, x0 + k * i + 2, 640, x0 + k * (i + 1) - 2, 640 + k, CORAL if int(u * 30) % 20 != i else WHITE)
        put(a, 60, 800, "長さ", 100, MINT, 1, "l")
        put(a, 930, 800, "幅が20個", 100, CORAL, 1, "r")
        x = x0 + w * ((u * 1.5) % 1)
        person(a, x, 556, 0.55, WHITE)
        note(a, "正しい縮尺の比", 60, 960)
        return a
    if j == 3:
        a = blank()
        box(a, 0, 860, 1080, 1080, WATER)
        poly(a, [(0, 330), (150, 270), (330, 330), (520, 260), (720, 330), (900, 270), (1080, 330), (1080, 560), (0, 560)], mix(BG, GREEN, 0.6))
        box(a, 0, 540, 1080, 860, LAND)
        q = seg(u, 0.02, 0.45)
        for i in range(11):
            house(a, 50 + 88 * i, 655, 0.55, HIGH, "#2f8f78")
        line(a, [(0, 770), (1080, 770)], GREY, 10)
        for i, n in enumerate(("由比", "蒲原", "新蒲原", "富士川")):
            k = seg(q * 4, i, i + 1)
            if k > 0:
                x = 125 + 245 * i
                dot(a, x, 770, 22 * k + 1, CORAL)
                put(a, x, 910 if i % 2 == 0 else 1000, n, 84, WHITE, k)
        train(a, -80 + 1150 * u, 764, 2, 0.75)
        put(a, 490, 130, f"{22000 * q:,.0f}人", 180, MINT)
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.03, 0.48)
        number(a, u, 2.5, "時間", y=170, size=280, form=".1f", start=0.03, end=0.48)
        box(a, 0, 840, 1080, 1080, LAND)
        line(a, [(80, 700), (900, 700)], EDGE, 12)
        x = 80 + 820 * (0.08 + 0.9 * u)
        line(a, [(80, 700), (x, 700)], MINT, 16)
        for i, t in ((0, "端"), (1, "端")):
            dot(a, 80 + 820 * i, 700, 20, CORAL)
            put(a, 90 + 800 * i, 780, t, 90, WHITE)
        person(a, x, 688 - 8 * abs(math.sin(u * 40)), 1.6, WHITE)
        train(a, -100 + 1500 * ((u * 1.3) % 1), 950, 3, 0.9)
        note(a, "分速80mで歩くと", 490, 400, "m")
        return a
    a = blank()
    q = 0.5 - 0.5 * math.cos(u * 18)
    put(a, 490, 120, "あなたの街は？", 130, WHITE)
    for i in range(24):
        x0, y0 = 60 + 78 * (i % 12), 380 + 78 * (i // 12)
        house(a, x0, y0 - 6 * abs(math.sin(u * 14 + i)), 0.5, HIGH, "#2f8f78")
    for i in range(24):
        r = 0 if i == 0 else 88 if i < 8 else 168
        t = i * 2 * math.pi / (7 if i < 8 else 16) + u * 0.6
        house(a, 300 + r * math.cos(t), 790 + r * math.sin(t), 0.5, HIGH, CORAL)
    put(a, 700, 555, "細長い？", 110, MINT)
    put(a, 720, 800, "丸い？", 130, CORAL)
    return a


def section(a, q=1.0, y0=820, k=6.6, x0=170):
    """由比のいちばん狭い所の断面 (海岸から山の裾まで92m)。標高は国土地理院。"""
    p = shapes_()["prof"]
    x = np.arange(-150, 700, 5)
    pts = [(x0 + k * v, y0 - k * 0.8 * (h or 0)) for v, h in zip(x, p) if v >= -5 and h is not None]
    box(a, 0, y0 + 12, 1080, 1080, WATER)
    poly(a, pts + [(1400, 1080), (x0 - 20, 1080)], BROWN)
    m = [t for t in pts if t[0] >= x0 + k * 92]
    poly(a, m + [(1400, y0), (x0 + k * 92, y0)], GREEN)
    return x0, k


def yui_92m(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 850, 1080, 1080, WATER)
        poly(a, [(0, 250), (200, 180), (420, 260), (640, 170), (860, 250), (1080, 190), (1080, 480), (0, 480)], mix(BG, GREEN, 0.6))
        for y, c in ((480, LAND), (600, LAND), (720, LAND)):
            box(a, 0, y, 1080, y + 118, c)
        for x in range(0, 1100, 90):
            line(a, [(x, 659), (x + 45, 659)], WHITE, 5, halo=False)
            line(a, [(x, 779), (x + 45, 779)], WHITE, 5, halo=False)
        line(a, [(0, 580), (1080, 580)], GREY, 8, halo=False)
        train(a, -50 + 1300 * u, 574, 4, 0.95)
        for i in range(3):
            car(a, (1100 - 1300 * u - 340 * i) % 1150 - 50, 700, 0.85, CORAL)
            car(a, (1500 * u + 360 * i) % 1150 - 50, 822, 0.95, WHITE)
        waves(a, 868, u)
        put(a, 490, 105, "静岡県の由比", 140, WHITE)
        put(a, 490, 970, "なぜ並んで走る？", 114, WHITE, seg(u, 0.15, 0.3))
        return a
    if j == 1:
        a = blank()
        x0, k = section(a)
        q = seg(u, 0.05, 0.48)
        arrow(a, (x0 + k * 46, 640), (x0 + 6 + k * 46 * (1 - q), 640), CORAL, 14, 1)
        arrow(a, (x0 + k * 46, 640), (x0 - 6 + k * 46 * (1 + q), 640), CORAL, 14, 1)
        line(a, [(x0, 560), (x0, 800)], CORAL, 7)
        line(a, [(x0 + k * 92, 560), (x0 + k * 92, 800)], CORAL, 7)
        put(a, 440, 190, f"{92 * q:.0f}m", 280, MINT)
        put(a, 95, 995, "海", 130, ICE)
        put(a, 860, 940, "山", 130, WHITE)
        waves(a, 840, u) if False else None
        for i in range(3):
            y = 850 + 40 * i
            line(a, [(20, y + 6 * math.sin(u * 20 + i)), (130, y + 6 * math.sin(u * 20 + i + 2))], ICE, 5, halo=False)
        return a
    if j == 2:
        a = blank()
        x0, k = section(a, k=8.2, x0=90, y0=840)
        for i, (d, n, c, t) in enumerate(((36, "東名高速", CORAL, 0.02), (75, "国道1号", WHITE, 0.15), (91, "東海道線", MINT, 0.3))):
            q = seg(u, t, t + 0.12)
            x = x0 + k * d
            if q > 0:
                y = (330, 480, 630)[i]
                line(a, [(x, y + 50), (x, y + 50 + (770 - y - 50) * q)], c, 9)
                put(a, min(x, 720), y, n, 112, c, q)
        q = seg(u, 0, 0.1)
        car(a, x0 + k * 36, 795 - 5 * abs(math.sin(u * 30)), 1.0, CORAL)
        car(a, x0 + k * 72, 790 - 5 * abs(math.sin(u * 27)), 0.85, WHITE)
        box(a, x0 + k * 88, 700, x0 + k * 88 + 62, 780, MINT)
        for i in range(2):
            box(a, x0 + k * 88 + 8 + 27 * i, 712, x0 + k * 88 + 28 + 27 * i, 742, BG)
        put(a, 490, 135, "幅92mの中に", 130, WHITE)
        for i in range(3):
            y = 865 + 40 * i
            line(a, [(8, y + 6 * math.sin(u * 20 + i)), (66, y + 6 * math.sin(u * 20 + i + 2))], ICE, 5, halo=False)
        return a
    if j == 3:
        a = blank()
        box(a, 0, 0, 1080, 1080, mix(BG, ICE, 0.35))
        poly(a, [(0, 330), (200, 260), (420, 350), (650, 250), (880, 340), (1080, 280), (1080, 720), (0, 720)], GREEN)
        w = 26 * math.sin(u * 14)
        poly(a, [(0, 700), (1080, 700), (1080, 850 + w), (0, 850 + w)], BROWN)
        poly(a, [(0, 830 + w)] + [(i * 54, 830 + w + 12 * math.sin(i * 0.9 + u * 16)) for i in range(21)] + [(1080, 1080), (0, 1080)], WATER)
        for i in range(4):
            x = -60 + 560 * u + 190 * i
            person(a, x, 815 - 9 * abs(math.sin(u * 34 + i)), 1.35, HIGH)
            poly(a, [(x - 42, 710), (x + 42, 710), (x, 675)], WHITE)
        waves(a, 900, u)
        put(a, 490, 120, "昔の旅人は", 150, WHITE)
        put(a, 490, 980, "波打ち際を歩いた", 112, WHITE, seg(u, 0.2, 0.35))
        return a
    if j == 4:
        a = blank()
        box(a, 0, 860, 1080, 1080, WATER)
        poly(a, [(0, 420), (180, 290), (400, 400), (620, 260), (840, 390), (1080, 300), (1080, 700), (0, 700)], GREEN)
        box(a, 0, 700, 1080, 860, LAND)
        line(a, [(0, 560), (1080, 560)], BG, 96, halo=False)
        x = -200 + 1500 * ((u * 1.15) % 1)
        for i in range(4):
            q = x - 165 * i
            box(a, q - 78, 526, q + 78, 592, WHITE)
            box(a, q - 78, 566, q + 78, 578, ICE)
        poly(a, [(x + 78, 526), (x + 78, 592), (x + 160, 592)], WHITE)
        line(a, [(0, 825), (1080, 825)], GREY, 8, halo=False)
        train(a, 980 - 900 * u, 818, 3, 0.8)
        waves(a, 875, u)
        put(a, 490, 110, "新幹線は山の中", 128, WHITE)
        put(a, 490, 975, "由比に新幹線の駅は無い", 80, WHITE, seg(u, 0.4, 0.5))
        return a
    a = blank()
    poly(a, [(0, 1080), (0, 380), (180, 480), (330, 1080)], mix(BG, GREEN, 0.7))
    poly(a, [(980, 1080), (980, 380), (800, 480), (650, 1080)], mix(BG, GREEN, 0.7))
    poly(a, [(1080, 1080), (1080, 380), (978, 380), (978, 1080)], mix(BG, GREEN, 0.7))
    poly(a, [(440, 470), (540, 470), (640, 1080), (340, 1080)], LAND)
    for i in range(5):
        f = ((u * 2.5 + i / 5) % 1) ** 1.6
        y = 480 + 600 * f
        line(a, [(490, y), (490, y + 20 + 50 * f)], WHITE, 5 + int(9 * f), halo=False)
    ask(a, 490, 760, 330, WHITE, 1, u)
    put(a, 490, 120, "いちばん狭い所", 128, WHITE)
    put(a, 490, 290, "何が通る？", 150, MINT, seg(u, 0.1, 0.25))
    return a


KOBE = (135.195, 34.69)


def kobe_belt(j, u):
    if j == 0:
        cam = drift(look("兵庫県"), u, 0.06)
        a = land(cam)
        city(a, cam, "兵庫県", "神戸市", MINT)
        p = xy(cam, KOBE)
        q = 0.5 - 0.5 * math.cos(u * 18)
        arrow(a, p + [90, 0], p + [150 + 110 * q, -10], CORAL, 20)
        arrow(a, p + [-90, 0], p + [-150 - 110 * q, -10], CORAL, 20)
        put(a, 490, 110, "神戸の街", 170, WHITE)
        put(a, 490, 940, "何キロ続く？", 150, WHITE, seg(u, 0.15, 0.3))
        return a
    if j == 1:
        cam = drift(fit(134.45, 34.5, 135.75, 35.05, (15, 150, 965, 900)), u, 0.04)
        a = land(cam)
        q = seg(u, 0.03, 0.48)
        belt(a, cam, "kobe", MINT, q, False)
        put(a, 490, 135, f"{114 * q:.0f}km", 260, MINT)
        for lo, la, n, dy in ((135.617, 34.846, "高槻", -100), (134.69, 34.815, "姫路", 130), (135.195, 34.69, "神戸", 120)):
            x, y = xy(cam, (lo, la))
            dot(a, x, y, 13, CORAL)
            put(a, x, y + dy, n, 100, WHITE)
        p = xy(cam, np.array(shapes_()["kobe"]["path"]))
        note(a, "1km²に千人以上が続く範囲を街とした", 60, 1022)
        if q > 0.99:
            run(a, p, (u * 1.4) % 1, WHITE, 0.12, 9)
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.05, 0.48)
        number(a, u, 608, "万人", y=160, size=270, start=0.05, end=0.48)
        for i in range(4):
            f = min(max(4 * q - i, 0), 1)
            x, y = 60 + 218 * i, 400
            box(a, x, y, x + 204, y + 440, LAND)
            box(a, x, y + 440 * (1 - f), x + 204, y + 440, CORAL if i == 0 else MINT)
            for k in range(int(12 * f)):
                person(a, x + 38 + 64 * (k % 3), y + 425 - 105 * (k // 3) - 6 * abs(math.sin(u * 18 + k + i)), 0.72, BG)
        put(a, 60, 930, "神戸市", 110, CORAL, 1, "l")
        put(a, 930, 930, "4つ分", 150, MINT, seg(u, 0.4, 0.5), "r")
        return a
    if j == 3:
        cam = drift(fit(135.0, 34.6, 135.45, 34.86, (0, 60, 980, 1000)), u, 0.05)
        a = land(cam)
        belt(a, cam, "kobe", mix(LAND, MINT, 0.6))
        s = 6 / (0.45 * 91.6) * (xy(cam, (135.45, 34.7))[0] - xy(cam, (135.0, 34.7))[0])
        c = xy(cam, (135.245, 34.716))
        d = np.array([0.35, -0.94]) * s / 2
        q = seg(u, 0.05, 0.4)
        arrow(a, c, c + d * q * 1.15, CORAL, 18)
        arrow(a, c, c - d * q * 1.15, CORAL, 18)
        put(a, 490, 115, "帯の幅は平均", 140, WHITE)
        put(a, 490, 920, f"{6 * q:.0f}km", 240, MINT)
        k = 0.5 + 0.5 * math.sin(u * 16)
        car(a, c[0] + d[0] * (2 * k - 1), c[1] + d[1] * (2 * k - 1), 0.7)
        return a
    if j == 4:
        a = blank()
        f = min(u * 1.02, 1) * 3
        put(a, 60, 130, "歩いて3日", 170, WHITE, 1, "l")
        for i in range(3):
            q = min(max(f - i, 0), 1)
            y = 400 + 215 * i
            put(a, 60, y, f"{i + 1}日目", 92, MINT if q > 0 else GREY, 1, "l")
            line(a, [(330, y + 45), (910, y + 45)], EDGE, 12)
            if q > 0:
                line(a, [(330, y + 45), (330 + 580 * q, y + 45)], MINT, 16)
            if 0 < q < 1 or (i == 2 and q >= 1):
                person(a, 330 + 580 * q, y + 34 - 8 * abs(math.sin(u * 60)), 1.0, WHITE)
        put(a, 490, 1000, "1日 38km", 100, CORAL)
        return a
    a = blank()
    box(a, 0, 780, 1080, 1080, LAND)
    for i in range(9):
        q = seg((u * 1.3) * 9, i, i + 1)
        if q > 0:
            h = (180, 260, 150, 220, 300, 170, 240, 140, 210)[i] * q
            building(a, 60 + 108 * i, 780, 96, h + 2, GREY, HIGH if (i + int(u * 9)) % 4 else MINT)
    arrow(a, (60, 880), (60 + 860 * max(u, 0.12), 880), CORAL, 22)
    put(a, 490, 130, "あなたの街は？", 130, WHITE)
    put(a, 490, 320, "どこまで続く？", 126, MINT)
    return a
