"""Inside vs outside the Yamanote loop: is the loop a height cliff?

Data: grid cells from grid_cliffs.py (tokyo_g100_hw_cells.parquet); ekidata.jp stations (line_cd 11302 = JR Yamanote
line, in station_cd order, which runs round the loop) for the loop polygon.
Method: signed distance of each built cell centre to the loop (negative inside), binned every 250 m;
per bin: median hw, mean hw, share of cells with hw >= 20 m, median designated FAR.

Usage: systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' --with 'numpy<2' --with pandas --with shapely --with pyarrow python -I yamanote.py
"""
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from shapely.geometry import Point, Polygon

REPO = Path(__file__).resolve().parents[4]
EKI = '/sata_hdd_24tb/hf_data/__published/ekidata-jp/data/parquet/2026-10-05'


def main():
    con = duckdb.connect()
    st = con.execute(f"select station_name, lon, lat from '{EKI}/station.2026-07-31.parquet' where line_cd = 11302 order by station_cd").df()
    kx, ky = 111320 * np.cos(np.radians(35.68)), 110940
    poly = Polygon([((r.lon - 139.75) * kx, (r.lat - 35.68) * ky) for r in st.itertuples()])
    print(len(st), 'stations, loop area km2', round(poly.area / 1e6, 1), ' perimeter km', round(poly.length / 1e3, 1))
    c = pd.read_parquet(REPO / 'tmp/.cache/height-cliffs/tokyo_g100_hw_cells.parquet')
    c = c[c.built]
    xs, ys = (c.lon - 139.75) * kx, (c.lat - 35.68) * ky
    ring = poly.exterior
    d = np.array([ring.distance(Point(x, y)) * (-1 if poly.contains(Point(x, y)) else 1) for x, y in zip(xs, ys)])
    c = c.assign(d=d)
    c['bin'] = pd.cut(c.d, np.arange(-3000, 3001, 250))
    g = c.groupby('bin', observed=True)
    print(pd.DataFrame({'cells': g.size(), 'hw_median': g.hw.median(), 'hw_mean': g.hw.mean(),
                        'share_hw_ge20': g.hw.apply(lambda s: (s >= 20).mean() * 100),
                        'far_median': g.far.median()}).round(1).to_string())


if __name__ == '__main__':
    main()
