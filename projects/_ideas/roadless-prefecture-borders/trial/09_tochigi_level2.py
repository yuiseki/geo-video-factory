"""施設の道まで足すと、埼玉から栃木の本体へ遊水地の中を抜けられるように見える道筋を引く。
使い方: python3 09_tochigi_level2.py OUT hw.osm.pbf"""
import pathlib
import re
import subprocess
import sys

import numpy as np
from scipy.sparse.csgraph import dijkstra

src = (pathlib.Path(__file__).parent / "06_detours.py").read_text()
exec(src[:src.index('G, px, _, _, _ = net(')])
bd = pickle.load(open(OUT + "/borders.pkl", "rb"))["osm"]
G, px, W, i, s = net((139.55, 36.15, 139.80, 36.45), 2)
ok = shapely.contains_xy(shapely.union_all([bd["栃木県"], bd["埼玉県"]]), px[:, 0], px[:, 1])
C = G.tocoo()
m = ok[C.row] & ok[C.col]
g = coo_matrix((C.data[m], (C.row[m], C.col[m])), shape=C.shape).tocsr()
f = lambda q: np.argmin(np.hypot((px[:, 0] - q[1]) * 89800, (px[:, 1] - q[0]) * 110950) + (~ok) * 1e9)
a, b = f((36.2058, 139.6660)), f((36.2560, 139.6480))
d, pr = dijkstra(g, directed=False, indices=a, return_predecessors=True)
print("道のり km", d[b] / 1000)
if np.isfinite(d[b]):
    path = [b]
    while path[-1] != a:
        path.append(pr[path[-1]])
    path = path[::-1]
    # 道の番号は、辺の両端の頂点から引く
    X = {}
    _, _, WW, ii, _ = G, px, W, i, s
    a_, b_, cc, dd = 139.55, 36.15, 139.80, 36.45
    mm = np.flatnonzero((x > a_ * 1e7) & (x < cc * 1e7) & (y > b_ * 1e7) & (y < dd * 1e7) & (lv[way] <= 2))
    u, inv = np.unique(n[mm], return_inverse=True)
    for q in np.flatnonzero((np.diff(mm) == 1) & (np.diff(way[mm]) == 0)):
        X[inv[q], inv[q + 1]] = X[inv[q + 1], inv[q]] = int(wid[way[mm[q]]])
    seq = []
    for p, q in zip(path, path[1:]):
        w = X[p, q]
        if not seq or seq[-1][0] != w:
            seq.append([w, px[p].round(5).tolist(), 0])
        seq[-1][2] += g[p, q] or g[q, p]
    o = subprocess.run(["osmium", "getid", sys.argv[2], *{f"w{w}" for w, _, _ in seq}, "-f", "opl", "-o", "-"], capture_output=True, text=True).stdout
    t = {int(l.split(" ")[0][1:]): re.search(r" T(\S*)", l)[1] for l in o.splitlines()}
    for w, p, k in seq:
        print(w, p, round(k), "m", re.sub("%([0-9a-f]+)%", lambda z: chr(int(z[1], 16)), t.get(w, ""))[:140])
