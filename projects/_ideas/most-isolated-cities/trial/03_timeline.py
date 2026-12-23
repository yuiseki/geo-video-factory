"""10 万人以上の街だけを残して、孤立の 1 位が年ごとにどう替わったかを出す。人口の減り方と孤立の関係を、同じ地方の中でも確かめる。

再現の手順 (リポジトリの根で実行する。01 と 02 のあと。入力は 02 と同じ)
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/most-isolated-cities/trial/03_timeline.py
人口は、2020 年の市の範囲に組み替えた国勢調査 (1920〜2025 年)。道のりは、どの年もいまの道で測る (昔の道ではない)。
沖縄県は番外。この確かめは 00_rules.txt には無く、1920 年の結果を見たあとに足した。
出力: trial/out/timeline.csv、標準出力
"""
import importlib.util
import json
import pickle
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

ROOT = Path.cwd()
P = ROOT / "projects/_ideas/most-isolated-cities/trial"
s = importlib.util.spec_from_file_location("rank", P / "01_rank.py")
R = importlib.util.module_from_spec(s)
s.loader.exec_module(R)
BLOCK = {k: n for n, ks in {"北海道": [1], "東北": range(2, 8), "関東": range(8, 15), "中部": range(15, 24), "近畿": range(24, 31), "中国四国": range(31, 40), "九州": range(40, 47)}.items() for k in ks}


def main():
    d = json.loads(re.search(r'NCS_DATA\["2020"\]=(\{.*\});', (ROOT / "tmp/.cache/shinkansen-towns-growth/web/ncs_k2020.js").read_text(), re.S)[1])
    ys = d["years"]
    a = pd.DataFrame([[r[0], r[1], r[5]] + r[7:7 + len(ys)] for r in d["rows"]], columns=["code", "kind", "name"] + ys)
    N = pickle.load(open(ROOT / "tmp/.cache/farthest-from-expressway/net.pkl", "rb"))
    A = N["A"]
    ku = a[a.code.between("13101", "13123")]
    t = a[a.code.isin(A.code5) & ~a.code.between("13101", "13123") & ~a.code.str.startswith("47")]
    t = t[t[ys].max(axis=1) >= 100_000].merge(A[["code5", "rep_lon", "rep_lat"]], left_on="code", right_on="code5")
    k = {"code": "13100", "name": "東京 23 区", "rep_lon": 139.6917, "rep_lat": 35.6896, **{y: ku[y].sum() for y in ys}}
    t = pd.concat([t, pd.DataFrame([k])], ignore_index=True)
    E = N["E"]
    n = len(N["pos"])
    e = E.assign(a=np.minimum(E.u, E.v), b=np.maximum(E.u, E.v)).groupby(["a", "b"]).km.min().reset_index()
    G = csr_matrix((np.maximum(e.km, 1e-6), (e.a, e.b)), (n, n))
    comp = connected_components(G, False)[1]
    big = np.flatnonzero((np.bincount(comp) > 3000)[comp])
    line, road, _ = R.matrices(t[["rep_lon", "rep_lat"]].values, G, cKDTree(R.sph(N["pos"][big])), big)
    rows = []
    for y in sorted(ys):
        k = np.flatnonzero(t[y] >= 100_000)
        for tag, D in (("道のり", road), ("直線", line)):
            q = D[np.ix_(k, k)].copy()
            np.fill_diagonal(q, np.inf)
            z, w = q.min(1), q.argmin(1)
            z = np.where(np.isfinite(z), z, 9999)
            o = np.argsort(-z)
            print(y, tag, len(k), " / ".join(f"{t.name[k[x]]}{t[y][k[x]] / 1e4:.1f} {z[x]:.0f}→{t.name[k[w[x]]]}" for x in o[:5]), "| 函館", next((f"{r + 1} 位 {z[x]:.0f}→{t.name[k[w[x]]]}" for r, x in enumerate(o) if t.name[k[x]] == "函館市"), "-"))
            rows += [(y, tag, r + 1, t.name[k[x]], int(t[y][k[x]]), round(z[x], 1), t.name[k[w[x]]]) for r, x in enumerate(o[:10])]
    pd.DataFrame(rows, columns=["year", "ruler", "rank", "name", "pop", "km", "to"]).to_csv(P / "out/timeline.csv", index=False)
    lost = t[(t[2025] < 100_000)][["name"] + [1950, 1970, 1980, 2000, 2020, 2025]]
    print("10 万人を割った市 (いまの範囲)", len(lost), "\n", lost.to_string())
    print(t[t.name.isin(["函館市", "室蘭市", "小樽市", "夕張市"])][["name"] + sorted(ys)].T.to_string())

    # 同じ地方の中でも、孤立した街ほど減ったか、病床が多いか
    T = pd.read_csv(P / "out/cities.csv", dtype={"code": str})
    T = T[T.pref != "沖縄県"]
    T["block"] = T.code.str[:2].astype(int).map(BLOCK)
    for c in ("g25", "bed_rate"):
        q = T.assign(lr=np.log(T.road10))
        for b, g in q.groupby("block"):
            r = stats.spearmanr(g.road10, g[c])
            print(c, b, len(g), "順位相関", round(r[0], 2), "p", round(r[1], 3))
        X = np.c_[q.lr, np.log(q.p2025), pd.get_dummies(q.block).values.astype(float)]
        co, *_ = np.linalg.lstsq(X, q[c].astype(float), rcond=None)
        res = q[c] - X @ co
        se = np.sqrt((res ** 2).sum() / (len(q) - X.shape[1]) * np.linalg.inv(X.T @ X)[0, 0])
        print(c, "地方と人口をそろえた時、道のりが 2 倍で", round(co[0] * np.log(2), 2), "t", round(co[0] / se, 1))
    top = T.sort_values("road10", ascending=False).head(15)
    print("北海道と高知を除いた孤立の街の病床率", top[~top.pref.isin(["北海道", "高知県"])][["name", "bed_rate"]].values.tolist())


if __name__ == "__main__":
    main()
