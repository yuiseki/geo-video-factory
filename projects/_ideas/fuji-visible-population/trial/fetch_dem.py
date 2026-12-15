"""Fetch GSI dem_png tiles around Mt Fuji into the shared cache, slowly.

Data: 国土地理院 標高タイル dem_png (https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{x}/{y}.png).
Method: every tile of the box that covers a circle of RADIUS_KM around the summit (剣ヶ峰) at the given zoom,
stored under REPO/tmp/.cache/gsi/dem_png/<z>/<x>/<y>.png (an empty file records a 404 = sea).
A sleep between network requests keeps the load on the GSI server small.

Usage (from REPO):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    python3 -I projects/_ideas/fuji-visible-population/trial/fetch_dem.py 10 370
"""
import math
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'packages' / 'pipeline'))
from plateau_pp.gsi_footprints import _cached, default_fetch  # noqa: E402

SUMMIT = (138.72742, 35.36064)
CACHE = REPO / 'tmp' / '.cache' / 'gsi'


def tile_xy(lon, lat, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def main():
    z = int(sys.argv[1])
    radius_km = float(sys.argv[2]) if len(sys.argv) > 2 else 370
    dlat = radius_km / 111.0
    dlon = radius_km / (111.32 * math.cos(math.radians(SUMMIT[1] + dlat)))
    x0, y0 = tile_xy(SUMMIT[0] - dlon, SUMMIT[1] + dlat, z)
    x1, y1 = tile_xy(SUMMIT[0] + dlon, SUMMIT[1] - dlat, z)
    tiles = [(x, y) for x in range(int(x0), int(x1) + 1) for y in range(int(y0), int(y1) + 1)]
    fetched = 0

    def slow_fetch(url):
        nonlocal fetched
        fetched += 1
        time.sleep(0.15)
        return default_fetch(url)

    for i, (x, y) in enumerate(tiles):
        _cached(CACHE, f'dem_png/{z}/{x}/{y}.png', f'https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{x}/{y}.png', slow_fetch)
        if i % 200 == 0:
            print(f'{i}/{len(tiles)} fetched={fetched}', flush=True)
    print(f'== done == z={z} tiles={len(tiles)} fetched={fetched}', flush=True)


if __name__ == '__main__':
    main()
