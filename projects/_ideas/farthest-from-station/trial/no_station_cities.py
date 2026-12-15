"""Municipalities with no operating railway station inside them, by population.

Stations: ekidata.jp 2026-07-31, e_status = 0 (tram, monorail and cable car stops included). Municipalities and
their populations: jp-admin-2026-09 (population column). Only city (市) and ward-less municipalities are listed;
the 23 wards and designated-city wards are counted with their city.

Usage: uv run --no-project --with 'duckdb>=1.5.5' python no_station_cities.py <station.parquet> <municipalities.parquet>
"""
import sys

import duckdb


def main(stations, munis):
    con = duckdb.connect(); con.execute('INSTALL spatial; LOAD spatial;')
    rows = con.execute(f"""
      WITH m AS (SELECT pref, city, sum(population) AS pop, ST_Union_Agg(geometry) AS g
                 FROM read_parquet('{munis}') GROUP BY pref, city),
           s AS (SELECT ST_Point(lon, lat) AS p FROM read_parquet('{stations}') WHERE e_status = 0)
      SELECT pref, city, pop, (SELECT count(*) FROM s WHERE ST_Contains(m.g, s.p)) AS n
      FROM m ORDER BY pop DESC""").fetchall()
    none = [r for r in rows if r[3] == 0]
    print('municipalities without a station:', len(none), 'of', len(rows))
    for r in none[:15]:
        print(r[0], r[1], r[2])


if __name__ == '__main__':
    main(*sys.argv[1:3])
