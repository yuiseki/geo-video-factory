"""ancient_routes.py <tokaido_scripts_dir> <dem.tif> <out.json>

Least walking time over the DEM (Tobler, 16 neighbours) between two pairs of end points, with and without a cap
on the slope of each step. Answers two questions of the co-write (cowrite/owner.md, 2026-12-11):

1. Edo end points (Odawara-juku to Mishima-juku): if the traveller cannot climb steep steps (a pack horse, a cart),
   at which cap does the least path leave Hakone for the north (Ashigara) corridor?
2. Ancient end points (Nagakura station to Sakamoto station of the ancient Tokaido): which corridor is least?

<tokaido_scripts_dir> holds tokaido.py of the earlier least-cost study (solve_walk_fast). The DEM is the masked
GSI elevation in EPSG:6691 (Lake Ashi is not passable). The ancient station sites are approximate (their places are
debated); a few hundred metres do not change which corridor wins.
"""
import json
import math
import sys
import time

import numpy as np
import rasterio
from pyproj import Transformer

ENDS = {
    "edo": (("小田原宿", 139.160525, 35.248573), ("三島宿", 138.91447, 35.11931)),
    "ancient": (("坂本駅 (関本、概略)", 139.105, 35.324), ("長倉駅 (長泉、概略)", 138.900, 35.140)),
}
ASHIGARA_PASS = (139.012145, 35.319765)
CAPS = [None, 0.30, 0.20, 0.15, 0.12, 0.10, 0.08, 0.06]


def corridor_of(lons, lats):
    """North if the path comes within 3 km of Ashigara Pass or north of 35.28; south if it reaches the Atami coast."""
    d_pass = np.hypot((lons - ASHIGARA_PASS[0]) * 91_000, (lats - ASHIGARA_PASS[1]) * 111_000).min()
    if d_pass < 3000 or lats.max() > 35.28:
        return "北 (足柄・御殿場)"
    if ((lons > 139.03) & (lats < 35.15)).any():
        return "南 (熱海)"
    return "中 (箱根)"


def main(argv):
    if len(argv) != 3:
        raise SystemExit(__doc__)
    sys.path.insert(0, argv[0])
    import tokaido as tk

    with rasterio.open(argv[1]) as ds:
        dem = ds.read(1).astype(float)
        if ds.nodata is not None:
            dem[dem == ds.nodata] = np.nan
        T = ds.transform
        to_proj = Transformer.from_crs(4326, ds.crs.to_epsg(), always_xy=True)
        to_wgs = Transformer.from_crs(ds.crs.to_epsg(), 4326, always_xy=True)
    passable = np.isfinite(dem)
    dx, dy = abs(T.a), abs(T.e)

    def rc(lon, lat):
        x, y = to_proj.transform(lon, lat)
        c, r = ~T * (x, y)
        r, c = int(r), int(c)
        best = None
        for dr in range(-3, 4):
            for dc in range(-3, 4):
                if passable[r + dr, c + dc] and (best is None or dr * dr + dc * dc < best[0]):
                    best = (dr * dr + dc * dc, r + dr, c + dc)
        return best[1], best[2]

    results = []
    for key, (a, b) in ENDS.items():
        ra, rb = rc(a[1], a[2]), rc(b[1], b[2])
        for cap in CAPS:
            t0 = time.time()
            secs, path = tk.solve_walk_fast(dem, passable, dx, dy, ra, direction="from", neighbours=16,
                                            max_slope=cap, target_rc=rb)
            row = {"ends": key, "from": a[0], "to": b[0], "max_slope": cap}
            if path is None:
                row["reachable"] = False
                results.append(row)
                print(row, flush=True)
                continue
            rows = np.array([p[0] for p in path])
            cols = np.array([p[1] for p in path])
            xs, ys = T * (cols + 0.5, rows + 0.5)
            lons, lats = to_wgs.transform(np.asarray(xs), np.asarray(ys))
            z = dem[rows, cols]
            dz = np.diff(z)
            km = float(np.hypot(np.diff(xs), np.diff(ys)).sum() / 1000)
            row.update({
                "reachable": True,
                "corridor": corridor_of(np.asarray(lons), np.asarray(lats)),
                "hours": round(float(secs[rb]) / 3600, 3),
                "km": round(km, 2),
                "peak_m": round(float(np.nanmax(z)), 1),
                "climb_m": round(float(dz[dz > 0].sum()), 0),
                "descent_m": round(float(-dz[dz < 0].sum()), 0),
                "seconds_to_solve": round(time.time() - t0, 1),
                "line": [[round(float(x), 5), round(float(y), 5)] for x, y in list(zip(lons, lats))[::4]],
            })
            results.append(row)
            print({k: v for k, v in row.items() if k != "line"}, flush=True)
    with open(argv[2], "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False)


if __name__ == "__main__":
    main(sys.argv[1:])
