"""確認用の図 3 枚。01 から 04 を先に実行しておく。HF_DATA は 02 と同じ。リポジトリの根で実行する。

systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
  python3 projects/_ideas/top-city-dominance/trial/05_maps.py

出力 (trial/out/)
- map_ratio.png: 県ごとの比の全国地図 (2025 年、市町村)
- night_pairs.png: 比が大きい 6 県と小さい 6 県を、人の住むマスを明かりに見立てて並べた図 (同じ縮尺、2020 年)
- then_now.png: 1920 年と 2025 年の比べ図
"""
import os
from pathlib import Path

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import BoundaryNorm, ListedColormap
from PIL import Image

HERE = Path(__file__).parent
OUT = HERE / "out"
CACHE = Path.cwd() / "tmp/.cache/top-city-dominance"
HF = Path(os.environ["HF_DATA"])
plt.rcParams["font.family"] = "Noto Sans CJK JP"


def save(fig, name, dpi=110):
    p = OUT / name
    fig.savefig(p, dpi=dpi, facecolor=fig.get_facecolor())
    plt.close(fig)
    Image.open(p).convert("RGB").quantize(128).save(p, optimize=True)
    print(name, round(p.stat().st_size / 1e6, 2), "MB")


def ratio_map(d, m):
    edges = [1, 1.5, 2, 3, 4, 6, 9]
    cmap = ListedColormap(["#fff3d6", "#fbd38a", "#f4a259", "#dd6e42", "#a83e3b", "#5b1a35"])
    norm = BoundaryNorm(edges, 6)
    fig, ax = plt.subplots(figsize=(11, 11))
    for p, g in m.groupby("pref"):
        c = "#9aa5b1" if p == "東京都" else cmap(norm(d.r_2025[p]))
        g.plot(ax=ax, color=c, edgecolor=c, linewidth=0.3)
    for p, g in m.groupby("pref"):
        q = g.geometry.union_all().representative_point()
        dark = p != "東京都" and d.r_2025[p] >= 3
        ax.text(q.x, q.y, f"{d.r_2025[p]:.1f}", ha="center", va="center", fontsize=9.5, color="white" if dark else "#222222",
                path_effects=[pe.withStroke(linewidth=1.8, foreground="#3a1020" if dark else "white")])
    ax.set_xlim(127.3, 146.2)
    ax.set_ylim(26, 45.8)
    ax.set_aspect(1.25)
    ax.axis("off")
    ax.set_title("県で 1 番の街は、2 番の街の何倍か (2025 年国勢調査、市町村)", fontsize=17)
    h = [plt.Rectangle((0, 0), 1, 1, color=cmap(i)) for i in range(6)] + [plt.Rectangle((0, 0), 1, 1, color="#9aa5b1")]
    ax.legend(h, [f"{a}〜{b} 倍" for a, b in zip(edges, edges[1:])] + ["東京都 (23 区を 1 つと見て番外)"], loc="upper left", fontsize=12, frameon=False)
    fig.tight_layout()
    save(fig, "map_ratio.png")


