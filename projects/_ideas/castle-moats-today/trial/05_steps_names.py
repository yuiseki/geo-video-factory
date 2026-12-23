"""消えた堀の跡に、段差と名前が残っているかを調べる (02 の後に流す。再現の手順は 01_osm.py の冒頭)。

使い方 (上限の中で): python3 05_steps_names.py <planet_osm_*.parquet のあるフォルダ>
1. 段差: 地理院の標高 DEM5A (5 m の格子、z15) を読む。いまは水が無い堀の中心線の点ごとに、
   線の両側 (線から 25〜45 m) の標高の中央値との差を出す。両側とも 0.5 m より高ければ「くぼみ」と数える。
   DEM5A は建物を取り除いた地面。盛り土や地下の工事でできた段差も入るので、見つけるための目安に使う。
2. 名前: 堀の線から 150 m 以内にある地名、停留所、交差点、通りのうち、名前に「堀」か「濠」が付くもの。
出力: research/steps.csv、research/moat-names.csv
"""
import csv
import math
import sys
from pathlib import Path

import cv2
import duckdb
import numpy as np

from castles import C
from tiles import CACHE, mosaic, to_ll

OUT = Path(__file__).resolve().parents[1] / 'research'
R = 6378137


def dem(c, shape, x0, y0):
    im, (a, b), _ = mosaic('dem5a_png', c['lat'], c['lon'], c['half'] + 60, 15)
    p = np.asarray(im).astype(np.int64)
    v = p[..., 0] * 65536 + p[..., 1] * 256 + p[..., 2]
    h = np.where(v < 2 ** 23, v, v - 2 ** 24) * .01
    h = np.where((v == 2 ** 23) | (p[..., :3].min(2) == 255), np.nan, h).astype(np.float32)
    # z15 の画素を、堀の画像 (z16) の画素に合わせる
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32)
    return cv2.remap(h, ((xx + x0 + .5) / 2 - a - .5).astype(np.float32), ((yy + y0 + .5) / 2 - b - .5).astype(np.float32), cv2.INTER_NEAREST,
                     borderValue=float('nan'))


rows, names = [], []
con = duckdb.connect()
con.execute("set memory_limit='3GB'; set threads=2; install spatial; load spatial")
for name, c in C.items():
    z = np.load(CACHE / 'masks' / f'{name}.npz')
    k, w, lab, m = z['k'], z['w'], z['lab'], z['m']
    x0, y0, mpp = int(z['x0']), int(z['y0']), float(z['mpp'])
    h = dem(c, k.shape, x0, y0)
    ys, xs = np.nonzero(k & (lab >= 2))
    got = []
    for y, x in zip(ys, xs):
        a = k[max(0, y - 8):y + 9, max(0, x - 8):x + 9]
        q = np.argwhere(a) - [min(8, y), min(8, x)]
        if len(q) < 6:
            continue
        d = np.linalg.svd(q - q.mean(0))[2][0]      # 線の向き (y, x)
        n = np.array([-d[1], d[0]])
        s = []
        for sign in (1, -1):
            v = [h[int(round(y + sign * n[0] * r / mpp)), int(round(x + sign * n[1] * r / mpp))]
                 for r in range(25, 46, 4)
                 if 0 <= y + sign * n[0] * r / mpp < h.shape[0] - 1 and 0 <= x + sign * n[1] * r / mpp < h.shape[1] - 1]
            s.append(np.nanmedian(v) if v and not np.all(np.isnan(v)) else np.nan)
        if np.isnan(h[y, x]) or np.isnan(s).any():
            continue
        got.append((w[y, x], min(s) - h[y, x], np.mean(s) - h[y, x], y, x))
    g = np.array(got)
    if len(g):
        hol = g[:, 1] >= .5
        # 深いくぼみのうち、まとまって続く所を 1 つ挙げる
        t = np.zeros(k.shape, np.uint8)
        for r in g[hol]:
            t[int(r[3]), int(r[4])] = 1
        n, cl, st, ce = cv2.connectedComponentsWithStats(cv2.dilate(t, np.ones((5, 5))))
        big = max(range(1, n), key=lambda i: st[i, cv2.CC_STAT_AREA]) if n > 1 else 0
        spot = ('', '', '', '')
        if big:
            q = [r for r in g[hol] if cl[int(r[3]), int(r[4])] == big]
            lat, lon = to_ll(x0 + np.median([r[4] for r in q]), y0 + np.median([r[3] for r in q]), 16)
            spot = (round(sum(r[0] for r in q)), round(float(np.median([r[1] for r in q])), 1), round(lat, 5), round(lon, 5))
        rows.append([name, round(g[:, 0].sum()), round(100 * g[hol, 0].sum() / g[:, 0].sum()), round(float(np.median(g[:, 2])), 2), *spot])
        print(rows[-1], flush=True)
    # 名前
    near = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * round(150 / mpp) + 1,) * 2))
    mx, my = R * math.radians(c['lon']), R * math.asinh(math.tan(math.radians(c['lat'])))
    H = c['half'] / math.cos(math.radians(c['lat']))
    size = 256 * 2 ** 16
    for t, cols in (('point', "coalesce(place, highway, railway, public_transport, amenity, '')"), ('line', "coalesce(highway, waterway, '')"),
                    ('polygon', '''coalesce(place, leisure, boundary, amenity, "natural", '')''')):
        f = f'{sys.argv[1]}/planet_osm_{t}.parquet'
        try:
            r = con.execute(f"""select distinct name, {cols} k, st_x(st_centroid(g)) x, st_y(st_centroid(g)) y from
              (select *, way::geometry g from read_parquet('{f}') where regexp_matches(name, '堀|濠')) where st_x(st_centroid(g)) between {mx - H} and {mx + H}
              and st_y(st_centroid(g)) between {my - H} and {my + H}""").fetchall()
        except Exception as e:
            sys.exit(f'{t}: {e}')
        for nm, kk, x, y in r:
            px, py = x / (2 * math.pi * R) * size + size / 2 - x0, size / 2 - y / (2 * math.pi * R) * size - y0
            if 0 <= px < near.shape[1] and 0 <= py < near.shape[0] and near[int(py), int(px)]:
                names.append([name, nm, t, kk])
with open(OUT / 'steps.csv', 'w', newline='') as f:
    csv.writer(f).writerows([['城', '調べた長さm', '両側より0.5m以上低い%', '両側との差の中央値m', 'まとまったくぼみの長さm', 'その深さm', '緯度', '経度'], *rows])
with open(OUT / 'moat-names.csv', 'w', newline='') as f:
    csv.writer(f).writerows([['城', '名前', '形', '種類'], *sorted({tuple(x) for x in names})])
