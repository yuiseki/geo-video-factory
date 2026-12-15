"""Height profile (cross-section) of the buildings along a straight transect.

Data: Tokyo 23 wards building CSVs (REPO/tmp/.cache/tokyo-flat-or-tall/floor/) or the other cities'
(REPO/tmp/.cache/height-cliffs/cities/).
Method: buildings whose centre lies within W m of the segment A->B are binned by distance along it (BIN m);
per bin: count, max height, footprint-weighted mean height, weighted designated FAR (Tokyo only).

Usage: python -I profile.py <city> <name> <lonA> <latA> <lonB> <latB> [W=40] [BIN=25]
Writes REPO/tmp/.cache/height-cliffs/profiles/<name>.csv and prints the profile.
"""
import sys
from pathlib import Path

import duckdb
import numpy as np

REPO = Path(__file__).resolve().parents[4]
CACHE = REPO / 'tmp' / '.cache'
GLOB = {'tokyo': (str(CACHE / 'tokyo-flat-or-tall/floor/131*.csv'), 'roof_area_m2', 'far_pct'),
        'kyoto': (str(CACHE / 'height-cliffs/cities/261*.csv'), 'bbox_area_m2*0.7', 'NULL'),
        'osaka': (str(CACHE / 'height-cliffs/cities/271*.csv'), 'bbox_area_m2*0.7', 'NULL'),
        'fukuoka': (str(CACHE / 'height-cliffs/cities/401*.csv'), 'bbox_area_m2*0.7', 'NULL')}


def main():
    city, name = sys.argv[1], sys.argv[2]
    la, pa, lb, pb = map(float, sys.argv[3:7])
    W = float(sys.argv[7]) if len(sys.argv) > 7 else 40
    BIN = float(sys.argv[8]) if len(sys.argv) > 8 else 25
    glob, area, far = GLOB[city]
    kx, ky = 111320 * np.cos(np.radians(pa)), 110940
    bx, by = (lb - la) * kx, (pb - pa) * ky
    L = (bx * bx + by * by) ** 0.5
    ux, uy = bx / L, by / L
    con = duckdb.connect()
    df = con.execute(f"""
      with b as (select height_m h, case when {area} between 1 and 200000 then {area} else 60 end w, {far} far,
                        (lon-{la})*{kx} x, (lat-{pa})*{ky} y from read_csv_auto('{glob}', union_by_name=true)
                 where height_m > 0 and height_m < 700
                   and lon between {min(la, lb) - 0.01} and {max(la, lb) + 0.01}
                   and lat between {min(pa, pb) - 0.01} and {max(pa, pb) + 0.01}),
      p as (select *, x*{ux}+y*{uy} s, abs(-x*{uy}+y*{ux}) d from b)
      select floor(s/{BIN})*{BIN} s0, count(*) n, max(h) hmax, sum(w*h)/sum(w) hw,
             sum(w*far)/nullif(sum(case when far is not null and far < 5000 then w end),0) far
      from p where d <= {W} and s >= 0 and s <= {L} group by 1 order by 1""").df()
    out = CACHE / 'height-cliffs' / 'profiles'
    out.mkdir(parents=True, exist_ok=True)
    df.to_csv(out / f'{name}.csv', index=False)
    print(f'== {name} ({L:.0f} m, half-width {W} m)')
    for r in df.itertuples():
        bar = '#' * int(min(r.hmax, 300) / 5)
        print(f'{r.s0:6.0f} m  n={r.n:3d}  max {r.hmax:6.1f}  mean {r.hw:6.1f}  far {r.far if r.far == r.far else 0:5.0f}  {bar}')


if __name__ == '__main__':
    main()
