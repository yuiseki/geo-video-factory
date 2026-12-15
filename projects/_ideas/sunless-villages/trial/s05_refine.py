"""候補の 250 m マスを、建物ひとつひとつの位置と細かい標高で確かめ直す。

データ:
- 建物: 地理院 最適化ベクトルタイル optimal_bvmap-v1 ズーム 16 の BldA (基盤地図情報の建築物の外周線)。
  共有キャッシュ REPO/tmp/.cache/gsi/bvmap/16/ (plateau_pp.gsi_footprints.fetch と同じ置き場と約束)。
- 標高: 近く (1.5 km 以内) は dem_png ズーム 14 (DEM10B、10 m。--dem5a を付けると DEM5A ズーム 15 の 5 m を優先)、遠く (1.5〜25 km) は dem_png ズーム 12。
方法: マスの中の建物の外周の頂点の平均を建物の位置とし、地面 + 1.5 m から方位 90〜270 度 (1 度刻み) の地平線を出す。
      日付ごとに 1 分刻みで太陽の中心の見かけの高度と比べ、日の当たる分を数える。日付は 10 月 1 日から翌 3 月 15 日。
入力: s03 の出力 npz と、候補の選び方 (引数)。
出力: <out>.npz (cell, lat, lon, ground, hor, sun_by_day[建物, 日], dates) と標準出力の要約。
使い方: ... uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with numba --with pillow --with shapely python -I s05_refine.py <s03.npz> <out_prefix> <max_sun_min> [--dem5a]
"""
import sys, math, time, datetime as dt
from pathlib import Path
sys.path.insert(0, __file__.rsplit('/', 1)[0])
sys.path.insert(0, '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory/packages/pipeline')
import numpy as np
from numba import njit, prange
from sunlib import load_mosaic, julian_day, sunshine_minutes, GSI, AZ0, AZ1, EYE, DISTS, refraction, solar_position
from plateau_pp.gsi_footprints import _cached, default_fetch, decode_mvt, tiles_for_bbox, tile_bbox, BVMAP_URL

NEAR = 1500.0


