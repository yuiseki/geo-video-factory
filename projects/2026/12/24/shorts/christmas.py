"""クリスマスの 6 本の場面。scene(作品, 台詞の番号 0〜5, 台詞の中の進み 0〜1) が 1080x1080 の RGB を返す。

地図の下絵とサンタの道の下絵は、初めて使うときに 1 度だけ作り、out/christmas-base/ に置く。
"""

from functools import lru_cache
import csv
from datetime import datetime, timedelta
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from zoneinfo import ZoneInfo
from design import BG, CORAL, ICE, MINT, WHITE, ease, font

DEC = Path("../..")
CACHE = Path("../../../../../tmp/.cache")
TILES = DEC / "15/white-christmas-odds/opening/.cache"
MARBLE = CACHE / "santa-body/earth_bluemarble_4096.jpg"
ROUTE = CACHE / "santa-route/route.csv"
N03 = CACHE / "enclaves-of-japan/n03"
ICON = CACHE / "irasutoya"
STORE = Path("out/christmas-base")
ZONES = Path("/usr/share/zoneinfo")
GRAY = "#8f8d99"
SOIL = "#3b3a40"
STONE = "#c9c7cf"

JMA = "気象庁「過去の気象データ検索」を加工して作成"
LAND = "地図：国土数値情報、国土地理院、NASA を加工"
KIDS = "子ども：令和2年国勢調査 1kmメッシュ (総務省統計局)"
SLED = "絵：いらすとや"
ROAD = "道：ほぼ最短の道を計算　人口：国勢調査2020　" + SLED
TZ = "時刻：IANA Time Zone Database 2026f"
GLOBE = "　地図：NASA Blue Marble を加工"

MAP_TEXT = """陸の形：国土交通省 国土数値情報 (行政区域) を加工
地形の陰影：国土地理院 地理院タイル (陰影起伏図) を加工 https://maps.gsi.go.jp/development/ichiran.html
日本のまわりの陸：NASA Blue Marble を加工"""
SANTA_TEXT = """子ども：総務省統計局「令和2年国勢調査」1kmメッシュ (0〜14歳人口) を加工
サンタの道：127,058マスを巡回セールスマン問題の解き方 (LKH) でつないだ計算 (地理動画工場)
イラスト：いらすとや"""
TZ_TEXT = """時刻：IANA Time Zone Database 2026f を加工 https://www.iana.org/time-zones
地図：NASA Blue Marble を加工 https://visibleearth.nasa.gov/collection/1484/blue-marble"""

META = {
    "fukuoka-snow": dict(
        sub="東京と福岡のクリスマス",
        head="雪が降るのは？",
        credits=[LAND, JMA, JMA, "模式図　" + LAND, "模式図　" + LAND, LAND],
        description=f"""12月24日か25日に雪が観測された年の割合を、東京と福岡で比べました。1961〜2025年の記録のうち、天気概況がそろっている59年 (1967〜2025年) で数えると、福岡は16回で27%、東京は3回で5%です。
「降る」は、24日か25日の天気概況に「雪」か「みぞれ」がある、または降雪が1cm以上ある、という意味です。雪が積もった割合ではありません。
風と雪雲の動き、山の印は模式図です。
出典・素材
気象データ：気象庁「過去の気象データ検索」の日別値を加工して作成 https://www.data.jma.go.jp/stats/etrn/
{MAP_TEXT}""",
    ),
    "tokyo-1918": dict(
        sub="東京のクリスマスの積雪",
        head="115年で何回？",
        credits=[JMA, JMA, JMA, "模式図　資料：気象庁　" + LAND, "模式図　資料：気象庁", LAND],
        description=f"""東京と札幌で、12月25日に1cm以上の積雪があった年を数えました。東京は、1900〜2025年のうち、積雪の記録が欠けている1905〜1915年を除いた115年で、1918年の1回だけです。札幌は1890〜2025年の136年間、毎年です。
積雪は、その日のうちの最も深い値です。低気圧の動きと、冬の風と山の断面は模式図です。
出典・素材
気象データ：気象庁「過去の気象データ検索」の日別値を加工して作成 https://www.data.jma.go.jp/stats/etrn/
東京の雪の仕組み：気象庁 東京管区気象台「南岸低気圧による大雪の仕組みと予報の難しさ」 https://www.data.jma.go.jp/tokyo/shosai/chiiki/tokyo-kishou/ooyuki-nangan/nangan-kadai-shikumi.html
{MAP_TEXT}""",
    ),
    "one-night": dict(
        sub="日本の子ども1,496万人",
        head="一晩で間に合う？",
        credits=["子ども：国勢調査2020 1kmメッシュ　" + SLED, "計算：地理動画工場　" + SLED, ROAD]
        + ["計算：地理動画工場", KIDS, ROAD],
        description=f"""子ども (0〜14歳) のいる1km四方のマス127,058個を1本の道でつなぎ、サンタが夜の12時間 (夕方6時から朝6時) で回るために要る速さを計算しました。道は約19万7千km、速さは時速約16,400kmで、音の速さ (時速約1,225km) の約13倍です。子ども1人あたりは2.9ミリ秒です。
道は計算で求めたほぼ最短の道で、最短だという証明はしていません。マスの中心から中心へ飛んだ長さで、1軒ずつ回れば、もっと長くなります。人数が秘匿されたマスは除きました。
出典・素材
{SANTA_TEXT}
{MAP_TEXT}""",
    ),
    "pacific-leap": dict(
        sub="日本を回るサンタの道",
        head="太平洋のどこへ？",
        credits=[ROAD, ROAD, "子ども：国勢調査2020 1kmメッシュ　" + SLED, "資料：小笠原村　航路は模式図", ROAD, ROAD],
        description=f"""子ども (0〜14歳) のいる1km四方のマス127,058個を、ほぼ最短の道でつなぐと、道は大東島から小笠原の母島へ、1,083km飛びます。小笠原諸島には、子どものいるマスが8個、子どもが416人います。
道は計算で求めたほぼ最短の道で、最短だという証明はしていません。人数が秘匿されたマスは除きました。マスの印は、見えるように実際より大きく描いています。船の航路の線は模式図です。
出典・素材
{SANTA_TEXT}
船と空港：小笠原村「交通と通信」 https://www.vill.ogasawara.tokyo.jp/communication/
{MAP_TEXT}""",
    ),
    "three-dates": dict(
        sub="2026年12月25日 夜7時",
        head="地球の日付は？",
        credits=[TZ + GLOBE] * 4 + [TZ, TZ + GLOBE],
        description=f"""「今夜」は、2026年12月25日です。日本時間の夜7時から8時までの1時間、地球には24日、25日、26日の3つの日付が並びます。夜7時の時点で、米領サモアのパゴパゴは24日の夜11時、東京は25日の夜7時、キリティマティ島は26日の午前0時です。
点は、時刻のデータの代表地点418か所です。人が住む場所をすべて数えた物ではありません。
出典・素材
{TZ_TEXT}""",
    ),
    "hours-49": dict(
        sub="地球の12月25日",
        head="24時間で終わらない",
        credits=[TZ + GLOBE] + [TZ] * 5,
        description=f"""2026年に、地球のどこかで暮らしの暦が12月25日である時間を、時刻のデータの代表地点418か所で数えました。日本時間の12月24日 夜7時にキリティマティ島で始まり、12月26日 夜8時に米領サモアのパゴパゴ、ニウエ、ミッドウェーで終わる、49時間です。
数えたのは暦の日付で、行事やお祝いの時間ではありません。代表地点は、人が住む場所をすべて数えた物ではありません。
出典・素材
{TZ_TEXT}""",
    ),
}


# ---- 描く道具


def go(u, a, b):
    """進み u が a から b へ動く間に 0 から 1 へ、なめらかに。"""
    return ease((u - a) / (b - a))


def lin(u, a, b):
    return max(0.0, min(1.0, (u - a) / (b - a)))


def mix(a, b, t):
    return a + (b - a) * t


def rgb(c, a=1.0):
    return tuple(int(c[i : i + 2], 16) for i in (1, 3, 5)) + (round(255 * max(0, min(1, a))),)


