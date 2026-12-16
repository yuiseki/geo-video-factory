"""Radius of the largest empty (no resident) circle centred at every land pixel.

Data:
  - land raster from 01_land_raster.py (250 m census mesh pixels, municipality index)
  - 2020 census 1 km mesh T001100 (JGD2000) or 250 m mesh T001102 (JGD2000).
    A mesh with a row is inhabited (the source has no row for meshes with no population;
    no row has a population of 0, none has '*' in the total, so secret meshes are inhabited).
Method:
  Inhabited cells -> centres on the unit sphere -> cKDTree. For each land pixel centre take the
  k nearest cell centres and compute the distance to each cell's rectangle (local equirectangular,
  km); the minimum is r_empty, the radius of the largest circle centred there that touches no
  inhabited cell. r_sea is the distance to the nearest sea pixel centre minus half a pixel
  (the circle must then stay on land; inland water left out of the polygons counts as land).
Output (REPO/tmp/.cache/largest-empty-circle/): radius_<res>.npz with
  idx (flat pixel index of land pixels), r_empty (km, float32), r_sea (km, float32)
Usage:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with scipy python -I trial/02_empty_radius.py 1km
  (argument 1km or 250m)
"""
import sys
from pathlib import Path

import duckdb
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

REPO = Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
CACHE = REPO / 'tmp/.cache/largest-empty-circle'
P = '/sata_hdd_24tb/hf_data/__published/'
LAT0, LON0, DLAT, DLON = 46.0, 122.0, 1 / 480, 1 / 320
NR, NC = 26 * 480, 32 * 320
RE = 6371.0
KY, KX = 110.95, 111.32  # km per degree (lat, lon at equator)


def mesh_centres(res):
    """Centres (lat, lon) and half sizes (deg) of inhabited cells."""
    con = duckdb.connect()
    if res == '1km':
        codes = np.array([int(r[0]) for r in con.execute(
            f"select KEY_CODE from '{P}estat-census-mesh-2020/data/parquet/T001100.parquet'").fetchall()])
        c = codes
        hl, hn = 1 / 240, 1 / 160
        extra_lat = extra_lon = 0
    else:
        codes = np.array([int(r[0]) for r in con.execute(
            f"select KEY_CODE from '{P}estat-census-mesh-250m-2020/data/parquet/T001102.parquet'").fetchall()])
        c = codes // 100
        d5, d25 = codes // 10 % 10, codes % 10
        hl, hn = 1 / 960, 1 / 640
        extra_lat = ((d5 - 1) // 2) / 240 + ((d25 - 1) // 2) / 480 - 1 / 240 + 1 / 960
        extra_lon = ((d5 - 1) % 2) / 160 + ((d25 - 1) % 2) / 320 - 1 / 160 + 1 / 640
    p, u, q, r, s, t = c // 1000000, c // 10000 % 100, c // 1000 % 10, c // 100 % 10, c // 10 % 10, c % 10
    lat = p / 1.5 + q / 12 + s / 120 + 1 / 240 + extra_lat
    lon = u + 100 + r / 8 + t / 80 + 1 / 160 + extra_lon
    return lat, lon, hl, hn


def xyz(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], axis=1)


def main(res):
    land = np.load(CACHE / 'land_muni.npy')
    sea = np.load(CACHE / 'sea.npy')
    idx = np.flatnonzero(land.ravel())
    del land
    ii, jj = np.divmod(idx, NC)
    plat = LAT0 - (ii + 0.5) * DLAT
    plon = LON0 + (jj + 0.5) * DLON
    lat, lon, hl, hn = mesh_centres(res)
    tree = cKDTree(xyz(lat, lon))
    # sea pixels next to land (enough for the nearest-sea distance)
    coast = sea & ndimage.binary_dilation(~sea, structure=np.ones((3, 3), bool))
    ci, cj = np.nonzero(coast)
    del sea, coast
    stree = cKDTree(xyz(LAT0 - (ci + 0.5) * DLAT, LON0 + (cj + 0.5) * DLON))
    r_empty = np.empty(len(idx), np.float32)
    r_sea = np.empty(len(idx), np.float32)
    k = 12
    for a in range(0, len(idx), 500000):
        b = min(a + 500000, len(idx))
        q = xyz(plat[a:b], plon[a:b])
        _, nn = tree.query(q, k=k, workers=2)
        cosl = np.cos(np.radians(plat[a:b]))[:, None]
        dy = np.maximum(np.abs(lat[nn] - plat[a:b, None]) - hl, 0) * KY
        dx = np.maximum(np.abs(lon[nn] - plon[a:b, None]) - hn, 0) * KX * cosl
        r_empty[a:b] = np.sqrt(dx * dx + dy * dy).min(axis=1)
        ds, _ = stree.query(q, k=1, workers=2)
        r_sea[a:b] = np.maximum(2 * RE * np.arcsin(ds / 2) - 0.12, 0)
        print(a, flush=True) if a % 2000000 == 0 else None
    np.savez(CACHE / f'radius_{res}.npz', idx=idx, r_empty=r_empty, r_sea=r_sea)
    print(res, 'land pixels', len(idx), 'max r_empty', r_empty.max(), 'max min(r_empty,r_sea)', np.minimum(r_empty, r_sea).max())


if __name__ == '__main__':
    main(sys.argv[1])
