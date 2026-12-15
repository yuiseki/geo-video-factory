"""Hot-spring features of Japan in OpenStreetMap, as points (lon, lat).

Kept: natural=hot_spring, amenity=public_bath, and anything whose name contains 温泉 (onsen towns, inns,
stations, bus stops). Polygons are reduced to their centroid. Read from the osm-japan-src extract
(2026-08-31, EPSG:3857).

Usage: uv run --no-project --with 'duckdb>=1.5.5' python osm_onsen.py <parquet dir> <out.csv>
"""
import sys

import duckdb


def main(d, out):
    con = duckdb.connect()
    con.execute("SET memory_limit='5GB'")
    con.execute('INSTALL spatial; LOAD spatial;')
    sel = []
    for t in ('point', 'polygon'):
        sel.append(f"""
          SELECT '{t}' AS kind, osm_id, name, "natural", amenity,
                 ST_X(ST_Transform(ST_Centroid(way), 'EPSG:3857', 'EPSG:4326', always_xy := true)) AS lon,
                 ST_Y(ST_Transform(ST_Centroid(way), 'EPSG:3857', 'EPSG:4326', always_xy := true)) AS lat
          FROM read_parquet('{d}/planet_osm_{t}.parquet')
          WHERE "natural" = 'hot_spring' OR amenity = 'public_bath' OR name LIKE '%温泉%'""")
    con.execute(f"COPY ({' UNION ALL '.join(sel)}) TO '{out}' (HEADER)")
    print(con.execute(f"SELECT kind, count(*), count(*) FILTER (WHERE name LIKE '%温泉%') FROM read_csv('{out}') GROUP BY 1").fetchall())


if __name__ == '__main__':
    main(*sys.argv[1:3])
