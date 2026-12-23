"""同じ街の中で、新幹線の駅と中心の在来線の駅の、半径 1km の人口の変化 (1995 年と 2020 年) を比べる。

再現の手順: 01 と 02 のあとに走らせる。答えは research/center-vs-station.csv。
02 の測地系の確かめで、1995 年の升は世界測地系とみなしてよいと分かっているので、そのまま使う。
"""
from pathlib import Path
import pandas as pd
HERE = Path(__file__).resolve().parent
src = (HERE / "02_change.py").read_text().split("# 1995 年の升の測地系を確かめる")[0]
g = {"__file__": str(HERE / "02_change.py")}; exec(src, g)
t = g["t"]; rows = []
for r in t[~(t.cent_min < .5) & t.cent1_km.notna()].itertuples():
    s = "2" if r.cent2_km == r.cent_min else "1"
    q = (getattr(r, f"cent{s}_x"), getattr(r, f"cent{s}_y"))
    f = lambda x, y: [g["pop"](T, *g["disc"](x, y), y) for T in (g["P95"], g["P20"])]
    a, b = f(r.x, r.y), f(*q)
    rows.append(dict(station=r.station, opened=r.opened, center=getattr(r, "cent" + s), st95=round(a[0]), st20=round(a[1]), ce95=round(b[0]), ce20=round(b[1]),
                     st_ratio=round(a[1] / a[0], 2), ce_ratio=round(b[1] / b[0], 2)))
d = pd.DataFrame(rows); d.to_csv(HERE.parent / "research/center-vs-station.csv", index=False)
print(d.sort_values("st_ratio").to_string())
print("新幹線の駅のほうが伸び率が高い", (d.st_ratio > d.ce_ratio).sum(), "/", len(d), "人口が中心の駅を超えた", d[d.st20 > d.ce20].station.tolist(), "1995 年から超えていた", d[d.st95 > d.ce95].station.tolist())
print(d[["st_ratio", "ce_ratio"]].median())
