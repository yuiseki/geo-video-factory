"""単位 (市区町村) の人口、面積、つながりの表を作る。決まりは 00_rules.md。

再現の手順 (リポジトリの根で、01 から 06 の順に実行する)
1. jp-admin-2026-09 の municipalities.parquet (CC BY 4.0、https://huggingface.co/datasets/yuiseki/jp-admin-2026-09 ) の場所を引数で渡す
2. https://uub.jp/ncs/data/ncs_k2020.js (都道府県市区町村「国勢調査人口」。2020 年の区域に組み替えた表) を
   tmp/.cache/shinkansen-towns-growth/web/ に置く。この表の写しはリポジトリに置かない
3. PY は geopandas、scipy、networkx、matplotlib、openpyxl、pyarrow の入った Python
   LIMIT="systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% --"
   $LIMIT $PY projects/_ideas/equal-population-prefectures/trial/01_units.py <municipalities.parquet>
出力: tmp/.cache/equal-population-prefectures/ の units.parquet、edges.csv
"""
import json
import re
import sys
from pathlib import Path

import geopandas as gpd
import networkx as nx
import numpy as np
import pandas as pd
import shapely
from scipy.spatial import cKDTree

C = Path("tmp/.cache/equal-population-prefectures")
CRS = "+proj=aea +lat_1=30 +lat_2=43 +lat_0=36 +lon_0=137 +ellps=GRS80 +units=m"  # 等積
SPLIT = {"14100": "横浜市", "27100": "大阪市"}  # その年の 1 県分より人が多い市。区に分ける
OLD_OSAKA = "北区 福島区 此花区 中央区 西区 港区 大正区 天王寺区 浪速区".split()  # 1920 年の市域におおむね重なる区
OSAKA_1920 = (1_252_983, 1_786_627)  # 当時の市域、いまの市域 (大阪市の表)
STRAITS = [("北海道", "福島町", "青森県", "今別町"), ("山口県", "下関市", "福岡県", "北九州市"), ("兵庫県", "神戸市", "兵庫県", "淡路市"),
           ("兵庫県", "南あわじ市", "徳島県", "鳴門市"), ("岡山県", "倉敷市", "香川県", "坂出市"), ("広島県", "尾道市", "愛媛県", "今治市")]


def table():
    d = json.loads(re.search(r'NCS_DATA\["2020"\]=(\{.*\});', Path("tmp/.cache/shinkansen-towns-growth/web/ncs_k2020.js").read_text(), re.S)[1])
    i = {y: 7 + d["years"].index(y) for y in (1920, 2020, 2025)}
    return pd.DataFrame([[r[0], r[1], r[5]] + [r[i[y]] or 0 for y in i] for r in d["rows"] if r[1] not in "ab"], columns=["code", "k", "n"] + [f"p{y}" for y in i]).set_index("code")


