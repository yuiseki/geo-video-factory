"""「東洋一」と呼ばれた 12 か所の地図と、一番だった 6 か所の東京駅からの距離を出す。

再現: リポジトリの一番上で
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/largest-in-the-orient-danchi/trial/02_map.py <jp-admin-2026-09 の prefectures.parquet>
"""
import sys
from pathlib import Path
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib import font_manager
from pyproj import Geod
from shapely.geometry import MultiPolygon, Polygon
from sites import SITES

for w in ("Regular", "Bold"):
    font_manager.fontManager.addfont(f"/usr/share/fonts/opentype/noto/NotoSansCJK-{w}.ttc")
plt.rcParams["font.family"] = "Noto Sans CJK JP"
OUT = Path(__file__).parent / "out"
TOP = {"香里団地", "常盤平団地", "草加松原団地", "武里団地", "花見川団地", "高島平団地"}
g = gpd.read_parquet(sys.argv[1])
geod = Geod(ellps="GRS80")
P = {s[0]: (s[2], s[3]) for s in SITES}
for n, p in P.items():
    print(n, "東京駅から", round(geod.inv(139.7671, 35.6812, *p)[2] / 1000, 1), "km")
print("草加松原と武里の間", round(geod.inv(*P["草加松原団地"], *P["武里団地"])[2] / 1000, 1), "km")



def clean(m, least):
    """小さなすき間と小島を落とす (飛び地や無所属の点が、細かい染みに見えるため)。"""
    q = [Polygon(x.exterior) for x in getattr(m, "geoms", [m]) if x.geom_type == "Polygon" and x.area > least]
    return MultiPolygon(q)


fig, (a, b) = plt.subplots(1, 2, figsize=(19.2, 10.8), gridspec_kw={"width_ratios": [1, 1.25]}, facecolor="#f4f1ea")
for ax, box, tol in ((a, (128.5, 30.8, 146, 45.7), .01), (b, (139.35, 35.42, 140.32, 36.03), .0005)):
    c = g.cx[box[0]:box[2], box[1]:box[3]].copy()
    c = c.clip(box) if ax is b else c
    c["geometry"] = [clean(m, 4e-4 if ax is a else 2e-4) for m in c.geometry]
    c["geometry"] = c.geometry.simplify(tol)
    c.plot(ax=ax, color="#dcd6c8", edgecolor="#8b8577", linewidth=.7)
    ax.set_facecolor("#bfd3dc")
    ax.set_xlim(box[0], box[2]); ax.set_ylim(box[1], box[3]); ax.set_aspect(1.23)
    ax.set_xticks([]); ax.set_yticks([])
OFF = {"霞ヶ丘団地と上野台団地": (-.0, .024, "center"), "桐ケ丘と赤羽台の団地": (.0, -.035, "center"), "高島平団地": (-.018, .015, "right"),
       "常盤平団地": (.018, -.004, "left"), "草加松原団地": (-.018, -.002, "right"), "ひばりが丘団地": (-.01, -.032, "center"), "みさと団地": (.018, .008, "left"), "習志野台団地": (.012, .018, "center")}
for s in SITES:
    n, x, y = s[0], s[2], s[3]
    col = "#c8321e" if n in TOP else "#2c4f73"
    a.scatter(x, y, s=70, color=col, edgecolor="white", zorder=5)
    if x < 139:
        a.annotate("香里団地\n4,881戸", (x, y), (x - 5.6, y + 2.2), fontsize=22, weight="bold", color=col, arrowprops=dict(arrowstyle="-", color=col))
        continue
    b.scatter(x, y, s=230, color=col, edgecolor="white", linewidth=2, zorder=5)
    dx, dy, ha = OFF.get(n, (.018, -.006, "left"))
    t = n + (f"\n{s[5]:,}戸" if s[5] else "")
    b.text(x + dx, y + dy, t, fontsize=18, ha=ha, va="center", color=col, weight="bold", zorder=6, linespacing=1.05)
a.text(128.8, 44.9, "「東洋一」と呼ばれた団地\n見つかったのは 12 か所", fontsize=25, weight="bold", va="top")
a.text(139.0, 31.6, "残りの 11 か所は\nすべて東京の周り", fontsize=22, ha="left")
b.text(139.37, 35.46, "赤: 戸数で日本一になった団地 (香里と常盤平は、数え方しだい)\n青: 日本一だった証拠が無い団地", fontsize=19)
fig.subplots_adjust(.01, .05, .99, .99, .02)
fig.text(.99, .012, "行政界: 国土数値情報をもとに作成。戸数は完成時の数で、資料により違う", ha="right", fontsize=13, color="#555")
fig.savefig(OUT / "map.png", dpi=100)
