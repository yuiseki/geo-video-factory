"""道の無い組の、道の終わりどうしの車の回り道と、栃木と埼玉の境の「切れ端」を測る。
使い方: python3 06_detours.py OUT   (02 のあと。5 GB の上限で動く。numpy、scipy、shapely)
道は段階 1 (舗装の一般の道)。時間は見ず、道のりの最短。一方通行、冬の通行止め、マイカー規制は見ない。
「自家用車で入れる終点」は、段階 1 の網のうち、与えた点に最も近い頂点 (離れた距離も出す)。"""
import pickle
import sys

import numpy as np
import shapely
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra

OUT = sys.argv[1]
ld = lambda k: np.load(f"{OUT}/r_{k}.npy", mmap_mode="r")
x, y, c, lv, wid, n = map(ld, "xyclwn")
way = np.repeat(np.arange(len(c), dtype="int32"), c)


def net(box, L):
    a, b, cc, d = box
    m = np.flatnonzero((x > a * 1e7) & (x < cc * 1e7) & (y > b * 1e7) & (y < d * 1e7) & (lv[way] <= L))
    X, Y, N, W = x[m] / 1e7, y[m] / 1e7, n[m], way[m]
    u, i = np.unique(N, return_inverse=True)
    ok = np.flatnonzero((np.diff(m) == 1) & (np.diff(W) == 0))
    s = np.hypot((X[ok + 1] - X[ok]) * 111320 * np.cos(np.radians(Y[ok])), (Y[ok + 1] - Y[ok]) * 110950) + .01
    G = coo_matrix((s, (i[ok], i[ok + 1])), shape=(len(u), len(u))).tocsr()
    px = np.zeros((len(u), 2))
    px[i, 0], px[i, 1] = X, Y
    return G, px, W[ok], i[ok], s


def near(px, comp, q):
    d = np.hypot((px[:, 0] - q[1]) * 111320 * np.cos(np.radians(q[0])), (px[:, 1] - q[0]) * 110950)
    d[comp != np.bincount(comp).argmax()] = 9e9
    return d.argmin(), d.min()


G, px, _, _, _ = net((136.3, 34.9, 140.6, 38.0), 1)
G.data = np.where(G.data > 0, G.data, .01)
_, comp = connected_components(G, directed=False)
print("網の頂点", G.shape[0])
P = {"立山駅 (富山)": (36.5836, 137.4448), "扇沢 (長野)": (36.5589, 137.7206),
     "大清水 (群馬)": (36.8712, 139.3047), "鳩待峠 (群馬)": (36.8904, 139.2165), "御池 (福島)": (36.9793, 139.3042),
     "中津川の奥 (埼玉)": (35.9880, 138.7560), "川上村梓山 (長野)": (35.9800, 138.6330),
     "富山県庁": (36.6953, 137.2113), "長野県庁": (36.6513, 138.1810), "福島県庁": (37.7503, 140.4676), "群馬県庁": (36.3907, 139.0604),
     "さいたま (埼玉県庁)": (35.8569, 139.6489), "宇都宮 (栃木県庁)": (36.5658, 139.8836),
     "道の駅かぞわたらせ (埼玉)": (36.2058, 139.6660), "栃木市藤岡 (栃木)": (36.2560, 139.6480)}
ix = {k: near(px, comp, q) for k, q in P.items()}
pairs = [("立山駅 (富山)", "扇沢 (長野)"), ("富山県庁", "長野県庁"), ("大清水 (群馬)", "御池 (福島)"), ("鳩待峠 (群馬)", "御池 (福島)"),
         ("中津川の奥 (埼玉)", "川上村梓山 (長野)"), ("道の駅かぞわたらせ (埼玉)", "栃木市藤岡 (栃木)")]
bd = pickle.load(open(OUT + "/borders.pkl", "rb"))["osm"]
for p in bd.values():
    shapely.prepare(p)
for a, b in pairs:
    (i, da), (j, db) = ix[a], ix[b]
    d, pr = dijkstra(G, directed=False, indices=i, return_predecessors=True)
    path = [j]
    while path[-1] != i:
        path.append(pr[path[-1]])
    q = px[path[::-1]]
    st = np.hypot(np.diff(q[:, 0]) * 111320 * np.cos(np.radians(q[:-1, 1])), np.diff(q[:, 1]) * 110950)
    per = {k: round(st[shapely.contains_xy(v, q[:-1, 0], q[:-1, 1])].sum() / 1000, 1) for k, v in bd.items()}
    s = np.hypot((px[i, 0] - px[j, 0]) * 111320 * np.cos(np.radians(px[i, 1])), (px[i, 1] - px[j, 1]) * 110950)
    print(a, "→", b, "道のり", round(d[j] / 1000, 1), "km 直線", round(s / 1000, 1), "km", {k: v for k, v in per.items() if v},
          "端のずれ m", int(da), int(db))
    if a in ("立山駅 (富山)", "鳩待峠 (群馬)", "大清水 (群馬)"):
        np.save(f"{OUT}/path_{'tateyama' if '立山' in a else 'hatomachi' if '鳩待' in a else 'oshimizu'}.npy", q)
del G, px

# 栃木と埼玉の境: 栃木県の中だけで、県道 9 号のまたぎにつながる道
print("== 栃木の切れ端")
for L in (1, 2, 3):
    G, px, W, i, s = net((139.55, 36.15, 139.80, 36.45), L)
    inT = shapely.contains_xy(bd["栃木県"], px[:, 0], px[:, 1])
    C = G.tocoo()
    m = inT[C.row] & inT[C.col]
    g = coo_matrix((C.data[m], (C.row[m], C.col[m])), shape=C.shape)
    _, comp = connected_components(g, directed=False)
    d = np.hypot((px[:, 0] - 139.66766) * 89800, (px[:, 1] - 36.20673) * 110950) + (~inT) * 1e9
    k = d.argmin()
    core = np.bincount(comp[C.row[m]]).argmax()
    tot = C.data[m][comp[C.row[m]] == comp[k]].sum() / 1000
    cells = px[comp == comp[k]]
    print("段階", L, "またぎの隣の頂点", px[k], int(d[k]), "m、つながる道の長さ", round(tot, 2), "km、栃木の本体とつながる", comp[k] == core,
          "範囲", cells.min(0), cells.max(0))
    if comp[k] == core:
        far = np.hypot((px[:, 0] - 139.6480) * 89800, (px[:, 1] - 36.2560) * 110950) + (comp != core) * 1e9
        dd, pr = dijkstra(g, directed=False, indices=k, return_predecessors=True)
        j = far.argmin()
        path = [j]
        while path[-1] != k:
            path.append(pr[path[-1]])
        e = {}
        for a, b, w in zip(i, np.r_[i[1:], 0], W):
            e[a, b] = e[b, a] = int(wid[w])
        ws = []
        for a, b in zip(path, path[1:]):
            w = e.get((a, b))
            if w and (not ws or ws[-1] != w):
                ws.append(w)
        print("  栃木の中だけで通る道のり", round(dd[j] / 1000, 1), "km、道の番号", ws[::-1])
        open(OUT + "/tochigi_ways.txt", "w").write("\n".join(f"w{w}" for w in ws))
