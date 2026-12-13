"""Picture of open_sky.py: the point cloud's height above ground, the eyes by SVF, the sides and the picks."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

plt.rcParams["font.family"] = "Noto Sans CJK JP"
SIDE_COLOURS = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2"]


def draw(out, label, xy, svf, pieces, picks, grid, centre, walk, gates=(), walk_m=400):
    """map.png: the eyes over the point cloud, the picks numbered by side."""
    dsm, dtm, loaded, corner = grid
    x0, y0 = centre
    n = dsm.shape[0]
    res = (2 * (x0 - corner[0])) / n
    # extent in the ENU-ish frame around the station: the point cloud grid is in plane IX metres, centred on it
    half = x0 - corner[0]
    fig, ax = plt.subplots(figsize=(16, 9), dpi=120)                 # 1920x1080, as every image for the videos
    ax.imshow(np.clip(dsm - dtm, 0, 40), extent=[-half, half, -half, half], cmap="Greys", vmin=0, vmax=40, alpha=0.8)
    for k, p in enumerate(pieces):                        # outlines: the station polygon, then the area searched
        bx, by = (p.exterior if p.geom_type == "Polygon" else p).xy
        ax.plot(bx, by, color="tab:blue", lw=2.5 if k == 0 else 1.2, ls="-" if k == 0 else "--")
    o = np.isfinite(svf)
    sc = ax.scatter(xy[o, 0], xy[o, 1], c=svf[o], s=3, cmap="inferno", vmin=0, vmax=8)
    names = [g[0] for g in gates]
    for gname, gp, k in gates:
        ax.scatter(*gp, marker="s", s=50, color="white", edgecolors="k", zorder=5)
        ax.annotate(gname, gp, xytext=(-8, -14), textcoords="offset points", fontsize=9)
    at = {}                                 # one circle and one label per place, naming every gate that picked it
    for p in picks:
        at.setdefault((p["east"], p["north"]), []).append(p)
    for (e, n), ps in at.items():
        ax.scatter(e, n, s=160, facecolors="none", edgecolors="k", linewidths=2.0, zorder=4)
        p0 = ps[0]
        text = (f"{p0['rank']} 位 {p0['side']}: 日照 {p0['winter_sun_h_pointcloud']:.1f} 時間、空 {p0['svf_pointcloud']:.2f}"
                + (f"\n{p0['gate']}から歩いて {p0['gate_on_foot_m']} m" if p0.get("gate") else ""))
        ax.annotate(text, (e, n), xytext=(7, 7), textcoords="offset points", fontsize=9, weight="bold", zorder=5,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.8))
    ax.plot(0, 0, "k*", ms=14)
    ax.set_xlim(-walk - 20, walk + 20)
    ax.set_ylim(-walk - 20, walk + 20)
    ax.set_aspect("equal")
    ax.set_xlabel("東へ (m)")
    ax.set_ylabel("北へ (m)")
    ax.set_title(f"{label}駅: 駅 (青の太線、国土数値情報 N02) から {walk_m:.0f} m 以内 (青の破線) の、冬至 (8〜16 時) に日の当たる時間 (点群)。"
                 f"\n丸は上位 3 か所 (日照の長い順、同じなら空の割合の大きい順)、□は改札。背景は点群の地面からの高さ (濃いほど高い)、★は駅", fontsize=10)
    fig.colorbar(sc, ax=ax, shrink=0.7, label="冬至に日の当たる時間 (点群、樹木も影として数える)")
    fig.tight_layout()
    fig.savefig(out / "map.png")
    plt.close(fig)
