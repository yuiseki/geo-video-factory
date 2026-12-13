"""What sun3d_station.sh needs for one station, written into <work dir>: sun.json (the solstice sun of skylines.npz,
true solar time), eyes.json (the walkway eyes of sunlit.npz, east/north in open_sky's frame) and a last line on stdout
"<dir> <lon> <lat> <ground z on the ellipsoid> <PLATEAU++ box dir>".

usage: sun3d_prep.py <label> <work dir> [box half-size m]
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[5] / "packages" / "pipeline"))


def station_dir_and_origin(label):
    st = json.loads((HERE / "stations.json").read_text())
    for key, v in st.items():
        if isinstance(v, dict) and v.get("label") == label:
            return key, (v["lon"], v["lat"])
    from shapely.geometry import shape
    f = next(f for f in json.loads((HERE / "stations_n02.geojson").read_text())["features"]
             if f["properties"]["name"] == label)
    c = shape(f["geometry"]).centroid
    return label, (round(c.x, 7), round(c.y, 7))


def main(label, work, half=700.0):
    import svf_trial as tr
    from plateau_pp import plateau_pp
    from plateau_pp.gsi_dem_grid import dem_grid_sampler
    from plateau_pp.plateau_mesh import GEOID_M
    from shared_cache import gsi_dir
    work = Path(work); work.mkdir(parents=True, exist_ok=True)
    key, (lon, lat) = station_dir_and_origin(label)
    d = HERE / "out" / "open_sky" / key
    z = np.load(d / "skylines.npz")
    (work / "sun.json").write_text(json.dumps({"az": z["sun_az"].tolist(), "el": z["sun_el"].tolist()}))
    rows = list(csv.DictReader(open(d / "eyes.csv")))
    s = np.load(d / "sunlit.npz")
    (work / "eyes.json").write_text(json.dumps([[float(rows[i]["east"]), float(rows[i]["north"])] for i in s["rows"]]))
    ground = float(dem_grid_sampler(tr.bbox_around(lon, lat, 200), gsi_dir())(np.array([lon]), np.array([lat]))[0])
    box = plateau_pp.cached(tr.bbox_around(lon, lat, half))
    print(key, lon, lat, round(ground + GEOID_M, 2), box)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *(float(a) for a in sys.argv[3:]))
