"""若いマス (平均年齢、20 代割合、0-14 歳割合の上位) に何があるかを OSM の多角形で調べる。

データ
- REPO/tmp/.cache/youngest-town/mesh_age_assigned.parquet (02_rankings.py の出力)
- OSM 日本抽出 2026-08-31 planet_osm_polygon (EPSG:3857)
方法
- 候補: 人口 300 以上で平均年齢 27 歳未満、人口 300 以上で 20-29 歳 45% 以上、人口 1000 以上で 0-14 歳 34% 以上。
- マスの範囲 (緯度 1/120 度 × 経度 1/80 度) と交わる多角形のうち、大学・高専・学校・寮・軍用地・自衛隊・
  住宅地 (名前つき) などを、マスの中の面積が大きい順に 4 件まで並べる。OSM は数には使わず、名前の手掛かりだけに使う。
- 出力: REPO/tmp/.cache/youngest-town/young_mesh_osm.csv と標準出力

使い方
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I trial/03_identify_meshes.py
"""
import pathlib

import duckdb

REPO = pathlib.Path(__file__).resolve().parents[4]
C = REPO / "tmp/.cache/youngest-town"
OSM = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_polygon.parquet"
con = duckdb.connect()
con.execute("install spatial; load spatial;")
con.execute(f"""
create table cand as
select *, (a00+a01+a02)/age_sum kids, (a04+a05)/age_sum tw,
  (code//1000000)/1.5 + (code//1000%10)/12.0 + (code//10%10)/120.0 lat0,
  (code//10000%100) + 100 + (code//100%10)/8.0 + (code%10)/80.0 lon0
from '{C}/mesh_age_assigned.parquet'
where flag='0' and ((age_sum>=300 and mean_age<27) or (age_sum>=300 and (a04+a05)/age_sum>=0.45)
   or (age_sum>=1000 and (a00+a01+a02)/age_sum>=0.34))
""")
con.execute("""
create table cand2 as select *, st_transform(st_makeenvelope(lon0, lat0, lon0+1/80.0, lat0+1/120.0),
  'EPSG:4326','EPSG:3857', always_xy := true) cell from cand
""")
con.execute(f"""
create table hits as
select c.code, o.name, coalesce(o.amenity, o.military, o.landuse, o.building, o.leisure) kind,
  st_area(st_intersection(o.way, c.cell)) a
from cand2 c join '{OSM}' o
  on o.bbox.xmin <= st_xmax(c.cell) and o.bbox.xmax >= st_xmin(c.cell)
 and o.bbox.ymin <= st_ymax(c.cell) and o.bbox.ymax >= st_ymin(c.cell)
where o.name is not null and (o.amenity in ('university','college','school','kindergarten')
  or o.military is not null or o.landuse in ('military','residential')
  or o.building in ('dormitory','university','school','college','military','barracks')
  or o.tags like '%dormitory%' or o.tags like '%自衛隊%')
  and st_intersects(o.way, c.cell)
""")
con.execute("""
create table out as select c.code, c.pref, c.muni, round(c.lat0+1/240.0,4) lat, round(c.lon0+1/160.0,4) lon,
  c.age_sum, c.mean_age, round(c.kids*100,1) kids_pct, round(c.tw*100,1) twenties_pct,
  string_agg(h.name || '(' || h.kind || ')', ' / ' order by h.a desc) filter (where h.rk<=4) osm
from cand c left join (select *, row_number() over (partition by code order by a desc) rk from hits) h using (code)
group by all order by mean_age
""")
con.execute(f"copy out to '{C}/young_mesh_osm.csv'")
for r in con.execute("select * from out").fetchall():
    print(r)
