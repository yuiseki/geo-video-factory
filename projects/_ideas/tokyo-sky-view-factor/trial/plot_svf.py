"""Pictures of the trial: the SVF of every eye over the buildings seen from above, and the lowest eyes' skylines."""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402

plt.rcParams["font.family"] = "Noto Sans CJK JP"


def svf_map(path, tris, eyes, svf, roof, label, half):
    """Roofs in grey by height, eyes coloured by SVF, covered eyes as small black crosses."""
    nz = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    nz = np.abs(nz[:, 2]) / np.maximum(np.linalg.norm(nz, axis=1), 1e-12)
    up = tris[nz > 0.5]                                                       # roofs, seen from above
    up = up[(np.abs(up[:, :, :2]) < half + 60).all((1, 2))]
    up = up[np.argsort(up[:, :, 2].mean(1))]
    fig, ax = plt.subplots(figsize=(10, 10), dpi=150)
    z = up[:, :, 2].mean(1)
    pc = PolyCollection(up[:, :, :2], array=z, cmap="Greys", edgecolors="none", alpha=0.75)
    pc.set_clim(np.percentile(z, 2), np.percentile(z, 99))
    ax.add_collection(pc)
    o = ~roof
    sc = ax.scatter(eyes[o, 0], eyes[o, 1], c=svf[o], s=9, cmap="viridis", vmin=0, vmax=1, zorder=3)
    ax.scatter(eyes[roof, 0], eyes[roof, 1], c="k", marker="x", s=8, linewidths=0.6, zorder=3)
    k = np.argsort(np.where(o, svf, np.inf))[:5]
    for r, i in enumerate(k, 1):
        ax.annotate(str(r), eyes[i, :2], xytext=(6, 6), textcoords="offset points", color="red", fontsize=13,
                    weight="bold", zorder=4)
        ax.scatter(*eyes[i, :2], s=70, facecolors="none", edgecolors="red", linewidths=1.5, zorder=4)
    ax.set_xlim(-half - 20, half + 20)
    ax.set_ylim(-half - 20, half + 20)
    ax.set_aspect("equal")
    ax.set_xlabel("東へ (m)")
    ax.set_ylabel("北へ (m)")
    ax.set_title(f"{label}: 道の上から見える空の割合 (SVF、建物だけ)、x は屋根の下か幅 0.8 m 未満、赤は低い順の 5 点")
    fig.colorbar(sc, ax=ax, shrink=0.7, label="SVF (1 = 全天が空)")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fisheyes(path, skies, svfs, rows, label):
    """Each skyline as a fisheye looking straight up (equidistant: the zenith in the middle, the horizon on the rim,
    north up and east on the left as seen from below), the buildings in grey."""
    n = len(skies)
    fig, axes = plt.subplots(1, n, figsize=(3.2 * n, 3.9), dpi=150, subplot_kw={"projection": "polar"})
    for ax, sky, s, row in zip(np.atleast_1d(axes), skies, svfs, rows):
        el = np.clip(np.nan_to_num(sky, nan=0.0), 0, 90)
        th = np.radians((np.arange(len(el)) + 0.5) * 360 / len(el))
        th, r = np.r_[th, th[:1]], np.r_[90 - el, 90 - el[:1]]
        ax.set_theta_zero_location("N")
        ax.set_theta_direction(1)          # looking up, east is on the left
        ax.fill_between(th, r, 90, color="0.35")
        ax.fill_between(th, 0, r, color="#9cc8ef")
        ax.set_ylim(0, 90)
        ax.set_yticklabels([])
        ax.set_xticks(np.radians([0, 90, 180, 270]))
        ax.set_xticklabels(["北", "東", "南", "西"])
        w = f"幅 {row['width']:.1f} m" if row.get("width") is not None else "幅 不明"
        ax.set_title(f"SVF {s:.3f}、{w}\n{row['highway']} {row['name']}".strip(), fontsize=9)
    fig.suptitle(f"{label}: SVF の低い順に、真上を見上げた空 (青) と建物 (灰)", fontsize=11)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
