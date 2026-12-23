"""確認用の図 3 枚。01_towns.py、02_check.py land のあと、同じ RUN で動かす。

  trial/out/map.png       全国の街 (1,000 人以上のかたまり) を高さで塗った地図
  trial/out/bands.png     標高ごとの、人の数と、平らな土地 1 km2 あたりの人の数
  trial/out/sections.png  高い街の断面。どれも横 20 km、同じ縮尺 (縦は 4 倍)
点はかたまりの中心で、家の並びは描かない。文字の大きさと色は制作のときに作り直す。
"""
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely
from matplotlib import font_manager

sys.path.insert(0, str(Path(__file__).resolve().parent))
from importlib import import_module

REPO = Path(__file__).resolve().parents[4]
C = REPO / 'tmp/.cache/highest-towns'
O = Path(__file__).resolve().parent / 'out'
font = [f.name for f in font_manager.fontManager.ttflist if 'CJK JP' in f.name and 'Sans' in f.name and 'Mono' not in f.name]
plt.rcParams.update({'font.family': font[0], 'axes.unicode_minus': False, 'axes.spines.top': False, 'axes.spines.right': False, 'font.size': 14})
CREDIT = '国勢調査 2020 (総務省、e-Stat)、国土数値情報 G04-d (国土交通省) を加工して作成'
F = import_module('03_facilities')


def fig_map():
    t = pd.read_csv(C / 'towns.csv')
    t = t[(t.density == '300/km2') & (t['pop'] >= 1000)]
    p = pd.read_parquet(os.environ['HF_DATA'] + '/jp-admin-2026-09/data/prefectures.parquet')
    g = shapely.simplify(shapely.from_wkb([bytes(x) for x in p.geometry if x is not None]), .01)
    fig, axs = plt.subplots(1, 2, figsize=(16, 9), gridspec_kw={'width_ratios': [1, 1.05]})
    cols = [(0, 300, '#c9d3da', 6, '300 m より下'), (300, 500, '#8fb8a8', 16, '300〜500 m'), (500, 800, '#e0a13a', 34, '500〜800 m'), (800, 9999, '#c0392b', 60, '800 m より上')]
    for ax, box in zip(axs, ((128.5, 146, 30.5, 45.7), (137.3, 139.3, 35.2, 37.0))):
        for poly in g:
            for q in shapely.get_parts(poly):
                x, y = q.exterior.xy
                ax.fill(x, y, fc='#f3f1ea', ec='#a8a69c', lw=.5)
        for lo, hi, c, s, lab in cols:
            q = t[(t.elev >= lo) & (t.elev < hi)]
            ax.scatter(q.lon, q.lat, s=s if ax is axs[0] else np.clip(q['pop'] / 90, 25, 1500), c=c, ec='white', lw=.4, alpha=.9, label=f'{lab}  {len(q)} か所', zorder=3)
        ax.set_xlim(box[0], box[1])
        ax.set_ylim(box[2], box[3])
        ax.set_aspect(1 / np.cos(np.radians((box[2] + box[3]) / 2)))
        ax.axis('off')
    axs[0].legend(loc='upper left', frameon=False, title='街 (1,000 人以上) の高さ', markerscale=1)
    for n, la, lo, dx, dy in (('草津 1,177 m', 36.621, 138.598, .06, .05), ('軽井沢 952 m', 36.345, 138.579, .07, .06), ('川上 1,147 m', 35.973, 138.542, .06, .02),
                              ('富士見 964 m', 35.914, 138.237, -.06, -.17), ('忍野 944 m', 35.454, 138.844, .07, -.02), ('諏訪・岡谷・茅野 781 m', 36.035, 138.112, -.75, .05),
                              ('富士吉田 780 m', 35.507, 138.79, -.62, .02), ('松本・安曇野 612 m', 36.22, 137.94, -.62, .12)):
        axs[1].text(lo + dx, la + dy, n, fontsize=14, weight='bold', zorder=5, bbox=dict(fc='white', ec='none', alpha=.75, pad=1))
    axs[1].set_title('中部の拡大 (丸の大きさは人の数)', fontsize=15)
    fig.suptitle('高い所にある街は、長野、山梨、群馬に集まる', fontsize=22, weight='bold')
    fig.text(.5, .02, CREDIT + '。街は 1 km2 に 300 人以上が続く範囲、高さは住民の中央値', ha='center', fontsize=10, color='#555')
    fig.savefig(O / 'map.png', dpi=100)


