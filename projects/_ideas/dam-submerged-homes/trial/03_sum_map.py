"""水没戸数を足し、全国の地図を描く。

再現の手順 (リポジトリの根で実行する):
1. 先に 01_table.py を走らせる。
2. ダムの位置は OpenStreetMap の日本の抽出 (2026-08-31) から、次で取り出す。
   osmium tags-filter japan-260831.osm.pbf nwr/waterway=dam wr/water=reservoir wr/landuse=reservoir wr/water=lake -o dams.osm.pbf
   osmium export dams.osm.pbf -o dams.geojsonseq -f geojsonseq --geometry-types=point,linestring,polygon
   置き場は tmp/.cache/dam-submerged-homes/
3. python3 projects/_ideas/dam-submerged-homes/trial/03_sum_map.py <ne_10m_admin_0_countries.shp の場所>

水特法の表の戸数 (指定か計画の時の水没戸数) と、古いダムの戸数や世帯数 (移転した数) は、定義が違うので別々に出す。
"""
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import geopandas
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from shapely.geometry import shape

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parents[1]
for p in font_manager.findSystemFonts():
    if "NotoSansCJK" in p and "Regular" in p:
        font_manager.fontManager.addfont(p)
plt.rcParams["font.family"] = "Noto Sans CJK JP"

# 令和 8 年度の事業一覧 (表 5-1-2) に新設として残る物、中止の物、一覧に無く完成も確かめていない物は、合計から外す
NOT_DONE = ["成瀬", "鳥海", "南摩", "新丸山", "設楽", "大戸川", "足羽川", "吉野瀬川", "山鳥坂",
            "石木", "本明川", "川辺川", "木屋川", "丹生", "武庫川"]
law = list(csv.DictReader(open(HERE / "research/designated_dams.csv", encoding="utf8")))
for r in law:
    r["houses"] = int(r["houses"])
    if r["no"] == "83":
        r["name"] = "湯の原"
names = {r["name"] for r in law}
assert not set(NOT_DONE) - names, set(NOT_DONE) - names
done = [r for r in law if r["name"] not in NOT_DONE]
old = list(csv.DictReader(open(HERE / "research/older_dams.csv", encoding="utf8")))
print("表の全部", len(law), sum(r["houses"] for r in law))
print("完成したと見なす物", len(done), sum(r["houses"] for r in done))
print("外した物", len(law) - len(done), sum(r["houses"] for r in law) - sum(r["houses"] for r in done))
print("古いダム", len(old), sum(int(r["count"]) for r in old))
print("上位 10 の割合", round(sum(sorted((r["houses"] for r in done), reverse=True)[:10]) / sum(r["houses"] for r in done), 3))
print("100 戸以上", sum(r["houses"] >= 100 for r in done), " 20 戸未満", sum(r["houses"] < 20 for r in done))

pts = defaultdict(list)
for line in open(ROOT / "tmp/.cache/dam-submerged-homes/dams.geojsonseq", encoding="utf8"):
    f = json.loads(line.lstrip("\x1e"))
    p = f["properties"]
    if p.get("waterway") == "dam" and p.get("name"):
        c = shape(f["geometry"]).centroid
        pts[p["name"].replace("ヶ", "ケ").replace("ッ", "ツ")].append((c.y, c.x))
missing, amb = [], []
for r in done:
    k = pts.get(r["name"].replace("ヶ", "ケ").replace("ッ", "ツ") + "ダム", [])
    if not k:
        missing.append(r["name"])
        continue
    if max(a[0] for a in k) - min(a[0] for a in k) > .3 or max(a[1] for a in k) - min(a[1] for a in k) > .3:
        amb.append((r["name"], [(round(a, 2), round(b, 2)) for a, b in k]))
        continue
    r["lat"], r["lon"] = k[0]
# OpenStreetMap で名前が合わない物と、同じ名前が複数ある物は、おおよその位置を手で入れた (全国図の丸の中心にだけ使う)
HAND = {"長沼": (38.70, 141.15), "御所": (39.69, 141.03), "南川": (38.48, 140.80), "摺上川": (37.83, 140.42),
        "寒河江": (38.42, 140.10), "荒川": (35.77, 138.53), "万場": (34.69, 137.42), "権現": (34.83, 134.88),
        "賀祥": (35.29, 133.35), "八田原": (34.68, 133.10), "末武川": (34.07, 131.86), "湯の原": (34.18, 131.04),
        "耶馬渓": (33.43, 131.17), "大分川": (33.12, 131.55), "横川": (38.04, 139.82), "川上": (34.66, 136.19),
        "大山": (33.24, 130.96), "竜門": (33.04, 130.85)}
for r in done:
    if "lat" not in r:
        r["lat"], r["lon"] = HAND[r["name"]]
print("手で位置を入れた数", len(HAND))

fig, ax = plt.subplots(figsize=(11, 11), dpi=130)
land = geopandas.read_file(sys.argv[1])
land[land["ADM0_A3"] == "JPN"].plot(ax=ax, color="#e7e2d6", ec="#999", lw=.4)
k = 1.6
for r in done:
    if "lat" in r:
        ax.scatter(r["lon"], r["lat"], s=max(r["houses"], 3) * k, color="#2b6cb0", alpha=.55, lw=0)
for r in old:
    ax.scatter(float(r["lon"]), float(r["lat"]), s=int(r["count"]) * k, color="#c05621", alpha=.55, lw=0)
for n, la, lo, dx, dy in [("小河内 945世帯", 35.79, 139.05, 2.0, -1.4), ("湯田 622戸", 39.30, 140.89, 1.6, -.6),
                          ("徳山 511戸", 35.66, 136.50, -3.6, 1.6), ("苫田 460戸", 35.13, 133.90, -2.4, 1.6),
                          ("御所 440戸", 39.69, 141.03, 1.6, .5), ("大滝 399戸", 34.35, 135.94, .6, -1.6),
                          ("早明浦 387世帯", 33.76, 133.55, -1.2, -1.8)]:
    ax.annotate(n, (lo, la), (lo + dx, la + dy), fontsize=13, arrowprops=dict(arrowstyle="-", color="#444"))
ax.set_xlim(128.3, 146.2)
ax.set_ylim(30.6, 45.8)
ax.set_aspect(1.24)
ax.axis("off")
ax.set_title("青: 水特法の指定ダムの水没戸数 (指定か計画の時)   橙: それより古いダムの移転した戸数や世帯\n丸の面積が数に比例。橙は公的な資料か論文で確かめた 15 か所だけ", fontsize=12)
ax.text(128.5, 30.8, "出典: 国土交通省 河川データブック 2026 ほか / ダムの位置 © OpenStreetMap contributors / 海岸線 Natural Earth", fontsize=9)
(HERE / "trial/out").mkdir(exist_ok=True)
fig.savefig(HERE / "trial/out/01_map.png", bbox_inches="tight")
