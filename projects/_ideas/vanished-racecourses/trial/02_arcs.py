"""日本中の道から、競馬場の角のような「丸い弧」を探す。

手順
1. 01_ways.py で OSM の道を平らな配列にしておく
2. python3 02_arcs.py <キャッシュのフォルダ>
   -> arcs.csv (弧の一覧。lon lat は円の中心、mlon mlat は弧の真ん中)

考え方: 道を 10 m おきに打ち直し、端の節で向きの差が 25 度より小さい道をつなぐ。
窓を動かして円を当て、半径 60〜320 m、当てはめのずれ 3.5 m 以下、
同じ向きに 100 度以上曲がり続ける所を拾う。
"""
import sys, math, numpy as np, csv
D = sys.argv[1]
M = np.fromfile(f'{D}/osm/m.i64', dtype='i8').reshape(-1, 7)
C = np.memmap(f'{D}/osm/c.f64', dtype='f8', mode='r').reshape(-1, 2)
print(len(M), len(C), flush=True)
STEP = 10.0; RMIN, RMAX = 60, 320; SWEEP = math.radians(100)

def xy(c, lat0):
    k = math.cos(math.radians(lat0))
    return np.column_stack([(c[:, 0]) * 111320 * k, c[:, 1] * 110950])

# 弧になりうるのは 50 m 以上の道。短い道も「つなぎ」には使う
# 環状交差点と、林道・山道・歩道 (9 footway, 10 path, 11 track, 12 cycleway) を外す
ok = (M[:, 6] % 2 == 0) & (M[:, 3] >= 2) & ~np.isin(M[:, 1], [9, 10, 11, 12])
idx = np.nonzero(ok)[0]
N = len(M)

def coords(i):
    o, n = M[i, 2], M[i, 3]
    return np.asarray(C[o:o + n])

# 端から外へ出る向き (頭 0、尻 1)
CC = np.asarray(C)
o, n = M[:, 2], M[:, 3]
def hd(p, q):
    k = np.cos(np.radians(CC[q, 1]))
    return np.arctan2(CC[q, 1] - CC[p, 1], (CC[q, 0] - CC[p, 0]) * k).astype('f4')
H = np.empty(2 * N, 'f4'); H[0::2] = hd(np.minimum(o + 1, o + n - 1), o); H[1::2] = hd(np.maximum(o + n - 2, o), o + n - 1)
E = np.empty(2 * N, 'i8'); E[0::2] = M[:, 4]; E[1::2] = M[:, 5]
E[~np.repeat(ok, 2)] = -1
order = np.argsort(E, kind='stable'); Es = E[order]
st = np.nonzero(np.r_[True, Es[1:] != Es[:-1]])[0]; en = np.r_[st[1:], len(Es)]
g = (en - st >= 2) & (en - st <= 6) & (Es[st] >= 0)
nxt = np.full(2 * N, -1, 'i4')
for s0, e0 in zip(st[g].tolist(), en[g].tolist()):
    L = order[s0:e0].tolist(); h = [float(H[x]) for x in L]; cand = []
    for a in range(len(L)):
        for b in range(a + 1, len(L)):
            if L[a] >> 1 == L[b] >> 1: continue
            d = abs((h[a] - h[b]) % (2 * math.pi) - math.pi)
            if d < 0.436: cand.append((d, a, b))
    used = set()
    for d, a, b in sorted(cand):
        if a in used or b in used: continue
        used |= {a, b}; nxt[L[a]] = L[b]; nxt[L[b]] = L[a]
