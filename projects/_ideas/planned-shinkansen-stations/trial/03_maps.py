"""全国の地図 1 枚と、予定地の空中写真 6 枚を作る。

再現の手順: 01_measure.py のあとに、GEO_DATA を付けて python projects/_ideas/planned-shinkansen-stations/trial/03_maps.py
背景は国土地理院の全国最新写真 (seamlessphoto)。tmp/.cache/gsi/ に無いタイルだけ 1 枚ずつ取る。
"""
import io, math, os, time, urllib.request
from pathlib import Path
import geopandas as gpd, matplotlib, pandas as pd
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from shapely import union_all
from shapely.geometry import Polygon
from matplotlib import patheffects as pe
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
N02 = ROOT / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8"
rail = gpd.read_file(N02 / "N02-25_RailroadSection.geojson")
sta = gpd.read_file(N02 / "N02-25_Station.geojson")
pref = gpd.read_parquet(Path(os.environ["GEO_DATA"]) / "jp-admin-2026-09/data/prefectures.parquet")
m = pd.read_csv(HERE.parent / "research/measured.csv")
halo = lambda w=3, c="white": [pe.withStroke(linewidth=w, foreground=c)]

later, ab, c, on = (m[m.group.isin(g)] for g in (["later"], ["a", "b"], ["c"], ["ongoing"]))
fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100)
fig.subplots_adjust(0, 0, 1, 1)
ax.set_facecolor("#dfe8ee")
# 市区町村のすき間の小さな穴をふさぐ
solid = lambda g: union_all([Polygon(q.exterior, [h for h in q.interiors if Polygon(h).area > .02]) for q in getattr(g, "geoms", [g]) if q.area > 1e-4])
pref["geometry"] = [solid(g).buffer(.004).buffer(-.004).simplify(.004) for g in pref.simplify(.003).buffer(0)]
pref.plot(ax=ax, color="#f7f5f0", edgecolor="#c9c5bb", lw=.6)
rail[rail.N02_002 == "1"].plot(ax=ax, color="#4a5560", lw=2.2)
s = sta[sta.N02_002 == "1"].drop_duplicates(["N02_005"])
s = s[~s.N02_005.isin(later.name)]
p = gpd.GeoSeries([g.interpolate(.5, normalized=True) for g in s.geometry])
ax.scatter(p.x, p.y, s=26, color="white", edgecolor="#4a5560", lw=1.4, zorder=4, label="はじめからの新幹線の駅")
for d, col, mk, sz, lab in ((later, "#0a7d54", "s", 90, f"あとから造られた駅 {len(later)}"),
                            (c, "#c98a00", "D", 80, f"要望や構想で終わった駅 (費用が未確認) {len(c)}"),
                            (on, "#2b6cb0", "^", 110, f"誘致や調査が続いている駅 {len(on)}"),
                            (ab, "#c62828", "X", 230, f"計画が進んだのに、できなかった駅 {len(ab)}")):
    ax.scatter(d.lon, d.lat, s=sz, color=col, marker=mk, edgecolor="white", lw=1, zorder=6, label=lab)
off = {"南びわ湖": (-40, -85), "新宿": (70, -40), "早岐": (-30, 60), "川島": (-10, 95), "千曲": (-120, 60), "白山": (-140, 10), "防府": (-20, -60)}
for r in ab.itertuples():
    ax.annotate(r.name, (r.lon, r.lat), xytext=off[r.name], textcoords="offset points", fontsize=27, weight="bold", color="#c62828",
                path_effects=halo(5), zorder=8, arrowprops=dict(arrowstyle="-", color="#c62828", lw=1.4))
ax.set_xlim(128.6, 143.6)
ax.set_ylim(31.0, 42.1)
ax.set_aspect(1 / math.cos(math.radians(36.5)), adjustable="datalim")
ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes, color="#dfe8ee", zorder=-5))
ax.axis("off")
ax.legend(loc="lower right", fontsize=20, frameon=True, facecolor="white", edgecolor="none", borderpad=.8)
fig.text(.02, .93, "計画されたのに、できなかった新幹線の駅", fontsize=38, weight="bold", color="#222")
fig.text(.01, .012, "国土数値情報 (鉄道、行政区域) をもとに作成。予定地の番地が資料に無い駅は、近い駅のそばに置いた。", fontsize=13, color="#444")
fig.savefig(OUT / "map_all.png")
plt.close(fig)

TILES = ROOT / "tmp/.cache/gsi/seamlessphoto"
def tile(z, x, y):
    f = TILES / f"{z}/{x}/{y}.jpg"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        u = f"https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg"
        f.write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=30).read())
        time.sleep(.15)
    return Image.open(f).convert("RGB")

def px(lon, lat, z):
    n = 256 * 2 ** z
    return (np.asarray(lon) + 180) / 360 * n, (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n

NOTE = {"南びわ湖": "草津線との交差部", "千曲": "屋代高校前駅のそば (仮の位置)", "川島": "吾妻線との交差部", "白山": "加賀笠間駅のそば (仮の位置)",
        "早岐": "いまの早岐駅。新幹線の線路は無い", "宮島口": "宮島口駅に近い新幹線の線路 (仮の位置)"}
W, H = 1600, 900
for name, z in (("南びわ湖", 16), ("千曲", 15), ("川島", 15), ("白山", 15), ("早岐", 15), ("宮島口", 15)):
    r = m[m.name == name].iloc[0]
    cx, cy = px(r.lon, r.lat, z)
    x0, y0 = cx - W / 2, cy - H / 2
    im = Image.new("RGB", (W, H))
    for tx in range(int(x0 // 256), int((x0 + W) // 256) + 1):
        for ty in range(int(y0 // 256), int((y0 + H) // 256) + 1):
            im.paste(tile(z, tx, ty), (round(tx * 256 - x0), round(ty * 256 - y0)))
    fig, ax = plt.subplots(figsize=(16, 9), dpi=100)
    fig.subplots_adjust(0, 0, 1, 1)
    ax.imshow(im)
    near = rail.cx[r.lon - .06:r.lon + .06, r.lat - .06:r.lat + .06]
    for g in near.itertuples():
        a, b = px(*np.array(g.geometry.coords)[:, :2].T, z)
        ax.plot(a - x0, b - y0, color="#ff5252" if g.N02_002 == "1" else "#ffe082", lw=4 if g.N02_002 == "1" else 2, alpha=.85)
    ax.scatter([W / 2], [H / 2], s=1500, facecolor="none", edgecolor="white", lw=4)
    ax.text(30, 60, name, fontsize=36, weight="bold", color="white", path_effects=halo(5, "#222"))
    ax.text(30, 105, NOTE[name], fontsize=20, color="white", path_effects=halo(4, "#222"))
    k = 500 / (40075016.686 * math.cos(math.radians(r.lat)) / 256 / 2 ** z)
    ax.plot([W - 60 - k, W - 60], [H - 70] * 2, color="white", lw=5)
    ax.text(W - 60 - k / 2, H - 85, "500 m", color="white", fontsize=17, ha="center", path_effects=halo(3, "#222"))
    ax.text(20, H - 18, "国土地理院 全国最新写真。線は国土数値情報 (赤は新幹線、黄は在来線)", color="white", fontsize=13, path_effects=halo(3, "#222"))
    ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
    fig.savefig(OUT / f"site_{ {'南びわ湖': 'ritto', '千曲': 'chikuma', '川島': 'shibukawa', '白山': 'hakusan', '早岐': 'haiki', '宮島口': 'miyajimaguchi'}[name]}.png")
    plt.close(fig)
