"""消えた競馬場の走路の曲線が、いまの道にどれだけ残るかを測る。

使い方: python3 03_match_known.py <キャッシュのフォルダ>
入力: sites.json (場所と走路の形の手がかり)、osm/ (01 の出力)
方法: 走路の線を 10 m おきの点にし、曲がっている所 (半径 60〜400 m) だけを使う。
      各点から 18 m 以内に、向きの差が 15 度以内の道があれば「残る」と数える。
      線の引き方のずれを吸収するため、上下左右に 24 m まで 8 m 刻みで動かして一番よい所を取る。
対照: 同じ形を 500〜900 m 離れた 12 か所に置いて、同じ測り方をする (偶然の一致の率)。
"""
import sys, json, math, numpy as np
from scipy.spatial import cKDTree
D = sys.argv[1]
S = [s for s in json.load(open(f'{D}/sites.json')) if s['poly'] and len(s['poly']) >= 8]
M = np.fromfile(f'{D}/osm/m.i64', dtype='i8').reshape(-1, 7)
C = np.memmap(f'{D}/osm/c.f64', dtype='f8', mode='r').reshape(-1, 2)
mid = np.asarray(C[M[:, 2] + M[:, 3] // 2])
def dens(q, st):
    d = np.hypot(*np.diff(q, axis=0).T); s = np.r_[0, np.cumsum(d)]
    n = max(2, int(s[-1] / st) + 1); t = np.linspace(0, s[-1], n)
    return np.column_stack([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])])
rng = np.random.default_rng(1); R = []
for s in S:
    la, lo = s['lat'], s['lon']; k = 111320 * math.cos(math.radians(la))
    f = lambda c: np.column_stack([(c[:, 0] - lo) * k, (c[:, 1] - la) * 110950])
    near = np.nonzero((abs(mid[:, 0] - lo) * k < 2500) & (abs(mid[:, 1] - la) * 110950 < 2500))[0]
    pt, an = [], []
    for i in near:
        o, n = M[i, 2], M[i, 3]
        q = f(np.asarray(C[o:o + n]))
        for a, b in zip(q[:-1], q[1:]):
            L = math.hypot(*(b - a))
            if L < .5: continue
            m = max(1, int(L / 5)); t = (np.arange(m) + .5) / m
            pt.append(a + t[:, None] * (b - a)); an.append(np.full(m, math.atan2(b[1] - a[1], b[0] - a[0])))
    if not pt: continue
    pt = np.vstack(pt); an = np.concatenate(an); T = cKDTree(pt)
    q = f(np.array(s['poly'])); q = np.vstack([q, q[:1]]) if (q[0] != q[-1]).any() else q
    P = dens(q, 10)[:-1]; per = 10 * len(P)
    v = np.roll(P, -4, 0) - np.roll(P, 4, 0); h = np.arctan2(v[:, 1], v[:, 0])
    dh = abs((np.roll(h, -4) - np.roll(h, 4) + math.pi) % (2 * math.pi) - math.pi) / 80
    cv = dh > 1 / 400
    P, h = P[cv], h[cv]
    if len(P) < 15: continue
    def score(off):
        ix = T.query_ball_point(P + off, 18); r = np.zeros(len(P), bool)
        for j, L in enumerate(ix):
            if L: r[j] = (abs((an[L] - h[j] + math.pi / 2) % math.pi - math.pi / 2) < .262).any()
        return r
    G = [(x, y) for x in range(-24, 25, 8) for y in range(-24, 25, 8)]
    best = max((score(np.array(g)) for g in G), key=lambda r: r.sum())
    ct = []
    for _ in range(12):
        a = rng.uniform(0, 2 * math.pi); d = rng.uniform(500, 900); o0 = d * np.array([math.cos(a), math.sin(a)])
        ct.append(max(score(o0 + np.array(g)).mean() for g in G[::3]))
    # 一番長く続く一致
    run = m = 0
    for x in np.r_[best, best]:
        run = run + 1 if x else 0; m = max(m, run)
    R.append(dict(pref=s['pref'], name=s['name'], lat=round(la, 5), lon=round(lo, 5), per=per, curve=len(P) * 10, hit=round(best.mean(), 2), run=min(m, len(P)) * 10, ctrl=round(float(np.mean(ct)), 2), ctrlmax=round(float(np.max(ct)), 2)))
json.dump(R, open(f'{D}/match.json', 'w'), ensure_ascii=False, indent=0)
R.sort(key=lambda r: -(r['hit']))
for r in R: print(*r.values())
