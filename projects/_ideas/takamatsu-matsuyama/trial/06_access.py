"""四国の 4 つの県都と本州の都市の間の、直線距離と車の時間。橋がある今と、本四の橋を使わない場合を比べる。

再現の手順 (リポジトリの根で)
1. national-routes-in-order の trial/01_network.py の手順で、OSM の抽出 (2026-08) から道路とフェリーの網 net.pkl を作る
2. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 projects/_ideas/takamatsu-matsuyama/trial/06_access.py
速さは仮の値 (高速 80、国道 45、県道 40 から 30 km/h、フェリー 30 km/h と乗るたびに 1 時間)。
橋を使わない場合も、高速と航路は今のもの。昔の所要時間の再現ではなく、橋だけを消した比較。
今は宇野と高松の間に車を載せる船が無いので、昔の宇高航路より不利に出る。"""
import math, pickle
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
N = pickle.load(open("tmp/.cache/national-routes-in-order/net.pkl", "rb"))
pos, E = N["pos"], N["E"]; n = len(pos)
P = {"高松": (134.0466, 34.3428), "松山": (132.7657, 33.8392), "徳島": (134.5548, 34.0702), "高知": (133.5311, 33.5588),
     "岡山": (133.9196, 34.6551), "広島": (132.4553, 34.3853), "大阪": (135.5023, 34.6937), "神戸": (135.1955, 34.6901)}  # 市役所のおよその位置
def km(a, b):
    p, q = math.radians(a[1]), math.radians(b[1])
    h = math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(math.radians(b[0] - a[0]) / 2) ** 2
    return 12742 * math.asin(h ** .5)
u, v = E[:, 0].astype(int), E[:, 1].astype(int); f = E[:, 4] == 1; h = np.maximum(E[:, 3], 1e-6)
road = np.unique(np.r_[u[~f], v[~f]]); T = cKDTree(pos[road] * [91.3, 111.2])
# フェリーの端を 3 km 以内の道につなぐ
fe = np.setdiff1d(np.unique(np.r_[u[f], v[f]]), road); d, j = T.query(pos[fe] * [91.3, 111.2])
deg = np.bincount(np.r_[u, v], minlength=n); ok = (d < 3) & ((deg[fe] < 2) | (d < .7))
xu, xv, xh = fe[ok], road[j[ok]], d[ok] * 1.3 / 30
S = {k: road[T.query(np.array(p) * [91.3, 111.2])[1]] for k, p in P.items()}
# 橋: 海の上の線 (本州側と四国側を分ける折れ線) をまたぐ、フェリーでない辺
CUT = [((133.70, 34.41), (133.92, 34.41)), ((132.98, 34.115), (133.02, 34.13)), ((134.60, 34.235), (134.70, 34.235))]
def cross(a, b, c, d):
    s = lambda p, q, r: (q[..., 0] - p[..., 0]) * (r[..., 1] - p[..., 1]) - (q[..., 1] - p[..., 1]) * (r[..., 0] - p[..., 0])
    c, d = np.array(c), np.array(d); return (s(a, b, c) * s(a, b, d) < 0) & (s(c, d, a) * s(c, d, b) < 0)
def run(mask):
    a, b, w = np.r_[u[mask], xu], np.r_[v[mask], xv], np.r_[h[mask], xh]
    o = np.argsort(w, kind="stable"); k = np.minimum(a, b)[o].astype(np.int64) * n + np.maximum(a, b)[o]
    _, i = np.unique(k, return_index=True); o = o[i]; o = o[a[o] != b[o]]
    G = csr_matrix((np.r_[w[o], w[o]], (np.r_[a[o], b[o]], np.r_[b[o], a[o]])), (n, n))
    return {s: dijkstra(G, indices=S[s]) for s in ("高松", "松山", "徳島", "高知")}
now = run(np.ones(len(u), bool))
br = np.zeros(len(u), bool)
for c, d_ in CUT:
    x = cross(pos[u], pos[v], c, d_) & ~f; print("消した橋の辺", x.sum()); br |= x
old = run(~br)
hm = lambda x: "無" if not np.isfinite(x) else f"{int(x)}時間{int(x % 1 * 60):02d}分"
for s in now:
    for t in P:
        if t != s: print(s, t, f"直線 {km(P[s], P[t]):.0f} km  今 {hm(now[s][S[t]])}  橋なし {hm(old[s][S[t]])}")
