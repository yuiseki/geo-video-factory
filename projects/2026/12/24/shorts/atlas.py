"""道の長さ、東日本と西日本、日本の中心の Shorts 6 本の場面。

scene(作品, 台詞 0〜5, 台詞の中の進み 0〜1) が 1080x1080 の RGB を返す。数字と図は、公開済みの長編 3 本のデータから描き直す。
重い下絵 (県の形、道の網、人口の光、地球) は 1 度だけ作って out/atlas-*.png に置く。
"""

from functools import lru_cache
import json
import math
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw
from design import BG, CORAL, ICE, MINT, WHITE, ease, font

cv2.setNumThreads(1)
REPO = Path(__file__).resolve().parents[5]
DEC = Path(__file__).resolve().parents[2]
CACHE = REPO / "tmp/.cache"
OUT = Path(__file__).resolve().parent / "out"
MOON = DEC / "16/roads-to-the-moon"
CENTRE = DEC / "14/centre-of-japan/trial"
VIOLET, GREY, DIM, LAND, EDGE, SOIL = "#c9a7ff", "#a7a5b0", "#5d5b62", "#45434a", "#77747d", "#3b3a40"

# ---- 題と概要欄
C_ROAD = "道の長さ：国土交通省「道路統計年報 2025」"
C_EARTH = "地球：NASA Blue Marble を加工"
C_LAP = "道の長さ：道路統計年報 2025 ／ " + C_EARTH
C_OSM = "長さ：道路統計年報 2025 ／ 地図：© OpenStreetMap contributors"
C_SPACE = C_ROAD + " ／ 地球・月：NASA"
C_PREF = "県の形：国土数値情報（行政区域）を加工"
S_ROAD = "国土交通省「道路統計年報 2025」（2024年3月31日時点） https://www.mlit.go.jp/road/ir/ir-data/tokei-nen/2025/nenpo02.html"
S_OSM = "© OpenStreetMap contributors (2026-08-31、ODbL) https://www.openstreetmap.org/copyright"
S_EARTH = "NASA Blue Marble (NASA GIBS) を加工"
S_PREF = "国土数値情報 行政区域データ（国土交通省、2021年）を加工"
S_POP = "政府統計の総合窓口(e-Stat)、令和2年国勢調査 1kmメッシュ（総務省統計局）を加工して作成"
C_LINE = "模式図 ／ 境界：デジタル庁・e-Stat・国土数値情報を加工"
C_POP = "人口：令和2年国勢調査 1kmメッシュ（総務省統計局）を加工"

META = {
    "reach-moon": dict(
        sub="日本の道 ｜ 高速道路から市町村道まで",
        head="月まで届くの？",
        credits=[C_SPACE] * 3
        + [C_LAP]
        + [C_OSM]
        + [C_PREF],
        description=f"""日本の道を全部1本につなぐと、およそ123万km（1,231,333km）。月まで行って、帰って、もう一度、月を越える長さです。高速道路だけだと9,201kmで、地球を1周もできません。全体の84%は市町村道です。

長さは、道路統計年報 2025 の道路現況（2024年3月31日時点）です。高速道路は高速自動車国道で、都市高速道路などは、それぞれの管理の種類（国道、都道府県道、市町村道）に入っています。地球と月は同じ縮尺で描き、月までの道のりは、平均の距離から地球と月の半径を引いた長さです。往復の線は、重ならないように横へずらしました。道を1本の線にしたのは思考実験で、実際の道の位置や向きとは関係ありません。

出典・素材
道の長さ　{S_ROAD}
地図の道　{S_OSM}
地球　{S_EARTH}
月　NASA SVS「CGI Moon Kit」
県の形　{S_PREF}""",
    ),
    "bridges": dict(
        sub="日本の道路の橋 ｜ 高速道路と比べる",
        head="全部つなぐと？",
        credits=["模式図"] + [C_ROAD] * 2 + ["橋の数：国土交通省「道路統計年報 2025」"]
        + ["模式図 ／ 橋の数と長さ：道路統計年報 2025", "模式図"],
        description=f"""日本の道路の橋を全部つなぐと、13,862km。高速道路の9,201kmの、およそ1.5倍です。橋は692,416か所あり、1か所あたりの平均はおよそ20mです。

数と長さは、道路統計年報 2025 の道路現況（2024年3月31日時点）です。橋の長さには、高速道路の橋も入っています。高速道路は高速自動車国道で、都市高速道路などは入っていません。橋とトンネルの絵は模式図です。

出典・素材
橋の数と長さ、道の長さ　{S_ROAD}""",
    ),
    "nagoya": dict(
        sub="名古屋 ｜ 東日本と西日本の境目",
        head="東？ それとも西？",
        credits=[C_PREF] + [C_LINE] * 3 + [C_POP, C_PREF],
        description=f"""名古屋は東日本か、西日本か。東西の境目と言われる9本の線で調べると、東日本になるのは4本（気象庁の季節予報、古代の三関、どん兵衛の味、お雑煮の餅）、西日本になるのは5本（電気の周波数、NTT東日本とNTT西日本、方言、糸魚川静岡構造線、経済産業局）でした。線によって東にも西にもなる人は、全国で2,192万人です。

地図の線は、重なって見えなくならないように、少しずつ東西にずらした模式図です。県や市町村の単位で決まっている線は、その単位で分け、県の中の例外（静岡県西部の方言など）は省きました。電気の周波数の線の富士川と、糸魚川静岡構造線は、手で置いた折れ線で、数kmの誤差があります。2,192万人は、9本の線のうち1本でも東西の答えが違う所に住む人の数です。県の数字は、その県の中で当てはまる人の数です。

出典・素材
人口　{S_POP}
線　「アドレス・ベース・レジストリ」（デジタル庁）、「令和2年国勢調査 小地域（町丁・字等別）境界データ」（政府統計の総合窓口(e-Stat)）を加工して作成 (CC BY 4.0)
県の形　{S_PREF}
気象庁 予報区分の一覧表 https://www.jma.go.jp/jma/kishou/know/kisetsu_riyou/division/kubun.html
関ケ原町歴史民俗学習館「不破関とは」 https://rekimin-sekigahara.jp/main/fuwa_no_seki/about/
日清食品 ニュースリリース https://www.nissin.com/jp/news/13956
農林水産省 aff 2020年1月号「地域で違う餅の形」 https://www.maff.go.jp/j/pr/aff/2001/spe2_02.html
東京電力報（東京電力、2021年） https://www.tepco.co.jp/toudenhou/pg/1639475_9043.html
日本電信電話株式会社等に関する法律 第2条 https://laws.e-gov.go.jp/law/359AC0000000085
ジャパンナレッジ『方言の地図帳』について https://japanknowledge.com/contents/hogen/atlas01.html
名古屋大学 プレスリリース（2018年9月） https://www.nagoya-u.ac.jp/about-nu/public-relations/researchinfo/upload_images/20180919_env.pdf
関東経済産業局 管轄区域 https://www.kanto.meti.go.jp/annai/shokai/kankatsu.html""",
    ),
    "highway-earth": dict(
        sub="日本の高速道路 ｜ 地球1周と比べる",
        head="地球を1周できる？",
        credits=[C_LAP] * 6,
        description=f"""日本の高速道路を全部つなぐと、9,201km。地球1周（赤道 4万75km）の4分の1にも届きません。国道も足すと6万5,395kmで、地球を1.63周します。

長さは、道路統計年報 2025 の道路現況（2024年3月31日時点）です。高速道路は高速自動車国道で、都市高速道路などは、それぞれの管理の種類（国道、都道府県道、市町村道）に入っています。道を1本の線にして赤道の上に置いたのは思考実験で、実際の道の位置や向きとは関係ありません。線は、見やすいように地面から離して太く描きました。

出典・素材
道の長さ　{S_ROAD}
地球　{S_EARTH}""",
    ),
    "second-prefecture": dict(
        sub="都道府県の道の長さランキング",
        head="2位はどこ？",
        credits=[C_PREF, C_OSM, C_OSM, C_ROAD, C_ROAD, C_PREF],
        description=f"""道がいちばん長い都道府県は、北海道（9万742km）。2位は茨城県（5万5,655km）、3位は愛知県（5万767km）、4位は長野県（4万8,095km）です。東京都は2万4,458kmで23位でした。

長さは、道路統計年報 2025 の道路現況（2024年3月31日時点）で、高速道路から市町村道までの合計です。政令指定都市の分は、その都道府県に足しました。福島県の市町村道の一部は、年報の注のとおり最新の値になっていません。地球1周は赤道の4万75kmです。

出典・素材
道の長さ　{S_ROAD}
地図の道　{S_OSM}
県の形　{S_PREF}
地球　{S_EARTH}""",
    ),
    "half-circle": dict(
        sub="日本の人口 ｜ 半分が入る円",
        head="半径は何キロ？",
        credits=[C_POP] * 3 + ["人口：国勢調査、国立社会保障・人口問題研究所から計算"] * 2 + [C_POP],
        description=f"""日本人の半分が入る、いちばん小さな円を計算すると、中心は長野県佐久市、半径は198kmでした。東京駅を中心にすると273km、大阪駅を中心にすると381kmの円が必要です。1920年の円は、中心が岐阜県中津川市、半径254kmでした。

令和2年国勢調査の1kmメッシュの人口（1億2,614万6,099人）で、人は各メッシュの中心にいるとして計算しました。距離は地球を球とした直線の距離で、道のりではありません。1920年の円は、2020年の1kmメッシュを1920年の都道府県ごとの人口に合わせて伸び縮みさせた近似です。都道府県の中の人の分布は2020年と同じだと仮定しています。1920年から2020年へ円が動く絵は、2つの円をなめらかにつないだもので、途中の年の円ではありません。

出典・素材
人口　{S_POP}
1920年の都道府県別の人口　国立社会保障・人口問題研究所『人口統計資料集』表12-2 を加工して作成
県の形　{S_PREF}""",
    ),
}


