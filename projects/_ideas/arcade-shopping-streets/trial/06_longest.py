"""「日本一」の物差しを 4 つにそろえて測り直す。03 のあとに実行する。

  物差し A: つながった屋根を、枝分かれも足す。すき間は 5、30、60 m の 3 通りで試す
  物差し B: まっすぐな 1 本。向きの変わりが 40 度以内の線だけをつなぐ (すき間は同じ 3 通り)
  すき間の長さは、どれも足さない。
OSM の屋根の線がもとなので、OSM に描かれていない屋根 (仙台、佐世保の一部など) は短く出る。research/findings.md の「長さ」で補う。
空中写真で見て順位から外した線: しまなみ海道 (自転車道)、大分と豊岡と富山 (広い道の歩道の屋根)、34.67,135.48 (球場の周り)、栃尾 (雁木)、元町高架下 (線路の下)、久慈岩泉線 (山の道)。
天神橋筋は 1 本ずつ南北に投影して、屋根 274、541、7、851 m、すき間 44、14、25 m (屋根の合計 1,674 m)。
"""
from pathlib import Path
import geopandas as gpd, numpy as np, pandas as pd
from shapely.strtree import STRtree
from shapely.ops import linemerge
C = Path(__file__).resolve().parents[4] / "tmp/.cache/arcade-shopping-streets"
w = gpd.read_parquet(C / "full_ways.parquet"); R = gpd.read_parquet(C / "full_clusters.parquet"); ok = set(R[R.ok].cl)
w = w[w.cl.isin(ok) | (w.name != "")]
def groups(n, pairs):
    p = list(range(n))
    def f(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for i, j in pairs: p[f(i)] = f(j)
    return [f(i) for i in range(n)]
rowsA, rowsB = [], []
for z, d in w.groupby("utm"):
    d = d.to_crs(z).reset_index(drop=True); g = d.geometry.values; T = STRtree(g)
    # 両端の向き
    E = []
    for i, x in enumerate(g):
        c = np.asarray(x.coords)[:, :2]
        for a, b in ((c[0], c[min(1, len(c)-1)]), (c[-1], c[-2])):
            v = (a - b) / (np.hypot(*(a - b)) or 1); E.append((i, a, v))
    pts = np.array([e[1] for e in E])
    from scipy.spatial import cKDTree
    K = cKDTree(pts)
    for gap in (5, 30, 60):
        A = groups(len(g), [(i, j) for i, j in zip(*T.query(g, predicate="dwithin", distance=gap)) if i < j])
        for k, x in d.groupby(A): rowsA.append((gap, x.len.sum(), "|".join(sorted(set(x.name) - {""}))[:70], *x.to_crs(4326).union_all().representative_point().coords[0]))
        # まっすぐ: 端どうしを、いちばん曲がりの小さい相手 1 つだけにつなぐ
        cand = []
        for a, b in K.query_pairs(gap):
            (i, p, u), (j, q, v) = E[a], E[b]
            if i == j: continue
            t = q - p; n = np.hypot(*t); cs = -float(u @ v)
            if n > 1: cs = min(cs, float(u @ t) / n if n > 8 else cs)
            if cs > np.cos(np.radians(40)): cand.append((n > 1, -cs + n / 200, a, b))
        used, pr = set(), []
        for _, _, a, b in sorted(cand):
            if a in used or b in used: continue
            used |= {a, b}; pr.append((E[a][0], E[b][0]))
        B = groups(len(g), pr)
        for k, x in d.groupby(B): rowsB.append((gap, x.len.sum(), "|".join(sorted(set(x.name) - {""}))[:70], *x.to_crs(4326).union_all().representative_point().coords[0]))
for t, r in (("A つながり", rowsA), ("B まっすぐ", rowsB)):
    r = pd.DataFrame(r, columns=["gap", "len", "name", "lon", "lat"])
    r.to_csv(C / f"longest_{t[0]}.csv", index=False)
    for gap in (5, 30, 60):
        print("##", t, "すき間", gap)
        for x in r[r.gap == gap].nlargest(16, "len").itertuples(): print(round(x.len), x.name, f"{x.lat:.4f},{x.lon:.4f}")
