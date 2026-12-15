"""Compare the DEM grade with the grade mappers wrote into OSM (incline=NN%).

Data
- OSM planet_osm_line: ways with a numeric incline tag (e.g. "12%"), car roads and tracks only
  (footway ramps are short and drawn loosely), length >= 40 m, not bridge / tunnel.
- GSI DEM5A z15 (DEM10B z14 where missing) via plateau_pp.gsi_dem_grid.dem_grid_sampler.

Method
- For each way: grade over the whole way = |z(end) - z(start)| / length, and the steepest 20 m piece.
  An incline tag usually states the typical or signed grade of the way, so both are printed next to it.
- Summary: median absolute difference, and the share of ways within 3 points.

Use
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow --with shapely python -I 06_validate_incline.py
Output: REPO/tmp/.cache/slope-towns/incline_check.csv
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import duckdb
import numpy as np
from shapely import wkb as swkb

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'packages/pipeline'))
from plateau_pp.gsi_dem_grid import dem_grid_sampler  # noqa: E402

L = '/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet'
R = 6378137.0
CAR = ('primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'service', 'living_street', 'track')

con = duckdb.connect()
con.execute('LOAD spatial')
rows = con.execute(f"""
with t as (
  select osm_id, highway, json_extract_string(tags, 'incline') inc, way,
    degrees(2 * atan(exp(ST_Y(ST_Centroid(way)) / {R})) - pi() / 2) lat
  from '{L}' where tags like '%incline%' and highway in {CAR} and bridge is null and tunnel is null
)
select osm_id, highway, inc, ST_AsWKB(way) from t
where regexp_full_match(trim(inc), '-?[0-9.]+ ?%') and ST_Length(way) * cos(radians(lat)) >= 40
""").fetchall()
print('ways', len(rows), flush=True)


def one(r):
    osm_id, hw, inc, w = r
    g = swkb.loads(bytes(w))
    xy = np.asarray(g.coords)[:, :2]
    lon = np.degrees(xy[:, 0] / R); lat = np.degrees(2 * np.arctan(np.exp(xy[:, 1] / R)) - np.pi / 2)
    f = dem_grid_sampler([lon.min(), lat.min(), lon.max(), lat.max()], REPO / 'tmp/.cache/gsi')
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))] * np.cos(np.radians(lat.mean()))
    k = max(1, int(round(d[-1] / 20)))
    s = np.linspace(0, d[-1], k + 1)
    z = f(np.interp(s, d, lon), np.interp(s, d, lat))
    whole = abs(z[-1] - z[0]) / d[-1] * 100
    piece = np.nanmax(np.abs(np.diff(z)) / np.diff(s) * 100)
    return osm_id, hw, abs(float(inc.replace('%', '').strip())), d[-1], whole, piece


with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(one, rows))
res = [r for r in res if not np.isnan(r[4])]
with open(REPO / 'tmp/.cache/slope-towns/incline_check.csv', 'w') as fh:
    fh.write('osm_id,highway,tag_pct,len_m,dem_whole_pct,dem_max20_pct\n')
    for r in res:
        fh.write(f'{r[0]},{r[1]},{r[2]},{r[3]:.0f},{r[4]:.1f},{r[5]:.1f}\n')
tag = np.array([r[2] for r in res]); whole = np.array([r[4] for r in res]); piece = np.array([r[5] for r in res])
print('n', len(res))
print('median |whole - tag|', round(float(np.median(np.abs(whole - tag))), 1), 'within 3 pt', round(float((np.abs(whole - tag) <= 3).mean() * 100)), '%')
print('median |max20 - tag|', round(float(np.median(np.abs(piece - tag))), 1), 'within 3 pt', round(float((np.abs(piece - tag) <= 3).mean() * 100)), '%')
print('corr whole', round(float(np.corrcoef(tag, whole)[0, 1]), 2), 'corr max20', round(float(np.corrcoef(tag, piece)[0, 1]), 2))
print('tag >= 10%: n', int((tag >= 10).sum()), 'dem whole >= 10%:', int(((tag >= 10) & (whole >= 10)).sum()), 'dem max20 >= 10%:', int(((tag >= 10) & (piece >= 10)).sum()))
