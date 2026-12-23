"""01 の最短距離を、別の海岸線 (OpenStreetMap の coastline、ODbL) で確かめる。

再現の手順 (リポジトリの根で実行。先に 01 を流す):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/landlocked-nara/trial/03_check_osm.py
入力: tmp/.cache/coastline-walk/coast.geojsonseq (2026-08-31 の抽出から natural=coastline だけを取り出したもの)
県の形は 01 が書いた 100 m で簡略化した面なので、0.1 km ほどの差は出る。
"""
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pyproj
import shapely

ROOT = Path(__file__).resolve().parents[4]
CRS = "+proj=laea +lat_0=36 +lon_0=137.5 +ellps=GRS80 +units=m"
tf = pyproj.Transformer.from_crs(4326, CRS, always_xy=True)
back = pyproj.Transformer.from_crs(CRS, 4326, always_xy=True)
lines = []
for l in open(ROOT / "tmp/.cache/coastline-walk/coast.geojsonseq"):
    c = json.loads(l.strip("\x1e\n "))["geometry"]
    for part in ([c["coordinates"]] if c["type"] == "LineString" else [r for p in c["coordinates"] for r in (p if c["type"] == "MultiPolygon" else [p])]):
        a = np.array(part)
        if a.ndim == 2 and 134 < a[0, 0] < 142 and 33 < a[0, 1] < 39:
            lines.append(shapely.linestrings(np.column_stack(tf.transform(a[:, 0], a[:, 1]))))
print("線の数", len(lines))
t = shapely.STRtree(lines)
g = gpd.read_file(ROOT / "tmp/.cache/landlocked-nara/pref_simple.gpkg")
base = json.load(open(Path(__file__).parent / "out/distances.json"))["coast"]
for k in base:
    v = g[g.pref == k].geometry.values[0]
    i = t.nearest(v)
    p = shapely.get_point(shapely.shortest_line(v, lines[i]), 1)
    x, y = back.transform(p.x, p.y)
    print(k, "国勢調査の面", base[k]["nearest"]["km"], "OSM", round(v.distance(lines[i]) / 1000, 2), round(y, 4), round(x, 4))
