"""山手線の内側と同じ広さの丸と、同じ形 (回転あり) が、人口 0 の土地にいちばん近く収まる場所を探す。

01 のあとに流す。HF_PUBLISHED が要る。山手線の線は OSM (ODbL) の関係の線 (planet_osm_line の name に山手線)。
丸の感度: 陸の割合の下限、起点 (東京駅、日本橋、新宿駅、都庁)、人口の下限 (1 人、3 人、10 人以下を無人とみなす) を変える。
出力: trial/out/yamanote.json と yamanote_shape.json (経緯度の輪)
"""
import json
import math
import os
from pathlib import Path

import duckdb
import numpy as np
import shapely
from scipy.signal import oaconvolve

HERE, CACHE = Path(__file__).parent, Path('tmp/.cache/nearest-empty-land-tokyo')
PUB = os.environ['HF_PUBLISHED']
LON0, LAT1, DX, DY = 138.0, 37.2, 1 / 320, 1 / 480
KY, KX = 110.95, 111.32 * math.cos(math.radians(35.6))
SX, SY = DX * KX, DY * KY
z = np.load(CACHE / 'grid.npz')
pop, land = z['pop2000'], z['land']
NY, NX = pop.shape
lat = LAT1 - (np.arange(NY) + .5) * DY
lon = LON0 + (np.arange(NX) + .5) * DX


def dist(la, lo):
    return np.hypot((lat[:, None] - la) * KY, (lon[None] - lo) * 111.32 * np.cos(np.radians((lat[:, None] + la) / 2)))


ORI = {'東京駅': (35.6812, 139.7671), '新宿駅': (35.6900, 139.7004), '日本橋': (35.6840, 139.7745), '都庁': (35.6896, 139.6917)}


def disc(A, minland=.95, thr=0, origin='東京駅'):
    R = math.sqrt(A / math.pi)
    ny, nx = int(R / SY) + 1, int(R / SX) + 1
    yy, xx = np.mgrid[-ny:ny + 1, -nx:nx + 1]
    touch = np.hypot(np.maximum(abs(yy) - .5, 0) * SY, np.maximum(abs(xx) - .5, 0) * SX) < R
    ins = np.hypot(yy * SY, xx * SX) <= R
    ok = (oaconvolve((pop > thr).astype(np.float32), touch.astype(np.float32), mode='same') < .5) & \
         (oaconvolve(land, ins.astype(np.float32), mode='same') / ins.sum() >= minland)
    ok[:ny] = ok[-ny:] = False
    ok[:, :nx] = ok[:, -nx:] = False
    d = np.where(ok, dist(*ORI[origin]), 1e9)
    y, x = np.unravel_index(d.argmin(), d.shape)
    return dict(km2=round(A, 1), r=round(R, 2), centre=[round(lat[y], 4), round(lon[x], 4)], km=round(float(d[y, x]), 1), edge_km=round(float(d[y, x]) - R, 1))


con = duckdb.connect()
con.execute("load spatial; set threads=2; set memory_limit='3GB'")
R0 = 6378137.0
mx = lambda lo: R0 * math.radians(lo)
my = lambda la: R0 * math.log(math.tan(math.pi / 4 + math.radians(la) / 2))
rows = con.execute(f"""select ST_AsWKB(way), name from '{PUB}/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet'
  where bbox.xmin < {mx(139.80)} and bbox.xmax > {mx(139.68)} and bbox.ymin < {my(35.75)} and bbox.ymax > {my(35.60)}
    and railway = 'rail' and name like '%山手線%'""").fetchall()
print('lines', len(rows), {r[1] for r in rows})
ln = shapely.unary_union([shapely.from_wkb(bytes(r[0])) for r in rows])
# 線を 60 m 太らせて輪にし、いちばん大きい穴を山手線の内側とする
fat = shapely.union_all([ln.buffer(75)])
hole = max((shapely.Polygon(h) for g in shapely.get_parts(fat) for h in g.interiors), key=lambda g: g.area).buffer(75)


