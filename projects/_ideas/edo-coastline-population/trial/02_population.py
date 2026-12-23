"""昔は海だった陸地に住む人を、2020 年国勢調査の 250 m メッシュで数える。境の扱いで動く幅も出す。

出典: 令和2年国勢調査 4分の1地域メッシュ T001102 (総務省統計局、e-Stat、CC BY 4.0 互換)、
      令和2年国勢調査 小地域の境界と人口 (同)
再現: 01_reclaimed_land.py のあとに
  HF_DATA=<手元のデータの親フォルダ> systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 \
     -p CPUQuota=250% -- python3 projects/_ideas/edo-coastline-population/trial/02_population.py

数え方 (人口の割り振り):
  center: マスの中心が範囲に入れば全員、入らなければ 0
  area: マスの陸地のうち範囲に入る面積の割合で人を分ける (本命)
  inside: 陸地の 99 % 以上が範囲に入るマスだけ (少ないほうの端)
  touch: 陸地の 1 % 以上が範囲に入るマスの全員 (多いほうの端)
  chocho: 町丁・字の多角形で、同じく陸地の面積の割合で分ける (別の統計での照合)
"""
import os
from pathlib import Path
import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from shapely.geometry import box, LineString, Point, Polygon

REPO = Path(__file__).resolve().parents[4]
HF = Path(os.environ["HF_DATA"])
OUT = REPO / "tmp/.cache/edo-coastline-population/out"
CRS = "EPSG:6677"
PREF = {"13": "東京都", "14": "神奈川県", "12": "千葉県"}
L = lambda n: shapely.union_all(gpd.read_file(OUT / "reclaimed.gpkg", layer=n).geometry.values)
P = lambda lon, lat: gpd.GeoSeries([Point(lon, lat)], crs=4612).to_crs(CRS).iloc[0]
G = lambda pts: Polygon([(P(*p).x, P(*p).y) for p in pts])

CLIP = gpd.GeoSeries([box(139.58, 35.20, 140.20, 35.74)], crs=4612).to_crs(CRS).iloc[0]  # 湾岸だけに絞る
after, before, water, land = (L(n).intersection(CLIP) for n in ("after1909", "before1909", "water_now", "land_now"))

# 小名木川より北、隅田川と荒川の間。小名木川を家康の頃の海岸線とみる説では海に入らない。
north_onagi = G([(139.7885, 35.7200), (139.7905, 35.6990), (139.7945, 35.6838), (139.8200, 35.68535), (139.8480, 35.6872), (139.8600, 35.7200)])
before_n = before.intersection(north_onagi)
before_s = before.difference(before_n)

# 吉田新田 (1656 から 1667 年に入海を埋めた。旧水部には入っていない)。大岡川、中村川、JR 根岸線の間。
ring = G([(139.6150, 35.4346), (139.6150, 35.4460), (139.6325, 35.4487), (139.6366, 35.4433), (139.6431, 35.4384), (139.6300, 35.4290), (139.6218, 35.4326)])
dry = land.difference(water.buffer(3)).intersection(ring)
yoshida = [p for p in shapely.get_parts(dry) if p.contains(P(139.6300, 35.4415))][0]
gpd.GeoDataFrame({"name": ["yoshida", "north_onagi"]}, geometry=[yoshida, before_n], crs=CRS).to_file(OUT / "extra.gpkg")
print("吉田新田の面積 km2", round(yoshida.area / 1e6, 3), " 小名木川の北 km2", round(before_n.area / 1e6, 2))

ZONES = {"after": after, "before_s": before_s, "before_n": before_n, "yoshida": yoshida}


