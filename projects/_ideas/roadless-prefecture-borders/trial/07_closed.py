"""1 本しか道が無い組で、その 1 本が閉まったときの回り道を測る。
使い方: python3 07_closed.py OUT  (06 の net と near を使う。道は段階 1、道のりの最短)"""
import pathlib
import sys

import numpy as np
from scipy.sparse.csgraph import connected_components, dijkstra

src = (pathlib.Path(__file__).parent / "06_detours.py").read_text()
exec(src[:src.index('G, px, _, _, _ = net(')])
G, px, _, _, _ = net((136.0, 34.9, 140.0, 37.2), 1)
_, comp = connected_components(G, directed=False)
for name, cut, a, b in (
        ("石川と岐阜 (白山白川郷ホワイトロード)", (36.26329, 136.83767), (36.2790, 136.7360), (36.2700, 136.8980)),
        ("埼玉と山梨 (雁坂トンネル)", (35.90265, 138.81002), (35.9180, 138.8180), (35.8420, 138.7550))):
    i, da = near(px, comp, a)
    j, db = near(px, comp, b)
    d0 = dijkstra(G, directed=False, indices=i)[j] / 1000
    H = G.tocoo()
    P = (px[H.row] + px[H.col]) / 2
    lo, hi = np.minimum(px[H.row], px[H.col]) - .0005, np.maximum(px[H.row], px[H.col]) + .0005
    k = (lo[:, 0] < cut[1]) & (hi[:, 0] > cut[1]) & (lo[:, 1] < cut[0]) & (hi[:, 1] > cut[0])
    print(name, "切った線", k.sum())
    H.data[k] = 1e9
    d1 = dijkstra(H.tocsr(), directed=False, indices=i)[j] / 1000
    print("  開いているとき", round(d0, 1), "km、閉まったとき", round(d1, 1), "km、端のずれ m", int(da), int(db), px[i], px[j])