def main():
    g = gpd.read_parquet(sys.argv[1]).set_index("code5")
    split = g.city.isin(SPLIT.values()) & g.ward.notna()
    g = g[(g.ward.isna() | split) & ~g.index.isin(SPLIT) & g.geometry.notna()].copy()
    t = table()
    t = t.rename(index={"40305": "40231"}) if "40305" in t.index else t  # 那珂川市 (2018 年に町から市)
    g = g.join(t[["p1920", "p2020", "p2025"]].astype(float))
    print("単位", len(g), "人口の無い単位", g.index[g.p2025.isna()].tolist(), "2025", g.p2025.sum(), "1920", g.p1920.sum())
    g = g.to_crs(CRS)
    g["geometry"] = shapely.buffer(shapely.make_valid(g.geometry.values), 0)  # 線だけの部分を落とす
    g["km2"] = g.area / 1e6
    # 1920 年の大阪市は区の値が無いので、当時の市域とその外で分け、面積で割り振る (推計)
    o = (g.city == "大阪市") & g.ward.notna()
    old = o & g.ward.isin(OLD_OSAKA)
    s = t.p1920["27100"] / OSAKA_1920[1]
    g.loc[old, "p1920"] = OSAKA_1920[0] * s * g.km2[old] / g.km2[old].sum()
    new = o & ~old
    g.loc[new, "p1920"] = (OSAKA_1920[1] - OSAKA_1920[0]) * s * g.km2[new] / g.km2[new].sum()
    g["p1920"] = g.p1920.round()
    print("1920 の合計 (横浜市のほか)", round(g.p1920.sum()))
    pt = gpd.GeoSeries(gpd.points_from_xy(g.rep_lon, g.rep_lat), crs=4326).to_crs(CRS)
    g["x"], g["y"] = pt.x.values / 1e3, pt.y.values / 1e3
    # 横浜市の 1920 年は市で 1 つの値しか無い。面積で割り振る (1 県分より小さいので、02 では市をまとめて扱う)
    yk = (g.city == "横浜市") & g.ward.notna()
    g.loc[yk, "p1920"] = (t.p1920["14100"] * g.km2[yk] / g.km2[yk].sum()).round()
    # 陸のとなり: 境の線に 50 m ごとの点を置き、ほかの単位の境が 30 m 以内にあれば、境を共に持つとみなす
    geo = g.geometry.values
    pts, pid = [], []
    for k, q in enumerate(geo):
        c = shapely.get_coordinates(shapely.segmentize(shapely.simplify(shapely.boundary(q), 3), 50))
        pts.append(c); pid.append(np.full(len(c), k))
    xy, (P, I) = pts, (np.concatenate(pts), np.concatenate(pid))
    cnt = {}
    T = cKDTree(P)
    for lo in range(0, len(P), 200_000):
        near = T.query_ball_point(P[lo:lo + 200_000], 30, workers=2)
        for k, nb in enumerate(near, lo):
            for j in set(I[nb].tolist()) - {I[k]}:
                cnt.setdefault((I[k], j), set()).add((int(P[k, 0] // 50), int(P[k, 1] // 50)))
    e = []
    for (i, j), c in cnt.items():
        if i < j:
            km = (len(c) + len(cnt.get((j, i), c))) / 2 * 0.04  # 50 m のます 1 つを約 40 m と数える
            if km > 0.2:
                e.append((int(i), int(j), round(km, 2), "land"))
    G = nx.Graph()
    G.add_nodes_from(range(len(g)))
    G.add_edges_from((i, j) for i, j, *_ in e)
    key = {(r.pref, r["name"]): k for k, (_, r) in enumerate(g.iterrows())}
    for p, n, q, r in STRAITS:
        e.append((key[p, n], key[q, r], 0, "strait")); G.add_edge(key[p, n], key[q, r])
    # 残った島: いちばん近い、別のまとまりへ 1 本
    while (cc := sorted(nx.connected_components(G), key=len))[:-1]:
        c = cc[0]
        rest = [k for k in range(len(g)) if k not in c]
        R = np.concatenate([xy[k] for k in rest]); rid = np.concatenate([[k] * len(xy[k]) for k in rest])
        d, ix = cKDTree(R).query(np.concatenate([xy[k] for k in c])); cid = np.concatenate([[k] * len(xy[k]) for k in c])
        j = d.argmin(); u, v = int(cid[j]), int(rid[ix[j]])
        e.append((u, v, 0, "island")); G.add_edge(u, v)
        print("島をつなぐ", len(c), g["name"].iloc[u], g.pref.iloc[u], "-", g["name"].iloc[v], g.pref.iloc[v], round(d[j] / 1e3, 1), "km")
    pd.DataFrame(e, columns=["a", "b", "km", "kind"]).to_csv(C / "edges.csv", index=False)
    g[["name", "pref", "city", "ward", "p1920", "p2020", "p2025", "km2", "x", "y", "geometry"]].to_parquet(C / "units.parquet")
    print("つながり", len(e), "面積の合計", g.km2.sum())
    print(g.groupby("pref").km2.sum().loc[["滋賀県", "香川県", "大阪府", "北海道"]])


if __name__ == "__main__":
    main()
