"""How many Tokyo height-cliff edges sit on a change of the designated floor-area ratio (zoning)?

Data: the edges and cells written by grid_cliffs.py (REPO/tmp/.cache/height-cliffs/tokyo_g<g>_<stat>_*.parquet);
far = footprint-weighted designated FAR of the lots in the cell (PLATEAU attribute of each building).
Zoning layers of mlit-toshi-keikaku-jp fy2025 (高度利用地区 koudori, 都市再生特別地区 toshisaisei, 地区計画 chikukei,
特例容積率適用地区 tokureiyouseki) are tested against the tall cell's centre.

Method: a cliff is 'zoning' when the tall side's designated FAR is >= 1.5 x the low side's. The same share is
computed for all built neighbour pairs and for pairs of the same height difference class as a baseline.
Unexplained cliffs (same FAR on both sides) are listed with the tallest building in the tall cell.

Usage: systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' --with 'numpy<2' --with pandas --with pyarrow \
  python -I explain_cliffs.py 100 hw
"""
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[4]
OUT = REPO / 'tmp' / '.cache' / 'height-cliffs'
TK = '/sata_hdd_24tb/hf_data/__published/mlit-toshi-keikaku-jp/data/parquet/fy2025'
sys.path.insert(0, str(Path(__file__).parent))
from grid_cliffs import edges  # noqa: E402


def main():
    g, stat = int(sys.argv[1]), sys.argv[2]
    cells = pd.read_parquet(OUT / f'tokyo_g{g}_{stat}_cells.parquet')
    cl = pd.read_parquet(OUT / f'tokyo_g{g}_{stat}_edges.parquet')
    allp = edges(cells, stat)

    def far_hi_lo(e):
        fh = np.where(e.high_is_first, e.far, e.far_2)
        fl = np.where(e.high_is_first, e.far_2, e.far)
        return fh, fl
    for name, e in (('cliff edges', cl), ('all neighbour pairs', allp),
                    ('pairs with ratio < 1.5', allp[allp.ratio < 1.5])):
        fh, fl = far_hi_lo(e)
        ok = ~(np.isnan(fh) | np.isnan(fl))
        z = (fh[ok] >= 1.5 * fl[ok])
        rev = (fl[ok] >= 1.5 * fh[ok])
        print(f'{name}: n={ok.sum()}, tall side FAR >= 1.5x low side: {z.mean()*100:.1f} %, '
              f'reverse (low side has the higher FAR): {rev.mean()*100:.1f} %')
    fh, fl = far_hi_lo(cl)
    cl['far_hi'], cl['far_lo'] = fh, fl
    cl['zoning'] = cl.far_hi >= 1.5 * cl.far_lo
    # tall cell centre
    cl['hlon'] = np.where(cl.high_is_first, cl.lon, cl.lon_2)
    cl['hlat'] = np.where(cl.high_is_first, cl.lat, cl.lat_2)
    con = duckdb.connect()
    con.execute('install spatial; load spatial')
    con.register('cl', cl[['hlon', 'hlat']].reset_index())
    for layer in ('koudori', 'toshisaisei', 'chikukei', 'tokureiyouseki'):
        hit = con.execute(f"""select distinct cl.index from cl, '{TK}/{layer}.parquet' t
            where t.source_file like '13_%' and ST_Contains(t.geometry, ST_Point(cl.hlat, cl.hlon))""").fetchall()
        hit2 = con.execute(f"""select distinct cl.index from cl, '{TK}/{layer}.parquet' t
            where t.source_file like '13_%' and ST_Contains(t.geometry, ST_Point(cl.hlon, cl.hlat))""").fetchall()
        ids = {h[0] for h in (hit if len(hit) >= len(hit2) else hit2)}
        cl[layer] = cl.index.isin(ids)
        print(f'{layer}: tall cell inside for {len(ids)} cliff edges')
    cl['special'] = cl[['koudori', 'toshisaisei', 'chikukei', 'tokureiyouseki']].any(axis=1)
    cl['ward_line'] = cl.ward != cl.ward_2
    n = len(cl)
    print(f'cliff edges {n}: zoning {cl.zoning.mean()*100:.1f} %, special district (not zoning) '
          f'{(cl.special & ~cl.zoning).mean()*100:.1f} %, ward line {cl.ward_line.mean()*100:.1f} %, '
          f'none of these {(~cl.zoning & ~cl.special & ~cl.ward_line).mean()*100:.1f} %')
    cl.to_parquet(OUT / f'tokyo_g{g}_{stat}_edges_explained.parquet')
    un = cl[~cl.zoning & ~cl.special].sort_values('diff', ascending=False)
    print(un[['hlon', 'hlat', 'high', 'low', 'ratio', 'far_hi', 'far_lo', 'ward']].head(25).round(4).to_string())


if __name__ == '__main__':
    main()
