"""The roads outside the four kinds (paths, footways, tracks...) as a length-density grid and one PNG layer.

Same grid and counting as road_raster.py (its BBOX, step, oneway counted half, segments spread every half
cell), for the OSM ways the national statistics do not count:
  highway = path, footway, track, cycleway, pedestrian, steps, bridleway   (service is left out)
Coloured with common.OSM_PURPLE (chapter 9: roads drawn on the map), opacity as in road_layers.py.

Usage (inside the host's resource cap):
  uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with shapely --with pillow python road_raster_paths.py \
      <planet_osm_line.parquet> <out_dir> [--png <path.png>] [--step 0.004] [--test w,s,e,n]
Writes <out_dir>/density_paths.npz and <out_dir>/paths.png (plus --png, e.g. opening/assets/roads/paths.png),
prints km per highway value. --test only reads the ways whose bbox lies in w,s,e,n (a small trial run).
"""
from __future__ import annotations

import argparse
import math
import sys
import time
from pathlib import Path

import duckdb
import numpy as np
import shapely
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "body"))
from road_raster import BBOX, R, accumulate, seg_km, to_lonlat  # noqa: E402
from road_layers import widen  # noqa: E402
from common import OSM_PURPLE  # noqa: E402

TAGS = ["path", "footway", "track", "cycleway", "pedestrian", "steps", "bridleway"]
FULL = 1.0     # km in one cell that reads as fully lit (between prefectural 0.35 and municipal 1.5)
WIDEN = 1


def merc(lon: float, lat: float) -> tuple[float, float]:
    return R * math.radians(lon), R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def layer(d: np.ndarray) -> Image.Image:
    a = np.clip(np.log1p(d / FULL * 8) / np.log1p(8), 0, 1) ** 0.8
    a = widen(a, WIDEN)
    rgba = np.zeros(d.shape + (4,), np.uint8)
    rgba[..., :3] = OSM_PURPLE
    rgba[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("parquet")
    ap.add_argument("out")
    ap.add_argument("--png", action="append", default=[])
    ap.add_argument("--step", type=float, default=0.004)
    ap.add_argument("--test", help="w,s,e,n: only ways inside this box")
    args = ap.parse_args()
    t_start = time.time()
    w0, s0, e0, n0 = BBOX
    shape = (int(round((n0 - s0) / args.step)), int(round((e0 - w0) / args.step)))
    con = duckdb.connect()
    con.execute("SET memory_limit='5GB'")
    con.execute("SET threads=4")
    con.execute("INSTALL spatial; LOAD spatial;")
    where, params = "highway IN (SELECT unnest(?))", [args.parquet, TAGS]
    if args.test:
        w, s, e, n = map(float, args.test.split(","))
        (x0, y0), (x1, y1) = merc(w, s), merc(e, n)
        where += " AND bbox.xmin >= ? AND bbox.xmax <= ? AND bbox.ymin >= ? AND bbox.ymax <= ?"
        params += [x0, x1, y0, y1]
    grid = np.zeros(shape, np.float32)
    totals: dict[str, float] = {}
    q = con.execute(
        f"""SELECT ST_AsWKB(way) AS g, highway,
                   coalesce(oneway, 'no') IN ('yes', '1', '-1', 'true') AS oneway
            FROM read_parquet(?) WHERE {where}""",
        params,
    )
    for batch in q.to_arrow_reader(200_000):
        geoms = shapely.from_wkb(np.asarray(batch.column("g").to_pylist(), dtype=object))
        hw = np.asarray(batch.column("highway").to_pylist(), dtype=object)
        half = np.asarray(batch.column("oneway").to_pylist(), dtype=bool)
        xy, idx = shapely.get_coordinates(geoms, return_index=True)
        ll = to_lonlat(xy)
        same = idx[1:] == idx[:-1]
        a, b = ll[:-1][same], ll[1:][same]
        row = idx[1:][same]
        km = seg_km(a, b) * np.where(half[row], 0.5, 1.0)
        for h in TAGS:
            m = hw[row] == h
            if m.any():
                totals[h] = totals.get(h, 0.0) + float(km[m].sum())
        accumulate(grid, a, b, km, args.step)
    for h in TAGS:
        print(f"{h}: {totals.get(h, 0.0):,.0f} km", flush=True)
    print(f"all: {sum(totals.values()):,.0f} km, {grid.sum():,.0f} km inside the bbox", flush=True)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / "density_paths.npz", bbox=np.array(BBOX), step=args.step, paths=grid)
    im = layer(grid)
    for p in [out / "paths.png", *map(Path, args.png)]:
        p.parent.mkdir(parents=True, exist_ok=True)
        im.save(p, optimize=True)
    print(f"done in {time.time() - t_start:.0f} s", flush=True)


if __name__ == "__main__":
    main()
