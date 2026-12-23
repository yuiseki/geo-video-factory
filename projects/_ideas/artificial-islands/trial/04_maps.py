"""確認用の図を trial/out/ に作る (全国の地図、同じ縮尺の 6 島、昔と今の写真、計画といまの人口)。

写真は地理院タイル (出典: 国土地理院)。タイルは 1 枚ずつ間をあけて取り、<cache_dir>/tiles に残す。
島の形と陸は OSM (© OpenStreetMap contributors、ODbL)。人口は 2025 年国勢調査。
使い方 (01 と同じ囲みで): python3 projects/_ideas/artificial-islands/trial/04_maps.py <bridged_cache_dir> <cache_dir>
"""
import io, math, sys, time, urllib.error, urllib.request
from pathlib import Path

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely
from matplotlib.collections import PolyCollection
from PIL import Image

BR, C = Path(sys.argv[1]), Path(sys.argv[2])
OUT = Path(__file__).parent / "out"
plt.rcParams["font.family"] = "Noto Sans CJK JP"
R = 6378137.0; W = 2 * math.pi * R
SEA, LAND, INK, HOT, GREY = "#dfe9ee", "#f7f5ef", "#22303a", "#d1495b", "#7b8a94"
d = pd.read_parquet(C / "islands_final.parquet")
d = d[d["判定"] == "in"].reset_index(drop=True)
g = shapely.from_wkb(d.wkb.to_numpy())
base = shapely.from_wkb(pd.read_parquet(BR / "islands.parquet", columns=["wkb"]).wkb.to_numpy())


def merc(lo, la):
    return math.radians(lo) * R, R * math.log(math.tan(math.pi / 4 + math.radians(la) / 2))


def polys(ax, gs, **k):
    ax.add_collection(PolyCollection([shapely.get_coordinates(q.exterior) for a in gs for q in shapely.get_parts(a) if len(shapely.get_coordinates(q))], **k))


def photo(layer, ext, z, x0, y0, x1, y1):
    T = C / "tiles"; T.mkdir(exist_ok=True)
    res = W / 2**z / 256
    a, b = int((x0 + W / 2) / res / 256), int((x1 + W / 2) / res / 256)
    c, e = int((W / 2 - y1) / res / 256), int((W / 2 - y0) / res / 256)
    im = Image.new("RGB", ((b - a + 1) * 256, (e - c + 1) * 256), "#ccd6dc")
    for x in range(a, b + 1):
        for y in range(c, e + 1):
            f = T / f"{layer}_{z}_{x}_{y}"
            if not f.exists():
                try:
                    v = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}", timeout=20).read()
                except urllib.error.HTTPError as q:
                    if q.code != 404:
                        raise
                    v = b""
                f.write_bytes(v); time.sleep(.1)
            if f.stat().st_size:
                im.paste(Image.open(io.BytesIO(f.read_bytes())).convert("RGB"), ((x - a) * 256, (y - c) * 256))
    l, t = a * 256 * res - W / 2, W / 2 - c * 256 * res
    return im, (l, l + im.width * res, t - im.height * res, t)


def row(n):
    return d.index[d["名前"] == n][0]


def save(fig, n, dpi):
    fig.savefig(OUT / n, dpi=dpi, facecolor="white"); plt.close(fig)
    im = Image.open(OUT / n).convert("RGB")
    if (OUT / n).stat().st_size > 9e5:
        im.quantize(200).save(OUT / n, optimize=True)
    print(n, im.size, (OUT / n).stat().st_size)


# 1. 全国
fig = plt.figure(figsize=(16, 9.6)); ax = fig.add_axes((.02, .045, .5, .855)); ax.set_facecolor(SEA)
big = [shapely.simplify(q, 900) for q in base if q.area > 4e6]
def dots(a, s):
    z = d.p2025 < 100
    a.scatter([p.x for p in shapely.centroid(g[z])], [p.y for p in shapely.centroid(g[z])], s=16, c="white", ec=GREY, lw=1, zorder=3)
    q = d[~z].sort_values("p2025", ascending=False)
    ct = shapely.centroid(g[q.index])
    a.scatter(shapely.get_x(ct), shapely.get_y(ct), s=np.maximum(q.p2025 * s, 9), c=HOT, alpha=.55, ec="white", lw=.6, zorder=4)
