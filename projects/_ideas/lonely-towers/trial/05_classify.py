"""04 の merged.parquet を、人が入る建物 / 塔 (展望塔、試験塔、煙突、電波塔) / 像 / 対象外 (ダム、滝、山、橋) に分け、種類ごとの順位を出す。

分け方は名前と種類 (Wikidata の P31 のラベル、OSM の building の値) の言葉で決める (下の正規表現)。
出力: trial/out/rank_building.csv、rank_tower.csv、rank_statue.csv (物差し A の d_half の大きい順、上位 60)
使い方: systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' python -I trial/05_classify.py
"""
import duckdb
REPO = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory'
C = f'{REPO}/tmp/.cache/lonely-towers'
OUT = f'{REPO}/projects/_ideas/lonely-towers/trial/out'
EXCL_NAME = 'ダム|滝|峠|湖|堰|大橋|橋梁|主塔|鉄塔$|送電|風車|風力|クレーン|灯台|ジャンプ台|滑走'
EXCL_INST = 'ダム|滝|山|丘|島|岩|崖|浦|古墳|橋|観覧車|風車'
STATUE = '像|観音|大仏|モニュメント|記念碑|慈母|弥勒'
TOWER = '塔|タワー|煙突|送信所|局|アンテナ|試験|研究塔|tower|chimney|industrial|ロラン|オメガ|通信|電波'
c = duckdb.connect()
c.execute(f"""CREATE TABLE k AS SELECT *, CASE
  WHEN regexp_matches(coalesce(name,''), '{EXCL_NAME}') OR (src='wd' AND regexp_matches(coalesce(inst,''), '{EXCL_INST}')) THEN 'exclude'
  WHEN regexp_matches(coalesce(name,'') || '|' || coalesce(inst,''), '{STATUE}') THEN 'statue'
  WHEN regexp_matches(coalesce(inst,''), '超高層|建築物|住宅|apartments|residential|hotel|ホテル|office|commercial|retail|government|庁舎|オフィス|病院|hospital')
       AND NOT regexp_matches(coalesce(inst,''), '展望塔|電波塔|試験塔|煙突') THEN 'building'
  WHEN regexp_matches(coalesce(name,'') || '|' || coalesce(inst,''), '{TOWER}') THEN 'tower'
  WHEN src='osm' THEN 'building'
  ELSE 'other' END AS kind FROM '{C}/merged.parquet'""")
print(c.execute("SELECT kind, count(*) FROM k GROUP BY kind").fetchall())
c.execute(f"COPY k TO '{C}/classified.parquet' (FORMAT parquet)")
for kind in ['building', 'tower', 'statue', 'other']:
    c.execute(f"COPY (SELECT row_number() OVER (ORDER BY d_half_km DESC, h DESC) rk, name, h, d_half_km, pop1, pop9, pref, city, city_pop, inst, open, floors, lon, lat, src, id FROM k WHERE kind='{kind}' ORDER BY d_half_km DESC, h DESC LIMIT 60) TO '{OUT}/rank_{kind}.csv' (HEADER)")
