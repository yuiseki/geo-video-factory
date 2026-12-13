"""Where is the fiercest konbini battle in the 23 wards?

    python walk5_battle.py <out dir> <OSM parquet dir> <S12 NumberOfPassengers.geojson (UTF-8)>   # in the directory holding chocho.duckdb, after walk5_wards.py (table atpw5)

Stores: the five AllThePlaces chains in the 23 wards (atpw5). Three measures:
  1. rival pairs: two stores of different chains closest to each other (face-offs across a street)
  2. battle spots: the circle of radius R around a store holding the most stores, all three big chains present;
     spots are kept greedily, best first, at least 2R apart
  3. same-chain pairs: two stores of the same chain closest to each other (dominance, or cannibalisation)
Pairs inside one OSM building polygon are marked (floors of one tower, not a face-off across a street).
Each spot gets the station group (S12, FY2024, all operators summed) nearest its centre within 400 m, to find
small stations with big battles. Where several stations are near (浅草, 円山町 by 渋谷), the nearest group may be
a minor line: read that list only where one station serves the place.
Writes <out dir>/walk5_battle.md and <out dir>/walk5_battle_spots.csv.
"""
import sys
import duckdb

OUT, OSM, S12 = sys.argv[1:4]
c = duckdb.connect('chocho.duckdb')
c.sql("load spatial; set geometry_always_xy=true")
JA = {'seven': 'セブン-イレブン', 'familymart': 'ファミリーマート', 'lawson': 'ローソン', 'ministop': 'ミニストップ', 'daily': 'デイリーヤマザキ'}
c.sql("""create or replace temp table s as select row_number() over () id, chain, branch, ward, ST_X(g) lon, ST_Y(g) lat,
  ST_Transform(g,'EPSG:4326','EPSG:6677') g, g g4 from atpw5""")
c.sql("""create or replace temp table s as select s.*, ch.name cho from s left join cho ch on ST_Contains(ch.g, s.g4)
  qualify row_number() over (partition by s.id order by ch.name) = 1""")
c.sql(f"""create or replace temp table bld as select osm_id bid, ST_Transform(ST_MakeValid(way),'EPSG:3857','EPSG:6677') g
  from '{OSM}/planet_osm_polygon.parquet' where building is not null and way_area > 0""")
c.sql("""create or replace temp table s as select s.*, b.bid from s left join bld b on ST_Contains(b.g, s.g)
  qualify row_number() over (partition by s.id order by ST_Area(b.g)) = 1""")
c.sql(f"""create or replace temp table rd as select grp, any_value(name) name, sum(riders) riders,
  ST_Transform(ST_Centroid(ST_Union_Agg(geom)),'EPSG:4326','EPSG:6677') g
  from (select S12_001g grp, S12_001 name, S12_061::bigint riders, geom from ST_Read('{S12}') where S12_061::bigint > 0) group by 1""")
md = ['# 一番壮絶なコンビニの出店バトル (walk5_battle.py の出力)', '',
      f'店は AllThePlaces の 5 チェーン、23 区で {c.sql("select count(*) from s").fetchall()[0][0]} 店。', '']

pairs = c.sql("""select a.ward, a.cho, a.chain ca, a.branch ba, b.chain cb, b.branch bb, round(ST_Distance(a.g,b.g)) d, a.chain=b.chain same, coalesce(a.bid=b.bid,false) samebld
  from s a join s b on a.id<b.id and ST_DWithin(a.g,b.g,100)""").df()
for same, title in [(False, 'ライバル同士が一番近い組 (違うチェーン)'), (True, '同じチェーン同士が一番近い組')]:
    p = pairs[pairs.same == same].sort_values('d')
    q = p[~p.samebld]
    md += [f'## {title}', '',
           f'- 10 m 以内 {int((p.d <= 10).sum())} 組、30 m 以内 {int((p.d <= 30).sum())} 組、50 m 以内 {int((p.d <= 50).sum())} 組。'
           f'そのうち同じ建物 (OSM) の中の組は 50 m 以内で {int((p.samebld & (p.d <= 50)).sum())} 組。', '',
           '別の建物の組 (道をはさんだにらみ合い):', '']
    md += [f'- {r.ward}{r.cho}: {JA[r.ca]} {r.ba} と {JA[r.cb]} {r.bb}、{r.d:.0f} m' for r in q.head(15).itertuples()]
    md += ['', '同じ建物の中の組:', '']
    md += [f'- {r.ward}{r.cho}: {JA[r.ca]} {r.ba} と {JA[r.cb]} {r.bb}、{r.d:.0f} m' for r in p[p.samebld].head(8).itertuples()]
    md += ['']

for R in [100, 150]:
    sp = c.sql(f"""select a.id, a.ward, a.cho, a.lon, a.lat, count(*) n,
        count(*) filter (where b.chain='seven') seven, count(*) filter (where b.chain='familymart') familymart,
        count(*) filter (where b.chain='lawson') lawson, count(*) filter (where b.chain in ('ministop','daily')) other,
        count(distinct b.chain) chains, a.g
      from s a join s b on ST_DWithin(a.g,b.g,{R}) group by a.id, a.ward, a.cho, a.lon, a.lat, a.g
      having seven>0 and familymart>0 and lawson>0 order by n desc, chains desc""").df()
    keep = []
    for r in sp.itertuples():
        if all(((r.lon - k.lon) * 91000) ** 2 + ((r.lat - k.lat) * 111000) ** 2 > (2 * R) ** 2 for k in keep):
            keep.append(r)
        if len(keep) == 40:
            break
    for i, r in enumerate(keep):
        name, riders, d = c.sql(f"""select name, riders, ST_Distance(g, ST_Transform(ST_Point({r.lon},{r.lat}),'EPSG:4326','EPSG:6677')) d
          from rd order by d limit 1""").fetchall()[0]
        keep[i] = (r, name, riders) if d <= 400 else (r, None, None)
    md += [f'## 半径 {R} m に一番多くの店がひしめく所 (3 大チェーンがそろう、{2 * R} m 以上離れた所を多い順)', '',
           f'- 3 大チェーンがそろう半径 {R} m の円を持つ店は {len(sp)} 店。', '']
    def ln(r, st, ri):
        return (f'- {r.ward}{r.cho}: {r.n} 店 (セブン {r.seven}、ファミマ {r.familymart}、ローソン {r.lawson}、ほか {r.other})、'
                + (f'{st}駅 (1 日の乗降 {ri:,} 人)' if st else '駅から 400 m 以上') + f'、中心 {r.lat:.5f},{r.lon:.5f}')
    md += [ln(*k) for k in keep[:20]]
    small = sorted([k for k in keep if k[2] and k[0].n >= 5], key=lambda k: k[2] / k[0].n)
    md += ['', f'### 乗降の少ない駅なのに半径 {R} m に店が多い所 (5 店以上、乗降客数を店の数で割った値の小さい順)', '']
    md += [ln(*k) for k in small[:10]]
    md += ['']
    if R == 100:
        import pandas as pd
        pd.DataFrame([dict(k[0]._asdict(), station=k[1], riders=k[2]) for k in keep]).drop(columns=['Index', 'g']).to_csv(f'{OUT}/walk5_battle_spots.csv', index=False)
open(f'{OUT}/walk5_battle.md', 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print('\n'.join(md))
