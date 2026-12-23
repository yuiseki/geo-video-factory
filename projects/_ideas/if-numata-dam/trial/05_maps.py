"""確認用の地図 2 枚を trial/out/ に書く。

手順: 02_sensitivity.py と 03_places.py のあとで python3 projects/_ideas/if-numata-dam/trial/05_maps.py <日本語フォントのファイル>
背景は国土地理院の標高タイル (DEM10B) の陰影、線路と道は OpenStreetMap (ODbL)。勧告の付図の図版は使わず、読み取った堤の位置だけを描く。
"""
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.colors import LightSource

from lakelib import CACHE, OUT, px

font_manager.fontManager.addfont(sys.argv[1])
plt.rcParams["font.family"] = font_manager.FontProperties(fname=sys.argv[1]).get_name()
d = np.load(CACHE / "lake375.npz"); h, m, ox, oy = d["h"], d["m"], int(d["ox"]), int(d["oy"])
m2 = np.load(CACHE / "lake335.npz")["m"]
g = json.load(open(CACHE / "georef.json"))
xy = lambda la, lo: (px(la, lo)[0] - ox, px(la, lo)[1] - oy)
x0, y1 = xy(36.565, 138.955); x1, y0 = xy(36.715, 139.125)

fig, ax = plt.subplots(figsize=(12, 13.2), dpi=110)
s = LightSource(315, 40).hillshade(np.nan_to_num(h), vert_exag=1.5, dx=7.6, dy=7.6)
ax.imshow(s, cmap="gray", vmin=-.6, vmax=1.1)
c = np.zeros((*m.shape, 4)); c[m] = (.18, .5, .85, .62); c[m2] = (.05, .22, .55, .8); ax.imshow(c)
for f in json.load(open(CACHE / "lin.geojson"))["features"]:
    p = f["properties"]
    if f["geometry"]["type"] != "LineString": continue
    st = ("#111", 1.8) if p.get("railway") == "rail" else ("#d9480f", 1.5) if p.get("highway") == "trunk" else ("#7a8b2f", 1.8) if p.get("highway") == "motorway" else None
    if st:
        q = np.array([xy(b, a) for a, b in f["geometry"]["coordinates"]]); ax.plot(q[:, 0], q[:, 1], color=st[0], lw=st[1])
box = dict(fc="white", ec="none", alpha=.88, pad=2.5)
for n, la, lo, dx, dy in [("沼田駅 333 m", 36.6424, 139.0357, -150, 25), ("岩本駅 284 m", 36.6030, 139.0471, 25, 30), ("後閑駅 373 m", 36.6793, 139.0004, 25, -15),
                          ("上毛高原駅 445 m", 36.6932, 138.9776, -110, -30), ("沼田市役所 414 m\n(水の上)", 36.6460, 139.0443, 30, -40)]:
    x, y = xy(la, lo); ax.plot(x, y, "o", ms=8, mfc="white", mec="#c00", mew=2); ax.text(x + dx, y + dy, n, fontsize=14, bbox=box)
a, b = xy(*g["西の端"]), xy(*g["東の端"]); ax.plot([a[0], b[0]], [a[1], b[1]], color="#e00", lw=7)
ax.text(b[0] + 25, b[1] + 15, "沼田ダムの堤 (1959 年の付図から読んだ位置)", fontsize=14, color="#b00", bbox=box)
ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.axis("off")
ax.set_title("沼田ダムの満水位 375 m の水面 (2,416 ha) と、\n建設省の岩本ダム案に近い 335 m の水面 (濃い青、952 ha)", fontsize=19)
fig.text(.13, .06, "黒 = 鉄道、橙 = 国道、緑 = 高速道路 (いまの位置)。標高: 国土地理院の標高タイルを加工。線: © OpenStreetMap contributors", fontsize=11)
fig.savefig(OUT / "lake_map.png", bbox_inches="tight"); plt.close(fig)

la = 36.645; lo = np.arange(139.000, 139.098, .0001)
z = np.array([h[int(xy(la, v)[1]), int(xy(la, v)[0])] for v in lo]); k = (lo - lo[0]) * 111.32 * np.cos(np.radians(la))
fig, ax = plt.subplots(figsize=(14, 6), dpi=110)
ax.fill_between(k, 290, z, color="#b9a27c"); ax.fill_between(k, z, 375, where=z < 375, color="#3f8ad8", alpha=.6, interpolate=True)
ax.axhline(375, color="#1557a8", lw=1.5)
for n, v, e in (("利根川の低い段", 139.030, 326), ("中心市街の台地", 139.050, 420), ("片品川の谷", 139.072, 338)):
    X = (v - lo[0]) * 111.32 * np.cos(np.radians(la)); ax.annotate(n, (X, e), (X, 462), ha="center", fontsize=14, arrowprops=dict(arrowstyle="-"))
ax.text(.05, 379, "満水位 375 m", fontsize=13, color="#1557a8")
ax.set_ylim(290, 485); ax.set_xlim(0, k[-1]); ax.set_xlabel("西から東への距離 km (北緯 36.645 度)", fontsize=13); ax.set_ylabel("標高 m", fontsize=13)
b = ax.get_window_extent(); ex = (b.height / (485 - 290)) / (b.width / (k[-1] * 1000))
ax.set_title(f"沼田の町を東西に切ると、中心市街の台地は水面より約 40 m 高い (高さは約 {ex:.0f} 倍に強調)", fontsize=17)
fig.savefig(OUT / "section.png", bbox_inches="tight")
