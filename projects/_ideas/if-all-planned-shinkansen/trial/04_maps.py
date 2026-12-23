"""いまと全部の地図、所要時間の順位の図、時間で描いた地図の PNG を作り、新幹線の駅が無い県を数える。

01 から 03 の後に動かす。環境変数 NE_ADMIN1 に Natural Earth 10m admin 1 の zip のパスを入れる。
時間の地図の描き方は farthest-capital-by-time/trial/03_time_map.py と同じ (方角は本物、長さは時間、海岸線は補間)。
"""
import os
from pathlib import Path
import geopandas as gpd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd
from pyproj import Transformer
from shapely.geometry import LineString, Point

HERE = Path(__file__).resolve().parent
N02 = HERE.parents[3] / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8"
OUT = HERE / "out"
plt.rcParams["font.family"] = "Noto Sans CJK JP"
SEA, LAND, OLD, MID, NEW, INK = "#dfe9ef", "#f7f5ee", "#1f4e79", "#7a8b99", "#d1495b", "#1f2f38"
adm = gpd.read_file(os.environ["NE_ADMIN1"])
adm = adm[adm.admin == "Japan"]
rail = gpd.read_file(N02 / "N02-25_RailroadSection.geojson")
rail = rail[rail.N02_002 == "1"]
sta = gpd.read_file(N02 / "N02-25_Station.geojson")
sta = sta[sta.N02_002 == "1"]
ST = pd.read_csv(HERE / "stations.csv")
SEC = pd.read_csv(HERE / "sections.csv")
pos = {(r.line, r.station): (r.lon, r.lat) for r in ST.itertuples()}

# 駅のある都道府県
m = adm.to_crs(6677)


def prefs(points):
    g = gpd.GeoSeries([Point(p) for p in points], crs=4326).to_crs(6677)
    return {str(m.name_ja.iloc[int(m.distance(p).argmin())]) for p in g}


now_pt = [(g.centroid.x, g.centroid.y) for g in sta.geometry]
P1 = prefs(now_pt)
P2 = P1 | prefs([(a, b) for a, b in zip(ST[ST.stage == 2].lon, ST[ST.stage == 2].lat)])
P3m = P2 | prefs([(a, b) for a, b, h in zip(ST.lon, ST.lat, ST.how) if h == "最小の駅"])
P3 = P2 | prefs(list(zip(ST.lon, ST.lat)))
allp = set(adm.name_ja)
assert len(allp) == 47
txt = [f"{n}: {len(p)} 都道府県、無いのは {len(allp - p)}: {' '.join(sorted(allp - p))}" for n, p in (("いま", P1), ("整備計画まで", P2), ("全部、最小の駅", P3m), ("全部、仮の駅", P3))]
print("\n".join(txt))
(OUT / "prefectures.txt").write_text("\n".join(txt), encoding="utf-8")

# 1. いまと全部
fig, axs = plt.subplots(1, 2, figsize=(19, 11.2), facecolor="white")
for ax, title in zip(axs, ("いま走っている新幹線　約 2,956 km", "計画がすべてできた時　約 6,810 km")):
    ax.set_facecolor(SEA)
    adm.plot(ax=ax, fc=LAND, ec="#c9c4b4", lw=0.5)
    rail.plot(ax=ax, color=OLD, lw=3.2, zorder=3)
    ax.set_xlim(128.6, 146.2); ax.set_ylim(30.3, 45.8); ax.set_aspect(1 / np.cos(np.radians(37)))
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(title, fontsize=24, loc="left", color=INK)
ax = axs[1]
for r in SEC.itertuples():
    a, b = pos[(r.line, r.a)], pos[(r.line, r.b)]
    ax.plot(*zip(a, b), color=NEW if r.stage == 3 else "#e09f3e", lw=3.4, zorder=4 + (r.stage == 3), solid_capstyle="round", ls="-" if r.stage == 3 else (0, (2.2, 0.9)))
