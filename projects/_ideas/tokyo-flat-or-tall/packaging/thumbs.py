"""サムネイルの 6 案 (../thumbs.md) を 1280x720 の JPG に描く。

    python3 thumbs.py data       # 23 区の形と関東の 1 km メッシュ人口を REPO/tmp/.cache/tokyo-flat-or-tall/packaging/ に書く
    python3 thumbs.py shots      # packaging/shots/*.json を書く。続けてレンダラーで画を描く (README の通り、上限を掛けて):
        node packages/renderer/dist/src/render.js projects/_ideas/tokyo-flat-or-tall/packaging/shots/<name>.json \
             --project projects/_ideas/tokyo-flat-or-tall/packaging --out projects/_ideas/tokyo-flat-or-tall/packaging/out/<name> \
             --stills 1 --no-voice
    python3 thumbs.py            # ../thumbnails/candidates/<id>.jpg を合成する

データ: 市区町村の境界 jp-admin-2026-09、国勢調査 2020 の 1 km メッシュ人口 (REPO/tmp/.cache/estat-census-mesh-2020/)、
        PLATEAU++ v0.3.0 の共有キャッシュ (新宿区の西と東の 2 範囲、out/plateau-w と out/plateau-e は相対リンク)、
        山手線の 30 駅の形 (projects/2026/12/13/tokyo-sky-view-factor/trial/stations_n02.geojson)。
答えを出さない: 平屋の街の縁 (半径)、縁の町の名前、日本人全員のときの階数、都心と郊外のどちらが地面を覆うかを描かない。
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
CACHE = REPO / "tmp/.cache/tokyo-flat-or-tall/packaging"
OUT = HERE.parent / "thumbnails" / "candidates"
ADMIN = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet"
MESH = REPO / "tmp/.cache/estat-census-mesh-2020/T001100.parquet"
STATIONS = REPO / "projects/2026/12/13/tokyo-sky-view-factor/trial/stations_n02.geojson"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
W, H = 1920, 1080
TW, TH = 1280, 720
CREDIT = 34                     # レンダラーの出典の帯の高さ (切り落とす。出典は概要欄に書く)
PALACE = (139.7528, 35.6852)    # 皇居 (Exploration の円の中心)
MAGENTA = "#ff00ff"             # 山手線の輪をレンダラーに描かせ、画面上の位置を拾うための色

VIEWS = {
    "kanto": {"center": [139.74, 35.70], "zoom": 9.45},
}
WHITE, YELLOW, RED = (255, 255, 255), (255, 226, 40), (255, 60, 50)


# ---------------------------------------------------------------- 投影 (真上からの画)
def merc(lon, lat):
    x = (np.asarray(lon) + 180) / 360
    s = np.sin(np.radians(np.asarray(lat)))
    y = 0.5 - np.log((1 + s) / (1 - s)) / (4 * np.pi)
    return x, y


def to_px(view, lon, lat):
    ws = 512 * 2 ** view["zoom"]
    cx, cy = merc(*view["center"])
    x, y = merc(lon, lat)
    return (x - cx) * ws + W / 2, (y - cy) * ws + H / 2


# ---------------------------------------------------------------- データ
def data() -> None:
    import duckdb
    CACHE.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute("load spatial")
    import shapely
    from shapely.geometry import mapping
    geoms = [shapely.from_wkb(bytes(g)) for (g,) in con.execute(
        f"select ST_AsWKB(geometry) from '{ADMIN}' where code5 between '13101' and '13123'").fetchall()]
    wards = shapely.union_all([g.buffer(0.0003) for g in geoms]).buffer(-0.0003).simplify(0.0005)
    (CACHE / "wards23.geojson").write_text(json.dumps(mapping(wards)))
    # 1 km メッシュ (8 桁) の中心と人口。関東の範囲だけ
    t = con.execute(f"select KEY_CODE, T001100001 from '{MESH}'").fetchall()
    rows = []
    for k, v in t:
        try:
            c, p = str(k), int(v)
        except (TypeError, ValueError):
            continue
        if len(c) != 8:
            continue
        lat = int(c[0:2]) / 1.5 + int(c[4]) / 12 + int(c[6]) / 120 + 1 / 240
        lon = int(c[2:4]) + 100 + int(c[5]) / 8 + int(c[7]) / 80 + 1 / 160
        if 138.6 < lon < 141.0 and 34.8 < lat < 36.6:
            rows.append((lon, lat, p))
    np.save(CACHE / "mesh_kanto.npy", np.asarray(rows, np.float64))
    print("wards23.geojson,", len(rows), "meshes")


def yamanote_ring() -> list[list[float]]:
    from shapely.geometry import shape
    feats = sorted(json.loads(STATIONS.read_text())["features"], key=lambda f: f["properties"]["order"])
    ring = [[round(shape(f["geometry"]).centroid.x, 5), round(shape(f["geometry"]).centroid.y, 5)] for f in feats]
    return ring + [ring[0]]


# ---------------------------------------------------------------- 撮影の指定
def shots() -> None:
    (HERE / "shots").mkdir(exist_ok=True)
    base = {"width": W, "height": H, "fps": 30, "base": "seamlessphoto", "dem": "gsi", "hillshade": 0.3, "creditBar": True}

    def one(name, cam, overlays=(), **extra):
        spec = dict(base, **extra, shots=[{"duration": 1, "from": cam, "to": cam, "overlays": list(overlays)}])
        (HERE / "shots" / f"{name}.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1))

    # A と C の下地: 関東平野を真上から
    v = VIEWS["kanto"]
    one("kanto", {"center": v["center"], "zoom": v["zoom"], "pitch": 0, "bearing": 0})
    # B と F: 西新宿の超高層ビル街を南西の空から (PLATEAU++)
    pb = [{"manifest": "out/plateau-w/manifest.json", "heightOffset": -39},
          {"manifest": "out/plateau-e/manifest.json", "heightOffset": -39}]
    one("shinjuku", {"center": [139.6955, 35.6905], "zoom": 15.55, "pitch": 62, "bearing": 52},
        dem="gsi5a", plateauBuildings=pb, drawDistanceM=6000)
    one("shinjuku-near", {"center": [139.6925, 35.6900], "zoom": 16.2, "pitch": 66, "bearing": 52},
        dem="gsi5a", plateauBuildings=pb, drawDistanceM=6000)
    # D: 山手線の内側を南の東京湾の空から斜めに。輪をマゼンタで描かせて画面上の位置を拾う (写真だけの版も描く)
    cam = {"center": [139.722, 35.664], "zoom": 12.2, "pitch": 55, "bearing": 270}
    one("yamanote", cam)
    one("yamanote-ring", cam, [{"type": "line", "coords": yamanote_ring(), "color": MAGENTA, "width": 9}])
    # E: 千代田区と武蔵野市を真上から、同じ縮尺で
    one("chiyoda", {"center": [139.7600, 35.6905], "zoom": 15.2, "pitch": 0, "bearing": 0})
    one("musashino", {"center": [139.5660, 35.7090], "zoom": 15.2, "pitch": 0, "bearing": 0})
    print("wrote", sorted(p.name for p in (HERE / "shots").glob("*.json")))


# ---------------------------------------------------------------- 合成の部品
def frame(name: str) -> Image.Image:
    d = HERE / "out" / name / "frames"
    fs = sorted(d.glob("*.jpg")) + sorted(d.glob("*.png"))
    return Image.open(fs[0]).convert("RGB").resize((W, H), Image.LANCZOS)


def finish(im: Image.Image) -> Image.Image:
    """出典の帯を切り落とし、1280x720 にする。"""
    return im.convert("RGB").crop((0, 0, W, H - CREDIT)).resize((TW, TH), Image.LANCZOS)


def shade_top(im: Image.Image, h: int, a: int = 180) -> None:
    g = Image.new("L", im.size, 0)
    gd = ImageDraw.Draw(g)
    for yy in range(h):
        gd.line((0, yy, im.width, yy), fill=int(a * (1 - yy / h) ** 1.3))
    im.paste(Image.new("RGB", im.size, (2, 4, 10)), (0, 0), g)


def text(im: Image.Image, rows, xy=(44, 30), size=100, shade=True, stroke=10, gap=1.18) -> None:
    """rows: 行ごとに (文字, 色) の並び。左上に置き、上から暗い帯を敷く。"""
    f = ImageFont.truetype(FONT, size, index=0)
    if shade:
        shade_top(im, int(xy[1] + len(rows) * size * gap + 70))
    d = ImageDraw.Draw(im)
    y = xy[1]
    for row in rows:
        x = xy[0]
        for s, col in row:
            d.text((x, y), s, font=f, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0))
            x += d.textlength(s, font=f)
        y += int(size * gap)


def arrow(d: ImageDraw.ImageDraw, x0, y0, x1, y1, col=RED, w=22, head=58) -> None:
    ang = math.atan2(y1 - y0, x1 - x0)
    bx, by = x1 - head * 0.8 * math.cos(ang), y1 - head * 0.8 * math.sin(ang)
    tri = [(x1, y1), (bx + head * 0.6 * math.sin(ang), by - head * 0.6 * math.cos(ang)),
           (bx - head * 0.6 * math.sin(ang), by + head * 0.6 * math.cos(ang))]
    for c, ww, t in (((0, 0, 0), w + 10, 6), (col, w, 0)):
        d.line((x0, y0, bx, by), fill=c, width=ww)
        if t:
            cx, cy = sum(p[0] for p in tri) / 3, sum(p[1] for p in tri) / 3
            d.polygon([(cx + (px - cx) * 1.18, cy + (py - cy) * 1.18) for px, py in tri], fill=c)
        else:
            d.polygon(tri, fill=c)


def ring(d: ImageDraw.ImageDraw, x, y, rx, ry=None, col=RED, w=10):
    ry = ry or rx
    d.ellipse((x - rx, y - ry, x + rx, y + ry), outline=(0, 0, 0), width=w + 6)
    d.ellipse((x - rx, y - ry, x + rx, y + ry), outline=col, width=w)


def wards_mask(view) -> Image.Image:
    gj = json.loads((CACHE / "wards23.geojson").read_text())
    polys = [gj["coordinates"]] if gj["type"] == "Polygon" else gj["coordinates"]
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for poly in polys:
        a = np.asarray(poly[0])
        x, y = to_px(view, a[:, 0], a[:, 1])
        d.polygon(list(zip(x.tolist(), y.tolist())), fill=255)
    return m


def night(view) -> Image.Image:
    """1 km メッシュの人口を夜景のように光らせた画。海と陸は真上の写真を暗く沈めて下に敷く。"""
    a = np.load(CACHE / "mesh_kanto.npy")
    x, y = to_px(view, a[:, 0], a[:, 1])
    ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
    acc = np.zeros((H, W), np.float64)
    np.add.at(acc, (y[ok].astype(int), x[ok].astype(int)), a[ok, 2])
    # 1 km のマスは画面で数画素の間隔になる。マスの大きさに広げて、1 マスあたりの人口に戻す
    from scipy import ndimage
    side = 512 * 2 ** view["zoom"] / (40075.0 * math.cos(math.radians(PALACE[1])))
    sig = 0.55 * side
    acc = ndimage.gaussian_filter(acc, sig) * (2 * math.pi * sig * sig)
    lo, hi = np.log1p(300), np.log1p(60000)
    v = (np.log1p(acc) - lo) / (hi - lo)
    core = Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8))
    c = np.asarray(core, np.float32) / 255
    glow = np.asarray(core.filter(ImageFilter.GaussianBlur(4)), np.float32) / 255
    wide = np.asarray(core.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
    light = np.clip(c * 0.8 + glow * 0.3 + wide * 0.2, 0, 1.3)[..., None]
    photo = np.asarray(frame("kanto"), np.float32)
    bg = photo * 0.16 + np.array([4, 8, 22], np.float32)
    warm = np.array([255, 190, 100], np.float32)
    white = np.array([255, 248, 230], np.float32)
    img = bg + np.clip(light, 0, 1) * warm * 0.9 + np.clip(light - 0.85, 0, 1) * (white - warm)
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def save(im: Image.Image, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.jpg"
    im.convert("RGB").save(p, quality=90)
    print(p.name, p.stat().st_size // 1024, "KB")


# ---------------------------------------------------------------- 6 案
def a_kanto() -> None:
    """A 定番: 関東平野の空中写真、23 区を白く、外へ向かう赤い矢印 (先は画面の端の近くまで、縁は描かない)。"""
    v = VIEWS["kanto"]
    im = frame("kanto").convert("RGBA")
    m = wards_mask(v)
    fill = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    fill.putalpha(m.point(lambda p: 120 if p else 0))
    edge = m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(7))
    im.alpha_composite(fill)
    im.paste((255, 255, 255, 255), (0, 0), edge)
    d = ImageDraw.Draw(im)
    cx, cy = (float(t) for t in to_px(v, *PALACE))
    for deg, r0, r1 in ((200, 170, 860), (160, 170, 860), (125, 150, 560), (90, 140, 470), (55, 150, 560), (20, 170, 780),
                        (-20, 200, 860), (-55, 190, 620), (-90, 230, 520), (-125, 210, 660), (-160, 170, 860)):
        t = math.radians(deg)
        arrow(d, cx + r0 * math.cos(t), cy - r0 * math.sin(t), cx + r1 * math.cos(t), cy - r1 * math.sin(t), w=20, head=56)
    im = finish(im)
    text(im, [[("東京", YELLOW), ("を全部", WHITE)], [("平屋", YELLOW), ("にしたら？", WHITE)]], size=104)
    save(im, "A-kanto-arrows")


def b_shinjuku() -> None:
    """B 自前: 西新宿の超高層ビル街 (PLATEAU++)。「このビル街を全部 1 階建てに」。"""
    im = finish(frame("shinjuku"))
    text(im, [[("このビル街", YELLOW), ("を", WHITE)], [("全部", WHITE), ("1階建て", YELLOW), ("に！？", WHITE)]], size=104)
    save(im, "B-shinjuku-3d")


def c_your_town() -> None:
    """C 自前: 関東の人口の夜景。23 区から外へ、同じ間隔の波紋が何重にも広がる (どの輪も答えではない)。"""
    v = VIEWS["kanto"]
    im = night(v).convert("RGBA")
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cx, cy = (float(t) for t in to_px(v, *PALACE))
    px_km = 512 * 2 ** v["zoom"] / (40075.0 * math.cos(math.radians(PALACE[1])))
    for i, km in enumerate(range(19, 90, 8)):   # 答えの半径 15.2, 28.3, 32.4, 37.3 km のどれにも重ねない
        r = km * px_km
        a = int(200 * (1 - i / 9) ** 1.2)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(120, 220, 255, min(255, a + 60)), width=6)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.2)))
    im = finish(im)
    text(im, [[("あなたの街", YELLOW), ("まで", WHITE)], [("東京", WHITE), ("になる？", WHITE)]], size=108)
    save(im, "C-your-town-night")


def d_yamanote() -> None:
    """D: 山手線の内側を、画面の上へ抜ける半透明の柱に押し出す (高さは描かない、上端を見せない)。"""
    base = frame("yamanote")
    ringed = np.asarray(frame("yamanote-ring"), np.int16)
    mag = (ringed[..., 0] > 200) & (ringed[..., 1] < 90) & (ringed[..., 2] > 200)
    m = Image.fromarray((mag * 255).astype(np.uint8))
    # 輪の線から内側を塗りつぶす (床の形)
    from scipy import ndimage
    inside = ndimage.binary_fill_holes(ndimage.binary_closing(mag, iterations=4))
    foot = Image.fromarray((inside * 255).astype(np.uint8))
    rgba = base.convert("RGBA")
    # 壁: 床の形を上へずらしながら重ねる (上端は画面の外)。地面の近くほど濃く、上へ行くほど薄くする
    ys, xs = np.nonzero(inside)
    top = int(ys.min()) if len(ys) else 300
    walls = np.zeros((H, W), bool)
    fa = np.asarray(foot) > 0
    for k in range(0, top + 40, 3):
        walls[: H - k] |= fa[k:]
    rows = np.linspace(0, 1, H)[:, None]
    alpha = np.where(walls, 70 + 90 * rows, 0) + np.where(inside, 40, 0)
    lay = np.zeros((H, W, 4), np.uint8)
    lay[..., 0], lay[..., 1], lay[..., 2] = 255, 150, 50
    lay[..., 3] = np.clip(alpha, 0, 255).astype(np.uint8)
    rgba.alpha_composite(Image.fromarray(lay, "RGBA"))
    d = ImageDraw.Draw(rgba)
    # 縦の稜線: 輪のいちばん左と右から真上へ
    for x0 in (int(xs.min()), int(xs.max())):
        y0 = int(ys[xs == x0].mean())
        d.line((x0, y0, x0, 0), fill=(255, 225, 150, 255), width=6)
    # 輪の縁 (床)
    edge = Image.new("RGBA", (W, H), (255, 225, 150, 0))
    edge.putalpha(m.filter(ImageFilter.MaxFilter(5)).point(lambda p: 255 if p else 0))
    rgba.alpha_composite(edge)
    im = finish(rgba)
    text(im, [[("日本人全員", YELLOW), ("が", WHITE)], [("山手線の内側", WHITE)], [("に住んだら？", WHITE)]], size=96)
    save(im, "D-yamanote-pillar")


def e_two_towns() -> None:
    """E 定番の左右の割り: 千代田区と武蔵野市を真上から同じ縮尺で。どちらが地面を覆うかは描かない。"""
    l = finish(frame("chiyoda"))
    r = finish(frame("musashino"))
    im = Image.new("RGB", (TW, TH))
    im.paste(l.crop((TW // 4, 0, TW // 4 + TW // 2, TH)), (0, 0))
    im.paste(r.crop((TW // 4, 0, TW // 4 + TW // 2, TH)), (TW // 2, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((TW // 2 - 5, 0, TW // 2 + 5, TH), fill=(255, 255, 255))
    shade_top(im, 330, 200)
    f = ImageFont.truetype(FONT, 60, index=0)
    for x, s in ((TW // 4, "都心"), (3 * TW // 4, "郊外")):
        w = d.textlength(s, font=f)
        d.text((x - w / 2, TH - 150), s, font=f, fill=WHITE, stroke_width=8, stroke_fill=(0, 0, 0))
    text(im, [[("屋根", YELLOW), ("が多いのは", WHITE)], [("どっち？", WHITE)]], size=104, shade=False)
    save(im, "E-center-vs-suburb")


def f_towers() -> None:
    """F 素朴な説: 超高層ビルを赤で囲み「超高層が無ければ東京は縮む？」。"""
    im = finish(frame("shinjuku-near"))
    d = ImageDraw.Draw(im)
    ring(d, 800, 345, 340, 235, w=11)
    text(im, [[("超高層ビル", YELLOW), ("が", WHITE)], [("無ければ、東京は", WHITE)], [("小さくなる？", WHITE)]], size=88)
    save(im, "F-towers-question")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "data":
        data()
        return
    if len(sys.argv) > 1 and sys.argv[1] == "shots":
        shots()
        return
    only = sys.argv[1:] or list("abcdef")
    for k, fn in (("a", a_kanto), ("b", b_shinjuku), ("c", c_your_town), ("d", d_yamanote), ("e", e_two_towns),
                  ("f", f_towers)):
        if k in only:
            fn()


if __name__ == "__main__":
    main()
