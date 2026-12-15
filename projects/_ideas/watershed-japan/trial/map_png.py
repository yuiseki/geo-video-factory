"""Overview PNG: Japan painted by the sea its rain ends in (5 colours) and by side (2 colours), divide in black.

Data:   watershed.py の出力 (北海道、本州・四国・九州の西と東、南西諸島)。
Method: 3 つの本土の範囲を経度・緯度の等間隔格子 (0.01 度) に lookup で引き直して 1 枚にする (南西諸島は省く)。
Output: trial/out/map_seas5.png、trial/out/map_sides2.png (確認用、動画の素材ではない)
Usage:  systemd-run ... uv run --no-project --with numpy --with pillow --with matplotlib --with scipy python -I map_png.py
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lookup import load_all, region_of  # noqa: E402

COL5 = {0: (250, 250, 248), 1: (40, 110, 200), 2: (220, 70, 60), 3: (60, 170, 90), 4: (240, 170, 40), 5: (140, 80, 190)}
COL2 = {0: (250, 250, 248), 1: (220, 70, 60), 2: (40, 110, 200)}
SIDE_LUT = np.array([0, 2, 1, 2, 1, 2], np.uint8)


def main():
    regions = load_all()
    step = 0.01
    lons = np.arange(128.5, 146.0, step)
    lats = np.arange(45.6, 30.9, -step)
    LON, LAT = np.meshgrid(lons, lats)
    sea = np.zeros(LON.size, np.uint8)
    names = region_of(LON.ravel(), LAT.ravel())
    for name, reg in regions.items():
        m = np.nonzero(names == name)[0]
        rr, cc = reg.rc(LON.ravel()[m], LAT.ravel()[m])
        h, w = reg.shape
        ok = (rr >= 0) & (rr < h) & (cc >= 0) & (cc < w)
        sea[m[ok]] = reg.sea[rr[ok], cc[ok]]
    sea = sea.reshape(LON.shape)
    side = SIDE_LUT[sea]
    for arr, cols, name in ((sea, COL5, 'map_seas5.png'), (side, COL2, 'map_sides2.png')):
        img = np.zeros(arr.shape + (3,), np.uint8)
        for k, col in cols.items():
            img[arr == k] = col
        if name == 'map_sides2.png':
            edge = (ndi.grey_dilation(side, size=3) != ndi.grey_erosion(side, size=3)) & (ndi.grey_erosion(side, size=3) > 0)
            img[ndi.binary_dilation(edge, iterations=2)] = (20, 20, 20)
        Image.fromarray(img).save(HERE / 'out' / name)
    print('== done ==')


if __name__ == '__main__':
    main()
