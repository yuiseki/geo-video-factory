"""6 つの街の都市高速、水面、水路、海岸線を、手元の OSM の表と抽出から切り出す。

再現の手順 (リポジトリの根から。01 から 05 は必ず上限の中で流す):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/expressways-over-rivers/trial/01_osm.py <planet_osm_*.parquet のフォルダ> <japan-260831.osm.pbf>
  python3 .../02_measure.py      点ごとの区分と、街ごと、路線ごとの長さ (数え方は research/findings.md の 1)
  python3 .../03_checks.py <planet_osm_*.parquet のフォルダ>    文書で確かめた埋め跡、オリンピック前後、市区町村
  python3 .../04_what_if.py <planet_osm_*.parquet のフォルダ>   川の上を使わなかった場合の建物の数
  python3 .../05_map.py          6 つの街を同じ縮尺で並べた PNG と、3 つの都心の PNG
入力: osm-japan-src-2026-08 (2026-08-31 の日本の抽出、OpenStreetMap contributors、ODbL)
出力: tmp/.cache/expressways-over-rivers/{road,water,stream}.parquet、coast.geojsonseq
"""
import subprocess
import sys
from pathlib import Path

import duckdb

OUT = Path(__file__).resolve().parents[4] / 'tmp/.cache/expressways-over-rivers'
con = duckdb.connect()
con.execute("set memory_limit='3GB'; set threads=2")
L, P = f'{sys.argv[1]}/planet_osm_line.parquet', f'{sys.argv[1]}/planet_osm_polygon.parquet'
CITY = """case when name like '%首都高速%' then '東京圏' when regexp_matches(name,'阪神高速') then '大阪・神戸'
  when name like '%名古屋高速%' then '名古屋' when name like '%福岡都市高速%' then '福岡'
  when name like '%北九州都市高速%' then '北九州' when name like '%広島高速%' then '広島' end"""
con.execute(f"""create table road as select osm_id, {CITY} city, name, ref, highway, tunnel, bridge, layer, oneway, covered,
  bbox, way from '{L}' where osm_id>0 and highway='motorway' and {CITY} is not null""")
con.execute(f"copy road to '{OUT}/road.parquet'")
print(con.execute('select city,count(*) from road group by 1').fetchall())
con.execute("""create table b as select city, min(bbox.xmin)-3000 x0, min(bbox.ymin)-3000 y0, max(bbox.xmax)+3000 x1,
  max(bbox.ymax)+3000 y1 from road group by 1""")
HIT = 'p.bbox.xmax>b.x0 and p.bbox.xmin<b.x1 and p.bbox.ymax>b.y0 and p.bbox.ymin<b.y1'
con.execute(f"""copy (select b.city, osm_id, name, "natural", water, waterway, landuse, tunnel, covered, way from '{P}' p, b
  where ("natural"='water' or waterway in ('riverbank','dock','canal','river') or water is not null) and {HIT})
  to '{OUT}/water.parquet'""")
con.execute(f"""copy (select b.city, osm_id, name, waterway, tunnel, covered, layer, way from '{L}' p, b
  where waterway in ('river','canal','stream','drain','ditch') and osm_id>0 and {HIT}) to '{OUT}/stream.parquet'""")
con.execute(f"copy b to '{OUT}/bbox.csv'")
for t in ('water', 'stream'):
    print(t, con.execute(f"select city,count(*) from '{OUT}/{t}.parquet' group by 1").fetchall())
subprocess.run(['osmium', 'tags-filter', '-O', '-o', OUT / 'coast.osm.pbf', sys.argv[2], 'w/natural=coastline'], check=True)
subprocess.run(['osmium', 'export', '-O', '--geometry-types=linestring', '-f', 'geojsonseq', '-x', 'print_record_separator=false',
                '-o', OUT / 'coast.geojsonseq', OUT / 'coast.osm.pbf'], check=True)
