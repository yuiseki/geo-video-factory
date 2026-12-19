"""いちばん近い寺までの距離を、国勢調査 2020 の 250 m メッシュの人口で数える。

データ:
  - 国勢調査 2020 250 m メッシュ T001102 (JGD2000) の人口総数 T001102001 (合計 126,146,099 人 = 公表値と一致)
  - 寺の位置: --temples で指定する parquet (lon, lat 列)。
      gsi: 02_fetch_gsi_temples.py の地理院の寺院記号 (tmp/.cache/joya-no-kane/gsi_temples.parquet)
      osm: 01_extract_temples.py の OSM の寺 (tmp/.cache/joya-no-kane/temples.parquet)
  - jp-admin-2026-09 municipalities.parquet (県庁所在地の市の範囲)
方法:
  - 250 m マス (10 桁コード) の中心を求め、寺を単位球の 3 次元座標に置いた KD 木で最寄りの寺までの距離と、
    半径 1 km 以内の寺の数を出す。マスの人は全員マスの中心にいるとみなす (誤差は最大 177 m)。
  - 人口密度で届く距離を変える場合も出す (1,000 人/km2 未満は静かな田舎、4,000 未満は郊外、10,000 未満は住宅の密集地、それ以上はビル街)。
  - 寺のうち除夜の鐘を撞く割合が分からないので、寺を無作為に 50 %、25 % に間引いた場合も計算する (乱数の種 0)。
出力: trial/out/<name>_summary.json、<name>_by_pref.csv、<name>_capitals.csv、<name>_far.csv、
      tmp/.cache/joya-no-kane/<name>_mesh.parquet (マスごとの距離と数、図用)
使い方: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with 'duckdb>=1.5.5' --with scipy --with numpy --with pyarrow python -I trial/03_distance.py --name gsi --temples <parquet>
"""
import argparse, csv, json
import duckdb, numpy as np
from scipy.spatial import cKDTree
REPO = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory'
CACHE = f'{REPO}/tmp/.cache/joya-no-kane'
OUT = f'{REPO}/projects/_ideas/joya-no-kane/trial/out'
MESH = '/sata_hdd_24tb/hf_data/__published/estat-census-mesh-250m-2020/data/parquet/T001102.parquet'
MUNI = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet'
R = 6371008.8
CAPITALS = {'01': '札幌市', '02': '青森市', '03': '盛岡市', '04': '仙台市', '05': '秋田市', '06': '山形市', '07': '福島市',
            '08': '水戸市', '09': '宇都宮市', '10': '前橋市', '11': 'さいたま市', '12': '千葉市', '13': '特別区部',
            '14': '横浜市', '15': '新潟市', '16': '富山市', '17': '金沢市', '18': '福井市', '19': '甲府市', '20': '長野市',
            '21': '岐阜市', '22': '静岡市', '23': '名古屋市', '24': '津市', '25': '大津市', '26': '京都市', '27': '大阪市',
            '28': '神戸市', '29': '奈良市', '30': '和歌山市', '31': '鳥取市', '32': '松江市', '33': '岡山市', '34': '広島市',
            '35': '山口市', '36': '徳島市', '37': '高松市', '38': '松山市', '39': '高知市', '40': '福岡市', '41': '佐賀市',
            '42': '長崎市', '43': '熊本市', '44': '大分市', '45': '宮崎市', '46': '鹿児島市', '47': '那覇市'}
RADII = [300, 500, 1000, 2000, 4000]

def xyz(lon, lat):
    lo, la = np.radians(lon), np.radians(lat)
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]

def mesh_center(code):
    c = code // 100; h = code // 10 % 10; qq = code % 10
    p = c // 1000000; u = c // 10000 % 100; q = c // 1000 % 10; r = c // 100 % 10; s = c // 10 % 10; t = c % 10
    hy, hx = (h - 1) // 2, (h - 1) % 2; qy, qx = (qq - 1) // 2, (qq - 1) % 2
    lat = p / 1.5 + q / 12 + s / 120 + hy / 240 + qy / 480 + 1 / 960
    lon = u + 100 + r / 8 + t / 80 + hx / 160 + qx / 320 + 1 / 640
    return lon, lat

