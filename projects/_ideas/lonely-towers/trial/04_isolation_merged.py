"""OSM と Wikidata を合わせた高い建物の一覧で、孤立の度合い (物差し A) を測り直し、周りの人口を付ける。

データ:
  - osm_bldg_heights.parquet (01 の出力、OSM 2026-08-31)
  - wikidata/wd_height30.csv (Wikidata、日本、高さ 30 m 以上、2026-12-15 取得)
  - wikidata/wd_floors15.csv (Wikidata、日本、高さが無く階数 15 以上、階数 x 3.3 m)
  - 国勢調査 2020 の 1 km メッシュ T001100 (人口)
  - jp-admin-2026-09 municipalities.parquet (市区町村名と 2020 年の人口)
方法:
  - 候補: 推定 60 m 以上 (OSM は building:part を除く)。150 m 以内に重複があれば、高いもの (同じなら Wikidata 側) を残す。
  - 物差し A: d_half = その候補の半分以上の高さの建物 (OSM と Wikidata の 30 m 以上) が、150 m より先でいちばん近くて何 km か (上限 60 km)。
  - 周りの人口: 候補が入る 1 km メッシュと、その周りの 3x3 (約 3 km 四方) の人口の和。
出力: REPO/tmp/.cache/lonely-towers/merged.parquet、trial/out/rank_merged.csv (d_half の上位 150)
使い方: systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' python -I trial/04_isolation_merged.py
"""
import duckdb
REPO = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory'
C = f'{REPO}/tmp/.cache/lonely-towers'
OUT = f'{REPO}/projects/_ideas/lonely-towers/trial/out'
MESH = '/sata_hdd_24tb/hf_data/__published/estat-census-mesh-2020/data/parquet/T001100.parquet'
M = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet'
c = duckdb.connect()
c.execute("SET memory_limit='3GB'; SET threads=2; INSTALL spatial; LOAD spatial;")
c.execute(f"""CREATE TABLE wd AS
 WITH a AS (SELECT item, itemLabel AS name, max(h) AS h, any_value(coord) coord, string_agg(DISTINCT instLabel, '/') inst, min(open) open, max(floors) floors FROM read_csv('{C}/wikidata/wd_height30.csv', all_varchar=true) GROUP BY item, itemLabel),
      b AS (SELECT item, itemLabel AS name, CAST(max(CAST(floors AS DOUBLE))*3.3 AS VARCHAR) h, any_value(coord) coord, NULL inst, min(open) open, max(floors) floors FROM read_csv('{C}/wikidata/wd_floors15.csv', all_varchar=true) GROUP BY item, itemLabel),
      u AS (SELECT * FROM a UNION ALL SELECT * FROM b)
 SELECT 'wd' src, item id, name, CAST(h AS DOUBLE) h, inst, substr(open,1,4) open, floors,
   CAST(regexp_extract(coord, 'Point\\(([-0-9.]+) ', 1) AS DOUBLE) lon, CAST(regexp_extract(coord, ' ([-0-9.]+)\\)', 1) AS DOUBLE) lat FROM u""")
c.execute(f"""CREATE TABLE os AS SELECT 'osm' src, CAST(osm_id AS VARCHAR) id, name, h_est h, building inst, start_date open, CAST(levels AS VARCHAR) floors, lon, lat, part
  FROM '{C}/osm_bldg_heights.parquet' WHERE h_est BETWEEN 30 AND 700""")
c.execute("""CREATE TABLE allt AS SELECT src,id,name,h,inst,open,floors,lon,lat, lon*111320*cos(radians(lat)) X, lat*110950 Y FROM wd WHERE h BETWEEN 30 AND 700
  UNION ALL SELECT src,id,name,h,inst,open,floors,lon,lat, lon*111320*cos(radians(lat)) X, lat*110950 Y FROM os""")
