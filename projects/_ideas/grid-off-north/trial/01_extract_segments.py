"""日本の街路を短い区間に分け、区間ごとの向き (真北からの角度を 90 度で折り返した値) と長さを書き出す。

データ:
  OSM 日本の抽出 2026-08-31 (osm2pgsql、EPSG:3857)
  /sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet

方法:
  1. 街の中の道だけを読む: highway = primary, secondary, tertiary, unclassified, residential, living_street。
     高速道路と trunk (街の形と無関係に通す道)、service (駐車場の通路など)、track (農道と林道)、
     歩道、階段は使わない。
  2. 各 way を Douglas-Peucker で単純化する (許容は実距離 1 m)。カーブは短い区間の連なりになる。
  3. 単純化した線の頂点の対を区間とし、実距離 15 m 以上のものだけを残す (短い区間は向きの誤差が大きい)。
  4. 向き: EPSG:3857 は正角 (角度を保つ) で、経線は真北を向くので、atan2(dx, dy) が真北から時計回りの角度になる。
     碁盤の目では直交する 2 本の向きが同じ値になるよう、90 度で折り返す (ang、0 以上 90 未満)。
     直交する 2 方向の釣り合いを見るため、180 度で折り返した値 (a180) も残す。
  実距離は 3857 の長さに cos(緯度) を掛けて求める。

使い方 (リポジトリの根から):
  systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I projects/_ideas/grid-off-north/trial/01_extract_segments.py
出力: REPO/tmp/.cache/grid-off-north/segments.parquet (hw, lon, lat, a180, ang, len_m)
"""
import pathlib
import duckdb

REPO = pathlib.Path(__file__).resolve().parents[4]
OUT = REPO / "tmp/.cache/grid-off-north"
OUT.mkdir(parents=True, exist_ok=True)
P = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet"

con = duckdb.connect()
con.execute("load spatial")
con.execute("set memory_limit='5GB'; set threads=4; set preserve_insertion_order=false")
con.execute(f"set temp_directory='{OUT}/duck_tmp'")

KEEP = "('primary','secondary','tertiary','unclassified','residential','living_street')"
q = f"""
copy (
with src as (
  select highway as hw, way,
         cos(radians(degrees(2*atan(exp(((bbox.ymin+bbox.ymax)/2)/6378137.0)) - pi()/2))) as k
  from '{P}'
  where highway in {KEEP}
), simp as (
  select hw, k, ST_Simplify(way::GEOMETRY, 1.0/k) as g from src
), pts as (
  select hw, k, ST_NPoints(g) as n, g from simp where ST_GeometryType(g)='LINESTRING'
), idx as (
  select *, unnest(range(1, n)) as i from pts
), segs as (
  select hw, k,
         ST_X(ST_PointN(g, i::INTEGER)) as x1, ST_Y(ST_PointN(g, i::INTEGER)) as y1,
         ST_X(ST_PointN(g, (i+1)::INTEGER)) as x2, ST_Y(ST_PointN(g, (i+1)::INTEGER)) as y2
  from idx
)
select hw,
       ((x1+x2)/2) / 6378137.0 * 180 / pi() as lon,
       degrees(2*atan(exp(((y1+y2)/2)/6378137.0)) - pi()/2) as lat,
       (((degrees(atan2(x2-x1, y2-y1)) % 180) + 180) % 180)::FLOAT as a180,
       (((degrees(atan2(x2-x1, y2-y1)) % 90) + 90) % 90)::FLOAT as ang,
       (sqrt((x2-x1)^2+(y2-y1)^2)*k)::FLOAT as len_m
from segs
where sqrt((x2-x1)^2+(y2-y1)^2)*k >= 15
) to '{OUT}/segments.parquet' (format parquet)
"""
con.execute(q)
print(con.execute(f"select hw, count(*), round(sum(len_m)/1000) km from '{OUT}/segments.parquet' group by 1 order by 2 desc").fetchall())
