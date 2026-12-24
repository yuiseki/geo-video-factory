"""12 月 26 日の 8 本。昔の道 (old-roads)、今の鉄道 (rails)、境目と街 (borders)。地図の材料は prep26.py が out/ に置く。"""

from functools import lru_cache
import json
import math
import cv2
import numpy as np
from PIL import Image
import railways as r
from design import BG, CORAL, ICE, MINT, WHITE
from railways import (
    C_RELIEF, DASH, EDGE, GREY, HIGH, JAPAN, LAND, OSM, OUT, S_GSI, S_OSM, S_PREF, ask, between, blank, box, cut, dot, drift, fit,
    line, mix, poly, rgb, ring, seg, shot, tag, tracks, train, xy,
)  # fmt: skip
from shinkansen import arrow, cross, lonlat, put, run, station

GREEN = (80, 137, 104)
SPEC = {
    "h-sagami": (139.24, 35.27, 139.52, 35.42, 2000, 13, 600),
    "h-kanto": (138.2, 34.6, 140.6, 36.3, 3200, 11, 2500),
    "h-fuji": (138.6, 35.09, 138.8, 35.22, 1900, 13, 600),
    "h-hamana": (137.46, 34.63, 137.72, 34.8, 1900, 13, 600),
    "h-west": (129.2, 31.6, 141.4, 38.0, 3600, 10, 2500),
    "h-tokyo": (139.58, 35.56, 139.92, 35.85, 2200, 13, 600),
    "h-airport": (137.9, 34.62, 138.5, 35.16, 2000, 12, 900),
    "h-kokura": (130.6, 33.65, 131.1, 34.05, 1800, 12, 900),
}
r.SPEC.update(SPEC)
r.TINTED |= dict.fromkeys(SPEC, 1)
UP = {"h-tokyo": 9}  # 高さを何倍に強調して塗るか。数 m の崖を見せるため


def terrain(spec=None):
    """下絵を 1 度だけ作る。低い土地も陸として塗る。値の無い所だけが海。"""
    for name in spec or SPEC:
        f = r.base_file(name)
        if f.exists():
            continue
        real = r.dem

        class Lifted:
            def __init__(self, z):
                self.d = real(z)

            def grid(self, *b):
                g, lon, lat = self.d.grid(*b)
                return np.where(np.isnan(g), g, np.maximum(g, 0.1) * UP.get(name, 1)), lon, lat

        r.dem = Lifted
        try:
            a, _ = r.relief(*r.SPEC[name], 1)
        finally:
            r.dem = real
        Image.fromarray(a).save(f)


@lru_cache(None)
def data(name):
    return json.loads((OUT / f"history-{name}.json").read_text())


@lru_cache(None)
def old_road(place, bins=60):
    """OSM の「旧東海道」「東海道」の切れ切れの線を、東西に並べて 1 本の線の列にする。400 m より広い切れ目で分ける。"""
    p = np.array([c for n, q in data("tokaido")[place] if n in ("旧東海道", "東海道") for a, b in zip(q, q[1:])
                  for c in np.linspace(a, b, 6)])
    i = np.round((p[:, 0] - p[:, 0].min()) / np.ptp(p[:, 0]) * bins).astype(int)
    p = np.array([np.median(p[i == k], 0) for k in np.unique(i)])
    gap = np.hypot(np.diff(p[:, 0]) * 91, np.diff(p[:, 1]) * 111) > max(0.4, np.ptp(p[:, 0]) * 91 / bins * 2.2)
    return [q for q in np.split(p, np.flatnonzero(gap) + 1) if len(q) > 1]


@lru_cache(1)
def river():
    """相模川の水面。大きい物だけ。"""
    out = []
    for _, g in data("areas")["river"]:
        for poly_ in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
            c = np.array(poly_[0])
            if np.ptp(c[:, 1]) > 0.008:
                out.append(c)
    return out


C_OLD = f"旧東海道・川：{OSM} ／ 標高：地理院タイルを加工"
SKETCH = "模式図"
S_ROAD = f"道と川の形　{S_OSM}\n標高　{S_GSI}（標高タイル）を加工"
S_LINE = f"線路の形　{S_OSM}\n標高　{S_GSI}（標高タイル）を加工"

