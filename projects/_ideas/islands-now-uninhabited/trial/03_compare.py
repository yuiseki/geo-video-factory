"""無人になった島と、同じくらいの大きさと距離で人が残った島を比べる。条件は research/findings.md に計算の前に書いた。

使い方 (リポジトリの根で):
  uv run --no-project --with 'numpy<2' --with pandas --with pyarrow --with scipy --with shapely \
    python -I projects/_ideas/islands-now-uninhabited/trial/03_compare.py <bridged_cache> <cache_dir> <無人になった島の表 CSV>
入力: <bridged_cache>/natural.parquet、<cache_dir>/{named,terrain}.parquet、CSV の status=count の島
出力: 画面と <cache_dir>/compare.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import shapely
from scipy.spatial import cKDTree
from scipy.stats import binomtest, mannwhitneyu

BR, CACHE, CSV = map(Path, sys.argv[1:4])
MIN_POP = float(sys.argv[4]) if len(sys.argv) > 4 else 1
DROP = set(sys.argv[5].split(",")) if len(sys.argv) > 5 else set()  # 感度: 除いて回す島の名前
allp = pd.read_parquet(BR / "islands.parquet", columns=["wkb", "lat", "area_km2", "comp_car"])
order = allp.area_km2.sort_values(ascending=False).index
MAIN, BIG = [int(i) for i in order[:5]], [int(i) for i in allp.index[allp.area_km2 >= 20]]


def pts(i):
    return shapely.get_coordinates(shapely.segmentize(shapely.boundary(shapely.from_wkb(allp.wkb[i])), 60))


tm, tb = (cKDTree(np.vstack([pts(i) for i in s])) for s in (MAIN, BIG))
e = pd.read_csv(CSV)
gone = e.loc[(e.status == "count") & e.poly.notna(), ["name", "pref", "poly"]].copy()
gone = gone[~gone.name.isin(DROP)]
gone["poly"] = gone.poly.astype(int)
n = pd.read_parquet(BR / "natural.parquet")
bigc = set(allp.comp_car[BIG])
stay = n[(n.cls == "no_bridge") & (n["pop"] >= MIN_POP) & ~n.poly.isin(set(e.poly.dropna().astype(int)))]
stay = stay[~stay.comp_car.isin(bigc)][["poly", "name", "muni", "pop", "area_km2"]].copy()
gone["area_km2"] = allp.area_km2[gone.poly].to_numpy()
t = pd.read_parquet(CACHE / "terrain.parquet")
for f in (gone, stay):
    k = np.cos(np.radians(allp.lat[f.poly].to_numpy())) / 1000
    P = [pts(i) for i in f.poly]
    f["main_km"] = [tm.query(p)[0].min() for p in P] * k
    f["big_km"] = [tb.query(p)[0].min() for p in P] * k
gone, stay = (f[f.area_km2.between(.1, 10)].merge(t, on="poly") for f in (gone, stay))
gone = gone.drop_duplicates("poly")
print("無人になった島", len(gone), "残った島", len(stay))
V = ["area_km2", "big_km", "main_km", "top_m", "flat_share", "flat_km2"]
for v in V:
    print(f"  {v}: 無人になった島の中央値 {gone[v].median():.2f}  残った島の中央値 {stay[v].median():.2f}  U 検定 p={mannwhitneyu(gone[v], stay[v]).pvalue:.4f}")
rows = []
for _, g in gone.iterrows():
    a = stay.area_km2 / g.area_km2
    r = stay.big_km / max(g.big_km, .01)
    m = stay[a.between(1 / 1.5, 1.5) & (r.between(1 / 1.5, 1.5) | ((stay.big_km - g.big_km).abs() <= .5))]
    if len(m):
        rows.append(dict(name=g["name"], pref=g.pref, area_km2=g.area_km2, big_km=g.big_km, n=len(m), names="/".join(m.name.fillna("名前なし")[:6]), **{x + s: y for x in V[2:] for s, y in (("", g[x]), ("_m", m[x].median()))}))
c = pd.DataFrame(rows)
c.to_csv(CACHE / "compare.csv", index=False)
print("相手が見つかった島", len(c), "見つからない島", sorted(set(gone.name) - set(c.name)))
for x in V[2:]:
    hi, lo = int((c[x] > c[x + "_m"]).sum()), int((c[x] < c[x + "_m"]).sum())
    print(f"  {x}: 相手の中央値より大きい {hi} 島、小さい {lo} 島、符号検定 p={binomtest(hi, hi + lo).pvalue:.3f}")
b = pd.cut(pd.concat([gone.area_km2, stay.area_km2]), [.1, .2, .3, .5, .75, 1, 2, 5, 10])
s = pd.Series([1] * len(gone) + [0] * len(stay))
print(pd.DataFrame(dict(b=b.to_numpy(), g=s)).groupby("b", observed=True).g.agg(["sum", "count", "mean"]))
