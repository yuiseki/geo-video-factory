"""02 の結果に市区町村名と PLATEAU (建物) の有無を付け、2 つの物差しで順位を出す。

データ: isolation.parquet、jp-admin-2026-09 の municipalities.parquet、PLATEAU カタログ (latest_datasets の bldg)。
出力: trial/out/rank_dhalf.csv、trial/out/rank_ratio.csv (上位 80)、REPO/tmp/.cache/lonely-towers/ranked.parquet
使い方: systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' python -I trial/03_rank.py
"""
import duckdb, json
REPO = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory'
C = f'{REPO}/tmp/.cache/lonely-towers'
OUT = f'{REPO}/projects/_ideas/lonely-towers/trial/out'
M = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet'
cat = json.load(open(f'{REPO}/tmp/.cache/catalogs/plateau/datasets.json'))['latest_datasets']
bl = {}
for y in cat:
    if y.get('type_en') == 'bldg':
        bl.setdefault(y['city_code'], []).append(y)
c = duckdb.connect()
c.execute("SET memory_limit='3GB'; SET threads=2; INSTALL spatial; LOAD spatial;")
cols = [r[0] for r in c.execute(f"DESCRIBE SELECT * FROM '{M}'").fetchall()]
print(cols)
code_col = next(k for k in cols if 'code' in k.lower())
c.execute(f"CREATE TABLE m AS SELECT * FROM '{M}'")
c.execute(f"""CREATE TABLE r AS SELECT i.*, m.pref, m.city, m.ward, m.{code_col} AS code FROM '{C}/isolation.parquet' i
  LEFT JOIN m ON ST_Contains(m.geometry, ST_Point(i.lon, i.lat))""")
rows = c.execute("SELECT * FROM r").fetchall(); names = [d[0] for d in c.description]
c.execute("CREATE TABLE pl (code VARCHAR, plateau BOOLEAN)")
codes = {str(r[names.index('code')])[:5] for r in rows}
c.executemany("INSERT INTO pl VALUES (?, ?)", [(k, any(k == cc or k[:2] + k[2:] == cc for cc in bl)) for k in codes])
c.execute(f"COPY (SELECT r.*, pl.plateau FROM r LEFT JOIN pl ON substr(CAST(r.code AS VARCHAR),1,5)=pl.code) TO '{C}/ranked.parquet' (FORMAT parquet)")
for key, fn in [('d_half_km', 'rank_dhalf'), ('ratio_1km', 'rank_ratio')]:
    c.execute(f"COPY (SELECT row_number() OVER (ORDER BY {key} DESC) AS rk, name, building, h_est, levels, height, d_half_km, ratio_1km, ratio_3km, p95_1km, n_1km, pref, city, ward, plateau, lon, lat, osm_id FROM '{C}/ranked.parquet' ORDER BY {key} DESC LIMIT 80) TO '{OUT}/{fn}.csv' (HEADER)")
