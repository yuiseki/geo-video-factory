"""確認用の図 4 枚を trial/out/ に書く。

01 から 04 のあとに実行する。引数は、日本語フォントのファイルと、natural-earth の ne_10m_land.parquet。
  map_passes.png     峠の位置と高さ、計画のあった運河
  profiles.png       同じ縮尺の縦断。頂上の水面を 85 m にそろえた時の切る量
  sections.png       同じ縮尺の横断面。琵琶湖と敦賀、石生、パナマ
  sea_routes.png     名古屋と敦賀、大阪と釜山の道
標高は国土地理院の標高タイル (DEM10B)、海岸線は Natural Earth。田邊の論文の図は使わず、数字だけを使う。
"""
import json, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np, shapely, pyarrow.parquet as pq

O = Path(__file__).resolve().parent / "out"
font_manager.fontManager.addfont(sys.argv[1])
plt.rcParams["font.family"] = font_manager.FontProperties(fname=sys.argv[1]).get_name()
SEA, LANDC, INK = "#dfeaf2", "#f7f4ec", "#222"
t = pq.read_table(sys.argv[2]); c = [n for n in t.column_names if n.startswith("geom")][0]
land = shapely.intersection(shapely.make_valid(shapely.union_all(shapely.make_valid(shapely.from_wkb(t[c].to_pylist())))), shapely.box(125, 29, 146, 46))
box = dict(fc="white", ec="none", alpha=.85, pad=2)


def base(x0, x1, y0, y1, w):
    k = 1 / np.cos(np.radians((y0 + y1) / 2))
    fig, ax = plt.subplots(figsize=(w, w * (y1 - y0) * k / (x1 - x0)), dpi=110)
    ax.set_facecolor(SEA)
    for g in getattr(land, "geoms", [land]):
        if g.geom_type == "Polygon":
            ax.fill(*g.exterior.xy, fc=LANDC, ec="#8a8f94", lw=.6)
            for h in g.interiors: ax.fill(*h.xy, fc=SEA, ec="#8a8f94", lw=.6)
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect(k); ax.set_xticks([]); ax.set_yticks([])
    fig.subplots_adjust(0, 0, 1, 1)
    return fig, ax


PASS = [("石生 95.8 m", 135.0618, 35.1502, "加古川と由良川", -1.55, .62), ("山口 128 m", 131.1067, 34.1152, "", -.25, .55), ("胡麻 199 m", 135.4532, 35.1996, "由良川と桂川", -2.1, -.62),
        ("江の川の東 214 m", 132.7217, 34.623, "", -.9, .75), ("新道野 258 m", 136.122, 35.5769, "敦賀と琵琶湖", -.35, 1.15), ("水坂 277 m", 135.9174, 35.3935, "小浜と今津", -1.35, 1.25),
        ("雄物川と北上川 308 m", 140.717, 39.2929, "", -2.4, .75), ("生野 327 m", 134.7899, 35.1716, "市川と円山川", -2.1, 1.25), ("堺田 338 m", 140.614, 38.7348, "最上川と江合川", -2.8, .25), ("猪苗代の近く 538 m", 140.1938, 37.4858, "", -2.5, .7)]
fig, ax = base(130.4, 142.4, 33.4, 41.7, 12)
bi = np.array([[135.85, 35.02], [135.92, 35.0], [136.0, 35.15], [136.27, 35.35], [136.17, 35.51], [136.05, 35.3], [135.92, 35.12]])
ax.fill(*bi.T, fc="#9cc3de", ec="#5f8aa8", lw=.6)
A = np.array([[135.42, 34.68], [135.7, 34.87], [135.82, 34.89], [135.9, 34.97], [136.08, 35.25], [136.15, 35.5], [136.12, 35.58], [136.07, 35.65]])
B = np.array([[136.72, 35.03], [136.65, 35.2], [136.5, 35.34], [136.27, 35.38], [136.15, 35.5]])
ax.plot(*A.T, color="#c2410c", lw=3); ax.plot(*B.T, color="#1d6fa5", lw=3)
ax.annotate("1933 年 田邊朔郎の計画\n大阪、琵琶湖、敦賀 155 km", A[1], (134.6, 33.62), fontsize=15, color="#c2410c", arrowprops=dict(arrowstyle="-", color="#c2410c"), bbox=box)
ax.annotate("1960 年代 国が調べた計画\n伊勢湾、琵琶湖、敦賀 108 km", B[1], (137.6, 33.75), fontsize=15, color="#1d6fa5", arrowprops=dict(arrowstyle="-", color="#1d6fa5"), bbox=box)
for n, x, y, s, dx, dy in PASS:
    hot = n.startswith("石生")
    ax.annotate(n + ("\n" + s if s else ""), (x, y), (x + dx, y + dy), fontsize=17 if hot else 13, color="#b91c1c" if hot else INK, ha="left", va="center", bbox=box, arrowprops=dict(arrowstyle="-", color="#777", lw=.8), zorder=6)
    ax.plot(x, y, "o", ms=11 if hot else 7, mfc="#b91c1c" if hot else "white", mec="#b91c1c", mew=1.6, zorder=7)
