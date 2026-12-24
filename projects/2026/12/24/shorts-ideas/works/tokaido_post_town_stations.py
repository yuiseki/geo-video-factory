"""東海道の宿場と鉄道。根拠は projects/_ideas/tokaido-post-town-stations/research/findings.md。"""

import csv

from kit import *

C_DATA = "江戸宿場データセット（CODH）・国土数値情報（鉄道 2025年度）"
C_ROAD = "江戸主要街道データセット（CODH） ／ 県の形：国勢調査"
C_RAIL = f"鉄道：国土数値情報 ／ 昔の道：CODH ／ {C_GSI}"
S_CODH = "宿場と東海道　江戸宿場データセット、江戸主要街道データセット（ROIS-DS人文学オープンデータ共同利用センター） doi:10.20676/00000477 doi:10.20676/00000452"
S_N02 = "鉄道　国土数値情報（鉄道データ 2025年度、国土交通省）を加工"
NONE = ("箱根", "岡部", "日坂", "白須賀", "坂下", "土山")
relief("suzuka-wide", 135.5, 34.4, 137.4, 36.0, zoom=10)

WORKS = {
    "posts-no-station": dict(
        title="東海道五十三次の宿場町、近くに駅が無いのはいくつ？",
        sub="東海道 ｜ 53の宿場といまの駅",
        head="駅が無いのは？",
        lines=[
            ("東海道ゴジュウサンツギの宿場で、近くに駅が無い町は、いくつある？", "53の宿場町|駅が無いのは？", C_ROAD),
            ("宿場の中心から、3キロ以内に駅が無いのは、6つだけです。", "3km以内に駅が無い|宿場は6つだけ", C_DATA),
            ("6つとも、箱根の峠や、鈴鹿の峠のような、坂のそばにあります。", "箱根や鈴鹿など|どれも坂のそば", "江戸宿場データセット・江戸主要街道データセット（CODH）"),
            ("いちばん遠いのは、滋賀県のツチヤマ。駅まで、6.9キロあります。", "滋賀県の土山宿|駅まで6.9km", C_DATA),
            ("東海道線の駅が、1キロ以内の宿場は、半分たらずの26です。", "東海道線の駅が|近い宿場は26", C_DATA),
            ("では、東海道線は、なぜ、昔の東海道から離れたのでしょうか？", "東海道線はなぜ|東海道を離れた？", C_ROAD),
        ],
        basis=["前提", "1 (6 つ。境目が 2.3 km から 4 km で同じ)。posts.csv で数え直した", "2 (箱根峠、宇津ノ谷峠、小夜の中山、潮見坂、鈴鹿峠)", "1 (土山 6.9 km、油日駅)。posts.csv で 6,938 m", "1 (26)。posts.csv で数え直した", "問い。もう 1 本で答える"],
        note="",
        description=f"""東海道五十三次の53の宿場から、いちばん近い駅までの直線の距離を測りました。3km以内に駅が無い宿場は、箱根、岡部、日坂、白須賀、坂下、土山の6つです。いちばん遠い土山宿は、油日駅まで6.9kmです。

距離は、宿場の中心の1点から駅までの直線で、歩く道のりではありません。境目を2.3kmから4kmのどこに置いても6つですが、1kmにすると13、5kmにすると4に変わります。宿場の点を500m動かしても、境目が3kmなら6つのままでした。同じ市や町の別の場所には、駅がある所もあります。

出典・素材
{S_CODH}
{S_N02}
{S_PREF}""",
    ),
    "if-suzuka-line": dict(
        title="もしも東海道線が鈴鹿峠を越えていたら、何キロ短くなった？",
        sub="名古屋から草津まで ｜ 東海道線",
        head="もしも峠を越えたら？",
        lines=[
            ("もしも東海道線が、鈴鹿峠を越えていたら、何キロ短くなった？", "鈴鹿峠を越えたら|何キロ短くなる？", C_RAIL),
            ("名古屋から草津まで、短くなるのは、およそ4キロだけです。", "短くなるのは|およそ4kmだけ", "国土数値情報（鉄道）・江戸主要街道データセットから計算"),
            ("明治のはじめの調査は、鈴鹿の峠を避けて、中山道へ回る案でした。", "明治の調査は|鈴鹿の峠を避けた", "鉄道省『日本鉄道史 上篇』（国立国会図書館） ／ 模式図"),
            ("必要なトンネルは、3キロほど。当時の日本一の、2倍以上です。", "約3kmのトンネル|当時の日本一の2倍", f"模式図 ／ {C_GSI} ／ 福井県建設技術協会"),
            ("関西線と草津線を通ると、東海道線より、8キロ短くなります。", "関西線と草津線は|8kmも短い", C_RAIL),
            ("では、東海道の宿場で、近くに駅が無いのは、いくつあるでしょうか？", "東海道の宿場町|駅が無いのは？", "模式図"),
        ],
        basis=["4", "4 (125.0 km と 120.8 km)。trial/05 を流し直して 125.0 km、関西線の名古屋〜桑名 24.4 km と、江戸の道の桑名〜草津 96.4 km で 120.8 km", "3 (1871 年 1 月の報告、画像 308)", "4 (25 ‰ までの坂で約 3.1 km、柳ケ瀬 1,352 m の約 2.3 倍)。trial/04 の計算を流し直して 3.1 km (数え方で 2.8〜3.3 km)", "4 (柘植回り 117.0 km)", "問い。もう 1 本で答える"],
        note="『日本鉄道史』の引用は自動の読み取りなので、公開の前に国立国会図書館の画像 308 で確かめる。鈴鹿の長さとトンネルの計算は、2026-12-24 の事実の確認で流し直して合った",
        description=f"""もしも東海道線が、江戸時代の東海道と同じように鈴鹿峠を越えていたら、と計算しました。名古屋から草津まで、いまの東海道線は125.0km、江戸の道どおりなら120.8kmで、短くなるのは約4kmです。いまある関西線と草津線を通ると117.0kmで、東海道線より8km短くなります。

江戸の道の真下に線路を通すとした、目安の計算です。1000mで25mまでの坂とすると、約3.1kmのトンネルが必要でした。曲がり、橋、地質は入れていません。名古屋と桑名の間は、海を渡る代わりに関西線の線を使いました。東海道線が全部つながった1889年に、日本でいちばん長かったトンネルは、柳ケ瀬トンネルの1,352mです。関ケ原を通ることになった事情には、中山道の鉄道が先に造られていたこともあります。

出典・素材
明治の調査　鉄道省『日本鉄道史 上篇』（国立国会図書館デジタルコレクション） https://dl.ndl.go.jp/pid/2127152
柳ケ瀬トンネル　福井県建設技術協会 https://zenkenfukui.jp/inheritance/yanagase.php
{S_CODH}
{S_N02}
標高　{S_GSI}（標高タイル）を加工""",
    ),
}


