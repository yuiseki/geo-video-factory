"""橋で本土とつながった島 (赤)、島どうしの橋だけの島 (青)、橋の無い島 (灰色) を地図にする。

データ: 01 の islands.parquet (海岸線の面)、04 の natural.parquet
青の定義: 橋の無い側のうち、自分の外にある 0.03 km2 以上の別の有人島と車の道でつながった島 (comp_car が同じ)
使い方: 04 と同じ囲みで  python -I trial/05_map.py <cache_dir> <out_dir>
出力: <out_dir>/map_japan.png (全国、点)、<out_dir>/map_west.png (瀬戸内海と九州の西、面)
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely
from matplotlib.collections import PolyCollection

plt.rcParams["font.family"] = ["Noto Sans CJK JP"]
CACHE, OUT = Path(sys.argv[1]), Path(sys.argv[2])
n = pd.read_parquet(CACHE / "natural.parquet")
n["group"] = ~n.b & (n.groupby("comp_car")["pop"].transform("size") > 1)
n["col"] = np.where(n.b, "#d62728", np.where(n.group, "#1f77b4", "#777777"))
isl = pd.read_parquet(CACHE / "islands.parquet")
CRED = "出典: 令和2年国勢調査 (総務省統計局) を加工、© OpenStreetMap contributors"
BOX = {"瀬戸内海": (130.8, 33.55, 135.1, 34.85), "九州の西": (128.55, 31.9, 130.9, 33.8)}


def to_deg(a):
    """面は Web メルカトル (m)。緯度経度へ戻す。"""
    r = 6378137.0
    return np.c_[np.degrees(a[:, 0] / r), np.degrees(2 * np.arctan(np.exp(a[:, 1] / r)) - np.pi / 2)]


def polys(df, box, tol):
    r = 6378137.0; out = []
    y = [r * np.log(np.tan(np.pi / 4 + np.radians(v) / 2)) for v in (box[1], box[3])]
    box = (r * np.radians(box[0]), y[0], r * np.radians(box[2]), y[1]); b = shapely.box(*box); tol *= 111320
    for i, w in zip(df.index, df.wkb):
        g = shapely.from_wkb(w)
        if not g.intersects(b):
            continue
        g = shapely.clip_by_rect(shapely.simplify(g, tol), *box)
        for q in shapely.get_parts(g):
            if q.geom_type == "Polygon" and not q.is_empty:
                out.append((i, to_deg(np.asarray(q.exterior.coords))))
    return out


def label(ax, names, size=11):
    for nm in names:
        g = n[n.name == nm].sort_values("pop").tail(1)
        for _, r in g.iterrows():
            ax.annotate(nm, (r.lon, r.lat), fontsize=size, xytext=(6, 6), textcoords="offset points",
                        bbox=dict(fc="white", ec="none", alpha=.7, pad=1))


legend = [plt.Line2D([], [], marker="o", ls="", c=c, label=t) for c, t in (
    ("#d62728", f"橋で本土とつながった島 ({int(n.b.sum()) - 1})"),
    ("#1f77b4", "島どうしの橋だけがある島"), ("#777777", "橋の無い島"))]
big = isl[isl.area_km2 > 20]
fig, ax = plt.subplots(figsize=(14, 13))
box = (122.5, 24, 146, 45.7)
ax.add_collection(PolyCollection([p for _, p in polys(big, box, .01)], fc="#e6e3da", ec="none"))
for b in (False, True):
    g = n[n.b == b]; ax.scatter(g.lon, g.lat, s=14 + 3 * np.sqrt(g["pop"]) / 4, c=g.col, alpha=.8, lw=0)
label(ax, ["淡路島", "佐渡島", "気仙沼大島", "出島", "天草下島", "対馬", "宮古島", "小豆島", "利尻島", "伊豆大島"])
ax.set_xlim(box[0], box[2]); ax.set_ylim(box[1], box[3]); ax.set_aspect(1.22); ax.set_facecolor("#cfe0ea")
ax.legend(handles=legend, loc="upper left", fontsize=14); ax.set_xticks([]); ax.set_yticks([])
fig.text(.13, .09, CRED + "。小笠原諸島などは枠の外", fontsize=11); fig.savefig(OUT / "map_japan.png", dpi=90, bbox_inches="tight"); plt.close(fig)

col = n.set_index("poly").col
NM = {"瀬戸内海": ["淡路島", "小豆島", "直島", "大崎上島", "厳島", "中島", "弓削島", "櫃石島", "沖家室島", "興居島", "周防大島", "倉橋島"],
      "九州の西": ["福江島", "天草下島", "天草上島", "平戸島", "生月島", "鷹島", "御所浦島", "伊王島", "中通島"]}
fig, axs = plt.subplots(2, 1, figsize=(15, 19), gridspec_kw={"height_ratios": [1, 1.75], "hspace": .06})
for ax, (t, box) in zip(axs, BOX.items()):
    ps = polys(isl[isl.area_km2 > .03], box, .0005)
    ax.add_collection(PolyCollection([p for _, p in ps], fc=[col.get(i, "#e6e3da") for i, _ in ps], ec="none"))
    ax.set_xlim(box[0], box[2]); ax.set_ylim(box[1], box[3]); ax.set_aspect(1.2); ax.set_facecolor("#cfe0ea")
    label(ax, [x for x in NM[t]]); ax.set_title(t, fontsize=16); ax.set_xticks([]); ax.set_yticks([])
axs[0].legend(handles=legend, loc="upper left", fontsize=12)
fig.text(.13, .09, CRED, fontsize=11); fig.savefig(OUT / "map_west.png", dpi=80, bbox_inches="tight")
g = n[n.group]; print("島どうしの橋だけの島", len(g), "組", g.comp_car.nunique(), "人口", int(g["pop"].sum()))
