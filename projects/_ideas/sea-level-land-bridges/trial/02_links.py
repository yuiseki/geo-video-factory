"""島と島がつながる深さを、1 m 刻みで全部求める (決まりは research/findings.md の最初の節)。

入力: tmp/.cache/sea-level-land-bridges/gebco/{elev,tid}.tif (01_fetch.sh)
      tmp/.cache/bridged-islands/natural.parquet (人の住む自然の島の名前と代表点。OpenStreetMap と国勢調査から作った物)
出力: tmp/.cache/sea-level-land-bridges/links_{4,8}.json、trial/out/links.csv
方法: いまの陸のかたまりから始め、浅いマスから順に陸へ変えて union-find でつなぐ。
      2 つの木が初めて合わさった時の深さが、その 2 つの島がつながる深さになる。
実行: 上限を付けて python3 -I 02_links.py
"""
import csv, json
from pathlib import Path
import numba as nb, numpy as np, pandas as pd, rasterio

REPO = Path(__file__).resolve().parents[4]
C = REPO / 'tmp/.cache/sea-level-land-bridges'
OUT = Path(__file__).resolve().parent / 'out'
W, N, RES = 117.0, 55.0, 1 / 240

MAIN = {  # 名前: 島の中の 1 点 (経度、緯度)
    '本州': (138.0, 36.2), '北海道': (142.8, 43.4), '四国': (133.5, 33.7), '九州': (131.0, 32.7),
    'サハリン': (142.9, 50.0), '大陸': (127.5, 43.0), '済州島': (126.55, 33.38), '台湾': (121.0, 23.8),
    '沖縄島': (128.0, 26.6)}
MAXD = 6000


@nb.njit
def find(p, i):
    while p[i] != i:
        p[i] = p[p[i]]
        i = p[i]
    return i


@nb.njit
def kruskal(depth, order, rep, eight):
    H, Wd = depth.shape
    n = H * Wd
    p = np.full(n, -1, np.int32)
    size = np.zeros(n, np.int32)
    dy = np.array([-1, 1, 0, 0, -1, -1, 1, 1]); dx = np.array([0, 0, -1, 1, -1, 1, -1, 1])
    k = 8 if eight else 4
    d = depth.ravel()
    ev = []
    for t in range(order.size):
        i = order[t]
        p[i] = i
        size[i] = 1
        y, x = divmod(i, Wd)
        for q in range(k):
            yy, xx = y + dy[q], x + dx[q]
            if yy < 0 or xx < 0 or yy >= H or xx >= Wd: continue
            j = yy * Wd + xx
            if p[j] < 0: continue
            a, b = find(p, i), find(p, j)
            if a == b: continue
            if rep[a] >= 0 and rep[b] >= 0:
                ev.append((int(d[i]), int(rep[a]), int(rep[b]), int(i)))
            if size[a] < size[b]: a, b = b, a
            p[b] = a; size[a] += size[b]
            if rep[a] < 0: rep[a] = rep[b]
            elif rep[b] >= 0: rep[a] = min(rep[a], rep[b])
    return ev


def load():
    with rasterio.open(C / 'gebco/elev.tif') as f: e = f.read(1)
    with rasterio.open(C / 'gebco/tid.tif') as f: t = f.read(1)
    d = np.maximum(-e.astype(np.int32), 1).astype(np.int16)
    d[t == 0] = 0
    return e, t, d


def rc(lon, lat): return int((N - lat) / RES), int((lon - W) / RES)


