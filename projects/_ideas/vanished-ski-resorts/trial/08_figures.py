"""確認用の図。trial/out/ に PNG を出す。
map.png: 残った所と消えた所。aerial.png: 消えた斜面の 1974〜1978 年と最近。numbers.png: スキー場の数、滑る人の数、雪。
地図の県の形: 国土数値情報をもとにした jp-admin (CC BY 4.0)。写真: 国土地理院の地理院タイル (年度別空中写真、全国最新写真) を加工"""
import csv, json, math, statistics as st, sys
from pathlib import Path
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
sys.path.insert(0, str(Path(__file__).parent))
from tiles import mosaic
H = Path(__file__).resolve().parents[1]; O = H / 'trial/out'; C = Path(__file__).resolve().parents[4] / 'tmp/.cache/vanished-ski-resorts'; O.mkdir(exist_ok=True)
plt.rcParams['font.family'] = next(f.name for f in fm.fontManager.ttflist if 'Noto Sans CJK JP' in f.name)
OP, CL = '#1f6fb4', '#e07a1f'
S = [s for s in csv.DictReader(open(H / 'research/sites.csv')) if s['lat'] and not (s['state'] == 'closed' and s['year'] and int(s['year']) < 1990)]


def bg(a):
    for f in json.loads((C / 'pref.geojson').read_text())['features']:
        g = f['geometry']
        for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
            if len(p[0]) > 60: a.fill(*zip(*[(q[0], q[1]) for q in p[0]]), fc='#eeece6', ec='#aaa69c', lw=.4)


fig, ax = plt.subplots(figsize=(16, 9), dpi=120); bg(ax)
for state, col, z in (('open', OP, 2), ('closed', CL, 3)):
    for prec, face in (('exact', col), ('coarse', 'none')):
        q = [s for s in S if s['state'] == state and s['prec'] == prec]
        ax.scatter([float(s['lon']) for s in q], [float(s['lat']) for s in q], s=26, c=face, edgecolors=col, linewidths=1.1, zorder=z)
no, nc = (sum(s['state'] == k for s in S) for k in ('open', 'closed'))
ax.scatter([], [], c=OP, s=60, label=f'いまの一覧にあるスキー場 {no} か所'); ax.scatter([], [], c=CL, s=60, label=f'1990 年から後に消えたか、年の分からない閉鎖 {nc} か所'); ax.scatter([], [], facecolors='none', edgecolors='#555', s=60, label='白抜きは地名までの、おおよその位置')
ax.set_xlim(128.5, 150); ax.set_ylim(31.5, 45.8); ax.set_aspect(1 / math.cos(math.radians(38))); ax.axis('off'); ax.legend(loc='center left', bbox_to_anchor=(.6, .42), fontsize=15, frameon=False)
ax.set_title('位置の分かった、残ったスキー場と消えたスキー場', fontsize=22); fig.text(.99, .01, '一覧: ウィキペディア (CC BY-SA 4.0)、位置: OpenStreetMap (ODbL)、ウィキデータ、国土地理院の住所検索。1990 年から後か年の不明な閉鎖の 118 行は位置が分からず、載っていない', ha='right', fontsize=10)
fig.savefig(O / 'map.png', bbox_inches='tight'); plt.close(fig)

A = [('比良山 (滋賀県)', 2004, 35.2597, 135.9105), ('信濃平 (長野県)', 2002, 36.9070, 138.3468), ('嵐山市民 (北海道)', 2006, 43.7967, 142.3020), ('草津シズカ山 (群馬県)', 2000, 36.6060, 138.5670), ('霧降高原 (栃木県)', 2004, 36.8069, 139.5890), ('土樽 (新潟県)', 2005, 36.8712, 138.8628)]
fig, ax = plt.subplots(2, 6, figsize=(24, 9), dpi=90)
for j, (n, y, la, lo) in enumerate(A):
    for i, l in enumerate(('gazo1', 'seamlessphoto')):
        im, c = mosaic(l, la, lo, 600, 480); a = ax[i, j]; a.imshow(im); a.set_xticks([]); a.set_yticks([])
        a.plot([20, 20 + 480 * 200 / 1200], [460, 460], c='w', lw=5)
        if j == 0: a.set_ylabel(('1974〜1978 年', 'いま (全国最新写真)')[i], fontsize=18)
        if i == 0: a.set_title(f'{n}\n一覧の閉鎖の年 {y}', fontsize=16)
fig.text(.5, .02, 'どれも 1,200 m 四方、北が上。白い線は 200 m。出典: 国土地理院の地理院タイル (年度別空中写真、全国最新写真) を加工', ha='center', fontsize=15); fig.subplots_adjust(wspace=.03, hspace=.03, bottom=.06, left=.03, right=.99)
fig.savefig(O / 'aerial.png'); plt.close(fig)

W = json.loads((C / 'snow.json').read_text()); a = [w for w in W if sum(str(y) in w['years'] for y in range(1984, 2027)) >= 35 and st.mean([w['years'][str(y)] for y in range(1984, 2027) if str(y) in w['years']]) >= 50]
fig, ax = plt.subplots(3, 1, figsize=(13, 12), dpi=100, sharex=True)
x, y = [1989, 1999, 2006, 2014, 2025], [636, 698, 600, 500, 417]
ax[0].plot(x, y, c=OP, lw=1.5, ls='--'); ax[0].scatter(x, y, c=OP, s=70)
for p, q, t in zip(x, y, ('636', '698 最多', '600 を割る', '500 を割る', '417')): ax[0].annotate(t, (p, q), xytext=(0, 9), textcoords='offset points', ha='center', fontsize=13)
ax[0].set_ylim(0, 800); ax[0].set_title('スキー場の数 (日本鋼索交通協会への取材、共同通信 2026-01-03)。点の間は値が無い', loc='left', fontsize=14)
x, y = [1986, 1991, 1996, 2001], [932.6, 1354.1, 1367.6, 1070.4]
ax[1].plot(x, y, c=CL, marker='o', ms=9); [ax[1].annotate(f'{q:,.0f} 万人', (p, q), xytext=(0, 9), textcoords='offset points', ha='center', fontsize=13) for p, q in zip(x, y)]
ax[1].set_ylim(0, 1700); ax[1].set_title('1 年に 1 回以上滑った人、15 歳以上 (総務省 社会生活基本調査。1991 年まではスキーだけ)', loc='left', fontsize=14)
yy = list(range(1984, 2027)); m = [st.median(w['years'][str(k)] / st.mean(w['years'].values()) for w in a if str(k) in w['years']) * 100 for k in yy]
ax[2].bar(yy, m, color='#7d97ad'); ax[2].axhline(100, c='#555', lw=1); ax[2].axvspan(1998.5, 2013.5, color=CL, alpha=.15); ax[2].set_title(f'冬の最深積雪、その観測所の平均を 100 とした値の中央 (気象庁 {len(a)} 観測所)。色の帯は 1999〜2013 年', loc='left', fontsize=14)
for q in ax: q.spines[['top', 'right']].set_visible(False); q.tick_params(labelsize=13)
fig.tight_layout(); fig.savefig(O / 'numbers.png'); plt.close(fig)
