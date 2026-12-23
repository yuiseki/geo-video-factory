"""Extract OSM railways for the two route-and-terrain ideas (Nagoya-Kyoto and Minakami-Echigo-Yuzawa).

データ: OSM 日本の抽出 2026-08-31 (osm2pgsql、EPSG:3857) planet_osm_line.parquet
方法: 2 つの範囲にかかる railway=rail の線を、名前、トンネル、橋、最高速度と一緒に EPSG:4326 の WKB で書く。
      名神高速 (highway=motorway) も、関ケ原の範囲だけ入れる。
出力: REPO/tmp/.cache/route-terrain/{sekigahara,joetsu}_lines.parquet
使い方: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with 'duckdb>=1.5.5' python -I 01_extract_rail.py
"""
import math
import pathlib

import duckdb

REPO = pathlib.Path(__file__).resolve().parents[6]
OUT = REPO / "tmp/.cache/route-terrain"
SRC = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet"
BOXES = {"sekigahara": (135.70, 34.80, 137.00, 35.50), "joetsu": (138.80, 36.70, 139.10, 37.00)}


def merc(lon, lat):
    return lon * 20037508.34 / 180, math.log(math.tan((90 + lat) * math.pi / 360)) * 6378137


c = duckdb.connect()
c.execute("install spatial; load spatial; set memory_limit='3GB'; set threads=2; set geometry_always_xy=true")
for name, (w, s, e, n) in BOXES.items():
    x0, y0 = merc(w, s)
    x1, y1 = merc(e, n)
    out = OUT / f"{name}_lines.parquet"
    c.execute(f"""
    copy (select osm_id, railway, highway, name, ref, tunnel, bridge, tags,
       ST_AsWKB(ST_Transform(way, 'EPSG:3857', 'EPSG:4326', always_xy := true)) as geom
     from '{SRC}'
     where bbox.xmax >= {x0} and bbox.xmin <= {x1} and bbox.ymax >= {y0} and bbox.ymin <= {y1}
       and (railway in ('rail') or highway = 'motorway')
    ) to '{out}' (format parquet)""")
    print(name, c.execute(f"select coalesce(railway, highway), name, count(*), round(sum(ST_Length_Spheroid(ST_GeomFromWKB(geom)))/1000,1) km from '{out}' group by 1,2 order by 4 desc limit 25").fetchall())
