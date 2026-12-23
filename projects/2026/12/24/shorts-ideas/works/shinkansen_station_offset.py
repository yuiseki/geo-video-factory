"""街の中心から離れた新幹線の駅。根拠は projects/_ideas/shinkansen-station-offset/research/findings.md。"""

import csv

from kit import *

C_N02 = "国土数値情報（鉄道）から計算 ／ 直線の距離"
C_KOKKAI = "国会会議録（1960年2月13日 衆議院）"
S_N02 = "駅の位置　国土数値情報（鉄道 N02-25、国土交通省）を加工"
HOW = "駅から街の中心の駅（市の代表の在来線の駅）までの直線距離です。中心の駅は、地図動画の制作側で選びました。山形新幹線と秋田新幹線は入れていません。"
SHIN = "新横浜 新富士 新大阪 新神戸 新倉敷 新尾道 新岩国 新山口 新下関 新白河 新花巻 新青森 新潟 新高岡 新函館北斗 新鳥栖 新大牟田 新玉名 新八代 新水俣 新大村".split()

relief("sso-hakodate", 140.35, 41.6, 141.05, 42.1, high=1500)
relief("sso-gifu", 136.2, 34.95, 137.15, 35.72, high=1500)

WORKS = {
    "farthest-station": dict(
        probe="",
        title="街の中心からいちばん遠い新幹線の駅は、何キロ離れている？",
        sub="全国の新幹線 ｜ 103駅",
        head="いちばん遠い駅は？",
        lines=[
            ("街の中心から、いちばん遠い新幹線の駅は、何キロ離れている？", "街からいちばん遠い|新幹線の駅は？", "模式図"),
            ("新函館北斗駅です。街の中心の函館駅まで、16キロあります。", "新函館北斗駅|函館駅まで約16km", f"{C_N02} ／ {C_GSI}"),
            ("岐阜羽島駅も、岐阜駅から、12キロ離れています。", "岐阜羽島駅も|岐阜駅から12km", C_N02),
            ("ただ、新幹線の103駅のうち、離れた駅は42だけです。", "103駅のうち|離れた駅は42", C_N02),
            ("もし函館駅を通ると、まっすぐに近い道より、7キロほど遠回りです。", "函館駅を通ると|約7km遠回り", f"{C_N02} ／ {C_GSI}"),
            ("では、新が付く21の駅で、街の中心にある駅は、いくつ？", "「新」が付く21駅|街の中心はいくつ？", S_N02.split("　")[1]),
        ],
        basis=["いちばん離れた駅", "いちばん離れた駅 (15.89 km) / 弱い所 (函館を中心にとった答え)", "いちばん離れた駅 (12.23 km)", "離れた駅の数 (42 と 61)", "遠回りだけでは説明できない (函館は 6.8 km)", "離れた駅の数 (別の回で答える)"],
        note="1 位は駅名に入る 2 つの町のうち遠いほうで測った答え。概要欄に断りあり。",
        description=f"""新幹線の103駅で、街の中心の駅までの距離を測りました。いちばん遠いのは新函館北斗駅で、函館駅まで15.89kmです。岐阜羽島駅は岐阜駅まで12.23km、新山口駅は山口駅まで11.73km、新倉敷駅は倉敷駅まで8.97kmです。103駅のうち61駅は、街の中心の駅と同じ所にあります。

{HOW}駅名に2つの町が入る駅は、遠いほうの町の中心で測りました。新函館北斗駅は、北斗市の中心とした上磯駅までなら9.47km、北斗市役所までなら8.94kmです。近いほうの町で測ると、いちばん遠いのは新山口駅になります。7キロの遠回りは、前後の駅を直線で結んだ長さの差（6.8km）で、山や曲がりは入れていません。

出典・素材
{S_N02}
標高　{S_GSI}（標高タイル）を加工""",
    ),
    "shin-stations": dict(
        probe="",
        title="新幹線の「新」が付く21の駅、街の中心にあるのはいくつ？",
        sub="全国の新幹線 ｜ 「新」の付く駅",
        head="街の中心はいくつ？",
        lines=[
            ("新幹線の、新が付く21の駅で、街の中心の駅は、いくつ？", "「新」が付く21駅|街の中心はいくつ？", "駅名：国土数値情報（鉄道）"),
            ("新潟駅の1つだけです。ほかの20駅は、街の中心から離れています。", "新潟駅の1つだけ|20駅は離れている", f"{C_N02} ／ 街の中心＝市の代表の在来線の駅 ／ 県の形：国勢調査の境界データ"),
            ("新潟は、もとからの地名で、新しい駅という意味ではありません。", "新潟の「新」は|もともとの地名", "国土数値情報（鉄道）から分類"),
            ("いちばん街に近い新神戸駅でも、三ノ宮駅から、1.4キロあります。", "いちばん近くても|新神戸駅の1.4km", C_N02),
            ("ところが新横浜駅の近くの人口は、25年でほぼ2倍に増えました。", "新横浜駅の近くは|人口がほぼ2倍", "国勢調査 1995年・2020年（駅から1km、メッシュから計算）"),
            ("あなたの街の新幹線の駅は、真ん中と郊外の、どちらですか？", "あなたの街の駅は|真ん中？ 郊外？", "模式図"),
        ],
        basis=["離れた駅の数 (21 駅)", "離れた駅の数 (新潟を除く 20 駅)", "離れた駅の数 (地名の新潟)", "research/summary.csv (新神戸 1.38 km)", "街は駅へ寄ったか (16,734 人から 32,806 人、1.96 倍)", "問いかけ"],
        note="",
        description=f"""名前が「新」で始まる新幹線の駅は21あります。このうち、街の中心の駅と同じ所にあるのは、地名の新潟だけです。ほかの20駅は、中心の駅から1.4〜15.9km離れています。

{HOW}神戸の中心は、三ノ宮駅にしました。駅名に2つの町が入る新函館北斗駅は、遠いほうの函館駅で測りました。新横浜駅から1kmの人口は、1995年の16,734人から2020年の32,806人になりました。500mと250mの升から出した目安で、増えた理由が新幹線だけとは言えません。

出典・素材
{S_N02}
人口　「国勢調査」（総務省統計局）の地域メッシュ統計を加工
{S_PREF}""",
    ),
    "gifu-hashima": dict(
        probe="",
        title="岐阜羽島駅は、なぜ岐阜駅から12キロも離れている？",
        sub="東海道新幹線 ｜ 岐阜県",
        head="なぜ岐阜駅から遠い？",
        lines=[
            ("新幹線の岐阜羽島駅は、なぜ岐阜駅から、12キロも離れている？", "岐阜羽島駅は|なぜ岐阜駅から遠い？", f"{C_N02} ／ 線路：{OSM} ／ {C_GSI}"),
            ("岐阜市を回ると、100億円と15分が、余計にかかるとされたからです。", "岐阜市を回ると|100億円と15分", C_KOKKAI),
            ("国に出した申請に、羽島の名は無く、岐阜県に1か所、とだけありました。", "はじめの申請は|岐阜県に1か所だけ", "国会会議録（1964年6月5日 参議院）"),
            ("国鉄は、関ケ原の坂の手前に、列車が待つ場所も必要でした。", "関ケ原の坂の手前に|列車が待つ場所", "国会会議録（1964年6月5日 参議院）"),
            ("羽島は、土地の値段が割合に安い、という説明もありました。", "羽島の土地は|割合に安い", "国会会議録（1964年6月2日 衆議院）"),
            ("もし新幹線が岐阜駅を通っていたら、何キロ遠回りだったでしょうか？", "もし岐阜駅を通れば|何キロ遠回り？", f"線路：{OSM} ／ {C_GSI}"),
        ],
        basis=["いちばん離れた駅 (12.23 km)", "岐阜羽島 (1960-02-13 運輸大臣の答弁)", "岐阜羽島 (1959 年 11 月の申請。1964-06-05 の答弁)", "岐阜羽島 (1964-06-05 の答弁)", "岐阜羽島 (1964-06-02 の答弁)", "遠回りだけでは説明できない (直線の計算で 12.5 km。答えは概要欄)"],
        note="政治家の働きかけの話は画面で扱わず、概要欄に 1 文だけ。",
        description=f"""岐阜羽島駅は、岐阜駅から直線で12.23km離れています。1960年2月13日の国会で、運輸大臣は、岐阜市を回ると約100億円かかり、15分ほど遅れると答えました。国鉄は、関ケ原の勾配の手前で列車を待たせる設備の必要も説明しています。1964年の国会では、政治家から駅を求める話があったことも語られました。線路を曲げて羽島へ寄せたという説を支える一次資料は、見つかりませんでした。

新幹線がもし岐阜駅を通ると、前後の駅を直線で結ぶ計算で、12.5km長くなります。山や曲がりは入れていません。坂の図は模式図です。

出典・素材
国会会議録検索システム https://kokkai.ndl.go.jp/txt/103405261X00919600213/117
同 https://kokkai.ndl.go.jp/txt/104615261X02219640605/156
同 https://kokkai.ndl.go.jp/txt/104605261X02019640602/6
{S_N02}
線路の形　{S_OSM}
標高　{S_GSI}（標高タイル）を加工""",
    ),
}


