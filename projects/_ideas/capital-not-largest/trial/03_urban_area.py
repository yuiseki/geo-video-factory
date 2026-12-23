"""市の境界を使わずに、県庁のある街が県内でいちばん大きいかを数える。人口集中地区 (DID) と 250m メッシュの 2 通り。

再現の手順
1. 国土数値情報「人口集中地区 2020 年」(A16-20) の 47 都道府県分の GeoJSON を tmp/.cache/capital-not-largest/did/ に置く。
2. 環境変数 HF_DATA に、公開データの置き場 (estat-census-mesh-250m-2020 と jp-admin-2026-09 があるフォルダ) を入れる。
3. リポジトリの根で実行する。
   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     python3 projects/_ideas/capital-not-largest/trial/03_urban_area.py

DID は市町村の中で区切られるので、市ごとの DID の合計と、いちばん大きな DID の 1 つの 2 通りで見る。
ひと続きの市街地は、250m のマスの人口密度がしきい値以上のマスを、8 方向のとなりでつないだもの。
県の中の人口だけを足す (東京のまわりは県をまたいでつながるため)。県庁の位置は小数第 3 位までの手入力で、
県庁のある市の中に入るかを確かめてから使う。
県庁から 2 km 以内にかかる市街地のうち、いちばん大きいものを、県庁のある市街地とする (郊外へ移った県庁があるため)。
"""
import json
import os
import re
from collections import defaultdict
from pathlib import Path

import duckdb
import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ROOT = Path.cwd()
CACHE = ROOT / "tmp/.cache/capital-not-largest"
OUT = ROOT / "projects/_ideas/capital-not-largest/trial/out"
HF = Path(os.environ["HF_DATA"])
OFFICE = {
    1: ("札幌市", 43.064, 141.347), 2: ("青森市", 40.824, 140.740), 3: ("盛岡市", 39.704, 141.153), 4: ("仙台市", 38.269, 140.872),
    5: ("秋田市", 39.719, 140.102), 6: ("山形市", 38.240, 140.363), 7: ("福島市", 37.750, 140.468), 8: ("水戸市", 36.341, 140.447),
    9: ("宇都宮市", 36.566, 139.884), 10: ("前橋市", 36.391, 139.060), 11: ("さいたま市", 35.857, 139.649), 12: ("千葉市", 35.605, 140.123),
    13: ("新宿区", 35.689, 139.692), 14: ("横浜市", 35.448, 139.643), 15: ("新潟市", 37.902, 139.023), 16: ("富山市", 36.695, 137.211),
    17: ("金沢市", 36.594, 136.626), 18: ("福井市", 36.065, 136.222), 19: ("甲府市", 35.664, 138.568), 20: ("長野市", 36.651, 138.181),
    21: ("岐阜市", 35.391, 136.722), 22: ("静岡市", 34.977, 138.383), 23: ("名古屋市", 35.180, 136.907), 24: ("津市", 34.730, 136.509),
    25: ("大津市", 35.004, 135.868), 26: ("京都市", 35.021, 135.756), 27: ("大阪市", 34.686, 135.520), 28: ("神戸市", 34.691, 135.183),
    29: ("奈良市", 34.685, 135.833), 30: ("和歌山市", 34.226, 135.167), 31: ("鳥取市", 35.504, 134.238), 32: ("松江市", 35.472, 133.051),
    33: ("岡山市", 34.662, 133.935), 34: ("広島市", 34.396, 132.459), 35: ("山口市", 34.186, 131.471), 36: ("徳島市", 34.066, 134.559),
    37: ("高松市", 34.340, 134.043), 38: ("松山市", 33.842, 132.766), 39: ("高知市", 33.560, 133.531), 40: ("福岡市", 33.606, 130.418),
    41: ("佐賀市", 33.249, 130.299), 42: ("長崎市", 32.750, 129.867), 43: ("熊本市", 32.790, 130.742), 44: ("大分市", 33.238, 131.613),
    45: ("宮崎市", 31.911, 131.424), 46: ("鹿児島市", 31.560, 130.558), 47: ("那覇市", 26.212, 127.681)}


def report(label, by_pref, capital_key):
    """by_pref: 県 -> {名前: 人口}。県庁の名前が 1 位でない県を出す。"""
    n = 0
    for p in range(1, 48):
        if p == 13:
            continue
        rank = sorted(by_pref[p].items(), key=lambda kv: -kv[1])
        names = [k for k, _ in rank]
        key = capital_key(p)
        r = names.index(key) + 1 if key in names else None
        if r != 1:
            n += 1
            print(f"  {OFFICE[p][0]} {r}位", [(str(k), int(v)) for k, v in rank[:4]])
    print(f"{label}: {n} 道府県\n")


