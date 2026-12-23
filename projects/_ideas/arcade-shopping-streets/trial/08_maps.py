"""確認用の図を trial/out/ に出す。
  01_pref_rate.png    県ごとの、人口 100 万人あたりの全蓋アーケード (2021 年の一覧) と、OSM にある屋根の位置
  02_longest_six.png  つながった屋根の長い順の 6 か所を同じ縮尺で (OSM、すき間 30 m 以内、枝も足す)
  03_three_rulers.png 物差し 3 つと、それぞれの 1 位
佐世保は OSM に北側の三ヶ町が無いので、地理院の空中写真から読んだ両端で線を引く (約 957 m)。
"""
from pathlib import Path
import warnings; warnings.filterwarnings("ignore")
import geopandas as gpd, pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from shapely.geometry import LineString, box
plt.rcParams["font.family"] = "Noto Sans CJK JP"
H = Path(__file__).parent; C = H.resolve().parents[3] / "tmp/.cache/arcade-shopping-streets"; O = H / "out"; O.mkdir(exist_ok=True)
OSM = "屋根の線: © OpenStreetMap contributors (ODbL、2026-08-31)"
t = pd.read_csv(C / "pref_table.csv"); M = gpd.read_parquet(C / "muni.parquet")
P = M.assign(geometry=M.to_crs(3857).simplify(500).to_crs(4326).buffer(.003)).dissolve("pref").reset_index().merge(t, on="pref")
R = gpd.read_parquet(C / "full_clusters.parquet"); R = R[R.ok]; W = gpd.read_parquet(C / "full_ways.parquet")
# 1
fig, ax = plt.subplots(figsize=(16, 9), facecolor="white"); lv = [0, 1, 2, 4, 8, 12, 30]; cm = matplotlib.colormaps["YlOrRd"].resampled(6)
nm = matplotlib.colors.BoundaryNorm(lv, 6)
P.plot(column="rate", cmap=cm, norm=nm, ax=ax, edgecolor="white", lw=.5)
oki = ax.inset_axes([.02, .60, .2, .26]); P[P.pref == "沖縄県"].plot(column="rate", cmap=cm, norm=nm, ax=oki, edgecolor="white")
c = R.geometry.representative_point(); ax.scatter(c.x, c.y, s=5, c="#123a63", lw=0); oki.scatter(c.x, c.y, s=5, c="#123a63", lw=0)
oki.set(xlim=(127.5, 128.4), ylim=(26.0, 26.95), xticks=[], yticks=[], title="沖縄"); ax.set(xlim=(128.6, 146.2), ylim=(30.8, 45.7)); ax.set_axis_off(); ax.set_aspect(1.22)
for p in ("香川県", "大阪府", "愛媛県", "岡山県", "三重県", "東京都", "福岡県"):
    r = P[P.pref == p].iloc[0]; q = r.geometry.representative_point()
    x, y = {"香川県": (134.6, 32.6), "大阪府": (136.0, 33.2), "愛媛県": (132.6, 32.2), "岡山県": (133.2, 36.3), "三重県": (137.6, 33.9), "東京都": (141.4, 34.9), "福岡県": (129.4, 34.7)}[p]
    ax.annotate(f"{p} {r.rate:.1f}", (139.5, 35.7) if p == "東京都" else (q.x, q.y), (x, y), fontsize=13, arrowprops=dict(arrowstyle="-", color="#555"))
