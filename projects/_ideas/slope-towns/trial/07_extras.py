"""Side looks at the N=160 run: wards, the steepest cells, steps vs footways, and 函館's 西部地区.

Data
- draws_N160.parquet, cellstats_N160_s20.parquet, cells_all.parquet (01-03)

Method
- Wards: the same mean-over-draws estimator, restricted to the draws in each ward (designated cities only;
  a ward gets about 160 x its population share draws, so small wards are rough).
- Steepest cells: distinct drawn cells with >= 500 m of car road, by share of car road >= 10 %.
- Steps vs footways: per city, metres of highway=steps and of footway/path per drawn cell. If steps are
  high only where footways are also heavily mapped, the steps lead is a mapping effect.
- 函館 西部地区: population of the cells in the box lon 140.700-140.725, lat 41.755-41.775 (元町, 末広町,
  弥生町, 船見町 and their slopes) against the whole city, and its share of steep roads among the draws.

Use
  systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' --with numpy python -I 07_extras.py
"""
from pathlib import Path

import duckdb

REPO = Path(__file__).resolve().parents[4]
C = REPO / 'tmp/.cache/slope-towns'
con = duckdb.connect()
con.execute(f"create view j as select d.*, s.* exclude (code) from '{C}/draws_N160.parquet' d join '{C}/cellstats_N160_s20.parquet' s using (code)")

print('== wards (draws >= 15) ==')
for r in con.execute("""
select city, ward, count(*) n, round(100 * avg(car_ge10 / car_len), 1) sh
from j where ward <> '' and car_len >= 100 and city in ('神戸市','横浜市','北九州市','広島市','川崎市','福岡市','札幌市','大阪市','名古屋市')
group by 1, 2 having n >= 15 order by sh desc
""").fetchall():
    print(r)

print('== steepest drawn cells ==')
for r in con.execute("""
select distinct code, pref, city, ward, pop, round(lat, 4), round(lon, 4), round(car_len), round(100 * car_ge10 / car_len, 1) sh, round(100 * car_ge15 / car_len, 1) sh15, round(steps_len)
from j where car_len >= 500 order by sh desc limit 20
""").fetchall():
    print(r)

print('== steps vs footways per drawn cell ==')
for r in con.execute("""
select city, round(avg(steps_len)) steps_m, round(avg(foot_len)) foot_m, round(avg(car_len)) car_m, round(100 * avg(steps_len) / avg(foot_len + steps_len), 1) steps_pct_of_ped
from j group by 1 order by steps_m desc limit 12
""").fetchall():
    print(r)

print('== 函館 西部地区 ==')
print(con.execute(f"""
select sum(pop) filter (where lon between 140.700 and 140.725 and lat between 41.755 and 41.775) seibu, sum(pop) total
from '{C}/cells_all.parquet' where city = '函館市'
""").fetchall())
print(con.execute("""
select count(*), round(100 * avg(car_ge10 / car_len), 1) from j
where city = '函館市' and car_len >= 100 and lon between 140.700 and 140.725 and lat between 41.755 and 41.775
""").fetchall())
