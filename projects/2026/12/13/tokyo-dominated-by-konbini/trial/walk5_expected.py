"""Expected stores within a 5-minute walk, and the places with far more or far fewer than expected.

    python walk5_expected.py <out dir> <S12 NumberOfPassengers.geojson (UTF-8)>   # in the directory holding chocho.duckdb, after walk5_summary.py, walk5_zoning.py and daypop.py
    (needs duckdb, pandas, statsmodels, scipy)

For each 250 m cell's walking reach (iso):
  stores   the five AllThePlaces chains inside the reach (walk5.n)
  day      weekday 11-14 h people in the reach, 2019 average (mlit-1km-fromto, 1 km mesh spread by area)
  night    flow-data people at night (timezone 1, 2019 average), spread the same way
  res      census 2020 residents of the 250 m cells whose centres lie in the reach
  dsta     straight-line distance from the cell centre to the nearest railway station (OSM)
  ride     daily passengers (S12, FY2024, all operators of a station group summed) of the station groups within 500 m
  area     area of the reach in km2 (small reaches are where the walking network misses paths)
  osm      OSM convenience stores in the reach, not in a station and not a defunct brand (any brand, for checking)
A negative binomial GLM on the logs of these (and log day squared, as stores stop growing with very large crowds) gives
the expected count mu; alpha is estimated from the Poisson fit's residuals by moments.
Cells overlap their neighbours, so the fit is descriptive: p-values are not tests. Writes <out dir>/walk5_expected.csv
(one row per cell) and <out dir>/walk5_expected.md (one row per 町丁: the cell with the largest gap).
"""
import sys
import duckdb
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats

OUT, S12 = sys.argv[1:3]
c = duckdb.connect('chocho.duckdb')
c.sql("load spatial; set geometry_always_xy=true")
c.sql("create or replace temp table mg as select wday, night, ST_Transform(g,'EPSG:4326','EPSG:6677') g from meshg")
c.sql("create or replace temp table ctr as select key, pop, ST_Transform(ST_Point(lon,lat),'EPSG:4326','EPSG:6677') g from walk5")
c.sql("create or replace temp table sta as select ST_Transform(g,'EPSG:4326','EPSG:6677') g from stations")
c.sql(f"""create or replace temp table rd as select grp, sum(riders) riders,
  ST_Transform(ST_Centroid(ST_Union_Agg(geom)),'EPSG:4326','EPSG:6677') g
  from (select S12_001g grp, S12_061::bigint riders, geom from ST_Read('{S12}') where S12_061::bigint > 0) group by 1""")
c.sql("create or replace temp table ok as select ST_Transform(g,'EPSG:4326','EPSG:6677') g from kflag where not in_station and not defunct")
d = c.sql("""
  with fl as (select i.key, sum(coalesce(m.wday,0)*ST_Area(ST_Intersection(i.g,m.g))/ST_Area(m.g)) "day",
                     sum(coalesce(m.night,0)*ST_Area(ST_Intersection(i.g,m.g))/ST_Area(m.g)) night
              from iso i join mg m on ST_Intersects(i.g,m.g) group by 1),
       rs as (select i.key, sum(t.pop) res from iso i join ctr t on ST_Contains(i.g,t.g) group by 1),
       os as (select i.key, count(*) osm from iso i join ok o on ST_Contains(i.g,o.g) group by 1),
       rd5 as (select t.key, sum(r.riders) ride from ctr t join rd r on ST_DWithin(t.g, r.g, 500) group by 1),
       ds as (select t.key, (select min(ST_Distance(t.g,s.g)) from sta s) dsta from ctr t)
  select w.key, w.ward, w.cho, w.pop, w.lon, w.lat, w.n, w.seven, w.familymart, w.lawson, w.area_km2 area, z.zone,
         coalesce(fl."day",0) "day", coalesce(fl.night,0) night, coalesce(rs.res,0) res, coalesce(os.osm,0) osm, coalesce(rd5.ride,0) ride, ds.dsta
  from w5d w join w5z z using(key) left join fl using(key) left join rs using(key) left join os using(key) left join rd5 using(key) join ds using(key)""").df()

for k in ['day', 'night', 'res', 'ride']:
    d['l' + k] = np.log1p(d[k])
