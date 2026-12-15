"""Land raster of Japan aligned to the 250 m census mesh.

Data:
  jp-admin-2026-09 municipalities.parquet (census small-area boundaries 2020, JGD2000 lon/lat).
  The six Northern Territories villages have no polygon (not surveyed), so they are not land here.
  estat-boundary-2020 small areas with HCODE 8154 (水面調査区: harbours, bays, some lakes),
  which jp-admin dissolved into the municipalities, are taken out of the land.
Method:
  Rasterise every municipality polygon onto a lon/lat grid whose pixels are exactly the 250 m
  census mesh (1/480 deg in lat, 1/320 deg in lon), lat 46..20 N, lon 122..154 E.
  Pixel value = municipality row index + 1 (0 = not land). Non-land pixels are labelled
  (8-connected); components touching the raster border are "sea", the others are inland water
  left out of the polygons ("lake holes").
Output (REPO/tmp/.cache/largest-empty-circle/):
  land_muni.npy (uint16, 12480 x 10240), sea.npy (bool), muni_table.parquet (index, pref, city, ward)
Usage:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with rasterio --with shapely --with scipy --with pyarrow \
    python -I trial/01_land_raster.py
"""
from pathlib import Path

import duckdb
import numpy as np
import shapely
from rasterio import features
from rasterio.transform import from_origin
from scipy import ndimage

REPO = Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
CACHE = REPO / 'tmp/.cache/largest-empty-circle'
MUNI = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet'
BOUND = '/sata_hdd_24tb/hf_data/__published/estat-boundary-2020/data/parquet/r2ka*.parquet'
LAT0, LON0, DLAT, DLON = 46.0, 122.0, 1 / 480, 1 / 320
NR, NC = 26 * 480, 32 * 320


def main():
    con = duckdb.connect()
    con.execute('install spatial; load spatial')
    rows = con.execute(f"""select pref_code, pref, coalesce(city,''), coalesce(ward,''), ST_AsWKB(geometry)
        from '{MUNI}' where geometry is not null""").fetchall()
    transform = from_origin(LON0, LAT0, DLON, DLAT)
    shapes = ((shapely.from_wkb(bytes(r[4])), i + 1) for i, r in enumerate(rows))
    land = features.rasterize(shapes, out_shape=(NR, NC), transform=transform, fill=0, dtype='uint16')
    wrows = con.execute(f"""select geometry from '{BOUND}' where HCODE = '8154'""").fetchall()
    water8154 = features.rasterize(((shapely.from_wkb(bytes(r[0])), 1) for r in wrows),
                                   out_shape=(NR, NC), transform=transform, fill=0, dtype='uint8')
    print('8154 pixels removed from land', int(((water8154 > 0) & (land > 0)).sum()))
    land[water8154 > 0] = 0
    del water8154
    np.save(CACHE / 'land_muni.npy', land)
    con.execute("create table t(idx int, pref_code varchar, pref varchar, city varchar, ward varchar)")
    con.executemany('insert into t values (?,?,?,?,?)', [(i + 1, r[0], r[1], r[2], r[3]) for i, r in enumerate(rows)])
    con.execute(f"copy t to '{CACHE / 'muni_table.parquet'}'")
    water = land == 0
    lab, n = ndimage.label(water, structure=np.ones((3, 3), bool))
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    sizes = ndimage.sum_labels(np.ones_like(lab, dtype=np.uint8), lab, index=np.arange(n + 1))
    sea_ids = set(border.tolist()) | {i for i in range(1, n + 1) if sizes[i] > 200000}
    sea_ids.discard(0)
    sea = np.isin(lab, np.array(sorted(sea_ids)))
    np.save(CACHE / 'sea.npy', sea)
    lakes = water & ~sea
    cos = np.cos(np.radians(LAT0 - (np.arange(NR) + 0.5) * DLAT))
    pix_km2 = (DLAT * 110.95) * (DLON * 111.32 * cos)
    land_area = (land > 0).sum(axis=1) @ pix_km2
    lake_area = lakes.sum(axis=1) @ pix_km2
    print(f'municipalities with polygons {len(rows)}; land area {land_area:.0f} km2; inland holes {lake_area:.0f} km2; sea components {len(sea_ids)}')


if __name__ == '__main__':
    main()
