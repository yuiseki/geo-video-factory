"""鉄道と道路の Shorts 10 本の場面。scene(作品, 台詞 0〜5, 台詞の中の進み 0〜1) が 1080x1080 の RGB を返す。

地図の下絵 (陰影、県の形、道の網) は 1 度だけ作って out/railways-*.png に置く。標高は手元のタイルだけを使う。
下絵を作り直すときだけ、環境変数 HF_DATA に、公開データセット (jp-admin、ekidata-jp) の親フォルダを入れる。
"""

from functools import lru_cache
import json
import math
import os
from pathlib import Path
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
from design import BG, CORAL, ICE, MINT, WHITE, ease, font

cv2.setNumThreads(1)
REPO = Path(__file__).resolve().parents[5]
CACHE = REPO / "tmp/.cache"
ROUTE = CACHE / "route-terrain"
ROAD = CACHE / "straightest-road"
OUT = Path(__file__).resolve().parent / "out"
LAND, EDGE, GREY, DIM, HIGH = "#47454c", "#77747d", "#a7a5b0", "#5d5b62", "#e3d5cd"

# ---- 題と概要欄
OSM = "© OpenStreetMap contributors"
C_FLAT = f"{OSM} ／ 県の形：国土数値情報"
C_RELIEF = f"{OSM} ／ 標高：地理院タイルを加工"
C_DIST = "国勢調査・駅データ.jp・国土数値情報から計算"
C_TOWN = "駅データ.jp・国勢調査・国土数値情報から計算"
S_OSM = "© OpenStreetMap contributors https://www.openstreetmap.org/copyright"
S_GSI = "国土地理院 地理院タイル"
S_PREF = "国土数値情報（行政区域）を加工"

META = {
    "hokuriku-detour": dict(
        sub="全国の新幹線 ｜ 8路線",
        head="なぜ遠回りする？",
        credits=[C_FLAT] + [C_RELIEF] * 4 + [C_FLAT],
        description=f"""全国の新幹線8路線で、線路の長さと、駅と駅をまっすぐ結んだ長さを比べました。いちばん遠回りなのは、北陸新幹線（高崎〜敦賀）の1.71倍です。遠回りの理由は、地形からの推測です。

長さは、OpenStreetMap の線から測った値です。「まっすぐ」は、2つの駅を地球の表面で結ぶ最短の線です。北陸新幹線は高崎〜敦賀で測りました。山形新幹線と秋田新幹線は入れていません。

出典・素材
線路の形　{S_OSM}
標高　{S_GSI}（標高タイル）を加工
県の形　{S_PREF}""",
    ),
    "loop-line": dict(
        sub="群馬〜新潟 ｜ 上越線",
        head="なぜ山で1周する？",
        credits=[C_RELIEF, "模式図", f"模式図 ／ {OSM}・地理院タイルから計算"] + [C_RELIEF] * 3,
        description=f"""上越線は、群馬と新潟の県境の山の両側で、線路がぐるりと1周します。坂をゆるくするためです。湯檜曽の輪は、1周およそ2.6kmで、高さが43m変わります。いま輪を回る東京行きの列車は、湯檜曽の輪を下ります。

長さは、OpenStreetMap の線から測った値です。トンネルの中の高さは前後の地上の高さから補間したので、高さと坂の値は目安です。58メートルは、湯檜曽の輪の入口と出口（前後500mを含む）をまっすぐ結んだ場合の計算値です。坂の図と、斜めから見た図は、高さを強調した模式図です。

出典・素材
線路の形　{S_OSM}
標高　{S_GSI}（標高タイル）を加工""",
    ),
    "sekigahara": dict(
        sub="東海道新幹線 ｜ 名古屋〜京都",
        head="なぜ雪の中を通る？",
        credits=[C_RELIEF] * 2
        + [f"模式図 ／ {OSM}・地理院タイルから計算"] * 2
        + ["平年値：気象庁（関ケ原は1997〜2020年）", C_FLAT],
        description=f"""東海道新幹線は、名古屋と京都の間で、雪の多い関ケ原を通ります。まっすぐ結ぶ線の上には鈴鹿山脈があり、関ケ原は山なみの低い切れ目です。

「まっすぐの線」は、名古屋駅と京都駅を結んだ計算上の線で、国鉄が検討した案ではありません。807メートルは、その線の上の地表の最高点です。関ケ原の約180メートルは、新幹線の線路の、地上での最高点です。関ケ原が選ばれた理由は地形だけではなく、工期なども関わりました。断面の図は、高さを強調した模式図です。

雪は、1年の降雪の深さの合計の平年値（気象庁）です。名古屋は1991〜2020年、関ケ原は1997〜2020年の値で、期間が違います。

出典・素材
線路の形　{S_OSM}
標高　{S_GSI}（標高タイル）を加工
雪　気象庁の平年値
県の形　{S_PREF}""",
    ),
    "route12": dict(
        sub="全国の道をデータで測る",
        head="なぜ北海道に？",
        credits=[C_RELIEF] * 3
        + ["空中写真：国土地理院 地理院タイル"]
        + [C_FLAT] * 2,
        description=f"""日本でいちばんまっすぐな道は、北海道の国道12号でした。全国の道路の線を、同じ物差しで測りました。北海道に多い理由は、平野の広さからの推測です。

長さは、OpenStreetMap の線から測った値です。「まっすぐ」は、2点を結ぶ最短の線の両側20mの帯に、道が収まることとしました。国道12号の直線の公表値は29.2kmです。30.7kmの道（上士幌町〜士幌町〜音更町）は、この帯には収まりますが、橋のたもとで約50mずれているので、1本の直線とは数えませんでした。10km以上の直線197本は、計算で拾えた候補の数です。

出典・素材
道路の形　{S_OSM}
空中写真・標高　{S_GSI}（写真に線と文字を加えました）
県の形　{S_PREF}""",
    ),
    "ogasawara": dict(
        sub="全国の駅からの距離",
        head="駅まで何キロ？",
        credits=[C_DIST] * 4 + ["国勢調査・駅データ.jpから計算 ／ 模式図", "模式図"],
        description=f"""日本でいちばん駅から遠い町を、地図のデータで調べました。答えは、東京都の小笠原村です。いちばん近い駅は、静岡県の伊豆急下田駅で、父島まで約898km、母島まで約945kmあります。

距離は、道のりではなく直線距離です。令和2年国勢調査の1kmメッシュの人口と、営業中の駅（2026年7月31日時点、路面電車とモノレールを含む）から計算しました。駅から1km未満に住む人は49.7%です。小笠原村には、ほかに南鳥島と硫黄島があり、もっと遠いのですが、住民のいる父島と母島で測りました。

出典・素材
人口　令和2年国勢調査 1kmメッシュ（総務省統計局、e-Stat）を加工
駅　駅データ.jp
県の形　{S_PREF}
沖縄本島の海岸線　{S_GSI}（標高タイル）を加工""",
    ),
    "total-594": dict(
        sub="全国の新幹線 ｜ 8路線の遠回り",
        head="もしもまっすぐなら？",
        credits=[C_FLAT, f"{OSM} から計算", C_FLAT] + [f"{OSM} から計算"] * 2 + [C_FLAT],
        description=f"""全国の新幹線8路線の遠回りを合計しました。線路の長さの合計は2,956km、それぞれの路線の両端をまっすぐ結んだ長さの合計より594km長く、東京〜新大阪の直線402kmを上回ります。

長さは、OpenStreetMap の線から測った値です。「まっすぐ」は、路線の両端の駅を地球の表面で結ぶ最短の線です。北陸新幹線は高崎〜敦賀、上越新幹線は大宮〜新潟で測りました。山形新幹線と秋田新幹線は入れていません。

出典・素材
線路の形　{S_OSM}
県の形　{S_PREF}""",
    ),
    "tokyo-no-station": dict(
        sub="全国1,741市区町村 ｜ 駅の地図",
        head="駅が0は、いくつ？",
        credits=[C_TOWN] * 5 + ["人口：令和2年国勢調査"],
        description=f"""駅が1つもない市町村は、全国に489あります。東京都で、駅が1つもない市は武蔵村山市（人口70,829人）です。首都圏では、神奈川県の綾瀬市（83,913人）と茨城県の神栖市（95,454人）にも駅がありません。

武蔵村山市には、1915年に免許が出た村山軽便鉄道などの計画がありましたが、開業しませんでした。いまは、多摩モノレールを市内へ延ばす計画があります。

市町村の境界の中に、営業中の駅（2026年7月31日時点）が1つもない所を数えました。駅には、路面電車、モノレール、ケーブルカーの駅も含みます。全国1,741市区町村のうち、489です。東京23区は1区ずつ、政令指定都市は市ごとに1つと数えました。北方領土の村は、数に入れていません。

出典・素材
駅　駅データ.jp
人口　令和2年国勢調査（総務省統計局）
市町村の形　{S_PREF}
沖縄本島の海岸線　{S_GSI}（標高タイル）を加工""",
    ),
    "new-line": dict(
        sub="群馬〜新潟 ｜ 上越線",
        head="なぜ1周しない？",
        credits=[C_RELIEF] * 2 + ["長さ：土木学会の資料", "模式図 ／ トンネルの高さ：土木学会の資料", C_RELIEF, "長さ：土木学会の資料"],
        description=f"""上越線で新潟へ向かう列車は、1967年に開通した別の線を通ります。新清水トンネルは13.5km、1931年に開通した清水トンネルは9.7kmです。

新しい線は、低い所から山に入ります。トンネルの中のいちばん高い所は、清水トンネルが約665m、新清水トンネルが約600mです。このため、新潟へ向かう列車は、輪を描いて登りません。線路の断面の図は、高さを強調し、形を簡略化した模式図です。

出典・素材
線路の形　{S_OSM}
標高　{S_GSI}（標高タイル）を加工
トンネルの長さと高さ　土木学会、土木学会関東支部の資料""",
    ),
    "straightest": dict(
        sub="全国の新幹線 ｜ 8路線",
        head="なぜまっすぐ？",
        credits=[C_FLAT] + [C_RELIEF] * 2 + [f"{OSM} から計算"] + [C_RELIEF] * 2,
        description=f"""全国の新幹線で、線路がいちばんまっすぐな長い区間を調べました。直線で150km以上離れた駅の組で比べた結果は、東北新幹線の大宮〜郡山です。線路は182.9km、まっすぐ結ぶと179.4kmで、1.019倍です。

直線で150km以上離れた、同じ路線の駅の組で比べました。この条件を短くすると、別の区間が1位になります。まっすぐな理由は、地形からの推測です。長さは、OpenStreetMap の線から測った値です。「まっすぐ」は、2つの駅を地球の表面で結ぶ最短の線です。山形新幹線と秋田新幹線は入れていません。

出典・素材
線路の形　{S_OSM}
標高　{S_GSI}（標高タイル）を加工
県の形　{S_PREF}""",
    ),
    "okinawa-city": dict(
        sub="人口14万人 ｜ 駅は0",
        head="なぜ駅がない？",
        credits=["人口：令和2年国勢調査 ／ 駅：駅データ.jp"] + ["駅データ.jp・国土数値情報・地理院タイルを加工"] * 3 + ["人口：令和2年国勢調査", "模式図"],
        description=f"""駅が1つもない市町村で、人口がいちばん多いのは沖縄県の沖縄市（142,752人）です。沖縄の県営鉄道は1945年の沖縄戦でなくなり、その後も復旧されませんでした。沖縄市に駅がない理由としては、推測です。2位は沖縄県のうるま市（125,303人）、3位は鹿児島県の鹿屋市（101,096人）です。

いちばん近い駅は、ゆいレールのてだこ浦西駅です。市の中心部からの11〜14kmは、道のりではなく直線距離で、人口の多い1kmメッシュの中心から測りました。駅は営業中の駅（2026年7月31日時点）で、路面電車、モノレール、ケーブルカーの駅も含みます。

出典・素材
駅　駅データ.jp
人口　令和2年国勢調査、1kmメッシュ（総務省統計局、e-Stat）を加工
市町村の形　{S_PREF}
標高と海岸線　{S_GSI}（標高タイル）を加工""",
    ),
}


# ---- 部品: 色、時間、線
def rgb(c):
    return tuple(bytes.fromhex(c[1:])) if isinstance(c, str) else c


def seg(u, a, b):
    return ease((u - a) / (b - a))


def mix(a, b, q):
    return tuple(round(x + (y - x) * q) for x, y in zip(rgb(a), rgb(b)))


def blank():
    return np.full((1080, 1080, 3), rgb(BG), np.uint8)


def poly(a, pts, color, alpha=1.0):
    p = np.round(np.asarray(pts, float) * 16).astype(np.int32)
    c = rgb(color)
    if alpha <= 0:
        return
    if alpha < 1:
        b = a.copy()
        cv2.fillPoly(b, [p], c, cv2.LINE_AA, 4)
        cv2.addWeighted(b, alpha, a, 1 - alpha, 0, a)
    else:
        cv2.fillPoly(a, [p], c, cv2.LINE_AA, 4)


def dot(a, x, y, r, color, halo=5):
    p = (round(x * 16), round(y * 16))
    if halo:
        cv2.circle(a, p, round((r + halo) * 16), rgb(BG), -1, cv2.LINE_AA, 4)
    cv2.circle(a, p, round(r * 16), rgb(color), -1, cv2.LINE_AA, 4)


def ring(a, x, y, r, color, w=6):
    if r > 1:
        cv2.circle(a, (round(x * 16), round(y * 16)), round(r * 16), rgb(color), w, cv2.LINE_AA, 4)


def cut(pts, f0, f1):
    """線の点の列を、長さの割合 f0 から f1 までに切る。"""
    pts = np.asarray(pts, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    s0, s1 = np.clip([f0, f1], 0, 1) * s[-1]
    ends = np.stack([np.interp([s0, s1], s, pts[:, i]) for i in (0, 1)], 1)
    return np.vstack([ends[:1], pts[(s > s0) & (s < s1)], ends[1:]])


def line(a, pts, color, w=11, f=1.0, dash=None, halo=True):
    if f <= 0:
        return None
    pts = cut(pts, 0, f)
    total = np.hypot(*np.diff(pts, axis=0).T).sum()
    if total < 1:
        return pts[-1]
    parts = [pts]
    if dash:
        on, off = dash
        parts = [cut(pts, s / total, (s + on) / total) for s in np.arange(0, total, on + off)]
    c = rgb(color)
    ints = [np.round(p * 16).astype(np.int32) for p in parts]
    if halo:
        cv2.polylines(a, ints, False, rgb(BG), w + 8, cv2.LINE_AA, 4)
    cv2.polylines(a, ints, False, c, w, cv2.LINE_AA, 4)
    return pts[-1]


def box(a, x0, y0, x1, y1, color, alpha=1.0):
    if x1 - x0 > 0.5 and y1 - y0 > 0.5:
        poly(a, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], color, alpha)


# ---- 部品: 文字
@lru_cache(600)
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


def ask(a, x, y, size, color, q, u):
    """大きな「？」。現れたあと、ゆっくり脈を打つ。"""
    if q > 0:
        tag(a, x, y + 7 * math.sin(u * 18), "？", size, color, q)


# ---- 部品: 地図。世界の座標は (経度, メルカトルの緯度)
def merc(lat):
    return np.degrees(np.arcsinh(np.tan(np.radians(lat))))


def unmerc(m):
    return np.degrees(np.arctan(np.sinh(np.radians(m))))


