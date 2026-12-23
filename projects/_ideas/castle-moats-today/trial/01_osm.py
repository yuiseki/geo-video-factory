"""手元の OSM の表から、33 の城 (順位に入れる 31 と、測るだけの 2) のまわりを切り出す。

再現の手順 (リポジトリの根から。実データを読む 01 は必ず上限の中で流す):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/castle-moats-today/trial/01_osm.py <planet_osm_*.parquet のあるフォルダ>
  python3 .../02_measure.py    堀を抜き出し、長さと、いまの使われ方を測る
  python3 .../03_figures.py    図を描く
  python3 .../04_rail_census.py <同じフォルダ>    1873 年の表の城と、いちばん近い線路 (上限の中で)
  python3 .../05_steps_names.py <同じフォルダ>    堀の跡の段差と名前 (上限の中で)
入力: osm-japan-src-2026-08 (2026-08-31 の日本の抽出、OpenStreetMap contributors、ODbL)
出力: tmp/.cache/castle-moats-today/osm_{line,polygon}.parquet
"""
import math
import sys
from pathlib import Path

import duckdb

from castles import C

OUT = Path(__file__).resolve().parents[4] / 'tmp/.cache/castle-moats-today'
R = 6378137


def merc(lat, lon):
    return R * math.radians(lon), R * math.asinh(math.tan(math.radians(lat)))


con = duckdb.connect()
con.execute("set memory_limit='3GB'; set threads=3")
con.execute('create table b(castle varchar, x0 double, y0 double, x1 double, y1 double)')
for n, c in C.items():
    x, y = merc(c['lat'], c['lon'])
    h = (c['half'] + 100) / math.cos(math.radians(c['lat']))
    con.execute('insert into b values (?,?,?,?,?)', [n, x - h, y - h, x + h, y + h])
cols = 'osm_id, amenity, building, highway, historic, landuse, layer, leisure, man_made, name, "natural", office, ' \
       'railway, tourism, tunnel, bridge, water, waterway, shop, tags, way'
for t in ('line', 'polygon'):
    con.execute(f"""copy (select b.castle, {cols} from '{sys.argv[1]}/planet_osm_{t}.parquet' p, b
      where p.bbox.xmax>b.x0 and p.bbox.xmin<b.x1 and p.bbox.ymax>b.y0 and p.bbox.ymin<b.y1)
      to '{OUT}/osm_{t}.parquet'""")
    print(t, con.execute(f"select count(*), count(distinct castle) from '{OUT}/osm_{t}.parquet'").fetchone())