def prefetch(bbox, zoom, layer):
    for x, y in tiles_for_bbox(list(bbox), zoom):
        p = GSI / layer / str(zoom) / str(x) / f'{y}.png'
        if not p.exists():
            _cached(GSI, f'{layer}/{zoom}/{x}/{y}.png', f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{zoom}/{x}/{y}.png', default_fetch)
            time.sleep(0.1)


def load_nan(bbox, zoom, layer):
    g, x0, y0, z = load_mosaic(bbox, zoom, layer)
    # load_mosaic writes 0 for missing tiles and nodata; for DEM5A treat exact 0 as missing
    g = g.copy(); g[g == 0.0] = np.nan
    return g, x0, y0, z


@njit(cache=True)
def _s(grid, x0, y0, n, lon, lat):
    fx = (lon + 180.0) / 360.0 * n
    fy = (1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * n
    px = (fx - x0) * 256.0 - 0.5; py = (fy - y0) * 256.0 - 0.5
    ix = int(math.floor(px)); iy = int(math.floor(py))
    if ix < 0 or iy < 0 or ix >= grid.shape[1] - 1 or iy >= grid.shape[0] - 1:
        return np.nan
    tx = px - ix; ty = py - iy
    return (grid[iy, ix] * (1 - tx) + grid[iy, ix + 1] * tx) * (1 - ty) + (grid[iy + 1, ix] * (1 - tx) + grid[iy + 1, ix + 1] * tx) * ty


@njit(parallel=True, cache=True)
def horizon3(g15, a15, b15, g14, a14, b14, g12, a12, b12, lats, lons, dists, az0, az1, eye, near):
    naz = az1 - az0 + 1
    out = np.empty((lats.shape[0], naz), dtype=np.float32)
    ground = np.empty(lats.shape[0], dtype=np.float32)
    k = 0.87 / (2 * 6371000.0)
    for i in prange(lats.shape[0]):
        lat = lats[i]; lon = lons[i]
        h0 = _s(g15, a15, b15, 2.0 ** 15, lon, lat)
        if math.isnan(h0): h0 = _s(g14, a14, b14, 2.0 ** 14, lon, lat)
        if math.isnan(h0): h0 = _s(g12, a12, b12, 2.0 ** 12, lon, lat)
        ground[i] = h0; h0 += eye
        mlat = 111320.0; mlon = 111320.0 * math.cos(math.radians(lat))
        for a in range(naz):
            az = math.radians(az0 + a); sa = math.sin(az); ca = math.cos(az)
            best = -0.2
            for j in range(dists.shape[0]):
                d = dists[j]; lo = lon + d * sa / mlon; la = lat + d * ca / mlat
                h = np.nan
                if d <= near:
                    h = _s(g15, a15, b15, 2.0 ** 15, lo, la)
                    if math.isnan(h): h = _s(g14, a14, b14, 2.0 ** 14, lo, la)
                if math.isnan(h): h = _s(g12, a12, b12, 2.0 ** 12, lo, la)
                if math.isnan(h): continue
                tn = (h - h0 - d * d * k) / d
                if tn > best: best = tn
            out[i, a] = math.degrees(math.atan(best))
    return ground, out


def buildings_in(bbox):
    pts = []
    for x, y in tiles_for_bbox(bbox, 16):
        p = GSI / 'bvmap' / '16' / str(x) / f'{y}.pbf'
        fresh = not p.exists()
        data = _cached(GSI, f'bvmap/16/{x}/{y}.pbf', BVMAP_URL.format(z=16, x=x, y=y), default_fetch)
        if fresh: time.sleep(0.1)
        if not data: continue
        lay = decode_mvt(data).get('BldA')
        if not lay: continue
        w, s, e, n = tile_bbox(16, x, y); ext = lay['extent']
        for f in lay['features']:
            if f['type'] != 3 or not f['rings']: continue
            ring = f['rings'][0]
            cx = sum(p[0] for p in ring) / len(ring); cy = sum(p[1] for p in ring) / len(ring)
            lon = w + (e - w) * cx / ext; lat = n - (n - s) * cy / ext
            if bbox[0] <= lon < bbox[2] and bbox[1] <= lat < bbox[3]:
                pts.append((lon, lat))
    return pts


def main():
    src, out, maxsun = sys.argv[1], sys.argv[2], int(sys.argv[3])
    d = np.load(src)
    sel = np.where((d['sun_min'] <= maxsun) & (d['pop'] > 0))[0]
    print('cells', len(sel), 'pop', int(d['pop'][sel].sum()), flush=True)
    rows = []
    for i in sel:
        la, lo = d['lat'][i], d['lon'][i]
        bb = (lo - 1 / 640, la - 1 / 960, lo + 1 / 640, la + 1 / 960)
        for (blon, blat) in buildings_in(bb) or [(lo, la)]:
            rows.append((int(d['code'][i]), int(d['pop'][i]), blat, blon))
    print('buildings', len(rows), flush=True)
    cells = np.array([r[0] for r in rows]); pops = np.array([r[1] for r in rows])
    lats = np.array([r[2] for r in rows]); lons = np.array([r[3] for r in rows])
    # far field: one z12 mosaic per 1st-order mesh block; near field: one fine mosaic per 0.02-degree cluster
    use5a = '--dem5a' in sys.argv
    blk = cells // 10 ** (len(str(cells[0])) - 4)
    key = (np.floor(lats * 50) * 100000 + np.floor(lons * 50)).astype(np.int64)
    ground = np.zeros(len(rows), np.float32); hor = np.zeros((len(rows), AZ1 - AZ0 + 1), np.float32)
    empty = np.full((2, 2), np.nan, np.float32)
    for b in np.unique(blk):
        ib = np.where(blk == b)[0]
        m12 = 0.3 / math.cos(math.radians(lats[ib].max()))
        g12, a12, b12, _ = load_mosaic((lons[ib].min() - m12, lats[ib].min() - 0.25, lons[ib].max() + m12, lats[ib].max() + 0.05))
        for k in np.unique(key[ib]):
            idx = ib[key[ib] == k]
            la, lo = lats[idx], lons[idx]
            m = 0.016 / math.cos(math.radians(la.max()))
            fine = (lo.min() - m, la.min() - 0.016, lo.max() + m, la.max() + 0.003)
            prefetch(fine, 14, 'dem_png')
            g14 = load_nan(fine, 14, 'dem_png')
            if use5a:
                prefetch(fine, 15, 'dem5a_png'); g15 = load_nan(fine, 15, 'dem5a_png')
            else:
                g15 = (empty, 0, 0, 15)
            g, h = horizon3(g15[0], g15[1], g15[2], g14[0], g14[1], g14[2], g12, a12, b12, la, lo, DISTS, AZ0, AZ1, EYE, NEAR)
            ground[idx] = g; hor[idx] = h
        print('block', b, len(ib), flush=True)
    dates = [dt.date(2026, 10, 1) + dt.timedelta(days=j) for j in range((dt.date(2027, 3, 15) - dt.date(2026, 10, 1)).days + 1)]
    sun = np.zeros((len(rows), len(dates)), np.int16)
    for j, day in enumerate(dates):
        jd0 = julian_day(day.year, day.month, day.day, 0.0) - 9 / 24 + 5 / 24  # 05:00 JST, 14 hours
        s, _ = sunshine_minutes(lats, lons, hor, AZ0, jd0, 840)
        sun[:, j] = s
    np.savez(out + '.npz', cell=cells, pop=pops, lat=lats, lon=lons, ground=ground, hor=hor.astype(np.float16), sun=sun,
             dates=np.array([x.isoformat() for x in dates]))
    sol = dates.index(dt.date(2026, 12, 22))
    print('buildings with 0 min on solstice', int((sun[:, sol] == 0).sum()), 'of', len(rows))
    print('== done ==')


if __name__ == '__main__':
    main()