def mesh_poly(k):
    la, lo = int(k[:2]) / 1.5, int(k[2:4]) + 100
    la += int(k[4]) / 12; lo += int(k[5]) / 8
    la += int(k[6]) / 120; lo += int(k[7]) / 80
    h, w = 1 / 240, 1 / 160
    for d in k[8:]:
        d = int(d) - 1
        la += h * (d // 2); lo += w * (d % 2)
        h /= 2; w /= 2
    return box(lo, la, lo + 2 * w, la + 2 * h)


def pieces(geom, step=1000):
    """大きい多角形を 1 km 角の小片に切る。切らずに重ねると極端に遅い。"""
    parts = shapely.get_parts(geom)
    x0, y0, x1, y1 = shapely.total_bounds(parts)
    grid = np.array([box(x, y, x + step, y + step) for x in np.arange(x0, x1, step) for y in np.arange(y0, y1, step)])
    gi, pi = shapely.STRtree(parts).query(grid, predicate="intersects")
    cut = shapely.intersection(parts[pi], grid[gi])
    return cut[shapely.area(cut) > 0]


PIECES = {k: pieces(v) for k, v in dict(land=land, **ZONES).items()}


def shares(g):
    """多角形ごとに、陸地の面積と、範囲ごとの面積を付ける。"""
    g = g.copy()
    v = g.geometry.values.to_numpy() if hasattr(g.geometry.values, "to_numpy") else np.array(g.geometry.values)
    for z, ps in PIECES.items():
        i, j = shapely.STRtree(ps).query(v, predicate="intersects")
        g[z] = np.bincount(i, weights=shapely.area(shapely.intersection(v[i], ps[j])), minlength=len(g))
    return g


m = pd.read_parquet(HF / "__published/estat-census-mesh-250m-2020/data/parquet/T001102.parquet", columns=["prefecture", "KEY_CODE", "T001102001"])
m = m[m.prefecture.isin(PREF) & m.KEY_CODE.str[:4].isin(["5239", "5339", "5340"])]
m["pop"] = pd.to_numeric(m.T001102001, errors="coerce").fillna(0)
m = gpd.GeoDataFrame(m, geometry=[mesh_poly(k) for k in m.KEY_CODE], crs=4612).to_crs(CRS)
allz = shapely.union_all([z.envelope for z in ZONES.values()]).buffer(500)
m = shares(m[m.intersects(allz)].reset_index(drop=True))
cen = m.geometry.centroid
for z, geom in ZONES.items():
    m["c_" + z] = shapely.contains(geom, cen.values)

SETS = {
    "明治の地図のあと": ["after"],
    "1600年頃、狭い案 (小名木川の南だけ)": ["after", "before_s"],
    "1600年頃、国交省の図": ["after", "before_s", "before_n"],
    "1600年頃、国交省の図と吉田新田": ["after", "before_s", "before_n", "yoshida"],
}
rows = []
for s, zs in SETS.items():
    f = (m[zs].sum(axis=1) / m.land.where(m.land > 1)).fillna(0).clip(0, 1)
    v = {"center": m["pop"] * m[["c_" + z for z in zs]].any(axis=1), "area": m["pop"] * f,
         "inside": m["pop"] * (f >= .99), "touch": m["pop"] * (f >= .01)}
    for how, x in v.items():
        t = x.groupby(m.prefecture).sum()
        rows.append(dict(範囲=s, 数え方=how, 合計=round(x.sum()), **{n: round(t.get(k, 0)) for k, n in PREF.items()}))

b = pd.concat([pd.read_parquet(HF / f"__published/estat-boundary-2020/data/parquet/r2ka{k}.parquet", columns=["PREF", "CITY", "CITY_NAME", "S_NAME", "HCODE", "KIGO_E", "JINKO", "geometry"]) for k in PREF])
b = gpd.GeoDataFrame(b.drop(columns="geometry"), geometry=shapely.from_wkb(b.geometry.values), crs=4612).to_crs(CRS)
b["geometry"] = b.geometry.make_valid()
b["pop"] = pd.to_numeric(b.JINKO, errors="coerce").fillna(0)
b = b[b.intersects(allz) & (b["pop"] > 0)].reset_index(drop=True)
b = shares(b)
for z in ZONES:
    b["p_" + z] = b["pop"] * (b[z] / b.land.where(b.land > 1)).fillna(0).clip(0, 1)
for s, zs in SETS.items():
    x = b[["p_" + z for z in zs]].sum(axis=1)
    t = x.groupby(b.PREF).sum()
    rows.append(dict(範囲=s, 数え方="chocho", 合計=round(x.sum()), **{n: round(t.get(k, 0)) for k, n in PREF.items()}))
r = pd.DataFrame(rows).sort_values(["範囲", "数え方"])
r.to_csv(OUT / "population.csv", index=False)
print(r.to_string(index=False))
c = b.groupby(["PREF", "CITY_NAME"])[["p_" + z for z in ZONES]].sum()
c["sum"] = c.sum(axis=1)
tot = pd.concat([pd.read_parquet(HF / f"__published/estat-boundary-2020/data/parquet/r2ka{k}.parquet", columns=["PREF", "CITY_NAME", "JINKO", "HCODE"]) for k in PREF])
tot = tot[tot.HCODE.astype(int) == 8101] if (tot.HCODE.astype(int) == 8101).any() else tot
tot["JINKO"] = pd.to_numeric(tot.JINKO, errors="coerce")
c["city_pop"] = tot.groupby(["PREF", "CITY_NAME"]).JINKO.sum()
c["pct"] = c["sum"] / c.city_pop * 100
c = c[c["sum"] > 0.5].sort_values("sum", ascending=False).round(1)
c.to_csv(OUT / "by_city.csv")
print(c.to_string())
b.drop(columns="geometry").to_csv(OUT / "by_chocho.csv", index=False)
m.drop(columns="geometry").to_csv(OUT / "by_mesh.csv", index=False)
for z, g in ZONES.items():
    print(z, "面積 km2", round(g.area / 1e6, 1))