@lru_cache(1)
def rows():
    p = IDEAS / "shinkansen-station-offset/research/"
    far = {r["station"]: float(r["cent_max"] or 0) for r in csv.DictReader(open(p / "summary.csv"))}
    return {r["station"]: ((float(r["x"]), float(r["y"])), far[r["station"]]) for r in csv.DictReader(open(p / "distances.csv"))}


def at(name):
    return rows()[name][0]


HAKODATE, GIFU = (140.7264, 41.7738), (136.7566, 35.4095)


def bullet(a, x, y, s=1.0, color=ICE, cars=2):
    """新幹線。x は先頭の先、y はレール。右向き。"""
    for i in range(cars):
        o = x - (i * 240 + (150 if i else 0)) * s
        w = 230 * s
        if i == 0:
            t = np.linspace(0, 1, 20)
            nose = np.stack([x - 170 * s * (1 - t) ** 1, y - (112 - 92 * t**2.2) * s], 1)
            poly(a, np.vstack([[(x - 385 * s, y - 16 * s), (x - 385 * s, y - 112 * s)], nose, [(x - 8 * s, y - 16 * s)]]), color)
            box(a, x - 385 * s, y - 44 * s, x - 20 * s, y - 34 * s, WATER)
            for k in range(3):
                box(a, x - (365 - 62 * k) * s, y - 92 * s, x - (325 - 62 * k) * s, y - 62 * s, BG)
            poly(a, [(x - 150 * s, y - 98 * s), (x - 112 * s, y - 92 * s), (x - 96 * s, y - 72 * s), (x - 150 * s, y - 72 * s)], BG)
        else:
            box(a, o - w, y - 112 * s, o, y - 16 * s, color)
            box(a, o - w, y - 44 * s, o, y - 34 * s, WATER)
            for k in range(3):
                box(a, o - (210 - 62 * k) * s, y - 92 * s, o - (170 - 62 * k) * s, y - 62 * s, BG)
    line(a, [(0, y), (1080, y)], GREY, 9, halo=False)


