"""比べる 4 つの年の夜行列車の網の地図と、年ごとの本数の図を描く。

parse.py と count.py のあとに、同じ囲み方でリポジトリの根から実行する。
線: 国土数値情報 N02 鉄道 2025 年版 (いまの線路)。停車駅の間を、新幹線を除いた線の最短経路でつなぐ。
いまは無い線路 (横川と軽井沢の間など) の区間は、駅と駅をまっすぐ結ぶ点線で描き、図の下に書く。
"""
import collections, csv, json, math, warnings
import geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import networkx as nx
from shapely.geometry import MultiPolygon, Polygon
from scipy.spatial import cKDTree
from count import C, H, O, ORG, ST, load, reach, regular

N = 'tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_'
LAND = 'tmp/.cache/vanished-ski-resorts/pref.geojson'  # jp-admin-2026-09 (アドレス・ベース・レジストリと国勢調査の小地域を加工、CC BY 4.0) の県を 200 m で間引いた物。vanished-ski-resorts の trial/pref.py が作る
warnings.filterwarnings('ignore', message='Geometry is in a geographic CRS')
plt.rcParams['font.family'] = 'Noto Sans CJK JP'
COL = {'東京': '#c8452d', '大阪': '#2467a8'}
hm = lambda h, m: h * 60 + m
SUN = [('東京', 21, 26), ('横浜', 21, 52), ('熱海', 22, 57), ('沼津', 23, 16), ('富士', 23, 32), ('静岡', 23, 59), ('浜松', 24, 54), ('姫路', 29, 25), ('岡山', 30, 27)]
UP = [('岡山', 22, 34), ('姫路', 23, 33), ('三ノ宮', 24, 11), ('大阪', 24, 33), ('静岡', 28, 38), ('富士', 29, 9), ('沼津', 29, 25), ('熱海', 29, 43), ('横浜', 30, 44), ('東京', 31, 8)]
T26 = [SUN + [('児島', 30, 52), ('坂出', 31, 9), ('高松', 31, 27)],
       SUN + [('倉敷', 30, 46), ('備中高梁', 31, 14), ('新見', 31, 43), ('米子', 33, 5), ('松江', 33, 33), ('出雲市', 34, 0)],
       [('高松', 21, 26), ('坂出', 21, 44), ('児島', 22, 1)] + UP, [('出雲市', 18, 57), ('松江', 19, 27), ('米子', 19, 54), ('新見', 21, 19), ('倉敷', 22, 14)] + UP]
NOW = [dict(name='サンライズ', ev=[[s, '発', hm(h, m)] for s, h, m in t]) for t in T26]
OLD = {'西鹿児島': '鹿児島中央', '小郡': '新山口', '湊町': 'ＪＲ難波', '陸中一戸': '一戸'}


def dist(a, b):
    return math.hypot((a[0] - b[0]) * 91, (a[1] - b[1]) * 111)


