"""10 万人以上の街を並べ、相手の街までの直線、道のり、50 km 以内の人口で、孤立の順位を付ける。決まりは 00_rules.txt。

再現の手順 (リポジトリの根で実行する)
1. 環境変数 HF_DATA に、公開データの置き場 (estat-census-mesh-250m-2020 と jp-admin-2026-09 があるフォルダ) を入れる。
2. 令和 7 年国勢調査 人口等基本集計 第 1-1 表 (xlsx) を tmp/.cache/lost-rail-cities/census2025_1-1.xlsx に置く。
3. 道路の網 tmp/.cache/farthest-from-expressway/net.pkl を、farthest-from-expressway の 01_network.py で作る
   (OSM 2026-08-31 の抽出。高速から県道と主な市町村道まで。フェリーは無い)。
4. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     python3 projects/_ideas/most-isolated-cities/trial/01_rank.py
出力: trial/out/rank_city.csv (A 市の境)、rank_area.csv (B 人のつながり)、キャッシュに cells.parquet と dist.pkl、標準出力に順位
"""
import importlib.util
import os
import pickle
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd
from pyproj import Geod
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree

ROOT = Path.cwd()
P = ROOT / "projects/_ideas/most-isolated-cities/trial"
C = ROOT / "tmp/.cache/most-isolated-cities"
GEOD = Geod(ellps="GRS80")
spec = importlib.util.spec_from_file_location("area", ROOT / "projects/_ideas/top-city-dominance/trial/02_urban_area.py")
area = importlib.util.module_from_spec(spec)
spec.loader.exec_module(area)


def sph(q):
    q = np.radians(np.asarray(q, float))
    return np.c_[np.cos(q[:, 1]) * np.cos(q[:, 0]), np.cos(q[:, 1]) * np.sin(q[:, 0]), np.sin(q[:, 1])] * 6371


def census():
    ws = openpyxl.load_workbook(ROOT / "tmp/.cache/lost-rail-cities/census2025_1-1.xlsx", read_only=True).worksheets[0]
    rows, ku = [], [0, 0]
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if i < 16 or r[0] in ("a", "9"):
            continue
        if r[0] == "0":
            if r[4][3:] == "東京都":
                pass
            continue
        rows.append((r[5], r[4][3:], r[6].split("_", 1)[1], r[7] if isinstance(r[7], int) else 0, r[10] if isinstance(r[10], int) else 0))
    return pd.DataFrame(rows, columns=["code", "pref", "name", "p2025", "p2020"])


def matrices(xy, G, Tn, big):
    """直線と道のりの表 (km)"""
    n = len(xy)
    lon, lat = xy[:, 0], xy[:, 1]
    i, j = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
    line = GEOD.inv(lon[i.ravel()], lat[i.ravel()], lon[j.ravel()], lat[j.ravel()])[2].reshape(n, n) / 1000
    snap, k = Tn.query(sph(xy))
    v = big[k]
    road = np.vstack([dijkstra(G, directed=False, indices=v[s:s + 10], limit=700)[:, v] for s in range(0, n, 10)])
    return line, road, snap


def rank(T, pop, line, road, near50):
    """街の表 T に、しきい値ごとの相手と距離を付ける"""
    T = T.copy()
    T["near50"] = near50
    for th in (100_000, 200_000, 300_000):
        k = np.flatnonzero(T[pop] >= th)
        for tag, D in (("line", line), ("road", road)):
            d = D[np.ix_(k, k)].copy()
            np.fill_diagonal(d, np.inf)
            b = d.argmin(1)
            T.loc[T.index[k], f"{tag}{th // 10000}"] = d[np.arange(len(k)), b].round(1)
            T.loc[T.index[k], f"{tag}{th // 10000}_to"] = T["name"].values[k[b]]
    for tag, D in (("line", line), ("road", road)):
        d = np.where(T[pop].values[None, :] > T[pop].values[:, None], D, np.inf)
        b = d.argmin(1)
        T[f"{tag}_big"] = d[np.arange(len(T)), b].round(1)
        T[f"{tag}_big_to"] = T["name"].values[b]
    return T


def show(T, pop, title):
    main = T[~T.pref.eq("沖縄県")]
    print(f"\n######## {title}: 街の数", {t: int((T[pop] >= t).sum()) for t in (100_000, 200_000, 300_000)})
    firsts = []
    for sub, S in (("全国 (沖縄島は番外)", main), ("北海道と沖縄を除く", main[main.pref != "北海道"])):
        for c in ("road10", "line10", "road20", "line20", "road30", "line30", "road_big", "line_big", "near50"):
            asc = c == "near50"
            s = S[np.isfinite(S[c].astype(float))].sort_values(c, ascending=asc).head(12 if c in ("road10", "line10") else 7)
            to = s[c + "_to"] if c != "near50" else [""] * len(s)
            print(sub, c, " / ".join(f"{a}{p / 1e4:.1f}万 {v:,.0f}→{t}" for a, p, v, t in zip(s.name, s[pop], s[c], to)))
            if S is main:
                firsts.append((c, s.name.iloc[0]))
    print("1 位", firsts)
    print(T[T.pref == "沖縄県"][["name", pop, "line10", "line10_to", "road10", "road10_to", "near50"]].to_string())


