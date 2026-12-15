"""What lies inside the smallest circles found by smallest_circle.py.

For each circle: the municipality at the centre, the population inside by prefecture, and the
largest cities just outside. Also the radius landscape for the 50 % circle, to see whether other
centres come close (local minima on the 0.1 degree grid).

Usage: uv run --no-project --with 'duckdb>=1.5.5' --with numpy python inside.py <T001100.parquet> <municipalities.parquet> <smallest_circle.json>
"""
import json
import sys

import duckdb
import numpy as np

from smallest_circle import R_KM, Pop, load, unit


def main(census, munis, circles_json):
    lat, lon, pop = load(census)
    P = Pop(lat, lon, pop)
    con = duckdb.connect()
    con.execute('INSTALL spatial; LOAD spatial;')
    cols = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM read_parquet('{munis}')").fetchall()]
    print('municipality columns:', cols)
    geom = 'geometry' if 'geometry' in cols else cols[-1]
    circles = json.load(open(circles_json, encoding='utf-8'))['circles']
    for c in circles:
        hit = con.execute(
            f"SELECT * EXCLUDE ({geom}) FROM read_parquet('{munis}') WHERE ST_Contains({geom}, ST_Point(?, ?))",
            [c['centre_lon'], c['centre_lat']]).fetchall()
        print(c, '->', hit)
    # 50 % landscape on the coarse grid
    cand = np.array(sorted(set(zip(np.round(lat, 1), np.round(lon, 1)))))
    rad = P.radii(cand[:, 0], cand[:, 1], [0.5])[:, 0]
    order = np.argsort(rad)
    picked = []
    for i in order:
        a, b = cand[i]
        if all(np.hypot(a - x, (b - y) * 0.8) > 1.0 for x, y, _ in picked):
            picked.append((a, b, rad[i]))
        if len(picked) == 6:
            break
    print('50% local minima (lat, lon, km):', [(round(a, 1), round(b, 1), round(r, 1)) for a, b, r in picked])


if __name__ == '__main__':
    main(*sys.argv[1:4])