ap = argparse.ArgumentParser(); ap.add_argument('--name', required=True); ap.add_argument('--temples', required=True)
a = ap.parse_args()
con = duckdb.connect(); con.execute("SET memory_limit='3GB'; SET threads=2; INSTALL spatial; LOAD spatial;")
rows = con.execute(f"SELECT CAST(KEY_CODE AS BIGINT), prefecture, CAST(T001102001 AS BIGINT) FROM '{MESH}'").fetchall()
code = np.array([r[0] for r in rows], dtype=np.int64); pref = np.array([r[1] for r in rows]); pop = np.array([r[2] for r in rows], dtype=np.int64)
lon, lat = mesh_center(code)
T = np.array(con.execute(f"SELECT lon, lat FROM '{a.temples}'").fetchall())
print('meshes', len(code), 'pop', pop.sum(), 'temples', len(T), flush=True)
P = xyz(lon, lat)
summary = {'name': a.name, 'temples': int(len(T)), 'population': int(pop.sum()), 'scenarios': {}}
rng = np.random.default_rng(0)
for frac in [1.0, 0.5, 0.25]:
    Ts = T if frac == 1.0 else T[rng.random(len(T)) < frac]
    tree = cKDTree(xyz(Ts[:, 0], Ts[:, 1]))
    d, _ = tree.query(P, k=1)
    dist = 2 * R * np.arcsin(np.clip(d / 2, 0, 1))
    sc = {'temples': int(len(Ts)), 'share_within': {}, 'pop_within': {}}
    for rr in RADII:
        w = pop[dist <= rr].sum(); sc['pop_within'][rr] = int(w); sc['share_within'][rr] = round(w / pop.sum(), 4)
    order = np.argsort(dist); cs = np.cumsum(pop[order]) / pop.sum()
    sc['median_dist_m'] = float(dist[order][np.searchsorted(cs, 0.5)])
    sc['p90_dist_m'] = float(dist[order][np.searchsorted(cs, 0.9)])
    # 人口密度で鐘の届く距離を変える場合 (05_audible_distance.py の屋外の値。密度は 250 m マスの人口 / 0.0625 km2)
    dens = pop / 0.0625
    for tag, reach in (('adaptive_outdoor_L80', (4008, 1355, 477, 156)), ('adaptive_outdoor_L86', (6210, 2413, 901, 308)),
                       ('adaptive_indoor_L80', (593, 477, 273, 156)), ('adaptive_indoor_L86', (1110, 901, 532, 308))):
        rr = np.where(dens < 1000, reach[0], np.where(dens < 4000, reach[1], np.where(dens < 10000, reach[2], reach[3])))
        sc[tag] = round(float(pop[dist <= rr].sum() / pop.sum()), 4)
    if frac == 1.0:
        chord1k = 2 * np.sin(1000 / (2 * R))
        n1k = tree.query_ball_point(P, chord1k, return_length=True)
        sc['pop_weighted_mean_temples_within_1km'] = float((n1k * pop).sum() / pop.sum())
        sc['pop_zero_within_1km'] = int(pop[n1k == 0].sum())
        sc['max_temples_within_1km'] = int(n1k.max())
        im = int(np.argmax(n1k)); sc['max_temples_within_1km_at'] = [float(lon[im]), float(lat[im]), int(code[im]), str(pref[im])]
        full_dist, full_n = dist, n1k
    summary['scenarios'][str(frac)] = sc
    print(frac, json.dumps(sc, ensure_ascii=False), flush=True)
dist, n1k = full_dist, full_n
dens = pop / 0.0625
def adaptive(reach):
    return np.where(dens < 1000, reach[0], np.where(dens < 4000, reach[1], np.where(dens < 10000, reach[2], reach[3])))
