"""人が続けて住む範囲 (街) を 250 m マスから作り、長さ、幅、細さ、種類、丸さを全国で計算する。

決め方は 00_rules.md。手元のデータの置き場は環境変数 HF_DATA で渡す (estat-census-mesh-250m-2020 と
jp-admin-2026-09 の親フォルダ)。標高は watershed-japan/trial が作る地理院タイル z10 の npz を使う。

使い方 (リポジトリの根で):
  HF_DATA=<親フォルダ> systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/narrowest-towns/trial/01_towns.py
出力: tmp/.cache/narrowest-towns/cells.parquet、towns_d{密度}.pkl、cities.pkl、
      trial/out/towns.csv (密度 1,000 人)、trial/out/cities.csv (市町村ごと)
"""
import csv, math, os, pickle, sys
from pathlib import Path
import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

REPO = Path(__file__).resolve().parents[4]
C = REPO / 'tmp/.cache/narrowest-towns'
OUT = Path(__file__).resolve().parent / 'out'
DLAT, DLON = 1 / 480, 1 / 320            # 250 m マスの大きさ (度)
LAT0, LON0 = 20.0, 122.0


def load_cells():
    p = C / 'cells.parquet'
    import duckdb
    if not p.exists():
        import shapely
        D = Path(os.environ['HF_DATA'])
        con = duckdb.connect()
        k = con.execute(f"""select KEY_CODE k, sum(try_cast(T001102001 as int)) pop
          from '{D}/estat-census-mesh-250m-2020/data/parquet/T001102.parquet'
          where length(KEY_CODE)=10 group by 1 having pop>0""").fetchnumpy()
        a = np.array([[int(c) for c in s] for s in k['k']])
        lat = (a[:, 0]*10+a[:, 1])/1.5 + a[:, 4]/12 + a[:, 6]/120
        lon = 100 + a[:, 2]*10+a[:, 3] + a[:, 5]/8 + a[:, 7]/80
        lat += (a[:, 8] > 2)/240 + (a[:, 9] > 2)/480
        lon += (a[:, 8] % 2 == 0)/160 + (a[:, 9] % 2 == 0)/320
        r = np.round((lat-LAT0)/DLAT).astype(int); c = np.round((lon-LON0)/DLON).astype(int)
        m = con.execute(f"""select code5, pref, coalesce(city,'') city, coalesce(ward,'') ward, geometry g
          from '{D}/jp-admin-2026-09/data/municipalities.parquet' where geometry is not null""").fetchall()
        g = shapely.from_wkb([bytes(x[4]) for x in m])
        t = shapely.STRtree(g)
        pts = shapely.points(LON0+(c+.5)*DLON, LAT0+(r+.5)*DLAT)
        mi = np.full(len(pts), -1)
        q = t.query(pts, predicate='within'); mi[q[0]] = q[1]
        miss = np.where(mi < 0)[0]
        q = t.query_nearest(pts[miss]); mi[miss[q[0]]] = q[1]
        import pyarrow as pa, pyarrow.parquet as pq
        name = np.array([f'{x[1]}{x[2]}' if x[2] else f'{x[1]}{x[3]}' for x in m])
        pq.write_table(pa.table(dict(r=r, c=c, pop=k['pop'].astype(int), muni=name[mi])), p)
        print('cells', len(r), 'pop', k['pop'].sum(), 'outside', len(miss))
    return duckdb.connect().execute(f"select * from '{p}'").fetchnumpy()