META = {
    "sagami-bridge": dict(
        sub="江戸時代の東海道 ｜ 相模川",
        head="なぜ橋が無い？",
        credits=[C_OLD, "国土交通省「相模川水系の流域及び河川の概要」", "模式図 ／ 国土交通省 横浜国道事務所", "模式図 ／ 国土交通省 横浜国道事務所", "模式図 ／ 文化遺産オンライン「旧相模川橋脚」", SKETCH],
        description=f"""江戸時代の東海道は、相模川を「馬入の渡し」の船で越えました。国土交通省の資料は、幕府が江戸の防衛のため、橋を架けることを禁じたと書いています。

理由には諸説があります。国土交通省の別の資料は、渡しで暮らす人への配慮や、橋を架ける技術が未発達だったことも挙げています。同じ東海道の多摩川には、1688年まで橋がありました。鎌倉時代の橋の柱は、1923年の関東大震災と翌年の地震で、水田から現れた物です。

出典・素材
橋を禁じた理由　国土交通省「相模川水系の流域及び河川の概要」
渡し船と川留め　国土交通省 横浜国道事務所のサイト
橋の柱　文化遺産オンライン「旧相模川橋脚」
{S_ROAD}""",
    ),
    "left-fuji": dict(
        sub="江戸時代の東海道 ｜ 静岡県富士市",
        head="富士山がなぜ左に？",
        credits=[SKETCH, C_OLD, C_OLD, C_OLD, "模式図 ／ 広報ふじ（1994年7月5日）", "標高：地理院タイルを加工"],
        description=f"""東海道を江戸から京へ歩くと、富士山はふつう右に見えます。いまの静岡県富士市では、吉原宿が内陸へ移り、道が北へ曲がったので、左に見える所ができました。歌川広重も「左富士」を描きました。

1度目の移転の年は、1639年と1640年の2つの説があります。2度目の移転は、1680年の高潮の後です。宿場の位置は目安です。もう1つの左富士は、神奈川県茅ヶ崎市の南湖にあります。

出典・素材
宿場の移転と左富士　広報ふじ（1994年7月5日、2001年2月5日）、富士山かぐや姫ミュージアム、国土交通省 静岡国道事務所
{S_ROAD}""",
    ),
    "hamana-lake": dict(
        sub="東海道 ｜ 静岡県の浜名湖",
        head="なぜ歩けない？",
        credits=[C_OLD, "模式図 ／ 静岡県「舞阪町の災害史」", "模式図 ／ 湖西市「今切の渡し」展の図録", "模式図 ／ 静岡県「舞阪町の災害史」", "湖西市「今切の渡し」展の図録 ／ 標高：地理院タイルを加工", SKETCH],
        description=f"""浜名湖の南の岸は、昔は陸が続いていて、東海道の旅人は歩いて通れました。1498年の明応地震の津波で陸が切れ、「今切」という湖の口ができたとされています。

歩いたのは湖の中ではなく、湖と海の間の砂の陸と、浜名橋です。陸が切れた年には1499年や1510年とする説もあります。浜名橋は1510年の高波で壊れ、架け直されませんでした。昔の陸の形は模式図です。渡しの長さは「海上一里半」（約6km）といわれ、時代で変わりました。橋は明治時代に一度架かり、18年で無くなりました。

出典・素材
地震と津波　静岡県「舞阪町の災害史」
昔の道と渡し　湖西市「今切の渡し」展の図録
{S_ROAD}""",
    ),
    "pond-line": dict(
        sub="山陽新幹線と東海道新幹線",
        head="なぜ池が10倍？",
        credits=[f"農林水産省「農業用ため池一覧」を加工 ／ {OSM}", "農林水産省「農業用ため池一覧」を加工して計算", "年降水量の平年値（1991〜2020年）：気象庁", SKETCH, "ため池の数：農林水産省（2025年3月） ／ 標高：地理院タイルを加工", SKETCH],
        description=f"""線路から1km以内にある農業用のため池は、東海道新幹線が約250個、山陽新幹線が約2,760個でした。瀬戸内は雨が少なく、大きな川も少ないので、田の水をためる池がたくさんつくられました。

瀬戸内にため池が多い理由は、農林水産省、兵庫県、広島県の資料によります。2つの新幹線の差に当てはめたのは、この動画の考えです。線路にはトンネルの区間も含むので、車窓から見える数ではありません。年間の雨の量は、岡山が1,143mm、静岡が2,327mmです。広島と名古屋のように、差の小さい街もあります。県の数は、兵庫県が21,357か所、広島県が16,348か所です。

出典・素材
ため池　農林水産省「農業用ため池一覧」（2026年3月31日時点）を加工して作成
雨　気象庁の平年値
{S_LINE}""",
    ),
    "akabane-two": dict(
        sub="東京の鉄道 ｜ 都心〜赤羽",
        head="なぜ崖の下と上に？",
        credits=[C_RELIEF, "北区立中央図書館「北区こぼれ話 第75回」", "北区立中央図書館「北区こぼれ話 第75回」", "北区立中央図書館「北区こぼれ話 第75回」", f"{OSM}・地理院タイルから計算", SKETCH],
        description=f"""赤羽へ向かう古い線路は2本あります。上野から崖の下を通る線（1883年、いまの京浜東北線のあたり）と、品川から新宿を回って台地の上を通る線（1885年、いまの埼京線のあたり）です。

先に計画されたのは台地の上の線でしたが、平らで短い上野の線が先にできました。台地の上の線は、横浜へ生糸を運ぶため、新橋〜横浜の鉄道につなぐ線でした。いまの赤羽には、新幹線や貨物の線も通っています。登る高さの合計は、いまの線路のまわりの地形から計算した目安で、約131mと約25mです。長さも20.9kmと9.4kmで違います。地図は、高さを強調して塗りました。

出典・素材
2つの線の経緯　北区立中央図書館「北区こぼれ話 第75回」（黒川徳男、2015年）
{S_LINE}""",
    ),
    "airport-station": dict(
        sub="東海道新幹線 ｜ 静岡空港",
        head="なぜ駅が無い？",
        credits=[C_RELIEF, "JR東海の説明：静岡県の資料（2015年度） ／ 標高：地理院タイルを加工", "距離：静岡新聞（2024年） ／ 標高：地理院タイルを加工", "静岡県の資料（2015年度）", C_RELIEF, f"{OSM} ／ 県の形：国勢調査の境界データ"],
        description=f"""東海道新幹線は、静岡空港の真下を通りますが、駅はありません。静岡県の資料によると、JR東海は「駅間距離が短くダイヤ編成上支障になる」と説明してきました。

静岡県は、駅をつくることを求めてきました。2026年12月23日の時点で、駅をつくることは決まっていません。静岡県知事は2026年7月に「長期的な課題」と述べました。JR東海の社長は2024年に、県から話があれば対話すると述べています。掛川駅までの約15kmは、静岡新聞の記事の値です。

出典・素材
JR東海の説明と、県の目標　静岡県 交通基盤部の資料（2015年度）
線路の位置　静岡県の資料（国土交通省の小委員会、2010年）
距離　静岡新聞（2024年）
{S_LINE}
県の形　{S_PREF}""",
    ),
    "border-stone": dict(
        sub="福岡県北九州市",
        head="なぜ国境の石が？",
        credits=["市の形：国勢調査の境界データ ほか ／ 標高：地理院タイルを加工"] + ["国の境は、いまの区の形で示した目安 ／ 北九州市"] * 2 + ["模式図 ／ 数：北九州市のサイト", "北九州市のサイト ／ 区の形：国勢調査の境界データ ほか", S_PREF],
        description=f"""いまの北九州市は、江戸時代には、福岡藩の筑前国と、小倉藩の豊前国に分かれていました。国の境をめぐるもめごとが多かったため、国境に石が建てられました。

「国境」は、昔の国の境です。石は13基が残っています。別の場所へ移された石や、博物館にある石もあります。北九州市は、1963年に門司、小倉、若松、八幡、戸畑の5つの市が合併してできました。地図の色分けは、いまの区の形で示した目安で、昔の境の線とは少し違います。

出典・素材
国境石　北九州市、戸畑区、八幡東区のサイト
市と区の形　{S_PREF}
国境石の位置　{S_OSM}""",
    ),
    "sapporo-grid": dict(
        sub="北海道札幌市の中心部",
        head="なぜ10度傾く？",
        credits=[f"道の形：{OSM} ／ 角度は地図から測定", f"{OSM} ／ 札幌市の資料", f"{OSM} ／ 創成川公園のサイト", "1900年の磁石の向き：IGRF から計算", OSM, SKETCH],
        description=f"""札幌の中心部の碁盤の目は、真北から西へ、およそ10度傾いています。1866年に掘られた堀（大友堀、いまの創成川）を南北の軸にして、1869年から街づくりが始まりました。

10度は、地図の道の線から測った値です。堀の向きを街が受け継いだという説明は、堀を軸にしたという札幌市の資料と、堀と道の向きが同じことからの考えです。堀がなぜ傾いたのかは、調べた範囲では、はっきりした記録が見つかりませんでした。いまの方位磁石は札幌で西へ約10度ずれますが、1900年は約6度でした。札幌でも、山鼻のように傾きの違う地区があります。

出典・素材
大友堀と街づくり　札幌市歴史文化のまちづくり推進協議会、創成川公園のサイト
道と川の形　{S_OSM}""",
    ),
}


