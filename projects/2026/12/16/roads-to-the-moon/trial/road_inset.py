"""The real OSM lines of one small area, one transparent PNG per kind, for a close-up inset on the flat map.

The kinds are road_raster.py's four (expressway, national, prefectural, municipal) and road_raster_paths.py's
paths (path, footway, track, cycleway, pedestrian, steps, bridleway). Each way is drawn as a thin line,
supersampled and shrunk, equirectangular with longitude shrunk by cos(latitude of the box's centre).
Colours: common.ROAD for the four, common.OSM_PURPLE for the paths (one colour, one meaning).

Usage (inside the host's resource cap):
  uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with shapely --with pillow python road_inset.py \
      <planet_osm_line.parquet> <out_dir> --box 139.0,35.6,139.78,35.92 --width 840
Writes <out_dir>/<kind>.png (width x height from the box's shape) and <out_dir>/inset.json (box, size).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import duckdb
import numpy as np
import shapely
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "body"))
from road_raster import CLASSES, to_lonlat  # noqa: E402
from road_raster_paths import TAGS, merc  # noqa: E402
from common import OSM_PURPLE, ROAD  # noqa: E402

KINDS = {**CLASSES, "paths": TAGS}
COLOUR = {**ROAD, "paths": OSM_PURPLE}
LINE = {"expressway": 3, "national": 3, "prefectural": 2, "municipal": 1, "paths": 1}   # px at the final size
SS = 3   # supersampling


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("parquet")
    ap.add_argument("out")
    ap.add_argument("--box", required=True, help="w,s,e,n")
    ap.add_argument("--width", type=int, default=840)
    args = ap.parse_args()
    w, s, e, n = map(float, args.box.split(","))
    k = math.cos(math.radians((s + n) / 2))
    width = args.width
    height = round(width * (n - s) / ((e - w) * k))
    (x0, y0), (x1, y1) = merc(w, s), merc(e, n)
    con = duckdb.connect()
    con.execute("SET memory_limit='4GB'")
    con.execute("SET threads=4")
    con.execute("INSTALL spatial; LOAD spatial;")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for kind, tags in KINDS.items():
        rows = con.execute(
            """SELECT ST_AsWKB(way) FROM read_parquet(?)
               WHERE highway IN (SELECT unnest(?))
                 AND bbox.xmax >= ? AND bbox.xmin <= ? AND bbox.ymax >= ? AND bbox.ymin <= ?""",
            [args.parquet, tags, x0, x1, y0, y1],
        ).fetchall()
        geoms = shapely.from_wkb(np.asarray([bytes(r[0]) for r in rows], dtype=object))
        xy, idx = shapely.get_coordinates(geoms, return_index=True)
        ll = to_lonlat(xy)
        px = np.column_stack([(ll[:, 0] - w) / (e - w) * width * SS, (n - ll[:, 1]) / (n - s) * height * SS])
        im = Image.new("L", (width * SS, height * SS), 0)
        d = ImageDraw.Draw(im)
        cut = np.flatnonzero(np.diff(idx)) + 1
        for seg in np.split(px, cut):
            if len(seg) > 1:
                d.line([tuple(p) for p in seg], fill=255, width=LINE[kind] * SS)
        a = im.resize((width, height), Image.LANCZOS)
        rgba = Image.new("RGBA", a.size, COLOUR[kind] + (0,))
        rgba.putalpha(a)
        rgba.save(out / f"{kind}.png", optimize=True)
        print(f"{kind}: {len(rows):,} ways", flush=True)
    (out / "inset.json").write_text(json.dumps({"box": [w, s, e, n], "size": [width, height]}))


if __name__ == "__main__":
    main()