class Dem:
    """地理院タイル z10 (約 120 m)。海は NaN。"""
    def __init__(self):
        self.g = [(z['origin'], z['dem']) for z in (np.load(REPO/f'tmp/.cache/watershed-japan/{n}_z10.npz')
                  for n in ('main_e', 'main_w', 'hokkaido', 'nansei'))]

    def __call__(self, lon, lat):
        n = 1024*256
        x = (lon+180)/360*n
        y = (1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n
        out = np.full(np.shape(x), np.nan)
        for o, d in self.g:
            for ox, oy in (o,):
                j = (x-ox*256).astype(int); i = (y-oy*256).astype(int)
                ok = (i >= 0) & (j >= 0) & (i < d.shape[0]) & (j < d.shape[1]) & np.isnan(out)
                out[ok] = d[i[ok], j[ok]]
        return out


MOVES = [(0, 1, []), (1, 0, []), (1, 1, []), (1, -1, []), (1, 2, [(0, 1), (1, 1)]), (2, 1, [(1, 0), (1, 1)]),
         (1, -2, [(0, -1), (1, -1)]), (2, -1, [(1, 0), (1, -1)])]


def measure(r, c, pop, dem=None):
    """1 つのかたまりを測る。"""
    lat = LAT0+(r+.5)*DLAT; lon = LON0+(c+.5)*DLON
    la = np.radians(np.average(lat))
    my = 111132.9-559.8*math.cos(2*la)+1.2*math.cos(4*la)
    mx = 111412.8*math.cos(la)-93.5*math.cos(3*la)
    y = lat*my; x = lon*mx
    ch, cw = DLAT*my, DLON*mx
    n = len(r); area = n*ch*cw
    r0, c0 = r.min()-2, c.min()-2
    idx = np.full((r.max()-r0+3, c.max()-c0+3), -1); idx[r-r0, c-c0] = np.arange(n)
    I, J, V = [], [], []
    for dr, dc, need in MOVES:
        t = idx[r-r0+dr, c-c0+dc]; ok = t >= 0
        for a, b in need: ok &= idx[r-r0+a, c-c0+b] >= 0
        I.append(np.where(ok)[0]); J.append(t[ok]); V.append(np.full(ok.sum(), math.hypot(dr*ch, dc*cw)))
    G = sparse.csr_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), shape=(n, n))
    if n <= 1500:
        D = dijkstra(G, directed=False); a, b = np.unravel_index(np.argmax(D), D.shape)
    else:                                         # 大きいかたまりは、端から端への往復をくり返す
        best = -1
        for s in {int(np.argmin(x)), int(np.argmax(x)), int(np.argmin(y)), int(np.argmax(y))}:
            for _ in range(4):
                d = dijkstra(G, directed=False, indices=s); t = int(np.argmax(d))
                if d[t] <= best: break
                best, a, b = d[t], s, t; s = t
    d, pr = dijkstra(G, directed=False, indices=a, return_predecessors=True)
    path = [b]
    while path[-1] != a: path.append(pr[path[-1]])
    path = np.array(path[::-1])
    L = d[b]+(ch+cw)/2
    px, py = x[path], y[path]
    if len(px) > 1:
        s = np.r_[0, np.cumsum(np.hypot(np.diff(px), np.diff(py)))]
        ss = np.arange(0, s[-1]+1, 50); qx = np.interp(ss, s, px); qy = np.interp(ss, s, py)
    else: ss = np.zeros(1); qx, qy = px, py
    dist, _ = cKDTree(np.c_[qx, qy]).query(np.c_[x, y])
    gx, gy = np.average(x, weights=None), np.average(y)
    inert = area*np.mean((x-gx)**2+(y-gy)**2)+area*(ch*ch+cw*cw)/12
    o = dict(n=n, pop=int(pop.sum()), area=area/1e6, L=L/1e3, W=area/L, ratio=L*L/area,
             W4=4*np.average(dist, weights=pop), round=area**2/(2*math.pi*inert),
             lon=float(np.average(lon, weights=pop)), lat=float(np.average(lat, weights=pop)),
             path_lon=qx/mx, path_lat=qy/my, r=r, c=c, p=pop, ends=((lon[a], lat[a]), (lon[b], lat[b])))
    if dem is not None and len(qx) > 3:
        k = 10                                    # 前後 500 m で向きを決める
        m = len(qx); i = np.arange(0, m, 5)
        tx = qx[np.minimum(i+k, m-1)]-qx[np.maximum(i-k, 0)]; ty = qy[np.minimum(i+k, m-1)]-qy[np.maximum(i-k, 0)]
        h = np.hypot(tx, ty)+1e-9; nx, ny = -ty/h, tx/h
        base = dem(qx[i]/mx, qy[i]/my); base = np.where(np.isnan(base), 0, base)
        st = np.arange(100, 1001, 100)
        res = []
        for sg in (1, -1):
            e = np.array([dem((qx[i]+sg*nx*q)/mx, (qy[i]+sg*ny*q)/my) for q in st])
            sea = np.isnan(e).sum(0) >= 3
            mt = np.nanmax(np.where(np.isnan(e), -99, e), axis=0) >= base+50
            res.append((sea, mt))
        (s1, m1), (s2, m2) = res
        o['f_sea'] = float(np.mean((s1 & m2) | (s2 & m1))); o['f_val'] = float(np.mean(m1 & m2 & ~s1 & ~s2))
        o['f_anysea'] = float(np.mean(s1 | s2))
        o['kind'] = '海ぞい' if o['f_sea'] >= .5 else '谷' if o['f_val'] >= .5 else 'そのほか'
    return o


