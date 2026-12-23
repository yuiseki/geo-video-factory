"""消えた湖の企画: 手元の OSM から、昔の湖の形に重なる水面、土地利用、名前を切り出す。

再現の手順 (リポジトリの根から、順に。どれも
 systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- で囲む):
  0. 次の物を tmp/.cache/vanished-lakes/ に置く
     codh/lake_point.geojson、codh/lake_polygon.geojson
       「江戸末期湖沼データセット」(ROIS-DS 人文学オープンデータ共同利用センター、CC BY 4.0、doi:10.20676/00000467)
     docs/menseki2026.txt
       国土地理院「令和8年全国都道府県市区町村別面積調 (7月1日時点)」の PDF を pdftotext -layout で文字にした物
  1. python3 01_extract.py      OSM (2026-08-31、ODbL) から切り出す
  2. python3 02_rank.py         昔の面積の順の表と、消えた、小さくなった、残ったの数
  3. python3 03_today.py        跡地の土地利用、人口、標高、名前
  4. python3 04_refill.py       いまの標高で水を戻す
  5. python3 05_figures.py      確認用の PNG
"""
import os
from pathlib import Path
import duckdb, geopandas as gpd

REPO = Path(__file__).resolve().parents[4]
W = REPO / 'tmp/.cache/vanished-lakes'
OSM = Path(os.environ.get('OSM_PARQUET', '../../hf_data/__published/osm-japan-src-2026-08/data/parquet'))
if not OSM.is_absolute():
    OSM = REPO / OSM

p = gpd.read_file(W / 'codh/lake_polygon.geojson')
p['km2'] = p.to_crs('+proj=aea +lat_1=30 +lat_2=43 +lat_0=36 +lon_0=137').area / 1e6
# OSM の parquet の座標は Web メルカトル (EPSG:3857)
b = p[(p.km2 >= 0.5) & (p.id != '25003')].copy()  # 琵琶湖は変化を見ないので除く
con = duckdb.connect()
con.execute("set memory_limit='3GB'; set threads=2; install spatial; load spatial;")
con.execute('create table bb(x0 double,y0 double,x1 double,y1 double)')
con.executemany('insert into bb values (?,?,?,?)', b.to_crs(3857).bounds.values.tolist())
hit = 'exists (select 1 from bb where bbox.xmax>=x0-{m} and bbox.xmin<=x1+{m} and bbox.ymax>=y0-{m} and bbox.ymin<=y1+{m})'

con.execute(f"""copy (select osm_id,name,"natural",water,waterway,landuse,leisure,aeroway,amenity,wetland,st_aswkb(way) way,
   bbox.xmin x0,bbox.ymin y0,bbox.xmax x1,bbox.ymax y1
   from '{OSM}/planet_osm_polygon.parquet'
   where ("natural" in ('water','wetland') or landuse is not null or leisure in ('golf_course','park','nature_reserve') or aeroway is not null
      or amenity in ('school','university','college') or waterway='riverbank') and {hit.format(m=0)})
   to '{W}/osm/poly.parquet' (format parquet)""")
con.execute(f"""copy (select osm_id,name,railway,amenity,place,highway,bbox.xmin x,bbox.ymin y
   from '{OSM}/planet_osm_point.parquet'
   where name is not null and (railway in ('station','halt') or amenity in ('school') or place is not null or highway='bus_stop') and {hit.format(m=2500)})
   to '{W}/osm/point.parquet' (format parquet)""")
for f in ('poly', 'point'):
    print(f, con.execute(f"select count(*) from '{W}/osm/{f}.parquet'").fetchone())
