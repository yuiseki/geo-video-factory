"""候補に県の組と OSM の名前を付け、目で見る 60 件 (深い順 30、残りから無作為 30) と、漏れを測る 40 点を選ぶ。
使い方: python3 -I 05_sample.py <C>
出力: C/table.pkl (候補の全部)、C/top.pkl、C/rand.pkl、C/miss.pkl
"""
import collections, pathlib, pickle, random, sys
import numpy as np, shapely
C = pathlib.Path(sys.argv[1]); R = 6378137.0
N = pickle.load(open(C / "lines.pkl", "rb"))
def m(g): return shapely.transform(g, lambda c: np.stack([np.radians(c[:, 0]) * R, np.arcsinh(np.tan(np.radians(c[:, 1]))) * R], 1))
nl, nk = [], []
for k, (g, _) in N.items():
    for q in shapely.get_parts(m(g)): nl.append(q); nk.append(k)
nt = shapely.STRtree(nl)
G = pickle.load(open(C / "cand_gsi.pkl", "rb")); O = pickle.load(open(C / "cand_osm.pkl", "rb"))
ot = shapely.STRtree([o["geom"] for o in O])
for i, r in enumerate(G):
    r["id"] = i; r["pair"] = nk[nt.nearest(r["geom"])]
    r["osm"] = []
    for j in ot.query(r["geom"], predicate="intersects"):
        a = shapely.intersection(shapely.make_valid(r["geom"]), O[j]["geom"]).area
        if a > .3 * min(r["geom"].area, O[j]["geom"].area): r["osm"].append((O[j]["attr"], round(O[j]["depth"], 1)))
T = [r for r in G if r["area"] >= 20 and r["depth"] > 0]
pickle.dump(T, open(C / "table.pkl", "wb"))
A = [r for r in T if r["depth"] >= 5]
print("種類 (3101 普通、3102 堅ろう、3103 高層、3111/3112 無壁舎)", collections.Counter(r["attr"] for r in A), [ (d,sum(r["depth"]>=d and r["attr"] in (3111,3112) for r in T)) for d in (0,2,5,10,20)])
print("OSM の建物も 5 m 以上でまたぐ", sum(any(d >= 5 for _, d in r["osm"]) for r in A), "OSM に形がある", sum(bool(r["osm"]) for r in A), "/", len(A))
rnd = random.Random(20261224); rest = sorted(rnd.sample(A[30:], 30), key=lambda r: -r["depth"])
def chip(r, k):
    c = r["geom"].centroid
    b = r["geom"].bounds; s = max(b[2] - b[0], b[3] - b[1]) / np.cosh(c.y / R)
    return dict(x=c.x, y=c.y, half=max(35, s * .75), title=f"{k} #{r['id']} {'/'.join(r['pair'])} 深さ{r['depth']:.0f}m 小さい側{r['share']:.0%} {r['area']:.0f}m2")
pickle.dump([chip(r, i + 1) for i, r in enumerate(A[:30])], open(C / "top.pkl", "wb"))
pickle.dump([chip(r, i + 1) for i, r in enumerate(rest)], open(C / "rand.pkl", "wb"))
for i, r in enumerate(A[:60]):
    c = r["geom"].centroid
    nm = [a.get("name") or a.get("building") for a, _ in r["osm"]]
    print(i + 1, r["id"], "/".join(r["pair"]), round(r["depth"], 1), f"{r['share']:.0%}", round(r["area"]), r["attr"], round(np.degrees(np.arctan(np.sinh(c.y / R))), 5), round(np.degrees(c.x / R), 5), nm[:4])
