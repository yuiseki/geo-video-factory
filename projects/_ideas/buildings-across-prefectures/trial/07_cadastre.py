"""独立の資料との照合。登記所備付地図 (法務省、2026 年、公共座標の筆だけ) で、候補の建物が両方の県の土地の上に建っているかを見る。

使い方: python3 -I 07_cadastre.py <C> <moj-chizu の data/raw/2026/geojson> <jp-admin の municipalities.parquet>
出力: C/cadastre.pkl、画面にまとめ
方法 (計算の前に決めた):
  - 候補 (ベクトルタイルで深さ 5 m 以上、929 棟) から 60 m 以内に面のある市区町村の筆だけを読む。
  - 筆の地図の県の境: A 県の筆の縁のうち、B 県の筆の縁から 0.5 m 以内の所。ここからベクトルタイルの線までの距離を、線のずれとする。
  - 建物の 70 % 以上が両県の筆で覆われる時だけ判定する。A 側の部分から B 側の部分まで、いちばん遠い点の距離 (逆も) の小さい方を「筆で測った深さ」とする。
    道や水路は筆の無いことがあるので、覆われない建物は「判定できない」に残す。
利用条件: 登記所備付地図データ利用規約 (法務省)。出典を書けば加工と商用も可。ほかの情報と合わせて個人を特定することは禁止なので、数だけを出す。
"""
import collections, pathlib, pickle, sys
import duckdb, numpy as np, pyogrio, shapely
C, G = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); R = 6378137.0
T = [r for r in pickle.load(open(C / "table.pkl", "rb")) if r["depth"] >= 5]
def m(g): return shapely.transform(g, lambda c: np.stack([np.radians(c[:, 0]) * R, np.arcsinh(np.tan(np.radians(c[:, 1]))) * R], 1))
def inv(g): return shapely.transform(g, lambda c: np.stack([np.degrees(c[:, 0] / R), np.degrees(np.arctan(np.sinh(c[:, 1] / R)))], 1))
g = np.array([r["geom"] for r in T], object); buf = shapely.buffer(g, 75); bt = shapely.STRtree(buf)
con = duckdb.connect(); con.execute("set memory_limit='1500MB'")
cols = [c[0] for c in con.execute(f"describe select * from '{sys.argv[3]}'").fetchall()]; print(cols)
mu = con.execute(f"select lg_code, geometry from '{sys.argv[3]}' where geometry is not null").fetchall()
need = set()
gl = shapely.STRtree(inv(buf))
for code, w in mu:
    q = shapely.from_wkb(bytes(w))
    if len(gl.query(q, predicate="intersects")): need.add(str(code)[:5])
print("市区町村", len(need), flush=True)
par = collections.defaultdict(list); nofile = []
for code in sorted(need):
    fs = sorted((G / code[:2]).glob(f"{code}_*.geojson"))
    if not fs: nofile.append(code)
    for f in fs:
        d = pyogrio.read_dataframe(f, columns=[])
        p = m(d.geometry.values)
        i, j = bt.query(p, predicate="intersects")
        for a, b in zip(i, j): par[b].append((code[:2], p[a]))
print("筆の地図が無い", len(nofile), flush=True)
pickle.dump({T[k]["id"]: v for k, v in par.items()}, open(C / "parcels.pkl", "wb"))
L = pickle.load(open(C / "border.pkl", "rb"))["lines"]; lt = shapely.STRtree(L)
off, out = [], []
for k, r in enumerate(T):
    s = np.cosh(r["geom"].centroid.y / R); by = collections.defaultdict(list)
    for p, q in par.get(k, []): by[p].append(shapely.make_valid(q))
    o = dict(id=r["id"], pair=r["pair"], depth=r["depth"], area=r["area"], cad=None, off=None)
    if len(by) >= 2:
        U = {p: shapely.union_all(v) for p, v in by.items()}; ps = sorted(U, key=lambda p: -U[p].area)[:2]; A, B = U[ps[0]], U[ps[1]]
        sh = shapely.intersection(A.boundary, B.boundary.buffer(.5 * s))
        if sh.length > 3 * s:
            pt = shapely.line_interpolate_point(shapely.line_merge(sh) if sh.geom_type == "MultiLineString" else sh, np.arange(0, sh.length, 3 * s))
            o["off"] = float(np.median(lt.query_nearest(pt, return_distance=True, all_matches=False)[1]) / s)
        a, b = shapely.intersection(r["geom"], A), shapely.intersection(r["geom"], B)
        o["cover"] = (a.area + b.area) / r["geom"].area
        if o["cover"] >= .7:
            def far(x, y):
                if x.area < 1 or y.area < 1: return 0.
                return float(shapely.distance(shapely.points(shapely.get_coordinates(shapely.segmentize(x, 1.))), y).max() / s)
            o["cad"] = min(far(a, b), far(b, a))
    out.append(o)
pickle.dump(out, open(C / "cadastre.pkl", "wb"))
of = np.array([o["off"] for o in out if o["off"] is not None])
print("線のずれを測れた候補", len(of), "中央値", round(np.median(of), 2), "m 90 % 点", round(np.percentile(of, 90), 1), [(t, round((of <= t).mean(), 3)) for t in (1, 2, 5, 10, 20)])
j = [o for o in out if o["cad"] is not None]
print("判定できた", len(j), "/", len(out))
for lo, hi in ((5, 7), (7, 10), (10, 20), (20, 999)):
    q = [o for o in j if lo <= o["depth"] < hi]
    print(f"地図の深さ {lo}〜{hi} m:", len(q), "筆でも両県にかかる (2 m 以上)", sum(o["cad"] >= 2 for o in q), "5 m 以上", sum(o["cad"] >= 5 for o in q), "かからない (0.5 m 未満)", sum(o["cad"] < .5 for o in q))
print("合計 筆で 2 m 以上", sum(o["cad"] >= 2 for o in j), "5 m 以上", sum(o["cad"] >= 5 for o in j))
print(collections.Counter("/".join(o["pair"]) for o in j if o["cad"] >= 5).most_common(12))
