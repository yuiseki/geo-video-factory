"""天井を超える建物や高い建物に、OSM の建物の名前を付ける (表示用、数えるためではない)。

データ: OSM 日本抽出 2026-08-31 (planet_osm_polygon.parquet, EPSG:3857, bbox 列) と analyze.py の <prefix>_margin.parquet
方法: 高さ 30 m 以上で「天井まで 5 m 未満」か「天井超え」の建物と、高い順の上位を選び、点を含む OSM の building 多角形の name を引く。
使い方: uv run --no-project --with 'duckdb>=1.5.5' --with pandas --with pyarrow python name_lookup.py fukuoka
出力: out/<prefix>_named.csv
"""
import sys, math
from pathlib import Path
import duckdb, pandas as pd
prefix = sys.argv[1]
CACHE = Path(__file__).resolve().parents[6] / 'tmp/.cache/invisible-ceiling'
OUT = Path(__file__).parent / 'out'
d = pd.read_parquet(CACHE / f'{prefix}_margin.parquet')
d['h'] = d.top - d.zmin
sel = pd.concat([d[(d.h >= 30) & (d.margin < 5)], d[d.h >= 30].nlargest(40, 'top')]).drop_duplicates('building_id')
R = 6378137.0
sel['x'] = sel.lon.map(lambda v: math.radians(v) * R)
sel['y'] = sel.lat.map(lambda v: R * math.log(math.tan(math.pi / 4 + math.radians(v) / 2)))
con = duckdb.connect(); con.execute("LOAD spatial") if False else None
con.execute("INSTALL spatial; LOAD spatial; SET memory_limit='3GB'; SET threads=2")
con.register('pts', sel[['building_id', 'x', 'y']])
xmin, xmax, ymin, ymax = sel.x.min() - 50, sel.x.max() + 50, sel.y.min() - 50, sel.y.max() + 50
q = f"""
WITH poly AS (
  SELECT name, building, way FROM '/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_polygon.parquet'
  WHERE bbox.xmin < {xmax} AND bbox.xmax > {xmin} AND bbox.ymin < {ymax} AND bbox.ymax > {ymin} AND building IS NOT NULL AND name IS NOT NULL)
SELECT p.building_id, any_value(poly.name) AS osm_name FROM pts p JOIN poly ON ST_Contains(poly.way, ST_Point(p.x, p.y)) GROUP BY 1
"""
names = pd.DataFrame(con.execute(q).fetchall(), columns=['building_id', 'osm_name'])
out = sel.merge(names, on='building_id', how='left').sort_values('margin')
out[['building_id', 'osm_name', 'lat', 'lon', 'zmin', 'measured_height', 'top', 'ceiling', 'margin', 'surface', 'dist', 'storeys', 'usage']].round(4).to_csv(OUT / f'{prefix}_named.csv', index=False)
print(out[out.osm_name.notna()][['osm_name', 'measured_height', 'top', 'ceiling', 'margin', 'surface', 'dist']].round(1).head(60).to_string())
