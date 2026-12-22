"""Extract OSM highways in the Hakone Ekiden corridor (Otemachi to Lake Ashi).

データ: OSM 日本抽出 2026-08-31 (osm2pgsql, EPSG:3857) planet_osm_line.parquet
方法: bbox (lon 138.98-139.80, lat 35.17-35.71) にかかる highway の線を、
      motorway/trunk/primary/secondary/tertiary/unclassified/residential (+_link) に絞り、
      EPSG:4326 の WKB で REPO/tmp/.cache/hakone-ekiden-terrain/roads.parquet に書く。
      あわせて名前に「駅伝」を含む線 (route relation が入っていれば) を一覧する。
使い方: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with 'duckdb>=1.5.5' python -I extract_roads.py
"""
import duckdb, math
SRC = '/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet'
from pathlib import Path
OUT = str(next(p for p in Path(__file__).resolve().parents if (p / 'AGENTS.md').exists())) + '/tmp/.cache/hakone-ekiden-terrain/roads.parquet'
def merc(lon, lat):
    x = lon * 20037508.34 / 180
    y = math.log(math.tan((90 + lat) * math.pi / 360)) * 6378137
    return x, y
x0, y0 = merc(138.98, 35.17); x1, y1 = merc(139.80, 35.71)
c = duckdb.connect(); c.execute("install spatial; load spatial; set memory_limit='3GB'; set threads=2")
c.execute(f"""
copy (select osm_id, highway, name, ref, oneway, tunnel, bridge, toll, (tags like '%"motorroad": "yes"%') as motorroad, layer,
   ST_AsWKB(ST_Transform(way, 'EPSG:3857', 'EPSG:4326', always_xy := true)) as geom
 from '{SRC}'
 where bbox.xmax >= {x0} and bbox.xmin <= {x1} and bbox.ymax >= {y0} and bbox.ymin <= {y1}
   and highway in ('motorway','trunk','primary','secondary','tertiary','unclassified','residential',
                   'motorway_link','trunk_link','primary_link','secondary_link','tertiary_link','living_street')
) to '{OUT}' (format parquet)""")
print(c.execute(f"select highway, count(*) from '{OUT}' group by 1 order by 2 desc").fetchall())
print(c.execute(f"""select osm_id, name, route, left(tags,200) from '{SRC}'
 where bbox.xmax >= {x0} and bbox.xmin <= {x1} and bbox.ymax >= {y0} and bbox.ymin <= {y1}
   and (name like '%駅伝%' or tags like '%駅伝%') limit 20""").fetchall())