polys(ax, big, fc=LAND, ec="#b9c3c8", lw=.4); dots(ax, .02)
x0, y0 = merc(128.6, 30.2); x1, y1 = merc(146.2, 45.7); ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
fine = [shapely.simplify(q, 60) for q in base if q.area > 3e4]
ft = shapely.STRtree(fine)
for (lo0, la0, lo1, la1), pos, t in (((139.55, 35.42, 140.12, 35.70), (.535, .485, .445, .39), "東京湾の西側"), ((134.95, 34.45, 135.52, 34.80), (.535, .045, .26, .39), "大阪湾"), ((127.55, 26.05, 128.0, 26.45), (.805, .045, .175, .39), "沖縄本島の中南部")):
    a = fig.add_axes(pos); a.set_facecolor(SEA)
    u0, v0 = merc(lo0, la0); u1, v1 = merc(lo1, la1)
    polys(a, [fine[i] for i in ft.query(shapely.box(u0, v0, u1, v1))], fc=LAND, ec="#b9c3c8", lw=.5)
    polys(a, g, fc="#c9d3d8", ec=GREY, lw=.6)
    dots(a, .02)
    a.set_xlim(u0, u1); a.set_ylim(v0, v1); a.set_aspect("equal", adjustable="datalim"); a.set_xticks([]); a.set_yticks([]); a.set_title(t, fontsize=13, color=INK, loc="left", pad=3)
ax.set_xticks([]); ax.set_yticks([]); ax.set_aspect("equal", adjustable="datalim")
n = int((d.p2025 >= 100).sum())
fig.suptitle(f"日本の人工島 {len(d)} 島に、約 {d.p2025.sum()/1e4:.1f} 万人が住んでいる (2025 年)", fontsize=20, color=INK, x=.02, ha="left", y=.985)
fig.text(.02, .915, f"赤い円は 100 人以上が住む {n} 島 (広さが人数)、白い点は 100 人に届かない {len(d)-n} 島。0.1 km² 以上の島", fontsize=13, color=INK)
fig.text(.02, .012, "人口: 令和 7 年国勢調査 (町丁・字) を加工。島の形: © OpenStreetMap contributors (ODbL)", fontsize=10, color=GREY)
save(fig, "01_japan.png", 90)

# 2. 同じ縮尺の 6 島
six = [("東京 豊洲", "豊洲 (東京)"), ("大阪 咲洲", "咲洲 (大阪)"), ("神戸 六甲アイランド", "六甲アイランド (神戸)"), ("福岡 アイランドシティ", "アイランドシティ (福岡)"), ("神戸 ポートアイランド", "ポートアイランド (神戸)"), ("川崎・横浜 扇島", "扇島 (川崎・横浜)")]
fig, axs = plt.subplots(2, 3, figsize=(14, 10.4))
for a, (k, t) in zip(axs.flat, six):
    i = row(k); f = math.cos(math.radians(d.lat[i])); b = g[i].bounds; h = 2350 / f
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    im, e = photo("seamlessphoto", "jpg", 14, cx - h, cy - h, cx + h, cy + h)
    a.imshow(im, extent=e); polys(a, [g[i]], fc="none", ec="#ffd23f", lw=2)
    a.plot([cx + h * .92 - 1000 / f, cx + h * .92], [cy - h * .92] * 2, c="white", lw=4)
    a.text(cx + h * .92 - 500 / f, cy - h * .89, "1 km", c="white", ha="center", va="bottom", fontsize=11)
    a.set_xlim(cx - h, cx + h); a.set_ylim(cy - h, cy + h); a.set_xticks([]); a.set_yticks([])
    p = d.p2025[i]; a.set_title(f"{t}\n{d.area[i]:.1f} km²、{p:,.0f} 人", fontsize=14, color=INK)