# ---- 部品: 色、時間、線
def rgb(c):
    return tuple(bytes.fromhex(c[1:])) if isinstance(c, str) else c


def seg(u, a, b):
    return ease((u - a) / (b - a))


def lin(u, a, b):
    return max(0.0, min(1.0, (u - a) / (b - a)))


def mix(a, b, q):
    return tuple(round(x + (y - x) * q) for x, y in zip(rgb(a), rgb(b)))


def pulse(u, times=4):
    return 0.5 - 0.5 * math.cos(2 * math.pi * times * u)


def blank():
    return np.full((1080, 1080, 3), rgb(BG), np.uint8)


def fixed(pts):
    return np.round(np.asarray(pts, float) * 16).astype(np.int32)


def poly(a, pts, color, alpha=1.0):
    if alpha <= 0:
        return
    b = a if alpha >= 1 else a.copy()
    cv2.fillPoly(b, [fixed(pts)], rgb(color), cv2.LINE_AA, 4)
    if alpha < 1:
        cv2.addWeighted(b, alpha, a, 1 - alpha, 0, a)


def box(a, x0, y0, x1, y1, color, alpha=1.0):
    if x1 - x0 > 0.5 and y1 - y0 > 0.5:
        poly(a, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], color, alpha)


def dot(a, x, y, r, color, halo=5):
    p = (round(x * 16), round(y * 16))
    if halo:
        cv2.circle(a, p, round((r + halo) * 16), rgb(BG), -1, cv2.LINE_AA, 4)
    cv2.circle(a, p, round(r * 16), rgb(color), -1, cv2.LINE_AA, 4)


def ring(a, x, y, r, color, w=6):
    if r > 1:
        cv2.circle(a, (round(x * 16), round(y * 16)), round(r * 16), rgb(color), w, cv2.LINE_AA, 4)


def length(pts):
    return float(np.hypot(*np.diff(np.asarray(pts, float), axis=0).T).sum())


