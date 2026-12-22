"""Nagoya to Kyoto: the lines as built, the straight line, and the terrain under each.

データ: 01_extract_rail.py の sekigahara_lines.parquet (OSM 2026-08-31)、国土地理院 標高タイル DEM10B (z14)
方法:
  1. 東海道新幹線と東海道本線を、名古屋駅と京都駅の間で 1 本の線にする。
     名神高速は上下の線がつながらないので、大垣と米原の間 (東経 136.2〜136.6 度、北緯 35.3 度より北) の地上の頂点の最高点だけを出す。
  2. 50 m ごとに地表の標高を取る。トンネルと橋の点は地表の値のまま別に数える。
  3. 名古屋駅と京都駅をまっすぐ結ぶ線の地表の断面を取り、標高 150 m (関ケ原の峠の高さ) を超える区間を数える。
出力: 標準出力と REPO/tmp/.cache/route-terrain/sekigahara_profiles.json
使い方: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow --with shapely python -I 02_profile.py
"""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from terrain import REPO, Dem, dist, load_ways, one_track, resample  # noqa: E402

CACHE = REPO / "tmp/.cache/route-terrain"
SRC = CACHE / "sekigahara_lines.parquet"
NAGOYA, KYOTO = (136.8816, 35.1709), (135.7588, 34.9858)
LINES = {
    "東海道新幹線": ("name = '東海道新幹線'", NAGOYA, KYOTO),
    "東海道本線": ("name = '東海道本線'", NAGOYA, KYOTO),
}
dem = Dem(14)
out = {"straight_km": dist(NAGOYA, KYOTO) / 1000}
print(f"名古屋駅と京都駅の直線 {out['straight_km']:.1f} km")
for name, (where, a, b) in LINES.items():
    pts, length = resample(one_track(load_ways(SRC, where), a, b))
    z = np.array([dem.sample(p[1], p[2]) for p in pts])
    open_air = np.array([not (p[3]["tunnel"] or p[3]["bridge"]) for p in pts])
    tunnel = np.array([p[3]["tunnel"] for p in pts])
    top = int(np.nanargmax(np.where(open_air, z, np.nan)))
    out[name] = {"km": length / 1000, "tunnel_km": float(tunnel.sum() * 0.05),
                 "summit_m": float(z[top]), "summit_at_km": pts[top][0] / 1000, "summit_lonlat": pts[top][1:3],
                 "profile": [[round(p[0] / 1000, 2), round(float(v), 1), bool(t)] for p, v, t in zip(pts[::4], z[::4], tunnel[::4])]}
    print(f"{name}: {length / 1000:.1f} km、トンネル {tunnel.sum() * 0.05:.1f} km、地上の最高点 {z[top]:.0f} m "
          f"({pts[top][0] / 1000:.1f} km 地点、{pts[top][2]:.4f}N {pts[top][1]:.4f}E)")

best = (-1.0, None)
for coords, flags in load_ways(SRC, "name = '名神高速道路'"):
    for lon, lat in coords:
        if 136.2 < lon < 136.6 and lat > 35.3 and not (flags["tunnel"] or flags["bridge"]):
            best = max(best, (float(dem.sample(lon, lat)), (lon, lat)))
out["名神高速道路"] = {"summit_m": best[0], "summit_lonlat": best[1]}
print(f"名神高速道路: 大垣と米原の間の地上の最高点 {best[0]:.0f} m ({best[1][1]:.4f}N {best[1][0]:.4f}E)")

n = int(dist(NAGOYA, KYOTO) // 50)
line = [(NAGOYA[0] + (KYOTO[0] - NAGOYA[0]) * i / n, NAGOYA[1] + (KYOTO[1] - NAGOYA[1]) * i / n) for i in range(n + 1)]
z = np.array([dem.sample(*p) for p in line])
km = np.arange(n + 1) * dist(NAGOYA, KYOTO) / n / 1000
top = int(np.nanargmax(z))
print(f"直線の地表: 最高 {z[top]:.0f} m ({km[top]:.1f} km 地点、{line[top][1]:.4f}N {line[top][0]:.4f}E)")
out["straight"] = {"max_m": float(z[top]), "max_at_km": float(km[top]), "profile": [[round(float(k), 2), None if np.isnan(v) else round(float(v), 1)] for k, v in zip(km[::4], z[::4])]}
for level in (100, 150, 200, 300):
    above = np.nan_to_num(z, nan=0) > level
    idx = np.flatnonzero(above)
    runs, start = [], None
    for i, flag in enumerate(above):
        if flag and start is None:
            start = i
        if not flag and start is not None:
            runs.append((km[start], km[i])); start = None
    longest = max(runs, key=lambda r: r[1] - r[0])
    print(f"  標高 {level} m を超える区間: 合計 {above.sum() * 0.05:.1f} km、最初から最後まで {km[idx[0]]:.1f}〜{km[idx[-1]]:.1f} km "
          f"({km[idx[-1]] - km[idx[0]]:.1f} km)、いちばん長い 1 続き {longest[1] - longest[0]:.1f} km ({longest[0]:.1f}〜{longest[1]:.1f})")
    out["straight"][f"above_{level}"] = {"total_km": float(above.sum() * 0.05), "span_km": float(km[idx[-1]] - km[idx[0]]), "longest_km": float(longest[1] - longest[0])}
(CACHE / "sekigahara_profiles.json").write_text(json.dumps(out, ensure_ascii=False))
