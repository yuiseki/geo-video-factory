"""本編の描画が読む物を 1 回で作る (描画機は numpy と Pillow だけで描く)。

読む物:
  tmp/.cache/farthest-from-station/mesh_station_dist.parquet (trial/make_maps.py が作る)
  $HF_DATA/jp-admin-2026-09/data/municipalities.parquet、prefectures.parquet
  $HF_DATA/ekidata-jp/data/parquet/2026-10-05/station.2026-07-31.parquet
  trial/missing_stations.csv (無料版に入っていない駅。trial/missing_stations.py が国土数値情報 N02 から拾う)
  $HF_DATA/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet
  tmp/.cache/coastline-walk/coast.geojsonseq (OpenStreetMap の海岸線。沖縄県の形から海の上の区域を除くのに使う)
書く物:
  tmp/.cache/farthest-from-station/body.npz   メッシュ、駅、陸の形、いまの線路、廃線の線
  tmp/.cache/farthest-from-station/body.json  数字 (距離の帯、都道府県、市町村、駅の無い市町村)、市の形

使い方 (母艦では必ず上限を付ける):
  systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
    env NUMPY_MADVISE_HUGEPAGE=0 HF_DATA=<データの置き場> uv run --no-project --with 'duckdb>=1.5.5' --with 'numpy<2' \
    --with shapely --with pyarrow --with pandas python projects/2026/12/23/farthest-from-station/trial/prepare_body.py
"""
import json
import math
import os
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import shapely

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'AGENTS.md').exists())
CACHE = ROOT / 'tmp/.cache/farthest-from-station'
HF = Path(os.environ['HF_DATA'])
R = 6371.0
CITIES = ['沖縄市', 'うるま市', '鹿屋市', '宜野湾市', '神栖市', '綾瀬市', '武蔵村山市', '坂東市', '十和田市', '御前崎市', '牧之原市', '行方市', '宍粟市']


def km(a, b):
    (lo1, la1), (lo2, la2) = np.radians(a), np.radians(b)
    return 2 * R * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))


def rings(g, tol, small=0.0):
    g = shapely.simplify(g, tol)
    return [np.asarray(p.exterior.coords)[:, :2] for p in getattr(g, 'geoms', [g]) if not p.is_empty and p.area >= small]


def pack(rs):
    return np.concatenate(rs).astype('f4') if rs else np.zeros((0, 2), 'f4'), np.array([len(r) for r in rs], 'i4')


