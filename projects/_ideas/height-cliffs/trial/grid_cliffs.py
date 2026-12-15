"""Height cliffs: grid cells of building height whose neighbour is much taller, chained into lines.

Data: one CSV per ward of buildings with gml_id, height_m (PLATEAU measuredHeight), roof/footprint area, lon, lat,
and for Tokyo the designated floor-area ratio of the lot (far_pct). Tokyo 23 wards:
REPO/tmp/.cache/tokyo-flat-or-tall/floor/*.csv (from the stack-tokyo-buildings idea). Other cities:
REPO/tmp/.cache/height-cliffs/cities/<ward>.csv (fetch_city_heights.py; footprint = bbox area of the building).

Method:
  - project lon/lat to metres around the city's centre (equirectangular), cut a g-metre grid;
  - per cell: n, built footprint, footprint-weighted mean height (hw), 90th percentile (p90), max, weighted
    designated FAR (Tokyo), majority ward;
  - a cell counts as built-up when n >= 3 and footprint >= 10 % of the cell;
  - for every pair of built-up neighbours (4-neighbourhood) the step is (high, low, ratio, diff) of the chosen stat;
  - a cliff edge is a step with diff >= DIFF m and ratio >= RATIO; the shared cell sides of cliff edges are chained
    into lines by union-find on their end points, and a line's length is (number of sides) x g.

Output: REPO/tmp/.cache/height-cliffs/<city>_g<g>_<stat>_{cells,edges}.parquet and a summary on stdout.

Usage: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
  uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pandas --with pyarrow python -I grid_cliffs.py tokyo 100 hw
"""
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[4]
CACHE = REPO / 'tmp' / '.cache'
OUT = CACHE / 'height-cliffs'
CITIES = {
    'tokyo': (str(CACHE / 'tokyo-flat-or-tall' / 'floor' / '131*.csv'), 'case when roof_area_m2 between 1 and 200000 then roof_area_m2 else 60 end', 'far_pct', 139.75, 35.68),
    'kyoto': (str(OUT / 'cities' / '261*.csv'), 'case when bbox_area_m2 between 1 and 200000 then bbox_area_m2*0.7 else 60 end', 'NULL', 135.76, 35.0),
    'osaka': (str(OUT / 'cities' / '271*.csv'), 'case when bbox_area_m2 between 1 and 200000 then bbox_area_m2*0.7 else 60 end', 'NULL', 135.50, 34.68),
    'fukuoka': (str(OUT / 'cities' / '401*.csv'), 'case when bbox_area_m2 between 1 and 200000 then bbox_area_m2*0.7 else 60 end', 'NULL', 130.40, 33.59),
}
DIFF, RATIO = 30.0, 3.0


def cells(city, g, con):
    glob, wexpr, farexpr, lon0, lat0 = CITIES[city]
    kx = 111320 * np.cos(np.radians(lat0))
    ky = 110940
    sql = f"""
    with b as (
      select height_m h, {wexpr} w, coalesce(try_cast(storeys_above as int), greatest(1, round(height_m/3.5))) st, {farexpr} far, city_code ward,
             floor((lon-{lon0})*{kx}/{g})::int i, floor((lat-{lat0})*{ky}/{g})::int j
      from read_csv_auto('{glob}', union_by_name=true)
      where height_m > 0 and height_m < 700 and lon is not null)
    select i, j, count(*) n, sum(w) fp, sum(w*h)/sum(w) hw, quantile_cont(h, 0.9) p90, max(h) hmax,
           sum(w*far)/nullif(sum(case when far is not null and far < 5000 then w end),0) far,
           mode(ward) ward, sum(w*least(st,80))/({g}*{g})*100 built_far, sum(w)/count(*) mean_fp
    from b group by i, j"""
    df = con.execute(sql).df()
    df['built'] = (df.n >= 3) & (df.fp >= 0.10 * g * g)
    df['lon'] = lon0 + (df.i + 0.5) * g / kx
    df['lat'] = lat0 + (df.j + 0.5) * g / ky
    return df


def edges(df, stat):
    b = df[df.built].set_index(['i', 'j'])
    out = []
    for di, dj in ((1, 0), (0, 1)):
        other = b.copy()
        other.index = pd.MultiIndex.from_arrays([other.index.get_level_values(0) - di, other.index.get_level_values(1) - dj])
        m = b.join(other, rsuffix='_2', how='inner')
        m = m.reset_index()
        m['di'], m['dj'] = di, dj
        out.append(m)
    e = pd.concat(out, ignore_index=True)
    a, c = e[stat], e[stat + '_2']
    e['high'] = np.maximum(a, c)
    e['low'] = np.minimum(a, c)
    e['diff'] = e.high - e.low
    e['ratio'] = e.high / e.low.clip(lower=1)
    e['high_is_first'] = a >= c
    return e


def chain(e):
    """Union-find on the end points of the shared cell sides."""
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    sides = []
    for i, j, di in zip(e.i, e.j, e.di):
        if di == 1:   # neighbour east: shared side is the vertical line x=i+1, y from j to j+1
            p, q = (i + 1, j), (i + 1, j + 1)
        else:         # neighbour north: shared side y=j+1
            p, q = (i, j + 1), (i + 1, j + 1)
        parent[find(p)] = find(q)
        sides.append(p)
    return [find(p) for p in sides]


def main():
    city, g, stat = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    con = duckdb.connect()
    df = cells(city, g, con)
    e = edges(df, stat)
    cl = e[(e['diff'] >= DIFF) & (e.ratio >= RATIO)].copy()
    cl['line'] = chain(cl)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_parquet(OUT / f'{city}_g{g}_{stat}_cells.parquet')
    cl.to_parquet(OUT / f'{city}_g{g}_{stat}_edges.parquet')
    print(f'{city} g={g} stat={stat}: cells {len(df)}, built {int(df.built.sum())}, neighbour pairs {len(e)}, '
          f'cliff edges {len(cl)} ({len(cl)/len(e)*100:.2f} %)')
    lines = cl.groupby('line').agg(sides=('i', 'size'), maxdiff=('diff', 'max'), meanratio=('ratio', 'median'),
                                   lon=('lon', 'mean'), lat=('lat', 'mean')).sort_values('sides', ascending=False)
    lines['len_m'] = lines.sides * g
    print('longest lines:\n', lines.head(15).round(4).to_string())
    top = cl.sort_values('diff', ascending=False).head(15)
    print('steepest steps:\n', top[['lon', 'lat', 'lon_2', 'lat_2', stat, stat + '_2', 'ratio', 'n', 'n_2', 'ward']].round(4).to_string())


if __name__ == '__main__':
    main()
