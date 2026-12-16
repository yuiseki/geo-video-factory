"""四方ごとに道の向きの山を作り、碁盤の目の四方を判定し、同じ向きの隣の四方を「1 つの碁盤の目の街」にまとめる。

入力: REPO/tmp/.cache/grid-off-north/segments.parquet (01_extract_segments.py の出力)

方法:
  1. 四方 (一辺 S m) は実距離でそろえる: 緯度方向は S m ごと、経度方向はその帯の中央の緯度で S m ごと。
  2. 四方ごとに、道の長さで重みを付けた向きの山 (1 度刻み、90 度で折り返し) を作る。
  3. 山の頂: 前後 3 度 (7 刻み、90 度でつながる) の長さの和がいちばん大きい向き。
     そろい率 = その和 / 四方の道の長さの合計。
     頂の向きは、頂の前後 3 度に入る区間の長さで重みを付けた平均で 0.1 度まで詰める。
  4. 碁盤の目の判定 (3 つとも満たす):
     - 道の量: 四方の道の長さが 10 km/km2 以上 (2 km 四方なら 40 km、1 km 四方なら 10 km)
     - そろい率 0.6 以上
     - 直交の釣り合い: 頂の向き a の道と a+90 の道 (180 度で折り返して前後 3 度) の短いほうが長いほうの 0.25 以上
       (平行な道しか無い谷の町や、1 本の長い道を外すため)
  5. 傾き = 頂の向きが南北と東西のどちらに近いかを見て、近いほうからのずれ (0〜45 度)。
     符号: 頂の向き a (0〜90) が 45 未満なら南北の道が時計回り (北東へ) に a 度、45 以上なら反時計回り (北西へ) に 90-a 度。
  6. 街にまとめる: 碁盤の目の四方どうしが 8 近傍で接し、頂の向きの差 (90 度で折り返し) が 4 度以下ならつなぐ。
     街の向きは、街の四方の山を足し合わせて求め直す。
  7. 街の名前: OSM の place (city, town, village) のうち最も近い点と、place (suburb, quarter, neighbourhood) の最も近い点。

使い方 (リポジトリの根から):
  systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pandas --with pyarrow --with scipy \
    python -I projects/_ideas/grid-off-north/trial/02_grid_towns.py 2000
出力: REPO/tmp/.cache/grid-off-north/cells_S{S}.parquet、towns_S{S}.csv
"""
import pathlib
import sys
import duckdb
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

REPO = pathlib.Path(__file__).resolve().parents[4]
C = REPO / "tmp/.cache/grid-off-north"
S = float(sys.argv[1]) if len(sys.argv) > 1 else 2000.0
DENS = 10_000.0  # m of road per km2
MINLEN = DENS * (S / 1000) ** 2
FRAC = 0.6
BAL = 0.25
JOIN_DEG = 4.0
M_PER_DEG = 111_320.0
PTS = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_point.parquet"

con = duckdb.connect()
df = con.execute(f"select lon, lat, a180, ang, len_m from '{C}/segments.parquet'").df()
lat = df.lat.to_numpy(); lon = df.lon.to_numpy()
gy = np.floor(lat * M_PER_DEG / S).astype(np.int64)
latc = (gy + 0.5) * S / M_PER_DEG
gx = np.floor(lon * M_PER_DEG * np.cos(np.radians(latc)) / S).astype(np.int64)
cell = gy * 1_000_000 + gx
ucell, inv = np.unique(cell, return_inverse=True)
n = len(ucell)
L = df.len_m.to_numpy().astype(np.float64)
b90 = np.floor(df.ang.to_numpy()).astype(np.int64) % 90
b180 = np.floor(df.a180.to_numpy()).astype(np.int64) % 180
tot = np.bincount(inv, weights=L, minlength=n)
keep = tot >= MINLEN
print(f"S={S:.0f} m: 道のある四方 {n}、道の量が足りる四方 {keep.sum()}")

# histograms only for dense cells
dense_idx = np.full(n, -1); dense_idx[keep] = np.arange(keep.sum())
m = keep[inv]
di = dense_idx[inv[m]]
nd = keep.sum()
H90 = np.bincount(di * 90 + b90[m], weights=L[m], minlength=nd * 90).reshape(nd, 90)
H180 = np.bincount(di * 180 + b180[m], weights=L[m], minlength=nd * 180).reshape(nd, 180)


def window(h, w=3):
    k = h.shape[1]
    out = np.zeros_like(h)
    for d in range(-w, w + 1):
        out += np.roll(h, -d, axis=1)
    return out


W90 = window(H90)
peak = W90.argmax(1)
frac = W90.max(1) / H90.sum(1)
W180 = window(H180)
pa = W180[np.arange(nd), peak]
pb = W180[np.arange(nd), (peak + 90) % 180]
bal = np.minimum(pa, pb) / np.maximum(np.maximum(pa, pb), 1e-9)

# refine peak to 0.1 deg with segments within +-3 deg of the peak bin centre
pk_seg = peak[di] + 0.5
d = (df.ang.to_numpy()[m] - pk_seg + 45) % 90 - 45
sel = np.abs(d) <= 3.5
num = np.bincount(di[sel], weights=(d * L[m])[sel], minlength=nd)
den = np.bincount(di[sel], weights=L[m][sel], minlength=nd)
dom = (peak + 0.5 + num / np.maximum(den, 1e-9)) % 90