s3 = ST[(ST.stage == 3)]
ax.scatter(s3.lon, s3.lat, s=13, fc="white", ec=NEW, lw=1, zorder=7)
for n, x, y, dx, dy in (("札幌", 141.35, 43.07, .3, .35), ("旭川", 142.36, 43.76, .3, .1), ("秋田", 140.13, 39.72, -1.25, .05), ("山形", 140.33, 38.25, .25, .1), ("新潟", 139.06, 37.91, -1.2, .15),
                        ("鳥取", 134.23, 35.5, -.4, .35), ("松江", 133.06, 35.47, -.6, .35), ("高知", 133.54, 33.57, .1, -.6), ("松山", 132.75, 33.84, -.9, -.55), ("徳島", 134.55, 34.07, .3, -.35),
                        ("大分", 131.6, 33.23, .1, -.55), ("宮崎", 131.43, 31.92, .3, -.1), ("東京", 139.77, 35.68, .5, -.1), ("大阪", 135.5, 34.73, .35, -.65)):
    ax.text(x + dx, y + dy, n, fontsize=16, color=INK, zorder=9, bbox=dict(fc="white", ec="none", alpha=.75, pad=.8))
for y, c, ls, t in ((44.9, OLD, "-", "いま走っている線"), (44.2, "#e09f3e", (0, (2.2, 0.9)), "工事中と整備計画の線　約 830 km"), (43.5, NEW, "-", "基本計画のままの線　約 3,030 km")):
    ax.plot([129.1, 130.4], [y, y], color=c, lw=4, ls=ls)
    ax.text(130.7, y, t, fontsize=16, va="center", color=INK)
fig.text(.02, .035, "基本計画の線は、告示の起点、終点、経過地をいまの鉄道に沿って結んだ仮の線。小さい丸は仮の駅。沖縄県と一部の島は枠の外 (沖縄県に新幹線の計画は無い)。", fontsize=14, color="#444")
fig.text(.02, .012, "国土数値情報 (鉄道、国土交通省)、運輸省告示、数字でみる鉄道 2017 (乗りものニュースの引用)、Natural Earth から作成", fontsize=12.5, color="#666")
fig.subplots_adjust(.015, .065, .985, .95, .02)
fig.savefig(OUT / "map-now-and-all.png", dpi=75)
plt.close(fig)

# 2. 東京からの時間
T = pd.read_csv(HERE / "travel_times.csv")
T = T[T.origin == "東京"]
q = T[(T.speed == 210) & (T.change == 15)].pivot(index="capital", columns="stage", values="minutes")
lo, hi = (T[(T.speed == v) & (T.change == 15) & (T.stage == 3)].set_index("capital").minutes for v in (260, 170))
q = q[q[1] >= 175].sort_values(1)
fig, ax = plt.subplots(figsize=(15, 12.5), facecolor="white")
hm = lambda v: f"{int(v) // 60}:{int(v) % 60:02d}"
for i, (c, r) in enumerate(q.iterrows()):
    ax.plot([hi[c], lo[c]], [i, i], color="#f0b8c0", lw=11, zorder=1, solid_capstyle="butt")
    ax.plot([r[3], r[1]], [i, i], color="#b9c3ca", lw=2, zorder=2)
    ax.plot(r[1], i, "o", ms=11, color=OLD, zorder=4)
    ax.plot(r[2], i, "D", ms=8, color="#e09f3e", zorder=3)
    ax.plot(r[3], i, "o", ms=11, color=NEW, zorder=5)
    ax.text(r[1] + 9, i, hm(r[1]), va="center", fontsize=14, color=OLD)
    ax.text(min(r[3], lo[c]) - 9, i, hm(r[3]), va="center", ha="right", fontsize=14, color=NEW)
ax.axvline(180, color=INK, lw=1.3, ls=(0, (4, 3)), zorder=0)
ax.text(180, len(q) - .35, "3 時間", ha="center", fontsize=15, color=INK)
ax.set_yticks(range(len(q)), q.index, fontsize=17)
ax.set_xticks(range(60, 541, 60), [f"{h} 時間" for h in range(1, 10)], fontsize=14)
ax.set_xlim(50, 560); ax.set_ylim(-.8, len(q) + .4)
ax.grid(axis="x", color="#e6e6e6"); ax.set_axisbelow(True)
[s.set_visible(False) for s in ax.spines.values()]
ax.set_title("東京から県庁所在地まで　青: いま　黄: 整備計画の線まで　赤: 計画がすべてできた時", fontsize=20, loc="left", color=INK, pad=14)
fig.text(.02, .012, "鉄道だけ。乗り換え 1 回 15 分の計算値で、いまの実際の乗り継ぎより 10〜20 分ほど短く出る。赤は表定 210 km/h、薄い赤の帯は 170〜260 km/h の仮の計算。", fontsize=12.5, color="#444")
fig.subplots_adjust(.085, .075, .98, .935)
fig.savefig(OUT / "tokyo-times.png", dpi=80)
plt.close(fig)

