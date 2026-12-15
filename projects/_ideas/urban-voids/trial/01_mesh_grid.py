"""Build a 250 m population grid with land and water masks for the big metro areas.

Data:
  - 令和2年国勢調査 250 m メッシュ (estat-census-mesh-250m-2020, T001102 = JGD2000 人口及び世帯).
    A mesh with no residents has no record, so a missing cell means population 0.
  - 市区町村の境界 (jp-admin-2026-09 municipalities.parquet, e-Stat 小地域境界由来, EPSG:4612)
    = land mask (the sea is outside every municipality).
  - OSM 日本の抽出 2026-08-31 (planet_osm_polygon): natural=water / waterway=riverbank /
    landuse=reservoir|basin / water=* polygons = inland water mask.
Method:
  Grid in lon/lat with the 250 m mesh cells (1/320 deg lon x 1/480 deg lat) over
  lon 129.8-141.8, lat 32.5-43.5. Land and water are rasterized at the cell centre.
Output:
  REPO/tmp/.cache/urban-voids/grid.npz  (pop float32, land uint8, water uint8, origin)
Usage:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with rasterio --with shapely --with scipy \
    --with pyarrow python -I trial/01_mesh_grid.py
"""
import math
from pathlib import Path

import duckdb
import numpy as np
import rasterio.features
import shapely
from rasterio.transform import Affine

REPO = Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
CACHE = REPO / 'tmp/.cache/urban-voids'
MESH = '/sata_hdd_24tb/hf_data/__published/estat-census-mesh-250m-2020/data/parquet/T001102.parquet'
MUNI = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet'
OSM = '/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_polygon.parquet'

LON0, LON1, LAT0, LAT1 = 129.8, 141.8, 32.5, 43.5
DX, DY = 1 / 320, 1 / 480
NX = round((LON1 - LON0) / DX)
NY = round((LAT1 - LAT0) / DY)
IX0 = round((LON0 - 100) / DX)
IY0 = round(LAT0 / DY)


def mesh_index(code: str):
    c = int(code[:8])
    h5, h25 = int(code[8]), int(code[9])
    p, u = c // 1000000, c // 10000 % 100
    q, r, s, t = c // 1000 % 10, c // 100 % 10, c // 10 % 10, c % 10
    iy = ((p * 8 + q) * 10 + s) * 4 + (2 if h5 in (3, 4) else 0) + (1 if h25 in (3, 4) else 0)
    ix = ((u * 8 + r) * 10 + t) * 4 + (2 if h5 in (2, 4) else 0) + (1 if h25 in (2, 4) else 0)
    return iy, ix


def main():
    con = duckdb.connect()
    con.execute('INSTALL spatial; LOAD spatial;')
    rows = con.execute(f"select KEY_CODE, T001102001 from '{MESH}'").fetchall()
    pop = np.zeros((NY, NX), np.float32)
    secret = 0
    for code, v in rows:
        iy, ix = mesh_index(code)
        r, c = iy - IY0, ix - IX0
        if 0 <= r < NY and 0 <= c < NX:
            if v in ('*', '', None):
                pop[r, c] = max(pop[r, c], 1.0)  # secret but populated
                secret += 1
            else:
                pop[r, c] += float(v)
    print('mesh rows', len(rows), 'secret', secret, 'total pop in grid', pop.sum())
    # raster rows go north->south
    transform = Affine(DX, 0, LON0, 0, -DY, LAT1)
    geoms = con.execute(f"select ST_AsWKB(geometry) from '{MUNI}'").fetchall()
    shapes = [(shapely.from_wkb(bytes(g[0])), 1) for g in geoms if g[0] is not None]
    land = rasterio.features.rasterize(shapes, out_shape=(NY, NX), transform=transform, dtype='uint8')
    print('land cells', land.sum())
    q = f"""
      select ST_AsWKB(way) from '{OSM}'
      where (bbox.xmin < {LON1*111319.49} and bbox.xmax > {LON0*111319.49})
        and ("natural" = 'water' or waterway = 'riverbank' or landuse in ('reservoir','basin') or water is not null)
        and way_area > 5000
    """
    wgeoms = con.execute(q).fetchall()
    R = 6378137.0

    def inv(xy):
        lon = xy[:, 0] / R * 180 / math.pi
        lat = (2 * np.arctan(np.exp(xy[:, 1] / R)) - math.pi / 2) * 180 / math.pi
        return np.column_stack([lon, lat])

    wshapes = [(shapely.transform(shapely.from_wkb(bytes(g[0])), inv), 1) for g in wgeoms if g[0] is not None]
    water = rasterio.features.rasterize(wshapes, out_shape=(NY, NX), transform=transform, dtype='uint8')
    print('water polys', len(wshapes), 'water cells', water.sum())
    # flip pop to north->south so all arrays share the raster orientation
    pop = pop[::-1].copy()
    np.savez_compressed(CACHE / 'grid.npz', pop=pop, land=land, water=water,
                        lon0=LON0, lat1=LAT1, dx=DX, dy=DY)


if __name__ == '__main__':
    main()
