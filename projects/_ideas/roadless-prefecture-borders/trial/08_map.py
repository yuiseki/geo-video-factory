"""確認用の地図を 2 枚描く。使い方: python3 08_map.py OUT   (01、02、03、05 のあと)
out/borders.png: 県境を、またぐ舗装の道の数で色分け。out/tochigi.png: 栃木と埼玉の境の拡大。"""
import pathlib
import pickle
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import shapely

plt.rcParams["font.family"] = "Noto Sans CJK JP"
OUT = sys.argv[1]
here = pathlib.Path(__file__).parent / "out"
B = pickle.load(open(OUT + "/borders.pkl", "rb"))
R = pickle.load(open(OUT + "/links_osm.pkl", "rb"))
gp = pickle.load(open(OUT + "/gaps.pkl", "rb"))


def ln(ax, g, **k):
    for p in shapely.get_parts(g):
        if "Line" in p.geom_type:
            ax.plot(*np.array(p.coords).T, **k)


fig, ax = plt.subplots(figsize=(13, 13))
ax.set_facecolor("#dfeaf2")
for g in B["land"].values():
    for p in shapely.get_parts(g):
        if p.area > 1e-3:
            ax.fill(*np.array(p.simplify(.002).exterior.coords).T, fc="#f7f5ee", ec="none")
col = {"0": "#d7191c", "tochigi": "#8e44ad", "1": "#fd8d3c", "few": "#e6c200", "many": "#9aa5a8"}
for p, v in B["pairs"].items():
    r = R.get(p) or R.get(p[::-1]) or {}
    n = r.get(1, {}).get("n", 0)
    k = "tochigi" if p == ("栃木県", "埼玉県") else "0" if n == 0 else "1" if n == 1 else "few" if n <= 4 else "many"
    ln(ax, v["line"], color=col[k], lw=1.2 if k == "many" else 4, zorder=2 if k == "many" else 4, solid_capstyle="round")
for g in gp["舗装"]["all"][0][1]:
    ln(ax, g, color="#1f5fbf", lw=9, alpha=.35, zorder=3)
for r in R.values():
    q = np.array([x[1:3] for x in r.get(1, {}).get("pts", [])])
    if len(q):
        ax.plot(q[:, 0], q[:, 1], ".", ms=3, color="#333", zorder=5)
for t, x, y in (("富山と長野\n道なし", 137.77, 36.62), ("福島と群馬\n道なし", 139.02, 37.2), ("埼玉と長野\n通行止め", 138.2, 36.12), ("埼玉と栃木\n切れ端だけ", 139.72, 36.3),
                ("石川と岐阜\n冬は閉鎖", 136.3, 36.5), ("埼玉と山梨\n1 本", 138.55, 35.7), ("長野と静岡\n2 本", 137.55, 35.1), ("道の無い県境\n127 km", 138.3, 35.42)):
    ax.text(x, y, t, fontsize=12, weight="bold", ha="center", zorder=9, bbox=dict(fc="white", ec="none", alpha=.8, pad=1.5))
ax.set_xlim(135.9, 140.8)
ax.set_ylim(34.5, 38.2)
ax.set_aspect(1 / np.cos(np.radians(36.4)))
ax.set_title("県境をまたぐ舗装の道の数: 赤 0、紫 0 (またぐが本体へ届かない)、橙 1、黄 2〜4、灰 5 以上。青の帯は道の無い県境の最長。黒点は道")
fig.text(.13, .07, "県境: 国土数値情報 (行政区域、2021) を加工。道: © OpenStreetMap contributors (2026-08-31)", fontsize=9)
fig.savefig(here / "borders.png", dpi=110, bbox_inches="tight")

fig, ax = plt.subplots(figsize=(11, 11))
bb = (139.625, 36.185, 139.715, 36.265)
for n, c in (("栃木県", "#fde0c5"), ("埼玉県", "#d5e8d4"), ("群馬県", "#dae8fc"), ("茨城県", "#eee3f5")):
    g = shapely.intersection(B["osm"][n], shapely.box(*bb))
    for p in shapely.get_parts(g):
        if p.geom_type == "Polygon":
            ax.fill(*np.array(p.exterior.coords).T, fc=c, ec="#c0392b", lw=1)
    q = max(shapely.get_parts(g), key=lambda z: z.area).representative_point()
    ax.text(q.x, q.y, n, fontsize=20, color="#555", ha="center")
x, y, c, lv = [np.load(f"{OUT}/r_{k}.npy", mmap_mode="r") for k in "xycl"]
m = np.flatnonzero((x > bb[0] * 1e7) & (x < bb[2] * 1e7) & (y > bb[1] * 1e7) & (y < bb[3] * 1e7))
way = np.repeat(np.arange(len(c), dtype="int32"), c)[m]
ok = np.flatnonzero((np.diff(m) == 1) & (np.diff(way) == 0))
X, Y, L = x[m] / 1e7, y[m] / 1e7, lv[way]
for l, co, w in ((2, "#999", .7), (1, "#222", 1.6)):
    k = ok[L[ok] == l]
    ax.plot(np.stack([X[k], X[k + 1], np.full(len(k), np.nan)], 1).ravel(), np.stack([Y[k], Y[k + 1], np.full(len(k), np.nan)], 1).ravel(), color=co, lw=w)
ax.plot(139.66766, 36.20673, "o", ms=14, mfc="none", mec="red", mew=3)
ax.set_xlim(bb[0], bb[2])
ax.set_ylim(bb[1], bb[3])
ax.set_aspect(1 / np.cos(np.radians(36.2)))
ax.set_title("県道 9 号は赤丸で栃木に入るが、その先は群馬。黒: 舗装の一般の道、灰: 施設の道など")
fig.text(.13, .07, "© OpenStreetMap contributors (2026-08-31)", fontsize=9)
fig.savefig(here / "tochigi.png", dpi=100, bbox_inches="tight")
