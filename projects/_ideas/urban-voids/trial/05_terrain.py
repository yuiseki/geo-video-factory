"""Tell hills from flat land inside each hole (GSI dem_png z14).

Data: trial/out/voids_bld.geojson; 地理院 標高タイル dem_png z14 through
  packages/pipeline/plateau_pp/gsi_footprints.dem_sampler (cache REPO/tmp/.cache/gsi).
Method: sample the hole on a 50 m lattice; relief = p90 - p10 of elevation (m).
  relief < 15 m -> flat, else hill.
Output: trial/out/voids_terrain.csv
Usage:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with shapely --with numpy --with pillow python -I trial/05_terrain.py
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
import shapely

REPO = Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
sys.path.insert(0, str(REPO / 'packages/pipeline'))
from plateau_pp.gsi_footprints import dem_sampler  # noqa: E402

HERE = REPO / 'projects/_ideas/urban-voids/trial'
fc = json.load(open(HERE / 'out/voids_bld.geojson'))
out = []
for f in fc['features']:
    g = shapely.geometry.shape(f['geometry'])
    a, b, c, d = g.bounds
    k = math.cos(math.radians((b + d) / 2))
    sx, sy = 50 / (111320 * k), 50 / 110950
    xs, ys = np.meshgrid(np.arange(a, c, sx), np.arange(b, d, sy))
    pts = shapely.points(xs.ravel(), ys.ravel())
    inside = shapely.contains(g, pts)
    px, py = xs.ravel()[inside], ys.ravel()[inside]
    if len(px) == 0:
        continue
    fz = dem_sampler([a, b, c, d], REPO / 'tmp/.cache/gsi')
    z = np.array([fz(x, y) for x, y in zip(px, py)], float)
    z = z[np.isfinite(z)]
    p = f['properties']
    rel = float(np.percentile(z, 90) - np.percentile(z, 10)) if len(z) else float('nan')
    out.append(dict(id=p['id'], hole_km2=p['hole_km2'], relief_m=round(rel, 1),
                    zmin=round(float(z.min()), 1), zmax=round(float(z.max()), 1),
                    kind='flat' if rel < 15 else 'hill'))
    print(out[-1], flush=True)
with open(HERE / 'out/voids_terrain.csv', 'w', newline='') as fo:
    w = csv.DictWriter(fo, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)
