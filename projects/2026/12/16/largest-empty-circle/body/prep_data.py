"""largest-empty-circle. Small tables the chapters share, written to body/data/ (in git; they are small).

    uv run --no-project -q --with 'duckdb>=1.5.5' python prep_data.py

road.json: 北海道道111号 静内中札内線 (日高横断道路) from the OSM Japan extract 2026-08-31 (osm2pgsql, EPSG:3857):
  lines  every way named 静内中札内線, as [[lon, lat], ...] (EPSG:4326), with its access tag
  gap    the two ends either side of the unbuilt middle (the widest jump between the ways near the crest):
         the Shizunai side and the Nakasatsunai side, and their distance from the national first circle's centre
The unbuilt length (21.3 km) is the 北海道開発局's (script.md, chapter 9), not the straight line between the ends.
"""
import json
from collections import Counter
import math
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
OSM = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet"
RANK = json.loads((HERE.parent / "trial/out/rank.json").read_text())
C = RANK["japan_land_1km"][0]


def km(a, b):
    k = math.cos(math.radians((a[1] + b[1]) / 2))
    return math.hypot((a[0] - b[0]) * 111.32 * k, (a[1] - b[1]) * 110.95)


def main():
    con = duckdb.connect()
    con.execute("install spatial; load spatial; set memory_limit='3GB'")
    rows = con.execute(f"""select osm_id, "access", ST_AsText(ST_Transform(way, 'EPSG:3857', 'EPSG:4326', always_xy := true))
        from '{OSM}' where "name" = '静内中札内線'""").fetchall()
    lines = []
    for oid, acc, wkt in rows:
        pts = [[round(float(x), 6), round(float(y), 6)] for x, y in
               (p.split() for p in wkt.replace("LINESTRING (", "").replace(")", "").split(","))]
        lines.append({"osm_id": oid, "access": acc, "coords": pts})
    # A dead end is an endpoint that touches only one way. The two dead ends nearest the circle's centre
    # are the ends of the built road either side of the unbuilt middle. (Sorting all endpoints by longitude
    # and taking the widest jump picked a point 4.5 km short of the Shizunai dead end.)
    centre = (C["lon"], C["lat"])
    touch = Counter(tuple(p) for l in lines for p in (l["coords"][0], l["coords"][-1]))
    dead = sorted((p for p, n in touch.items() if n == 1), key=lambda p: km(p, centre))[:2]
    west, east = sorted(dead)
    out = {"source": "OSM Japan extract 2026-08-31", "name": "北海道道111号 静内中札内線",
           "circle": {"lon": C["lon"], "lat": C["lat"], "r_km": C["r_land_1km"]},
           "gap": {"shizunai_end": list(west), "nakasatsunai_end": list(east),
                   "from_centre_km": [round(km(west, centre), 1), round(km(east, centre), 1)],
                   "straight_km": round(km(west, east), 1), "unbuilt_km_official": 21.3},
           "lines": lines}
    (HERE / "data").mkdir(exist_ok=True)
    (HERE / "data" / "road.json").write_text(json.dumps(out, ensure_ascii=False))
    print(len(lines), out["gap"])


if __name__ == "__main__":
    main()
