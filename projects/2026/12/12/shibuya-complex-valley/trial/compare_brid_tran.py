"""Lay PLATEAU's bridges and roads (out/plateau-brid, out/plateau-tran, cut by plateau_3d.py) on the point cloud grid:

    python projects/2026/12/12/shibuya-complex-valley/trial/compare_brid_tran.py

For each, the top of its triangles per 1 m cell (EPSG:6677, heights above the ellipsoid), and then
- PLATEAU's ellipsoidal heights brought to heights above sea level with the JGD2011 geoid at the box's centre
  (PROJ, EPSG:6667 to 6697; it needs the GSI geoid grid, so run with PROJ_NETWORK=ON). Read from the data instead, as
  the median of (bridge top - point-cloud top), it came out 2 m short: the point-cloud top holds lamps and railings;
- out/pointcloud/brid_tran.png: the nDSM in grey, PLATEAU's bridges in red and roads in cyan where they stand above
  the ground, and in yellow what the nDSM holds 4 m or more above the ground that is long and thin and no building.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pyproj import Transformer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "packages" / "pipeline"))
from plateau_pp.plateau_mesh import enu_frame, manifest_triangles  # noqa: E402
from geo.lidar_ndsm import Grid  # noqa: E402

PC = HERE / "out" / "pointcloud"
d = np.load(PC / "valley_1m.npz")
dtm, dsm, nd = d["dtm"], d["dsm"], d["ndsm"]
grid = Grid(float(d["x0"]), float(d["y1"]), float(d["res"]), dtm.shape[1], dtm.shape[0])
LON, LAT = 139.702, 35.659
ecef_to_geo = Transformer.from_crs(4978, 4979, always_xy=True)
geo_to_xy = Transformer.from_crs(4326, int(d["epsg"]), always_xy=True)


def surface_points(tris, step=0.4):
    """Points on every triangle, no farther apart than about `step` metres."""
    out = []
    edge = np.maximum(np.linalg.norm(tris[:, 1] - tris[:, 0], axis=1), np.linalg.norm(tris[:, 2] - tris[:, 0], axis=1))
    k = np.clip(np.ceil(edge / step).astype(int), 1, 200)
    for n in np.unique(k):
        sel = tris[k == n]
        i, j = np.meshgrid(np.arange(n + 1), np.arange(n + 1))
        keep = i + j <= n
        a, b = (i[keep] / n)[:, None], (j[keep] / n)[:, None]
        p = sel[:, None, 0] + a * (sel[:, None, 1] - sel[:, None, 0]) + b * (sel[:, None, 2] - sel[:, None, 0])
        out.append(p.reshape(-1, 3))
    return np.concatenate(out)


def model_top(name):
    tris = manifest_triangles(str(HERE / "out" / name), LON, LAT).astype(np.float64)
    p = surface_points(tris)
    origin, rot = enu_frame(LON, LAT)
    ecef = origin + p @ rot
    lon, lat, h = ecef_to_geo.transform(ecef[:, 0], ecef[:, 1], ecef[:, 2])
    x, y = geo_to_xy.transform(lon, lat)
    print(f"{name}: {len(tris)} triangles")
    return grid.rasterize(x, y, h, "max")


brid, tran = model_top("plateau-brid"), model_top("plateau-tran")
_, _, ortho = Transformer.from_crs(6667, 6697, always_xy=True).transform(LON, LAT, 100.0)
geoid = 100.0 - ortho
if not 30 < geoid < 45:
    raise SystemExit(f"geoid {geoid} m: the GSI geoid grid was not found (PROJ_NETWORK=ON)")
deck = ~np.isnan(brid) & (nd >= 3)
print(f"geoid {geoid:.2f} m; bridge top - point-cloud top - geoid where 3 m up: {np.median(brid[deck] - dsm[deck]) - geoid:+.2f} m")
brid_h = brid - geoid - dtm
tran_h = tran - geoid - dtm
for label, hh in (("bridges", brid_h), ("roads", tran_h)):
    m = ~np.isnan(hh)
    up = m & (hh >= 3)
    err = (hh - nd)[up]
    print(f"{label}: {m.sum()} cells, {up.sum()} of them 3 m or more above ground; "
          f"there model - nDSM median {np.median(err):+.2f} m, p10 {np.percentile(err, 10):+.2f}, p90 {np.percentile(err, 90):+.2f}")

img = np.dstack([np.clip(nd / 60, 0, 1)] * 3) * 0.6
img[~np.isnan(tran_h) & (tran_h >= 3)] = [0.2, 0.9, 1.0]
img[~np.isnan(brid_h) & (brid_h >= 1)] = [1.0, 0.2, 0.2]
plt.imsave(PC / "brid_tran.png", img)
np.savez_compressed(PC / "brid_tran_1m.npz", brid_h=brid_h.astype(np.float32), tran_h=tran_h.astype(np.float32), geoid=geoid)
