"""団地から最寄りの鉄道駅までの直線の距離 (km)。02_join.py のあと、03_analyse.py の前に流す。

町丁字の代表点は令和 2 年国勢調査の小地域の境界 (X_CODE、Y_CODE)。駅は OpenStreetMap (ODbL) から作った
farthest-from-station の 1 km メッシュごとの最寄り駅の距離を使う。メッシュの中心までの粗い値。
引数: 小地域の境界の parquet (r2kaNN.parquet) があるフォルダ
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "tmp/.cache/newtown-same-age"
m = pd.read_parquet(ROOT / "tmp/.cache/farthest-from-station/mesh_station_dist.parquet").set_index("key_code").dist_km
m.index = m.index.astype(str)
m = m.groupby(level=0).min()          # 県境のメッシュは 2 県に 1 行ずつある
b = pd.concat(pd.read_parquet(Path(sys.argv[1]) / f"r2ka{p:02d}.parquet", columns=["KEY_CODE", "X_CODE", "Y_CODE", "JINKO"]) for p in range(1, 48))
b = b.sort_values("JINKO", ascending=False).drop_duplicates("KEY_CODE").set_index("KEY_CODE")


def mesh(lon, lat):
    p, u = divmod(lat * 1.5, 1); q, v = int(lon) - 100, lon - int(lon)
    a, c = int(u * 8), int(v * 8)
    return f"{int(p)}{q}{a}{c}{int((u * 8 - a) * 10)}{int((v * 8 - c) * 10)}"


d = pd.read_parquet(C / "danchi.parquet").dropna(subset=["keys"])
out = []
for r in d.itertuples():
    ks = [k for k in r.keys.split(",")]
    x = b.reindex(ks).dropna()
    if len(x) == 0:
        x = b[b.index.str.startswith(tuple(k for k in ks if len(k) == 9))] if any(len(k) == 9 for k in ks) else x
    if len(x) == 0:
        continue
    w = np.maximum(x.JINKO.astype(float).values.reshape(-1), 1)
    km = np.array([m.get(mesh(float(lo), float(la)), np.nan) for lo, la in zip(x.X_CODE, x.Y_CODE)])
    ok = ~np.isnan(km)
    if ok.any():
        out.append((r.no, np.average(km[ok], weights=w[ok]), np.average(x.X_CODE.astype(float), weights=w), np.average(x.Y_CODE.astype(float), weights=w)))
pd.DataFrame(out, columns=["no", "km", "lon", "lat"]).to_parquet(C / "station.parquet")
print(len(out), "団地")