ok_out = dist <= adaptive((4008, 1355, 477, 156)); ok_in = dist <= adaptive((593, 477, 273, 156))
# 都道府県別
pnames = dict(con.execute(f"SELECT DISTINCT pref_code, pref FROM '{MUNI}'").fetchall())
with open(f'{OUT}/{a.name}_by_pref.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['pref_code', 'pref', 'population'] + [f'share_within_{r}m' for r in RADII] + ['median_dist_m', 'mean_temples_within_1km', 'adaptive_outdoor_L80', 'adaptive_indoor_L80'])
    for pc in sorted(set(pref)):
        m = pref == pc; pp = pop[m]; dd = dist[m]; o = np.argsort(dd); cs = np.cumsum(pp[o]) / pp.sum()
        w.writerow([pc, pnames.get(pc), int(pp.sum())] + [round(pp[dd <= r].sum() / pp.sum(), 4) for r in RADII]
                   + [round(float(dd[o][np.searchsorted(cs, 0.5)]), 1), round(float((n1k[m] * pp).sum() / pp.sum()), 2),
                      round(float(pp[ok_out[m]].sum() / pp.sum()), 4), round(float(pp[ok_in[m]].sum() / pp.sum()), 4)])
# 遠い有人のマス (上位 30)
o = np.argsort(-dist)[:30]
with open(f'{OUT}/{a.name}_far.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['mesh250', 'pref', 'lon', 'lat', 'population', 'dist_to_nearest_temple_m'])
    for i in o: w.writerow([int(code[i]), pnames.get(pref[i]), round(float(lon[i]), 5), round(float(lat[i]), 5), int(pop[i]), round(float(dist[i]))])
# 県庁所在地: マスの中心が市の範囲に入るもの
import pyarrow as pa
tbl = pa.table({'i': np.arange(len(code)), 'lon': lon, 'lat': lat})
con.register('mc', tbl)
caps = []
for pc, cname in CAPITALS.items():
    if cname == '特別区部':
        cond = "pref_code='13' AND city LIKE '%区' AND (county IS NULL)"
    else:
        cond = f"pref_code='{pc}' AND city='{cname}'"
    idx = con.execute(f"""WITH g AS (SELECT ST_Union_Agg(geometry::GEOMETRY) AS g FROM '{MUNI}' WHERE {cond})
        SELECT mc.i FROM mc, g WHERE ST_Intersects(g.g, ST_Point(mc.lon, mc.lat))""").fetchall()
    ii = np.array([x[0] for x in idx], dtype=np.int64)
    if len(ii) == 0:
        print('no mesh for', cname); continue
    pp = pop[ii]; dd = dist[ii]; o2 = np.argsort(dd); cs = np.cumsum(pp[o2]) / pp.sum()
    caps.append([pc, pnames.get(pc), cname, int(pp.sum())] + [round(pp[dd <= r].sum() / pp.sum(), 4) for r in RADII]
                + [round(float(dd[o2][np.searchsorted(cs, 0.5)]), 1), round(float((n1k[ii] * pp).sum() / pp.sum()), 2),
                   round(float(pp[ok_out[ii]].sum() / pp.sum()), 4), round(float(pp[ok_in[ii]].sum() / pp.sum()), 4)])
with open(f'{OUT}/{a.name}_capitals.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['pref_code', 'pref', 'city', 'population'] + [f'share_within_{r}m' for r in RADII] + ['median_dist_m', 'mean_temples_within_1km', 'adaptive_outdoor_L80', 'adaptive_indoor_L80'])
    w.writerows(caps)
mesh_tbl = pa.table({'code': code, 'pref': pref, 'pop': pop, 'lon': lon, 'lat': lat, 'dist': dist, 'n1k': n1k, 'ok_out': ok_out, 'ok_in': ok_in})
con.register('mt', mesh_tbl); con.execute(f"COPY mt TO '{CACHE}/{a.name}_mesh.parquet'")
json.dump(summary, open(f'{OUT}/{a.name}_summary.json', 'w'), ensure_ascii=False, indent=1)
print('== done ==')