def main():
    out = P / "out"
    d, m = area.load()
    cen = census()
    if not (cen.name == "特別区部").any():
        print("特別区部の行", cen[cen.pref == "東京都"].head(3))
    N = pickle.load(open(ROOT / "tmp/.cache/farthest-from-expressway/net.pkl", "rb"))
    pos, E = N["pos"], N["E"]
    n = len(pos)
    e = E.assign(a=np.minimum(E.u, E.v), b=np.maximum(E.u, E.v)).groupby(["a", "b"]).km.min().reset_index()
    G = csr_matrix((np.maximum(e.km, 1e-6), (e.a, e.b)), (n, n))
    comp = connected_components(G, False)[1]
    big = np.flatnonzero((np.bincount(comp) > 3000)[comp])
    Tn = cKDTree(sph(pos[big]))

    # A 市の境
    A = N["A"][["code5", "pref", "name", "rep_lon", "rep_lat"]].copy()
    m13 = gpd_ward(m)
    T = cen[cen.p2025 >= 100_000].merge(A.rename(columns={"code5": "code"})[["code", "rep_lon", "rep_lat"]], on="code", how="left")
    T.loc[T.name.isin(["特別区部", "東京23区"]) | T.code.eq("13100"), ["rep_lon", "rep_lat"]] = m13
    print("役所の点が無い", T[T.rep_lon.isna()])
    # 東京の区は除き、特別区部を 1 つにしている
    line, road, snap = matrices(T[["rep_lon", "rep_lat"]].values, G, Tn, big)
    print("役所から網まで最大 km", snap.max().round(2))
    tr = cKDTree(sph(d[["lon", "lat"]].values))
    own = d.city.values
    pr = d.p.values
    n50 = []
    for r in T.itertuples():
        k = np.array(tr.query_ball_point(sph([[r.rep_lon, r.rep_lat]])[0], 50))
        nm = r.name if r.code != "13100" else "特別区部"
        n50.append(d.n.values[k][~((own[k] == nm) & (pr[k] == int(r.code[:2])))].sum())
    TA = rank(T, "p2025", line, road, n50)
    TA.to_csv(out / "rank_city.csv", index=False)
    show(TA, "p2025", "A 市の境 (2025 年)")

    # B 人の住むマスのつながり
    save = {"A": (TA, line, road)}
    for tag, (t, reach) in {"main": (4000, 2), "low": (2000, 2)}.items():
        c = area.label(d, t, reach)
        g = c.assign(wx=c.lon * c.n, wy=c.lat * c.n).groupby("lab")[["n", "wx", "wy"]].sum()
        g = g[g.n >= 100_000]
        rows = []
        for lab, r in g.iterrows():
            q = c[c.lab == lab]
            i = ((q.lon - r.wx / r.n) ** 2 * 0.66 + (q.lat - r.wy / r.n) ** 2).idxmin()
            s = q.groupby(["city", "p"]).n.sum().sort_values(ascending=False)
            rows.append((lab, s.index[0][0], s.index[0][1], int(r.n), q.lon[i], q.lat[i], "+".join(f"{a}{v / 1e4:.1f}" for (a, _), v in s.head(5).items()), int((s >= 30000).sum())))
        U = pd.DataFrame(rows, columns=["lab", "name", "pc", "pop", "rep_lon", "rep_lat", "members", "cities3"])
        U["pref"] = U.pc.map(m.groupby("p").pref.first())
        line, road, snap = matrices(U[["rep_lon", "rep_lat"]].values, G, Tn, big)
        lk = d[["y", "x", "p", "k"]].merge(c[["y", "x", "p", "lab"]], on=["y", "x", "p"], how="left").lab.values
        n50 = []
        for r in U.itertuples():
            k = np.array(tr.query_ball_point(sph([[r.rep_lon, r.rep_lat]])[0], 50))
            n50.append(d.n.values[k][lk[k] != r.lab].sum())
        TB = rank(U, "pop", line, road, n50)
        TB.to_csv(out / f"rank_area_{tag}.csv", index=False)
        show(TB, "pop", f"B 人のつながり 1 平方 km に {t} 人以上 (2020 年)")
        save[tag] = (TB, line, road)
        if tag == "main":
            c.to_parquet(C / "clusters.parquet")
    d.to_parquet(C / "cells.parquet")
    pickle.dump(save, open(C / "dist.pkl", "wb"))


def gpd_ward(m):
    """東京 23 区は、都庁の点を中心にする"""
    return [139.6917, 35.6896]


if __name__ == "__main__":
    main()
