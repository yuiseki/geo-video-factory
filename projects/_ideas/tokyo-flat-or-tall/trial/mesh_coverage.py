"""Building coverage and floor-area ratio per 1 km mesh in Tokyo's 23 wards, and the census population of the same mesh.

Data: the ward CSVs of fetch_floor_attrs.py, and the 2020 census 1 km mesh (T001100, population) at
/sata_hdd_24tb/hf_data/__published/estat-census-mesh-2020/data/parquet/.

Method: the parts of one survey record are merged as in floor_area.py (read_ward). Each building goes to the 1 km mesh (3rd-order, 8 digits) of its point (lon, lat). Per mesh: footprint
sum, floor sum (footprint x storeys x factor, as floor_area.py), detached-house share of the footprint, and the
footprint-weighted mean storeys. Gross coverage = footprint / mesh area; gross FAR = floor / mesh area.
Only 'inner' meshes are kept: all 8 neighbours also hold 200+ buildings, so meshes cut by the ward boundary,
the sea or a river are left out. A mesh is 'detached-house land' when detached houses (usage 住宅) hold 40 %+
of its footprint and the mean storeys is 2.5 or less.

Usage: python -I mesh_coverage.py <dir of ward CSVs> <out.json>
"""
import csv
import glob
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parent))
from floor_area import read_ward  # noqa: E402

CENSUS = '/sata_hdd_24tb/hf_data/__published/estat-census-mesh-2020/data/parquet/'


def mesh3(lon, lat):
    p = int(lat * 1.5)
    u = int(lon - 100)
    q = int((lat * 1.5 - p) * 8)
    r = int((lon - 100 - u) * 8)
    s = int(((lat * 1.5 - p) * 8 - q) * 10)
    t = int(((lon - 100 - u) * 8 - r) * 10)
    return p * 1000000 + u * 10000 + q * 1000 + r * 100 + s * 10 + t


def mesh_area_km2(c):
    p, q, s = c // 1000000, c // 1000 % 10, c // 10 % 10
    lat = p / 1.5 + q / 12 + s / 120 + 1 / 240
    return (1 / 120 * 111.32) * (1 / 80 * 111.32 * math.cos(math.radians(lat)))


def neighbours(c):
    p, u, q, r, s, t = c // 1000000, c // 10000 % 100, c // 1000 % 10, c // 100 % 10, c // 10 % 10, c % 10
    yi, xi = (p * 8 + q) * 10 + s, (u * 8 + r) * 10 + t
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy or dx:
                y, x = yi + dy, xi + dx
                yield (y // 80) * 1000000 + (x // 80) * 10000 + (y // 10 % 8) * 1000 + (x // 10 % 8) * 100 + (y % 10) * 10 + x % 10


def census_population():
    files = [f for f in glob.glob(CENSUS + '**/*.parquet', recursive=True) if 'T001100' in f]
    pop = {}
    for f in files:
        t = pq.read_table(f)
        cols = t.column_names
        key = t.column('KEY_CODE').to_pylist()
        val = t.column(cols[cols.index('KEY_CODE') + 2] if 'T001100001' not in cols else 'T001100001').to_pylist()
        for k, v in zip(key, val):
            try:
                pop[int(k)] = int(v)
            except (TypeError, ValueError):
                pass
    return pop


def main(d, out):
    m = defaultdict(lambda: defaultdict(float))
    for path in sorted(Path(d).glob('131*.csv')):
        for r in read_ward(path):
            try:
                a = float(r['roof_area_m2'])
                lon, lat = float(r['lon']), float(r['lat'])
            except (TypeError, ValueError):
                continue
            if not (0 < a < 1e6):
                continue
            h = float(r['height_m']) if r['height_m'] not in ('', 'None') else None
            try:
                st = float(r['storeys_above'])
            except (TypeError, ValueError):
                st = None
            n = st if st is not None and 1 <= st <= 120 else (max(1, round(h / 3.5)) if h and 0 < h < 1000 else 1)
            try:
                fac = float(r.get('floor_factor') or 1)
            except ValueError:
                fac = 1.0
            if not (0 < fac <= 1.5):
                fac = 1.0
            c = mesh3(lon, lat)
            x = m[c]
            x['n'] += 1
            x['fp'] += a
            x['floor'] += a * n * fac
            x['st_w'] += a * n
            if r['usage'] == '住宅':
                x['fp_house'] += a
    pop = census_population()
    inner = [c for c in m if m[c]['n'] >= 200 and all(m.get(nb, {}).get('n', 0) >= 200 for nb in neighbours(c))]
    rows = []
    for c in inner:
        x = m[c]
        area = mesh_area_km2(c)
        rows.append({'mesh': c, 'cov': x['fp'] / 1e6 / area, 'far': x['floor'] / 1e6 / area,
                     'house_share': x['fp_house'] / x['fp'], 'mean_storeys': x['st_w'] / x['fp'],
                     'pop_per_km2': pop.get(c, 0) / area, 'floor_per_person': x['floor'] / pop[c] if pop.get(c) else None})
    detached = [r for r in rows if r['house_share'] >= 0.4 and r['mean_storeys'] <= 2.5]
    q = lambda xs: [round(v, 3) for v in statistics.quantiles(xs, n=4)] if len(xs) > 3 else xs
    res = {
        'meshes_with_buildings': len(m), 'inner_meshes': len(rows),
        'inner_cov_quartiles': q([r['cov'] for r in rows]), 'inner_far_quartiles': q([r['far'] for r in rows]),
        'detached_meshes': len(detached),
        'detached_cov_quartiles': q([r['cov'] for r in detached]), 'detached_far_quartiles': q([r['far'] for r in detached]),
        'detached_pop_density_quartiles': q([r['pop_per_km2'] for r in detached]),
        'densest_meshes': sorted(({'mesh': r['mesh'], 'pop_per_km2': round(r['pop_per_km2']), 'far': round(r['far'], 2),
                                   'cov': round(r['cov'], 3)} for r in rows), key=lambda r: -r['pop_per_km2'])[:5],
        'census_pop_23wards_meshes_with_buildings': sum(pop.get(c, 0) for c in m),
    }
    Path(out).write_text(json.dumps(res, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main(*sys.argv[1:3])
