"""Figures for the findings: (1) map of Tokyo height-cliff edges, coloured by whether a zoning (designated FAR)
change explains them; (2) cross-sections at Azabudai and Nishi-Shinjuku; (3) the roadside wall.

Data: REPO/tmp/.cache/height-cliffs/tokyo_g100_hw_{cells,edges_explained}.parquet, profiles/*.csv,
road_wall_buildings.parquet. Output: trial/out/*.png
Usage: uv run --no-project --with 'numpy<2' --with pandas --with pyarrow --with matplotlib python -I plot_figures.py
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

REPO = Path(__file__).resolve().parents[4]
C = REPO / 'tmp/.cache/height-cliffs'
OUT = Path(__file__).parent / 'out'
BLUE, ORANGE, GREY = '#2a78d6', '#eb6834', '#c9c8c2'
plt.rcParams['font.family'] = ['Noto Sans CJK JP', 'IPAexGothic', 'DejaVu Sans']


def cliff_map():
    cells = pd.read_parquet(C / 'tokyo_g100_hw_cells.parquet')
    e = pd.read_parquet(C / 'tokyo_g100_hw_edges_explained.parquet')
    fig, ax = plt.subplots(figsize=(10, 9), dpi=150)
    b = cells[cells.built]
    ax.scatter(b.lon, b.lat, c=np.clip(b.hw, 0, 60), cmap='Greys', s=0.6, marker='s', vmin=0, vmax=80)
    for z, col, lab in ((False, ORANGE, '用途地域の容積率は両側でほぼ同じ'), (True, BLUE, '高い側の容積率が 1.5 倍以上')):
        s = e[e.zoning == z]
        ax.scatter((s.lon + s.lon_2) / 2, (s.lat + s.lat_2) / 2, s=6, color=col, label=f'{lab} ({len(s)})')
    ax.set_aspect(1 / np.cos(np.radians(35.68)))
    ax.legend(loc='lower left', frameon=False)
    ax.set_title('東京 23 区の「高さの崖」 (100 m の升目、隣と 30 m 以上かつ 3 倍以上)', loc='left')
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    fig.text(0.01, 0.01, '出典: PLATEAU 建築物モデル (国土交通省)、灰色の濃さは升目の平均の高さ', fontsize=8, color='#52514e')
    fig.savefig(OUT / 'tokyo_cliff_edges.png', bbox_inches='tight')


def profiles():
    fig, axes = plt.subplots(2, 1, figsize=(10, 6), dpi=150)
    for ax, (name, title) in zip(axes, (('azabudai_ns', '麻布台ヒルズ森 JP タワーを南北に切る断面 (幅 60 m)'),
                                        ('shinjuku_w_35694', '西新宿を東から西へ (北緯 35.6935 度、幅 80 m)'))):
        p = pd.read_csv(C / 'profiles' / f'{name}.csv')
        w = p.s0.diff().median() * 0.85
        ax.bar(p.s0, p.hmax, width=w, color=BLUE, align='edge')
        ax.set_ylabel('最も高い建物 (m)')
        ax.set_title(title, loc='left', fontsize=10)
        ax.spines[['top', 'right']].set_visible(False)
    axes[-1].set_xlabel('断面に沿った距離 (m)')
    fig.tight_layout()
    fig.savefig(OUT / 'profiles.png', bbox_inches='tight')


def road_wall():
    b = pd.read_parquet(C / 'road_wall_buildings.parquet')
    b = b[~b.city_code.isin([13101, 13102, 13103, 13104, 13113, 13116])]
    bins = np.arange(0, 205, 10)
    b['bin'] = pd.cut(b.d_arterial, bins, right=False, labels=bins[:-1])
    s = b.groupby('bin', observed=True).height_m.apply(lambda x: (x >= 20).mean() * 100)
    fig, ax = plt.subplots(figsize=(9, 4), dpi=150)
    ax.bar(s.index.astype(float) + 5, s.values, width=8, color=BLUE)
    ax.set_xlabel('幹線道路 (OSM の trunk と primary) の中心線からの距離 (m)')
    ax.set_ylabel('20 m 以上の建物の割合 (%)')
    ax.set_title('都心 6 区を除く 17 区: 沿道の「壁」は道から 30〜40 m で終わる', loc='left')
    ax.spines[['top', 'right']].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / 'road_wall.png', bbox_inches='tight')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    cliff_map(); profiles(); road_wall()