# ---- 部品
def eras(u, words=("明治", "大正", "昭和")):
    """3 つの時代の札。どれも答えとして光らせない。"""
    a = blank()
    for i, w in enumerate(words):
        y = 330 + 240 * i
        on = int(u * 9) % 3 == i
        box(a, 60, y - 95, 640, y + 95, mix(MINT, BG, 0.35) if on else LAND)
        put(a, 350, y, w, 130, WHITE)
    put(a, 60, 120, "橋が架かったのは", 84, WHITE, 1, "l")
    ask(a, 790, 570, 320, WHITE, 1, u)
    return a


def boat(a, x, y, s=1.0, people=6, color=WHITE):
    for i in range(people):
        px = x + (i - (people - 1) / 2) * 46 * s
        dot(a, px, y - 62 * s, 15 * s, color, 0)
        box(a, px - 14 * s, y - 46 * s, px + 14 * s, y, color)
    w = (people * 23 + 60) * s
    poly(a, [(x - w - 40 * s, y - 18 * s), (x + w + 40 * s, y - 18 * s), (x + w, y + 34 * s), (x - w, y + 34 * s)], HIGH)


def waves(a, y, u, color=ICE, h=14, bottom=1080):
    x = np.linspace(0, 1080, 160)
    top = y + h * np.sin(x / 46 + u * 26)
    poly(a, np.vstack([np.stack([x, top], 1), [(1080, bottom), (0, bottom)]]), color)


def road_on(a, cam, place, color=MINT, w=14, keep=lambda p: True):
    for q in old_road(place):
        if keep(q):
            line(a, xy(cam, q), color, w)


# ---- 相模川の橋
BRIDGE = (139.3669, 35.3321)


def sagami(j, u):
    if j == 0:
        cam = drift(fit(139.315, 35.300, 139.415, 35.365, (40, 90, 940, 980)), u, 0.05)
        a = shot("h-sagami", cam)
        for c in river():
            poly(a, xy(cam, c), ICE)
        b = xy(cam, BRIDGE)
        west = np.array([(139.30, 35.3262), (139.327, 35.3275), (139.35, 35.3305), (139.3625, 35.3318)])
        east = np.array([(139.44, 35.3405), (139.41, 35.3335), (139.39, 35.3322), (139.3712, 35.3322)])
        for p in (west, east):
            line(a, xy(cam, p), MINT, 19)
        dot(a, *cut(xy(cam, east), 0, 0.3 + 0.7 * seg(u, 0, 0.55))[-1], 25, WHITE)
        ask(a, b[0], b[1] - 190, 300, WHITE, 1, u)
        put(a, 60, 120, "相模川", 110, ICE, 1, "l")
        put(a, 940, b[1] + 100, "東海道", 84, MINT, 1, "r")
        return a
    if j == 1:
        cam = drift(fit(139.25, 35.2, 139.9, 35.8, (60, 120, 930, 980)), u, 0.05)
        a = shot("h-kanto", cam)
        e, b = xy(cam, (139.754, 35.687)), xy(cam, BRIDGE)
        for c in river():
            poly(a, xy(cam, c), ICE)
        for k in range(3):
            ring(a, *e, 70 + 60 * k + 12 * math.sin(u * 20 - k), mix(MINT, BG, 0.25 * k), 9)
        dot(a, *e, 26, WHITE)
        put(a, e[0], e[1] - 190, "江戸", 110, WHITE)
        cross(a, *b, 70, CORAL, seg(u, 0.3, 0.45), 24)
        put(a, b[0] + 20, b[1] + 130, "橋は禁止？", 104, CORAL, seg(u, 0.38, 0.5))
        return a
    if j == 2:
        a = blank()
        waves(a, 640, u, mix(ICE, BG, 0.35))
        boat(a, 220 + 480 * seg(u, 0, 1), 640 + 6 * math.sin(u * 20), 1.15, 6)
        put(a, 490, 200, "昼も夜も16人", 124, WHITE)
        for i in range(16):
            q = seg(u, 0.1 + 0.03 * i, 0.16 + 0.03 * i)
            if q:
                dot(a, 115 + 50 * i, 335, 17 * q, MINT, 0)
        put(a, 60, 1010, "模式図", 46, WHITE, 1, "l")
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.05, 0.45)
        y = 800 - 230 * q
        waves(a, y, u, mix(ICE, BG, 0.35), 14 + 12 * q)
        boat(a, 330, y + 5, 0.95, 5)
        line(a, [(800, 900), (800, 420)], WHITE, 10, halo=False)
        for i in range(5):
            line(a, [(775, 900 - 115 * i), (825, 900 - 115 * i)], WHITE, 8, halo=False)
        line(a, [(870, 800), (870, 800 - 230 * max(q, 0.02))], CORAL, 18)
        put(a, 940, 330, "＋90cm", 130, CORAL, seg(u, 0.2, 0.35), "r")
        cross(a, 300, y - 60, 100, WHITE, seg(u, 0.5, 0.62), 26)
        put(a, 60, 170, "渡しは止まる", 110, WHITE, seg(u, 0.55, 0.68), "l")
        put(a, 60, 1010, "模式図", 46, WHITE, 1, "l")
        return a
    if j == 4:
        a = blank()
        poly(a, [(0, 560), (1080, 560), (1080, 1080), (0, 1080)], mix(GREEN, BG, 0.45))
        for i in range(6):  # 水田の水
            x = np.linspace(0, 1080, 120)
            line(a, np.stack([x, 600 + 85 * i + (5 + i) * np.sin(x / (40 + 6 * i) + u * 26 + i)], 1), mix(ICE, BG, 0.55), 6 + i, halo=False)
        spots = [(row, k) for row in range(4) for k in range(3)][:10]
        for i, (row, k) in enumerate(spots):
            q = seg(u, 0.02 + 0.045 * i, 0.12 + 0.045 * i)
            s = 0.62 + 0.13 * row
            x, y = 490 + (k - 1) * 235 * s + (row - 1.5) * 35, 610 + 110 * row
            if q > 0:
                box(a, x - 34 * s, y - 210 * s * q, x + 34 * s, y, HIGH)
                cv2.ellipse(a, (int(x), int(y - 210 * s * q)), (int(34 * s), int(13 * s)), 0, 0, 360, rgb(WHITE), -1, cv2.LINE_AA)
        n = sum(u > 0.07 + 0.045 * i for i in range(10))
        put(a, 490, 230, f"{n}本", 230, WHITE)
        put(a, 60, 1020, "模式図", 46, WHITE, 1, "l")
        return a
    return eras(u)


