"""図を 3 枚作る。map-years.png (全国の年)、timeline.png (年の並び)、before-after.png (前と後の行き方、同じ縮尺)。
手順: places.csv を読む。下地は Natural Earth 10m land (引数 1、parquet) と国土地理院の標高タイル (04_slope.py の dem)。
道は OSM の手元の抽出から 4 つの箱を osmium extract で切り、highway だけを geojsonseq に出した osm/{suga,ofu,osh}.geojsonl。
後の道は、いまの OSM の道でいちばん早い道 (種別ごとの仮の速さ)。船の線は海の上の最短に近い線で、実際の航路ではない (概略)。
使い方: systemd-run ... python3 05_figures.py <ne_10m_land.parquet>"""
import csv, json, math, sys, importlib.util
from pathlib import Path
import numpy as np, geopandas as gpd, networkx as nx
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource
from scipy.ndimage import distance_transform_edt
from skimage.graph import route_through_array
H = Path(__file__).parent; O = H/'out'; D = Path('tmp/.cache/last-towns-without-roads/osm')
s = importlib.util.spec_from_file_location('s', H/'04_slope.py'); S = importlib.util.module_from_spec(s); s.loader.exec_module(S)
plt.rcParams['font.family'] = 'Noto Sans CJK JP'
P = list(csv.DictReader(open(H/'places.csv')))
for p in P: p['lat'], p['lon'] = float(p['lat']), float(p['lon']); p['y'] = int(p['first_car'] or p['all_year'])
def col(y): return '#4a7fb5' if y < 1950 else '#e0a030' if y < 1970 else '#d1495b'
T = [p for p in P if p['kind'] != '通り抜け']
# 1 全国
land = gpd.read_parquet(sys.argv[1]).cx[127:147, 30:46]
f, a = plt.subplots(figsize=(12, 12)); f.patch.set_facecolor('#dfe8ee'); a.set_facecolor('#dfe8ee'); land.plot(ax=a, color='#f7f5ef', edgecolor='#9aa5ab', lw=.5)
off = {'新宮': (45, 45), '下泊': (-95, 70), '三崎': (-125, 20), '安米': (-165, -62), '中久保': (45, -45), '遊子': (-170, -22), '矢の浦': (-60, -110), '上椎葉': (15, -50), '井川': (30, -35), '大島': (-70, 75), '三尾': (-90, 50), '菅浦': (45, 22), '平 (五箇山)': (-60, 55), '須賀利': (45, -40), '花井': (15, -75), '雄冬': (-120, 35), '千代志別': (-150, 5), '浜益': (-125, -28)}
for p in T:
    a.plot(p['lon'], p['lat'], 'o', ms=11, color=col(p['y']), mec='white', zorder=4)
    t = p['name'] + ' ' + (f"{p['y']}" if p['first_car'] else f"{p['y']} (冬も)")
    a.annotate(t, (p['lon'], p['lat']), xytext=off[p['name']], textcoords='offset points', fontsize=14, color=col(p['y']), weight='bold', arrowprops=dict(arrowstyle='-', color='#777', lw=.8), zorder=5)
for p in P:
    if p['kind'] == '通り抜け': a.plot(p['lon'], p['lat'], 'x', ms=9, mew=2.5, color='#555', zorder=3)
a.set_xlim(128.5, 146.2); a.set_ylim(30.8, 45.7); a.set_aspect(1/math.cos(math.radians(38))); a.axis('off')
a.set_title('車の道が、まわりの町とはじめてつながった年 (確かめた所だけ)', fontsize=20)
a.text(.98, .06, '青 1949 年まで  黄 1950〜60 年代  赤 1970 年から後\n× は、集落の初めての道ではなく、\n海ぞいや峠の通り抜けができた所\n下地 Natural Earth', transform=a.transAxes, ha='right', fontsize=12)
f.savefig(O/'map-years.png', dpi=90, bbox_inches='tight'); plt.close(f)
# 2 年の並び
f, a = plt.subplots(figsize=(13, 9)); Q = sorted(T, key=lambda p: p['y'])
for i, p in enumerate(Q):
    y = len(Q)-i; a.plot([1920, p['y']], [y, y], color='#c9ccd0' if p['first_car'] else col(p['y']), lw=5 if p['first_car'] else 3, ls='-' if p['first_car'] else ':', solid_capstyle='butt', zorder=1); a.plot(p['y'], y, 'o' if p['first_car'] else 's', ms=12, color=col(p['y']), zorder=3)
    if p['first_car'] and p['all_year']: a.plot([p['y'], int(p['all_year'])], [y, y], color=col(p['y']), lw=3, ls=':'); a.plot(int(p['all_year']), y, 's', ms=10, color=col(p['y']), zorder=3)
    e = int(p['all_year'] or p['y']); a.text(e+1, y, (f"{p['y']}" if p['first_car'] else '') + (f" 冬も {p['all_year']}" if p['all_year'] else '') + (' (林道、年は二次資料)' if p['name'] == '花井' else ''), va='center', fontsize=13)
    a.text(1919, y, f"{p['name']} ({p['pref']})", ha='right', va='center', fontsize=14)
