"""Where is the centre of Japan? Several answers, each from a different way of measuring.

Population: 2020 census 1 km mesh (T001100). Land: municipality polygons of jp-admin-2026-09.
- population centroid: the Statistics Bureau's formula (weighted mean latitude; longitude weighted by population x cos
  latitude). It gives 北緯35度34分03.6秒、東経137度03分20.4秒, the Bureau's published 2020 figure (関市) to the tenth of a second.
- population median point: half of the people live north of its latitude, half east of its longitude.
- geometric median: the point with the least total straight-line distance to every resident (Weiszfeld).
- area centroid: the mean position of the land (municipalities weighted by area).
- smallest circle around every resident: the centre of the smallest circle holding everyone.
- smallest circle around the four extremities: 択捉島 (north), 南鳥島 (east), 沖ノ鳥島 (south), 与那国島 (west).
- half circle: from smallest_circle.py.

Usage: uv run --no-project --with 'duckdb>=1.5.5' --with numpy python japan_centres.py <T001100.parquet> <municipalities.parquet> [out.json]
"""
import json
import sys

import duckdb
import numpy as np

from smallest_circle import R_KM, load, unit

EXTREMES = {'択捉島 カモイワッカ岬 (北)': (45.5575, 148.7526), '南鳥島 (東)': (24.2828, 153.9867),
            '沖ノ鳥島 (南)': (20.4253, 136.0697), '与那国島 西崎 (西)': (24.4498, 122.9336)}


def to_ll(v):
    v = v / np.linalg.norm(v)
    return float(np.degrees(np.arcsin(v[2]))), float(np.degrees(np.arctan2(v[1], v[0])))


def weiszfeld(xyz, w, start, n=200):
    c = start / np.linalg.norm(start)
    for _ in range(n):
        d = np.arccos(np.clip(xyz @ c, -1, 1)) + 1e-9
        c_new = (xyz * (w / d)[:, None]).sum(0)
        c_new /= np.linalg.norm(c_new)
        if np.linalg.norm(c_new - c) < 1e-12:
            break
        c = c_new
    return c


def minimax(pts_xyz, start):
    """Centre of the smallest spherical cap holding all points (simple shrinking search)."""
    c = start / np.linalg.norm(start)
    step = 0.05
    best = np.arccos(np.clip(pts_xyz @ c, -1, 1)).max()
    while step > 1e-7:
        moved = False
        far = pts_xyz[np.argmax(np.arccos(np.clip(pts_xyz @ c, -1, 1)))]
        for trial in (c + step * (far - c),):
            t = trial / np.linalg.norm(trial)
            r = np.arccos(np.clip(pts_xyz @ t, -1, 1)).max()
            if r < best:
                c, best, moved = t, r, True
        # also try random small moves
        rng = np.random.default_rng(0)
        for _ in range(40):
            t = c + step * rng.normal(size=3)
            t /= np.linalg.norm(t)
            r = np.arccos(np.clip(pts_xyz @ t, -1, 1)).max()
            if r < best:
                c, best, moved = t, r, True
        if not moved:
            step /= 2
    return c, best * R_KM


def main(census, munis, out=None):
    lat, lon, pop = load(census)
    xyz = unit(lat, lon)
    res = {}
    c = (xyz * pop[:, None]).sum(0)
    # the Statistics Bureau's formula: latitude is the weighted mean, longitude is weighted by population x cos(latitude)
    cosl = np.cos(np.radians(lat))
    res['人口重心'] = (float((lat * pop).sum() / pop.sum()), float((lon * pop * cosl).sum() / (pop * cosl).sum()))
    order = np.argsort(lat); cum = np.cumsum(pop[order]); mlat = float(lat[order][np.searchsorted(cum, cum[-1] / 2)])
    order = np.argsort(lon); cum = np.cumsum(pop[order]); mlon = float(lon[order][np.searchsorted(cum, cum[-1] / 2)])
    res['人口の中央点 (南北と東西で半分ずつ)'] = (mlat, mlon)
    g = weiszfeld(xyz, pop, c)
    res['幾何中央値 (全員の移動距離の合計が最小)'] = to_ll(g)
    total_km = float((np.arccos(np.clip(xyz @ g, -1, 1)) * R_KM * pop).sum())
    tokyo = unit(np.array([35.6812]), np.array([139.7671]))[0]
    total_tokyo = float((np.arccos(np.clip(xyz @ tokyo, -1, 1)) * R_KM * pop).sum())
    con = duckdb.connect(); con.execute('INSTALL spatial; LOAD spatial;')
    rows = con.execute(f"""SELECT ST_X(ST_Centroid(geometry)), ST_Y(ST_Centroid(geometry)),
        ST_Area(ST_Transform(geometry, 'EPSG:4326', 'EPSG:6933', always_xy := true)) FROM read_parquet('{munis}')""").fetchall()
    rows = [r for r in rows if None not in r]
    mx, my, ma = (np.array([r[i] for r in rows], dtype=float) for i in range(3))
    res['面積の重心 (陸地の平均の位置)'] = to_ll((unit(my, mx) * ma[:, None]).sum(0))
    cc, rr = minimax(xyz[pop > 0], c)
    res['全員が入る最小の円の中心'] = to_ll(cc)
    ex = unit(np.array([v[0] for v in EXTREMES.values()]), np.array([v[1] for v in EXTREMES.values()]))
    ce, re_ = minimax(ex, ex.sum(0))
    res['東西南北の端が入る最小の円の中心'] = to_ll(ce)
    named = {}
    for k, (a, b) in res.items():
        hit = con.execute(f"SELECT pref || city || coalesce(ward, '') FROM read_parquet('{munis}') WHERE ST_Contains(geometry, ST_Point(?, ?))", [b, a]).fetchall()
        named[k] = {'lat': round(a, 4), 'lon': round(b, 4), 'place': hit[0][0] if hit else '(海の上)'}
    named['全員が入る最小の円の中心']['radius_km'] = round(rr, 1)
    named['東西南北の端が入る最小の円の中心']['radius_km'] = round(re_, 1)
    named['幾何中央値 (全員の移動距離の合計が最小)']['mean_km_per_person'] = round(total_km / pop.sum(), 1)
    named['幾何中央値 (全員の移動距離の合計が最小)']['mean_km_per_person_if_tokyo_station'] = round(total_tokyo / pop.sum(), 1)
    for k, v in named.items():
        print(k, v, flush=True)
    if out:
        open(out, 'w', encoding='utf-8').write(json.dumps(named, ensure_ascii=False, indent=1) + '\n')


if __name__ == '__main__':
    main(*sys.argv[1:4])