def skyline(a, x, y, q=1.0, s=1.0):
    for i, (dx, w, h) in enumerate(((-150, 90, 260), (-55, 100, 400), (50, 90, 320), (145, 90, 210))):
        building(a, x + dx * s, y, w * s, h * s * q, GREY if i % 2 else HIGH, MINT)


def plate(a, x, y, name, q=1.0, color=HIGH, size=120):
    """駅名の板。"""
    w = r.font(size).getlength(name) / 2 + 50
    box(a, x - w, y - size * 0.95, x + w, y + size * 0.95, color, q)
    box(a, x - w, y + size * 0.68, x + w, y + size * 0.82, mix(MINT, BG, 0.4), q)
    put(a, x, y - 8, name, size, WHITE, q)


def farthest_station(j, u):
    if j == 0:
        a = blank()
        box(a, 0, 800, 1080, 1080, LAND)
        skyline(a, 190, 800)
        x = 560 + 270 * seg(u, 0.0, 0.6) + 60 * u
        bullet(a, min(x + 90, 1075), 800, 0.9)
        line(a, [(190, 880), (x - 60, 880)], CORAL, 16, halo=False)
        for v in (190, x - 60):
            line(a, [(v, 850), (v, 910)], CORAL, 16, halo=False)
        put(a, 190, 330, "街の中心", 92, WHITE)
        put(a, 700, 590, "新幹線の駅", 84, ICE)
        put(a, 490, 985 + 6 * math.sin(u * 22), "何キロ？", 150, WHITE)
        return a
    if j in (1, 4):
        cam = drift(fit(140.42, 41.68, 140.98, 42.06, (0, 60, 980, 1040)), u, 0.05)
        a = ground("sso-hakodate", cam)
        n, h = xy(cam, at("新函館北斗")), xy(cam, HAKODATE)
        t = xy(cam, between("北海道", "木古内", "新函館北斗"))
        line(a, t, ICE, 13)
        if j == 1:
            q = seg(u, 0.1, 0.5)
            line(a, [n, n + (h - n) * max(q, 0.01)], CORAL, 16)
            pin(a, n, "新函館北斗駅", 0, -80, 88)
            pin(a, h, "函館駅", 0, 85, 88)
            put(a, 60, 640, f"{15.89 * max(q, 0.02):.0f}km", 210, CORAL, 1, "l")
            note(a, "北斗市の中心の駅からなら約9km", y=1040)
            return a
        q = seg(u, 0.05, 0.55)
        k = xy(cam, [(140.44, 41.70), HAKODATE, at("新函館北斗")])
        line(a, cut(k, 0, max(q, 0.01)), CORAL, 13, 1, DASH)
        north = xy(cam, [at("新函館北斗"), (140.50, 42.06)])
        line(a, north, ICE, 13, 1, DASH)
        put(a, 230, 165, "札幌へ", 84, ICE)
        pin(a, n, "新函館北斗駅", 40, 0, 84)
        pin(a, h, "函館駅", 0, 85, 88)
        put(a, 60, 590, "+約7km", 180, CORAL, seg(u, 0.4, 0.55), "l")
        run(a, k, (u * 1.6) % 1, WHITE)
        note(a, "点線は、直線でつないだ計算の線")
        return a
    if j == 2:
        a = blank()
        put(a, 60, 90, "中心の駅までの距離", 84, WHITE, 1, "l")
        hbars(a, u, [("新函館北斗", 15.89, "15.9km", GREY), ("岐阜羽島", 12.23, "12.2km", CORAL), ("新山口", 11.73, "11.7km", GREY), ("新倉敷", 8.97, "9.0km", GREY)], y0=220, step=220, h=74, size=100, word=84, end=0.6)
        x = 60 + 870 * 12.23 / 15.89
        if u > 0.6:
            pulse(a, (x, 220 + 220 + 93), u, WHITE, 38)
        return a
    if j == 3:
        a = blank()
        cells(a, u, 103, 42, CORAL, LAND, 13, 50, 330, 890, 0.05, 0.5)
        number(a, u, 42, "駅", 150, 230, CORAL, end=0.5, x=230)
        put(a, 945, 185, "103駅のうち", 72, WHITE, 1, "r")
        k = int(u * 40) % 42
        s = 890 / 13
        if u > 0.5:
            ring(a, 50 + s * (k % 13 + 0.5), 330 + s * (k // 13 + 0.5), 32, WHITE, 6)
        put(a, 490, 945, "61駅は街の中心", 100, WHITE, seg(u, 0.55, 0.68))
        return a
    a = blank()
    box(a, 0, 890, 1080, 1080, LAND)
    for v in (250, 730):
        box(a, v - 16, 480, v + 16, 890, GREY)
    names = [n for n in SHIN if n not in ("新潟", "新函館北斗")]
    f = u * 7
    k, g = int(f), f - int(f)
    plate(a, 490, 380, names[(k * 5) % len(names)], 1, HIGH, 170)
    put(a, 490, 690 + 6 * math.sin(u * 20), "いくつ？", 200, MINT)
    line(a, [(120, 940), (120 + 760 * max(g, 0.01), 940)], MINT, 14, halo=False)
    return a


def shin_stations(j, u):
    if j == 0:
        a = blank()
        put(a, 490, 420, "新", 480, WHITE)
        for i in range(21):
            t = -math.pi / 2 + 2 * math.pi * i / 21
            q = seg(u, 0.02 + i * 0.02, 0.06 + i * 0.02)
            c = MINT if int(u * 30) % 21 == i else ICE
            dot(a, 490 + 415 * math.cos(t), 445 + 385 * math.sin(t), 26 * max(q, 0.05), c)
        put(a, 490, 945, "21駅のうち？", 140, WHITE, seg(u, 0.1, 0.25))
        return a
    if j == 1:
        cam = drift(JAPAN, u, 0.05)
        a = land(cam)
        for i, n in enumerate(SHIN):
            p = xy(cam, at(n))
            q = seg(u, 0.02 + 0.015 * i, 0.08 + 0.015 * i)
            if n != "新潟":
                dot(a, *p, 15 * max(q, 0.05), CORAL)
        p = xy(cam, at("新潟"))
        q = seg(u, 0.4, 0.5)
        dot(a, *p, 26, MINT)
        pulse(a, p, u, MINT, 42)
        put(a, p[0] - 40, p[1] - 110, "新潟", 130, MINT, 1, "r")
        put(a, 60, 150, "1駅だけ", 170, WHITE, q, "l")
        put(a, 930, 930, "20駅は離れている", 84, CORAL, seg(u, 0.5, 0.62), "r")
        note(a, "街の中心＝市の代表の在来線の駅", x=930, y=1025, anchor="r")
        return a
    if j == 2:
        a = blank()
        q = seg(u, 0.4, 0.6)
        plate(a, 490, 260, "新潟", 1, HIGH, 230)
        line(a, [(250, 500), (250 + 480 * max(seg(u, 0.05, 0.3), 0.01), 500)], MINT, 18, halo=False)
        put(a, 490, 555, "2字で1つの地名", 92, MINT, seg(u, 0.15, 0.3))
        plate(a, 320 - 60 * q, 790, "新", 1, HIGH, 170)
        plate(a, 600 + 50 * q, 790, "横浜", 1, HIGH, 170)
        put(a, 315 - 60 * q, 995, "新しい", 84, CORAL, q)
        put(a, 620 + 50 * q, 995, "地名", 84, WHITE, q)
        ring(a, 315 - 60 * q, 790, 175 + 5 * math.sin(u * 20), CORAL, 8)
        return a
    if j == 3:
        a = blank()
        x = lambda km: 80 + 820 * km / 16  # noqa: E731
        put(a, 60, 110, "中心の駅からの距離", 84, WHITE, 1, "l")
        line(a, [(80, 760), (920, 760)], GREY, 10, halo=False)
        for v in (0, 5, 10, 15):
            line(a, [(x(v), 745), (x(v), 785)], GREY, 8, halo=False)
            put(a, x(v), 840, f"{v}km" if v else "0", 60, GREY)
        ds = sorted((rows()[n][1], n) for n in SHIN if n != "新潟")
        level = []
        for i, (d, n) in enumerate(ds):
            k = sum(abs(x(d) - v) < 44 for v in level)
            level.append(x(d))
            q = seg(u, 0.02 + i * 0.02, 0.12 + i * 0.02)
            dot(a, x(d), 760 - 34 - 50 * k - 500 * (1 - q) * 0.8, 21, MINT if n == "新神戸" else CORAL, 3)
        pulse(a, (x(1.38), 726), u, WHITE, 32)
        put(a, 60, 280, "新神戸", 100, MINT, seg(u, 0.35, 0.45), "l")
        put(a, 940, 280, "1.4km", 150, MINT, seg(u, 0.4, 0.5), "r")
        put(a, 490, 975, "15.9kmは新函館北斗", 84, WHITE, seg(u, 0.6, 0.7))
        return a
    if j == 4:
        a = blank()
        put(a, 490, 90, "新横浜駅から1kmの人口", 80, WHITE)
        for x, y0, n, c, year, t in ((250, 0, 17, GREY, "1995年", 0.0), (710, 0, 33, MINT, "2020年", 0.2)):
            for i in range(n):
                q = seg(u, t + 0.01 * i, t + 0.05 + 0.01 * i)
                if q > 0:
                    person(a, x - 165 + 66 * (i % 6), 770 - 98 * (i // 6), 0.66 * q, c)
            put(a, x, 850, year, 90, WHITE)
        put(a, 250, 960, "1.7万人", 110, WHITE)
        put(a, 710, 960, "3.3万人", 110, MINT, seg(u, 0.42, 0.52))
        put(a, 270, 285 + 6 * math.sin(u * 22), "約2倍", 150, MINT, seg(u, 0.55, 0.68))
        return a
    a = blank()
    box(a, 0, 760, 1080, 1080, LAND)
    s = 0.5 + 0.5 * math.sin(u * 11 - 1.6)
    skyline(a, 260, 760)
    for i, x in enumerate((640, 740, 850, 940)):
        tree(a, x, 760, 1.0 + 0.25 * (i % 2))
    x = 250 + 480 * s
    line(a, [(60, 860), (960, 860)], GREY, 14, halo=False)
    box(a, x - 105, 790, x + 105, 860, ICE)
    poly(a, [(x - 130, 795), (x + 130, 795), (x + 95, 740), (x - 95, 740)], CORAL)
    put(a, 270, 960, "真ん中", 104, MINT if s < 0.5 else WHITE)
    put(a, 760, 960, "郊外", 104, MINT if s >= 0.5 else WHITE)
    put(a, 490, 170, "駅はどっち？", 140, WHITE)
    return a


def gifu_hashima(j, u):
    wide = fit(136.42, 35.17, 136.98, 35.5, (0, 80, 980, 1010))
    if j in (0, 5):
        cam = drift(wide, u, 0.05)
        a = ground("sso-gifu", cam)
        t = xy(cam, between("東海道", "名古屋", "米原"))
        line(a, t, ICE, 14)
        h, g, n = xy(cam, at("岐阜羽島")), xy(cam, GIFU), xy(cam, at("名古屋"))
        if j == 0:
            q = seg(u, 0.05, 0.45)
            line(a, [g, g + (h - g) * max(q, 0.01)], CORAL, 16)
            put(a, 60, 380, "12km", 190, CORAL, seg(u, 0.25, 0.4), "l")
            run(a, t, u, WHITE)
        else:
            m = xy(cam, tuple(tracks_at("米原")))
            k = np.array([n, g, m])
            line(a, cut(k, 0, max(seg(u, 0.02, 0.6), 0.01)), CORAL, 14, 1, DASH)
            put(a, 60, 160, "+何km？", 170, WHITE, 1, "l")
            run(a, k, (u * 1.5) % 1, WHITE)
        pin(a, h, "岐阜羽島駅", 0, 85, 92)
        pin(a, g, "岐阜駅", 45, -20, 100)
        pin(a, n, "名古屋駅", 0, -85, 84)
        return a
    if j == 1:
        a = blank()
        put(a, 490, 95, "岐阜市を回ると", 100, WHITE)
        q = seg(u, 0.05, 0.4)
        for i in range(10):
            if q * 10 > i:
                box(a, 80, 640 - 36 * i, 400, 668 - 36 * i, mix(GREEN, HIGH, 0.35))
                dot(a, 240, 654 - 36 * i, 10, WHITE, 0)
        dot(a, 730 + 140 * math.cos(u * 25), 480 + 140 * math.sin(u * 25), 14, WHITE)
        put(a, 245, 790 + 10 * math.sin(u * 20), "+100", 170, CORAL)
        put(a, 245, 935, "億円", 120, WHITE)
        c, g = (730, 480), seg(u, 0.35, 0.65)
        dot(a, *c, 190, HIGH, 0)
        z = np.linspace(-math.pi / 2, -math.pi / 2 + math.pi / 2 * max(g, 0.01), 40)
        poly(a, np.vstack([[c], np.stack([c[0] + 175 * np.cos(z), c[1] + 175 * np.sin(z)], 1)]), CORAL)
        for i in range(12):
            e = math.pi / 6 * i
            dot(a, c[0] + 160 * math.cos(e), c[1] + 160 * math.sin(e), 8, BG, 0)
        line(a, [c, (c[0] + 140 * math.cos(z[-1]), c[1] + 140 * math.sin(z[-1]))], BG, 14, halo=False)
        put(a, 730, 790 - 10 * math.sin(u * 20), "+15", 170, CORAL)
        put(a, 730, 935, "分", 120, WHITE)
        return a
    if j == 2:
        a = blank()
        box(a, 130, 60, 850, 1010, HIGH)
        put(a, 490, 170, "駅の申請", 110, WHITE)
        put(a, 490, 285, "1959年11月", 84, WHITE)
        for i in range(3):
            line(a, [(220, 385 + 62 * i), (220 + 540 * max(seg(u, 0.03 + 0.08 * i, 0.12 + 0.08 * i), 0.01), 385 + 62 * i)], GREY, 18, halo=False)
        s = "岐阜県に"
        put(a, 490, 640, s[: 1 + int(3.99 * seg(u, 0.2, 0.4))], 150, MINT)
        put(a, 490, 810, "1か所", 170, MINT, seg(u, 0.38, 0.5))
        put(a, 490, 945, "羽島の名は無い", 84, CORAL, seg(u, 0.55, 0.68))
        ring(a, 740, 170, 60 + 6 * math.sin(u * 20), CORAL, 9)
        return a
    if j == 3:
        a = blank()
        poly(a, [(0, 800), (560, 800), (980, 480), (1080, 480), (1080, 1080), (0, 1080)], GREEN)
        put(a, 770, 330, "関ケ原の坂", 92, WHITE)
        line(a, [(0, 790), (560, 790), (980, 470), (1080, 470)], GREY, 14, halo=False)
        line(a, [(30, 790), (90, 700), (440, 700), (500, 790)], GREY, 14, halo=False)
        for k in range(2):
            box(a, 110 + 160 * k, 610, 260 + 160 * k, 690, MINT)
            for i in range(3):
                box(a, 126 + 160 * k + 44 * i, 628, 154 + 160 * k + 44 * i, 656, BG)
        put(a, 265, 540, "待つ列車", 92, MINT)
        p = np.array([(-150, 770), (560, 770), (980, 450), (1250, 450)], float)
        f = 0.06 + 0.9 * u
        for d in (0, 0.085):
            q = cut(p, max(0, f - d - 0.075), max(0.001, f - d))
            line(a, q, ICE, 66, halo=False)
        put(a, 490, 900, "追い越す場所", 130, WHITE)
        note(a, y=1022)
        return a
    a = blank()
    poly(a, [(330, 330), (650, 330), (1080, 1080), (-100, 1080)], GREEN)
    for i in range(7):
        t = (i + 1) / 7.5
        y = 330 + 750 * t**1.5
        line(a, [(330 - 430 * (y - 330) / 750, y), (650 + 430 * (y - 330) / 750, y)], mix(GREEN, BG, 0.45), 10, halo=False)
    for i in range(5):
        x0, x1 = 330 + 80 * i, -100 + 295 * i
        line(a, [(x0, 330), (x1, 1080)], mix(GREEN, BG, 0.45), 10, halo=False)
    mountain(a, 260, 335, 520, 190, mix(GREEN, BG, 0.4))
    mountain(a, 700, 335, 620, 130, mix(GREEN, BG, 0.5))
    y = 610 + 10 * math.sin(u * 14)
    box(a, 475, y, 505, y + 350, BROWN)
    box(a, 130, y - 170, 850, y + 130, HIGH)
    put(a, 490, y - 85, "羽島の土地", 104, WHITE)
    put(a, 490, y + 50, "割合に安い", 130, MINT, seg(u, 0.25, 0.4))
    put(a, 490, 95, "国鉄の説明", 104, WHITE)
    return a


def tracks_at(name):
    return r.tracks()["東海道"]["st"][name][:2]
