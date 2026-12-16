"""碁盤の目の 1 km 四方を、向きの短い十字で全国の地図に描く (色は傾き)。旭川と札幌は拡大図も描く。

入力: REPO/tmp/.cache/grid-off-north/cells_S1000.parquet
使い方 (リポジトリの根から):
  uv run --no-project --with matplotlib --with pandas --with pyarrow --with numpy python -I projects/_ideas/grid-off-north/trial/08_map.py
出力: trial/out/map_japan_tilt.png、map_asahikawa.png、map_sapporo.png
"""
import pathlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

REPO = pathlib.Path(__file__).resolve().parents[4]
C = REPO / "tmp/.cache/grid-off-north"
OUT = pathlib.Path(__file__).resolve().parent / "out"
cells = pd.read_parquet(C / "cells_S1000.parquet")
g = cells[cells.grid].copy()
bg = cells[~cells.grid]


def crosses(df, size_km):
    segs = []
    for r in df.itertuples():
        k = np.cos(np.radians(r.latc))
        for a in (r.dom, r.dom + 90):
            t = np.radians(a)
            dx = np.sin(t) * size_km / 2 / (111.32 * k)
            dy = np.cos(t) * size_km / 2 / 111.32
            segs.append([(r.lonc - dx, r.latc - dy), (r.lonc + dx, r.latc + dy)])
    return segs


def draw(ax, df, size_km, lw):
    lc = LineCollection(crosses(df, size_km), cmap="plasma", linewidths=lw)
    lc.set_array(np.repeat(df.tilt.to_numpy(), 2))
    lc.set_clim(0, 45)
    ax.add_collection(lc)
    return lc


fig, ax = plt.subplots(figsize=(10, 11))
ax.scatter(bg.lonc, bg.latc, s=0.3, c="#cccccc", lw=0)
lc = draw(ax, g, 6, 0.6)
ax.set_xlim(128.5, 146); ax.set_ylim(30.5, 45.7); ax.set_aspect(1 / np.cos(np.radians(38)))
fig.colorbar(lc, ax=ax, shrink=0.5, label="tilt from true north (deg)")
ax.set_title(f"Grid-like 1 km cells in Japan (OSM 2026-08-31): {len(g)} cells, cross = street axes")
fig.savefig(OUT / "map_japan_tilt.png", dpi=110, bbox_inches="tight"); plt.close(fig)

for name, (lat, lon, r) in {"asahikawa": (43.78, 142.38, 0.12), "sapporo": (43.07, 141.35, 0.16)}.items():
    fig, ax = plt.subplots(figsize=(8, 8))
    sub = g[(abs(g.latc - lat) < r) & (abs(g.lonc - lon) < r * 1.4)]
    b = bg[(abs(bg.latc - lat) < r) & (abs(bg.lonc - lon) < r * 1.4)]
    ax.scatter(b.lonc, b.latc, s=20, c="#dddddd", marker="s", lw=0)
    lc = draw(ax, sub, 0.9, 2.0)
    ax.set_xlim(lon - r * 1.4, lon + r * 1.4); ax.set_ylim(lat - r, lat + r); ax.set_aspect(1 / np.cos(np.radians(lat)))
    fig.colorbar(lc, ax=ax, shrink=0.6, label="tilt (deg)")
    ax.set_title(f"{name}: grid 1 km cells, cross = street axes")
    fig.savefig(OUT / f"map_{name}.png", dpi=100, bbox_inches="tight"); plt.close(fig)
print("ok")
