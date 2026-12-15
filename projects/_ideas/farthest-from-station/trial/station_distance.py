"""How far from a railway station do the people of Japan live?

People: 2020 census 1 km mesh (T001100, total population), each square at its centre. Stations: ekidata.jp
station table of 2026-07-31, operating stations (e_status = 0), including tram and monorail stops as listed there.
Straight-line (great-circle) distance from each square to the nearest station.

Prints the share of people by distance band, by prefecture, the most populous squares far from any station,
and the farthest inhabited squares; writes a JSON summary.

Usage: uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with scipy python station_distance.py <T001100.parquet> <station.parquet> <municipalities.parquet> [out.json]
"""
import json
import sys

import duckdb
import numpy as np
from scipy.spatial import cKDTree

R = 6371.0


def xyz(lat, lon):
    a, b = np.radians(lat), np.radians(lon)
    return np.stack([np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)], 1)


def main(census, stations, munis, out=None):
    con = duckdb.connect(); con.execute('INSTALL spatial; LOAD spatial;')
    rows = con.execute(f"SELECT prefecture, CAST(KEY_CODE AS BIGINT), CAST(T001100001 AS BIGINT) FROM read_parquet('{census}')").fetchall()
    pref = np.array([int(r[0]) for r in rows]); code = np.array([r[1] for r in rows]); pop = np.array([r[2] for r in rows], dtype=float)
    lat = code // 1_000_000 / 1.5 + code // 1000 % 10 / 12 + code // 10 % 10 / 120 + 1 / 240
    lon = code // 10_000 % 100 + 100 + code // 100 % 10 / 8 + code % 10 / 80 + 1 / 160
    st = con.execute(f"SELECT station_name, lat, lon, line_cd FROM read_parquet('{stations}') WHERE e_status = 0").fetchall()
    sname = [s[0] for s in st]; slat = np.array([s[1] for s in st]); slon = np.array([s[2] for s in st])
    tree = cKDTree(xyz(slat, slon))
    chord, j = tree.query(xyz(lat, lon))
    d = 2 * R * np.arcsin(chord / 2)
    total = pop.sum()
    bands = [0, 1, 2, 5, 10, 20, 50, 1e9]
    res = {'people': int(total), 'stations': len(st), 'bands': {}, 'prefectures': {}, 'populous_far': [], 'farthest': []}
    for lo, hi in zip(bands[:-1], bands[1:]):
        m = (d >= lo) & (d < hi)
        res['bands'][f'{lo}-{hi if hi < 1e9 else "inf"}km'] = {'people': int(pop[m].sum()), 'share': round(float(pop[m].sum() / total), 4)}
    res['median_km_per_person'] = round(float(np.interp(0.5, np.cumsum(pop[np.argsort(d)]) / total, np.sort(d))), 2)
    for p in range(1, 48):
        m = pref == p
        res['prefectures'][p] = {'share_over_5km': round(float(pop[m & (d >= 5)].sum() / pop[m].sum()), 4),
                                 'mean_km': round(float((d[m] * pop[m]).sum() / pop[m].sum()), 2)}

    def place(i):
        h = con.execute(f"SELECT pref || city || coalesce(ward, '') FROM read_parquet('{munis}') WHERE ST_Contains(geometry, ST_Point(?, ?))", [lon[i], lat[i]]).fetchall()
        return h[0][0] if h else None

    far = np.where(d >= 10)[0]
    for i in far[np.argsort(-pop[far])][:15]:
        res['populous_far'].append({'code': int(code[i]), 'place': place(i), 'people': int(pop[i]), 'km': round(float(d[i]), 1), 'nearest': sname[j[i]]})
    for i in np.argsort(-d)[:15]:
        res['farthest'].append({'code': int(code[i]), 'place': place(i), 'people': int(pop[i]), 'km': round(float(d[i]), 1), 'nearest': sname[j[i]]})
    text = json.dumps(res, ensure_ascii=False, indent=1)
    if out:
        open(out, 'w', encoding='utf-8').write(text + '\n')
    print(text)


if __name__ == '__main__':
    main(*sys.argv[1:5])
