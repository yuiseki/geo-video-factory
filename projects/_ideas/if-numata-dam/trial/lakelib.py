"""標高タイルの読み込みと、水面の計算。ほかのスクリプトから呼ぶ。

標高: 国土地理院の標高タイル (DEM10B、dem_png、ズーム 14)。tmp/.cache/gsi/ に置き、無いタイルだけ 1 枚ずつ間をあけて取る。
"""
import io
import math
import time
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache/if-numata-dam"
OUT = Path(__file__).resolve().parent / "out"
TILES = ROOT / "tmp/.cache/gsi/dem_png/14"
Z = 14
N0 = 256 * 2 ** Z
W, S, E, N = 138.92, 36.545, 139.16, 36.80
SEED = (36.6360, 139.0330)  # 沼田市街の西の利根川


def px(lat, lon):
    return ((lon + 180) / 360 * N0,
            (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * N0)


def ll(x, y):
    return (math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / N0)))), x / N0 * 360 - 180)


def dem():
    x0, y0 = (int(v // 256) for v in px(N, W))
    x1, y1 = (int(v // 256) for v in px(S, E))
    out = np.full(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.nan)
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            p = TILES / str(x) / f"{y}.png"
            if not p.exists():
                p.parent.mkdir(parents=True, exist_ok=True)
                u = f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/{Z}/{x}/{y}.png"
                p.write_bytes(urllib.request.urlopen(u, timeout=30).read())
                time.sleep(0.3)
            a = np.asarray(Image.open(io.BytesIO(p.read_bytes())).convert("RGB")).astype(np.int64)
            v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
            h = np.where(v < 2 ** 23, v * 0.01, (v - 2 ** 24) * 0.01)
            h[v == 2 ** 23] = np.nan
            out[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = h
    return out, x0 * 256, y0 * 256


def cell_area(h, oy):
    rows = np.arange(h.shape[0]) + oy
    lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (rows + .5) / N0))))
    return ((156543.03392 * np.cos(np.radians(lat)) / 2 ** Z) ** 2)[:, None]


def lake(h, ox, oy, dam, level, seed=SEED):
    """dam は堤の線の両端 (緯度、経度)。線を壁にして、seed につながる低い所を湖にする。"""
    wall = np.zeros(h.shape, bool)
    (ax, ay), (bx, by) = px(*dam[0]), px(*dam[1])
    for t in np.linspace(0, 1, 4000):
        c, r = int(ax + (bx - ax) * t - ox), int(ay + (by - ay) * t - oy)
        wall[r - 1:r + 2, c - 1:c + 2] = True
    lab, _ = ndimage.label((h <= level) & ~wall)
    # 川の画素を起点にする (seed の近くでいちばん低い所)
    sx, sy = (int(v) for v in px(*seed))
    sx, sy = sx - ox, sy - oy
    win = h[sy - 40:sy + 41, sx - 40:sx + 41]
    j, i = np.unravel_index(np.nanargmin(win), win.shape)
    k = lab[sy - 40 + j, sx - 40 + i]
    if k == 0:
        return np.zeros(h.shape, bool), False
    m = lab == k
    return m, bool(m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any())