a.axvline(1964, color='#888', lw=1, ls='--'); a.text(1964, len(Q)+.8, '1964 東海道新幹線', ha='center', fontsize=12, color='#555')
a.set_xlim(1920, 2003); a.set_ylim(.3, len(Q)+1.5); a.set_yticks([]); a.tick_params(axis='x', labelsize=13)
for k in ('top', 'right', 'left'): a.spines[k].set_visible(False)
a.set_title('灰色は、車の道が外とつながる前。丸は車が来た年、四角は冬も通れるようになった年 (点線は冬に閉じた時代)', fontsize=15, pad=14)
f.savefig(O/'timeline.png', dpi=90, bbox_inches='tight'); plt.close(f)
# 3 前と後
V = {'trunk': 50, 'primary': 45, 'secondary': 40, 'tertiary': 35, 'unclassified': 25, 'residential': 20, 'trunk_link': 40, 'primary_link': 40}
def dist(p, q): return 6371*math.hypot(math.radians(q[1]-p[1]), math.radians(q[0]-p[0])*math.cos(math.radians(p[1])))
def road(fn, s, t):
    G = nx.Graph(); L = []
    for l in open(D/f'{fn}.geojsonl'):
        g = json.loads(l); h = g['properties'].get('highway'); c = [tuple(x) for x in g['geometry']['coordinates']]
        if h not in V: continue
        L.append(c)
        for p, q in zip(c, c[1:]): G.add_edge(p, q, w=dist(p, q)/V[h], d=dist(p, q))
    G = G.subgraph(max(nx.connected_components(G), key=len)); n = lambda z: min(G.nodes, key=lambda k: dist(k, z))
    r = nx.shortest_path(G, n(s), n(t), 'w'); return L, r, sum(G[p][q]['d'] for p, q in zip(r, r[1:]))
B = [('suga', '須賀利 (三重県)', '1982 年', (136.2688, 34.102), (136.1965, 34.0705), '尾鷲', (34.088, 136.232)),
     ('ofu', '雄冬 (北海道)', '1980 年', (141.3384, 43.7376), (141.5256, 43.856), '増毛', (43.79, 141.43)),
     ('osh', '大島 (福井県)', '1974 年', (135.6447, 35.5305), (135.6202, 35.4811), '本郷 (役場)', (35.505, 135.632))]
KM = 11.5; f, A = plt.subplots(2, 3, figsize=(16, 11.4))
for j, (fn, name, yr, s_, t_, tn, c) in enumerate(B):
    z = 12; M, r, (x0, y0) = S.dem(c[0], c[1], KM, z); sea = ~np.isfinite(M); q = lambda lo, la: (S.px(la, lo, z)[0]-x0, S.px(la, lo, z)[1]-y0)
    shade = LightSource(315, 45).hillshade(np.where(sea, 0, M), vert_exag=1.5, dx=r, dy=r); rgb = np.dstack([.55+.42*shade]*3)*np.array([.97, .98, .93]); rgb[sea] = (.80, .88, .93)
    e = distance_transform_edt(sea); cost = np.where(sea, 1+12/(1+e), 1e4)
    def near(p):
        x, y = q(*p); yy, xx = np.nonzero(e > 1.5); k = np.argmin((xx-x)**2+(yy-y)**2); return yy[k], xx[k]
    b, _ = route_through_array(cost, near(s_), near(t_), fully_connected=True, geometric=True); b = np.array(b); bk = sum(np.hypot(*np.diff(b, axis=0).T))*r/1000; onland = (~sea[b[:, 0], b[:, 1]]).sum()
    L, R, km = road(fn, s_, t_); print(name, '船の線 %.1f km (陸の画素 %d)' % (bk, onland), 'いまの道 %.1f km' % km)
    for i in (0, 1):
        a = A[i, j]; a.imshow(np.clip(rgb, 0, 1), interpolation='bilinear')
        if i:
            for l in L: u = np.array([q(*p) for p in l]); a.plot(u[:, 0], u[:, 1], color='white', lw=.8)
            u = np.array([q(*p) for p in R]); a.plot(u[:, 0], u[:, 1], color='#d1495b', lw=4)
        else: a.plot(b[:, 1], b[:, 0], color='#1f5f99', lw=4, ls=(0, (2, 1.2)))
        for p, n in ((s_, name.split()[0]), (t_, tn)):
            x, y = q(*p); a.plot(x, y, 'o', ms=11, color='#222', mec='white', mew=1.5); a.annotate(n, (x, y), xytext=(9, 9), textcoords='offset points', fontsize=16, weight='bold', bbox=dict(fc='white', ec='none', alpha=.8, pad=1.5))
        n = len(M); a.set_xlim(0, n); a.set_ylim(n, 0); a.set_xticks([]); a.set_yticks([]); a.plot([n*.05, n*.05+5000/r], [n*.95]*2, color='#222', lw=4); a.text(n*.05, n*.93, '5 km', fontsize=13)
        a.set_title(f'{name}  {yr}より前' if i == 0 else f'{name}  いま 車で約 {km:.0f} km', fontsize=17)
f.text(.5, .015, '上の青い点線は船 (航路は概略。山を越える道は描いていない)。下の赤い線は、いまの道でいちばん早い行き方。6 枚とも同じ縮尺\n© OpenStreetMap contributors / 標高は国土地理院の標高タイル', ha='center', fontsize=13)
f.subplots_adjust(left=.01, right=.99, top=.96, bottom=.07, wspace=.03, hspace=.09); f.savefig(O/'before-after.png', dpi=66)
