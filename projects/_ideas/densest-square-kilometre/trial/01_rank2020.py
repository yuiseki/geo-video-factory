"""2020 年国勢調査 250 m メッシュから、1 km 四方の人口の順位を出す。

再現の手順:
  1. T001102.parquet (令和2年国勢調査、4分の1地域メッシュ、人口及び世帯、JGD2000) を用意し、
     環境変数 MESH250 にそのパスを入れる。CACHE に中間ファイルの置き場を入れる。
  2. python3 01_rank2020.py
出力: $CACHE/grid2020.npz (全国の 250 m 格子)、固定の 1 km と、250 m ずらしの 1 km の順位。
面積は回転楕円体 (GRS80) の式で、緯度ごとに計算する。
"""
import os, math
import duckdb, numpy as np, pandas as pd
CACHE = os.environ["CACHE"]
def decode(k):
    k = k.astype(str)
    g = lambda i: k.str[i].astype(int)
    r = (k.str[:2].astype(int) * 320 + g(4) * 40 + g(6) * 4)
    c = (k.str[2:4].astype(int) * 320 + g(5) * 40 + g(7) * 4)
    h, q = g(8) - 1, g(9) - 1
    return r + (h // 2) * 2 + q // 2, c + (h % 2) * 2 + q % 2
def latlon(r, c):  # 南西の角
    return r / 480.0, 100 + c / 320.0
def cell_area(r, n=4):  # n x n セル (250 m) の面積 km2
    a, e2 = 6378.137, 0.00669438002290
    p = math.radians((r + n / 2) / 480.0)
    w = 1 - e2 * math.sin(p) ** 2
    return (a * (1 - e2) / w ** 1.5) * math.radians(n / 480) * (a / w ** .5) * math.cos(p) * math.radians(n / 320)
def windows(G):
    S = np.pad(G.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
    return S[4:, 4:] - S[:-4, 4:] - S[4:, :-4] + S[:-4, :-4]
def top_nonoverlap(W, r0, c0, n, step=1):
    out, used = [], []
    A = np.array([cell_area(r0 + i) for i in range(W.shape[0])])
    D = W / A[:, None]
    M = np.zeros(W.shape, bool)
    rs = [i for i in range(W.shape[0]) if (i + r0) % step == 0]
    cs = [j for j in range(W.shape[1]) if (j + c0) % step == 0]
    M[np.ix_(rs, cs)] = True
    idx = np.argwhere(M & (W > 8000)); d = D[idx[:, 0], idx[:, 1]]
    for i, j in idx[np.argsort(-d, kind="stable")]:
        if all(abs(i - a) >= 4 or abs(j - b) >= 4 for a, b in used):
            used.append((i, j)); lat, lon = latlon(i + r0 + 2, j + c0 + 2)
            out.append((len(out) + 1, int(W[i, j]), round(A[i], 4), round(D[i, j]), round(lat, 5), round(lon, 5), i + r0, j + c0))
            if len(out) == n: break
    return pd.DataFrame(out, columns="rank pop area dens lat lon r c".split())
def code1k(r, c):
    return f"{r//320:02d}{c//320:02d}{r%320//40}{c%320//40}{r%40//4}{c%40//4}"
if __name__ == "__main__":
    q = f"select KEY_CODE k, sum(try_cast(T001102001 as bigint)) p, sum(try_cast(T001102001 as bigint) is null) nul, count(*) n, max(HTKSYORI) f from '{os.environ['MESH250']}' group by 1"
    d = duckdb.sql(q).df()
    print("total", d.p.sum(), "null", d.nul.sum(), "県境で2行以上", (d.n > 1).sum(), "flag", d.f.value_counts().to_dict())
    d["r"], d["c"] = decode(d.k)
    r0, c0 = d.r.min() - 4, d.c.min() - 4
    G = np.zeros((d.r.max() - r0 + 5, d.c.max() - c0 + 5), np.int64)
    np.add.at(G, (d.r - r0, d.c - c0), d.p.fillna(0).astype(int))
    assert G.sum() == d.p.sum()
    np.savez_compressed(CACHE + "/grid2020.npz", G=G, r0=r0, c0=c0)
    W = windows(G)
    f = top_nonoverlap(W, r0, c0, 60, 4); f["code"] = [code1k(r, c) for r, c in zip(f.r, f.c)]
    s = top_nonoverlap(W, r0, c0, 60)
    f.to_csv(CACHE + "/fixed2020.csv", index=False); s.to_csv(CACHE + "/slide2020.csv", index=False)
    print("固定の 1 km\n", f.head(25).to_string()); print("250 m ずらし、重なりなし\n", s.head(25).to_string())
    g = d.sort_values("p", ascending=False).head(15); g["lat"] = (g.r + .5) / 480; g["lon"] = 100 + (g.c + .5) / 320
    print("250 m の升\n", g[["k", "p", "lat", "lon"]].to_string())