# ---- 左富士
OLD, MID, NEW = (138.714, 35.148), (138.7035, 35.1515), (138.693, 35.164)


def ahead(u, side):
    """歩く人から見た道。side は富士山の横の位置 (-1 が左、1 が右)。"""
    a = blank()
    fx = 490 + 285 * side
    poly(a, [(fx - 260, 600), (fx - 62, 300), (fx + 62, 300), (fx + 260, 600)], mix(ICE, BG, 0.45))
    poly(a, [(fx - 101, 360), (fx - 62, 300), (fx + 62, 300), (fx + 101, 360), (fx + 50, 345), (fx, 385), (fx - 50, 345)], WHITE)
    poly(a, [(0, 600), (1080, 600), (1080, 1080), (0, 1080)], mix(GREEN, BG, 0.35))
    poly(a, [(455, 600), (525, 600), (900, 1080), (80, 1080)], mix(HIGH, BG, 0.3))
    for i in range(6):  # 道の両わきの松が手前へ流れる
        t = ((i + u * 9) % 6) / 6
        y, h = 604 + 480 * t**2, 26 + 190 * t**2
        for d in (-1, 1):  # 松並木
            x = 490 + d * (52 + 440 * t**2)
            box(a, x - h * 0.06, y - h * 0.4, x + h * 0.06, y, mix(HIGH, BG, 0.45))
            for g in (0.25, 0.5):
                poly(a, [(x - h * (0.42 - g / 3), y - h * g), (x + h * (0.42 - g / 3), y - h * g), (x, y - h * (g + 0.5))], GREEN)
    return a


def left_fuji(j, u):
    if j == 0:
        side = 1 - 2 * seg(u, 0.42, 0.62)
        a = ahead(u, side)
        put(a, 490 + 285 * side, 210, "右" if side > 0 else "左", 150, MINT if side > 0 else CORAL)
        ask(a, 760, 300, 300, WHITE, seg(u, 0.62, 0.74), u)
        return a
    if j == 4:
        a = ahead(u, -1)
        put(a, 205, 210, "左", 150, CORAL)
        put(a, 720, 390, "数百m だけ", 96, WHITE, seg(u, 0.25, 0.4))
        put(a, 60, 1020, "模式図", 46, WHITE, 1, "l")
        return a
    if j == 5:
        cam = drift(fit(138.55, 34.98, 139.9, 35.78, (60, 120, 930, 980)), u, 0.05)
        a = shot("h-kanto", cam)
        f, y, e = xy(cam, (138.7274, 35.3606)), xy(cam, NEW), xy(cam, (139.754, 35.687))
        poly(a, [(f[0] - 46, f[1] + 34), (f[0] + 46, f[1] + 34), (f[0], f[1] - 46)], WHITE)
        put(a, f[0] + 20, f[1] - 100, "富士山", 84, WHITE)
        dot(a, *y, 22, CORAL)
        put(a, y[0], y[1] + 85, "吉原", 84, CORAL)
        dot(a, *e, 22, WHITE)
        put(a, *(e + [0, -80]), "江戸", 84, WHITE)
        ask(a, 580, 560, 330, WHITE, 1, u)
        return a
    cam = drift(fit(138.668, 35.127, 138.742, 35.178, (40, 90, 940, 980)), u, 0.04)
    a = shot("h-fuji", cam)
    way = np.array([(138.765, 35.1385), (138.735, 35.1425), OLD, (138.7085, 35.1487), MID, (138.6985, 35.1585), NEW, (138.68, 35.1625), (138.655, 35.1605)])
    first = np.array([(138.765, 35.1385), (138.735, 35.1425), OLD, (138.695, 35.1505), (138.675, 35.1545), (138.655, 35.158)])
    o, m, n = (xy(cam, p) for p in (OLD, MID, NEW))
    if j == 1:
        line(a, xy(cam, first), mix(WHITE, BG, 0.35), 10, 1, DASH)
        q = max(0.05, seg(u, 0.0, 0.6))
        line(a, xy(cam, way), MINT, 20, q)
        dot(a, *cut(xy(cam, way), 0, q)[-1], 25, WHITE)
        arrow(a, (820, 430), (820, 170), WHITE, 22, seg(u, 0.35, 0.55))
        put(a, 640, 300, "北へ", 110, WHITE, seg(u, 0.35, 0.5))
        return a
    line(a, xy(cam, first), mix(MINT, BG, 0.3), 12, 1 if j == 2 else 1, None if j == 2 else DASH)
    sea = 860 + 12 * math.sin(u * 16)
    for k in range(3):  # 海からの高潮
        t = (u * 2 + k / 3) % 1
        x = np.linspace(60, 940, 60)
        line(a, np.stack([x, sea + 90 - 150 * t + 13 * np.sin(x / 38 + k)], 1), mix(ICE, BG, 0.75 * t), 13, halo=False)
    p0, p1 = (o, m) if j == 2 else (m, n)
    q = seg(u, 0.42, 0.72)
    dot(a, *p0, 19, GREY)
    if j == 3:
        dot(a, *o, 19, GREY)
    arrow(a, p0, p0 + (p1 - p0) * max(q, 0.01), WHITE, 13, q)
    b = p0 + (p1 - p0) * q
    ring(a, *b, 40 + 5 * math.sin(u * 22), CORAL, 11)
    dot(a, *b, 24, CORAL)
    put(a, 60, 120, "1640年ごろ" if j == 2 else "1680年の高潮", 104, WHITE, 1, "l")
    put(a, b[0] + 70, b[1] - 75, "吉原宿", 92, CORAL, 1, "l")
    return a


# ---- 浜名湖
ARAI, MAISAKA = (137.561, 34.6935), (137.6085, 34.6842)


