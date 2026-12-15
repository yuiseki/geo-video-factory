"""寺 (OSM) と鐘楼の抽出、都道府県別に『宗教年鑑』と突き合わせる。

データ:
  - osm-japan-src-2026-08 (planet_osm_point / planet_osm_polygon, EPSG:3857, 2026-08-31)
  - jp-admin-2026-09 prefectures.parquet (都道府県の境界)
  - 文化庁 宗教統計調査 令和6年度版 第2表(2)都道府県別 (仏教系 寺院 団体数, 2023-12-31 現在)
    e-Stat statInfId=000040232603。tmp/.cache/joya-no-kane/dl_estat/r6_pref.xls に保存。
方法:
  - 寺: amenity=place_of_worship かつ (religion=buddhist、または religion 無しで名前が 寺/院/庵 で終わる)。
    面は bbox の中心を位置とする。面の bbox の中に入る点は、同じ寺の二重登録とみなして落とす。
  - 鐘楼: tower:type=bell_tower、building=bell_tower、man_made=bell_tower、名前に 鐘楼/鐘つき堂/鐘撞堂。
  - 都道府県は境界ポリゴンとの ST_Contains。入らない点 (海沿いの境界の外) は最寄りの代表点の県にする。
出力: tmp/.cache/joya-no-kane/temples.parquet (lon, lat, pref_code, name, src)、bell_towers.parquet、
      trial/out/temples_by_pref.csv (OSM の数、宗教年鑑の数、捕捉率)
使い方: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with 'duckdb>=1.5.5' --with xlrd python -I trial/01_extract_temples.py
"""
import duckdb, xlrd, csv
REPO = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory'
CACHE = f'{REPO}/tmp/.cache/joya-no-kane'
OUT = f'{REPO}/projects/_ideas/joya-no-kane/trial/out'
P = '/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/'
PREF = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet'
c = duckdb.connect()
c.execute("SET memory_limit='3GB'; SET threads=2; INSTALL spatial; LOAD spatial;")
LL = """((bbox.xmin+bbox.xmax)/2)/20037508.342789244*180 AS lon,
 degrees(2*atan(exp(((bbox.ymin+bbox.ymax)/2)/6378137.0)) - pi()/2) AS lat,
 bbox.xmin/20037508.342789244*180 AS x0, bbox.xmax/20037508.342789244*180 AS x1,
 degrees(2*atan(exp(bbox.ymin/6378137.0)) - pi()/2) AS y0,
 degrees(2*atan(exp(bbox.ymax/6378137.0)) - pi()/2) AS y1"""
TEMPLE = "amenity='place_of_worship' AND (religion='buddhist' OR (religion IS NULL AND regexp_matches(name,'(寺|院|庵)$')))"
BELL = """("tower:type"='bell_tower' OR building='bell_tower' OR man_made='bell_tower'
   OR name LIKE '%鐘楼%' OR name LIKE '%鐘つき堂%' OR name LIKE '%鐘撞堂%')"""
for kind, cond in [('temple', TEMPLE), ('bell', BELL)]:
    c.execute(f"""CREATE TABLE {kind}_raw AS
    SELECT 'n' AS src, osm_id, name, denomination, {LL} FROM '{P}planet_osm_point.parquet' WHERE {cond}
    UNION ALL
    SELECT 'w', osm_id, name, denomination, {LL} FROM '{P}planet_osm_polygon.parquet' WHERE {cond}""")
    # 面の中にある点を落とす (二重登録)
    c.execute(f"""CREATE TABLE {kind}_dedup AS
    SELECT * FROM {kind}_raw r WHERE src='w' OR NOT EXISTS (
      SELECT 1 FROM {kind}_raw w WHERE w.src='w' AND r.lon BETWEEN w.x0 AND w.x1 AND r.lat BETWEEN w.y0 AND w.y1)""")
    print(kind, c.execute(f"select src,count(*) from {kind}_raw group by 1 order by 1").fetchall(),
          '->', c.execute(f"select count(*) from {kind}_dedup").fetchall())
c.execute(f"CREATE TABLE pref AS SELECT pref_code, pref, rep_lon, rep_lat, geometry::GEOMETRY AS g FROM '{PREF}'")
for kind in ['temple', 'bell']:
    c.execute(f"""CREATE TABLE {kind}_p AS
    SELECT t.*, p.pref_code FROM {kind}_dedup t LEFT JOIN pref p ON ST_Contains(p.g, ST_Point(t.lon, t.lat))""")
    # 境界の外 (海上など) は日本の範囲内なら最寄りの県境界に寄せる
    c.execute(f"""UPDATE {kind}_p SET pref_code = (
      SELECT pref_code FROM pref ORDER BY ST_Distance(g, ST_Point({kind}_p.lon, {kind}_p.lat)) LIMIT 1)
      WHERE pref_code IS NULL AND lon BETWEEN 122 AND 154 AND lat BETWEEN 20 AND 46""")
    print(kind, 'no pref', c.execute(f"select count(*) from {kind}_p where pref_code is null").fetchall())
    c.execute(f"COPY (SELECT src, osm_id, name, denomination, lon, lat, pref_code FROM {kind}_p WHERE pref_code IS NOT NULL) TO '{CACHE}/{'temples' if kind=='temple' else 'bell_towers'}.parquet'")
# 宗教年鑑 (仏教系 寺院 団体数)
wb = xlrd.open_workbook(f'{CACHE}/dl_estat/r6_pref.xls')
sh = wb.sheet_by_name('仏教系宗教団体')
nenkan = {}
for r in range(9, sh.nrows):
    code, name, tera = sh.cell_value(r, 0), sh.cell_value(r, 1), sh.cell_value(r, 3)
    if isinstance(code, float) and 1 <= code <= 47:
        nenkan[f'{int(code):02d}'] = (name, int(tera))
osm = dict(c.execute("select pref_code, count(*) from temple_p where pref_code is not null group by 1").fetchall())
bell = dict(c.execute("select pref_code, count(*) from bell_p where pref_code is not null group by 1").fetchall())
names = dict(c.execute("select pref_code, pref from pref").fetchall())
with open(f'{OUT}/temples_by_pref.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['pref_code', 'pref', 'nenkan_temples_R6', 'osm_temples', 'capture_rate', 'osm_bell_towers'])
    for k in sorted(nenkan):
        n = nenkan[k][1]; o = osm.get(k, 0)
        w.writerow([k, names.get(k), n, o, round(o / n, 3), bell.get(k, 0)])
tn = sum(v[1] for v in nenkan.values()); to = sum(osm.values())
print('total nenkan', tn, 'osm', to, 'rate', round(to / tn, 3), 'bell', sum(bell.values()))
