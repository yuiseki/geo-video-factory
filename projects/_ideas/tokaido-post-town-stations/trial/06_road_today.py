"""江戸時代の東海道は、いま何の道になっているか。箱根、宇津ノ谷、関ケ原を、鈴鹿と同じ方法で比べる。

再現の手順 (リポジトリの根で、04_suzuka.py のあとに実行する)
  1. python3 <このファイル> buffer  で、道の両側 100 m の範囲 ($CACHE/osm/buf.geojson) を作る
  2. osmium extract -p $CACHE/osm/buf.geojson -s complete_ways -o $CACHE/osm/near.osm.pbf $CACHE/osm/tokaido.osm.pbf
     osmium tags-filter -o $CACHE/osm/nearhw.osm.pbf $CACHE/osm/near.osm.pbf w/highway
     osmium export $CACHE/osm/nearhw.osm.pbf --geometry-types=linestring -f geojsonseq -x print_record_separator=false -o $CACHE/osm/nearhw.geojsonl
  3. python3 <このファイル>
分け方: 20 m ごとの点から 20 m 以内にある道のうち、いちばん格の高い道。ref が 1〜3 桁の数字で highway が trunk なら国道、
primary と secondary と tertiary は都道府県道か主な市道、それ以外は細い道、階段と歩道は歩く道。OSM の道の格での目安である。
"""
import json
import sys
from pathlib import Path
import geopandas as gpd
import numpy as np
import shapely
from shapely.geometry import shape

sys.path.insert(0, str(Path(__file__).parent))
C = Path("tmp/.cache/tokaido-post-town-stations")
TM = "+proj=tmerc +lat_0=35 +lon_0=137.5 +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m"
P = gpd.read_parquet(C / "road_points.parquet")
P = P[~P.sea]
if sys.argv[1:] == ["buffer"]:
    b = shapely.unary_union(P.geometry.values[::4].tolist()).buffer(120, quad_segs=2).simplify(10)
    gpd.GeoSeries([b], crs=TM).to_crs(4326).to_file(C / "osm/buf.geojson", driver="GeoJSON")
    sys.exit()
cls = {k: [] for k in ("国道1号", "ほかの国道", "都道府県道か主な市道", "細い道", "歩く道")}
for l in open(C / "osm/nearhw.geojsonl"):
    f = json.loads(l); p = f["properties"]; h = p["highway"].replace("_link", ""); r = p.get("ref", "").split(";")
    if h in ("motorway", "construction", "proposed", "platform", "raceway"):
        continue
    if h == "trunk":
        k = "国道1号" if "1" in r else "ほかの国道"
    elif h in ("primary", "secondary", "tertiary"):
        k = "都道府県道か主な市道"
    elif h in ("footway", "path", "steps", "cycleway", "pedestrian", "bridleway"):
        k = "歩く道"
    else:
        k = "細い道"
    cls[k].append(shape(f["geometry"]))
D = {}
for k, v in cls.items():
    g = gpd.GeoSeries(v, crs=4326).to_crs(TM).values
    D[k] = shapely.STRtree(g).query_nearest(P.geometry.values, return_distance=True, all_matches=False)[1]
for r in (15, 20, 30):
    left = np.ones(len(P), bool); out = []
    for k in cls:
        t = left & (D[k] <= r); left &= ~t
        out.append(f"{k} {t.mean():.1%} ({t.sum()*.02:.0f} km)")
    print(r, "m", "、".join(out), f"道なし {left.mean():.1%}")
from importlib import import_module
S = import_module("04_suzuka")
import pandas as pd
prof = pd.read_parquet(C / "profile.parquet")
g = gpd.read_parquet(C / "posts.parquet").reset_index(drop=True)
for a, b in (("小田原", "三島"), ("府中", "藤枝"), ("金谷", "掛川"), ("桑名", "草津")):
    i, j = g[g.name == a].index[0], g[g.name == b].index[0]
    q = prof[(prof.sec >= i) & (prof.sec < j)]
    h = q.z.rolling(5, center=True, min_periods=1).mean().values
    r = S.rail(q.s.values, h, .025); t = (h - r) > 15
    e = np.flatnonzero(np.diff(np.r_[0, t.astype(int), 0])); L = (e[1::2] - e[::2]) * .02
    print(a, b, f"道 {len(q)*.02:.1f} km 最高 {h.max():.0f} m、25‰ のトンネル 合計 {L.sum():.1f} km 最長 {L.max():.1f} km、線路の最高 {r.max():.0f} m")
st = gpd.read_file("tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_Station.geojson")
for n, l in (("御殿場", "御殿場線"), ("関ケ原", "東海道線"), ("関ヶ原", "東海道線"), ("柏原", "東海道線"), ("加太", "関西線"), ("柘植", "関西線")):
    c = st[(st.N02_005 == n) & (st.N02_003 == l)].geometry
    if c.empty:
        continue
    c = c.iloc[0].centroid
    print(n, "駅の地面", S.elev(np.array([c.x]), np.array([c.y])).round(0))
