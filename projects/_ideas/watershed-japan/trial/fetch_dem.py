"""Fetch GSI dem_png tiles (DEM10B based, 地理院タイル) for all of Japan at one zoom, only where land exists.

Data: https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{x}/{y}.png (地理院タイル利用規約, 出典の記載で商用可)
Method: start at zoom 6 over lon 122-154 / lat 20-46, descend only into tiles that exist (404 = all sea),
        down to the target zoom. Tiles are cached in REPO/tmp/.cache/gsi/dem_png/<z>/<x>/<y>.png (empty file = 404),
        the same cache the pipeline uses.
Usage:  python3 -I fetch_dem.py 10
"""
import sys, time, math, urllib.request, urllib.error
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
CACHE = REPO / 'tmp/.cache/gsi/dem_png'
URL = 'https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{x}/{y}.png'


def fetch(z, x, y):
    p = CACHE / f'{z}/{x}/{y}.png'
    if p.exists():
        return p.stat().st_size > 0
    for a in range(4):
        try:
            req = urllib.request.Request(URL.format(z=z, x=x, y=y), headers={'User-Agent': 'geo-video-factory/1.0'})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                data = b''
                break
            time.sleep(2 * (a + 1))
        except Exception:
            time.sleep(2 * (a + 1))
    else:
        raise RuntimeError(f'failed {z}/{x}/{y}')
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    time.sleep(0.05)
    return len(data) > 0


def tile(lon, lat, z):
    n = 2 ** z
    x = int((lon + 180) / 360 * n)
    y = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)
    return x, y


def main():
    target = int(sys.argv[1])
    x0, y0 = tile(122, 46, 6)
    x1, y1 = tile(154, 20, 6)
    level = [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
    z = 6
    while True:
        alive = [(x, y) for x, y in level if fetch(z, x, y)]
        print(f'z{z}: {len(alive)}/{len(level)} tiles with land', flush=True)
        if z == target:
            break
        level = [(2 * x + dx, 2 * y + dy) for x, y in alive for dx in (0, 1) for dy in (0, 1)]
        z += 1
    print('== done ==', flush=True)


if __name__ == '__main__':
    main()
