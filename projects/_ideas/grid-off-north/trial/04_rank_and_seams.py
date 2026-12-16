"""碁盤の目の街の傾きの順位、分布、継ぎ目 (向きの違う碁盤の目が接する所) を出す。

入力: REPO/tmp/.cache/grid-off-north/cells_S{S}.parquet、towns_S{S}.csv (02_grid_towns.py の出力)
方法:
  - 分布: 碁盤の目の四方の数と、街の数で、傾き 5 度刻みの割合を出す。
  - 順位: 四方 MIN_CELLS 個以上の街 (1 km 四方なら面積がおよそ MIN_CELLS km2 以上) を傾きの大きい順に。
  - 継ぎ目: 碁盤の目の四方どうしが 8 近傍で接し、頂の向きの差 (90 度で折り返し、0〜45) が 15 度以上の組。
    差の大きい順に、最も近い place の名前を付けて出す。
使い方 (リポジトリの根から):
  systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pandas --with pyarrow --with scipy \
    python -I projects/_ideas/grid-off-north/trial/04_rank_and_seams.py 1000 5
出力: 標準出力 (trial/out/04_rank_S{S}.txt に写す)、REPO/tmp/.cache/grid-off-north/seams_S{S}.csv
"""
import pathlib
import sys
import numpy as np
import pandas as pd

REPO = pathlib.Path(__file__).resolve().parents[4]
C = REPO / "tmp/.cache/grid-off-north"
S = float(sys.argv[1]) if len(sys.argv) > 1 else 1000.0
MIN_CELLS = int(sys.argv[2]) if len(sys.argv) > 2 else 5
M_PER_DEG = 111_320.0
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); pd.set_option("display.max_rows", 200)

cells = pd.read_parquet(C / f"cells_S{S:.0f}.parquet")
towns = pd.read_csv(C / f"towns_S{S:.0f}.csv")
g = cells[cells.grid].reset_index(drop=True)
hok = lambda lat, lon: (lat > 41.35) & (lon > 139.3)

print(f"== 四方 {S:.0f} m: 道の量が足りる四方 {len(cells)}、碁盤の目の四方 {len(g)} ({len(g)/len(cells):.1%})")
bins = [0, 5, 10, 15, 20, 25, 30, 35, 40, 45.01]
for name, sub in [("全国", g), ("北海道", g[hok(g.latc, g.lonc)]), ("北海道の外", g[~hok(g.latc, g.lonc)])]:
    c = pd.cut(sub.tilt, bins, right=False).value_counts(sort=False)
    print(f"[碁盤の目の四方、{name} {len(sub)}] " + "、".join(f"{int(i.left)}〜{int(round(i.right))}: {v} ({v/len(sub):.0%})" for i, v in c.items()))
    print(f"   5 度未満 {(sub.tilt<5).mean():.1%}、10 度以上 {(sub.tilt>=10).mean():.1%}、30 度以上 {(sub.tilt>=30).mean():.1%}")
for mc in (1, 2, MIN_CELLS):
    t = towns[towns.cells >= mc]
    print(f"[碁盤の目の街、四方 {mc} 個以上: {len(t)}] 5 度未満 {(t.tilt<5).sum()} ({(t.tilt<5).mean():.1%})、"
          f"5〜10 度 {((t.tilt>=5)&(t.tilt<10)).sum()}、10 度以上 {(t.tilt>=10).sum()} ({(t.tilt>=10).mean():.1%})、"
          f"30 度以上 {(t.tilt>=30).sum()}、40 度以上 {(t.tilt>=40).sum()}、北海道 {hok(t.lat, t.lon).sum()}")

cols = ["cells", "road_km", "lat", "lon", "dom", "tilt", "sense", "frac", "cell_dom_min", "cell_dom_max", "place", "local"]
big = towns[towns.cells >= MIN_CELLS]
print(f"\n== 傾きの順位 (四方 {MIN_CELLS} 個以上の街、{len(big)} 街)")
print(big.sort_values("tilt", ascending=False)[cols].head(40).to_string(index=False))
print(f"\n== 大きさの順位 (四方の数)")
print(towns.sort_values("cells", ascending=False)[cols].head(30).to_string(index=False))

# seams
pos = {(r.gy, r.gx): i for i, r in enumerate(g.itertuples())}
rows = []
for i, r in enumerate(g.itertuples()):
    for dy in (0, 1):
        if dy == 0:
            cands = [(r.gy, r.gx + 1)]
        else:
            lat2 = (r.gy + 1 + 0.5) * S / M_PER_DEG
            gx2 = int(np.floor(r.lonc * M_PER_DEG * np.cos(np.radians(lat2)) / S))
            cands = [(r.gy + 1, gx2 + k) for k in (-1, 0, 1)]
        for c in cands:
            j = pos.get(c)
            if j is None:
                continue
            dd = abs((r.dom - g.dom[j] + 45) % 90 - 45)
            if dd >= 15:
                rows.append(dict(lat=round((r.latc + g.latc[j]) / 2, 4), lon=round((r.lonc + g.lonc[j]) / 2, 4),
                                 dom_a=round(r.dom, 1), dom_b=round(g.dom[j], 1), diff=round(dd, 1),
                                 frac_min=round(min(r.frac, g.frac[j]), 2)))
seams = pd.DataFrame(rows)
# name seams by nearest town centroid name
from scipy.spatial import cKDTree
k = np.cos(np.radians(36))
tr = cKDTree(np.c_[towns.lon * k, towns.lat])
_, j = tr.query(np.c_[seams.lon * k, seams.lat])
seams["place"] = towns.place.to_numpy()[j]; seams["local"] = towns.local.to_numpy()[j]
seams = seams.sort_values(["diff", "frac_min"], ascending=False)
seams.to_csv(C / f"seams_S{S:.0f}.csv", index=False)
print(f"\n== 継ぎ目 (向きの差 15 度以上の隣どうしの碁盤の目): {len(seams)} 組、30 度以上 {(seams['diff']>=30).sum()} 組")
print(seams.head(30).to_string(index=False))
print("\n== 継ぎ目の多い市町村")
print(seams.place.value_counts().head(15).to_string())
