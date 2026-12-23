"""確認用の PNG を 5 枚、trial/out/ に描く。03 と 04 のあとに、リポジトリの一番上で実行する。
使い方: python3 -I projects/_ideas/giant-statues/trial/05_figures.py <jp-admin の prefectures.parquet>
影の形は、このスクリプトが丸と台形だけで描く。写真や他人の絵は写していない。
出典: 像の一覧 statues.csv の各資料、国土地理院の標高タイル、2020 年国勢調査、OpenStreetMap contributors (ODbL)、県の形は jp-admin-2026-09"""
import csv, json, sys
from pathlib import Path
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, geopandas as gpd, pandas as pd, numpy as np
from matplotlib import font_manager as fm
from matplotlib.patches import Polygon, Circle, Ellipse, Rectangle
fm.fontManager.addfont('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'); plt.rcParams['font.family'] = 'Noto Sans CJK JP'; plt.rcParams['font.weight'] = 'bold'
H = Path(__file__).parent; O = H / 'out'; C = Path('tmp/.cache/giant-statues'); R = list(csv.DictReader(open(H / 'statues.csv')))
for r in R: r['y'] = int(r['year']); r['h'] = float(r['total_m']); r['la'] = float(r['lat']); r['lo'] = float(r['lon'])
E = [(0, 1974, '1974年まで', '#7a8794'), (1975, 1988, '昭和の終わり 1975〜88年', '#d9480f'), (1989, 1999, '平成の初め 1989〜99年', '#1f5fa8'), (2000, 9999, '2000年から', '#2b2b2b')]
col = lambda y: next(e[3] for e in E if e[0] <= y <= e[1])
b = gpd.read_parquet(sys.argv[1]); b = b.set_crs(4326, allow_override=True).to_crs(6677); b['geometry'] = b.simplify(150)
short = {'世界平和大観音像': '淡路島の大観音', '七ツ釜聖観音': '七ツ釜の聖観音', '救世慈母大観音': '久留米の大観音'}
def base(ax): b.plot(ax=ax, color='#eeece6', edgecolor='white', linewidth=.6); ax.set_axis_off()
# 1 全国
fig, ax = plt.subplots(figsize=(16, 12), dpi=100); base(ax)
p = gpd.GeoSeries(gpd.points_from_xy([r['lo'] for r in R], [r['la'] for r in R]), crs=4326).to_crs(6677)
for r, q in sorted(zip(R, p), key=lambda t: -t[0]['h']): ax.scatter(q.x, q.y, s=r['h'] * 5, color=col(r['y']), alpha=.8, edgecolor='white', zorder=3)
off = {'ushiku': (90, -40), 'sendai': (110, 0), 'awaji': (30, -190), 'hokkaido': (-260, 60), 'kaga': (-250, 90), 'kurume': (-150, 120), 'aizu': (-300, 90), 'tokyowan': (120, -60), 'kamaishi': (90, 40), 'takasaki': (-230, 140), 'shodo': (-190, 130)}
for r, q in zip(R, p):
    if r['key'] in off:
        dx, dy = off[r['key']]; h = '高さは50〜108mの説' if r['key'] == 'shodo' else f"{r['h']:g}m"
        ax.annotate(f"{short.get(r['name'], r['name'])}\n{r['y']}年 {h}", (q.x, q.y), (q.x + dx * 1e3, q.y + dy * 1e3), fontsize=15, ha='left' if dx > 0 else 'right', va='center', arrowprops=dict(arrowstyle='-', color='#555'))
