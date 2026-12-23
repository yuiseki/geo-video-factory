"""丹沢、房総、八王子の先、奥多摩、秩父の山を同じ物差しで比べる。01 のあとに流す。HF_PUBLISHED が要る。

  1. 四角の範囲ごとの、最大の無人の丸 (陸 95 % 以上)
  2. 標高と傾き: 地理院の標高タイル dem_png ズーム 12 (1 枚ずつ取り、tmp/.cache/gsi に置く)。山手線と同じ広さの丸の中で比べる
  3. 丹沢の丸の中の OSM の建物の数と名前 (ODbL)
  4. 国勢調査 1 km メッシュ 2005〜2020 で、同じ丸に人がいたか (過去の年は largest-empty-circle のキャッシュ)
  5. 皇居のまわりの 250 m マスの人口
出力: trial/out/why.json
"""
import io
import json
import math
import os
import time
import urllib.request
import zipfile
from pathlib import Path

import duckdb
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.signal import oaconvolve

HERE, CACHE = Path(__file__).parent, Path('tmp/.cache/nearest-empty-land-tokyo')
PAST, DEM = Path('tmp/.cache/largest-empty-circle/past'), Path('tmp/.cache/gsi/dem_png')
PUB = os.environ['HF_PUBLISHED']
LON0, LAT1, DX, DY, KY = 138.0, 37.2, 1 / 320, 1 / 480, 110.95
z = np.load(CACHE / 'grid.npz')
pop, land = z['pop2000'], z['land']
NY, NX = pop.shape
lat, lon = LAT1 - (np.arange(NY) + .5) * DY, LON0 + (np.arange(NX) + .5) * DX
out = {}
SX, SY = DX * 111.32 * math.cos(math.radians(35.5)), DY * KY

# 1
BOX = {'丹沢': (35.33, 35.60, 138.95, 139.30), '房総': (34.88, 35.45, 139.75, 140.45), '八王子とあきる野の先': (35.60, 35.72, 139.10, 139.30),
       '奥多摩': (35.72, 35.92, 138.80, 139.25), '秩父と名栗': (35.84, 36.10, 138.90, 139.30)}


def maxdisc(box):
    m = (lat[:, None] > box[0]) & (lat[:, None] < box[1]) & (lon[None] > box[2]) & (lon[None] < box[3])
    best = None
    for r in np.arange(.8, 9, .1):
        ny, nx = int(r / SY) + 1, int(r / SX) + 1
        yy, xx = np.mgrid[-ny:ny + 1, -nx:nx + 1]
        t = np.hypot(np.maximum(abs(yy) - .5, 0) * SY, np.maximum(abs(xx) - .5, 0) * SX) < r
        c = np.hypot(yy * SY, xx * SX) <= r
        ok = m & (oaconvolve((pop > 0).astype('f4'), t.astype('f4'), mode='same') < .5) & (oaconvolve(land, c.astype('f4'), mode='same') / c.sum() >= .95)
        if not ok.any():
            break
        y, x = np.argwhere(ok)[0]
        best = dict(r=round(float(r), 1), km2=round(math.pi * r * r, 1), centre=[round(float(lat[y]), 4), round(float(lon[x]), 4)])
    e = m & (land >= .5)
    best['empty_share'] = round(float((pop[e] == 0).mean()), 3)
    return best


out['maxdisc'] = {k: maxdisc(b) for k, b in BOX.items()}
print(out['maxdisc'])

# 2
Z = 12


def tile(x, y):
    p = DEM / f'{Z}/{x}/{y}.png'
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/dem_png/{Z}/{x}/{y}.png', timeout=30) as r:
            p.write_bytes(r.read())
        time.sleep(.3)
    a = np.asarray(Image.open(p).convert('RGB')).astype(np.int64)
    v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    return np.where(v == 8388608, np.nan, np.where(v > 8388608, v - 16777216, v) * .01)


