"""できなかった駅と、あとから造られた駅の、両どなりの駅までの線路の長さと、まわりの人口を測る。

再現の手順
1. 国土数値情報の鉄道 (N02-25) を tmp/.cache/lost-rail-cities/n02/ に置く。
2. 環境変数 GEO_DATA に、estat-census-mesh-250m-2020 のある親フォルダを入れる。
3. リポジトリの根で python projects/_ideas/planned-shinkansen-stations/trial/01_measure.py
場所の置き方は sites.csv の placed_by。「近い駅」は在来線の駅にいちばん近い新幹線の線路の点で、資料に番地の無い物の仮の場所。
答えは research/measured.csv と research/gaps.csv。
"""
import os
from pathlib import Path
import geopandas as gpd, networkx as nx, numpy as np, pandas as pd
from pyproj import Geod
from scipy.spatial import cKDTree
from shapely.geometry import Point, LineString
from shapely.ops import substring

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
N02 = ROOT / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8"
G = Geod(ellps="GRS80")
rail = gpd.read_file(N02 / "N02-25_RailroadSection.geojson")
sta = gpd.read_file(N02 / "N02-25_Station.geojson")
rail["b"], sta["b"] = rail.N02_002 == "1", sta.N02_002 == "1"
dist = lambda a, b: G.inv(a[0], a[1], b[0], b[1])[2] / 1000

# 路線ごとに頂点のグラフを作る
graphs, trees = {}, {}
for name, g in rail[rail.b].groupby("N02_003"):
    gr = nx.Graph()
    for ls in g.geometry:
        c = [(round(x, 6), round(y, 6)) for x, y in ls.coords]
        for p, q in zip(c, c[1:]):
            if p != q:
                gr.add_edge(p, q, w=dist(p, q))
    graphs[name] = gr
    nodes = list(gr.nodes)
    trees[name] = (cKDTree(np.array(nodes) * [0.82, 1]), nodes)

def snap(line, p):
    t, nodes = trees[line]
    return nodes[t.query([p[0] * 0.82, p[1]])[1]]

def mid(geoms):
    pts = [g.interpolate(.5, normalized=True) for g in geoms]
    return float(np.mean([p.x for p in pts])), float(np.mean([p.y for p in pts]))

bst = {(l, n): mid(g.geometry) for (l, n), g in sta[sta.b].groupby(["N02_003", "N02_005"])}
conv = sta[~sta.b]

def order(line, skip=()):
    """端の駅からの線路の長さの順"""
    ns = {n: snap(line, p) for (l, n), p in bst.items() if l == line and n not in skip}
    gr = graphs[line]
    a = next(iter(ns.values()))
    d = nx.single_source_dijkstra_path_length(gr, a, weight="w")
    end = max(ns.values(), key=lambda q: d.get(q, -1))
    d = nx.single_source_dijkstra_path_length(gr, end, weight="w")
    miss = [n for n, q in ns.items() if q not in d]
    assert not miss, (line, miss)
    return sorted((d[q], n) for n, q in ns.items()), d

gaps = []
for line in graphs:
    o, _ = order(line)
    gaps += [(line, a[1], b[1], round(b[0] - a[0], 1)) for a, b in zip(o, o[1:])]
gaps = pd.DataFrame(gaps, columns=["line", "from", "to", "km"]).sort_values("km", ascending=False)
gaps.to_csv(HERE.parent / "research/gaps.csv", index=False)
print(gaps.head(8).to_string(), "\n中央値", gaps.km.median(), "組", len(gaps))