fig.colorbar(matplotlib.cm.ScalarMappable(nm, cm), ax=ax, shrink=.5, pad=0, label="人口 100 万人あたりの全蓋アーケード (件)")
ax.set_title("全蓋アーケードの商店街は、近畿から西に濃い  西 12.3 件、東 2.4 件 (人口 100 万人あたり)", fontsize=19)
fig.text(.13, .05, "色: 全国アーケード商店街一覧・全蓋式編 (2021 年 4 月) の 750 件を県ごとに集計。人口: 2020 年国勢調査。点: OSM にある店の並ぶ屋根 (漏れが多い)。\n" + OSM, fontsize=10)
fig.savefig(O / "01_pref_rate.png", dpi=110); plt.close()
# 2 (富山: 広い道の歩道の屋根、大阪ドーム: 店の並ぶ道でない、長岡の栃尾: 雁木 は除く)
def at(x, y): return R[R.dwithin(gpd.points_from_xy([x], [y])[0], .004)].sort_values("total").iloc[-1].cl
S = [("高松中央商店街", 134.0498, 34.3426), ("大阪 天神橋筋", 135.5114, 34.7053), ("岐阜 柳ケ瀬", 136.7588, 35.4190), ("京都 寺町・新京極・錦", 135.7669, 35.0062), ("大阪 鶴橋", 135.5321, 34.6655), ("尼崎 三和・中央", 135.4102, 34.7209)]
fig, axs = plt.subplots(2, 3, figsize=(16, 13), facecolor="white")
for a, (n, x, y) in zip(axs.flat, S):
    d = W[W.cl == at(x, y)]; z = d.estimate_utm_crs(); d = d.to_crs(z); b = d.total_bounds; cx, cy = (b[0]+b[2])/2, (b[1]+b[3])/2
    near = W.to_crs(z).cx[cx-900:cx+900, cy-1100:cy+1100]; near.plot(ax=a, color="#bbbbbb", lw=2)
    d.plot(ax=a, color="#d1343c", lw=5); a.set(xlim=(cx-900, cx+900), ylim=(cy-1100, cy+1100), xticks=[], yticks=[], facecolor="#f5f3ee")
    a.set_title(f"{n}  約 {d.length.sum():,.0f} m", fontsize=18); a.plot([cx-850, cx-350], [cy-1030]*2, "k", lw=4); a.text(cx-600, cy-1010, "500 m", ha="center", va="bottom", fontsize=12)
    print(n, round(d.length.sum()))
fig.suptitle("つながった屋根の長さ、上位 6 か所を同じ縮尺で (枝分かれも足す。すき間 30 m 以内は続きとみなし、長さには足さない)", fontsize=17)
fig.text(.05, .015, OSM + "。上が北。灰色は別のつながり。OSM に無い屋根は入らない。", fontsize=11); fig.tight_layout(rect=(0, .03, 1, .97)); fig.savefig(O / "02_longest_six.png", dpi=100); plt.close()
# 3
fig, ax = plt.subplots(figsize=(16, 9), facecolor="white")
B = [("物差し 1  枝分かれも全部足す", [("高松中央商店街", 2804), ("天神橋筋", 2139), ("岐阜 柳ケ瀬", 2091)]),
     ("物差し 2  まっすぐな 1 本 (道を渡る切れ目は許す)", [("天神橋筋", 1674), ("高松 丸亀町から田町", 1150), ("神戸 元町", 1056)]),
     ("物差し 3  屋根が一度も切れない", [("佐世保 三ヶ町と四ヶ町", 957), ("天神橋筋 いちばん長い続き", 851), ("京都三条会、山口 米屋町など", 788)])]
y = 0
for h, r in B:
    ax.text(0, y, h, fontsize=18, weight="bold", va="center"); y -= 1
    for i, (n, v) in enumerate(r):
        ax.barh(y, v, .7, color="#d1343c" if i == 0 else "#c9c4b8"); ax.text(v + 20, y, f"{n}  約 {v:,} m", va="center", fontsize=15); y -= .85
    y -= .5
ax.set(xlim=(0, 3500)); ax.set_axis_off(); ax.set_title("測り方を変えると、「日本でいちばん長い」が入れ替わる", fontsize=22, pad=28)
fig.text(.13, .04, OSM + "。佐世保は地理院の空中写真から計測 (公表は 960 m)。OSM に無い屋根は比べていない。", fontsize=11); fig.savefig(O / "03_three_rulers.png", dpi=100)
