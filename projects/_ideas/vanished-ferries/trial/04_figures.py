"""図 4 枚。使い方: python3 04_figures.py ../research/routes.csv prefectures.parquet out/shikoku_routes.csv out/
  prefectures.parquet は jp-admin (国土数値情報 N03 から作った行政区域、CC BY 4.0)。
  航路の線は、港と海の点をつないだ概略で、実際に船が通る道すじではない。航路数の表はこの中に書き、出典は findings.md にある。"""
import csv, sys, itertools, numpy as np, networkx as nx, geopandas as gpd, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family': 'Noto Sans CJK JP', 'font.size': 14})
RC, PREF, SK, O = sys.argv[1:]
RED, BL, GR, SEA = '#c8323c', '#1f6f9f', '#8a8f98', '#dcebf2'
# 海の点
S = dict(tb=(139.75, 35.15), iz=(139.3, 34.45), en=(137.4, 34.3), ku=(136.75, 33.45), sh=(135.8, 32.95), kiS=(135.0, 33.5), kiN=(135.02, 34.18), ob=(135.2, 34.5), akE=(135.05, 34.62), har=(134.6, 34.55), sho=(134.05, 34.43), bi=(133.4, 34.2), ku2=(133.0, 34.17), aki=(132.6, 34.05), iyo=(132.2, 33.75), su=(131.6, 33.85), sa=(131.95, 33.3), hyu=(131.95, 32.4), mur=(134.3, 33.05), tos=(133.4, 32.95), asi=(133.0, 32.6), osu=(131.3, 31.2), sata=(130.65, 30.9), boso=(140.1, 34.75), ino=(141.1, 35.6), iba=(141.2, 36.5), fuk=(141.4, 37.5), kin=(141.8, 38.3), san=(142.3, 39.6), sir=(141.7, 41.0), hid=(142.3, 41.7), eri=(143.4, 41.7), uch=(141.0, 42.2), tE=(141.2, 41.45), tM=(140.5, 41.45), tW=(139.8, 41.4), oku=(139.2, 42.3), shak=(140.1, 43.4), aW=(139.4, 39.9), sad=(138.6, 38.3), noto=(137.2, 37.75), notoW=(136.4, 37.4), wak=(135.8, 35.85), oki=(133.0, 35.8), tsu=(131.0, 34.8), hib=(130.35, 33.85), toy=(131.9, 33.95), ise=(136.85, 34.75), iseg=(136.98, 34.4), naru=(134.63, 34.25))
P = dict(川崎=(139.75, 35.5), 東京=(139.82, 35.6), 神戸=(135.25, 34.68), 大阪=(135.4, 34.63), 日向=(131.68, 32.43), 広島=(132.45, 34.35), 名古屋=(136.85, 35.03), 大分=(131.65, 33.27), 新門司=(131.01, 33.87), 小倉=(130.9, 33.9), 鹿児島=(130.55, 31.5), 苅田=(131.02, 33.78), 松阪=(136.6, 34.62), 高知=(133.57, 33.5), 釧路=(144.35, 42.98), 室蘭=(140.95, 42.35), 大洗=(140.58, 36.3), 岩内=(140.5, 42.99), 直江津=(138.25, 37.18), 博多=(130.4, 33.62), 横須賀=(139.67, 35.28), 土佐清水=(132.96, 32.78), 苫小牧=(141.62, 42.62), 小樽=(141.02, 43.2), 新潟=(139.07, 37.93), 秋田=(140.05, 39.75), 敦賀=(136.07, 35.68), 舞鶴=(135.38, 35.5), 仙台=(141.03, 38.27), 徳島=(134.6, 34.05), 泉大津=(135.38, 34.51), 宮崎=(131.47, 31.91), 別府=(131.51, 33.29), 志布志=(131.1, 31.46), 松山=(132.7, 33.88), 川之江=(133.57, 34.02), 小松島=(134.6, 34.0), 深日=(135.13, 34.32), 福良=(134.71, 34.25), 撫養=(134.62, 34.19), 阿那賀=(134.67, 34.27), 亀浦=(134.64, 34.235), 児島=(133.81, 34.46), 坂出=(133.86, 34.33), 宇野=(133.95, 34.49), 高松=(134.05, 34.355), 福山=(133.4, 34.44), 多度津=(133.75, 34.28), 三原=(133.08, 34.4), 今治=(133.0, 34.07), 竹原=(132.92, 34.33), 波方=(132.97, 34.11), 阿賀=(132.6, 34.22), 堀江=(132.75, 33.91), 岩国=(132.25, 34.18), 宿毛=(132.69, 32.92), 佐伯=(131.92, 32.98), 明石=(134.99, 34.645), 岩屋=(135.02, 34.59), 須磨=(135.12, 34.635), 大磯=(135.0, 34.54), 西宮=(135.36, 34.7), 津名=(134.91, 34.44), 泉佐野=(135.31, 34.42), 木更津=(139.92, 35.38), 東予=(133.09, 33.94), 新居浜=(133.3, 33.98), 和歌山=(135.14, 34.22), 柳井=(132.13, 33.95), 八幡浜=(132.42, 33.46), 臼杵=(131.81, 33.13), 三崎=(132.12, 33.39), 佐賀関=(131.87, 33.25))
chain = ['tb iz en ku sh kiS kiN ob', 'tb boso ino iba fuk kin san sir hid eri', 'iz boso', 'hid uch tE', 'sir tE tM tW oku shak', 'tW aW sad noto notoW wak oki tsu hib', 'ob akE har sho bi ku2 aki iyo su toy', 'iyo sa hyu osu sata', 'aki toy', 'sh mur tos asi hyu', 'mur kiS', 'asi osu', 'asi sa', 'ise iseg', 'iseg en', 'iseg ku', 'ku sh']
at = {'川崎': 'tb', '東京': 'tb', '横須賀': 'tb', '木更津': '', '神戸': 'ob akE', '大阪': 'ob', '泉大津': 'ob', '日向': 'hyu', '宮崎': 'hyu osu', '広島': 'aki', '名古屋': 'ise', '松阪': 'ise', '大分': 'sa', '別府': 'sa iyo', '新門司': 'su toy', '小倉': 'su toy', '苅田': 'su', '鹿児島': 'sata', '高知': 'tos', '釧路': 'eri', '室蘭': 'uch', '大洗': 'iba ino', '岩内': 'shak', '小樽': 'shak', '直江津': 'sad noto', '新潟': 'sad', '秋田': 'aW', '敦賀': 'wak', '舞鶴': 'wak', '博多': 'hib', '土佐清水': 'asi', '苫小牧': 'hid uch', '仙台': 'kin fuk', '徳島': 'kiN kiS', '志布志': 'osu', '松山': 'aki iyo', '川之江': 'bi', '東予': 'ku2 bi', '新居浜': 'bi', '小松島': 'kiN', '高松': 'sho', '八幡浜': 'sa', '和歌山': 'kiN'}
G = nx.Graph(); X = {**S, **P}
def ad(a, b): G.add_edge(a, b, weight=np.hypot((X[a][0]-X[b][0])*.81, X[a][1]-X[b][1]))
for c in chain:
    for a, b in itertools.pairwise(c.split()): ad(a, b)
