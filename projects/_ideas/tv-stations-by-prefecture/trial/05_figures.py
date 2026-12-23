"""確認用の図を trial/out/ に出す。
使い方: python3 trial/05_figures.py <prefectures.parquet> <mesh_reach.parquet>
"""
import csv, sys
from pathlib import Path
from collections import Counter
import duckdb, numpy as np, pandas as pd, shapely, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
plt.rcParams['font.family'] = 'Noto Sans CJK JP'
H = Path(__file__).parent; O = H / 'out'
con = duckdb.connect(); con.execute('load spatial')
G = {}
for p, w in con.execute(f"select pref, st_aswkb(st_simplify(geometry, 0.004)) from '{sys.argv[1]}'").fetchall():
    g = shapely.from_wkb(bytes(w)); G[p if p == '北海道' else p[:-1]] = [np.asarray(q.exterior.coords) for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > .0003]
P = pd.read_csv(O / 'prefs.csv').set_index('pref')
COL = {0: '#ffffff', 1: '#d7263d', 2: '#f46036', 3: '#f6c85f', 4: '#a8d5ba', 5: '#4f9da6', 6: '#1b4965'}
SH = np.array([5.2, 13.6])      # 沖縄をずらす量


def pref_map(ax, col, title, lab):
    for p, rings in G.items():
        rr = [r + (SH if p == '沖縄' else 0) for r in rings if p != '沖縄' or r[:, 0].min() > 127]
        ax.add_collection(PolyCollection(rr, facecolor=COL[int(P.loc[p, col])], edgecolor='#444', lw=.5))
        big = max(rr, key=lambda r: shapely.Polygon(r).area); c = shapely.Polygon(big).representative_point()
        ax.text(c.x, c.y, str(P.loc[p, col]), ha='center', va='center', fontsize=8, color='w' if P.loc[p, col] in (1, 6) else 'k')
    ax.plot([131.6, 135.2, 135.2], [41.3, 41.3, 38.6], color='#888', lw=1)
    ax.set_xlim(128.4, 146); ax.set_ylim(30.8, 45.7); ax.set_aspect(1.23); ax.axis('off'); ax.set_title(title, fontsize=15)
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, fc=COL[k], ec='#444') for k in lab], labels=[f'{k} 局' for k in lab], loc='lower right', fontsize=11)


fig, ax = plt.subplots(1, 2, figsize=(19, 10))
pref_map(ax[0], 'taisho', 'その県を放送の対象にする民放テレビ局の数', range(1, 7)); pref_map(ax[1], 'honsha', '県内に本社のある民放テレビ局の数', range(0, 7))
fig.text(.5, .02, '数え方: 総務省 令和2年版 情報通信白書と 47 都道府県が一致。本社は民放連の会員名簿 (2026-07-01)。沖縄は位置をずらした', ha='center', fontsize=11)
fig.savefig(O / 'map_counts.png', dpi=100, bbox_inches='tight'); plt.close(fig)

S = list(csv.DictReader(open(H / 'stations.csv'))); y = Counter(int(s['kaikyoku'][:4]) for s in S); ys = range(1953, 2027)
fig, ax = plt.subplots(figsize=(16, 8)); cum = np.cumsum([y.get(k, 0) for k in ys])
ax.bar(ys, [y.get(k, 0) for k in ys], color='#f46036', label='その年に開いた局'); ax.set_ylabel('その年に開いた局'); ax.set_ylim(0, 32)
b = ax.twinx(); b.plot(ys, cum, color='#1b4965', lw=3, label='それまでの合計'); b.set_ylim(0, 140); b.set_ylabel('それまでの合計')
for k, t, yy in ((1957, '1957 年 10 月\nまとめて免許へ', 29), (1967, '1967 年\nUHF の割り当て', 26), (1986, '1986 年 1 月\n「最低四チャンネル」', 13), (1997, '1997 年\n徳島の割り当てを\n2 局から 1 局に', 17), (2026, '2026 年\n4 系統の\n目標が消える', 15)):
    ax.axvline(k, color='#999', ls=':'); ax.text(k - .3, yy, t, ha='right' if k != 1997 else 'left', fontsize=11, bbox=dict(fc='w', ec='none', alpha=.8))
ax.set_title('民放の地上波テレビ局の数 (今ある 127 局、開局の年は二次資料)', fontsize=16); ax.set_xlim(1948, 2028)
fig.savefig(O / 'years.png', dpi=100, bbox_inches='tight'); plt.close(fig)

d = pd.read_parquet(sys.argv[2]); d = d[(d.p != '沖縄')]
ok = d.who >= 0; other = ok & (d.who_area != d.area); w = d['pop']
print('割り当てができた人', int(w[ok].sum()), 'うち、よその区域の送信点', int(w[other].sum()), round(100 * w[other].sum() / w[ok].sum(), 2), '%')
r = {p: round(100 * w[other & (d.p == p)].sum() / w[ok & (d.p == p)].sum(), 1) for p in d.p.unique()}; print(sorted(r.items(), key=lambda t: -t[1])[:14])
cm = plt.get_cmap('tab20'); ids = {n: i for i, n in enumerate(dict.fromkeys(d.who_area[ok]))}
# 色はとなりどうしが似ないように順をずらす
fig, ax = plt.subplots(figsize=(14, 14)); q = d[ok]
ax.scatter(q.lon, q.lat, s=.35, c=[cm((ids[a] * 7) % 20) for a in q.who_area], lw=0)
for p, rings in G.items():
    if p != '沖縄': ax.add_collection(PolyCollection(rings, facecolor='none', edgecolor='k', lw=.7))
import importlib.util
sp = importlib.util.spec_from_file_location('r', H / '03_reach.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
for n, v in m.S.items():
    ax.plot(v[0], v[1], '^', color='k', ms=6); ax.annotate(n.split(' ', 1)[1], (v[0], v[1]), fontsize=9, xytext=(4, 4), textcoords='offset points', bbox=dict(fc='w', ec='none', alpha=.7, pad=.8))
ax.set_xlim(129, 142.2); ax.set_ylim(31, 41.5); ax.set_aspect(1.23); ax.axis('off')
ax.set_title('仮の計算: 県境でなく、いちばん強く届く山で区域を分けた場合\n(出力はどこも同じと仮定。中継局、実際の出力、混信は入れていない。沖縄は計算していない)', fontsize=15)
fig.savefig(O / 'map_by_mountain.png', dpi=100, bbox_inches='tight'); plt.close(fig)
