"""全国の地下街 77 か所の地図。丸の広さは延べ面積、色は開業の時期。

手順:
  python3 trial/03_map.py <jp-admin-2026-09 の prefectures.parquet>
入力: trial/malls.csv、都道府県の境界 (国土地理院と国土数値情報をまとめた手元のデータ)
"""
import sys, csv, pathlib, collections
import geopandas as gpd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import Polygon, MultiPolygon
H = pathlib.Path(__file__).parent; plt.rcParams["font.family"] = "Noto Sans CJK JP"
g = gpd.read_parquet(sys.argv[1]).to_crs(4326)
def clean(x):  # 市区町村の境のすき間 (穴) と、小さな島を捨てる
    ps = [Polygon(p.exterior) for p in (x.geoms if x.geom_type == "MultiPolygon" else [x]) if p.area > .001]
    return MultiPolygon([q for q in (p.simplify(.005) for p in ps) if q.geom_type == "Polygon" and not q.is_empty])
g["geometry"] = [clean(x) for x in g.geometry]
R = list(csv.DictReader(open(H / "malls.csv", encoding="utf8")))
E = [("1973年7月の通達より前", "0", "1973-08", "#c2410c"), ("通達のあと、2001年5月まで", "1973-08", "2001-06", "#2563eb"), ("2001年6月に通達を廃止したあと", "2001-06", "9", "#16a34a")]
fig, ax = plt.subplots(figsize=(16, 10.5), dpi=110)
def draw(a, k):
    g.plot(ax=a, color="#e7e5e4", edgecolor="#a8a29e", lw=.5)
    for r in sorted(R, key=lambda r: -int(r["area_m2"])):
        c = next(e[3] for e in E if e[1] <= r["open_ym"] < e[2])
        a.scatter(float(r["lon"]), float(r["lat"]), s=max(int(r["area_m2"]) * k, 10), color=c, alpha=.65, edgecolor="white", lw=.7, zorder=3)
draw(ax, .012); ax.set_xlim(125.5, 151.5); ax.set_ylim(30.9, 45.7); ax.set_aspect(1.24); ax.axis("off")
T = collections.defaultdict(lambda: [0, 0])
for r in R: T[r["city"]][0] += 1; T[r["city"]][1] += int(r["area_m2"])
for c, x, y, ha in [("札幌市", 141.9, 43.3, "left"), ("盛岡市", 141.5, 39.6, "left"), ("新潟市", 138.7, 38.3, "right"), ("東京23区", 140.9, 35.9, "left"), ("名古屋市", 137.0, 34.0, "left"), ("大阪市", 135.9, 33.1, "left"), ("広島市", 132.2, 35.6, "right"), ("福岡市", 130.0, 34.3, "right")]:
    n, a = T[c]; ax.text(x, y, f"{c} {n}か所 {a/10000:.1f}万㎡", fontsize=15, ha=ha, zorder=5)
for i, e in enumerate(E):
    n = sum(e[1] <= r["open_ym"] < e[2] for r in R); ax.scatter(143.0, 34.0 - i * .8, s=160, color=e[3], alpha=.8); ax.text(143.5, 34.0 - i * .8, f"{e[0]} {n}か所", fontsize=15, va="center")
ax.set_title("日本の地下街77か所 (丸の広さは延べ面積)", fontsize=22)
fig.text(.01, .01, "出典: 国土交通省の地下街の一覧、東京都、名古屋市、大阪市、新潟市、ほかの面積は二次資料。位置は二次資料による。沖縄県の南西の島と小笠原諸島は枠の外で、どちらにも地下街の行は無い", fontsize=10.5)
fig.savefig(H / "out" / "japan_map.png", bbox_inches="tight")
