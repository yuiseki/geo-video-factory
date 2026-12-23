"""OSM の屋根の線を「道の全部を覆う (全蓋)」と「歩道だけ (片側) など」に分け、つながりと 1 本の長さを測る。

手順: 01、02 のあとに実行する。
判定 (機械で決め、長い物だけ空中写真で確かめる):
  - 車道や歩行者専用の道の線に屋根の印 -> 全蓋の候補
  - 歩道や小道の線 (footway、path) は、12 m 以内を並んで走る屋根のない車道が長さの半分以上にあれば片側、なければ全蓋の候補
  - 店 (OSM の shop と飲食) が 25 m 以内に 3 つ以上あるか、名前に商店街を示す語があるもの。長さ 50 m 以上
"""
import json, re
from pathlib import Path
import geopandas as gpd, numpy as np, pandas as pd, networkx as nx
from shapely.geometry import shape
from shapely.strtree import STRtree
from shapely import line_interpolate_point, distance
C = Path(__file__).resolve().parents[4] / "tmp/.cache/arcade-shopping-streets"
ROAD = {"pedestrian","residential","unclassified","tertiary","living_street","service","secondary","primary","trunk","road"}
NAME = re.compile("商店|銀座|銀天|市場|マーケット|アーケード|名店|モール|サンロード|ロード|通|筋|街|横丁|町")
NG = re.compile("駅|病院|歩道橋|サイクリング|バス|空港|ターミナル|番線|デッキ|団地|公園内")
W = gpd.read_parquet(C / "osm_ways.parquet"); hw = []
for l in open(C / "near-hw.geojsonl"):
    f = json.loads(l); p = f["properties"]
    if f["geometry"]["type"] == "LineString" and p.get("highway") in ROAD and p.get("covered", "no") in ("no",) and p.get("service") not in ("driveway","parking_aisle"):
        hw.append(dict(id=f["id"], geometry=shape(f["geometry"])))
H = gpd.GeoDataFrame(hw, crs=4326)
S = [shape(json.loads(l)["geometry"]) for l in open(C / "shops.geojsonl")]
S = gpd.GeoDataFrame(geometry=[g if g.geom_type == "Point" else g.representative_point() for g in S], crs=4326)
rows, ways = [], []
def unify(geoms, d):
    par = list(range(len(geoms))); t = STRtree(geoms)
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i, j in zip(*t.query(geoms, predicate="dwithin", distance=d)):
        if i < j: par[f(i)] = f(j)
    return [f(i) for i in range(len(geoms))]
def longest(geoms):
    """屋根の線の端と交点をつなぎ、すき間 30 m までを 0 m の橋でつないだ網で、いちばん長い最短路 (屋根の下の長さ)。"""
    G = nx.Graph(); nodes = {}
    for g in geoms:
        c = [tuple(np.round(p, 1)) for p in g.coords]
        for a, b in zip(c, c[1:]):
            if a != b: G.add_edge(a, b, w=float(np.hypot(a[0]-b[0], a[1]-b[1])))
    comps = [list(x) for x in nx.connected_components(G)]
    from scipy.spatial import cKDTree
    idx = {n: k for k, x in enumerate(comps) for n in x}
    N = list(G.nodes); T = cKDTree(N)
    best = {}
    for i, j in T.query_pairs(30):
        a, b = N[i], N[j]
        if idx[a] != idx[b]:
            d = np.hypot(a[0]-b[0], a[1]-b[1]); k = tuple(sorted((idx[a], idx[b])))
            if k not in best or d < best[k][0]: best[k] = (d, a, b)
    for d, a, b in best.values(): G.add_edge(a, b, w=0.0, gap=d)
    top = (0, 0)
    for x in nx.connected_components(G):
        ends = [n for n in x if G.degree(n) == 1] or [next(iter(x))]
        for e in ends[:200]:
            L, P = nx.single_source_dijkstra(G, e, weight="w"); t = max(L, key=L.get)
            if L[t] > top[0]: top = (L[t], sum(G.edges[u, v].get("gap", 0) for u, v in zip(P[t], P[t][1:])))
    return top
for z, d in W.groupby("utm"):
    d = d.to_crs(z).reset_index(drop=True); b = d.to_crs(4326).total_bounds
    h = H.cx[b[0]:b[2], b[1]:b[3]].to_crs(z); th = STRtree(h.geometry.values)
    full = []
    for r in d.itertuples():
        if r.hw in ROAD: full.append(True); continue
        n = max(3, int(r.len // 8)); pts = line_interpolate_point(r.geometry, np.linspace(.1, .9, n), normalized=True)
        i, _ = th.query(pts, predicate="dwithin", distance=12); full.append(len(set(i)) / n < .5)
    d["full"] = full; f = d[d.full].copy(); f["cl"] = [f"{z}-{i}" for i in unify(list(f.geometry.values), 30)]
    ts = STRtree(S.cx[b[0]:b[2], b[1]:b[3]].to_crs(z).geometry.values)
    for k, g in f.groupby("cl"):
        L = g.len.sum()
        if L < 50: continue
        u = g.union_all(); ns = len(ts.query(u, predicate="dwithin", distance=25)); nm = sorted(set(g.name) - {""})
        good = any(NAME.search(x) and not NG.search(x) for x in nm); s1, gap = longest(list(g.geometry.values))
        c = gpd.GeoSeries([u.representative_point()], crs=z).to_crs(4326).iloc[0]
        rows.append(dict(cl=k, total=L, single=s1, gap=gap, shops=ns, named=good, names="|".join(nm), hw="|".join(sorted(set(g.hw))), foot=g[~g.hw.isin(ROAD)].len.sum() / L, geometry=c))
    ways.append(f.to_crs(4326))
R = gpd.GeoDataFrame(rows, crs=4326); w = pd.concat(ways)
M = gpd.read_parquet(C / "muni.parquet"); R = R.sjoin(M[["pref","city","code5","geometry"]], how="left").drop(columns="index_right")
R["ok"] = (R.shops >= 3) | R.named
R.to_parquet(C / "full_clusters.parquet"); w.to_parquet(C / "full_ways.parquet")
print(len(R), R.ok.sum()); k = R[R.ok]
for r in k.sort_values("total", ascending=False).head(110).itertuples(): print(round(r.total), round(r.single), round(r.gap), r.shops, f"{r.foot:.1f}", r.pref, r.city, r.names[:60], f"{r.geometry.y:.5f},{r.geometry.x:.5f}")
