"""境目の線の形 (緯度経度の折れ線) を作る。サムネイルと本編の地図で線を描くための下ごしらえ。

データ:
  /sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet (ward IS NULL の行 = 市町村単位)
  trial/out/kakei_beef_pork.json (02_kakei_beef_pork.py の出力)
方法:
  市町村の代表点 (rep_lon, rep_lat) と市町村コードを lines.py の関数に渡して、市町村を 東 / それ以外 に分ける。
  東の市町村をまとめた形の境界のうち、それ以外の市町村に接する所 (海岸線を除いた陸の境目) を線とする。
  糸魚川静岡構造線は lines.py の折れ線そのもの (市町村をまたいで通るため)。
  雑煮の混在 (M) は「それ以外」に入れる。沖縄 (定義なし) は線に関わらない。
  形は 0.004 度 (約 400 m) で簡略にした。サムネイルと日本全体の地図の用途で、拡大した地図には使わない。
出力: REPO/tmp/.cache/east-west-lines/line_geoms.geojson (線ごとの MultiLineString)、
      REPO/tmp/.cache/east-west-lines/land.geojson (陸の形、県境つきの描画用に県ごと)
使い方:
  systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=400% -- \
    uv run --no-project -q --with 'duckdb>=1.5.5' python -I trial/05_line_geoms.py
"""
import json, pathlib, sys
import duckdb

REPO = pathlib.Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
HERE = REPO / 'projects/2026/12/15/east-west-lines/trial'
sys.path.insert(0, str(HERE))
import lines as L

CACHE = REPO / 'tmp/.cache/east-west-lines'
D = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data'
TOL = 0.004

c = duckdb.connect()
c.execute('install spatial; load spatial')
c.execute(f"""create table m as
  select code5, pref_code, rep_lon, rep_lat,
         ST_MakeValid(ST_SimplifyPreserveTopology(geometry::GEOMETRY, {TOL})) g
  from '{D}/municipalities.parquet' where ward is null""")
rows = c.execute('select code5, rep_lon, rep_lat from m').fetchall()

kakei = json.loads((HERE / 'out/kakei_beef_pork.json').read_text())['by_pref']
beef = L.make_beef({k: v['ratio'] for k, v in kakei.items()})
fns = {lid: (fn or beef) for lid, _, fn, _ in L.LINES}

feats = []
for lid, name, _, _ in L.LINES:
    fn = fns[lid]
    cls = {c5: fn(lon, lat, c5) for c5, lon, lat in rows}
    c.execute('create or replace temp table cls (code5 varchar, k varchar)')
    c.executemany('insert into cls values (?, ?)', [(k, v) for k, v in cls.items() if v is not None])
    g = c.execute("""
      with e as (select ST_Union_Agg(g) g from m join cls using (code5) where k = 'E'),
           w as (select ST_Union_Agg(g) g from m join cls using (code5) where k <> 'E')
      select ST_AsGeoJSON(ST_Intersection(ST_Boundary(e.g), ST_Buffer(w.g, 0.01))) from e, w""").fetchone()[0]
    feats.append({'type': 'Feature', 'properties': {'id': lid, 'name': name}, 'geometry': json.loads(g)})
    print(lid, 'ok')

# 糸魚川静岡構造線は折れ線そのものに置き換える
for f in feats:
    if f['properties']['id'] == 'istl':
        f['geometry'] = {'type': 'LineString', 'coordinates': [list(p) for p in L.ISTL]}

(CACHE / 'line_geoms.geojson').write_text(json.dumps({'type': 'FeatureCollection', 'features': feats}))

land = c.execute("""select pref_code, ST_AsGeoJSON(ST_Union_Agg(g)) from m group by pref_code""").fetchall()
(CACHE / 'land.geojson').write_text(json.dumps({'type': 'FeatureCollection', 'features': [
    {'type': 'Feature', 'properties': {'pref': p}, 'geometry': json.loads(g)} for p, g in land]}))
print('wrote', CACHE / 'line_geoms.geojson', CACHE / 'land.geojson')