SPEC = {  # 西, 南, 東, 北, 横の画素, 標高のズーム (数でなければ、県や市町村の形), 明るさの上限の標高
    "japan": (128, 29.4, 147.2, 46.4, 2400, None, 0),
    "pacific": (126, 22.5, 152, 46.4, 2600, None, 0),
    "hokuriku": (134.8, 33.9, 140.4, 38.4, 1700, 10, 2800),
    "tokai": (134.4, 32.9, 141, 37.95, 1700, 10, 2800),
    "nagano": (136.7, 35.9, 138.8, 37.7, 1700, 11, 2800),
    "nagoya": (135.4, 34.3, 137.4, 36.1, 1700, 11, 1300),
    "minakami": (138.77, 36.71, 139.07, 36.97, 1800, 13, 2000),
    "loop": (138.955, 36.785, 139.02, 36.845, 1700, 14, 1500),
    "hokkaido": (138.6, 40.9, 146.6, 46, 1700, 8, 2000),
    "bibai": (141.55, 43.15, 142.4, 43.7, 2000, 12, 1200),
    "tohoku": (138.4, 34.9, 141.7, 38.45, 2000, 10, 1900),
    "kanto": (138.6, 34.7, 141.3, 36.6, 2700, "市町村", 0),
    "okinawa": (127.5, 26.0, 128.4, 26.95, 1900, 12, 900),
    "none-japan": (128, 29.4, 147.2, 46.4, 2400, "駅なし", 0),
    "none-pacific": (126, 22.5, 152, 46.4, 2600, "駅なし", 0),
    "tokachi": (142.9, 42.84, 143.8, 43.43, 2000, 12, 1200),
}


# 標高を緑と茶で塗る下絵 (2026/12/22/shorts/terrain.py と同じ配色)。ここに無い地形は灰色のまま。
TINTED = {"minakami": 0.62, "loop": 0.62, "hokkaido": 1, "bibai": 1, "tokachi": 1, "okinawa": 1}  # 値は明るさ
HYPSO = np.array([[41, 102, 94], [80, 137, 104], [156, 166, 119], [157, 134, 115], [243, 244, 244.0]])
METRES = [0, 260, 850, 1600, 3300]


def base_file(name):
    return OUT / f"railways-{name}{'-tinted' if name in TINTED else ''}.png"


def dem(z):
    sys.path.insert(0, str(REPO / "projects/2026/12/23/shinkansen-detours/trial"))
    import terrain

    def offline(url):
        raise OSError("手元に無いタイルは海として扱う")

    terrain._fetch = offline
    return terrain.Dem(z)


def relief(west, south, east, north, w, z, high, tinted=0):
    k = w / (east - west)
    h = round((merc(north) - merc(south)) * k)
    grid, lons, lats = dem(z).grid(west - 0.01, south - 0.01, east + 0.01, north + 0.01)
    grid = np.nan_to_num(np.maximum(grid, 0)).astype(np.float32)
    ys = merc(lats)
    lon = west + (np.arange(w) + 0.5) / k
    m = merc(north) - (np.arange(h) + 0.5) / k
    xi = (lon - lons[0]) / (lons[1] - lons[0])
    yi = (ys[0] - m) / (ys[0] - ys[1])
    xx, yy = np.meshgrid(xi.astype(np.float32), yi.astype(np.float32))
    step = (lons[1] - lons[0]) * k  # 標高の 1 画素が下絵の何画素か
    if step < 1:
        grid = cv2.GaussianBlur(grid, (0, 0), 0.5 / step)
    g = cv2.remap(grid, xx, yy, cv2.INTER_LINEAR)
    sea = g <= 0
    if step > 1:
        g = cv2.GaussianBlur(g, (0, 0), 0.8 * step)
    metres = 111320 * math.cos(math.radians((south + north) / 2)) / k
    dy, dx = np.gradient(g, metres)
    shade = np.clip(0.5 + (dx - dy) * 0.9 * max(1, metres / 60), 0, 1)[..., None]
    t = np.clip(g / high, 0, 1)[..., None]
    c = (np.array([62, 60, 66.0]) + np.array([78, 74, 64.0]) * t) * (0.45 + 0.85 * shade)
    if tinted:
        c = np.stack([np.interp(g, METRES, q) for q in HYPSO.T], -1) * (0.36 + 0.84 * shade) * tinted
    c[sea] = rgb(BG)
    return np.clip(c, 0, 255).astype(np.uint8), g


def flat(west, south, east, north, w):
    import pyarrow.parquet as pq
    import shapely

    k = w / (east - west)
    a = np.full((round((merc(north) - merc(south)) * k), w, 3), rgb(BG), np.uint8)
    rows = pq.read_table(Path(os.environ["HF_DATA"]) / "jp-admin-2026-09/data/prefectures.parquet", columns=["geometry"])
    for wkb in rows["geometry"].to_pylist():
        geom = shapely.simplify(shapely.from_wkb(wkb), 0.004)
        for p in getattr(geom, "geoms", [geom]):
            if not p.is_empty:
                c = np.asarray(p.exterior.coords)[:, :2]
                q = np.stack([(c[:, 0] - west) * k, (merc(north) - merc(c[:, 1])) * k], 1)
                poly(a, q, LAND)
                cv2.polylines(a, [np.round(q * 16).astype(np.int32)], True, rgb(EDGE), 1, cv2.LINE_AA, 4)
    return a


@lru_cache(1)
def admin():
    """市町村の表 (形 g、1 つにまとめた市町村の中の駅の数 n)。下絵を作るときだけ読む。"""
    import pyarrow.parquet as pq
    import shapely

    f = Path(os.environ["HF_DATA"]) / "jp-admin-2026-09/data/municipalities.parquet"
    t = pq.read_table(f, columns=["pref", "city", "population", "geometry"]).to_pandas()
    t["g"] = shapely.from_wkb(t.geometry.to_list())
    st = stations()
    i, _ = shapely.STRtree(shapely.points(st)).query(t.g.to_numpy(), predicate="contains")
    t["n"] = np.bincount(i, minlength=len(t))
    t["n"] = t.groupby(["pref", "city"]).n.transform("sum")
    one = t.groupby(["pref", "city"]).n.first()
    # 元の表には北方領土の村が入る。うち 5 村は形が無く、画の数 (1741 と 489) には入れない。
    assert (len(one), (one == 0).sum()) == (1746, 494)
    return t


def rings(geom, tol):
    """形の外側の輪 (経度, 緯度)。"""
    import shapely

    geom = shapely.simplify(geom, tol)
    return [np.asarray(p.exterior.coords)[:, :2] for p in getattr(geom, "geoms", [geom]) if not p.is_empty]


def towns(west, south, east, north, w, kind):
    """市町村の形。kind が「駅なし」なら、駅の無い市町村だけを白く塗った型。"""
    k = w / (east - west)
    a = np.full((round((merc(north) - merc(south)) * k), w, 3), rgb(BG), np.uint8)
    for g, n in zip(admin().g, admin().n):
        if g is None:
            continue
        x0, y0, x1, y1 = g.bounds
        if (kind == "駅なし" and n) or x1 < west or x0 > east or y1 < south or y0 > north:
            continue
        for c in rings(g, 0.3 / k):
            q = np.stack([(c[:, 0] - west) * k, (merc(north) - merc(c[:, 1])) * k], 1)
            poly(a, q, WHITE if kind == "駅なし" else LAND)
            if kind != "駅なし":
                cv2.polylines(a, [np.round(q * 16).astype(np.int32)], True, rgb(EDGE), 2, cv2.LINE_AA, 4)
    return a


@lru_cache(1)
def cities():
    """話に出る市と、東京都 (島を除く) の形。"""
    f = OUT / "railways-cities.json"
    if not f.exists():
        import shapely

        t, d = admin(), {}
        for c in ("武蔵村山市", "綾瀬市", "神栖市", "沖縄市", "うるま市", "鹿屋市"):
            pref = {"綾瀬市": "神奈川県"}.get(c)
            m = t[(t.city == c) & ((t.pref == pref) | (pref is None))]
            d[c] = [p.tolist() for p in rings(shapely.union_all(m.g.to_numpy()), 0.0002)]
        m = t[(t.pref == "東京都") & (shapely.get_y(shapely.centroid(t.g.to_numpy())) > 35.4)]
        d["東京都"] = [p.tolist() for p in rings(shapely.union_all(m.g.to_numpy()), 0.0003) if len(p) > 30]
        f.write_text(json.dumps(d, ensure_ascii=False))
    return {k: [np.array(p) for p in v] for k, v in json.loads(f.read_text()).items()}


def city(a, cam, name, color, fill=0.75, edge=6):
    for p in cities()[name]:
        q = xy(cam, p)
        poly(a, q, color, fill)
        if fill > 0.05:
            cv2.polylines(a, [np.round(q * 16).astype(np.int32)], True, rgb(color), edge, cv2.LINE_AA, 4)


def lonlat(x, y):
    return np.degrees(np.asarray(x) / 6378137), np.degrees(np.asarray(y) / 6378137)  # 緯度はメルカトルのまま


@lru_cache(1)
def road_table():
    import pyarrow.compute as pc
    import pyarrow.parquet as pq

    cols = ["ref", "name", "nat_name", "highway", "x1", "y1", "x2", "y2"]
    want = (pc.field("kind") == "road") & (pc.field("y1") > 5.05e6) & (pc.field("x1") > 1.54e7)
    return pq.read_table(ROAD / "segments.parquet", columns=cols, filters=want).to_pandas()


def with_roads(a, west, north, k):
    r = road_table()
    (x1, y1), (x2, y2) = lonlat(r.x1, r.y1), lonlat(r.x2, r.y2)
    p = np.stack([x1 - west, merc(north) - y1, x2 - west, merc(north) - y2], 1) * k
    p = p[(p.min(1) > 0) & (p[:, [0, 2]].max(1) < a.shape[1]) & (p[:, [1, 3]].max(1) < a.shape[0])]
    b = a.copy()
    cv2.polylines(b, list(np.round(p * 16).astype(np.int32).reshape(-1, 2, 2)), False, rgb(GREY), 1, cv2.LINE_AA, 4)
    return cv2.addWeighted(b, 0.55, a, 0.45, 0)


@lru_cache(20)
def layer(name):
    """下絵と、その半分ずつの縮小。無ければ作って out/ に置く。"""
    west, south, east, north, w, z, high = SPEC[name]
    f = base_file(name)
    if not f.exists():
        if z is None:
            a = flat(west, south, east, north, w)
        elif isinstance(z, str):
            a = towns(west, south, east, north, w, z)
        else:
            a, g = relief(west, south, east, north, w, z, high, TINTED.get(name, 0))
            if name in ("bibai", "tokachi"):
                a = with_roads(a, west, north, w / (east - west))
            if name == "nagano":  # 標高 2,000 m 以上の所
                Image.fromarray(((g >= 2000) * 255).astype(np.uint8)).save(OUT / "railways-nagano-high.png")
            if name == "okinawa":  # 陸の所。市町村の形は海の上まで含むので、これで切り抜く
                Image.fromarray(((a != rgb(BG)).any(2) * 255).astype(np.uint8)).save(OUT / "railways-okinawa-land.png")
        tmp = f.with_suffix(".tmp.png")
        Image.fromarray(a).save(tmp)
        tmp.replace(f)
    a = np.array(Image.open(f).convert("RGB"))
    return [a] + [cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) for s in (0.5, 0.25)]


def fit(west, south, east, north, area=(80, 140, 930, 1000)):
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


def shot(name, cam, squash=1.0):
    west, _, east, north, w, *_ = SPEC[name]
    k, levels = w / (east - west), layer(name)
    r = k / cam[2]
    n = 0 if r < 1.5 else 1 if r < 3 else 2
    r /= 2**n
    x = (cam[0] - west) * k / 2**n - cam[3] * r
    y = (merc(north) - cam[1]) * k / 2**n - cam[4] * r / squash
    m = np.float32([[r, 0, x], [0, r / squash, y]])
    return cv2.warpAffine(
        levels[n], m, (1080, 1080), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderValue=rgb(BG)
    )


@lru_cache(4)
def stencil_image(name, part):
    layer(name)
    return cv2.GaussianBlur(np.array(Image.open(OUT / f"railways-{name}-{part}.png").convert("L")), (0, 0), 1.2)


def stencil(name, part, cam):
    """下絵と一緒に作った型 (0〜255) を、カメラに合わせて切り出す。"""
    west, _, east, north, w, *_ = SPEC[name]
    k = w / (east - west)
    r = k / cam[2]
    m = np.float32([[r, 0, (cam[0] - west) * k - cam[3] * r], [0, r, (merc(north) - cam[1]) * k - cam[4] * r]])
    return cv2.warpAffine(stencil_image(name, part), m, (1080, 1080), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)


def on_land(a, cam, name, color, fill):
    """沖縄の市を、陸の所だけ塗る。"""
    b = a.copy()
    city(b, cam, name, color, fill, 5)
    m = stencil("okinawa", "land", cam)[..., None] / 255
    a[:] = np.round(a * (1 - m) + b * m)


def xy(cam, pts):
    p = np.asarray(pts, float)
    return np.stack([cam[3] + (p[..., 0] - cam[0]) * cam[2], cam[4] - (merc(p[..., 1]) - cam[1]) * cam[2]], -1)


# ---- 新幹線
@lru_cache(1)
def tracks():
    d = json.loads((ROUTE / "shinkansen_tracks.json").read_text())
    return {
        n: dict(track=np.array(t["track"]), st={s: np.array(v) for s, v in t["stations"].items()}) for n, t in d.items()
    }


@lru_cache(1)
def pairs():
    d = json.loads((ROUTE / "shinkansen_detours.json").read_text())["pairs"]
    return {(p["from"], p["to"]): p for p in d}


ENDS = {
    "北海道": ("新青森", "新函館北斗"), "東北": ("東京", "新青森"), "上越": ("大宮", "新潟"), "北陸": ("高崎", "敦賀"),
    "東海道": ("東京", "新大阪"), "山陽": ("新大阪", "博多"), "九州": ("博多", "鹿児島中央"), "西九州": ("武雄温泉", "長崎"),
}  # fmt: skip


def between(name, a, b):
    """a 駅から b 駅までの線路 (経度, 緯度)。両端は駅の点につなぐ。"""
    t = tracks()[name]
    p, q, tr = t["st"][a], t["st"][b], t["track"]
    lo, hi = sorted((p[2], q[2]))
    m = tr[(tr[:, 2] > lo) & (tr[:, 2] < hi)][:, :2]
    m = m if p[2] < q[2] else m[::-1]
    return np.vstack([p[:2], m, q[:2]])


def ends(name):
    a, b = ENDS[name]
    return np.array([tracks()[name]["st"][a][:2], tracks()[name]["st"][b][:2]])


JAPAN = fit(129.2, 31.0, 145.7, 45.6, (60, 90, 940, 1010))
DASH = (24, 18)


def stars(a, cam, t, color=WHITE, lines=ENDS):
    """線路の上を走る光。"""
    for n in lines:
        p = xy(cam, between(n, *ENDS[n]))
        f = t % 1
        dot(a, *cut(p, 0, f)[-1], 9, color, 4)


def bars(a, u, km0, km1, color, y=868, words=("まっすぐ", "線路"), c0=WHITE, form=".0f"):
    """まっすぐと線路の長さを、同じ物差しの棒で比べる。"""
    x0, k = 70, 620 / km1
    q = seg(u, 0.08, 0.5)
    for i, (km, c, word) in enumerate(((km0, c0, words[0]), (km1, color, words[1]))):
        yy = y + 88 * i
        box(a, x0, yy - 34, x0 + max(km * k * q, 216), yy + 34, c)
        s = font(44)
        im = Image.fromarray(a[yy - 34 : yy + 34, x0 : x0 + 220])
        ImageDraw.Draw(im).text((14, 34), word, fill=BG, font=s, anchor="lm")
        a[yy - 34 : yy + 34, x0 : x0 + 220] = np.array(im)
        tag(a, x0 + max(km * k * q, 216) + 8, yy, f"{km * q:{form}} km", 56, c, 1, "l")
    return x0 + km0 * k, x0 + km1 * k