def hamana(j, u):
    if j == 3:
        a = blank()
        q = seg(u, 0.0, 0.42)
        k = 62  # 1 m の画素
        for x in (560, 760):  # 平屋の家。高さ 4 m
            box(a, x - 75, 860 - 2.6 * k, x + 75, 860, HIGH)
            poly(a, [(x - 100, 860 - 2.6 * k), (x + 100, 860 - 2.6 * k), (x, 860 - 4 * k)], LAND)
        h = 8 * k * max(q, 0.05)
        x = np.linspace(0, 400, 80)
        top = 860 - h / (1 + np.exp((x - 290) / 26)) + 9 * np.sin(x / 24 + u * 30)
        poly(a, np.vstack([np.stack([x, top], 1), [(400, 860), (0, 860)]]), mix(ICE, BG, 0.2))
        line(a, [(0, 860), (1080, 860)], GREY, 8, halo=False)
        put(a, 940, 260, "6〜8m", 190, WHITE, seg(u, 0.12, 0.26), "r")
        put(a, 60, 980, "高さをそろえた模式図", 46, GREY, 1, "l")
        return a
    if j == 5:
        return eras(u)
    cam = drift(fit(137.535, 34.655, 137.635, 34.735, (40, 90, 940, 990)), u, 0.04)
    a = shot("h-hamana", cam)
    land = np.array([(137.545, 34.6905), (137.575, 34.6880), (137.60, 34.6868), (137.622, 34.6865),
                     (137.622, 34.6700), (137.60, 34.6715), (137.575, 34.6735), (137.545, 34.6765)])
    path = np.array([(137.655, 34.6835), (137.63, 34.6825), (137.6, 34.680), (137.575, 34.682), (137.55, 34.684), (137.53, 34.6845)])
    p, east, west = xy(cam, path), xy(cam, path[:2]), xy(cam, path[-2:])
    for _, g in data("areas")["lake"]:
        for c in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
            cv2.fillPoly(a, [np.round(xy(cam, h) * 16).astype(np.int32) for h in c], rgb(BG), cv2.LINE_AA, 4)
    if j == 0:
        for q in (east, west):
            line(a, q, MINT, 20)
        dot(a, *cut(east, 0, 0.35 + 0.65 * seg(u, 0, 0.5))[-1], 25, WHITE)
        ask(a, *(xy(cam, (137.588, 34.681))), 300, WHITE, 1, u)
        put(a, 480, 250, "浜名湖", 120, ICE)
        return a
    if j in (1, 2):
        g = seg(u, 0.42, 0.62) if j == 1 else 0
        b = a.copy()
        poly(b, xy(cam, land), mix(GREEN, BG, 0.12))
        if g:  # 津波で切れる。真ん中から広がる
            c = xy(cam, (137.5835, 34.679))
            w = 190 * g
            m = np.zeros(a.shape[:2], np.uint8)
            cv2.rectangle(m, (int(c[0] - w), 0), (int(c[0] + w), 1080), 255, -1)
            b[m > 0] = a[m > 0]
        a = b
        if j == 1:
            t = seg(u, 0.15, 0.6)
            for k in range(3):
                x = np.linspace(300, 660, 50)
                line(a, np.stack([x, 960 - 340 * t + 55 * k + 12 * np.sin(x / 34 + u * 20)], 1), mix(ICE, BG, 0.2 * k), 16, halo=False)
            put(a, 60, 120, "1498年", 150, WHITE, 1, "l")
        else:
            line(a, p, MINT, 20)
            run(a, p, 0.1 + 0.85 * u, w=20)
            put(a, 60, 120, "歩いて行けた", 116, MINT, 1, "l")
        put(a, 480, 330, "浜名湖", 96, ICE)
        if j == 2:
            put(a, 250, 930, "海", 96, ICE)
        put(a, 940, 1020, "昔の陸の形は模式図", 46, WHITE, 1, "r")
        return a
    e, w = xy(cam, MAISAKA), xy(cam, ARAI)
    line(a, [e, w], WHITE, 11, 1, DASH)
    f = seg(u, 0.02, 0.95)
    b = e + (w - e) * f
    boat(a, b[0], b[1], 0.72, 4)
    station(a, e, "舞阪", 0, 80, 84)
    station(a, w, "新居", 0, 80, 84)
    put(a, 480, 170, "船で約6km", 140, WHITE, 1)
    return a


# ---- ため池
@lru_cache(1)
def ponds():
    d = data("ponds")
    rng = np.random.default_rng(3)
    return {k: rng.permutation(np.array(v)) for k, v in d.items()}


def pond_line(j, u):
    two = (("東海道", CORAL), ("山陽", MINT))
    if j in (0, 4):
        wide = fit(130.2, 33.3, 140.0, 36.0, (25, 200, 965, 900))
        cam = drift(wide if j == 0 else fit(132.0, 34.0, 135.6, 35.35, (30, 150, 950, 930)), u, 0.05)
        a = shot("h-west", cam)
        for n, c in two:
            line(a, xy(cam, between(n, *r.ENDS[n])), WHITE, 9)
        for n, c in two:
            q = xy(cam, ponds()[n])
            for x, y in q[: int(len(q) * (seg(u, -0.15, 0.6) if j == 0 else 1))]:
                if -20 < x < 1100 and -20 < y < 1100:
                    cv2.circle(a, (round(x * 16), round(y * 16)), (5 if j == 0 else 8) * 16, rgb(c), -1, cv2.LINE_AA, 4)
        if j == 0:
            put(a, 270, 330, "山陽", 120, MINT)
            put(a, 740, 850, "東海道", 120, CORAL)
            ask(a, 300, 790, 280, WHITE, seg(u, 0.3, 0.45), u)
        else:
            h, y = xy(cam, (134.75, 35.08)), xy(cam, (132.75, 34.72))
            put(a, *h, "1位 兵庫", 104, WHITE, seg(u, 0.02, 0.12))
            put(a, *y, "2位 広島", 104, WHITE, seg(u, 0.22, 0.32))
            run(a, xy(cam, between("山陽", "新大阪", "博多")), 0.02 + 0.6 * u, w=12)
        return a
    if j == 1:
        a = blank()
        base, k = 890, 570 / 2760
        put(a, 60, 90, "線路から1km以内のため池", 68, WHITE, 1, "l")
        for x, v, c, w in ((260, 250, CORAL, "東海道"), (700, 2760, MINT, "山陽")):
            q = max(0.04, seg(u, 0.0 if v < 999 else 0.25, 0.25 if v < 999 else 0.62))
            box(a, x - 140, base - v * k * q, x + 140, base, c)
            put(a, x, base - v * k * q - 88, f"約{round(v * q, -1):,.0f}", 118, c)
            put(a, x, base + 70, w, 92, WHITE)
        for i in range(11):  # 東海道の何本分かを、下から積む
            g = seg(u, 0.62 + 0.032 * i, 0.68 + 0.032 * i)
            if g > 0:
                y = base - 250 * k * (i + 1)
                box(a, 560, y + 4, 560 + 280 * g, y + 250 * k - 4, CORAL)
        line(a, [(50, base), (930, base)], GREY, 7, halo=False)
        return a
    if j == 2:
        a = blank()
        base, k = 850, 520 / 2327
        for x, v, c, w in ((260, 1143, CORAL, "岡山"), (700, 2327, ICE, "静岡")):
            q = max(0.04, seg(u, 0.0, 0.42))
            box(a, x - 120, base - v * k * q, x + 120, base, c)
            put(a, x, base + 70, w, 92, WHITE)
        for i, (p, q, s, w) in enumerate(r.flakes()[:90]):  # 雨。量に合わせて静岡を濃く
            x = 580 + 240 * p if i % 3 else 140 + 240 * p
            y = 60 + 230 * ((q + u * 3) % 1)
            line(a, [(x, y), (x - 6, y + 34)], ICE, 5, halo=False)
        put(a, 260, base - 1143 * k - 75, "約半分", 110, CORAL, seg(u, 0.45, 0.6))
        put(a, 60, 1025, "1年に降る雨", 56, WHITE, 1, "l")
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.0, 0.42)
        poly(a, [(0, 470), (420, 470), (560, 700), (1080, 700), (1080, 1080), (0, 1080)], LAND)
        poly(a, [(70, 470), (410, 470), (350, 640), (130, 640)], BG)
        h = 150 * max(q, 0.08)
        poly(a, [(130 - 60 * h / 170, 640 - h), (350 + 60 * h / 170, 640 - h), (350, 640), (130, 640)], ICE)
        f = seg(u, 0.45, 0.7)
        line(a, [(395, 520), (560, 690), (940, 690)], ICE, 20, f, halo=False)
        for i in range(7):
            x = 610 + 52 * i
            g = seg(u, 0.55 + 0.04 * i, 0.68 + 0.04 * i)
            for d in (-13, 0, 13):
                line(a, [(x, 685), (x + d * (0.4 + g), 685 - 40 - 70 * g)], MINT, 8, halo=False)
        for i in range(9):  # 池に降る雨と、田へ流れる水
            y = 20 + 260 * ((i * 0.37 + u * 4) % 1)
            line(a, [(110 + 32 * i, y), (102 + 32 * i, y + 44)], ICE, 7, halo=False)
        if f >= 1:
            way = np.array([(395, 520), (560, 690), (940, 690)])
            for i in range(4):
                dot(a, *cut(way, 0, 0.02 + 0.97 * ((i / 4 + u * 3) % 1))[-1], 12, WHITE, 0)
        put(a, 240, 380, "ため池", 110, ICE)
        put(a, 770, 500, "田んぼ", 110, MINT, seg(u, 0.55, 0.68))
        put(a, 60, 1015, "模式図", 46, WHITE, 1, "l")
        return a
    a = blank()
    rng = np.random.default_rng(8).random((26, 3))
    for i, (x, y, s) in enumerate(rng):
        q = seg(u, -0.1 + 0.02 * i, 0.05 + 0.02 * i)
        c = (int(80 + 830 * x), int(90 + 900 * y))
        z = (18 + 40 * s) * q * (1 + 0.07 * math.sin(u * 20 + i))
        cv2.ellipse(a, c, (int(z * 1.5), int(z)), 0, 0, 360, rgb(mix(ICE, BG, 0.45)), -1, cv2.LINE_AA)
    put(a, 490, 540 + 7 * math.sin(u * 18), "？個", 330, WHITE)
    return a


