"""1) 国土地理院の地形分類 (ベクトルタイル、自然地形) の「旧水部」と範囲を突き合わせる。
2) 土地履歴調査が無い市原市の南から富津市までの埋立地の人口を、同じタイルで見る。
3) 埋めた年代ごとに、住む人の年齢、標高、人のいない土地の割合を比べる。

出典: 国土地理院 地形分類 (自然地形) https://cyberjapandata.gsi.go.jp/xyz/experimental_landformclassification1/{z}/{x}/{y}.geojson
      (国土地理院コンテンツ利用規約)。ズーム 14 を tmp/.cache/edo-coastline-population/tiles/lf1/{x}_{y}.geojson に置く。
      コード 5010301 = 旧水部
      標高は lowland-population の trial が作る resampled.parquet (国土地理院の標高タイル、国土数値情報 G04-d)
再現: 02_population.py のあとに、同じ囲み方 (systemd-run と HF_DATA) で実行する。
"""
import glob
import json
import os
from pathlib import Path
import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from shapely.geometry import box, shape

REPO = Path(__file__).resolve().parents[4]
HF = Path(os.environ["HF_DATA"])
C = REPO / "tmp/.cache/edo-coastline-population"
OUT = C / "out"
CRS = "EPSG:6677"
polys = []
for f in glob.glob(str(C / "tiles/lf1/*.geojson")):
    if os.path.getsize(f):
        polys += [shape(x["geometry"]) for x in json.load(open(f))["features"] if x["properties"].get("code") == "5010301"]
g = gpd.GeoSeries(polys, crs=4326).to_crs(CRS).make_valid()
u = g.buffer(1).union_all()
gsi = gpd.GeoDataFrame(geometry=[u], crs=CRS).explode()
gsi = gsi[gsi.area > 2e4]
gsi.to_file(OUT / "gsi_oldwater.gpkg")
L = lambda n: gpd.read_file(OUT / "reclaimed.gpkg", layer=n)
print("国土地理院の旧水部 km2", round(gsi.area.sum() / 1e6, 1))
for n in ("after1909", "before1909"):
    a = L(n)
    x = gpd.overlay(a[["geometry"]], gsi[["geometry"]], how="intersection").area.sum()
    print(n, "のうち国土地理院でも旧水部:", round(100 * x / a.area.sum(), 1), "%")

m = pd.read_csv(OUT / "by_mesh.csv", dtype={"KEY_CODE": str, "prefecture": str})
cols = {"T001102004": "kids", "T001102019": "65up", "T001102034": "hh", "T001102031": "foreign"}
c = pd.read_parquet(HF / "__published/estat-census-mesh-250m-2020/data/parquet/T001102.parquet", columns=["prefecture", "KEY_CODE", "HTKSYORI", *cols])
c = c[c.prefecture.isin(["12", "13", "14"])].rename(columns=cols)
for k in cols.values():
    c[k] = pd.to_numeric(c[k], errors="coerce")
m = m.merge(c, on=["prefecture", "KEY_CODE"])
e = pd.read_parquet(REPO / "tmp/.cache/lowland-population/out/resampled.parquet", columns=["c", "prefecture", "elev_best"])
e["c"] = e.c.astype(str); e["prefecture"] = e.prefecture.astype(str)
m = m.merge(e, left_on=["prefecture", "KEY_CODE"], right_on=["prefecture", "c"], how="left")
print("年代ごと (マスの半分以上が範囲に入るマスだけ)")
for z in ("after", "before_s", "before_n", "yoshida"):
    s = m[(m[z] / m.land.clip(lower=1)) >= .5]
    k = s[s.kids.notna() & s["65up"].notna()]
    q = s[s.elev_best.notna()]
    w = q["pop"]
    print(z, "人", int(s["pop"].sum()), "15歳未満%", round(100 * k.kids.sum() / k["pop"].sum(), 1), "65歳以上%", round(100 * k["65up"].sum() / k["pop"].sum(), 1),
          "外国人%", round(100 * s.foreign.sum() / s["pop"].sum(), 1), "1世帯の人数", round(s["pop"].sum() / s.hh.sum(), 2),
          "人口で重みを付けた標高 m", round((q.elev_best * w).sum() / w.sum(), 2), "海面以下に住む人%", round(100 * w[q.elev_best <= 0].sum() / w.sum(), 1),
          "人のいるマスの陸地 km2", round(s[z].sum() / 1e6, 1))
# 千葉県の南 (市原市の南から富津市): 国土地理院の旧水部だけを使う
south = gsi.clip(gpd.GeoSeries([box(139.80, 35.28, 140.14, 35.5035)], crs=4612).to_crs(CRS).iloc[0])
b = pd.read_parquet(HF / "__published/estat-boundary-2020/data/parquet/r2ka12.parquet", columns=["CITY_NAME", "S_NAME", "JINKO", "geometry"])
b = gpd.GeoDataFrame(b.drop(columns="geometry"), geometry=shapely.from_wkb(b.geometry.values), crs=4612).cx[139.78:140.15, 35.27:35.51].to_crs(CRS)
b["geometry"] = b.geometry.make_valid(); b["pop"] = pd.to_numeric(b.JINKO, errors="coerce").fillna(0); b["a"] = b.area
x = gpd.overlay(b, south[["geometry"]], how="intersection", keep_geom_type=True)
x["p"] = x["pop"] * x.area / x.a
print("千葉県の南の旧水部 km2", round(south.area.sum() / 1e6, 1), "人", round(x.p.sum())); print(x.groupby("CITY_NAME").p.sum().round().to_string())
print(x.sort_values("p", ascending=False)[["CITY_NAME", "S_NAME", "p"]].head(8).to_string())
