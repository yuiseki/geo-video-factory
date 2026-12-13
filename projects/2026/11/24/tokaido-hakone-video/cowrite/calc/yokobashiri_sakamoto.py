"""yokobashiri_sakamoto.py <tokaido_scripts_dir> <dem.tif> <out.json>

Re-creates, on the modern GSI DEM, the comparison that the Odawara city reader (research-ashigara.md, [S5]) makes
in words: between Yokobashiri station (Gotemba side) and Sakamoto station (Sekimoto), is the route over Ashigara Pass
shorter and lower than a route through the middle of Hakone (the Usui road: Otome Pass, Sengokuhara, Miyagino,
towards Myojin-dake)?

This compares hypothetical routes on modern terrain. It is not a reconstruction of the ancient road.

For each Yokobashiri candidate (two sites, both approximate) three routes are solved by least walking time (Tobler,
16 neighbours, Lake Ashi not passable):
  free     no waypoint
  ashigara forced through Ashigara Pass
  hakone   forced through Sengokuhara and Miyagino (the caldera interior); the solver picks its own passes
and each is measured: km, hours, peak, total climb and descent, and the length of steps steeper than 10 % and 15 %.
"""
import json
import sys

import numpy as np
import rasterio
from pyproj import Transformer

YOKOBASHIRI = [("横走駅 A (御殿場市街、概略)", 138.936, 35.298), ("横走駅 B (竹之下、概略)", 138.997, 35.326)]
SAKAMOTO = ("坂本駅 (関本、概略)", 139.103, 35.322)
WAYPOINTS = {
    "free": [],
    "ashigara": [("足柄峠", 139.013, 35.320)],
    "hakone": [("仙石原", 139.030, 35.262), ("宮城野", 139.058, 35.249)],
}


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
        _, r, c = min((dr * dr + dc * dc, r + dr, c + dc) for dr in range(-3, 4) for dc in range(-3, 4)
                      if passable[r + dr, c + dc])
        return r, c

    out = []
    for yoko in YOKOBASHIRI:
        for name, wps in WAYPOINTS.items():
            pts = [yoko] + wps + [SAKAMOTO]
            path, hours = [], 0.0
            for a, b in zip(pts, pts[1:]):
                ra, rb = rc(a[1], a[2]), rc(b[1], b[2])
                secs, leg = tk.solve_walk_fast(dem, passable, dx, dy, ra, direction="from", neighbours=16, target_rc=rb)
                hours += float(secs[rb]) / 3600
                path += leg if not path else leg[1:]
            rows = np.array([p[0] for p in path]); cols = np.array([p[1] for p in path])
            xs, ys = T * (cols + 0.5, rows + 0.5)
            xs, ys = np.asarray(xs), np.asarray(ys)
            z = dem[rows, cols]
            d = np.hypot(np.diff(xs), np.diff(ys))
            dz = np.diff(z)
            grade = np.abs(dz) / d
            lons, lats = to_wgs.transform(xs, ys)
            row = {"yokobashiri": yoko[0], "route": name, "via": [w[0] for w in wps],
                   "km": round(float(d.sum()) / 1000, 2), "hours": round(hours, 2),
                   "peak_m": round(float(z.max()), 1), "climb_m": round(float(dz[dz > 0].sum())),
                   "descent_m": round(float(-dz[dz < 0].sum())),
                   "steeper_than_10pct_km": round(float(d[grade > 0.10].sum()) / 1000, 2),
                   "steeper_than_15pct_km": round(float(d[grade > 0.15].sum()) / 1000, 2),
                   "line": [[round(float(x), 5), round(float(y), 5)] for x, y in list(zip(lons, lats))[::3]]}
            out.append(row)
            print({k: v for k, v in row.items() if k != "line"}, flush=True)
    with open(argv[2], "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)


if __name__ == "__main__":
    main(sys.argv[1:])