del E, Es, order, st, en, H
print('joined', int((nxt >= 0).sum()) // 2, flush=True)

def analyse(P, lat0, wid, kinds, out):
    d = np.hypot(*np.diff(P, axis=0).T); s = np.r_[0, np.cumsum(d)]
    if s[-1] < RMIN * SWEEP: return
    n = int(s[-1] / STEP) + 1
    if n < 9: return
    if n > 20000: return
    t = np.linspace(0, s[-1], n); Q = np.column_stack([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])])
    # 60 m 離れた弦の向きの変わり方
    w = 6
    if n < 2 * w + 3: return
    v = Q[w:] - Q[:-w]; a = np.unwrap(np.arctan2(v[:, 1], v[:, 0]))
    k = (a[w:] - a[:-w]) / (w * STEP)      # 1/m
    for sg in (1, -1):
        g = (k * sg > 1 / (RMAX * 1.25)) & (k * sg < 1 / (RMIN * .75))
        j = 0
        while j < len(g):
            if not g[j]: j += 1; continue
            e = j
            while e < len(g) and g[e]: e += 1
            seg = Q[max(0, j + w // 2):min(n, e + w + w // 2 + 1)]
            turn = abs(k[j:e].sum()) * STEP; j = e
            if turn < SWEEP * .8: continue          # 合計で曲がった角が足りない所は当てはめない
            fit(seg, lat0, wid, kinds, sg, out)

def circ(S):
    m = S.mean(0); X = S - m; x, y = X[:, 0], X[:, 1]; z = x * x + y * y; zz = z - z.mean()
    a, b, d = x @ x, x @ y, y @ y; p, q = x @ zz / 2, y @ zz / 2; D0 = a * d - b * b or 1e-9
    c = np.array([(d * p - b * q) / D0, (a * q - b * p) / D0]); r = math.sqrt(z.mean() + c @ c)
    return c + m, r, np.abs(np.hypot(*(S - m - c[:2]).T) - r)

def fit(S, lat0, wid, kinds, sg, out):
    best = None
    L = len(S)
    # 両端を少しずつ削って、ずれが小さく長い弧を選ぶ
    for cut in range(0, max(1, L // 2), 2):
        for a in range(0, cut + 1, 2):
            T = S[a:L - (cut - a)]
            if len(T) < 9: continue
            c, r, e = circ(T)
            if e.max() > 7 or e.mean() > 3.5: continue
            sw = (len(T) - 1) * STEP / r
            if RMIN <= r <= RMAX and sw >= SWEEP and (best is None or sw > best[2]): best = (c, r, sw, e.mean(), T[len(T) // 2])
        if best: break
    if best:
        c, r, sw, e, m = best; k = math.cos(math.radians(lat0))
        out.append((c[0] / 111320 / k, c[1] / 110950, r, math.degrees(sw), e, wid, kinds, m[0] / 111320 / k, m[1] / 110950))

out = []; seen = np.zeros(N, bool); cnt = 0
for i in idx.tolist():
    if seen[i]: continue
    chain = [(i, False)]; seen[i] = True
    for direction in (1, 0):
        cur = 2 * i + direction; acc = []
        while nxt[cur] >= 0 and len(acc) < 400:
            x = int(nxt[cur]); j, e = x >> 1, x & 1
            if seen[j]: break
            seen[j] = True; acc.append((j, e)); cur = 2 * j + 1 - e
        if direction == 1: chain += [(j, e == 1) for j, e in acc]
        else: chain = [(j, e == 0) for j, e in acc][::-1] + chain
    parts = []
    for j, rev in chain:
        c = coords(j); parts.append(c[::-1] if rev else c)
    P = np.vstack(parts)
    lat0 = P[0, 1]
    q = xy(P, lat0); keep = np.r_[True, np.hypot(*np.diff(q, axis=0).T) > .05]; q = q[keep]
    if len(q) < 4: continue
    analyse(q, lat0, int(M[i, 0]), '|'.join(map(str, sorted({int(M[j, 1]) for j, _ in chain}))), out)
    cnt += 1
    if cnt % 200000 == 0: print(cnt, len(out), flush=True)
with open(f'{D}/arcs.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow('lon lat r sweep err way kinds mlon mlat'.split())
    for o in out: w.writerow([f'{o[0]:.6f}', f'{o[1]:.6f}', f'{o[2]:.1f}', f'{o[3]:.0f}', f'{o[4]:.2f}', o[5], o[6], f'{o[7]:.6f}', f'{o[8]:.6f}'])
print('arcs', len(out))
