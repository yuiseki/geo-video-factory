"""宿場の点の確かさと、駅が無い宿場の数の動きを調べ、確認用の地図とグラフを書き出す。

再現の手順 (リポジトリの根で、03_population.py と 04_suzuka.py のあとに実行する)
  1. $CACHE/osm/honjin.opl: OpenStreetMap の切り出しから、名前に「本陣」か「問屋場」を含む点を抜く
     osmium cat $CACHE/osm/tokaido.osm.pbf -t node -f opl | grep -E '%672c%%9663%|%554f%%5c4b%%5834%' > $CACHE/osm/honjin.opl
  2. $CACHE/web/wiki53.txt: Wikipedia 日本語版「東海道五十三次」の原文 (座標の突き合わせだけに使う)
  3. systemd-run (01 と同じ上限) python3 <このファイル>
出力: research/positions.csv、trial/out/map.png、trial/out/rank.png、trial/out/suzuka.png
"""
import re
from pathlib import Path
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely

H = Path(__file__).resolve().parents[1]
C = Path("tmp/.cache/tokaido-post-town-stations")
TM = "+proj=tmerc +lat_0=35 +lon_0=137.5 +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m"
plt.rcParams["font.family"] = "Noto Sans CJK JP"
g = gpd.read_parquet(C / "posts.parquet"); s = g[~g.no.isin(["S", "E"])].reset_index(drop=True)
road = gpd.read_file(C / "codh/gpkg/geopackage/edo-road-v4.gpkg"); line = road[road.numbering == "R001"].to_crs(TM).geometry.iloc[0].reverse()
N = "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_"
st = gpd.read_file(N + "Station.geojson").to_crs(TM); st = st[st.intersects(line.buffer(30000))]
tree = shapely.STRtree(st.geometry.values)
near = lambda pts: tree.query_nearest(np.asarray(pts, dtype=object), return_distance=True, all_matches=False)[1]
# 目印: 名前に本陣か問屋場を含む点
R = []
for l in open(C / "osm/honjin.opl"):
    p = l.split()
    if l[0] != "n":
        continue
    t = re.sub(r"%([0-9a-f]+)%", lambda m: chr(int(m[1], 16)), [a for a in p if a[0] == "T"][0][1:])
    n = dict(kv.split("=", 1) for kv in t.split(",") if "=" in kv).get("name", "")
    if re.search("本陣|問屋場", n) and not re.search("本陣通|駅|郵便|駐|串や|モーター|公園|マート|消防", n):
        x = [a for a in p if re.match(r"x\d", a)][0][1:]; y = [a for a in p if re.match(r"y\d", a)][0][1:]
        R.append((n, float(x), float(y)))
m = pd.DataFrame(R, columns=["n", "x", "y"]); mg = gpd.GeoSeries(gpd.points_from_xy(m.x, m.y), crs=4326).to_crs(TM)
i, d = shapely.STRtree(mg.values).query_nearest(s.geometry.values, return_distance=True, all_matches=False)
s["marker"] = [m.n[j] if q <= 600 else "" for j, q in zip(i[1], d)]; s["marker_m"] = [int(q) if q <= 600 else "" for q in d]
# Wikipedia の座標
w = {}
for a in re.findall(r"ウィキ座標\|(\d+)\|(\d+)\|([\d.]+)\|N\|(\d+)\|(\d+)\|([\d.]+)\|E[^}]*name=([^}|]+)", (C / "web/wiki53.txt").read_text()):
    v = [float(q) for q in a[:6]]
    w[a[6]] = (v[3] + v[4] / 60 + v[5] / 3600, v[0] + v[1] / 60 + v[2] / 3600)
W = [k for k in w if k.endswith("宿")]
print("Wikipedia の座標", len(W))
wg = gpd.GeoSeries(gpd.points_from_xy([w[k][0] for k in W], [w[k][1] for k in W]), crs=4326).to_crs(TM)
if len(W) == 53:
    s["wiki_m"] = [int(a.distance(b)) for a, b in zip(s.geometry, wg)]; s["d_any_wiki"] = near(wg.values).round().astype(int)
# 道に沿って前後 500 m 動かしたとき、駅にいちばん近づく値
lo, hi = [], []
for p in s.geometry:
    q = near([line.interpolate(line.project(p) + k) for k in range(-500, 501, 50)]); lo.append(int(q.min())); hi.append(int(q.max()))
s["d_any_lo"], s["d_any_hi"] = lo, hi
s["url"] = "https://geoshape.ex.nii.ac.jp/edo/post/R001"
s[["no", "name", "lat", "lon", "marker", "marker_m"] + [c for c in ("wiki_m", "d_any_wiki") if c in s] + ["d_any", "d_any_lo", "d_any_hi", "url"]].to_csv(H / "research/positions.csv", index=False)
for r in (500, 1000, 1500, 2000, 2300, 2500, 3000, 3500, 4000, 5000):
    o = [f"{c} {int((s[c] > r).sum())}" for c in ("d_any", "d_any_wiki", "d_any_lo", "d_any_hi") if c in s]
    print(r, o, "東海道線", int((s.d_tokaido > r).sum()), list(s[s.d_any_lo > r].name) if r >= 2000 else "")
