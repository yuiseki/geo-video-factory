"""峠ごとに、旧道が両側で国道に着くか、着いた 2 点の間の国道にトンネルがあるかを調べる。手順は rules.py の冒頭。
標高は見ない (04_height.py で見る)。ここでは、道のつながりだけで候補を作る。
使い方: 03_count.py [i n]   n 等分した i 番目だけを処理する (0 から)
出力: cand_i.pkl"""
import json
import pickle
import sys
import time
from pathlib import Path

import duckdb
import numpy as np
import os
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

sys.path.insert(0, str(Path(__file__).parent))
import rules as U

REPO = Path(__file__).resolve().parents[4]
C = REPO / 'tmp/.cache/bypassed-passes'
I, K = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, 1)
ONLY = sys.argv[3] if len(sys.argv) > 3 else None


def names():
    """国土地理院の注記と、OSM の峠の点。同じ名前で 1 km 以内は 1 つにする。点は全部持つ"""
    P = [(n, x, y, 'gsi') for s in open(C / 'names.jsonl') for n, x, y in json.loads(s)['n']]
    f = C / 'osm_pass.json'
    if not f.exists():
        q = duckdb.connect().execute(f"""select name, (bbox.xmin+bbox.xmax)/2, (bbox.ymin+bbox.ymax)/2 from '{os.environ['OSM_POINT_PARQUET']}'
          where name is not null and (tags like '%"mountain_pass": "yes"%' or "natural"='saddle')""").fetchall()
        json.dump([(n, x / 20037508.34 * 180, float(np.degrees(np.arctan(np.sinh(y / 6378137))))) for n, x, y in q], open(f, 'w'), ensure_ascii=False)
    P += [(n, x, y, 'osm') for n, x, y in json.load(open(f))]
    out = {}
    for n, x, y, s in P:
        for g in out.setdefault(n, []):
            if abs(g[0][1] - y) < 0.02 and np.hypot((g[0][0] - x) * np.cos(np.radians(y)), g[0][1] - y) * 111.2 < 1:
                g.append((x, y, s))
                break
        else:
            out[n].append([(x, y, s)])
    return [(n, g) for n, gs in out.items() for g in gs]


