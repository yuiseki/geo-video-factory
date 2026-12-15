"""Clip the OSM highway lines to each sampled 500 m cell.

Data
- OSM Japan 2026-08-31 (osm2pgsql, EPSG:3857) planet_osm_line.parquet
- draws_N<N>.parquet from 01_sample_cells.py

Method
- Keep highway in ROADS (public roads people live along) plus steps / footway / path / pedestrian
  (kept with their class so that steps can be counted apart). motorway / trunk and their links
  are dropped (no one lives along them, many are elevated).
- Each cell's lon/lat box is turned into a 3857 box; lines are matched by a 2 km grid key and then
  clipped exactly with ST_Intersection.
- bridge / tunnel / covered / layer are kept so 03 can drop segments that are not on the ground.

Use
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I 02_extract_roads.py [N]
Output: REPO/tmp/.cache/slope-towns/roads_N<N>.parquet (one row per clipped way piece, WKB in 3857)
"""
import sys
from pathlib import Path

import duckdb

N = int(sys.argv[1]) if len(sys.argv) > 1 else 40
REPO = Path(__file__).resolve().parents[4]
CACHE = REPO / 'tmp/.cache/slope-towns'
LINE = '/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet'
HW = ['primary', 'primary_link', 'secondary', 'secondary_link', 'tertiary', 'tertiary_link', 'unclassified',
      'residential', 'living_street', 'service', 'pedestrian', 'steps', 'footway', 'path', 'track']
G = 2000.0
R = 6378137.0

con = duckdb.connect()
con.execute("INSTALL spatial; LOAD spatial; SET memory_limit='3GB'; SET threads=2;")
con.execute(f"""
create table cells as
select distinct code, lat, lon,
  {R} * radians(lon - 1/320.0) as xmin, {R} * radians(lon + 1/320.0) as xmax,
  {R} * ln(tan(pi()/4 + radians(lat - 1/480.0)/2)) as ymin, {R} * ln(tan(pi()/4 + radians(lat + 1/480.0)/2)) as ymax
from '{CACHE}/draws_N{N}.parquet'
""")
con.execute(f"""
create table cellkeys as
select code, xmin, xmax, ymin, ymax, gx, gy from cells,
  unnest(generate_series(cast(floor(xmin/{G}) as bigint), cast(floor(xmax/{G}) as bigint))) as t1(gx),
  unnest(generate_series(cast(floor(ymin/{G}) as bigint), cast(floor(ymax/{G}) as bigint))) as t2(gy)
""")
keys = con.execute('select count(*) from cellkeys').fetchall()
print('cell keys', keys)
hw = ','.join(f"'{h}'" for h in HW)
con.execute(f"""
create table linekeys as
select osm_id, bbox, gx, gy from (select osm_id, bbox from '{LINE}' where highway in ({hw})),
  unnest(generate_series(cast(floor(bbox.xmin/{G}) as bigint), cast(floor(bbox.xmax/{G}) as bigint))) as t1(gx),
  unnest(generate_series(cast(floor(bbox.ymin/{G}) as bigint), cast(floor(bbox.ymax/{G}) as bigint))) as t2(gy)
where bbox.xmax - bbox.xmin < 50000 and bbox.ymax - bbox.ymin < 50000
""")
con.execute("""
create table pairs as
select distinct c.code, k.osm_id
from cellkeys c join linekeys k using (gx, gy)
where k.bbox.xmin <= c.xmax and k.bbox.xmax >= c.xmin and k.bbox.ymin <= c.ymax and k.bbox.ymax >= c.ymin
""")
con.execute('drop table linekeys')
con.execute(f"""
create table lines as
select osm_id, highway, bridge, tunnel, covered, layer, service, name, tags, way
from '{LINE}' where highway in ({hw}) and osm_id in (select osm_id from pairs)
""")
print('lines', con.execute('select count(*) from lines').fetchall())
print('pairs', con.execute('select count(*) from pairs').fetchall())
con.execute(f"""
copy (
  select p.code, l.osm_id, l.highway, l.bridge, l.tunnel, l.covered, l.layer, l.service, l.name,
    json_extract_string(l.tags, 'incline') as incline,  -- tags is JSON (the 2026-12-15 run used an hstore regex, so its incline column is empty; 06 does the incline check)
    ST_AsWKB(ST_Intersection(l.way, ST_MakeEnvelope(c.xmin, c.ymin, c.xmax, c.ymax))) as wkb
  from pairs p join lines l using (osm_id) join cells c using (code)
) to '{CACHE}/roads_N{N}.parquet'
""")
print(con.execute(f"select highway, count(*) from '{CACHE}/roads_N{N}.parquet' group by 1 order by 2 desc").fetchall())
