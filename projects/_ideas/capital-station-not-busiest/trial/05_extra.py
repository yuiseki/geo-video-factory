"""市の名前の駅の順位、県庁に近い駅、市の中への集まり方、昔の庁舎からの距離、年ごとの動きをまとめる。

再現: 04 のあとに、OSM_PARQUET を 04 と同じにして、同じ囲みで python3 このファイル。
"""
import importlib.util
import os
from pathlib import Path

import duckdb
import pandas as pd
from pyproj import Transformer

spec = importlib.util.spec_from_file_location("a", Path(__file__).with_name("02_answer.py"))
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
OUT, CACHE = a.OUT, a.CACHE


def main():
    t = pd.read_csv(OUT / "ranks_2024.csv")
    c = pd.read_csv(OUT / "capital_city_stations.csv")
    print("名前の駅が無い市:", c[c.namesake.isna()].cap.tolist())
    print("市の中で名前の駅が 1 番ではない:", c[c.namesake_rank > 1][["cap", "namesake", "namesake_n", "namesake_rank", "first", "first_n"]].to_string())
    top = dict(zip(t.pref_i, t.top))
    c["pi"] = range(1, 48)
    print("県庁に直線で最も近い駅が県の 1 番:", [r.cap for r in c.itertuples() if top[r.pi].split("/")[0] == r.nearest])
    d = pd.read_parquet(CACHE / "stations.parquet")
    d["muni"] = d.city.fillna(d.name_y)
    d["pi"] = d.pref_code.astype(int)
    rows = []
    for r in c.itertuples():
        if r.pi == 13:
            continue
        x = d[(d.pi == r.pi) & (d.muni == r.cap)].groupby("grp").n2024.sum()
        rows.append((r.cap, r.first, int(x.max()), int(x.sum()), round(100 * x.max() / x.sum(), 1)))
    s = pd.DataFrame(rows, columns=["cap", "first", "n", "city_sum", "share"]).sort_values("share")
    s.to_csv(OUT / "city_share.csv", index=False)
    print(s.head(8).to_string(), "\n中央値", s.share.median())
    y = pd.read_csv(OUT / "answers_by_year.csv")
    p = y[y.outside].pivot_table(index="pref", columns=["how", "year"], values="ratio")
    print(p.round(2).to_string())
    con = duckdb.connect()
    back = Transformer.from_crs(3857, 4326, always_xy=True).transform
    D = os.environ["OSM_PARQUET"]
    old = {"水戸": ("茨城県", ["茨城県三の丸庁舎", "三の丸庁舎"]), "熊本": ("熊本県", ["熊本桜町バスターミナル", "サクラマチ クマモト", "SAKURA MACHI Kumamoto"]), "岐阜": ("岐阜県", ["岐阜総合庁舎", "旧岐阜県庁舎", "岐阜県岐阜総合庁舎", "みんなの森 ぎふメディアコスモス"]), "山形": ("山形県", ["文翔館", "山形県郷土館 文翔館", "山形県郷土館"])}
    for st, (pref, names) in old.items():
        q = []
        for f in ("polygon", "point"):
            q += con.execute(f"select name, (bbox.xmin+bbox.xmax)/2, (bbox.ymin+bbox.ymax)/2 from read_parquet('{D}/planet_osm_{f}.parquet') where name in ({','.join(repr(n) for n in names)})").fetchall()
        x = d[(d.pref == pref) & (d.name_x == st)]
        for n, u, v in q:
            lo, la = back(u, v)
            print(st, n, round(float(a.km(x.lat.mean(), x.lon.mean(), la, lo)), 2), "km (直線)")


if __name__ == "__main__":
    main()
