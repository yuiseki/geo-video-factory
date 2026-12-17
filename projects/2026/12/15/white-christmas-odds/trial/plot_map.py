"""ホワイトクリスマスの確率で、人の住む 1 km メッシュを白く塗った日本列島の図 (試作、サムネイルの下書き)。

データ: mesh_station.csv (mesh_assign.py)、trial/out/summary_station.json (summarize.py)、
        /sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet (県境)
方法: 人口 1 人以上のメッシュを、割り当てた地点の 1991〜2020 年の確率 (定義ごと) で、紺から白へ塗る。
出力: trial/out/map_<定義>.png
使い方: python3 -I plot_map.py
"""
import csv, json, os
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt, geopandas as gpd
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, '../../../../tmp/.cache/white-christmas-odds')
S = json.load(open(os.path.join(HERE, 'out/summary_station.json')))
st = {s['block']: s['name'] for s in json.load(open(os.path.join(CACHE, 'stations.json')))}
ms = [m for m in csv.DictReader(open(os.path.join(CACHE, 'mesh_station.csv'))) if float(m['pop']) > 0]
c = np.array([int(m['KEY_CODE']) for m in ms])
p = c//1000000; u = c//10000 % 100; q = c//1000 % 10; r = c//100 % 10; s = c//10 % 10; t = c % 10
lat = p/1.5 + q/12 + s/120 + 1/240; lon = u + 100 + r/8 + t/80 + 1/160
pref = gpd.read_parquet('/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet')
for k, label in (('A', '24日か25日に雪が降った'), ('B', '25日に雪が積もっていた'), ('UK', '25日に雪片が1つでも (イギリス式に近い)')):
    v = np.array([(S.get(st[m['block']], {}).get(k + '_9120') or [None])[0] for m in ms], dtype=float)
    fig, ax = plt.subplots(figsize=(9, 10), facecolor='#0b1830'); ax.set_facecolor('#0b1830')
    pref.boundary.plot(ax=ax, color='#2a3f66', linewidth=0.3)
    ok = ~np.isnan(v)
    ax.scatter(lon[~ok], lat[~ok], s=0.15, c='#553333', marker='s', linewidths=0)
    sc = ax.scatter(lon[ok], lat[ok], s=0.15, c=v[ok], cmap='Blues_r', vmin=0, vmax=1, marker='s', linewidths=0)
    ax.set_xlim(128, 146); ax.set_ylim(30.5, 46); ax.set_aspect(1.25); ax.axis('off')
    cb = fig.colorbar(sc, ax=ax, shrink=0.4); cb.set_label('1991-2020 probability', color='w'); cb.ax.tick_params(colors='w')
    ax.set_title(f'{k}: 1991-2020', color='w')
    fig.savefig(os.path.join(HERE, f'out/map_{k}.png'), dpi=150, bbox_inches='tight', facecolor=fig.get_facecolor()); plt.close(fig)
print('ok')
