"""The GSI seamless photo (全国最新写真, z18) resampled onto a square in the local frame of a PLATEAU++ scene, for
pp_ortho_blender.py to lay under the 3D buildings in place of the grey road plane.

usage: ortho_ground.py <lon> <lat> <half size m> <out png> [px per m]

The frame is buildings.blender_geo.local_meters (east = dlon * 111320 cos(lat0), north = dlat * 110950), as pp_scene
uses. The png's top edge is north = +half, its left edge east = -half. Tiles are cached in out/open_sky/_gsi_photo/.
Credit: 地理院タイル (全国最新写真 シームレス) を加工.
"""
import math
import sys
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
Z = 18
CACHE = HERE / "out" / "open_sky" / "_gsi_photo"


def tile_xy(lon, lat):
    n = 2 ** Z
    return (lon + 180) / 360 * n, (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n


def to_lonlat(east, north, lon0, lat0):
    """Inverse of blender_geo.local_meters."""
    return lon0 + east / (111_320 * math.cos(math.radians(lat0))), lat0 + north / 110_950


def tile(tx, ty):
    f = CACHE / f"{Z}_{tx}_{ty}.jpg"
    if not f.exists():
        req = urllib.request.Request(f"https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{Z}/{tx}/{ty}.jpg",
                                     headers={"User-Agent": "geo-video-factory"})
        f.write_bytes(urllib.request.urlopen(req, timeout=30).read())
    return Image.open(f).convert("RGB")


def main(lon0, lat0, half, out, ppm=2.0):
    CACHE.mkdir(parents=True, exist_ok=True)
    w = int(2 * half * ppm)
    c = (np.arange(w) + 0.5) / ppm - half
    east, north = np.meshgrid(c, -c)                       # row 0 is the north edge
    lon, lat = to_lonlat(east, north, lon0, lat0)
    x, y = tile_xy(lon, lat)
    tx0, ty0 = int(x.min()), int(y.min())
    tx1, ty1 = int(x.max()), int(y.max())
    mosaic = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            mosaic.paste(tile(tx, ty), ((tx - tx0) * 256, (ty - ty0) * 256))
    m = np.asarray(mosaic)
    px = np.clip(((x - tx0) * 256).astype(int), 0, m.shape[1] - 1)
    py = np.clip(((y - ty0) * 256).astype(int), 0, m.shape[0] - 1)
    Image.fromarray(m[py, px]).save(out)
    print(out, w, (tx1 - tx0 + 1) * (ty1 - ty0 + 1), "tiles")


if __name__ == "__main__":
    main(float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], *(float(a) for a in sys.argv[5:]))
