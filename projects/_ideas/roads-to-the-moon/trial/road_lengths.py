"""Length of Japan's roads in OpenStreetMap, by highway class and oneway.

Reads planet_osm_line.parquet from the osm-japan-src extract (osm2pgsql, EPSG:3857).
A Mercator length is too long by 1/cos(latitude); each row is scaled by the cosine of the
latitude at the centre of its bbox, which is close enough for road segments (osm2pgsql splits
lines longer than 100 km).

Usage: uv run --no-project --with 'duckdb>=1.5.5' python road_lengths.py <planet_osm_line.parquet> [out.csv]
"""
import sys

import duckdb

R = 6378137.0


def main(path: str, out: str | None) -> None:
    con = duckdb.connect()
    con.execute("SET memory_limit='6GB'")
    con.execute("INSTALL spatial; LOAD spatial;")
    rows = con.execute(
        f"""
        WITH r AS (
          SELECT highway,
                 coalesce(oneway, 'no') IN ('yes', '1', '-1', 'true') AS oneway,
                 ST_Length(way) * cos(2 * atan(exp(((bbox.ymin + bbox.ymax) / 2) / {R})) - pi() / 2) AS m
          FROM read_parquet(?)
          WHERE highway IS NOT NULL
        )
        SELECT highway, oneway, count(*) AS n, sum(m) / 1000 AS km
        FROM r GROUP BY ALL ORDER BY km DESC
        """,
        [path],
    ).fetchall()
    lines = ["highway,oneway,rows,km"] + [f"{h},{o},{n},{km:.1f}" for h, o, n, km in rows]
    text = "\n".join(lines) + "\n"
    if out:
        with open(out, "w", encoding="utf-8") as f:
            f.write(text)
    print(text)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
