"""古代の駅を順に結んだ直線の長さと、いまの道 (高速道路を除く) の最短の長さを、同じ両端で比べる。

駅の間は直線で測るので、古代の道の長さの下限。いまの道は網の最短。下限のほうが長ければ、古代の道は確かに長い。
  python3 projects/_ideas/ancient-straight-roads/trial/03_detour.py   (02 のあと。systemd-run で囲む)
道路の網: farthest-from-expressway の 01_network.py が OSM 2026-08-31 から作った net.pkl (都道府県道と主な市町村道まで)
出力: research/detours.csv、research/ancient_only.csv
"""
import pickle, numpy as np, pandas as pd
from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import dijkstra; from scipy.spatial import cKDTree
P = "projects/_ideas/ancient-straight-roads/"
def xyz(lo, la): lo, la = np.radians(lo), np.radians(la); return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)] * 6371.0
N = pickle.load(open("tmp/.cache/farthest-from-expressway/net.pkl", "rb")); E = N["E"]; E = E[(E.kind != 0) & ~E.mr]; X = N["pos"]; n = len(X)
E = E.groupby(["u", "v"], as_index=False).km.min(); W = csr_matrix((E.km, (E.u, E.v)), (n, n)); used = np.unique(np.r_[E.u, E.v])
from scipy.sparse.csgraph import connected_components
cc = connected_components(W, False)[1]; big = np.bincount(cc)[cc] > 2000; used = used[big[used]]; KT = cKDTree(xyz(*X[used].T))
s = pd.read_csv(P + "research/stations.csv"); out = []
for r, g in s[s.道筋.notna() & (s.確かさ != "C")].groupby("道筋", sort=False):
    g = g.sort_values("順"); x = xyz(g.経度.values, g.緯度.values); v = used[KT.query(x)[1]]; D = dijkstra(W, False, v, limit=900)[:, v]
    leg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(x, axis=0), axis=1))]
    for i in range(len(g)):
        for j in range(i + 2, len(g)):
            st = np.linalg.norm(x[i] - x[j])
            if 30 <= st <= 250 and np.isfinite(D[i, j]): out.append((r, g.国.iloc[i] + g.駅.iloc[i], g.国.iloc[j] + g.駅.iloc[j], j - i, st, leg[j] - leg[i], D[i, j], i, j))
d = pd.DataFrame(out, columns="道筋 始 終 駅間の数 直線km 古代の下限km いまの道km i j".split()); d["古代/直線"] = d.古代の下限km / d.直線km; d["いま/直線"] = d.いまの道km / d.直線km; d["古代/いま"] = d.古代の下限km / d.いまの道km
def top(key):
    keep = []
    for _, q in d.sort_values(key, ascending=False).iterrows():
        if not any(k.道筋 == q.道筋 and min(k.j, q.j) - max(k.i, q.i) > 0 for k in keep): keep.append(q)
        if len(keep) == 14: break
    return pd.DataFrame(keep)
pd.set_option("display.width", 220); a = top("古代/いま"); print(a.round(2).to_string()); print(top("古代/直線").round(2).to_string()); a.round(3).to_csv(P + "research/detours.csv", index=False)
for r, g in d.groupby("道筋"):
    q = g.loc[g.直線km.idxmax()]; print(r, q.始, q.終, q.直線km.round(), "古代の下限", q.古代の下限km.round(), "いま", q.いまの道km.round())
# 江戸の街道から離れている駅だけを見る (結果を見たあとに足した確認。武部 1985 の主張は、街道と分かれた区間の話だから)
q = pd.read_csv(P + "research/distances.csv"); q = q[(q.確かさ != "C") & q.道筋.notna()]; w = pd.read_csv(P + "research/overlap.csv")
for t in (2, 3, 5):
    o = q[q.江戸の街道km > t]; print("江戸の街道から", t, "km より遠い駅", len(o), "高速2km以内", (o.高速道路km <= 2).mean().round(3), "国道", (o["国道1〜58号km"] <= 2).mean().round(3), "在来線", (o.在来線km <= 2).mean().round(3), "新幹線", (o.新幹線km <= 2).mean().round(3))
    p = q[q.高速道路km > t]; print("  高速から遠い駅", len(p), "街道2km以内", (p.江戸の街道km <= 2).mean().round(3))
o = q[(q.江戸の街道km > 3) & (q.高速道路km <= 2)]; o.to_csv(P + "research/ancient_only.csv", index=False); print(o[["道筋", "順", "国", "駅", "確かさ", "高速道路km", "江戸の街道km", "国道1〜58号km", "在来線km"]].to_string())
print("いちばん近い相手", q[["高速道路km", "国道1〜58号km", "新幹線km", "在来線km", "江戸の街道km"]].idxmin(axis=1).value_counts().to_dict())
