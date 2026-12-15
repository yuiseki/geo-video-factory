"""Look at the 1 m point-cloud grids of the valley (out/pointcloud/valley_1m.npz, made by geo.lidar_ndsm):

    python projects/2026/12/12/shibuya-complex-valley/trial/inspect_ndsm.py

1. ndsm_rail.png: height above ground, with OSM railways (out/pointcloud/railways_osm.json) on it, viaducts in red.
2. dem_diff.png and the printed numbers: the point cloud's ground minus GSI's 5 m DEM. If GSI's DEM held buildings,
   it would stand above the point cloud's ground where the nDSM has buildings.
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pyproj import Transformer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[5] / "packages" / "pipeline"))
from plateau_pp.gsi_dem_grid import dem_grid_sampler  # noqa: E402
from shared_cache import cache_root  # noqa: E402

PC = HERE / "out" / "pointcloud"
d = np.load(PC / "valley_1m.npz")
dtm, dsm, nd = d["dtm"], d["dsm"], d["ndsm"]
x0, y1, res, epsg = float(d["x0"]), float(d["y1"]), float(d["res"]), int(d["epsg"])
h, w = dtm.shape
to_ll = Transformer.from_crs(epsg, 4326, always_xy=True)
to_xy = Transformer.from_crs(4326, epsg, always_xy=True)
extent = [x0, x0 + w * res, y1 - h * res, y1]

# 1. nDSM with railways
fig, ax = plt.subplots(figsize=(18, 18 * h / w), dpi=110)
ax.imshow(np.clip(nd, 0, 60), cmap="magma", extent=extent, interpolation="nearest")
for way in json.loads((PC / "railways_osm.json").read_text())["elements"]:
    t = way["tags"]
    if t.get("tunnel"):
        continue
    xs, ys = to_xy.transform([p["lon"] for p in way["geometry"]], [p["lat"] for p in way["geometry"]])
    bridge = bool(t.get("bridge"))
    ax.plot(xs, ys, color="#ff3030" if bridge else "#40e0ff", lw=1.4 if bridge else 0.8, alpha=0.9)
ax.set_xlim(extent[:2]); ax.set_ylim(extent[2:]); ax.set_axis_off()
fig.savefig(PC / "ndsm_rail.png", bbox_inches="tight", pad_inches=0)
plt.close(fig)

# 2. point-cloud ground minus GSI 5 m DEM, at every 4th cell
step = 4
rr, cc = np.mgrid[0:h:step, 0:w:step]
lon, lat = to_ll.transform(x0 + (cc + 0.5) * res, y1 - (rr + 0.5) * res)
lo, la = to_ll.transform([extent[0], extent[1]], [extent[2], extent[3]])
gsi = dem_grid_sampler([min(lo), min(la), max(lo), max(la)], cache_root() / "gsi")(lon, lat)
diff = dtm[rr, cc] - gsi
built = nd[rr, cc] > 5
ok = ~np.isnan(diff)
print(f"cells {ok.sum()}; ground - GSI: median {np.median(diff[ok]):+.2f} m, p5 {np.percentile(diff[ok], 5):+.2f}, "
      f"p95 {np.percentile(diff[ok], 95):+.2f}")
print(f"  where nDSM > 5 m (buildings, trees, viaducts): median {np.median(diff[ok & built]):+.2f} m; "
      f"elsewhere {np.median(diff[ok & ~built]):+.2f} m")
print(f"  DSM - GSI where nDSM > 5 m: median {np.nanmedian(dsm[rr, cc][ok & built] - gsi[ok & built]):+.1f} m")
fig, ax = plt.subplots(figsize=(18, 18 * h / w), dpi=110)
im = ax.imshow(diff, cmap="RdBu_r", vmin=-3, vmax=3, extent=extent, interpolation="nearest")
fig.colorbar(im, ax=ax, shrink=0.6, label="point-cloud ground - GSI 5 m DEM (m)")
ax.set_axis_off()
fig.savefig(PC / "dem_diff.png", bbox_inches="tight")
