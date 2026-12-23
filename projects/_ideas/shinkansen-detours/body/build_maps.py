"""地図の下絵を 1 度だけ作る。国土地理院の標高タイルから、陰影の画 (base-<名前>.png) と標高 (base-<名前>-dem.png、16 ビット、m)。

  python3 body/build_maps.py            無い物だけ作る
  python3 body/build_maps.py tokai      名前を挙げた物を作り直す

出力は tmp/.cache/shinkansen-detours/。範囲と大きさは common.py の SPEC。標高タイルの読み方は trial/terrain.py。
手元に無いタイルは地理院のサーバーから取る (出典: 国土地理院 地理院タイル)。
"""
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

sys.path.insert(0, str(C.PROJ / 'trial'))
import terrain  # noqa: E402


def build(name):
    west, south, east, north, w, z, high = C.SPEC[name]
    k = w / (east - west)
    h = round((C.merc(north) - C.merc(south)) * k)
    grid, lons, lats = terrain.Dem(z).grid(west - 0.02, south - 0.02, east + 0.02, north + 0.02)
    grid = np.nan_to_num(np.maximum(grid, 0)).astype(np.float32)
    ys = C.merc(lats)
    lon = west + (np.arange(w) + 0.5) / k
    m = C.merc(north) - (np.arange(h) + 0.5) / k
    xx, yy = np.meshgrid(((lon - lons[0]) / (lons[1] - lons[0])).astype(np.float32), ((ys[0] - m) / (ys[0] - ys[1])).astype(np.float32))
    step = (lons[1] - lons[0]) * k  # 標高の 1 画素が下絵の何画素か
    if step < 1:
        grid = cv2.GaussianBlur(grid, (0, 0), 0.5 / step)
    g = cv2.remap(grid, xx, yy, cv2.INTER_LINEAR)
    sea = g <= 0
    if step > 1:
        g = cv2.GaussianBlur(g, (0, 0), 0.8 * step)
    metres = 111320 * math.cos(math.radians((south + north) / 2)) / k
    dy, dx = np.gradient(g, metres)
    shade = np.clip(0.5 + (dx - dy) * 0.9 * max(1, metres / 60), 0, 1)[..., None]
    t = np.clip(g / high, 0, 1)[..., None]
    c = (np.array([60, 58, 64.0]) + np.array([80, 76, 70.0]) * t) * (0.45 + 0.85 * shade)
    c[sea] = C.BG
    C.CACHE.mkdir(parents=True, exist_ok=True)
    tmp = C.CACHE / f'base-{name}.tmp.png'
    Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(tmp)
    tmp.replace(C.CACHE / f'base-{name}.png')
    Image.fromarray(np.clip(g, 0, 65535).astype(np.uint16)).save(C.CACHE / f'base-{name}-dem.png')
    print('wrote', name, (w, h))


def gap_lines():
    """関ケ原の切れ目を通る 3 本 (東海道新幹線、東海道本線、名神高速道路) の線の形。trial/01_extract_rail.py の抽出から、峠のまわりだけを切る。"""
    import json

    import pyarrow.parquet as pq
    import shapely

    t = pq.read_table(C.ROUTE / 'sekigahara_lines.parquet', columns=['name', 'geom']).to_pandas()
    box = shapely.box(136.15, 35.22, 136.75, 35.47)
    out = {}
    for key, pick in (('東海道本線', t.name == '東海道本線'), ('名神高速道路', t.name == '名神高速道路')):
        g = shapely.from_wkb(t[pick].geom.to_list())
        if abs(shapely.get_coordinates(g[0])[0, 0]) > 360:  # Web メルカトルなら経度と緯度に直す
            g = shapely.transform(g, lambda p: np.stack([np.degrees(p[:, 0] / 6378137), np.degrees(2 * np.arctan(np.exp(p[:, 1] / 6378137)) - np.pi / 2)], 1))
        parts = [shapely.intersection(x, box) for x in g]
        out[key] = [np.round(shapely.get_coordinates(q), 5).tolist() for p in parts if not p.is_empty for q in getattr(p, 'geoms', [p]) if q.geom_type == 'LineString']
    (C.CACHE / 'gap_lines.json').write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
    print('wrote gap_lines', {k: len(v) for k, v in out.items()})


if __name__ == '__main__':
    if 'gap' in sys.argv[1:] or not (C.CACHE / 'gap_lines.json').exists():
        gap_lines()
        sys.argv = [a for a in sys.argv if a != 'gap']
        if len(sys.argv) == 1 and all((C.CACHE / f'base-{n}.png').exists() for n in C.SPEC):
            sys.exit()
    for n in sys.argv[1:] or [n for n in C.SPEC if not (C.CACHE / f'base-{n}.png').exists()]:
        build(n)