def compare(name, a_st, b_st, base, cam, color, u, la, lb):
    """2 つの駅の間の、線路とまっすぐの線。後半に差を示す。"""
    cam = drift(cam, u, 0.03)
    a = shot(base, cam)
    p, e = xy(cam, between(name, a_st, b_st)), xy(cam, [tracks()[name]["st"][s][:2] for s in (a_st, b_st)])
    q = seg(u, 0.02, 0.5)
    fill = seg(u, 0.55, 0.75)
    if fill > 0:
        poly(a, np.vstack([p, e[::-1]]), MINT, 0.22 * fill)
    line(a, e, WHITE, 8, max(q, 0.02), DASH)
    head = line(a, p, color, 12, max(q, 0.02))
    for (x, y), s, (dx, dy) in zip(e, (a_st, b_st), (la, lb)):
        dot(a, x, y, 13, WHITE)
        tag(a, x + dx, y + dy, s, 52)
    if q < 1:
        dot(a, *head, 12, WHITE)
    else:
        dot(a, *cut(p, 0, seg(u, 0.55, 1))[-1], 12, WHITE)
    d = pairs()[a_st, b_st]
    s, t = round(d["straight_km"]), round(d["track_km"])
    x0, x1 = bars(a, u, s, t, color)
    if fill > 0:
        y = 868 + 88
        box(a, x0, y - 34, x0 + (x1 - x0) * fill, y + 34, MINT)
        tag(a, 940, 772, f"＋{t - s} km", 84, MINT, fill, "r")
    return a


def hokuriku(j, u):
    if j == 0:
        cam = drift(JAPAN, u, 0.04)
        a = shot("japan", cam)
        for i, n in enumerate(ENDS):
            line(a, xy(cam, ends(n)), WHITE, 5, seg(u, 0.35 + 0.05 * i, 0.6 + 0.05 * i), (14, 11), False)
            line(a, xy(cam, between(n, *ENDS[n])), CORAL if n == "北陸" else mix(ICE, BG, 0.5), 15 if n == "北陸" else 9)
        stars(a, cam, u * 1.6 + 0.1, lines=["北陸"])
        tag(a, 70, 170, "北陸新幹線", 84, CORAL, 1, "l")
        tag(a, 70, 260, "点線はまっすぐ", 50, WHITE, seg(u, 0.4, 0.55), "l")
        ask(a, 300, 500, 250, WHITE, 1, u)
        return a
    if j == 1:
        goal = fit(135.95, 35.55, 139.15, 37.25, (90, 190, 920, 700))
        cam = drift(move(drift(JAPAN, 1, 0.04), goal, seg(u, 0.0, 0.28)), max(0, u - 0.28), 0.04)
        q = seg(u, 0.12, 0.3)
        a = shot("japan", cam)
        if q > 0:
            a = cv2.addWeighted(shot("hokuriku", cam), q, a, 1 - q, 0)
        for n in ENDS:
            if n != "北陸" and q < 1:
                line(a, xy(cam, between(n, *ENDS[n])), mix(ICE, LAND, q), 11, halo=False)
        p, e = xy(cam, between("北陸", "高崎", "敦賀")), xy(cam, ends("北陸"))
        fill = seg(u, 0.6, 0.8)
        poly(a, np.vstack([p, e[::-1]]), CORAL, 0.2 * fill)
        line(a, e, WHITE, 8, seg(u, 0.25, 0.45), DASH)
        line(a, p, CORAL, 14)
        dot(a, *cut(p, 0, (u * 1.1) % 1)[-1], 12, WHITE)
        for (x, y), s, dx in zip(e, ("高崎", "敦賀"), (-10, 40)):
            if q > 0:
                dot(a, x, y, 13, WHITE)
                tag(a, x + dx, y + 58, s, 52, WHITE, q)
        tag(a, 500, 105, "北陸新幹線", 104, CORAL, seg(u, 0.0, 0.1))
        d = pairs()["高崎", "敦賀"]
        r = seg(u, 0.25, 0.5)
        if r > 0:
            tag(a, 940, 740, f"{1 + (d['ratio'] - 1) * r:.2f}倍", 120, CORAL, min(1, r * 4), "r")
        if u > 0.25:
            bars(a, (u - 0.25) * 1.68 + 0.08, round(d["straight_km"]), round(d["track_km"]), CORAL)
        return a
    if j == 2:
        cam = fit(135.4, 34.3, 139.9, 36.0, (110, 190, 900, 640))
        return compare("東海道", "東京", "新大阪", "tokai", cam, ICE, u, (-20, -62), (40, 62))
    cam = fit(137.15, 36.5, 138.45, 37.2, (110, 90, 900, 690))
    if j == 3:
        return compare("北陸", "長野", "富山", "nagano", cam, CORAL, u, (0, 62), (40, 62))
    if j == 4:
        near = fit(137.1, 36.35, 138.45, 37.25, (90, 90, 920, 960))
        cam = drift(move(drift(cam, 1, 0.03), near, seg(u, 0, 0.2)), u, 0.02)
        a = shot("nagano", cam)
        high = stencil("nagano", "high", cam)
        al = (high / 255 * 0.75 * seg(u, 0.08, 0.25))[..., None]
        a = np.round(a * (1 - al) + np.array(rgb(HIGH)) * al).astype(np.uint8)
        p, e = xy(cam, between("北陸", "長野", "富山")), xy(cam, [tracks()["北陸"]["st"][s][:2] for s in ("長野", "富山")])
        line(a, e, WHITE, 8, 1, DASH)
        go = seg(u, 0.4, 0.97)
        line(a, p, mix(CORAL, BG, 0.45), 12)
        line(a, p, CORAL, 14, go, halo=False)
        for (x, y), s, dx in zip(e, ("長野", "富山"), (0, 40)):
            dot(a, x, y, 13, WHITE)
            tag(a, x + dx, y + 62, s, 52)
        wall = cut(e, 0, 0.40 * seg(u, 0.05, 0.3))[-1]
        x, y = cut(e, 0, 0.40)[-1]
        if u < 0.42:
            dot(a, *wall, 17, WHITE)
        else:
            dot(a, *cut(p, 0, go)[-1], 17, WHITE)
        hit = seg(u, 0.28, 0.34)
        if hit > 0:
            for s in (-1, 1):
                line(a, [(x - 34 * hit, y - 34 * s * hit), (x + 34 * hit, y + 34 * s * hit)], WHITE, 14)
        tag(a, x - 60, y + 190, "北アルプス", 84, HIGH, seg(u, 0.1, 0.2))
        tag(a, x - 60, y + 275, "標高2,000m以上", 48, HIGH, seg(u, 0.16, 0.26))
        sx, sy = xy(cam, (137.62, 37.12))
        tag(a, sx, sy, "日本海", 72, WHITE, seg(u, 0.5, 0.6))
        return a
    cam = drift(JAPAN, u, 0.03)
    a = shot("japan", cam)
    where = {
        "北海道": (0.6, 235, -30), "東北": (0.5, 150, 10), "上越": (0.75, -190, -110), "北陸": (0.6, -230, -60),
        "東海道": (0.35, 130, 90), "山陽": (0.45, 40, 105), "九州": (0.6, 175, 72), "西九州": (0.5, -10, -130),
    }  # fmt: skip
    for n in ENDS:
        line(a, xy(cam, between(n, *ENDS[n])), ICE, 11)
    stars(a, cam, u * 1.5)
    for i, (n, (f, dx, dy)) in enumerate(where.items()):
        q = seg(u, 0.04 + 0.065 * i, 0.12 + 0.065 * i)
        if q > 0:
            x, y = cut(xy(cam, between(n, *ENDS[n])), 0, f)[-1]
            tx, ty = max(122, x + dx), y + dy
            stop = 1 - min(1, 100 / max(abs(tx - x), 1), 34 / max(abs(ty - y), 1))
            line(a, [(x, y), (tx, ty)], WHITE, 4, q * stop, halo=False)
            dot(a, x, y, 9, WHITE)
            tag(a, tx, ty, "＋？km", 46, WHITE, q)
    tag(a, 310, 170, "ぜんぶ足すと", 56, WHITE, seg(u, 0.55, 0.65))
    q = seg(u, 0.62, 0.75)
    if q > 0:
        tag(a, 310, 290 + 7 * math.sin(u * 18), "＋？km", 130, MINT, q)
    return a


# ---- 上越線の輪
@lru_cache(2)
def joetsu(new=False):
    """[起点からの km, 高さ, トンネルか, 経度, 緯度] を 20 m ごとに。水上から越後中里へ。"""
    from scipy.interpolate import CubicSpline

    d = json.loads((ROUTE / "joetsu_loops.json").read_text())
    rows = np.array(d["新しい線 (1967 年)" if new else "古い線 (1931 年、ループあり)"]["profile"], float)
    km = np.arange(0, rows[-1, 0], 0.02)
    f = CubicSpline(rows[:, 0], rows[:, 3:5])(km)
    z, t = np.interp(km, rows[:, 0], rows[:, 1]), np.interp(km, rows[:, 0], rows[:, 2]) > 0.5
    return np.column_stack([km, z, t, f])


LOW, HIGH_KM = 3.97, 6.59  # 湯檜曽の輪が自分と交わる所 (下の線路と上の線路) の、水上からの km


def rail(a, p, tunnel, color, w):
    """地上は実線、トンネルは破線。"""
    if len(p) < 2:
        return
    edges = [0, *(np.flatnonzero(np.diff(tunnel)) + 1), len(p) - 1]
    for i0, i1 in zip(edges, edges[1:]):
        if i1 > i0:
            line(a, p[i0 : i1 + 1], color, w, 1, (20, 15) if tunnel[i0] else None)


def train(a, x, y, deg, s=1.0, body=ICE):
    """横から見た電車。(x, y) は車輪の下の中央。"""
    c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    at = lambda px, py: (x + s * (px * c + py * n), y + s * (-px * n + py * c))  # noqa: E731
    for car in (-1, 1):
        o = car * 92
        poly(a, [at(o - 86, -22), at(o + 86, -22), at(o + 86, -96), at(o + 72, -110), at(o - 72, -110), at(o - 86, -96)], body)
        for k in (-54, -18, 18, 54):
            poly(a, [at(o + k - 13, -92), at(o + k + 13, -92), at(o + k + 13, -62), at(o + k - 13, -62)], BG)
        for k in (-50, 50):
            dot(a, *at(o + k, -13), 13 * s, WHITE, 0)


