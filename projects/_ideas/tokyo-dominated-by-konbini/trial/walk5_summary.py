"""Rankings from the walking 5-minute counts (walk5_count.py): where konbini rule, by which chain, where they compete,
and where there are none. Prints the lists and writes <out dir>/walk5_summary.md (for reading only).

    python walk5_summary.py <out dir>    # in the directory holding chocho.duckdb (tables walk5, iso, cho)

Each cell is named by the 町丁 (cho, estat-boundary-2020) containing its centre. "Residents within reach" sums the
2020 census population of the 250 m cells whose centres lie inside the reach.
"""
import sys
import duckdb

OUT = sys.argv[1]
c = duckdb.connect('chocho.duckdb')
c.sql("load spatial; set geometry_always_xy=true")
c.sql("""create or replace table w5 as
  with ctr as (select key, ST_Point(lon,lat) g from walk5)   -- cho is in lon/lat
  select w.*, ch.name cho,
    (select sum(w2.pop) from walk5 w2, iso i where i.key=w.key and ST_Contains(i.g, ST_Transform(ST_Point(w2.lon,w2.lat),'EPSG:4326','EPSG:6677'))) pop_reach
  from walk5 w join ctr using(key) left join cho ch on ST_Contains(ch.g, ctr.g)
  qualify row_number() over (partition by w.key order by ch.name) = 1""")  # one 町丁 per cell where boundaries overlap
lines = []
def show(title, sql, cols):
    rows = c.sql(sql).fetchall()
    lines.append(f'## {title}\n')
    print('==', title)
    for r in rows:
        s = '- ' + '、'.join(f'{k} {v}' for k, v in zip(cols, r))
        lines.append(s); print(s)
    lines.append('')
C = 'ward, cho, n, seven, familymart, lawson, ministop, daily'
CC = ['区', '町丁', '店', 'セブン', 'ファミマ', 'ローソン', 'ミニストップ', 'デイリー']
# one row per 町丁 (its best cell), so one district does not fill a list
best = lambda order, where='true': f"select {C} from (select *, row_number() over (partition by ward, cho order by {order}) r from w5 where {where}) where r=1 order by {order} limit 15"
show('徒歩5分圏の店が一番多い町 (町丁ごとに一番多いメッシュ)', best('n desc, key'), CC)
show('住む人が多いのに店も多い町 (メッシュの人口 1,000 人以上)', best('n desc, key', 'pop>=1000'), CC)
show('住む人 1,000 人あたりの店 (徒歩5分圏に住む人 5,000 人以上)',
     f"select ward, cho, n, pop_reach, round(1000.0*n/pop_reach,2) from (select *, row_number() over (partition by ward, cho order by n/pop_reach desc) r from w5 where pop_reach>=5000) where r=1 order by 5 desc limit 15",
     ['区', '町丁', '店', '徒歩5分圏に住む人', '1000人あたり'])
for ch, name in (('seven', 'セブン-イレブン'), ('familymart', 'ファミリーマート'), ('lawson', 'ローソン')):
    show(f'{name}だけの町 (徒歩5分圏の店が全部{name}、店 3 店以上)',
         best('n desc, key', f"n>=3 and {ch}=n"), CC)
show('競争が一番激しい町 (店 12 店以上で HHI が一番低い)',
     f"select ward, cho, n, seven, familymart, lawson, ministop, daily, hhi from (select *, row_number() over (partition by ward, cho order by hhi, n desc) r from w5 where n>=12) where r=1 order by hhi, n desc limit 15",
     CC + ['HHI'])
# Deserts by straight-line distance to the nearest store: the walking reach is too small where the path data misses
# estate and tower grounds (164 cells under 0.15 km2, e.g. 芝浦四丁目 with a store 95 m away), so n=0 alone misleads.
c.sql("create or replace table w5d as select w.*, (select min(ST_Distance(s.g, ST_Transform(ST_Point(w.lon,w.lat),'EPSG:4326','EPSG:6677'))) from st5 s) d from w5 w")
show('コンビニ砂漠 (メッシュの人口 1,000 人以上で、一番近い店まで直線 400 m 以上)',
     "select ward, cho, pop, round(d) from w5d where d>=400 and pop>=1000 order by pop desc limit 15", ['区', '町丁', 'メッシュの人口', '一番近い店まで (m)'])
show('一番近い店が一番遠い町 (メッシュの人口 300 人以上)',
     "select ward, cho, pop, round(d) from w5d where pop>=300 order by d desc limit 15", ['区', '町丁', 'メッシュの人口', '一番近い店まで (m)'])
show('徒歩5分圏が小さすぎるメッシュ (0.15 km2 未満、歩ける道のデータの欠けを疑う)',
     "select ward, cho, pop, area_km2, n from w5 where area_km2<0.15 and pop>=1000 order by pop desc limit 15", ['区', '町丁', 'メッシュの人口', '徒歩5分圏 (km2)', '店'])
show('区ごとの先頭のチェーン (メッシュの数)',
     "select ward, count(*) filter (where top='seven'), count(*) filter (where top='familymart'), count(*) filter (where top='lawson'), count(*) filter (where top='tie'), count(*) filter (where n=0) from w5 group by 1 order by 1",
     ['区', 'セブン', 'ファミマ', 'ローソン', '同数', '店なし'])
tot = c.sql("select sum(pop), sum(pop) filter (where n=0), count(*) filter (where n=0 and pop>0), sum(pop) filter (where d>=400), count(*) filter (where d>=400 and pop>0) from w5d").fetchall()[0]
lines.append(f'## 全体\n\n- 23 区のメッシュに住む人 {tot[0]} 人のうち、徒歩 5 分圏に店が 1 つも無いメッシュに住む人は {tot[1]} 人 (人の住むメッシュ {tot[2]} 個、道のデータの欠けを含む)。\n- 一番近い店まで直線 400 m 以上のメッシュに住む人は {tot[3]} 人 (人の住むメッシュ {tot[4]} 個)。\n')
print(lines[-1])
open(f'{OUT}/walk5_summary.md', 'w', encoding='utf-8').write('# 徒歩 5 分圏のコンビニ (walk5_summary.py の出力)\n\n' + '\n'.join(lines))
