"""Count the konbini inside each cell's walking 5-minute reach (walk5_iso.py), by chain.

    python walk5_count.py <iso.jsonl> <out dir>    # in the directory holding chocho.duckdb (table atp, from atp.py)

Stores are the five AllThePlaces chains (2026-12-05 run). For each 250 m cell: the reach's area, the number of
stores, the count of each chain, the HHI of the chain shares (1 = one chain only), and the leading chain with its
share (a tie is called 'tie'). Writes <out dir>/walk5_cells.csv and walk5_cells.geojson (the reach polygons), and
keeps the table walk5 in chocho.duckdb for the summaries.
"""
import sys
import duckdb

ISO, OUT = sys.argv[1:3]
c = duckdb.connect('chocho.duckdb')
c.sql("load spatial; set geometry_always_xy=true")
CH = {'seven_eleven_jp': 'seven', 'familymart_jp': 'familymart', 'lawson_jp': 'lawson', 'ministop_jp': 'ministop', 'daily_yamazaki_jp': 'daily'}
case = ' '.join(f"when '{k}' then '{v}'" for k, v in CH.items())
c.sql(f"create or replace table st5 as select row_number() over () id, case sp {case} end chain, ST_Transform(g,'EPSG:4326','EPSG:6677') g from atp")
assert c.sql("select count(*) from st5 where chain is null").fetchall()[0][0] == 0
c.sql(f"""create or replace table iso as select key, ward, pop, lon, lat,
  ST_Transform(ST_GeomFromGeoJSON(iso::varchar),'EPSG:4326','EPSG:6677') g
  from read_json('{ISO}', columns={{key:'varchar', ward:'varchar', pop:'integer', lon:'double', lat:'double', iso:'json', error:'varchar'}})
  where error is null
  qualify row_number() over (partition by key order by ward) = 1""")  # a cell on an overlapping ward boundary was fetched twice
counts = ', '.join(f"count(s.id) filter (where s.chain='{v}') {v}" for v in CH.values())
c.sql(f"""create or replace table walk5 as
  with j as (select i.key, s.id, s.chain from iso i join st5 s on ST_Contains(i.g, s.g)),
  n as (select i.key, i.ward, i.pop, i.lon, i.lat, round(ST_Area(i.g)/1e6, 4) area_km2, count(s.id) n, {counts}
        from iso i left join j s on s.key=i.key group by all)
  select *,
    case when n>0 then round((seven*seven + familymart*familymart + lawson*lawson + ministop*ministop + daily*daily)/(n*n)::double, 3) end hhi,
    case when n=0 then null
         when greatest(seven,familymart,lawson,ministop,daily) = seven and seven > greatest(familymart,lawson,ministop,daily) then 'seven'
         when familymart > greatest(seven,lawson,ministop,daily) then 'familymart'
         when lawson > greatest(seven,familymart,ministop,daily) then 'lawson'
         when ministop > greatest(seven,familymart,lawson,daily) then 'ministop'
         when daily > greatest(seven,familymart,lawson,ministop) then 'daily'
         else 'tie' end top,
    case when n>0 then round(greatest(seven,familymart,lawson,ministop,daily)/n::double, 3) end top_share
  from n""")
c.sql(f"copy (select * from walk5 order by key) to '{OUT}/walk5_cells.csv' (header)")
c.sql(f"""copy (select w.key, w.n, w.top, w.hhi, ST_Transform(ST_SimplifyPreserveTopology(i.g, 5),'EPSG:6677','EPSG:4326') geom
  from walk5 w join iso i using(key)) to '{OUT}/walk5_cells.geojson' with (format gdal, driver 'GeoJSON')""")
print(c.sql("select count(*), sum(n), round(avg(area_km2),3), round(median(n),1), max(n) from walk5").fetchall())
print(c.sql("select top, count(*) from walk5 group by 1 order by 2 desc").fetchall())