def inv(xy):
    return np.column_stack([np.degrees(xy[:, 0] / R0), np.degrees(2 * np.arctan(np.exp(xy[:, 1] / R0)) - math.pi / 2)])


ring = shapely.transform(hole.simplify(20), inv)
km = shapely.transform(ring, lambda p: np.column_stack([(p[:, 0] - 139.73) * 111.32 * math.cos(math.radians(35.68)), (p[:, 1] - 35.68) * KY]))
km = shapely.affinity.translate(km, -km.centroid.x, -km.centroid.y)
A = km.area
print('山手線の内側 km2', round(A, 2))
out = dict(yamanote_km2=round(A, 2), disc={}, sens={})
for a in (5, 6, 8, 10, 20, 40, 50, A, 80, 100, 120, 150, 200):
    out['disc'][str(round(a, 1))] = disc(a)
for o in ORI:
    out['sens'][f'起点 {o}'] = {a: disc(b, origin=o) for a, b in (('10', 10), ('山手線', A), ('100', 100))}
for m in (.8, .9, .98):
    out['sens'][f'陸 {m}'] = {a: disc(b, minland=m) for a, b in (('10', 10), ('山手線', A), ('100', 100))}
for t in (3, 10):
    out['sens'][f'{t} 人以下を無人とみなす'] = {a: disc(b, thr=t) for a, b in (('10', 10), ('山手線', A), ('100', 100))}
D = dist(*ORI['東京駅'])
best = []
cells = [(y, x) for y in range(-25, 26) for x in range(-25, 26)]
for ang in range(0, 360, 10):
    g = shapely.affinity.rotate(km, ang, origin=(0, 0))
    k = 26
    boxes = shapely.box(*[np.array(v) for v in zip(*[((x - .5) * SX, (-y - .5) * SY, (x + .5) * SX, (-y + .5) * SY) for y in range(-k, k + 1) for x in range(-k, k + 1)])])
    f = (shapely.area(shapely.intersection(boxes, g)) / (SX * SY)).reshape(2 * k + 1, 2 * k + 1).astype(np.float32)
    # 畳み込みは核を裏返すので、裏返して渡す
    hit = oaconvolve((pop > 0).astype(np.float32), (f > .001).astype(np.float32)[::-1, ::-1], mode='same')
    wet = oaconvolve(land, f[::-1, ::-1], mode='same') / f.sum()
    ok = (hit < .5) & (wet >= .95)
    ok[:k] = ok[-k:] = False
    ok[:, :k] = ok[:, -k:] = False
    d = np.where(ok, D, 1e9)
    y, x = np.unravel_index(d.argmin(), d.shape)
    best.append((round(float(d[y, x]), 1), ang, round(lat[y], 4), round(lon[x], 4)))
best.sort()
print('shape fit', best[:6], '... unrotated', [b for b in best if b[1] == 0])
out['shape'] = [dict(km=b[0], rotate_deg=b[1], centre=[b[2], b[3]]) for b in best]
g = shapely.affinity.rotate(km, best[0][1], origin=(0, 0))
cla, clo = best[0][2], best[0][3]
fit = [[clo + x / (111.32 * math.cos(math.radians(cla))), cla + y / KY] for x, y in g.exterior.coords]
(HERE / 'out/yamanote_shape.json').write_text(json.dumps(dict(yamanote=[list(p) for p in ring.exterior.coords], fit=fit)))
(HERE / 'out/yamanote.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
for k, v in out['disc'].items():
    print(k, v)
for k, v in out['sens'].items():
    print(k, v)
for lim in (5, 10, 20, 30, 40, 50, 60):
    m = (D <= lim) & (land >= .5)
    print('within', lim, 'km: empty share of land cells', round(float((pop[m] == 0).mean()), 3), 'pop', int(pop[D <= lim].sum()))
