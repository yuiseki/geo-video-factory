"""いまも、車の道が届いていない駅と集落を、OSM の道の網で数える。
手順
1. projects/_ideas/remotest-settlement/trial の 01 と 02 と 03 で、mesh.npz (2020 年国勢調査の 250 m のマス) と net.npz (公道の網) を作る。
2. osmium tags-filter japan.osm.pbf n/railway=station,halt で駅を抜き、osmium export で tmp/.cache/last-towns-without-roads/osm/st.geojsonl にする。
3. systemd-run ... python3 03_unreached.py
道の網には、林道 (track)、敷地の中の道 (service)、歩く道 (path) は入れていない。だから「離れている」は候補で、車が行けない証明ではない。
人のいるマスは、10 人未満のかたまりの名も位置も出さない (数だけ)。"""
import json, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
R = 'tmp/.cache/remotest-settlement/'; C = 'tmp/.cache/last-towns-without-roads/'
n = np.load(R + 'net.npz'); u, v, la, lo = n['u'], n['v'], n['lat'], n['lon']
N = len(la); k, lab = connected_components(coo_matrix((np.ones(len(u), np.int8), (u, v)), shape=(N, N)), False)
size = np.bincount(lab); big = np.argsort(size)[::-1][:8]
def xyz(a, o):
    a, o = np.radians(a), np.radians(o); return 6371008.8 * np.c_[np.cos(a)*np.cos(o), np.cos(a)*np.sin(o), np.sin(a)]
print('網のかたまり', k, [(int(size[b]), round(float(la[lab == b].mean()), 2), round(float(lo[lab == b].mean()), 2)) for b in big])
ok = size[lab] >= 20000; T = cKDTree(xyz(la[ok], lo[ok]))
S = [json.loads(l) for l in open(C + 'osm/st.geojsonl')]
S = [(f['properties'].get('name', ''), f['properties'].get('operator', ''), f['properties'].get('station', ''), *f['geometry']['coordinates'][::-1]) for f in S]
P = np.array([s[3:] for s in S]); d, _ = T.query(xyz(P[:, 0], P[:, 1]))
print('駅', len(S)); main = lambda a, o: (a > 30.9) and not (a < 34.2 and o > 138.9)
for i in np.argsort(-d)[:70]:
    if main(*P[i]): print(round(d[i]), S[i][0], S[i][1], S[i][2], P[i].round(4).tolist())
z = np.load(R + 'mesh.npz'); lab1, p, mla, mlo, mainl, muni = z['lab_1000'], z['p'], z['lat'], z['lon'], z['main'], z['muni']
dm, _ = T.query(xyz(mla, mlo)); pop = np.bincount(lab1, p)
near = np.full(len(pop), 1e9); np.minimum.at(near, lab1, dm); m = np.zeros(len(pop), bool); m[lab1[mainl]] = True
print('本土の人のかたまり', int(m.sum()))
for t in (500, 1000, 2000, 3000):
    q = m & (near > t); print('大きな道の網から', t, 'm より遠い: ', int(q.sum()), 'うち 10 人以上', int((q & (pop >= 10)).sum()))
for q in np.where(m & (near > 500) & (pop >= 10))[0]:
    i = np.where(lab1 == q)[0]; print(' ', muni[i[0]], int(pop[q]), '人', round(near[q]), 'm', '(位置は伏せる)')
# 林道と敷地の中の道 (osmium tags-filter w/highway=service,track で抜いた small.osm.pbf) までの近さ
import subprocess, re
rn = re.compile(rb'x([-\d.]+) y([-\d.]+)')
Q = [i for i in range(len(S)) if d[i] > 300 and main(*P[i])]
cell = [np.where(lab1 == q)[0] for q in np.where(m & (near > 500) & (pop >= 10))[0]]
Y = np.r_[P[Q], np.concatenate([np.c_[mla[i], mlo[i]] for i in cell])]
want = {(int(a*20)+x, int(o*20)+y) for a, o in Y for x in (-1, 0, 1) for y in (-1, 0, 1)}
pts = []; pr = subprocess.Popen(['osmium', 'cat', '-t', 'node', '-f', 'opl,add_metadata=false', '-o', '-', C + 'osm/small.osm.pbf'], stdout=subprocess.PIPE)
for l in pr.stdout:
    g = rn.search(l)
    if g:
        o, a = float(g[1]), float(g[2])
        if (int(a*20), int(o*20)) in want: pts.append((a, o))
A = np.array(pts); T2 = cKDTree(xyz(A[:, 0], A[:, 1])); print('林道と敷地の道の点', len(A))
for i in Q:
    print(S[i][0], '公道まで', round(d[i]), 'm 林道か敷地の道まで', round(T2.query(xyz(*P[i][None].T))[0][0]), 'm')
for i in cell: print(muni[i[0]], int(p[i].sum()), '人 林道か敷地の道まで', round(T2.query(xyz(mla[i], mlo[i]))[0].min()), 'm')
