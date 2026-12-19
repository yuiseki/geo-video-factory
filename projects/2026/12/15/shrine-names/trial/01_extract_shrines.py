"""OSM の日本の神社を取り出し、都道府県を付けて 1 社 1 行にする。

データ:
  - OSM 日本抽出 2026-08-31 (osm2pgsql、EPSG:3857)
    /sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_{point,polygon}.parquet
  - 都道府県境界 jp-admin-2026-09 prefectures.parquet (JGD2000、緯度経度)

方法:
  - amenity=place_of_worship かつ religion=shinto の点と面を取る。
  - 面は重心 (ST_PointOnSurface) を代表点にする。
  - 点のうち、神社の面の中に落ちるものは面と同じ神社の重複とみなして落とす。
  - 代表点を緯度経度に直し、都道府県の面と空間結合する。
  - 面の way_area (EPSG:3857 の平方メートル、緯度で膨らむ) を残す。点は NULL。
  - name が無い行も残す (名前の付いている割合を都道府県ごとに見るため)。

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I trial/01_extract_shrines.py
出力: REPO/tmp/.cache/shrine-names/shrines.parquet
"""
import os
import duckdb

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
OUT = os.path.join(REPO, "tmp/.cache/shrine-names/shrines.parquet")
P = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/"
D = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/"

c = duckdb.connect()
c.execute("SET memory_limit='3GB'; SET threads=2;")
c.execute("INSTALL spatial; LOAD spatial;")
c.execute(f"""
CREATE TABLE poly AS
SELECT osm_id, name, tags, way_area, ST_PointOnSurface(way) AS pt, way
FROM '{P}planet_osm_polygon.parquet'
WHERE amenity='place_of_worship' AND religion='shinto'
""")
c.execute(f"""
CREATE TABLE pnt AS
SELECT osm_id, name, tags, way AS pt
FROM '{P}planet_osm_point.parquet'
WHERE amenity='place_of_worship' AND religion='shinto'
""")
print("poly", c.execute("select count(*) from poly").fetchall(),
      "pnt", c.execute("select count(*) from pnt").fetchall())
c.execute("""
CREATE TABLE pnt_keep AS
SELECT p.* FROM pnt p
WHERE NOT EXISTS (SELECT 1 FROM poly g WHERE ST_Intersects(g.way, p.pt))
""")
print("pnt kept", c.execute("select count(*) from pnt_keep").fetchall())
c.execute("""
CREATE TABLE allp AS
SELECT 'polygon' AS src, osm_id, name, tags, way_area,
       ST_Transform(pt, 'EPSG:3857', 'EPSG:4326', always_xy := true) AS g FROM poly
UNION ALL
SELECT 'point', osm_id, name, tags, NULL::FLOAT,
       ST_Transform(pt, 'EPSG:3857', 'EPSG:4326', always_xy := true) FROM pnt_keep
""")
c.execute(f"""
CREATE TABLE pref AS SELECT pref_code, pref, geometry::GEOMETRY AS geom FROM '{D}prefectures.parquet'
""")
c.execute(f"""
COPY (
  SELECT a.src, a.osm_id, a.name, a.tags, a.way_area, ST_X(a.g) AS lon, ST_Y(a.g) AS lat,
         p.pref_code, p.pref
  FROM allp a LEFT JOIN pref p ON ST_Intersects(p.geom, a.g)
) TO '{OUT}' (FORMAT parquet)
""")
print(c.execute(f"select count(*), count(name), count(pref) from '{OUT}'").fetchall())
