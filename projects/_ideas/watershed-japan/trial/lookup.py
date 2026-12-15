"""Look up, for any (lon, lat) in Japan, which sea its rain ends in, from the rasters watershed.py wrote.

Region choice: 北海道 if lat > 41.6 or (lat > 41.35 and lon < 140.7); 南西諸島 if lat < 30.9;
otherwise main_w west of 135.5°E and main_e east of it. Points outside every raster (小笠原など) are 太平洋.
A point that falls on a sea pixel (海岸ぎわのメッシュ中心) takes the nearest land pixel within 8 pixels.
"""
import math
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
CACHE = REPO / 'tmp/.cache/watershed-japan'
Z = 10
SIDE = {1: 'B', 3: 'B', 5: 'B', 2: 'A', 4: 'A'}  # A = 日本海側 (日本海+東シナ海), B = 太平洋側 (太平洋+瀬戸内海+オホーツク海)


class Region:
    def __init__(self, name):
        d = np.load(CACHE / f'{name}_z10.npz')
        self.name = name
        self.dem = d['dem']
        self.outlet = d['outlet']
        self.coast_lon = d['coast_lon']
        self.coast_lat = d['coast_lat']
        self.coast_sea = d['coast_sea']
        self.x0, self.y0 = (int(v) for v in d['origin'])
        h, w = self.outlet.shape
        self.shape = (h, w)
        # sea code per pixel (0 = no land)
        lut = np.concatenate([[0], self.coast_sea]).astype(np.uint8)
        self.sea = lut[self.outlet]

    def rc(self, lon, lat):
        n = 2 ** Z
        fx = (np.asarray(lon) + 180) / 360 * n
        fy = (1 - np.arcsinh(np.tan(np.radians(np.asarray(lat)))) / np.pi) / 2 * n
        c = np.floor((fx - self.x0) * 256).astype(np.int64)
        r = np.floor((fy - self.y0) * 256).astype(np.int64)
        return r, c

    def lonlat(self, r, c):
        n = 2 ** Z
        fx = self.x0 + (np.asarray(c) + 0.5) / 256
        fy = self.y0 + (np.asarray(r) + 0.5) / 256
        return fx / n * 360 - 180, np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * fy / n))))

    def pixel_km2(self, r):
        lat = self.lonlat(r, np.zeros_like(r))[1]
        size = 40075.016686 / (2 ** Z * 256) * np.cos(np.radians(lat))
        return size * size


def load_all():
    return {n: Region(n) for n in ('hokkaido', 'main_w', 'main_e', 'nansei')}


def region_of(lon, lat):
    lon = np.asarray(lon, float)
    lat = np.asarray(lat, float)
    out = np.where(lon < 135.5, 'main_w', 'main_e').astype(object)
    out[(lat > 41.6) | ((lat > 41.35) & (lon < 140.7))] = 'hokkaido'
    out[lat < 30.9] = 'nansei'
    return out


def lookup(regions, lon, lat):
    """Return (sea code, outlet id, region name, row, col) arrays. sea 0 = outside every raster."""
    lon = np.asarray(lon, float)
    lat = np.asarray(lat, float)
    names = region_of(lon, lat)
    sea = np.zeros(len(lon), np.uint8)
    outlet = np.zeros(len(lon), np.int64)
    rows = np.full(len(lon), -1, np.int64)
    cols = np.full(len(lon), -1, np.int64)
    for name, reg in regions.items():
        idx = np.nonzero(names == name)[0]
        if not len(idx):
            continue
        r, c = reg.rc(lon[idx], lat[idx])
        h, w = reg.shape
        ok = (r >= 0) & (r < h) & (c >= 0) & (c < w)
        idx, r, c = idx[ok], r[ok], c[ok]
        o = reg.outlet[r, c].astype(np.int64)
        miss = np.nonzero(o == 0)[0]
        for k in miss:  # nearest land pixel within 8 px
            r0, c0 = r[k], c[k]
            win = reg.outlet[max(r0 - 8, 0):r0 + 9, max(c0 - 8, 0):c0 + 9]
            rr, cc = np.nonzero(win)
            if len(rr):
                j = np.argmin((rr + max(r0 - 8, 0) - r0) ** 2 + (cc + max(c0 - 8, 0) - c0) ** 2)
                r[k], c[k] = rr[j] + max(r0 - 8, 0), cc[j] + max(c0 - 8, 0)
                o[k] = reg.outlet[r[k], c[k]]
        outlet[idx] = o
        sea[idx] = np.where(o > 0, reg.coast_sea[np.maximum(o - 1, 0)], 0)
        rows[idx], cols[idx] = r, c
    return sea, outlet, names, rows, cols