ax.text(130.6, 41.35, "本州を横切る谷のいちばん低い峠 (高さは国土地理院の標高から計算)", fontsize=17, va="top", bbox=box)
ax.text(130.6, 40.9, "津軽海峡と陸奥湾へ出る津軽半島の峠は除く", fontsize=13, va="top", bbox=box)
fig.savefig(O / "map_passes.png"); plt.close(fig)

P = json.load(open(O / "profiles.json"))
key = lambda s: next(k for k in P if s in k)
sel = [("石生", "加古川と由良川 (石生)", 26), ("深坂", "敦賀と琵琶湖 (新道野)", 234), ("関ケ原", "揖斐川と琵琶湖 (関ケ原)", 191), ("胡麻", "桂川と由良川 (胡麻)", 520), ("生野", "市川と円山川 (生野)", 1033), ("堺田", "江合川と最上川 (堺田)", 1412)]
fig, axs = plt.subplots(6, 1, figsize=(13, 14), dpi=100, sharex=True, sharey=True)
for a, (s, n, v) in zip(axs, sel):
    p = P[key(s)]; x, h = np.array(p["km"]), np.array(p["h"], float); i = np.nanargmax(h); x = x - x[i]
    a.fill_between(x, 0, h, color="#e4ddcf"); a.fill_between(x, 75, h, where=h > 75, color="#d97745"); a.axhline(85, color="#1d6fa5", lw=1.5)
    a.set_xlim(-32, 32); a.set_ylim(0, 480); a.text(-31.5, 455, f"{n}  切る土 約 {v:,} 百万 m3", fontsize=15, va="top"); a.set_ylabel("標高 m")
    a.spines[["top", "right"]].set_visible(False)
axs[-1].set_xlabel("峠からの距離 km (青い線が、運河の水面 85 m。高さは横の約 20 倍に伸ばしている)"); fig.tight_layout(); fig.savefig(O / "profiles.png"); plt.close(fig)

fig, axs = plt.subplots(3, 1, figsize=(13, 13), dpi=100, sharex=True, sharey=True)


def cut(a, off, g, bottom, half, title, col):
    x = np.linspace(-420, 420, 1681); y = np.interp(x, off, g); s = bottom + np.maximum(0, abs(x) - half)
    s = np.minimum(s, y); w = bottom + 10
    a.fill_between(x, -20, y, color="#e4ddcf"); a.fill_between(x, s, y, where=y > s, color=col); a.fill_between(x, s, w, where=s < w, color="#1d6fa5")
    a.set_title(title, fontsize=16, loc="left"); a.set_aspect("equal"); a.set_xlim(-420, 420); a.set_ylim(0, 360); a.set_ylabel("標高 m"); a.spines[["top", "right"]].set_visible(False)
    print(title, "断面積", round(float(np.sum(np.where(y > s, y - s, 0)) * (x[1] - x[0]))), "m2")


for a, s, n in ((axs[0], "深坂", "敦賀と琵琶湖 (いちばん高い所、底の幅 80 m)"), (axs[1], "石生", "石生の近く (線のいちばん高い所、底の幅 80 m)")):
    p = P[key(s)]; g = np.array(p["cross"], float)
    cut(a, np.linspace(-600, 600, len(g)), g, 75, 40, n, "#d97745")
cut(axs[2], np.array([-600, 600]), np.array([101.6, 101.6]), 12.2, 45.7, "パナマ運河のクレブラ (底の幅 91.4 m。平らな地面と 1 割の法面は仮の形)", "#8c8c8c")
axs[-1].set_xlabel("運河の中心からの距離 m (縦と横は同じ縮尺)"); fig.tight_layout(); fig.savefig(O / "sections.png"); plt.close(fig)

R = json.load(open(O / "sea_routes.json"))
fig, ax = base(127.6, 143.2, 31.2, 43.2, 11)
for q, col, ls in ((R["名古屋港の外|敦賀港の外"]["関門"], "#b45309", "-"), (R["名古屋港の外|敦賀港の外"]["津軽"], "#6b7280", "--"), (R["大阪港の外|釜山"]["関門"], "#7c3aed", "-"), ([R["大阪港の外|釜山"]["運河の後"]], "#1d6fa5", "-")):
    for s in q: ax.plot(*np.array(s).T, color=col, lw=2.6, ls=ls)
ax.plot(*A.T, color="#1d6fa5", lw=3); ax.plot(*B.T, color="#0f766e", lw=4)
for s, x, y, col in (("名古屋から敦賀、関門まわり 約 1,360 km", 131.6, 31.9, "#b45309"), ("名古屋から敦賀、津軽まわり 約 2,000 km", 136.2, 42.5, "#6b7280"), ("名古屋から敦賀、運河なら 約 115 km", 137.2, 36.2, "#0f766e"), ("大阪から釜山、関門まわり 約 675 km", 127.8, 33.0, "#7c3aed"), ("大阪から釜山、運河を通ると 約 805 km", 128.4, 37.3, "#1d6fa5")):
    ax.text(x, y, s, color=col, fontsize=15, bbox=box, zorder=9)
fig.savefig(O / "sea_routes.png")