def fig_bands():
    g = pd.read_parquet(C / 'slope.parquet')
    p = pd.read_parquet(C / 'mesh.parquet', columns=['k', 'p'])
    g = g.merge(p, on='k', how='left').fillna({'p': 0})
    g['km2'] = .2313 * .3479 * np.cos(np.radians(g.k.str[:2].astype(int) / 1.5 + .33))
    g['b'] = (g.e // 100 * 100).clip(0, 1600).astype(int)
    f = g[g.s < 5]
    n = g.groupby('b').p.sum() / 1e4
    d = f.groupby('b').p.sum() / f.groupby('b').km2.sum()
    fig, (a, b) = plt.subplots(1, 2, figsize=(16, 9), sharey=True)
    a.barh(n.index + 50, n, 88, color='#4a7a96')
    a.set_xscale('log')
    a.set_xlim(.01, 60000)
    for y, v in n.items():
        a.text(v * 1.2, y + 50, f'{v:,.0f} 万人' if v >= 10 else f'{v * 1e4:,.0f} 人', va='center', fontsize=12)
    a.set_title('住む人の数 (横の目盛りは 1 つ右で 10 倍)', fontsize=15)
    a.set_xticks([])
    a.spines['bottom'].set_visible(False)
    a.set_ylabel('標高 (m)')
    col = ['#c0392b' if 600 <= y < 800 else '#b9b4a4' for y in d.index]
    b.barh(d.index + 50, d, 88, color=col)
    for y, v in d.items():
        b.text(v + 15, y + 50, f'{v:,.0f}', va='center', fontsize=12)
    b.set_title('平らな土地 1 km2 あたりの人の数', fontsize=15)
    b.set_xticks([])
    b.spines['bottom'].set_visible(False)
    b.annotate('600〜800 m で、いちど増える\n(松本、諏訪、佐久、伊那の盆地)', (600, 750), (760, 1000), fontsize=15, color='#c0392b', arrowprops=dict(arrowstyle='-', color='#c0392b'))
    a.set_yticks(range(0, 1700, 200))
    fig.suptitle('人は高い所ほど減る。ところが平らな土地だけで見ると、600〜800 m に山がある', fontsize=20, weight='bold')
    fig.text(.5, .02, CREDIT + '。平らな土地は平均の傾き 5 度未満のマス。いちばん上は 1,600 m 以上の合計', ha='center', fontsize=10, color='#555')
    fig.savefig(O / 'bands.png', dpi=100)


def fig_sections():
    # 名前、中心、向き (度、北から時計回り。右がこの向き)、街のおよその左右の端 km、いまの街か
    # 鉱山の街の高さは公表の値、いまの街は 01_towns.py の住民の中央値
    T = [('小串鉱山 (いまは街が無い)  約 1,600 m', 36.612, 138.465, 135, (0, .8), 0), ('草津 (温泉)  1,170 m', 36.622, 138.597, 110, (-1, 1), 1), ('旧別子 (いまは街が無い)  1,000〜1,300 m', 33.869, 133.313, 180, (-.3, .9), 0),
         ('松尾鉱山 (いまは街が無い)  約 1,000 m', 39.938, 140.936, 100, (-.6, .6), 0), ('富士見 (八ヶ岳の裾野)  960 m', 35.914, 138.238, 230, (-1.2, 1), 1), ('軽井沢 (浅間山の裾野)  950 m', 36.348, 138.590, 150, (-1.5, 1.5), 1),
         ('御代田 (浅間山の裾野)  840 m', 36.318, 138.510, 190, (-1.7, 1.7), 1), ('高野山 (寺)  840 m', 34.213, 135.584, 180, (-.6, .6), 1), ('富士吉田 (富士山の裾野)  810 m', 35.485, 138.795, 20, (-3, 1.6), 1), ('諏訪湖のまわり (真ん中は湖)  780 m', 36.045, 138.105, 50, (-3, 1.5), 1)]
    fig, axs = plt.subplots(5, 2, figsize=(16, 11), sharex=True, sharey=True)
    for ax, (n, la, lo, az, w, now) in zip(axs.T.ravel(), T):
        s = np.arange(-10, 10.01, .1)
        y = la + s * np.cos(np.radians(az)) / 111.0
        x = lo + s * np.sin(np.radians(az)) / (111.3 * np.cos(np.radians(la)))
        e = np.array([F.elev(a, b, 20) for a, b in zip(y, x)])
        m = (s >= w[0]) & (s <= w[1])
        ax.fill_between(s, 0, e, color='#d8d2c2')
        ax.plot(s, e, color='#6b6557', lw=1.2)
        c = '#c0392b' if now else '#4a7a96'
        ax.plot(s[m], e[m] + 25, color=c, lw=6, solid_capstyle='butt')
        ax.text(-9.8, 2480, n, fontsize=14, weight='bold', color=c, va='top')
        ax.set_ylim(0, 2550)
        ax.set_yticks([0, 1000, 2000])
        ax.set_aspect(4 / 1000)
        ax.grid(axis='y', color='#ddd', lw=.6)
        ax.set_axisbelow(True)
    for ax in axs[-1]:
        ax.set_xlabel('街の中心からの距離 (km)')
    fig.suptitle('高い街の断面 (どれも同じ縮尺、縦は横の 4 倍)', fontsize=22, weight='bold')
    fig.text(.5, .015, '地理院タイル (標高タイル) を加工して作成。太い線は街のおよその幅。赤はいまの街、青は昔の鉱山の街', ha='center', fontsize=11, color='#555')
    fig.tight_layout(rect=(0, .03, 1, .97))
    fig.savefig(O / 'sections.png', dpi=80)


if __name__ == '__main__':
    fig_map()
    fig_bands()
    fig_sections()