def cut(pts, f0, f1):
    """線の点の列を、長さの割合 f0 から f1 までに切る。"""
    pts = np.asarray(pts, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    s0, s1 = np.clip([f0, f1], 0, 1) * s[-1]
    ends = np.stack([np.interp([s0, s1], s, pts[:, i]) for i in (0, 1)], 1)
    return np.vstack([ends[:1], pts[(s > s0) & (s < s1)], ends[1:]])


def line(a, pts, color, w=11, f=1.0, dash=None, halo=True):
    """線を長さの割合 f まで引いて、先端を返す。"""
    if f <= 0:
        return np.asarray(pts[0], float)
    pts = cut(pts, 0, f) if f < 1 else np.asarray(pts, float)
    total = length(pts)
    if total < 1:
        return pts[-1]
    parts = [pts]
    if dash:
        parts = [cut(pts, s / total, (s + dash[0]) / total) for s in np.arange(0, total, sum(dash))]
    ints = [fixed(p) for p in parts]
    if halo:
        cv2.polylines(a, ints, False, rgb(BG), w + 8, cv2.LINE_AA, 4)
    cv2.polylines(a, ints, False, rgb(color), w, cv2.LINE_AA, 4)
    return pts[-1]


def tint(a, mask, color, alpha=1.0):
    """mask (0〜255 の 1 枚) の所だけ色を重ねる。"""
    if alpha > 0:
        m = cv2.merge([cv2.convertScaleAbs(mask, alpha=alpha)] * 3)
        top = cv2.multiply(np.full_like(a, rgb(color)), m, scale=1 / 255)
        a[:] = cv2.add(cv2.multiply(a, 255 - m, scale=1 / 255), top)


def fade(a, q):
    """全体を背景の色へ沈める。q=1 で元のまま。"""
    return cv2.addWeighted(a, q, np.full_like(a, rgb(BG)), 1 - q, 0) if q < 1 else a


# ---- 部品: 文字
@lru_cache(900)
def sprite(msg, size, color):
    assert size >= 44, (msg, size)
    pad = 8
    x0, y0, x1, y1 = font(size).getbbox(msg, anchor="lm", stroke_width=6)
    im = Image.new("RGBA", (x1 - x0 + 2 * pad, 2 * max(-y0, y1) + 2 * pad), (*rgb(BG), 0))
    ImageDraw.Draw(im).text(
        (pad - x0, im.height // 2), msg, fill=color, font=font(size), anchor="lm", stroke_width=6, stroke_fill=BG
    )
    return np.array(im)


def tag(a, x, y, msg, size=52, color=WHITE, q=1.0, anchor="m"):
    """字を置く。q は現れた割合で、下から浮かび上がる。右端の 120 px に入ったら止まる。"""
    if q <= 0:
        return
    s = sprite(msg, size, color)
    h, w = s.shape[:2]
    left = round(x - {"l": 0, "m": w / 2, "r": w}[anchor])
    top = round(y - h / 2 + 26 * (1 - q))
    assert left >= 20 and left + w <= 975 and top >= 0 and top + h <= 1080, (msg, left, left + w, top, top + h)
    m = s[..., 3:] / 255 * q
    part = a[top : top + h, left : left + w]
    part[:] = np.round(part * (1 - m) + s[..., :3] * m)


def ask(a, x, y, size, color, u, q=1.0, msg="？"):
    """大きな「？」。ゆっくり上下に脈を打つ。"""
    tag(a, x, y + 8 * math.sin(u * 18), msg, size, color, q)


def count(u, a, b, final, step=100):
    """u が a から b へ進む間に、final まで step 刻みで数え上げる。"""
    q = seg(u, a, b)
    return final if q >= 1 else int(final * q) // step * step


# ---- 部品: 日本の地図。世界の座標は (経度, メルカトルの緯度)
def merc(lat):
    return np.degrees(np.arcsinh(np.tan(np.radians(lat))))


WEST, SOUTH, EAST, NORTH, PPD = 122.4, 24.0, 146.4, 46.0, 180
SIZE = (round((merc(NORTH) - merc(SOUTH)) * PPD), round((EAST - WEST) * PPD))


def to_layer(pts):
    p = np.asarray(pts, float)
    return np.stack([(p[..., 0] - WEST) * PPD, (merc(NORTH) - merc(p[..., 1])) * PPD], -1)


@lru_cache(1)
def rings():
    d = json.loads((CACHE / "roads-to-the-moon/pref_rings_n03_2021.json").read_text())["prefectures"]
    return {name: [to_layer(r) for r in v["rings"]] for name, v in d.items()}


def make_index():
    a = np.zeros(SIZE, np.uint8)
    for i, rs in enumerate(rings().values(), 1):
        cv2.fillPoly(a, [np.round(r).astype(np.int32) for r in rs], i)
    return a


def make_land():
    i = plain("index")
    a = np.full((*SIZE, 3), rgb(BG), np.uint8)
    a[i > 0] = rgb(LAND)
    edge = np.zeros(SIZE, np.uint8)
    for ax in (0, 1):
        j = np.roll(i, 1, ax)
        edge[(i != j) & (i > 0) & (j > 0)] = 1
    a[cv2.dilate(edge, np.ones((2, 2), np.uint8)) > 0] = rgb(EDGE)
    return cv2.GaussianBlur(a, (0, 0), 0.6)


def make_road(kind):
    """長編の道の密度の画 (緯度と経度が等間隔) を、この地図の座標へ。"""
    im = cv2.imread(str(MOON / f"opening/assets/roads/{kind}.png"), cv2.IMREAD_UNCHANGED)[..., 3]
    w, s, e, n = 122.9, 24.0, 146.0, 45.6
    x = (WEST + (np.arange(SIZE[1]) + 0.5) / PPD - w) / (e - w) * im.shape[1] - 0.5
    lat = np.degrees(np.arctan(np.sinh(np.radians(merc(NORTH) - (np.arange(SIZE[0]) + 0.5) / PPD))))
    y = (n - lat) / (n - s) * im.shape[0] - 0.5
    xx, yy = np.meshgrid(x.astype(np.float32), y.astype(np.float32))
    return cv2.convertScaleAbs(cv2.remap(im, xx, yy, cv2.INTER_LINEAR, borderValue=0), alpha=2.6)


def make_light(year):
    """1 km ごとの人口を光の点にする。1920 年は、都道府県ごとの人口に合わせて伸び縮みさせる。"""
    import csv
    import pyarrow.parquet as pq

    t = pq.read_table(CACHE / "estat-census-mesh-2020/T001100.parquet", columns=["prefecture", "KEY_CODE", "T001100001"])
    pref, code, pop = (np.array(c.to_pylist(), dtype=np.int64) for c in t.columns)
    assert pop.sum() == 126_146_099
    lat = code // 1_000_000 / 1.5 + code // 1000 % 10 / 12 + code // 10 % 10 / 120 + 1 / 240
    lon = code // 10_000 % 100 + 100 + code // 100 % 10 / 8 + code % 10 / 80 + 1 / 160
    w = pop.astype(float)
    if year != "2020":
        with open(CENTRE / "pref_population_1920_2050_ipss.csv", encoding="utf-8") as f:
            now = {int(r["pref_code"]): float(r[year]) * 1000 for r in csv.DictReader(f)}
        for p, v in now.items():
            w[pref == p] *= v / pop[pref == p].sum()
    xy_ = to_layer(np.stack([lon, lat], 1)).astype(int)
    ok = ((xy_ >= 0) & (xy_ < SIZE[::-1])).all(1)
    a = np.zeros(SIZE, np.float32)
    np.add.at(a, (xy_[ok, 1], xy_[ok, 0]), w[ok])
    v = np.clip(np.log1p(a) / math.log1p(20000), 0, 1) ** 2
    v = 1.5 * cv2.GaussianBlur(v, (0, 0), 1.3) + 1.6 * cv2.GaussianBlur(v, (0, 0), 4)
    return (np.clip(v, 0, 1) * 255).astype(np.uint8)


def make_globe():
    """Blue Marble を、暗い海と明るい陸の灰色にする。"""
    im = cv2.imread(str(MOON / "opening/assets/earth_bluemarble_4096.jpg")).astype(np.float32)
    b, g, r = cv2.split(im)
    sea = np.clip((b - r - 6) / 14, 0, 1) * np.clip((95 - (r + g + b) / 3) / 20, 0, 1)
    sea = cv2.GaussianBlur(sea, (0, 0), 0.8)[..., None]
    v = np.clip(80 + 1.0 * (r + g + b)[..., None] / 3, 0, 235) * np.array([1.0, 0.985, 0.98])
    return (v * (1 - sea) + np.array([54, 52, 60.0]) * sea).astype(np.uint8)


def make_moon():
    im = cv2.imread(str(MOON / "opening/assets/moon_lroc_color_1k.jpg"), cv2.IMREAD_GRAYSCALE)
    return cv2.merge([cv2.convertScaleAbs(im, alpha=1.5)] * 3)


@lru_cache(12)
def plain(name):
    """下絵。無ければ作って out/ に置く。"""
    f = OUT / f"atlas-{name}.png"
    if not f.exists():
        kind, _, arg = name.partition("-")
        a = globals()[f"make_{kind}"](*([arg] if arg else []))
        tmp = f.with_suffix(".tmp.png")
        Image.fromarray(a).save(tmp)
        tmp.replace(f)
    return np.array(Image.open(f))


def smaller(a):
    return [a] + [cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) for s in (0.5, 0.25)]


@lru_cache(12)
def pyramid(name):
    return smaller(plain(name))


@lru_cache(100)
def area_mask(prefs):
    """都道府県の番号の組の所を 255 にした 1 枚。"""
    return smaller((np.isin(plain("index"), prefs) * 255).astype(np.uint8))


def fit(west, south, east, north, area=(60, 60, 950, 1020)):
    """範囲を画面の area に収めるカメラ (中心の経度, 中心のメルカトル緯度, 倍率, 画面の x, y)。"""
    w, h = east - west, merc(north) - merc(south)
    k = min((area[2] - area[0]) / w, (area[3] - area[1]) / h)
    return np.array(
        [(west + east) / 2, (merc(south) + merc(north)) / 2, k, (area[0] + area[2]) / 2, (area[1] + area[3]) / 2]
    )


def move(c0, c1, q):
    """2 つのカメラの間。倍率は等比、位置は行き先が画面でまっすぐ動くように。"""
    k = c0[2] * (c1[2] / c0[2]) ** q
    r = q if abs(c1[2] / c0[2] - 1) < 1e-3 else (1 / c0[2] - 1 / k) / (1 / c0[2] - 1 / c1[2])
    c = c0 + (c1 - c0) * r
    c[2] = k
    c[3:] = c0[3:] + (c1[3:] - c0[3:]) * q
    return c


def drift(cam, u, s=0.05):
    c = cam.copy()
    c[2] *= 1 + s * u
    return c


def shot(levels, cam):
    r = PPD / cam[2]
    n = 0 if r < 1.5 else 1 if r < 3 else 2
    r /= 2**n
    x = (cam[0] - WEST) * PPD / 2**n - cam[3] * r
    y = (merc(NORTH) - cam[1]) * PPD / 2**n - cam[4] * r
    a = levels[n]
    return cv2.warpAffine(
        a,
        np.float32([[r, 0, x], [0, r, y]]),
        (1080, 1080),
        flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
        borderValue=rgb(BG) if a.ndim == 3 else 0,
    )


def land(cam):
    return shot(pyramid("land"), cam)


def prefs(cam, *ids):
    return shot(area_mask(ids), cam)


def xy(cam, pts):
    p = np.asarray(pts, float)
    return np.stack([cam[3] + (p[..., 0] - cam[0]) * cam[2], cam[4] - (merc(p[..., 1]) - cam[1]) * cam[2]], -1)


JAPAN = fit(128.6, 30.6, 145.9, 45.6)
WHOLE = fit(126.5, 25.6, 146, 45.6)  # 沖縄まで


# ---- 部品: 地球と月
def ball(a, cx, cy, r, lon0, lat0, name="globe"):
    """丸い天体を真上から見た絵 (正射図法)。"""
    ss = max(1, math.ceil(60 / r))
    n = math.ceil(r) + 2
    x0, y0 = math.floor(cx) - n, math.floor(cy) - n
    m = 2 * n * ss
    g = ((np.arange(m) + 0.5) / ss).astype(np.float32)
    x, y = np.meshgrid((g + x0 - cx) / r, -(g + y0 - cy) / r)
    rho = np.sqrt(x * x + y * y)
    z = np.sqrt(np.clip(1 - rho * rho, 0, 1))
    p0 = math.radians(lat0)
    lat = np.arcsin(np.clip(z * math.sin(p0) + y * math.cos(p0), -1, 1))
    lon = np.degrees(np.arctan2(x, z * math.cos(p0) - y * math.sin(p0))) + lon0
    t = plain(name)
    h, w = t.shape[:2]
    col = cv2.remap(
        t,
        (((lon + 180) % 360) / 360 * w).astype(np.float32),
        ((90 - np.degrees(lat)) / 180 * h).astype(np.float32),
        cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_REPLICATE,
    ).astype(np.float32)
    col *= (0.42 + 0.58 * np.clip(0.75 * z - 0.35 * x + 0.45 * y, 0, 1))[..., None]
    alpha = np.clip((1 - rho) * r * ss + 0.5, 0, 1)
    if ss > 1:
        col = cv2.resize(col * alpha[..., None], (2 * n, 2 * n), interpolation=cv2.INTER_AREA)
        alpha = cv2.resize(alpha, (2 * n, 2 * n), interpolation=cv2.INTER_AREA)[..., None]
    else:
        alpha = alpha[..., None]
        col = col * alpha
    u0, v0, u1, v1 = max(x0, 0), max(y0, 0), min(x0 + 2 * n, 1080), min(y0 + 2 * n, 1080)
    if u1 > u0 and v1 > v0:
        s = np.s_[v0 - y0 : v1 - y0, u0 - x0 : u1 - x0]
        a[v0:v1, u0:u1] = (a[v0:v1, u0:u1] * (1 - alpha[s]) + col[s]).astype(np.uint8)


@lru_cache(1)
def stars():
    a = blank()
    rng = np.random.default_rng(3)
    for x, y, s in rng.random((150, 3)):
        dot(a, x * 1080, y * 1080, 1 + 1.6 * s, mix(BG, WHITE, 0.25 + 0.4 * s), 0)
    return a


KM = dict(expressway=9_201, national=56_193, prefectural=129_836, municipal=1_036_102)
TOTAL, LAP = 1_231_333, 40_075
R_EARTH, R_MOON, WAY = 6371.0, 1737.4, 384_400 - 6371.0 - 1737.4  # 長さの単位は km。WAY は地球の表面から月の表面まで
TURNS = TOTAL / WAY
UP = np.array([0.73, -0.6834])  # 地球から月への向き
SIDE = np.array([0.6834, 0.73])


class Space:
    """地球と月を同じ縮尺で置いた画。e は地球の中心、way は地球の表面から月の表面までの画素。"""

    def __init__(self, e, way):
        self.e, self.way, k = np.array(e, float), way, way / WAY
        self.re, self.rm = R_EARTH * k, R_MOON * k
        self.moon = self.e + UP * (self.re + way + self.rm)

    def at(self, turn, side=0.0):
        """道の先が turn 回目の片道まで来た所。奇数回目は月から地球へ戻る。"""
        leg = min(int(turn), 2)
        f = turn - leg
        return self.e + UP * (self.re + self.way * (1 - f if leg == 1 else f)) + SIDE * (18 * leg + side)

    def draw(self, turn, w=11):
        a = stars().copy()
        way = [self.e + UP * self.re, self.e + UP * (self.re + self.way)]
        line(a, way, GREY, 4, dash=(5, 17), halo=False)
        ball(a, *self.e, self.re, 137, 25)
        ball(a, *self.moon, self.rm, 0, 0, "moon")
        pts = [self.at(0)]
        for leg in range(1, 4):
            pts += [self.at(leg - 1e-6 if turn >= leg and leg < 3 else turn)]
            if turn < leg or leg == 3:
                break
            pts += [self.at(leg + 1e-6)]
        tip = line(a, pts, WHITE, w)
        dot(a, *tip, w * 0.9, WHITE)
        return a, tip

    def lens(self, a, body, x, y, r, name, side, times=6):
        """天体を times 倍にした丸と、もとの位置を結ぶ線。"""
        p = self.e if body == "globe" else self.moon
        q = self.re if body == "globe" else self.rm
        line(a, [p, (x, y)], GREY, 3, halo=False)
        dot(a, x, y, r, BG, 0)
        ball(a, x, y, q * times, *((137, 25) if body == "globe" else (0, 0)), body)
        ring(a, x, y, r, GREY, 5)
        tag(a, x + side * (r + 24), y, name, 60, anchor="l" if side > 0 else "r")


NEAR, FAR = ((100, 975), 1060), ((95, 985), 830)


def lenses(s, a):
    s.lens(a, "globe", 450, 905, 128, "地球", 1)
    s.lens(a, "moon", 640, 165, 74, "月", -1)
    tag(a, 928, 1035, "丸の中は6倍", 44, GREY, anchor="r")


def reach_moon(j, u):
    if j == 0:
        s = Space(*NEAR)
        a, tip = s.draw(0.12 + 0.5 * u)
        lenses(s, a)
        ask(a, 260, 420, 230, MINT, u)
        return a
    if j == 1:
        s = Space(*NEAR)
        turn = 0.62 + 0.38 * lin(u, 0, 0.22) + 0.62 * seg(u, 0.55, 1)
        a, tip = s.draw(turn)
        lenses(s, a)
        for d in (0.22, 0.32, 0.42):
            q = lin(u, d, d + 0.2)
            if 0 < q < 1:
                ring(a, *s.moon, 14 + 120 * q, mix(MINT, BG, q), 8)
        if u >= 0.22:
            tag(a, 300, 300, "届いた！", 84, MINT, seg(u, 0.22, 0.3))
        tag(a, 305, 420, f"約{count(u, 0.24, 0.5, 123, 1)}万km", 96, WHITE, seg(u, 0.22, 0.3))
        return a
    if j == 2:
        q = seg(u, 0, 0.3)
        (e0, w0), (e1, w1) = NEAR, FAR
        s = Space(np.array(e0) + (np.array(e1) - e0) * q, w0 + (w1 - w0) * q)
        turn = float(np.interp(u, [0, 0.2, 0.5, 0.68], [1.62, 2, 3, TURNS]))
        a, tip = s.draw(turn)
        tag(a, 190, 1000, "地球", 52, anchor="l")
        tag(a, min(s.moon[0] + 60, 880), s.moon[1] + 42, "月", 60, q=q, anchor="l")
        ring(a, *s.moon, 20, GREY, 4)
        for i, (msg, on) in enumerate([("月まで行って", 0.02), ("帰って", 0.2), ("もう一度、月へ", 0.5)]):
            lit = seg(u, on, on + 0.08)
            tag(a, 60, 120 + 92 * i, msg, 60, WHITE if lit > 0.5 else DIM, anchor="l")
        if u > 0.68:
            tag(a, 60, 396, "月を越えた！", 72, MINT, seg(u, 0.68, 0.76), "l")
            ring(a, *tip, 22 + 34 * pulse(u - 0.68, 7), MINT, 7)
        return a
    if j == 3:
        a = stars().copy()
        cx, cy, r, turn = 480, 540, 285, 360 * KM["expressway"] / LAP
        ball(a, cx, cy, r, 100 + 26 * u, 90)
        full = [(cx + 345 * math.sin(math.radians(t)), cy - 345 * math.cos(math.radians(t))) for t in range(361)]
        line(a, full, GREY, 5, dash=(6, 20), halo=False)
        f = seg(u, 0, 0.42) * turn / 360
        tip = line(a, full, CORAL, 34, max(f, 0.004))
        tag(a, cx, cy - 64, "高速道路だけ", 60, CORAL)
        tag(a, cx, cy + 36, f"約{count(u, 0, 0.42, 9200):,}km", 92)
        if u > 0.45:  # 足りない分をたどる
            q = seg(u, 0.5, 0.95)
            f1 = f + (1 - f) * q
            line(a, cut(full, f + 0.012, max(f1, f + 0.013)), GREY, 12, dash=(20, 16), halo=False)
            ring(a, *tip, 26 + 22 * pulse(u - 0.45, 6), WHITE, 7)
            tag(a, cx, cy + 146, "1周に足りない", 60, MINT, seg(u, 0.5, 0.6))
        return a
    if j == 4:
        order = [("expressway", "高速道路", CORAL), ("national", "国道", ICE)]
        order += [("prefectural", "都道府県道", VIOLET), ("municipal", "市町村道", MINT)]
        at = [0, 0.08, 0.18, 0.28, 0.55]
        cam = move(fit(129, 30.8, 146, 45.6, (250, 20, 1050, 800)), fit(134.4, 33.6, 141.4, 38.6, (60, 60, 1060, 800)), seg(u, 0.45, 1))
        a = fade(land(cam), 0.8)
        x = 60
        for i in (3, 2, 1, 0):  # 太い道を上に重ねる
            kind, _, c = order[i]
            q = max(seg(u, at[i], at[i + 1]), 1 if i == 0 else 0)
            tint(a, shot(pyramid(f"road-{kind}"), cam), c, q * (1 if i == 3 else 1 - 0.85 * seg(u, 0.5, 0.68)))
        box(a, 0, 820, 1080, 1080, BG)
        for i, (kind, name, c) in enumerate(order):
            q = max(seg(u, at[i], at[i + 1]), 1 if i == 0 else 0)
            w = 890 * KM[kind] / TOTAL
            box(a, x, 930, x + max(w * q, 3), 1040, c)
            x += w * q
            tag(a, 50, 70 + 66 * i, name, 50, c, q, "l")
        if u > at[3]:
            tag(a, 505, 872, f"市町村道 {count(u, at[3], at[4], 84, 1)}%", 84, MINT, seg(u, 0.28, 0.34))
        return a
    a = land(drift(WHOLE, u))
    cam = drift(WHOLE, u)
    seq = [23, 13, 1, 34, 40, 20, 27, 8, 38, 3, 47, 22, 15, 28, 46, 7, 12, 33, 21, 5]
    t = u * 13
    for k, alpha in ((int(t), 0.95), (int(t) - 1, 0.5 * (1 - t % 1))):
        if k >= 0:
            tint(a, prefs(cam, seq[k % len(seq)]), MINT, alpha)
    ask(a, 300, 300, 240, WHITE, u)
    tag(a, 300, 470, "？km", 84, MINT)
    return a


# ---- 橋
def car(a, x, y, w, color):
    """横から見た車。(x, y) は車の中央の足もと。"""
    h = w * 0.2
    x0 = x - w / 2
    body = [(0, 1), (0, 2.1), (0.2, 2.3), (0.3, 3.4), (0.68, 3.4), (0.82, 2.3), (1, 2), (1, 1)]
    poly(a, [(x0 + w * p, y - h * q * 0.62) for p, q in body], color)
    poly(a, [(x0 + w * p, y - h * q * 0.62) for p, q in [(0.27, 2.3), (0.34, 3.1), (0.65, 3.1), (0.75, 2.3)]], BG)
    for p in (0.22, 0.78):
        dot(a, x0 + w * p, y - h * 0.5, h * 0.5, WHITE, max(1, round(w / 40)))


def bridge(a, x, y, w, color, arch=True, t=1.0):
    """横から見た橋。(x, y) は左の端の路面。"""
    n = max(2, round(9 * t))
    line(a, [(x, y), (x + w, y)], color, n * 2, halo=False)
    if arch:
        top = [(x + w * s, y - w * 0.24 * 4 * s * (1 - s)) for s in np.linspace(0, 1, 25)]
        line(a, top, color, n, halo=False)
        for i in range(3, 24, 3):
            line(a, [top[i], (top[i][0], y)], color, max(1, n // 2), halo=False)
    for s in (0.03, 0.97) if arch else (0.03, 0.35, 0.65, 0.97):
        line(a, [(x + w * s, y), (x + w * s, y + w * 0.13)], color, n, halo=False)


def road_bar(a, x0, y0, x1, y1, color, u):
    """帯の中を白い破線が流れる道。"""
    box(a, x0, y0, x1, y1, color)
    y = (y0 + y1) / 2
    for x in np.arange(x0 - 60 + (u * 400) % 60, x1, 60):
        box(a, max(x, x0), y - 3, min(x + 30, x1), y + 3, BG)


BX, BK = 70, 870 / 15000  # 橋の帯の左端、1 km の画素


def axis(a, y0, y1):
    for v in (0, 5000, 10000, 15000):
        x = BX + v * BK
        line(a, [(x, y0), (x, y1)], DIM, 3, halo=False)
        if v < 15000:
            tag(a, max(x, 88), y1 + 40, f"{v:,}" if v else "0km", 44, GREY)
    tag(a, 960, y1 + 40, "15,000", 44, GREY, anchor="r")


B_KM, H_KM = 13_862, 9_201


def bridges(j, u):
    a = blank()
    if j == 0:
        off = 240 * u
        tag(a, 60, 110, "日本の橋", 76, ICE, anchor="l")
        for i in range(-1, 7):
            x = 40 + 260 * i - off % 520
            bridge(a, x, 340, 252, ICE, i % 2 == 0)
        for i in range(4):
            car(a, (i * 330 + 500 * u) % 1300 - 100, 331, 74, WHITE)
        ask(a, 480, 540, 200, MINT, u)
        tag(a, 60, 735, "高速道路", 76, CORAL, anchor="l")
        road_bar(a, 0, 800, 1080, 950, CORAL, u)
        for i in range(4):
            car(a, (i * 330 + 160 + 760 * u) % 1300 - 100, 860 if i % 2 else 938, 100, WHITE)
        return a
    if j == 1:
        axis(a, 120, 860)
        q = seg(u, 0, 0.45)
        xb, xh = BX + B_KM * BK * max(q, 0.02), BX + H_KM * BK
        road_bar(a, BX, 640, xh, 790, CORAL, u)
        tag(a, BX + 24, 590, "高速道路", 60, CORAL, anchor="l")
        box(a, BX, 330, xb, 480, ICE)
        tag(a, BX + 24, 280, "橋", 72, ICE, anchor="l")
        for i in range(12):  # 帯の中に橋が並ぶ
            x = BX + 10 + 72.5 * i
            if x + 60 < xb:
                bridge(a, x, 430, 60, BG, True, 0.5)
        tag(a, 560, 185, f"約{count(u, 0.02, 0.45, 13900):,}km", 104, WHITE, 1 if u > 0.02 else 0)
        if xb > xh:
            line(a, [(xh, 330), (xh, 790)], WHITE, 5, dash=(14, 12))
        if u > 0.5:  # 車が帯の端まで走る。高速道路の車が先に止まる
            v = 1000 * lin(u, 0.5, 0.98)
            car(a, min(BX + 60 + v, xb - 60), 318, 110, WHITE)
            if v > 330:  # 名札の右から見せる
                car(a, min(BX + 60 + v, xh - 60), 628, 110, WHITE)
        return a
    if j == 2:
        axis(a, 120, 860)
        xb, xh = BX + B_KM * BK, BX + H_KM * BK
        box(a, BX, 330, xb, 480, ICE)
        tag(a, BX + 24, 280, "橋", 72, ICE, anchor="l")
        road_bar(a, BX, 640, xh, 790, CORAL, u)
        tag(a, BX + 24, 590, "高速道路", 60, CORAL, anchor="l")
        tag(a, 620, 590, f"約{count(u, 0, 0.32, 9200):,}km", 80, WHITE)
        if u > 0.36:  # 高速道路の長さを橋の帯へ写し、残りに半分を足す
            for q, x0, x1 in ((seg(u, 0.36, 0.52), BX, xh), (seg(u, 0.56, 0.7), xh, xh + H_KM * BK / 2)):
                if q > 0:
                    y = 640 - 285 * q
                    box(a, x0 + 3, y, x1 - 3, y + 100, CORAL)
                    if q > 0.98:
                        tag(a, (x0 + x1) / 2, y + 50, "1本分" if x0 == BX else "半分", 60)
        if u > 0.7:
            tag(a, 560, 185, "約1.5倍", round(110 + 8 * pulse(u - 0.7, 5)), MINT, seg(u, 0.7, 0.77))
        return a
    if j == 3:
        n = 6924
        k = max(60, round(n * seg(u, 0, 0.5)))
        grid = np.zeros((830, 840, 3), np.uint8) + np.uint8(rgb(BG))
        yy, xx = np.divmod(np.arange(n), 84)
        cell = np.full((n, 3), rgb(SOIL), np.uint8)
        cell[:k] = rgb(ICE)
        if u > 0.5:  # 並べ終わったあとは、光の波が通る
            wave = np.clip(1 - np.abs((xx + yy) / 166 - 1.4 * lin(u, 0.5, 1) + 0.1) * 9, 0, 1)[:, None]
            cell = (cell + (255 - cell) * wave).astype(np.uint8)
        for dy in range(7):
            for dx in range(7):
                grid[yy * 10 + dy, xx * 10 + dx] = cell
        a[205:1035, 70:910] = grid
        tag(a, 490, 82, f"{max(1, count(u, 0, 0.5, 69, 1))}万か所" + ("以上" if u >= 0.5 else ""), 104)
        tag(a, 490, 168, "1つの点は、橋100か所", 46, ICE)
        q = seg(u, 0.55, 0.68)
        if q > 0:
            x, y, r = 620, 690, 270 * q
            line(a, [(273, 408), (x, y)], WHITE, 5)
            dot(a, x, y, r, BG, 0)
            for i in range(100):
                p = (i % 10 - 4.5) * 40 * q, (i // 10 - 4.5) * 36 * q
                if lin(u, 0.62, 0.85) * 100 > i:
                    bridge(a, x + p[0] - 15 * q, y + p[1], 30 * q, ICE, True, 0.25)
            ring(a, x, y, r, WHITE, 7)
            ring(a, 273, 408, 12, WHITE, 5)
        return a
    if j == 4:
        w = 1080
        one = blank()
        box(one, 0, 700, w, 1080, mix(BG, ICE, 0.6))
        for i in range(5):
            y = 760 + 62 * i
            for x in np.arange(-240 + (u * 700 + 97 * i) % 240, 1080, 240):
                line(one, [(x, y), (x + 100, y)], ICE, 5, halo=False)
        for s in (0, 1):
            f = lambda x: x if s == 0 else 1080 - x  # noqa: E731, B023
            poly(one, [(f(0), 560), (f(150), 560), (f(250), 1080), (f(0), 1080)], DIM)
        bridge(one, 140, 560, 800, ICE, False, 2)
        for x in np.arange(140, 941, 80):
            line(one, [(x, 552), (x, 500)], ICE, 6, halo=False)
        line(one, [(140, 500), (940, 500)], ICE, 6, halo=False)
        car(one, -120 + 1500 * lin(u, 0.0, 0.62), 548, 188, WHITE)
        z = 3 ** seg(u, 0.55, 0.85)  # 1 つの橋から引いて、たくさんの橋へ
        if z > 1.001:
            n = 1080 / z
            small = cv2.resize(one, (round(n), round(n)), interpolation=cv2.INTER_AREA)
            m = np.tile(small, (5, 5, 1))
            c = round(2.5 * small.shape[0])
            a = m[c - 540 : c + 540, c - 540 : c + 540].copy()
        else:
            a = one
        if u < 0.55:
            q = seg(u, 0.08, 0.3)
            line(a, [(140, 420), (140 + 800 * max(q, 0.01), 420)], WHITE, 6)
            for x in (140, 140 + 800 * q):
                line(a, [(x, 395), (x, 445)], WHITE, 6)
        fog = seg(u, 0.55, 0.65)
        box(a, 0, 0, 1080, 330, BG, fog)
        tag(a, 490, 110, "13,862km ÷ 692,416か所", 60, GREY)
        tag(a, 490, 240, "平均 約20m", 110, WHITE, seg(u, 0.12, 0.28))
        tag(a, 60, 1035, "模式図", 44, GREY, anchor="l")
        return a
    # 5: トンネル
    poly(a, [(0, 900), (0, 760), (150, 560), (330, 300), (470, 180), (610, 330), (720, 290), (900, 560), (1080, 800), (1080, 900)], DIM)
    box(a, 0, 900, 1080, 1080, SOIL)
    box(a, 0, 780, 1080, 900, BG)
    box(a, 0, 884, 1080, 900, GREY)
    for i, x in enumerate(np.arange(60, 1080, 120)):
        on = pulse(u * 1 - i * 0.09, 3)
        box(a, x, 782, x + 56, 794, mix(GREY, WHITE, on))
    for i in range(3):
        x = (i * 420 + 1100 * u) % 1300 - 110
        poly(a, [(x + 70, 860), (x + 250, 826), (x + 250, 884)], WHITE, 0.28)
        car(a, x, 884, 150, (CORAL, ICE, WHITE)[i])
    ask(a, 485, 540, 190, MINT, u, msg="？km")
    tag(a, 485, 990, "日本の道路のトンネル", 60)
    return a


# ---- 名古屋
NAGOYA = (136.8815, 35.1709)
CHUBU = fit(134.3, 34.2, 140.3, 37.7, (10, 40, 1070, 760))
IN_EAST = [("jma", "天気予報"), ("sangen", "古代の関所"), ("donbei", "どん兵衛の味"), ("zoni", "お雑煮の餅")]
IN_WEST = [("freq", "電気の周波数"), ("ntt", "電話の会社"), ("dialect", "方言"), ("istl", "地面の構造線"), ("meti", "経済産業局")]
SPREAD = ["freq", "istl", "dialect", "ntt", "meti", "jma", "donbei", "zoni", "sangen"]


@lru_cache(1)
def borders():
    """境目の線。重なりを避けて東西に少しずつずらす (模式図)。"""
    from shapely.geometry import MultiLineString, shape
    from shapely.ops import linemerge

    out = {}
    for f in json.loads((CACHE / "east-west-lines/line_geoms.geojson").read_text())["features"]:
        name = f["properties"]["id"]
        if name not in SPREAD:
            continue
        g = shape(f["geometry"])
        if g.geom_type != "LineString":
            g = linemerge(MultiLineString([p for p in g.geoms if p.geom_type == "LineString"]))
        dx = (SPREAD.index(name) - 4) * 0.045
        parts = [np.array(p.simplify(0.008).coords) for p in getattr(g, "geoms", [g]) if p.length > 0.06]
        out[name] = [p + (dx, 0) for p in parts]
    return out


def border(a, cam, name, color, w=9, q=1.0):
    """線を北から南へ、進み q まで引く。"""
    if q <= 0:
        return
    stop = -40 + 860 * q
    runs = []
    for p in borders()[name]:
        s = xy(cam, p)
        keep = s[:, 1] <= stop
        for run in np.split(np.arange(len(s)), np.flatnonzero(np.diff(keep)) + 1):
            if keep[run[0]] and len(run) > 1:
                runs.append(fixed(s[run]))
    for c, width in ((BG, w + 6), (color, w)):  # 縁取りを先に全部引く
        cv2.polylines(a, runs, False, rgb(c), width, cv2.LINE_AA, 4)


def halves(a, cam, x, alpha=0.75):
    """陸を、画面の x を通る斜めの境目で西と東に塗り分ける。"""
    yy, xx = np.mgrid[0:1080, 0:1080].astype(np.float32)
    east = np.clip((xx - x + (yy - 540) * 0.25) / 40 + 0.5, 0, 1)
    m = prefs(cam, *range(1, 48)).astype(np.float32)
    tint(a, (m * east).astype(np.uint8), CORAL, alpha)
    tint(a, (m * (1 - east)).astype(np.uint8), ICE, alpha)


def town(a, cam, color=WHITE, r=17, dy=58):
    x, y = xy(cam, NAGOYA)
    dot(a, x, y, r, color, 7)
    tag(a, x, y + dy, "名古屋", 60, color)
    return x, y


def nagoya(j, u):
    if j == 0:
        cam = drift(fit(133.6, 33.4, 140.2, 37.8, (0, 120, 960, 1000)), u, 0.08)
        a = land(cam)
        x, y = xy(cam, NAGOYA)
        halves(a, cam, x + 190 * math.cos(u * 13))
        town(a, cam)
        box(a, 0, 0, 1080, 180, BG)
        tag(a, 70, 100, "西日本？", 84, ICE, anchor="l")
        tag(a, 945, 100, "東日本？", 84, CORAL, anchor="r")
        ring(a, x, y, 34 + 26 * pulse(u, 5), WHITE, 6)
        return a
    cam = drift(CHUBU, u, 0.03)
    if j == 1:
        a = land(cam)
        seq = [n for pair in zip(IN_WEST, IN_EAST + [None]) for n in pair if n]
        n = min(9, int(1 + 9 * lin(u, 0, 0.52)))
        for i, (k, _) in enumerate(seq):
            border(a, cam, k, GREY, 8, lin(u, 0.055 * i - 0.05, 0.055 * i + 0.1))
        i = min(8, int(9 * lin(u, 0, 0.5))) if u < 0.52 else int((u - 0.52) * 13)  # 線ごとに答えが変わる
        k = seq[i % 9]
        c = CORAL if k in IN_EAST else ICE
        border(a, cam, k[0], c, 12, 1 if u >= 0.52 else lin(u, 0.055 * i - 0.05, 0.055 * i + 0.1))
        town(a, cam, c)
        box(a, 0, 775, 1080, 1080, BG, 0.92)
        tag(a, 60, 850, f"{n}本の線", 100, anchor="l")
        tag(a, 60, 975, "名古屋は", 60, GREY, anchor="l")
        tag(a, 325, 972, "東日本" if c == CORAL else "西日本", 84, c, anchor="l")
        tag(a, 925, 1030, "模式図", 44, GREY, anchor="r")
        return a
    if j in (2, 3):
        a = land(cam)
        mine, other, c = (IN_EAST, IN_WEST, CORAL) if j == 2 else (IN_WEST, IN_EAST, ICE)
        side = range(1, 25) if j == 2 else [p for p in range(1, 48) if not (p <= 15 or p in (19, 20))]
        tint(a, prefs(cam, *side), c, 0.3 * seg(u, 0, 0.2))
        for k, _ in other:
            border(a, cam, k, DIM, 5)
        hot = [max(0, 1 - abs((u - 0.68) * 14 - i)) if u > 0.6 else 0 for i in range(len(mine))]
        for i, (k, _) in enumerate(mine):
            q = max(lin(u, i * 0.13, i * 0.13 + 0.16), 0.3 if i == 0 else 0)
            border(a, cam, k, mix(c, WHITE, hot[i]), 9 + round(6 * hot[i]), q)
        box(a, 0, 712, 1080, 1080, BG, 0.92)
        for i, (_, name) in enumerate(mine):
            tag(a, (60, 520)[i % 2], (835, 915, 995)[i // 2], name, 55, WHITE if hot[i] else c, seg(u, i * 0.13, i * 0.13 + 0.1) if i else 1, "l")
        town(a, cam, c)
        tag(a, 60, 745, f"{'東' if j == 2 else '西'}日本になる {min(len(mine), int(1 + u / 0.13))}本", 68, c, anchor="l")
        tag(a, 930, 1040, "模式図", 44, GREY, anchor="r")
        return a
    if j == 4:
        cam = drift(fit(135.75, 34.05, 139.25, 36.9, (20, 235, 1010, 1070)), u, 0.03)
        a = fade(land(cam), 0.85)
        tint(a, prefs(cam, 16, 17, 18, 30), MINT, 0.3 * seg(u, 0.6, 0.8))
        big = [(23, "愛知県", 754, (137.15, 35.03)), (22, "静岡県", 363, (138.3, 35.03)), (20, "長野県", 205, (138.05, 36.2))]
        big += [(21, "岐阜県", 198, (136.95, 35.85)), (24, "三重県", 177, (136.3, 34.45))]
        for i, (p, name, v, at) in enumerate(big):
            q = max(seg(u, 0.02 + 0.13 * i, 0.12 + 0.13 * i), 0.4 if i == 0 else 0)
            tint(a, prefs(cam, p), MINT, q * (0.35 + 0.55 * v / 754 + 0.1 * pulse(u - 0.1 * i, 3)))
            x, y = xy(cam, at)
            tag(a, x, y - 26, name, 44, WHITE, q)
            tag(a, x, y + 30, f"{v}万人", 52, WHITE, q)
        tag(a, 490, 96, f"{count(u, 0, 0.5, 2192, 4):,}万人", 116)
        tag(a, 490, 194, "線によって東にも西にもなる", 48, MINT)
        return a
    cam = drift(WHOLE, u)
    a = land(cam)
    halves(a, cam, 590 + 230 * math.sin(u * 11))
    ask(a, 285, 330, 260, WHITE, u)
    return a


# ---- 高速道路と地球1周
def orbit(a, x, y, r, lon0, parts, lat0=22, guide=True):
    """地球と、赤道の上に巻いた道。parts は (周の数で測った始まり, 終わり, 色) の並び。東経 140 度から東へ巻く。"""

    def run(t0, t1, out=0.0):
        t = np.linspace(t0, t1, max(3, round(abs(t1 - t0) * 240)))
        lon = np.radians(140 + 360 * t - lon0)
        k = r * (1.13 + 0.11 * t + out)
        tilt = math.radians(lat0)
        p = np.stack([x + k * np.sin(lon), y + k * math.sin(tilt) * np.cos(lon)], 1)
        return p, np.cos(lon) >= 0

    def draw(front):
        jobs = [(0, 1, GREY, 4)] if guide else []
        for t0, t1, c, w in jobs + [(*q, 24) for q in parts]:
            if t1 <= t0:
                continue
            p, near = run(t0, t1) if w > 4 else run(0, 1, -0.055)
            near = near == front
            for k in np.split(np.arange(len(p)), np.flatnonzero(np.diff(near)) + 1):
                if near[k[0]]:
                    k = k if k[0] == 0 else np.r_[k[0] - 1, k]
                    if len(k) > 1:
                        c1 = c if front else mix(c, BG, 0.55)
                        line(a, p[k], c1, w, dash=(6, 18) if w == 4 else None, halo=w > 4 and front)

    draw(False)
    ball(a, x, y, r, lon0, lat0)
    draw(True)
    return run(parts[-1][1], parts[-1][1])[0][0]


def spiral(a, x, y, r, turns, parts, spin, gap=60):
    """北極の真上から見た地球のまわりに、道を巻く。turns は巻き終わりの周の数。"""
    ball(a, x, y, r, 100 + spin, 90)
    t = np.linspace(0, 1, 361) * 2 * np.pi
    line(a, np.stack([x + (r + 28) * np.sin(t), y - (r + 28) * np.cos(t)], 1), GREY, 4, dash=(6, 18), halo=False)
    tip = None
    for t0, t1, c in parts:
        t1 = min(t1, turns)
        if t1 > t0:
            t = np.linspace(t0, t1, max(3, round((t1 - t0) * 300)))
            k = r + 62 + gap * t
            tip = line(a, np.stack([x + k * np.sin(2 * np.pi * t), y - k * np.cos(2 * np.pi * t)], 1), c, 34, halo=False)
    return tip


HW, NW = 9_201 / LAP, 65_395 / LAP  # 高速道路と、国道まで足した道の、地球の周の数


def highway_earth(j, u):
    a = stars().copy()
    x, y, r = 480, 610, 300
    if j == 0:
        tip = orbit(a, x, y, r, 165 + 14 * u, [(0, 0.05 + 0.1 * u, CORAL)])
        ring(a, *tip, 22 + 16 * pulse(u, 5), WHITE, 6)
        ask(a, 480, 160, 220, MINT, u)
        return a
    if j == 1:
        spin = 179 + 360 * seg(u, 0.45, 1)  # 一回りして、道の無い所を見せる
        tip = orbit(a, x, y, r, spin, [(0, 0.15 + (HW - 0.15) * seg(u, 0, 0.4), CORAL)])
        if u < 0.5:
            ring(a, *tip, 24 + 16 * pulse(u, 5), WHITE, 6)
        tag(a, 490, 80, "高速道路", 60, CORAL)
        tag(a, 490, 180, f"約{6000 + count(u, 0, 0.4, 3200):,}km", 120)
        return a
    if j == 2:
        a = blank()
        wide = 860
        q = seg(u, 0.04, 0.34)
        bend = 2 * math.pi / wide * (1 - q)
        t = np.linspace(0, wide, 400)
        if q < 1:  # 輪がほどけて帯になる
            p = np.stack([np.sin(bend * t) / bend, (1 - np.cos(bend * t)) / bend], 1)
            x0, y0 = 480 - 420 * q, 450 + 30 * q
            line(a, p + (x0, y0), GREY, 50, halo=False)
            line(a, (p + (x0, y0))[: round(400 * HW)], CORAL, 50, halo=False)
            if q < 0.15:
                ball(a, 480, 450 + wide / 2 / math.pi, 92 * (1 - q / 0.15) + 1, 140, 90)
        else:
            box(a, 60, 455, 60 + wide, 505, GREY)
            drop = 190 * seg(u, 0.36, 0.5)
            box(a, 60, 455 + drop, 60 + wide * HW, 505 + drop, CORAL)
            for i in range(5):
                f = seg(u, 0.4 + 0.03 * i, 0.5 + 0.03 * i)
                xx = 60 + wide * i / 4
                line(a, [(xx, 430), (xx, 430 + 320 * max(f, 0.01))], WHITE if i == 1 else DIM, 5, dash=(14, 12))
            tag(a, 60 + wide / 4, 810, "4分の1", 60, WHITE, seg(u, 0.55, 0.65))
            if u > 0.6:
                ring(a, 60 + wide * HW, 480 + drop, 38 + 18 * pulse(u - 0.6, 5), WHITE, 6)
            tag(a, 345, 670, "高速道路 約9,200km", 60, CORAL, seg(u, 0.4, 0.5), "l")
        tag(a, 480, 200, "地球1周", 68, GREY)
        tag(a, 480, 310, "約4万km", 120)
        return a
    if j == 3:
        t = HW + 0.03 + (NW - HW - 0.03) * seg(u, 0, 0.55)
        spin = 150 + 360 * t + 60 * seg(u, 0.55, 1) - 30
        tip = orbit(a, x, y, r, spin, [(0, HW, CORAL), (HW, t, ICE)], guide=False)
        ring(a, *tip, 24 + 16 * pulse(u, 6), WHITE, 6)
        tag(a, 325, 80, "高速道路", 60, CORAL)
        tag(a, 625, 80, "＋ 国道", 60, ICE)
        v = 65000 if u >= 0.55 else 9200 + count(u, 0, 0.55, 55800, 100)
        tag(a, 490, 185, f"約{v:,}km", 120)
        return a
    if j == 4:
        t = float(np.interp(u, [0, 0.32, 0.4, 0.62], [0.12, 1, 1, NW]))
        tip = spiral(a, 480, 550, 240, t, [(0, HW, CORAL), (HW, NW, ICE)], 40 * u, 72)
        ring(a, *tip, 28 + 18 * pulse(u, 6), WHITE, 7)
        if 0.3 < u < 0.62:
            tag(a, 480, 550, "1周", 130, WHITE, seg(u, 0.3, 0.36))
        if u >= 0.62:
            tag(a, 480, 550, "約1.6周", 120, MINT, seg(u, 0.62, 0.7))
        return a
    # 5: 地球から飛び出す道
    sky = np.roll(stars(), (round(260 * u), -round(280 * u)), (0, 1))
    a = sky.copy()
    p0, d = np.array([330.0, 790.0]), np.array([0.70, -0.714])
    ball(a, 210, 910, 250, 137 + 10 * u, 25)
    line(a, [p0 + d * 60, p0 + d * 1300], MINT, 40)
    for k in np.arange(60 + (u * 700) % 90, 1300, 90):  # 線の中を印が進む
        line(a, [p0 + d * k, p0 + d * (k + 36)], BG, 6, halo=False)
    ask(a, 330, 330, 290, WHITE, u)
    return a


# ---- 都道府県の道の長さ
@lru_cache(1)
def ranking():
    d = json.loads((MOON / "trial/road_breakdown_mlit2025.json").read_text())["prefectures"]
    return [(p["name"], p["km"]) for p in d]


KINDS = ("municipal", "prefectural", "national", "expressway")


@lru_cache(4)
def pref_roads(p):
    """1 つの都道府県の中の、全部の種類の道。"""
    m = np.max([plain(f"road-{k}") for k in KINDS], 0)
    return smaller(np.where(plain("index") == p, m, 0).astype(np.uint8))


def second_prefecture(j, u):
    if j == 0:
        cam = drift(WHOLE, u)
        a = land(cam)
        tint(a, prefs(cam, 1), ICE, 0.95)
        seq = [15, 23, 7, 40, 12, 20, 28, 11, 3, 13, 22, 34]  # 2 位の候補をめくる
        t = u * 11
        tint(a, prefs(cam, seq[int(t) % 12]), MINT, 0.95)
        tag(a, 60, 130, "1位 北海道", 84, ICE, anchor="l")
        tag(a, 60, 290, "2位", 110, MINT, anchor="l")
        ask(a, 400, 290, 220, MINT, u)
        return a
    if j == 1:
        cam = drift(move(fit(134, 33, 143, 39.5), fit(139.0, 35.55, 141.4, 37.0, (60, 300, 1000, 1060)), seg(u, 0, 0.4)), u, 0.05)
        a = fade(land(cam), 0.85)
        tint(a, prefs(cam, 8), MINT, 0.35)
        tint(a, shot(pref_roads(8), cam), MINT, seg(u, 0.1, 0.45))
        tag(a, 490, 100, "茨城県", 130, MINT)
        tag(a, 490, 235, f"約{count(u, 0, 0.5, 55700):,}km", 112)
        return a
    if j == 2:
        if u < 0.4:
            cam = drift(fit(139.2, 41.2, 146, 45.7, (30, 270, 1050, 1060)), u, 0.15)
            a = fade(land(cam), 0.85)
            tint(a, prefs(cam, 1), ICE, 0.3)
            tint(a, shot(pref_roads(1), cam), ICE, 0.4 + 0.6 * seg(u, 0, 0.3))
        else:
            a = stars().copy()
            laps = ranking()[0][1] / LAP
            t = 0.05 + (laps - 0.05) * seg(u, 0.4, 0.85)
            tip = spiral(a, 480, 660, 190, t, [(0, laps, ICE)], 40 * u, 48)
            ring(a, *tip, 26 + 16 * pulse(u, 6), WHITE, 7)
            if t >= 1:
                tag(a, 480, 660, f"{int(t)}周", 130)
        tag(a, 490, 80, "1位 北海道", 72, ICE)
        tag(a, 490, 190, f"約{count(u, 0, 0.3, 9, 1) or 1}万km", 116)
        return a
    if j == 3:
        a = blank()
        k = 850 / 95000
        rows = [(ICE, "約9万km", 1), (MINT, "約55,700km", 1)]
        rows += [(WHITE, "約50,800km", max(0.06, seg(u, 0, 0.25))), (WHITE, "約48,100km", seg(u, 0.36, 0.6))]
        for i, ((name, km), (c, text, q)) in enumerate(zip(ranking(), rows)):
            y = 95 + 245 * i
            on = q > 0
            tag(a, 60, y, f"{i + 1}位 " + (name if on else "？"), 68, c if on else GREY, anchor="l")
            box(a, 60, y + 55, 60 + km * k * q, y + 145, c)
            if q >= 1 or i == 2:
                tag(a, 940, y, text, 54, WHITE, 1 if i < 2 else lin(q, 0.6, 1), "r")
        x2 = 60 + ranking()[1][1] * k
        if u > 0.6:  # 2 位との差を線で見せる
            q = seg(u, 0.6, 0.85)
            line(a, [(x2, 395), (x2, 395 + 590 * q)], MINT, 6, dash=(16, 12))
        for i, (_, km) in enumerate(ranking()[:4]):  # 帯の中を光が流れる
            if rows[i][2] >= 1:
                x1 = 60 + km * k
                xx = 60 + (u * 1500 + 200 * i) % 1000
                box(a, xx, 150 + 245 * i, min(xx + 60, x1), 240 + 245 * i, BG, 0.25)
        return a
    if j == 4:
        a = blank()
        k, w = 640 / 95000, 880 / 47
        at = 1 + 22 * seg(u, 0, 0.45)
        for i, (name, km) in enumerate(ranking()):
            c = GREY if i + 1 <= at else DIM
            if i == 22 and at >= 23:
                c = CORAL
            hop = 0
            if u > 0.62 and i != 22:
                hop = max(0, 1 - abs(i - 60 * lin(u, 0.62, 1) + 4) / 3)
            box(a, 60 + w * i + 2, 960 - km * k, 60 + w * (i + 1) - 2, 960, mix(c, WHITE, 0.6 * hop))
        line(a, [(60, 962), (940, 962)], GREY, 4, halo=False)
        x = 60 + w * (at - 0.5)
        km = ranking()[min(46, round(at) - 1)][1]
        if at < 23:
            tag(a, max(90, x), 930 - km * k, f"{round(at)}", 60)
        else:
            tag(a, x, 905 - km * k, "東京都", 60, CORAL)
            ring(a, x, 960 - km * k / 2, 100 + 14 * pulse(u, 6), CORAL, 6)
            tag(a, 590, 270, "23位", 200, CORAL, seg(u, 0.45, 0.52))
            tag(a, 590, 430, "約24,000km", 84, WHITE, seg(u, 0.5, 0.58))
        tag(a, 60, 1020, "1位 北海道", 48, GREY, anchor="l")
        tag(a, 940, 1020, "47位 沖縄県", 48, GREY, anchor="r")
        return a
    cam = drift(WHOLE, u)
    a = land(cam)
    spots = [(13, 139.3, 35.7), (1, 142.9, 43.4), (40, 130.7, 33.5), (27, 135.5, 34.5), (4, 140.9, 38.4), (34, 132.7, 34.6)]
    spots += [(47, 127.95, 26.5), (17, 136.7, 37.0), (39, 133.4, 33.5), (2, 140.8, 40.8)]
    n = min(10, int(1 + 11 * u / 0.85))
    for i, (p, lon, lat) in enumerate(spots[:n]):
        tint(a, prefs(cam, p), MINT, 0.95 if i == n - 1 else 0.45)
    for i, (p, lon, lat) in enumerate(spots[:n]):
        x, y = xy(cam, (lon, lat))
        tag(a, min(x, 900), y + 5 * math.sin(u * 20 + i), "？位", 56, WHITE)
    ask(a, 260, 300, 200, MINT, u, msg="？位")
    return a


# ---- 日本人の半分が入る円
SAKU, NAKATSU = (138.3945, 36.2316), (137.4641, 35.4844)
TOKYO, OSAKA = (139.7671, 35.6812), (135.4959, 34.7025)
HONSHU = fit(130.9, 31.5, 142.9, 39.6, (10, 200, 1010, 1070))


def around(centre, km):
    """地球の上で、中心から km の所を結んだ輪 (経度, 緯度)。"""
    lon, lat = np.radians(centre)
    t, d = np.linspace(0, 2 * np.pi, 181), km / 6371
    la = np.arcsin(math.sin(lat) * math.cos(d) + math.cos(lat) * math.sin(d) * np.cos(t))
    lo = lon + np.arctan2(np.sin(t) * math.sin(d) * math.cos(lat), math.cos(d) - math.sin(lat) * np.sin(la))
    return np.degrees(np.stack([lo, la], 1))


def people(cam, centre=None, km=0, color=MINT, year=1.0, glow=1.0):
    """人口の光の地図。円の中だけ色を変える。year は 0 で 1920 年、1 で 2020 年。"""
    a = fade(land(cam), 0.6)
    m = shot(pyramid("light-2020" if year >= 0.5 else "light-1920"), cam)
    if 0 < year < 1:
        m = cv2.addWeighted(shot(pyramid("light-1920"), cam), 1 - year, shot(pyramid("light-2020"), cam), year, 0)
    if centre is None:
        tint(a, m, "#d8d4da")
        return a
    inside = np.zeros((1080, 1080), np.uint8)
    loop = xy(cam, around(centre, km))
    cv2.fillPoly(inside, [fixed(loop)], 255, cv2.LINE_AA, 4)
    tint(a, inside, color, 0.12)
    tint(a, cv2.multiply(m, 255 - inside, scale=1 / 255), "#bdb8c2", 0.8)
    tint(a, cv2.multiply(m, inside, scale=1 / 255), color, glow)
    line(a, loop, color, 9)
    return a


def spoke(a, cam, centre, km, color, turn, name=None, dy=56):
    """中心の点と、半径の線。"""
    c, loop = xy(cam, centre), xy(cam, around(centre, km))
    line(a, [c, loop[round(turn * 180) % 180]], color, 6)
    dot(a, *c, 13, WHITE)
    if name:
        tag(a, c[0], c[1] + dy, name, 56)


def half_circle(j, u):
    cam = drift(HONSHU, u, 0.03)
    if j == 0:
        cam = drift(JAPAN, u)
        t = u * 2 * math.pi
        c = (137.2 + 2.6 * math.sin(1.6 * t), 36.2 + 1.7 * math.sin(2.3 * t))
        km = 290 + 130 * math.sin(2 * t + 1)
        a = people(cam, c, km, WHITE, glow=1.0)
        spoke(a, cam, c, km, WHITE, 0.25)
        tag(a, 60, 120, "半径", 84, anchor="l")
        ask(a, 450, 120, 150, MINT, u, msg="？km")
        return a
    if j == 1:
        q = seg(u, 0, 0.42)
        km = max(20, 197.8 * q)
        a = people(cam, SAKU, km, glow=1 - 0.35 * pulse(max(0, u - 0.5), 4))
        spoke(a, cam, SAKU, km, MINT, 0.75 + (seg(u, 0.45, 1) if u > 0.45 else 0), "佐久市")
        tag(a, 60, 90, "半径", 72, anchor="l")
        tag(a, 60, 215, f"{count(u, 0, 0.42, 198, 1)}km", 150, MINT, anchor="l")
        tag(a, 60, 1000, "円の中に、日本人の半分", 60, WHITE, seg(u, 0.48, 0.58), "l")
        return a
    if j == 2:
        cam = drift(fit(130.9, 30.9, 142.9, 39.6, (10, 200, 1010, 1070)), u, 0.03)
        a = people(cam)
        line(a, xy(cam, around(SAKU, 197.8)), MINT, 5, dash=(16, 14))
        names = []
        for (c, km, col, name, y), q in zip(
            ((TOKYO, 273.3, CORAL, "東京駅", 90), (OSAKA, 381.2, ICE, "大阪駅", 200)),
            (max(0.15, seg(u, 0, 0.3)), seg(u, 0.42, 0.72)),
        ):
            if q > 0:
                loop = xy(cam, around(c, km * q))
                m = np.zeros((1080, 1080), np.uint8)
                cv2.fillPoly(m, [fixed(loop)], 255, cv2.LINE_AA, 4)
                tint(a, m, col, 0.16)
                line(a, loop, col, 9)
                spoke(a, cam, c, km * q, col, u * 0.5 + (0.1 if c == TOKYO else 0.4))
                names.append((*xy(cam, c), name))
                tag(a, 50, y, f"{name} {int(km * q) if q < 1 else int(km)}km", 80, col, anchor="l")
        for x, y, name in names:
            tag(a, x, y + 56, name, 56)
        return a
    if j == 3:
        q = seg(u, 0, 0.4)
        km = max(30, 254.4 * q)
        a = people(cam, NAKATSU, km, VIOLET, 0.0)
        spoke(a, cam, NAKATSU, km, VIOLET, 0.75 + 0.5 * seg(u, 0.45, 1))
        if u > 0.5:
            line(a, xy(cam, around(SAKU, 197.8)), MINT, 8, seg(u, 0.5, 0.85), dash=(18, 14))
            tag(a, 945, 1005, "2020年 198km", 60, MINT, seg(u, 0.55, 0.65), "r")
        tag(a, 60, 90, "1920年", 84, anchor="l")
        tag(a, 60, 215, f"{count(u, 0, 0.4, 254, 1)}km", 150, VIOLET, anchor="l")
        return a
    if j == 4:
        q = seg(u, 0.08, 0.55)
        col = "#%02x%02x%02x" % mix(VIOLET, MINT, q)
        c = tuple(np.array(NAKATSU) + (np.array(SAKU) - NAKATSU) * q)
        km = 254.4 + (197.8 - 254.4) * q
        a = people(cam, c, km, col, q)
        line(a, xy(cam, around(NAKATSU, 254.4)), VIOLET, 5, dash=(14, 16))
        p0, p1 = xy(cam, NAKATSU), xy(cam, SAKU)
        dot(a, *p0, 11, VIOLET)
        tag(a, p0[0], p0[1] + 54, "中津川市", 52, VIOLET)
        line(a, [p0, xy(cam, c)], WHITE, 8)
        dot(a, *xy(cam, c), 14 + 8 * pulse(max(0, u - 0.55), 5), WHITE)
        tag(a, p1[0], p1[1] - 58, "佐久市", 56, MINT, seg(u, 0.5, 0.6))
        tag(a, 60, 90, "1920年 → 2020年", 72, anchor="l")
        tag(a, 60, 210, "254km", 104, VIOLET, anchor="l")
        tag(a, 440, 210, "→ 198km", 104, MINT, seg(u, 0.5, 0.6), "l")
        return a
    a = people(cam, SAKU, 197.8, glow=0.8)
    spots = [(139.7, 35.7), (135.5, 34.7), (140.9, 38.3), (136.6, 36.55), (132.5, 34.4), (137.0, 35.1), (139.0, 37.8), (133.5, 33.6)]
    n = min(8, int(1 + 9 * u / 0.8))
    for i, c in enumerate(spots[:n]):
        x, y = xy(cam, c)
        big = 1 if i == n - 1 else 0
        dot(a, x, y, 40 + 10 * big * pulse(u, 8), WHITE if not big else MINT)
        im = Image.fromarray(a)
        ImageDraw.Draw(im).text((x, y), "？", fill=BG, font=font(60), anchor="mm")
        a = np.array(im)
    tag(a, 60, 110, "あなたの街は？", 88, anchor="l")
    return a


def scene(name, j, u):
    draw = {
        "reach-moon": reach_moon, "bridges": bridges, "nagoya": nagoya, "highway-earth": highway_earth,
        "second-prefecture": second_prefecture, "half-circle": half_circle,
    }[name]  # fmt: skip
    return Image.fromarray(draw(j, u))
