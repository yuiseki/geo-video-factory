"""Winter-solstice hours of sun on one cached PLATEAU++ box: a first trial of geo.sun_hours.

python trial_sun_hours.py <box dir> <out dir> [cell metres] [day YYYY-MM-DD]
Run from anywhere; reads packages/pipeline of this repository. Run it under the host's resource limits."""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "packages/pipeline"))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from plateau_pp.gsi_footprints import dem_sampler  # noqa: E402
from plateau_pp.plateau_mesh import GEOID_M, manifest_triangles  # noqa: E402
from geo import sun_hours as sh  # noqa: E402


def main(box, out, cell=2.0, day="2026-12-22"):
    box, out = Path(box), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((box / "manifest.json").read_text())
    w, s, e, n = json.loads((box / "request.json").read_text())["bbox"]
    lon0, lat0 = (w + e) / 2, (s + n) / 2
    t = time.time()
    tris = manifest_triangles(box, lon0, lat0)
    print("triangles", len(tris), f"{time.time() - t:.1f}s", flush=True)
    half_x = (e - w) / 2 * 111320 * np.cos(np.radians(lat0))
    half_y = (n - s) / 2 * 110950
    grid = sh.Grid(west=-half_x, north=half_y, cell=cell, nx=int(2 * half_x / cell), ny=int(2 * half_y / cell))
    x, y = grid.centres()
    lon = lon0 + x / (111320 * np.cos(np.radians(lat0)))
    lat = lat0 + y / 110950
    dem = dem_sampler([w, s, e, n], ROOT / "tmp/.cache/gsi", zoom=14)
    ground = np.vectorize(dem)(lon, lat) + GEOID_M
    t = time.time()
    dsm = sh.rasterize_max(tris, grid, ground)
    print("dsm", dsm.shape, f"{time.time() - t:.1f}s", "height above ground max", float((dsm - ground).max()), flush=True)
    times, az, el = sh.day_positions(lon0, lat0, day, 8, 16, 10)
    t = time.time()
    hours = sh.sun_hours(dsm, cell, az, el, step_hours=10 / 60)
    print("sun hours", f"{time.time() - t:.1f}s", flush=True)
    building = dsm - ground > 2.0
    np.savez_compressed(out / "sun_hours.npz", hours=hours, dsm=dsm, ground=ground, building=building,
                        origin=np.array([lon0, lat0]), cell=cell)
    # ground cells only; a margin of 300 m where shadows from outside the box are missing
    margin = int(300 / cell)
    inner = np.zeros_like(building)
    inner[margin:-margin, margin:-margin] = True
    g = hours[~building & inner]
    print("ground cells (inner)", g.size, "zero-hour share", float((g == 0).mean()),
          "median hours", float(np.median(g)), flush=True)
    # picture: hours on the ground from dark blue (0 h) to yellow (8 h), buildings grey
    v = np.clip(hours / 8.0, 0, 1)
    rgb = np.stack([40 + 215 * v, 30 + 190 * v, 110 - 70 * v], -1)
    rgb[building] = (150, 150, 150)
    rgb[~inner] *= 0.5
    Image.fromarray(rgb.astype(np.uint8)).save(out / "sun_hours.png")
    print("wrote", out / "sun_hours.png")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], *(float(v) if i == 0 else v for i, v in enumerate(a[2:])))