# ---- 赤羽
def akabane(j, u):
    d = data("akabane")
    st = d["stations"]
    if j in (0, 1, 2, 3):
        cam = drift(fit(139.655, 35.61, 139.805, 35.79, (60, 60, 930, 1010)), u, 0.04)
        a = shot("h-tokyo", cam)
        up, lo = xy(cam, d["upper"]), xy(cam, d["lower"])
        q = max(0.04, seg(u, 0.02, 0.6))
        if j == 0:
            line(a, up, CORAL, 18)
            line(a, lo, ICE, 18)
            run(a, up, 0.05 + 0.9 * u, w=18)
            run(a, lo, 0.05 + 0.9 * u, w=18)
            ask(a, 250, 350, 300, WHITE, 1, u)
        elif j == 1:
            line(a, up, CORAL, 18, q, DASH)
            dot(a, *cut(up, 0, q)[-1], 24, WHITE)
            put(a, 50, 250, "台地の上", 92, CORAL, seg(u, 0.15, 0.28), "l")
        elif j == 2:
            line(a, up, mix(CORAL, BG, 0.4), 9, 1, DASH)
            line(a, lo, ICE, 20, q)
            dot(a, *cut(lo, 0, q)[-1], 24, WHITE)
            put(a, 940, 225, "崖の下", 104, ICE, seg(u, 0.15, 0.28), "r")
            put(a, 60, 1000, "1883年", 110, WHITE, 1, "l")
        else:
            line(a, lo, mix(ICE, BG, 0.4), 11)
            line(a, up, CORAL, 20)
            run(a, up[::-1], 0.03 + 0.95 * seg(u, 0, 0.7), w=20)
            s = xy(cam, st["品川"])
            arrow(a, s + [0, 20], s + [-90, 130], WHITE, 16, seg(u, 0.55, 0.75))
            put(a, 60, 1005, "横浜へ", 110, WHITE, seg(u, 0.55, 0.7), "l")
            put(a, 50, 250, "1885年", 100, CORAL, 1, "l")
        for n, dx, dy in (("赤羽", 45, -20), ("上野", 0, 80), ("品川", 45, 10), ("新宿", -40, 0)):
            if n != "新宿" or j == 1:
                station(a, xy(cam, st[n]), n, dx, dy, 72)
        return a
    if j == 4:
        a = blank()
        base, k = 890, 640 / 131
        for x, v, c, w in ((260, 25, ICE, "崖の下"), (700, 131, CORAL, "台地の上")):
            q = max(0.04, seg(u, 0.0, 0.42))
            box(a, x - 140, base - v * k * q, x + 140, base, c)
            put(a, x, base + 70, w, 92, WHITE)
        for i in range(5):  # 崖の下の 5 個分
            g = seg(u, 0.45 + 0.05 * i, 0.52 + 0.05 * i)
            if g:
                y = base - 25 * k * (i + 1) * 1.0
                box(a, 560, y + 5, 560 + 280 * g, y + 25 * k - 5, mix(ICE, BG, 0.15))
        put(a, 260, base - 25 * k - 240, "約5倍", 150, WHITE, seg(u, 0.66, 0.78))
        put(a, 60, 85, "登る高さの合計", 76, WHITE, 1, "l")
        return a
    a = blank()
    poly(a, [(0, 420), (470, 420), (540, 800), (1080, 800), (1080, 1080), (0, 1080)], LAND)
    f = math.sin(u * 7)
    train(a, 230 + 25 * f, 418, 0, 0.95, CORAL)
    train(a, 760 - 25 * f, 798, 0, 0.95, ICE)
    ask(a, 760, 380, 340, WHITE, 1, u)
    put(a, 60, 1015, "模式図", 46, WHITE, 1, "l")
    return a


