"""駅が中心から 1 km 以内にある街と、無い街で、人口の動きを比べる。

  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/newtowns-without-rail/trial/04_population.py <手元の公開データの根>
条件は trial/rules.txt の 6 (計算の前に決めた)。2000 年の人口は町丁字の名前でつないだ表
(企画 newtown-same-age の 02_join.py が作る towns.parquet) を使う。名前がつながらない町丁字は両方の年から外す。
"""
import sys, warnings
from pathlib import Path
import geopandas as gpd, pandas as pd
warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[4]; HERE = Path(__file__).resolve().parent
T = pd.read_csv(HERE / "towns.tsv", sep="\t", dtype=str)
N = pd.read_parquet(ROOT / "tmp/.cache/newtown-same-age/towns.parquet", columns=["key", "city", "town", "n", "n_2000", "n_2010", "n_2020", "level"])
R = pd.read_csv(HERE.parent / "research/towns.csv")
METRO = {"11", "12", "13", "14", "23", "26", "27", "28", "29", "08", "24", "30"}
rows = []
import re
N["town"] = N.town.astype(str); N["city"] = N.city.astype(str)
N["code"] = N.key.str[:2]
print(N[N.city.str.contains("守谷")].head(4).to_string())
for t in T.itertuples():
    g = []
    for s in t.sel.split(";"):
        c, r = s.split(":")
        q = N[N.code.isin(t.pref.split(",")) & N.city.str.endswith(c)]
        g.append(q[q.town.str.replace("大字", "").str.contains(r, regex=True)])
    g = pd.concat(g)
    k = g[g.n_2000.notna() & g.n_2020.notna()]
    if len(k) > 1:  # 丁目の親の行 (合計) と子の二重計上を防ぐ
        par = [a for a in k.index if any((k.town != k.town[a]) & k.town.str.startswith(k.town[a]) & (k.city == k.city[a]))]
        k = k.drop(par)
    rows.append(dict(id=int(t.id), p2000=k.n_2000.sum(), p2020k=k.n_2020.sum(), p2025=k.n.sum(), pref=t.pref.split(",")[0]))
D = R.merge(pd.DataFrame(rows), on="id")
D["cover"] = D.p2020k / D.pop2020; D["r"] = D.p2020k / D.p2000; D["plan"] = D.pop2020 / D.plan_pop; D["near"] = D.km <= 1
D["metro"] = D.pref.isin(METRO)
print(D[["id", "name", "start", "km", "pop2020", "p2000", "p2020k", "cover", "r", "plan"]].round(2).to_string())
D.to_csv(HERE.parent / "research/population.csv", index=False)
S = D[D.start.astype(float).between(1955, 1985)]
for nm, q in [("全部", S), ("大都市圏", S[S.metro]), ("それ以外", S[~S.metro])]:
    for v in ["r", "plan"]:
        z = q[(q.cover.between(.6, 1.4))] if v == "r" else q
        print(nm, v, z.groupby("near")[v].agg(["count", "median", "min", "max"]).round(2).to_dict("index"))
