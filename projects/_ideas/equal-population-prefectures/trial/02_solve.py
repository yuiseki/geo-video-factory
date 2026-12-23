"""47 に割る。方法 1 (端から順に取る) と、方法 2・3 (solve.cpp の焼きなまし)。01 の後に実行する。
g++ -O2 -march=native -o tmp/.cache/equal-population-prefectures/solve projects/_ideas/equal-population-prefectures/trial/solve.cpp
$LIMIT python projects/_ideas/equal-population-prefectures/trial/02_solve.py [種の数] [回数]
出力: tmp/.cache/equal-population-prefectures/result/<年>_<方法>_<ずれ>_<種>.txt (単位の順に県の番号)
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import geopandas as gpd
import networkx as nx
import numpy as np
import pandas as pd

C = Path("tmp/.cache/equal-population-prefectures")
K = 47


def data(year):
    """(元の単位から計算の単位への番号, 人口, 座標, つながり)。1920 年の横浜市は 1 つにまとめる"""
    g = gpd.read_parquet(C / "units.parquet")
    e = pd.read_csv(C / "edges.csv")
    k = g.index.to_series().where(~((g.city == "横浜市") & (year == 1920)), "14100")
    ix, _ = pd.factorize(k)
    p = g[f"p{year}"].to_numpy()
    n = ix.max() + 1
    w = np.bincount(ix, p, n)
    c = np.bincount(ix, minlength=n)
    x, y = np.bincount(ix, g.x, n) / c, np.bincount(ix, g.y, n) / c
    e = e.assign(a=ix[e.a], b=ix[e.b])
    e = e[e.a != e.b]
    e = e.assign(lo=e[["a", "b"]].min(axis=1), hi=e[["a", "b"]].max(axis=1)).groupby(["lo", "hi"]).km.sum().reset_index()
    return ix, w, x, y, e


def sweep(year, side):
    """方法 1。残った単位の端から、近い順に取る"""
    ix, w, x, y, e = data(year)
    key = {"north": -y, "south": y, "west": x, "east": -x}[side]
    G = nx.Graph(); G.add_nodes_from(range(len(w))); G.add_edges_from(zip(e.lo, e.hi))
    left, D = set(G), np.full(len(w), -1)
    for d in range(K):
        if d == K - 1:
            D[list(left)] = d
            break
        q = sum(w[i] for i in left) / (K - d)
        s = min(left, key=lambda i: key[i])
        S, pop = {s}, w[s]
        while True:
            F = {j for i in S for j in G[i] if j in left and j not in S}
            if not F:
                break
            for j in sorted(F, key=lambda i: (x[i] - x[s]) ** 2 + (y[i] - y[s]) ** 2):  # 近い順に、足すと 1 県分に近づく物を探す
                add = {j}
                cc = sorted(nx.connected_components(G.subgraph(left - S - add)), key=lambda c: -sum(w[i] for i in c))
                for c in cc[1:]:  # 半県分より小さい取り残しは一緒に取る
                    if sum(w[i] for i in c) < q / 2:
                        add |= c
                a = sum(w[i] for i in add)
                if abs(pop + a - q) <= abs(pop - q):
                    break
            else:
                break
            S |= add; pop += a
        D[list(S)] = d; left -= S
    return D, w


def one(a):
    y, obj, tol, seed, N = a
    o = C / f"result/{y}_{obj}_{tol}_{seed}.txt"
    if o.exists():
        return f"済み {o.name}"
    r = subprocess.run([str(C / "solve"), str(C / f"in_{y}.txt"), str(o), str(K), str(tol), obj, str(seed), str(N)], capture_output=True, text=True)
    return f"{y} {r.stdout.strip()} {r.stderr.strip()}"


def main():
    seeds, N = int(sys.argv[1]), int(float(sys.argv[2]))
    (C / "result").mkdir(exist_ok=True)
    for yr in (1920, 2025):
        ix, w, x, y, e = data(yr)
        with open(C / f"in_{yr}.txt", "w") as f:
            f.write(f"{len(w)} {len(e)}\n" + "".join(f"{a:.0f} {b:.3f} {c:.3f}\n" for a, b, c in zip(w, x, y)) + "".join(f"{a} {b} {c:.2f}\n" for a, b, c in zip(e.lo, e.hi, e.km)))
        for side in ("north", "south", "west", "east"):
            D, w = sweep(yr, side)
            s = np.bincount(D, w, K) / (w.sum() / K) - 1
            np.savetxt(C / f"result/{yr}_sweep_{side}_0.txt", D, fmt="%d")
            print(yr, side, "ずれが 5% より大きい県", int((abs(s) > .05).sum()), "10% より", int((abs(s) > .1).sum()), "最大", round(abs(s).max(), 3), flush=True)
    jobs = [(y, o, t, s, N) for s in range(1, seeds + 1) for t in (0.05, 0.02, 0.1) for o in ("moment", "border") for y in (1920, 2025)]
    with ThreadPoolExecutor(2) as ex:
        for r in ex.map(one, jobs):
            print(r, flush=True)


if __name__ == "__main__":
    main()
