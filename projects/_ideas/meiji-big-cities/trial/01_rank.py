"""明治 19 年末に大きかった 50 の街が、2025 年に何位かを、市の全体と中心のまわりの 2 通りで数える。

再現の手順
1. table11_1886.csv: 内閣統計局『日本帝国人口静態統計 明治41年12月31日調』第十一表の明治十九年末の欄を、国立国会図書館デジタル
   コレクション (info:ndljp/pid/805975、コマ 257 から 266) の画像から写したもの。府県の計と総計 4,521,948 人に一致することを、この
   スクリプトの最初で確かめる。
2. 2025 年の国勢調査の表 1-1 (e-Stat、xlsx) を tmp/.cache/lost-rail-cities/census2025_1-1.xlsx に置く。
3. 環境変数 HF_DATA に、公開データの置き場 (estat-census-mesh-250m-2020 と jp-admin-2026-09 があるフォルダ) を入れる。
4. リポジトリの根で実行する。
   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     python3 projects/_ideas/meiji-big-cities/trial/01_rank.py

決めごと (計算の前に決めた)
- 明治の 50 は第十一表の 1886 年末の現住人口の上から 50。表に無い大阪のすぐ隣の難波村 (26,112 人) は入れず、注に書く。
- いまの街は、東京だけ特別区部を 1 つとし、ほかは市町村。首里は那覇市、伏見は京都市の一部で、もう独立した市ではないので、
  「自分の市が 50 位に入る街」には数えない。高田は上越市、山田は伊勢市、赤間関は下関市。
- 中心のまわりは、中心から半径 5 km の 2020 年の人口。3 km と 10 km でも確かめる。
- 中心は、どの市も同じ決め方で、市の中の 250m のマスのうち、半径 1.5 km の人口がいちばん多いマス。
  明治の 50 の街は、当時の街の真ん中 (meiji50.csv、手で置いた点) でも計算して、答えが変わるかを見る。
- 比べる相手は 2025 年の人口が 5 万人以上の市と、明治の 50 の街。
- 円は、となりの市の人も数える。都市圏の郊外が有利になるので、自分の市の中だけを足す計算と、円どうしが重ならないように
  大きい順に取る計算も出す。
"""
import os
import re
from pathlib import Path

import duckdb
import geopandas as gpd
import numpy as np
import openpyxl
import pandas as pd
from scipy.spatial import cKDTree

HERE = Path(__file__).parent
OUT = HERE / "out"
HF = Path(os.environ.get("HF_DATA", "."))
CENSUS = Path("tmp/.cache/lost-rail-cities/census2025_1-1.xlsx")
CACHE = Path("tmp/.cache/meiji-big-cities")


def meiji():
    d = pd.read_csv(HERE / "table11_1886.csv")
    assert d.pop1886.sum() == 4521948
    for p, g in d.groupby("pref", sort=False):
        assert g.pop1886.sum() == g.total_check.dropna().iloc[0], p
    d["rank1886"] = d.pop1886.rank(ascending=False, method="min").astype(int)
    return d.sort_values("rank1886")


def census():
    """2025 年の市町村と、2000 年の境界 (旧市町村) での 2025 年の人口。"""
    rows, old = [], []
    ws = openpyxl.load_workbook(CENSUS, read_only=True).worksheets[0]
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if i < 15 or r[0] == "a":
            continue
        name, pref, n = r[6].split("_", 1)[1], r[4][3:], r[7] if isinstance(r[7], (int, float)) else 0
        if r[0] == "9":
            old.append((pref, re.search(r"旧：(.+?)）", name).group(1), r[4 + 1], n))
        elif r[0] in "123":
            rows.append((pref, name, r[5], n))
    d = pd.DataFrame(rows, columns=["pref", "city", "code", "pop2025"])
    d = d.sort_values("pop2025", ascending=False).reset_index(drop=True)
    d["rank2025"] = d.pop2025.rank(ascending=False, method="min").astype(int)
    return d, pd.DataFrame(old, columns=["pref", "old", "code", "pop2025"])


