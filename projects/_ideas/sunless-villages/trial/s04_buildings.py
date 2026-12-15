"""OSM の建物 (building タグのある面) の中心を、緯度経度と 1 km メッシュコード付きで取り出す。

データ: OSM 日本抽出 2026-08-31 (osm-japan-src-2026-08, planet_osm_polygon, EPSG:3857, bbox 列)。
方法: bbox の中心を建物の位置とし、3857 から緯度経度へ戻し、1 km メッシュ (8 桁) と 250 m メッシュ (10 桁) のコードを付ける。
      面積 way_area (3857 の m^2) も残す (小屋や物置を外す判断に使う)。building=no は除く。
出力: REPO/tmp/.cache/sunless-villages/buildings.parquet (lat, lon, m1, building, area)
使い方: ... uv run --no-project --with 'duckdb>=1.5.5' python -I s04_buildings.py
"""
import duckdb
O = '/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_polygon.parquet'
OUT = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory/tmp/.cache/sunless-villages/buildings.parquet'
c = duckdb.connect(); c.execute("set memory_limit='3GB'; set threads=2")
c.execute(f"""
copy (
 with b as (
  select building, way_area area,
    degrees(2*atan(exp(((bbox.ymin+bbox.ymax)/2)/6378137.0)) - pi()/2) lat,
    ((bbox.xmin+bbox.xmax)/2)/6378137.0*180/pi() lon
  from '{O}' where building is not null and building <> 'no')
 select lat, lon, building, area,
   (floor(lat*1.5)::bigint*1000000 + (floor(lon)::bigint-100)*10000
    + floor((lat*1.5 - floor(lat*1.5))*8)::bigint*1000 + floor((lon-floor(lon))*8)::bigint*100
    + floor((lat*12 - floor(lat*12))*10)::bigint*10 + floor((lon*8 - floor(lon*8))*10)::bigint) m1
 from b
) to '{OUT}' (format parquet)""")
print(c.execute(f"select count(*), count(distinct m1) from '{OUT}'").fetchall())
print(c.execute(f"select building, count(*) n from '{OUT}' group by 1 order by n desc limit 12").fetchall())