mesh = pd.read_parquet(Path(os.environ["GEO_DATA"]) / "estat-census-mesh-250m-2020/data/parquet/T001142.parquet")
pc = [c for c in mesh.columns if c.endswith("001")][0]
k = mesh.KEY_CODE.astype(str)
d = lambda i: k.str[i].astype(int)
lat = (k.str[:2].astype(int) + d(4) / 8 + d(6) / 80) / 1.5
lon = 100 + k.str[2:4].astype(int) + d(5) / 8 + d(7) / 80
for pos, s in ((8, 1 / 2), (9, 1 / 4)):
    q = d(pos) - 1
    lat += (q // 2) * s / 120
    lon += (q % 2) * s / 80
mx, my = (lon + 1 / 640).to_numpy(), (lat + 1 / 960).to_numpy()
mp = pd.to_numeric(mesh[pc], errors="coerce").fillna(0).to_numpy()
print("人口の合計", mp.sum())

def pop(p, r=10):
    m = (abs(my - p[1]) < r / 105) & (abs(mx - p[0]) < r / 80)
    dd = G.inv(np.full(m.sum(), p[0]), np.full(m.sum(), p[1]), mx[m], my[m])[2] / 1000
    return int(mp[m][dd <= r].sum())

crail = rail[~rail.b]
def conv_m(p):
    c = crail.cx[p[0] - .06:p[0] + .06, p[1] - .06:p[1] + .06]
    if c.empty:
        return None
    z = c.to_crs(32600 + int((p[0] + 180) // 6) + 1)
    q = gpd.GeoSeries([Point(p)], crs=rail.crs).to_crs(z.crs).iloc[0]
    return round(z.distance(q).min())

rows = []
for r in pd.read_csv(HERE / "sites.csv").itertuples():
    kind, _, key = r.placed_by.partition(":")
    line = r.line if isinstance(r.line, str) else None
    if r.group == "later":
        p = bst[(line, r.name)]
    elif kind == "交差":
        a = rail[rail.b & (rail.N02_003 == line)].union_all()
        c = crail[crail.N02_003 == key].union_all()
        x = a.intersection(c)
        p = (x.centroid.x, x.centroid.y)
        print(r.name, "交差の数", len(getattr(x, "geoms", [x])))
    elif kind in ("近い駅", "駅"):
        c = conv[conv.N02_005 == key]
        if kind == "近い駅":
            t = trees[line]
            q = min((mid([g]) for g in c.geometry), key=lambda q: dist(q, snap(line, q)))
        else:
            q = mid(c.geometry[:1])
        p = snap(line, q) if kind == "近い駅" else q
        if kind == "近い駅":
            print(r.name, "在来線の駅と新幹線の線路の間", round(dist(q, p), 2), "km")
    else:
        p = snap(line, (r.lon, r.lat))
    row = dict(name=r.name, group=r.group, line=line or "", lon=round(p[0], 5), lat=round(p[1], 5))
    if line:
        # 「駅を足す前」の間なので、その駅より後にできた駅を外す。三島 (1969) だけ、となりが後の駅 (新富士 1988) になる
        o, dd = order(line, skip=(r.name, "新富士") if r.name == "三島" else (r.name,) if r.group == "later" else ())
        x = dd[snap(line, p)] if snap(line, p) in dd else None
        lo = max((t for t in o if t[0] < x), default=None)
        hi = min((t for t in o if t[0] >= x), default=None)
        if lo and hi:
            row |= dict(left=lo[1], left_km=round(x - lo[0], 1), right=hi[1], right_km=round(hi[0] - x, 1),
                        gap_km=round(hi[0] - lo[0], 1), near_km=round(min(x - lo[0], hi[0] - x), 1))
        row["conv_m"] = conv_m(p)
    row["pop10"] = pop(p)
    rows.append(row)
out = pd.DataFrame(rows)
out.to_csv(HERE.parent / "research/measured.csv", index=False)
print(out.to_string())

on = out[out.gap_km.notna() & (out.group != "ongoing")]
A, B = on[on.group == "later"], on[on.group != "later"]
for lab, f in (("間が 40 km 以上", lambda t: t.gap_km >= 40), ("近いほうまで 15 km 以上", lambda t: t.near_km >= 15),
               ("在来線まで 500 m 以内", lambda t: t.conv_m <= 500), ("10 km に 30 万人以上", lambda t: t.pop10 >= 300000)):
    print(f"{lab}: 造られた {f(A).sum()}/{len(A)}、造られなかった {f(B).sum()}/{len(B)}")
print("中央値", A[["gap_km", "near_km", "conv_m", "pop10"]].median().to_dict(), B[["gap_km", "near_km", "conv_m", "pop10"]].median().to_dict())

# 長い駅間の上位に、駅の要望や計画があったか
sites = out[out.gap_km.notna()]
for g in gaps[gaps.km >= 40].itertuples():
    hit = sites[(sites.group != "later") & (sites.line == g.line)
                & np.array([{a, b} == {g[2], g[3]} for a, b in zip(sites.left, sites.right)])]
    print(g.line, g[2], g[3], g.km, "/".join(hit.name) or "なし")
print(f"40 km 以上の駅間は {(gaps.km >= 40).sum()}")
