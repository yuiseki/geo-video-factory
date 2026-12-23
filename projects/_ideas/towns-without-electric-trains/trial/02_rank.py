"""電化した線路の駅が 1 つも無い市町村を、人口の順に並べる。

再現の手順: 01_electrified.py のあと、リポジトリの根で
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- env ADMIN=<jp-admin-2026-09 の municipalities.parquet> python3 <このファイル>
出力: research/towns.csv (線路のある街の全部)、$C/muni.parquet
"""
import os
from pathlib import Path
import geopandas as gpd, pandas as pd, shapely
C = Path("tmp/.cache/towns-without-electric-trains"); R = Path(__file__).resolve().parents[1] / "research"
a = pd.read_parquet(os.environ["ADMIN"])
a = a[a.ward.isna() | (a.pref == "東京都")]
a = a[~a.code5.between("01695", "01700")]
g = gpd.GeoDataFrame(a[["code5", "pref", "name", "population"]].reset_index(drop=True), geometry=shapely.from_wkb(a.geometry.values), crs=4326)
t = gpd.read_parquet(C / "stations.parquet").set_crs(4326, allow_override=True)
t["geometry"] = t.geometry.interpolate(.5, normalized=True)
j = gpd.sjoin(t, g[["code5", "geometry"]], predicate="within")
s = gpd.read_parquet(C / "sections.parquet").set_crs(4326, allow_override=True)
k = gpd.sjoin(s[["line", "op", "elec", "geometry"]], g[["code5", "geometry"]], predicate="intersects")
x = pd.read_excel("tmp/.cache/lost-rail-cities/census2025_1-1.xlsx", header=None, skiprows=14)
x = x[~x[6].astype(str).str.contains("旧：")]; x["c"] = x[5].astype(str).str.zfill(5); x = x.drop_duplicates("c").set_index("c")[7]
g["pop2020"] = g.population; g["pop2025"] = pd.to_numeric(g.code5.map(x)); print("2025 年の値が無い街", g[g.pop2025.isna()].name.tolist())
g["population"] = g.pop2025.fillna(g.pop2020)  # 順位は 2025 年 10 月 1 日の国勢調査
G = j.groupby("code5")
g["n_st"] = g.code5.map(j.groupby("code5").code.nunique()).fillna(0).astype(int)
g["n_el"] = g.code5.map(j[j.el].groupby("code5").code.nunique()).fillna(0).astype(int)
g["lines"] = g.code5.map(G.apply(lambda d: "/".join(sorted(set(d.op.str.replace("旅客鉄道", "") + " " + d.line))), include_groups=False))
g["pass_el"] = g.code5.map(k[k.elec == 1].groupby("code5").line.agg(lambda x: "/".join(sorted(set(x)))))
g["touch"] = g.code5.isin(k.code5)
g.to_parquet(C / "muni.parquet")
r = g[g.n_st > 0]; z = r[r.n_el == 0].sort_values("population", ascending=False)
print("市区町村", len(g), "駅がある", len(r), "電化した駅が無い", len(z), "人口", int(z.population.sum()), "市", z.name.str.endswith("市").sum())
print("駅が無い", (g.n_st == 0).sum(), "人口", int(g[g.n_st == 0].population.sum()), "うち線路は通る", ((g.n_st == 0) & g.touch).sum())
print(g[g.n_st == 0].sort_values("population", ascending=False).head(12)[["pref", "name", "population", "touch"]].to_string())
print(z.head(30)[["pref", "name", "population", "pop2020", "n_st", "lines", "pass_el"]].to_string())
r.drop(columns=["geometry", "touch"]).sort_values(["n_el", "population"], ascending=[True, False]).assign(no_electric=lambda d: d.n_el == 0).to_csv(R / "towns.csv", index=False)
print("上位のあと", " ".join(f"{b}{int(p)}" for b, p in zip(z.name[30:], z.population[30:])))
