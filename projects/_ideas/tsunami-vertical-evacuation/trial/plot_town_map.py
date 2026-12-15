"""1 市町の浸水想定区域の住宅を、「いちばん近い逃げ場までの直線距離」で色分けした確認用の地図 (PNG)。

データ: CACHE/bldg/<code>.parquet (PLATEAU LOD1 の属性)、CACHE/shelters/<code>.json (地理院の指定緊急避難場所 津波)。
方法: analyze_refuge_reach.py と同じ基準で、区域の外 / RC の高い建物 / 指定の避難場所 を出し、
  左: 区域の外だけを逃げ場にした距離、右: 3 種類すべてを逃げ場にした距離、で住宅の点を塗る。
  動画の画の下書きで、地図の正確な表現は Production で PLATEAU++ で作り直す。
使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with scipy --with pandas --with 'numpy<2' --with matplotlib python -I plot_town_map.py 22212 焼津市
  出力: trial/out/map_<code>.png
"""
import json
import math
import sys
from pathlib import Path

import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[3] / "tmp/.cache/tsunami-vertical-evacuation"
for f in font_manager.findSystemFonts():
    if "NotoSansCJK-Regular" in f:
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = "Noto Sans CJK JP"
        break


def main():
    code, name = sys.argv[1], sys.argv[2]
    b = duckdb.connect().execute(f"select * from '{CACHE}/bldg/{code}.parquet' where lon is not null").fetchdf()
    lat0 = b.lat.mean()
    k = 111320 * math.cos(math.radians(lat0))
    P = np.c_[b.lon * k, b.lat * 110950]
    inz = (b.tsunami_depth.fillna(0) > 0).values
    depth = b.tsunami_depth.fillna(0)
    rc = b.structure.isin(["鉄筋コンクリート造", "鉄骨鉄筋コンクリート造"])
    need = np.maximum(3, np.ceil(depth) + 1)
    use = (rc & (b.usage.fillna("") != "住宅") & (b.storeys >= need) & (b.height >= depth + 3)).values & inz
    res = b.usage.fillna("").str.contains("住宅").values & inz
    sh = json.loads((CACHE / "shelters" / f"{code}.json").read_text())
    S = np.c_[[s["lon"] * k for s in sh], [s["lat"] * 110950 for s in sh]] if sh else np.empty((0, 2))
    d_out = cKDTree(P[~inz]).query(P[res])[0]
    d_all = d_out.copy()
    if use.any():
        d_all = np.minimum(d_all, cKDTree(P[use]).query(P[res])[0])
    if len(S):
        d_all = np.minimum(d_all, cKDTree(S).query(P[res])[0])
    fig, axes = plt.subplots(1, 2, figsize=(16, 9), dpi=120)
    for ax, d, title in [(axes[0], d_out, "区域の外まで"), (axes[1], d_all, "外・高い建物・避難場所まで")]:
        ax.scatter(b.lon[~inz], b.lat[~inz], s=0.2, c="#cccccc")
        sc = ax.scatter(b.lon[res], b.lat[res], s=0.6, c=np.clip(d, 0, 1000), cmap="inferno_r", vmin=0, vmax=1000)
        if ax is axes[1]:
            ax.scatter(b.lon[use], b.lat[use], s=4, c="#00a0ff", label="RC の高い建物 (計算)")
            if len(S):
                ax.scatter([s["lon"] for s in sh], [s["lat"] for s in sh], s=14, marker="^", c="#00c060", label="指定緊急避難場所 (津波)")
            ax.legend(loc="lower right")
        ax.set_title(f"{name} 区域内の住宅から{title}", fontsize=13)
        ax.set_aspect(1 / math.cos(math.radians(lat0)))
        ax.set_xticks([]); ax.set_yticks([])
    fig.colorbar(sc, ax=axes, shrink=0.6, label="直線距離 (m、1000 以上は同じ色)")
    out = HERE / "out" / f"map_{code}.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out)
    print(out)


if __name__ == "__main__":
    main()
