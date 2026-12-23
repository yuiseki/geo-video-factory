"""家並みの混み具合を按分で並べ直し、250 m の升を都会と比べ、1950、1960 年の「1 島で 1 村」だった島の混み具合を同じ物差しで並べる。

入力: 02 と 04 の出力、estat-census-mesh-250m-2020 の T001142、estat-boundary-2020 (23 区と大阪市の境界)、../research/past.csv
      past.csv の人口は国勢調査の PDF (e-Stat) を目で読んだ物。area は 1960 年の表にある物はその値、無い物はいまの OpenStreetMap の面積
方法: 家並みの中の人 = 島の人口 × 家並みに入る建物の面積の割合。升の比べは、升の中心が区に入る升のうち人が住む升だけを数える。
使い方 (リポジトリの根で): systemd-run の囲みは 02 と同じ、--with に shapely を足す
  python -I projects/_ideas/most-crowded-islands/trial/06_cells_and_past.py <cache_dir> <bridged_cache> <pub>
"""
import sys
from pathlib import Path
import duckdb, numpy as np, pandas as pd, shapely

CACHE, BR, PUB = map(Path, sys.argv[1:4]); pd.set_option("display.width", 200, "display.max_columns", 30)
HERE = Path(__file__).resolve().parent.parent
m = pd.read_parquet(CACHE / "main.parquet")
m["dB2"] = m["pop"] * m.cover / m.built_km2
q = m[m.cover >= .5].sort_values("dB2", ascending=False)
q["rB2"] = range(1, len(q) + 1)
print("家並みの混み具合 (按分)、対象", len(q)); print(q[["name", "muni", "pop", "cover", "built_km2", "dB2", "rA", "max250"]].head(20).round(2).to_string())
print("名指しの島"); print(m[m.name.isin(["坊勢島", "池間島", "答志島", "沖の島", "篠島", "日間賀島", "伊吹島", "神島", "直島", "池島", "生名島"])][["name", "muni", "area_km2", "pop", "pop25", "dA", "rA", "cover", "dB2", "max250", "rC"]].round(2).to_string())
x = q.dropna(subset=["fish"]); r = lambda s: s.rank().values
rng = np.random.default_rng(1)
for c in ("fish", "mfg", "flat_share", "area_km2", "port", "gap_km"):
    t = q.dropna(subset=[c]); k = np.corrcoef(r(t[c]), r(t.dB2))[0, 1]; p = np.mean([abs(np.corrcoef(rng.permutation(r(t[c])), r(t.dB2))[0, 1]) >= abs(k) for _ in range(10000)])
    print("按分の家並み と", c, len(t), round(k, 2), round(p, 4))
q[["poly", "dB2", "rB2"]].to_parquet(CACHE / "b2.parquet")
# 升
con = duckdb.connect(); con.execute("set memory_limit='2GB'")
T = PUB / "estat-census-mesh-250m-2020/data/parquet/T001142.parquet"
z = con.execute(f"select KEY_CODE::varchar k, try_cast(T001142001 as double) p from '{T}' where substr(KEY_CODE::varchar,1,4) in ('5339','5239','5135','5235')").df().dropna()
v = lambda i: z.k.str[i].astype(int).values
la = (v(0) * 10 + v(1)) / 1.5 + v(4) / 12 + v(6) / 120; lo = v(2) * 10 + v(3) + 100 + v(5) / 8 + v(7) / 80
for i, w in ((8, 2), (9, 4)):
    a = v(i) - 1; la = la + (a // 2) / 120 / w; lo = lo + (a % 2) / 80 / w
la += 1 / 960; lo += 1 / 640
for nm, p, c in (("東京 23 区", 13, "CITY_NAME like '%区'"), ("大阪市", 27, "CITY_NAME like '大阪市%'")):
    b = con.execute(f"select CITY_NAME c, list(geometry) g from read_parquet('{PUB}/estat-boundary-2020/data/parquet/r2ka{p}.parquet') where HCODE='8101' and {c} group by 1").df()
    A = []
    for u in b.itertuples():
        g = shapely.union_all([shapely.make_valid(shapely.from_wkb(bytes(e))) for e in u.g]); shapely.prepare(g)
        s = z.p.values[shapely.contains_xy(g, lo, la)]; s = s[s > 0]; A.append(s)
        if len(s) and np.median(s) < 900:
            print(nm, u.c, "升", len(s), "中央値", np.median(s))
    A = np.concatenate(A); print(nm, "人の住む升", len(A), "中央値", np.median(A), {i: round(float((A < i).mean()), 3) for i in (364, 375, 376, 442, 646)})
# 隣どうし 2x2 の升
al = pd.read_parquet(BR / "alloc.parquet"); al = al[al.poly.isin(m.poly)]
s = al.k.astype(str); g = lambda i: s.str[i].astype(int).values
Y = ((g(0) * 10 + g(1)) * 80 + g(4) * 10 + g(6)) * 4 + ((g(8) - 1) // 2) * 2 + (g(9) - 1) // 2; X = ((g(2) * 10 + g(3)) * 80 + g(5) * 10 + g(7)) * 4 + ((g(8) - 1) % 2) * 2 + (g(9) - 1) % 2
al = al.assign(X=X, Y=Y); D = {}
for po, u in al.groupby("poly"):
    e = dict(zip(zip(u.X, u.Y), u.p)); D[po] = max(sum(e.get((i + a, j + b), 0) for a in (0, 1) for b in (0, 1)) for i0, j0 in e for i in (i0 - 1, i0) for j in (j0 - 1, j0))
m["m2"] = m.poly.map(D); print("500 m 四方"); print(m.sort_values("m2", ascending=False)[["name", "area_km2", "m2", "max250"]].head(14).round(1).to_string())
# 昔
h = pd.read_csv(HERE / "research/past.csv"); h["d"] = h["pop"] / h.area_km2
now = m.drop_duplicates("name").set_index("name")["pop"]; h["pop2020"] = h.island.map({**now.to_dict(), "姫島": 1725}); h["keep"] = h.pop2020 / h["pop"]
print(h.sort_values(["year", "d"], ascending=[True, False]).round(3).to_string())