# ---- 静岡空港
def airport(j, u):
    port = np.array(data("areas")["airport"][0][1]["coordinates"][0])
    strip = max((np.array(g["coordinates"]) for _, g in data("areas")["runway"]), key=lambda c: np.hypot(*(c[-1] - c[0])))
    track = between("東海道", "静岡", "掛川")
    mid = np.array([138.183, 34.797])
    if j == 0:
        cam = drift(fit(138.145, 34.768, 138.225, 34.828, (30, 60, 950, 1010)), u, 0.06)
        a = shot("h-airport", cam)
        poly(a, xy(cam, port), mix(HIGH, BG, 0.35), 0.75)
        line(a, xy(cam, strip), WHITE, 30)
        line(a, xy(cam, track), ICE, 18, 1, (34, 20))
        p = xy(cam, track)
        near = np.abs(p - xy(cam, mid)).sum(1).argmin()
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        run(a, p, (s[near] + 1500 * (u - 0.5)) / s[-1], WHITE, 0.012, 24)
        put(a, 60, 120, "静岡空港", 116, WHITE, 1, "l")
        put(a, 60, 960, "東海道新幹線", 96, ICE, 1, "l")
        ask(a, 800, 300, 300, WHITE, 1, u)
        return a
    if j == 3:
        a = blank()
        put(a, 490, 330, "2020年", 230, WHITE)
        put(a, 490, 540, "東京オリンピック", 104, MINT, 1)
        q = seg(u, 0.0, 0.5)
        line(a, [(80, 760), (900, 760)], LAND, 40, halo=False)
        line(a, [(80, 760), (80 + 820 * max(q, 0.02), 760)], MINT, 40, halo=False)
        dot(a, 80 + 820 * q, 760, 32, WHITE)
        put(a, 490, 920, "駅はできなかった", 96, CORAL, seg(u, 0.58, 0.72))
        return a
    if j == 5:
        cam = drift(fit(135.2, 33.9, 140.0, 36.3, (50, 150, 940, 930)), u, 0.05)
        a = shot("japan", cam)
        line(a, xy(cam, between("東海道", "東京", "新大阪")), ICE, 13)
        names = sorted(tracks()["東海道"]["st"], key=lambda n: tracks()["東海道"]["st"][n][2])
        p = xy(cam, lonlat("東海道", *names))
        for i, q in enumerate(p):
            on = i == int(u * 24) % len(p)
            dot(a, *q, 21 if on else 13, WHITE if on else ICE)
        put(a, 490, 870 + 6 * math.sin(u * 18), "？km", 230, WHITE)
        return a
    cam = drift(fit(137.98, 34.7, 138.42, 35.0, (50, 150, 940, 930)), u, 0.04)
    a = shot("h-airport", cam)
    p = xy(cam, track)
    line(a, p, ICE, 16)
    e, k, s = xy(cam, mid), *(xy(cam, lonlat("東海道", n)[0]) for n in ("掛川", "静岡"))
    station(a, k, "掛川", 0, 85, 84)
    station(a, s, "静岡", 0, 85, 84)
    if j == 1:
        run(a, p, (0.1 + 0.9 * u) % 1, w=16)
        ring(a, *e, 58 + 7 * math.sin(u * 22), CORAL, 13)
        put(a, e[0], e[1] - 130, "静岡空港", 88, WHITE)
        put(a, 490, 960, "駅が近すぎる", 112, CORAL, seg(u, 0.25, 0.38))
    elif j == 2:
        ring(a, *e, 48, CORAL, 12)
        q = seg(u, 0.05, 0.5)
        up = np.array([0, -75])
        arrow(a, e + up, e + up + (k - e) * max(q, 0.06), CORAL, 17, 1)
        put(a, 330, 330, f"約{15 * q:.0f}km", 170, CORAL)
    else:
        run(a, p, (0.1 + 0.9 * u) % 1, w=16)
        x, y = e
        for i, (dx, dy) in enumerate(((-75, -55), (75, -55), (75, 55), (-75, 55))):
            nx, ny = ((75, -55), (75, 55), (-75, 55), (-75, -55))[i]
            line(a, [(x + dx, y + dy), (x + nx, y + ny)], WHITE, 9, 1, (20, 14))
        ask(a, x, y - 190, 210, WHITE, 1, u)
        put(a, 490, 960, "決まっていない", 112, WHITE, seg(u, 0.2, 0.34))
    return a


# ---- 国境の石
WEST = ("若松区", "戸畑区", "八幡東区", "八幡西区")
STONE = (130.82678, 33.86545)


def stone(a, x, y, s, color=HIGH):
    poly(a, [(x - 34 * s, y), (x - 34 * s, y - 210 * s), (x, y - 245 * s), (x + 34 * s, y - 210 * s), (x + 34 * s, y)], color)
    poly(a, [(x + 12 * s, y), (x + 12 * s, y - 232 * s), (x + 34 * s, y - 210 * s), (x + 34 * s, y)], mix(color, BG, 0.3))


def border(j, u):
    if j == 3:
        a = blank()
        if u < 0.42:  # 2 つの国が押し合い、境に石が立つ
            f = 26 * math.sin(u * 60)
            box(a, 0, 330, 470 + f, 960, mix(LAND, CORAL, 0.75))
            box(a, 474 + f, 330, 1080, 960, mix(LAND, ICE, 0.75))
            put(a, 200, 500, "筑前国", 104, WHITE)
            put(a, 770, 500, "豊前国", 104, WHITE)
            q = seg(u, 0.12, 0.28)
            if q > 0:
                stone(a, 472 + f * (1 - q), 960, 2.5 * q)
            put(a, 490, 200, "もめごと", 150, WHITE)
            return a
        n = 0
        for i in range(13):
            row, col = divmod(i, 7)
            q = seg(u, 0.4 + 0.02 * i, 0.46 + 0.02 * i)
            n += q > 0.5
            if q > 0:
                stone(a, 110 + 125 * col + 60 * row, 660 + 300 * row, 1.05 * q)
        put(a, 490, 220, f"{n}基", 220, WHITE)
        return a
    if j == 5:
        cam = drift(JAPAN, u, 0.05)
        a = shot("japan", cam)
        ask(a, 330, 380, 420, WHITE, 1, u)
        stone(a, 130, 560, 1.4)
        return a
    cam = drift(fit(130.665, 33.725, 131.02, 33.97, (30, 130, 950, 930)), u, 0.04)
    a = blank()
    w = data("wards")
    q = [0.0, seg(u, 0.05, 0.3), 1, 1, seg(u, 0.4, 0.62)][j]
    five = {"門司区": 0, "小倉北区": 1, "小倉南区": 1, "若松区": 2, "八幡東区": 3, "八幡西区": 3, "戸畑区": 4}
    away = np.array([(75, -45), (55, 60), (-45, -65), (-70, 45), (0, -60)])
    apart = 1 - seg(u, 0.12, 0.38) if j == 4 else 0
    for n, ps in w.items():
        if n not in five:
            continue
        c = mix(LAND, CORAL if n in WEST else ICE, q * 0.75)
        for p in ps:
            p = xy(cam, p) + away[five[n]] * apart * 0.8
            poly(a, p, c)
            cv2.polylines(a, [np.round(p * 16).astype(np.int32)], True, rgb(BG if j == 4 and apart > 0.02 else c), 3, cv2.LINE_AA, 4)
    a[np.abs(shot("h-kokura", cam).astype(int) - np.array(rgb(BG))).sum(-1) < 12] = rgb(BG)  # 区の形は海を含むので、海を抜く
    s = xy(cam, STONE)
    if j == 0:
        stone(a, s[0], s[1] + 20, 0.9 + 0.05 * math.sin(u * 20))
        ask(a, s[0] + 190, s[1] - 110, 300, WHITE, 1, u)
        put(a, 60, 120, "北九州市", 116, WHITE, 1, "l")
        return a
    if j < 4 or u > 0.45:
        stone(a, s[0], s[1] + 20, 0.62)
    if j == 1:
        put(a, 230, 860, "昔の国", 104, WHITE, seg(u, 0.25, 0.4))
        put(a, 740, 180, "昔の国", 104, WHITE, seg(u, 0.25, 0.4))
        ring(a, *s, 85 + 8 * math.sin(u * 22), WHITE, 9)
    elif j == 2:
        put(a, 240, 860, "筑前国", 130, WHITE, seg(u, 0.02, 0.12))
        put(a, 760, 180, "豊前国", 130, WHITE, seg(u, 0.4, 0.5))
        ring(a, *s, 85 + 8 * math.sin(u * 22), WHITE, 9)
    else:
        put(a, 60, 120, "1963年", 130, WHITE, 1, "l")
        put(a, 60, 1000, "5つの市" if u < 0.4 else "1つの市", 120, MINT, 1, "l")
        if u > 0.45:
            ring(a, *s, 85 + 8 * math.sin(u * 22), WHITE, 9)
    return a


