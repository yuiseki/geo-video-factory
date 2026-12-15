"""The 'wall' along arterial roads: building height and designated FAR by distance from the nearest major road.

Data: Tokyo 23 wards buildings (REPO/tmp/.cache/tokyo-flat-or-tall/floor/*.csv: height_m, far_pct, lon, lat);
OSM Japan extract 2026-08-31 (planet_osm_roads.parquet, EPSG:3857), highway in (trunk, primary) and, as a
separate class, motorway (expressways on viaducts, whose roadside zoning differs).
Method: road lines are densified to points every 5 m; for each building centre, the distance to the nearest
road point (cKDTree) is binned; per bin: building count, median and footprint-weighted mean height,
share of buildings >= 20 m, median designated FAR. Run for all 23 wards and for the 'outer' wards only
(excluding Chiyoda, Chuo, Minato, Shinjuku, Shibuya, Toshima).

Usage: systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' --with 'numpy<2' --with pandas --with scipy \
  --with shapely python -I road_wall.py
"""
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree
from shapely import from_wkb

REPO = Path(__file__).resolve().parents[4]
F = REPO / 'tmp' / '.cache' / 'tokyo-flat-or-tall' / 'floor'
OSM = '/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_roads.parquet'
R = 6378137.0
CENTRAL = {13101, 13102, 13103, 13104, 13113, 13116}


def merc(lon, lat):
    return np.radians(lon) * R, np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)) * R


def main():
    con = duckdb.connect()
    con.execute('install spatial; load spatial')
    x0, y0 = merc(139.55, 35.52)
    x1, y1 = merc(139.93, 35.82)
    roads = con.execute(f"""select highway, ST_AsWKB(way) from '{OSM}'
        where highway in ('trunk','primary','motorway') and bbox.xmin < {x1} and bbox.xmax > {x0}
          and bbox.ymin < {y1} and bbox.ymax > {y0}""").fetchall()
    scale = np.cos(np.radians(35.68))   # mercator metres -> ground metres
    pts = {'arterial': [], 'motorway': []}
    for hw, wkb in roads:
        g = from_wkb(bytes(wkb))
        for line in getattr(g, 'geoms', [g]):
            L = line.length
            n = max(2, int(L * scale / 5) + 1)
            ds = np.linspace(0, L, n)
            cs = np.array([line.interpolate(d).coords[0] for d in ds])
            pts['motorway' if hw == 'motorway' else 'arterial'].append(cs)
    b = con.execute(f"""select city_code, height_m, far_pct, lon, lat,
        case when roof_area_m2 between 1 and 200000 then roof_area_m2 else 60 end w
        from read_csv_auto('{F}/131*.csv') where height_m > 0 and height_m < 700""").df()
    bx, by = merc(b.lon.values, b.lat.values)
    for kind in ('arterial', 'motorway'):
        P = np.vstack(pts[kind])
        d, _ = cKDTree(P).query(np.c_[bx, by])
        b['d_' + kind] = d * scale
    bins = [0, 10, 20, 30, 40, 50, 60, 80, 100, 150, 200, 400, 10000]
    b['bin'] = pd.cut(b.d_arterial, bins, right=False)
    for name, sub in (('23 wards', b), ('outer wards', b[~b.city_code.isin(CENTRAL)])):
        print(f'== {name}: distance to nearest trunk/primary road (n={len(sub)})')
        g = sub.groupby('bin', observed=True)
        t = pd.DataFrame({'n': g.size(), 'h_median': g.height_m.median(),
                          'h_wmean': g.apply(lambda s: (s.height_m * s.w).sum() / s.w.sum()),
                          'share_ge20m': g.height_m.apply(lambda s: (s >= 20).mean() * 100),
                          'far_median': g.far_pct.median(),
                          'far_mean': g.far_pct.apply(lambda s: s[s < 5000].mean())})
        print(t.round(1).to_string())
    out = REPO / 'tmp' / '.cache' / 'height-cliffs' / 'road_wall_buildings.parquet'
    b.drop(columns='bin').to_parquet(out)


if __name__ == '__main__':
    main()