def cells():
    src = HF / "estat-census-mesh-250m-2020/data/parquet/T001102.parquet"
    d = duckdb.sql(f"select KEY_CODE k, sum(cast(T001102001 as int)) n from '{src}' group by 1 having n > 0").df()
    k = np.array([[int(c) for c in s] for s in d.k])
    y = (k[:, 0] * 10 + k[:, 1]) * 320 + k[:, 4] * 40 + k[:, 6] * 4 + ((k[:, 8] - 1) // 2) * 2 + (k[:, 9] - 1) // 2
    x = (k[:, 2] * 10 + k[:, 3]) * 320 + k[:, 5] * 40 + k[:, 7] * 4 + ((k[:, 8] - 1) % 2) * 2 + (k[:, 9] - 1) % 2
    d["lon"], d["lat"] = 100 + (x + 0.5) / 320, (y + 0.5) / 480
    return d


def xyz(lat, lon):
    la, lo = np.radians(np.asarray(lat, float)), np.radians(np.asarray(lon, float))
    return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)] * 6371


def sums(tree, n, pts, r):
    """点ごとの半径 r km の人口。メモリを使いすぎないよう、小分けにする。"""
    out = np.zeros(len(pts), np.int64)
    for a in range(0, len(pts), 1000):
        out[a:a + 1000] = [n[i].sum() for i in tree.query_ball_point(pts[a:a + 1000], r)]
    return out


