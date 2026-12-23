"""県境を越える道を、県の道の網とつながっているかまで見て数える。

入力: 01 の borders.pkl、02 の r_*.npy
使い方 (rasterio、shapely、scipy が要る):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 03_crossings.py OUT osm      # 県の範囲は OSM の境界 (主)
  同じ物を OUT n03 で回すと、国土数値情報の境界で数え直す (照合)

方法:
  - 道の頂点ごとに県を決める。県境から遠い頂点は 0.002 度の格子で、近い頂点は面との内外判定で。
  - となり合う頂点の県が違う所を「またぎ」とする。
  - 段階 L (1 から 4) ごとに、段階が L 以下の道だけで県の中の網を作り、いちばん大きいつながりを
    その県の本体の網とする。
  - 県 A の本体の網から、A と B の外へ出ずに、県 B の本体の網へ着く所だけを、直接行ける道として数える。
    数十 m だけ入って戻る道、県境に沿って走る道、行き止まりの道は、ここで落ちる。
  - 100 m 以内のまたぎは 1 つにまとめる (上下線、県境に沿う蛇行)。
出力: OUT/links_{osm,n03}.pkl、OUT/pairs_levels_{osm,n03}.csv
"""
import collections
import csv
import pickle
import sys

import numpy as np
import rasterio.features
import shapely
from rasterio.transform import from_origin
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

OUT, KIND = sys.argv[1:3]
B = pickle.load(open(OUT + "/borders.pkl", "rb"))
geo = B["osm"] if KIND == "osm" else B["land"]
names = list(B["land"])
land_pairs = B["pairs"]
polys = [geo[n] for n in names]
del B, geo
RES, X0, Y1, W, H = .002, 122., 46.5, 16500, 13500
tr = from_origin(X0, Y1, RES, RES)
grid = rasterio.features.rasterize([(p, i + 1) for i, p in enumerate(polys)], (H, W), transform=tr, dtype="uint8")
edge = rasterio.features.rasterize([p.boundary for p in polys], (H, W), transform=tr, dtype="uint8", all_touched=True)
load = lambda k: np.load(f"{OUT}/r_{k}.npy", mmap_mode="r")
x, y, c, lv, wid = load("x"), load("y"), load("c"), load("l"), load("w")
N = len(x)
pref = np.zeros(N, "uint8")
near = []
for s in range(0, N, 10_000_000):
    X, Y = x[s:s + 10_000_000] / 1e7, y[s:s + 10_000_000] / 1e7
    i, j = ((Y1 - Y) / RES).astype(int), ((X - X0) / RES).astype(int)
    ok = (i >= 0) & (i < H) & (j >= 0) & (j < W)
    i, j = np.clip(i, 0, H - 1), np.clip(j, 0, W - 1)
    pref[s:s + len(X)] = np.where(ok, grid[i, j], 0)
    near.append(np.flatnonzero(edge[i, j] & ok) + s)
near = np.concatenate(near)
print("面で判定する頂点", len(near), flush=True)
X, Y = x[near] / 1e7, y[near] / 1e7
res = np.zeros(len(near), "uint8")
for k, p in enumerate(polys):
    a, b, cc, d = p.bounds
    m = np.flatnonzero((X >= a) & (X <= cc) & (Y >= b) & (Y <= d) & (res == 0))
    parts = shapely.get_parts(p)
    big = shapely.multipolygons(parts[shapely.area(parts) > 1e-9])
    shapely.prepare(big)
    res[m[shapely.contains_xy(big, X[m], Y[m])]] = k + 1
pref[near] = res
del grid, edge, X, Y, res, near

n = load("n")
u = np.unique(n)
idx = np.empty(N, "int32")
for s in range(0, N, 10_000_000):
    idx[s:s + 10_000_000] = np.searchsorted(u, n[s:s + 10_000_000])
