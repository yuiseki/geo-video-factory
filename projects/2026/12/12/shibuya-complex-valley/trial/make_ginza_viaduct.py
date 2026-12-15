"""The Ginza Line's viaduct at Shibuya, cut out of the point cloud as geo.lidar_viaduct does, with its outline and
top smoothed for chapter 1 (the 1 m cells left stair-stepped edges and the roofs' ribs):

    python projects/2026/12/12/shibuya-complex-valley/trial/make_ginza_viaduct.py

Out: trial/out/viaduct-ginza-smooth/manifest.json. The mask is closed and opened by 2 m, small pieces dropped, and the
top is the median over 15 x 15 m, then a 5 m Gaussian; the slab hangs 6 m, never below the ground.
"""
import json
import sys
from pathlib import Path

import numpy as np
from pyproj import Transformer
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "packages" / "pipeline"))
from geo.lidar_viaduct import (BUFFER_M, MAX_HEIGHT, MIN_HEIGHT, MIN_SHARE, glb_from_ecef,  # noqa: E402
                               heightfield_triangles, line_cells, slab_bottom, smooth_top, viaduct_mask)

PC = HERE / "out" / "pointcloud"
OUT = HERE / "out" / "viaduct-ginza-smooth"
COLOUR = "#f2b705"


def main():
    d = np.load(PC / "valley_1m.npz")
    x0, y1, res, epsg = float(d["x0"]), float(d["y1"]), float(d["res"]), int(d["epsg"])
    line = line_cells(json.loads((PC / "railways_osm.json").read_text()), "東京メトロ銀座線", epsg, x0, y1, res, d["ndsm"].shape)
    mask = viaduct_mask(d["ndsm"], line, int(round(BUFFER_M / res)), MIN_HEIGHT, MAX_HEIGHT, MIN_SHARE)
    mask = ndimage.binary_opening(ndimage.binary_closing(mask, iterations=2), iterations=2)
    labels, n = ndimage.label(mask)
    sizes = ndimage.sum_labels(np.ones_like(labels), labels, range(1, n + 1))
    mask = np.isin(labels, 1 + np.nonzero(sizes >= 200)[0])
    dsm = d["dsm"].copy()
    bad = ~np.isfinite(dsm)                       # the grid has holes; they take the nearest measured cell
    _, (rr, cc) = ndimage.distance_transform_edt(bad, return_indices=True)
    dsm = dsm[rr, cc]
    top = smooth_top(dsm, mask, 15)
    top = ndimage.gaussian_filter(top, 5)
    bottom = slab_bottom(top, d["dtm"], 6.0)
    tris = heightfield_triangles(top, bottom, mask, x0, y1, res)
    to_ecef = Transformer.from_crs(epsg, 4978, always_xy=True)
    p = tris.reshape(-1, 3)
    ex, ey, ez = to_ecef.transform(p[:, 0], p[:, 1], p[:, 2])
    ecef = np.column_stack([ex, ey, ez]).reshape(-1, 3, 3)
    rtc = ecef.reshape(-1, 3).mean(axis=0).round(3).tolist()
    (OUT / "models").mkdir(parents=True, exist_ok=True)
    (OUT / "models" / "viaduct.glb").write_bytes(glb_from_ecef(ecef, rtc, tuple(int(COLOUR[i:i + 2], 16) / 255 for i in (1, 3, 5))))
    r, c = np.nonzero(mask)
    lon, lat = Transformer.from_crs(epsg, 4326, always_xy=True).transform(x0 + (c.mean() + 0.5) * res, y1 - (r.mean() + 0.5) * res)
    manifest = {"format": "geo-video-factory.plateau-3d/1", "source": "point cloud nDSM, 東京メトロ銀座線, smoothed",
                "center": [round(lon, 6), round(lat, 6)],
                "tiles": [{"kind": "viaduct", "glb": "models/viaduct.glb", "rtc": rtc, "ids": ["東京メトロ銀座線"]}]}
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{int(mask.sum())} cells, top {np.median(top[mask]):.1f} m median, {np.max(top[mask]):.1f} max")


if __name__ == "__main__":
    main()
