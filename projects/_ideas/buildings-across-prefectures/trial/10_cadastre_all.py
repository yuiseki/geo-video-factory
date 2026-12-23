"""2 回目の数え方。境から 80 m 以内の建物を全部、登記所備付地図の筆 (2026 年、公共座標) で調べる。
使い方: python3 -I 10_cadastre_all.py <C> <geojson のフォルダ> <jp-admin の municipalities.parquet>    出力: C/cad_all.pkl
約束は research/findings.md の「約束の変更」。利用条件は 07_cadastre.py と同じ。"""
import collections, pathlib, pickle, sys
import duckdb, numpy as np, pyogrio, shapely
C, GD = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); R = 6378137.0
def m(g): return shapely.transform(g, lambda c: np.stack([np.radians(c[:, 0]) * R, np.arcsinh(np.tan(np.radians(c[:, 1]))) * R], 1))
def inv(g): return shapely.transform(g, lambda c: np.stack([np.degrees(c[:, 0] / R), np.degrees(np.arctan(np.sinh(c[:, 1] / R)))], 1))
g = pickle.load(open(C / "bld_near.pkl", "rb")); s = np.cosh(shapely.get_y(shapely.centroid(g)) / R)
k = shapely.area(g) / s ** 2 >= 20; g, s = g[k], s[k]; print("20 平方 m 以上の建物", len(g))
buf = shapely.buffer(g, 30 * s); bt = shapely.STRtree(buf)
L = pickle.load(open(C / "border.pkl", "rb"))["lines"]; lt = shapely.STRtree(L); dist = lt.query_nearest(g, return_distance=True, all_matches=False)[1] / s
con = duckdb.connect(); con.execute("set memory_limit='1500MB'"); gl = shapely.STRtree(inv(buf)); need = set()
for code, w in con.execute(f"select lg_code, geometry from '{sys.argv[3]}' where geometry is not null").fetchall():
    if len(gl.query(shapely.from_wkb(bytes(w)), predicate="intersects")): need.add(str(code)[:5])
print("市区町村", len(need), flush=True)
P, F, par, nof = [], [], collections.defaultdict(list), 0
for n, code in enumerate(sorted(need)):
    fs = sorted((GD / code[:2]).glob(f"{code}_*.geojson")); nof += not fs
    for f in fs:
        p = m(pyogrio.read_dataframe(f, columns=[]).geometry.values); i, j = bt.query(p, predicate="intersects")
        u, v = np.unique(i, return_inverse=True); o = len(P); P += list(shapely.make_valid(p[u])); F += [code[:2]] * len(u)
        for a, b in zip(v, j): par[b].append(o + a)
    if n % 50 == 0: print(n, len(P), flush=True)
P = np.array(P, object); print("筆の地図が無い", nof, "読んだ筆", len(P), flush=True)
out = []
for b, q in par.items():
    by = collections.defaultdict(list)
    for x in q: by[F[x]].append(x)
    if len(by) < 2: continue
    U = {p: shapely.union_all(P[v]) for p, v in by.items()}; I = {p: shapely.intersection(g[b], u) for p, u in U.items()}
    cov = sum(x.area for x in I.values()) / g[b].area; pp = sorted(I, key=lambda p: -I[p].area)[:2]; A, B = I[pp[0]], I[pp[1]]
    def far(x, y):
        if x.area / s[b] ** 2 < 1 or y.area / s[b] ** 2 < 1: return 0.
        return float(shapely.distance(shapely.points(shapely.get_coordinates(shapely.segmentize(x, 1.))), y).max() / s[b])
    a, d = U[pp[0]], U[pp[1]]; sh = shapely.intersection(a.boundary, d.boundary.buffer(.5 * s[b])); off = None
    if sh.length > 3 * s[b]:
        pt = shapely.line_interpolate_point(shapely.line_merge(sh) if sh.geom_type == "MultiLineString" else sh, np.arange(0, sh.length, 3 * s[b]))
        off = float(np.median(lt.query_nearest(pt, return_distance=True, all_matches=False)[1]) / s[b])
    out.append(dict(b=int(b), geom=g[b], area=g[b].area / s[b] ** 2, cover=min(cov, 1), pref=pp, share=B.area / g[b].area, cad=min(far(A, B), far(B, A)), overlap=shapely.intersection(A, B).area / s[b] ** 2, off=off, dist=float(dist[b]), par=[(F[x], P[x]) for x in q] if min(A.area, B.area) > 0 else None))
pickle.dump(out, open(C / "cad_all.pkl", "wb"))
J = [o for o in out if o["cover"] >= .7]; of = np.array([o["off"] for o in J if o["off"] is not None])
print("境から 50 m 以内の建物", int((dist <= 50).sum()), "うち調べられた", sum(o["dist"] <= 50 for o in J), "80 m までの調べられた", len(J))
print("線のずれ 中央値", round(np.median(of), 1), "90 %", round(np.percentile(of, 90), 1), "5 m 以内", round((of <= 5).mean(), 3), len(of))
print("筆でまたぐ", {d: sum(o["cad"] >= d for o in J) for d in (2, 5, 10, 20)}, "うち線から 5 m より離れていた (5 m 以上のまたぎ)", sum(o["cad"] >= 5 and o["dist"] > 0 for o in J))
print(collections.Counter("/".join(sorted(o["pref"])) for o in J if o["cad"] >= 5).most_common()); print("調べられた数", collections.Counter("/".join(sorted(o["pref"])) for o in J).most_common(15)); print("== done ==")
