"""同じ日本の海岸線を、縮尺の違う地図で測ると何 km になるか。

データ (どれも手元、商用可):
  - Natural Earth v5.1.2 の admin_0_countries (10m = 1:1000万、50m = 1:5000万、110m = 1:1億1000万) の Japan の外周
    (Natural Earth はパブリックドメイン)
  - 地球地図日本 (国土地理院、1:100 万) vector-2.2 の coastl (PDL1.0)
方法: 各図形の頂点を WGS84 楕円体の測地線でつないで長さを足す。Japan に陸の国境は無いので外周 = 海岸線。
  地球地図は北方四島の線を含むかを、北緯 43.3 度より北、東経 145.4 度より東の線として別に数える。
使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with shapely --with pyproj --with pyarrow python -I trial/map_scales.py <out_dir>
"""
import json
import sys

import numpy as np
import pyarrow.parquet as pq
import shapely
from pyproj import Geod

OUT = sys.argv[1]
geod = Geod(ellps="WGS84")
NE = "/sata_hdd_24tb/hf_data/__published/natural-earth/data/parquet/v5.1.2"
GM = "/sata_hdd_24tb/hf_data/__published/gsi-global-map-jp/data/parquet/vector-2.2/coastl.parquet"


def lines_of(g):
    g = shapely.boundary(g) if g.geom_type in ("Polygon", "MultiPolygon") else g
    return list(g.geoms) if hasattr(g, "geoms") else [g]


def glen(ls):
    c = np.asarray(ls.coords)
    return geod.line_length(c[:, 0], c[:, 1])


res = {}
for s in ["10m", "50m", "110m"]:
    t = pq.read_table(f"{NE}/{s}_cultural/ne_{s}_admin_0_countries.parquet")
    cols = t.column_names
    gcol = "geometry" if "geometry" in cols else [c for c in cols if "geom" in c.lower()][0]
    names = t.column("ADMIN").to_pylist()
    i = names.index("Japan")
    g = shapely.from_wkb(t.column(gcol)[i].as_py())
    ls = lines_of(g)
    res[f"natural_earth_{s}"] = {"km": sum(glen(l) for l in ls) / 1000, "rings": len(ls),
                                 "vertices": int(sum(len(l.coords) for l in ls))}
t = pq.read_table(GM)
gcol = "geometry" if "geometry" in t.column_names else [c for c in t.column_names if "geom" in c.lower()][0]
tot = nb = 0.0
nv = 0
for w in t.column(gcol).to_pylist():
    for l in lines_of(shapely.from_wkb(w)):
        L = glen(l)
        tot += L
        nv += len(l.coords)
        m = np.asarray(l.coords).mean(axis=0)
        if m[0] > 145.4 and m[1] > 43.3:
            nb += L
res["gsi_global_map_1M"] = {"km": tot / 1000, "northern_like_km": nb / 1000, "vertices": nv, "columns": t.column_names}
json.dump(res, open(f"{OUT}/map_scales.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
