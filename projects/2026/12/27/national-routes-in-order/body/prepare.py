"""描画に要る下絵とデータを tmp/.cache/national-routes-render/ に置く (1 回だけ流す)。

  python3 body/prepare.py [data | relief | photos | 下絵の名前 ...]    何も並べなければ全部

読む物: tmp/.cache/national-routes-in-order/ (trial の結果と OSM の抜き出し)、地理院タイル (標高、空中写真)。
OSM の公開サーバーは呼ばない。タイルの取得と陰影は straightest-road の prepare.py を使う。
"""
import collections
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import shapely
import shapely.ops

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / 'AGENTS.md').exists())
SRC, OUT = ROOT / 'tmp/.cache/national-routes-in-order', ROOT / 'tmp/.cache/national-routes-render'
sys.path.insert(0, str(ROOT / 'projects/2026/12/23/straightest-road/body'))
s = importlib.util.spec_from_file_location('base', ROOT / 'projects/2026/12/23/straightest-road/body/prepare.py')
B = importlib.util.module_from_spec(s)
s.loader.exec_module(B)
B.OUT, B.TILES = OUT, SRC / 'tiles'

# 名前: (西, 南, 東, 北, 幅の画素, 標高タイルのズーム, 明るさが頭打ちになる標高)
RELIEF = {'nation': (121.0, 23.0, 149.0, 46.6, 5600, 7, 1800), 'nansei': (120.6, 22.4, 134.6, 33.6, 5200, 8, 700),
          'bay': (138.0, 34.4, 141.6, 36.8, 4600, 10, 900), 'uraga': (139.3, 35.0, 140.3, 35.56, 4000, 12, 400), 'nagoya': (136.4, 34.8, 137.5, 35.5, 3600, 11, 500),
          'echigo': (137.4, 36.2, 141.8, 38.4, 4800, 10, 2000), 'hachiju': (138.70, 37.08, 139.90, 37.78, 5000, 12, 1500),
          'shimizu': (138.42, 36.62, 139.44, 37.16, 5000, 12, 1900), 'tsugaru': (139.0, 40.1, 142.0, 41.8, 4600, 10, 900)}
# 名前: (ズーム, 緯度, 経度, 横のタイル数, 縦のタイル数)
PHOTO = {'kobe': (18, 34.6870, 135.1965, 10, 7), 'kobe16': (16, 34.6900, 135.1930, 10, 7), 'tappi': (18, 41.2585, 140.3470, 10, 7), 'tappi16': (16, 41.2560, 140.3470, 10, 7)}
DETAIL = (16, 58, 174, 2, 289, 291, 302, 339, 390)  # 道の形を細かく残す国道
WALK = {'path', 'footway', 'steps', 'track', 'pedestrian', 'bridleway', 'cycleway'}


def opl(kind, f):
    p = subprocess.run(['osmium', 'cat', '-t', kind, '-f', 'opl', '-o', '-', str(f)], capture_output=True, text=True, check=True)
    return p.stdout.splitlines()


def field(l, k):
    return next((x[1:] for x in l.split(' ') if x[:1] == k), '')


def tags(l):
    return dict(x.split('=', 1) for x in field(l, 'T').split(',') if '=' in x)


