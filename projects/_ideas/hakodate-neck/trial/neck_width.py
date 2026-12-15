"""函館のくびれ (陸繋砂州) の幅と標高を、地理院の標高タイルの「海 (値なし)」から測る。

データ: 国土地理院 標高タイル (DEM5A、無い所は DEM10B)。plateau_pp.gsi_dem_grid.dem_grid_sampler で取り、
        キャッシュは REPO/tmp/.cache/gsi。海は標高の値が無い (NaN)。
方法:
  1. bbox を約 5 m の升目で標高を引く。NaN のうち bbox の端につながる大きな塊を「海」、それ以外の NaN
     (川・池・欠け) は陸とみなす。
  2. 海を、函館山の山頂から南西の bbox 角へ引いた壁で「函館湾 (西・北)」と「津軽海峡 (南・東、大森浜の側)」に分ける。
  3. 津軽海峡の側からの距離 (陸を通る直線距離、ユークリッド距離変換) を、函館湾の岸の各点で読む。
     その最小が「海から海まで」いちばん細い所の幅。岸壁と船だまりも陸と海として地図どおりに扱う。
  4. 中心線 (函館山の山頂から五稜郭の先) に沿って 25 m ごとに、その点から両方の海への距離の和を出し、幅の推移とする。
  5. 中心線から見た幅の最小区間の前後の陸の標高を出す (帯の標高は neck_stats.py で出す)。
使い方 (REPO で):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with numpy --with scipy --with pillow python -I projects/_ideas/hakodate-neck/trial/neck_width.py
出力: trial/out/neck_width.json、trial/out/neck_profile.csv
"""
import json, math, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / 'packages' / 'pipeline'))
import numpy as np
from scipy import ndimage
from plateau_pp.gsi_dem_grid import dem_grid_sampler

BBOX = [140.68, 41.735, 140.81, 41.835]
LAT0 = 41.78
MX = math.cos(math.radians(LAT0)) * 111320.0
MY = 110950.0
STEP_DEG = 0.00005  # 約 4-5 m

