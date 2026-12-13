"""Winter-solstice hours of sun on the ground of the 23 wards, per 町丁目.

    python tokyo23_sun_hours.py plan              tiles that touch a ward, written to work/tiles.json
    python tokyo23_sun_hours.py tile <j> <i>      one tile (row j, column i), written to work/tiles/<j>_<i>.npz
    python tokyo23_sun_hours.py run [workers]     every tile not yet written; prints `== done ==`
    python tokyo23_sun_hours.py rank [min_m2] [width_cells]
                                                  mean ground hours per 町丁目, work/rank.csv (or
                                                  work/rank_w<width>.csv): with width_cells, only ground at least
                                                  that many cells wide counts (a morphological opening), so the
                                                  gaps between neighbouring buildings drop out

Inputs (made beforehand): work/lod1_items.json and the raw tiles in the shared cache (fetch_lod1.py),
work/chome23.geojson (estat-boundary-2020, the 23 wards without water areas). Run under the host's resource limits.

The ground is everything in a 町丁目 that is not under a building: roads, yards, parks, rivers. A cell is a building
where the surface stands more than BUILDING_M above the DEM. Elevated roads, railways and trees are not modelled.
"""
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "packages/pipeline"))

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

from plateau_pp import plateau_3d as p3  # noqa: E402
from plateau_pp import plateau_mesh as pm  # noqa: E402
from plateau_pp.gsi_dem_grid import dem_grid_sampler  # noqa: E402
from geo import sun_hours as sh  # noqa: E402

WORK = HERE / "work"
DAY = "2026-12-22"           # winter solstice
START_H, END_H, STEP_MIN = 8, 16, 10   # 日影規制 hours, local time
CELL = 2.0
CORE_M = 4000.0
MARGIN_M = 1500.0
BUILDING_M = 2.0
EARTH_R = 6371000.0
NW = (139.56, 35.82)          # north-west corner of the tile grid
LAT_REF = 35.68
KX = 111320.0 * np.cos(np.radians(LAT_REF))   # metres per degree, for the tile grid only
KY = 110950.0


def core_bbox(j, i):
    w = NW[0] + i * CORE_M / KX
    n = NW[1] - j * CORE_M / KY
    return [w, n - CORE_M / KY, w + CORE_M / KX, n]


def load_zones():
    data = json.loads((WORK / "chome23.geojson").read_text())
    return data["features"]


