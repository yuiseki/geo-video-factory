"""宿場から 1 km 以内の 2020 年の人口を数え、1843 年 (天保 14 年) の宿内の人口と順位を比べる。

再現の手順 (リポジトリの根で、01_stations.py のあとに実行する)
  1. MESH に国勢調査 2020 の 4 分の 1 地域メッシュ (JGD2011、人口及び世帯、T001142.parquet) の場所を入れる
     https://www.e-stat.go.jp/gis (CC BY 4.0 と互換。「令和2年国勢調査」(総務省統計局) を加工して作成)
  2. research/tempo14.csv (1843 年の人口と家数) を用意する
  3. systemd-run (01 と同じ上限) env MESH=... python3 <このファイル>
円の中に入る人数は、メッシュを 5 x 5 に分け、小さい区画の中心が円に入る分だけ足す。
出力: research/population.csv、画面に順位
"""
import os
from pathlib import Path
import duckdb
import geopandas as gpd
import numpy as np
import pandas as pd

C = Path("tmp/.cache/tokaido-post-town-stations")
OUT = Path(__file__).resolve().parents[1] / "research"
TM = "+proj=tmerc +lat_0=35 +lon_0=137.5 +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m"
g = gpd.read_parquet(C / "posts.parquet")
con = duckdb.connect(); con.execute("set memory_limit='3GB'; set threads=2")
cols = [c[0] for c in con.execute(f"describe select * from '{os.environ['MESH']}'").fetchall()]
pop = [c for c in cols if c.endswith("001")][0]
print("人口の列", pop)
m = con.execute(f"""select KEY_CODE k, try_cast({pop} as double) p from '{os.environ['MESH']}'
 where prefecture in ('13','14','22','23','24','25','26') and length(KEY_CODE)=10""").df()
k = m.k
lat = k.str[0:2].astype(int) / 1.5 + k.str[4].astype(int) * 5 / 60 + k.str[6].astype(int) * 30 / 3600
lon = k.str[2:4].astype(int) + 100 + k.str[5].astype(int) * 7.5 / 60 + k.str[7].astype(int) * 45 / 3600
for i, (dy, dx) in enumerate([(15, 22.5), (7.5, 11.25)]):
    q = k.str[8 + i].astype(int) - 1
    lat += (q // 2) * dy / 3600; lon += (q % 2) * dx / 3600
f = (np.arange(5) + .5) / 5
la = (lat.values[:, None] + np.repeat(f, 5)[None] * 7.5 / 3600).ravel()
lo = (lon.values[:, None] + np.tile(f, 5)[None] * 11.25 / 3600).ravel()
pp = np.repeat(m.p.fillna(0).values / 25, 25)
from pyproj import Transformer
x, y = Transformer.from_crs(4326, TM, always_xy=True).transform(lo, la)
for r in (500, 1000, 1500, 2000):
    g[f"p2020_{r}"] = [int(round(pp[(np.abs(x - q.x) < r) & (np.abs(y - q.y) < r)][np.hypot(x - q.x, y - q.y)[(np.abs(x - q.x) < r) & (np.abs(y - q.y) < r)] <= r].sum())) for q in g.geometry]
s = g[~g.no.isin(["S", "E"])].copy()
t = pd.read_csv(OUT / "tempo14.csv")
s = s.merge(t, on="name", validate="1:1")
s["density2020"] = (s.p2020_1000 / 3.1416).round()
s["rank1843"] = s.pop1843.rank(ascending=False, method="min").astype(int)
s["rank2020"] = s.p2020_1000.rank(ascending=False, method="min").astype(int)
s["rank_change"] = s.rank1843 - s.rank2020
s["ratio"] = (s.p2020_1000 / s.pop1843).round(2)
s["ratio500"] = (s.p2020_500 / s.pop1843).round(2)
c = ["no", "name", "pop1843", "houses1843", "p2020_500", "p2020_1000", "p2020_2000", "rank1843", "rank2020", "rank_change", "ratio", "ratio500", "d_any"]
s[c].to_csv(OUT / "population.csv", index=False)
pd.set_option("display.width", 220, "display.max_rows", 100)
print(s[c].sort_values("ratio").to_string())
print("順位相関", s[["pop1843", "p2020_1000"]].corr("spearman").iloc[0, 1], "合計", s.pop1843.sum(), s.p2020_1000.sum())
for a in ("p2020_500", "p2020_1500", "p2020_2000"):
    print(a, "最小の比", s.assign(q=s[a] / s.pop1843).nsmallest(4, "q")[["name", "q"]].values.tolist(), "最大", s.assign(q=s[a] / s.pop1843).nlargest(4, "q")[["name", "q"]].values.tolist())
