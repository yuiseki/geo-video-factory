"""Map of where Mt Fuji's summit can be seen (draft for findings and thumbnail ideas).

Data: viewshed npz (viewshed.py), jp-admin-2026-09 prefectures.parquet. Method: a 0.008 deg raster, each pixel takes
the nearest ray sample; colours: upper third visible (2500 m flank point), summit only, land not visible, sea.
Usage (from REPO):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    python3 -I projects/_ideas/fuji-visible-population/trial/map_png.py viewshed_z11_k0.13.npz
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pyarrow.parquet as pq
import shapely

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import CACHE, OUTDIR, PREFS, S_LAT, S_LON, inverse, lookup  # noqa: E402

plt.rcParams['font.family'] = 'Noto Sans CJK JP'


def main():
    name = sys.argv[1]
    eye = sys.argv[2] if len(sys.argv) > 2 else '1.5'
    z = np.load(CACHE / name)
    az_step, step = float(z['meta'][2]), float(z['meta'][3])
    res = 0.008
    lon, lat = np.meshgrid(np.arange(134.6, 142.9, res), np.arange(38.6, 32.3, -res))
    a, d = inverse(lon, lat)
    top = lookup(z[f'vis_top_{eye}'], az_step, step, a, d)
    fl = lookup(z[f'vis_flank_{eye}'], az_step, step, a, d) & top
    ia = np.rint(a / az_step).astype(int) % z['H'].shape[0]
    idd = np.clip(np.rint(d / step).astype(int) - 1, 0, z['H'].shape[1] - 1)
    land = (z['H'][ia, idd] > 0) & (d < z['d'][-1])
    img = np.ones(lon.shape + (3,))
    img[:] = (0.93, 0.95, 0.97)  # sea / outside
    img[land] = (0.80, 0.80, 0.78)
    img[land & top] = (0.98, 0.70, 0.35)
    img[land & fl] = (0.85, 0.25, 0.15)
    fig, ax = plt.subplots(figsize=(12, 9.2), dpi=110)
    ax.imshow(img, extent=(lon.min(), lon.max() + res, lat.min(), lat.max() + res), aspect=1 / np.cos(np.radians(35.5)))
    t = pq.read_table(PREFS).to_pandas()
    for _, row in t.iterrows():
        g = shapely.from_wkb(row['geometry']) if isinstance(row['geometry'], (bytes, bytearray)) else row['geometry']
        for p in (g.geoms if hasattr(g, 'geoms') else [g]):
            x, y = p.exterior.xy
            ax.plot(x, y, lw=0.4, color='#444')
    ax.plot([S_LON], [S_LAT], marker='^', color='k', ms=9)
    ax.set_xlim(134.6, 142.9); ax.set_ylim(32.3, 38.6)
    ax.set_title(f'富士山の山頂が見える範囲 (地形と地球の丸み、屈折係数 {float(z["meta"][1]):g}、目の高さ {eye} m、建物・木・天気は考えない)')
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=(0.85, 0.25, 0.15), label='上 3 分の 1 (2500 m より上) まで見える'),
                       Patch(color=(0.98, 0.70, 0.35), label='山頂だけ見える'),
                       Patch(color=(0.80, 0.80, 0.78), label='見えない陸')], loc='lower right')
    out = OUTDIR / f'map_{Path(name).stem}_eye{eye}.png'
    fig.savefig(out, bbox_inches='tight')
    print('== done ==', out)


if __name__ == '__main__':
    main()