NU = len(u)
del u, n
last = np.zeros(N, bool)
last[np.cumsum(c) - 1] = True
way_of = np.repeat(np.arange(len(c), dtype="int32"), c)
# 交差点と、道の端と、県が変わる所の頂点だけを残す (網のつながりは変わらず、大きさが 1/4 ほどになる)
brk = last.copy()
brk[:-1] |= pref[:-1] != pref[1:]      # この頂点の次で、道か県が切れる
key = np.bincount(idx, minlength=NU)[idx] > 1
key |= brk
key[1:] |= brk[:-1]
key[0] = True
kp = np.flatnonzero(key)
_, idx = np.unique(idx[kp], return_inverse=True)
idx = idx.astype("int32")
NU = idx.max() + 1
x, y, pref, way_of, last = x[kp], y[kp], pref[kp], way_of[kp], last[kp]
print("残した頂点", len(kp), "/", N, flush=True)
del key, brk, kp
seg = np.flatnonzero(~last)            # 線分 seg は頂点 seg と seg+1 を結ぶ
slv = lv[way_of[seg]]
cross = seg[(pref[seg] != pref[seg + 1]) & (pref[seg] > 0) & (pref[seg + 1] > 0)]
clv = lv[way_of[cross]]
print("またぎの線分", len(cross), flush=True)
same = pref[seg] == pref[seg + 1]
seg, slv = seg[same], slv[same]
result = {}
for L in (1, 2, 3, 4):
    s = seg[slv <= L].astype("int32")
    g = coo_matrix((np.ones(len(s), "int8"), (idx[s], idx[s + 1])), shape=(NU, NU))
    _, comp = connected_components(g, directed=False)
    del g
    cnt = np.bincount(comp[idx[s]], minlength=comp.max() + 1)
    core = {}
    for k in range(1, 48):
        m = s[pref[s] == k]
        q, z = np.unique(comp[idx[m]], return_counts=True)
        core[k] = int(q[z.argmax()])
        if L == 1:
            print(names[k - 1], "本体の網", round(z.max() / z.sum(), 4), end=" / ")
    by = collections.defaultdict(list)
    for e in cross[clv <= L]:
        a, b = int(pref[e]), int(pref[e + 1])
        ca, cb = int(comp[idx[e]]), int(comp[idx[e + 1]])
        if a > b:
            a, b, ca, cb = b, a, cb, ca
        by[a, b].append((ca, cb, int(e)))
    for (a, b), es in by.items():
        A, Bc = core[a], core[b]
        par = {}

        def f(v):
            while par.setdefault(v, v) != v:
                v = par[v]
            return v
        for ca, cb, e in es:            # 本体でない切れ端どうしをまとめる
            if ca != A and cb != Bc:
                par[f(ca)] = f(cb)
        touch = collections.defaultdict(lambda: [[], []])
        good = []
        for ca, cb, e in es:
            if ca == A and cb == Bc:
                good.append(e)
            elif ca == A:
                touch[f(cb)][0].append(e)
            elif cb == Bc:
                touch[f(ca)][1].append(e)
        for t0, t1 in touch.values():
            if t0 and t1:
                good.append(min(t0, t1, key=len)[0])
        if good:
            P = np.array([[x[e] / 1e7, y[e] / 1e7] for e in good])
            M = P * [111320 * np.cos(np.radians(P[:, 1].mean())), 110950]
            cl = fcluster(linkage(M, "single"), 100, "distance") if len(M) > 1 else np.array([1])
        else:
            cl, P = np.array([], int), np.zeros((0, 2))
        rec = result.setdefault((names[a - 1], names[b - 1]), {})
        rec[L] = dict(raw=len(es), n=len(set(cl)), pts=[
            (int(k), *map(float, P[i]), int(wid[way_of[good[i]]]), int(lv[way_of[good[i]]])) for i, k in enumerate(cl)])
        rec.setdefault("raw_pts", {})[L] = [(x[e] / 1e7, y[e] / 1e7, int(wid[way_of[e]]), int(lv[way_of[e]]), ca == A, cb == Bc)
                                             for ca, cb, e in es] if len(es) < 400 else None
    del comp, cnt
    print("\n段階", L, "済み", flush=True)
for p in land_pairs:
    result.setdefault(p, {})
pickle.dump(result, open(f"{OUT}/links_{KIND}.pkl", "wb"))
rows = []
for (a, b), r in result.items():
    lp = land_pairs.get((a, b)) or land_pairs.get((b, a))
    km = lp["km"] if lp else 0
    rows.append([a, b, round(km, 2), *[r.get(L, {}).get("n", 0) for L in (1, 2, 3, 4)], r.get(1, {}).get("raw", 0)])
rows.sort(key=lambda r: (r[3], r[4], r[5], r[6]))
with open(f"{OUT}/pairs_levels_{KIND}.csv", "w") as fo:
    w = csv.writer(fo)
    w.writerow("県A 県B 県境km 舗装の道 林道など車道まで 通行制限の道まで 歩く道まで 段階1の生のまたぎ".split())
    w.writerows(rows)
for r in rows:
    print(*r)
