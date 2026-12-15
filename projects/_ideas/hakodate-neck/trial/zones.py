"""くびれ (陸繋砂州の細い所) と函館山のふもとに、何人が住み、何棟が建ち、どれだけ低いか。人口の重心はどう動いたか。

データ:
  - neck_width.py が作った標高の升目 (tmp/.cache/hakodate-neck/dem_grid.npy、約 5 m、海は NaN)
  - 国勢調査 2020 の 250 m メッシュ (T001102、JGD2000) と 500 m メッシュ (T001101、JGD2000)
  - 国勢調査 1995、2000、2005、2010、2015 の 500 m メッシュ (e-Stat 統計 GIS、第 1 次メッシュ 6240 と 6241、
    statsId T000752、T000386、T000387、T000609、T000847。tmp/.cache/hakodate-neck/estat/raw/ に原本の zip)
  - 市区町村の境界 (jp-admin-2026-09、函館市)
  - 地理院の建物の外形 (最適化ベクトルタイル BldA、plateau_pp.gsi_footprints.fetch_gsi_buildings、
    キャッシュは tmp/.cache/hakodate-neck/gsi_cache)
方法:
  - 函館山の山頂から五稜郭の先へ引いた中心線 (neck_width.py と同じ) に陸の各升目を投影し、山頂からの距離 t を出す。
    「山とふもと」は t < 1150 m (中心線の標高が 2 m を切る所まで)、「くびれ」は 1150 <= t < 2900 m
    (海から海までの幅がいちばん細い 1.0 km から 1.5 km に広がるまで、函館駅の少し先まで)。
  - メッシュの人口は、メッシュの中の陸の升目の割合で各区域に配る (海の升目には配らない)。
  - 人口の重心は、旧函館市 (現在の函館市の境界のうち東経 140.88 度より西、2004 年の合併前の範囲にほぼ等しい) の
    500 m メッシュの中心を人口で重みづけした平均。年ごとの重心と、1995 年からの移動距離を出す。
使い方 (REPO で):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with numpy --with scipy --with pillow --with shapely --with 'duckdb>=1.5.5' \
    python -I projects/_ideas/hakodate-neck/trial/zones.py
出力: trial/out/zones.json
"""
import io, json, math, sys, zipfile, csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / 'packages' / 'pipeline'))
import numpy as np
import duckdb
from shapely import wkb
from shapely.geometry import shape, Point
from shapely import prepared

CACHE = REPO / 'tmp/.cache/hakodate-neck'
PUB = Path('/sata_hdd_24tb/hf_data/__published')
LAT0 = 41.78
MX = math.cos(math.radians(LAT0)) * 111320.0
MY = 110950.0
POLY = [(140.7044, 41.7590), (140.7150, 41.7660), (140.7266, 41.7737), (140.7420, 41.7860), (140.7570, 41.7969), (140.7800, 41.8150)]
T_FOOT, T_NECK_END = 1150.0, 2900.0

def along(lon, lat):
    lon = np.asarray(lon, float); lat = np.asarray(lat, float)
    best_d = np.full(lon.shape, np.inf); best_t = np.zeros(lon.shape)
    acc = 0.0
    for (a, b), (c, d) in zip(POLY[:-1], POLY[1:]):
        vx, vy = (c - a) * MX, (d - b) * MY; L = math.hypot(vx, vy)
        px, py = (lon - a) * MX, (lat - b) * MY
        u = np.clip((px * vx + py * vy) / L, 0 if acc == 0 else 0, L)
        u_raw = (px * vx + py * vy) / L
        if acc == 0: u = np.minimum(u_raw, L)  # 山頂より手前 (南西) は負のまま
        qx, qy = vx * np.clip(u, 0, L) / L, vy * np.clip(u, 0, L) / L
        dist = np.hypot(px - qx, py - qy)
        better = dist < best_d
        best_d[better] = dist[better]; best_t[better] = acc + u[better]
        acc += L
    return best_t