print("目印あり", (s.marker != "").sum(), "100 m 以内", sum(1 for q in s.marker_m if q != "" and q <= 100), "目印なし", list(s[s.marker == ""].name))
print(s[["name", "d_any", "d_any_lo", "d_any_hi"] + [c for c in ("wiki_m", "d_any_wiki") if c in s]][s.d_any > 1400].to_string())
# 地図
ln = gpd.read_file(N + "RailroadSection.geojson").to_crs(TM)
tk = ln[(ln.N02_003 == "東海道線") & (ln.N02_002 != "1")]
box = (s.total_bounds + np.array([-25000, -60000, 15000, 25000]))
fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100)
ln.cx[box[0]:box[2], box[1]:box[3]].plot(ax=ax, color="#d5d9de", lw=.6)
tk.plot(ax=ax, color="#2f6db5", lw=2.4, label="東海道線 (いま)")
ax.plot(*line.xy, color="#d98324", lw=2.6, label="江戸時代の東海道")
f = s[s.d_any > 3000]
ax.scatter(s.geometry.x, s.geometry.y, s=34, color="white", ec="#333", zorder=5, label="53 の宿場")
ax.scatter(f.geometry.x, f.geometry.y, s=190, color="#c62828", ec="white", lw=1.5, zorder=6, label="3 km 以内に駅が無い宿場")
off = {"坂下": (-30, -62), "土山": (-90, 24), "白須賀": (-60, -46), "岡部": (24, -34), "日坂": (-150, 30), "箱根": (-70, 60)}
for _, r in f.iterrows():
    ax.annotate(f"{r['name']} {r.d_any/1000:.1f} km", (r.geometry.x, r.geometry.y), xytext=off[r['name']], textcoords="offset points", arrowprops=dict(arrowstyle="-", color="#8e1b1b"), fontsize=21, weight="bold", color="#8e1b1b", zorder=7, path_effects=[__import__("matplotlib.patheffects", fromlist=["x"]).withStroke(linewidth=4, foreground="white")])
ax.set_xlim(box[0], box[2]); ax.set_ylim(box[1], box[3]); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("東海道の 53 の宿場と、いちばん近い駅 (数字は駅までの直線の距離)", fontsize=26); ax.legend(loc="lower right", fontsize=18)
fig.text(.99, .02, "出典: 江戸主要街道データセット、江戸宿場データセット (CODH)、国土数値情報 鉄道 (国土交通省)", ha="right", fontsize=13)
fig.savefig(H / "trial/out/map.png", bbox_inches="tight"); plt.close(fig)
# 順位
p = pd.read_csv(H / "research/population.csv")
fig, ax = plt.subplots(figsize=(14, 16), dpi=80)
for _, r in p.iterrows():
    c = "#c62828" if r.d_any > 3000 else ("#2f6db5" if r.rank_change >= 20 else "#b8bec6")
    ax.plot([0, 1], [r.rank1843, r.rank2020], color=c, lw=3 if c != "#b8bec6" else 1)
    ax.text(-.02, r.rank1843, f"{r['name']} {r.rank1843}", ha="right", va="center", fontsize=11, color=c if c != "#b8bec6" else "#444")
    ax.text(1.02, r.rank2020, f"{r.rank2020} {r['name']}", va="center", fontsize=11, color=c if c != "#b8bec6" else "#444")
ax.invert_yaxis(); ax.set_xlim(-.35, 1.35); ax.axis("off"); ax.set_title("宿場の人口の順位 左 1843 年 (宿内)、右 2020 年 (1 km 以内)\n赤 3 km 以内に駅なし、青 20 位以上あがった", fontsize=17)
fig.savefig(H / "trial/out/rank.png", bbox_inches="tight"); plt.close(fig)
# 鈴鹿の断面
from importlib import import_module
import sys
sys.path.insert(0, str(H / "trial")); S = import_module("04_suzuka")
q = pd.read_parquet(C / "profile.parquet"); a, b = g[g.name == "桑名"].index[0], g[g.name == "草津"].index[0]
q = q[(q.sec >= a) & (q.sec < b)]; x = (q.s - q.s.iloc[0]) / 1000; h = q.z.rolling(5, center=True, min_periods=1).mean().values
fig, ax = plt.subplots(figsize=(19.2, 7), dpi=80)
ax.fill_between(x, h, color="#cdbb9a"); ax.plot(x, S.rail(q.s.values, h, .025), color="#2f6db5", lw=2.5, label="25‰ までで引いた線路")
for k in range(a, b + 1):
    X = (line.project(g.geometry[k]) - q.s.iloc[0]) / 1000; ax.axvline(X, color="#999", lw=.6); ax.text(X, 402, g.name[k], ha="center", fontsize=13)
ax.set_ylim(0, 430); ax.set_xlabel("桑名からの道のり (km)", fontsize=14); ax.set_ylabel("標高 (m)", fontsize=14); ax.legend(fontsize=15, loc="center left")
fig.text(.99, .005, "出典: 江戸主要街道データセット (CODH)、地理院タイル (標高)", ha="right", fontsize=11)
fig.savefig(H / "trial/out/suzuka.png", bbox_inches="tight")