def loop_line(j, u):
    r = joetsu()
    if j == 0:
        near = r[(r[:, 0] > 1.8) & (r[:, 0] < 9.2)]
        cam = drift(fit(138.9815, 36.7965, 139.0005, 36.8275, (110, 80, 900, 1000)), u, 0.06)
        a = shot("loop", cam)
        p = xy(cam, near[:, 3:5])
        rail(a, p, near[:, 2], mix(ICE, BG, 0.62), 12)
        head = LOW - 0.1 + (HIGH_KM - LOW + 1.4) * seg(u, 0.0, 0.8)
        m = near[:, 0] <= head
        rail(a, p[m], near[m, 2], ICE, 15)
        dot(a, *p[m][-1], 19, WHITE)
        tag(a, 80, 110, "上越線", 84, ICE, 1, "l")
        x, y = xy(cam, r[(r[:, 0] > LOW) & (r[:, 0] < HIGH_KM)][:, 3:5]).mean(0)
        ask(a, x, y, 170, WHITE, seg(u, 0.35, 0.5), u)
        if u > 0.8:
            dot(a, *xy(cam, r[np.searchsorted(r[:, 0], LOW + (HIGH_KM - LOW) * seg(u, 0.8, 1.05)), 3:5]), 15, WHITE)
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.4, 0.58)
        deg = 27 - 19 * q
        c = mix(CORAL, MINT, q)
        x0, y0, x1 = 60, 860, 960
        rise = math.tan(math.radians(deg)) * (x1 - x0)
        poly(a, [(x0, y0), (x1, y0), (x1, y0 - rise)], c)
        up = seg(u, -0.12, 0.14)
        f = 0.24 + 0.22 * up - 0.22 * max(0, min(1, (u - 0.16) / 0.2)) ** 2 + 0.52 * seg(u, 0.58, 0.98)
        x = x0 + f * (x1 - x0)
        train(a, x, y0 - (x - x0) * math.tan(math.radians(deg)), deg, 0.95)
        if 0.16 < u < 0.4:  # 滑り落ちるときの線
            for i in range(3):
                bx = x + 215 + 34 * i
                by = y0 - (bx - x0) * math.tan(math.radians(deg)) - 50 - 18 * i
                line(a, [(bx, by), (bx + 50, by - 25)], WHITE, 8)
        tag(a, 80, 170, "急な坂", 130, CORAL, 1 - seg(u, 0.4, 0.48), "l")
        tag(a, 80, 170, "ゆるい坂", 130, MINT, seg(u, 0.5, 0.6), "l")
        tag(a, 80, 300, "登れない", 72, WHITE, seg(u, 0.18, 0.26) * (1 - seg(u, 0.4, 0.46)), "l")
        tag(a, 80, 300, "登れる", 72, WHITE, seg(u, 0.72, 0.82), "l")
        tag(a, 940, 940, "模式図", 46, GREY, 1, "r")
        return a
    if j == 2:
        a = blank()
        x0, x1, y0, k = 80, 700, 880, 10.5
        q, g = seg(u, 0.05, 0.45), seg(u, 0.5, 0.66)
        poly(a, [(x0, y0), (x0 + (x1 - x0) * max(q, 0.03), y0), (x0 + (x1 - x0) * max(q, 0.03), y0 - 58 * k * max(q, 0.03))], CORAL)
        if g > 0:
            poly(a, [(x0, y0), (x0 + (x1 - x0) * g, y0), (x0 + (x1 - x0) * g, y0 - 20 * k * g)], MINT)
        tag(a, x0 + (x1 - x0) * max(q, 0.03) + 16, min(y0 - 70, y0 - 58 * k * q), f"{58 * q:.0f}m", 100, CORAL, 1, "l")
        tag(a, x1 + 16, y0 - 20 * k, "20m", 100, MINT, g, "l")
        tag(a, x1 + 16, y0 - 20 * k + 78, "決まり", 56, MINT, g, "l")
        line(a, [(x0, y0 + 30), (x1, y0 + 30)], WHITE, 6)
        for x in (x0, x1):
            line(a, [(x, y0 + 14), (x, y0 + 46)], WHITE, 6)
        tag(a, (x0 + x1) / 2, y0 + 84, "1km 進むと", 60)
        tag(a, 80, 140, "まっすぐ登る", 84, CORAL, 1, "l")
        tag(a, 80, 235, "高さを強調した模式図", 46, GREY, 1, "l")
        w = seg(u, 0.7, 0.8)
        if w > 0:  # 決まりを超えた分を、下から上へ光がなぞる
            t = (u - 0.7) / 0.3
            for i in range(3):
                h = 20 + 38 * ((t * 1.6 + i / 3) % 1)
                line(a, [(x0 + (x1 - x0) * h / 58, y0 - h * k), (x1, y0 - h * k)], WHITE, 7, w, halo=False)
        return a
    if j == 3:
        lap = r[(r[:, 0] >= LOW) & (r[:, 0] <= HIGH_KM)]
        cam = fit(lap[:, 3].min(), lap[:, 4].min(), lap[:, 3].max(), lap[:, 4].max(), (190, 330, 800, 960))
        tilt = 58 * seg(u, 0.52, 0.7)
        c, n = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
        cam = drift(cam, u, 0.05)
        a = shot("loop", cam, c)
        if tilt:
            a = np.round(a * (1 - 0.5 * tilt / 58) + np.array(rgb(BG)) * 0.5 * tilt / 58).astype(np.uint8)
        px = cam[2] * 5 / (111320 * math.cos(math.radians(36.8)))  # 高さは 5 倍に強調
        z = 571.4 + 43.2 * (r[:, 0] - LOW) / (HIGH_KM - LOW)

        def put(rows, zz, lift=1):
            p = xy(cam, rows[:, 3:5])
            return np.stack([p[:, 0], cam[4] + (p[:, 1] - cam[4]) * c - (zz - 571.4) * px * n * lift], 1)

        wide = (r[:, 0] > LOW - 1.2) & (r[:, 0] < HIGH_KM + 1.2)
        q = seg(u, 0.03, 0.48)
        head = LOW + (HIGH_KM - LOW) * q
        line(a, put(r[wide & (r[:, 0] <= LOW)], z[wide & (r[:, 0] <= LOW)]), mix(ICE, BG, 0.5), 13)
        m = (r[:, 0] >= LOW - 0.02) & (r[:, 0] <= head)
        p = put(r[m], z[m])
        if tilt:
            foot = put(r[m], z[m], 0)
            for i in range(0, len(p), 5):
                line(a, [foot[i], p[i]], GREY, 3, halo=False)
            after = wide & (r[:, 0] >= HIGH_KM)
            line(a, put(r[after], z[after]), mix(ICE, BG, 0.5), 13)
        rail(a, p, r[m, 2] * 0, ICE, 16)
        x, y = put(lap[:1], np.array([571.4]))[0]
        if tilt:
            g = 43.2 * px * n
            line(a, [(x, y), (x, y - g)], MINT, 12)
            dot(a, x, y - g, 15, MINT)
        dot(a, x, y, 15, MINT)
        if q < 1:
            dot(a, *p[-1], 19, WHITE)
        elif u > 0.7:
            i = np.searchsorted(lap[:, 0], LOW + (HIGH_KM - LOW) * seg(u, 0.7, 0.98))
            i = min(i, len(lap) - 1)
            dot(a, *put(lap[i : i + 1], z[(r[:, 0] >= LOW) & (r[:, 0] <= HIGH_KM)][i : i + 1])[0], 19, WHITE)
        tag(a, 70, 110, "1周", 62, ICE, 1, "l")
        tag(a, 200, 110, f"{2.6 * q:.1f}km", 110, ICE, 1, "l")
        tag(a, 70, 235, "高さ", 62, MINT, 1, "l")
        tag(a, 215, 235, f"＋{43 * q:.0f}m", 110, MINT, 1, "l")
        tag(a, 500, 1000, "高さを強調した模式図", 46, GREY, seg(u, 0.55, 0.65))
        return a
    cam = drift(fit(138.835, 36.7745, 139.0, 36.905, (90, 130, 900, 960)), u, 0.03)
    a = shot("minakami", cam)
    p = xy(cam, r[:, 3:5])
    south, north = p[0], p[-1]
    centres = [xy(cam, r[(r[:, 0] > k0) & (r[:, 0] < k1)][:, 3:5]).mean(0) for k0, k1 in ((LOW, HIGH_KM), (24.1, 26.6))]
    if j == 4:
        rail(a, p, r[:, 2], ICE, 11)
        for i, (x, y) in enumerate(centres):
            q = seg(u, 0.05 + 0.15 * i, 0.17 + 0.15 * i)
            ring(a, x, y, (62 + 5 * math.sin(u * 22)) * q, MINT, 9)
            tag(a, x + (-150 if i == 0 else 160), y + (30 if i == 0 else 60), f"輪 {i + 1}", 84, MINT, q)
        go = seg(u, 0.42, 0.99)
        x, y = cut(p[::-1], 0, go)[-1]
        if u > 0.38:
            line(a, cut(p[::-1], go - 0.12, go), WHITE, 11, halo=False)
            dot(a, x, y, 20, WHITE)
        tag(a, 340, 830, "東京へ ▶", 84, WHITE, seg(u, 0.4, 0.5))
    else:
        rail(a, p, r[:, 2], mix(ICE, BG, 0.6), 9)
        n = joetsu(True)
        t = xy(cam, n[:, 3:5])
        m = n[:, 0] < 3.6
        line(a, t[m], WHITE, 12, max(0.03, seg(u, 0, 0.4)))
        dot(a, *cut(t[m], 0, max(0.03, seg(u, 0, 0.4)))[-1], 20, WHITE)
        for i, f in enumerate((0.32, 0.5, 0.68)):
            x, y = t[int(len(t) * f)]
            ask(a, x, y, 190, WHITE, seg(u, 0.38 + 0.14 * i, 0.5 + 0.14 * i), u + 0.1 * i)
        tag(a, 270, 660, "▲ 新潟へ", 84, WHITE, seg(u, 0.1, 0.2))
    dot(a, *south, 14, WHITE)
    dot(a, *north, 14, WHITE)
    tag(a, south[0] - 30, south[1] + 20, "水上駅", 54, WHITE, 1, "r")
    tag(a, north[0] + 30, north[1] - 40, "越後中里駅", 54, WHITE, 1, "l")
    return a


# ---- 関ケ原
SEKI = (136.4666, 35.3633)


@lru_cache(1)
def section():
    """名古屋から京都まで。(まっすぐの線の地面, 新幹線の線路)。横は 0〜1、縦は m。"""
    d = json.loads((ROUTE / "sekigahara_profiles.json").read_text())
    s = np.array([v[:2] for v in d["straight"]["profile"]], float)
    top = d["straight"]
    s = np.insert(s, np.searchsorted(s[:, 0], top["max_at_km"]), [top["max_at_km"], top["max_m"]], 0)
    t = np.array(d["東海道新幹線"]["profile"], float)
    t[:, 1] = np.interp(t[:, 0], t[t[:, 2] == 0, 0], t[t[:, 2] == 0, 1])  # トンネルは前後の地上をつなぐ
    return np.column_stack([s[:, 0] / d["straight_km"], s[:, 1]]), np.column_stack(
        [t[:, 0] / d["東海道新幹線"]["km"], t[:, 1]]
    )


@lru_cache(1)
def flakes():
    return np.random.default_rng(12).random((240, 4))


def snow(a, u, x, y, rx, ry, n=170, grow=1.0):
    for i, (p, q, s, w) in enumerate(flakes()[:n]):
        t = (q + u * (0.7 + 0.6 * s)) % 1
        fx = (p * 2 - 1) * rx + 14 * math.sin(u * 14 + w * 6)
        fy = (t * 2 - 1) * ry
        if (fx / rx) ** 2 + (fy / ry) ** 2 < 1:
            dot(a, x + fx, y + fy, (3.5 + 4 * s) * grow, WHITE, 0)


def sekigahara(j, u):
    wide = fit(135.7, 34.78, 136.95, 35.55, (90, 120, 880, 900))
    if j < 2:
        cam = drift(wide, u + j, 0.03)
        a = shot("nagoya", cam)
        t = tracks()["東海道"]["st"]
        p, e = xy(cam, between("東海道", "名古屋", "京都")), xy(cam, [t["名古屋"][:2], t["京都"][:2]])
        x, y = xy(cam, SEKI)
        if j == 0:
            line(a, p, ICE, 13)
            dot(a, *cut(p, 0, (0.08 + u * 0.9) % 1)[-1], 17, WHITE)
            snow(a, u * 1.6, x, y - 20, 230, 230)
            tag(a, x, y - 110, "関ケ原", 92, WHITE)
            tag(a, 400, 800, "東海道新幹線", 72, ICE, 1)
            ask(a, 850, 260, 220, WHITE, seg(u, 0.3, 0.42), u)
        else:
            line(a, p, mix(ICE, BG, 0.45), 11)
            q = 0.36 * seg(u, 0, 0.3) + 0.64 * seg(u, 0.45, 0.8)
            line(a, e, WHITE, 9, max(q, 0.02), DASH)
            hit = seg(u, 0.27, 0.36)
            mx, my = cut(e, 0, 0.43)[-1]
            f = seg(u, 0.45, 0.65)
            if f > 0:  # 標高 200 m を超える 1 続きの区間
                line(a, cut(e, 0.353, 0.353 + 0.151 * f), CORAL, 24)
            dot(a, *cut(e, 0, max(q, 0.02))[-1], 17, WHITE)
            tag(a, mx, my - 115, "鈴鹿山脈", 92, HIGH, hit)
            tag(a, mx + 20, my + 115, "長いトンネル", 84, CORAL, f)
        for (px, py), s, dy in zip(e, ("名古屋", "京都"), (62, 62)):
            dot(a, px, py, 14, WHITE)
            tag(a, px, py + dy, s, 56)
        return a
    x0, x1, y0, k = 80, 930, 890, 0.76
    if j in (2, 3):
        a = blank()
        s, t = section()
        at = lambda v: np.stack([x0 + v[:, 0] * (x1 - x0), y0 - np.maximum(v[:, 1], 0) * k], 1)  # noqa: E731
        ps, pt = at(s), at(t)
        q = seg(u, 0.02, 0.45)
        peak = ps[s[:, 1].argmax()]
        if j == 2:
            m = s[:, 0] <= max(q, 0.02)
            shade = 0.4
        else:
            m, shade = s[:, 0] <= 1, 0.4 - 0.12 * seg(u, 0, 0.2)
        poly(a, np.vstack([[x0, y0], ps[m], [ps[m][-1, 0], y0]]), mix(BG, CORAL, shade))
        line(a, ps[m], CORAL if j == 2 else mix(CORAL, BG, 0.4), 8, halo=False)
        line(a, [(x0, y0), (x1, y0)], GREY, 5, halo=False)
        if j == 2:
            top = s[m, 1].max()
            g = seg(u, 0.5, 0.65)
            line(a, [(peak[0], y0), (peak[0], peak[1])], WHITE, 7, g, (18, 14))
            dot(a, *peak, 17, WHITE) if q >= 0.42 else dot(a, *ps[m][-1], 15, WHITE)
            tag(a, peak[0] + 45, 260, f"{min(top, 807):.0f}m", 150, CORAL, 1, "l")
            tag(a, peak[0] + 50, 375, "まっすぐの線の上", 52, WHITE, seg(u, 0.35, 0.45), "l")
            h = seg(u, 0.6, 0.92)
            if h > 0:  # 山の下を抜けるトンネル
                yy = y0 - 90
                line(a, [(x0 + 0.33 * (x1 - x0), yy), (x0 + 0.53 * (x1 - x0), yy)], WHITE, 22, h)
                tag(a, x0 + 0.56 * (x1 - x0), yy, "トンネル", 64, WHITE, seg(u, 0.8, 0.9), "l")
        else:
            line(a, pt, ICE, 13, max(q, 0.02))
            i = t[:, 1].argmax()
            if q < 1:
                dot(a, *cut(pt, 0, max(q, 0.02))[-1], 16, WHITE)
            now = min(180, 180 * q / 0.5)
            tag(a, 950, 545, f"約{now:.0f}m", 112, ICE, 1, "r")
            tag(a, 950, 455, "関ケ原", 72, ICE, 1, "r")
            g = seg(u, 0.5, 0.62)
            line(a, [pt[i], (640, 590)], ICE, 5, g, halo=False)
            if q > t[i, 0]:
                dot(a, *pt[i], 17, ICE)
            tag(a, peak[0] + 40, 285, "807m", 84, CORAL, 1, "l")
            h = seg(u, 0.6, 0.8)
            line(a, [(peak[0], peak[1]), (peak[0], pt[i][1])], WHITE, 9, h, (18, 14))
            if u > 0.62:
                dot(a, *cut(pt, 0, seg(u, 0.62, 1.0))[-1], 18, WHITE)
        tag(a, x0, y0 + 55, "名古屋", 56, WHITE, 1, "l")
        tag(a, x1, y0 + 55, "京都", 56, WHITE, 1, "r")
        tag(a, 500, y0 + 125, "高さを強調した模式図", 46, GREY)
        return a
    if j == 4:
        a = blank()
        snow(a, u * 1.3, 540, 430, 900, 520, 120, 0.8)
        y0, k = 890, 4.6
        q = seg(u, 0.02, 0.45)
        for x, cm, s in ((190, 12, "名古屋"), (790, 131, "関ケ原")):
            top = y0 - cm * k * q
            box(a, x - 120, top, x + 120, y0, WHITE)
            tag(a, x, top - 70, f"{cm * q:.0f}cm", 96, WHITE)
            tag(a, x, y0 + 60, s, 68, WHITE if s == "名古屋" else ICE)
        for i in range(11):  # 名古屋の 1 年分を 11 個積む
            f = seg(u, 0.5 + 0.034 * i, 0.58 + 0.034 * i)
            if f > 0:
                x, y = 190 + 270 * f, (y0 - 12 * k) * (1 - f) + (y0 - 12 * k * (i + 1)) * f
                box(a, x - 95, y + 4, x + 95, y + 12 * k - 4, MINT)
        tag(a, 452, y0 - 12 * k * 11 - 60, "約11個分", 60, MINT, seg(u, 0.86, 0.95))
        line(a, [(60, y0), (930, y0)], GREY, 5, halo=False)
        tag(a, 70, 85, "1年に降る雪の深さの合計", 54, WHITE, 1, "l")
        return a
    cam = drift(JAPAN, u, 0.04)
    a = shot("japan", cam)
    for n in ENDS:
        if n != "東海道":
            line(a, xy(cam, between(n, *ENDS[n])), GREY, 9)
    p = xy(cam, between("東海道", *ENDS["東海道"]))
    line(a, p, ICE, 15)
    dot(a, *cut(p, 0, (u * 2) % 1)[-1], 13, WHITE)
    order = [0, 5, 2, 7, 3, 6, 1, 4]
    now = min(int(u / 0.11), 7)
    for i in range(8):
        y = 130 + 66 * i
        on = i == order[now] and u < 0.88
        tag(a, 80, y, f"{i + 1}位", 58, ICE if on else GREY, 1, "l")
        if on:
            tag(a, 215, y, "◀ 東海道？", 54, ICE, 1, "l")
    ask(a, 350, 350, 300, ICE, seg(u, 0.88, 0.95), u)
    return a


# ---- 国道12号
R12 = np.array([(141.85054, 43.29895), (141.92659, 43.55732)])
TOKACHI = np.array([(143.31326, 43.31381), (143.25177, 43.04101)])


@lru_cache(1)
def route12_line():
    """国道12号の、まっすぐな区間の端の点。札幌から旭川へ並べる。"""
    f = OUT / "railways-route12.npy"
    if not f.exists():
        t = road_table()
        t = t[t.name.fillna("").str.contains("国道12号") | t.nat_name.fillna("").str.contains("国道12号")]
        p = np.vstack([np.stack(lonlat(t[f"x{i}"], t[f"y{i}"]), 1) for i in (1, 2)])
        p[:, 1] = unmerc(p[:, 1])
        s = p @ np.array([0.62, 0.78])
        order = np.argsort(s)
        p, s = p[order], s[order]
        edges = np.linspace(s[0], s[-1] + 1e-9, 90)  # 上下線を 1 本にまとめる
        i = np.digitize(s, edges)
        np.save(f, np.array([p[i == n].mean(0) for n in np.unique(i)]))
    return np.load(f)


