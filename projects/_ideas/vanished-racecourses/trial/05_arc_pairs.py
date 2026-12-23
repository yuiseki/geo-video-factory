"""弧の一覧から、競馬場の角らしい「向かい合う 2 つの弧」を選び、既知の跡をどれだけ拾えるかを測る。

使い方: python3 05_arc_pairs.py <キャッシュのフォルダ>   入力: arcs.csv, sites.json
対の条件: 半径 70〜220 m、半径の比 1.6 以下、中心の距離 60〜650 m、2 つの弧が互いに外を向く (30 度以内)、
          ひと回りの長さ (2 πr + 2 × 中心の距離) が 700〜2000 m、弧の高さの差は見ない。
偶然の率: 既知の跡の位置を東西南北に 3 km ずらした 4 点で、同じ数え方をする。
"""
import sys, csv, json, math, numpy as np
from scipy.spatial import cKDTree
D = sys.argv[1]
A = [r for r in csv.DictReader(open(f'{D}/arcs.csv'))]
F = np.array([[float(r[k]) for k in ('lon', 'lat', 'r', 'sweep', 'err', 'mlon', 'mlat')] for r in A])
print('弧の総数', len(F))
k0 = math.cos(math.radians(36)); kk = np.cos(np.radians(F[:, 1]))
XY = np.column_stack([F[:, 0] * 111320 * k0, F[:, 1] * 110950])
S = [s for s in json.load(open(f'{D}/sites.json')) if s['poly']]
P = np.array([[s['lon'] * 111320 * k0, s['lat'] * 110950] for s in S])
def near(T, p, d): return np.array([len(x) > 0 for x in T.query_ball_point(p, d)])
def rate(T, name, d=350):
    off = np.mean([near(T, P + np.array(o), d).mean() for o in ((3000, 0), (-3000, 0), (0, 3000), (0, -3000))])
    print(f'{name}: 既知の跡 {len(P)} のうち {near(T, P, d).sum()} ({near(T, P, d).mean():.0%})、3 km ずらした所 {off:.0%}')
rate(cKDTree(XY), '弧が 1 つでもある')
g = np.nonzero((F[:, 2] >= 70) & (F[:, 2] <= 220))[0]; X = XY[g]; t = cKDTree(X)
dirv = np.arctan2((F[:, 6] - F[:, 1]) * 110950, (F[:, 5] - F[:, 0]) * 111320 * kk)
out = []
for a, b in t.query_pairs(650 * 1.05):
    i, j = g[a], g[b]; dx = (F[j, 0] - F[i, 0]) * 111320 * kk[i]; dy = (F[j, 1] - F[i, 1]) * 110950; d = math.hypot(dx, dy)
    if not 60 <= d <= 650: continue
    ri, rj = F[i, 2], F[j, 2]
    if max(ri, rj) / min(ri, rj) > 1.6: continue
    th = math.atan2(dy, dx); di = abs((dirv[i] - th + math.pi + math.pi) % (2 * math.pi) - math.pi); dj = abs((dirv[j] - th + math.pi) % (2 * math.pi) - math.pi)
    if di > math.radians(30) or dj > math.radians(30): continue
    L = math.pi * (ri + rj) + 2 * d
    if 700 <= L <= 2000: out.append(((F[i, 0] + F[j, 0]) / 2, (F[i, 1] + F[j, 1]) / 2, L, (F[i, 4] + F[j, 4]) / 2, ri, rj, d))
O = np.array(out); print('向かい合う対', len(O))
# 近い対は 1 か所にまとめる
q = np.column_stack([O[:, 0] * 111320 * k0, O[:, 1] * 110950]); used = np.zeros(len(O), bool); keep = []; T2 = cKDTree(q)
for i in np.argsort(O[:, 3]):
    if used[i]: continue
    keep.append(i); used[T2.query_ball_point(q[i], 400)] = True
K = O[keep]; Tk = cKDTree(q); print('まとめた候補', len(K)); rate(Tk, '向かい合う弧の対がある')
hit = near(Tk, P, 350); print('拾えた跡:', '、'.join(s['name'] for s, h in zip(S, hit) if h))
dd, _ = cKDTree(P).query(np.column_stack([K[:, 0] * 111320 * k0, K[:, 1] * 110950]))
np.savetxt(f'{D}/pairs.csv', np.column_stack([K, dd]), delimiter=',', header='lon,lat,lap,err,r1,r2,d,to_known', fmt='%.6f', comments='')