def night(d):
    c = pd.read_parquet(CACHE / "clusters_main.parquet")
    names = gpd.read_parquet(HF / "jp-admin-2026-09/data/prefectures.parquet")
    code = dict(zip(names.pref, names.pref_code.astype(str).str[:2].astype(int)))
    pick = ["宮城県", "高知県", "熊本県", "和歌山県", "鹿児島県", "大分県", "福島県", "静岡県", "長野県", "三重県", "青森県", "鳥取県"]
    fig, axes = plt.subplots(2, 6, figsize=(21, 9.2), facecolor="#070a12")
    for ax, p in zip(axes.flat, pick):
        g = c[c.p == code[p]]
        size = g.groupby("lab").n.sum().sort_values(ascending=False)
        a, b = (g[g.lab == size.index[i]] for i in (0, 1))
        cx, cy = (a.lon.mean() + b.lon.mean()) / 2, (a.lat.mean() + b.lat.mean()) / 2
        k = np.cos(np.radians(cy))
        s = np.clip(g.n / 900, 0.12, 1)
        ax.scatter((g.lon - cx) * 111.3 * k, (g.lat - cy) * 111, s=2.2, c=[(1, 0.78 + 0.2 * v, 0.35 + 0.5 * v, v) for v in s], linewidths=0)
        for q, col in ((a, "#ffb703"), (b, "#7cc6fe")):
            x, y = (q.lon.mean() - cx) * 111.3 * k, (q.lat.mean() - cy) * 111
            r = np.sqrt(q.n.sum() / np.pi) / 35
            ax.add_patch(plt.Circle((x, y), r, fill=False, color=col, lw=1.6))
        ax.set_xlim(-85, 85)
        ax.set_ylim(-85, 85)
        ax.set_aspect(1)
        ax.set_facecolor("#070a12")
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color("#2a3142")
        nm = [q.groupby("city").n.sum().idxmax() for q in (a, b)]
        ax.set_title(f"{p}  続く街で {size.iloc[0] / size.iloc[1]:.1f} 倍\n{nm[0]} {size.iloc[0] / 1e4:.1f} 万  {nm[1]} {size.iloc[1] / 1e4:.1f} 万", color="white", fontsize=12.5)
    fig.suptitle("上: 1 番の街が大きく離れた県  下: 2 つの街が並ぶ県。光は 1 平方 km に 4,000 人以上のマス、丸の広さは続く街の人口 (2020 年、どの枠も 170 km 四方)", color="white", fontsize=15)
    fig.tight_layout(rect=(0, 0, 1, 0.96), h_pad=2.5)
    save(fig, "night_pairs.png", 90)


def then_now(d):
    e = d.drop("東京都").sort_values("r_2025")
    fig, ax = plt.subplots(figsize=(11, 14))
    for i, (p, r) in enumerate(e.iterrows()):
        up = r.r_2025 > r.r_1920
        ax.plot([r.r_1920, r.r_2025], [i, i], color="#dd6e42" if up else "#3d7ea6", lw=2.4, zorder=1)
        ax.scatter(r.r_1920, i, s=34, facecolor="white", edgecolor="#555555", zorder=2)
        ax.scatter(r.r_2025, i, s=42, color="#dd6e42" if up else "#3d7ea6", zorder=3)
        same = r.n1_1920.split("郡")[-1].rstrip("市町村区") == r.n1_2025.rstrip("市")
        if not same:
            ax.text(24.5, i, f"1 番: {r.n1_1920.split('郡')[-1]} → {r.n1_2025}", fontsize=9, va="center")
    ax.set_xscale("log")
    ax.set_xlim(0.95, 60)
    ax.set_xticks([1, 1.5, 2, 3, 5, 10, 20], ["1", "1.5", "2", "3", "5", "10", "20"])
    ax.minorticks_off()
    ax.set_yticks(range(len(e)), e.index, fontsize=10)
    ax.set_ylim(-1, len(e))
    ax.grid(axis="x", color="#e5e5e5")
    ax.set_xlabel("1 番の街の人口 ÷ 2 番の街の人口 (目盛りは倍々)")
    ax.set_title("白い丸 1920 年 → 色の丸 2025 年。橙は差が開いた県、青は縮んだ県\nどちらも、その年の市町村の境", fontsize=14)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    save(fig, "then_now.png", 100)


def main():
    d = pd.read_csv(OUT / "ratio_by_city.csv", index_col=0)
    m = gpd.read_parquet(HF / "jp-admin-2026-09/data/municipalities.parquet")
    m = m[m.geometry.notna()]
    m["geometry"] = m.geometry.simplify(0.003)
    ratio_map(d, m)
    night(d)
    then_now(d)


if __name__ == "__main__":
    main()
