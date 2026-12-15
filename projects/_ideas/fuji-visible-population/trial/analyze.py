"""Population that can see Mt Fuji's summit: overlay the viewshed (viewshed.py) on the 1 km census mesh (mesh_table.py).

Data: REPO/tmp/.cache/fuji-visible-population/viewshed_z<Z>_k<K>.npz, mesh.parquet,
jp-admin-2026-09 prefectures.parquet (for "which prefectures have any visible land").
Method:
- Each 1 km cell is sampled at 4 x 4 points (250 m apart); a point takes the visibility of the nearest ray sample.
  A cell's visible population = population x visible share of its 16 points.
- "summit" = the summit (3776 m) is visible; "flank" = the 2500 m point on the facing flank is visible
  (the upper third). "summit only" = summit - flank.
- Prefectures with visible land: every visible ray sample on land (height > 0) is looked up in a 0.005 deg raster of
  the prefecture polygons.
Output: trial/out/summary_z<Z>_k<K>.json (+ map PNG with --map).

Usage (from REPO):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    python3 -I projects/_ideas/fuji-visible-population/trial/analyze.py viewshed_z10_k0.13.npz [--map]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

REPO = Path(__file__).resolve().parents[4]
CACHE = REPO / 'tmp' / '.cache' / 'fuji-visible-population'
OUTDIR = Path(__file__).resolve().parent / 'out'
PREFS = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet'
S_LON, S_LAT = 138.72742, 35.36064
R = 6371000.0
BOX = (134.4, 31.9, 143.2, 38.8)  # lon0, lat0, lon1, lat1 of the pref raster
RES = 0.005


def inverse(lon, lat):
    p1, l1 = math.radians(S_LAT), math.radians(S_LON)
    p2, l2 = np.radians(lat), np.radians(lon)
    dl = l2 - l1
    a = np.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    d = 2 * R * np.arcsin(np.sqrt(a))
    az = np.degrees(np.arctan2(np.sin(dl) * np.cos(p2), math.cos(p1) * np.sin(p2) - math.sin(p1) * np.cos(p2) * np.cos(dl))) % 360
    return az, d


def lookup(v, az_step, step, az, d):
    ia = np.rint(az / az_step).astype(np.int64) % v.shape[0]
    idd = np.rint(d / step).astype(np.int64) - 1
    ok = (idd >= 0) & (idd < v.shape[1])
    out = np.zeros(az.shape, bool)
    out[ok] = v[ia[ok], idd[ok]]
    out[idd < 0] = True
    return out


def pref_raster():
    import shapely
    from PIL import Image, ImageDraw
    t = pq.read_table(PREFS).to_pandas()
    w = int((BOX[2] - BOX[0]) / RES); h = int((BOX[3] - BOX[1]) / RES)
    img = Image.new('I', (w, h), 0)
    dr = ImageDraw.Draw(img)
    names = {}
    for i, row in t.iterrows():
        code = i + 1
        names[code] = row['pref']
        g = shapely.from_wkb(row['geometry']) if isinstance(row['geometry'], (bytes, bytearray)) else row['geometry']
        polys = list(g.geoms) if hasattr(g, 'geoms') else [g]
        for p in polys:
            xy = [((x - BOX[0]) / RES, (BOX[3] - y) / RES) for x, y in p.exterior.coords]
            if len(xy) > 2:
                dr.polygon(xy, fill=code)
    return np.asarray(img, dtype=np.int32), names


def main():
    name = sys.argv[1]
    z = np.load(CACHE / name)
    zoom, k, az_step, step, flank = z['meta']
    az_rays, dist = z['az'], z['d']
    H = z['H']
    mesh = pq.read_table(CACHE / 'mesh.parquet').to_pandas()
    total = int(mesh['pop'].sum())
    off = (np.arange(4) - 1.5) / 4
    sub_lat = mesh['lat'].values[:, None, None] + off[None, :, None] / 120
    sub_lon = mesh['lon'].values[:, None, None] + off[None, None, :] / 80
    sub_lat = np.broadcast_to(sub_lat, (len(mesh), 4, 4)).reshape(len(mesh), 16)
    sub_lon = np.broadcast_to(sub_lon, (len(mesh), 4, 4)).reshape(len(mesh), 16)
    a, d = inverse(sub_lon, sub_lat)
    mesh['dist_km'] = inverse(mesh['lon'].values, mesh['lat'].values)[1] / 1000
    res = {'file': name, 'zoom': int(zoom), 'k': float(k), 'total_pop': total, 'cases': {}}
    for e in ('1.5', '10'):
        top = lookup(z[f'vis_top_{e}'], az_step, step, a, d).mean(axis=1)
        fl = lookup(z[f'vis_flank_{e}'], az_step, step, a, d).mean(axis=1)
        mesh[f'top_{e}'] = top
        mesh[f'flank_{e}'] = np.minimum(fl, top)
        pt = mesh['pop'] * top; pf = mesh['pop'] * np.minimum(fl, top)
        case = {'summit_pop': round(pt.sum()), 'summit_share': pt.sum() / total,
                'flank_pop': round(pf.sum()), 'flank_share': pf.sum() / total,
                'summit_only_pop': round(pt.sum() - pf.sum())}
        g = mesh.assign(pt=pt, pf=pf).groupby('pref').agg(pop=('pop', 'sum'), pt=('pt', 'sum'), pf=('pf', 'sum'))
        g = g[g.pt > 0].sort_values('pt', ascending=False)
        case['by_pref'] = [{'pref': p, 'pop': int(r['pop']), 'summit_pop': round(r.pt), 'summit_share': round(r.pt / r['pop'], 4),
                            'flank_pop': round(r.pf)} for p, r in g.iterrows()]
        case['prefs_with_visible_residents'] = int((g.pt >= 1).sum())
        mesh['ward2'] = mesh['ward'].fillna('')
        mu = mesh.assign(pt=pt, pf=pf).groupby(['pref', 'city', 'ward2']).agg(
            pop=('pop', 'sum'), pt=('pt', 'sum'), pf=('pf', 'sum'), dist=('dist_km', 'median'), far=('dist_km', 'max'))
        mu['share'] = mu.pt / mu['pop']
        mu = mu.reset_index()
        rec = lambda df: [{'pref': r.pref, 'city': r.city + r.ward2, 'pop': int(r['pop']), 'share': round(r.share, 3),
                           'flank_share': round(r.pf / r['pop'], 3), 'median_km': round(r.dist, 1)} for _, r in df.iterrows()]
        near = mu[(mu.dist < 120) & (mu['pop'] >= 30000)].sort_values('share').head(25)
        case['hidden_near'] = rec(near)
        far = mu[(mu.dist > 180) & (mu.share > 0.0)].sort_values('pt', ascending=False).head(25)
        case['visible_far_by_pop'] = rec(far)
        farshare = mu[(mu.dist > 200) & (mu['pop'] >= 5000)].sort_values('share', ascending=False).head(20)
        case['visible_far_by_share'] = rec(farshare)
        big = ['東京都', '横浜市', '川崎市', '相模原市', 'さいたま市', '千葉市', '名古屋市', '静岡市', '浜松市', '大阪市', '京都市', '神戸市', '甲府市', '長野市', '前橋市', '宇都宮市', '水戸市', '仙台市', '新潟市', '奈良市', '和歌山市', '津市']
        cities = []
        for b in big:
            if b == '東京都':
                sel = mesh[(mesh.pref == '東京都') & mesh.city.str.endswith('区', na=False)]
                b = '東京23区'
            else:
                sel = mesh[mesh.city == b]
            if len(sel):
                cities.append({'city': b, 'pop': int(sel['pop'].sum()), 'share': round(float((sel['pop'] * sel[f'top_{e}']).sum() / sel['pop'].sum()), 3),
                               'flank_share': round(float((sel['pop'] * sel[f'flank_{e}']).sum() / sel['pop'].sum()), 3),
                               'median_km': round(float(sel.dist_km.median()), 1)})
        case['big_cities'] = cities
        vis_cells = mesh[mesh[f'top_{e}'] > 0].sort_values('dist_km', ascending=False).head(10)
        case['farthest_populated_cells'] = [{'key': r.key, 'pref': r.pref, 'city': r.city + (r.ward or ''), 'pop': int(r['pop']),
                                             'share': round(r[f'top_{e}'], 3), 'km': round(r.dist_km, 1), 'lon': round(r.lon, 4), 'lat': round(r.lat, 4)}
                                            for _, r in vis_cells.iterrows()]
        # visible land points by prefecture
        raster, names = pref_raster() if 'raster' not in res else res['raster']
        vis = z[f'vis_top_{e}'] & (H > 0)
        ia, idd = np.nonzero(vis)
        A = az_rays[ia]; D = dist[idd]
        p1, l1 = math.radians(S_LAT), math.radians(S_LON)
        ar = np.radians(A); dr_ = D / R
        lat = np.degrees(np.arcsin(math.sin(p1) * np.cos(dr_) + math.cos(p1) * np.sin(dr_) * np.cos(ar)))
        lon = S_LON + np.degrees(np.arctan2(np.sin(ar) * np.sin(dr_) * math.cos(p1), np.cos(dr_) - math.sin(p1) * np.sin(np.radians(lat))))
        px = ((lon - BOX[0]) / RES).astype(int); py = ((BOX[3] - lat) / RES).astype(int)
        inb = (px >= 0) & (px < raster.shape[1]) & (py >= 0) & (py < raster.shape[0])
        code = np.zeros(px.shape, int); code[inb] = raster[py[inb], px[inb]]
        prefs = []
        for c in np.unique(code):
            if c == 0:
                continue
            m = code == c
            j = np.argmax(D[m])
            prefs.append({'pref': names[c], 'samples': int(m.sum()), 'max_km': round(float(D[m][j]) / 1000, 1),
                          'far_lon': round(float(lon[m][j]), 4), 'far_lat': round(float(lat[m][j]), 4), 'far_h': round(float(H[ia[m][j], idd[m][j]]), 0)})
        prefs.sort(key=lambda p: -p['max_km'])
        case['prefs_with_visible_land'] = prefs
        j = np.argmax(D * (code > 0))
        case['farthest_visible_land'] = {'km': round(float(D[j]) / 1000, 1), 'lon': round(float(lon[j]), 4), 'lat': round(float(lat[j]), 4),
                                         'h': round(float(H[ia[j], idd[j]])), 'pref': names.get(int(code[j]), '?')}
        res['cases'][e] = case
    OUTDIR.mkdir(exist_ok=True)
    out = OUTDIR / f'summary_z{int(zoom)}_k{float(k):g}.json'
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    mesh[['pref_code', 'key', 'pop', 'lon', 'lat', 'pref', 'city', 'ward', 'dist_km', 'top_1.5', 'flank_1.5', 'top_10', 'flank_10']].to_parquet(
        CACHE / f'mesh_vis_z{int(zoom)}_k{float(k):g}.parquet')
    for e, c in res['cases'].items():
        print(e, c['summit_pop'], round(c['summit_share'], 4), c['flank_pop'], round(c['flank_share'], 4),
              'prefs_land', len(c['prefs_with_visible_land']), 'prefs_res', c['prefs_with_visible_residents'], c['farthest_visible_land'])
    print('== done ==', out)


if __name__ == '__main__':
    main()