def detail():
    """国道の線を、道 1 本ずつの細かい形で返す: {番号: [[車の道は空、歩く道と海 (sea) はその種類, [[経度, 緯度], ...]], ...]}"""
    f = SRC / 'osm/kokudo.osm.pbf'
    rel = {}
    for l in opl('relation', f):
        t = tags(l)
        rel[l.split(' ', 1)[0][1:]] = (t.get('network'), t.get('ref', ''), t.get('route'), [x.split('@')[0] for x in field(l, 'M').split(',') if x])

    def ways(r, seen):
        if r in seen or r not in rel:
            return
        seen.add(r)
        for x in rel[r][3]:
            if x[0] == 'w':
                yield x[1:]
            elif x[0] == 'r':
                yield from ways(x[1:], seen)
    of = collections.defaultdict(set)
    for r, (n, ref, _, _) in rel.items():
        if n == 'JP:national' and ref.isdigit() and int(ref) in DETAIL:
            for w in ways(r, set()):
                of[w].add(int(ref))
    way, need = {}, set()
    for l in opl('way', f):
        i = l.split(' ', 1)[0][1:]
        if i in of:
            way[i] = (tags(l).get('highway', 'sea'), [x.split('x')[0][1:] for x in field(l, 'N').split(',') if x])
            need.update(way[i][1])
    at = {}
    for l in opl('node', f):
        i = l.split(' ', 1)[0][1:]
        if i in need:
            at[i] = (float(field(l, 'x')), float(field(l, 'y')))
    out = collections.defaultdict(list)
    for i, (kind, ns) in way.items():
        q = [at[n] for n in ns if n in at]
        if len(q) > 1:
            if max(np.hypot((a[0] - b[0]) * 91, (a[1] - b[1]) * 111) for a, b in zip(q, q[1:])) > 5:  # 海の上の国道は、数十 km の長い折れ線で入っている
                kind = 'sea'
            for r in of[i]:
                tol = 0.000005 if r in (174, 339, 2) else 0.0001
                out[r].append([kind if kind in WALK | {'sea'} else '', [[round(x, 6), round(y, 6)] for x, y in shapely.simplify(shapely.LineString(q), tol).coords]])
    return out


def legs_module():
    sys.argv = ['03_legs.py', str(SRC / 'net.pkl'), str(SRC / 'ends.json'), '-']
    p = importlib.util.spec_from_file_location('legs', HERE.parent / 'trial/03_legs.py')
    m = importlib.util.module_from_spec(p)
    p.loader.exec_module(m)
    return m


def walk(L, s, t):
    _, p = L.dijkstra(L.G, indices=s, return_predecessors=True)
    q = [t]
    while q[-1] != s:
        q.append(p[q[-1]])
        assert q[-1] >= 0, (s, t)
    return np.array(q[::-1])


def thin(L, q, tol):
    c = L.pos[q]
    return [[round(x, 5), round(y, 5)] for x, y in (shapely.simplify(shapely.LineString(c), tol).coords if len(c) > 1 else c)]


def job(a):
    s, t, tol = a
    isl, naha = LEG.R[390]['u'], LEG.R[390]['v']  # 石垣市の起点は道の網につながらない。那覇まで行き、那覇と石垣の間は貨物船の線で結ぶ
    if s == isl != t:
        return thin(LEG, [isl], tol) + (thin(LEG, walk(LEG, naha, t), tol) if t != naha else thin(LEG, [naha], tol))
    if t == isl != s:
        return (thin(LEG, walk(LEG, s, naha), tol) if s != naha else thin(LEG, [naha], tol)) + thin(LEG, [isl], tol)
    return thin(LEG, walk(LEG, s, t), tol)


GAP289 = [[139.187778, 37.428967], [139.272764, 37.385038]]  # 八十里越: いま車で行ける道の、西と東の端 (その間の新しい道は 2027 年夏まで通れない)


def gap(L):
    """八十里越の回り道。新しい道 (OSM には、もう線がある) を使わずに、切れた所の両端をまわる。"""
    from scipy.sparse import csr_matrix
    (x0, y1), (x1, y0) = GAP289
    pu, pv = L.pos[L.eu], L.pos[L.ev]
    m = (pu + pv) / 2
    shut = (m[:, 0] > x0) & (m[:, 0] < x1) & (m[:, 1] > y0 - 0.01) & (m[:, 1] < y1 + 0.005)
    u, v, h, k = L.eu[~shut], L.ev[~shut], L.eh[~shut], L.ek[~shut]
    G = csr_matrix((np.r_[h, h], (np.r_[u, v], np.r_[v, u])), (len(L.pos),) * 2)
    main = np.unique(np.r_[u, v])
    main = main[L.c[main] == L.big]
    near = lambda p, side: min((i for i in main if side(L.pos[i, 0])), key=lambda i: np.hypot((L.pos[i, 0] - p[0]) * 0.8, L.pos[i, 1] - p[1]))
    a, b = near(GAP289[0], lambda x: 138 < x <= x0 + 1e-4), near(GAP289[1], lambda x: x1 - 1e-3 <= x < 141)
    h, p = L.dijkstra(G, indices=a, return_predecessors=True)
    q = [b]
    while q[-1] != a:
        q.append(p[q[-1]])
        assert q[-1] >= 0
    q = np.array(q[::-1])
    w = {(min(i, j), max(i, j)): d for i, j, d in zip(u, v, k)}
    print('回り道', round(sum(w[min(i, j), max(i, j)] for i, j in zip(q, q[1:])), 1), 'km', L.pos[a], L.pos[b])
    return {'gap289': GAP289, 'detour289': thin(L, q, 0.0005)}


