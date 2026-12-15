"""Christian places of worship and wedding chapels in Japan from OpenStreetMap, by prefecture.

Kept (points and polygon centroids from the osm-japan-src extract, 2026-08-31):
- church: amenity=place_of_worship and religion=christian;
- wedding chapel: name contains チャペル or ウェディング or ウエディング or 結婚式, or the tags mention wedding
  (these are counted apart, whatever their religion tag says).
Prefecture by point-in-polygon with jp-admin-2026-09; population from the 2020 census (prefecture sums of the
1 km mesh).

Usage: uv run --no-project --with 'duckdb>=1.5.5' python churches.py <osm parquet dir> <prefectures.parquet> <T001100.parquet> <out.csv>
"""
import sys

import duckdb


def main(d, prefs, census, out):
    con = duckdb.connect()
    con.execute("SET memory_limit='5GB'")
    con.execute('INSTALL spatial; LOAD spatial;')
    sel = []
    for t in ('point', 'polygon'):
        sel.append(f"""
          SELECT '{t}' AS kind, osm_id, name, religion, denomination, amenity, building, tags,
                 ST_Transform(ST_Centroid(way), 'EPSG:3857', 'EPSG:4326', always_xy := true) AS g
          FROM read_parquet('{d}/planet_osm_{t}.parquet')
          WHERE (amenity = 'place_of_worship' AND religion = 'christian')
             OR name LIKE '%チャペル%' OR name LIKE '%ウェディング%' OR name LIKE '%ウエディング%' OR name LIKE '%結婚式%'
             OR tags LIKE '%wedding%'""")
    con.execute(f"CREATE TABLE f AS {' UNION ALL '.join(sel)}")
    con.execute("""ALTER TABLE f ADD COLUMN cls VARCHAR;
        UPDATE f SET cls = CASE WHEN name LIKE '%チャペル%' OR name LIKE '%ウェディング%' OR name LIKE '%ウエディング%'
                                 OR name LIKE '%結婚式%' OR tags LIKE '%wedding%' THEN 'wedding' ELSE 'church' END""")
    con.execute(f"CREATE TABLE p AS SELECT pref_code, pref, geometry FROM read_parquet('{prefs}')")
    con.execute(f"""CREATE TABLE pop AS SELECT CAST(prefecture AS INT) AS pc, SUM(CAST(T001100001 AS BIGINT)) AS pop
                    FROM read_parquet('{census}') GROUP BY 1""")
    con.execute(f"""COPY (
        SELECT p.pref_code, p.pref, pop.pop,
               COUNT(*) FILTER (WHERE f.cls = 'church') AS churches,
               COUNT(*) FILTER (WHERE f.cls = 'wedding') AS wedding,
               ROUND(COUNT(*) FILTER (WHERE f.cls = 'church') * 100000.0 / pop.pop, 2) AS churches_per_100k
        FROM p LEFT JOIN f ON ST_Contains(p.geometry, f.g) JOIN pop ON pop.pc = CAST(p.pref_code AS INT)
        GROUP BY p.pref_code, p.pref, pop.pop ORDER BY churches_per_100k DESC) TO '{out}' (HEADER)""")
    print(con.execute(f"SELECT * FROM read_csv('{out}') LIMIT 8").fetchall())
    print(con.execute(f"SELECT SUM(churches), SUM(wedding) FROM read_csv('{out}')").fetchall())
    print(con.execute("SELECT denomination, COUNT(*) FROM f WHERE cls='church' GROUP BY 1 ORDER BY 2 DESC LIMIT 8").fetchall())


if __name__ == '__main__':
    main(*sys.argv[1:5])
