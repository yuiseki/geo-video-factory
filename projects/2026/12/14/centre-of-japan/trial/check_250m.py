"""Check the half circle with the 250 m mesh: do Saku and the runner-up (奥三河) keep their order?

Reads the 2020 census by 250 m mesh (T001102, JGD2000, total population column T001102001) and refines
the 50 % circle around the two candidate centres found with the 1 km mesh.

Usage: uv run --no-project --with 'duckdb>=1.5.5' --with numpy python check_250m.py <T001102.parquet> [out.json]
"""
import json
import sys

import duckdb
import numpy as np

from smallest_circle import Pop

CANDIDATES = {'佐久市 (1 km の 1 位)': (36.2316, 138.3945), '奥三河のあたり (1 km の 2 位)': (35.2, 137.7)}


def load250(path):
    rows = duckdb.sql(f"SELECT KEY_CODE, TRY_CAST(T001102001 AS BIGINT) FROM read_parquet('{path}')").fetchall()
    code = np.array([int(c) for c, p in rows if p])
    pop = np.array([p for c, p in rows if p], dtype=float)
    base, half, quarter = code // 100, code // 10 % 10, code % 10
    p, u = base // 1_000_000, base // 10_000 % 100
    q, r, s, t = base // 1000 % 10, base // 100 % 10, base // 10 % 10, base % 10
    lat = p / 1.5 + q / 12 + s / 120 + (half >= 3) / 240 + (quarter >= 3) / 480 + 1 / 960
    lon = u + 100 + r / 8 + t / 80 + np.isin(half, [2, 4]) / 160 + np.isin(quarter, [2, 4]) / 320 + 1 / 640
    return lat, lon, pop


def main(path, out=None):
    lat, lon, pop = load250(path)
    P = Pop(lat, lon, pop)
    res = {'squares': int(len(pop)), 'total': int(pop.sum()), 'candidates': {}}
    for name, (a, b) in CANDIDATES.items():
        best = (a, b, P.radii([a], [b], [0.5])[0, 0])
        step = 0.04
        for _ in range(5):
            offs = np.arange(-4, 5) * step
            pts = np.array([(best[0] + da, best[1] + db) for da in offs for db in offs])
            rad = P.radii(pts[:, 0], pts[:, 1], [0.5])[:, 0]
            i = int(np.argmin(rad))
            if rad[i] < best[2]:
                best = (float(pts[i, 0]), float(pts[i, 1]), float(rad[i]))
            step /= 3
        res['candidates'][name] = {'lat': round(best[0], 4), 'lon': round(best[1], 4), 'radius_km': round(best[2], 2)}
        print(name, res['candidates'][name], flush=True)
    print('total', res['total'])
    if out:
        open(out, 'w', encoding='utf-8').write(json.dumps(res, ensure_ascii=False, indent=1) + '\n')


if __name__ == '__main__':
    main(*sys.argv[1:3])