def main():
    e, tid, d = load()
    isl = pd.read_parquet(REPO / 'tmp/.cache/bridged-islands/natural.parquet')
    pts = [(k, *v, '', 0) for k, v in MAIN.items()]
    seen = set(MAIN) | {'沖縄本島'}
    for r in isl.sort_values('area_km2', ascending=False).itertuples():
        if r.name in seen and r.name in ('本州', '北海道', '四国', '九州', '沖縄島', '沖縄本島'): continue
        pts.append((r.name, r.lon, r.lat, r.muni, r.area_km2))
    rows, used = [], {}
    rep0 = np.full(d.size, -1, np.int32)
    miss = []
    for name, lon, lat, muni, area in pts:
        y, x = rc(lon, lat)
        best = None
        for yy in range(max(0, y - 2), min(d.shape[0], y + 3)):
            for xx in range(max(0, x - 2), min(d.shape[1], x + 3)):
                if d[yy, xx] == 0:
                    q = (yy - y) ** 2 + (xx - x) ** 2
                    if best is None or q < best[0]: best = (q, yy, xx)
        if best is None: miss.append(name); continue
        i = best[1] * d.shape[1] + best[2]
        if i in used: continue
        used[i] = 1
        rep0[i] = len(rows)
        rows.append(dict(name=name, lon=lon, lat=lat, muni=muni, area=area))
    print('島の数', len(rows), '格子に陸が無い島', len(miss), miss)
    order = np.argsort(d.ravel(), kind='stable').astype(np.int32)
    order = order[: np.searchsorted(d.ravel()[order], MAXD, 'right')]
    res = {}
    for eight in (0, 1):
        ev = kruskal(d, order, rep0.copy(), bool(eight))
        W_ = d.shape[1]
        ev = [dict(depth=a, a=b, b=c, lon=W + (i % W_ + .5) * RES, lat=N - (i // W_ + .5) * RES, tid=int(tid.ravel()[i])) for a, b, c, i in ev]
        res[eight] = ev
        json.dump(dict(rows=rows, ev=ev, miss=miss), open(C / f'links_{4 + 4 * eight}.json', 'w'), ensure_ascii=False)
    # 組ごとの値は、最小の木の道の途中の最大
    def link(ev):
        adj = {}
        for k, q in enumerate(ev):
            adj.setdefault(q['a'], []).append((q['b'], k)); adj.setdefault(q['b'], []).append((q['a'], k))
        def frm(s):
            seen = {s: None}; st = [s]
            while st:
                u = st.pop()
                for v, k in adj.get(u, []):
                    if v not in seen:
                        o = seen[u]
                        seen[v] = k if o is None or ev[k]['depth'] >= ev[o]['depth'] else o
                        st.append(v)
            return seen
        return frm
    idx = {r['name']: i for i, r in reversed(list(enumerate(rows)))}
    f4, f8 = link(res[0]), link(res[1])
    L = {b: (f4(idx[b]), f8(idx[b])) for b in ('本州', '大陸')}
    with open(OUT / 'links.csv', 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow('島 市町村 面積km2 本州まで_4方向 本州まで_8方向 大陸まで_4方向 大陸まで_8方向 本州への難所の経度 緯度 TID'.split())
        for i, r in enumerate(rows):
            v = []
            for b in ('本州', '大陸'):
                for m, ev in zip(L[b], (res[0], res[1])):
                    k = m.get(i); v.append('' if i not in m else 0 if k is None else ev[k]['depth'])
            k = L['本州'][0].get(i); s = res[0][k] if k is not None else None
            w.writerow([r['name'], r['muni'], round(r['area'], 2), *v] + ([round(s['lon'], 3), round(s['lat'], 3), s['tid']] if s else ['', '', '']))
    pairs = [('本州', '九州'), ('本州', '四国'), ('四国', '九州'), ('本州', '北海道'), ('北海道', 'サハリン'), ('サハリン', '大陸'), ('北海道', '大陸'),
             ('九州', '壱岐'), ('壱岐', '対馬'), ('九州', '対馬'), ('対馬', '大陸'), ('九州', '大陸'), ('本州', '大陸'), ('大陸', '済州島'), ('大陸', '台湾')]
    ali = {'壱岐': '壱岐島', '対馬': '対馬'}
    for a, b in pairs:
        ks = [idx.get(x, idx.get(ali.get(x, ''), None)) for x in (a, b)]
        if None in ks: print('無い', a, b); continue
        o = []
        for f, ev in ((f4, res[0]), (f8, res[1])):
            k = f(ks[0]).get(ks[1])
            o.append(None if k is None else (ev[k]['depth'], round(ev[k]['lon'], 3), round(ev[k]['lat'], 3), ev[k]['tid']))
        print(a, b, '4方向', o[0], '8方向', o[1])


if __name__ == '__main__': main()
