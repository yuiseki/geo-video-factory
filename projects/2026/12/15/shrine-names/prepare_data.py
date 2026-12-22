"""冒頭と本編の描画が読む材料を tmp/.cache/shrine-names/ に作る (取り直せるので commit しない)。

入力:
  - tmp/.cache/shrine-names/shrines_classified.parquet (trial/01、02 の出力)
  - OSM 日本抽出 2026-08-31 の planet_osm_line.parquet (埼玉と東京の川)
  - 都道府県境界 jp-admin-2026-09 prefectures.parquet
出力:
  - shrines_classified.csv           src, name, lat, lon, kei, area_m2 (輪郭の面積、way_area × cos(緯度)^2。点は空)
  - prefectures_japan.geojson        全国の都道府県界 (約 0.004 度で単純化、0.0008 平方度より小さい島は省く)
  - prefectures_kanto.geojson        関東の都道府県界 (約 0.0004 度で単純化)
  - saitama_rivers.geojson           埼玉と東京の川の線
  - research/data/pref_top_lineage_100m2.csv  輪郭が 100 m2 以上の社だけで数えた都道府県の 1 位と 2 位 (commit する)

使い方 (ホストの資源制限の規則に従って囲む):
  GEO_DATA_ROOT=<osm-japan-src-2026-08 と jp-admin-2026-09 を置いた場所> \\
    uv run --no-project --with 'duckdb>=1.5.5' python -I prepare_data.py
"""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "AGENTS.md").exists())
CACHE = REPO / "tmp" / ".cache" / "shrine-names"
SRC = Path(os.environ["GEO_DATA_ROOT"])
SHRINES = CACHE / "shrines_classified.parquet"
PREFS = SRC / "jp-admin-2026-09/data/prefectures.parquet"
LINES = SRC / "osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet"
AREA = "way_area * cos(radians(lat)) ^ 2"
RIVERS = ("荒川", "元荒川", "綾瀬川", "古利根川", "大落古利根川", "中川", "江戸川", "利根川")

c = duckdb.connect()
c.execute("SET memory_limit='5GB'; SET threads=4; INSTALL spatial; LOAD spatial;")


def write_geojson(path: Path, rows: list[tuple]) -> None:
    feats = [json.dumps({"type": "Feature", "properties": p, "geometry": json.loads(g)}, ensure_ascii=False) for p, g in rows]
    path.write_text('{"type":"FeatureCollection","features":[\n' + ",\n".join(feats) + "\n]}\n", encoding="utf-8")
    print(path.name, len(feats), path.stat().st_size)


c.execute(f"""COPY (SELECT src, name, round(lat, 6) AS lat, round(lon, 6) AS lon, kei,
  CASE WHEN src = 'polygon' THEN round({AREA}, 2) END AS area_m2 FROM '{SHRINES}' WHERE pref IS NOT NULL ORDER BY osm_id, src)
  TO '{CACHE}/shrines_classified.csv' (HEADER)""")

for name, tol, min_area, where in (
    ("prefectures_japan.geojson", 0.004, 0.0008, "true"),
    ("prefectures_kanto.geojson", 0.0004, 0.00001, "pref_code IN ('08','09','10','11','12','13','14','19','20')"),
):
    rows = c.execute(f"""
      WITH parts AS (SELECT pref_code, pref, UNNEST(ST_Dump(geometry::GEOMETRY)).geom AS g FROM '{PREFS}' WHERE {where}),
           s AS (SELECT pref_code, pref, ST_MakePolygon(ST_ExteriorRing(ST_SimplifyPreserveTopology(g, {tol}))) AS g FROM parts WHERE ST_Area(g) >= {min_area})
      SELECT pref_code, pref, ST_AsGeoJSON(ST_Collect(list(g))) FROM s GROUP BY ALL ORDER BY pref_code""").fetchall()
    write_geojson(CACHE / name, [({"pref_code": a, "pref": b}, g) for a, b, g in rows])


def merc(lon: float, lat: float) -> tuple[float, float]:
    return lon * 20037508.34 / 180, math.log(math.tan((90 + lat) * math.pi / 360)) * 6378137


(x0, y0), (x1, y1) = merc(138.6, 35.4), merc(140.6, 36.45)
rows = c.execute(f"""
  SELECT name, ST_AsGeoJSON(ST_Simplify(ST_Transform(way, 'EPSG:3857', 'EPSG:4326', always_xy := true), 0.0002))
  FROM '{LINES}' WHERE waterway = 'river' AND name IN {RIVERS}
    AND bbox.xmin < {x1} AND bbox.xmax > {x0} AND bbox.ymin < {y1} AND bbox.ymax > {y0} ORDER BY name, osm_id""").fetchall()
write_geojson(CACHE / "saitama_rivers.geojson", [({"name": n}, g) for n, g in rows])

c.execute(f"""COPY (
  WITH n AS (SELECT pref_code, pref, kei, count(*) AS n FROM '{SHRINES}'
             WHERE src = 'polygon' AND {AREA} >= 100 AND pref IS NOT NULL AND kei NOT IN ('名前なし', '建物の名・総称') GROUP BY ALL),
       d AS (SELECT *, sum(n) OVER (PARTITION BY pref_code) AS denom_all,
                    sum(n) FILTER (kei <> 'その他') OVER (PARTITION BY pref_code) AS denom_kei FROM n),
       r AS (SELECT *, row_number() OVER (PARTITION BY pref_code ORDER BY n DESC, kei) AS k FROM d WHERE kei <> 'その他')
  SELECT a.pref_code, a.pref, a.denom_all::INT AS denom_all, a.denom_kei::INT AS denom_kei, a.kei AS top1, a.n AS top1_n, b.kei AS top2, b.n AS top2_n
  FROM r a LEFT JOIN r b ON a.pref_code = b.pref_code AND b.k = 2 WHERE a.k = 1 ORDER BY a.pref_code
) TO '{HERE}/research/data/pref_top_lineage_100m2.csv' (HEADER)""")
