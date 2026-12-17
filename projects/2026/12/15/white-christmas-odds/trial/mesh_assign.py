"""国勢調査 2020 の 1 km メッシュ人口を、いちばん近い気象台・特別地域気象観測所に割り当てる。

データ: /sata_hdd_24tb/hf_data/__published/estat-census-mesh-2020/data/parquet/T001100.parquet (T001100001 = 人口総数)
        REPO/tmp/.cache/white-christmas-odds/stations.json (fetch_jma.py stations)
方法: 8 桁メッシュコードからマスの中心の緯度経度を出し、地点との距離 (緯度で縮めた経度差を使う平面近似) が最小の地点に割り当てる。
      山頂の地点 (富士山、伊吹山、剣山、阿蘇山、雲仙岳) は人の住む所の代表にならないので外す。
      山を越えた割り当て (会津と新潟など) が起きうる粗い方法である。
出力: REPO/tmp/.cache/white-christmas-odds/mesh_station.csv (KEY_CODE, pop, block, dist_km)
使い方: uv run --no-project --with 'duckdb>=1.5.5' --with numpy python -I mesh_assign.py
"""
import duckdb, json, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, '../../../../tmp/.cache/white-christmas-odds')
P = '/sata_hdd_24tb/hf_data/__published/estat-census-mesh-2020/data/parquet/T001100.parquet'
rows = duckdb.connect().execute(f"select KEY_CODE, T001100001 from read_parquet('{P}')").fetchall()
code = np.array([int(r[0]) for r in rows]); pop = np.array([float(r[1]) if r[1] not in (None, '*', '') else 0.0 for r in rows])
p = code//1000000; u = code//10000 % 100; q = code//1000 % 10; r = code//100 % 10; s = code//10 % 10; t = code % 10
lat = p/1.5 + q/12 + s/120 + 1/240; lon = u + 100 + r/8 + t/80 + 1/160
st = [x for x in json.load(open(os.path.join(CACHE, 'stations.json'))) if x['name'] not in ('富士山','伊吹山','剣山','阿蘇山','雲仙岳')]
sl = np.array([x['lat'] for x in st]); so = np.array([x['lon'] for x in st])
best = np.zeros(len(code), int); bd = np.full(len(code), 1e9)
for i in range(len(st)):
    d = np.hypot((lat - sl[i]) * 111.0, (lon - so[i]) * 111.0 * np.cos(np.radians(lat)))
    m = d < bd; bd[m] = d[m]; best[m] = i
with open(os.path.join(CACHE, 'mesh_station.csv'), 'w') as fo:
    fo.write('KEY_CODE,pop,block,dist_km\n')
    for c, pp, b, d in zip(code, pop, best, bd): fo.write(f'{c},{pp:.0f},{st[b]["block"]},{d:.1f}\n')
print('meshes', len(code), 'pop', pop.sum())