NAMES = sorted(names(), key=lambda t: (round(t[1][0][1], 1), t[1][0][0]))
if __name__ == '__main__':
    if ONLY:
        NAMES = [t for t in NAMES if t[0] in ONLY.split(',')]
    z = np.load(C / 'net.npz')
    Wid, Lv, Cn, X, Y, Nid = (z[k] for k in 'wlcxyn')
    off = np.concatenate([[0], np.cumsum(Cn.astype('int64'))])
    NW = pickle.load(open(C / 'nat_ways.pkl', 'rb'))
    natid = np.array(sorted(NW))
    tunid = np.array(sorted(i for i, (r, t) in NW.items() if t.get('tunnel') in ('yes', 'building_passage', 'avalanche_protector')))
    isn, ist = np.isin(Wid, natid), np.isin(Wid, tunid)
    ok = Lv <= 3
    mid = off[:-1] + Cn // 2
    cell = ((Y[mid] / 1e7 - 20) / 0.02).astype('int64') * 10000 + ((X[mid] / 1e7 - 120) / 0.02).astype('int64')
    order = np.argsort(cell, kind='stable')
    cs = cell[order]
    print('峠の点', len(NAMES), '道', len(Wid), flush=True)

    def local(lon, lat, km=9):
        dy, dx = int(km / 2.2) + 1, int(km / 1.8) + 1
        a, b = int((lat - 20) / 0.02), int((lon - 120) / 0.02)
        i = np.concatenate([order[np.searchsorted(cs, r * 10000 + b - dx):np.searchsorted(cs, r * 10000 + b + dx + 1)] for r in range(a - dy, a + dy + 1)])
        return i[ok[i]]

    def trace(pred, s, e):
        p = [e]
        while p[-1] != s:
            p.append(pred[p[-1]])
        return p[::-1]

    def one(name, pts):
        lon, lat = pts[0][:2]
        w = local(lon, lat)
        if not len(w) or not (isn[w] & ist[w]).any():
            return None
        c = Cn[w].astype('int64')
        sel = np.repeat(off[w], c) + (np.arange(c.sum()) - np.repeat(np.cumsum(c) - c, c))
        wi = np.repeat(w, c)
        e = np.flatnonzero(wi[1:] == wi[:-1])
        A, B, ew = sel[e], sel[e + 1], wi[e]
        ids, inv = np.unique(np.concatenate([Nid[A], Nid[B]]), return_inverse=True)
        a, b = inv[:len(A)], inv[len(A):]
        nx, ny = np.zeros(len(ids)), np.zeros(len(ids))
        kx = 111320 * np.cos(np.radians(lat))
        for s, k in ((A, a), (B, b)):
            nx[k], ny[k] = X[s] / 1e7, Y[s] / 1e7
        px, py = (nx - lon) * kx, (ny - lat) * 110950
        d = np.hypot(px[a] - px[b], py[a] - py[b]) + 0.01
        n, en, et = len(ids), isn[ew], isn[ew] & ist[ew]
        # トンネルの線を、つながりごとに 1 本にまとめた長さ
        ti = np.flatnonzero(et)
        from scipy.sparse.csgraph import connected_components
        _, lab = connected_components(coo_matrix((np.ones(len(ti)), (a[ti], b[ti])), (n, n)), False)
        tl = np.bincount(lab[a[ti]], d[ti], minlength=n)
        big = np.zeros(len(a), bool)
        big[ti] = tl[lab[a[ti]]] >= U.TUN_M
        if not big.any():
            return None
        # 国道の網
        g = np.flatnonzero(en)
        GN = coo_matrix((np.r_[d[g], d[g]], (np.r_[a[g], b[g]], np.r_[b[g], a[g]])), (n, n)).tocsr()
        ekey = {}
        for q in ti:
            ekey[(a[q], b[q])] = ekey[(b[q], a[q])] = q
        # 峠の点に近い道 (国道のトンネルも、昔のトンネルのことがあるので候補に入れる)
        dist = np.full(len(a), 1e9)
        for x, y, _ in pts:
            qx, qy = (x - lon) * kx, (y - lat) * 110950
            vx, vy = px[b] - px[a], py[b] - py[a]
            f = np.clip(((qx - px[a]) * vx + (qy - py[a]) * vy) / (vx ** 2 + vy ** 2 + 1e-9), 0, 1)
            dist = np.minimum(dist, np.hypot(px[a] + f * vx - qx, py[a] + f * vy - qy))
        near = np.flatnonzero(dist <= 500)      # 500 m まで記録し、300 m は後で切る
        near = near[np.argsort(dist[near])]
        seen, tries = set(), []
        for q in near:
            if ew[q] not in seen:
                seen.add(ew[q])
                tries.append(q)
        best = None
        for q in tries[:8]:
            nat = en[q]
            res = []
            if not nat:
                isN = np.zeros(n, bool)
                isN[a[g]] = isN[b[g]] = True
                m = ~en
                m[q] = False
                s = np.r_[a[m], b[m]]
                t = np.r_[b[m], a[m]]
                w2 = np.r_[d[m], d[m]]
                k = ~isN[s] | (s == a[q]) | (s == b[q])
                G = coo_matrix((w2[k], (s[k], t[k])), (n, n)).tocsr()
                D, P = dijkstra(G, indices=[a[q], b[q]], limit=U.SIDE_KM * 1000, return_predecessors=True)
                hit = np.flatnonzero(isN)
                h = [hit[np.isfinite(D[i][hit])] for i in (0, 1)]
                h = [v[np.argsort(D[i][v])][:12] for i, v in enumerate(h)]
                if not len(h[0]) or not len(h[1]):
                    continue
                DN, PN = dijkstra(GN, indices=h[0], limit=30000, return_predecessors=True)
                pairs = sorted((D[0][u] + D[1][v] + d[q], i, u, v) for i, u in enumerate(h[0]) for v in h[1] if u != v)
                for L, i, u, v in pairs:
                    if not np.isfinite(DN[i][v]) or DN[i][v] > 1.3 * L + 200:
                        continue
                    new = trace(PN[i], u, v)
                    tq = [ekey[x] for x in zip(new, new[1:]) if x in ekey]
                    if not any(big[x] for x in tq):
                        continue
                    p0, p1 = trace(P[0], a[q], u), trace(P[1], b[q], v)
                    if set(p0) & set(p1):
                        continue
                    # その 2 点の間で、国道を使わないいちばん短い道と比べる
                    m2 = ~big
                    G2 = coo_matrix((np.r_[d[m2], d[m2]], (np.r_[a[m2], b[m2]], np.r_[b[m2], a[m2]])), (n, n)).tocsr()
                    alt = dijkstra(G2, indices=u, limit=60000)[v]
                    res = [L, p0[::-1] + p1, new, alt, 'left']
                    break
            else:
                # 峠の道がいまも国道: 近い国道のトンネルを外して、両口から峠へたどる
                own = lab[a[q]] if et[q] else -1
                for lb in {lab[a[x]] for x in np.flatnonzero(big)} - {own}:
                    es = [x for x in ti if lab[a[x]] == lb]
                    ns, ct = np.unique(np.r_[a[es], b[es]], return_counts=True)
                    end = ns[ct == 1]
                    if len(end) != 2:
                        continue
                    (x0, y0), (x1, y1) = [(px[k], py[k]) for k in end]
                    f = np.clip(-(x0 * (x1 - x0) + y0 * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9), 0, 1)
                    if np.hypot(x0 + f * (x1 - x0), y0 + f * (y1 - y0)) > 2500:
                        continue
                    m = np.ones(len(a), bool)
                    m[es] = False
                    m[q] = False
                    G = coo_matrix((np.r_[d[m], d[m]], (np.r_[a[m], b[m]], np.r_[b[m], a[m]])), (n, n)).tocsr()
                    D, P = dijkstra(G, indices=[a[q], b[q]], limit=U.SIDE_KM * 1000, return_predecessors=True)
                    for u, v in (end, end[::-1]):
                        L = D[0][u] + D[1][v] + d[q]
                        if not np.isfinite(L) or (res and res[0] <= L):
                            continue
                        p0, p1 = trace(P[0], a[q], u), trace(P[1], b[q], v)
                        if set(p0) & set(p1):
                            continue
                        path = set(p0) | set(p1)
                        m2 = ~big | np.array([x in path for x in a]) & np.array([x in path for x in b])
                        m2[es] = False
                        G2 = coo_matrix((np.r_[d[m2], d[m2]], (np.r_[a[m2], b[m2]], np.r_[b[m2], a[m2]])), (n, n)).tocsr()
                        alt = dijkstra(G2, indices=u, limit=60000)[v]
                        GT = coo_matrix((np.r_[d[es], d[es]], (np.r_[a[es], b[es]], np.r_[b[es], a[es]])), (n, n)).tocsr()
                        DT, PT = dijkstra(GT, indices=u, return_predecessors=True)
                        res = [L, p0[::-1] + p1, trace(PT, u, v), alt, 'national']
            if res and (best is None or res[0] / res[3] + dist[q] / 1000 < best['score']):
                L, old, new, alt, kind = res
                em = {}
                for x in np.flatnonzero(np.isin(a, old + new) & np.isin(b, old + new)):
                    em.setdefault((a[x], b[x]), x)
                    em.setdefault((b[x], a[x]), x)
                eo, enw = [em[x] for x in zip(old, old[1:])], [em[x] for x in zip(new, new[1:])]
                f = lambda p: [(round(nx[i], 7), round(ny[i], 7)) for i in p]
                best = dict(score=L / alt + dist[q] / 1000, name=name, pts=pts, dist=float(dist[q]), kind=kind, L=float(L), alt=float(alt), Lnew=float(d[enw].sum()),
                            old=f(old), new=f(new), old_w=[int(Wid[ew[x]]) for x in eo], old_l=[int(Lv[ew[x]]) for x in eo],
                            new_w=[int(Wid[ew[x]]) for x in enw], old_tun=[bool(et[x]) for x in eo],
                            tun=[(int(Wid[ew[x]]), float(tl[lab[a[x]]])) for x in enw if big[x]])
        return best or dict(name=name, pts=pts, fail='道なし' if not len(tries) else 'つながらない')

    out, t0 = [], time.time()
    todo = NAMES[I::K]
    for k, (name, pts) in enumerate(todo):
        r = one(name, pts)
        if r:
            out.append(r)
        if ONLY and r:
            print(name, [round(c, 3) for c in pts[0][:2]], r.get('fail') or (r['kind'], round(r['dist']), round(r['L']), round(r['alt']), round(r['Lnew']), sorted({(w, round(x)) for w, x in r['tun']})))
        if k % 100 == 0:
            print(k, len(todo), round(time.time() - t0), sum('L' in x for x in out), flush=True)
    if not ONLY:
        pickle.dump(out, open(C / f'cand_{I}.pkl', 'wb'))
    print('候補', sum('L' in x for x in out), '/', len(out), '== done ==')
