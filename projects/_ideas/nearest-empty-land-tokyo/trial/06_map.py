"""確認用の地図 2 枚。01 と 03 のあとに流す。出力: trial/out/map_ladder.png、map_yamanote.png
使い方: 01 と同じ囲みで --with numpy --with matplotlib --with pillow python .../06_map.py
"""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.colors import ListedColormap

HERE, CACHE = Path(__file__).parent, Path('tmp/.cache/nearest-empty-land-tokyo')
names = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams['font.family'] = next(n for n in ('Noto Sans CJK JP', 'Noto Sans JP', 'IPAGothic', 'DejaVu Sans') if n in names)
z = np.load(CACHE / 'grid.npz')
pop, land = z['pop2000'], z['land']
y = json.loads((HERE / 'out/yamanote.json').read_text())
sh = json.loads((HERE / 'out/yamanote_shape.json').read_text())
rk = json.loads((HERE / 'out/rank.json').read_text())['JGD2000']['disc']
img = np.where(land < .5, 0, np.where(pop > 0, 1, 2))
cm = ListedColormap(['#cfe3f2', '#5b6770', '#f3efe2'])
ext = (138.0, 141.2, 34.5, 37.2)


def circ(ax, la, lo, r, **k):
    t = np.linspace(0, 2 * math.pi, 200)
    ax.plot(lo + r * np.cos(t) / (111.32 * math.cos(math.radians(la))), la + r * np.sin(t) / 110.95, **k)


for name, box, size in (('map_ladder', (138.85, 140.3, 35.1, 35.95), (16, 11.6)), ('map_yamanote', (139.0, 139.85, 35.35, 35.8), (16, 10.6))):
    fig, ax = plt.subplots(figsize=size)
    ax.imshow(img, extent=ext, cmap=cm, vmin=0, vmax=2, interpolation='nearest')
    for a in (sh['yamanote'], sh['fit']):
        a = np.array(a)
        ax.plot(a[:, 0], a[:, 1], color='#d00000', lw=3)
    ax.plot(139.7671, 35.6812, 'o', color='#d00000', ms=9)
    if name == 'map_ladder':
        for r in (10, 20, 30, 40, 50, 60):
            circ(ax, 35.6812, 139.7671, r, color='#888', lw=.8, ls=':')
            ax.text(139.7671, 35.6812 + r / 110.95, f'{r} km', fontsize=10, color='#555', clip_on=True)
        for A, lab, off in (('1', '1 km² 若洲', (.03, .01)), ('2', '2 km² 大井ふ頭', (-.21, .005)), ('5', '5 km² 羽田空港', (.03, -.005)), ('10', '10 km² 今熊山の西', (-.05, .035)), ('20', '20 km² 大山の北東', (.04, -.02)), ('100', '100 km² 丹沢', (-.1, -.085))):
            d, la, lo = rk[A]['centres'][0]
            circ(ax, la, lo, rk[A]['r'], color='#0050c8', lw=2.5)
            ax.text(lo + off[0], la + off[1], f'{lab} ({d} km)', fontsize=15, color='#003080', weight='bold', bbox=dict(fc='white', ec='none', alpha=.75, pad=1.5))
    ax.set_xlim(box[0], box[1]); ax.set_ylim(box[2], box[3])
    ax.set_aspect(1 / math.cos(math.radians(35.55)))
    ax.set_title('灰 = 人が住む 250 m マス、生成り = 人口 0 の陸、赤 = 山手線の内側と、同じ形が収まる所' + ('、青 = いちばん近い無人の丸' if name == 'map_ladder' else ''), fontsize=15)
    ax.text(.005, .008, '令和2年国勢調査 250 m メッシュ (総務省統計局) を加工。水面と山手線 © OpenStreetMap contributors', transform=ax.transAxes, fontsize=10, bbox=dict(fc='white', ec='none', alpha=.8))
    ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); fig.savefig(HERE / f'out/{name}.png', dpi=90); plt.close(fig)
