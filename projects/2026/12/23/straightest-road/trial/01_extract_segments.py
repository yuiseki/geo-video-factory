"""日本の道路と鉄道の線を、まっすぐな部分の「区間 (segment)」に分けて書き出す。

データ:
  OSM 日本の抽出 2026-08-31 (osm2pgsql、EPSG:3857)
  /sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet

方法:
  1. highway (歩道・階段など人だけの道と計画中を除く) と railway (rail, narrow_gauge, light_rail) の way を読む。
  2. 各 way を Douglas-Peucker で単純化する (許容は実距離 3 m。3857 では 3 / cos(緯度) 単位)。
     まっすぐな部分は 1 本の長い区間になる。
  3. 単純化した線の頂点の対を区間として、実距離 80 m 以上のものだけを残す。
  実距離は 3857 の長さに cos(緯度) を掛けて求める (区間の中点の緯度)。

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I 01_extract_segments.py
出力: REPO/tmp/.cache/straightest-road/segments.parquet
"""
import pathlib
import duckdb

REPO = pathlib.Path(__file__).resolve().parents[6]
OUT = REPO / "tmp/.cache/straightest-road"
OUT.mkdir(parents=True, exist_ok=True)
P = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet"

con = duckdb.connect()
con.execute("load spatial")
con.execute("set memory_limit='3GB'; set threads=2; set preserve_insertion_order=false")
con.execute(f"set temp_directory='{OUT}/duck_tmp'")

EXCL = "('footway','path','steps','cycleway','pedestrian','corridor','proposed','construction','elevator','bridleway','platform','services','rest_area','raceway','abandoned','bus_stop','via_ferrata','emergency_bay','planned')"
q = f"""
copy (
with src as (
  select osm_id, highway, railway, ref, name,
         json_extract_string(tags, '$.service') as service,
         json_extract_string(tags, '$.nat_name') as nat_name,
         case when highway is not null then 'road' else 'rail' end as kind,
         way,
         cos(radians(degrees(2*atan(exp(((bbox.ymin+bbox.ymax)/2)/6378137.0)) - pi()/2))) as k
  from '{P}'
  where (highway is not null and highway not in {EXCL})
     or (highway is null and railway in ('rail','narrow_gauge','light_rail'))
), simp as (
  select * exclude (way), ST_Simplify(way::GEOMETRY, 3.0/k) as g from src
), pts as (
  select * exclude (g), ST_NPoints(g) as n, g from simp where ST_GeometryType(g)='LINESTRING'
), idx as (
  select *, unnest(range(1, n)) as i from pts
), segs as (
  select osm_id, highway, railway, ref, name, service, nat_name, kind, k,
         ST_X(ST_PointN(g, i::INTEGER)) as x1, ST_Y(ST_PointN(g, i::INTEGER)) as y1,
         ST_X(ST_PointN(g, (i+1)::INTEGER)) as x2, ST_Y(ST_PointN(g, (i+1)::INTEGER)) as y2
  from idx
)
select *, sqrt((x2-x1)^2+(y2-y1)^2)*k as len_m from segs
where sqrt((x2-x1)^2+(y2-y1)^2)*k >= 80
) to '{OUT}/segments.parquet' (format parquet)
"""
con.execute(q)
print(con.execute(f"select kind, count(*), sum(len_m)/1000 from '{OUT}/segments.parquet' group by 1").fetchall())
