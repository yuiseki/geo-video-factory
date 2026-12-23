"""奈良県と滋賀県のすき間と、奈良県から海までの最短を 1 枚の地図にする。

再現の手順 (リポジトリの根で実行。先に 01 を流す):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/landlocked-nara/trial/04_gap_map.py
"""
import json
from pathlib import Path

import geopandas as gpd
import matplotlib
import pyproj

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = "Noto Sans CJK JP"
HERE = Path(__file__).resolve()
ROOT = HERE.parents[4]
g = gpd.read_file(ROOT / "tmp/.cache/landlocked-nara/pref_simple.gpkg")
d = json.load(open(HERE.parent / "out/distances.json"))
tf = pyproj.Transformer.from_crs(4326, g.crs, always_xy=True)
E8 = list(d["coast"])
col = g.pref.map(lambda p: "#d1495b" if p == "奈良県" else "#2e86ab" if p in E8 else "#e9e6df")
fig, axs = plt.subplots(1, 2, figsize=(16, 9))
for ax in axs:
    g.plot(ax=ax, color=col, edgecolor="#8d887c", linewidth=0.7)
    ax.axis("off")


def seg(ax, a, b, t, dx):
    xs, ys = tf.transform([a[1], b[1]], [a[0], b[0]])
    ax.plot(xs, ys, color="black", lw=3)
    ax.annotate(t, (xs[1], ys[1]), xytext=(dx, 0), textcoords="offset points", fontsize=14, va="center",
                bbox=dict(fc="white", ec="none", alpha=0.85))


def view(ax, lon0, lon1, lat0, lat1):
    x, y = tf.transform([lon0, lon1], [lat0, lat1])
    ax.set_xlim(*x)
    ax.set_ylim(*y)


gap = d["gaps"]["滋賀県"]
near = d["coast"]["奈良県"]["nearest"]
seg(axs[0], gap["from"], gap["to"], f"奈良県と滋賀県の間 {gap['km']:.1f} km", 20)
seg(axs[0], near["from"], near["to"], f"奈良県から海まで 約 {near['km']:.0f} km", 20)
view(axs[0], 134.9, 137.3, 33.4, 35.8)
seg(axs[1], gap["from"], gap["to"], f"{gap['km']:.1f} km", 15)
view(axs[1], 135.8, 136.3, 34.62, 34.95)
for t, lon, lat in [("奈良市", 135.93, 34.70), ("京都府南山城村", 135.985, 34.775), ("三重県伊賀市", 136.14, 34.77), ("滋賀県甲賀市", 136.1, 34.88)]:
    x, y = tf.transform(lon, lat)
    axs[1].annotate(t, (x, y), ha="center", fontsize=15)
axs[0].set_title("奈良県だけが離れている", fontsize=16)
axs[1].set_title("すき間には京都府と三重県がある", fontsize=16)
fig.text(0.02, 0.01, "境界: jp-admin-2026-09 (国勢調査 2020 の小地域境界を加工)", fontsize=10)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(HERE.parent / "out/gap.png", dpi=80)
