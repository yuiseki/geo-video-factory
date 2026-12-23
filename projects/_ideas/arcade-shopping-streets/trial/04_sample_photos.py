"""無作為に選んだ 24 の市区の中心 1 km 四方を、国土地理院の空中写真 (seamlessphoto、出典を書けば使える) で並べる。

選び方 (見る前に決めた): 人口 5 万人以上の市と東京 23 区から、東 12、西 12 を乱数 (種 20261224) で選ぶ。
東は三重県まで、西は滋賀県から。中心は、その市で公示地価 (KSJ L01) がいちばん高い地点。
第 1 引数は地価公示の parquet。写真は 1 枚ずつ順に取り、CACHE の tiles に残す。
写真には印を描かない。目で屋根を探したあとに、OSM と一覧の有無を突き合わせる。
"""
import sys, time, math, urllib.request, io
from pathlib import Path
import geopandas as gpd, pandas as pd, numpy as np
from PIL import Image, ImageDraw
C = Path(__file__).resolve().parents[4] / "tmp/.cache/arcade-shopping-streets"; T = C / "tiles"; T.mkdir(exist_ok=True); (C / "sample").mkdir(exist_ok=True)
EAST = "北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県 三重県".split()
def tile(z, x, y, src="seamlessphoto", ext="jpg"):
    p = T / f"{src}-{z}-{x}-{y}.{ext}"
    if not p.exists():
        time.sleep(.05)
        rq = urllib.request.Request(f"https://cyberjapandata.gsi.go.jp/xyz/{src}/{z}/{x}/{y}.{ext}", headers={"User-Agent": "geo-research-script"})
        try: p.write_bytes(urllib.request.urlopen(rq, timeout=30).read())
        except urllib.error.HTTPError: return Image.new("RGB", (256, 256), "gray")
    return Image.open(p).convert("RGB")
def xy(lon, lat, z):
    n = 2**z * 256; return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
def photo(lon, lat, size_m=1000, z=18, px=1500, src="seamlessphoto", ext="jpg"):
    r = 156543.03392 * math.cos(math.radians(lat)) / 2**z; h = size_m / r / 2; cx, cy = xy(lon, lat, z)
    x0, y0, x1, y1 = cx - h, cy - h, cx + h, cy + h; tx0, ty0 = int(x0 // 256), int(y0 // 256)
    im = Image.new("RGB", ((int(x1 // 256) - tx0 + 1) * 256, (int(y1 // 256) - ty0 + 1) * 256))
    for i in range(tx0, int(x1 // 256) + 1):
        for j in range(ty0, int(y1 // 256) + 1): im.paste(tile(z, i, j, src, ext), ((i - tx0) * 256, (j - ty0) * 256))
    return im.crop((int(x0 - tx0 * 256), int(y0 - ty0 * 256), int(x1 - tx0 * 256), int(y1 - ty0 * 256))).resize((px, px), Image.LANCZOS)
if __name__ == "__main__":
    M = gpd.read_parquet(C / "muni.parquet"); g = M.dissolve(["pref", "city"], aggfunc={"population": "sum"}).reset_index()
    g = g[(g.population >= 50000) & g.city.str.contains("[市区]$")]; g["side"] = np.where(g.pref.isin(EAST), "E", "W")
    s = pd.concat([d.sort_values(["pref", "city"]).sample(12, random_state=20261224) for _, d in g.groupby("side")])
    L = pd.read_parquet(sys.argv[1], columns=["lon", "lat", "price_yen"]); L = gpd.GeoDataFrame(L, geometry=gpd.points_from_xy(L.lon, L.lat), crs=4326); pc = "price_yen"
    rows = []
    for r in s.itertuples():
        d = L[L.within(r.geometry)]; b = d.loc[pd.to_numeric(d[pc]).idxmax()]; p = b.geometry
        rows.append((r.side, r.pref, r.city, int(r.population), round(p.x, 6), round(p.y, 6)))
    o = pd.DataFrame(rows, columns=["side", "pref", "city", "pop", "lon", "lat"]); o.to_csv(C / "sample.csv", index=False); print(o.to_string())
    print("母数", g.groupby("side").size().to_dict())
    for i, r in o.iterrows(): photo(r.lon, r.lat).save(C / f"sample/{i:02d}.jpg", quality=88)
