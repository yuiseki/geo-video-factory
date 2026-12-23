"""全蓋アーケードの候補を OSM から取り出し、つながりごとにまとめる。

再現の手順 (リポジトリの根から):
  1. japan-260831.osm.pbf (OpenStreetMap、ODbL) から、次の 2 つを作って CACHE に置く
     osmium tags-filter -o arcade.osm.pbf japan-260831.osm.pbf w/covered w/arcade nwr/building=roof
     osmium tags-filter -o shops.osm.pbf japan-260831.osm.pbf nw/shop nw/amenity=restaurant,cafe,bar,pub,izakaya,fast_food,pharmacy,bank
     それぞれ osmium export -f geojsonseq -x print_record_separator=false --add-unique-id=type_id で arcade.geojsonl、shops.geojsonl にする
  2. python3 projects/_ideas/arcade-shopping-streets/trial/01_osm_clusters.py

数え方 (計算の前に決めた):
  - 道の全部を覆う屋根 (全蓋) だけを数える。歩道だけの屋根 (片側) は入れない。
  - 屋根のすき間が 30 m 以内なら、交差点をはさんだ続きと見て「つながった長さ」に足す。すき間の長さは足さない。
  - 名前が変わっても、屋根が続いていれば 1 つのつながりと数える。
  - 「つながった長さ」(枝分かれも足す) と「1 本の長さ」(そのつながりの中で、端から端までいちばん長い道のり) を分ける。
"""
import json, sys
from pathlib import Path
import geopandas as gpd, numpy as np, pandas as pd
from shapely.geometry import shape, LineString
from shapely.strtree import STRtree
ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "tmp/.cache/arcade-shopping-streets"
ROAD = {"pedestrian", "residential", "unclassified", "tertiary", "living_street", "service", "secondary", "primary", "road"}
FOOT = {"footway", "path"}
NG_NAME = ("地下", "駅", "通路", "デッキ", "病院", "橋", "トンネル", "歩道橋")

ways = []
for l in open(C / "arcade.geojsonl"):
    f = json.loads(l); p = f["properties"]; g = f["geometry"]
    if g["type"] != "LineString" or "highway" not in p: continue
    if p.get("covered", "no") not in ("yes", "arcade") and p.get("arcade") != "yes": continue
    if p["highway"] not in ROAD | FOOT: continue
    if p.get("indoor") in ("yes", "room") or p.get("service") in ("parking_aisle", "driveway", "drive-through"): continue
    if p.get("tunnel") not in (None, "no") : continue
    try:
        if float(p.get("layer", 0)) < 0 or float(str(p.get("level", 0)).split(";")[0]) != 0: continue
    except ValueError: pass
    if p.get("footway") in ("crossing",): continue
    ways.append(dict(id=f["id"], hw=p["highway"], cov=p.get("covered"), name=p.get("name", ""), footway=p.get("footway", ""), bridge=p.get("bridge",""), geometry=shape(g)))
w = gpd.GeoDataFrame(ways, crs=4326)
# 横に並んだ面の図法を避けるため、中央の経度で帯を分けた正距の近似 (緯度ごとに縮尺を直す) を使わず、UTM 帯ごとに長さを測る
w["len"] = 0.0; lon = w.geometry.representative_point().x; w["utm"] = (32600 + ((lon + 180) // 6 + 1)).astype(int)
parts = []
for z, d in w.groupby("utm"):
    d = d.to_crs(z); d["len"] = d.length
    s = gpd.GeoDataFrame({"n": 1}, geometry=[], crs=z) if False else None
    tree = STRtree(d.geometry.values); a, b = tree.query(d.geometry.values, predicate="dwithin", distance=30)
    par = list(range(len(d)))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i, j in zip(a, b):
        if i < j: par[find(i)] = find(j)
    d["cl"] = [f"{z}-{find(i)}" for i in range(len(d))]
    parts.append(d)
shops = []
for l in open(C / "shops.geojsonl"):
    f = json.loads(l); g = shape(f["geometry"]); shops.append(g if g.geom_type == "Point" else g.representative_point())
s = gpd.GeoDataFrame(geometry=shops, crs=4326)
out = []; allw = []
for d in parts:
    z = d.crs; sz = s.cx[slice(*(lambda b: (b[0]-.01, b[2]+.01))(d.to_crs(4326).total_bounds)), :].to_crs(z)
    cl = d.dissolve("cl", aggfunc={"len": "sum", "hw": lambda x: "|".join(sorted(set(x))), "cov": lambda x: "|".join(sorted({str(i) for i in x})), "name": lambda x: "|".join(sorted(set(x) - {""})), "id": "count"})
    tr = STRtree(sz.geometry.values); i, _ = tr.query(cl.geometry.values, predicate="dwithin", distance=25)
    cl["shops"] = np.bincount(i, minlength=len(cl))
    cl["road_len"] = d[d.hw.isin(ROAD)].groupby("cl")["len"].sum(); cl["road_len"] = cl.road_len.fillna(0)
    out.append(cl.reset_index().to_crs(4326)); allw.append(d.to_crs(4326))
cl = pd.concat(out); W = pd.concat(allw)
W.to_parquet(C / "osm_ways.parquet"); cl.to_parquet(C / "osm_clusters.parquet")
print(len(W), len(cl), (cl.len >= 50).sum())
t = cl[(cl.len >= 60)]; print("60m+", len(t), "shops>=3", (t.shops >= 3).sum(), "named", (t.name != "").sum())
