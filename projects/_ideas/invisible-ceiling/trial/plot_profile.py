"""標点からの距離と建物の頂部の標高の散布図に、天井 (水平表面と円錐表面) の線を重ねる。地図には天井までの余裕を色で塗る。

データ: analyze.py が書いた REPO/tmp/.cache/invisible-ceiling/<prefix>_margin.parquet
使い方: python3 plot_profile.py RJFF fukuoka [最大距離 m]
出力: out/<prefix>_profile.png, out/<prefix>_margin_map.png
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'Noto Sans CJK JP'
sys.path.insert(0, str(Path(__file__).parent))
from ceiling import AIRPORTS

code, prefix = sys.argv[1], sys.argv[2]
dmax = float(sys.argv[3]) if len(sys.argv) > 3 else 12000
ap = AIRPORTS[code]
CACHE = Path(__file__).resolve().parents[4] / 'tmp/.cache/invisible-ceiling'
OUT = Path(__file__).parent / 'out'
d = pd.read_parquet(CACHE / f'{prefix}_margin.parquet')
d['h'] = d.top - d.zmin
t = d[(d.h >= 15) & (d.zmin < 20) & (d.dist <= dmax) & d.surface.isin(['水平表面', '円錐表面', '外側水平表面'])]
fig, ax = plt.subplots(figsize=(12, 6.75), dpi=160)
ax.scatter(t.dist / 1000, t.top, s=2, c='#555', alpha=0.35, lw=0, label='建物の頂部 (高さ 15 m 以上、PLATEAU)')
r = np.linspace(0, dmax, 500)
h0 = ap['arp_elev'] + 45
ceil = np.where(r <= ap['r_h'], h0, np.minimum(h0 + (r - ap['r_h']) / 50, h0 + 250))
ax.plot(r / 1000, ceil, c='#d62728', lw=2.5, label='天井 (水平表面 → 円錐表面)')
ax.set_xlabel(f'{ap["name"]}の標点からの距離 (km)'); ax.set_ylabel('標高 (m)')
ax.set_xlim(0, dmax / 1000); ax.set_ylim(0, max(150, t.top.max() + 15))
named = OUT / f'{prefix}_named.csv'
if named.exists():
    nm = pd.read_csv(named); nm['h'] = nm.top - nm.zmin
    nm = nm[nm.osm_name.notna() & (nm.h >= 95) & (nm.dist <= dmax)].sort_values('h', ascending=False).drop_duplicates('osm_name').head(12)
    ax.scatter(nm.dist / 1000, nm.top, s=28, c='#1f77b4', zorder=3, label='名前の分かる高い建物 (OSM の名前)')
    for _, r in nm.iterrows():
        ax.annotate(f"{r.osm_name} ({r.margin:+.1f} m)", (r.dist / 1000, r.top), xytext=(-6, 4), textcoords='offset points', fontsize=7, ha='right')
ax.legend(loc='upper left'); ax.grid(alpha=.3)
ax.set_title(f'{ap["name"]}のまわりの建物の頂部と、航空法の制限表面')
fig.tight_layout(); fig.savefig(OUT / f'{prefix}_profile.png'); plt.close(fig)

m = d[(d.dist <= dmax) & (d.h >= 15)]
fig, ax = plt.subplots(figsize=(10, 10), dpi=160)
sc = ax.scatter(m.lon, m.lat, s=3, c=m.margin.clip(-10, 60), cmap='RdYlGn', vmin=-10, vmax=60, lw=0)
ax.plot(*ap['arp'], 'k+', ms=14)
th = np.linspace(0, 2 * np.pi, 361)
k = np.cos(np.radians(ap['arp'][1]))
for rr in [ap['r_h'], 6000, 8000, 10000]:
    ax.plot(ap['arp'][0] + rr * np.cos(th) / 111320 / k, ap['arp'][1] + rr * np.sin(th) / 110574, 'k-', lw=.6, alpha=.5)
ax.set_aspect(1 / k); fig.colorbar(sc, ax=ax, shrink=.6, label='天井までの余裕 (m)')
ax.set_title(f'{ap["name"]}: 高さ 15 m 以上の建物の、天井までの余裕 (赤ほど天井に近い)')
fig.tight_layout(); fig.savefig(OUT / f'{prefix}_margin_map.png'); plt.close(fig)
print('ok')