for p, q in at.items():
    for k in q.split(): ad(p, k)
H = G.copy()
def path(a, b, direct=False):
    if direct or a not in G or b not in G or np.hypot(X[a][0]-X[b][0], X[a][1]-X[b][1]) < .75: return np.array([X[a], X[b]])
    g = G.subgraph([n for n in G if n in S or n in (a, b)])
    return np.array([X[n] for n in nx.shortest_path(g, a, b, 'weight')])
def draw(ax, L, col, lw, ls='-', z=4, al=.85, sm=True):
    if sm and len(L) > 2:
        for _ in range(3): L = np.vstack([L[:1], *[np.array([.75*p+.25*q, .25*p+.75*q]) for p, q in zip(L[:-1], L[1:])], L[-1:]])
    ax.plot(L[:, 0], L[:, 1], color=col, lw=lw, ls=ls, zorder=z, alpha=al, solid_capstyle='round')
D = gpd.read_parquet(PREF, columns=['geometry'])
def base(ax, x0, x1, y0, y1, tol):
    d = D.copy(); d['geometry'] = d.simplify(tol); d.plot(ax=ax, color='#e6e0cd', lw=0, zorder=3 if tol < .003 else 2)
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect(1/np.cos(np.radians((y0+y1)/2))); ax.set_xticks([]); ax.set_yticks([]); ax.set_facecolor(SEA)
def port(ax, n, fs, dx=0, dy=0, ha='center', c='black'):
    ax.plot(*P[n], 'o', color='white', mec='#333', ms=5, zorder=8); ax.text(P[n][0]+dx, P[n][1]+dy, n, fontsize=fs, ha=ha, va='center', zorder=9, color=c, bbox=dict(fc='white', ec='none', alpha=.72, pad=.8))