c.execute("""CREATE TABLE cand0 AS SELECT * FROM allt WHERE h >= 60 AND NOT (src='osm' AND id IN (SELECT id FROM os WHERE part IS NOT NULL))""")
c.execute("""CREATE TABLE cand AS SELECT a.* FROM cand0 a WHERE NOT EXISTS (SELECT 1 FROM cand0 b WHERE b.id<>a.id
  AND abs(b.X-a.X)<150 AND abs(b.Y-a.Y)<150 AND (b.X-a.X)^2+(b.Y-a.Y)^2<150^2
  AND (b.h>a.h OR (b.h=a.h AND (b.src>a.src OR (b.src=a.src AND b.id<a.id)))))""")
c.execute("""CREATE TABLE da AS SELECT a.id, min(sqrt((b.X-a.X)^2+(b.Y-a.Y)^2)) d FROM cand a JOIN allt b ON b.h >= a.h/2
  AND abs(b.X-a.X)<60000 AND abs(b.Y-a.Y)<60000 AND (b.X-a.X)^2+(b.Y-a.Y)^2 > 150^2 GROUP BY a.id""")
# 1 km メッシュ (8 桁)
c.execute(f"""CREATE TABLE mesh AS SELECT CAST(KEY_CODE AS BIGINT) k, TRY_CAST(T001100001 AS DOUBLE) pop FROM '{MESH}'""")
def code_sql(lon, lat):
    return f"""(CAST(floor({lat}*1.5) AS BIGINT)*1000000 + (CAST(floor({lon}) AS BIGINT)-100)*10000
      + CAST(floor(({lat}*1.5 - floor({lat}*1.5))*8) AS BIGINT)*1000 + CAST(floor(({lon}-floor({lon}))*8) AS BIGINT)*100
      + CAST(floor(({lat}*1.5*8 - floor({lat}*1.5*8))*10) AS BIGINT)*10 + CAST(floor(({lon}*8 - floor({lon}*8))*10) AS BIGINT))"""
c.execute(f"""CREATE TABLE pp AS SELECT a.id, sum(m.pop) FILTER (dx=0 AND dy=0) pop1, sum(m.pop) pop9 FROM cand a,
  range(-1,2) t1(dx), range(-1,2) t2(dy) LEFT JOIN mesh m ON m.k = {code_sql('(a.lon + dx/80.0)', '(a.lat + dy/120.0)')}
  GROUP BY a.id""")
c.execute(f"CREATE TABLE m AS SELECT pref, city, ward, population, geometry FROM '{M}' WHERE ward IS NULL OR ward=''")
c.execute(f"""COPY (SELECT cand.src, cand.id, cand.name, round(cand.h,1) h, cand.inst, cand.open, cand.floors, round(cand.lon,5) lon, round(cand.lat,5) lat,
   round(coalesce(da.d, 60000)/1000, 2) d_half_km, pp.pop1, pp.pop9, m.pref, m.city, m.population city_pop
  FROM cand LEFT JOIN da USING (id) LEFT JOIN pp USING (id) LEFT JOIN m ON ST_Contains(m.geometry, ST_Point(cand.lon, cand.lat)))
  TO '{C}/merged.parquet' (FORMAT parquet)""")
c.execute(f"COPY (SELECT row_number() OVER (ORDER BY d_half_km DESC, h DESC) rk, * FROM '{C}/merged.parquet' ORDER BY d_half_km DESC, h DESC LIMIT 150) TO '{OUT}/rank_merged.csv' (HEADER)")
print(c.execute(f"SELECT count(*), count(*) FILTER (src='wd') FROM '{C}/merged.parquet'").fetchall())
# 物差しの検算: 既知の都心は d_half が小さいはず
print(c.execute(f"SELECT name,h,d_half_km FROM '{C}/merged.parquet' WHERE name IN ('東京スカイツリー','横浜ランドマークタワー','あべのハルカス','群馬県庁舎')").fetchall())
