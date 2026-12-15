"""Where was the half-of-Japan circle in past census years?

Mesh populations exist only for recent censuses, so for each year the 2020 1 km mesh population is
rescaled inside each prefecture to that year's prefectural total (IPSS 人口統計資料集 表12-2,
pref_population_1920_2050_ipss.csv, thousands; 2030 to 2050 are the 2023 projections, 表12-6). This keeps the 2020 pattern inside each prefecture and
moves only the balance between prefectures, so it shows the shift between regions, not inside them.

Usage: uv run --no-project --with 'duckdb>=1.5.5' --with numpy python half_circle_by_year.py <T001100.parquet> <pref csv> [out.json]
"""
import csv
import json
import sys

import duckdb
import numpy as np

from smallest_circle import Pop, best_centre

YEARS = ['1920', '1940', '1950', '1960', '1970', '1980', '1990', '2000', '2010', '2020', '2030', '2040', '2050']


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
        scale = np.array([float(table[p][y]) * 1000 / base[p] if table[p][y].replace('.', '').isdigit() else 0.0
                          for p in range(1, 48)])
        w = pop * scale[pref - 1]
        clat, clon, r = best_centre(Pop(lat, lon, w), 0.5, lat, lon, w)
        res.append({'year': y, 'total': round(w.sum()), 'centre_lat': round(clat, 4), 'centre_lon': round(clon, 4), 'radius_km': round(r, 1)})
        print(res[-1], flush=True)
    if out:
        open(out, 'w', encoding='utf-8').write(json.dumps(res, ensure_ascii=False, indent=1) + '\n')


if __name__ == '__main__':
    main(*sys.argv[1:4])
