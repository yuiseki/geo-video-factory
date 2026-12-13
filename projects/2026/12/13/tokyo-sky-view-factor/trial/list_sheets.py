"""List the point cloud sheets open_sky.py reads for the given stations, the ones not on disk only.

    uv run --no-project --with numpy --with shapely --with pyproj python list_sheets.py <point cloud dir> <sheet index tsv> [<station> ...]

Prints one URL per line. The same box as open_sky.run: the station polygon buffered by NEAR_M, out to RADIUS_M more.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

from open_sky import HERE, NEAR_M, RADIUS_M, station_polygon, tr


def origin_of(label):
    stations = {v["label"]: v for k, v in json.loads((HERE / "stations.json").read_text()).items() if not k.startswith("_")}
    if label in stations:
        return stations[label]["lon"], stations[label]["lat"]
    from shapely.geometry import shape
    f = next(f for f in json.loads((HERE / "stations_n02.geojson").read_text())["features"] if f["properties"]["name"] == label)
    c = shape(f["geometry"]).centroid
    return round(c.x, 7), round(c.y, 7)


def sheets(label, rows):
    origin = origin_of(label)
    around = station_polygon(label, origin).buffer(NEAR_M, 64)
    reach = float(np.max(np.hypot(*np.asarray(around.exterior.coords).T)))
    half = reach + RADIUS_M + 20
    kx, ky = tr.KX(origin[1]), tr.KY
    return [r for r in rows if abs(float(r["lon"]) - origin[0]) * kx < half + 250
            and abs(float(r["lat"]) - origin[1]) * ky < half + 200]


def main(argv):
    pc_dir, index = Path(argv[0]), Path(argv[1])
    rows = list(csv.DictReader(open(index), delimiter="\t"))
    labels = argv[2:] or [f["properties"]["name"] for f in json.loads((HERE / "stations_n02.geojson").read_text())["features"]]
    seen = set()
    for label in labels:
        for r in sheets(label, rows):
            if r["mesh"] not in seen and not (pc_dir / f"{r['mesh']}.zip").exists():
                seen.add(r["mesh"])
                print(r["url"])


if __name__ == "__main__":
    main(sys.argv[1:])
