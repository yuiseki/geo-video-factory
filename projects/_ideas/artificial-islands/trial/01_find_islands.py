"""海岸線の面と、運河や川の水面から、四方が水の陸を全国で取り出す。

データ (手元の抽出だけ。OSM の公開サーバーには接続しない):
  - 海岸線の面: bridged-islands の 01_islands.py が作る islands.parquet (2026-08-31 の OSM、ODbL)
  - 水面: osm-japan-src-2026-08 の planet_osm_polygon.parquet (natural=water など)
方法:
  1. 海岸線が閉じた面のうち、0.1 km2 以上 30 km2 以下を、そのまま候補にする。
  2. OSM では、東京の豊洲や川崎の千鳥町のように、運河が海岸線でなく水面の面として描かれ、陸続きに見える所がある。
     海岸に沿って 16 km 四方の窓を 8 km ずつ動かし、陸から水面を引いて、窓の縁に触れない塊を候補に足す。
     川で切れた塊も混じるので、判定は 02 の表で 1 つずつ行う。
使い方 (リポジトリの根で):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/artificial-islands/trial/01_find_islands.py <hf_published_dir> <bridged_cache_dir> <cache_dir>
出力: <cache_dir>/pieces.parquet
"""
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import shapely
from shapely import STRtree

PUB, BR, CACHE = map(Path, sys.argv[1:4])
OSM = PUB / "osm-japan-src-2026-08/data/parquet"
R = 6378137.0
lat_of = lambda y: np.degrees(2 * np.arctan(np.exp(y / R)) - np.pi / 2)
d = pd.read_parquet(BR / "islands.parquet", columns=["lon", "lat", "area_km2", "wkb"])
g = shapely.from_wkb(d.wkb.to_numpy())
main = d.index[d.area_km2 > 30]
rows = [dict(src="coast", poly=int(i), geom=g[i]) for i in d.index[(d.area_km2 >= .1) & (d.area_km2 <= 30)]]


def split(p, n=400):
    out, st = [], [p]
    while st:
        h = st.pop()
        if shapely.is_empty(h) or shapely.area(h) == 0:
            continue
        if shapely.get_num_coordinates(h) <= n:
            out.append(h); continue
        x0, y0, x1, y1 = shapely.bounds(h)
        a, b = (x0 + x1) / 2, (y0 + y1) / 2
        qs = [(x0, y0, a, y1), (a, y0, x1, y1)] if x1 - x0 > y1 - y0 else [(x0, y0, x1, b), (x0, b, x1, y1)]
        st += [shapely.clip_by_rect(h, *q) for q in qs]
    return out


S, W = 8000.0, 16000.0  # 3857 の座標 (実際の長さは緯度の cos を掛けた値)
cells = set()
for i in d.index[d.area_km2 > .1]:
    c = shapely.get_coordinates(g[i])
    cells |= set(map(tuple, np.unique(np.floor(c / S).astype(int), axis=0)))
print("窓", len(cells), flush=True)
pc = np.array([q for i in d.index[d.area_km2 > .05] for q in split(g[i])], dtype=object)
pt = STRtree(pc)
con = duckdb.connect()
con.execute("install spatial; load spatial; set memory_limit='2000MB'; set threads=2")
con.register("cc", pd.DataFrame(sorted({(x + i, y + j) for x, y in cells for i in (-1, 0, 1) for j in (-1, 0, 1)}), columns=["cx", "cy"]))
w = con.execute(f"""with p as (select way, way_area, floor((bbox.xmin+bbox.xmax)/2/{S})::int cx, floor((bbox.ymin+bbox.ymax)/2/{S})::int cy
  from '{OSM}/planet_osm_polygon.parquet' where (\"natural\"='water' or waterway in ('riverbank','canal','dock','river') or landuse='basin') and way_area>1500)
  select st_aswkb(way) w from p where way_area>1e7 or exists(select 1 from cc where cc.cx=p.cx and cc.cy=p.cy)""").df()
wg = shapely.make_valid(shapely.from_wkb(np.array([bytes(b) for b in w.w], dtype=object)))
wt = STRtree(wg)
print("水面", len(wg), flush=True)
seen = {}
for n, (cx, cy) in enumerate(sorted(cells)):
    b = shapely.box(cx * S - 4000, cy * S - 4000, cx * S - 4000 + W, cy * S - 4000 + W)
    wi = wt.query(b, predicate="intersects")
    if not len(wi):
        continue
    land = shapely.union_all(shapely.intersection(pc[pt.query(b, predicate="intersects")], b), grid_size=.01)
    wat = shapely.union_all(shapely.intersection(wg[wi], b), grid_size=.01)
    # 幅 8 m より細い陸の首 (水門、描き方の差) を切る。朝潮水門と豊洲水門がこれにあたる
    rest = shapely.get_parts(shapely.difference(land, wat, grid_size=.01).buffer(-5).buffer(5))
    edge = shapely.boundary(b)
    for q in rest:
        k = np.cos(np.radians(lat_of(shapely.centroid(q).y))) ** 2
        ar = q.area * k / 1e6
        if .1 <= ar <= 30 and shapely.distance(q, edge) > 5:
            key = (round(shapely.centroid(q).x, -1), round(shapely.centroid(q).y, -1))
            seen.setdefault(key, q)
print("水面で切れた塊", len(seen))
ct = STRtree(np.array([r["geom"] for r in rows]))
for q in seen.values():
    j = ct.query(q, predicate="intersects")
    if any(shapely.area(shapely.intersection(q, rows[i]["geom"])) > .9 * rows[i]["geom"].area for i in j):
        continue  # 海岸線の面とほぼ同じ
    rows.append(dict(src="water", poly=-1, geom=q))
o = pd.DataFrame(rows)
G = np.array(o.geom.tolist(), dtype=object)
c = shapely.point_on_surface(G)
o["lon"] = np.degrees(shapely.get_x(c) / R); o["lat"] = lat_of(shapely.get_y(c))
o["area_km2"] = shapely.area(G) * np.cos(np.radians(o.lat)) ** 2 / 1e6
o["wkb"] = shapely.to_wkb(G)
o.drop(columns="geom").to_parquet(CACHE / "pieces.parquet")
print(o.src.value_counts().to_string())