R = list(csv.DictReader(open(RC, encoding='utf-8')))
NOW = [('東京', '徳島'), ('徳島', '新門司'), ('横須賀', '新門司'), ('神戸', '新門司'), ('泉大津', '新門司'), ('大阪', '新門司'), ('大阪', '別府'), ('神戸', '大分'), ('神戸', '宮崎'), ('大阪', '志布志'), ('名古屋', '仙台'), ('仙台', '苫小牧'), ('大洗', '苫小牧'), ('敦賀', '新潟'), ('新潟', '秋田'), ('秋田', '苫小牧'), ('敦賀', '苫小牧'), ('新潟', '小樽'), ('舞鶴', '小樽')]
f, ax = plt.subplots(1, 2, figsize=(19, 12.2))
for a, t in zip(ax, ['いまはない長距離フェリー (確かめられた 20 組)', 'いまも走る長距離フェリー']): base(a, 129.2, 145.4, 30.4, 45.7, .01); a.set_title(t, fontsize=22, pad=8)
used = set()
for r in R:
    if r['group'] == '長距離': draw(ax[0], path(r['port_a'], r['port_b']), RED, 2.6); used |= {r['port_a'], r['port_b']}
off = dict(川崎=(-.5, .25), 東京=(.35, .4), 神戸=(-.3, .45), 大阪=(.2, -.42), 日向=(-.75, 0), 広島=(-.1, .4), 名古屋=(.2, .4), 大分=(-.75, -.1), 新門司=(-.85, .35), 苅田=(.1, -.4), 鹿児島=(-.9, .1), 松阪=(.9, -.15), 高知=(0, .4), 釧路=(0, .4), 室蘭=(.75, .1), 大洗=(-.75, .1), 岩内=(.6, .35), 直江津=(.3, -.4), 博多=(-.55, -.35), 横須賀=(-.9, -.15), 土佐清水=(.3, .35))
for n in used: port(ax[0], n, 14, *off.get(n, (0, .35)))
used = set()
for a, b in NOW: draw(ax[1], path(a, b), BL, 2.6); used |= {a, b}
off = dict(東京=(.3, .4), 徳島=(-.85, .1), 新門司=(-.85, .3), 横須賀=(.95, 0), 神戸=(-.65, .25), 泉大津=(1.0, -.1), 大阪=(.7, .3), 別府=(-.7, .15), 大分=(-.7, -.25), 宮崎=(-.7, 0), 志布志=(-.9, 0), 名古屋=(.75, .25), 仙台=(-.65, 0), 苫小牧=(.3, .4), 大洗=(-.75, .1), 敦賀=(.65, .2), 新潟=(.65, -.2), 秋田=(.7, 0), 小樽=(.5, .4), 舞鶴=(-.65, .25))
for n in used: port(ax[1], n, 14, *off.get(n, (0, .35)))
f.text(.01, .008, '線は港と港をつないだ概略で、船が通る道すじではない。右は協会のパンフレットの 15 航路の寄港地。行政区域 jp-admin (CC BY 4.0) から作成', fontsize=13); f.subplots_adjust(left=.01, right=.99, top=.94, bottom=.04, wspace=.03); f.savefig(O+'/map_long.png', dpi=80); plt.close(f)
# 本州と四国
f, ax = plt.subplots(2, 1, figsize=(17, 17.6))
for a, t in zip(ax, ['いまはない、本州と四国と淡路島のフェリー (確かめられた物。2026年12月)', 'いま走る、本州と四国のフェリー (2024年4月の四国運輸局の図から休止と廃止を除いた物)']): base(a, 131.75, 135.55, 33.35, 34.82, .0015); a.set_title(t, fontsize=22, pad=8)
SL = [('神戸', '川之江'), ('神戸', '松山'), ('大阪', '小松島'), ('深日', '徳島'), ('大阪', '徳島'), ('福良', '撫養'), ('阿那賀', '亀浦'), ('児島', '坂出'), ('宇野', '高松'), ('福山', '多度津'), ('三原', '今治'), ('竹原', '波方'), ('阿賀', '堀江'), ('岩国', '松山'), ('明石', '岩屋'), ('須磨', '大磯'), ('西宮', '津名'), ('泉佐野', '津名')]
E = {(r['port_a'], r['port_b']): r['end'][:4] for r in R}
used = set()
for a, b in SL: draw(ax[0], path(a, b, b not in ('川之江', '松山', '徳島', '小松島') or a in ('深日', '岩国')), RED, 3.4, z=5); used |= {a, b}
of = dict(神戸=(-.02, .06), 大阪=(.05, .06), 川之江=(0, -.05), 松山=(-.02, -.05), 小松島=(.09, -.03), 徳島=(-.1, 0), 深日=(.09, 0), 福良=(.09, .0), 撫養=(-.09, -.02), 阿那賀=(.1, .035), 亀浦=(-.1, .02), 児島=(-.08, .035), 坂出=(-.04, -.045), 宇野=(.05, .045), 高松=(.08, -.02), 福山=(0, .045), 多度津=(-.1, -.02), 三原=(0, .045), 今治=(.09, 0), 竹原=(-.08, .035), 波方=(-.09, -.01), 阿賀=(-.06, .04), 堀江=(.09, .01), 岩国=(-.05, .045), 明石=(-.09, .02), 岩屋=(-.1, -.01), 須磨=(-.0, .05), 大磯=(-.09, -.01), 西宮=(.05, .05), 津名=(-.08, 0), 泉佐野=(.09, .02))
for n in used: port(ax[0], n, 15, *of[n])
used = set()
for a, b in [('神戸', '高松'), ('神戸', '新居浜'), ('大阪', '東予'), ('広島', '松山'), ('柳井', '松山'), ('和歌山', '徳島')]: draw(ax[1], path(a, b, a in ('広島', '柳井', '和歌山')), BL, 3.4, z=5); used |= {a, b}
draw(ax[1], np.array([P['徳島'], (134.95, 33.8), (135.05, 33.3)]), BL, 3.4, z=5)
ax[1].text(135.1, 33.42, '東京と北九州へ', fontsize=15, color=BL, zorder=9)
of.update(新居浜=(.02, -.05), 東予=(-.08, -.02), 広島=(-.02, .05), 柳井=(-.05, .045), 和歌山=(.1, 0), 高松=(-.02, -.05))
for n in used: port(ax[1], n, 15, *of[n])
f.text(.01, .006, '線は概略で、船が通る道すじではない。国鉄とJRの連絡船は入れていない。行政区域 jp-admin (CC BY 4.0) から作成', fontsize=14); f.tight_layout(rect=(0, .02, 1, 1)); f.savefig(O+'/map_shikoku.png', dpi=66); plt.close(f)
# 航路の数
N = {1972: 197, 1974: 232, 1975: 226, 1976: 227, 1977: 225, 1978: 227, 1979: 224, 1980: 241, 1981: 247, 1982: 244, 1995: 250, 1996: 247, 1997: 239, 1998: 236, 1999: 220, 2000: 209, 2004: 207, 2005: 202, 2006: 203, 2007: 187, 2008: 169, 2010: 173, 2011: 171, 2012: 165, 2013: 170, 2014: 168, 2015: 166, 2019: 163, 2020: 162, 2021: 160, 2022: 157, 2023: 152, 2024: 152, 2025: 152, 2026: 150}
LD = {1972: 15, 1974: 24, 1975: 26, 1977: 23, 1981: 21, 1983: 19, 1986: 20, 1988: 20, 1993: 21, 1996: 23, 1997: 22, 1999: 22, 2004: 22, 2012: 15, 2014: 11, 2024: 12, 2025: 12}
SH = dict(zip(range(1996, 2012), (38, 37, 30, 28, 25, 24, 23, 24, 23, 24, 22, 22, 22, 21, 17, 16)))
f, ax = plt.subplots(figsize=(16, 9))
def ln(Dt, c, gap):
    k = sorted(Dt)
    for a, b in itertools.pairwise(k): ax.plot([a, b], [Dt[a], Dt[b]], color=c, lw=3, ls='-' if b-a <= gap else ':', zorder=3)
    ax.plot(k, [Dt[i] for i in k], 'o', color=c, ms=6, zorder=4)