cells = pd.DataFrame({
    "cell": ucell[keep], "gy": ucell[keep] // 1_000_000, "gx": ucell[keep] % 1_000_000,
    "road_km": tot[keep] / 1000, "frac": frac, "bal": bal, "dom": dom,
})
cells["latc"] = (cells.gy + 0.5) * S / M_PER_DEG
cells["lonc"] = (cells.gx + 0.5) * S / (M_PER_DEG * np.cos(np.radians(cells.latc)))
cells["tilt"] = np.minimum(cells.dom, 90 - cells.dom)
cells["grid"] = (cells.frac >= FRAC) & (cells.bal >= BAL)
cells.to_parquet(C / f"cells_S{S:.0f}.parquet")
g = cells[cells.grid].reset_index(drop=True)
print(f"碁盤の目の四方 {len(g)} (そろい率 {FRAC} 以上、直交の釣り合い {BAL} 以上)")
for lo, hi in [(0, 5), (5, 10), (10, 20), (20, 30), (30, 46)]:
    print(f"  傾き {lo}〜{hi} 度未満: {((g.tilt >= lo) & (g.tilt < hi)).sum()}")

# union-find over 8-neighbours. gx of neighbouring latitude bands is computed with a different cos,
# so for the band above/below, look up by nearest lonc instead of gx index.
parent = np.arange(len(g))


def find(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


pos = {(r.gy, r.gx): i for i, r in enumerate(g.itertuples())}
for i, r in enumerate(g.itertuples()):
    for dy in (-1, 0, 1):
        if dy == 0:
            cands = [(r.gy, r.gx - 1), (r.gy, r.gx + 1)]
        else:
            lat2 = (r.gy + dy + 0.5) * S / M_PER_DEG
            gx2 = int(np.floor(r.lonc * M_PER_DEG * np.cos(np.radians(lat2)) / S))
            cands = [(r.gy + dy, gx2 + k) for k in (-1, 0, 1)]
        for c in cands:
            j = pos.get(c)
            if j is None:
                continue
            dd = abs((r.dom - g.dom[j] + 45) % 90 - 45)
            if dd <= JOIN_DEG:
                a, b = find(i), find(j)
                if a != b:
                    parent[a] = b
g["town"] = [find(i) for i in range(len(g))]

# town orientation from summed histograms
gi = dense_idx[np.searchsorted(ucell, g.cell.to_numpy())]
rows = []
for t, sub in g.groupby("town"):
    idx = gi[sub.index.to_numpy()]
    h = H90[idx].sum(0)
    w = window(h[None, :])[0]
    p = int(w.argmax())
    bins = (np.arange(-3, 4) + p) % 90
    off = ((bins + 0.5) - (p + 0.5) + 45) % 90 - 45
    domt = (p + 0.5 + (h[bins] * off).sum() / h[bins].sum()) % 90
    wts = sub.road_km.to_numpy()
    rows.append({
        "town": t, "cells": len(sub), "road_km": round(sub.road_km.sum(), 1),
        "lat": round(float((sub.latc * wts).sum() / wts.sum()), 4),
        "lon": round(float((sub.lonc * wts).sum() / wts.sum()), 4),
        "dom": round(float(domt), 1), "tilt": round(float(min(domt, 90 - domt)), 1),
        "sense": "時計回り" if domt < 45 else "反時計回り",
        "frac": round(float(w.max() / h.sum()), 3),
        "cell_dom_min": round(float(sub.dom.min()), 1), "cell_dom_max": round(float(sub.dom.max()), 1),
    })
towns = pd.DataFrame(rows)

# names
con.execute("load spatial")
pts = con.execute(f"""
  select place, name,
         ST_X(way::GEOMETRY) / 6378137.0 * 180 / pi() as lon,
         degrees(2*atan(exp(ST_Y(way::GEOMETRY)/6378137.0)) - pi()/2) as lat
  from '{PTS}' where place in ('city','town','village','suburb','quarter','neighbourhood') and name is not null
""").df()


def nearest(kinds, col):
    p = pts[pts.place.isin(kinds)].reset_index(drop=True)
    k = np.cos(np.radians(36))
    tree = cKDTree(np.c_[p.lon * k, p.lat])
    dist, j = tree.query(np.c_[towns.lon * k, towns.lat])
    towns[col] = p.name.to_numpy()[j]
    towns[col + "_km"] = np.round(dist * M_PER_DEG / 1000, 1)


nearest(["city", "town", "village"], "place")
nearest(["suburb", "quarter", "neighbourhood"], "local")
towns = towns.sort_values(["tilt", "road_km"], ascending=[False, False])
towns.to_csv(C / f"towns_S{S:.0f}.csv", index=False)
big = towns[towns.cells >= 2]
print(f"碁盤の目の街 {len(towns)} (うち四方 2 つ以上 {len(big)})")
for lo, hi in [(0, 5), (5, 10), (10, 20), (20, 30), (30, 46)]:
    print(f"  傾き {lo}〜{hi} 度未満: 全 {((towns.tilt >= lo) & (towns.tilt < hi)).sum()}、四方 2 つ以上 {((big.tilt >= lo) & (big.tilt < hi)).sum()}")
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(big.head(30).to_string(index=False))
