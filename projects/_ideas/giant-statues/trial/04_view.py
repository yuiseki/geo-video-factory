"""40 m 以上の像 11 体の頭の先が、どの 250 m 人口メッシュの中心から見えるかを計算する。建物と木は入れない。
使い方 (リポジトリの一番上で、systemd-run の上限を付けて。先に 01_fetch_dem.py 11 100):
  python3 -I projects/_ideas/giant-statues/trial/04_view.py --mesh <T001102.parquet> --muni <municipalities.parquet>
方法: 標高は地理院 dem_png のズーム 11 (約 60 m の粗さ)。目の高さ 1.5 m、地球の半径を 7/6 倍、半径 100 km まで。断面は 60 m ごと。
像から 300 m 以内と、見る人から 150 m 以内の地形は、さえぎる物に数えない。人口は 2020 年の国勢調査。
うさみ大観音 (高さに疑い) と七ツ釜聖観音 (場所が 1 km ほど不確か) は入れない。小豆島は高さ 50、68、100 m の 3 通り。
見かけの角度は、像の台座からの高さ ÷ 距離。0.1 度は先に決めた線、0.5 度 (月の見かけの大きさ) は計算のあとで足した線。"""
import argparse, csv, json, math, sys
from pathlib import Path
import duckdb, numba as nb, numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from dem import Dem
REPO = Path(__file__).resolve().parents[4]; OUT = REPO / 'tmp/.cache/giant-statues'
ap = argparse.ArgumentParser(); ap.add_argument('--mesh', required=True); ap.add_argument('--muni', required=True); a = ap.parse_args()
nb.set_num_threads(3); Z = 11; RE = 6371000 * 7 / 6; RAD = 100000.
@nb.njit(fastmath=True)
def height(g, x0, y0, lon, lat):
    n = 2.0 ** Z
    px = ((lon + 180) / 360 * n - x0) * 256 - .5; py = ((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n - y0) * 256 - .5
    i = int(px); j = int(py)
    if i < 0 or j < 0 or i >= g.shape[1] - 1 or j >= g.shape[0] - 1: return 0.
    u = px - i; v = py - j
    return (g[j, i] * (1 - u) + g[j, i + 1] * u) * (1 - v) + (g[j + 1, i] * (1 - u) + g[j + 1, i + 1] * u) * v
@nb.njit(parallel=True)
def look(g, x0, y0, lo0, la0, top, lo, la, eye):
    N = lo.size; dist = np.zeros(N); need = np.zeros(N); c0 = math.cos(math.radians(la0))
    p1 = math.radians(la0); l1 = math.radians(lo0)
    for i in nb.prange(N):
        p2 = math.radians(la[i]); l2 = math.radians(lo[i])
        s = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin((l2 - l1) / 2) ** 2
        c = 2 * math.asin(math.sqrt(s)); D = c * 6371000; dist[i] = D
        if D < 500: need[i] = 0; continue
        e = height(g, x0, y0, lo[i], la[i]) + eye; S = math.sin(c); m = -1e9
        d = 150.
        while d < D - 300:
            t = d / D; A = math.sin((1 - t) * c) / S; B = math.sin(t * c) / S
            x = A * math.cos(p2) * math.cos(l2) + B * math.cos(p1) * math.cos(l1)
            y = A * math.cos(p2) * math.sin(l2) + B * math.cos(p1) * math.sin(l1); z = A * math.sin(p2) + B * math.sin(p1)
            h = height(g, x0, y0, math.degrees(math.atan2(y, x)), math.degrees(math.atan2(z, math.sqrt(x * x + y * y)))) - d * d / (2 * RE)
            q = (h - e) / d
            if q > m: m = q
            d += 60.
        need[i] = e + m * D + D * D / (2 * RE)   # 見えるために要る頭の先の海抜 m
    return dist, need
con = duckdb.connect(); con.execute("set memory_limit='2GB'; set threads=2; load spatial")
con.execute(f"""create table m as with t as (select KEY_CODE k, sum(try_cast(T001102001 as bigint)) p from '{a.mesh}' where length(KEY_CODE)=10 and try_cast(T001102001 as bigint)>0 group by 1),
 u as (select k, p, cast(k[1:2] as int) a1, cast(k[3:4] as int) a2, cast(k[5:5] as int) b1, cast(k[6:6] as int) b2, cast(k[7:7] as int) c1, cast(k[8:8] as int) c2, cast(k[9:9] as int)-1 q, cast(k[10:10] as int)-1 r from t)
 select k, a2+100+b2/8+c2/80+(q%2)/160+(r%2)/320+1/640 lo, a1/1.5+b1/12+c1/120+(q//2)/240+(r//2)/480+1/960 la, p from u""")
print('人口', con.execute('select sum(p) from m').fetchone()[0])
S = {r['key']: r for r in csv.DictReader(open(Path(__file__).parent / 'statues.csv'))}
CASE = [(k, float(S[k]['total_m'])) for k in S if float(S[k]['total_m']) >= 40 and k not in ('usami', 'saikai', 'shodo')] + [('shodo', 50.), ('shodo', 68.), ('shodo', 100.)]
D = Dem(Z); n = 2 ** Z; res = []; union = {}
for k, H in CASE:
    lo0, la0 = float(S[k]['lon']), float(S[k]['lat']); dy = RAD / 111000; dx = RAD / (111320 * math.cos(math.radians(la0 + dy)))
    q = con.execute(f"select * from m where lo between {lo0-dx} and {lo0+dx} and la between {la0-dy} and {la0+dy}").df()
    x0 = int((lo0 - dx + 180) / 360 * n); x1 = int((lo0 + dx + 180) / 360 * n)
    Y = lambda v: int((1 - math.asinh(math.tan(math.radians(v))) / math.pi) / 2 * n)
    y0, y1 = Y(la0 + dy), Y(la0 - dy); D.t.clear()
    g = np.block([[D.tile(x, y) for x in range(x0, x1 + 1)] for y in range(y0, y1 + 1)])
    ground = float(height(g, x0, y0, lo0, la0)); top = ground + H
    d, need = look(g, x0, y0, lo0, la0, top, q.lo.to_numpy(float), q.la.to_numpy(float), 1.5)
    q['d'] = d / 1000; q['ang'] = np.degrees(np.arctan(H / np.maximum(d, 1))); q['need'] = need; v = q[(d <= RAD) & (need <= top)].copy()
    con.register('v', v)
    mu = con.execute(f"""select mu.pref||mu.city n, sum(v.p) s, max(v.d) from v join '{a.muni}' mu on v.lo between mu.bbox.xmin and mu.bbox.xmax and v.la between mu.bbox.ymin and mu.bbox.ymax and st_contains(mu.geometry, st_point(v.lo, v.la)) where mu.ward is null group by 1 order by 2 desc limit 6""").fetchall()
    far = v.sort_values('d').iloc[-1]; P = lambda s: int(s.p.sum())
    f = con.execute(f"""select mu.pref||mu.city from '{a.muni}' mu where {far.lo} between mu.bbox.xmin and mu.bbox.xmax and {far.la} between mu.bbox.ymin and mu.bbox.ymax and st_contains(mu.geometry, st_point({far.lo}, {far.la})) and mu.ward is null""").fetchall()
    top_p = float(np.interp(.99, np.cumsum(v.sort_values('d').p) / v.p.sum(), v.sort_values('d').d))
    r = dict(key=k, name=S[k]['name'], H=H, ground=round(ground, 1), pop=P(v), pop01=P(v[v.ang >= .1]), pop05=P(v[v.ang >= .5]), within10=P(v[v.d <= 10]), all10=P(q[q.d <= 10]), far=round(far.d, 1), far_at=f[0][0] if f else '', far01=round(v[v.ang >= .1].d.max(), 1), p99=round(top_p, 1), muni=[(x, int(y), round(z, 1)) for x, y, z in mu])
    res.append(r); print(r, flush=True)
    if not (k == 'shodo' and H != 50):
        for kk, p, an in zip(v.k, v.p, v.ang): union[kk] = (p, max(an, union.get(kk, (0, 0))[1]))
    v.to_parquet(OUT / f'view_{k}_{int(H)}.parquet'); 
print('11体のどれかが見える', sum(p for p, _ in union.values()), '0.1度以上', sum(p for p, x in union.values() if x >= .1), '0.5度以上', sum(p for p, x in union.values() if x >= .5))
print('足りないタイル', len(D.missing)); json.dump(res, open(OUT / 'view.json', 'w'), ensure_ascii=False)
