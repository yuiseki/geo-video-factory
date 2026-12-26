"""描画に要る下絵とデータを、小さくまとめて tmp/.cache/straightest-road-render/ に置く (母艦で 1 回だけ流す)。

  python3 body/prepare.py            全部
  python3 body/prepare.py photos     名前を並べると、その部分だけ (relief、photos、roads、data)

読む物: tmp/.cache/straightest-road/ (trial/01〜08 の結果)、tmp/.cache/first-sunrise/coast.npz (海岸線)、
        地理院タイル (標高 dem_png、空中写真 seamlessphoto のズーム 14 以上)。OSM の公開サーバーは呼ばない。
タイルは tmp/.cache/straightest-road/tiles/ に取り置く (描画機へは送らない)。
"""
import csv
import json
import math
import sys
import time
import urllib.request
from pathlib import Path

import cv2
import numpy as np
import pyarrow.compute as pc
import pyarrow.parquet as pq
from PIL import Image
from pyproj import Geod

import tone

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'AGENTS.md').exists())
SRC = ROOT / 'tmp/.cache/straightest-road'
OUT = ROOT / 'tmp/.cache/straightest-road-render'
TILES = SRC / 'tiles'
SHARED = ROOT / 'tmp/.cache/gsi'
GEOD = Geod(ellps='GRS80')
LAND, SEA = (58, 56, 62), (22, 22, 29)

merc = lambda lat: np.degrees(np.arcsinh(np.tan(np.radians(lat))))
unmerc = lambda m: np.degrees(np.arctan(np.sinh(np.radians(m))))


def tile(kind, z, x, y):
    ext = 'png' if kind == 'dem_png' else 'jpg'
    for p in (SHARED / kind / str(z) / str(x) / f'{y}.{ext}', TILES / kind / str(z) / str(x) / f'{y}.{ext}'):
        if p.exists():
            return p if p.stat().st_size else None
    p.parent.mkdir(parents=True, exist_ok=True)
    try:
        r = urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/{kind}/{z}/{x}/{y}.{ext}', headers={'User-Agent': 'geo-video-render'})
        p.write_bytes(urllib.request.urlopen(r, timeout=30).read())
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        p.write_bytes(b'')  # 海など、タイルが無い所
    time.sleep(0.25)
    return p if p.stat().st_size else None


def txy(z, lon, lat):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - merc(lat) / 180) / 2 * n


