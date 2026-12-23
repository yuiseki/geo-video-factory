"""全国図。再現の手順 (04 の後): python3 -I 08_national.py $DATA <キャッシュ> <out のフォルダ>"""
import json, sys, csv, pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import pyarrow.parquet as pq, shapely
f = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
font_manager.fontManager.addfont(f); plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
R = list(csv.DictReader(open(pathlib.Path(sys.argv[3]).parents[1] / "research/stranded.csv", encoding="utf8")))
fig, ax = plt.subplots(figsize=(12, 11)); fig.patch.set_facecolor("#16161D"); ax.set_facecolor("#16161D")
for r in pq.read_table(f"{sys.argv[1]}/jp-admin-2026-09/data/prefectures.parquet", columns=["geometry"]).to_pylist():
    for g in shapely.get_parts(shapely.simplify(shapely.from_wkb(r["geometry"]), .005)):
        if g.area > .0005:
            ax.fill(*shapely.get_coordinates(g.exterior).T, fc="#3a4a40", ec="#7d8f84", lw=.5)
for k, c, z, s in ((("跡なし", "未整備", "跡少し"), "#d8d8d8", 3, 13), (("跡あり",), "#39d5ff", 4, 34)):
    q = [r for r in R if r["kind"] in k]
    ax.scatter([float(r["lon"]) for r in q], [float(r["lat"]) for r in q], c=c, s=s, zorder=z, ec="#16161D", lw=.4,
               label=("縁が昔の川の跡に重なる" if z == 4 else "昔の川の跡がはっきりしない") + f" {len(q)} か所")
ax.set_xlim(128.5, 146); ax.set_ylim(30.8, 45.7); ax.set_aspect(1.24); ax.axis("off")
ax.legend(loc="upper left", fontsize=15, facecolor="#16161D", labelcolor="white", edgecolor="none")
ax.set_title("市町村の本体から見て、川の向こう側にある土地 (川幅 50 m 以上、5 ha 以上)", color="white", fontsize=18)
fig.text(.02, .015, "出典: 国勢調査 2020 の境界 (e-Stat)、国土地理院 地形分類、国土数値情報 行政区域 (1920 年)、© OpenStreetMap contributors。独自に集計", color="#ccc", fontsize=10)
fig.subplots_adjust(.01, .04, .99, .94); fig.savefig(sys.argv[3] + "/national.png", dpi=110, facecolor=fig.get_facecolor())
