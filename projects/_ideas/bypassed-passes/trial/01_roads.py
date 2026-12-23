"""国道のトンネル (100 m 以上) と、その 8 km まわりの道の網を切り出す。手順は rules.py の冒頭。"""
import pickle
from collections import defaultdict
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
C = REPO / 'tmp/.cache/bypassed-passes'
R = REPO / 'tmp/.cache/roadless-prefecture-borders'
CELL = 0.02     # 約 2 km

nat = pickle.load(open(REPO / 'tmp/.cache/narrow-national-routes/osm.pkl', 'rb'))
NW = {}
for i, refs, t, xy in nat:
    keep = {k: t[k] for k in ('highway', 'name', 'tunnel', 'tunnel:name', 'bridge', 'ref', 'nat_name', 'official_name', 'oneway', 'motorroad', 'operator') if k in t}
    NW[i] = (refs, keep)


def km(xy):
    a = np.array(xy)
    d = np.diff(a, axis=0) * [111.32 * np.cos(np.radians(a[0, 1])), 110.95]
    return float(np.hypot(*d.T).sum())


tun = [(i, refs, NW[i][1], km(xy), xy[0], xy[-1], xy[len(xy) // 2]) for i, refs, t, xy in nat
       if t.get('tunnel') in ('yes', 'building_passage', 'avalanche_protector') and len(xy) > 1]
pickle.dump(tun, open(C / 'nat_tunnels.pkl', 'wb'))
big = [t for t in tun if t[3] >= 0.05]
print('国道の線', len(nat), 'トンネルの線', len(tun), '50 m 以上', len(big))
mask = np.zeros((1200, 1500), bool)     # 緯度 23〜47、経度 122〜152
for t in big:
    for p in t[4:7]:
        a, b = int((p[1] - 23) / CELL), int((p[0] - 122) / CELL)
        mask[max(0, a - 4):a + 5, max(0, b - 5):b + 6] = True
c = np.load(R / 'r_c.npy').astype('int64')
l = np.load(R / 'r_l.npy')
w = np.load(R / 'r_w.npy')
off = np.concatenate([[0], np.cumsum(c)])
X, Y, N = (np.load(R / f'r_{k}.npy', mmap_mode='r') for k in 'xyn')
hit = np.zeros(len(c), bool)
for s in range(0, len(c), 500000):
    e = min(len(c), s + 500000)
    x, y = np.asarray(X[off[s]:off[e]]) / 1e7, np.asarray(Y[off[s]:off[e]]) / 1e7
    a = np.clip(((y - 23) / CELL).astype(int), 0, 1199)
    b = np.clip(((x - 122) / CELL).astype(int), 0, 1499)
    m = np.concatenate([[0], np.cumsum(mask[a, b])])
    o = off[s:e + 1] - off[s]
    hit[s:e] = (m[o[1:]] - m[o[:-1]]) > 0
hit &= (l >= 1) & (c >= 2)
idx = np.flatnonzero(hit)
print('切り出した線', len(idx), '段階ごと', np.bincount(l[idx]))
sel = np.concatenate([np.arange(off[i], off[i + 1]) for i in idx])
np.savez(C / 'net.npz', w=w[idx], l=l[idx], c=c[idx], x=X[sel], y=Y[sel], n=N[sel])
pickle.dump(NW, open(C / 'nat_ways.pkl', 'wb'))
print('頂点', len(sel))
