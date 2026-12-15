"""境目の線を 1 枚の日本地図に重ねた図 (下書き、サムネイルの評価用)。

データ: REPO/tmp/.cache/east-west-lines/mesh_eastcount.parquet (03 の出力)、jp-admin-2026-09 の prefectures.parquet
方法: 1 km メッシュを「9 本の線のうち東と言う本数」で塗る (0 = どの線でも西、9 = どの線でも東)。
  糸魚川静岡構造線、富士川、人口を半分に分ける経線と斜めの線を重ねる。沖縄は省く。
出力: trial/out/map_lines.png
使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --python-preference only-managed --no-project --with 'duckdb>=1.5.5' --with matplotlib --with shapely --with pandas --with pyarrow python -I trial/04_map.py
"""
import json, pathlib, sys
import duckdb, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from shapely import wkb
REPO = pathlib.Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
HERE = REPO / 'projects/2026/12/15/east-west-lines/trial'
sys.path.insert(0, str(HERE)); import lines as L
font_manager.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc')
plt.rcParams['font.family'] = 'Noto Sans CJK JP'
c = duckdb.connect(); c.execute('load spatial')
df = c.execute(f"select * from '{REPO}/tmp/.cache/east-west-lines/mesh_eastcount.parquet' where lat > 30").df()
prefs = c.execute("select pref, ST_AsWKB(ST_Simplify(geometry::GEOMETRY, 0.005)) from '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet' where pref <> '沖縄県'").fetchall()
res = json.loads((HERE / 'out/split_by_line.json').read_text())
fig, ax = plt.subplots(figsize=(16, 9), dpi=120)
fig.patch.set_facecolor('#0f1720'); ax.set_facecolor('#0f1720')
cm = plt.get_cmap('coolwarm_r')
ax.scatter(df.lon, df.lat, c=df.east_count9 / 9, cmap=cm, s=0.6, marker='s', linewidths=0, vmin=0, vmax=1)
for name, g in prefs:
    geom = wkb.loads(bytes(g))
    for poly in getattr(geom, 'geoms', [geom]):
        x, y = poly.exterior.xy; ax.plot(x, y, color='#ffffff', lw=0.25, alpha=0.5)
ax.plot(*zip(*L.ISTL), color='#ffd400', lw=2.5, label='糸魚川静岡構造線')
ax.plot(*zip(*L.FUJI), color='#00e0a0', lw=2.5, label='富士川 (50/60 Hz)')
hm = res['half_meridian']['lon']
ax.axvline(hm, color='white', lw=1.5, ls='--', label=f'人口を半分に分ける経線 (東経 {hm:.2f} 度)')
(x1, y1), (x2, y2) = res['diagonal']['line_ends']
ax.plot([x1, x2], [y1, y2], color='#ff66cc', lw=2, ls='--', label='列島の向きに直角に、人口を半分に分ける線')
ax.set_xlim(128.5, 146); ax.set_ylim(30.5, 45.7); ax.set_aspect(1 / np.cos(np.radians(37)))
ax.axis('off')
leg = ax.legend(loc='lower right', fontsize=13, facecolor='#0f1720', labelcolor='white', framealpha=0.8)
ax.set_title('9 本の境目の線のうち「東」と言う本数 (赤 = 0 本、青 = 9 本)', color='white', fontsize=18)
fig.savefig(HERE / 'out/map_lines.png', facecolor=fig.get_facecolor(), bbox_inches='tight')
print('ok')
