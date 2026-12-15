"""The two good places for the half-of-Japan circle, year by year: near Neba (south Nagano) and near Saku (east Nagano).

Same weights as half_circle_by_year.py (2020 mesh rescaled inside each prefecture to the year's prefectural total,
so it is an approximation outside 2020). For each year and each place, the smallest radius holding half the people,
searched inside a fixed box around the place (the boxes do not overlap), then finer; a best point on the box edge is flagged. Shows when the north candidate overtakes the south.

Usage: uv run --no-project --with 'duckdb>=1.5.5' --with numpy python two_candidates_by_year.py <T001100.parquet> <pref csv> [out.json]
"""
import csv
import json
import sys

import duckdb
import numpy as np

from half_circle_by_year import YEARS
from smallest_circle import Pop

# fixed boxes that do not overlap (lat0, lat1, lon0, lon1); a best point on the box's edge is not a valley of its own
BOXES = {"根羽村のあたり": (34.95, 35.55, 137.25, 137.95), "佐久市のあたり": (35.95, 36.55, 138.05, 138.75)}


def local_best(P, box, steps=(0.05, 0.01, 0.002)):
    lat0, lat1, lon0, lon1 = box
    clat, clon, half = (lat0 + lat1) / 2, (lon0 + lon1) / 2, max(lat1 - lat0, lon1 - lon0) / 2
    for st in steps:
        g = np.arange(-half, half + 1e-9, st)
        la = np.clip((clat + g[:, None] + 0 * g[None, :]).ravel(), lat0, lat1)
        lo = np.clip((clon + 0 * g[:, None] + g[None, :]).ravel(), lon0, lon1)
        r = P.radii(la, lo, [0.5])[:, 0]
        i = int(np.argmin(r))
        clat, clon, best_r = float(la[i]), float(lo[i]), float(r[i])
        half = st * 2
    edge = min(clat - lat0, lat1 - clat, clon - lon0, lon1 - clon) < 0.003
    return clat, clon, best_r, edge


def main(census, pref_csv, out=None):
    rows = duckdb.sql(f"SELECT prefecture, KEY_CODE, CAST(T001100001 AS BIGINT) FROM read_parquet('{census}')").fetchall()
    pref = np.array([int(r[0]) for r in rows])
    code = np.array([int(r[1]) for r in rows])
    pop = np.array([r[2] for r in rows], dtype=float)
    lat = code // 1_000_000 / 1.5 + code // 1000 % 10 / 12 + code // 10 % 10 / 120 + 1 / 240
    lon = code // 10_000 % 100 + 100 + code // 100 % 10 / 8 + code % 10 / 80 + 1 / 160
    table = {int(r['pref_code']): r for r in csv.DictReader(open(pref_csv, encoding='utf-8'))}
    base = {p: pop[pref == p].sum() for p in range(1, 48)}
    res = []
    for y in YEARS:
        scale = np.array([float(table[p][y]) * 1000 / base[p] for p in range(1, 48)])
        P = Pop(lat, lon, pop * scale[pref - 1])
        row = {"year": y}
        for name, box in BOXES.items():
            la, lo, r, edge = local_best(P, box)
            row[name] = {"lat": round(la, 3), "lon": round(lo, 3), "radius_km": round(r, 1), "on_box_edge": edge}
        res.append(row)
        print(row, flush=True)
    if out:
        open(out, 'w', encoding='utf-8').write(json.dumps(res, ensure_ascii=False, indent=1) + '\n')


if __name__ == '__main__':
    main(*sys.argv[1:4])
