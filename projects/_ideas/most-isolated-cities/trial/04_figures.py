"""確認用の図を作る。全国の地図、順位、同じ縮尺で並べた街、函館市の隣が替わった時の線、似た大きさの街との比べ。

再現の手順 (リポジトリの根で実行する。01、02、03 のあと。環境変数 HF_DATA は 01 と同じ)
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/most-isolated-cities/trial/04_figures.py
出力: trial/out/ の map_japan.png、rank.png、same_scale.png、hakodate_neighbor.png、pairs.png
"""
import os
from pathlib import Path

import geopandas as gpd
import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LogNorm  # noqa: E402

ROOT = Path.cwd()
OUT = ROOT / "projects/_ideas/most-isolated-cities/trial/out"
C = ROOT / "tmp/.cache/most-isolated-cities"
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 15, "axes.facecolor": "#0b1020", "figure.facecolor": "#0b1020",
                     "text.color": "white", "axes.labelcolor": "white", "xtick.color": "#c8d0e0", "ytick.color": "white", "axes.edgecolor": "#445"})
SEA, LAND, LINE, HOT = "#0b1020", "#1d2740", "#6f86b8", "#ffb000"


def base(ax, pref, box):
    x0, x1, y0, y1 = box
    pref.cx[x0:x1, y0:y1].plot(ax=ax, color=LAND, edgecolor="#33415f", linewidth=0.5)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_aspect(1 / np.cos(np.radians((y0 + y1) / 2)))
    ax.set_xticks([])
    ax.set_yticks([])


