"""02 の結果 (research/islands_population.csv) から、文書に書く数を出す。

使い方: python3 projects/_ideas/artificial-islands/trial/03_summary.py
"""
from pathlib import Path

import pandas as pd

d = pd.read_csv(Path(__file__).resolve().parents[1] / "research/islands_population.csv", keep_default_na=False)
for c in ("p2025", "p2020", "p2000", "mesh2020", "area", "gap_m", "lon", "lat", "po65_2025", "pu15_2025"):
    d[c] = pd.to_numeric(d[c], errors="coerce")
i, u = d[d["判定"] == "in"].copy(), d[d["判定"] == "unknown"]
air = i["使い道か理由"].eq("空港")
print("数える", len(i), "空港", air.sum(), "面積", i.area.sum().round(1), "未確認", len(u))
print("人口 2025", i.p2025.sum().round(), "2020", i.p2020.sum().round(), "メッシュ 2020", i.mesh2020.sum().round(), "未確認の人口", u.p2025.sum().round())
for t in (1, 10, 100, 1000, 10000):
    k = i.p2025 >= t
    print(f"{t} 人以上 {k.sum()} 島  それ未満の割合 {100 * (1 - k.mean()):.1f}%  空港を除く {100 * (1 - k[~air].mean()):.1f}%  未確認も足す {(u.p2025 >= t).sum()} 島  面積 {i.area[k].sum():.1f}")
print("2020 年に 1 人以上", (i.p2020 >= 1).sum(), "0 人", (i.p2020 < 1).sum(), "面積", i.area[i.p2020 < 1].sum(), "空港を除く 0 人", (i.p2020[~air] < 1).sum(), "メッシュも 0", ((i.p2020 < 1) & (i.mesh2020 < 1)).sum())
i["地方"] = i["名前"].str.split().str[0]
r = i.groupby("地方").agg(n=("p2025", "size"), p=("p2025", "sum"), area=("area", "sum"), p2000=("p2000", "sum")).sort_values("p", ascending=False)
print(r.head(14).round(1).to_string())
print("上位 10 島の割合", i.p2025.nlargest(10).sum() / i.p2025.sum())
for m in (30, 50, 100, 150, 200, 500):  # 岸が近くに見つからない (NaN) 島は、遠い島として入れる
    k = ~(i.gap_m < m)
    print(f"自然の陸とそれに続く陸まで {m} m 以上: {k.sum()} 島 {i.p2025[k].sum():.0f} 人、100 人以上 {(i.p2025[k] >= 100).sum()} 島")
e = i[i["地方"] != "東京"]
print("東京の外で人の多い島", e.nlargest(8, "p2025")[["名前", "p2025"]].values.tolist())
print("面積の大きい順", i.nlargest(15, "area")[["名前", "area", "p2025", "使い道か理由"]].values.tolist())
print("使い道", i["使い道か理由"].value_counts().to_dict())
i["o"] = 100 * i.po65_2025 / i.p2025; i["y"] = 100 * i.pu15_2025 / i.p2025
print(i[i.p2025 > 1000].sort_values("o")[["名前", "p2000", "p2020", "p2025", "o", "y", "area"]].round(1).to_string())