def did():
    total, largest = defaultdict(lambda: defaultdict(int)), defaultdict(lambda: defaultdict(int))
    for p in range(1, 48):
        for f in json.load(open(CACHE / f"did/A16-20_{p:02d}_DID.geojson"))["features"]:
            a = f["properties"]
            city = re.sub(r"(?<=市).+区$", "", a["A16_003"])  # 政令指定都市の区は市にまとめる
            total[p][city] += a["A16_005"] or 0
            largest[p][city] = max(largest[p][city], a["A16_005"] or 0)
    print("DID の市ごとの名前の例", list(total[14])[:4])
    report("市ごとの DID 人口の合計", total, lambda p: OFFICE[p][0])
    report("いちばん大きな DID の 1 つ", largest, lambda p: OFFICE[p][0])


def key_to_ij(k):
    """250m メッシュ (10 桁) を、南北と東西の通し番号に直す。"""
    d = np.array([[int(c) for c in s] for s in k], dtype=np.int64)
    y = (d[:, 0] * 10 + d[:, 1]) * 320 + d[:, 4] * 40 + d[:, 6] * 4 + ((d[:, 8] - 1) // 2) * 2 + (d[:, 9] - 1) // 2
    x = (d[:, 2] * 10 + d[:, 3]) * 320 + d[:, 5] * 40 + d[:, 7] * 4 + ((d[:, 8] - 1) % 2) * 2 + (d[:, 9] - 1) % 2
    return y, x


def lonlat(y, x):
    return 100 + (x + 0.5) / 320, (y + 0.5) / 320 / 1.5


def mesh(threshold, muni):
    src = HF / "estat-census-mesh-250m-2020/data/parquet/T001102.parquet"
    d = duckdb.sql(f"select cast(prefecture as int) p, KEY_CODE k, cast(T001102001 as int) n from '{src}'").df()
    cell = d.groupby("k").n.sum()
    dense = cell[cell >= threshold / 16].index
    y, x = key_to_ij(list(dense))
    idx = pd.Series(np.arange(len(dense)), index=pd.MultiIndex.from_arrays([y, x]))
    rows, cols = [], []
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        j = idx.reindex(pd.MultiIndex.from_arrays([y + dy, x + dx])).to_numpy()
        ok = ~np.isnan(j)
        rows.append(np.flatnonzero(ok))
        cols.append(j[ok].astype(int))
    rows, cols = np.concatenate(rows), np.concatenate(cols)
    _, lab = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(dense),) * 2), directed=False)
    lon, lat = lonlat(y, x)
    c = pd.DataFrame({"k": dense, "lab": lab, "lon": lon, "lat": lat})
    c = d.merge(c, on="k")
    g = gpd.GeoDataFrame(c, geometry=gpd.points_from_xy(c.lon, c.lat), crs=6668)
    c["city"] = gpd.sjoin(g, muni[["nm", "geometry"]], how="left", predicate="within")["nm"].groupby(level=0).first()
    by, office_lab, names = defaultdict(dict), {}, {}
    for p, gp in c.groupby("p"):
        for l, gl in gp.groupby("lab"):
            by[p][l] = gl.n.sum()
        top = sorted(by[p], key=lambda l: -by[p][l])[:6]
        cap, la, lo = OFFICE[p]
        dist = np.hypot((gp.lon - lo) * 91, (gp.lat - la) * 111)
        near = gp.lab[dist < 2].unique()
        office_lab[p] = max(near, key=lambda l: by[p][l])
        for l in set(top + [office_lab[p]]):
            s = gp[gp.lab == l].groupby("city").n.sum().sort_values(ascending=False)
            names[(p, l)] = "+".join(s.index[:3]) + f" #{l}"
    named = {p: {names.get((p, l), str(l)): v for l, v in by[p].items()} for p in by}
    report(f"ひと続きの市街地 (1 平方 km に {threshold} 人以上)", named, lambda p: names[(p, office_lab[p])])
    return c, office_lab


def main():
    muni = gpd.read_parquet(HF / "jp-admin-2026-09/data/municipalities.parquet")
    muni["nm"] = muni["city"].where(muni["city"].notna() & (muni["city"] != ""), muni["name"])
    muni = muni.set_crs(6668, allow_override=True)
    pts = gpd.GeoDataFrame([{"p": p, "cap": v[0]} for p, v in OFFICE.items()],
                           geometry=gpd.points_from_xy([v[2] for v in OFFICE.values()], [v[1] for v in OFFICE.values()]), crs=6668)
    hit = gpd.sjoin(pts, muni[["nm", "ward", "geometry"]], how="left", predicate="within")
    bad = hit[(hit.nm != hit.cap) & (hit.cap != "新宿区")]
    print("県庁の位置が市の外にある物:", len(bad), bad[["cap", "nm"]].values.tolist())
    did()
    for t in (4000, 2000, 1000):
        c, office = mesh(t, muni)
        if t == 4000:
            c.assign(office=c.apply(lambda r: office[r.p] == r.lab, axis=1)).to_parquet(CACHE / "mesh_components.parquet")


if __name__ == "__main__":
    main()
