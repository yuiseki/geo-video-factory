"""東京からの方角を保ち、距離を所要時間に置き換えた日本地図 (放射状の時間地図) を描く。

県庁の点は計算どおりの位置。海岸線は、まわりの県庁の「1 km あたりの時間」を
距離の 3 乗の逆数で重みづけして伸び縮みさせた補間なので、形そのものは目安。
那覇は 1925 年 約 85 時間、いま 約 34 時間で枠に入らないため、島の形は描かない。
再現手順は 01_make_tables.py の冒頭。
"""
import csv
import os
from pathlib import Path
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager as fm
from pyproj import Geod, Transformer
from shapely.geometry import Point

HERE = Path(__file__).parent
OUT = HERE / "out"
plt.rcParams["font.family"] = "Noto Sans CJK JP"
TOKYO = (139.767, 35.681)
PROJ = Transformer.from_crs(4326, f"+proj=aeqd +lat_0={TOKYO[1]} +lon_0={TOKYO[0]} +ellps=GRS80 +units=km", always_xy=True)
CAP = {r["capital"]: r for r in csv.DictReader(open(HERE / "capitals.csv"))}
T = {}
for r in csv.DictReader(open(HERE / "times.csv")):
    T.setdefault(int(r["year"]), {})[r["capital"]] = int(r["minutes"]) / 60
NAMES = [c for c in CAP if c != "那覇"]
XY = np.array([PROJ.transform(float(CAP[c]["lon"]), float(CAP[c]["lat"])) for c in NAMES])
RAD = np.hypot(*XY.T)
# 名前を出す県庁と、点から見た文字の位置 (右上か右下か)
KEY = {"札幌": 1, "青森": 1, "新潟": 1, "大阪": -1, "松江": 1, "高知": -1, "福岡": 1, "長崎": 1, "宮崎": -1, "鹿児島": -1}


def rings():
    g = gpd.read_file(os.environ["NE_ADMIN1"])
    g = g[g["admin"] == "Japan"]
    # 県庁の座標が、その県の形の中にあるかを確かめる
    for c, r in CAP.items():
        here = Point(float(r["lon"]), float(r["lat"]))
        d = np.array([p.distance(here) for p in g.geometry])
        name = str(g["name_ja"].iloc[int(d.argmin())])
        assert name.startswith(r["pref"][:2]) and d.min() < 0.02, (c, name, d.min())
    out = []
    for name, geom in zip(g["name_ja"], g.geometry):
        if str(name).startswith("沖縄"):
            continue
        for p in getattr(geom, "geoms", [geom]):
            if p.area < 0.004 or p.centroid.y < 30.2:
                continue
            q = p.exterior.segmentize(0.03)
            out.append(np.column_stack(PROJ.transform(*np.array(q.coords).T)))
    return out


def warp(pts, year):
    """km の座標を、東京からの方角を保って時間の座標に移す"""
    ratio = np.array([T[year][c] for c in NAMES]) / RAD
    use = RAD >= 80  # 東京のすぐ近くは終電の値や端数の影響が大きい
    d = np.hypot(pts[:, None, 0] - XY[None, use, 0], pts[:, None, 1] - XY[None, use, 1])
    w = 1 / (d + 8) ** 3
    k = np.exp((w * np.log(ratio[use])).sum(1) / w.sum(1))
    return pts * k[:, None]


def draw(ax, year, shapes, lim, step, title, fs=15, key=KEY):
    ax.set_facecolor("#e9f0f4")
    for r in np.arange(step, lim * 2, step):
        ax.add_patch(plt.Circle((0, 0), r, fill=False, ec="#9fb4c0", lw=0.9))
        ax.text(r * np.cos(np.radians(-38)), r * np.sin(np.radians(-38)), f"{r:g} 時間", color="#5b7482",
                fontsize=fs - 3, ha="center", va="center", clip_on=True, bbox=dict(fc="#e9f0f4", ec="none", pad=1))
    for s in shapes:
        q = warp(s, year)
        ax.fill(q[:, 0], q[:, 1], fc="#cfc7ae", ec="white", lw=0.6)
    hours = np.array([T[year][c] for c in NAMES])
    p = XY * (hours / RAD)[:, None]
    top = NAMES[int(np.argmax(hours))]
    for (x, y), c, h in zip(p, NAMES, hours):
        hot = c == top
        ax.plot(x, y, "o", ms=9 if hot else 4.5, color="#c8372d" if hot else "#2b4a5c", zorder=5)
        if c in key:
            up = key[c] > 0 or (c == "鹿児島" and year == 1925)
            hh, mm = divmod(round(h * 60), 60)
            ax.annotate(f"{c} {hh}時間{mm:02d}分", (x, y), xytext=(9, 7 if up else -20), textcoords="offset points", zorder=7 if hot else 6,
                        fontsize=fs + (3 if hot else 0), color="#c8372d" if hot else "#1f2f38",
                        weight="bold" if hot else "normal",
                        bbox=dict(fc="white", ec="none", alpha=0.75, pad=1))
    ax.plot(0, 0, "*", ms=17, color="#1f2f38", zorder=6)
    ax.set_xlim(-lim, lim * 0.62)
    ax.set_ylim(-lim * 0.62, lim * 1.08)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(title, fontsize=fs + 7, loc="left")


NOTE = "東京からの方角は本物、中心からの長さは鉄道と船の時間。那覇は枠の外。海岸線は補間。海岸線: Natural Earth"


def main():
    shapes = rings()
    for y, name in ((1925, "1925年4月"), (2026, "いま (2025〜26年)")):
        fig, ax = plt.subplots(figsize=(13, 14.5))
        draw(ax, y, shapes, 37, 6, f"{name} の時間で描いた日本 (2 枚とも同じ縮尺)",
             key=KEY if y == 1925 else {"札幌": 1, "宮崎": -1})
        fig.text(0.03, 0.015, NOTE, fontsize=12, color="#444")
        fig.subplots_adjust(0.03, 0.04, 0.97, 0.95)
        fig.savefig(OUT / f"time-map-{y}.png", dpi=90)
        plt.close(fig)
    fig, axs = plt.subplots(1, 2, figsize=(22, 13))
    draw(axs[0], 1925, shapes, 37, 6, "1925年4月 (円は 6 時間ごと)")
    draw(axs[1], 2026, shapes, 9.2, 1, "いま (円は 1 時間ごと)")
    fig.text(0.02, 0.015, "それぞれの年の最大に合わせた縮尺。左右で円の間隔が違う。" + NOTE, fontsize=13, color="#444")
    fig.subplots_adjust(0.02, 0.05, 0.98, 0.94, 0.03)
    fig.savefig(OUT / "time-map-own-scale.png", dpi=80)
    plt.close(fig)


if __name__ == "__main__":
    main()
