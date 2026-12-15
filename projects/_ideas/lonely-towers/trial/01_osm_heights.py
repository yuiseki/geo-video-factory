"""OSM の建物 (と building:part) のうち、階数か高さのタグがあるものを全国から抜き出す。

データ: osm-japan-src-2026-08 の planet_osm_polygon.parquet (osm2pgsql、EPSG:3857、tags は JSON)。
方法: building 列か tags の building:part があり、tags に building:levels か height がある地物を取り、
      重心を経緯度に直して保存する。高さの推定 h_est = height があれば height、無ければ levels x 3.3 m。
出力: REPO/tmp/.cache/lonely-towers/osm_bldg_heights.parquet
使い方: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with 'duckdb>=1.5.5' python -I trial/01_osm_heights.py
"""
import duckdb, os
SRC = '/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_polygon.parquet'
OUT = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory/tmp/.cache/lonely-towers/osm_bldg_heights.parquet'
c = duckdb.connect()
c.execute("SET memory_limit='3GB'; SET threads=2; INSTALL spatial; LOAD spatial;")
c.execute(f"""
COPY (
  WITH t AS (
    SELECT osm_id, name, building, tags, way_area,
      json_extract_string(tags, '$."building:part"') AS part,
      TRY_CAST(regexp_extract(json_extract_string(tags, '$."building:levels"'), '^\\s*([0-9]+(\\.[0-9]+)?)', 1) AS DOUBLE) AS levels,
      TRY_CAST(regexp_extract(json_extract_string(tags, '$.height'), '^\\s*([0-9]+(\\.[0-9]+)?)', 1) AS DOUBLE) AS height,
      json_extract_string(tags, '$."name:ja"') AS name_ja,
      json_extract_string(tags, '$."start_date"') AS start_date,
      (bbox.xmin + bbox.xmax)/2 AS x, (bbox.ymin + bbox.ymax)/2 AS y
    FROM '{SRC}'
    WHERE (building IS NOT NULL OR tags LIKE '%building:part%')
      AND (tags LIKE '%building:levels%' OR tags LIKE '%"height"%')
  )
  SELECT osm_id, coalesce(name, name_ja) AS name, building, part, levels, height, start_date, way_area,
    x / 6378137.0 * 180 / pi() AS lon,
    (2 * atan(exp(y / 6378137.0)) - pi()/2) * 180 / pi() AS lat,
    coalesce(height, levels * 3.3) AS h_est
  FROM t WHERE coalesce(height, levels) IS NOT NULL
) TO '{OUT}' (FORMAT parquet)
""")
print(c.execute(f"SELECT count(*), count(*) FILTER (h_est>=60), count(*) FILTER (levels>=20) FROM '{OUT}'").fetchall())
