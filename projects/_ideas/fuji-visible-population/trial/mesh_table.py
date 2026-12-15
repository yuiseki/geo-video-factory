"""1 km census mesh (国勢調査 2020) with cell centre and the municipality that contains the centre.

Data: estat-census-mesh-2020 T001100 (人口総数 T001100001; all rows are summed, which reproduces the 2020 total
126,146,099; meshes cut by a prefecture border appear once per prefecture), jp-admin-2026-09 municipalities.parquet.
Output: REPO/tmp/.cache/fuji-visible-population/mesh.parquet (key, pref_code, lon, lat, pop, pref, city, ward).

Usage (from REPO):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I projects/_ideas/fuji-visible-population/trial/mesh_table.py
"""
from pathlib import Path

import duckdb

REPO = Path(__file__).resolve().parents[4]
OUT = REPO / 'tmp' / '.cache' / 'fuji-visible-population' / 'mesh.parquet'
MESH = '/sata_hdd_24tb/hf_data/__published/estat-census-mesh-2020/data/parquet/T001100.parquet'
MUNI = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet'

con = duckdb.connect()
con.execute("set memory_limit='3GB'; set threads=2; load spatial")
con.execute(f"""
create table m as
select prefecture as pref_code, KEY_CODE as key, try_cast(T001100001 as bigint) as pop,
  cast(KEY_CODE as bigint) as c
from '{MESH}' where try_cast(T001100001 as bigint) > 0
""")
con.execute("""
create table m2 as select pref_code, key, pop,
  (c//1000000)/1.5 + (c//1000%10)/12 + (c//10%10)/120 + 1/240 as lat,
  (c//10000%100) + 100 + (c//100%10)/8 + (c%10)/80 + 1/160 as lon
from m
""")
# designated cities appear as a whole city and as wards: keep the wards only
con.execute(f"""create table mu as select pref_code, pref, city, ward, geometry, bbox from '{MUNI}' a
where ward is not null or not exists (select 1 from '{MUNI}' b where b.pref_code = a.pref_code and b.city = a.city and b.ward is not null)""")
con.execute(f"""
create table j as
  select m2.*, mu.pref, mu.city, mu.ward from m2 left join mu
  on m2.pref_code = mu.pref_code
  and m2.lon between mu.bbox.xmin and mu.bbox.xmax and m2.lat between mu.bbox.ymin and mu.bbox.ymax
  and st_contains(mu.geometry, st_point(m2.lon, m2.lat))
""")
# centres in the sea (coast cells): the nearest municipality of the same prefecture
con.execute("""
create table fix as
select key, pref_code, arg_min(pref, dist) pref, arg_min(city, dist) city, arg_min(ward, dist) ward from (
  select j.key, j.pref_code, mu.pref, mu.city, mu.ward, st_distance(mu.geometry, st_point(j.lon, j.lat)) dist
  from j join mu on j.pref_code = mu.pref_code
  where j.city is null and j.lon between mu.bbox.xmin - 0.1 and mu.bbox.xmax + 0.1 and j.lat between mu.bbox.ymin - 0.1 and mu.bbox.ymax + 0.1
) group by all
""")
con.execute(f"""
copy (
  select j.pref_code, j.key, j.pop, j.lat, j.lon, coalesce(j.pref, fix.pref) pref, coalesce(j.city, fix.city) city,
    case when j.city is null then fix.ward else j.ward end ward
  from j left join fix on j.key = fix.key and j.pref_code = fix.pref_code
) to '{OUT}' (format parquet)
""")
print(con.execute(f"select count(*), sum(pop), count(city), count(distinct key) from '{OUT}'").fetchall())
print('== done ==')