def mesh_center(code):
    code = str(code)
    c8 = int(code[:8])
    p = c8 // 1000000; u = c8 // 10000 % 100; q = c8 // 1000 % 10; r = c8 // 100 % 10; s = c8 // 10 % 10; t = c8 % 10
    lat = p / 1.5 + q / 12 + s / 120; lon = u + 100 + r / 8 + t / 80
    dlat, dlon = 1 / 120, 1 / 80
    for ch in code[8:]:
        k = int(ch)
        dlat /= 2; dlon /= 2
        if k in (3, 4): lat += dlat
        if k in (2, 4): lon += dlon
    return lon + dlon / 2, lat + dlat / 2, dlon, dlat

def main():
    meta = json.load(open(CACHE / 'dem_grid.json'))
    H = np.load(CACHE / 'dem_grid.npy')
    ny, nx = H.shape
    lons = meta['lons0'] + meta['dlon'] * np.arange(nx)
    lats = meta['lats0'] + meta['dlat'] * np.arange(ny)
    LON, LAT = np.meshgrid(lons, lats)
    land = ~np.isnan(H)
    T = along(LON, LAT)
    zone = np.zeros(H.shape, np.int8)  # 0 その他, 1 山とふもと, 2 くびれ
    zone[land & (T < T_FOOT)] = 1
    zone[land & (T >= T_FOOT) & (T < T_NECK_END)] = 2
    cell_area = (meta['dlon'] * MX) * (meta['dlat'] * MY)
    out = {'definitions': {'foot_t_lt_m': T_FOOT, 'neck_t_range_m': [T_FOOT, T_NECK_END]}}
    for z, name in ((1, 'mountain_and_foot'), (2, 'neck')):
        h = H[zone == z]
        out[name] = {'land_area_km2': round(h.size * cell_area / 1e6, 3),
                     'height_mean_m': round(float(np.mean(h)), 2), 'height_median_m': round(float(np.median(h)), 2),
                     'height_p95_m': round(float(np.percentile(h, 95)), 2), 'height_max_m': round(float(np.max(h)), 1),
                     'share_below_3m': round(float(np.mean(h < 3)), 3), 'share_below_5m': round(float(np.mean(h < 5)), 3),
                     'share_below_10m': round(float(np.mean(h < 10)), 3)}
    # 高い所の位置 (くびれの中)
    hz = np.where(zone == 2, H, -1)
    k = np.argmax(hz); i, j = np.unravel_index(k, H.shape)
    out['neck']['height_max_at'] = [round(float(LON[i, j]), 5), round(float(LAT[i, j]), 5)]

    def zone_fractions(code):
        lon, lat, dlon, dlat = mesh_center(code)
        j0 = int((lon - dlon / 2 - lons[0]) / meta['dlon']); j1 = int((lon + dlon / 2 - lons[0]) / meta['dlon'])
        i0 = int((lat - dlat / 2 - lats[0]) / meta['dlat']); i1 = int((lat + dlat / 2 - lats[0]) / meta['dlat'])
        if j1 <= 0 or i1 <= 0 or j0 >= nx or i0 >= ny:
            return None
        sub = zone[max(i0, 0):min(i1, ny), max(j0, 0):min(j1, nx)]
        lsub = land[max(i0, 0):min(i1, ny), max(j0, 0):min(j1, nx)]
        nland = lsub.sum()
        if nland == 0: return {1: 0.0, 2: 0.0}
        return {1: float((sub == 1).sum() / nland), 2: float((sub == 2).sum() / nland)}

    con = duckdb.connect()
    # 2020 250 m
    rows = con.execute(f"select KEY_CODE, T001102001 from '{PUB}/estat-census-mesh-250m-2020/data/parquet/T001102.parquet' where KEY_CODE like '6240%'").fetchall()
    pop250 = {1: 0.0, 2: 0.0}; hh = 0
    for code, v in rows:
        fr = zone_fractions(code)
        if not fr or v in (None, '*'): continue
        for z in (1, 2): pop250[z] += fr[z] * int(v)
    out['pop2020_250m'] = {'mountain_and_foot': round(pop250[1]), 'neck': round(pop250[2])}

    # 500 m の時系列
    def read_zip(path, col):
        z = zipfile.ZipFile(path)
        txt = z.read(z.namelist()[0]).decode('cp932')
        r = list(csv.reader(io.StringIO(txt)))
        hdr = r[0]; ci = hdr.index(col)
        out = {}
        for row in r[2:]:
            if row and row[ci] not in ('', '*', '-'):
                out[row[0]] = int(row[ci])
        return out
    years = {}
    for y, sid in ((1995, 'T000752'), (2000, 'T000386'), (2005, 'T000387'), (2010, 'T000609'), (2015, 'T000847')):
        d = {}
        for c in ('6240', '6241'):
            d.update(read_zip(CACHE / f'estat/raw/{sid}_{c}.zip', f'{sid}001'))
        years[y] = d
    rows = con.execute(f"select KEY_CODE, T001101001 from '{PUB}/estat-census-mesh-500m-2020/data/parquet/T001101.parquet' where KEY_CODE like '6240%' or KEY_CODE like '6241%'").fetchall()
    years[2020] = {k: int(v) for k, v in rows if v not in (None, '*')}
    # 函館市の境界
    con.execute('install spatial; load spatial;')
    g = con.execute(f"select ST_AsWKB(geometry) from '{PUB}/jp-admin-2026-09/data/municipalities.parquet' where city='函館市'").fetchall()[0][0]
    city = wkb.loads(bytes(g)); cityp = prepared.prep(city)
    city_pop_official = con.execute(f"select population from '{PUB}/jp-admin-2026-09/data/municipalities.parquet' where city='函館市'").fetchall()[0][0]
    # 旧函館市の近似: 境界の中、東経 140.88 度より西
    series = {}
    c0 = None
    for y in sorted(years):
        d = years[y]
        tot_city = 0; tot_old = 0; sx = sy = 0.0; zpop = {1: 0.0, 2: 0.0}
        for code, v in d.items():
            lon, lat, _, _ = mesh_center(code)
            if not cityp.contains(Point(lon, lat)): continue
            tot_city += v
            if lon < 140.88:
                tot_old += v; sx += lon * v; sy += lat * v
            fr = zone_fractions(code)
            if fr:
                for z in (1, 2): zpop[z] += fr[z] * v
        cx, cy = sx / tot_old, sy / tot_old
        if c0 is None: c0 = (cx, cy)
        series[y] = {'city_total_mesh_center_in_boundary': tot_city, 'old_city_total': tot_old,
                     'old_city_centroid': [round(cx, 5), round(cy, 5)],
                     'centroid_shift_from_1995_km': round(math.hypot((cx - c0[0]) * MX, (cy - c0[1]) * MY) / 1000, 3),
                     'centroid_dist_from_summit_km': round(math.hypot((cx - POLY[0][0]) * MX, (cy - POLY[0][1]) * MY) / 1000, 3),
                     'mountain_and_foot_500m': round(zpop[1]), 'neck_500m': round(zpop[2])}
    out['series_500m'] = series
    out['city_pop_official_2020_in_admin_table'] = city_pop_official

    # 建物
    from plateau_pp.gsi_footprints import fetch_gsi_buildings
    feats = fetch_gsi_buildings([140.685, 41.742, 140.75, 41.79], CACHE / 'gsi_cache')
    cnt = {1: 0, 2: 0}; area = {1: 0.0, 2: 0.0}; robust = {1: 0, 2: 0}
    from shapely.geometry import Polygon
    for ft in feats:
        poly = Polygon(ft['geometry']['coordinates'][0])
        c = poly.centroid
        j = int(round((c.x - lons[0]) / meta['dlon'])); i = int(round((c.y - lats[0]) / meta['dlat']))
        if not (0 <= i < ny and 0 <= j < nx): continue
        z = int(zone[i, j])
        if z == 0: continue
        cnt[z] += 1
        a = poly.area * MX * MY
        area[z] += a
        if str(ft['properties'].get('vt_code')) in ('3102', '3103'): robust[z] += 1
    out['gsi_buildings'] = {'mountain_and_foot': cnt[1], 'neck': cnt[2],
                            'footprint_km2': {'mountain_and_foot': round(area[1] / 1e6, 3), 'neck': round(area[2] / 1e6, 3)},
                            'robust_or_highrise': {'mountain_and_foot': robust[1], 'neck': robust[2]},
                            'fetched_total': len(feats)}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    json.dump(out, open(HERE / 'out/zones.json', 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
