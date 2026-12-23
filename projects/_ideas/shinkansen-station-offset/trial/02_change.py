"""新幹線の駅のまわり (半径 1km) が、どう変わったかを測る。

再現の手順
1. 01_measure.py を先に走らせる (駅の位置を research/distances.csv から読む)。
2. 国土数値情報の土地利用細分メッシュ L03-b の 1976 年度と 2021 年度を
   tmp/.cache/shinkansen-station-offset/l03b/76_<1次メッシュ>.zip、21_<1次メッシュ>.zip に置く。
3. 平成 7 年国勢調査の 500m メッシュ (e-Stat 統計 GIS、T000752) を同じ所の mesh1995/ に置く。
4. GEO_DATA を 01 と同じにして走らせる。答えは research/change.csv。
測地系: 1976 年度は日本測地系、2021 年度は JGD2011。1995 年の人口がどちらかは、2020 年との相関で確かめる。
"""
import io, os, struct, zipfile
from pathlib import Path
import numpy as np, pandas as pd
from pyproj import Transformer

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[3] / "tmp/.cache/shinkansen-station-offset"
t = pd.read_csv(HERE.parent / "research/distances.csv")
to_tokyo = Transformer.from_pipeline("+proj=pipeline +step +proj=unitconvert +xy_in=deg +xy_out=rad +step +proj=cart +ellps=GRS80 +step +proj=helmert +x=146.414 +y=-507.337 +z=-680.507 +step +inv +proj=cart +ellps=bessel +step +proj=unitconvert +xy_in=rad +xy_out=deg")


def disc(x, y, r=1.0, step=.05):
    a = np.arange(-r, r + 1e-9, step)
    u, v = np.meshgrid(a, a)
    k = u**2 + v**2 <= r * r
    return x + u[k] / (111.32 * np.cos(np.radians(y))), y + v[k] / 110.95


grids = {}
def landuse(year, lon, lat):
    """点ごとの土地利用の番号。100m の升: 1 次、2 次、3 次メッシュと、その 10 等分"""
    p, l = lat * 1.5, lon - 100
    prim = np.floor(p).astype(int) * 100 + np.floor(l).astype(int)
    r = np.floor((p % 1) * 800).astype(int); c = np.floor((l % 1) * 800).astype(int)
    out = np.empty(len(lat), dtype=object)
    for m in np.unique(prim):
        if (year, m) not in grids:
            z = zipfile.ZipFile(CACHE / f"l03b/{year}_{m}.zip")
            b = z.read([n for n in z.namelist() if n.endswith(".dbf")][0])
            n, h, w = struct.unpack("<IHH", b[4:12])
            a = np.frombuffer(b, "S1", n * w, h).reshape(n, w)
            key = a[:, 1:11].astype("U1")
            q = np.array(["".join(k) for k in key]).astype("U10")
            g = np.full((800, 800), "", object)
            f = lambda i: np.array([int(k[i]) for k in q])
            row, col = f(4) * 100 + f(6) * 10 + f(8), f(5) * 100 + f(7) * 10 + f(9)
            g[row, col] = [bytes(k).decode().strip() for k in (a[:, 11:12] if year == "76" else a[:, 11:15]).copy().view(f"S{1 if year=='76' else 4}")[:, 0]]
            grids[year, m] = g
        s = prim == m
        out[s] = grids[year, m][r[s], c[s]]
    return out


def key500(lon, lat):
    p, l = lat * 1.5, lon - 100
    a, b = np.floor(p).astype(int), np.floor(l).astype(int)
    r, c = np.floor((p % 1) * 160).astype(int), np.floor((l % 1) * 160).astype(int)
    return (a * 10**7 + b * 10**5 + r // 20 * 10**4 + c // 20 * 1000 + r // 2 % 10 * 100 + c // 2 % 10 * 10 + r % 2 * 2 + c % 2 + 1)


old = pd.concat(pd.read_csv(io.BytesIO(zipfile.ZipFile(f).read(zipfile.ZipFile(f).namelist()[0])), encoding="cp932", skiprows=[1], dtype=str)
                for f in sorted((CACHE / "mesh1995").glob("*.zip")))
P95 = dict(zip(old.KEY_CODE.astype(int), pd.to_numeric(old.T000752001, errors="coerce").fillna(0)))
new = pd.read_parquet(Path(os.environ["GEO_DATA"]) / "estat-census-mesh-250m-2020/data/parquet/T001142.parquet", columns=["KEY_CODE", "T001142001"])
new["h"] = new.KEY_CODE.str[:9].astype(int)
P20 = pd.to_numeric(new.T001142001).groupby(new.h).sum().to_dict()
CELL = lambda y: (111.32 * np.cos(np.radians(y)) / 160) * (110.95 / 240)  # km2


def pop(table, lon, lat, y):
    return sum(table.get(k, 0) for k in key500(lon, lat)) / CELL(y) * (np.pi / len(lon))


# 1995 年の升の測地系を確かめる
import itertools
rng = np.random.default_rng(0)
for name, tok in (("1995 は JGD", 0), ("1995 は日本測地系", 1)):
    A, B = [], []
    for r in t.itertuples():
        for dx, dy in itertools.product((-3, -1.5, 0, 1.5, 3), repeat=2):
            x, y = disc(r.x + dx / 90, r.y + dy / 111, .5)
            A.append(pop(P20, x, y, r.y))
            u, v = to_tokyo.transform(x, y) if tok else (x, y)
            B.append(pop(P95, np.asarray(u), np.asarray(v), r.y))
    print(name, "2020 との相関", round(np.corrcoef(np.log1p(A), np.log1p(B))[0, 1], 4))
    if not tok: c0 = np.corrcoef(np.log1p(A), np.log1p(B))[0, 1]
    else: TOK = np.corrcoef(np.log1p(A), np.log1p(B))[0, 1] > c0

rows = []
for r in t.itertuples():
    x, y = disc(r.x, r.y)
    tx, ty = map(np.asarray, to_tokyo.transform(x, y))
    a, b = landuse("76", tx, ty), landuse("21", x, y)
    land = lambda q, w: ~np.isin(q, w)
    la, lb = land(a, ["B", "C", "D", "E", "F"]), land(b, ["1100", "1400", "1500"])
    sh = lambda q, k, l: round(100 * np.isin(q, k)[l].mean(), 1)
    p95 = pop(P95, *((tx, ty) if TOK else (x, y)), r.y); p20 = pop(P20, x, y, r.y)
    rows.append(dict(station=r.station, opened=r.opened, farm76=sh(a, list("1234"), la), built76=sh(a, ["7", "8"], la), forest76=sh(a, ["5"], la),
                     farm21=sh(b, ["0100", "0200"], lb), built21=sh(b, ["0700"], lb), forest21=sh(b, ["0500"], lb),
                     pop95=round(p95), pop20=round(p20), ratio=round(p20 / p95, 2)))
pd.DataFrame(rows).to_csv(HERE.parent / "research/change.csv", index=False)