@lru_cache(1)
def straight_roads():
    import pandas as pd

    d = pd.read_parquet(ROAD / "straight_runs_tol20.parquet")
    d = d[(d.kind == "road") & (d.length_km >= 10)].sort_values("start_lat", ascending=False)
    p = d[["start_lon", "start_lat", "end_lon", "end_lat"]].to_numpy().reshape(-1, 2, 2)
    north = (p[:, 0, 1] > 41.3) & (p[:, 0, 0] > 139.3)
    assert (len(p), north.sum()) == (197, 190)
    return p, north


@lru_cache(1)
def photo():
    return np.array(Image.open(ROAD / "gsi_photo/higashi3sen_crank_z17.png").convert("RGB"))


def route12(j, u):
    island = fit(139.5, 41.4, 145.7, 45.5, (70, 180, 940, 1000))
    near = fit(141.76, 43.29, 142.02, 43.567, (60, 110, 480, 980))
    if j == 0:
        cam = drift(island, u, 0.1)
        a = shot("hokkaido", cam)
        p = xy(cam, route12_line())
        line(a, p, ICE, 15)
        dot(a, *cut(p, 0, (0.05 + u * 1.7) % 1)[-1], 17, WHITE)
        dot(a, *cut(p, 0, (0.55 + u * 1.7) % 1)[-1], 17, WHITE)
        tag(a, 80, 120, "国道12号", 120, ICE, 1, "l")
        for c, s, dy in (((141.354, 43.062), "札幌", 62), ((142.365, 43.771), "旭川", -58)):
            x, y = xy(cam, c)
            tag(a, x, y + dy, s, 56)
        ask(a, 800, 240, 250, WHITE, seg(u, 0.25, 0.38), u)
        return a
    if j == 1:
        g = seg(u, 0, 0.25)
        cam = drift(move(drift(island, 1, 0.1), near, g), max(0, u - 0.25), 0.05)
        q = seg(u, 0.12, 0.26)
        a = shot("hokkaido", cam)
        if q > 0:
            a = cv2.addWeighted(shot("bibai", cam), q, a, 1 - q, 0)
        line(a, xy(cam, route12_line()), mix(ICE, BG, 0.5 * q), 11)
        p = xy(cam, R12)
        f = seg(u, 0.2, 0.5)
        line(a, p, ICE, 18, f)
        if f > 0:
            tag(a, 945, 560, f"{29.4 * f:.1f}km", 150, ICE, min(1, f * 5), "r")
            tag(a, 945, 440, "日本一", 100, WHITE, seg(u, 0.3, 0.4), "r")
        ruler = seg(u, 0.52, 0.85)
        if ruler > 0:  # まっすぐの線を当てて、5 km ごとに刻む
            d = (p[1] - p[0]) / np.hypot(*(p[1] - p[0]))
            off = np.array([d[1], -d[0]]) * 34
            line(a, p + off, WHITE, 8, ruler)
            for km in range(0, 30, 5):
                h = seg(ruler, km / 29.4, km / 29.4 + 0.06)
                if h > 0:
                    c = p[0] + (p[1] - p[0]) * km / 29.4 + off
                    line(a, [c, c + off * h], WHITE, 7)
        for c, s, t in zip(p, ("美唄市", "滝川市"), (0.2, 0.45)):
            h = seg(u, t, t + 0.08)
            if h > 0:
                dot(a, *c, 17, WHITE)
                tag(a, c[0] + 40, c[1] + 10, s, 60, WHITE, h, "l")
        if u > 0.8:
            dot(a, *(p[0] + (p[1] - p[0]) * seg(u, 0.8, 1.05)), 18, WHITE)
        return a
    if j == 2:
        cam = drift(fit(143.25, 43.041, 143.32, 43.314, (60, 90, 600, 740)), u, 0.03)
        a = shot("tokachi", cam)
        p = xy(cam, TOKACHI)
        f = max(0.02, seg(u, 0.03, 0.48))
        line(a, p, CORAL, 18, f)
        dot(a, *cut(p, 0, f)[-1] if f < 1 else cut(p, 0, seg(u, 0.55, 1))[-1], 18, WHITE)
        dot(a, *p[0], 15, WHITE)
        tag(a, p[0][0] + 36, p[0][1] + 6, "上士幌町", 60, WHITE, 1, "l")
        tag(a, p[1][0] + 40, p[1][1], "音更町", 60, WHITE, seg(u, 0.42, 0.52), "l")
        tag(a, 945, 400, f"{30.7 * f:.1f}km", 150, CORAL, 1, "r")
        tag(a, 945, 280, "十勝の道", 84, CORAL, 1, "r")
        if u > 0.25:
            bars(a, (u - 0.25) * 1.7 + 0.08, 29.4, 30.7, CORAL, 850, ("国道12号", "十勝の道"), ICE, ".1f")
        return a
    if j == 3:
        src = photo()
        c0, c1 = np.array([384.0, 384.0, 740.0]), np.array([420.0, 500.0, 330.0])
        q = seg(u, 0.05, 0.4)
        w = c0[2] * (c1[2] / c0[2]) ** q * (1 - 0.05 * u)
        r = (1 / 1 * (w - c0[2] * (1 - 0.05 * u))) / ((c1[2] - c0[2]) * (1 - 0.05 * u))
        cx, cy = c0[:2] + (c1[:2] - c0[:2]) * r
        s = w / 1080
        m = np.float32([[s, 0, cx - w / 2], [0, s, cy - w / 2]])
        a = cv2.warpAffine(src, m, (1080, 1080), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        put = lambda v: (np.array(v, float) - [cx - w / 2, cy - w / 2]) / s  # noqa: E731
        north = put([(492, 0), (456, 230), (419, 450), (424, 468), (435, 498)])
        south = put([(362, 768), (361, 730), (347, 650), (352, 610), (366, 565), (377, 505)])
        line(a, north, CORAL, 14, seg(u, 0.1, 0.4))
        line(a, south, CORAL, 14, seg(u, 0.1, 0.4))
        g = seg(u, 0.45, 0.62)
        if g > 0:
            l, r_ = south[-1], north[-1]
            y = min(l[1], r_[1]) - 0
            line(a, [(l[0], y), (l[0] + (r_[0] - l[0]) * g, y)], WHITE, 16)
            for x in (l[0], r_[0]):
                line(a, [(x, y - 45), (x, y + 45)], WHITE, 10, g)
            tag(a, (l[0] + r_[0]) / 2 + 210, y + 170, "約50m", 130, WHITE, g)
            tag(a, (l[0] + r_[0]) / 2 + 210, y + 285, "ずれている", 76, WHITE, seg(u, 0.55, 0.68))
            if u > 0.62:  # 北から来た道の続きは、南の道に合わない
                e = north[2] + (north[2] - north[0]) / np.hypot(*(north[2] - north[0])) * 420
                line(a, [north[2], e], CORAL, 8, seg(u, 0.64, 0.95), (20, 16))
        tag(a, 80, 90, "北の道", 64, CORAL, seg(u, 0.12, 0.22), "l")
        if u > 0.12:
            line(a, [(290, 90), north[2] * 0.75 + north[1] * 0.25], CORAL, 5, seg(u, 0.16, 0.3))
        tag(a, 80, 960, "南の道", 64, CORAL, seg(u, 0.12, 0.22), "l")
        return a
    p, north = straight_roads()
    cam = drift(JAPAN, u, 0.05)
    a = shot("japan", cam)
    if j == 4:
        q = max(0.03, seg(u, 0.0, 0.45))
        n = round(197 * q)
        for i, (e, h) in enumerate(zip(xy(cam, p), north)):
            if i < n:
                line(a, e, MINT if h else WHITE, 7, halo=False)
        far = seg(u, 0.55, 0.68)
        for e, h in zip(xy(cam, p), north):
            if not h and far > 0:
                ring(a, *e.mean(0), (20 + 5 * math.sin(u * 24)) * far, WHITE, 5)
        tag(a, 60, 110, "10km以上まっすぐ", 66, WHITE, 1, "l")
        tag(a, 60, 215, f"{n}本", 130, WHITE, 1, "l")
        w = 470
        f = seg(u, 0.42, 0.6)
        box(a, 70, 315, 70 + w * f, 375, WHITE)
        box(a, 70, 315, 70 + w * 190 / 197 * f, 375, MINT)
        tag(a, 60, 435, "北海道 190本", 68, MINT, f, "l")
        tag(a, 60, 525, "ほか 7本", 68, WHITE, far, "l")
        return a
    x, y = xy(cam, (139.0, 41.35))
    dark = 0.8 * seg(u, 0, 0.2)
    a[: int(y), int(x) :] = np.round(a[: int(y), int(x) :] * (1 - dark) + np.array(rgb(BG)) * dark)
    if u < 0.25:
        for e, h in zip(xy(cam, p), north):
            if h:
                line(a, e, mix(MINT, BG, seg(u, 0, 0.2)), 5, halo=False)
    tag(a, 750, 190, "北海道の外", 76, WHITE, seg(u, 0.1, 0.22))
    t = 41.3 - 10.0 * ((u - 0.15) / 0.85)
    if u > 0.15:  # 本州から九州へ、上から探す
        _, y = xy(cam, (138, t))
        line(a, [(60, y), (940, y)], MINT, 6, halo=False)
    for i, (c, s) in enumerate((((140.6, 39.4), 170), ((139.3, 36.2), 210), ((135.6, 34.9), 190), ((131.0, 32.8), 170))):
        ask(a, *xy(cam, c), s, MINT, seg(u, 0.27 + 0.15 * i, 0.37 + 0.15 * i), u + 0.07 * i)
    return a


# ---- 小笠原
SHIMODA, CHICHI, HAHA = (138.9447, 34.6795), (142.1938, 27.0958), (142.1563, 26.6375)


@lru_cache(1)
def stations():
    """営業中の駅 (経度, 緯度)。"""
    import pyarrow.parquet as pq

    f = OUT / "railways-stations.npy"
    if not f.exists():
        d = Path(os.environ["HF_DATA"]) / "ekidata-jp/data/parquet/2026-10-05/station.2026-07-31.parquet"
        t = pq.read_table(d, columns=["lon", "lat", "e_status"]).to_pandas()
        np.save(f, t[t.e_status == 0][["lon", "lat"]].to_numpy(float))
    return np.load(f)


@lru_cache(1)
def mesh():
    """人の住む 1 km メッシュ。経度、緯度、人口、駅からの距離。"""
    import pyarrow.parquet as pq

    return pq.read_table(CACHE / "farthest-from-station/mesh_station_dist.parquet").to_pandas()


@lru_cache(1)
def places():
    """(駅の経度緯度, 駅から 10 km 以上の 1 km メッシュ)"""
    return stations(), mesh()[mesh().dist_km >= 10][["lon", "lat"]].to_numpy()


def specks(a, p, color, r, q=1.0):
    """小さな四角の点をまとめて打つ。q は点ごとでもよい。"""
    i = np.round(p).astype(int)
    ok = (i.min(1) >= r) & (i.max(1) < 1080 - r)
    i = i[ok]
    q = np.broadcast_to(np.asarray(q, float), len(p))[ok][:, None]
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if abs(dx) + abs(dy) <= r:
                v = a[i[:, 1] + dy, i[:, 0] + dx]
                a[i[:, 1] + dy, i[:, 0] + dx] = np.round(v * (1 - q) + np.array(rgb(color)) * q)


def arc(c0, c1, n=60):
    """2 点を結ぶ最短の線。"""
    v = [np.array([math.cos(b) * math.cos(l), math.cos(b) * math.sin(l), math.sin(b)]) for l, b in np.radians([c0, c1])]
    w = math.acos(v[0] @ v[1])
    t = np.linspace(0, 1, n)[:, None]
    p = (np.sin((1 - t) * w) * v[0] + np.sin(t * w) * v[1]) / math.sin(w)
    return np.degrees(np.stack([np.arctan2(p[:, 1], p[:, 0]), np.arcsin(p[:, 2])], 1)), 6371.0 * w


def around(c, km):
    """c から km の距離の輪。"""
    l, b = np.radians(c)
    d, z = km / 6371.0, np.linspace(0, 2 * math.pi, 181)
    la = np.arcsin(math.sin(b) * math.cos(d) + math.cos(b) * math.sin(d) * np.cos(z))
    lo = l + np.arctan2(np.sin(z) * math.sin(d) * math.cos(b), math.cos(d) - math.sin(b) * np.sin(la))
    return np.degrees(np.stack([lo, la], 1))


def person(a, x, y, s, c):
    dot(a, x, y - 27 * s, 13 * s, c, 0)
    poly(a, [(x - 17 * s, y - 8 * s), (x - 11 * s, y - 13 * s), (x + 11 * s, y - 13 * s), (x + 17 * s, y - 8 * s), (x + 17 * s, y + 30 * s), (x - 17 * s, y + 30 * s)], c)


@lru_cache(1)
def crowd():
    """100 人の、はじめの並びと、駅から 1 km の円の内と外へ分かれた並び。先の 50 人が内。"""
    grid = np.array([(95 + 88 * (i % 10), 215 + 82 * (i // 10)) for i in range(100)], float)
    order = np.random.default_rng(3).permutation(100)
    n = np.arange(50)
    r, t = 268 * np.sqrt((n + 7) / 57), n * 2.39996
    inside = np.stack([340 + r * np.cos(t), 590 + r * np.sin(t)], 1)
    outside = np.array([(745 + 46 * (i % 5), 215 + 82 * (i // 5)) for i in range(50)], float)
    return grid[order], np.vstack([inside, outside])


def ogasawara(j, u):
    st, far = places()
    if j == 0:
        cam = drift(JAPAN, u, 0.04)
        a = shot("japan", cam)
        wave = np.exp(-(((st[:, 0] - (128 + 19 * ((u * 1.6) % 1))) / 1.0) ** 2))
        q = seg(u, 0.4, 0.6)
        oki = fit(127.55, 26.02, 128.35, 26.92, (70, 215, 270, 435))  # 沖縄本島は左上の枠に置く
        b = cv2.convertScaleAbs(shot("okinawa", oki), alpha=1.5)
        for img, c in ((a, cam), (b, oki)):
            specks(img, xy(c, far), CORAL, 2, q * 0.95)
            specks(img, xy(c, st), ICE, 1, 0.75)
            specks(img, xy(c, st), WHITE, 2, wave)
        a[210:440, 60:280] = b[210:440, 60:280]
        cv2.rectangle(a, (60, 210), (280, 440), rgb(GREY), 4)
        tag(a, 60, 75, "● 駅", 52, ICE, 1, "l")
        tag(a, 60, 150, "● 駅から10km以上", 52, CORAL, q, "l")
        tag(a, 170, 480, "沖縄", 46, GREY)
        ask(a, 460, 420, 250, WHITE, 1, u)
        return a
    south = fit(137.2, 25.6, 144.2, 35.9, (80, 60, 930, 1000))
    if j == 1:
        cam = drift(move(drift(JAPAN, 1, 0.04), south, seg(u, 0.0, 0.35)), max(0, u - 0.35), 0.03)
        a = shot("pacific", cam)
        specks(a, xy(cam, st), ICE, 1, 0.75)
        x, y = xy(cam, ((CHICHI[0] + HAHA[0]) / 2, (CHICHI[1] + HAHA[1]) / 2))
        q = seg(u, 0.25, 0.36)
        for i in range(3):
            f = (u * 2.2 + i / 3) % 1
            if q > 0:
                ring(a, x, y, 25 + 130 * f, mix(CORAL, BG, f), 6)
        if q > 0:
            for c in (CHICHI, HAHA):
                dot(a, *xy(cam, c), 13, CORAL)
        tag(a, 50, 560, "小笠原村", 108, CORAL, seg(u, 0.3, 0.42), "l")
        tag(a, 50, 455, "東京都", 84, WHITE, seg(u, 0.12, 0.25), "l")
        tag(a, 50, 300, f"約{900 * max(0.05, seg(u, 0, 0.35)):.0f}km", 170, CORAL, 1, "l")
        s = xy(cam, SHIMODA)
        if u > 0.4:
            dot(a, *s, 16, ICE)
            tag(a, s[0] + 30, s[1] - 5, "駅", 66, ICE, seg(u, 0.4, 0.5), "l")
        line(a, xy(cam, arc(SHIMODA, CHICHI)[0])[::-1], WHITE, 7, seg(u, 0.5, 0.8), DASH)
        tag(a, 720, 560, "太平洋", 72, GREY, seg(u, 0.6, 0.75))
        return a
    if j in (2, 3):
        cam = drift(south, u + j - 1, 0.02)
        a = shot("pacific", cam)
        specks(a, xy(cam, st), ICE, 1, 0.9)
        s = xy(cam, SHIMODA)
        lines = [arc(SHIMODA, c) for c in (CHICHI, HAHA)]
        assert [round(v) for _, v in lines] == [898, 945], lines
        if j == 2:
            g = seg(u, 0.03, 0.5)
            r = max(40, 898 * g)
            p = xy(cam, around(CHICHI, r))
            layer_ = a.copy()
            poly(layer_, p, CORAL)
            a = cv2.addWeighted(layer_, 0.16, a, 0.84, 0)
            line(a, p, CORAL, 7, halo=False)
            q = seg(u, 0.48, 0.56)
            if q > 0:
                ring(a, *s, 30 + 40 * ((u * 4) % 1), ICE, 7)
                dot(a, *s, 18, ICE)
                line(a, xy(cam, lines[0][0])[::-1], WHITE, 8, seg(u, 0.62, 0.95), DASH)
            tag(a, 60, 300, "伊豆急下田駅", 84, ICE, q, "l")
            tag(a, 60, 205, "静岡県", 66, WHITE, seg(u, 0.55, 0.65), "l")
            tag(a, 60, 640, "いちばん近い", 60, CORAL, 1 - seg(u, 0.45, 0.52), "l")
            tag(a, 60, 715, "駅をさがす", 60, CORAL, 1 - seg(u, 0.45, 0.52), "l")
        else:
            q = max(0.03, seg(u, 0.02, 0.45))
            for (ll, km), dx in zip(lines, (0, 0)):
                line(a, xy(cam, ll), WHITE, 9, q)
            p = xy(cam, lines[0][0])
            for i in range(1, 9):  # 100 km ごとの目盛り
                h = seg(u, 0.48 + 0.04 * i, 0.54 + 0.04 * i)
                if h > 0:
                    x, y = cut(p, 0, i * 100 / 898)[-1]
                    dot(a, x, y, 13 * h, CORAL)
            if u > 0.8:
                dot(a, *cut(p, 0, seg(u, 0.8, 1.02))[-1], 17, WHITE)
            dot(a, *s, 18, ICE)
            tag(a, 50, 240, "伊豆急下田駅", 60, ICE, 1, "l")
            tag(a, 50, 560, f"父島 {898 * q:.0f}km", 66, WHITE, 1, "l")
            tag(a, 50, 650, f"母島 {945 * q:.0f}km", 66, WHITE, 1, "l")
            tag(a, 50, 740, "● 100kmごと", 54, CORAL, seg(u, 0.5, 0.6), "l")
        for c, w, dy in ((CHICHI, "父島", -28), (HAHA, "母島", 34)):
            x, y = xy(cam, c)
            dot(a, x, y, 14, CORAL)
            tag(a, x + 30, y + dy, w, 60, CORAL, 1, "l")
        return a
    if j == 4:
        a = blank()
        p0, p1 = crowd()
        n = 50 * max(0.02, seg(u, 0.02, 0.42))
        g = seg(u, 0.5, 0.82)
        if g > 0:
            ring(a, 340, 590, 318 * g, WHITE, 8)
            tag(a, 340, 590, "駅", 76, WHITE, g)
            line(a, [(340, 1000), (658, 1000)], WHITE, 6, seg(u, 0.75, 0.9))
            tag(a, 499, 1000, "1km", 56, WHITE, seg(u, 0.82, 0.92))
        for i in range(100):
            f = seg(g, 0.004 * (i % 50), 0.8 + 0.004 * (i % 50))
            x, y = p0[i] + (p1[i] - p0[i]) * f
            on = min(1, max(0, n - i)) if i < 50 else 0
            if u > 0.8 and i < 50:
                y -= 8 * max(0, math.sin(u * 40 + i))
            person(a, x, y, 1.0 - 0.1 * f, mix(DIM, ICE, on))
        tag(a, 60, 90, f"100人のうち 約{n:.0f}人", 80, ICE, 1, "l")
        return a
    a = blank()
    tall = [210, 330, 260, 420, 300, 380, 240, 340, 200]
    grow = 0.45 + 0.55 * seg(u, 0, 0.3)
    y0 = 830
    for i, h in enumerate(tall):
        x = 60 + 100 * i
        top = y0 - h * grow
        box(a, x, top, x + 88, y0, LAND)
        for row in range(int(h * grow - 24) // 46):
            for c in range(3):
                lit = (i * 7 + row * 5 + c * 3) % 13 / 13 < seg(u, 0.1, 0.95)
                yy = y0 - 40 - 46 * row
                box(a, x + 13 + 24 * c, yy - 22, x + 27 + 24 * c, yy, HIGH if lit else DIM)
    line(a, [(40, y0), (960, y0)], GREY, 6, halo=False)
    for i in range(14):  # 町を歩く人
        x = 40 + (i * 71 + (u * 260 if i % 2 else -u * 260)) % 900
        person(a, x, y0 + 60 + 22 * (i % 3), 1.0, WHITE)
    tag(a, 60, 110, "駅", 92, ICE, 1, "l")
    q = seg(u, 0.12, 0.24)
    tag(a, 165, 110, "0", 130, ICE, q, "l")
    tag(a, 60, 250, "人口", 92, WHITE, seg(u, 0.35, 0.45), "l")
    tag(a, 255, 250, "が最も多い", 72, WHITE, seg(u, 0.4, 0.5), "l")
    tag(a, 265, 118, "の市で", 72, WHITE, q, "l")
    ask(a, 780, 200, 260, WHITE, seg(u, 0.55, 0.68), u)
    tag(a, 940, 1020, "模式図", 46, GREY, 1, "r")
    return a


# ---- 続きの 5 本
EXTRA = {"北陸": 196, "東海道": 113, "東北": 97, "山陽": 69, "上越": 41, "九州": 34, "北海道": 29, "西九州": 15}


def ribbon(a, cam, n, q):
    """路線と、両端を結ぶまっすぐの線との間を塗る。"""
    p, e = xy(cam, between(n, *ENDS[n])), xy(cam, ends(n))
    poly(a, np.vstack([p, e[::-1]]), MINT, 0.6 * q)
    return p, e


def total(j, u):
    if j == 0:
        cam = drift(JAPAN, u, 0.05)
        a = shot("japan", cam)
        for i, n in enumerate(ENDS):  # 線路が、端から何度もなぞられる
            p = xy(cam, between(n, *ENDS[n]))
            line(a, p, ICE, 11)
            t = (u * 1.3 + i * 0.13) % 1.25
            line(a, cut(p, t - 0.25, t), WHITE, 7, halo=False)
        tag(a, 60, 130, "8路線の遠回り", 66, ICE, 1, "l")
        tag(a, 60, 300 + 7 * math.sin(u * 18), "？km", 170, MINT, 1, "l")
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.02, 0.42)
        k = 860 / 594
        tag(a, 500, 200, f"{594 * q:.0f}km", 250, MINT)
        for y, km, c, w in ((480, 594, MINT, "新幹線 8路線の遠回り"), (760, 402, WHITE, "東京〜新大阪の直線")):
            f = q if km == 594 else seg(u, 0.35, 0.55)
            tag(a, 60, y - 85, w, 60, c, 1 if km == 594 else seg(u, 0.3, 0.4), "l")
            box(a, 70, y - 40, 70 + km * k * f, y + 60, c)
        x = 70 + 402 * k
        g = seg(u, 0.55, 0.65)
        line(a, [(x, 840), (x, 420)], CORAL, 8, g, (18, 14))
        run = (594 * k - 200) * (max(0, u - 0.58) / 0.42)
        tag(a, x + 20, 770, "402km", 70, WHITE, seg(u, 0.42, 0.52), "l")
        if u > 0.58:  # 同じ速さで走ると、直線の側が先に終わる
            train(a, 170 + min(run, 402 * k - 200), 810, 0, 0.55, BG)
            train(a, 170 + run, 530, 0, 0.55, BG)
        tag(a, 500, 950, "遠回りのほうが長い", 88, CORAL, seg(u, 0.66, 0.78))
        return a
    if j == 2:
        cam = drift(fit(130.0, 31.4, 142.2, 41.9, (90, 150, 930, 1000)), u, 0.05)
        a = shot("japan", cam)
        names = ["西九州", "九州", "山陽", "東海道", "北陸", "上越", "東北", "北海道"]
        now = int(u / 0.115)
        for i, n in enumerate(names):
            q = seg(u, 0.03 + 0.115 * i, 0.12 + 0.115 * i)
            p, e = ribbon(a, cam, n, q)
            line(a, p, ICE, 15 if i == now else 10)
            line(a, e, WHITE, 6, q, (14, 11), False)
            if q > 0:
                dot(a, *e[0], 9, WHITE, 3)
                dot(a, *e[1], 9, WHITE, 3)
        tag(a, 60, 110, names[min(now, 7)], 100, WHITE, 1, "l")
        f = seg(u, 0.02, 0.5)
        tag(a, 60, 260, "線路の合計", 56, ICE, 1, "l")
        tag(a, 60, 345, f"{2956 * f:,.0f}km", 96, ICE, 1, "l")
        tag(a, 940, 990, "点線は直線", 56, WHITE, seg(u, 0.05, 0.15), "r")
        return a
    if j in (3, 4):
        a = blank()
        tag(a, 60, 70, "線路と直線の差", 60, WHITE, 1, "l")
        for i, (n, v) in enumerate(EXTRA.items()):
            y = 185 + 108 * i
            if j == 3:
                f, name_q = (seg(u, 0.02, 0.42), 1) if i == 0 else (0, 1)
            else:
                f = 1 if i == 0 else seg(u, 0.03 + 0.12 * i, 0.27 + 0.12 * i) if i < 3 else seg(u, 0.5 + 0.05 * i, 0.62 + 0.05 * i)
                name_q = 1
            hot = i == 0 if j == 3 else i in (1, 2)
            tag(a, 285, y, n, 62, WHITE if hot else GREY, name_q, "r")
            wide = 380 * v / 196 * f
            box(a, 300, y - 38, 300 + wide, y + 38, MINT if hot else mix(MINT, BG, 0.5))
            if f > 0:
                tag(a, 305 + wide, y, f"{v * f:.0f}km", 76, MINT if hot else GREY, 1, "l")
            elif j == 3:
                w = seg(u, 0.45 + 0.05 * i, 0.55 + 0.05 * i)
                tag(a, 320, y + 5 * math.sin(u * 16 + i), "？", 62, GREY, w, "l")
        line(a, [(300, 130), (300, 1000)], WHITE, 5, halo=False)
        if j == 3 and u > 0.42:
            train(a, 402 + 172 * ((u - 0.42) * 1.6 % 1), 223, 0, 0.55, BG)
        return a
    cam = drift(JAPAN, u, 0.04)
    a = shot("japan", cam)
    for n in ENDS:
        line(a, xy(cam, between(n, *ENDS[n])), ICE, 11)
    spots = [("山陽", 0.35), ("東海道", 0.7), ("北陸", 0.75), ("上越", 0.6), ("東北", 0.75), ("九州", 0.5)]
    i = min(int(u * 6), 5)
    t = u * 6 - i
    a0, a1 = spots[max(i - 1, 0)], spots[i]
    w = seg(t, 0, 0.35)

    def at(s, d=0):
        return cut(xy(cam, between(s[0], *ENDS[s[0]])), 0, s[1] + d)[-1]

    c = at(a0) * (1 - w) + at(a1) * w
    v0, v1 = (at(s, 0.12) - at(s, -0.12) for s in (a0, a1))
    v = v0 / np.hypot(*v0) * (1 - w) + v1 / np.hypot(*v1) * w
    v = v / max(np.hypot(*v), 1e-6) * 95
    line(a, [c - v, c + v], WHITE, 18)  # 線路に、まっすぐな定規を当てていく
    dot(a, *(c + v * math.sin(t * 6)), 13, CORAL)
    tag(a, 60, 150, "まっすぐな所を", 66, WHITE, 1, "l")
    tag(a, 60, 240, "さがす", 66, WHITE, 1, "l")
    ask(a, 330, 480, 250, WHITE, seg(u, 0.1, 0.2), u)
    return a


NONE = {"武蔵村山市": 70829, "綾瀬市": 83913, "神栖市": 95454}


def no_station(j, u):
    st = stations()
    if j == 0:  # 全国の駅の光。答えの色分けは次の台詞で出す
        cam = drift(JAPAN, u, 0.04)
        a = shot("japan", cam)
        p = xy(cam, st)
        specks(a, p, ICE, 2)
        specks(a, p, WHITE, 3, np.exp(-(((p[:, 1] - 1150 * ((u * 1.6) % 1)) / 60) ** 2)))
        tag(a, 60, 110, "● 駅", 84, ICE, 1, "l")
        tag(a, 60, 250, "駅が0の市町村", 84, CORAL, 1, "l")
        ask(a, 330, 470, 290, CORAL, 1, u)
        return a
    j = {1: 4, 2: 1, 3: 2, 4: 3}.get(j, j)  # 答えの 489 を先に出し、市の例を後に回す
    tokyo = fit(138.98, 35.5, 139.88, 35.88, (60, 230, 940, 900))
    close = fit(139.24, 35.64, 139.53, 35.87, (60, 200, 940, 960))
    if j == 1:
        cam = drift(move(drift(tokyo, 1, 0.08), close, seg(u, 0, 0.3)), u, 0.05)
        a = shot("kanto", cam)
        city(a, cam, "武蔵村山市", CORAL, 0.85 * seg(u, 0.08, 0.25))
        p = xy(cam, st)
        near = np.hypot(*(p - xy(cam, (139.387, 35.755))).T)
        specks(a, p, ICE, 9)
        specks(a, p, WHITE, 12, np.exp(-(((near - 700 * ((u * 1.5) % 1)) / 45) ** 2)))
        tag(a, 60, 105, "武蔵村山市", 130, CORAL, seg(u, 0.05, 0.18), "l")
        q = seg(u, 0.15, 0.45)
        if q > 0:
            tag(a, 60, 235, f"{70829 * q:,.0f}人", 96, WHITE, 1, "l")
        tag(a, 60, 960, "● 駅", 72, ICE, 1, "l")
        tag(a, 940, 960, "市の中の駅 0", 72, CORAL, seg(u, 0.52, 0.64), "r")
        return a
    if j in (2, 3):
        c0 = drift(close, 1, 0.05) if j == 2 else drift(fit(139.3, 35.33, 139.56, 35.55, (60, 230, 940, 960)), 1, 0.05)
        c1 = fit(139.3, 35.33, 139.56, 35.55, (60, 230, 940, 960)) if j == 2 else fit(140.42, 35.7, 140.92, 36.05, (60, 230, 940, 760))
        n, pref = ("綾瀬市", "神奈川県") if j == 2 else ("神栖市", "茨城県")
        wide = fit(138.95, 35.1, 141.0, 36.2, (60, 200, 940, 900))
        cam = move(c0, wide, seg(u, 0, 0.18)) if u < 0.18 else move(wide, c1, seg(u, 0.18, 0.42))
        cam = drift(cam, u, 0.05)
        a = shot("kanto", cam)
        for i, m in enumerate(NONE):
            if i < j or m == n:
                city(a, cam, m, CORAL, 0.85)
        p = xy(cam, st)
        specks(a, p, ICE, 9 if j == 2 and u < 0.08 else 4 if u < 0.33 else 9)
        near = np.hypot(*(p - xy(cam, (139.4263, 35.4372) if j == 2 else (140.6645, 35.89))).T)
        if u > 0.42:
            specks(a, p, WHITE, 12, np.exp(-(((near - 700 * (((u - 0.42) * 2.2) % 1)) / 45) ** 2)))
        tag(a, 60, 75, pref, 66, WHITE, seg(u, 0.1, 0.2), "l")
        tag(a, 60, 180, n, 130, CORAL, seg(u, 0.12, 0.24), "l")
        q = seg(u, 0.2, 0.48)
        if q > 0:
            tag(a, 940, 180, f"{NONE[n] * q:,.0f}人", 84, WHITE, 1, "r")
        if j == 2:
            tag(a, 940, 990, "市の中の駅 0", 72, CORAL, seg(u, 0.55, 0.66), "r")
        else:
            for i, (m, v) in enumerate(NONE.items()):
                f = seg(u, 0.5 + 0.08 * i, 0.68 + 0.08 * i)
                y = 800 + 88 * i
                if f > 0:
                    box(a, 330, y - 34, 330 + 330 * v / 95454 * f, y + 34, CORAL if m == n else mix(CORAL, BG, 0.4))
                    tag(a, 318, y, m, 50, WHITE, f, "r")
                    tag(a, 335 + 330 * v / 95454 * f, y, f"{v / 1e4:.1f}万人", 56, WHITE, f, "l")
        return a
    if j == 4:
        cam = drift(JAPAN, u, 0.04)
        oki = fit(127.4, 26.02, 128.38, 26.94, (70, 510, 260, 710))
        q = seg(u, 0.0, 0.46)
        a, b = shot("japan", cam), cv2.convertScaleAbs(shot("okinawa", oki), alpha=1.5)
        for img, n, c, top in ((a, "none-japan", cam, 1080 * q), (b, "none-pacific", oki, 1080 * seg(u, 0.35, 0.5))):
            m = np.clip((shot(n, c)[..., :1].astype(float) - 40) / 200, 0, 1)
            pulse = 0.8 + 0.2 * math.sin(u * 20)
            m = m * np.clip((top - np.arange(1080)) / 40, 0, 1)[:, None, None] * pulse
            if c is oki:
                m = m * stencil("okinawa", "land", oki)[..., None] / 255
            img[:] = np.round(img * (1 - m) + np.array(rgb(CORAL)) * m)
        if q < 1:
            line(a, [(40, 1080 * q), (960, 1080 * q)], WHITE, 6, halo=False)
        a[505:715, 60:270] = b[505:715, 60:270]
        cv2.rectangle(a, (60, 505), (270, 715), rgb(GREY), 4)
        tag(a, 60, 100, "駅のない市町村", 64, CORAL, 1, "l")
        tag(a, 60, 215, f"{489 * q:.0f}", 170, CORAL, 1, "l")
        f = seg(u, 0.52, 0.8)
        if f > 0:
            box(a, 70, 330, 70 + 470 * f, 390, GREY)
            box(a, 70, 330, 70 + 470 * min(f, 489 / 1741), 390, CORAL)
            tag(a, 60, 450, "全国 1,741", 60, GREY, f, "l")
        return a
    a = blank()
    y0, k = 900, 330 / 95454
    tag(a, 60, 95, "駅のない市の人口", 76, WHITE, 1, "l")
    known = [("神栖市", 95454), ("綾瀬市", 83913), ("武蔵村山市", 70829)]
    for i, (n, v) in enumerate(known):
        x = 420 + 215 * i
        f = seg(u, -0.1 + 0.06 * i, 0.16 + 0.06 * i)
        box(a, x - 80, y0 - v * k * f, x + 80, y0, mix(CORAL, BG, 0.45))
        tag(a, x, y0 - v * k * f - 45, f"{v / 1e4:.1f}万", 56, GREY)
        tag(a, x, y0 + 55 if i != 2 else y0 + 55, n, 44, GREY)
    h = (430 + 110 * math.sin(u * 13)) * seg(u, 0.05, 0.25) + 60
    box(a, 60, y0 - h, 260, y0, CORAL)
    ask(a, 160, y0 - h - 130, 230, CORAL, 1, 0)
    tag(a, 160, y0 + 60, "1位", 76, CORAL)
    line(a, [(40, y0), (950, y0)], WHITE, 5, halo=False)
    return a


def new_line(j, u):
    r, n = joetsu(), joetsu(True)
    whole = fit(138.835, 36.7745, 139.0, 36.905, (90, 130, 900, 960))
    tunnel = (n[:, 0] >= 4.3) & (n[:, 0] <= 17.8)
    if j < 2:
        cam = drift(whole, u + j, 0.04)
        a = shot("minakami", cam)
        p, t = xy(cam, r[:, 3:5]), xy(cam, n[:, 3:5])
        s, e = p[0], p[-1]
        rail(a, p, r[:, 2], mix(ICE, BG, 0.45 if j == 0 else 0.6), 9)
        if j == 0:
            d = e - s
            off = np.array([d[1], -d[0]]) / np.hypot(*d)
            v = np.linspace(0, 1, 60)[:, None]
            on = int(u * 7.5) % 3
            for i, b in enumerate((-230, 150, 330)):  # 道すじの候補を、かわるがわる光らせる
                c = s + d * v + off * b * np.sin(math.pi * v)
                line(a, c, MINT if i == on else mix(MINT, BG, 0.65), 12 if i == on else 7, 1, DASH)
                if i == on:
                    dot(a, *cut(c, 0, (u * 7.5) % 1)[-1], 19, WHITE)
            ask(a, 480, 480, 260, WHITE, 1, u)
            tag(a, 60, 900, "▲ 新潟へ", 84, MINT, 1, "l")
        else:
            f = max(0.02, seg(u, 0.0, 0.5))
            m = n[:, 0] <= n[-1, 0] * f
            rail(a, t[m], n[m, 2], MINT, 15)
            if f < 1:
                dot(a, *t[m][-1], 19, WHITE)
            g = seg(u, 0.55, 0.75)
            if g > 0:
                line(a, t[tunnel], WHITE, 24, g)
                line(a, t[tunnel], MINT, 12, g, halo=False)
                if u > 0.75:
                    dot(a, *cut(t[tunnel], 0, seg(u, 0.75, 1.05))[-1], 19, WHITE)
            tag(a, 60, 800, "1967年", 130, MINT, seg(u, 0.1, 0.22), "l")
            tag(a, 60, 915, "新潟へ向かう線", 64, MINT, seg(u, 0.18, 0.3), "l")
            tag(a, 600, 330, "長いトンネル", 84, WHITE, seg(u, 0.6, 0.72))
        dot(a, *s, 14, WHITE)
        dot(a, *e, 14, WHITE)
        tag(a, s[0] - 30, s[1] + 30, "水上駅", 68, WHITE, 1, "r")
        tag(a, e[0] + 30, e[1] - 40, "越後中里駅", 68, WHITE, 1, "l")
        return a
    if j == 2:
        a = blank()
        k = 850 / 13.5
        for y, km, c, w, t0 in ((330, 13.5, MINT, "新しいトンネル", 0.0), (760, 9.7, ICE, "古いトンネル", 0.3)):
            q = seg(u, t0 + 0.02, t0 + 0.24)
            tag(a, 60, y - 195, w, 62, c, 1, "l")
            tag(a, 940, y - 200, f"{km * q:.1f}km", 104, c, 1, "r")
            box(a, 70, y - 120, 940, y + 85, LAND)
            box(a, 70, y - 85, 70 + km * k * q, y + 60, c)
            if q > 0:
                box(a, 70, y - 70, 70 + km * k * q - 8, y + 60, BG)
            f = (u - 0.55) / 0.45
            if f > 0:
                x = 245 + min(f * 510, km * k - 350)
                train(a, x, y + 55, 0, 0.95, c)
        line(a, [(70, 940), (920, 940)], GREY, 5, halo=False)
        for km in (0, 5, 10):
            line(a, [(70 + km * k, 925), (70 + km * k, 955)], GREY, 5, halo=False)
            tag(a, 85 + km * k, 1005, f"{km}km", 46, GREY)
        return a
    if j == 3:
        a = blank()
        x0, x1 = 60, 940
        at = lambda v: np.array([(x0 + x * (x1 - x0), 880 - (z - 480) * 2.45) for x, z in v])  # noqa: E731
        ground = at([(0, 487), (0.1, 520), (0.2, 590), (0.3, 668), (0.38, 722), (0.45, 712), (0.52, 748), (0.6, 706), (0.7, 640), (0.8, 580), (0.9, 520), (1, 479)])
        old = at([(0, 487), (0.12, 545), (0.16, 571), (0.24, 615), (0.3, 652), (0.5, 665), (0.7, 606), (0.8, 549), (0.88, 502), (1, 479)])
        new = at([(0, 487), (0.12, 530), (0.5, 600), (0.88, 505), (1, 479)])
        poly(a, np.vstack([[x0, 900], ground, [x1, 900]]), LAND)
        line(a, ground, EDGE, 6, halo=False)
        f, g = max(0.02, seg(u, 0.0, 0.35)), seg(u, 0.35, 0.7)
        line(a, old, ICE, 13, f)
        for (x, z), t0 in (((0.2, 593), 0.1), ((0.84, 526), 0.26)):
            c = at([(x, z)])[0]
            q = seg(u, t0, t0 + 0.08)
            if q > 0:
                cv2.ellipse(a, tuple(np.round(c).astype(int).tolist()), (int(48 * q), int(20 * q)), -18 if x < 0.5 else 18, 0, 360, rgb(ICE), 9, cv2.LINE_AA)
        line(a, new, MINT, 15, g)
        if g > 0:
            dot(a, *cut(new, 0, g if g < 1 else seg(u, 0.7, 1.05))[-1], 18, WHITE)
        tag(a, 60, 85, "古い線は高い所から", 66, ICE, seg(u, 0.05, 0.15), "l")
        tag(a, 60, 185, "新しい線は低い所から", 66, MINT, seg(u, 0.38, 0.48), "l")
        tag(a, 500, 385, "約665m", 66, ICE, seg(u, 0.18, 0.28))
        tag(a, 500, 672, "約600m", 66, MINT, seg(u, 0.52, 0.62))
        tag(a, 60, 950, "水上駅", 56, WHITE, 1, "l")
        tag(a, 940, 950, "越後中里駅", 56, WHITE, 1, "r")
        tag(a, 500, 1030, "簡略化した模式図", 44, GREY)
        return a
    if j == 4:
        cam = drift(fit(138.977, 36.7935, 138.9985, 36.8235, (90, 60, 920, 1010)), u, 0.05)
        a = shot("loop", cam)
        m, w = (r[:, 0] > 1.5) & (r[:, 0] < 9), (n[:, 0] > 1.5) & (n[:, 0] < 9)
        p, t = xy(cam, r[m, 3:5]), xy(cam, n[w, 3:5])
        rail(a, t, n[w, 2], MINT, 12)
        rail(a, p, r[m, 2], ICE, 15)
        k = 7.7 - 4.5 * (0.06 + 0.9 * u)  # 東京行きは、上から下へ輪を回る
        for d in (0, 0.13, 0.26):
            dot(a, *cut(p, 0, (k + d - 1.5) / 7.5)[-1], 20, WHITE)
        for f in ((u * 0.9) % 1,):
            for d in (0, 0.02, 0.04):
                dot(a, *cut(t, 0, max(0, f - d))[-1], 14, MINT)
        tag(a, 60, 110, "東京行き", 100, ICE, 1, "l")
        tag(a, 60, 215, "輪を回る", 72, WHITE, seg(u, 0.3, 0.42), "l")
        tag(a, 940, 870, "新潟行き", 84, MINT, seg(u, 0.1, 0.2), "r")
        tag(a, 940, 965, "輪を通らない", 66, WHITE, seg(u, 0.5, 0.62), "r")
        return a
    a = blank()
    k = 30
    rows = [("1931年 上越線", 9.7, ICE), ("1967年 上越線", 13.5, MINT), ("上越新幹線", None, CORAL)]
    for i, (w, km, c) in enumerate(rows):
        y = 230 + 300 * i
        tag(a, 60, y - 95, w, 72, c, 1, "l")
        if km:
            q = seg(u, -0.05 + 0.08 * i, 0.2 + 0.08 * i)
            box(a, 70, y - 45, 70 + km * k * q, y + 55, c)
            tag(a, 85 + km * k * q, y + 5, f"{km}km", 88, c, seg(u, 0.05, 0.15), "l")
        else:  # 長さは見せない。先はぼかして、枠の外へ伸ばす
            q = 0.12 + 0.88 * seg(u, 0.3, 0.7)
            x = 70 + 1010 * q
            box(a, 70, y - 45, min(x, 1080), y + 55, c)
            a[y - 45 : y + 55, 430:] = np.round(
                a[y - 45 : y + 55, 430:] * (z := np.linspace(1, 0.1, 650)[None, :, None]) + np.array(rgb(BG)) * (1 - z)
            )
            if u > 0.45:
                train(a, 240 + 520 * (u - 0.45) / 0.55, y + 48, 0, 0.8, WHITE)
            tag(a, 940, y + 138 + 7 * math.sin(u * 18), "？km", 150, c, seg(u, 0.35, 0.5), "r")
    return a


def straightest(j, u):
    ok = between("東北", "大宮", "郡山")
    st = tracks()["東北"]["st"]
    tips = [st["大宮"][:2], st["郡山"][:2]]
    region = fit(139.2, 35.75, 140.9, 37.55, (90, 270, 920, 980))
    if j == 0:
        cam = drift(fit(130.0, 31.6, 142.0, 41.9, (70, 100, 940, 1010)), u, 0.06)
        a = shot("japan", cam)
        for n in ENDS:
            line(a, xy(cam, between(n, *ENDS[n])), mix(ICE, BG, 0.5), 9)
        line(a, xy(cam, ok), MINT, 17)
        dot(a, *cut(xy(cam, ok), 0, (u * 2.2) % 1)[-1], 13, WHITE)
        tag(a, 60, 130, "まっすぐ", 110, WHITE, 1, "l")
        tag(a, 60, 250, "東北新幹線", 84, MINT, 1, "l")
        ask(a, 330, 460, 270, WHITE, 1, u)
        return a
    if j == 1:
        c0 = drift(fit(130.0, 31.6, 142.0, 41.9, (70, 100, 940, 1010)), 1, 0.06)
        cam = drift(move(c0, region, seg(u, 0, 0.32)), max(0, u - 0.32), 0.05)
        q = seg(u, 0.12, 0.3)
        a = shot("japan", cam)
        if q > 0:
            a = cv2.addWeighted(shot("tohoku", cam), q, a, 1 - q, 0)
        for n in ENDS:
            line(a, xy(cam, between(n, *ENDS[n])), mix(ICE, BG, 0.5 * q), 10)
        p, e = xy(cam, ok), xy(cam, tips)
        line(a, p, MINT, 18, max(0.02, seg(u, 0.05, 0.3)))
        line(a, e, WHITE, 7, seg(u, 0.5, 0.8), DASH, False)
        for (x, y), s, dy in zip(e, ("大宮", "郡山"), (30, -10)):
            if q > 0:
                dot(a, x, y, 17, WHITE)
                tag(a, min(x + 40, 760), y + dy, s, 92, MINT, seg(u, 0.24, 0.34), "l")
        if u > 0.35:
            dot(a, *cut(p, 0, (u - 0.35) * 1.5 % 1)[-1], 14, WHITE)
        tag(a, 60, 100, "東北新幹線", 92, MINT, seg(u, 0.15, 0.28), "l")
        tag(a, 60, 200, "150km以上の区間で1位", 54, WHITE, seg(u, 0.35, 0.48), "l")
        return a
    if j == 2:
        cam = drift(move(drift(region, 0.68, 0.05), fit(139.2, 35.85, 140.8, 37.45, (90, 70, 620, 740)), seg(u, 0, 0.2)), u, 0.03)
        a = shot("tohoku", cam)
        p, e = xy(cam, ok), xy(cam, tips)
        q = seg(u, 0.1, 0.48)
        line(a, p, MINT, 14, q)
        line(a, e, WHITE, 7, q, DASH, False)
        for (x, y), s in zip(e, ("大宮", "郡山")):
            dot(a, x, y, 14, WHITE)
            tag(a, x + 32, y, s, 60, WHITE, 1, "l")
        if u > 0.5:
            dot(a, *cut(p, 0, seg(u, 0.5, 1.02))[-1], 17, WHITE)
        bars(a, u, 179, 183, MINT)
        return a
    if j == 3:
        a = blank()
        k0 = 800 / 182.92
        z = 1 + 17 * seg(u, 0.38, 0.62)  # 2 本の帯の先へ寄る
        tip = 870 - 230 * seg(u, 0.38, 0.62)
        q = seg(u, 0.0, 0.3)
        end = tip + (182.92 - 179.45) / 2 * k0 * (z - 1)
        x = lambda km: end - (182.92 - km) * k0 * z  # noqa: E731
        for y, km, c, w in ((420, 179.45, WHITE, "まっすぐ"), (620, 182.92, MINT, "線路")):
            box(a, max(0, x(0)), y - 70, max(0, x(0)) + (x(km) - max(0, x(0))) * max(q, 0.02), y + 70, c)
            tag(a, 60, y - 110 if y < 500 else y + 115, w, 68, c, 1, "l")
        g = seg(u, 0.6, 0.72)
        if g > 0:
            xa, xb = x(179.45), x(182.92)
            box(a, xa, 350, xa + (xb - xa) * g, 490, CORAL, 0.9)
            for v in (xa, xb):
                line(a, [(v, 320), (v, 720)], CORAL, 6, g, (16, 12))
        tag(a, 60, 150, "差は約4km", 130, CORAL, seg(u, 0.3, 0.42), "l")
        f = seg(u, 0.68, 0.95)  # 100 個のうち 2 個
        if f > 0:
            for i in range(50):
                if i / 50 <= f:
                    for m in (0, 1):
                        box(a, 60 + 17.8 * i, 870 + 40 * m, 60 + 17.8 * i + 13, 900 + 40 * m, CORAL if i == 49 else MINT)
        tag(a, 60, 990, "差は、わずか約2%", 66, CORAL, seg(u, 0.72, 0.84), "l")
        return a
    if j == 4:
        km = tracks()["東北"]["track"]
        q = 0.03 + 0.94 * seg(u, 0, 1)
        lat = np.interp(np.clip([q - 0.06, q, q + 0.06], 0, 1).mean(), np.linspace(0, 1, len(ok)), ok[:, 1])
        lon = np.interp(lat, ok[:, 1], ok[:, 0])
        cam = np.array([139.9 + 0.35 * (lon - 139.9), merc(lat), 1000.0, 360, 620])
        a = shot("tohoku", cam)
        line(a, xy(cam, km[:, :2]), mix(MINT, BG, 0.5), 14)
        p = xy(cam, ok)
        line(a, p, MINT, 18, q)
        for s in ("大宮", "小山", "宇都宮", "那須塩原", "新白河", "郡山"):
            x, y = xy(cam, st[s][:2])
            if 230 < y < 1000:
                dot(a, x, y, 15, WHITE)
                tag(a, x + 40, y, s, 68, WHITE, 1, "l")
        dot(a, *cut(p, 0, q)[-1], 22, WHITE)
        tag(a, 60, 100, "▲ 北へ", 100, MINT, 1, "l")
        x, y = xy(cam, (139.62, 36.22))
        if 250 < y < 960:
            tag(a, 940, y, "関東平野", 92, HIGH, min(1, (y - 250) / 60, (960 - y) / 60), "r")
        return a
    cam = drift(fit(135.3, 34.2, 139.95, 36.2, (90, 280, 920, 860)), u, 0.05)
    a = shot("tokai", cam)
    p = xy(cam, between("東海道", "東京", "新大阪"))
    e = xy(cam, [tracks()["東海道"]["st"][s][:2] for s in ("東京", "新大阪")])
    f = seg(u, 0.35, 0.6)
    poly(a, np.vstack([p, e[::-1]]), CORAL, (0.4 + 0.12 * math.sin(u * 20)) * f)
    line(a, p, ICE, 14)
    line(a, e, WHITE, 8, seg(u, 0.05, 0.35), DASH)
    dot(a, *cut(p, 0, (0.05 + u * 1.2) % 1)[-1], 17, WHITE)
    for (x, y), s, dx, dy in zip(e, ("東京", "新大阪"), (-10, 40), (-62, 64)):
        dot(a, x, y, 14, WHITE)
        tag(a, x + dx, y + dy, s, 64)
    tag(a, 500, 150 + 7 * math.sin(u * 18), "＋？km", 190, CORAL, seg(u, 0.25, 0.4))
    tag(a, 500, 960, "点線はまっすぐ", 56, WHITE, seg(u, 0.1, 0.2))
    return a


TEDAKO = (127.741861, 26.241778)
YUI = np.array([
    (127.652214, 26.206515), (127.660348, 26.193289), (127.666853, 26.196455), (127.675252, 26.200714),
    (127.678344, 26.205927), (127.675515, 26.211910), (127.679343, 26.214446), (127.684328, 26.219245),
    (127.692550, 26.217248), (127.695736, 26.216737), (127.698391, 26.222701), (127.703079, 26.230919),
    (127.710003, 26.227548), (127.719039, 26.224663), (127.725492, 26.219191), (127.729167, 26.227222),
    (127.728333, 26.236667), (127.732278, 26.243889), TEDAKO,
])  # fmt: skip


@lru_cache(1)
def centre():
    """沖縄市の中で人口の多い 1 km メッシュ (駅から 11〜14 km) と、駅からの距離。"""
    m = mesh()
    m = m[(m.pref == 47) & (m["pop"] >= 7000) & (m.dist_km >= 11) & (m.dist_km <= 14)]
    p = m[["lon", "lat"]].to_numpy()
    shape = max(cities()["沖縄市"], key=len).astype(np.float32)
    ok = [cv2.pointPolygonTest(shape, (float(x), float(y)), False) >= 0 for x, y in p]
    assert sum(ok) >= 4
    return p[ok], m.dist_km.to_numpy()[ok]


def okinawa(j, u):
    isle = fit(127.64, 26.17, 127.98, 26.46, (90, 160, 930, 980))
    if j == 0:
        a = blank()
        tag(a, 60, 110, "人口 14万人", 120, CORAL, 1, "l")
        for i in range(14):
            x, y = 125 + 125 * (i % 7), 330 + 200 * (i // 7)
            hop = 16 * max(0, math.sin(u * 14 - i * 0.5))
            person(a, x, y - hop, 2.5, CORAL)
        tag(a, 60, 660, "1人が1万人", 60, GREY, 1, "l")
        tag(a, 60, 860, "駅", 170, ICE, 1, "l")
        q = seg(u, 0.18, 0.32)
        tag(a, 250, 860, "0", 230, ICE, q, "l")
        ask(a, 760, 850, 330, WHITE, seg(u, 0.38, 0.5), u)
        return a
    if j == 1:
        far = fit(127.0, 25.6, 131.6, 33.4, (60, 60, 940, 1000))
        cam = drift(move(far, isle, seg(u, 0.05, 0.38)), max(0, u - 0.38), 0.05)
        q = seg(u, 0.1, 0.2)
        a = shot("pacific", cam)
        if q > 0:
            a = cv2.addWeighted(shot("okinawa", cam), q, a, 1 - q, 0)
        on_land(a, cam, "沖縄市", CORAL, 0.85)
        x, y = xy(cam, (127.8057, 26.3344))
        ring(a, x, y, 60 + 170 * ((u * 2) % 1), mix(CORAL, LAND, (u * 2) % 1), 7)
        tag(a, 60, 80, "沖縄県", 72, WHITE, seg(u, 0.05, 0.15), "l")
        tag(a, 60, 195, "沖縄市", 160, CORAL, seg(u, 0.1, 0.22), "l")
        f = seg(u, 0.2, 0.5)
        if f > 0:
            tag(a, 940, 870, f"{142752 * f:,.0f}人", 92, WHITE, 1, "r")
        g = seg(u, 0.55, 0.7)
        if g > 0:
            specks(a, xy(cam, YUI), ICE, 9, g)
        tag(a, 940, 990, "市の中の駅 0", 76, ICE, g, "r")
        return a
    cam = drift(isle, u + j - 2, 0.03)
    if j in (2, 3):
        a = shot("okinawa", cam)
        on_land(a, cam, "沖縄市", CORAL, 0.8 if j == 2 else 0.45)
        p, s = xy(cam, YUI), xy(cam, TEDAKO)
        q = max(0.03, seg(u, 0.0, 0.42)) if j == 2 else 1
        line(a, p, ICE, 12, q)
        for i, v in enumerate(p):
            if i / 18 <= q:
                dot(a, *v, 9, ICE, 4)
        x, y = xy(cam, (127.8057, 26.3344))
        if j == 2:
            tag(a, 60, 100, "ゆいレール", 92, ICE, 1, "l")
            g = seg(u, 0.4, 0.52)
            if g > 0:
                ring(a, *s, 30 + 45 * ((u * 4) % 1), WHITE, 7)
                dot(a, *s, 20, WHITE)
            tag(a, s[0] + 50, s[1] + 40, "てだこ浦西駅", 76, WHITE, g, "l")
            tag(a, x + 10, y - 190, "沖縄市", 84, CORAL)
            line(a, [s, (x, y)], CORAL, 8, seg(u, 0.62, 0.95), DASH)
        else:
            m, d = centre()
            for i, km in enumerate((11, 14)):
                g = seg(u, 0.02 + 0.1 * i, 0.36 + 0.1 * i)
                if g > 0:
                    line(a, xy(cam, around(TEDAKO, max(0.5, km * g))), WHITE, 6, 1, (18, 14), False)
            for i, c in enumerate(xy(cam, m)):
                g = seg(u, 0.45 + 0.05 * i, 0.6 + 0.05 * i)
                if g > 0:
                    line(a, [s, c], CORAL, 7, g)
                    if g == 1:
                        dot(a, *c, 15 + 3 * math.sin(u * 30 + i), CORAL)
            dot(a, *s, 20, WHITE)
            tag(a, s[0] + 50, s[1] + 40, "てだこ浦西駅", 66, WHITE, 1, "l")
            tag(a, 60, 105, "11〜14km", 160, CORAL, seg(u, 0.25, 0.4), "l")
            tag(a, 60, 225, "直線の距離", 60, WHITE, seg(u, 0.35, 0.48), "l")
        return a
    if j == 4:
        a = blank()
        tag(a, 60, 80, "駅のない市の人口", 72, WHITE, 1, "l")
        rows = (("沖縄市", "沖縄県", 142752), ("うるま市", "沖縄県", 125303), ("鹿屋市", "鹿児島県", 101096))
        for i, (n, pref, v) in enumerate(rows):
            y = 330 + 290 * i
            q = max(0.02, seg(u, 0.0, 0.2)) if i == 0 else seg(u, 0.05 + 0.2 * i, 0.27 + 0.2 * i)
            c = CORAL if i == 0 else mix(CORAL, WHITE, 0.25)
            tag(a, 60, y - 105, f"{i + 1}位 {n}", 84, c, min(1, q * 3), "l")
            tag(a, 940, y - 105, pref, 56, GREY, min(1, q * 3), "r")
            box(a, 60, y - 45, 60 + 870 * v / 142752 * q, y + 65, c)
            if q > 0.35:
                im = Image.fromarray(a[y - 45 : y + 65, 60:560])
                ImageDraw.Draw(im).text((24, 54), f"{v * q:,.0f}人", fill=BG, font=font(76), anchor="lm")
                a[y - 45 : y + 65, 60:560] = np.array(im)
            if u > 0.7:  # 帯の上を人が歩く
                person(a, 480 + ((u - 0.7) * 700 + 90 * i) % (870 * v / 142752 - 460), y + 22, 1.2, BG)
        return a
    a = blank()
    y0 = 800
    q = 0.35 + 0.65 * seg(u, 0.05, 0.75)
    hx, sx = 480 - 310 * q, 520 + 300 * q
    line(a, [(0, y0 + 6), (1080, y0 + 6)], GREY, 10, halo=False)
    for k in range(-6, 16):  # 道の刻みが流れる
        x = 90 * k + 90 * ((u * 5) % 1)
        line(a, [(x, y0 + 60), (x + 40, y0 + 60)], DIM, 8, halo=False)
    poly(a, [(hx - 100, y0), (hx - 100, y0 - 130), (hx + 100, y0 - 130), (hx + 100, y0)], CORAL)
    poly(a, [(hx - 135, y0 - 125), (hx, y0 - 250), (hx + 135, y0 - 125)], CORAL)
    box(a, hx - 28, y0 - 85, hx + 28, y0, BG)
    box(a, sx - 120, y0 - 40, sx + 120, y0, ICE)
    box(a, sx - 110, y0 - 230, sx + 110, y0 - 200, ICE)
    for d in (-90, 90):
        box(a, sx + d - 9, y0 - 210, sx + d + 9, y0 - 30, ICE)
    tag(a, hx, y0 - 310, "家", 92, CORAL)
    tag(a, sx, y0 - 300, "駅", 92, ICE)
    if u > 0.2:
        person(a, hx + 150 + (sx - hx - 300) * ((u - 0.2) * 1.25 % 1), y0 - 34, 1.6, WHITE)
    line(a, [(hx, y0 + 130), (sx, y0 + 130)], WHITE, 9)
    for x in (hx, sx):
        line(a, [(x, y0 + 105), (x, y0 + 155)], WHITE, 9)
    tag(a, 500, 220 + 8 * math.sin(u * 18), "？km", 250, WHITE)
    tag(a, 500, 1010, "模式図", 46, GREY)
    return a


def scene(name, j, u):
    draw = {
        "hokuriku-detour": hokuriku, "loop-line": loop_line, "sekigahara": sekigahara, "route12": route12,
        "ogasawara": ogasawara, "total-594": total, "tokyo-no-station": no_station, "new-line": new_line,
        "straightest": straightest, "okinawa-city": okinawa,
    }[name]  # fmt: skip
    return Image.fromarray(draw(j, u))