# ---- 札幌
FLOW = (141.3573, 43.0605)
TILT = 10.3


def rays(deg, length, at):
    t = math.radians(deg)
    d = np.array([-math.sin(t), -math.cos(t)]) * length
    return np.array([np.array(at) - d, np.array(at) + d])


def sapporo(j, u):
    d = data("roads")
    if j in (0, 1, 2, 4):
        cam = drift(fit(141.338, 43.0478, 141.374, 43.0735, (0, 0, 1080, 1080)), u, 0.05)
        a = blank()
        c0 = xy(cam, (141.3570, 43.0597))
        shown = {0: 9e9, 1: 1500 * seg(u, 0.42, 0.9), 2: 1500 * seg(u, 0.2, 0.9), 4: 9e9}[j]
        color = mix(GREY, BG, 0.25 if j != 4 else 0.65)
        for p in d["roads"]:
            q = xy(cam, p)
            if np.hypot(*(q - c0).T).min() < shown:
                cv2.polylines(a, [np.round(q * 16).astype(np.int32)], False, rgb(color), 5, cv2.LINE_AA, 4)
        if j:
            for p in d["canal"]:
                line(a, xy(cam, p), ICE, 20 if j != 2 else 15)
        if j == 0:
            line(a, rays(0, 420, (490, 600)), WHITE, 12, 1, DASH)
            line(a, rays(TILT * seg(u, -0.1, 0.4), 420, (490, 600)), CORAL, 20)
            put(a, 600, 130, "真北", 88, WHITE, 1, "l")
            put(a, 50, 250, "10度", 140, CORAL, seg(u, 0.2, 0.34), "l")
            ask(a, 780, 560, 300, WHITE, seg(u, 0.4, 0.52), u)
        elif j == 1:
            put(a, 60, 150, "1866年の堀", 116, ICE, 1, "l")
            t = (u * 1.3) % 1
            dot(a, *(rays(TILT, 460, c0)[::-1][0] * (1 - t) + rays(TILT, 460, c0)[::-1][1] * t), 18, WHITE)
            put(a, 60, 960, "3年後に街", 116, WHITE, seg(u, 0.45, 0.58), "l")
        elif j == 2:
            ring(a, *c0, 40 + 8 * math.sin(u * 22), MINT, 11)
            dot(a, *c0, 22, MINT)
            put(a, c0[0] + 60, c0[1] + 5, "橋", 116, MINT, 1, "l")
            put(a, 60, 150, "創成川", 116, ICE, 1, "l")
        else:
            line(a, rays(0, 420, c0), WHITE, 11, 1, DASH)
            dot(a, *(rays(TILT, 430, c0)[0] * (1 - u) + rays(TILT, 430, c0)[1] * u), 20, WHITE)
            ask(a, 760, 430, 380, WHITE, 1, u)
        return a
    if j == 3:
        a = blank()
        c, R = (490, 620), 330
        ring(a, *c, R, GREY, 10)
        for i in range(36):
            t = math.radians(10 * i)
            v = np.array([math.sin(t), -math.cos(t)])
            line(a, [np.array(c) + v * (R - 30), np.array(c) + v * R], GREY, 6, halo=False)
        n = 6 + 13 * math.exp(-u * 9) * math.cos(u * 40)
        line(a, rays(TILT, R + 60, c), CORAL, 13, 1, DASH)
        t = rays(n, R - 45, c)
        w = np.array([math.cos(math.radians(n)), -math.sin(math.radians(n))]) * 30
        poly(a, [t[1], np.array(c) + w, np.array(c) - w], MINT)
        poly(a, [t[0], np.array(c) + w, np.array(c) - w], WHITE)
        dot(a, *c, 18, BG, 0)
        put(a, 940, 130, "1900年 約6度", 100, MINT, seg(u, 0.2, 0.32), "r")
        put(a, 60, 250, "街 10度", 84, CORAL, 1, "l")
        return a
    a = blank()
    deg = 28 * math.sin(u * 6)
    c = np.array([490, 540])
    t = math.radians(deg)
    m = np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]])
    for i in range(-5, 6):
        for p in ([(i * 130, -900), (i * 130, 900)], [(-900, i * 130), (900, i * 130)]):
            line(a, np.array(p) @ m + c, mix(GREY, BG, 0.35), 12, halo=False)
    line(a, rays(0, 420, c), WHITE, 11, 1, DASH)
    put(a, 490, 560, "？度", 330, WHITE)
    return a


def scene(name, j, u):
    terrain()
    draw = {
        "sagami-bridge": sagami, "left-fuji": left_fuji, "hamana-lake": hamana, "pond-line": pond_line, "akabane-two": akabane,
        "airport-station": airport, "border-stone": border, "sapporo-grid": sapporo,
    }[name]  # fmt: skip
    return Image.fromarray(draw(j, u))