for e in E: ax.scatter([], [], s=200, color=e[3], label=f"{e[2]} {sum(e[0]<=r['y']<=e[1] for r in R)}体")
ax.legend(loc='upper left', fontsize=17, frameon=False); ax.set_xlim(-1250e3, 800e3); ax.set_ylim(-560e3, 1090e3)
fig.text(.5, .02, '台座を含めて25m以上の仏像 確かめられた26体。丸の大きさは高さ。無くなった2体を含む。出典は statues.csv の各資料、OpenStreetMap contributors', ha='center', fontsize=12)
fig.tight_layout(rect=(0, .04, 1, 1)); fig.savefig(O / '01_map.png'); plt.close()
# 2 高さ
def fig_(ax, x, h, body, c):
    ped = h - body; w = body * .1
    if ped > 0: ax.add_patch(Rectangle((x - w * 1.5, 0), w * 3, ped, color=c, alpha=.55, lw=0))
    ax.add_patch(Polygon([(x - w * 1.15, ped), (x + w * 1.15, ped), (x + w * .95, ped + body * .72), (x + w * .5, ped + body * .84), (x - w * .5, ped + body * .84), (x - w * .95, ped + body * .72)], color=c, lw=0))
    ax.add_patch(Ellipse((x, ped + body * .91), body * .11, body * .18, color=c, lw=0))
S = sorted([r for r in R if r['h'] >= 40 and r['key'] not in ('usami',)], key=lambda r: -r['h'])
L = [(short.get(r['name'], r['name']), r['y'], r['h'], float(r['body_m'] or r['h']), col(r['y'])) for r in S] + [('奈良の大仏', 752, 15, 15, '#9c8b4a'), ('鎌倉の大仏', 1252, 13.35, 11.3, '#9c8b4a')]
fig, ax = plt.subplots(figsize=(16, 9), dpi=100); x = 0; ax.set_aspect('equal'); prev = 0
for n_, y, h, bd, c in L:
    x += max(15, (prev + bd) * .15 + 2) if prev else 0; prev = bd
    fig_(ax, x, h, bd, c); ax.text(x, h + 2, (f'{h:g}m' if '小豆島' not in n_ else '50〜108m\n(68mで作図)'), ha='center', fontsize=14 if '小豆島' not in n_ else 10); ax.text(x, -3, n_.replace('大観音', '\n大観音').replace('の聖観音', '\n聖観音').replace('の大仏', '\n大仏') + f'\n{y}年', ha='center', va='top', fontsize=12)