fig.suptitle("同じ縮尺で並べた 6 つの人工島 (人口は 2025 年)", fontsize=19, color=INK)
fig.text(.02, .012, "写真: 国土地理院 (全国最新写真)。島の線: © OpenStreetMap contributors。人口: 令和 7 年国勢調査を加工", fontsize=10, color=GREY)
fig.subplots_adjust(.02, .04, .98, .88, .04, .16); save(fig, "02_six_same_scale.png", 80)

# 3. 昔と今
fig, axs = plt.subplots(2, 3, figsize=(14, 10.2))
sets = [("東京 豊洲", "豊洲", [("ort_USA10", "png", "1945 から 50 年"), ("gazo1", "jpg", "1974 から 78 年"), ("seamlessphoto", "jpg", "いま")]),
        ("神戸 ポートアイランド", "ポートアイランド", [("ort_USA10", "png", "1945 から 50 年"), ("gazo1", "jpg", "1974 から 78 年"), ("seamlessphoto", "jpg", "いま")])]
for r_, (k, t, ls) in zip(axs, sets):
    i = row(k); b = g[i].bounds; h = max(b[2] - b[0], b[3] - b[1]) * .56; cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    for a, (l, x, y) in zip(r_, ls):
        im, e = photo(l, x, 14, cx - h, cy - h, cx + h, cy + h)
        a.imshow(im, extent=e); polys(a, [g[i]], fc="none", ec="#ffd23f", lw=1.6)
        a.set_xlim(cx - h, cx + h); a.set_ylim(cy - h, cy + h); a.set_xticks([]); a.set_yticks([]); a.set_title(f"{t} {y}", fontsize=14, color=INK)
fig.text(.02, .012, "写真: 国土地理院 (地理院タイル)。黄色い線はいまの島の形 (© OpenStreetMap contributors)", fontsize=10, color=GREY)
fig.subplots_adjust(.02, .04, .98, .95, .04, .1); save(fig, "03_then_now.png", 75)

# 4. 計画といま
s = pd.read_parquet(C / "town_share.parquet")
def town(isl, names=None):
    q = s[(s.name == isl)]
    return (q.p2025.fillna(0) * q.sh)[q.S_NAME.isin(names) if names else slice(None)].sum()
P = [("アイランドシティ (福岡)", 18000, town("福岡 アイランドシティ")),
     ("南芦屋浜 (兵庫県芦屋市)", 8000, town("芦屋 南芦屋浜")),
     ("豊崎 (沖縄県豊見城市)", 7000, town("豊見城 豊崎")),
     ("ポートアイランド (神戸)", 20000, town("神戸 ポートアイランド")),
     ("六甲アイランド (神戸)", 30000, town("神戸 六甲アイランド")),
     ("南港ポートタウン (大阪の咲洲)", 40000, town("大阪 咲洲", ["南港中二丁目", "南港中三丁目", "南港中四丁目", "南港中五丁目"]))]
P.sort(key=lambda v: -v[2] / v[1])
fig, ax = plt.subplots(figsize=(13, 6.8))
for y, (n, a, b) in enumerate(P[::-1]):
    ax.barh(y, a, .62, fc="none", ec=GREY, lw=1.6); ax.barh(y, b, .62, fc=HOT)
    ax.text(max(a, b) + 500, y, f"計画 {a:,} 人、いま {b:,.0f} 人 ({100*b/a:.0f}%)", va="center", fontsize=14, color=INK)
    print(n, a, round(b), round(100 * b / a, 1))
ax.set_yticks(range(len(P)), [p[0] for p in P[::-1]], fontsize=14, color=INK); ax.set_xlim(0, 60000); ax.set_xticks([])
ax.spines[:].set_visible(False); ax.tick_params(length=0)
ax.set_title("人工島の街の、計画の人口といまの人口", fontsize=19, color=INK, loc="left", pad=14)
fig.text(.02, .02, "枠は計画、赤は 2025 年国勢調査。計画の年と範囲は島で違う (出典は research/findings.md)", fontsize=11, color=GREY)
fig.subplots_adjust(.25, .08, .98, .9); save(fig, "04_plan_vs_now.png", 90)