def terrain(la, lo, r):
    n = 2 ** Z * 256
    px = (lo + 180) / 360 * n
    py = (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n
    m = 156543.034 * math.cos(math.radians(la)) / 2 ** Z
    k = r * 1000 / m
    x0, x1, y0, y1 = int((px - k) // 256), int((px + k) // 256), int((py - k) // 256), int((py + k) // 256)
    h = np.block([[tile(x, y) for x in range(x0, x1 + 1)] for y in range(y0, y1 + 1)])
    gy, gx = np.gradient(h, m)
    s = np.degrees(np.arctan(np.hypot(gx, gy)))
    yy, xx = np.mgrid[:h.shape[0], :h.shape[1]]
    c = (np.hypot(xx + x0 * 256 - px, yy + y0 * 256 - py) <= k) & np.isfinite(s)
    return dict(elev_min=round(float(h[c].min())), elev_med=round(float(np.median(h[c]))), elev_max=round(float(h[c].max())), slope_med=round(float(np.median(s[c])), 1),
                share_over30=round(float((s[c] >= 30).mean()), 3), share_under8=round(float((s[c] < 8).mean()), 3),
                under8_km2=round(float((s[c] < 8).sum()) * m * m / 1e6, 2), pixel_m=round(m, 1))


T = {'丹沢 (山手線の丸)': (35.5052, 139.1703, 4.46), '房総 (高宕山のまわり)': (35.2052, 139.9922, 4.46), '房総 (折木沢のまわり)': (35.199, 140.1047, 4.46), '今熊山のまわり': (35.701, 139.2047, 4.46), '奥多摩の町': (35.8094, 139.0970, 4.46), '檜原村の人里': (35.7270, 139.1000, 4.46)}
out['terrain'] = {}
for k, v in T.items():
    out['terrain'][k] = terrain(*v)
    d = np.hypot((lat[:, None] - v[0]) * KY, (lon[None] - v[1]) * 111.32 * math.cos(math.radians(v[0]))) <= v[2]
    out['terrain'][k].update(pop=int(pop[d].sum()), cells_with_people=int((pop[d] > 0).sum()), cells=int(d.sum()))
    print(k, out['terrain'][k])

# 3
R0 = 6378137.0
con = duckdb.connect()
con.execute("load spatial; set threads=2; set memory_limit='3GB'")
la, lo, r = 35.5052, 139.1703, 4.46
X, Y, S = R0 * math.radians(lo), R0 * math.log(math.tan(math.pi / 4 + math.radians(la) / 2)), 1 / math.cos(math.radians(la))
w = f"sqrt(power((bbox.xmin+bbox.xmax)/2-{X},2)+power((bbox.ymin+bbox.ymax)/2-{Y},2)) < {r * 1000 * S}"
b = con.execute(f"select name, building, round(way_area/{S * S}) from '{PUB}/osm-japan-src-2026-08/data/parquet/planet_osm_polygon.parquet' where building is not null and {w}").fetchall()
rd = con.execute(f"select highway, name, round(sum(ST_Length(way))/{S}/1000,1) from '{PUB}/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet' where highway is not null and {w} group by all order by 3 desc limit 25").fetchall()
out['osm'] = dict(buildings=len(b), named=[x for x in b if x[0]], roads=rd)
print(out['osm'])

# 4
def mesh1(codes):
    c = np.array(sorted(codes))
    return c // 1000000 / 1.5 + c // 1000 % 10 / 12 + c // 10 % 10 / 120, c // 10000 % 100 + 100 + c // 100 % 10 / 8 + c % 10 / 80


def read(year):
    if year == 2020:
        return {int(a): int(p) for a, p in con.execute(f"select KEY_CODE, sum(T001100001::int) from '{PUB}/estat-census-mesh-2020/data/parquet/T001100.parquet' group by 1").fetchall()}
    o = {}
    for f in (('13', '14', '19') if year == 2015 else ('5238', '5239', '5338', '5339')):  # 2015 年だけ県ごとの束
        with zipfile.ZipFile(PAST / f'{year}/{f}.zip') as zf:
            for ln in zf.read(zf.namelist()[0]).decode('cp932').splitlines():
                q = ln.split(',')
                if q[0].isdigit():
                    o[int(q[0])] = q
    return o


out['past'] = {}
for y in (2005, 2010, 2015, 2020):
    o = read(y)
    la0, lo0 = mesh1(o)
    ks = sorted(o)
    dy = np.maximum(abs(la0 + 1 / 240 - la) - 1 / 240, 0) * KY
    dx = np.maximum(abs(lo0 + 1 / 160 - lo) - 1 / 160, 0) * 111.32 * math.cos(math.radians(la))
    d = np.hypot(dx, dy)
    hit = [(k, o[k] if y == 2020 else o[k][:6]) for k, q in zip(ks, d) if q < r]
    out['past'][y] = dict(nearest_inhabited_km=round(float(d.min()), 2), cells_in_disc=[str(h) for h in hit])
    print(y, out['past'][y])

# 5
yi, xi = np.where((abs(lat[:, None] - 35.685) < .009) & (abs(lon[None] - 139.753) < .013))
g = pop[yi.min():yi.max() + 1, xi.min():xi.max() + 1]
print(lat[yi.min()], lon[xi.min()]); print(g)
print('disc neighbours: 丹沢の丸のまわり 2 km で人がいるマス')
d = np.hypot((lat[:, None] - la) * KY, (lon[None] - lo) * 111.32 * math.cos(math.radians(la)))
e = (d < r + 1.5) & (pop > 0)
print([(round(float(lat[y]), 4), round(float(lon[x]), 4), int(pop[y, x]), round(float(d[y, x]), 2)) for y, x in np.argwhere(e)])

# 6 関東の西の山を、山手線と同じ広さの丸で 0.02 度おきに調べる: 同じくらい急でも人はいるか
rows = []
for a in np.arange(35.38, 36.06, .03):
    for o_ in np.arange(138.78, 139.34, .035):
        d = np.hypot((lat[:, None] - a) * KY, (lon[None] - o_) * 111.32 * math.cos(math.radians(a))) <= r
        t = terrain(a, o_, r)
        rows.append(dict(lat=round(float(a), 3), lon=round(float(o_), 3), pop=int(pop[d].sum()), slope=t['slope_med'], flat=t['under8_km2'], elev=t['elev_med']))
out['survey'] = rows
like = [q for q in rows if 32.6 <= q['slope'] <= 34.6 and 0.5 <= q['flat'] <= 1.5]
print('調べた丸', len(rows), '丹沢と同じくらい急', len(like), 'うち無人', sum(q['pop'] == 0 for q in like), '人口の中央値', np.median([q['pop'] for q in like]))
print('無人の丸の全部', [q for q in rows if q['pop'] == 0])
print(sorted(like, key=lambda q: -q['pop'])[:12])
low = [q for q in like if q['elev'] <= 900]
print('標高の中央値 900 m 以下', len(low), '無人', [q for q in low if q['pop'] == 0])
(HERE / 'out/why.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str))
