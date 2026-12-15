"""神社の系統の分布を PNG の地図にする (確認用。動画の画ではない)。

データ:
  - REPO/tmp/.cache/shrine-names/shrines_classified.parquet (02 の出力)
  - research/data/pref_top_lineage.csv (03 の出力)
  - jp-admin-2026-09 prefectures.parquet

出力 (research/maps/):
  - pref_top_lineage.png: 都道府県ごとに、名前の付いた神社でいちばん多い系統の色
  - dots_<系統>.png: 系統ごとの点の地図 (八幡、稲荷、神明、天神、諏訪、熊野、白山、氷川、鹿島・香取、祇園)
  - dots_big6.png: 主な 6 系統を 1 枚に重ねた点の地図

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with geopandas --with matplotlib --with pyarrow \
    --with numexpr --with bottleneck python -I trial/04_maps.py
"""
import os
import duckdb
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
F = os.path.join(REPO, "tmp/.cache/shrine-names/shrines_classified.parquet")
D = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet"
OUT = os.path.abspath(os.path.join(HERE, "../research/maps"))
os.makedirs(OUT, exist_ok=True)

font_manager.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams["font.family"] = "Noto Sans CJK JP"

pref = gpd.read_parquet(D)
pref["geometry"] = pref.geometry.simplify(0.01)
c = duckdb.connect()
df = c.execute(f"SELECT kei, lon, lat FROM '{F}' WHERE pref IS NOT NULL").df()
top = c.execute(f"SELECT * FROM read_csv('{os.path.dirname(OUT)}/data/pref_top_lineage.csv', all_varchar=true)").df()

COL = {
    "八幡": "#d62728", "稲荷": "#ff7f0e", "神明 (伊勢)": "#9467bd", "天神 (天満)": "#1f77b4",
    "諏訪": "#2ca02c", "熊野": "#8c564b", "白山": "#7f7f7f", "氷川": "#17becf",
    "鹿島・香取": "#bcbd22", "祇園 (八坂・八雲・須賀・津島)": "#e377c2", "三島・大山祇": "#393b79",
    "御嶽": "#000000",
}


def base_ax():
    fig, ax = plt.subplots(figsize=(10, 10), dpi=110)
    ax.set_xlim(128.5, 146.5)
    ax.set_ylim(30.5, 45.8)
    ax.set_axis_off()
    return fig, ax


# 1. 都道府県の 1 位
m = pref.merge(top, left_on="pref_code", right_on="pref_code", how="left")
fig, ax = base_ax()
m.plot(ax=ax, color=[COL.get(k, "#dddddd") for k in m["top1"]], edgecolor="white", linewidth=0.4)
used = [k for k in COL if k in set(m["top1"])]
for k in used:
    ax.scatter([], [], color=COL[k], s=120, marker="s", label=k)
ax.legend(loc="lower right", fontsize=11, frameon=False)
ax.set_title("名前の付いた神社でいちばん多い系統 (OSM 2026-08、割合で比較)", fontsize=13)
fig.savefig(f"{OUT}/pref_top_lineage.png", bbox_inches="tight")
plt.close(fig)

# 2. 系統ごとの点
for k in ["八幡", "稲荷", "神明 (伊勢)", "天神 (天満)", "諏訪", "熊野", "白山", "氷川", "鹿島・香取",
          "祇園 (八坂・八雲・須賀・津島)"]:
    fig, ax = base_ax()
    pref.plot(ax=ax, color="#f2f2f2", edgecolor="#bbbbbb", linewidth=0.3)
    ax.scatter(df.lon, df.lat, s=0.3, color="#cccccc")
    sub = df[df.kei == k]
    ax.scatter(sub.lon, sub.lat, s=3, color=COL[k])
    ax.set_title(f"{k} の神社 {len(sub)} 社 (灰色は全神社 {len(df)} 社)", fontsize=13)
    name = k.split(" ")[0]
    fig.savefig(f"{OUT}/dots_{name}.png", bbox_inches="tight")
    plt.close(fig)

# 3. 主な 6 系統
fig, ax = base_ax()
pref.plot(ax=ax, color="#f7f7f7", edgecolor="#bbbbbb", linewidth=0.3)
for k in ["八幡", "稲荷", "神明 (伊勢)", "天神 (天満)", "諏訪", "熊野"]:
    sub = df[df.kei == k]
    ax.scatter(sub.lon, sub.lat, s=2, color=COL[k], label=f"{k} {len(sub)}")
ax.legend(loc="lower right", fontsize=11, markerscale=5, frameon=False)
fig.savefig(f"{OUT}/dots_big6.png", bbox_inches="tight")
plt.close(fig)
print("done")