class Pic:
    """図形は 2 倍の台紙に描いて縮め、字と絵は縮めたあとに載せる。座標は 1080 のまま。"""

    def __init__(self, base=None):
        self.im = base or Image.new("RGB", (2160, 2160), BG)
        self.d = ImageDraw.Draw(self.im, "RGBA")
        self.after = []

    def line(self, ps, c, w=6, a=1.0):
        ps = [(2 * x, 2 * y) for x, y in ps]
        if a > 0.01 and len(ps) > 1:
            self.d.line(ps, rgb(c, a), round(2 * w), joint="curve")

    def poly(self, ps, c, a=1.0):
        if a > 0.01:
            self.d.polygon([(2 * x, 2 * y) for x, y in ps], rgb(c, a))

    def dot(self, x, y, r, c, a=1.0):
        if a > 0.01 and r > 0:
            self.d.ellipse([2 * v for v in (x - r, y - r, x + r, y + r)], rgb(c, a))

    def ring(self, x, y, r, c, w=5, a=1.0):
        if a > 0.01 and r > 1:
            box = [2 * v for v in (x - r, y - r, x + r, y + r)]
            self.d.ellipse(box, outline=rgb(c, a), width=round(2 * w))

    def box(self, x0, y0, x1, y1, c, a=1.0, r=0, edge=None, w=4):
        if a > 0.01 and x1 > x0 and y1 > y0:
            self.d.rounded_rectangle(
                [2 * v for v in (x0, y0, x1, y1)],
                2 * r,
                rgb(c, a) if c else None,
                rgb(edge, a) if edge else None,
                round(2 * w),
            )

    def arrow(self, p, q, c, w=10, a=1.0):
        (x0, y0), (x1, y1) = p, q
        n = math.hypot(x1 - x0, y1 - y0)
        if n < 4 or a <= 0.01:
            return
        ux, uy = (x1 - x0) / n, (y1 - y0) / n
        h = min(3.2 * w, n)
        bx, by = x1 - ux * h, y1 - uy * h
        self.line([p, (bx, by)], c, w, a)
        s = 1.7 * w
        self.poly([(x1, y1), (bx - uy * s, by + ux * s), (bx + uy * s, by - ux * s)], c, a)

    def t(self, x, y, msg, size=52, c=WHITE, a=1.0, anchor="mm"):
        if a > 0.01:
            self.after.append(("t", x, y, msg, round(size), c, a, anchor))

    def tag(self, x, y, msg, size=52, c=WHITE, a=1.0, edge=None):
        """地の色の札に字を載せる。a は現れる度合いで、少し大きくなりながら出る。"""
        if a <= 0.01:
            return
        z = size * (0.75 + 0.25 * a)
        w = font(round(z)).getlength(msg) / 2 + 20
        self.after.append(("b", x - w, y - z * 0.72, x + w, y + z * 0.72, a, edge))
        self.t(x, y, msg, z, c, a)

    def put(self, pic, x, y, a=1.0):
        if a > 0.01:
            self.after.append(("p", pic, x, y, a))

    def done(self):
        im = self.im.reduce(2)
        d = ImageDraw.Draw(im, "RGBA")
        for kind, *v in self.after:
            if kind == "t":
                x, y, msg, size, c, a, anchor = v
                d.text((x, y), msg, rgb(c, a), font(size), anchor, stroke_width=0 if c == BG else 4, stroke_fill=rgb(BG, a))
            elif kind == "b":
                x0, y0, x1, y1, a, edge = v
                d.rounded_rectangle((x0, y0, x1, y1), 14, rgb(BG, 0.9 * a), rgb(edge, a) if edge else None, 4)
            else:
                pic, x, y, a = v
                m = pic.getchannel("A")
                if a < 0.99:
                    m = m.point(lambda s: int(s * a))
                im.paste(pic, (round(x - pic.width / 2), round(y - pic.height / 2)), m)
        return im


@lru_cache(20)
def santa(w):
    im = Image.open(ICON / "christmas_santa_sori.png").convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox()).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return im.resize((w, round(w * im.height / im.width)), Image.Resampling.LANCZOS)


def snow(p, u, n=60, box=(0, 0, 1080, 1080), a=0.8, size=6, seconds=5):
    """box の中を降る雪。u は台詞の中の進み。"""
    x0, y0, x1, y1 = box
    for i in range(n):
        v = 130 + 90 * ((i * 0.377) % 1)
        y = (i * 0.618 * (y1 - y0) + v * u * seconds) % (y1 - y0)
        x = ((i * 0.7548 * (x1 - x0)) + 14 * math.sin(u * 9 + i)) % (x1 - x0)
        edge = min(1, y / 40 + 0.05, (y1 - y0 - y) / 40 + 0.05)
        p.dot(x0 + x, y0 + y, size * (0.6 + 0.5 * ((i * 0.21) % 1)), WHITE, a * edge)


def cloud(p, x, y, s, c=ICE, a=0.85):
    for dx, dy, r in ((-0.9, 0.15, 0.55), (0, -0.2, 0.8), (0.85, 0.12, 0.6), (0.1, 0.3, 0.6)):
        p.dot(x + dx * s, y + dy * s, r * s, c, a)


# ---- 日本の地図


@lru_cache(1)
def rings():
    """国土数値情報の市区町村の外周を粗くした点の列。"""
    f = STORE / "land.npz"
    if not f.exists():
        from shapely.geometry import shape

        out = []
        for g in sorted(N03.glob("N03-21_*_210101.geojson")):
            for ft in json.loads(g.read_text())["features"]:
                s = shape(ft["geometry"])
                far = s.bounds[0] > 141.5 and s.bounds[3] < 28
                for q in getattr(s, "geoms", [s]):
                    if q.area < (1e-7 if far else 2e-6):
                        continue
                    q = q.simplify(0.0003 if far else 0.002)
                    if len(q.exterior.coords) > 3:
                        out.append(np.asarray(q.exterior.coords)[:, :2])
        STORE.mkdir(parents=True, exist_ok=True)
        np.savez(f, xy=np.concatenate(out), n=[len(r) for r in out])
    z = np.load(f)
    return np.split(z["xy"], np.cumsum(z["n"])[:-1])


