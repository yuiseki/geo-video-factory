"""6 つの街の都市高速を同じ縮尺で並べ、川の上、埋めた跡、川の横に色を付ける。再現の手順は 01_osm.py の冒頭。
出力: trial/out/six-cities.png、trial/out/tokyo-core.png、trial/out/osaka-core.png、trial/out/yokohama-core.png
"""
from pathlib import Path

import importlib.util

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', HERE / '02_measure.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
plt.rcParams['font.family'] = 'Noto Sans CJK JP'
P = pd.read_parquet(m.CACHE / 'points2.parquet')
W = pd.read_parquet(m.CACHE / 'water.parquet')
BB = pd.read_csv(m.CACHE / 'bbox.csv').set_index('city')
COAST = shapely.from_geojson((m.CACHE / 'coast.geojsonseq').read_text().splitlines())
COL = {'ほか': '#8b8f96', '川の横': '#f2b134', '埋めた跡': '#c2185b', '川の上': '#0057d9'}
LAB = {'ほか': '陸の上、地下、海の上', '川の横': '川のすぐ横', '埋めた跡': '埋めた川や堀の跡 (文書で確かめた所)', '川の上': 'いまの川や堀の上'}


def base(ax, city, box):
    f, b = m.proj(city), BB.loc[city]
    t = m.pyproj.Transformer.from_crs(4326, m.EPSG[city], always_xy=True)
    cb = f(shapely.box(b.x0, b.y0, b.x1, b.y1)).envelope
    ll = shapely.transform(cb.buffer(3000), lambda c: np.stack(t.transform(c[:, 0], c[:, 1], direction='INVERSE'), 1))
    cc = shapely.transform(COAST[shapely.intersects(COAST, ll)], lambda c: np.stack(t.transform(c[:, 0], c[:, 1]), 1))
    sea = m.sea_of(shapely.multilinestrings(list(cc)), cb)
    g = shapely.make_valid(f(m.geoms(W[W.city == city].way)))
    g = [x for x in g if x.area > 3000 and x.intersects(box)] + [sea.intersection(box)]
    for x in g:
        for p in shapely.get_parts(x):
            if p.geom_type == 'Polygon' and not p.is_empty:
                path = matplotlib.path.Path.make_compound_path(*[matplotlib.path.Path(np.asarray(r.coords)) for r in [p.exterior, *p.interiors]])
                ax.add_patch(matplotlib.patches.PathPatch(path, fc='#cfe3f3', ec='none', zorder=1))


def road(ax, q, k=1.0):
    for c, w, z in (('ほか', 1.6, 3), ('川の横', 2.6, 4), ('埋めた跡', 3.6, 5), ('川の上', 3.6, 6)):
        for _, d in q.groupby('line', sort=False):
            for a, b in m.runs((d.cls == c).values):
                s = d.iloc[max(a - 1, 0):b + 1]
                ax.plot(s.x, s.y, color=COL[c], lw=w * k, solid_capstyle='butt', zorder=z)


def frame(ax, cx, cy, hw, hh):
    ax.set_xlim(cx - hw, cx + hw)
    ax.set_ylim(cy - hh, cy + hh)
    ax.set_aspect('equal')
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_facecolor('#f7f6f2')


T = P.groupby('city').w.sum() / 1000
O = P[P.cls == '川の上'].groupby('city').w.sum() / 1000
F = P[P.cls == '埋めた跡'].groupby('city').w.sum() / 1000
# 1 cm あたりの距離を全部の枠で同じにする。枠の大きさは、街の広がりに合わせる (単位 km)
SIZE = {'東京圏': (66, 74), '大阪・神戸': (72, 58), '名古屋': (26, 38), '福岡': (24, 24), '北九州': (30, 24), '広島': (24, 24)}
POS = {'東京圏': (1, 2), '大阪・神戸': (69, 21), '名古屋': (143, 2), '福岡': (143, 50), '北九州': (111, -12), '広島': (84, -12)}
WW, HH = 171, 106
fig = plt.figure(figsize=(19.2, 19.2 * HH / WW), dpi=150)
for c, (w, h) in SIZE.items():
    x, y = POS[c]
    ax = fig.add_axes([x / WW, (y + 15) / HH, w / WW, h / HH])
    q = P[P.city == c]
    cx, cy = (q.x.min() + q.x.max()) / 2, (q.y.min() + q.y.max()) / 2
    base(ax, c, shapely.box(cx - w * 500, cy - h * 500, cx + w * 500, cy + h * 500))
    road(ax, q)
    frame(ax, cx, cy, w * 500, h * 500)
    nm = {'東京圏': '首都高速', '大阪・神戸': '阪神高速', '名古屋': '名古屋高速', '福岡': '福岡都市高速', '北九州': '北九州都市高速', '広島': '広島高速'}[c]
    fl = f'{F[c]:.1f} km' if c in F else '未確認'
    sep = '\n' if w < 40 else '、'
    ax.set_title(f'{nm} {T[c]:.0f} km\n川の上 {O.get(c, 0):.1f} km ({O.get(c, 0) / T[c] * 100:.1f}%){sep}埋めた跡 {fl}', loc='left', fontsize=12.5, linespacing=1.3)
    if c == '東京圏':
        ax.plot([cx + 18000, cx + 28000], [cy - 35000] * 2, 'k', lw=3, zorder=9)
        ax.text(cx + 23000, cy - 34300, '10 km (6 つとも同じ縮尺)', ha='center', fontsize=11, zorder=9)
h = [plt.Line2D([], [], color=COL[k], lw=5, label=LAB[k]) for k in ('川の上', '埋めた跡', '川の横', 'ほか')]
fig.legend(handles=h, loc='upper left', bbox_to_anchor=(0, .995), fontsize=15, ncol=4, frameon=False)
fig.text(1 / WW, .012, '地図: © OpenStreetMap contributors (ODbL)。埋めた跡: 国土地理院「明治期の低湿地」を加工。長さは上りと下りの平均', fontsize=10)
fig.savefig(HERE / 'out/six-cities.png')
for fn, c, (cx, cy), hw, ttl in (('tokyo-core', '東京圏', (139.768, 35.677), 5600, '東京の都心'), ('osaka-core', '大阪・神戸', (135.497, 34.665), 6200, '大阪の都心'),
                                 ('yokohama-core', '東京圏', (139.634, 35.446), 2600, '横浜の都心')):
    x, y = m.pyproj.Transformer.from_crs(4326, m.EPSG[c], always_xy=True).transform(cx, cy)
    fig, ax = plt.subplots(figsize=(12, 12 * .75), dpi=130)
    base(ax, c, shapely.box(x - hw, y - hw, x + hw, y + hw))
    road(ax, P[P.city == c], 1.8)
    frame(ax, x, y, hw, hw * .75)
    ax.set_title(ttl, fontsize=16)
    ax.legend(handles=h, loc='lower left', fontsize=11)
    fig.tight_layout()
    fig.savefig(HERE / f'out/{fn}.png')
