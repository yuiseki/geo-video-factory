"""在来線と私鉄の遠回りを、00_method.md の 4 つの物差しで測る。

再現の手順 (リポジトリの根で実行。geopandas、networkx、shapely、pyproj が要る)
  1. 国土数値情報 鉄道 N02-25 を取得して tmp/.cache/lost-rail-cities/n02/ に展開する (CC BY 4.0)
  2. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル>
出力: tmp/.cache/longest-rail-detours/{windows,pairs,adjacent,lines}.json、lines.pkl
"""
import json, math, pickle, sys
from collections import defaultdict
from pathlib import Path
import geopandas as gpd, networkx as nx, numpy as np
from pyproj import Geod
N02 = Path("tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8")
C = Path("tmp/.cache/longest-rail-detours"); G = Geod(ellps="GRS80")
STEP = 0.5  # km

def gd(a, b): return G.inv(a[0], a[1], b[0], b[1])[2] / 1000

def load():
    s = gpd.read_file(N02 / "N02-25_RailroadSection.geojson")
    t = gpd.read_file(N02 / "N02-25_Station.geojson")
    f = lambda d: d[d.N02_001.isin(["11", "12"]) & (d.N02_002 != "1")]
    return f(s), f(t)

def graph(geoms):
    g = nx.Graph()
    for ls in geoms:
        c = [(round(x, 6), round(y, 6)) for x, y in ls.coords]
        for a, b in zip(c, c[1:]):
            if a != b: g.add_edge(a, b, w=gd(a, b))
    return g

def join_gaps(g, tol=0.06):
    """データの継ぎ目のすき間 (60 m 未満) をつなぐ。つないだ数を返す。"""
    n = 0
    while True:
        cs = [list(c) for c in nx.connected_components(g)]
        if len(cs) < 2: return n
        best = None
        ends = [[v for v in c if g.degree(v) == 1] or c for c in cs]
        for i in range(len(cs)):
            for j in range(i + 1, len(cs)):
                for a in ends[i]:
                    for b in (cs[j] if len(cs[j]) < 4000 else ends[j]):
                        if abs(a[0]-b[0]) + abs(a[1]-b[1]) < 0.002:
                            d = gd(a, b)
                            if d < tol and (best is None or d < best[0]): best = (d, a, b)
        if not best: return n
        g.add_edge(best[1], best[2], w=best[0]); n += 1

def path_pts(pred, v):
    p = [v]
    while pred[v]: v = pred[v][0]; p.append(v)
    return p[::-1]

def main():
    sec, sta = load(); C.mkdir(parents=True, exist_ok=True)
    W, P, A, T, geo = [], [], [], [], {}
    for (co, ln), d in sec.groupby(["N02_004", "N02_003"]):
        g = graph(d.geometry); joined = join_gaps(g)
        st = {}
        for _, r in sta[(sta.N02_004 == co) & (sta.N02_003 == ln)].iterrows():
            c = [(round(x, 6), round(y, 6)) for x, y in r.geometry.coords]
            m = c[len(c)//2]
            if m in g: st.setdefault(r.N02_005, m)
        total = sum(x["w"] for *_, x in g.edges(data=True))
        cyc = [c for c in nx.minimum_cycle_basis(nx.Graph(g))] if False else None
        geo[(co, ln)] = (g, st)
        # 駅から駅
        names = list(st); D = {}; pred = {}
        inv = {v: k for k, v in st.items()}
        for a in names:
            pr, di = nx.dijkstra_predecessor_and_distance(g, st[a], weight="w")
            for b in names:
                if b != a and st[b] in di:
                    D[a, b] = di[st[b]]
                    if a < b:
                        L = di[st[b]]; q = gd(st[a], st[b])
                        P.append([co, ln, a, b, round(L, 3), round(q, 3)])
                        mid = [inv[x] for x in path_pts(pr, st[b])[1:-1] if x in inv]
                        if not mid and L >= 1: A.append([co, ln, a, b, round(L, 3), round(q, 3)])
        far = max(((v, k) for k, v in D.items() if k[0] < k[1]), default=None)
        T.append(dict(co=co, line=ln, km=round(total, 2), joined=joined, parts=nx.number_connected_components(g), nst=len(st),
                      far=None if not far else [*far[1], round(far[0], 2), round(gd(st[far[1][0]], st[far[1][1]]), 2)]))
        # 窓: 端点から 500 m ごと (枝分かれを含めて、全部の出発点から)
        srcs, seen = [], set()
        for comp in nx.connected_components(g):
            ends = [v for v in comp if g.degree(v) == 1] or [next(iter(comp))]
            di = nx.single_source_dijkstra_path_length(g, ends[0], weight="w")
            for v, x in sorted(di.items(), key=lambda t: t[1]):
                k = int(x / STEP)
                if (id(comp), k) not in seen: seen.add((id(comp), k)); srcs.append(v)
        for a in srcs:
            pr, di = nx.dijkstra_predecessor_and_distance(g, a, weight="w", cutoff=51)
            for L in (10, 20, 50):
                for v, x in di.items():
                    if x >= L:
                        u = pr[v][0]
                        if di[u] < L:
                            f = (L - di[u]) / (x - di[u]); q = (u[0]+f*(v[0]-u[0]), u[1]+f*(v[1]-u[1]))
                            W.append([co, ln, L, a, q, round(gd(a, q), 3), u])
        print(co, ln, round(total, 1), len(st), file=sys.stderr)
    json.dump(W, open(C/"windows.json", "w"), ensure_ascii=False)
    json.dump(P, open(C/"pairs.json", "w"), ensure_ascii=False)
    json.dump(A, open(C/"adjacent.json", "w"), ensure_ascii=False)
    json.dump(T, open(C/"lines.json", "w"), ensure_ascii=False)
    pickle.dump(geo, open(C/"lines.pkl", "wb"))
if __name__ == "__main__": main()
