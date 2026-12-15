"""Which sea does the rain on each point of Japan end up in? Priority-flood drainage from the GSI DEM.

Data:   地理院タイル dem_png zoom 10 (DEM10B 由来、約 125 m 四方の画素)、fetch_dem.py で取得済み
        (REPO/tmp/.cache/gsi/dem_png/10)。国土数値情報の W05/W07 は「非商用」なので使わない。
Method: 4 つの範囲 (北海道、本州・四国・九州の西と東、南西諸島) ごとに DEM をモザイクし、
        海 (外周につながる無データ) のうち陸に接する画素を 1 画素ずつ別の番号の種にして、
        skimage.segmentation.watershed で標高の低い順に陸へ水を逆流させる (priority-flood、窪地は自動で埋まる)。
        陸の各画素は「その雨が最後に出る海岸の画素」の番号を持つ。海岸の画素を seas.py の多角形で
        5 つの海 (1 太平洋, 2 日本海, 3 瀬戸内海, 4 東シナ海, 5 オホーツク海) に分ける。
        出力: REPO/tmp/.cache/watershed-japan/<region>_z10.npz (標高、出口の番号、出口の座標と海、モザイクの原点)
Usage:  systemd-run ... uv run --no-project --with scikit-image --with scipy --with pillow --with matplotlib \
            python -I watershed.py
"""
import io
import sys
import math
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.segmentation import watershed

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(HERE))
from seas import classify  # noqa: E402

TILES = REPO / 'tmp/.cache/gsi/dem_png/10'
OUT = REPO / 'tmp/.cache/watershed-japan'
Z = 10
REGIONS = {
    'hokkaido': (139.2, 41.3, 148.9, 45.7),
    # 本州・四国・九州は 2 つに分けて計算し、経度 135.5 度で継ぐ (淀川の流域 135.3-136.5 度は東側に全部入る)
    'main_w': (128.4, 30.95, 136.6, 36.5),
    'main_e': (134.4, 32.4, 142.2, 41.65),
    'nansei': (122.8, 24.0, 131.4, 31.0),
}


def tile_xy(lon, lat):
    n = 2 ** Z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def decode(data):
    rgb = np.asarray(Image.open(io.BytesIO(data)).convert('RGB'), dtype=np.int64)
    raw = (rgb[..., 0] << 16) | (rgb[..., 1] << 8) | rgb[..., 2]
    raw = (raw + 2 ** 23) % 2 ** 24 - 2 ** 23
    h = raw.astype(np.float32) * 0.01
    h[raw == -(2 ** 23)] = np.nan
    return h


def mosaic(bbox):
    fx0, fy0 = tile_xy(bbox[0], bbox[3])
    fx1, fy1 = tile_xy(bbox[2], bbox[1])
    x0, y0, x1, y1 = int(fx0), int(fy0), int(fx1), int(fy1)
    grid = np.full(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.nan, dtype=np.float32)
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            p = TILES / f'{x}/{y}.png'
            if p.exists() and p.stat().st_size > 0:
                grid[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = decode(p.read_bytes())
    return x0, y0, grid


def pix_lonlat(x0, y0, rows, cols):
    n = 2 ** Z
    fx = x0 + (cols + 0.5) / 256
    fy = y0 + (rows + 0.5) / 256
    lon = fx / n * 360 - 180
    lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * fy / n))))
    return lon, lat


def run(name, bbox):
    x0, y0, dem = mosaic(bbox)
    nan = np.isnan(dem)
    lab, _ = ndi.label(nan)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    border = border[border > 0]
    ocean = np.isin(lab, border)
    # interior holes (no data inside land): give them the lowest height of their rim
    holes = nan & ~ocean
    if holes.any():
        hl, nh = ndi.label(holes)
        rim = ndi.binary_dilation(holes) & ~holes & ~ocean
        rim_lab = ndi.grey_dilation(hl, size=3) * rim
        fill = ndi.minimum(np.where(rim, dem, np.inf), rim_lab, index=np.arange(1, nh + 1))
        fill = np.where(np.isfinite(fill), fill, 0.0)
        dem[holes] = np.asarray(fill, dtype=np.float32)[hl[holes] - 1]
    del lab
    land = ~ocean
    coast = ocean & ndi.binary_dilation(land, structure=np.ones((3, 3), bool))
    rr, cc = np.nonzero(coast)
    markers = np.zeros(dem.shape, dtype=np.int32)
    markers[rr, cc] = np.arange(1, len(rr) + 1, dtype=np.int32)
    lon, lat = pix_lonlat(x0, y0, rr, cc)
    sea = classify(lon, lat)
    image = np.where(ocean, -1.0e4, dem).astype(np.float32)
    mask = land | coast
    del ocean
    outlet = watershed(image, markers=markers, mask=mask, connectivity=2)
    outlet[~land] = 0
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / f'{name}_z10.npz', dem=np.where(land, dem, np.nan).astype(np.float32),
                        outlet=outlet, coast_lon=lon, coast_lat=lat, coast_sea=sea.astype(np.uint8),
                        coast_r=rr.astype(np.int32), coast_c=cc.astype(np.int32), origin=np.array([x0, y0]))
    s = sea[np.maximum(outlet - 1, 0)][land]
    print(name, dem.shape, 'land px', int(land.sum()), 'coast px', len(rr),
          {k: int((s == k).sum()) for k in range(1, 6)}, flush=True)


if __name__ == '__main__':
    for n in (sys.argv[1:] or REGIONS):
        run(n, REGIONS[n])
    print('== done ==')
