"""鐘の聞こえる範囲の地図 (PNG)。サムネイルの試作と、章の図の下書き。

データ: tmp/.cache/joya-no-kane/<name>_mesh.parquet (03 の出力: 250 m マスごとの最寄りの寺までの距離)
方法: 250 m マスを点として、暗い背景に、屋外で聞こえるマス (人口密度で届く距離を変えた 5 m で 90 dB) を金色、
      聞こえないマスを青灰色で描く。点の大きさは一定。経緯度をそのまま (正距円筒)、緯度 35 度で縦横比を合わせる。
出力: trial/out/<name>_map_japan.png、<name>_map_kanto.png、<name>_map_kagoshima.png
使い方: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with 'duckdb>=1.5.5' --with matplotlib --with numpy python -I trial/06_map.py --name gsi
"""
import argparse, math
import duckdb, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
REPO = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory'
CACHE = f'{REPO}/tmp/.cache/joya-no-kane'; OUT = f'{REPO}/projects/_ideas/joya-no-kane/trial/out'
ap = argparse.ArgumentParser(); ap.add_argument('--name', required=True); a = ap.parse_args()
d = duckdb.connect().execute(f"SELECT lon, lat, dist, ok_out, ok_in FROM '{CACHE}/{a.name}_mesh.parquet'").fetchall()
lon = np.array([r[0] for r in d]); lat = np.array([r[1] for r in d]); dist = np.array([r[2] for r in d])
ok = np.array([r[3] for r in d]); okin = np.array([r[4] for r in d])
def draw(fn, bbox, s, w=16, h=9):
    x0, x1, y0, y1 = bbox
    m = (lon >= x0) & (lon <= x1) & (lat >= y0) & (lat <= y1)
    fig = plt.figure(figsize=(w, h), dpi=120, facecolor='#05070d'); ax = fig.add_axes([0, 0, 1, 1]); ax.set_facecolor('#05070d')
    ax.scatter(lon[m & ~ok], lat[m & ~ok], s=s, c='#2c3e5c', marker='s', linewidths=0)
    ax.scatter(lon[m & ok & ~okin], lat[m & ok & ~okin], s=s, c='#d9a441', marker='s', linewidths=0)
    ax.scatter(lon[m & okin], lat[m & okin], s=s, c='#fff1b8', marker='s', linewidths=0)
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect(1 / math.cos(math.radians((y0 + y1) / 2))); ax.axis('off')
    fig.savefig(f'{OUT}/{a.name}_{fn}.png', facecolor=fig.get_facecolor()); plt.close(fig)
draw('map_japan', (128.5, 146.0, 30.5, 45.6), 0.6)
draw('map_kanto', (138.9, 140.9, 35.0, 36.3), 3)
draw('map_kagoshima', (129.8, 131.4, 30.9, 32.2), 4)
draw('map_kyoto_shiga', (135.3, 136.5, 34.7, 35.4), 6)
print('== done ==')