def _rings(geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    return polys


def _bbox_of(feature):
    pts = np.concatenate([np.asarray(r[0]) for r in _rings(feature["geometry"])])
    return pts[:, 0].min(), pts[:, 1].min(), pts[:, 0].max(), pts[:, 1].max()


def plan():
    zones = [_bbox_of(f) for f in load_zones()]
    w = min(z[0] for z in zones)
    e = max(z[2] for z in zones)
    s = min(z[1] for z in zones)
    tiles = []
    for j in range(40):
        for i in range(40):
            b = core_bbox(j, i)
            if b[0] > e or b[3] < s:
                continue
            if any(z[0] < b[2] and z[2] > b[0] and z[1] < b[3] and z[3] > b[1] for z in zones):
                tiles.append([j, i])
    assert all(core_bbox(0, 0)[0] <= w for _ in [0]) and core_bbox(0, 0)[3] >= max(z[3] for z in zones)
    (WORK / "tiles.json").write_text(json.dumps(tiles) + "\n")
    print("tiles", len(tiles))


def _region_hits(region, bbox):
    w, s, e, n = np.radians(bbox)
    return region[0] <= e and region[2] >= w and region[1] <= n and region[3] >= s


def tile(j, i):
    t0 = time.time()
    core = core_bbox(j, i)
    lon0, lat0 = (core[0] + core[2]) / 2, (core[1] + core[3]) / 2
    kx = 111320.0 * np.cos(np.radians(lat0))
    half = CORE_M / 2 + MARGIN_M
    full = [lon0 - half / kx, lat0 - half / KY, lon0 + half / kx, lat0 + half / KY]
    n = int(round(2 * half / CELL))
    grid = sh.Grid(west=-half, north=half, cell=CELL, nx=n, ny=n)
    x, y = grid.centres()
    lon = lon0 + x / kx
    lat = lat0 + y / KY
    dem = dem_grid_sampler(full, ROOT / "tmp/.cache/gsi")(lon, lat)
    sea = np.isnan(dem)
    ground = (np.where(sea, 0.0, dem) + pm.GEOID_M).astype(np.float32)
    del lon, lat, x, y

    items = json.loads((WORK / "lod1_items.json").read_text())["items"]
    fetch = p3._cached_fetcher(None, None)
    origin, frame = pm.enu_frame(lon0, lat0)
    tris = []
    for it in items:
        if not _region_hits(it["region"], full):
            continue
        glb, _, rtc, _ = p3._parse_tile(fetch(it["uri"]), it["uri"])
        for ecef, faces in pm.glb_parts(glb, rtc):
            tris.append(((ecef - origin) @ frame.T)[faces])
    tris = np.concatenate(tris) if tris else np.zeros((0, 3, 3))
    # the tangent plane falls away from the earth: put heights back above the ellipsoid
    tris[..., 2] += (tris[..., 0] ** 2 + tris[..., 1] ** 2) / (2 * EARTH_R)
    dsm = sh.rasterize_max(tris, grid, ground).astype(np.float32)
    building = dsm - ground > BUILDING_M
    t1 = time.time()

    _, az, el = sh.day_positions(lon0, lat0, DAY, START_H, END_H, STEP_MIN)
    steps = np.zeros(dsm.shape, np.uint8)
    for a, e in zip(az, el):
        if e > 0:
            steps += ~sh.shadow_sweep(dsm, CELL, float(a), float(e))
    t2 = time.time()

    m = int(round(MARGIN_M / CELL))
    k = int(round(CORE_M / CELL))
    zone = _zones_raster(lon0, lat0, kx, grid, core)
    sl = (slice(m, m + k), slice(m, m + k))
    out = WORK / "tiles"
    out.mkdir(exist_ok=True)
    tmp = out / f"{j}_{i}.part.npz"
    np.savez_compressed(tmp, steps=steps[sl], building=building[sl], zone=zone[sl], sea=sea[sl],
                        ground=ground[sl], dsm=dsm[sl], centre=np.array([lon0, lat0]), core=np.array(core),
                        cell=CELL, step_minutes=STEP_MIN, triangles=len(tris))
    tmp.rename(out / f"{j}_{i}.npz")
    print(f"tile {j} {i} triangles {len(tris)} surface {t1 - t0:.0f}s shadows {t2 - t1:.0f}s", flush=True)


def _zones_raster(lon0, lat0, kx, grid, core):
    """Index + 1 of the 町丁目 (feature order of chome23.geojson) each cell centre lies in, 0 outside."""
    image = Image.new("I", (grid.nx, grid.ny), 0)
    draw = ImageDraw.Draw(image)

    def px(ring):
        r = np.asarray(ring)
        cx = ((r[:, 0] - lon0) * kx - grid.west) / grid.cell - 0.5
        cy = (grid.north - (r[:, 1] - lat0) * KY) / grid.cell - 0.5
        return list(zip(cx.tolist(), cy.tolist()))

    for index, f in enumerate(load_zones()):
        b = _bbox_of(f)
        if b[0] > core[2] or b[2] < core[0] or b[1] > core[3] or b[3] < core[1]:
            continue
        for poly in _rings(f["geometry"]):
            draw.polygon(px(poly[0]), fill=index + 1)
            for hole in poly[1:]:
                draw.polygon(px(hole), fill=0)
    return np.asarray(image, np.int32)


def _tile_job(ji):
    j, i = ji
    try:
        tile(j, i)
    except Exception as exc:  # report and go on with the other tiles
        print(f"tile {j} {i} FAILED {exc!r}", flush=True)


def run(workers=4):
    tiles = json.loads((WORK / "tiles.json").read_text())
    todo = [t for t in tiles if not (WORK / "tiles" / f"{t[0]}_{t[1]}.npz").exists()]
    print("tiles to do", len(todo), "of", len(tiles), flush=True)
    with Pool(workers) as pool:
        for _ in pool.imap_unordered(_tile_job, todo):
            pass
    print("== done ==", flush=True)


def rank(min_m2=1000.0, width=0):
    zones = load_zones()
    hours_sum = np.zeros(len(zones) + 1)
    zero = np.zeros(len(zones) + 1)
    count = np.zeros(len(zones) + 1)
    total = np.zeros(len(zones) + 1)
    tiles = json.loads((WORK / "tiles.json").read_text())
    missing = []
    for j, i in tiles:
        path = WORK / "tiles" / f"{j}_{i}.npz"
        if not path.exists():
            missing.append((j, i))
            continue
        d = np.load(path)
        ground = ~d["building"]
        if width > 1:
            from scipy.ndimage import binary_opening
            ground = binary_opening(ground, structure=np.ones((width, width), bool))
        zone, ground = d["zone"].ravel(), ground.ravel()
        hours = d["steps"].ravel() * float(d["step_minutes"]) / 60
        total += np.bincount(zone, minlength=len(total))
        count += np.bincount(zone[ground], minlength=len(total))
        hours_sum += np.bincount(zone[ground], weights=hours[ground], minlength=len(total))
        zero += np.bincount(zone[ground & (hours == 0)], minlength=len(total))
    # one 町丁目 may be several polygons: sum by KEY_CODE
    by = {}
    for index, f in enumerate(zones):
        p = f["properties"]
        r = by.setdefault(p["KEY_CODE"], {"key": p["KEY_CODE"], "ward": p["CITY_NAME"], "name": p["S_NAME"],
                                          "jinko": p["JINKO"], "cells": 0, "ground": 0, "hours": 0.0, "zero": 0})
        r["cells"] += total[index + 1]
        r["ground"] += count[index + 1]
        r["hours"] += hours_sum[index + 1]
        r["zero"] += zero[index + 1]
    rows = []
    for r in by.values():
        if r["ground"] * CELL * CELL < min_m2:
            continue
        rows.append({**r, "ground_m2": r["ground"] * CELL * CELL, "area_m2": r["cells"] * CELL * CELL,
                     "mean_hours": r["hours"] / r["ground"], "zero_share": r["zero"] / r["ground"]})
    rows.sort(key=lambda r: r["mean_hours"])
    cols = ["key", "ward", "name", "jinko", "area_m2", "ground_m2", "mean_hours", "zero_share"]
    lines = [",".join(cols)] + [",".join(str(round(r[c], 4)) if isinstance(r[c], float) else str(r[c]) for c in cols)
                                for r in rows]
    (WORK / (f"rank_w{width}.csv" if width > 1 else "rank.csv")).write_text("\n".join(lines) + "\n")
    print("missing tiles", missing)
    print("町丁目 ranked", len(rows), "of", len(by), f"(ground at least {min_m2:.0f} m2)")
    for r in rows[:30]:
        print(f'{r["mean_hours"]:.2f} h  zero {r["zero_share"]:.0%}  {r["ward"]}{r["name"]}  '
              f'ground {r["ground_m2"]:.0f} m2  pop {r["jinko"]}')


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "plan":
        plan()
    elif cmd == "tile":
        tile(int(args[0]), int(args[1]))
    elif cmd == "run":
        run(int(args[0]) if args else 4)
    elif cmd == "rank":
        rank(float(args[0]) if args else 1000.0, int(args[1]) if len(args) > 1 else 0)
    else:
        raise SystemExit(__doc__)
