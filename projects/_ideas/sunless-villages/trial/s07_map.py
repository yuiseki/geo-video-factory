"""日本列島を冬至の日照で塗った図 (250 m マスの中心、z12 の計算) と、緯度と日照の散布図。
出力: trial/out/japan_solstice_sun.png, trial/out/lat_vs_sun.png
使い方: ... uv run --no-project --with numpy --with matplotlib python -I s07_map.py <s03.npz>
"""
import sys
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
OUT = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory/projects/_ideas/sunless-villages/trial/out/'
d = np.load(sys.argv[1]); s = d['sun_min'] / 60; o = np.argsort(-s)
fig, ax = plt.subplots(figsize=(10, 10), dpi=150); ax.set_facecolor('#0b1a2a')
sc = ax.scatter(d['lon'][o], d['lat'][o], c=s[o], s=0.15, cmap='inferno', vmin=0, vmax=10.5, linewidths=0)
ax.set_xlim(127.5, 146); ax.set_ylim(30, 45.8); ax.set_aspect(1.2)
plt.colorbar(sc, ax=ax, shrink=0.6, label='hours of direct sun on 2026-12-22 (terrain only)')
ax.set_title('Winter solstice sunshine at populated 250 m cells (census 2020, GSI DEM)')
fig.savefig(OUT + 'japan_solstice_sun.png', bbox_inches='tight', facecolor='white')
fig, ax = plt.subplots(figsize=(8, 5), dpi=120)
ax.scatter(d['lat'], s, s=0.2, alpha=0.2, linewidths=0)
ax.plot(d['lat'], d['day_min'] / 60, ',', color='r')
ax.set_xlabel('latitude'); ax.set_ylabel('hours'); ax.set_title('Solstice sunshine (blue) vs day length on flat ground (red)')
fig.savefig(OUT + 'lat_vs_sun.png', bbox_inches='tight')
