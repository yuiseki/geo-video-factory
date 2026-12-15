"""A route for Santa through every 1 km square of Japan where children live.

Squares: the 2020 census 1 km mesh with 0-14 year olds (T001100, column T001100004 > 0). Squares whose child
count is hidden ('*') are left out and counted separately.
Method (divide and conquer, an upper bound on the shortest tour):
1. group the squares by their 10 km parent square (2nd-level mesh);
2. order the parent squares by a tour over their centroids (LKH through elkai);
3. inside each parent square, solve a tour (LKH) and open it where it best joins the previous and next squares.
Distances are great-circle on a sphere (R = 6371 km); within a parent square a local plane is used.

Usage: uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with elkai python santa_route.py <T001100.parquet> <out_dir>
Writes <out_dir>/route.csv (order, key_code, lon, lat, children) and prints a summary as JSON.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import duckdb
import elkai
import numpy as np

R = 6371.0


def mesh_ll(code):
    p, u = code // 1_000_000, code // 10_000 % 100
    q, r, s, t = code // 1000 % 10, code // 100 % 10, code // 10 % 10, code % 10
    return p / 1.5 + q / 12 + s / 120 + 1 / 240, u + 100 + r / 8 + t / 80 + 1 / 160


def gc(lat1, lon1, lat2, lon2):
    a, b, c, d = map(np.radians, (lat1, lon1, lat2, lon2))
    h = np.sin((c - a) / 2) ** 2 + np.cos(a) * np.cos(c) * np.sin((d - b) / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(np.minimum(1, h)))


def solve(xy):
    n = len(xy)
    if n <= 3:
        return list(range(n))
    tour = elkai.Coordinates2D({i: (float(x), float(y)) for i, (x, y) in enumerate(xy)}).solve_tsp(runs=1)
    return tour[:-1] if tour[0] == tour[-1] else tour


def solve_cell(args):
    lat, lon = args
    xy = np.stack([(lon - lon.mean()) * np.cos(np.radians(lat.mean())) * 111.32, (lat - lat.mean()) * 110.57], 1)
    return solve(xy)


def main(parquet, out_dir):
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    rows = duckdb.sql(f"SELECT CAST(KEY_CODE AS BIGINT), T001100004 FROM read_parquet('{parquet}')").fetchall()
    hidden = sum(1 for _, c in rows if c == '*')
    rows = [(k, int(c)) for k, c in rows if c not in ('*', '') and int(c) > 0]
    code = np.array([k for k, _ in rows]); kids = np.array([c for _, c in rows])
    lat, lon = mesh_ll(code)
    parent = code // 100
    cells = np.unique(parent)
    idx = {c: np.where(parent == c)[0] for c in cells}
    clat = np.array([lat[idx[c]].mean() for c in cells]); clon = np.array([lon[idx[c]].mean() for c in cells])
    cxy = np.stack([(clon - 137) * np.cos(np.radians(36)) * 111.32, (clat - 36) * 110.57], 1)
    corder = solve(cxy)
    print(f'{len(rows)} squares in {len(cells)} parent squares; {hidden} hidden squares left out', flush=True)
    with ProcessPoolExecutor(4) as pool:
        tours = list(pool.map(solve_cell, [(lat[idx[cells[i]]], lon[idx[cells[i]]]) for i in corder], chunksize=16))
    # open each cell tour at the rotation that best links to the next cell's centroid
    route = []
    for k, i in enumerate(corder):
        members = idx[cells[i]][tours[k]]
        nxt = corder[(k + 1) % len(corder)]
        best, best_cost = 0, None
        prev = route[-1] if route else None
        for s in range(len(members)):
            first, last = members[s], members[s - 1]
            cost = gc(lat[last], lon[last], clat[nxt], clon[nxt])
            if prev is not None:
                cost += gc(lat[prev], lon[prev], lat[first], lon[first])
            if best_cost is None or cost < best_cost:
                best, best_cost = s, cost
        route.extend(np.roll(members, -best).tolist())
    route = np.array(route)
    legs = gc(lat[route], lon[route], lat[np.roll(route, -1)], lon[np.roll(route, -1)])
    total = float(legs.sum())
    top = np.argsort(legs)[::-1][:10]
    with open(out / 'route.csv', 'w') as f:
        f.write('order,key_code,lon,lat,children\n')
        for o, j in enumerate(route):
            f.write(f'{o},{code[j]},{lon[j]:.5f},{lat[j]:.5f},{kids[j]}\n')
    summary = {'squares': int(len(rows)), 'parent_squares': int(len(cells)), 'hidden_squares_left_out': hidden,
               'children': int(kids.sum()), 'tour_km': round(total, 1), 'earth_laps': round(total / 40075, 2),
               'longest_legs_km': [{'from': int(code[route[t]]), 'to': int(code[route[(t + 1) % len(route)]]), 'km': round(float(legs[t]), 1)} for t in top]}
    (out / 'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=1) + '\n')
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    print('== done ==', flush=True)


if __name__ == '__main__':
    main(*sys.argv[1:3])
