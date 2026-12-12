"""Draw a sightline.py result as a telephoto view: sky, terrain, Fuji, buildings (nearest wins), labelled occluders.

    python analysis/plot_sightline.py work/sightline [out.png] [--az=243.5,250 --el=-0.6,3.4] [--label=<where the eye is>]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402

for f in ('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',):
    if Path(f).exists():
        font_manager.fontManager.addfont(f)
        plt.rcParams['font.family'] = font_manager.FontProperties(fname=f).get_name()


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    o = dict((a[2:].split('=', 1) + [''])[:2] for a in sys.argv[1:] if a.startswith('--'))
    src = Path(args[0])
    out = Path(args[1]) if len(args) > 1 else src / 'view.png'
    s = json.loads((src / 'summary.json').read_text())
    t = np.load(src / 'terrain.npz')
    ids, depth = np.load(src / 'ids.npy'), np.load(src / 'depth.npy')
    azs, els = t['azs'], t['els']
    k = f"k{s['k']:g}"
    sky, fuji, near = t[f'{k}_skyline'], t[f'{k}_fuji'], t[f'{k}_near']
    EL = els[:, None]
    img = np.zeros((len(els), len(azs), 3))
    img[:] = (0.62, 0.77, 0.92)                                     # sky
    img[EL <= sky[None, :]] = (0.45, 0.55, 0.45)                      # terrain
    fmask = (EL <= fuji[None, :]) & (EL > near[None, :])
    img[fmask] = (0.93, 0.95, 0.98)                                   # the part of Fuji terrain leaves visible
    # buildings: darker when nearer, Fuji-covering ones tinted red
    b = ids >= 0
    shade = np.clip(np.log10(np.where(b, depth, 1)) / 3.5, 0.15, 0.85)
    img[b] = np.stack([shade[b] * 0.85, shade[b] * 0.8, shade[b] * 0.78], axis=-1)
    img[b & fmask] = (0.85, 0.3, 0.25)
    flat_top = float(t['flat_fuji'].max())

    az_lim = [float(v) for v in o.get('az', f"{s['fuji_azimuth_deg'] - 3.2},{s['fuji_azimuth_deg'] + 3.2}").split(',')]
    el_lim = [float(v) for v in o.get('el', '-0.6,3.4').split(',')]
    fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=100)
    ax.imshow(img, origin='lower', extent=[azs[0], azs[-1], els[0], els[-1]], aspect='equal', interpolation='nearest')
    ax.set_xlim(az_lim[1], az_lim[0])                                 # looking west-southwest: south is on the left
    ax.set_ylim(*el_lim)
    ax.axhline(flat_top, color='#c33', lw=0.8, ls='--')
    ax.text(az_lim[1] - 0.05, flat_top + 0.04, f'地球を平らとしたときの山頂 {flat_top:.2f}°', color='#c33', fontsize=10)
    top = sorted(s['occluders_nearest_first'], key=lambda r: -r['fuji_cells'])[:5]
    for r in top:
        a = (r['az_deg'][0] + r['az_deg'][1]) / 2
        ax.annotate(f"{r['distance_m']:.0f} m 先 高さ {r['height_m']:.0f} m\n{r['id'][:13]}", xy=(a, min(r['top_el_deg'], el_lim[1] - 0.1)),
                    xytext=(a, el_lim[1] - 0.35), fontsize=9, ha='center', arrowprops={'arrowstyle': '-', 'color': '#333', 'lw': 0.6})
    removed = '、'.join(x[:13] for x in s['removed']) or 'なし'
    ax.set_title(f"{o.get('label', '富士見坂の上')} (目の高さ {s['eye_height_m']} m) から富士山の方角  屈折 k={s['k']}  除いた建物: {removed}\n"
                 f"富士山の見える部分: 地形だけ {s['fuji_cells_terrain_only']} マス → 建物あり {s['fuji_cells_left_with_buildings']} マス"
                 f" (1 マス {s['grid']['step_deg']}°)", fontsize=11)
    ax.set_xlabel('方位 (度、北から時計回り)')
    ax.set_ylabel('仰角 (度)')
    fig.tight_layout()
    fig.savefig(out)
    print(out)


if __name__ == '__main__':
    main()