def main():
    OUT.mkdir(exist_ok=True)
    m, (c, old) = meiji(), census()
    top = m.head(50).merge(pd.read_csv(HERE / "meiji50.csv"), on="town", how="left", validate="1:1")
    assert top.now.notna().all()
    print("51 位は", m.iloc[50].town, m.iloc[50].pop1886)
    top = top.merge(c[["city", "pop2025", "rank2025", "pref"]].rename(columns={"city": "now", "pref": "p"}), on="now", how="left")
    top = top[top.rank2025.notna()]
    assert len(top) == 50, len(top)
    own = ~top.town.isin(["首里", "伏見"])
    print("市の全体で 50 位に入る街:", int(((top.rank2025 <= 50) & own).sum()), "入らない:", top[(top.rank2025 > 50) | ~own].town.tolist())

    d = cells()
    muni = gpd.read_parquet(HF / "jp-admin-2026-09/data/municipalities.parquet")
    g = gpd.GeoDataFrame(d, geometry=gpd.points_from_xy(d.lon, d.lat), crs=muni.crs)
    j = gpd.sjoin(g, muni[["code5", "geometry"]], how="left", predicate="within")
    d["muni"] = j.code5.groupby(level=0).first()
    d["m5"] = d.muni.astype(str).str[:5]
    # 政令市の区と特別区は、市の全体へまとめる
    c5 = c.code.astype(str)
    city_of = {}
    for code, name in zip(c5, c.city):
        city_of[code] = name + "|" + code
    codes = np.array(sorted(city_of))
    def to_city(x):
        if x in city_of:
            return x
        if x[:2] == "13" and x[2] == "1":
            return "13100"
        i = np.searchsorted(codes, x) - 1  # 区の番号は、市の番号のすぐ後ろに並ぶ
        return codes[i] if i >= 0 and codes[i][:3] == x[:3] else None
    d["city"] = d.m5.map({x: to_city(x) for x in d.m5.unique() if x != "nan"})
    big = pd.DataFrame({"code": c5, "city": c.city, "pref": c.pref, "pop2025": c.pop2025, "rank2025": c.rank2025})
    keep = big[(big.pop2025 >= 50000) | big.city.isin(top.now)].copy()
    mesh_total = d.groupby("city").n.sum()
    keep["mesh"] = keep.code.map(mesh_total)
    print("メッシュの市の合計が 2025 年と 1 割より大きく違う市", keep[(keep.mesh / keep.pop2025 - 1).abs() > 0.1][["city", "pop2025", "mesh"]].values.tolist())
    P = xyz(d.lat, d.lon)
    tree, n = cKDTree(P), d.n.to_numpy()
    def around(lat, lon, r, code=None):
        idx = tree.query_ball_point(xyz([lat], [lon])[0], r)
        return int(n[idx].sum()) if code is None else int(n[idx][(d.city.to_numpy()[idx] == code)].sum())
    # 中心: 市の中のマスで、半径 1.5 km の人口がいちばん多い所
    d["near"] = sums(tree, n, P, 1.5)
    cen = d.loc[d.dropna(subset=["city"]).groupby("city").near.idxmax()].set_index("city")
    keep["lat"], keep["lon"] = keep.code.map(cen.lat), keep.code.map(cen.lon)
    for r in (3, 5, 10):
        keep[f"r{r}"] = [around(a, o, r) for a, o in zip(keep.lat, keep.lon)]
        keep[f"own{r}"] = [around(a, o, r, k) for a, o, k in zip(keep.lat, keep.lon, keep.code)]
        for t in ("r", "own"):
            keep[f"rank_{t}{r}"] = keep[f"{t}{r}"].rank(ascending=False, method="min").astype(int)
    top["code"] = top.now.map(dict(zip(keep.city, keep.code)))
    top = top.merge(keep.drop(columns=["city", "pref", "pop2025", "rank2025"]).rename(columns={"lat": "lat2", "lon": "lon2"}), on="code", how="left")
    top["shift_km"] = [np.linalg.norm(xyz([a], [b]) - xyz([e], [f])) for a, b, e, f in zip(top.lat, top.lon, top.lat2, top.lon2)]
    for r in (3, 5, 10):
        top[f"old{r}"] = [around(a, o, r) for a, o in zip(top.lat, top.lon)]
        # 自分の市の円の代わりに、昔の中心の円で順位を付け直す
        top[f"rank_old{r}"] = [1 + int((keep.loc[keep.code != k, f"r{r}"] > v).sum()) for k, v in zip(top.code, top[f"old{r}"])]
        top[f"oldown{r}"] = [around(a, o, r, k) for a, o, k in zip(top.lat, top.lon, top.code)]
        top[f"rank_oldown{r}"] = [1 + int((keep.loc[keep.code != k, f"own{r}"] > v).sum()) for k, v in zip(top.code, top[f"oldown{r}"])]
    # 円が重ならないように、全国のマスから大きい順に取る
    for r in (5,):
        near5, busy = np.zeros(len(d), np.int64), np.flatnonzero(d.near.to_numpy() > 5000)
        near5[busy] = sums(tree, n, P[busy], r)
        order, taken, picks = np.argsort(-near5), np.zeros(len(d), bool), []
        for i in order:
            if taken[i]:
                continue
            picks.append(i)
            taken[tree.query_ball_point(P[i], 2 * r)] = True
            if len(picks) == 150:
                break
        q = cKDTree(P[picks])
        dist, at = q.query(xyz(top.lat, top.lon))
        top["cluster_rank"] = np.where(dist <= r, at + 1, 999)
        pk = d.loc[picks, ["lat", "lon", "n", "city"]].assign(pop=near5[picks], rank=range(1, len(picks) + 1))
        pk["name"] = pk.city.map(city_of)
        pk.to_csv(OUT / "clusters5km.csv", index=False)
    for col in ["rank2025", "rank_r3", "rank_r5", "rank_r10", "rank_own3", "rank_own5", "rank_own10", "rank_old3", "rank_old5", "rank_old10", "rank_oldown5", "cluster_rank"]:
        ok = (top[col] <= 50) & (~top.town.isin(["首里", "伏見"]))
        print(col, int(ok.sum()), "首里と伏見も数えると", int((top[col] <= 50).sum()))
    top.to_csv(OUT / "meiji50_now.csv", index=False)
    keep.sort_values("rank2025").to_csv(OUT / "cities_now.csv", index=False)
    old.to_csv(CACHE / "old2000.csv", index=False)
    pd.set_option("display.width", 220, "display.max_rows", 200)
    print(top[["rank1886", "town", "pop1886", "now", "pop2025", "rank2025", "old5", "rank_old5", "rank_r5", "rank_own5", "rank_oldown5", "cluster_rank", "shift_km"]].round(1).to_string())
    print(keep.sort_values("rank2025").head(50)[["rank2025", "city", "pop2025", "r5", "rank_r5", "rank_own5"]].to_string())


if __name__ == "__main__":
    main()
