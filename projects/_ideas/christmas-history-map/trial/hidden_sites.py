"""Terrain and people around the 12 sites of 「長崎と天草地方の潜伏キリシタン関連遺産」, against where people in
Nagasaki prefecture live.

For each site (coordinates from research/trivia.md, checked against the nearest OSM church or place of the
same name within 1.5 km), and for 300 points drawn from Nagasaki prefecture's 2020 1 km mesh with probability
proportional to population (the baseline: "where a Nagasaki resident lives"):
- height at the point (GSI DEM 5 m where available, else 10 m);
- share of the land within 500 m steeper than 15 degrees;
- distance to the sea (nearest DEM cell with no land data, searched within 3 km);
- people living within 1 km and 3 km in 2020 (mesh centres).

Usage: uv run --no-project --with 'duckdb>=1.5.5' --with numpy python hidden_sites.py <repo root> <T001100.parquet> <osm parquet dir> [out.json]
"""
import json
import sys
from pathlib import Path

import duckdb
import numpy as np

SITES = {
    '原城跡': (32.6333, 130.2565, '原城'), '春日集落': (33.3414, 129.4472, '春日'), '中江ノ島': (33.3731, 129.4650, '中江ノ島'),
    '崎津集落': (32.3122, 130.0258, '崎津'), '出津集落': (32.8439, 129.7009, '出津'), '大野集落': (32.8648, 129.6859, '大野'),
    '黒島の集落': (33.1391, 129.5370, '黒島'), '野崎島の集落跡': (33.1873, 129.1297, '野首'), '頭ヶ島の集落': (33.0124, 129.1829, '頭ヶ島'),
    '久賀島の集落': (32.8022, 128.9038, '五輪'), '江上集落': (32.8552, 128.9041, '江上'), '大浦天主堂': (32.7571, 129.8686, '大浦'),
}
R = 6371.0


def km(lat1, lon1, lat2, lon2):
    a, b, c, d = map(np.radians, (lat1, lon1, lat2, lon2))
    h = np.sin((c - a) / 2) ** 2 + np.cos(a) * np.cos(c) * np.sin((d - b) / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(np.minimum(1, h)))


def terrain(sampler, lat, lon):
    dy, dx = 1 / 110.57, 1 / (111.32 * np.cos(np.radians(lat)))
    # 500 m disc at 10 m spacing for slope
    g = np.arange(-0.5, 0.5001, 0.01)
    X, Y = np.meshgrid(g, g)
    z = sampler(lon + X * dx, lat + Y * dy)
    gy, gx = np.gradient(z, 10.0)
    slope = np.degrees(np.arctan(np.hypot(gx, gy)))
    disc = (X ** 2 + Y ** 2 <= 0.25) & ~np.isnan(slope)
    steep = float((slope[disc] > 15).mean()) if disc.any() else float('nan')
    # distance to sea within 3 km at 25 m spacing
    g2 = np.arange(-3, 3.0001, 0.025)
    X2, Y2 = np.meshgrid(g2, g2)
    z2 = sampler(lon + X2 * dx, lat + Y2 * dy)
    sea = np.isnan(z2) | (z2 <= 0)
    d = np.hypot(X2, Y2)
    dsea = float(d[sea].min()) if sea.any() else float('nan')
    h = float(sampler(np.array([lon]), np.array([lat]))[0])
    return h, steep, dsea


def main(repo, census, osm, out=None):
    sys.path.insert(0, str(Path(repo) / 'packages' / 'pipeline'))
    from plateau_pp.gsi_dem_grid import dem_grid_sampler
    cache = Path(repo) / 'tmp' / '.cache' / 'gsi'
    con = duckdb.connect(); con.execute('INSTALL spatial; LOAD spatial;')
    mesh = con.execute(f"SELECT prefecture, CAST(KEY_CODE AS BIGINT), CAST(T001100001 AS BIGINT) FROM read_parquet('{census}')").fetchall()
    pref = np.array([int(r[0]) for r in mesh]); code = np.array([r[1] for r in mesh]); pop = np.array([r[2] for r in mesh], dtype=float)
    mlat = code // 1_000_000 / 1.5 + code // 1000 % 10 / 12 + code // 10 % 10 / 120 + 1 / 240
    mlon = code // 10_000 % 100 + 100 + code // 100 % 10 / 8 + code % 10 / 80 + 1 / 160
    res = {'sites': {}, 'baseline': {}}
    for name, (lat, lon, key) in SITES.items():
        hit = con.execute(f"""
          SELECT name, ST_Y(ST_Transform(ST_Centroid(way), 'EPSG:3857', 'EPSG:4326', always_xy := true)) AS la,
                 ST_X(ST_Transform(ST_Centroid(way), 'EPSG:3857', 'EPSG:4326', always_xy := true)) AS lo
          FROM read_parquet('{osm}/planet_osm_point.parquet')
          WHERE name LIKE '%{key}%' AND bbox.xmin BETWEEN ? AND ? AND bbox.ymin BETWEEN ? AND ?
          """, [lon * 111319.49 - 1500, lon * 111319.49 + 1500,
                np.degrees(np.log(np.tan(np.pi / 4 + np.radians(lat) / 2))) * 111319.49 - 1500,
                np.degrees(np.log(np.tan(np.pi / 4 + np.radians(lat) / 2))) * 111319.49 + 1500]).fetchall()
        near = sorted(((float(km(lat, lon, a, b)), n) for n, a, b in hit))[:1]
        s = dem_grid_sampler([lon - 0.04, lat - 0.03, lon + 0.04, lat + 0.03], cache)
        h, steep, dsea = terrain(s, lat, lon)
        d = km(lat, lon, mlat, mlon)
        res['sites'][name] = {'lat': lat, 'lon': lon, 'osm_check': near[0] if near else None, 'height_m': round(h, 1),
                              'steep_share_500m': round(steep, 3), 'sea_km': round(dsea, 2),
                              'pop_1km': int(pop[d <= 1].sum()), 'pop_3km': int(pop[d <= 3].sum())}
        print(name, res['sites'][name], flush=True)
    rng = np.random.default_rng(0)
    sel = np.where(pref == 42)[0]
    pick = rng.choice(sel, 300, p=pop[sel] / pop[sel].sum())
    vals = []
    for j in pick:
        lat, lon = mlat[j], mlon[j]
        s = dem_grid_sampler([lon - 0.04, lat - 0.03, lon + 0.04, lat + 0.03], cache)
        vals.append(terrain(s, lat, lon))
    v = np.array(vals)
    res['baseline'] = {'points': 300, 'median_height_m': round(float(np.nanmedian(v[:, 0])), 1),
                       'median_steep_share_500m': round(float(np.nanmedian(v[:, 1])), 3),
                       'median_sea_km': round(float(np.nanmedian(v[:, 2])), 2)}
    print('baseline', res['baseline'], flush=True)
    if out:
        Path(out).write_text(json.dumps(res, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main(*sys.argv[1:5])
