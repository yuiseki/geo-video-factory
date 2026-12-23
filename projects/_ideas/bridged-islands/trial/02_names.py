"""人のいる陸の面に、OSM の島の名前と、市町村と、本土までの海の幅を付ける。

方法:
  - 名前: place=island / islet の面か点で、陸の面の中にあり、面積がいちばん近いもの。無ければ空。
  - 市町村: jp-admin-2026-09 の municipalities.parquet (代表点が入るか、最も近い市町村)。
  - gap_km: 本土 (北海道、本州、四国、九州、沖縄本島) の面までの最短距離。
  - hop_km: 島づたいに本土へ渡るとき、いちばん広い海の幅の最小値 (0.01 km2 以上の面を踏み石にする)。
  距離は EPSG:3857 の値に緯度の cos を掛けた近似。
使い方: 01 と同じ囲みで
  python -I trial/02_names.py <hf_published_dir> <cache_dir>
出力: <cache_dir>/inhabited.parquet、inhabited.csv
"""
import heapq
import json
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import shapely
from shapely import STRtree

PUB, CACHE = Path(sys.argv[1]), Path(sys.argv[2])
OSM = PUB / "osm-japan-src-2026-08/data/parquet"
d = pd.read_parquet(CACHE / "islands.parquet")
g = shapely.from_wkb(d.wkb.to_numpy())
order = d.area_km2.sort_values(ascending=False).index
MAIN = [int(i) for i in order[:5]]
assert abs(d.lat[MAIN[4]] - 26.5) < .3 and d.area_km2[MAIN[4]] > 1100
con = duckdb.connect()
con.execute("install spatial; load spatial; set memory_limit='2500MB'; set threads=2")
q = " union all ".join(f"select name, coalesce(place,'') place, {a} a, st_x(st_centroid(way)) x, st_y(st_centroid(way)) y, st_aswkb(st_pointonsurface(way)) w from '{OSM}/{t}.parquet' where name is not null and place in ('island','islet')" for t, a in (("planet_osm_polygon", "way_area"), ("planet_osm_point", "0")))
n = con.execute(q).df()
pt = shapely.from_wkb(np.array([bytes(b) for b in n.w], dtype=object))
small = np.array([i for i in d.index if i not in MAIN[:4]])
t = STRtree(g[small]); a, b = t.query(pt, predicate="intersects")
n = n.iloc[a].assign(poly=small[b])
n["r"] = [abs(np.log((x or 1e3) / shapely.area(g[p]))) + (5 if x == 0 else 0) for x, p in zip(n.a, n.poly)]
best = n.sort_values("r").groupby("poly").first()
d["name"] = best.name.reindex(d.index)
d["names"] = n.groupby("poly").name.agg(lambda s: "/".join(sorted(set(s))[:12])).reindex(d.index)
mu = pd.read_parquet(PUB / "jp-admin-2026-09/data/municipalities.parquet"); print(mu.columns.tolist())
mg = shapely.from_wkb(mu.geometry.to_numpy())
for i in range(5):
    pass
sel = d.index[(d["pop"] >= .5) & ~d.index.isin(MAIN)]
k = np.cos(np.radians(d.lat.to_numpy()))
R = 6378137.0
c = shapely.point_on_surface(g[sel]); lon = np.degrees(shapely.get_x(c) / R); lat = np.degrees(2 * np.arctan(np.exp(shapely.get_y(c) / R)) - np.pi / 2)
mt = STRtree(mg); j = mt.query_nearest(shapely.points(lon, lat), max_distance=.3, all_matches=False)
nm = [x for x in ("pref", "prefecture", "pref_name") if x in mu][0]; cn = [x for x in ("name", "city", "municipality") if x in mu][0]
d.loc[sel[j[0]], "muni"] = (mu[nm].iloc[j[1]].astype(str) + mu[cn].iloc[j[1]].astype(str)).to_numpy()
# 海の幅: 60 km 以内の面どうしの距離で、最大の海の幅を最小にする経路
node = np.array(d.index[(d.area_km2 >= .01) | d.index.isin(sel)])
simp = shapely.simplify(g, 5)
tr = STRtree(simp[node]); INF = 1e9
hop = {m: 0. for m in MAIN}; h = [(0., m) for m in MAIN]; done = set(); prev = {}
ms = [simp[m] for m in MAIN]
parts = []; pid = []
for i in node:  # 大きな面は海岸の短い線に割る
    for r in shapely.get_parts(shapely.boundary(simp[i])):
        cc = shapely.get_coordinates(r)
        for s in range(0, max(len(cc) - 1, 1), 60):
            q_ = cc[s:s + 61]
            if len(q_) > 1:
                parts.append(shapely.linestrings(q_)); pid.append(i)
parts = np.array(parts, dtype=object); pid = np.array(pid); pt_ = STRtree(parts)
print("海岸の線", len(parts), flush=True)
byp = {i: np.flatnonzero(pid == i) for i in node}
from collections import defaultdict
edge = defaultdict(dict)
for D in (3000., 60000.):
    src = node if D == 3000. else np.array([i for i in sel])
    for i in src:
        P = parts[byp[i]]
        if i in MAIN[:4] or not len(P):
            continue
        a, b = pt_.query(P, predicate="dwithin", distance=D)
        m = pid[b] != i
        if not m.any():
            continue
        dd = shapely.distance(P[a[m]], parts[b[m]]); s = pd.Series(dd).groupby(pid[b[m]]).min()
        for o, v in s.items():
            v = float(v * k[i] / 1000)
            if v < edge[i].get(o, INF):
                edge[i][o] = v; edge[o][i] = v
while h:
    v, i = heapq.heappop(h)
    if i in done:
        continue
    done.add(i)
    for o, w in edge[i].items():
        nv = max(v, w)
        if nv < hop.get(o, INF):
            hop[o] = nv; prev[o] = i; heapq.heappush(h, (nv, o))
d["hop_km"] = pd.Series(hop)
d["gap_km"] = pd.Series({i: min([edge[i].get(m, np.nan) for m in MAIN if m in edge[i]], default=np.nan) for i in sel})
for mode in ("car", "any"):
    mains = set(d["comp_" + mode][MAIN]); d[mode] = d["comp_" + mode].isin(mains)
    cs = d.loc[(d["pop"] >= .5) | (d.area_km2 > 1)].groupby("comp_" + mode).size(); d[mode + "_grp"] = d["comp_" + mode].map(cs)
o = d.loc[sel].drop(columns="wkb"); o.index.name = "poly"
o.reset_index().to_parquet(CACHE / "inhabited.parquet")
o.reset_index().sort_values("pop", ascending=False).round(3).to_csv(CACHE / "inhabited.csv", index=False)
print(len(o), "本土と車でつながる", int(o.car.sum()), "歩く道を含む", int(o["any"].sum()))