def main():
    T = pd.read_csv(OUT / "cities.csv", dtype={"code": str})
    pref = gpd.read_parquet(Path(os.environ["HF_DATA"]) / "jp-admin-2026-09/data/prefectures.parquet")
    pref["geometry"] = pref.geometry.simplify(0.005)
    M = T[T.pref != "沖縄県"].reset_index(drop=True)
    xy = {(r.name): (r.rep_lon, r.rep_lat) for r in M.itertuples()}
    top = M.sort_values("road10", ascending=False).head(10)

    fig, ax = plt.subplots(figsize=(12, 13.5))
    base(ax, pref, (128.8, 146.2, 30.8, 45.7))
    for r in M.itertuples():
        if r.road10_to in xy:
            q = xy[r.road10_to]
            hot = r.name in set(top.name)
            ax.plot([r.rep_lon, q[0]], [r.rep_lat, q[1]], color=HOT if hot else LINE, lw=3 if hot else 0.9, alpha=1 if hot else 0.7, zorder=3 if hot else 2)
    ax.scatter(M.rep_lon, M.rep_lat, s=M.p2025 / 1.2e4, color="#dfe7ff", alpha=0.85, zorder=4, linewidths=0)
    for i, r in enumerate(top.itertuples(), 1):
        ax.annotate(f"{i} {r.name} {r.road10:.0f} km", (r.rep_lon, r.rep_lat), xytext={1: (-175, -4), 2: (10, 12), 3: (12, -22), 4: (-60, -42), 5: (-150, 22), 6: (-190, 0), 7: (14, -22), 8: (-190, 4), 9: (-120, 30), 10: (16, -16)}[i],
                    textcoords="offset points", fontsize=17, color=HOT, fontweight="bold", zorder=5)
    ax.text(129.1, 45.1, "10 万人以上の街から、いちばん近い\n10 万人以上の街へ引いた線", fontsize=23, va="top")
    ax.text(129.1, 43.75, "km は道のり (フェリーは使わない)\n人口は 2025 年国勢調査、沖縄県は番外", fontsize=14, va="top", color="#c8d0e0")
    ax.text(146.0, 30.95, "道: © OpenStreetMap contributors (2026-08-31)", fontsize=11, ha="right", color="#8894b0")
    fig.savefig(OUT / "map_japan.png", dpi=90, bbox_inches="tight", pad_inches=0.1)

    d = top.iloc[::-1]
    fig, ax = plt.subplots(figsize=(13, 7.5))
    ax.barh(d.name, d.road10, color=[HOT if n == "函館市" else "#7f9be0" for n in d.name])
    ax.plot(d.line10, d.name, "o", color="white", ms=9)
    for r in d.itertuples():
        ax.text(r.road10 + 3, r.name, f"{r.road10:.0f} km → {r.road10_to}   (直線 {r.line10:.0f} km → {r.line10_to})", va="center", fontsize=14)
    ax.set_xlim(0, 400)
    ax.set_title("いちばん近い 10 万人以上の街まで (棒は道のり、白い点は直線)", loc="left", fontsize=19)
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    ax.set_xticks([])
    fig.savefig(OUT / "rank.png", dpi=90, bbox_inches="tight")

    cell = pd.read_parquet(C / "cells.parquet", columns=["lon", "lat", "n"])
    fig, axs = plt.subplots(2, 4, figsize=(18, 9.8))
    for ax, n in zip(axs.flat, ["函館市", "釧路市", "北見市", "帯広市", "旭川市", "秋田市", "高知市", "春日市"]):
        r = T[T.name == n].iloc[0]
        h, w = 50 / 111.0, 50 / (111.32 * np.cos(np.radians(r.rep_lat)))
        box = (r.rep_lon - w, r.rep_lon + w, r.rep_lat - h, r.rep_lat + h)
        base(ax, pref, box)
        q = cell[cell.lon.between(*box[:2]) & cell.lat.between(*box[2:])]
        ax.scatter(q.lon, q.lat, c=q.n, s=2.2, marker="s", cmap="magma", norm=LogNorm(2, 900), linewidths=0, zorder=3)
        t = np.linspace(0, 2 * np.pi, 200)
        ax.plot(r.rep_lon + w * np.cos(t), r.rep_lat + h * np.sin(t), color="#8fa4d8", lw=1, zorder=4)
        ax.set_title(f"{n}  円の中のほかの人 {r.near50 / 1e4:,.1f} 万人", fontsize=15)
    fig.suptitle("同じ縮尺 (円は半径 50 km) の、人の住むマス。人口は 2020 年国勢調査 250 m メッシュ", fontsize=20)
    fig.tight_layout()
    fig.savefig(OUT / "same_scale.png", dpi=80)

    L = pd.read_csv(OUT / "timeline.csv")
    fig, (a, b) = plt.subplots(1, 2, figsize=(17, 7), gridspec_kw={"width_ratios": [1.15, 1]})
    H = {"函館市": [286075, 306459, 305472, 315963, 322497, 334416, 345165, 342540, 328493, 318308, 305311, 294264, 279127, 265979, 251084, 230309],
         "小樽市": [186497, 196833, 198511, 196771, 191856, 184406, 180728, 172486, 163211, 157022, 150687, 142161, 131928, 121924, 111299, 100269],
         "室蘭市": [110443, 123533, 145679, 161252, 162059, 158715, 150199, 136208, 117855, 109766, 103278, 98372, 94535, 88564, 82383, 73913]}
    ys = list(range(1950, 2030, 5))
    for (n, v), c in zip(H.items(), (HOT, "#7f9be0", "#58d0b0")):
        a.plot(ys, np.array(v) / 1e4, color=c, lw=4)
        a.text(2026, v[-1] / 1e4, n, color=c, va="center", fontsize=17)
    a.axhline(10, color="white", ls="--", lw=1)
    a.set_xlim(1950, 2037)
    a.set_ylim(0, 37)
    a.set_title("人口 (万人、2020 年の市の範囲)", loc="left")
    q = L[(L.name == "函館市") & (L.ruler == "道のり") & (L.year >= 1950)]
    b.step(q.year, q.km, where="post", color=HOT, lw=5)
    b.set_ylim(0, 260)
    b.text(1951, 195, "隣は室蘭市 184 km", color="#58d0b0", fontsize=18)
    b.text(1984, 236, "隣は小樽市 227 km", color="#7f9be0", fontsize=18)
    b.set_title("函館市から、10 万人以上の隣の街までの道のり (いまの道で測る)", loc="left")
    for x in (a, b):
        x.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "hakodate_neighbor.png", dpi=80)

    P = pd.read_csv(OUT / "pairs.csv")
    P = P[P.set != "全国"].iloc[::-1]
    bm, gm = M.set_index("name").bed_rate, M.set_index("name").g25
    fig, axs = plt.subplots(1, 2, figsize=(17, 9), sharey=True)
    y = np.arange(len(P))
    for ax, s, t in ((axs[0], bm, "人口 10 万人あたりの病院のベッドの数"), (axs[1], gm, "2000 年から 2025 年の人口の変化 (%)")):
        u, v = s[P.name].values, s[P.name_b].values
        ax.hlines(y, u, v, color="#56658c", lw=2)
        ax.scatter(v, y, color="#7f9be0", s=110, zorder=3, label="同じ大きさで、隣が 30 km 未満の街")
        ax.scatter(u, y, color=HOT, s=110, zorder=3, label="隣の大きな街が遠い 15 の街")
        ax.set_title(t, loc="left", fontsize=18)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="x", color="#2a3552")
    axs[0].set_yticks(y, [f"{p} と {q}" for p, q in zip(P.name, P.name_b)])
    axs[0].legend(loc="lower right", facecolor="#141c33", labelcolor="white", fontsize=13)
    fig.tight_layout()
    fig.savefig(OUT / "pairs.png", dpi=80)


if __name__ == "__main__":
    main()
