"""江戸時代の道の長さ、国道 1 号との重なり、鉄道との離れ方を測る。

再現の手順 (リポジトリの根で、01_stations.py のあとに実行する)
  1. 手元の OpenStreetMap の日本の抽出 (2026-08-31、ODbL) から、東海道のまわりを切り出す
     osmium extract -b 135.6,34.55,139.95,35.80 -s complete_ways -o $CACHE/osm/tokaido.osm.pbf japan-260831.osm.pbf
     osmium tags-filter -o $CACHE/osm/hw.osm.pbf $CACHE/osm/tokaido.osm.pbf w/highway=trunk,primary,trunk_link
     osmium export $CACHE/osm/hw.osm.pbf -f geojsonseq -x print_record_separator=false -o $CACHE/osm/hw.geojsonl
  2. systemd-run (01 と同じ上限) python3 <このファイル>
国道 1 号は ref に 1 を含む線。バイパスと現道の両方が入る。
重なりは、道を 20 m ごとの点に分け、国道 1 号の線まで d m 以内の点の割合で数える。
出力: $CACHE/road_points.parquet、research/sections.csv
"""
import json
from pathlib import Path
import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
from shapely.geometry import shape

C = Path("tmp/.cache/tokaido-post-town-stations")
OUT = Path(__file__).resolve().parents[1] / "research"
TM = "+proj=tmerc +lat_0=35 +lon_0=137.5 +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m"
g = gpd.read_parquet(C / "posts.parquet")
road = gpd.read_file(C / "codh/gpkg/geopackage/edo-road-v4.gpkg")
line = road[road.numbering == "R001"].to_crs(TM).geometry.iloc[0].reverse()  # 江戸から京へ
g["s"] = [line.project(p) for p in g.geometry]
assert g.s.is_monotonic_increasing, g[["name", "s"]]
r1 = []
for l in open(C / "osm/hw.geojsonl"):
    f = json.loads(l)
    if "1" in f["properties"].get("ref", "").split(";") and f["geometry"]["type"] == "LineString":
        r1.append(shape(f["geometry"]))
r1 = gpd.GeoSeries(r1, crs=4326).to_crs(TM)
s = np.arange(0, line.length, 20)
pts = shapely.line_interpolate_point(line, s)
t1 = shapely.STRtree(r1.values)
d1 = t1.query_nearest(pts, return_distance=True, all_matches=False)[1]
rail = gpd.read_file("tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_RailroadSection.geojson").to_crs(TM)
tk = rail[(rail.N02_003 == "東海道線") & (rail.N02_002 != "1")]
dt = shapely.STRtree(tk.geometry.values).query_nearest(pts, return_distance=True, all_matches=False)[1]
near = rail[rail.intersects(line.buffer(15000))]
da = shapely.STRtree(near.geometry.values).query_nearest(pts, return_distance=True, all_matches=False)[1]
sec = np.searchsorted(g.s.values, s, side="right") - 1
sec = np.clip(sec, 0, len(g) - 2)
P = gpd.GeoDataFrame({"s": s, "d_r1": d1, "d_tokaido": dt, "d_rail": da, "sec": sec}, geometry=pts, crs=TM)
P["sea"] = P.sec == g.index[g.name == "宮"][0]  # 宮から桑名は七里の渡し (海) として別に扱う
P.to_parquet(C / "road_points.parquet")
print("全長 km", line.length / 1000, "宮〜桑名", P.sea.sum() * .02)
L = P[~P.sea]
print("陸 km", len(L) * .02)
for d in (10, 15, 20, 30, 50, 100, 300, 500):
    print(f"国道1号から {d} m 以内 {(L.d_r1 <= d).mean():.1%} {(L.d_r1 <= d).sum()*.02:.0f} km")
for d in (100, 300, 500, 1000, 2000, 3000, 5000, 10000):
    print(f"東海道線から {d} m 以内 {(L.d_tokaido <= d).mean():.1%}", f"どれかの鉄道 {(L.d_rail <= d).mean():.1%}")
q = P.groupby("sec").agg(km=("s", lambda x: len(x) * .02), r1_20=("d_r1", lambda x: (x <= 20).mean()), r1_50=("d_r1", lambda x: (x <= 50).mean()),
                        rail_mean=("d_tokaido", "mean"), rail_max=("d_tokaido", "max"))
q.insert(0, "from", g.name.values[:-1]); q.insert(1, "to", g.name.values[1:])
q.round(3).to_csv(OUT / "sections.csv", index=False)
print(q.round(2).to_string())