d['ldsta'] = np.log(d.dsta + 50)
d['lday2'] = d.lday ** 2
d['larea'] = np.log(d.area.clip(lower=0.01))
fit = d[d.area >= 0.15].copy()  # leave the network artefacts out of the fit, score them anyway
f = 'n ~ lday + lday2 + lnight + lres + ldsta + lride + larea'
po = smf.glm(f, fit, family=sm.families.Poisson()).fit()
alpha = max(1e-3, float(np.mean(((fit.n - po.mu) ** 2 - po.mu) / po.mu ** 2)))
m = smf.glm(f, fit, family=sm.families.NegativeBinomial(alpha=alpha)).fit()
print(m.summary().tables[1])
print(f'alpha={alpha:.3f} pseudoR2={1 - m.deviance / m.null_deviance:.3f} cells={len(fit)}')
for name, g in [('night only', 'n ~ lres + larea'), ('+day', 'n ~ lday + lres + larea'), ('+day+station', 'n ~ lday + lres + ldsta + larea'),
                ('+riders', 'n ~ lday + lres + ldsta + lride + larea'), ('+day2+night', f)]:
    mm = smf.glm(g, fit, family=sm.families.NegativeBinomial(alpha=alpha)).fit()
    print(f'{name:14s} pseudoR2={1 - mm.deviance / mm.null_deviance:.3f}')

d['mu'] = m.predict(d)
r = 1 / alpha
d['p_more'] = stats.nbinom.sf(d.n - 1, r, r / (r + d.mu))   # P(at least n | mu)
d['p_fewer'] = stats.nbinom.cdf(d.n, r, r / (r + d.mu))     # P(at most n | mu)
d['gap'] = d.n - d.mu
d['artefact'] = d.area < 0.15
cols = ['key', 'ward', 'cho', 'pop', 'lon', 'lat', 'n', 'seven', 'familymart', 'lawson', 'osm', 'mu', 'gap', 'p_more', 'p_fewer',
        'day', 'night', 'res', 'ride', 'dsta', 'area', 'zone', 'artefact']
d[cols].round({'mu': 2, 'gap': 2, 'p_more': 5, 'p_fewer': 5, 'day': 0, 'night': 0, 'dsta': 0, 'area': 4}).to_csv(f'{OUT}/walk5_expected.csv', index=False)

ok = d[~d.artefact]


def per_cho(df, by, asc):
    return df.sort_values(by, ascending=asc).drop_duplicates('cho').head(15)


def line(x):
    return (f"- {x.ward}{x.cho}: 店 {x.n} (予想 {x.mu:.1f})、OSM のコンビニ {x.osm}、平日の昼 {x.day:,.0f} 人、"
            f"住む人 {x.res:,.0f} 人、{x.zone}、500 m 以内の駅の乗降 {x.ride:,.0f} 人、駅まで {x.dsta:,.0f} m")


md = ['# 徒歩 5 分圏の店の数: 予想と実際 (walk5_expected.py の出力)', '',
      f'モデル: {f} (負の二項、alpha {alpha:.3f})、擬似 R² {1 - m.deviance / m.null_deviance:.3f}、当てはめたメッシュ {len(fit)} 個 (徒歩 5 分圏が 0.15 km² 以上)。', '',
      '## 予想より多い町 (多い側の確率が一番小さい、町丁ごとに 1 メッシュ)', '']
md += [line(x) for x in per_cho(ok, 'p_more', True).itertuples()]
md += ['', '## 予想より多い町 (差の数、町丁ごとに 1 メッシュ)', '']
md += [line(x) for x in per_cho(ok, 'gap', False).itertuples()]
md += ['', '## 人が多いのに店が少ない町 (予想から足りない数、町丁ごとに 1 メッシュ)', '']
md += [line(x) for x in per_cho(ok, 'gap', True).itertuples()]
md += ['', '## 人が多いのに店が少ない町 (少ない側の確率が一番小さい、予想 5 店以上)', '']
md += [line(x) for x in per_cho(ok[ok.mu >= 5], 'p_fewer', True).itertuples()]
low = ok.zone.str.contains('低層') | ok.zone.str.startswith('(')
md += ['', '## 人が多いのに店が少なく、コンビニを建てられる用途地域の町 (低層住居専用地域と用途地域なしを除く、予想から足りない数が 4 以上、少ない側の確率の順)', '']
md += [line(x) for x in per_cho(ok[~low & (ok.gap <= -4)], 'p_fewer', True).itertuples()]
open(f'{OUT}/walk5_expected.md', 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print('\n'.join(md))
