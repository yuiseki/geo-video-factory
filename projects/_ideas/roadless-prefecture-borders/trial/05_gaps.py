"""県境の線を、道がまたぐ所で切り、道の無い県境がいちばん長く続く所を探す。
使い方: python3 05_gaps.py OUT   (01 と 03 のあと。shapely、networkx が要る)
  - 切る道は 2 通り: 段階 1 (舗装の一般の道) だけ、段階 3 まで (林道、施設の道、通行制限の道も)。
    行き止まりでも、線をまたいでいれば切る (長く見せない側に倒す)。
  - 県の組の中の最長と、三県境を通り抜けて続く線の最長 (木の中のいちばん長い一筆) の両方を出す。
  - 島の県境 (岡山と香川、広島と愛媛) は外す。
出力: OUT/gaps.pkl、research/pairs.csv (組ごとの表)"""
import collections
import csv
import pathlib
import pickle
import sys

import networkx as nx
import numpy as np
import shapely
from scipy.cluster.hierarchy import fcluster, linkage
from shapely.ops import substring

OUT = sys.argv[1]
B = pickle.load(open(OUT + "/borders.pkl", "rb"))["pairs"]
R = pickle.load(open(OUT + "/links_osm.pkl", "rb"))
SX = 111320 * np.cos(np.radians(36.5))
pj = lambda g: shapely.transform(g, lambda c: c * [SX, 110950])
un = lambda g: shapely.transform(g, lambda c: c / [SX, 110950])
kmlen = {}
res = {}
for lab, L in (("舗装", 1), ("車道すべて", 3)):
    segs = []
    far = 0
    for p, v in B.items():
        if v["km"] < 3.4:
            continue
        r = R.get(p) or R.get(p[::-1]) or {}
        pts = [q[1:3] for q in r.get(L, {}).get("pts", [])]
        for M in (1, L):
            pts += [q[:2] for q in (r.get("raw_pts", {}).get(M) or [])]
        ln = pj(v["line"])
        parts = [q for q in shapely.get_parts(shapely.line_merge(ln) if ln.geom_type == "MultiLineString" else ln) if q.length > 1]
        cuts = collections.defaultdict(list)
        if pts:
            P = shapely.points(np.array(pts) * [SX, 110950])
            tree = shapely.STRtree(parts)
            ix, d = tree.query_nearest(P, return_distance=True, all_matches=False)
            for a, b, dd in zip(ix[0], ix[1], d):
                if dd > 1500:
                    far += 1
                    continue
                cuts[b].append(parts[b].project(P[a]))
        # 1 km は東西を 36.5 度の縮尺で近似。組の長さは楕円体の値に合わせて直す
        k = v["km"] / (sum(q.length for q in parts) / 1000)
        for i, q in enumerate(parts):
            cs = [0, *sorted(cuts[i]), q.length]
            for j, (s, e) in enumerate(zip(cs, cs[1:])):
                if e - s > .5:
                    segs.append((p, substring(q, s, e), (e - s) / 1000 * k, j == 0, j == len(cs) - 2))
    ends, own = [], []
    for i, (p, g, km, f, t) in enumerate(segs):
        for w, ok in ((0, f), (1, t)):
            if ok:
                ends.append(g.coords[0 if w == 0 else -1])
                own.append((i, w))
    cl = fcluster(linkage(np.array(ends), "single"), 120, "distance")
    nid = {o: ("t", int(c)) for o, c in zip(own, cl)}

    def longest(sel):
        G = nx.Graph()
        for i in sel:
            u, v = nid.get((i, 0), (i, 0)), nid.get((i, 1), (i, 1))
            if u != v and (not G.has_edge(u, v) or G[u][v]["km"] < segs[i][2]):
                G.add_edge(u, v, km=segs[i][2], i=i)
        out = []
        for c in nx.connected_components(G):
            H = nx.minimum_spanning_tree(G.subgraph(c), weight="km")
            a = max(nx.single_source_dijkstra_path_length(H, next(iter(c)), weight="km").items(), key=lambda x: x[1])[0]
            d, pa = nx.single_source_dijkstra(H, a, weight="km")
            b = max(d, key=d.get)
            out.append((d[b], [H[x][y]["i"] for x, y in zip(pa[b], pa[b][1:])], sum(x[2]["km"] for x in H.edges(data=True))))
        return sorted(out, reverse=True, key=lambda x: x[0])
    byp = collections.defaultdict(list)
    for i, s in enumerate(segs):
        byp[s[0]].append(i)
    inpair = {p: longest(v)[0] for p, v in byp.items()}
    alln = longest(range(len(segs)))
    fmt = lambda g: "{1:.4f},{0:.4f}".format(*un(g).coords[0]) + " 〜 " + "{1:.4f},{0:.4f}".format(*un(g).coords[-1])
    print("==", lab, "線から 1.5 km より遠いまたぎ (海の橋など)", far)
    for p, o in sorted(inpair.items(), key=lambda x: -x[1][0])[:15]:
        print("  組の中", *p, round(o[0], 1), "km", fmt(segs[o[1][0]][1]), "|", fmt(segs[o[1][-1]][1]))
    for d, path, tot in alln[:5]:
        c = collections.OrderedDict()
        for i in path:
            c[segs[i][0]] = c.get(segs[i][0], 0) + segs[i][2]
        print("  三県境も通して", round(d, 1), "km、枝も入れて", round(tot, 1), {"-".join(k): round(v, 1) for k, v in c.items()}, fmt(segs[path[0]][1]), "|", fmt(segs[path[-1]][1]))
    res[lab] = dict(inpair={p: (o[0], [un(segs[i][1]) for i in o[1]]) for p, o in inpair.items()},
                    all=[(d, [un(segs[i][1]) for i in path]) for d, path, _ in alln[:5]])
pickle.dump(res, open(OUT + "/gaps.pkl", "wb"))
rows = []
for p, v in B.items():
    r = R.get(p) or R.get(p[::-1]) or {}
    n = [r.get(L, {}).get("n", 0) for L in (1, 2, 3, 4)]
    g = res["舗装"]["inpair"].get(p, (None,))[0]
    rows.append([*p, round(v["km"], 1), *n, round(v["km"] / n[0], 1) if n[0] else "", round(g, 1) if g else ""])
rows.sort(key=lambda r: (r[3], -r[2]))
with open(pathlib.Path(__file__).resolve().parents[1] / "research/pairs.csv", "w") as f:
    w = csv.writer(f)
    w.writerow("県A 県B 県境km 舗装の道の数 林道などを足した数 通行制限の道も足した数 歩く道も足した数 舗装の道1本あたりの県境km 舗装の道が無い最長km".split())
    w.writerows(rows)
print("1 本あたりの県境が長い組", sorted([r for r in rows if r[7]], key=lambda r: -r[7])[:12])
