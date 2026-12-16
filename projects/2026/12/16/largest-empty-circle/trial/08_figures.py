"""Draft figures: Japan's inhabited 1 km cells and the largest empty circles.

Data: census 2020 1 km mesh T001100 (inhabited = has a row), land raster (01), trial/out/rank.json (03).
Method: a 1 km raster (lat 1/120 deg, lon 1/80 deg) coloured land-uninhabited / inhabited / sea, with the
  national top circles and the 47 prefectural firsts drawn as circles (km converted to degrees locally).
Output: trial/out/fig_japan_circles.png, trial/out/fig_hidaka.png (1920x1080-ish drafts, not final art)
Usage:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with matplotlib python -I trial/08_figures.py
"""
import json
import math
from pathlib import Path

import duckdb
import matplotlib
import numpy as np

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Ellipse  # noqa: E402

REPO = Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
HERE = REPO / 'projects/2026/12/16/largest-empty-circle/trial'
CACHE = REPO / 'tmp/.cache/largest-empty-circle'
P = '/sata_hdd_24tb/hf_data/__published/'
plt.rcParams['font.family'] = ['Noto Sans CJK JP', 'IPAexGothic', 'sans-serif']


def base(lat_min, lat_max, lon_min, lon_max):
    land = np.load(CACHE / 'land_muni.npy', mmap_mode='r')
    i0, i1 = int((46 - lat_max) * 480), int((46 - lat_min) * 480)
    j0, j1 = int((lon_min - 122) * 320), int((lon_max - 122) * 320)
    L = np.asarray(land[i0:i1, j0:j1]) > 0
    codes = np.array([int(r[0]) for r in duckdb.connect().execute(
        f"select KEY_CODE from '{P}estat-census-mesh-2020/data/parquet/T001100.parquet'").fetchall()])
    c = codes
    sw_lat = c // 1000000 / 1.5 + c // 1000 % 10 / 12 + c // 10 % 10 / 120
    sw_lon = c // 10000 % 100 + 100 + c // 100 % 10 / 8 + c % 10 / 80
    H = np.zeros_like(L)
    for di in range(4):
        for dj in range(4):
            ii = np.floor((46 - (sw_lat + (di + 0.5) / 480) - (46 - lat_max)) * 480).astype(int)
            jj = np.floor((sw_lon + (dj + 0.5) / 320 - lon_min) * 320).astype(int)
            ok = (ii >= 0) & (ii < H.shape[0]) & (jj >= 0) & (jj < H.shape[1])
            H[ii[ok], jj[ok]] = True
    img = np.ones(L.shape + (3,))
    img[:] = (0.80, 0.88, 0.95)          # sea
    img[L] = (0.93, 0.91, 0.84)          # uninhabited land
    img[L & H] = (0.45, 0.45, 0.50)      # inhabited
    return img


def draw_circle(ax, d, color, lw=2.0, label=None):
    r = d['r_land_1km']
    w = 2 * r / (111.32 * math.cos(math.radians(d['lat'])))
    h = 2 * r / 110.95
    ax.add_patch(Ellipse((d['lon'], d['lat']), w, h, fill=False, ec=color, lw=lw))
    if label:
        ax.text(d['lon'] + w / 2 + 0.05, d['lat'], label, fontsize=9, color=color, va='center')


def main():
    rank = json.loads((HERE / 'out/rank.json').read_text())
    ext = (30.0, 45.6, 128.5, 146.0)
    img = base(*ext)
    fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100)
    ax.imshow(img, extent=(ext[2], ext[3], ext[0], ext[1]), interpolation='nearest', aspect=1 / math.cos(math.radians(37)))
    for v in rank['prefectures_land'].values():
        draw_circle(ax, v[0], '#1f77b4', 1.2)
    for n, d in enumerate(rank['japan_land_1km'][:5]):
        draw_circle(ax, d, '#d62728', 2.5, f"{n + 1}. {d['city']} 半径{d['r_land_1km']:.1f}km")
    ax.set_xlim(ext[2], ext[3])
    ax.set_ylim(ext[0], ext[1])
    ax.set_title('国勢調査2020 1kmメッシュ: 灰=人が住むマス、薄茶=無人の陸。赤=全国上位5、青=都道府県1位の無人の円')
    fig.savefig(HERE / 'out/fig_japan_circles.png', bbox_inches='tight')
    plt.close(fig)

    d = rank['japan_land_1km'][0]
    ext = (d['lat'] - 0.6, d['lat'] + 0.6, d['lon'] - 1.0, d['lon'] + 1.0)
    img = base(*ext)
    fig, ax = plt.subplots(figsize=(12, 9), dpi=100)
    ax.imshow(img, extent=(ext[2], ext[3], ext[0], ext[1]), interpolation='nearest', aspect=1 / math.cos(math.radians(d['lat'])))
    draw_circle(ax, d, '#d62728', 3, f"半径 {d['r_land_1km']:.1f} km")
    ax.set_title(f"全国1位: {d['pref']}{d['city']} 中心 {d['lat']}, {d['lon']}")
    fig.savefig(HERE / 'out/fig_hidaka.png', bbox_inches='tight')
    plt.close(fig)


if __name__ == '__main__':
    main()