ln(N, RED, 4); ln(LD, BL, 6); ln(SH, '#7a5ea8', 1)
for x, y, t, c in ((1995, 258, '1995年 250', RED), (2025.6, 138, '2026年 150', RED), (1981, 255, '1981年 247', RED), (1972, 183, '1972年 197', RED), (1975, 33, '1975年 26', BL), (2024.4, 1, '2025年 12', BL), (1995.2, 45, '1996年 38', '#7a5ea8'), (2012, 22, '2011年 16', '#7a5ea8')): ax.text(x, y, t, color=c, fontsize=17, ha='center', weight='bold')
ax.text(1983.2, 230, '途中の年は数が見つからない', fontsize=13, color=GR)
ax.text(2009, 193, '全国の旅客フェリー', color=RED, fontsize=19, weight='bold'); ax.text(1977.5, 6, 'このうち 300 km 以上 (長距離)', color=BL, fontsize=17, weight='bold'); ax.text(1999.3, 45, '四国と本州、九州の間', color='#7a5ea8', fontsize=17, weight='bold')
for x, t in ((1988.3, '瀬戸大橋'), (1998.3, '明石海峡大橋'), (2009.2, '休日上限千円')): ax.axvline(x, color=GR, ls='--', lw=1, zorder=1); ax.text(x+.15, 95, t, rotation=90, fontsize=13, color='#555', va='bottom')
ax.set_ylim(0, 275); ax.set_xlim(1970, 2028); ax.set_title('日本のフェリーの航路の数', fontsize=26, pad=12); ax.grid(axis='y', color='#e5e5e5'); [ax.spines[s].set_visible(False) for s in ('top', 'right')]
f.text(.01, .01, '運輸白書、海事レポート、数字で見る海事、四国運輸局の資料から作成。年により 3 月末、4 月 1 日と時点が違う。離島への船を含む', fontsize=12); f.tight_layout(rect=(0, .03, 1, 1)); f.savefig(O+'/line_routes.png', dpi=80); plt.close(f)
# 割引の年
T = {(r['route'], int(r['fiscal_year'])): (int(r['cars']), int(r['trucks'])) for r in csv.DictReader(open(SK, encoding='utf-8'))}
f, ax = plt.subplots(1, 2, figsize=(17, 8), sharey=True)
for a, r, t in ((ax[0], '高松～宇野', '高松と宇野 (瀬戸大橋のすぐ横)'), (ax[1], '四国～九州', '四国と九州 (橋がない)')):
    y = [k[1] for k in T if k[0] == r]; y.sort()
    for i, (c, l) in enumerate(((RED, '乗用車とバス'), (BL, 'トラックなど'))): v = [T[r, k][i]/1e4 for k in y]; a.plot(y, v, color=c, lw=4); a.text(y[-1]+.4, v[-1]+((4 if i == 0 else -.5) if '宇野' in r else (4 if i == 0 else -1)), l, color=c, fontsize=16, ha='right' if 0 else 'left')
    a.set_title(t, fontsize=20); a.set_xlim(1986, 2023); a.set_ylim(0, 125); a.grid(axis='y', color='#e5e5e5')
    for x, s in ((1987.8, '瀬戸大橋'), (2008.6, '高速の休日上限千円')): a.axvline(x, color=GR, ls='--', lw=1); a.text(x+.2, 116, s, fontsize=14, color='#555')
    [a.spines[s].set_visible(False) for s in ('top', 'right')]
ax[0].set_ylabel('フェリーに乗った車 (万台、1 年度)'); f.text(.01, .01, '四国運輸局「四国地方における運輸の動き 30年」から作成。1987〜2016 年度', fontsize=12); f.tight_layout(rect=(0, .03, 1, 1)); f.savefig(O+'/line_shikoku.png', dpi=80)
