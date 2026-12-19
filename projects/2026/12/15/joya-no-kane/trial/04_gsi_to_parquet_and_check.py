"""地理院の寺院記号を parquet にし、都道府県別に『宗教年鑑』(宗教統計調査) と OSM に突き合わせる。

データ: tmp/.cache/joya-no-kane/gsi_temples.jsonl (02 の出力)、temples.parquet (01 の OSM の寺)、
        dl_estat/r6_pref.xls (宗教統計調査 令和6年度版 都道府県別 仏教系 寺院)、jp-admin-2026-09 prefectures.parquet
方法: 同じ位置 (小数 5 桁) の重複を除き、県の境界で県を付ける。OSM の寺から 150 m 以内に地理院の記号があるか
      (OSM 側から見た一致率) と、その逆を数え、両者が同じものを指しているかを確かめる。
出力: tmp/.cache/joya-no-kane/gsi_temples.parquet、trial/out/gsi_vs_nenkan_by_pref.csv
使い方: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with 'duckdb>=1.5.5' --with xlrd --with scipy --with numpy python -I trial/04_gsi_to_parquet_and_check.py
"""
import csv, json
import duckdb, numpy as np, xlrd
from scipy.spatial import cKDTree
REPO = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory'
CACHE = f'{REPO}/tmp/.cache/joya-no-kane'
OUT = f'{REPO}/projects/_ideas/joya-no-kane/trial/out'
PREF = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet'
pts = set(); tiles = 0; bad = 0
for line in open(f'{CACHE}/gsi_temples.jsonl'):
    try: d = json.loads(line)
    except ValueError: continue
    tiles += 1; bad += d['status'] != 200
    for lo, la in d['pts']: pts.add((round(lo, 5), round(la, 5)))
print('tiles', tiles, 'non200', bad, 'points', len(pts))
c = duckdb.connect(); c.execute("SET memory_limit='3GB'; SET threads=2; INSTALL spatial; LOAD spatial;")
c.execute("CREATE TABLE g(lon DOUBLE, lat DOUBLE)"); c.executemany("INSERT INTO g VALUES (?,?)", list(pts))
c.execute(f"CREATE TABLE pref AS SELECT pref_code, pref, geometry::GEOMETRY AS geom FROM '{PREF}'")
c.execute("CREATE TABLE gp AS SELECT g.*, p.pref_code FROM g LEFT JOIN pref p ON ST_Contains(p.geom, ST_Point(g.lon, g.lat))")
c.execute("""UPDATE gp SET pref_code = (SELECT pref_code FROM pref ORDER BY ST_Distance(geom, ST_Point(gp.lon, gp.lat)) LIMIT 1)
             WHERE pref_code IS NULL""")
c.execute(f"COPY gp TO '{CACHE}/gsi_temples.parquet'")
wb = xlrd.open_workbook(f'{CACHE}/dl_estat/r6_pref.xls'); sh = wb.sheet_by_name('仏教系宗教団体')
nenkan = {f'{int(sh.cell_value(r,0)):02d}': int(sh.cell_value(r, 3)) for r in range(9, sh.nrows)
          if isinstance(sh.cell_value(r, 0), float) and 1 <= sh.cell_value(r, 0) <= 47}
gsi = dict(c.execute("SELECT pref_code, count(*) FROM gp GROUP BY 1").fetchall())
osm = dict(c.execute(f"SELECT pref_code, count(*) FROM '{CACHE}/temples.parquet' GROUP BY 1").fetchall())
names = dict(c.execute("SELECT pref_code, pref FROM pref").fetchall())
# 一致率 (150 m)
def xyz(a):
    lo, la = np.radians(a[:, 0]), np.radians(a[:, 1]); return np.c_[np.cos(la)*np.cos(lo), np.cos(la)*np.sin(lo), np.sin(la)]
G = np.array(c.execute("SELECT lon, lat FROM gp").fetchall()); O = np.array(c.execute(f"SELECT lon, lat FROM '{CACHE}/temples.parquet'").fetchall())
ch = 150 / 6371008.8
dO, _ = cKDTree(xyz(G)).query(xyz(O)); dG, _ = cKDTree(xyz(O)).query(xyz(G))
print('OSM temples with a GSI symbol within 150 m:', round(float((dO <= ch).mean()), 3))
print('GSI symbols with an OSM temple within 150 m:', round(float((dG <= ch).mean()), 3))
with open(f'{OUT}/gsi_vs_nenkan_by_pref.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['pref_code', 'pref', 'nenkan_temples_R6', 'gsi_symbols', 'gsi_rate', 'osm_temples', 'osm_rate'])
    for k in sorted(nenkan):
        n = nenkan[k]; w.writerow([k, names.get(k), n, gsi.get(k, 0), round(gsi.get(k, 0)/n, 3), osm.get(k, 0), round(osm.get(k, 0)/n, 3)])
tn = sum(nenkan.values()); tg = sum(gsi.values())
r = np.array([gsi.get(k, 0)/nenkan[k] for k in sorted(nenkan)])
print('total nenkan', tn, 'gsi', tg, 'rate', round(tg/tn, 3), 'pref rate min/median/max', r.min().round(3), np.median(r).round(3), r.max().round(3))
print('corr(log) gsi vs nenkan', np.corrcoef(np.log([gsi.get(k,1) for k in sorted(nenkan)]), np.log([nenkan[k] for k in sorted(nenkan)]))[0,1].round(3))
