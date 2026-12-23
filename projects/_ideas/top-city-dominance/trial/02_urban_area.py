"""市の境を使わず、250 m のマスで人が続けて住む所を街とみなし、県ごとに 1 番と 2 番の比を出す。

再現の手順
1. 環境変数 HF_DATA に、公開データの置き場 (estat-census-mesh-250m-2020 と jp-admin-2026-09 があるフォルダ) を入れる。
2. 01_ratio_by_city.py を先に実行する。
3. リポジトリの根で実行する。
   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     python3 projects/_ideas/top-city-dominance/trial/02_urban_area.py

主の決まり: 1 平方 km に 4,000 人以上のマスを、間が 1 マス空いた所までつなぐ。県境をまたぐ街は、県の中の人だけ数える。
確かめ: すき間なし (となりのマスだけ)、2,000 人以上。
街の名前は、その街の人がいちばん多く住む市町村で付ける。
"""
import os
from pathlib import Path

import duckdb
import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ROOT = Path.cwd()
OUT = ROOT / "projects/_ideas/top-city-dominance/trial/out"
CACHE = ROOT / "tmp/.cache/top-city-dominance"
HF = Path(os.environ["HF_DATA"])
RULES = {"main": (4000, 2), "tight": (4000, 1), "low": (2000, 2)}


def key_to_ij(k):
    d = np.array([[int(c) for c in s] for s in k], dtype=np.int64)
    y = (d[:, 0] * 10 + d[:, 1]) * 320 + d[:, 4] * 40 + d[:, 6] * 4 + ((d[:, 8] - 1) // 2) * 2 + (d[:, 9] - 1) // 2
    x = (d[:, 2] * 10 + d[:, 3]) * 320 + d[:, 5] * 40 + d[:, 7] * 4 + ((d[:, 8] - 1) % 2) * 2 + (d[:, 9] - 1) % 2
    return y, x


def load():
    src = HF / "estat-census-mesh-250m-2020/data/parquet/T001102.parquet"
    d = duckdb.sql(f"select cast(prefecture as int) p, KEY_CODE k, cast(T001102001 as int) n from '{src}'").df()
    d["y"], d["x"] = key_to_ij(list(d.k))
    d["lon"], d["lat"] = 100 + (d.x + 0.5) / 320, (d.y + 0.5) / 480
    m = gpd.read_parquet(HF / "jp-admin-2026-09/data/municipalities.parquet").set_crs(6668, allow_override=True)
    m["nm"] = m["city"].where(m["city"].notna() & (m["city"] != ""), m["name"])
    m["p"] = m.pref_code.astype(str).str[:2].astype(int)
    m.loc[(m.p == 13) & m.nm.str.endswith("区"), "nm"] = "特別区部"
    g = gpd.GeoDataFrame(d[["p"]], geometry=gpd.points_from_xy(d.lon, d.lat), crs=6668)
    j = gpd.sjoin(g, m[["nm", "p", "geometry"]].rename(columns={"p": "mp"}), how="left", predicate="within")
    d["city"] = j[j.p == j.mp].nm.groupby(level=0).first()
    return d, m


def label(d, threshold, reach):
    cell = d.groupby(["y", "x"]).n.sum()
    dense = cell[cell >= threshold / 16].index
    y, x = dense.get_level_values(0).to_numpy(), dense.get_level_values(1).to_numpy()
    idx = pd.Series(np.arange(len(dense)), index=dense)
    rows, cols = [], []
    for dy in range(0, reach + 1):
        for dx in range(-reach, reach + 1):
            if (dy, dx) <= (0, 0):
                continue
            j = idx.reindex(pd.MultiIndex.from_arrays([y + dy, x + dx])).to_numpy()
            ok = ~np.isnan(j)
            rows.append(np.flatnonzero(ok))
            cols.append(j[ok].astype(int))
    rows, cols = np.concatenate(rows), np.concatenate(cols)
    _, lab = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(dense),) * 2), directed=False)
    return d.merge(pd.DataFrame({"y": y, "x": x, "lab": lab}), on=["y", "x"])


def main():
    d, m = load()
    prefs = m.groupby("p").pref.first()
    res = pd.DataFrame(index=prefs.values)
    for tag, (t, reach) in RULES.items():
        c = label(d, t, reach)
        if tag == "main":
            c.to_parquet(CACHE / "clusters_main.parquet")
        rows = {}
        for p, g in c.groupby("p"):
            s = g.groupby("lab").n.sum().sort_values(ascending=False)
            r = {}
            for k in (0, 1):
                q = g[g.lab == s.index[k]].groupby("city").n.sum().sort_values(ascending=False)
                r[f"n{k + 1}_{tag}"], r[f"p{k + 1}_{tag}"] = q.index[0], s.iloc[k]
                r[f"in{k + 1}_{tag}"] = "+".join(f"{a}{v / 1e4:.1f}" for a, v in q.head(4).items())
            r[f"r_{tag}"] = s.iloc[0] / s.iloc[1]
            rows[prefs[p]] = r
        e = pd.DataFrame(rows).T
        e[f"rank_{tag}"] = e[f"r_{tag}"].drop("東京都").astype(float).rank(ascending=False, method="min")
        res = res.join(e)
    city = pd.read_csv(OUT / "ratio_by_city.csv", index_col=0)
    res["r_city2020"] = city.r_2020
    res["rank_city2020"] = city.r_2020.drop("東京都").rank(ascending=False, method="min")
    res["move"] = res.rank_city2020 - res.rank_main
    res.index.name = "pref"
    res.to_csv(OUT / "ratio_by_area.csv")
    pd.set_option("display.width", 300, "display.max_rows", 99, "display.max_columns", 99, "display.max_colwidth", 60)
    print(res.sort_values("r_main", ascending=False)[["rank_main", "in1_main", "p1_main", "in2_main", "p2_main", "r_main", "r_city2020", "rank_city2020", "move", "r_tight", "rank_tight", "r_low", "rank_low"]].to_string())
    e = res.drop("東京都")
    print("中央値", e[["r_main", "r_tight", "r_low", "r_city2020"]].astype(float).median().to_dict())


if __name__ == "__main__":
    main()
