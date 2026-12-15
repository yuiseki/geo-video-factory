"""Japan's roads, by class, as length-density grids in longitude and latitude (for the map overlays).

Each grid cell holds the km of road of that class inside it. A oneway way counts half, as in
road_lengths.py (one side of a road drawn as two). The grid is equirectangular because the
renderer's image overlay stretches the image linearly in longitude and latitude over its bbox.

Classes follow the usual tagging in Japan:
  expressway  motorway                         (OSM also tags urban expressways motorway)
  national    trunk                            (一般国道)
  prefectural primary, secondary               (主要地方道, 一般都道府県道)
  municipal   tertiary, unclassified, residential, living_street  (市町村道)
Links (ramps) are left out: they are not the network the viewer recognises.

Usage (inside the host's resource cap):
  uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with shapely python road_raster.py \
      <planet_osm_line.parquet> <out_dir> [--step 0.004]
Writes <out_dir>/density.npz (one float32 grid per class, plus bbox and step) and prints km per class.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import duckdb
import numpy as np
import shapely

R = 6378137.0
BBOX = (122.9, 24.0, 146.0, 45.6)          # w, s, e, n: the main islands, Okinawa and the Ogasawara islands
CLASSES = {
    "expressway": ["motorway"],
    "national": ["trunk"],
    "prefectural": ["primary", "secondary"],
    "municipal": ["tertiary", "unclassified", "residential", "living_street"],
}


def to_lonlat(xy: np.ndarray) -> np.ndarray:
    lon = np.degrees(xy[:, 0] / R)
    lat = np.degrees(2 * np.arctan(np.exp(xy[:, 1] / R)) - math.pi / 2)
    return np.column_stack([lon, lat])


def seg_km(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Great-circle-ish length of short segments (equirectangular approximation), in km."""
    lat = np.radians((a[:, 1] + b[:, 1]) / 2)
    dx = np.radians(b[:, 0] - a[:, 0]) * np.cos(lat)
    dy = np.radians(b[:, 1] - a[:, 1])
    return 6371.0 * np.hypot(dx, dy)


def accumulate(grid: np.ndarray, a: np.ndarray, b: np.ndarray, w: np.ndarray, step: float) -> None:
    """Spread each segment's length over cells by sampling it every half cell."""
    w0, s0, _, n0 = BBOX
    pa = np.column_stack([(a[:, 0] - w0) / step, (n0 - a[:, 1]) / step])
    pb = np.column_stack([(b[:, 0] - w0) / step, (n0 - b[:, 1]) / step])
    k = np.maximum(1, np.ceil(np.hypot(*(pb - pa).T) * 2).astype(np.int64))
    seg = np.repeat(np.arange(len(k)), k)
    start = np.repeat(np.cumsum(k) - k, k)
    t = (np.arange(len(seg)) - start + 0.5) / k[seg]
    p = pa[seg] + (pb[seg] - pa[seg]) * t[:, None]
    ix, iy = p[:, 0].astype(np.int64), p[:, 1].astype(np.int64)
    ok = (ix >= 0) & (iy >= 0) & (ix < grid.shape[1]) & (iy < grid.shape[0])
    np.add.at(grid, (iy[ok], ix[ok]), (w / k)[seg][ok])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("parquet")
    ap.add_argument("out")
    ap.add_argument("--step", type=float, default=0.004)
    args = ap.parse_args()
    w0, s0, e0, n0 = BBOX
    shape = (int(round((n0 - s0) / args.step)), int(round((e0 - w0) / args.step)))
    con = duckdb.connect()
    con.execute("SET memory_limit='4GB'")
    con.execute("INSTALL spatial; LOAD spatial;")
    grids, totals = {}, {}
    for name, tags in CLASSES.items():
        grid = np.zeros(shape, np.float32)
        total = 0.0
        q = con.execute(
            """SELECT ST_AsWKB(way) AS g,
                      coalesce(oneway, 'no') IN ('yes', '1', '-1', 'true') AS oneway
               FROM read_parquet(?) WHERE highway IN (SELECT unnest(?))""",
            [args.parquet, tags],
        )
        reader = q.to_arrow_reader(200_000)   # DuckDB 2.x
        for batch in reader:
            geoms = shapely.from_wkb(np.asarray(batch.column("g").to_pylist(), dtype=object))
            half = np.asarray(batch.column("oneway").to_pylist(), dtype=bool)
            xy, idx = shapely.get_coordinates(geoms, return_index=True)
            ll = to_lonlat(xy)
            same = idx[1:] == idx[:-1]
            a, b = ll[:-1][same], ll[1:][same]
            km = seg_km(a, b) * np.where(half[idx[1:][same]], 0.5, 1.0)
            total += float(km.sum())
            accumulate(grid, a, b, km, args.step)
        grids[name], totals[name] = grid, total
        print(f"{name}: {total:,.0f} km, {grid.sum():,.0f} km inside the bbox", flush=True)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / "density.npz", bbox=np.array(BBOX), step=args.step, **grids)


if __name__ == "__main__":
    main()
