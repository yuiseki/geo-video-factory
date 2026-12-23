"""町丁の人口を約 50 m の升にならして、1 km 四方を好きな位置に置いたときの順位を、2020 年と 2025 年で出す。

再現の手順: 01 を流したあと、CACHE、BND (2020 年の町丁境界の parquet のフォルダ)、
AGE25 (令和7年国勢調査 小地域集計 第3表の CSV のフォルダ、01.csv から 47.csv) を入れて python3 04_towns_2020_2025.py
方法: 町丁の人口を、その町丁の中の升へ均等に配る。窓は 20 x 20 升 (緯度 30 秒、経度 45 秒の升と同じ大きさ)。
2 つめの値 (mesh+) は、2020 年の 250 m メッシュの人口に、町丁ごとの 2025 年との差を足したもの。
弱い所: 2025 年の境界はまだ公開されていないので、2020 年の境界を使う。公園や川のある町丁では、均等に配る誤差が出る。
"""
import os, csv, importlib.util, sys, duckdb, numpy as np, pandas as pd, geopandas as gpd, shapely
from pathlib import Path
from rasterio.features import rasterize
from affine import Affine
s = importlib.util.spec_from_file_location("a", Path(__file__).with_name("01_rank2020.py")); a = importlib.util.module_from_spec(s); s.loader.exec_module(a)
C = os.environ["CACHE"]
AREAS = {"関東": ([11, 12, 13, 14], 35.2, 36.0, 139.3, 140.2), "近畿": ([26, 27, 28], 34.45, 35.1, 135.1, 135.85),
         "名古屋": ([23], 35.0, 35.3, 136.8, 137.05), "福岡": ([40], 33.5, 33.95, 130.3, 130.95), "札幌": ([1], 42.95, 43.15, 141.25, 141.5)}
def read25(p):
    out = {}
    for row in csv.reader(open(f"{os.environ['AGE25']}/{p:02d}.csv", encoding="cp932")):
        if len(row) > 13 and row[1] == "総数" and row[3] != "-": out[row[2] + row[3]] = 0 if row[13] == "-" else (None if row[13] == "X" else int(row[13]))
    return out
def wins(X, n): S = np.pad(X.cumsum(0).cumsum(1), ((1, 0), (1, 0))); return S[n:, n:] - S[:-n, n:] - S[n:, :-n] + S[:-n, :-n]
z = np.load(C + "/grid2020.npz"); mr0, mc0 = int(z["r0"]), int(z["c0"]); MG = z["G"].astype(np.int32); del z
allr = []
for name, (ps, y0, y1, x0, x1) in AREAS.items():
    ds = []
    for p in ps:
        d = duckdb.sql(f"select KEY_CODE k, CITY_NAME city, S_NAME nm, try_cast(JINKO as int) j, geometry g from '{os.environ['BND']}/r2ka{p:02d}.parquet' where HCODE='8101'").df()
        d["g"] = shapely.from_wkb([bytes(x) for x in d.g]); t = read25(p); tot = d.groupby("k").j.max().sum()
        d["n25"] = d.k.map(t); lv = {k: v for k, v in t.items() if v and k not in set(d.k) and not any(q.startswith(k) for q in ())}
        miss = d[d.n25.isna() & (d.j > 0)]; print(name, p, "2020 計", tot, "/ 2025 に同じ符号が無いか秘匿の町丁", miss.k.nunique(), "人口", miss.groupby("k").j.max().sum(), flush=True)
        ds.append(d)
    d = pd.concat(ds); d = d[shapely.intersects(d.g.values, shapely.box(x0, y0, x1, y1))]
    d = d.groupby("k").agg(city=("city", "first"), nm=("nm", "first"), j=("j", "max"), n25=("n25", "max"), g=("g", lambda s: shapely.union_all(s.values))).reset_index()
    d["n25"] = d.n25.fillna(d.j)
    R0, R1, C0, C1 = int(y0 * 480), int(y1 * 480), int((x0 - 100) * 320), int((x1 - 100) * 320)
    H, Wd = (R1 - R0) * 5, (C1 - C0) * 5; T = Affine(1 / 1600, 0, 100 + C0 / 320, 0, -1 / 2400, R1 / 480)
    L = np.flipud(rasterize(((g, i + 1) for i, g in enumerate(d.g)), (H, Wd), transform=T, dtype="int32")).astype(np.int64)
    n = np.bincount(L.ravel(), minlength=len(d) + 1).astype(float); lost = d[(n[1:] == 0) & (d.j > 0)]; print("升に乗らない町丁の人口", lost.j.sum())
    A = np.array([a.cell_area(R0 + i / 5) for i in range(H - 19)])
    M = MG[R0 - mr0:R1 - mr0, C0 - mc0:C1 - mc0]
    out = {}
    for y in ("j", "n25"):
        v = np.r_[0, d[y].values]; X = (v / np.maximum(n, 1))[L]; out[y] = X
    dl = (out["n25"] - out["j"]).reshape(R1 - R0, 5, C1 - C0, 5).sum((1, 3))
    A4 = np.array([a.cell_area(R0 + i) for i in range(R1 - R0 - 3)])
    for tag, D, ar, f in (("町丁2020", wins(out["j"], 20), A, 5), ("町丁2025", wins(out["n25"], 20), A, 5), ("mesh2020", wins(M.astype(float), 4), A4, 1), ("mesh+2025", wins(M + dl, 4), A4, 1)):
        Q = D / ar[:, None]; used = []
        idx = np.argwhere(Q > (26000 if name in ("関東", "近畿") else 15000)); idx = idx[np.argsort(-Q[idx[:, 0], idx[:, 1]])]; k = 4 * f
        for i, j in idx:
            if all(abs(i - u) >= k or abs(j - v) >= k for u, v in used):
                used.append((i, j)); lat, lon = R0 / 480 + i / 480 / f, 100 + C0 / 320 + j / 320 / f; b = shapely.box(lon, lat, lon + 1 / 80, lat + 1 / 120)
                q = d[shapely.intersects(d.g.values, b)]; w = shapely.area(shapely.intersection(q.g.values, b)) / shapely.area(q.g.values) * (q.n25 if "2025" in tag else q.j)
                o = q.assign(w=w, b=q.nm.fillna("").str.replace(r"[一二三四五六七八九十]+丁目.*", "", regex=True)).groupby(["city", "b"]).w.sum().sort_values(ascending=False)
                allr.append((tag, name, round(D[i, j]), round(Q[i, j]), round(lat + 1 / 240, 5), round(lon + 1 / 160, 5), o.index[0][0], "、".join(x[1] for x in o.index[:3])))
                if len(used) == 14: break
r = pd.DataFrame(allr, columns="kind area pop dens lat lon city towns".split()).sort_values(["kind", "dens"], ascending=[True, False]); r.to_csv(C + "/towns_rank.csv", index=False)
print(r.groupby("kind").head(14).to_string())