def shade(name, lon, lat):
    """地理院の陰影起伏図を経度と緯度の格子で読む。範囲の外は nan。"""
    m = json.loads((TILES / f"{name}.json").read_text())
    src = np.asarray(Image.open(TILES / name).convert("L"), np.float32) / 255
    n = 256 * 2 ** m["z"]
    x = (lon + 180) / 360 * n - m["px0"]
    y = (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n - m["py0"]
    ok = (x >= 0) & (x < src.shape[1] - 1)
    ko = (y >= 0) & (y < src.shape[0] - 1)
    out = src[np.clip(y, 0, src.shape[0] - 1).astype(int)[:, None], np.clip(x, 0, src.shape[1] - 1).astype(int)]
    return np.where(ko[:, None] & ok[None, :], out, np.nan)


def marble_land(b, lon0, lon1, lat0, lat1, size):
    """Blue Marble の色から陸らしさ (0〜1) を出す。"""
    k = b.width / 360
    im = b.resize(size, Image.Resampling.BICUBIC, ((lon0 + 180) * k, (90 - lat1) * k, (lon1 + 180) * k, (90 - lat0) * k))
    a = np.asarray(im, np.float32) / 255
    r, g, c = a[..., 0], a[..., 1], a[..., 2]
    return np.clip((a.mean(-1) - 0.10) * 3.8 + (r + g - 1.55 * c) * 1.4, 0, 1)


class Map:
    """経度を縮めた平らな地図。base は 1 度だけ作って out/ に置く。"""

    def __init__(self, key, lon0, lon1, lat0, lat1, ppd, lat_c):
        self.key, self.lon0, self.lon1, self.lat0, self.lat1 = key, lon0, lon1, lat0, lat1
        self.ppd, self.c = ppd, math.cos(math.radians(lat_c))
        self.size = (round((lon1 - lon0) * ppd), round((lat1 - lat0) * ppd / self.c))

    def px(self, lon, lat):
        return (lon - self.lon0) * self.ppd, (self.lat1 - lat) * self.ppd / self.c

    @lru_cache(4)
    def base(self, kids=False):
        f = STORE / f"{self.key}{'-kids' if kids else ''}.png"
        if not f.exists():
            STORE.mkdir(parents=True, exist_ok=True)
            (self.with_kids() if kids else self.ground()).save(f)
        return Image.open(f).convert("RGB")

    def ground(self):
        w, h = self.size
        mask = Image.new("L", self.size)
        d = ImageDraw.Draw(mask)
        for r in rings():
            x, y = self.px(r[:, 0], r[:, 1])
            if x.max() > 0 and x.min() < w and y.max() > 0 and y.min() < h:
                d.polygon(list(zip(x.tolist(), y.tolist())), 255, 255, 2)
        near = mask.resize((w // 8, h // 8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3))
        near = np.asarray(near.resize(self.size, Image.Resampling.BILINEAR), np.float32)[..., None] / 255
        m = np.asarray(mask.filter(ImageFilter.GaussianBlur(0.8)), np.float32)[..., None] / 255
        lon = self.lon0 + (np.arange(w) + 0.5) / self.ppd
        lat = self.lat1 - (np.arange(h) + 0.5) * self.c / self.ppd
        hill = shade("gsi_west_hill_z7.png", lon, lat)
        hill = np.where(np.isnan(hill), shade("gsi_japan_hill_z6.png", lon, lat), hill)
        hill = np.nan_to_num(hill, nan=0.85)[..., None]
        sea = np.array(rgb(BG)[:3], np.float32)
        if self.key == "ogasawara":  # 島だけを大きく見せる図。衛星画像と陰影では粗すぎる
            out = sea * (1 - m) + np.array([150, 147, 158], np.float32) * 0.62 * m
            return Image.fromarray(out.astype(np.uint8))
        far = marble_land(Image.open(MARBLE).convert("RGB"), self.lon0, self.lon1, self.lat0, self.lat1, self.size)
        far = np.clip(far * 2 - 0.6, 0, 1)[..., None] * (1 - near)
        out = sea + near * 7 + far * 20
        out = out * (1 - m) + np.array([158, 155, 168], np.float32) * (0.18 + 0.82 * hill**1.6) * m
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

    def with_kids(self):
        lon, lat, kids = route()
        x, y = self.px(lon, lat)
        w, h = self.size
        ok = (x > 0) & (x < w) & (y > 0) & (y < h)
        a = np.zeros((h, w), np.float32)
        np.maximum.at(a, (y[ok].astype(int), x[ok].astype(int)), 0.5 + 0.5 * np.minimum(1, np.log10(1 + kids[ok]) / 3))
        core = Image.fromarray((a * 255).astype(np.uint8))
        glow = np.asarray(core.filter(ImageFilter.GaussianBlur(2.2)), np.float32) / 255 * 4.2
        a = np.clip(np.maximum(np.asarray(core.filter(ImageFilter.MaxFilter(3)), np.float32) / 255, glow), 0, 1)[..., None]
        sea = np.array(rgb(BG)[:3], np.float32)
        base = sea + (np.asarray(self.base(), np.float32) - sea) * 0.6
        return Image.fromarray((base * (1 - a) + np.array(rgb(MINT)[:3], np.float32) * a).astype(np.uint8))

    def view(self, lon, lat, width, kids=False):
        """中心と横幅 (経度の度) で切り、(Pic, 経緯度から画面の座標への関数) を返す。"""
        x, y = self.px(lon, lat)
        r = width * self.ppd / 2
        assert x - r >= 0 and y - r >= 0 and x + r <= self.size[0] and y + r <= self.size[1], (self.key, lon, lat, width)
        im = self.base(kids).resize((2160, 2160), Image.Resampling.BICUBIC, (x - r, y - r, x + r, y + r))

        def at(lo, la):
            a, b = self.px(lo, la)
            return (a - x) * 540 / r + 540, (b - y) * 540 / r + 540

        return Pic(im), at


JAPAN = Map("japan", 120.6, 150, 23, 47, 104, 35)
WEST = Map("west", 126.6, 144, 28, 42, 190, 35)
OCEAN = Map("ocean", 122.5, 146, 20, 38, 200, 30)
OGA = Map("ogasawara", 141.55, 142.8, 26.32, 27.42, 2200, 27)
ALL = (135.3, 35.1, 27.2)  # 日本全体の見え方
FUK, TYO, SPK = (130.38, 33.58), (139.75, 35.69), (141.33, 43.06)
# 札を出す町と、札を点の上 (-1) に出すか下 (1) に出すか
TOWNS = [(SPK, -1), (FUK, -1), ((140.9, 38.26), -1), ((136.65, 36.56), -1), ((133.5, 33.57), 1), ((127.68, 26.21), -1)]
TOWNS += [((130.55, 31.56), 1), (TYO, 1)]


def pin(p, xy, c=WHITE, u=0.0, r=13):
    x, y = xy
    for k in (0, 0.5):
        q = (u * 3 + k) % 1
        p.ring(x, y, r + 50 * q, c, 4, 0.8 * (1 - q))
    p.dot(x, y, r + 5, BG)
    p.dot(x, y, r, c)


# ---- サンタの道


@lru_cache(1)
def route():
    rows = list(csv.DictReader(ROUTE.open()))
    return tuple(np.array([float(r[k]) for r in rows]) for k in ("lon", "lat", "children"))


STEP = 60  # 道の下絵で 1 つの番号にまとめるマスの数


@lru_cache(1)
def road_order():
    """日本全体の見え方で、画素ごとに、サンタが初めて通る順番 (STEP 刻み) を書いた下絵。"""
    f = STORE / "road.npy"
    if not f.exists():
        _, at = JAPAN.view(*ALL)
        x, y = at(*route()[:2])
        ps = list(zip((2 * x).tolist(), (2 * y).tolist()))
        im = Image.new("I", (2160, 2160), 1 << 30)
        d = ImageDraw.Draw(im)
        for i in range((len(ps) - 1) // STEP, -1, -1):
            d.line(ps[i * STEP : (i + 1) * STEP + 1], i, 3)
        np.save(f, np.asarray(im, np.int32))
    return np.load(f)


def with_road(q, dim=0.55):
    """日本全体の地図に、道を割合 q まで引いた Pic。"""
    n = q * (127058 // STEP + 1)
    base = lit_japan(dim).copy()
    base.paste(Image.new("RGB", base.size, CORAL), (0, 0), Image.fromarray((road_order() < n).astype(np.uint8) * 235))
    return Pic(base), flat_at


@lru_cache(4)
def lit_japan(dim):
    return Image.blend(Image.new("RGB", (2160, 2160), BG), JAPAN.view(*ALL, kids=True)[0].im, dim)


def flat_at(lo, la):
    x, y = JAPAN.px(*ALL[:2])
    a, b = JAPAN.px(lo, la)
    k = 1080 / (ALL[2] * JAPAN.ppd)
    return (a - x) * k + 540, (b - y) * k + 540


def rider(q, wide=1500):
    """道の先頭のあたり。近くのマスで平均して、絵が跳ねないようにする。"""
    lon, lat, _ = route()
    i = int(q * (len(lon) - 1))
    s = slice(max(0, i - wide), i + wide)
    return flat_at(lon[s].mean(), lat[s].mean())


# ---- 世界の地図と時刻


@lru_cache(1)
def zones():
    """zone.tab の 418 地点の (経度 0〜360, 緯度, 協定世界時との差)。12月25日の時点。"""
    out = []
    for row in (ZONES / "zone.tab").read_text().splitlines():
        if not row or row[0] == "#":
            continue
        pos, key = row.split("\t")[1:3]
        k = max(pos.rfind("+"), pos.rfind("-"))

        def deg(s, n):
            v = int(s[1 : 1 + n]) + int(s[1 + n : 3 + n]) / 60
            return -v if s[0] == "-" else v

        with (ZONES / key).open("rb") as f:
            z = ZoneInfo.from_file(f)
        off = datetime(2026, 12, 25, 12, tzinfo=z).utcoffset() / timedelta(hours=1)
        out.append((deg(pos[k:], 3) % 360, deg(pos[:k], 2), off))
    assert len(out) == 418
    return out


W_LON, W_LAT = 12, 76  # 左端の経度、上端の緯度


@lru_cache(1)
def world_base():
    f = STORE / "world.png"
    if not f.exists():
        STORE.mkdir(parents=True, exist_ok=True)
        b = Image.open(MARBLE).convert("RGB")
        wide = Image.new("RGB", (b.width * 2, b.height))
        wide.paste(b, (0, 0))
        wide.paste(b, (b.width, 0))
        k = b.width / 360
        crop = wide.crop((round((180 + W_LON) * k), 0, round((540 + W_LON) * k), b.height)).resize((2160, 1080), 3)
        m = marble_land(crop, -180, 180, -90, 90, (2160, 1080))[..., None]
        out = np.array(rgb(BG)[:3]) * (1 - m) + np.array([62, 61, 69]) * m
        y = np.arange(1080)[:, None, None]
        edge = np.clip(np.minimum(y - 84, 896 - y) / 60, 0, 1)  # 切り口をぼかす
        out = np.array(rgb(BG)[:3]) * (1 - edge) + out * edge
        Image.fromarray(out.astype(np.uint8)).save(f)
    return Image.open(f).convert("RGB")


def world(p, y0, col, rows=408, r=5):
    """y0 から高さ rows に、太平洋を中ほどに置いた世界地図と 418 地点。col(時差) が (色, 濃さ)。"""
    top = (90 - W_LAT) * 6
    p.im.paste(world_base().crop((0, top, 2160, top + 2 * rows)), (0, 2 * y0))
    for lon, lat, off in sorted(zones(), key=lambda z: z[2]):
        x, y = spot(lon, lat, y0)
        if y < y0 + rows - 4:
            c, a = col(off)
            p.dot(x, y, r, c, a)


def spot(lon, lat, y0):
    return ((lon - W_LON) % 360) * 3, y0 + (W_LAT - lat) * 3


DAY = {24: ICE, 25: CORAL, 26: MINT}
SAMOA, KIRI, TOKYO = (189.3, -14.27), (202.67, 1.87), (139.74, 35.65)


def day(off, h):
    """日本時間が 12月25日の h 時のときの、時差 off の地点の日付。"""
    return 25 + math.floor((h - 9 + off) / 24)


@lru_cache(60)
def leaf(w, num, c):
    """日めくりの札。"""
    h = round(w * 1.12)
    im = Image.new("RGBA", (2 * w, 2 * h))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 2 * w - 1, 2 * h - 1), w // 5, WHITE)
    d.rounded_rectangle((0, 0, 2 * w - 1, 0.56 * h), w // 5, c)
    d.rectangle((0, 0.4 * h, 2 * w - 1, 0.56 * h), c)
    d.text((w, 0.28 * h), "12月", BG, font(round(0.36 * w)), "mm")
    d.text((w, 1.24 * h), num, BG, font(round(1.12 * w)), "mm")
    return im.resize((w, h), Image.Resampling.LANCZOS)


def flip(p, x, y, w, seq, u):
    """seq = [(めくる時, 数字, 色)...]。時が来ると札をめくる。"""
    k = max(i for i, s in enumerate(seq) if u >= s[0] or i == 0)
    _, num, c = seq[k]
    s = 1.0
    if k and u - seq[k][0] < 0.05:
        q = (u - seq[k][0]) / 0.05
        s = abs(1 - 2 * q)
        if q < 0.5:
            _, num, c = seq[k - 1]
    im = leaf(w, num, c)
    p.put(im.resize((w, max(4, round(im.height * s))), Image.Resampling.BILINEAR), x, y)


def clock(p, x, y, r, h, c=WHITE):
    """h 時 (小数) の時計。"""
    p.dot(x, y, r, WHITE)
    p.dot(x, y, r * 0.9, BG)
    for i in range(12):
        a = i * math.pi / 6
        s, k = math.sin(a), -math.cos(a)
        p.line([(x + s * r * 0.72, y + k * r * 0.72), (x + s * r * 0.84, y + k * r * 0.84)], GRAY, max(2, r * 0.03))
    for a, n, w in ((h % 12 / 12, 0.48, 0.09), (h % 1, 0.74, 0.055)):
        a *= 2 * math.pi
        p.line([(x, y), (x + math.sin(a) * r * n, y - math.cos(a) * r * n)], c, r * w)
    p.dot(x, y, r * 0.08, c)


# ---- 場面


def rows_y(v):
    return 850 - v * 22.5


def snow_bars(p, fuk, tyo, q=False):
    for v in (0, 10, 20, 30):
        p.line([(150, rows_y(v)), (930, rows_y(v))], GRAY if v == 0 else SOIL, 3)
        p.t(135, rows_y(v), f"{v}%", 44, GRAY, anchor="rm")
    p.box(190, rows_y(fuk), 420, 850, CORAL)
    p.box(660, rows_y(tyo), 890, 850, STONE)
    p.t(305, 915, "福岡", 78, CORAL)
    p.t(775, 915, "東京", 78, STONE)
    p.t(540, 1010, "24日か25日に雪が降った年の割合", 46)


def fukuoka_snow(j, u):
    if j == 0:
        p, at = WEST.view(135.3, 35, mix(15.9, 14.6, ease(u)))
        snow(p, u, 70, a=0.6)
        for k, (xy, name, c) in enumerate(((FUK, "福岡", CORAL), (TYO, "東京", STONE))):
            x, y = at(*xy)
            pin(p, (x, y), c, u, 15)
            p.tag(x, y + 78, name, 74, c)
            s = max(0, math.cos(2 * math.pi * (u * 1.5 - k / 2)))
            p.t(x, y - 125 - 24 * s, "？", 130 + 70 * s, WHITE)
    elif j == 1:
        p = Pic()
        v = 27 * go(u, 0.05, 0.42)
        snow_bars(p, v, 0)
        p.t(305, rows_y(v) - 72, f"{round(v)}%", 130, WHITE)
        s = 0.5 + 0.5 * math.sin(u * 14)
        p.t(775, 745, "？", 110 + 14 * s, STONE)
        a = go(u, 0.48, 0.56)
        p.t(705, 215, "およそ4年に1回", 58, WHITE, a)
        for i in range(4):
            b = go(u, 0.54 + 0.07 * i, 0.6 + 0.07 * i)
            x = 528 + 118 * i
            p.box(x - 48, 285, x + 48, 381, SOIL if i < 3 else ICE, b, 12)
            if i == 3:
                snow(p, u, 9, (x - 44, 289, x + 44, 377), b, 7)
    elif j == 2:
        p = Pic()
        v = 5 * go(u, 0.05, 0.3)
        snow_bars(p, 27, v)
        p.t(305, rows_y(27) - 72, "27%", 130)
        p.t(775, rows_y(v) - 72, f"{round(v)}%", 130)
        for i in range(5):
            b = go(u, 0.4 + 0.08 * i, 0.47 + 0.08 * i)
            y = rows_y(5 * i) - 40 * (1 - b)
            p.box(455, y - 109, 625, y - 3, STONE, 0.75 * b, 6)
        p.t(800, 400, "約5倍", 112 * (0.8 + 0.2 * go(u, 0.8, 0.88)), CORAL, go(u, 0.78, 0.86))
    elif j in (3, 4):
        p, at = WEST.view(135.3, 35, mix(14.6, 14.2, u) if j == 3 else 14.2)
        lanes = [
            ((127.8, 37.6), (130.5, 33.7)),
            ((129.6, 39.2), (132.7, 34.6)),
            ((131.9, 40.3), (135.3, 35.3)),
            ((134.3, 41.0), (138.0, 36.8)),
        ]
        if j == 3:
            for i, (a, b) in enumerate(lanes):
                s, e = at(*a), at(*b)
                g = 0.25 + 0.75 * go(u, 0.02 + 0.05 * i, 0.35 + 0.05 * i)
                q = (mix(s[0], e[0], g), mix(s[1], e[1], g))
                p.arrow(s, q, ICE, 11, 0.45)
                for m in range(3):
                    w = (u * 0.9 + m / 3 + i * 0.13) % 1
                    x, y = mix(s[0], e[0], w), mix(s[1], e[1], w)
                    if w < g:
                        cloud(p, x, y, 10 + 38 * w, WHITE, 0.9 * min(1, (1 - w) * 6, w * 8))
                    # 海から立つ水蒸気
                    for h in range(3):
                        k = (u * 5 + h / 3 + m * 0.2) % 1
                        p.dot(x - 14 + 14 * h, y + 62 - 44 * k, 4, ICE, 0.9 * (1 - k) * min(1, (1 - w) * 4))
            pin(p, at(*FUK), CORAL, u)
            pin(p, at(*TYO), STONE, u)
            p.tag(at(*FUK)[0], at(*FUK)[1] + 64, "福岡", 60, CORAL)
            p.tag(at(*TYO)[0], at(*TYO)[1] + 64, "東京", 60, STONE)
            p.tag(250, 70, "北西の季節風", 60, ICE, go(u, 0, 0.12))
            p.tag(at(134.4, 38)[0], at(134.4, 38)[1], "海の水蒸気", 56, WHITE, go(u, 0.3, 0.4))
        else:
            f, t = at(*FUK), at(*TYO)
            wall = go(u, 0.42, 0.56)
            for i, (a, b) in enumerate(lanes):
                s, e = at(*a), at(*b)
                p.arrow(s, e, ICE, 11, 0.4)
                for m in range(4):
                    w = (u * 1.1 + m / 4 + i * 0.13) % 1
                    x, y = mix(s[0], e[0], w), mix(s[1], e[1], w)
                    cloud(p, x, y, 14 + 32 * w, WHITE, 0.9 * min(1, (1 - w) * 6, w * 8))
            snow(p, u, 26, (f[0] - 85, f[1] - 60, f[0] + 95, f[1] + 105), 1, 7)
            ridge = [at(mix(137.35, 139.15, k / 6), mix(35.35, 37.25, k / 6)) for k in range(7)]
            for x, y in reversed(ridge):
                h = 78 * wall
                p.poly([(x - 40, y + 26), (x, y + 26 - h), (x + 40, y + 26)], BG, wall)
                p.poly([(x - 34, y + 22), (x, y + 32 - h), (x + 34, y + 22)], STONE, wall)
                p.poly([(x - 11, y + 32 - h * 0.68), (x, y + 32 - h), (x + 11, y + 32 - h * 0.68)], WHITE, wall)
            for m in range(5):
                k = lin(u, 0.55 + 0.07 * m, 0.72 + 0.07 * m)
                x, y = ridge[1 + m]
                cloud(p, x - 50, y - 62, 34 * k, WHITE, 0.95 * k)
            snow(p, u, 20, (ridge[1][0] - 110, ridge[5][1] - 30, ridge[4][0] - 40, ridge[1][1]), go(u, 0.66, 0.8), 6)
            pin(p, f, CORAL, u)
            pin(p, t, STONE, u)
            p.tag(f[0] + 10, f[1] + 145, "福岡に届く", 60, CORAL, go(u, 0.05, 0.15))
            p.tag(t[0] - 10, t[1] + 78, "東京", 60, STONE)
            p.tag(ridge[0][0] - 120, ridge[0][1] + 80, "高い山", 60, WHITE, wall)
        p.tag(120, 1025, "模式図", 44, GRAY)
    else:
        p, at = JAPAN.view(ALL[0], ALL[1], mix(27.2, 26.2, ease(u)))
        snow(p, u, 60, a=0.6)
        for i, (xy, side) in enumerate(TOWNS):
            b = go(u, 0.075 * i - 0.05, 0.075 * i + 0.05)
            x, y = at(*xy)
            p.dot(x, y, 10, WHITE, b)
            s = 1 + 0.12 * max(0, math.sin(2 * math.pi * (u * 1.5 - i / 9)))
            p.tag(x - (28 if x > 700 else 0), y + 58 * side, "？%", 58 * s, WHITE, b, ICE)
        p.tag(280, 90, "あなたの街は？", 62, MINT, go(u, 0.05, 0.2))
    return p.done()


def squares(p, n, cols, cell, x0, y0, look):
    """n 個のマスを左上から並べる。look(番号) が (色, 濃さ, 縮み)。"""
    for i in range(n):
        x, y = x0 + (i % cols + 0.5) * cell, y0 + (i // cols + 0.5) * cell
        c, a, s = look(i)
        h = cell * 0.44 * s
        p.box(x - h, y - h, x + h, y + h, c, a, cell * 0.1)


SNOW_YEAR = 1918 - 1900 - 11  # 欠測の 11 年を除いた並びの中の番号


def tokyo_1918(j, u):
    p = Pic()
    if j == 0:
        head = u * 1.15 * 115

        def look(i):
            d = head - i
            return (ICE, 1, 1.06) if 0 <= d < 5 else (GRAY if d >= 5 else SOIL, 1, 1)

        squares(p, 115, 12, 76, 44, 110, look)
        p.t(44, 62, "1900年", 52, STONE, anchor="lm")
        p.t(956, 62, "115年分の12月25日", 52, WHITE, anchor="rm")
        p.t(956, 990, "2025年", 52, STONE, anchor="rm")
        s = 0.5 + 0.5 * math.sin(u * 13)
        p.t(500, 480, "？", 380 + 40 * s, WHITE)
    elif j == 1:
        lit = go(u, 0.12, 0.24)
        i = SNOW_YEAR
        q = go(u, 0.3, 0.55)

        def look(k):
            return (WHITE, 1, 1 + 0.15 * lit) if k == i and lit > 0.3 else (SOIL, 1 - 0.55 * q, 1)

        squares(p, 115, 12, 76, 44, 110, look)
        x, y = 44 + (i % 12 + 0.5) * 76, 110 + (i // 12 + 0.5) * 76
        for k in (0, 0.5):
            w = (u * 3 + k) % 1
            p.ring(x, y, 46 + 90 * w, WHITE, 5, lit * (1 - w))
        p.t(500, 400, "1回", 300 * (0.7 + 0.3 * go(u, 0.15, 0.28)), WHITE, lit)
        p.t(500, 640, "1918年", 130, ICE, go(u, 0.42, 0.52))
        p.t(500, 775, "大正7年", 90, WHITE, go(u, 0.52, 0.62))
        snow(p, u, 60, a=0.7 * lit)
        p.t(500, 990, "115年のうち", 52, STONE)
    elif j == 2:
        n = 136 * lin(u, 0.03, 0.45)
        s = go(u, 0.52, 0.64)
        squares(p, 136, 17, 53, 46, 130, lambda i: (WHITE, 1, 1) if i < n else (SOIL, 1, 1))
        p.t(50, 70, "札幌", 78, WHITE, anchor="lm")
        p.t(945, 70, f"{round(n)}回 / 136年", 72, WHITE, anchor="rm")
        x = 46 + 40 * (1 - s)
        m = 115 * lin(u, 0.56, 0.9)
        squares(
            p, 115, 17, 53, x, 670,
            lambda i: (WHITE if i == SNOW_YEAR and i < m else (GRAY if i < m else SOIL), s, 1),
        )
        p.t(x + 4, 616, "東京", 78, STONE, s, "lm")
        p.t(945, 616, "1回 / 115年", 72, STONE, go(u, 0.6, 0.7), "rm")
        snow(p, u, 40, (0, 120, 1080, 560), 0.6)
    elif j == 3:
        p, at = WEST.view(137.4, 33.2, 11)
        q = u
        lo, la = mix(133.3, 141.2, q), mix(32.1, 33.7, q)
        x, y = at(lo, la)
        t = at(*TYO)
        near = math.exp(-(((lo - 139) / 2.6) ** 2))
        track = [at(mix(133.3, 141.2, k / 20), mix(32.1, 33.7, k / 20)) for k in range(21)]
        p.line(track[: max(2, int(q * 20) + 1)], CORAL, 8, 0.55)
        for k in range(3):
            pts = []
            for s in range(26):
                a = k * 2.094 - u * 9 + s * 0.09
                r = 70 + s * 5.2
                pts.append((x + r * math.cos(a), y + r * math.sin(a) * 0.85))
            p.line(pts, CORAL, 9, 0.8)
        p.dot(x, y, 62, CORAL)
        p.t(x, y, "低", 84, WHITE)
        cx, cy = mix(x, t[0], 0.6 * near), mix(y - 190, t[1] - 70, near)
        for dx in (-130, 0, 125):
            cloud(p, cx + dx, cy, 62, STONE, 0.75)
        snow(p, u, 46, (cx - 190, cy + 20, cx + 190, cy + 210), 1, 7)
        pin(p, t, WHITE, u)
        p.tag(t[0] - 20, t[1] - 165, "東京", 64, WHITE)
        p.tag(200, 70, "南の低気圧", 62, CORAL, go(u, 0, 0.1))
        b = go(u, 0.55, 0.68)
        for k, m in enumerate(("12月", "1月", "2月", "3月")):
            on = b if k in (1, 2) else 0
            xx = 160 + 205 * k
            p.box(xx - 92, 880 - 14 * on, xx + 92, 968 + 6 * on, SOIL, 1, 14)
            p.box(xx - 92, 880 - 14 * on, xx + 92, 968 + 6 * on, ICE, on, 14)
            p.t(xx, 923 - 4 * on, m, 56, WHITE if on < 0.5 else BG)
        p.tag(120, 1035, "模式図", 44, GRAY)
    elif j == 4:
        def ground(x):
            return 800 - 390 * math.exp(-(((x - 500) / 135) ** 2)) - 120 * math.exp(-(((x - 380) / 90) ** 2))

        p.box(0, 800, 330, 1080, ICE, 0.35)
        for k in range(4):
            y = 812 + 20 * k
            p.line([(x, y + 4 * math.sin(x / 22 + u * 14 + k)) for x in range(0, 320 - 20 * k, 8)], ICE, 2, 0.5)
        hill = [(x, ground(x) if x > 300 else 802) for x in range(300, 1081, 6)]
        p.poly([(300, 1080)] + hill + [(1080, 1080)], SOIL)
        p.poly([(x, ground(x)) for x in range(330, 600, 6) if ground(x) < 640] + [(500, 520)], WHITE, 0.9)
        for k in range(3):
            path = [(x, min(ground(x) - 120, 640) - 55 * k) for x in range(20, 1000, 14)]
            for s in range(3):
                e = ((u * 1.3 + s / 3 + k * 0.11) % 1) * len(path)
                seg = path[max(0, int(e) - 13) : int(e) + 1]
                wet = e < len(path) * 0.46
                if len(seg) > 3:
                    p.line(seg, ICE if wet else CORAL, 9, 0.95)
                    p.arrow(seg[-3], (seg[-1][0] + 14, seg[-1][1] + (seg[-1][1] - seg[-3][1]) * 0.4), ICE if wet else CORAL, 9)
        for k in range(3):
            cloud(p, 215 + 105 * k, 330 - 42 * k + 6 * math.sin(u * 8 + k), 62, WHITE, 0.92)
        snow(p, u, 40, (170, 360, 460, 640), 1, 7)
        b = go(u, 0.3, 0.45)
        sx, sy = 830, 190
        p.dot(sx, sy, 62 * b, CORAL)
        for k in range(12):
            a = k * math.pi / 6 + u * 1.5
            p.line([(sx + math.cos(a) * r * b, sy + math.sin(a) * r * b) for r in (80, 112)], CORAL, 8, b)
        for x, h in ((745, 70), (790, 120), (835, 90), (880, 150), (925, 80)):
            p.box(x - 19, 800 - h, x + 19, 802, STONE)
        p.t(835, 880, "東京", 76, WHITE)
        p.t(170, 900, "日本海", 64, WHITE)
        p.t(500, 740, "高い山", 60, WHITE)
        p.tag(200, 90, "12月の風", 64, ICE)
        p.tag(830, 340, "乾いた風で晴れ", 54, CORAL, go(u, 0.42, 0.55))
        p.tag(120, 1030, "模式図", 44, GRAY)
    else:
        p, at = JAPAN.view(ALL[0], ALL[1], mix(27.2, 26.2, ease(u)))
        snow(p, u, 60, a=0.5)
        for i, (xy, side) in enumerate(TOWNS):
            x, y = at(*xy)
            b = go(u, 0.05 * i - 0.1, 0.05 * i + 0.02)
            q = u * 3 + i * 0.37
            s = abs(math.cos(math.pi * q))
            white = int(q + 0.5) % 2
            w, h = 46 * b, 46 * b * max(0.06, s)
            p.box(x - w - 5, y - h - 5, x + w + 5, y + h + 5, BG, b, 10)
            p.box(x - w, y - h, x + w, y + h, WHITE if white else GRAY, b, 8)
            if s > 0.45 and b > 0.8:
                p.after.append(("q", x, y, white))
        p.after = [v for v in p.after if v[0] != "q"] + [
            ("t", v[1], v[2], "？", 60, BG if v[3] else WHITE, 1, "mm") for v in p.after if v[0] == "q"
        ]
        p.tag(300, 90, "あなたの街は白い？", 62, MINT, go(u, 0.05, 0.2))
    return p.done()


def child(p, x, y, s, c, a=1.0):
    p.dot(x, y - 0.42 * s, 0.3 * s, c, a)
    p.box(x - 0.3 * s, y - 0.06 * s, x + 0.3 * s, y + 0.62 * s, c, a, 0.24 * s)


def one_night(j, u):
    if j == 0:
        p, at = JAPAN.view(ALL[0], ALL[1], mix(27.2, 24.8, ease(u)), kids=True)
        q = mix(0.05, 1.0, u)
        ps = [(mix(20, 1000, k), 560 - 330 * math.sin(k * 2.6) + 120 * k) for k in np.linspace(max(0, q - 0.35), q, 30)]
        for a, b, k in zip(ps, ps[1:], range(30)):
            p.line([a, b], CORAL, 2 + 7 * k / 30, k / 30)
        p.put(santa(290), ps[-1][0] - 30, ps[-1][1] - 30)
        p.box(36, 40, 72, 76, MINT, 1, 6)
        p.t(88, 58, "子どもの住む場所", 52, WHITE, anchor="lm")
        s = 0.5 + 0.5 * math.sin(u * 12)
        p.t(255, 235, "？", 220 + 40 * s, WHITE)
    elif j == 1:
        p = Pic()
        g = lin(u, 0.06, 0.46)
        x0, k = 70, 62
        for n in range(14):
            p.line([(x0 + n * k, 190), (x0 + n * k, 800)], SOIL, 3)
        p.t(x0, 235, "音の速さ", 68, STONE, anchor="lm")
        p.box(x0, 290, x0 + k * g, 400, STONE)
        p.t(x0 + k + 24, 345, "1", 100, STONE, go(u, 0.3, 0.45), "lm")
        p.t(x0, 520, "サンタのそり", 68, CORAL, anchor="lm")
        p.box(x0, 575, x0 + 13 * k * g, 685, CORAL)
        p.put(santa(300), max(170, x0 + 13 * k * g - 110), 600 - 8 * math.sin(u * 20))
        for n in range(13):
            b = go(u, 0.5 + 0.028 * n, 0.53 + 0.028 * n)
            p.box(x0 + n * k + 5, 720, x0 + (n + 1) * k - 5, 780, STONE, b, 6)
        p.t(500, 915, f"音の速さの約{max(1, round(13 * g))}倍", 104, WHITE)
        p.t(500, 85, "一晩で回るのに要る速さ", 58, WHITE)
    elif j == 2:
        q = 0.03 + 0.97 * lin(u, 0, 0.52)
        p, at = with_road(q)
        v = 197 * lin(u, 0, 0.5)
        n = f"約{int(v // 10)}万{int(v % 10)}千km" if v >= 10 else f"約{max(1, int(v))}千km"
        p.t(40, 80, "サンタの道", 58, CORAL, anchor="lm")
        p.t(40, 170, n, 92, WHITE, anchor="lm")
        if u < 0.6:
            x, y = rider(q)
            p.put(santa(200), x, y - 30, 1 - go(u, 0.52, 0.58))
        p.t(40, 290, "地球の約5周分", 58, WHITE, go(u, 0.56, 0.64), "lm")
        for k in range(5):
            b = lin(u, 0.6 + 0.07 * k, 0.67 + 0.07 * k)
            x = 78 + 86 * k
            p.dot(x, 375, 26, STONE, min(1, b * 3))
            if b > 0:
                p.d.arc([2 * w for w in (x - 38, 337, x + 38, 413)], -90, -90 + 360 * b, rgb(CORAL), 14)
    elif j == 3:
        p = Pic()
        x, y, r = 500, 430, 340
        g = lin(u, 0.04, 0.88)
        p.dot(x, y, r + 14, STONE)
        p.dot(x, y, r, BG)
        a = 90 + 360 * g
        if g > 0:
            p.d.pieslice([2 * w for w in (x - r, y - r, x + r, y + r)], 90, a, rgb(CORAL, 0.55))
        for n in range(12):
            b = n * math.pi / 6
            for ra in ((0.9, 0.97),):
                p.line([(x + math.sin(b) * r * w, y - math.cos(b) * r * w) for w in ra], STONE, 6)
        for n, m in ((0, "0時"), (3, "3時"), (6, "6時"), (9, "9時")):
            b = n * math.pi / 6
            p.t(x + math.sin(b) * r * 0.74, y - math.cos(b) * r * 0.76, m, 56, WHITE)
        b = math.radians(a)
        p.line([(x, y), (x + math.cos(b) * r * 0.55, y + math.sin(b) * r * 0.55)], WHITE, 17)
        p.dot(x, y, 22, WHITE)
        p.t(40, 60, "夜の12時間", 60, WHITE, anchor="lm")
        p.t(500, 850, "サンタの速さ", 56, CORAL)
        p.t(500, 955, f"時速約{round(164 * go(u, 0.02, 0.45)) * 100:,}km", 100, WHITE)
    elif j == 4:
        p = Pic()
        n = 100 * lin(u, 0.02, 0.86)
        for i in range(100):
            x, y = 72 + 45 * (i % 20), 250 + 124 * (i // 20)
            on = i < n
            new = max(0, 1 - (n - i) / 6) if on else 0
            p.dot(x, y, 40 + 24 * new, MINT, 0.4 * new)
            child(p, x, y, 62 + 22 * new, MINT if on else SOIL)
        p.t(500, 95, f"子ども{round(1496 * go(u, 0, 0.35)):,}万人", 100, WHITE)
        p.t(500, 905, "1人に約0.003秒", 84, MINT, go(u, 0.38, 0.5))
        p.t(500, 1010, "100人でも約0.3秒", 60, WHITE, go(u, 0.8, 0.9))
    else:
        p, at = with_road(1.0, 0.4)
        q = u * 0.97 + 0.015
        x, y = rider(q, 5000)
        p.ring(x, y, 95 + 12 * math.sin(u * 30), WHITE, 6)
        p.put(santa(260), x, y)
        for i, (xy, side) in enumerate(TOWNS):
            b = go(u, 0.08 * i, 0.08 * i + 0.08)
            tx, ty = at(*xy)
            p.dot(tx, ty, 11, WHITE, b)
            p.tag(tx - (30 if tx > 700 else 0), ty + 56 * side, "？時", 54, WHITE, b, STONE)
        p.t(50, 90, "あなたの街は何時？", 66, WHITE, anchor="lm")
        clock(p, 190, 280, 120, 18 + 12 * u)
    return p.done()


def legs(at, i0, i1, tail=None):
    lon, lat, _ = route()
    ps = [at(a, b) for a, b in zip(lon[i0 : i1 + 1], lat[i0 : i1 + 1])]
    return ps + ([at(*tail)] if tail else [])


def along(i0, i1, q):
    """マス i0 から i1 までの道を、長さの割合 q まで進んだ (経緯度の列, 先端)。"""
    lon, lat, _ = route()
    x, y = lon[i0 : i1 + 1], lat[i0 : i1 + 1]
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x) * np.cos(np.radians(y[1:])), np.diff(y)))])
    d = q * s[-1]
    k = int(np.searchsorted(s, d, side="right"))
    tip = (float(np.interp(d, s, x)), float(np.interp(d, s, y)))
    return list(zip(x[:k], y[:k])) + [tip], tip


LEAP = 803  # 大東島の次、母島のマス
CHICHI = 810  # 父島の最後のマス


def cells(p, at, i0, i1, r, a=1.0):
    lon, lat, _ = route()
    for lo, la in zip(lon[i0:i1], lat[i0:i1]):
        x, y = at(lo, la)
        if -20 < x < 1100 and -20 < y < 1100:
            p.dot(x, y, r, MINT, a)


@lru_cache(1)
def honshu():
    """父島のあと、道が本州に着くまでのマスの番号。"""
    lon, lat, _ = route()
    i = 811
    while not (lat[i] > 34.9 and lon[i] > 138.5):
        i += 1
    return i


def ship(p, x, y, s=1.0):
    p.poly([(x - 60 * s, y), (x + 60 * s, y), (x + 40 * s, y + 30 * s), (x - 44 * s, y + 30 * s)], WHITE)
    p.box(x - 34 * s, y - 26 * s, x + 26 * s, y, STONE)
    p.box(x - 8 * s, y - 50 * s, x + 10 * s, y - 26 * s, WHITE)


def pacific_leap(j, u):
    lon, lat, kids = route()
    if j == 0:
        p, at = OCEAN.view(130.6, 27.3, mix(13.6, 11.6, ease(u)))
        cells(p, at, 0, 802, 4, 0.8)
        p.line(legs(at, 160, 783), CORAL, 5)
        pts, _ = along(783, 802, 1)
        p.line([at(*q) for q in pts], CORAL, 7)
        q = mix(0.05, 0.5, u)
        a = (lon[802], lat[802])
        tip = (mix(a[0], lon[803], q), mix(a[1], lat[803], q))
        p.line([at(*a), at(*tip)], CORAL, 9)
        x, y = at(*tip)
        if x < 1200:
            p.put(santa(230), x, y - 40)
        x, y = at(128.0, 26.5)
        p.tag(x - 95, y - 120, "沖縄本島", 60, WHITE)
        x, y = at(131.27, 25.88)
        p.tag(x, y + 82, "大東島", 60, WHITE)
        s = 0.5 + 0.5 * math.sin(u * 13)
        p.t(820, 300, "？", 210 + 40 * s, WHITE)
        p.t(800, 960, "太平洋", 70, GRAY)
    elif j == 1:
        g = go(u, 0.02, 0.46)
        p, at = OCEAN.view(mix(133.2, 136.6, go(u, 0, 0.45)), 27.3, mix(13, 16.2, go(u, 0, 0.45)))
        cells(p, at, 0, 802, 4, 0.8)
        p.line(legs(at, 160, 802), CORAL, 6)
        a, b = (lon[802], lat[802]), (lon[803], lat[803])
        tip = (mix(a[0], b[0], g), mix(a[1], b[1], g))
        p.line([at(*a), at(*tip)], CORAL, 10)
        x, y = at(*tip)
        z = go(u, 0.48, 0.62)
        p.put(santa(220), x - 40, y - 60, 1 - z)
        x, y = at(*a)
        p.tag(x, y + 80, "大東島", 58, WHITE)
        mid = at(136.8, 26.3)
        p.tag(mid[0], mid[1] + 125, f"{round(1083 * g):,}km", 96, CORAL, 1)
        if z > 0:
            hx, hy = at(*b)
            lens(p, 740, 290, 235 * z, (142.16, 26.65), mix(0.32, 0.22, go(u, 0.6, 1)), (hx, hy), u)
            p.tag(740, 575, "小笠原の母島", 66, WHITE, go(u, 0.56, 0.68))
    elif j == 2:
        p, at = OGA.view(142.18, 26.86, mix(1.04, 0.96, ease(u)))
        v = 0
        for n, i in enumerate(range(803, 811)):
            b = go(u, 0.04 + 0.05 * n, 0.09 + 0.05 * n)
            v += kids[i] * b
            x, y = at(lon[i], lat[i])
            w = (u * 2.5 + n * 0.13) % 1
            p.ring(x, y, 16 + 46 * w, MINT, 4, b * (1 - w) * 0.8)
            p.box(x - 15, y - 15, x + 15, y + 15, MINT, b, 4)
        p.t(*[a + d for a, d in zip(at(142.2, 27.085), (140, 0))], "父島", 74, WHITE, anchor="lm")
        p.t(*[a + d for a, d in zip(at(142.16, 26.65), (140, 0))], "母島", 74, WHITE, anchor="lm")
        p.t(60, 440, "子ども", 70, MINT, anchor="lm")
        p.t(60, 560, f"{round(v)}人", 150, WHITE, anchor="lm")
        q = go(u, 0.62, 0.95)
        p.put(santa(250), mix(-160, 530, q), mix(900, 690, q))
    elif j == 3:
        p, at = OCEAN.view(140.2, 31.25, mix(11.5, 11.2, u))
        a, b = (139.77, 35.35), (142.19, 27.1)
        g = lin(u, 0.2, 0.62)
        s, e = at(*a), at(*b)
        for k in range(24):
            if k % 2 == 0:
                p.line([(mix(s[0], e[0], w), mix(s[1], e[1], w)) for w in (k / 24, (k + 1) / 24)], STONE, 5, 0.6)
        x, y = mix(s[0], e[0], g), mix(s[1], e[1], g)
        p.line([s, (x, y)], WHITE, 8)
        ship(p, x, y + 4 * math.sin(u * 25), 1.1)
        p.dot(*s, 12, WHITE)
        p.dot(*e, 14, MINT)
        p.tag(s[0] - 130, s[1] - 10, "東京", 66, WHITE)
        p.tag(e[0] - 170, e[1], "小笠原", 66, WHITE)
        w = go(u, 0.02, 0.1)
        p.tag(230, 640, "空港なし", 84, CORAL, w, CORAL)
        p.t(60, 330, "東京から船で", 56, WHITE, go(u, 0.16, 0.24), "lm")
        p.t(60, 440, f"約{round(24 * g)}時間", 100, WHITE, go(u, 0.16, 0.24), "lm")
        z = go(u, 0.64, 0.72)
        for k in (0, 0.5):
            q = (u * 4 + k) % 1
            p.ring(*e, 20 + 90 * q, MINT, 5, z * (1 - q))
        p.tag(120, 1030, "模式図", 44, GRAY)
    elif j == 4:
        end = honshu()
        g = lin(u, 0.04, 0.9)
        pts, tip = along(CHICHI, end, g)
        near = lin(u, 0.5, 0.95)
        p, at = OCEAN.view(mix(140.4, 139.7, ease(near)), mix(31.1, 33.3, ease(near)), mix(10.6, 5.2, ease(near)))
        cells(p, at, 803, end + 1, 7)
        p.line([at(*q) for q in pts], CORAL, 9)
        km = 641 * min(1, max(0, (tip[1] - 27.104) / (32.4625 - 27.104)))
        x, y = at(*tip)
        p.put(santa(210), x + 20, y - 40)
        p.t(620, 330, "父島から北へ", 54, WHITE, anchor="lm")
        p.t(620, 430, f"{round(km)}km", 112, CORAL, anchor="lm")
        for name, lo, la, dx, ok in (
            ("父島", 142.2, 27.09, -110, 1),
            ("青ヶ島", 139.76, 32.46, -150, go(u, 0.4, 0.52)),
            ("八丈島", 139.8, 33.1, -160, go(u, 0.56, 0.66)),
            ("本州", 138.95, 34.98, -120, go(u, 0.78, 0.88)),
        ):
            x, y = at(lo, la)
            if 0 < y < 1060:
                p.tag(x + dx, y, name, 58, WHITE, ok)
    else:
        q = mix(0.02, 1, lin(u, 0, 0.92))
        p, at = with_road(q)
        x, y = rider(q)
        p.put(santa(220), x, y - 30)
        s = 0.5 + 0.5 * math.sin(u * 13)
        p.t(45, 90, "全部で", 66, WHITE, anchor="lm")
        p.t(45, 215, "？km", 170 + 16 * s, CORAL, anchor="lm")
    return p.done()


def lens(p, x, y, r, center, width, src, u):
    """小さな島を丸い窓で拡大する。"""
    if r < 6:
        return
    p.line([src, (x, y + r)], WHITE, 4, 0.8)
    q, at = OGA.view(*center, width)
    i = LEAP
    lon, lat, _ = route()
    for k in range(i, i + 2):
        a, b = at(lon[k], lat[k])
        q.box(a - 26, b - 26, a + 26, b + 26, MINT, 0.9, 8)
        w = (u * 4 + k * 0.5) % 1
        q.ring(a, b, 34 + 70 * w, MINT, 6, 1 - w)
    n = round(4 * r)
    m = Image.new("L", (n, n))
    ImageDraw.Draw(m).ellipse((0, 0, n - 1, n - 1), fill=255)
    p.im.paste(q.im.resize((n, n), Image.Resampling.BILINEAR), (round(2 * x - n / 2), round(2 * y - n / 2)), m)
    p.ring(x, y, r + 4, WHITE, 7)


def place_card(p, x, y, name, sub, h, seq, u, c, w=430):
    """1 つの場所の札: 名前、日めくり、時計、時刻。"""
    p.box(x - w / 2, y - 285, x + w / 2, y + 285, SOIL, 0.9, 22, c, 5)
    p.t(x, y - 232, name, min(62, 62 * (w - 40) / font(62).getlength(name)), WHITE)
    flip(p, x - 92, y - 38, 200, seq, u)
    clock(p, x + 112, y - 50, 78, h)
    p.t(x, y + 200, sub, 74, WHITE)


def three_dates(j, u):
    p = Pic()
    if j == 0:
        wave = u * 1.4 * 360

        def col(off):
            return STONE, 0.95

        world(p, 40, col)
        for lon, lat, _ in zones():
            d = (wave - (lon - W_LON) % 360) % 360
            if d < 45 and lat > -58:
                p.dot(*spot(lon, lat, 40), 9, WHITE, 1 - d / 45)
        x, y = spot(*TOKYO, 40)
        pin(p, (x, y), CORAL, u, 10)
        p.tag(x + 20, y - 70, "東京", 56, CORAL)
        clock(p, 200, 690, 150, 19 - 0.25 * (1 - lin(u, 0, 0.5)))
        p.t(200, 910, "夜7時", 78, WHITE)
        k = int(u * 7.5)
        flip(p, 560, 690, 260, [(i / 7.5, "？", (ICE, CORAL, MINT)[i % 3]) for i in range(k + 1)], u)
        p.t(560, 910, "日付は", 78, WHITE)
        s = 0.5 + 0.5 * math.sin(u * 13)
        p.t(835, 690, "？", 190 + 30 * s, WHITE)
        p.t(835, 910, "いくつ", 78, WHITE)
    elif j == 1:
        n = [go(u, 0.02 + 0.13 * k, 0.1 + 0.13 * k) for k in range(3)]

        def col(off):
            v = day(off, 19)
            return DAY[v], 1 if n[v - 24] > 0.5 else 0.15

        world(p, 560, col)
        for k, (xy, v) in enumerate(((SAMOA, 24), (TOKYO, 25), (KIRI, 26))):
            x, y = spot(*xy, 560)
            pin(p, (x, y), DAY[v], u + k * 0.1, 11)
            q = go(u, 0.5 + 0.1 * k, 0.6 + 0.1 * k)
            cx = 180 + 320 * k
            p.line([(cx, 480), (mix(cx, x, q), mix(480, y, q))], DAY[v], 6, 0.9 if q > 0 else 0)
            t = 0.02 + 0.13 * k
            flip(p, cx, 310, 280, [(0, "？", GRAY), (max(0.001, t), str(v), DAY[v])], u)
        p.t(500, 85, "日付は3つ", 104, WHITE, go(u, 0.02, 0.12))
    elif j in (2, 3):
        def col(off):
            v = day(off, 19)
            return DAY[v], 0.95 if v != 25 else 0.45

        world(p, 30, col)
        g = lin(u, 0, 0.4)
        s = spot(*TOKYO, 30)
        e = spot(*(SAMOA if j == 2 else KIRI), 30)
        c = ICE if j == 2 else MINT
        q = go(u, 0.5, 0.72)
        p.line([s, (mix(s[0], e[0], q), mix(s[1], e[1], q))], WHITE, 6)
        pin(p, s, CORAL, u, 12)
        pin(p, e, c, u + 0.2, 12)
        p.tag(s[0] - 60, s[1] - 62, "東京", 54, CORAL)
        h = mix(18, 19, g)
        place_card(p, 255, 745, "東京", "夜7時" if g == 1 else f"夜6時{int(g * 60):02d}分", h, [(0, "25", CORAL)], u, CORAL)
        if j == 2:
            sub = "夜11時" if g == 1 else f"夜10時{int(g * 60):02d}分"
            place_card(p, 735, 745, "米領サモア", sub, mix(22, 23, g), [(0, "24", ICE)], u, ICE)
            p.tag(e[0] + 40, e[1] + 66, "米領サモア", 54, ICE)
        else:
            sub = "午前0時" if g == 1 else f"夜11時{int(g * 60):02d}分"
            seq = [(0, "25", CORAL), (0.4, "26", MINT)]
            place_card(p, 735, 745, "キリティマティ島", sub, mix(23, 24, g), seq, u, MINT if g == 1 else CORAL)
            p.tag(e[0] + 40, e[1] + 62, "キリティマティ島", 54, MINT)
        k = go(u, 0.7, 0.8)
        p.tag(720 if j == 3 else 220, 90 if j == 3 else 320, "20時間おくれ" if j == 2 else "5時間先", 62, WHITE, k)
    elif j == 4:
        x0, k = 80, 172  # 17 時の位置、1 時間の幅
        h = float(np.interp(u, [0, 0.22, 0.76, 0.98], [17.05, 19, 20, 21.95]))
        bx = [x0 + k * (v - 17) for v in range(17, 23)]
        rows = [("米領サモア", -11), ("東京", 9), ("キリティマティ島", 14)]
        for i, (name, off) in enumerate(rows):
            y = 350 + 215 * i
            p.t(x0, y - 78, name, 54, WHITE, anchor="lm")
            for v in range(17, 22):
                c = DAY[day(off, v)]
                on = lin(h, v, v + 1)
                p.box(bx[v - 17], y - 42, bx[v - 16], y + 62, c, 0.28)
                p.box(bx[v - 17], y - 42, bx[v - 17] + k * on, y + 62, c, 1)
            for v, at in ((19, 2.5), (17, 1) if off == 14 else (21, 4)):
                if off != 9 or v == 19:
                    p.t(bx[0] + k * at, y + 10, f"{day(off, v)}日", 62, WHITE)
        for v in (17, 19, 20, 22):
            p.t(bx[v - 17] + (30 if v == 17 else -20 if v == 22 else 0), 930, f"{v - 12}時", 56, WHITE)
        a = go(h, 19, 19.25)
        p.box(bx[2], 240, bx[3], 880, None, a, 8, WHITE, 9)
        x = x0 + k * (h - 17)
        p.line([(x, 215), (x, 890)], WHITE, 7)
        now = len({day(o, h) for _, o in rows})
        p.t(500, 95, f"日付は{now}つ", 112 if now == 3 else 92, WHITE)
        p.t(500, 1020, "日本の25日の夜", 54, STONE)
    else:
        earth_day(p, u)
        s = 0.5 + 0.5 * math.sin(u * 13)
        p.t(500, 690, "？時間", 210 + 16 * s, WHITE)
        p.t(500, 900, "地球のどこかが25日", 72, CORAL)
    return p.done()


def earth_day(p, u, y0=60):
    """25 日の地点が、東から西へ光って移る。時刻は字で出さない。"""
    h = mix(-2, 38, u)
    world(p, y0, lambda off: (CORAL, 1) if day(off, h) == 25 else (GRAY, 0.55), r=7)


def hx(h):
    """日本時間の 12月24日 夜7時からの時間を横の位置に。"""
    return 80 + h * 17.4


def offsets():
    return sorted({z[2] for z in zones()}, reverse=True)


def strips(p, n=99, hot=(), dim=0.35, y0=250, y1=760, slide=None):
    """時差ごとの 12月25日 の帯。上が早い地点。"""
    os = offsets()
    k = (y1 - y0) / len(os)
    for i, off in enumerate(os[: max(0, math.ceil(n))]):
        s = 14 - off
        g = min(1, n - i)
        a = 1 if off in hot or not hot else dim
        p.box(hx(s), y0 + i * k, hx(s + 24 * g), y0 + (i + 1) * k - 3, CORAL, a)
    return lambda off: y0 + (os.index(off) + 0.5) * k


def days_axis(p, y=800):
    """日本時間の日付の目盛り。"""
    p.line([(hx(0), y), (hx(49), y)], STONE, 4)
    for h in (5, 29):
        p.line([(hx(h), y - 560), (hx(h), y + 24)], STONE, 3, 0.6)
    for a, b, m in ((0, 5, "24日"), (5, 29, "25日"), (29, 49, "26日")):
        p.t(hx((a + b) / 2) - (4 if a == 0 else 0), y + 48, m, 44 if a == 0 else 54, STONE)
    p.t(hx(17), y + 112, "日本時間", 46, STONE)


def hours_49(j, u):
    p = Pic()
    if j == 0:
        earth_day(p, u, 30)
        x0, x1 = 80, 620
        p.t(500, 545, "地球のクリスマス", 74, CORAL)
        g = 0.25 + 1.2 * u
        w = (x1 - x0) * min(1, g)
        p.box(x0, 640, x0 + w, 790, CORAL)
        if g > 1:
            for k in range(8):
                a = x1 + 40 * k
                e = lin((g - 1) / 0.42, k / 8, (k + 1) / 8)
                p.box(a, 640, a + 34 * e, 790, CORAL, 0.9 - 0.09 * k)
        p.box(x0, 640, x1, 790, None, 1, 6, WHITE, 7)
        p.t((x0 + x1) / 2, 715, "24時間", 92, WHITE)
        s = 0.5 + 0.5 * math.sin(u * 13)
        p.t(800, 715, "？", 180 + 30 * s, WHITE)
        p.t(500, 905, "なぜ終わらない？", 84, WHITE)
    elif j == 1:
        n = len(offsets())
        strips(p, n * lin(u, 0.0, 0.45) + 1)
        days_axis(p)
        p.t(500, 85, "場所ごとの12月25日", 60, WHITE)
        a = go(u, 0.3, 0.45)
        p.t(500, 1000, f"全部で{round(49 * lin(u, 0.05, 0.48))}時間", 100, WHITE)
        q = lin(u, 0.52, 0.97)
        x = hx(49 * q)
        if q > 0:
            p.box(hx(0), 190, x, 222, WHITE, 1, 6)
            p.line([(x, 200), (x, 800)], WHITE, 6)
    elif j in (2, 3):
        first = j == 2
        off = 14 if first else -11
        y = strips(p, 99, (off,), 0.22)(off)
        days_axis(p)
        s = 14 - off
        end = s if first else s + 24
        g = go(u, 0.02, 0.3)
        x = mix(hx(24), hx(end), g)
        p.line([(x, 190), (x, 815)], WHITE, 7)
        k = lin(u, 0.35, 0.95)
        if first:
            p.box(hx(0), y - 12, hx(24 * k), y + 12, WHITE, 0.95 if k else 0)
        else:
            p.box(hx(25), y - 12, hx(25 + 24 * k), y + 12, WHITE, 0.95 if k else 0)
        for v in (0, 0.5):
            w = (u * 3 + v) % 1
            p.ring(x, y, 14 + 60 * w, WHITE, 6, (1 - w) * g)
        p.t(500, 85, "キリティマティ島" if first else "米領サモアのパゴパゴ", 78, WHITE)
        if first:
            p.tag(hx(0) + 215, 172, "25日が始まる", 52, CORAL, go(u, 0.3, 0.42))
            p.t(500, 1000, "日本の24日 夜7時", 92, WHITE, go(u, 0.2, 0.34))
        else:
            p.tag(hx(49) - 215, 172, "25日が終わる", 52, CORAL, go(u, 0.3, 0.42))
            p.t(500, 1000, "日本の26日 夜8時", 92, WHITE, go(u, 0.2, 0.34))
    elif j == 4:
        a, b, c = lin(u, 0.03, 0.32), lin(u, 0.38, 0.66), go(u, 0.72, 0.82)
        p.t(80, 120, "キリティマティ島の25日", 56, WHITE, anchor="lm")
        p.box(hx(0), 170, hx(24), 290, CORAL)
        p.t(100, 500, "パゴパゴの25日", 56, WHITE, anchor="lm")
        p.box(hx(25), 545, hx(49), 655, CORAL, 0.25)
        p.box(hx(25), 545, hx(25 + 24 * b), 655, CORAL)
        p.line([(hx(0), 290), (hx(0), 760)], STONE, 4, 0.8)
        p.line([(hx(25), 300), (hx(25), 760)], STONE, 4, 0.8)
        p.line([(hx(49), 620), (hx(49), 760)], STONE, 4, 0.8)
        p.arrow((hx(0), 335), (hx(25 * a), 335), WHITE, 11)
        p.tag(hx(12.5), 408, "時差25時間", 60, WHITE, go(u, 0.12, 0.26))
        p.t(hx(37), 600, "24時間", 72, WHITE, go(u, 0.44, 0.56))
        p.box(hx(0), 730, hx(25 * a), 790, STONE)
        p.box(hx(25), 730, hx(25 + 24 * b), 790, CORAL)
        p.t(500, 925, "25＋24＝49時間", 104 * (0.85 + 0.15 * c), WHITE, c)
        if c > 0:
            w = lin(u, 0.8, 0.98)
            p.box(hx(0), 805, hx(49 * w), 821, WHITE, 1, 6)
    else:
        z = go(u, 0.02, 0.3)
        x1 = mix(790, 470, z)
        x0 = x1 - 640
        p.t(max(60, x0), 330, "日本の25日", 70, WHITE, anchor="lm")
        p.box(max(-20, x0), 400, x1, 560, CORAL)
        p.line([(x1, 290), (x1, 700)], WHITE, 8)
        p.t(x1, 755, "日本の夜0時", 58, WHITE)
        g = lin(u, 0.2, 0.9)
        n = 10
        for k in range(n):
            e = lin(g, k / n, (k + 1) / n)
            a = x1 + 14 + 62 * k
            p.box(a, 400, a + 52 * e, 560, CORAL, 0.85 - 0.075 * k)
        s = 0.5 + 0.5 * math.sin(u * 13)
        p.t(720, 480, "？時間", 128 + 12 * s, WHITE, go(u, 0.24, 0.36))
        p.t(720, 330, "まだ続く", 66, CORAL, go(u, 0.24, 0.36))
        p.t(500, 130, "地球のクリスマス", 84, CORAL)
        p.t(500, 925, "あと何時間？", 120, WHITE)
    return p.done()


SCENES = {
    "fukuoka-snow": fukuoka_snow,
    "tokyo-1918": tokyo_1918,
    "one-night": one_night,
    "pacific-leap": pacific_leap,
    "three-dates": three_dates,
    "hours-49": hours_49,
}


def scene(name, j, u):
    return SCENES[name](j, u)
