"""Largest empty land circle centred in a chosen set of municipalities.

Data: land_muni.npy, muni_table.parquet, radius_1km.npz, radius_250m.npz (01, 02).
Method: same "land circle" as 03 (no inhabited cell, no sea), restricted to centres in the listed
  municipalities (matched on city or city+ward).
Usage:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I trial/07_region_query.py 福島県 双葉町 大熊町 浪江町
"""
import sys
from pathlib import Path

import duckdb
import numpy as np

REPO = Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
CACHE = REPO / 'tmp/.cache/largest-empty-circle'
LAT0, LON0, DLAT, DLON = 46.0, 122.0, 1 / 480, 1 / 320
NC = 32 * 320


def main(pref, cities):
    land = np.load(CACHE / 'land_muni.npy', mmap_mode='r')
    a, b = np.load(CACHE / 'radius_1km.npz'), np.load(CACHE / 'radius_250m.npz')
    idx = a['idx']
    muni = np.asarray(land.ravel()[idx])
    rows = duckdb.connect().execute(f"select idx, city, ward from '{CACHE / 'muni_table.parquet'}' where pref = ?", [pref]).fetchall()
    ids = {r[0]: r[1] + r[2] for r in rows if r[1] in cities or (r[1] + r[2]) in cities}
    rl = np.minimum(a['r_empty'], a['r_sea'])
    rl2 = np.minimum(b['r_empty'], b['r_sea'])
    for k_id, name in ids.items():
        sel = np.flatnonzero(muni == k_id)
        if len(sel) == 0:
            continue
        k = sel[np.argmax(rl[sel])]
        i, j = divmod(int(idx[k]), NC)
        unin = (a['r_empty'][sel] > 0).mean()
        print(name, 'best centre', round(LAT0 - (i + 0.5) * DLAT, 4), round(LON0 + (j + 0.5) * DLON, 4),
              'r_land_1km', round(float(rl[k]), 2), 'r_land_250m', round(float(rl2[sel].max()), 2),
              'uninhabited share of land (1km)', round(float(unin), 3))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