def cellarea(r):
    la = np.radians(LAT0+(r+.5)*DLAT)
    return (111132.9-559.8*np.cos(2*la))*(111412.8*np.cos(la)-93.5*np.cos(3*la))*DLAT*DLON/1e6


def towns(d, dens, dem):
    k = d['pop']/cellarea(d['r']) >= dens
    r, c, p, m = d['r'][k], d['c'][k], d['pop'][k], d['muni'][k]
    g = np.zeros((r.max()+2, c.max()+2), bool); g[r, c] = True
    lab, _ = ndimage.label(g, np.ones((3, 3))); l = lab[r, c]; del lab, g
    tot = np.bincount(l, p); o = np.argsort(l, kind='stable'); cut = np.searchsorted(l[o], np.arange(len(tot)+1))
    out = []
    for t in np.where(tot >= 1000)[0]:
        i = o[cut[t]:cut[t+1]]
        x = measure(r[i], c[i], p[i], dem)
        u, inv = np.unique(m[i], return_inverse=True); s = np.bincount(inv, p[i]); q = np.argsort(-s)
        x['muni'] = [(str(u[j]), int(s[j])) for j in q if s[j] >= .02*tot[t]]
        out.append(x)
    return out


def cities(d, dem, dens=1000):
    k = d['pop']/cellarea(d['r']) >= dens
    r, c, p, m = d['r'][k], d['c'][k], d['pop'][k], d['muni'][k]
    u, inv = np.unique(m, return_inverse=True); allp = dict(zip(*[a for a in (u, np.bincount(inv, p))]))
    out = []
    for j, name in enumerate(u):
        i = np.where(inv == j)[0]
        g = np.zeros((np.ptp(r[i])+3, np.ptp(c[i])+3), bool); g[r[i]-r[i].min(), c[i]-c[i].min()] = True
        lab, _ = ndimage.label(g, np.ones((3, 3))); l = lab[r[i]-r[i].min(), c[i]-c[i].min()]
        b = np.argmax(np.bincount(l, p[i])); i = i[l == b]
        if p[i].sum() < 1000: continue
        x = measure(r[i], c[i], p[i], dem); x['muni'] = [(str(name), int(x['pop']))]; x['share'] = x['pop']/allp[name]
        out.append(x)
    return out


def save(ts, name):
    f = ['pop', 'area', 'L', 'W', 'ratio', 'W4', 'round', 'kind', 'f_sea', 'f_val', 'lon', 'lat']
    with open(OUT/name, 'w', newline='') as h:
        w = csv.writer(h); w.writerow(['muni']+f)
        for t in sorted(ts, key=lambda t: -t['ratio']):
            w.writerow(['、'.join(a for a, _ in t['muni'][:4])]+[round(t[k], 3) if isinstance(t.get(k), float) else t.get(k, '') for k in f])


if __name__ == '__main__':
    d = load_cells(); dem = Dem(); OUT.mkdir(exist_ok=True)
    for dens in (1000, 300, 2000, 4000):
        ts = towns(d, dens, dem); pickle.dump(ts, open(C/f'towns_d{dens}.pkl', 'wb'))
        print('density', dens, 'towns', len(ts), 'pop', sum(t['pop'] for t in ts), flush=True)
        if dens == 1000: save(ts, 'towns.csv')
    cs = cities(d, dem); pickle.dump(cs, open(C/'cities.pkl', 'wb')); save(cs, 'cities.csv'); print('cities', len(cs))
