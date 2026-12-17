"""Draft map: the circles of 'flat Tokyo' around the Imperial Palace over the municipalities of the Kanto plain.

Data: jp-admin-2026-09 municipalities (as land_circle.py) and the radii in scenarios.json (scenarios.py).
Draws the 23 wards filled, every municipality outline, the circles of the coverage scenarios and a few town
names. This is a research figure for the findings, not a frame of the video.

Usage: python -I circle_map.py <scenarios.json> <out.png>
"""
import json
import math
import sys

import duckdb
import matplotlib
import shapely.wkb

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

SRC = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet'
CENTRE = (139.7528, 35.6852)
PREFS = ('東京都', '神奈川県', '埼玉県', '千葉県', '茨城県', '栃木県', '群馬県', '山梨県')
LABELS = {'所沢市': (139.4689, 35.7994), '柏市': (139.9756, 35.8676), 'さいたま市': (139.6455, 35.8617),
          '横浜市': (139.6380, 35.4437), '千葉市': (140.1233, 35.6074), '八王子市': (139.3160, 35.6664),
          '町田市': (139.4466, 35.5465), '川越市': (139.4856, 35.9251)}
COLOURS = ['#1b6ca8', '#d1495b', '#ff7435', '#66a182']


def xy(lon, lat):
    return ((lon - CENTRE[0]) * 111.32 * math.cos(math.radians(CENTRE[1])), (lat - CENTRE[1]) * 110.95)


def main(scen, out):
    sc = json.load(open(scen))['flat']
    con = duckdb.connect()
    con.execute('load spatial')
    rows = con.execute(f"""select city, ST_AsWKB(ST_SimplifyPreserveTopology(geometry, 0.002)) from '{SRC}'
                           where pref in {PREFS} and ward is null""").fetchall()
    plt.rcParams['font.family'] = ['Noto Sans CJK JP', 'IPAexGothic', 'sans-serif']
    fig, ax = plt.subplots(figsize=(10, 10), dpi=120)
    for city, wkb in rows:
        g = shapely.wkb.loads(bytes(wkb))
        polys = getattr(g, 'geoms', [g])
        for p in polys:
            xs, ys = zip(*[xy(*c) for c in p.exterior.coords])
            ward = city.endswith('区')
            ax.fill(xs, ys, color='#9a9a9a' if ward else '#efeae2', lw=0)
            ax.plot(xs, ys, color='#b9b2a7', lw=0.3)
    for (name, v), col in zip([(k, v) for k, v in sc.items() if v.get('radius_km') and 'x_23wards' in v], COLOURS):
        r = v['radius_km']
        t = [i / 180 * math.pi for i in range(361)]
        ax.plot([r * math.cos(a) for a in t], [r * math.sin(a) for a in t], color=col, lw=2,
                label=f'{name}: 半径 {r} km, {v["land_km2"]:,} km2')
    for n, (lon, lat) in LABELS.items():
        x, y = xy(lon, lat)
        ax.plot(x, y, 'k.', ms=4)
        ax.text(x + 0.8, y + 0.8, n, fontsize=9)
    ax.plot(0, 0, 'k*', ms=10)
    ax.set_xlim(-60, 60)
    ax.set_ylim(-60, 60)
    ax.set_aspect('equal')
    ax.set_facecolor('#cfe3ee')
    ax.legend(loc='lower left', fontsize=9)
    ax.set_title('23 区の床を全部平屋にしたら (皇居中心、灰色が今の 23 区)')
    ax.set_xlabel('km (東)')
    ax.set_ylabel('km (北)')
    fig.savefig(out, bbox_inches='tight')


if __name__ == '__main__':
    main(*sys.argv[1:3])