for k in range(0, 121, 20): ax.axhline(k, color='#ccc', lw=.7, zorder=0); ax.text(-21, k, f'{k}m', ha='right', va='center', fontsize=12, color='#777')
ax.set_xlim(-32, x + 9); ax.set_ylim(-20, 128); ax.set_axis_off(); fig.text(.5, .03, '台座を含む高さ。薄い所は台座(内訳が分かる像だけ)。形は高さを比べるための簡単な影。うさみ大観音は高さに疑いがあり除いた。奈良は像の高さ約15m', ha='center', fontsize=12)
fig.tight_layout(rect=(0, .04, 1, 1)); fig.savefig(O / '02_height.png'); plt.close()
# 3 年
fig, ax = plt.subplots(figsize=(16, 9), dpi=100); D = list(range(1930, 2030, 10)); W = [sum(r['y'] // 10 * 10 == d for r in R) for d in D]; W4 = [sum(r['y'] // 10 * 10 == d and r['h'] >= 40 for r in R) for d in D]
ax.bar(D, W, width=8, color=['#d9480f' if d == 1980 else '#aab4be' for d in D]); ax.bar(D, W4, width=8, color=['#8f2f08' if d == 1980 else '#6d7a87' for d in D])
for d, w in zip(D, W): ax.text(d, w + .15, f'{w}体', ha='center', fontsize=22)
ax.annotate('大船観音は着工から\n31年かかり1960年に完成', (1960, 3.6), (1945, 6.4), fontsize=17, ha='center', arrowprops=dict(arrowstyle='-', color='#555'))
ax.annotate('このうち5体は1981〜82年\n1986年の末からの好景気より前', (1977.5, 9), (1957, 9.2), fontsize=17, ha='center', arrowprops=dict(arrowstyle='-', color='#555'))
ax.set_xticks(D, [f'{d}年代' for d in D], fontsize=17); ax.set_yticks([]); ax.set_ylim(0, 11); [ax.spines[s].set_visible(False) for s in ('top', 'right', 'left')]
fig.text(.5, .02, '台座を含めて25m以上の仏像 確かめられた26体のできた年。濃い色は40m以上。造り直した像は今の像の年', ha='center', fontsize=13); fig.tight_layout(rect=(0, .05, 1, 1)); fig.savefig(O / '03_years.png'); plt.close()
# 4 見える範囲
V = {r['key']: r for r in json.load(open(C / 'view.json')) if not (r['key'] == 'shodo' and r['H'] != 50)}
fig, axs = plt.subplots(2, 2, figsize=(14, 14), dpi=100)
for ax, (k, h, t) in zip(axs.flat, [('ushiku', 120, '牛久大仏 120m'), ('sendai', 100, '仙台大観音 100m'), ('takasaki', 41, '高崎白衣大観音 41.8m'), ('hokkaido', 88, '北海道大観音 88m')]):
    v = pd.read_parquet(C / f'view_{k}_{h}.parquet'); g = gpd.GeoSeries(gpd.points_from_xy(v.lo, v.la), crs=4326).to_crs(6677); r = next(r for r in R if r['key'] == k); q = gpd.GeoSeries(gpd.points_from_xy([r['lo']], [r['la']]), crs=4326).to_crs(6677)[0]
    base(ax); m = v.ang.to_numpy() >= .1
    ax.scatter(g.x[~m], g.y[~m], s=1.2, color='#f0b48e', lw=0); ax.scatter(g.x[m], g.y[m], s=2.2, color='#d9480f', lw=0); ax.scatter(q.x, q.y, marker='*', s=260, color='#1f3b5a', zorder=5)
    for z in (20, 40, 60): ax.add_patch(Circle((q.x, q.y), z * 1e3, fill=False, color='#777', lw=.8, ls='--')); ax.text(q.x, q.y + z * 1e3, f'{z}km', ha='center', va='bottom', fontsize=12, color='#555')
    ax.set_xlim(q.x - 75e3, q.x + 75e3); ax.set_ylim(q.y - 75e3, q.y + 75e3); P = V[k]['pop01']; ax.set_title(f"{t}\n{P/1e4:,.0f}万人" if P > 1e5 else f"{t}\n{P/1e4:.1f}万人", fontsize=22, fontweight='bold')
fig.text(.5, .015, '濃い点は、頭の先が見えて、像の見かけの高さが0.1度以上になる人口メッシュ(2020年)。建物と木は入れていないので、実際はもっと少ない。\n人が住むメッシュだけ。出典 国土地理院の標高タイル、国勢調査', ha='center', fontsize=12); fig.tight_layout(rect=(0, .045, 1, 1)); fig.savefig(O / '04_view.png'); plt.close()
# 5 場所
T = [('周りより20m以上高い丘', 31, 2.8), ('海から3km以内', 31, 21.3), ('温泉から2km以内', 27, 31.0), ('鉄道から2km以内', 58, 81.7), ('国道か高速から2km以内', 73, 87.5)]
fig, ax = plt.subplots(figsize=(16, 9), dpi=100); y = np.arange(5)[::-1]
ax.barh(y + .2, [t[1] for t in T], .36, color='#d9480f', label='巨大な仏像 26体'); ax.barh(y - .2, [t[2] for t in T], .36, color='#aab4be', label='人の住む場所 2,000か所')
for j, t in zip(y, T): ax.text(t[1] + 1, j + .2, f'{t[1]}%', va='center', fontsize=20); ax.text(t[2] + 1, j - .2, f'{t[2]:.0f}%', va='center', fontsize=20, color='#555')
ax.set_yticks(y, [t[0] for t in T], fontsize=20); ax.set_xticks([]); ax.set_xlim(0, 100); [ax.spines[s].set_visible(False) for s in ('top', 'right', 'bottom')]; ax.legend(fontsize=18, frameon=False, loc='upper right')
fig.text(.5, .02, '人の住む場所は、2020年の人口の重みのくじで選んだ。出典 国土地理院の標高タイル、国勢調査、OpenStreetMap contributors', ha='center', fontsize=13); fig.tight_layout(rect=(0, .05, 1, 1)); fig.savefig(O / '05_place.png'); plt.close()
