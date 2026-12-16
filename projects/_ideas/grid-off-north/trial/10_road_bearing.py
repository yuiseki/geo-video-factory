"""旭川の永山の碁盤の目 (頂 49.3 度) が、北見道路 (いまの国道 39 号) の向きに合うかを確かめる。

方法: 北緯 43.79〜43.83、東経 142.40〜142.48 の枠で、ref の付いた trunk、primary、secondary の線を枠で切り、
      区間ごとの向き (真北から時計回り、180 度で折り返し、1 度単位) ごとに長さを足す。
使い方 (リポジトリの根から):
  systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with shapely python -I projects/_ideas/grid-off-north/trial/10_road_bearing.py
結果 (2026-12-16): 国道 39 号と 333 号の重複区間 ('39;333') は 49 度に 6,015 m、50 度に 1,562 m、48 度に 1,092 m。
                   道道 761 号も 49 度に 6,540 m。
"""
import collections
import math
import duckdb
from shapely import wkt

P = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet"
LAT0 = 43.81


def merc(lon, lat):
    return lon * math.pi / 180 * 6378137, math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * 6378137


x1, y1 = merc(142.40, 43.79)
x2, y2 = merc(142.48, 43.83)
c = duckdb.connect()
c.execute("load spatial")
rows = c.execute(f"""
  select ref, ST_AsText(ST_Intersection(way::GEOMETRY, ST_MakeEnvelope({x1},{y1},{x2},{y2})))
  from '{P}' where highway in ('trunk','primary','secondary') and ref is not null
    and bbox.xmax>{x1} and bbox.xmin<{x2} and bbox.ymax>{y1} and bbox.ymin<{y2}""").fetchall()
s = collections.defaultdict(float)
k = math.cos(math.radians(LAT0))
for ref, t in rows:
    g = wkt.loads(t)
    for ln in getattr(g, "geoms", [g]):
        if ln.is_empty or ln.geom_type != "LineString":
            continue
        cs = list(ln.coords)
        for (xa, ya), (xb, yb) in zip(cs, cs[1:]):
            s[(ref, round(math.degrees(math.atan2(xb - xa, yb - ya)) % 180))] += math.hypot(xb - xa, yb - ya) * k
for key, v in sorted(s.items(), key=lambda t: -t[1])[:10]:
    print(key, round(v), "m")
