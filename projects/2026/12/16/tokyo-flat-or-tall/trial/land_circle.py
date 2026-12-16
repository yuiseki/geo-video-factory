"""Land area inside circles around the Imperial Palace, and which municipalities each circle reaches.

Data: /sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet (census small-area
boundaries dissolved to municipalities; the sea is outside the polygons, so the intersection is land, with
lakes and rivers counted as land).

Method: reproject to JGD2011 plane rectangular zone IX (EPSG:6677, metres). For each radius r (km) take the
circle around the Imperial Palace (139.7528 E, 35.6852 N) and sum the area of its intersection with the
municipalities of the 1都6県 + 山梨 + 静岡. Also, per municipality, the distance from the centre to its
representative point (rep_lon/rep_lat, the town hall area), so that 'the circle reaches 所沢' means that the
circle's edge passes that point.

Designated cities appear once as a whole and once per ward; the whole-city rows are dropped.

Output: <out_dir>/land_by_radius.csv (r_km, land_km2, circle_km2) and <out_dir>/municipality_distance.csv.
Usage: python -I land_circle.py <out_dir>
"""
import csv
import sys
from pathlib import Path

import duckdb

SRC = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet'
CENTRE = (139.7528, 35.6852)
PREFS = ('東京都', '神奈川県', '埼玉県', '千葉県', '茨城県', '栃木県', '群馬県', '山梨県', '静岡県')


def main(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute('load spatial')
    con.execute("set memory_limit='3GB'")
    con.execute(f"""
        create table m as
        select pref, city, coalesce(ward, '') ward, rep_lon, rep_lat,
               ST_Transform(geometry, 'EPSG:4612', 'EPSG:6677', always_xy := true) g
        from '{SRC}' t where pref in {PREFS}
          and not (ward is null and exists (select 1 from '{SRC}' u where u.city = t.city and u.pref = t.pref
                                            and u.ward is not null))""")
    con.execute(f"""create table c as select ST_Transform(ST_Point({CENTRE[0]}, {CENTRE[1]}),
                    'EPSG:4612', 'EPSG:6677', always_xy := true) p""")
    rows = []
    for r in list(range(5, 41)) + list(range(42, 101, 2)):
        land = con.execute(f"""
            select sum(ST_Area(ST_Intersection(m.g, ST_Buffer(c.p, {r * 1000}, 64)))) / 1e6
            from m, c where ST_Intersects(m.g, ST_Buffer(c.p, {r * 1000}, 64))""").fetchall()[0][0]
        rows.append((r, round(land, 1), round(3.14159265 * r * r, 1)))
        print(r, round(land, 1), flush=True)
    with open(out / 'land_by_radius.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['r_km', 'land_km2', 'circle_km2'])
        w.writerows(rows)
    dist = con.execute("""
        select pref, city, ward,
               ST_Distance(ST_Transform(ST_Point(rep_lon, rep_lat), 'EPSG:4612', 'EPSG:6677', always_xy := true), c.p) / 1000 d
        from m, c order by d""").fetchall()
    with open(out / 'municipality_distance.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['pref', 'city', 'ward', 'distance_km'])
        w.writerows([(a, b, cc, round(d, 1)) for a, b, cc, d in dist])
    print('== done ==')


if __name__ == '__main__':
    main(sys.argv[1])
