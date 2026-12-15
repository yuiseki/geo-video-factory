"""物差しと海岸線の長さの関係 (リチャードソンの図) を描く。

入力: trial/out/pref_rulers.json (pref_rulers.py の出力)
出力: trial/out/richardson_japan.png
使い方:
  systemd-run --user --scope -q -p MemoryMax=2G -p MemorySwapMax=0 -p CPUQuota=100% -- \
    uv run --no-project --with matplotlib python -I trial/plot_richardson.py trial/out
"""
import json
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

OUT = sys.argv[1]
for f in font_manager.findSystemFonts():
    if "NotoSansCJK" in f or "NotoSansJP" in f:
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
        break
d = json.load(open(f"{OUT}/pref_rulers.json"))
R = d["rulers_m"]
fig, ax = plt.subplots(figsize=(8, 5.5), dpi=150)
ax.plot(R, d["total_km"], "o-", color="#222", lw=2.5, label="日本全体")
for name, c in [("長崎県", "#d62728"), ("東京都", "#9467bd"), ("岩手県", "#ff7f0e"), ("北海道", "#1f77b4"), ("秋田県", "#2ca02c")]:
    v = d["by_pref_km"][name]["km"]
    ax.plot(R[:-1], [x * 8 for x in v[:-1]], "o--", color=c, lw=1.2, ms=3,
            label=f"{name} (x8、D={d['by_pref_km'][name]['D_100m_10km']})")
ax.axhline(35268, color="#888", lw=0.8)
ax.text(12, 36500, "国交省の海岸統計 35,268 km", color="#555", fontsize=8)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlabel("物差しの長さ (m)")
ax.set_ylabel("海岸線の長さ (km)")
ax.set_title("物差しを細かくするほど、日本の海岸線は伸びる (OSM 2026-08)")
ax.legend(fontsize=8)
ax.grid(True, which="both", alpha=0.3)
fig.tight_layout()
fig.savefig(f"{OUT}/richardson_japan.png")
print("ok")
