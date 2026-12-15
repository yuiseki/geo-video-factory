"""Check the grade calculation on 暗峠 (国道308号, 大阪府東大阪市 / 奈良県生駒市), said to be the steepest national road.

Data
- OSM planet_osm_line: ways with ref containing 308 within WINDOW m of the pass node (name = 暗峠 in planet_osm_point)
- GSI DEM5A z15 / DEM10B z14 through plateau_pp.gsi_dem_grid.dem_grid_sampler (shared cache REPO/tmp/.cache/gsi)

Method
- Same as 03: cut each way into pieces of STEP m, grade = |dz| / length, for STEP = 10, 20, 50 m.
- Prints the length-weighted grade distribution and the steepest pieces with their location, so they can be
  compared with the published 最大勾配 of 暗峠.

Use
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow --with shapely python -I 04_validate_kuragari.py
"""
import math
import sys
from pathlib import Path

import duckdb
import numpy as np
from shapely import wkb as swkb

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'packages/pipeline'))
from plateau_pp.gsi_dem_grid import dem_grid_sampler  # noqa: E402

D = '/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet'
R = 6378137.0
WINDOW = 1500.0

con = duckdb.connect()
con.execute('LOAD spatial')
pt = con.execute(f"select ST_X(way), ST_Y(way), tags from '{D}/planet_osm_point.parquet' where name = '暗峠' and bbox.xmin between 1.50e7 and 1.52e7").fetchall()
print('pass nodes', [(p[0], p[1]) for p in pt])
px, py = pt[0][0], pt[0][1]
lat0 = math.degrees(2 * math.atan(math.exp(py / R)) - math.pi / 2)
w = WINDOW / math.cos(math.radians(lat0))
rows = con.execute(f"""
select osm_id, highway, coalesce(bridge,''), coalesce(tunnel,''), ST_AsWKB(ST_Intersection(way, ST_MakeEnvelope({px - w}, {py - w}, {px + w}, {py + w})))
from '{D}/planet_osm_line.parquet'
where highway is not null and ref like '%308%' and bbox.xmin < {px + w} and bbox.xmax > {px - w} and bbox.ymin < {py + w} and bbox.ymax > {py - w}
""").fetchall()
lon0 = math.degrees(px / R)
d = WINDOW / 111000 * 1.5
f = dem_grid_sampler([lon0 - d, lat0 - d, lon0 + d, lat0 + d], REPO / 'tmp/.cache/gsi')

for step in (10.0, 20.0, 50.0):
    gs, ls, where = [], [], []
    for osm_id, hw, b, t, wk in rows:
        if b not in ('', 'no') or t not in ('', 'no'):
            continue
        g = swkb.loads(bytes(wk))
        for line in (getattr(g, 'geoms', None) or [g]):
            if line.is_empty or line.geom_type != 'LineString':
                continue
            xy = np.asarray(line.coords)[:, :2]
            la = np.degrees(2 * np.arctan(np.exp(xy[:, 1] / R)) - np.pi / 2)
            dd = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))] * np.cos(np.radians(la.mean()))
            if dd[-1] < step / 2:
                continue
            k = max(1, int(round(dd[-1] / step)))
            s = np.linspace(0, dd[-1], k + 1)
            x = np.interp(s, dd, xy[:, 0]); y = np.interp(s, dd, xy[:, 1])
            lon = np.degrees(x / R); lat = np.degrees(2 * np.arctan(np.exp(y / R)) - np.pi / 2)
            z = f(lon, lat)
            gr = np.abs(np.diff(z)) / np.diff(s) * 100
            gs += list(gr); ls += list(np.diff(s)); where += list(zip(lon[:-1], lat[:-1], z[:-1], [osm_id] * len(gr)))
    gs = np.array(gs); ls = np.array(ls)
    o = np.argsort(-gs)
    print(f'STEP {step:.0f} m: total {ls.sum():.0f} m, >=10% {ls[gs >= 10].sum():.0f} m, >=20% {ls[gs >= 20].sum():.0f} m, >=30% {ls[gs >= 30].sum():.0f} m, max {gs.max():.1f}%')
    for i in o[:5]:
        print('   ', round(gs[i], 1), '%', [round(v, 5) for v in where[i][:2]], 'z', round(where[i][2], 1), 'way', where[i][3])
