"""答えが、市の範囲と郊外の扱いでどう動くかを見る。01_rank.py を先に実行する。実行の仕方は 01 と同じ。

1. 2000 年の市町村の範囲に戻した 2025 年の人口の順位 (平成の大合併と、さいたま市などの合併の前)。
2. 中心から 5 km の円の人口の順位から、東京、大阪の真ん中から 50 km、名古屋の真ん中から 30 km より近い市を外す
   (明治の 50 の街と、三大都市そのものは残す)。都市圏の郊外の市は、となりの大きな街の人まで円に入るため。
"""
import re
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd

HERE = Path(__file__).parent
OUT = HERE / "out"
OLD = {"特別区部": "特別区部", "上越市": "上越市", "伊勢市": "伊勢市"}


def main():
    ws = openpyxl.load_workbook("tmp/.cache/lost-rail-cities/census2025_1-1.xlsx", read_only=True).worksheets[0]
    rows = []
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if i < 15 or r[0] == "a" or not isinstance(r[7], (int, float)):
            continue
        name = r[6].split("_", 1)[1]
        if r[0] == "9":
            rows.append((r[4][3:], re.search(r"旧：(.+?)）", name).group(1), r[7]))
        elif r[0] in "123" and r[3] == "2000":
            rows.append((r[4][3:], name, r[7]))
    d = pd.DataFrame(rows, columns=["pref", "city", "n"]).drop_duplicates()
    print("2000 年の範囲の市町村", len(d), "人口の合計", d.n.sum())
    d["rank"] = d.n.rank(ascending=False, method="min").astype(int)
    t = pd.read_csv(OUT / "meiji50_now.csv")
    t = t.merge(d.rename(columns={"pref": "p", "city": "now", "n": "n2000", "rank": "rank2000"}), on=["p", "now"], how="left")
    own = ~t.town.isin(["首里", "伏見"])
    print("2000 年の範囲で 50 位に入る街", int(((t.rank2000 <= 50) & own).sum()), "値なし", t[t.n2000.isna()].town.tolist())
    print("出入り", t[own & ((t.rank2000 <= 50) != (t.rank2025 <= 50))][["town", "rank2025", "rank2000", "n2000"]].values.tolist())
    print(t[["town", "rank2025", "rank2000", "pop2025", "n2000"]].to_string())
    print(d.sort_values("rank").head(52).to_string())
    c = pd.read_csv(OUT / "cities_now.csv")
    km = lambda a, b: np.hypot((c.lat - a) * 111.2, (c.lon - b) * 111.3 * np.cos(np.radians(c.lat)))
    near = (km(35.684, 139.774) < 50) | (km(34.690, 135.501) < 50) | (km(35.172, 136.900) < 30)
    keep = c[~near | c.city.isin(t.now)].copy()
    print("外した市", int((near & ~c.city.isin(t.now)).sum()))
    for k in ("r3", "r5", "r10"):
        keep["rk"] = keep[k].rank(ascending=False, method="min").astype(int)
        m = dict(zip(keep.city, keep.rk))
        t["rk_" + k] = t.now.map(m)
        print(k, "郊外を外すと 50 位に入る街", int(((t["rk_" + k] <= 50) & own).sum()), "ほかに入った市", keep[(keep.rk <= 50) & ~keep.city.isin(t.now)].sort_values("rk").city.tolist())
        print("   外れた街", t[(t["rk_" + k] > 50) | ~own][["town", "rk_" + k]].values.tolist())
    t.to_csv(OUT / "boundary.csv", index=False)


if __name__ == "__main__":
    main()