@lru_cache(1)
def posts():
    return [x for x in csv.DictReader(open(IDEAS / "tokaido-post-town-stations/research/posts.csv")) if x["no"].isdigit()]


@lru_cache(1)
def lines():
    return {k: np.array(v) for k, v in json.loads((HERE / "out/data/tokaido-post-town-stations-lines.json").read_text()).items()}


def gate(a, x, y, s=1.0, color=HIGH, roof=BROWN):
    """宿場の家並みの 1 軒。平たい屋根。"""
    box(a, x - 66 * s, y - 80 * s, x + 66 * s, y, color)
    poly(a, [(x - 88 * s, y - 78 * s), (x + 88 * s, y - 78 * s), (x + 56 * s, y - 128 * s), (x - 56 * s, y - 128 * s)], roof)
    for d in (-34, 0, 34):
        box(a, x + d * s - 11 * s, y - 56 * s, x + d * s + 11 * s, y, BG)


def snake(i):
    row, k = divmod(i, 9)
    return 105 + 96 * (k if row % 2 == 0 else 8 - k), 330 + 118 * row


def posts_no_station(j, u):
    if j in (0, 5):
        cam = drift(fit(135.5, 34.2, 140.1, 36.1, (40, 230, 950, 850)), u, 0.05)
        a = land(cam)
        road = xy(cam, lines()["road"])
        if j == 0:
            line(a, road, HIGH, 9)
            for i, x in enumerate(posts()):
                q = seg(u, 0.01 * i, 0.01 * i + 0.05)
                if q:
                    dot(a, *xy(cam, (float(x["lon"]), float(x["lat"]))), 13 * q, WHITE, 3)
            put(a, 60, 130, "東海道", 150, WHITE, 1, "l")
            put(a, 60, 900, "53の宿場町", 130, WHITE, 1, "l")
            run(a, road, u, CORAL)
        else:
            line(a, road, HIGH, 9)
            line(a, xy(cam, lines()["rail"]), MINT, 9, max(0.02, seg(u, 0.05, 0.6)))
            put(a, 60, 130, "東海道", 120, HIGH, 1, "l")
            put(a, 60, 270, "東海道線", 120, MINT, 1, "l")
            ask(a, 490, 900, 270, WHITE, 1, u)
        return a
    if j == 1:
        a = blank()
        p = [snake(i) for i in range(53)]
        line(a, p, HIGH, 10, halo=False)
        n = 53 * seg(u, 0, 0.5)
        k = 0
        for i, x in enumerate(posts()):
            far = float(x["d_any"]) > 3000 and i < n
            k += far
            dot(a, *p[i], 38 if far else 24, CORAL if far else MINT if i < n else GREY)
            if far:
                ring(a, *p[i], 50 + 6 * math.sin(u * 22 + i), CORAL, 6)
        put(a, 60, 130, "駅が無い宿場", 104, WHITE, 1, "l")
        put(a, 930, 130, f"{k}", 250, CORAL, 1, "r")
        return a
    if j == 2:
        a = blank()
        x = np.linspace(0, 1080, 200)
        h = 230 * np.exp(-(((x - 250) / 120) ** 2)) + 180 * np.exp(-(((x - 760) / 130) ** 2))
        poly(a, np.vstack([np.stack([x, 620 - h], 1), [(1080, 1080), (0, 1080)]]), mix(GREEN, BG, 0.25))
        line(a, np.stack([x, 616 - h], 1), HIGH, 10, halo=False)
        i = int(np.clip(u, 0, 0.999) * 199)
        person(a, x[i], 612 - h[i], 0.8, WHITE)
        put(a, 250, 270, "箱根峠", 110, WHITE)
        put(a, 760, 320, "鈴鹿峠", 110, WHITE, seg(u, 0.35, 0.5))
        for k, n in enumerate(NONE):
            q = seg(u, 0.08 * k, 0.08 * k + 0.1)
            put(a, 180 + 305 * (k % 3), 760 + 150 * (k // 3), n, 96, CORAL, q)
        note(a)
        return a
    if j == 3:
        a = blank()
        gate(a, 170, 800, 1.5)
        box(a, 740, 640, 930, 800, ICE)
        put(a, 835, 720, "駅", 110, WHITE)
        put(a, 170, 540, "土山宿", 100, WHITE)
        line(a, [(60, 806), (930, 806)], GREY, 10, halo=False)
        person(a, 290 + 420 * u, 800, 0.95, WHITE)
        number(a, u, 6.9, "km", 260, 340, CORAL, form=".1f", end=0.5)
        put(a, 490, 930, "いちばん近い油日駅まで", 80, WHITE)
        note(a, "直線の距離")
        return a
    a = blank()
    put(a, 60, 110, "東海道線の駅が近い", 96, WHITE, 1, "l")
    k = 0
    n = 53 * seg(u, 0, 0.5)
    for i, x in enumerate(posts()):
        on = float(x["d_tokaido"]) <= 1000
        k += on and i < n
        c, y = 60 + 97 * (i % 9), 215 + 97 * (i // 9)
        box(a, c, y, c + 80, y + 80, MINT if on and i < n else LAND)
    i = int(u * 53 * 0.999)
    ring(a, 100 + 97 * (i % 9), 255 + 97 * (i // 9), 54, WHITE, 6)
    put(a, 480, 920, f"{k}", 250, MINT, 1, "r")
    put(a, 510, 950, "／53宿", 120, WHITE, 1, "l")
    return a


SUZUKA = (136.337, 34.893)


def if_suzuka_line(j, u):
    if j in (0, 4):
        cam = drift(fit(135.88, 34.78, 136.98, 35.46, (40, 220, 950, 930)), u, 0.04)
        a = ground("suzuka-wide", cam)
        old = lines()["road"]
        # 名古屋から草津までの東海道。熱田と桑名の間は海なので描かない
        k = np.where((old[:, 0] < 136.70) & (old[:, 0] > 135.96))[0]
        road, rail, tsuge = xy(cam, old[k]), xy(cam, lines()["nagoya"]), xy(cam, lines()["tsuge"])
        line(a, rail, MINT, 13)
        if j == 0:
            line(a, road, HIGH, 11, max(0.02, seg(u, 0.05, 0.5)), DASH)
            pin(a, xy(cam, SUZUKA), "鈴鹿峠", 0, 90, 100, WHITE, 1, 24)
            pulse(a, xy(cam, SUZUKA), u)
            run(a, rail, u, MINT)
        else:
            line(a, tsuge, CORAL, 13, max(0.02, seg(u, 0.02, 0.45)))
            run(a, tsuge, seg(u, 0.45, 1), WHITE)
            put(a, *(xy(cam, (136.45, 34.86)) + [0, 75]), "8km短い", 150, CORAL, seg(u, 0.35, 0.5))
        put(a, *(xy(cam, (136.5, 35.33)) + [-10, -95]), "東海道線", 92, MINT)
        pin(a, rail[0], "名古屋", 0, -80, 88, WHITE)
        pin(a, rail[-1], "草津", 0, 90, 88, WHITE)
        return a
    if j == 1:
        a = blank()
        hbars(a, u, [("東海道線", 125.0, "125.0km", MINT), ("鈴鹿越え", 120.8, "120.8km", CORAL)], 130, 240, h=100, size=100, word=72, end=0.45)
        put(a, 60, 700, "差はおよそ", 100, WHITE, 1, "l")
        number(a, u, 4, "km", 850, 290, WHITE, start=0.45, end=0.5, x=560)
        dot(a, 60 + 870 * u, 628, 15, WHITE)
        note(a, "江戸の道どおりに線路を通した目安")
        return a
    if j == 2:
        a = blank()
        mountain(a, 520, 690, 520, 400, GREEN)
        put(a, 520, 560, "鈴鹿の峠", 96, WHITE)
        p = np.array([(60, 860), (190, 690), (250, 380), (420, 170), (620, 170), (800, 380), (860, 690), (930, 860)], float)
        t = np.linspace(0, 1, 90)
        s = np.linspace(0, 1, len(p))
        c = np.stack([np.interp(t, s, p[:, i]) for i in (0, 1)], 1)
        c = np.stack([np.convolve(np.pad(c[:, i], 6, "edge"), np.ones(13) / 13, "valid") for i in (0, 1)], 1)
        line(a, c, MINT, 15, max(0.02, seg(u, 0.02, 0.6)))
        run(a, c, seg(u, 0.05, 0.98), WHITE)
        cross(a, 520, 780, 60, CORAL, seg(u, 0.35, 0.5))
        put(a, 520, 90, "中山道へ回る", 104, MINT)
        put(a, 490, 960, "明治の調査の案", 100, WHITE)
        return a
    if j == 3:
        a = blank()
        x = np.linspace(0, 1000, 120)
        y = 560 - 380 * np.exp(-(((x - 490) / 210) ** 2)) + 14 * np.sin(x / 28)
        poly(a, np.vstack([np.stack([x, y], 1), [(1000, 640), (0, 640)]]), GREEN)
        line(a, [(0, 560), (1000, 560)], HIGH, 16, halo=False)
        q = seg(u, 0.05, 0.45)
        line(a, [(180, 560), (180 + 630 * max(q, 0.01), 560)], CORAL, 34, halo=False)
        train(a, 100 + 800 * u, 548, 0, 0.8, ICE)
        put(a, 490, 124, "鈴鹿峠", 120, WHITE)
        note(a, "1000mで25mまでの坂とした計算", y=26)
        put(a, 60, 725, "必要な長さ", 76, WHITE, 1, "l")
        put(a, 930, 725, "約3.1km", 100, CORAL, seg(u, 0.25, 0.4), "r")
        w = 870 * seg(u, 0.05, 0.4)
        box(a, 60, 785, 60 + max(w, 4), 835, CORAL)
        put(a, 60, 900, "当時の日本一", 76, WHITE, 1, "l")
        put(a, 930, 900, "1.35km", 100, MINT, seg(u, 0.5, 0.65), "r")
        box(a, 60, 960, 60 + max(870 * 1.352 / 3.1 * seg(u, 0.45, 0.65), 4), 1010, MINT)
        return a
    a = blank()
    for i in range(5):
        gate(a, 120 + 185 * i, 800, 1.05, HIGH, (BROWN, GREEN)[i % 2])
    line(a, [(0, 812), (1080, 812)], HIGH, 12, halo=False)
    for k in range(3):
        person(a, (u * 700 + 330 * k) % 1000, 960, 1.0, (WHITE, ICE, MINT)[k])
    ask(a, 490, 380, 420, WHITE, 1, u)
    put(a, 490, 110, "駅が無い宿場は？", 110, WHITE)
    return a
