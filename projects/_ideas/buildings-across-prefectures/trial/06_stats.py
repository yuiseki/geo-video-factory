"""県の組ごとの数、町と山の差、川や道に沿う境との差、そして「線をずらした時」との比べ (約束のあとに足した検算) を出す。
使い方: python3 -I 06_stats.py <C>    出力: 画面、research/pairs.csv の元 (C/pairs.csv)、C/pts.npz

ずらす検算: 境の線を東西南北と斜めの 8 方向へ 30、45、60 m 平行に動かし、同じ数え方で深さ 5 m 以上の建物を数える。
建物が境と関係なく建っているなら、ずらしても数は同じになる。ずらすと増えるなら、建物は境を避けて建っている。
"""
import collections, csv, importlib.util, pathlib, pickle, sys
import numpy as np, shapely
C = pathlib.Path(sys.argv[1]); R = 6378137.0
B = pickle.load(open(C / "border.pkl", "rb")); L = np.array(B["lines"], object)
T = pickle.load(open(C / "table.pkl", "rb"))
N = pickle.load(open(C / "lines.pkl", "rb"))
def m(g): return shapely.transform(g, lambda c: np.stack([np.radians(c[:, 0]) * R, np.arcsinh(np.tan(np.radians(c[:, 1]))) * R], 1))
# 境の上の 50 m おきの点
P, K = [], []
for k, (g, _) in N.items():
    for l in shapely.get_parts(m(g)):
        c = np.cosh(l.centroid.y / R)
        q = shapely.get_coordinates(shapely.line_interpolate_point(l, np.arange(25 * c, max(l.length, 26 * c), 50 * c)))
        P.append(q); K += [k] * len(q)
P = np.concatenate(P); cs = np.cosh(P[:, 1] / R); pp = shapely.points(P)
z = np.load(C / "near_gsi.npz"); bx = z["xy"]; bd = z["d"]
from scipy.spatial import cKDTree
t = cKDTree(bx)
n100 = np.array([len(t.query_ball_point(p, 100 * c)) for p, c in zip(P, cs)])
kind = np.where(n100 >= 20, "町", np.where(n100 == 0, "建物の無い境", "まばら"))
dw = shapely.STRtree(B["water"]).query_nearest(pp, max_distance=60, return_distance=True, all_matches=False)
dr = shapely.STRtree(B["road"]).query_nearest(pp, max_distance=60, return_distance=True, all_matches=False)
W = np.full(len(P), 999.); W[dw[0][0]] = dw[1] / cs[dw[0][0]]
D = np.full(len(P), 999.); D[dr[0][0]] = dr[1] / cs[dr[0][0]]
al = np.where(W < 15, "川や水路", np.where(D < 15, "道", "どちらでもない"))
np.savez(C / "pts.npz", P=P, kind=kind, along=al, n=n100, pair=np.array(["/".join(k) for k in K]))
A = [r for r in T if r["depth"] >= 5]
xy = np.array([shapely.get_coordinates(shapely.centroid(r["geom"]))[0] for r in A]); i = cKDTree(P).query(xy)[1]
print("点", len(P), "=", round(len(P) * .05), "km")
for nm, v in (("種類", kind), ("沿う物", al)):
    for u in np.unique(v):
        print(nm, u, "境", round((v == u).sum() * .05), "km", f"{(v == u).mean():.1%}", "またぐ", (v[i] == u).sum(), "1 km あたり", round((v[i] == u).sum() / ((v == u).sum() * .05), 3))
for u in np.unique(al):
    s = (al == u) & (kind == "町"); print("町の中で", u, round(s.sum() * .05), "km またぐ", s[i].sum(), "1 km あたり", round(s[i].sum() / (s.sum() * .05), 2))
bi = cKDTree(P).query(bx)[1]; near = bd <= 50; Kj = np.array(["/".join(k) for k in K])
rows = []
for k in N:
    j = "/".join(k); s = Kj == j; rr = [r for r in A if r["pair"] == k]
    nb = int((near & (Kj[bi] == j)).sum())
    rows.append([k[0], k[1], round(N[k][1], 1), round((s & (kind == "町")).sum() * .05, 1), nb, *[sum(r["depth"] >= d for r in T if r["pair"] == k) for d in (2, 5, 10, 20)]])
rows.sort(key=lambda r: -r[6])
w = csv.writer(open(C / "pairs.csv", "w")); w.writerow(["a", "b", "境_km", "町の境_km", "境から50m以内の建物", "深さ2m以上", "5m以上", "10m以上", "20m以上", "5m以上_境1kmあたり", "5m以上_建物1000棟あたり"])
for r in rows: w.writerow(r + [round(r[6] / r[2], 2), round(1000 * r[6] / r[4], 1) if r[4] else ""])
for r in rows[:22]: print(*r, round(r[6] / r[2], 2), round(1000 * r[6] / r[4], 1) if r[4] else "")
print("1 棟以上ある組", sum(r[6] > 0 for r in rows), "/", len(rows), "上位 3 組の割合", round(sum(r[6] for r in rows[:3]) / len(A), 3))
print("50 m 以内の建物", int(near.sum()), "1000 棟あたり", round(1000 * len(A) / near.sum(), 1))
print("面積の分布 (5 m 以上)", {k: v for k, v in collections.Counter("<150" if r["area"] < 150 else "150-500" if r["area"] < 500 else "500-1000" if r["area"] < 1000 else ">=1000" for r in A).items()})
if len(sys.argv) > 2:
    sp = importlib.util.spec_from_file_location("c", pathlib.Path(__file__).parent / "02_count.py"); sys.argv = [sys.argv[0], str(C), "none"]
    src = pathlib.Path(__file__).with_name("02_count.py").read_text().replace("\nmain()\n", "\n"); ns = {}; exec(compile(src, "c", "exec"), ns)
    g = pickle.load(open(C / "bld_near.pkl", "rb"))
    print("ずらさない", {d: sum(r["depth"] >= d and r["area"] >= 20 for r in ns["candidates"](g, list(L), [0] * len(g))) for d in (2, 5, 10)}, flush=True)
    lc = np.cosh(np.array([l.centroid.y for l in L]) / R)
    for dist in (30, 45, 60):
        a = []
        for q in range(8):
            ux, uy = np.cos(q * np.pi / 4), np.sin(q * np.pi / 4)
            M = [shapely.transform(l, lambda c, s=s: c + [dist * s * ux, dist * s * uy]) for l, s in zip(L, lc)]
            c = ns["candidates"](g, M, [0] * len(g)); a.append([sum(r["depth"] >= d and r["area"] >= 20 for r in c) for d in (2, 5, 10)])
        print("ずらし", dist, "m 8 方向の平均 (2、5、10 m)", np.mean(a, 0).round(), "5 m の最小と最大", min(x[1] for x in a), max(x[1] for x in a), flush=True)
