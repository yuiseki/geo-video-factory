"""Picture of open_sky.py: the point cloud's height above ground, the eyes by SVF, the sides and the picks."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

plt.rcParams["font.family"] = "Noto Sans CJK JP"
SIDE_COLOURS = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2"]


def draw(out, label, xy, svf, pieces, picks, grid, centre, walk):
    """map.png: the eyes over the point cloud, the picks numbered by side."""
    dsm, dtm, loaded, corner = grid
    x0, y0 = centre
    n = dsm.shape[0]
    res = (2 * (x0 - corner[0])) / n
    # extent in the ENU-ish frame around the station: the point cloud grid is in plane IX metres, centred on it
    half = x0 - corner[0]
    fig, ax = plt.subplots(figsize=(11, 11), dpi=140)
    ax.imshow(np.clip(dsm - dtm, 0, 40), extent=[-half, half, -half, half], cmap="Greys", vmin=0, vmax=40, alpha=0.8)
    for k, p in enumerate(pieces):
        bx, by = p.exterior.xy
        ax.plot(bx, by, color=SIDE_COLOURS[k % len(SIDE_COLOURS)], lw=1.2)
    o = np.isfinite(svf)
    sc = ax.scatter(xy[o, 0], xy[o, 1], c=svf[o], s=3, cmap="viridis", vmin=0, vmax=1)
    for p in picks:
        c = SIDE_COLOURS[p["side"] % len(SIDE_COLOURS)]
        ax.scatter(p["east"], p["north"], s=160, facecolors="none", edgecolors=c, linewidths=2.2, zorder=4)
        ax.annotate(f"{p['side']}-{p['rank_in_side']} ({p['svf_pointcloud']:.2f})", (p["east"], p["north"]),
                    xytext=(7, 7), textcoords="offset points", color=c, fontsize=11, weight="bold", zorder=5)
    ax.plot(0, 0, "k*", ms=14)
    ax.set_xlim(-walk - 20, walk + 20)
    ax.set_ylim(-walk - 20, walk + 20)
    ax.set_aspect("equal")
    ax.set_xlabel("東へ (m)")
    ax.set_ylabel("北へ (m)")
    ax.set_title(f"{label}駅から 400 m: 点群で数えた空の割合 (SVF)。線で囲んだのは線路で分かれた側、"
                 f"丸は側ごとの上位 2 か所\n背景は点群の地面からの高さ (濃いほど高い)、★は駅", fontsize=11)
    fig.colorbar(sc, ax=ax, shrink=0.7, label="SVF (点群、樹木も塞がりとして数える)")
    fig.tight_layout()
    fig.savefig(out / "map.png")
    plt.close(fig)