def mosaic(kind, z, west, south, east, north):
    """タイルを並べた絵と、その左上 (経度, メルカトルの緯度) と、1 度あたりの画素。"""
    x0, y0 = (int(v) for v in txy(z, west, north))
    x1, y1 = (int(v) for v in txy(z, east, south))
    a = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256, 3), np.uint8)
    if kind == 'dem_png':
        a[:] = (128, 0, 0)
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            p = tile(kind, z, x, y)
            if p:
                a[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = np.asarray(Image.open(p).convert('RGB'))
    n = 2 ** z
    return a, x0 / n * 360 - 180, 180 - y0 / n * 360, 256 * n / 360


def elevation(a):
    v = a[..., 0].astype(np.int64) * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(v > 2 ** 23, v - 2 ** 24, v) * 0.01
    return np.where(v == 2 ** 23, np.nan, h)


LAYERS = {}


def save(name, a, west, north_m, k, q=None):
    f = f'{name}.jpg' if q else f'{name}.png'
    Image.fromarray(a).save(OUT / f, **({'quality': q} if q else {}))
    LAYERS[name] = dict(file=f, west=west, north=north_m, k=k, w=a.shape[1], h=a.shape[0])
    print('layer', name, a.shape)


def coast_mask(west, north_m, k, w, h):
    z = np.load(ROOT / 'tmp/.cache/first-sunrise/coast.npz')
    m = np.zeros((h, w), np.uint8)
    for r in np.split(z['pts'], np.cumsum(z['n'])[:-1]):
        q = np.stack([(r[:, 0] - west) * k, (north_m - merc(r[:, 1])) * k], 1)
        if q[:, 0].max() < 0 or q[:, 0].min() > w or q[:, 1].max() < 0 or q[:, 1].min() > h:
            continue
        cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return m


def road_segments(west, south, east, north, kinds=('road',)):
    f = (pc.field('x1') > math.radians(west) * 6378137) & (pc.field('x1') < math.radians(east) * 6378137) & \
        (pc.field('y1') > math.radians(float(merc(south))) * 6378137) & (pc.field('y1') < math.radians(float(merc(north))) * 6378137)
    t = pq.read_table(SRC / 'segments.parquet', columns=['kind', 'highway', 'ref', 'name', 'x1', 'y1', 'x2', 'y2'], filters=f).to_pandas()
    t = t[t.kind.isin(kinds)]
    for i in (1, 2):
        t[f'lon{i}'] = np.degrees(t[f'x{i}'] / 6378137)
        t[f'm{i}'] = np.degrees(t[f'y{i}'] / 6378137)
    return t


def relief(name, west, south, east, north, w, z, high, roads=False):
    k = w / (east - west)
    h = round(float(merc(north) - merc(south)) * k)
    north_m = float(merc(north))
    a, tw, tn, tk = mosaic('dem_png', z, west - 0.02, south - 0.02, east + 0.02, north + 0.02)
    g = elevation(a)
    valid = (~np.isnan(g)).astype(np.float32)
    g = np.nan_to_num(np.maximum(g, 0)).astype(np.float32)
    xx, yy = np.meshgrid(((west + (np.arange(w) + 0.5) / k) - tw) * tk, (tn - (north_m - (np.arange(h) + 0.5) / k)) * tk)
    step = k / tk
    if step < 1:
        g = cv2.GaussianBlur(g, (0, 0), 0.5 / step)
    g = cv2.remap(g, xx.astype(np.float32), yy.astype(np.float32), cv2.INTER_LINEAR)
    land = cv2.remap(valid, xx.astype(np.float32), yy.astype(np.float32), cv2.INTER_LINEAR)
    if step > 1:
        g = cv2.GaussianBlur(g, (0, 0), 0.8 * step)
        land = cv2.GaussianBlur(land, (0, 0), 0.5 * step)
    land = np.maximum(np.clip((land - 0.5) * 6 + 0.5, 0, 1), coast_mask(west, north_m, k, w, h) / 255.0)[..., None]
    metres = 111320 * math.cos(math.radians((south + north) / 2)) / k
    dy, dx = np.gradient(g, metres)
    shade = np.clip(0.5 + (dx - dy) * 0.9 * max(1, metres / 60), 0, 1)[..., None]
    t = np.clip(g / high, 0, 1)[..., None]
    c = (np.array(LAND, 'f4') + np.array([70, 68, 66.0]) * t) * (0.5 + 0.8 * shade)
    c = c * land + np.array(SEA, 'f4') * (1 - land)
    c = np.clip(c, 0, 255).astype(np.uint8)
    if roads:
        r = road_segments(west, south, east, north)
        p = np.stack([(r.lon1 - west) * k, (north_m - r.m1) * k, (r.lon2 - west) * k, (north_m - r.m2) * k], 1)
        b = c.copy()
        cv2.polylines(b, list(np.round(p * 16).astype(np.int32).reshape(-1, 2, 2)), False, (150, 148, 152), 1, cv2.LINE_AA, 4)
        c = cv2.addWeighted(b, 0.6, c, 0.4, 0)
    save(name, c, west, north_m, k)


def photo(name, z, lat, lon, nx, ny):
    cx, cy = txy(z, lon, lat)
    n = 2 ** z
    west, north = (int(cx) - nx // 2) / n * 360 - 180, float(unmerc(180 - (int(cy) - ny // 2) / n * 360))
    east, south = (int(cx) - nx // 2 + nx - 0.5) / n * 360 - 180, float(unmerc(180 - (int(cy) - ny // 2 + ny - 0.5) / n * 360))
    a, tw, tn, tk = mosaic('seamlessphoto', z, west + 1e-9, south, east, north - 1e-9)
    save(name, a, tw, tn, tk, q=90)


def chord(a, b):
    return dict(a=[float(v) for v in a], b=[float(v) for v in b], km=GEOD.inv(a[1], a[0], b[1], b[0])[2] / 1000)


# 測った線。始点と終点は refined_w*_g60.csv の値 (緯度, 経度)
CHORDS = {
    'r12': ((43.29895, 141.85054), (43.55732, 141.92659)),      # W = 20 m、29.38 km
    'r12w5': ((43.29982, 141.85095), (43.42192, 141.88678)),    # W = 5 m、13.88 km
    'tok30': ((43.31381, 143.31326), (43.04101, 143.25177)),    # 東3線と国道273号、30.74 km (食い違いあり)
    'h5': ((43.29487, 143.32299), (43.05531, 143.26898)),       # 東5線、W = 5 m、27.00 km (北から南へ)
    'h6': ((43.31253, 143.33396), (43.09353, 143.28448)),       # 東6線、W = 5 m、24.68 km
    'ten': ((43.90672, 144.79946), (43.89107, 144.44853)),      # 天に続く道、28.17 km
    'aqua': ((35.515586, 139.799081), (35.438249, 139.912934)),  # 東京湾アクアライン、13.4 km
    'ohtawara': ((36.93073, 139.92878), (36.83540, 139.98516)),  # 大田原広域農道、11.73 km
    'kanetsu': ((36.785414, 138.932183), (36.861359, 138.878997)),  # 関越トンネル付近、9.7 km
    'muroran': None,
}
CRANK = (43.1652, 143.2798)


def along(seg, a, b):
    """区間の中点が、弦 a→b のどこにあるか (km) と、弦からの横ずれ (m)。"""
    az, _, d = GEOD.inv(a[1], a[0], b[1], b[0])
    lon, lat = (seg[:, 0] + seg[:, 2]) / 2, (seg[:, 1] + seg[:, 3]) / 2
    az2, _, d2 = GEOD.inv(np.full(len(lon), a[1]), np.full(len(lon), a[0]), lon, lat)
    t = np.radians(az2 - az)
    return d2 * np.cos(t) / 1000, d2 * np.sin(t), d / 1000


def data():
    out = {'chords': {}, 'segs': {}}
    rows = {w: list(csv.DictReader(open(SRC / f'refined_w{w}_g60.csv', encoding='utf-8'))) for w in (5, 10, 20, 40)}
    rail = [r for r in rows[20] if r['kind'] == 'rail'][0]
    CHORDS['muroran'] = (tuple(map(float, rail['start'].split(','))), tuple(map(float, rail['end'].split(','))))
    out['rank'] = {str(w): [[r['kind'], float(r['refined_km']), r['names'].split(';')[0]] for r in rows[w][:12]] for w in rows}
    for n, (a, b) in CHORDS.items():
        out['chords'][n] = chord(a, b)
        west, east = min(a[1], b[1]) - 0.01, max(a[1], b[1]) + 0.01
        south, north = min(a[0], b[0]) - 0.01, max(a[0], b[0]) + 0.01
        t = road_segments(west, south, east, north, ('rail',) if n == 'muroran' else ('road',))
        s = np.stack([t.lon1, unmerc(t.m1), t.lon2, unmerc(t.m2)], 1)
        al, off, km = along(s, a, b)
        keep = (np.abs(off) < 30) & (al > -0.05) & (al < km + 0.05)
        o = np.argsort(al[keep])
        out['segs'][n] = np.round(np.column_stack([s[keep][o], al[keep][o], off[keep][o]]), 6).tolist()
        hw = t.highway[keep].to_numpy()[o] if n != 'muroran' else None
        print(n, f'{km:.2f} km', keep.sum(), 'segs')
        if n == 'tok30':
            for lo in range(0, 31, 3):
                m = (al[keep][o] >= lo) & (al[keep][o] < lo + 3)
                print('   ', lo, 'km', dict(zip(*np.unique(hw[m], return_counts=True))), set(t.name[keep].to_numpy()[o][m]) - {None})
    # 国道12号の全体 (札幌〜旭川)。上下線を 1 本にまとめる
    t = road_segments(141.2, 42.9, 142.5, 43.9)
    t = t[t.name.fillna('').str.contains('国道12号') | (t.ref == '12')]
    p = np.vstack([np.stack([t[f'lon{i}'], unmerc(t[f'm{i}'])], 1) for i in (1, 2)])
    s = p @ np.array([0.62, 0.78])
    o = np.argsort(s)
    p, s = p[o], s[o]
    i = np.digitize(s, np.linspace(s[0], s[-1] + 1e-9, 110))
    out['r12full'] = np.round([p[i == n].mean(0) for n in np.unique(i)], 5).tolist()
    # 10 km 以上の直線の候補 (02_chain_straight.py、許容 20 m)
    import pandas as pd
    d = pd.read_parquet(SRC / 'straight_runs_tol20.parquet')
    d = d[(d.kind == 'road') & (d.length_km >= 10)].sort_values('length_km', ascending=False)
    hk = ((d.start_lat > 41.3) & (d.start_lon > 139.3)).to_numpy()
    assert (len(d), hk.sum()) == (197, 190)
    out['runs'] = [[round(float(v), 5) for v in r] + [bool(h)] for r, h in zip(d[['start_lon', 'start_lat', 'end_lon', 'end_lat', 'length_km']].to_numpy(), hk)]
    # 縦断 (07_elevation_profile.py と同じ読み方。100 m ごと)
    out['profile'] = {}
    for n in ('r12', 'ten'):
        a, b = CHORDS[n]
        _, _, dist = GEOD.inv(a[1], a[0], b[1], b[0])
        pts = [(a[1], a[0])] + GEOD.npts(a[1], a[0], b[1], b[0], int(dist // 100) - 1) + [(b[1], b[0])]
        hs = []
        for lon, lat in pts:
            fx, fy = txy(14, lon, lat)
            p = SRC / f'dem_png/14_{int(fx)}_{int(fy)}.png'
            if not p.exists():
                p = tile('dem_png', 14, int(fx), int(fy))
            e = elevation(np.asarray(Image.open(p).convert('RGB'))[int((fy % 1) * 256), int((fx % 1) * 256)][None, None])[0, 0]
            hs.append(None if np.isnan(e) else round(float(e), 1))
        out['profile'][n] = hs
        v = [h for h in hs if h is not None]
        print('profile', n, len(hs), min(v), max(v))
    # 空中写真に弦を重ねる 5 地点 (08_photo_check.py と同じ地点)
    out['panels'] = {}
    for n, key in (('h5', 'h5'), ('r12', 'r12')):
        a, b = {'h5': ((43.05531, 143.26898), (43.29487, 143.32299)), 'r12': ((43.29956, 141.85083), (43.55384, 141.92563))}[key]
        az, _, dist = GEOD.inv(a[1], a[0], b[1], b[0])
        out['panels'][n] = []
        for f in (0.1, 0.3, 0.5, 0.7, 0.9):
            lon, lat, _ = GEOD.fwd(a[1], a[0], az, dist * f)
            p0, p1 = GEOD.fwd(lon, lat, az, -400), GEOD.fwd(lon, lat, az, 400)
            out['panels'][n].append(dict(lat=lat, lon=lon, az=az, km=dist * f / 1000, a=[p0[1], p0[0]], b=[p1[1], p1[0]]))
    (OUT / 'data.json').write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')


def roads():
    """全国の 589 万区間を、日本の下絵と同じ枠に薄く描く。"""
    L = LAYERS.get('japan') or json.loads((OUT / 'layers.json').read_text())['japan']
    t = pq.read_table(SRC / 'segments.parquet', columns=['x1', 'y1', 'x2', 'y2']).to_pandas()
    print('segments', len(t))
    acc = np.zeros((L['h'] * 2, L['w'] * 2), np.float32)
    k = L['k'] * 2
    for i in (1, 2):
        x = ((np.degrees(t[f'x{i}'].to_numpy() / 6378137) - L['west']) * k).astype(np.int32)
        y = ((L['north'] - np.degrees(t[f'y{i}'].to_numpy() / 6378137)) * k).astype(np.int32)
        ok = (x >= 0) & (x < acc.shape[1]) & (y >= 0) & (y < acc.shape[0])
        np.add.at(acc, (y[ok], x[ok]), 1)
    acc = cv2.resize(acc, (L['w'], L['h']), interpolation=cv2.INTER_AREA) * 4
    a = np.clip(np.log1p(acc) / math.log(40), 0, 1) ** 0.8
    Image.fromarray((a * 255).astype(np.uint8)).save(OUT / 'japan_roads.png')
    LAYERS['japan_roads'] = dict(L, file='japan_roads.png')
    # 北から南へ現れる順 (行ごとの緯度) は、描くときに決める


def panels():
    for n, rows in json.loads((OUT / 'data.json').read_text())['panels'].items():
        for i, r in enumerate(rows):
            photo(f'p_{n}_{i}', 18, r['lat'], r['lon'], 5, 3)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    want = sys.argv[1:]
    on = lambda n: not want or n in want
    if (OUT / 'layers.json').exists():
        LAYERS.update(json.loads((OUT / 'layers.json').read_text()))
    if on('relief'):
        relief('japan', 127.6, 30.0, 148.0, 46.3, 2880, 7, 2600)
        relief('hokkaido', 139.0, 41.2, 146.8, 45.8, 3200, 8, 2000)
        relief('honshu', 134.4, 33.9, 141.6, 37.7, 3000, 8, 2600)
        relief('sorachi', 141.25, 43.10, 142.65, 43.75, 3000, 11, 1200, roads=True)
        relief('tokachi', 142.65, 42.90, 143.95, 43.47, 3000, 11, 1200, roads=True)
        relief('shari', 144.2, 43.72, 145.1, 44.08, 2800, 11, 1200, roads=True)
    if on('kanto'):
        relief('kanto', 138.5, 35.05, 140.5, 37.15, 3000, 10, 2400)
    if on('data'):
        data()
    if on('tokachi14'):
        photo('tokachi14', 14, 43.178, 143.285, 32, 26)
    if on('photos'):
        photo('crank18', 18, *CRANK, 9, 6)
        photo('crank16', 16, *CRANK, 8, 5)
        photo('tokachi14', 14, 43.178, 143.285, 32, 26)
        photo('grid16', 16, 43.175, 143.296, 8, 5)
        photo('start17', 17, 43.29895, 141.85054, 8, 5)
        photo('aqua14', 14, 35.477, 139.856, 10, 6)
        panels()
    if on('roads'):
        roads()
    if on('photos') or on('tokachi14') or on('even'):   # 撮影の年が違う写真のつぎはぎを、色を抜いてそろえる
        l = LAYERS['tokachi14']
        save('tokachi14e', tone.even(np.array(Image.open(OUT / l['file']).convert('RGB'))), l['west'], l['north'], l['k'], q=92)
    (OUT / 'layers.json').write_text(json.dumps(LAYERS, indent=1), encoding='utf-8')
    print('done')
