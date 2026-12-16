"""東京スカイツリーの幅の表を、LOD3 の模型 (packages/pipeline/landmarks/tokyo_skytree) から書く。

朝夕の太陽の方位 (約 120〜135 度と 225〜242 度) は南北の軸をはさんで鏡写しで、三角形の頂点は北を向くので、
朝と夕方の塔の見かけの幅は同じ。方位 125 度から見た 1 m ごとの幅を、外形 (輪郭) と不透明 (鋼材が覆う幅) の
2 つで書く。遠い影は太陽の円盤でぼやけてトラスの隙間がならされるので、影の濃さは不透明な幅で決まる。
使い方: python -I tower_width.py  (uv run --no-project --with numpy,shapely)。trial/out/tower_width.csv を書く。
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / 'packages' / 'pipeline').is_dir())
sys.path.insert(0, str(REPO / 'packages' / 'pipeline'))
from landmarks.tokyo_skytree import silhouette  # noqa: E402

VIEW_AZ = 125.0

if __name__ == '__main__':
    hs = np.arange(0, 634.5, 1.0)
    op, ou = silhouette.opaque_width(VIEW_AZ, hs), silhouette.outer_width(VIEW_AZ, hs)
    out = HERE / 'out' / 'tower_width.csv'
    with open(out, 'w') as f:
        f.write('height_m,opaque_m,outline_m\n')
        f.writelines(f'{h:.0f},{a:.3f},{b:.3f}\n' for h, a, b in zip(hs, op, ou))
    print(out)
