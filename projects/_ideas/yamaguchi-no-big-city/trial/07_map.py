"""確認用の地図とグラフ 1 枚。02、04、06 を先に動かす。

出力: trial/out/map_yamaguchi.png
実行: HF_DATA=<HF のデータの置き場> systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
  python3 projects/_ideas/yamaguchi-no-big-city/trial/07_map.py
"""
import math
import os
from pathlib import Path

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path.cwd()
OUT = ROOT / "projects/_ideas/yamaguchi-no-big-city/trial/out"
plt.rcParams["font.family"] = "Noto Sans CJK JP"
X0, X1, Y0, Y1 = 130.35, 132.75, 33.55, 34.65
PLACES = {"下関": (130.922, 33.951), "北九州": (130.883, 33.887), "宇部": (131.247, 33.952), "山口": (131.474, 34.178), "防府": (131.563, 34.051),
          "周南": (131.803, 34.052), "岩国": (132.225, 34.167), "萩": (131.399, 34.408), "広島": (132.459, 34.385)}


def main():
    m = gpd.read_parquet(Path(os.environ["HF_DATA"]) / "jp-admin-2026-09/data/municipalities.parquet").cx[X0:X1, Y0:Y1]
    d = pd.read_parquet(ROOT / "tmp/.cache/yamaguchi-no-big-city/components_2000.parquet")
    d = d[d.lon.between(X0, X1) & d.lat.between(Y0, Y1)]
    fig = plt.figure(figsize=(18, 15))
    a = fig.add_axes([0.03, 0.42, 0.94, 0.54])
    a.set_facecolor("#dbe7ef")
    yam = m["pref"] == "山口県"
    m[~yam].plot(ax=a, color="#e9e9e6", edgecolor="#e9e9e6", linewidth=0.3)
    m[yam].plot(ax=a, color="#fbf7ea", edgecolor="#c9c2a8", linewidth=0.4)
    a.scatter(d.lon, d.lat, s=5, marker="s", c="#d1495b", linewidths=0)
    k = math.cos(math.radians(33.95))
    t = [i * math.pi / 90 for i in range(181)]
    a.plot([130.922 + 20 / (111.32 * k) * math.cos(x) for x in t], [33.951 + 20 / 110.9 * math.sin(x) for x in t], color="#1d3557", lw=2)
    a.text(130.70, 34.15, "下関駅から 20 km\n約 100 万人\n77% が福岡県側", fontsize=14, color="#1d3557", ha="right")
    for n, (x, y) in PLACES.items():
        a.annotate(n, (x, y), xytext=(0, 16 if n != "北九州" else -30), textcoords="offset points", fontsize=17, ha="center", weight="bold",
                   bbox={"fc": "white", "ec": "none", "alpha": 0.8, "pad": 1.5})
    a.set(xlim=(X0, X1), ylim=(Y0, Y1), xticks=[], yticks=[])
    a.set_aspect(1 / k)
    a.set_title("人口 2,000 人/km² 以上の 250 m メッシュ (2020 年国勢調査)。淡い黄色が山口県", fontsize=17)
    h = pd.read_csv(OUT / "history_share.csv")
    b = fig.add_axes([0.06, 0.05, 0.40, 0.31])
    b.plot(h.year, h.share * 100, "o-", color="#d1495b", label="山口県 (下関市)")
    b.plot(h.year, h.median_share * 100, "o-", color="#777", label="道府県の中央値")
    b.set_title("県内 1 位の市が、県の人口に占める割合 (%)", fontsize=15)
    b.set_ylim(0)
    b.legend(fontsize=13)
    c = fig.add_axes([0.54, 0.05, 0.42, 0.31])
    t = pd.read_csv(OUT / "cities.csv").set_index("city").drop(columns="pref").T
    t.index = t.index.astype(int)
    five = t[["門司市", "小倉市", "若松市", "戸畑市", "北九州市"]].sum(axis=1, min_count=1).where(t.index <= 1960, t["北九州市"])
    for s, n, col in ((t["福岡市"], "福岡市", "#1d3557"), (five, "北九州市 (1960 年までは旧 5 市の合計)", "#457b9d"), (t["下関市"], "下関市", "#d1495b")):
        s = s.sort_index()
        c.plot(s.index, s / 1e4, "o-", color=col, label=n)
    c.set_title("海峡の両岸と福岡市の人口 (万人、その年の境界)", fontsize=15)
    c.legend(fontsize=13)
    fig.savefig(OUT / "map_yamaguchi.png", dpi=90)


if __name__ == "__main__":
    main()