# 3. 時間で描いた地図
CAPS = pd.read_csv(HERE.parents[1] / "farthest-capital-by-time/trial/capitals.csv").set_index("capital").rename(index={"浦和": "さいたま"})
TOKYO = (139.767, 35.681)
PROJ = Transformer.from_crs(4326, f"+proj=aeqd +lat_0={TOKYO[1]} +lon_0={TOKYO[0]} +ellps=GRS80 +units=km", always_xy=True)
rings = []
for n, g in zip(adm.name_ja, adm.geometry):
    if str(n).startswith("沖縄"):
        continue
    for p in getattr(g, "geoms", [g]):
        if p.area > .004 and p.centroid.y > 30.2:
            rings.append(np.column_stack(PROJ.transform(*np.array(p.exterior.segmentize(.03).coords).T)))
fig, axs = plt.subplots(1, 2, figsize=(20, 12), facecolor="white")
Q = T[(T.speed == 210) & (T.change == 15)].pivot(index="capital", columns="stage", values="minutes") / 60
names = list(Q.index)
XY = np.array([PROJ.transform(CAPS.lon[c], CAPS.lat[c]) for c in names])
R = np.hypot(*XY.T)
use = R >= 80
for ax, st, title in ((axs[0], 1, "いまの時間で描いた日本"), (axs[1], 3, "計画がすべてできた時の時間で描いた日本")):
    h = Q[st].to_numpy()
    ratio = h / R
    ax.set_facecolor(SEA)
    for k in range(1, 13):
        ax.add_patch(plt.Circle((0, 0), k, fill=False, ec="#9fb4c0" if k != 3 else INK, lw=.9 if k != 3 else 1.8))
        ax.text(k * np.cos(np.radians(-40)), k * np.sin(np.radians(-40)), f"{k} 時間", fontsize=13, color="#5b7482", ha="center", va="center", clip_on=True, bbox=dict(fc=SEA, ec="none", pad=1))
    for s in rings:
        d = np.hypot(s[:, None, 0] - XY[None, use, 0], s[:, None, 1] - XY[None, use, 1])
        w = 1 / (d + 8) ** 3
        z = s * np.exp((w * np.log(ratio[use])).sum(1) / w.sum(1))[:, None]
        ax.fill(z[:, 0], z[:, 1], fc="#cfc7ae", ec="white", lw=.5)
    p = XY * ratio[:, None]
    lab = {"札幌": (9, 6), "宮崎": (9, -16), "鹿児島": (-20, -24), "長崎": (-80, 14), "松江": (-20, 14), "徳島": (12, -10), "高知": (8, -20), "松山": (-60, -18), "秋田": (-60, 8), "広島": (-40, 12), "大阪": (10, -16), "福岡": (-70, 12)}
    for (x, y), c, v in zip(p, names, h):
        ax.plot(x, y, "o", ms=6, color=NEW if c in ("宮崎", "徳島", "松江", "高知", "松山", "札幌") else "#2b4a5c", zorder=5)
        if c in lab and (st == 1 or c not in ("高知", "広島", "松山", "大阪")):
            ax.annotate(f"{c} {hm(round(v * 60))}", (x, y), xytext=lab[c], textcoords="offset points", fontsize=15, color=INK, zorder=6, bbox=dict(fc="white", ec="none", alpha=.75, pad=.8))
    ax.plot(0, 0, "*", ms=17, color=INK, zorder=6)
    ax.set_xlim(-9, 3.4); ax.set_ylim(-4.8, 8); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(title, fontsize=22, loc="left", color=INK)
fig.text(.015, .015, "2 枚とも同じ縮尺。東京からの方角は本物、中心からの長さは鉄道の時間 (計算値、右は表定 210 km/h の仮の計算)。海岸線は補間で、形は目安。沖縄県は枠の外。海岸線: Natural Earth", fontsize=13, color="#444")
fig.subplots_adjust(.01, .05, .99, .95, .02)
fig.savefig(OUT / "time-map-now-and-all.png", dpi=72)
plt.close(fig)
for f in OUT.glob("*.png"):
    print(f.name, f.stat().st_size // 1024, "KB")
