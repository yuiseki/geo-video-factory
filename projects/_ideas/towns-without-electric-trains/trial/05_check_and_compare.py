"""上位 20 の街からいちばん近い電化した駅までの直線の距離、人口の階級ごとの割合、線の輸送密度の比べ。

再現の手順: 04_spread.py のあとに、リポジトリの根で
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル>
出力: research/top20.csv
"""
from pathlib import Path
import geopandas as gpd, numpy as np, pandas as pd
from pyproj import Geod
C = Path("tmp/.cache/towns-without-electric-trains"); R = Path(__file__).resolve().parents[1] / "research"
G = Geod(ellps="GRS80"); g = gpd.read_parquet(C / "muni.parquet"); r = g[(g.n_st > 0)]
c = r[r.name.str.endswith("市")]
for lo, hi in [(3e5, 1e9), (1e5, 3e5), (5e4, 1e5), (3e4, 5e4), (0, 3e4)]:
    q = c[(c.population >= lo) & (c.population < hi)]; print(f"人口 {int(lo)} 人以上の市 {len(q)}、電車の駅が無い {(q.n_el == 0).sum()} ({(q.n_el == 0).mean() * 100:.1f} %)")
t = gpd.read_parquet(C / "stations.parquet").set_crs(4326, allow_override=True); t["geometry"] = t.geometry.interpolate(.5, normalized=True)
E = t[t.el]; ex, ey = E.geometry.x.values, E.geometry.y.values; out = []
for k in r[r.n_el == 0].sort_values("population", ascending=False).head(20).itertuples():
    best = None
    for a in t[t.within(k.geometry)].itertuples():
        d = G.inv(np.full(len(ex), a.geometry.x), np.full(len(ex), a.geometry.y), ex, ey)[2]; i = d.argmin()
        if best is None or d[i] < best[0]: best = (d[i], a.name, E["name"].iloc[i], E.op.iloc[i] + " " + E.line.iloc[i])
    out.append(dict(pref=k.pref, name=k.name, pop2025=k.pop2025, pop2020=k.pop2020, stations=k.n_st, lines=k.lines, from_station=best[1], nearest=best[2], nearest_line=best[3], km=round(best[0] / 1000, 1)))
o = pd.DataFrame(out); o.to_csv(R / "top20.csv", index=False); print(o.drop(columns="lines").to_string())
