"""スカイタワー41 の敷地が、都市計画のどの区域に入っているか (入っていないか) を国土数値情報で確かめ、図にする。

データ (国土数値情報、REPO/tmp/.cache/lonely-towers/ksj/ に置く):
  - A09 都市地域 2018 山形県 (A09-18_06_GML.zip の GeoJSON 06207_上山市)。layer_no は区域の種類。
  - A29 用途地域 2019 山形県 (A29-19_06_GML.zip の GeoJSON A29-19_06207)。
  - 位置: スカイタワー41 の座標 (Wikipedia 記載の 38.138222, 140.281639)。
方法: 点が各多角形の外周の内側か、穴の内側かを判定し、半径 1.2 km の範囲を PNG に描く。
出力: trial/out/kaminoyama_zoning.png と標準出力
使い方: systemd-run ... uv run --no-project --with matplotlib python -I trial/07_kaminoyama_zoning.py
"""
import json, math, glob
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
REPO = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory'
K = f'{REPO}/tmp/.cache/lonely-towers/ksj'
a09 = json.load(open(glob.glob(f'{K}/a09/x/**/06207_*.geojson', recursive=True)[0]))
a29 = json.load(open(glob.glob(f'{K}/a29/x/**/A29-19_06207.geojson', recursive=True)[0]))
lon0, lat0 = 140.281639, 38.138222
kx, ky = 111320 * math.cos(math.radians(lat0)), 110950

def inside(pt, ring):
    x, y = pt; c = False
    for i in range(len(ring)):
        x1, y1 = ring[i]; x2, y2 = ring[(i + 1) % len(ring)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c

def polys(f):
    g = f['geometry']
    return g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]

for f in a09['features']:
    for p in polys(f):
        outer = inside((lon0, lat0), p[0]); holes = [i for i, h in enumerate(p[1:]) if inside((lon0, lat0), h)]
        if outer:
            print('A09 layer', f['properties']['layer_no'], 'outer contains point; inside holes:', holes)
            for i in holes:
                h = p[1 + i]
                area = abs(sum(h[j][0] * h[j + 1][1] - h[j + 1][0] * h[j][1] for j in range(len(h) - 1))) / 2 * kx * ky
                print('  hole area m2', round(area), 'vertices', len(h))
for f in a29['features']:
    for p in polys(f):
        if inside((lon0, lat0), p[0]):
            print('A29 contains point:', f['properties'])

fp = [p for p in font_manager.findSystemFonts() if 'NotoSansCJK' in p or 'NotoSansJP' in p]
if fp:
    plt.rcParams['font.family'] = font_manager.FontProperties(fname=fp[0]).get_name()
fig, ax = plt.subplots(figsize=(9, 9))
colors = {1: '#cfe8cf', 2: '#f4c7a1', 3: '#bcd3f0', 4: '#e6e6a8', 5: '#dddddd'}
for f in a09['features']:
    L = f['properties']['layer_no']
    for p in polys(f):
        for k, ring in enumerate(p):
            xs = [(x - lon0) * kx for x, y in ring]; ys = [(y - lat0) * ky for x, y in ring]
            if k == 0:
                ax.fill(xs, ys, color=colors.get(L, '#eee'), alpha=0.6, lw=0)
            ax.plot(xs, ys, color='k' if k else '#555', lw=1.6 if k else 0.6)
ax.plot([0], [0], marker='*', color='red', ms=18)
ax.annotate('スカイタワー41', (0, 0), (40, 40), textcoords='offset points', color='red', fontsize=14)
ax.set_xlim(-1200, 1200); ax.set_ylim(-1200, 1200); ax.set_aspect('equal')
ax.set_title('上山市 都市地域 (国土数値情報 A09 2018)  layer_no の色: 1 緑 / 2 橙 / 3 青。太線は穴の縁')
ax.set_xlabel('東西 m'); ax.set_ylabel('南北 m')
fig.savefig(f'{REPO}/projects/_ideas/lonely-towers/trial/out/kaminoyama_zoning.png', dpi=110, bbox_inches='tight')
