"""Population inside each smallest circle, by prefecture, and distances to big stations.

Usage: uv run --no-project --with 'duckdb>=1.5.5' --with numpy python by_pref.py <T001100.parquet> <smallest_circle.json>
"""
import json
import sys

import duckdb
import numpy as np

from smallest_circle import R_KM, unit

STATIONS = {'東京駅': (35.6812, 139.7671), '名古屋駅': (35.1709, 136.8815), '大阪駅': (34.7025, 135.4959),
            '仙台駅': (38.2601, 140.8822), '新潟駅': (37.9122, 139.0613), '京都駅': (34.9858, 135.7588)}


def main(census, circles_json):
    rows = duckdb.sql(f"SELECT prefecture, KEY_CODE, CAST(T001100001 AS BIGINT) FROM read_parquet('{census}')").fetchall()
    pref = np.array([int(r[0]) for r in rows])
    code = np.array([int(r[1]) for r in rows])
    pop = np.array([r[2] for r in rows], dtype=float)
    lat = code // 1_000_000 / 1.5 + code // 1000 % 10 / 12 + code // 10 % 10 / 120 + 1 / 240
    lon = code // 10_000 % 100 + 100 + code // 100 % 10 / 8 + code % 10 / 80 + 1 / 160
    xyz = unit(lat, lon)
    for c in json.load(open(circles_json, encoding='utf-8'))['circles']:
        cx = unit(np.array([c['centre_lat']]), np.array([c['centre_lon']]))[0]
        d = np.arccos(np.clip(xyz @ cx, -1, 1)) * R_KM
        inside = d <= c['radius_km']
        by = {p: (pop[(pref == p) & inside].sum(), pop[pref == p].sum()) for p in range(1, 48)}
        full = [p for p, (a, b) in by.items() if a >= 0.995 * b]
        part = {p: round(a / b, 2) for p, (a, b) in by.items() if 0 < a < 0.995 * b}
        st = {k: round(float(np.arccos(np.clip(unit(np.array([a]), np.array([b]))[0] @ cx, -1, 1)) * R_KM), 0) for k, (a, b) in STATIONS.items()}
        near = pop[d <= 10].sum()
        print(f"share {c['share']}: inside {pop[inside].sum():.0f}; whole prefectures {full}; partly {part}; "
              f"station km {st}; people within 10 km of the centre {near:.0f}")


if __name__ == '__main__':
    main(*sys.argv[1:3])
