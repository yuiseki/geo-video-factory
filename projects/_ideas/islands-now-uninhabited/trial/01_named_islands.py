"""名前の付いた島の面を全部取り出し、面積、2020 年の人口 (250 m メッシュの割り当て)、いちばん近い大きな陸までの距離を付ける。

入力:
  - <bridged_cache>/islands.parquet: projects/_ideas/bridged-islands/trial/01_islands.py の出力 (OSM の海岸線の面と人口)
  - <hf_published_dir>/osm-japan-src-2026-08: OSM の抽出 (ODbL)。公開サーバーには接続しない
出力: <cache_dir>/named.parquet
  main_km = 本土 (北海道、本州、四国、九州、沖縄本島) の海岸線までの直線距離
  big_km  = 本土か、面積 20 km2 以上の島までの直線距離 (親になる陸)
使い方 (リポジトリの根で):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with shapely --with 'numpy<2' --with pandas --with pyarrow --with scipy \
    python -I projects/_ideas/islands-now-uninhabited/trial/01_named_islands.py <hf_published_dir> <bridged_cache> <cache_dir>
"""
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import shapely
from scipy.spatial import cKDTree
from shapely import STRtree

PUB, BR, OUT = map(Path, sys.argv[1:4])
OSM = PUB / "osm-japan-src-2026-08/data/parquet"
d = pd.read_parquet(BR / "islands.parquet")
g = shapely.from_wkb(d.wkb.to_numpy())
order = d.area_km2.sort_values(ascending=False).index
MAIN = [int(i) for i in order[:5]]
BIG = [int(i) for i in d.index[d.area_km2 >= 20]]
con = duckdb.connect()
con.execute("install spatial; load spatial; set memory_limit='2500MB'; set threads=2")
q = " union all ".join(
    f"select name, {a} a, st_aswkb(st_pointonsurface(way)) w from '{OSM}/{t}.parquet' "
    "where name is not null and (place in ('island','islet') or (name like '%島' and \"natural\" is not null))"
    for t, a in (("planet_osm_polygon", "way_area"), ("planet_osm_point", "0")))
n = con.execute(q).df()
pt = shapely.from_wkb(np.array([bytes(b) for b in n.w], dtype=object))
small = np.array([i for i in d.index if i not in MAIN])
t = STRtree(g[small])
a, b = t.query(pt, predicate="intersects")
n = n.iloc[a].assign(poly=small[b])
n["r"] = [abs(np.log((x or 1e3) / shapely.area(g[p]))) + (5 if x == 0 else 0) for x, p in zip(n.a, n.poly)]
n = n.sort_values("r")
o = n.groupby("poly").agg(name=("name", "first"), names=("name", lambda s: "/".join(dict.fromkeys(s)))).reset_index()
o = o.join(d[["lon", "lat", "area_km2", "pop"]], on="poly")
# 距離は、海岸線を 30 m おきの点にして、いちばん近い点どうしで測る (数十 m の誤差)。緯度の cos を掛けて m にする
o = o[(o.area_km2 >= 0.005) & (o.lat > 20)].reset_index(drop=True)
k = np.cos(np.radians(o.lat.to_numpy()))
me = g[o.poly.to_numpy()]


def coast(ids):
    return cKDTree(np.vstack([shapely.get_coordinates(shapely.segmentize(shapely.boundary(g[i]), 60)) for i in ids]))


tm, tb = coast(MAIN), coast(BIG)
big = set(BIG)
mk, bk = [], []
for i, q0 in enumerate(me):
    xy = shapely.get_coordinates(shapely.segmentize(shapely.boundary(q0), 60))
    mk.append(tm.query(xy)[0].min() * k[i] / 1000)
    bk.append(0.0 if o.poly[i] in big else tb.query(xy)[0].min() * k[i] / 1000)
o["main_km"], o["big_km"] = mk, bk
o.to_parquet(OUT / "named.parquet")
print(len(o), "島に名前が付いた")
