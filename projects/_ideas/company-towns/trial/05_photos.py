"""昔と今の空中写真を、同じ縮尺で左右に並べる。

写真: 国土地理院 地理院タイル (ort_USA10 1945〜50 年、ort_old10 1961〜69 年、gazo1 1974〜78 年、seamlessphoto 最新)。出典は画像に書く。
タイルは 1 枚ずつ取り、tmp/.cache/company-towns/tiles/ に残す。
敷地と線路の線: OpenStreetMap (2026-08-31 の抽出)、ODbL。
使い方: python3 05_photos.py <名前|all>
"""
from pathlib import Path
import sys, math, time, io, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[4]; C = ROOT / "tmp/.cache/company-towns"; OUT = Path(__file__).parent / "out"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
LAY = {"ort_USA10": ("png", "1945〜1950 年"), "ort_old10": ("png", "1961〜1969 年"), "gazo1": ("jpg", "1974〜1978 年"), "gazo2": ("jpg", "1979〜1983 年"), "gazo4": ("jpg", "1988〜1990 年"), "seamlessphoto": ("jpg", "最近")}
def tile(l, z, x, y):
    p = C / f"tiles/{l}_{z}_{x}_{y}"
    if not p.exists():
        p.parent.mkdir(exist_ok=True)
        try: b = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/{l}/{z}/{x}/{y}.{LAY[l][0]}", timeout=30).read()
        except Exception as e: b = b"" if "404" in str(e) else None
        if b is None: return None
        p.write_bytes(b); time.sleep(.05)
    b = p.read_bytes()
    return Image.open(io.BytesIO(b)).convert("RGBA") if b else None
def px(lon, lat, z):
    n = 256 * 2 ** z; return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
def photo(l, lon, lat, km, size):
    mpp = km * 1000 / size
    z = min(17 if l not in ("gazo1", "gazo2", "gazo4") else 17, math.ceil(math.log2(156543.03 * math.cos(math.radians(lat)) / mpp)))
    m = 156543.03 * math.cos(math.radians(lat)) / 2 ** z; w = km * 1000 / m
    cx, cy = px(lon, lat, z); x0, y0 = cx - w / 2, cy - w / 2
    im = Image.new("RGBA", (int(w), int(w)), (40, 40, 40, 255))
    for x in range(int(x0 // 256), int((x0 + w) // 256) + 1):
        for y in range(int(y0 // 256), int((y0 + w) // 256) + 1):
            t = tile(l, z, x, y)
            if t: im.alpha_composite(t, (max(0, int(x * 256 - x0)), max(0, int(y * 256 - y0))), (max(0, -int(x * 256 - x0)), max(0, -int(y * 256 - y0))))
    return im.convert("RGB").resize((size, size), Image.LANCZOS), (x0, y0, w, z)
def lines(geoms, fr, size):
    x0, y0, w, z = fr; s = size / w
    for g in geoms:
        for h in getattr(g, "geoms", [g]):
            c = h.exterior.coords if h.geom_type == "Polygon" else h.coords
            yield [((px(a[0], a[1], z)[0] - x0) * s, (px(a[0], a[1], z)[1] - y0) * s) for a in c]
def sheet(name, title, lon, lat, km, layers, polys=(), rails=(), labels=(), size=900):
    H = 110; im = Image.new("RGB", (size * len(layers) + 10 * (len(layers) - 1), size + H), "white"); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 40); g = ImageFont.truetype(FONT, 24)
    d.text((16, 6), title, font=f, fill="black")
    for i, l in enumerate(layers):
        ph, fr = photo(l, lon, lat, km, size); q = ImageDraw.Draw(ph)
        for c in lines(polys, fr, size): q.line(c, fill=(255, 220, 0), width=4)
        for c in lines(rails, fr, size): q.line(c, fill=(0, 230, 255), width=4)
        for t, a, b in labels:
            X, Y = px(a, b, fr[3]); X = (X - fr[0]) * size / fr[2]; Y = (Y - fr[1]) * size / fr[2]
            q.ellipse((X - 7, Y - 7, X + 7, Y + 7), fill="red", outline="white"); q.text((X + 12, Y - 16), t, font=g, fill="white", stroke_width=4, stroke_fill="black")
        q.text((14, 10), LAY[l][1], font=f, fill="white", stroke_width=5, stroke_fill="black")
        L = size / km; q.line((size - 30 - L, size - 30, size - 30, size - 30), fill="white", width=8); q.text((size - 30 - L, size - 68), "1 km", font=g, fill="white", stroke_width=4, stroke_fill="black")
        im.paste(ph, (i * (size + 10), 64))
    d.text((16, size + 70), "写真: 国土地理院 地理院タイル (空中写真)　線: © OpenStreetMap contributors", font=g, fill="black")
    for qv in (85, 75, 65, 55):
        im.convert("P", palette=Image.ADAPTIVE, colors=256 if qv > 70 else 64).save(OUT / f"{name}.png", optimize=True)
        if (OUT / f"{name}.png").stat().st_size < 1e6: break
        im = im.resize((int(im.width * .85), int(im.height * .85)), Image.LANCZOS)
    print(name, im.size, (OUT / f"{name}.png").stat().st_size)

if __name__ == "__main__":
    import geopandas as gpd
    I = C / "osm/ind.gpkg"
    def poly(name): return [x for x in gpd.read_file(I, where=f"name = '{name}'").geometry]
    L3 = ["ort_old10", "gazo1", "seamlessphoto"]
    J = {
        "miyawaka-plant": lambda: sheet("miyawaka-plant", "宮若市: 田んぼの間の丘に、自動車の工場ができた", 130.636, 33.759, 3.4, L3, poly("トヨタ自動車 九州工場"), size=760),
        "miyawaka-coal": lambda: sheet("miyawaka-coal", "宮若市 大之浦: 炭鉱と長屋の街だった所", 130.675, 33.713, 3, L3, labels=[("石炭記念館 (昔の小学校)", 130.670395, 33.71278)], size=760),
        "fuchu": lambda: sheet("fuchu", "府中町: 川に沿って細長く並ぶ工場", 132.503, 34.374, 2.6, ["ort_USA10", "ort_old10", "seamlessphoto"], size=760),
        "murayama": lambda: sheet("murayama", "武蔵村山市: 自動車の工場とテストコースの跡", 139.386, 35.738, 3.2, L3, size=760),
        "toyota": lambda: sheet("toyota", "豊田市: 本社の工場のまわりが街になった", 137.1549, 35.0575, 4.4, L3, poly("トヨタ自動車株 本社工場"), size=760),
        "kamaishi": lambda: sheet("kamaishi", "釜石市: 製鉄所と港の街", 141.875, 39.272, 2.6, ["gazo1", "seamlessphoto"], size=900),
    }
    for n in (J if len(sys.argv) < 2 or sys.argv[1] == "all" else sys.argv[1:]): J[n]()
