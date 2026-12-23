"""確認用の図を trial/out/ に出す (手順は 01_scan.py の冒頭)。

- pref_gap.png: 都道府県ごとの山の高さと、自家用車が入れる舗装の道の高さ
- high_roads_map.png: z10 の標高で 1500 m 以上を通る車道の位置 (自家用車、バスだけ、そのほか)
"""
import csv
import os
from pathlib import Path

import duckdb
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import shapely
from matplotlib import font_manager

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[3] / 'tmp/.cache/highest-drivable-road'
PNG = HERE / 'out'
R = 6378137.0
CREDIT = '道: © OpenStreetMap contributors (ODbL、2026-08-31)  標高と県の最高地点: 国土地理院  加工: この企画の計算'
names = {f.name for f in font_manager.fontManager.ttflist}
plt.rcParams['font.family'] = next(n for n in ('Noto Sans CJK JP', 'Noto Sans JP', 'IPAexGothic', 'IPAGothic', 'TakaoGothic') if n in names)
plt.rcParams['font.size'] = 13


def gap():
    rows = sorted(csv.DictReader(open(HERE.parent / 'research/prefectures.csv')), key=lambda r: float(r['山の高さ_m']))
    y = np.arange(len(rows))
    a = np.array([float(r['山の高さ_m']) for r in rows])
    b = np.array([float(r['自家用車が入れる舗装の道の高さ_m']) for r in rows])
    fig, ax = plt.subplots(figsize=(13, 16))
    ax.hlines(y, b, a, color='#c9c9c4', lw=5)
    ax.plot(a, y, '^', color='#6b6b66', ms=9, label='県でいちばん高い山')
    ax.plot(b, y, 'o', color='#d1495b', ms=9, label='自家用車が入れる舗装の道のいちばん高い所')
    for i in y:
        ax.text(a[i] + 45, i, f'差 {a[i] - b[i]:.0f}', va='center', fontsize=11, color='#444')
    ax.set_yticks(y, [r['都道府県'] for r in rows])
    ax.set_ylim(-0.7, len(rows) - 0.3)
    ax.set_xlim(0, 4150)
    ax.set_xlabel('標高 (m)')
    ax.grid(axis='x', color='#e8e8e4')
    ax.set_axisbelow(True)
    for s in ('top', 'right', 'left'):
        ax.spines[s].set_visible(False)
    ax.legend(loc='lower right', frameon=False)
    ax.set_title('山の高さと道の高さの差 (都道府県ごと)', loc='left', fontsize=20)
    fig.text(0.01, 0.005, CREDIT, fontsize=10, color='#555')
    fig.tight_layout(rect=(0, 0.015, 1, 1))
    fig.savefig(PNG / 'pref_gap.png', dpi=110)


def roads():
    con = duckdb.connect()
    con.execute("set memory_limit='1500MB'; set threads=2")
    prefs = [shapely.simplify(shapely.from_wkb(bytes(r[0])), 0.004) for r in
             con.execute(f"select geometry from '{os.environ['PREF_PARQUET']}'").fetchall()]
    pts = con.execute(f"""select x, y, case when akind='public' and connected or name='富士スバルライン' then 'car' when akind='bus' then 'bus' else 'other' end,
        zmax from '{OUT}/ways_z10.parquet' where zmax>=1500 and pref>0 and coalesce(tunnel,'no') in ('no','')""").fetchall()
    lon = np.degrees(np.array([p[0] for p in pts]) / R)
    lat = np.degrees(2 * np.arctan(np.exp(np.array([p[1] for p in pts]) / R)) - np.pi / 2)
    k = np.array([p[2] for p in pts])
    fig, axes = plt.subplots(1, 2, figsize=(18, 10.6))
    for ax, box, t in ((axes[0], (128.5, 146, 30, 45.8), '全国: 1,500 m 以上を通る車道'), (axes[1], (136.4, 140.2, 34.9, 37.3), '中部と関東')):
        for g in prefs:
            for p in getattr(g, 'geoms', [g]):
                if p.area > 0.0005:
                    ax.fill(*p.exterior.xy, fc='#f1f0ea', ec='#a9a8a0', lw=0.6)
        for key, c, n in (('other', '#8d8d86', '許可車だけ、または通行止め'), ('car', '#d1495b', '自家用車が入れる (未舗装も含む)'), ('bus', '#1b7fa8', 'バスやタクシーだけ')):
            m = k == key
            ax.plot(lon[m], lat[m], '.', color=c, ms=5, label=n)
        ax.set_xlim(box[0], box[1])
        ax.set_ylim(box[2], box[3])
        ax.set_aspect(1 / np.cos(np.radians((box[2] + box[3]) / 2)))
        ax.set_title(t, loc='left')
        ax.set_facecolor('#dfe9ee')
        ax.set_xticks([])
        ax.set_yticks([])
    axes[0].legend(loc='upper left', markerscale=3)
    fig.text(0.01, 0.01, CREDIT, fontsize=11, color='#555')
    fig.tight_layout(rect=(0, 0.03, 1, 0.97))
    fig.savefig(PNG / 'high_roads_map.png', dpi=100)


if __name__ == '__main__':
    PNG.mkdir(exist_ok=True)
    gap()
    roads()
