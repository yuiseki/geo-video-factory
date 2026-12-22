"""Extract OSM railways (and station points) in central Tokyo for the Yamanote cliff idea.

データ: OSM 日本の抽出 2026-08-31 (osm2pgsql、EPSG:3857) planet_osm_line.parquet と planet_osm_point.parquet
方法: 山手線を含む範囲の railway=rail の線を、名前、トンネル、橋、切り通し、盛り土のタグと一緒に EPSG:4326 の WKB で書く。
      駅は railway=station の点を名前つきで書く。
注意: 公開の OSM サーバーは呼ばない。OSM の著作者表示 (ODbL) が要る。
出力: REPO/tmp/.cache/route-terrain/yamanote_{lines,stations}.parquet
使い方: systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with 'duckdb>=1.5.5' python -I 01_extract_rail.py
"""
import math
import pathlib

import duckdb

REPO = pathlib.Path(__file__).resolve().parents[4]
OUT = REPO / "tmp/.cache/route-terrain"
SRC = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet"
W, S, E, N = 139.66, 35.58, 139.82, 35.80


def merc(lon, lat):
    return lon * 20037508.34 / 180, math.log(math.tan((90 + lat) * math.pi / 360)) * 6378137


c = duckdb.connect()
c.execute("install spatial; load spatial; set memory_limit='3GB'; set threads=2; set geometry_always_xy=true")
print(c.execute(f"describe select * from '{SRC}/planet_osm_point.parquet'").fetchall()[-6:])
x0, y0 = merc(W, S)
x1, y1 = merc(E, N)
box = f"bbox.xmax >= {x0} and bbox.xmin <= {x1} and bbox.ymax >= {y0} and bbox.ymin <= {y1}"
for table, name, where in (("line", "lines", "railway = 'rail'"), ("point", "stations", "railway = 'station'")):
    extra = "tunnel, bridge, embankment, cutting," if table == "line" else ""
    out = OUT / f"yamanote_{name}.parquet"
    c.execute(f"""
    copy (select osm_id, railway, name, ref, operator, {extra} tags,
       ST_AsWKB(ST_Transform(way, 'EPSG:3857', 'EPSG:4326', always_xy := true)) as geom
     from '{SRC}/planet_osm_{table}.parquet' where {box} and {where}) to '{out}' (format parquet)""")
    print(name, c.execute(f"select count(*) from '{out}'").fetchone())
for row in c.execute(f"""select name, ref, count(*), round(sum(ST_Length_Spheroid(ST_GeomFromWKB(geom)))/1000,1) km,
    count(tunnel), count(bridge), count(embankment), count(cutting)
    from '{OUT}/yamanote_lines.parquet' group by 1,2 order by 4 desc limit 40""").fetchall():
    print(row)
