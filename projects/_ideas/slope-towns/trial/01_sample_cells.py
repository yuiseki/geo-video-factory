"""Pick the cities and, inside each, 500 m census cells in proportion to population.

Data
- 国勢調査 2020 500 m メッシュ T001101 (total population = T001101001), JGD2000
  /sata_hdd_24tb/hf_data/__published/estat-census-mesh-500m-2020/data/parquet/T001101.parquet
- 市区町村境界 jp-admin-2026-09 municipalities.parquet (population column = census 2020)

Method
- Cities: every city-level row (ward IS NULL, county IS NULL, Tokyo special wards count as cities)
  with population >= 100,000, plus small towns known as 坂の町 (EXTRA below).
- Every populated 500 m cell is assigned to the municipality (and ward) containing its centre.
- In each city, N cells are drawn by systematic PPS (probability proportional to population,
  with replacement). The plain mean of a per-cell value over the draws then estimates the
  population-weighted mean, i.e. "the neighbourhood of an average resident".

Use
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with numpy python -I 01_sample_cells.py [N]
Output: REPO/tmp/.cache/slope-towns/cells_all.parquet, draws_N<N>.parquet
  A second argument (a file of 'pref,city' lines) limits the draws to those cities (used for the N=160 rerun of the top).
"""
import sys
from pathlib import Path

import duckdb
import numpy as np

N = int(sys.argv[1]) if len(sys.argv) > 1 else 40
ONLY = Path(sys.argv[2]).read_text().split() if len(sys.argv) > 2 else None  # optional file: one 'pref,city' per line
REPO = Path(__file__).resolve().parents[4]
CACHE = REPO / 'tmp/.cache/slope-towns'
CACHE.mkdir(parents=True, exist_ok=True)
D = '/sata_hdd_24tb/hf_data/__published'
MESH = f'{D}/estat-census-mesh-500m-2020/data/parquet/T001101.parquet'
MUNI = f'{D}/jp-admin-2026-09/data/municipalities.parquet'
EXTRA = ['熱海市', '室蘭市', '尾道市', '小樽市', '別府市', '函館市', '長崎市', '神戸市', '横浜市', '横須賀市', '呉市', '佐世保市',
         '伊東市', '逗子市', '鎌倉市', '竹原市', '宇和島市', '下関市', '北九州市', '門司区']

con = duckdb.connect()
con.execute('INSTALL spatial; LOAD spatial;')
con.execute(f"""
create table cells as
with m as (
  select KEY_CODE as code, try_cast(T001101001 as integer) as pop from '{MESH}'
), c as (
  select code, pop, cast(code as bigint) as k from m where pop > 0
)
select code, pop,
  (k // 10 // 1000000) / 1.5 + (k // 10 // 1000 % 10) / 12.0 + (k // 10 // 10 % 10) / 120.0
    + (case when k % 10 in (3, 4) then 1 / 240.0 else 0 end) + 1 / 480.0 as lat,
  (k // 10 // 10000 % 100) + 100 + (k // 10 // 100 % 10) / 8.0 + (k // 10 % 10) / 80.0
    + (case when k % 10 in (2, 4) then 1 / 160.0 else 0 end) + 1 / 320.0 as lon
from c
""")
con.execute(f"""
create table muni as
select pref, city, coalesce(ward, '') as ward, county, population, geometry::GEOMETRY as g from '{MUNI}'
""")
# city-level polygons (ward = '') and ward polygons separately
con.execute("""
create table cells_all as
select c.*, mc.pref, mc.city, coalesce(mw.ward, '') as ward
from cells c
join muni mc on mc.ward = '' and ST_Contains(mc.g, ST_Point(c.lon, c.lat))
left join muni mw on mw.ward <> '' and mw.city = mc.city and mw.pref = mc.pref and ST_Contains(mw.g, ST_Point(c.lon, c.lat))
""")
con.execute(f"copy cells_all to '{CACHE}/cells_all.parquet'")
tot = con.execute('select count(*), sum(pop) from cells_all').fetchall()
print('cells assigned', tot)

cities = con.execute(f"""
select pref, city, population from muni
where ward = '' and (county is null or county = '') and (population >= 100000 or city in ({",".join("'" + e + "'" for e in EXTRA)}))
order by population desc
""").fetchall()
if ONLY:
    cities = [c for c in cities if f'{c[0]},{c[1]}' in ONLY]
print('cities', len(cities))

rows = []
for pref, city, popu in cities:
    cs = con.execute('select code, pop, lat, lon, ward from cells_all where pref = ? and city = ? order by code', [pref, city]).fetchall()
    if not cs:
        print('no cells', pref, city)
        continue
    pops = np.array([c[1] for c in cs], dtype=float)
    cum = np.cumsum(pops)
    rng = np.random.default_rng(int.from_bytes((pref + city).encode(), 'little') % 2**32)
    start = rng.uniform(0, cum[-1] / N)
    picks = np.searchsorted(cum, start + np.arange(N) * cum[-1] / N, side='right')
    for draw, i in enumerate(picks):
        code, pop, lat, lon, ward = cs[i]
        rows.append((pref, city, int(popu), draw, code, pop, lat, lon, ward, float(cum[-1])))
con.execute('create table draws (pref varchar, city varchar, city_pop bigint, draw int, code varchar, pop int, lat double, lon double, ward varchar, mesh_pop double)')
con.executemany('insert into draws values (?,?,?,?,?,?,?,?,?,?)', rows)
con.execute(f"copy draws to '{CACHE}/draws_N{N}.parquet'")
print(con.execute('select count(*), count(distinct code), count(distinct city) from draws').fetchall())
print(con.execute("select city, city_pop, mesh_pop from draws where draw = 0 and city in ('長崎市','横浜市','熱海市','尾道市') ").fetchall())
