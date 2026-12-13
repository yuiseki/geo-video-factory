"""energy_days.py <tokaido_scripts_dir> <dem.tif> <out.json>

Two refinements of ancient_routes.py, asked for in the co-write (cowrite/owner.md, 2026-12-11):

A. Fatigue: find the path of least walking energy instead of least time. Energy per metre on a slope i (rise over
   run) follows Minetti et al. (2002), J/(kg m):
       C(i) = 280.5 i^5 - 58.7 i^4 - 76.8 i^3 + 51.9 i^2 + 19.6 i + 2.5,  measured for -0.45 <= i <= 0.45.
   Steps steeper than 0.45 are not allowed (the formula is not measured there).
B. Nights: express the energy as "flat-ground kilometres" (energy / 2.5 J/(kg m)), allow a day's walk of
   DAY_FLAT_KM of that, and report how many days the trip takes and where each night falls, with the nearest
   known station (Edo post towns, ancient stations; ancient sites are approximate).

For both pairs of end points, the least-time path (Tobler) and the least-energy path are reported side by side,
each with its time, energy, flat-ground kilometres, days and night stops.
"""
import json
import math
import sys

import numpy as np
import rasterio
from pyproj import Transformer
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

ENDS = {
    "edo": (("小田原宿", 139.160525, 35.248573), ("三島宿", 138.91447, 35.11931)),
    "ancient": (("坂本駅 (関本、概略)", 139.105, 35.324), ("長倉駅 (長泉、概略)", 138.900, 35.140)),
}
STATIONS = [
    ("小田原宿", 139.160525, 35.248573), ("箱根宿", 139.025375, 35.189493), ("三島宿", 138.91447, 35.11931),
    ("沼津宿", 138.856815, 35.096122), ("坂本駅 (関本、概略)", 139.105, 35.324),
    ("横走駅 (御殿場、概略)", 138.935, 35.305), ("長倉駅 (長泉、概略)", 138.900, 35.140),
]
DAY_FLAT_KM = [40.0, 30.0]
FLAT_J = 2.5
MAX_GRADE = 0.45


def minetti(i):
    i = np.asarray(i, dtype=float)
    return 280.5 * i**5 - 58.7 * i**4 - 76.8 * i**3 + 51.9 * i**2 + 19.6 * i + 2.5


def tobler_s_per_m(i):
    return 1.0 / (6.0 * np.exp(-3.5 * np.abs(np.asarray(i, dtype=float) + 0.05)) / 3.6)


def graph(dem, passable, dx, dy, steps, weight):
    h, w = dem.shape
    us, vs, ws = [], [], []
    for dr, dc, between in steps:
        r0, r1, c0, c1 = max(0, -dr), min(h, h - dr), max(0, -dc), min(w, w - dc)
        valid = passable[r0:r1, c0:c1] & passable[r0 + dr:r1 + dr, c0 + dc:c1 + dc]
        for br, bc in between:
            valid &= passable[r0 + br:r1 + br, c0 + bc:c1 + bc]
        rr, cc = np.nonzero(valid)
        ra, ca = rr + r0, cc + c0
        rb, cb = ra + dr, ca + dc
        d = math.hypot(dr * dy, dc * dx)
        grade = (dem[rb, cb] - dem[ra, ca]) / d
        keep = np.abs(grade) <= MAX_GRADE
        us.append((ra * w + ca)[keep]); vs.append((rb * w + cb)[keep])
        ws.append(weight(grade[keep]) * d)
    return csr_matrix((np.concatenate(ws), (np.concatenate(us), np.concatenate(vs))), shape=(h * w, h * w))


def shortest(mat, w, src, dst):
    dist, pred = dijkstra(mat, directed=True, indices=src[0] * w + src[1], return_predecessors=True)
    cur, path = dst[0] * w + dst[1], []
    while cur >= 0:
        path.append((cur // w, cur % w))
        if cur == src[0] * w + src[1]:
            break
        cur = pred[cur]
    return path[::-1]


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
    dem = np.where(passable, dem, 0.0)
    dx, dy = abs(T.a), abs(T.e)
    h, w = dem.shape
    steps = tk._walk_steps(16)
    mats = {"time": graph(dem, passable, dx, dy, steps, tobler_s_per_m),
            "energy": graph(dem, passable, dx, dy, steps, minetti)}

    def rc(lon, lat):
        x, y = to_proj.transform(lon, lat)
        c, r = ~T * (x, y)
        r, c = int(r), int(c)
        cand = [(dr * dr + dc * dc, r + dr, c + dc) for dr in range(-3, 4) for dc in range(-3, 4)
                if passable[r + dr, c + dc]]
        _, r, c = min(cand)
        return r, c

    def nearest_station(lon, lat):
        d, name = min((math.hypot((lon - s[1]) * 91_000, (lat - s[2]) * 111_000), s[0]) for s in STATIONS)
        return name, round(d / 1000, 1)

    out = []
    for key, (a, b) in ENDS.items():
        src, dst = rc(a[1], a[2]), rc(b[1], b[2])
        for objective, mat in mats.items():
            path = shortest(mat, w, src, dst)
            rows = np.array([p[0] for p in path]); cols = np.array([p[1] for p in path])
            xs, ys = T * (cols + 0.5, rows + 0.5)
            xs, ys = np.asarray(xs), np.asarray(ys)
            d = np.hypot(np.diff(xs), np.diff(ys))
            grade = np.diff(dem[rows, cols]) / d
            sec = np.cumsum(tobler_s_per_m(grade) * d)
            joule = np.cumsum(minetti(grade) * d)
            flat_km = joule / FLAT_J / 1000
            lons, lats = to_wgs.transform(xs, ys)
            row = {"ends": key, "objective": objective, "from": a[0], "to": b[0],
                   "km": round(float(d.sum()) / 1000, 2), "hours": round(float(sec[-1]) / 3600, 2),
                   "energy_kj_per_kg": round(float(joule[-1]) / 1000, 1), "flat_km": round(float(flat_km[-1]), 1),
                   "peak_m": round(float(dem[rows, cols].max()), 1),
                   "passes_ashigara_km": round(float(np.hypot((np.asarray(lons) - 139.012145) * 91_000,
                                                              (np.asarray(lats) - 35.319765) * 111_000).min()) / 1000, 1),
                   "days": {}}
            for day in DAY_FLAT_KM:
                stops, k = [], 1
                while k * day < flat_km[-1]:
                    i = int(np.searchsorted(flat_km, k * day))
                    name, dist = nearest_station(float(lons[i + 1]), float(lats[i + 1]))
                    stops.append({"after_flat_km": k * day, "at": [round(float(lons[i + 1]), 5), round(float(lats[i + 1]), 5)],
                                  "elev_m": round(float(dem[rows[i + 1], cols[i + 1]]), 0),
                                  "nearest_station": name, "station_km": dist})
                    k += 1
                row["days"][str(day)] = {"days": len(stops) + 1, "nights": stops}
            row["line"] = [[round(float(x), 5), round(float(y), 5)] for x, y in list(zip(lons, lats))[::4]]
            out.append(row)
            print({k: v for k, v in row.items() if k != "line"}, flush=True)
    with open(argv[2], "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)


if __name__ == "__main__":
    main(sys.argv[1:])
