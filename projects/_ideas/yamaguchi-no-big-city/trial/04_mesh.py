"""ひと続きの市街地の大きさを 250m メッシュの人口で測り、47 都道府県で比べる。下関駅のまわりの人口も、県境で分けて数える (2020 年)。

再現の手順
1. 環境変数 HF_DATA に、公開データの置き場 (estat-census-mesh-250m-2020 と jp-admin-2026-09 があるフォルダ) を入れる。
2. projects/_ideas/capital-not-largest/trial/03_urban_area.py を使う (番号の直し方と、マスのつなぎ方の関数を読み込む)。
3. リポジトリの根で実行する。
   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     python3 projects/_ideas/yamaguchi-no-big-city/trial/04_mesh.py

ひと続きの市街地は、人口密度がしきい値以上の 250m のマスを、8 方向のとなりでつないだもの。海をはさむとつながらない。
県の中の人口だけを足した値と、県境をまたいだ全部の値の両方を出す。
"""
import importlib.util
import os
from pathlib import Path

import duckdb
import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ROOT = Path.cwd()
CACHE = ROOT / "tmp/.cache/yamaguchi-no-big-city"
OUT = ROOT / "projects/_ideas/yamaguchi-no-big-city/trial/out"
HF = Path(os.environ["HF_DATA"])
spec = importlib.util.spec_from_file_location("urban", ROOT / "projects/_ideas/capital-not-largest/trial/03_urban_area.py")
U = importlib.util.module_from_spec(spec)
spec.loader.exec_module(U)
STATION = {"下関駅": (33.9500, 130.9222), "岩国駅": (34.1713, 132.2241), "徳山駅": (34.0514, 131.8022), "新山口駅": (34.0937, 131.3967),
           "博多駅": (33.5897, 130.4207), "郡山駅": (37.3983, 140.3883), "四日市駅 (近鉄)": (34.9668, 136.6187), "青森駅": (40.8287, 140.7347),
           "浜松駅": (34.7037, 137.7349), "松山市駅": (33.8357, 132.7637), "鹿児島中央駅": (31.5838, 130.5413)}


def components(cell, t):
    dense = cell[cell >= t / 16].index
    y, x = U.key_to_ij(list(dense))
    idx = pd.Series(np.arange(len(dense)), index=pd.MultiIndex.from_arrays([y, x]))
    a, b = [], []
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        j = idx.reindex(pd.MultiIndex.from_arrays([y + dy, x + dx])).to_numpy()
        ok = ~np.isnan(j)
        a.append(np.flatnonzero(ok))
        b.append(j[ok].astype(int))
    a, b = np.concatenate(a), np.concatenate(b)
    _, lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(len(dense),) * 2), directed=False)
    return pd.Series(lab, index=dense)


def main():
    src = HF / "estat-census-mesh-250m-2020/data/parquet/T001102.parquet"
    d = duckdb.sql(f"select cast(prefecture as int) p, KEY_CODE k, cast(T001102001 as int) n from '{src}'").df()
    cell = d.groupby("k").n.sum()
    y, x = U.key_to_ij(list(cell.index))
    lon, lat = U.lonlat(y, x)
    pos = pd.DataFrame({"lon": lon, "lat": lat}, index=cell.index)
    d = d.join(pos, on="k")
    ptot = d.groupby("p").n.sum()
    muni = gpd.read_parquet(HF / "jp-admin-2026-09/data/municipalities.parquet")
    muni["nm"] = muni["city"].where(muni["city"].notna() & (muni["city"] != ""), muni["name"])
    muni = muni.set_crs(6668, allow_override=True)
    names = {i: n for i, n in enumerate(
        "北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 "
        "山梨県 長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 "
        "香川県 愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県".split(), 1)}
    table = []
    for t in (4000, 2000, 1000):
        lab = components(cell, t)
        e = d[d.k.isin(lab.index)].copy()
        e["lab"] = e.k.map(lab)
        by = e.groupby(["p", "lab"]).n.sum().sort_values(ascending=False)
        whole = e.groupby("lab").n.sum()
        res = []
        for p in range(1, 48):
            v = by[p]
            res.append((v.iloc[0], v.iloc[0] / ptot[p], p, whole[v.index[0]], int((v >= 20000).sum())))
            table.append([t, names[p], int(v.iloc[0]), round(v.iloc[0] / ptot[p] * 100, 1), int(whole[v.index[0]]), int((v >= 20000).sum())])
        a = sorted(res)
        b = sorted(res, key=lambda r: r[1])
        print(f"\n1 平方 km に {t} 人以上。県内で最大の市街地が小さい順:", [f"{names[r[2]]}{r[0]:,}" for r in a[:8]])
        print("山口県", [r[2] for r in a].index(35) + 1, "番目、割合の小さい順では", [r[2] for r in b].index(35) + 1, [f"{names[r[2]]}{r[1]:.1%}" for r in b[:8]])
        g = e[e.p == 35]
        top = by[35].head(12)
        g = g[g.lab.isin(top.index)]
        gg = gpd.GeoDataFrame(g, geometry=gpd.points_from_xy(g.lon, g.lat), crs=6668)
        gg["city"] = gpd.sjoin(gg, muni[["nm", "geometry"]], how="left", predicate="within")["nm"].groupby(level=0).first()
        for l, n in top.items():
            s = gg[gg.lab == l]
            c = s.groupby("city").n.sum().sort_values(ascending=False)
            print("  ", f"{n:,}", f"(県の外も入れると {whole[l]:,})", " ".join(f"{k}{v:,}" for k, v in c.items()),
                  f"中心 {np.average(s.lat, weights=s.n):.3f},{np.average(s.lon, weights=s.n):.3f}")
        if t == 2000:
            for p in (7, 22, 24, 2, 8, 10, 20, 38, 33):
                print("  比べる県", names[p], [f"{n:,}" for n in by[p].head(6)])
            k = e.groupby("lab").n.sum().sort_values(ascending=False)
            fk = e[(e.p == 40)].groupby("lab").n.sum().sort_values(ascending=False).head(3)
            print("  福岡県の大きい市街地", fk.to_dict())
            e[["k", "p", "n", "lon", "lat", "lab"]].to_parquet(CACHE / "components_2000.parquet")
    pd.DataFrame(table, columns=["threshold", "pref", "largest", "share_pct", "largest_with_neighbours", "n_over_20k"]).to_csv(OUT / "urban_blobs.csv", index=False)
    print("\n駅のまわりの人口 (県ごと)")
    for s, (la, lo) in STATION.items():
        km = np.hypot((d.lon - lo) * 111.32 * np.cos(np.radians(la)), (d.lat - la) * 110.95)
        for r in (10, 20, 30):
            v = d[km <= r].groupby("p").n.sum().sort_values(ascending=False)
            print(s, f"{r}km", f"{v.sum():,}", {names[p]: f"{n:,}" for p, n in v.items()})


if __name__ == "__main__":
    main()