def data():
    global LEG
    from multiprocessing import Pool
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra
    LEG = L = legs_module()
    N, E, R, order = L.N, L.N['E'], L.R, L.order
    O = json.loads((SRC / 'orders.json').read_text())
    end = lambda r, k: R[r]['v' if k else 'u']
    todo = [(end(a, 1), end(b, 0), 0.004) for a, b in zip(order, order[1:])]
    best = [(end(a[0], 1 - a[1]), end(b[0], b[1]), 0.004) for a, b in zip(O['best'], O['best'][1:])]
    out = {'detail': detail()}
    with Pool(12) as p:
        X = p.map(job, todo + best, chunksize=8)
    out['legs'], out['best'] = X[:len(todo)], X[len(todo):]
    out.update(gap(L))
    out['order'], out['legkm'] = [int(r) for r in order], [l['km'] for l in O['legs']]
    out['bestorder'] = O['best']
    routes, through = {}, {}
    for r, ids in N['routes'].items():
        e = E[ids]
        e = e[e[:, 4] == 0]
        u, v = e[:, 0].astype(int), e[:, 1].astype(int)
        m = shapely.line_merge(shapely.MultiLineString([[L.pos[i], L.pos[j]] for i, j in zip(u, v)]))
        routes[r] = [[[round(x, 4), round(y, 4)] for x, y in shapely.simplify(g, 0.004).coords] for g in getattr(m, 'geoms', [m])]
        g = csr_matrix((np.r_[e[:, 2], e[:, 2]] + 1e-6, (np.r_[u, v], np.r_[v, u])), (len(L.pos),) * 2)
        d, pr = dijkstra(g, indices=R[r]['u'], return_predecessors=True) if len(u) else (None, None)
        if d is not None and np.isfinite(d[R[r]['v']]) and R[r]['u'] != R[r]['v']:
            q = [R[r]['v']]
            while q[-1] != R[r]['u']:
                q.append(pr[q[-1]])
            through[r] = thin(L, np.array(q[::-1]), 0.003)
    out['routes'], out['through'] = routes, through
    out['ends'] = {r: [R[r]['su'], R[r]['sv']] for r in order}
    js = json.dumps(out, ensure_ascii=False, default=lambda x: x.item())
    (OUT / 'data.json').write_text(js)
    print(len(js) // 1000, 'KB', {k: len(v) for k, v in out.items()}, 'through', len(through))
    print({r: (len(v), collections.Counter(k for k, _ in v)) for r, v in out['detail'].items()})


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    want = set(sys.argv[1:]) or {'relief', 'photos', 'data'}
    if 'data' in want:
        data()
    if 'gap' in want:  # 八十里越だけを作り直す
        d = json.loads((OUT / 'data.json').read_text())
        d.update(gap(legs_module()), detail=detail())
        (OUT / 'data.json').write_text(json.dumps(d, ensure_ascii=False, default=lambda x: x.item()))
    for table, group, draw in ((RELIEF, 'relief', lambda n, v: B.relief(n, *v, False)), (PHOTO, 'photos', lambda n, v: B.photo(n, *v))):
        for n, v in table.items():
            if group in want or n in want:
                B.LAYERS.clear()
                draw(n, v)
                (OUT / f'{n}.layer.json').write_text(json.dumps(B.LAYERS))  # 1 枚ずつ別のファイルなので、並べて流せる