def main():
    out = {}
    m = pq.read_table(CACHE / 'mesh_station_dist.parquet').to_pandas()
    pop, d = m['pop'].to_numpy(float), m.dist_km.to_numpy()
    total = pop.sum()
    edges = [0, 1, 2, 5, 10, 1e9]
    out['people'] = int(total)
    out['bands'] = [{'lo': lo, 'hi': None if hi > 1e8 else hi, 'people': int(pop[(d >= lo) & (d < hi)].sum())} for lo, hi in zip(edges, edges[1:])]
    o = np.argsort(d)
    out['median_km'] = float(np.interp(0.5, np.cumsum(pop[o]) / total, d[o]))
    out['over10'] = int(pop[d >= 10].sum())
    out['over5'] = int(pop[d >= 5].sum())

    # 市町村 (区は市にまとめる)。形の無い北方領土の 5 村は、数に入れない
    t = pq.read_table(HF / 'jp-admin-2026-09/data/municipalities.parquet', columns=['pref', 'city', 'population', 'geometry']).to_pandas()
    t['g'] = shapely.from_wkb(t.geometry.to_list())
    st = pq.read_table(HF / 'ekidata-jp/data/parquet/2026-10-05/station.2026-07-31.parquet', columns=['station_g_cd', 'station_name', 'lon', 'lat', 'e_status']).to_pandas()
    st = st[st.e_status == 0]
    # 無料版に入っていない駅を足す。駅の数は、乗り換え駅を 1 つにまとめて数える (無料版は路線ごとに 1 行)
    extra = pd.read_csv(Path(__file__).with_name('missing_stations.csv'))
    out['station_places'] = int(st.station_g_cd.nunique() + len(extra))
    st = pd.concat([st, extra.rename(columns={'name': 'station_name'})[['station_name', 'lon', 'lat']]], ignore_index=True)
    sxy = st[['lon', 'lat']].to_numpy(float)
    out['stations'] = len(st)
    i, _ = shapely.STRtree(shapely.points(sxy)).query(t.g.to_numpy(), predicate='contains')
    t['n'] = np.bincount(i, minlength=len(t))
    pts = shapely.points(m[['lon', 'lat']].to_numpy())
    ti, pi = shapely.STRtree(pts).query(t.g.to_numpy(), predicate='contains')
    key = (t.pref + '|' + t.city).to_numpy()
    names = sorted(set(key))
    idx = {k: n for n, k in enumerate(names)}
    muni = np.full(len(m), -1, 'i4')
    muni[pi] = [idx[key[a]] for a in ti]
    # どの形にも入らなかったメッシュ (中心が海や境の外) は、いちばん近い形に付ける
    lost = np.where(muni < 0)[0]
    if len(lost):
        tree = shapely.STRtree(t.g[t.g.notna()].to_numpy())
        kk = key[t.g.notna().to_numpy()]
        muni[lost] = [idx[kk[a]] for a in tree.nearest(pts[lost])]
    out['mesh_outside_shapes'] = int(len(lost))
    rows = []
    g = t.groupby(['pref', 'city'])
    for (pref, city), part in g:
        k = idx[f'{pref}|{city}']
        sel = muni == k
        has = part.g.notna().any()
        rows.append({'pref': pref, 'city': city, 'pop_admin': int(part.population.sum()), 'stations': int(part.n.sum()), 'shape': bool(has),
                     'pop_mesh': int(pop[sel].sum()), 'mean_km': float((d[sel] * pop[sel]).sum() / pop[sel].sum()) if sel.any() else None,
                     'min_km': float(d[sel].min()) if sel.any() else None})
    out['munis_all'] = len(rows)
    out['munis_none_all'] = sum(r['stations'] == 0 for r in rows)
    shaped = [r for r in rows if r['shape']]
    out['munis'] = len(shaped)
    out['munis_none'] = sum(r['stations'] == 0 for r in shaped)
    none = sorted((r for r in shaped if r['stations'] == 0), key=lambda r: -r['pop_admin'])
    out['none_top'] = none[:30]
    out['none_people'] = sum(r['pop_admin'] for r in none)
    out['none_cities'] = sum(r['city'].endswith('市') for r in none)
    out['cities_all'] = sum(r['city'].endswith('市') for r in shaped)
    out['far_cities'] = sorted((r for r in shaped if r['pop_mesh'] >= 30000 and r['mean_km']), key=lambda r: -r['mean_km'])[:40]
    # 沖縄県の行政区域の形は、海の上の区域 (島のあいだの水面) を含んでいる。OpenStreetMap の海岸線で囲んだ陸だけを残す
    con = duckdb.connect(); con.execute("INSTALL spatial; LOAD spatial; SET memory_limit='5GB'; SET threads=4")
    f = HF / 'osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet'
    # 海岸線は、企画 coastline-walk の trial/measure_coast.py の手順で作った OpenStreetMap の海岸線 (tmp/.cache/coastline-walk/coast.geojsonseq)
    cl = []
    for raw in open(CACHE.parent / 'coastline-walk/coast.geojsonseq', encoding='utf-8'):
        c = np.array(json.loads(raw.strip().lstrip('\x1e'))['geometry']['coordinates'], float)
        if c.ndim == 2 and len(c) >= 2 and c[:, 0].max() >= 122.5 and c[:, 0].min() <= 131.6 and c[:, 1].max() >= 23.5 and c[:, 1].min() <= 28.0:
            cl.append(shapely.LineString(c[:, :2]))
    coast47 = shapely.union_all(list(shapely.polygonize([shapely.union_all(cl)]).geoms))
    print('okinawa coast: ways', len(cl), 'area', coast47.area)
    assert coast47.area > 0.15, '沖縄県の海岸線を閉じた形にできなかった'

    def dry(g, pref):
        return shapely.intersection(shapely.make_valid(g), coast47) if pref in ('沖縄県', 47) else g

    out['city'] = {}
    for c in CITIES:
        r = [r for r in shaped if r['city'] == c and (c != '綾瀬市' or r['pref'] == '神奈川県')]
        assert len(r) == 1, (c, r)
        part = t[(t.city == c) & (t.pref == r[0]['pref'])]
        u = dry(shapely.union_all(part.g.to_numpy()), r[0]['pref'])
        sel = muni == idx[f"{r[0]['pref']}|{c}"]
        j = np.where(sel)[0]
        top = j[np.argmax(pop[j])]
        cen = (float((m.lon.to_numpy()[j] * pop[j]).sum() / pop[j].sum()), float((m.lat.to_numpy()[j] * pop[j]).sum() / pop[j].sum()))
        near = m.nearest_station.to_numpy()[j]
        best = max(set(near), key=lambda s: pop[j][near == s].sum())
        out['city'][c] = dict(r[0], rings=[p.round(5).tolist() for p in rings(u, 0.0004, 1e-6)], centre=cen, nearest=best,
                              nearest_xy=sxy[(st.station_name == best).to_numpy()][0].tolist() if (st.station_name == best).any() else None,
                              top_mesh={'lon': float(m.lon[top]), 'lat': float(m.lat[top]), 'pop': int(pop[top]), 'km': float(d[top])})
    # 駅の無い市町村の形 (全国の地図に塗る)
    nr, npop = [], []
    for r in none:
        part = t[(t.city == r['city']) & (t.pref == r['pref'])]
        for p in rings(dry(shapely.union_all(part.g[part.g.notna()].to_numpy()), r['pref']), 0.004, 2e-5):
            nr.append(p); npop.append(r['pop_admin'])
    # 都道府県
    pf = pq.read_table(HF / 'jp-admin-2026-09/data/prefectures.parquet').to_pandas()
    gcol = 'geometry' if 'geometry' in pf else [c for c in pf.columns if 'geom' in c][0]
    pf['g'] = shapely.from_wkb(pf[gcol].to_list())
    ncol = 'pref' if 'pref' in pf else [c for c in pf.columns if 'name' in c or 'pref' in c][0]
    pnames = {}
    ccol = [c for c in pf.columns if 'code' in c][0]
    for _, r in pf.iterrows():
        pnames[int(str(r[ccol])[:2])] = r[ncol]
    prefs, pr, pid, fine, fid = [], [], [], [], []
    for p in range(1, 48):
        sel = (m.pref == p).to_numpy()
        o = np.argsort(d[sel])
        prefs.append({'code': p, 'name': pnames[p], 'people': int(pop[sel].sum()), 'share5': float(pop[sel & (d >= 5)].sum() / pop[sel].sum()),
                      'share10': float(pop[sel & (d >= 10)].sum() / pop[sel].sum()), 'share1': float(pop[sel & (d < 1)].sum() / pop[sel].sum()),
                      'mean_km': float((d[sel] * pop[sel]).sum() / pop[sel].sum()), 'median_km': float(np.interp(0.5, np.cumsum(pop[sel][o]) / pop[sel].sum(), d[sel][o]))})
    for _, r in pf.iterrows():
        code = int(str(r[ccol])[:2])
        g = dry(r.g, code)
        for q in rings(g, 0.01, 1e-4):
            pr.append(q); pid.append(code)
        for q in rings(g, 0.0015, 0):
            fine.append(q); fid.append(code)
    out['prefs'] = prefs
    # 遠い人
    far = np.argsort(-d)[:400]
    out['farthest'] = [{'lon': float(m.lon[k]), 'lat': float(m.lat[k]), 'pop': int(pop[k]), 'km': float(d[k]), 'nearest': m.nearest_station[k], 'muni': names[muni[k]]} for k in far[:12]]
    ogs = m[(m.pref == 13) & (m.lat < 28) & (m.lon < 150)]
    out['ogasawara'] = {'people': int(ogs['pop'].sum()), 'km_min': float(ogs.dist_km.min()), 'km_max': float(ogs.dist_km.max()), 'nearest': sorted(set(ogs.nearest_station))}
    for n in ('御宿', '伊豆急下田', 'てだこ浦西', '東京', '那覇空港', '国分', '志布志', '三沢', '水海道', '守谷'):
        a = st[st.station_name == n]
        out.setdefault('station_xy', {})[n] = a[['lon', 'lat']].to_numpy(float)[0].tolist() if len(a) else None
    mt = out['farthest'][0]
    out['yardstick'] = {'minamitori_onjuku': km((mt['lon'], mt['lat']), out['station_xy']['御宿']), 'tokyo_shanghai': km((139.767, 35.681), (121.47, 31.23)),
                        'tokyo_naha': km((139.767, 35.681), (127.68, 26.21)), 'tokyo_kagoshima': km((139.767, 35.681), (130.56, 31.60)), 'tokyo_wakkanai': km((139.767, 35.681), (141.67, 45.42)),
                        'wakkanai_kagoshima': km((141.67, 45.42), (130.56, 31.60))}

    # OpenStreetMap の線路 (いまの線と、廃線として描かれている線)
    def lines(where, tol):
        rs, nm = [], []
        for name, kind, wkb in con.execute(f"SELECT name, railway, ST_AsWKB(ST_Simplify(way, {tol})) FROM read_parquet('{f}') WHERE {where}").fetchall():
            c = shapely.get_coordinates(shapely.from_wkb(bytes(wkb)))
            if len(c) < 2:
                continue
            rs.append(np.stack([np.degrees(c[:, 0] / 6378137), np.degrees(np.arctan(np.sinh(c[:, 1] / 6378137)))], 1)); nm.append(f'{kind}|{name or ""}')
        return rs, nm
    now, _ = lines("railway IN ('rail','subway','light_rail','monorail','tram','narrow_gauge','funicular') AND service IS NULL", 60)
    old, oname = lines("railway IN ('abandoned','disused','razed','dismantled')", 30)
    z = {}
    for k, v in (('land', pr), ('fine', fine), ('none', nr), ('rail', now), ('old', old)):
        z[k + '_pts'], z[k + '_n'] = pack(v)
    np.savez_compressed(CACHE / 'body.npz', lat=m.lat.to_numpy('f4'), lon=m.lon.to_numpy('f4'), pop=m['pop'].to_numpy('i4'), dist=d.astype('f4'), pref=m.pref.to_numpy('i2'), muni=muni,
                        st=sxy.astype('f4'), land_id=np.array(pid, 'i2'), fine_id=np.array(fid, 'i2'), none_pop=np.array(npop, 'i4'), old_name=np.array(oname), **z)
    out['muni_names'] = names
    (CACHE / 'body.json').write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
    for k in ('people', 'stations', 'station_places', 'bands', 'median_km', 'over10', 'over5', 'munis_all', 'munis_none_all', 'munis', 'munis_none', 'none_people', 'none_cities', 'cities_all', 'mesh_outside_shapes', 'ogasawara', 'yardstick', 'station_xy'):
        print(k, out[k])
    print([(r['pref'], r['city'], r['pop_admin'], r['pop_mesh'], round(r['mean_km'] or 0, 1)) for r in out['none_top']])
    print([(r['city'], r['pop_mesh'], round(r['mean_km'], 1), r['stations']) for r in out['far_cities']])
    print([(p['name'], round(p['share5'] * 100, 1)) for p in sorted(prefs, key=lambda p: -p['share5'])])
    print(out['farthest'])
    print({c: (v['pop_admin'], v['pop_mesh'], round(v['mean_km'], 1), round(v['min_km'], 1), v['nearest'], v['top_mesh']) for c, v in out['city'].items()})
    print(len(now), len(old))


if __name__ == '__main__':
    main()
