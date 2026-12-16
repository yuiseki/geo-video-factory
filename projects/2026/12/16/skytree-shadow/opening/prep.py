"""What the 3D cuts need: the PLATEAU++ box around Tokyo Skytree, the ground there, and the winter-solstice sun at
the given JST times (sun.json, as pp_sun3d_blender.py reads it).

usage: prep.py <work dir> <half m> <JST times, e.g. 7:10,7:30,8:00>
Last stdout line: "<lon> <lat> <ground z on the ellipsoid> <PLATEAU++ box dir>".
The sun is trial/sun.py (NOAA), apparent altitude (with refraction), for 2026-12-22 at the tower.
"""
import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
sys.path.insert(0, str(REPO / "packages" / "pipeline"))
sys.path.insert(0, str(HERE.parent / "trial"))
from sun import SKYTREE, sun_series  # noqa: E402

KY = 110_950.0


def bbox_around(lon, lat, half):
    kx = 111_320.0 * np.cos(np.radians(lat))
    return [lon - half / kx, lat - half / KY, lon + half / kx, lat + half / KY]


def main(work, half, times):
    from plateau_pp import plateau_pp
    from plateau_pp.gsi_dem_grid import dem_grid_sampler
    from plateau_pp.geoid import geoid_height
    from shared_cache import gsi_dir
    work = Path(work); work.mkdir(parents=True, exist_ok=True)
    lat, lon = SKYTREE
    m, az, alt, app = sun_series(dt.date(2026, 12, 22), lat, lon, step_min=1 / 6)
    mins = [int(t.split(":")[0]) * 60 + int(t.split(":")[1]) for t in times.split(",")]
    a = [float(np.interp(x, m, az)) for x in mins]
    e = [float(np.interp(x, m, app)) for x in mins]
    (work / "sun.json").write_text(json.dumps({"az": a, "el": e, "jst_min": mins}))
    ground = float(dem_grid_sampler(bbox_around(lon, lat, 200), gsi_dir())(np.array([lon]), np.array([lat]))[0])
    # the buildings are only needed to build the scene; once it exists, do not rebuild them for a newer PLATEAU++
    box = "-" if (work / "scene.blend").exists() else plateau_pp.cached(bbox_around(lon, lat, float(half)))
    for x, aa, ee in zip(mins, a, e):
        print(f"{x // 60}:{x % 60:02d} az {aa:.2f} el {ee:.2f}", file=sys.stderr)
    print(lon, lat, round(ground + geoid_height(lon, lat), 2), box)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
