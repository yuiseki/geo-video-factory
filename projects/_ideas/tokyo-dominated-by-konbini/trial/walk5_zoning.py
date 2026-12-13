"""Konbini by zoning: does the 第一種低層住居専用地域 (where an ordinary konbini cannot be built) explain the deserts?

    python walk5_zoning.py <youto.parquet> <out dir>   # in the directory holding chocho.duckdb, after walk5_summary.py

Each 250 m cell takes the zoning (用途地域, mlit-toshi-keikaku-jp fy2025, CC BY 4.0) at its centre. For each zone: the
cells, the residents, the median stores within a 5-minute walk, and the share of residents living 400 m or more in a
straight line from the nearest store. Writes <out dir>/walk5_zoning.csv.
"""
import sys
import duckdb

Y, OUT = sys.argv[1:3]
c = duckdb.connect('chocho.duckdb')
c.sql("load spatial; set geometry_always_xy=true")
c.sql(f"""create or replace table yt as select YoutoName zone, ST_Transform(geometry,'EPSG:6668','EPSG:4326') g
  from '{Y}' where Citycode between '13101' and '13123'""")
c.sql("""create or replace table w5z as select w.*, coalesce(y.zone, '(用途地域なし)') zone from w5d w
  left join yt y on ST_Contains(y.g, ST_Point(w.lon, w.lat))
  qualify row_number() over (partition by w.key order by y.zone) = 1""")
c.sql(f"""copy (select zone, count(*) cells, sum(pop) residents, median(n) median_stores_walk5, round(avg(n),1) mean_stores_walk5,
  round(100.0*sum(pop) filter (where d>=400)/nullif(sum(pop),0),1) pct_residents_400m_plus,
  sum(pop) filter (where d>=400) residents_400m_plus
  from w5z group by 1 order by residents desc) to '{OUT}/walk5_zoning.csv' (header)""")
for r in c.sql(f"select * from '{OUT}/walk5_zoning.csv'").fetchall():
    print(r)
print('share of all 400m+ residents in 第１種低層:', c.sql("select round(100.0*sum(pop) filter (where zone like '第１種低層%' and d>=400)/sum(pop) filter (where d>=400),1) from w5z").fetchall())