def main():
    f = dem_grid_sampler(BBOX, REPO / 'tmp/.cache/gsi')
    lons = np.arange(BBOX[0], BBOX[2], STEP_DEG * MY / MX)
    lats = np.arange(BBOX[1], BBOX[3], STEP_DEG)
    LON, LAT = np.meshgrid(lons, lats)
    H = f(LON, LAT)
    nan = np.isnan(H)
    lab, n = ndimage.label(nan)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    sizes = ndimage.sum(nan, lab, list(edge)) if edge else []
    sea_ids = [i for i, s in zip(edge, sizes) if s > 20000]
    sea = np.isin(lab, sea_ids)
    land = ~sea
    dx = STEP_DEG * MY  # 升目の 1 辺 (m)
    print('grid', H.shape, 'cell m', round(dx, 2), 'sea cells', int(sea.sum()), 'land', int(land.sum()))

    ny, nx = land.shape
    cellx = (lons[1] - lons[0]) * MX
    celly = STEP_DEG * MY
    # 壁: 山頂 -> 南西の角
    wall = np.zeros_like(land)
    a0 = ((140.7044 - BBOX[0]) / (lons[1] - lons[0]), (41.7590 - BBOX[1]) / STEP_DEG)
    for t in np.linspace(0, 1, 20000):
        j = int(round(a0[0] * (1 - t))); i = int(round(a0[1] * (1 - t)))
        wall[max(i-1,0):i+2, max(j-1,0):j+2] = True
    sea2 = sea & ~wall
    lab2, n2 = ndimage.label(sea2)
    ids, cnt = np.unique(lab2[lab2 > 0], return_counts=True)
    big = ids[np.argsort(-cnt)[:2]]
    def lab_at(lon, lat):
        return lab2[int(round((lat - lats[0]) / STEP_DEG)), int(round((lon - lons[0]) / (lons[1] - lons[0])))]
    bay_id = lab_at(140.69, 41.79)      # 函館湾の中
    strait_id = lab_at(140.76, 41.75)   # 津軽海峡 (大森浜の沖)
    assert bay_id and strait_id and bay_id != strait_id, (bay_id, strait_id)
    bay = lab2 == bay_id; strait = lab2 == strait_id
    print('bay cells', int(bay.sum()), 'strait cells', int(strait.sum()))
    d_strait = ndimage.distance_transform_edt(~strait, sampling=(celly, cellx))
    d_bay = ndimage.distance_transform_edt(~bay, sampling=(celly, cellx))
    # 函館湾の岸 (湾の升目に接する陸)
    shore_bay = land & ndimage.binary_dilation(bay)
    LONg, LATg = LON, LAT
    distsum = np.hypot((LONg - 140.7044) * MX, (LATg - 41.7590) * MY)
    cand = shore_bay & (distsum > 800) & (LATg < 41.80) & (LONg > 140.712)  # 山の西と南の岸 (壁の近く) を除く
    k = np.argmin(np.where(cand, d_strait, np.inf))
    i, j = np.unravel_index(k, land.shape)
    w = float(d_strait[i, j])
    # 反対の岸の点
    shore_str = land & ndimage.binary_dilation(strait)
    dd = np.where(shore_str, np.hypot((LONg - LONg[i, j]) * MX, (LATg - LATg[i, j]) * MY), np.inf)
    k2 = np.argmin(dd); i2, j2 = np.unravel_index(k2, land.shape)
    p1 = (float(LONg[i, j]), float(LATg[i, j])); p2 = (float(LONg[i2, j2]), float(LATg[i2, j2]))
    tt = np.linspace(0, 1, 400)
    hl = f(p1[0] + (p2[0] - p1[0]) * tt, p1[1] + (p2[1] - p1[1]) * tt)
    out = {'min_width_m': round(w, 1), 'bay_side_point': [round(p1[0], 5), round(p1[1], 5)],
           'strait_side_point': [round(p2[0], 5), round(p2[1], 5)],
           'chord_len_m': round(math.hypot((p2[0]-p1[0])*MX, (p2[1]-p1[1])*MY), 1),
           'chord_height_max_m': round(float(np.nanmax(hl)), 2), 'chord_height_mean_m': round(float(np.nanmean(hl)), 2)}
    # 中心線に沿った幅
    poly = [(140.7044, 41.7590), (140.7150, 41.7660), (140.7266, 41.7737), (140.7420, 41.7860), (140.7570, 41.7969), (140.7800, 41.8150)]
    rows = []; s_al = 0.0; prev = None
    for (a, b), (c, d) in zip(poly[:-1], poly[1:]):
        L = math.hypot((c - a) * MX, (d - b) * MY)
        for t in np.arange(0, L, 25.0):
            lon = a + (c - a) * t / L; lat = b + (d - b) * t / L
            if prev: s_al += math.hypot((lon - prev[0]) * MX, (lat - prev[1]) * MY)
            prev = (lon, lat)
            jj = int(round((lon - lons[0]) / (lons[1] - lons[0]))); ii = int(round((lat - lats[0]) / STEP_DEG))
            rows.append((s_al, lon, lat, float(d_bay[ii, jj] + d_strait[ii, jj]) if land[ii, jj] else None, float(H[ii, jj]) if land[ii, jj] else None))
    with open(HERE / 'out/neck_profile.csv', 'w') as fp:
        fp.write('along_from_summit_m,lon,lat,bay_plus_strait_dist_m,height_m\n')
        for r in rows:
            fp.write(f"{r[0]:.0f},{r[1]:.5f},{r[2]:.5f},{'' if r[3] is None else round(r[3])},{'' if r[4] is None or np.isnan(r[4]) else round(r[4],1)}\n")
    v = [r for r in rows if r[3] is not None and r[0] > 800]
    m = min(v, key=lambda r: r[3])
    out['centreline_min'] = {'along_from_summit_m': round(m[0]), 'lon': round(m[1], 5), 'lat': round(m[2], 5), 'width_m': round(m[3])}
    np.save(REPO / 'tmp/.cache/hakodate-neck/dem_grid.npy', np.where(land, H, np.nan).astype(np.float32))
    np.save(REPO / 'tmp/.cache/hakodate-neck/width_grid.npy', np.where(land, d_bay + d_strait, np.nan).astype(np.float32))
    json.dump({'bbox': BBOX, 'lons0': float(lons[0]), 'dlon': float(lons[1]-lons[0]), 'lats0': float(lats[0]), 'dlat': STEP_DEG, 'shape': list(H.shape)}, open(REPO / 'tmp/.cache/hakodate-neck/dem_grid.json', 'w'))
    print(json.dumps(out, ensure_ascii=False, indent=1))
    json.dump(out, open(HERE / 'out/neck_width.json', 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
