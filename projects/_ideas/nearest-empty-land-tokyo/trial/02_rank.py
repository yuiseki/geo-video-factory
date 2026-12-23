"""人口 0 の土地を、広さの下限ごとに東京駅から近い順に並べる。01_grid.py のあとに流す。

物差しは 3 つ。
  塊: 陸が半分以上で人口 0 のマスを、辺でつないだ塊 (陸の面積の合計)。細い帯でも、つながれば 1 つと数える。
  太い塊: 塊から、幅 750 m (3x3 マス) の四角が入らない細い所を落として、つなぎ直した塊。
  丸: 面積が下限と同じ円がそっくり収まる所。円の中は人口 0 で、陸が 95 % 以上。
距離: 東京駅 (35.6812, 139.7671) から、塊のいちばん近いマスの中心まで。丸は円の中心と縁まで。
出力: trial/out/rank.json と標準出力。キャッシュに塊の番号 labels.npz
使い方: 01 と同じ囲みで --with numpy --with scipy --with pyarrow python .../02_rank.py
"""
import json
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

HERE = Path(__file__).parent
CACHE = Path('tmp/.cache/nearest-empty-land-tokyo')
LON0, LAT1, DX, DY = 138.0, 37.2, 1 / 320, 1 / 480
TLAT, TLON = 35.6812, 139.7671
z = np.load(CACHE / 'grid.npz')
land = z['land']
NY, NX = land.shape
lat = LAT1 - (np.arange(NY) + .5) * DY
lon = LON0 + (np.arange(NX) + .5) * DX
KY = 110.95
kx = 111.32 * np.cos(np.radians(lat))
cell = (KY * DY * kx * DX)[:, None] * np.ones((1, NX))
dist = np.hypot((lat[:, None] - TLAT) * KY, (lon[None] - TLON) * 111.32 * np.cos(np.radians((lat[:, None] + TLAT) / 2)))
AREAS = [0.5, 1, 2, 3, 5, 10, 20, 30, 50, 100, 200, 500]


def comps(mask, area):
    lab, n = nd.label(mask)
    idx = np.arange(1, n + 1)
    a = nd.sum_labels(area, lab, idx)
    d = nd.minimum(dist, lab, idx)
    pos = nd.minimum_position(dist, lab, idx)
    com = nd.center_of_mass(mask, lab, idx)
    out = [dict(id=int(i), km2=round(float(a[i - 1]), 2), km=round(float(d[i - 1]), 1),
                near=[round(float(lat[pos[i - 1][0]]), 4), round(float(lon[pos[i - 1][1]]), 4)],
                mid=[round(float(LAT1 - (com[i - 1][0] + .5) * DY), 4), round(float(LON0 + (com[i - 1][1] + .5) * DX), 4)]) for i in idx]
    return lab, sorted(out, key=lambda x: x['km'])


def first(rows):
    return {A: next(({k: r[k] for k in ('id', 'km2', 'km', 'near', 'mid')} for r in rows if r['km2'] >= A), None) for A in AREAS}


def discs(empty):
    """円の半径ごとに、中心のマスが条件を満たすか。円に触れるマスは全部人口 0。"""
    # 局所の平面 (緯度 35.7 度) での人のいるマス (四角) までの距離
    out = {}
    pop = ~empty & (land >= 0) & (POP > 0)
    sx, sy = DX * 111.32 * np.cos(np.radians(35.7)), DY * KY
    for A in AREAS[:-1]:
        R = (A / np.pi) ** .5
        ny, nx = int(R / sy) + 1, int(R / sx) + 1
        yy, xx = np.mgrid[-ny:ny + 1, -nx:nx + 1]
        gap = np.hypot(np.maximum(abs(yy) - .5, 0) * sy, np.maximum(abs(xx) - .5, 0) * sx)
        touch = (gap < R).astype(np.float32)
        inside = (np.hypot(yy * sy, xx * sx) <= R).astype(np.float32)
        from scipy.signal import oaconvolve
        bad = oaconvolve(pop.astype(np.float32), touch, mode='same') > .5
        wet = oaconvolve(land, inside, mode='same') / inside.sum()
        ok = ~bad & (wet >= .95)
        ok[:ny] = ok[-ny:] = False
        ok[:, :nx] = ok[:, -nx:] = False
        lab, n = nd.label(ok, np.ones((3, 3)))
        rows = []
        for i in range(1, n + 1):
            y, x = nd.minimum_position(dist, lab, i) if n < 60 else (None, None)
            if y is None:
                break
            rows.append((round(float(dist[y, x]), 1), round(float(lat[y]), 4), round(float(lon[x]), 4)))
        if n >= 60:
            pos = nd.minimum_position(dist, lab, np.arange(1, n + 1))
            rows = [(round(float(dist[y, x]), 1), round(float(lat[y]), 4), round(float(lon[x]), 4)) for y, x in pos]
        out[A] = dict(r=round(R, 2), centres=sorted(rows)[:14])
    return out


res = {}
for name, POP, thr in (('JGD2000', z['pop2000'], .5), ('JGD2011', z['pop2011'], .5), ('陸 90 % 以上', z['pop2000'], .9)):
    empty = (POP == 0) & (land >= thr)
    a = cell * land
    lab, rows = comps(empty, a)
    thick = nd.binary_opening(empty, np.ones((3, 3)))
    lab2, rows2 = comps(thick, a)
    res[name] = dict(blob=first(rows), thick=first(rows2))
    if thr == .5:
        res[name]['disc'] = discs(empty)
    if name == 'JGD2000':
        np.savez_compressed(CACHE / 'labels.npz', lab=lab, thick=lab2)
        res[name]['blob_list'] = [r for r in rows if r['km2'] >= 1 and r['km'] < 70]
        res[name]['thick_list'] = [r for r in rows2 if r['km2'] >= 1 and r['km'] < 70]
        tot = sorted(rows, key=lambda r: -r['km2'])[:6]
        print('largest', tot)
(HERE / 'out').mkdir(exist_ok=True)
(HERE / 'out/rank.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
for n, v in res.items():
    for k in ('blob', 'thick'):
        print('==', n, k)
        for A, r in v[k].items():
            print(A, r)
    if 'disc' in v:
        print('== disc', n)
        for A, r in v['disc'].items():
            print(A, r['r'], r['centres'][:9])
for k in ('blob_list', 'thick_list'):
    print('==', k)
    for r in res['JGD2000'][k][:75]:
        print(r['km'], r['km2'], r['near'], r['mid'], r['id'])
