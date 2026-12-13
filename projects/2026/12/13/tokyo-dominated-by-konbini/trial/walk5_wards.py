"""The 23 wards side by side: stores, stores per km2, per 10,000 residents and per 10,000 weekday-daytime people,
what a resident finds within a 5-minute walk, how many live 400 m or more from a store, and the chain shares.

    python walk5_wards.py <out dir>   # in the directory holding chocho.duckdb, after walk5_summary.py and daypop.py

Area and residents come from the 町丁 table (cho, estat-boundary-2020, census 2020). Weekday-daytime people (11-14 h,
2019 average) come from dp (daypop.py, mlit-1km-fromto-2022-01 spread over 町丁 by area). Stores are the five
AllThePlaces chains, placed in a ward by the 町丁 that contains them. The walking figures are weighted by the
residents of each 250 m cell (w5d). Writes <out dir>/walk5_wards.csv.
"""
import sys
import duckdb

OUT = sys.argv[1]
c = duckdb.connect('chocho.duckdb')
c.sql("load spatial; set geometry_always_xy=true")
CH = {'seven_eleven_jp': 'seven', 'familymart_jp': 'familymart', 'lawson_jp': 'lawson', 'ministop_jp': 'ministop', 'daily_yamazaki_jp': 'daily'}
case = ' '.join(f"when '{k}' then '{v}'" for k, v in CH.items())
c.sql(f"""create or replace table atpw5 as select a.*, case a.sp {case} end chain, ch.ward from atp a join cho ch on ST_Contains(ch.g, a.g)
  qualify row_number() over (partition by a.sp, a.branch, ST_AsText(a.g) order by ch.key) = 1""")
c.sql(f"""copy (
  with wa as (select ward, round(sum(km2),2) km2, sum(pop) residents, round(sum(dp.dwday)) daytime from cho left join dp using(key) group by 1),
  st as (select ward, count(*) stores, {', '.join(f"count(*) filter (where chain='{v}') {v}" for v in CH.values())} from atpw5 group by 1),
  wk as (select ward,
           round(sum(n*pop)/sum(pop),1) walk5_stores_per_resident_avg,
           round(100.0*sum(pop) filter (where n>=1)/sum(pop),1) pct_residents_walk5_any,
           round(100.0*coalesce(sum(pop) filter (where d>=400),0)/sum(pop),1) pct_residents_400m_plus,
           coalesce(sum(pop) filter (where d>=400),0) residents_400m_plus
         from w5d where pop>0 group by 1)
  select ward, km2, residents, daytime, stores,
    round(stores/km2,1) stores_per_km2,
    round(10000.0*stores/residents,1) stores_per_10k_residents,
    round(10000.0*stores/daytime,1) stores_per_10k_daytime,
    walk5_stores_per_resident_avg, pct_residents_walk5_any, pct_residents_400m_plus, residents_400m_plus,
    seven, familymart, lawson, ministop, daily,
    round(100.0*seven/stores,1) pct_seven, round(100.0*familymart/stores,1) pct_familymart, round(100.0*lawson/stores,1) pct_lawson,
    round((seven*seven + familymart*familymart + lawson*lawson + ministop*ministop + daily*daily)/(stores*stores)::double, 3) hhi
  from wa join st using(ward) join wk using(ward) order by stores_per_km2 desc) to '{OUT}/walk5_wards.csv' (header)""")
cols = [d[0] for d in c.sql(f"describe select * from '{OUT}/walk5_wards.csv'").fetchall()]
print(cols)
for r in c.sql(f"select * from '{OUT}/walk5_wards.csv'").fetchall():
    print(r)
print('total stores placed', c.sql("select count(*) from atpw5").fetchall(), 'of', c.sql("select count(*) from atp").fetchall())