def network():
    g = nx.Graph()
    r = gpd.read_file(N + 'RailroadSection.geojson')
    r = r[(r.N02_002 != '1') & r.N02_001.isin(['11', '12'])]
    for ln, cl, co in zip(r.geometry, r.N02_002, r.N02_004):
        p = [(round(x, 5), round(y, 5)) for x, y, *_ in ln.coords]
        w = 1 if cl == '2' or any(k in co for k in OLDJR) else 3
        for a, b in zip(p, p[1:]):
            g.add_edge(a, b, w=dist(a, b) * w, d=dist(a, b))
    nodes = list(g)
    tree = cKDTree([(x * 91, y * 111) for x, y in nodes])
    # 線の端が別の線にわずかに届いていない所 (富山など) を、600 m までつなぐ
    for i, a in enumerate(nodes):
        if g.degree(a) == 1:
            for j in tree.query_ball_point((a[0] * 91, a[1] * 111), .6):
                if j != i and not g.has_edge(a, nodes[j]):
                    d = dist(a, nodes[j])
                    g.add_edge(a, nodes[j], w=d * 2, d=d)
    st = collections.defaultdict(list)
    s = gpd.read_file(N + 'Station.geojson')
    s = s[s.N02_002 != '1']
    for ln, nm, cl in zip(s.geometry, s.N02_005, s.N02_002):
        p = tuple(round(v, 5) for v in ln.coords[len(ln.coords) // 2][:2])
        if p not in g:
            d, i = tree.query((p[0] * 91, p[1] * 111))
            if d > .3:
                continue
            p = nodes[i]
        st[nm].append((cl != '2', p))
    # 同じ駅で線ごとに切れている所を、駅の中でつなぐ
    for nm, v in st.items():
        for i, (_, a) in enumerate(v):
            for _, b in v[:i]:
                if dist(a, b) < 1.2 and not g.has_edge(a, b):
                    g.add_edge(a, b, w=.5, d=.5)
    return g, st


def points(ev, st):
    """停車駅を座標にする。同じ名の駅が別の地方にあるときは、前の駅に近い方。"""
    out = []
    names = list(dict.fromkeys(e[0] for e in ev))
    anchor = next((min(st[n])[1] for n in names if n in ('東京', '上野', '新宿', '大阪', '新大阪', '天王寺')), None)
    for n in names:
        c = st.get(OLD.get(n, n)) or st.get(n)
        if not c:
            continue
        ref = out[-1] if out else anchor
        jr = [p for no, p in c if not no] or [p for _, p in c]
        q = min(jr, key=lambda p: dist(p, ref)) if ref else jr[0]
        if out and dist(q, out[-1]) > 420:
            continue
        out.append(q)
    return out


# もとは国鉄の本線だった第三セクターの線
OLDJR = '肥薩おれんじ IRいしかわ ＩＲいしかわ あいの風 えちごトキめき しなの鉄道 IGR ＩＧＲ アイジーアール 青い森 道南いさりび ハピライン'.split()
CACHE = {}
HINT = {'福島': (140.46, 37.75), '福井': (136.22, 36.06), '大津': (135.86, 35.0), '津': (136.51, 34.73), '山形': (140.33, 38.25)}  # 同じ名の駅がほかの地方にある街


def path(g, a, b):
    k = (min(a, b), max(a, b))
    if k not in CACHE:
        try:
            p = nx.astar_path(g, a, b, heuristic=dist, weight='w')
            L = sum(g[x][y]['d'] for x, y in zip(p, p[1:]))
            CACHE[k] = p if L < 2.6 * dist(a, b) + 15 else None
        except nx.NetworkXNoPath:
            CACHE[k] = None
    return CACHE[k]


def panel(ax, g, st, base, land, trains, title, second=(), size=1.0):
    land.plot(ax=ax, color='#efebe2', edgecolor='#d5cfc2', lw=.4)
    miss = set()
    base.plot(ax=ax, color='#b3ac9c', lw=.5)
    got = {}
    for org, off in (('大阪', 0), ('東京', 0)):
        lines, dash = set(), set()
        for t in list(trains):
            if not any(e[0] in ORG[org] and 18 * H <= e[2] <= 25 * H for e in t['ev']) or t['ev'][-1][2] < 28 * H:
                continue
            i = min(i for i, e in enumerate(t['ev']) if e[0] in ORG[org] and 18 * H <= e[2] <= 25 * H)
            p = points(t['ev'][i:], st)
            for a, b in zip(p, p[1:]):
                q = path(g, a, b)
                if q:
                    lines.update((min(x, y), max(x, y)) for x, y in zip(q, q[1:]))
                else:
                    dash.add((a, b))
        from matplotlib.collections import LineCollection
        ax.add_collection(LineCollection(list(lines), colors=COL[org], lw=(3.4 if org == '大阪' else 1.5) * size, alpha=.9, zorder=3))
        ax.add_collection(LineCollection(list(dash), colors=COL[org], lw=1.4 * size, linestyles=':', zorder=3))
        miss |= dash
        got[org] = set(reach(trains, org))
    rep = {v: k for k, v in ST.items() if k not in ('上野', '新宿', '新大阪', '天王寺', '湊町', '品川')}
    rep.update({'鹿児島': '鹿児島中央', '福岡': '博多', '神戸': '三ノ宮', '東京': '東京', '大阪': '大阪'})
    for c in got['東京'] | got['大阪']:
        x, y = min(st[rep[c]], key=lambda v: (v[0], dist(v[1], HINT.get(c, v[1]))))[1]
        both = c in got['東京'] and c in got['大阪']
        fc = '#5a3d7a' if both else COL['東京'] if c in got['東京'] else COL['大阪']
        ax.plot(x, y, 'o', ms=7.5 * size, mfc=fc, mec='white', mew=1.1, zorder=5)
        dx, dy, ha = LAB.get(c, (.18, .1, 'left'))
        ax.annotate(c, (x + dx, y + dy), fontsize=9.5 * size, ha=ha, va='center', zorder=6, color='#222', path_effects=[HALO])
    ax.set_xlim(129.2, 142.6); ax.set_ylim(31.0, 41.7); ax.set_aspect(1.22); ax.axis('off')
    n = len(got['東京'] | got['大阪'])
    ax.text(129.4, 41.35, title, fontsize=17 * size, weight='bold', va='top')
    ax.text(129.4, 40.55, f'朝に着けた県庁所在地 {n}', fontsize=13 * size, va='top')
    ax.text(129.4, 39.95, f'東京から {len(got["東京"])}', fontsize=12 * size, va='top', color=COL['東京'])
    ax.text(129.4, 39.4, f'大阪から {len(got["大阪"])}', fontsize=12 * size, va='top', color=COL['大阪'])
    return miss


import matplotlib.patheffects as pe
HALO = pe.withStroke(linewidth=2.5, foreground='white')
LAB = {'京都': (0, .28, 'center'), '大津': (.2, .02, 'left'), '大阪': (-.1, -.28, 'right'), '津': (.2, -.05, 'left'), '岐阜': (-.05, .26, 'right'), '名古屋': (.2, -.05, 'left'),
       '横浜': (-.05, -.28, 'center'), '東京': (.2, .05, 'left'), '福岡': (0, .28, 'center'), '佐賀': (-.18, -.02, 'right'), '長崎': (-.05, -.28, 'center'), '広島': (0, .28, 'center'),
       '岡山': (0, .28, 'center'), '松江': (0, .28, 'center'), '鳥取': (0, .28, 'center'), '福島': (.2, 0, 'left'), '山形': (-.2, 0, 'right'), '福井': (-.2, 0, 'right'), '金沢': (-.2, 0, 'right'), '高松': (0, -.28, 'center'), '新潟': (-.2, .1, 'right'), '秋田': (-.2, 0, 'right')}


def main():
    g, st = network()
    r = gpd.read_file(N + 'RailroadSection.geojson')
    base = r[r.N02_002 == '2']
    by = load()
    land = gpd.read_file(LAND)
    # 県ごとに外側の輪だけにして、細かい隙間を埋める
    land['geometry'] = [MultiPolygon([Polygon(p.exterior) for p in (q.geoms if hasattr(q, 'geoms') else [q]) if p.area > 2e-4]) if q.geom_type != 'Point' else q for q in land.geometry.buffer(.006).buffer(-.006)]
    yrs = [('1973/07', '1973年7月'), ('1987/01', '1987年1月'), ('2005/02', '2005年2月'), ('now', '2026年12月')]
    fig, axs = plt.subplots(2, 2, figsize=(19.2, 19.2), facecolor='white')
    for ax, (y, t) in zip(axs.flat, yrs):
        tr = NOW if y == 'now' else [x for x in by[y] if regular(x)]
        m = panel(ax, g, st, base, land, tr, t)
        rev = {p: k for k, v in st.items() for _, p in v}
        print(y, '線がつながらない区間', sorted({tuple(sorted((rev[a], rev[b]))) for a, b in m}))
        f1, a1 = plt.subplots(figsize=(12, 12), facecolor='white')
        panel(a1, g, st, base, land, tr, t, size=1.25)
        f1.savefig(f'{O}/net-{y.replace("/", "")}.png', dpi=100, bbox_inches='tight'); plt.close(f1)
    fig.subplots_adjust(0, .05, 1, .95, .01, .01)
    fig.suptitle('夜に出て、翌朝4時から9時に着けた県庁所在地 (毎日走る特急・急行・快速、乗り換えなし)', fontsize=21, y=.98)
    fig.text(.02, .015, '赤は東京発、青は大阪発 (重なる所は青の上に赤)、紫の丸は両方から着けた街。線は国土数値情報 N02 (2025年版、いまの線路)、県の形は jp-admin-2026-09 (CC BY 4.0)。点線は、いまは線路が無いか、つながらない区間。\n'
             '時刻は個人の転記サイト (二次資料)。1987年は、大阪からの山陰行きと長野行きの急行が転記に無いので、図に入っていない。', fontsize=13, va='bottom')
    fig.savefig(f'{O}/networks.png', dpi=100); plt.close(fig)

    rows = list(csv.DictReader(open(f'{O}/trains-per-year.csv')))
    cap = collections.defaultdict(set)
    for q in csv.DictReader(open(f'{O}/capitals.csv')):
        cap[q['年月']].add(q['県庁所在地'])
    x = [int(q['年月'][:4]) + (int(q['年月'][5:]) - 1) / 12 for q in rows]
    fig, (a, b) = plt.subplots(2, 1, figsize=(16, 10), sharex=True)
    a.plot(x, [int(q['夜をまたぐ定期列車_片道_線をそろえた']) for q in rows], 'o-', color='#444', lw=2.5)
    b.plot(x, [len(cap[q['年月']]) for q in rows], 'o-', color='#5a3d7a', lw=2.5)
    for q, u in zip(rows, x):
        a.annotate(q['夜をまたぐ定期列車_片道_線をそろえた'], (u, int(q['夜をまたぐ定期列車_片道_線をそろえた'])), xytext=(0, 9), textcoords='offset points', ha='center', fontsize=12)
        b.annotate(len(cap[q['年月']]), (u, len(cap[q['年月']])), xytext=(0, 9), textcoords='offset points', ha='center', fontsize=12)
    u = 2026 + 11 / 12
    a.plot([u], [4], 'o', color='#444'); a.annotate('4', (u, 4), xytext=(0, 9), textcoords='offset points', ha='center', fontsize=12)
    b.plot([u], [5], 'o', color='#5a3d7a'); b.annotate('5', (u, 5), xytext=(0, 9), textcoords='offset points', ha='center', fontsize=12)
    a.set_title('夜をまたいで走る定期の特急・急行・快速の本数 (上りと下りを1本ずつ。どの年もそろう幹線だけ)', loc='left', fontsize=14)
    b.set_title('東京か大阪を夜に出て、翌朝4時から9時に着けた県庁所在地の数', loc='left', fontsize=14)
    for z in (a, b):
        z.set_ylim(0, z.dataLim.y1 * 1.15); z.grid(axis='y', color='#ddd'); z.spines[['top', 'right']].set_visible(False)
    fig.text(.01, .005, '2005年から2026年の間は、そろった時刻の表が無いので線を引いていない。併結の列車は1本に数える。いまのサンライズは瀬戸と出雲を別に数えた。', fontsize=11)
    fig.tight_layout(rect=(0, .025, 1, 1)); fig.savefig(f'{O}/per-year.png', dpi=100)


if __name__ == '__main__':
    main()
