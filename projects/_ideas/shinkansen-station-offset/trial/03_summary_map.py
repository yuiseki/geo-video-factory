"""数え上げ、中心の駅へ寄った場合の遠回り、確認用の地図。

再現の手順: 01_measure.py と 02_change.py のあとに走らせる。
国土数値情報の人口集中地区 (A16-20、2020 年) を tmp/.cache/shinkansen-station-offset/a16/A16-20.zip に置く。
遠回りは、手前の駅、中心の在来線の駅、次の駅を直線で結んだ長さと、今の駅を通る直線の長さの差。線路の形、山、曲線の制限は見ていない。
"""
import json
from pathlib import Path
import geopandas as gpd, matplotlib, numpy as np, pandas as pd
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pyproj import Geod
from shapely.geometry import shape, Point

HERE = Path(__file__).resolve().parent; R = HERE.parent / "research"; C = HERE.parents[3] / "tmp/.cache"
plt.rcParams["font.family"] = ["Noto Sans CJK JP"]
G = Geod(ellps="GRS80"); km = lambda a, b: G.inv(*a, *b)[2] / 1000
t = pd.read_csv(R / "distances.csv"); c = pd.read_csv(R / "change.csv").drop(columns="opened")
m = t.merge(c, on="station")
m["same"] = m.cent_min < .5
m["no_transfer"] = m.nearest_conv_km > .6
did = gpd.read_file(f"zip://{C}/shinkansen-station-offset/a16/A16-20.zip!A16-20_00_DID.geojson")
j = gpd.sjoin(gpd.GeoDataFrame(m[["station"]], geometry=gpd.points_from_xy(m.x, m.y), crs=did.crs), did[["geometry"]], how="left")
m["in_did"] = m.station.isin(j[j.index_right.notna()].station)
away = m[~m.same]
print("全駅", len(m), "同じ所", m.same.sum(), "離れた駅", len(away))
print("同じ所の最大", m[m.same].cent_min.max(), "離れた駅の最小", away.cent_min.min())
for a, b in ((1960, 1971), (1972, 1976), (1977, 1986), (1987, 1999), (2000, 2030)):
    s = m[m.opened.between(a, b)]; print(a, b, len(s), "離れ", (~s.same).sum())
print("新で始まる", [(a, bool(b)) for a, b in zip(m.station, m.same) if a[0] == "新"])
print("離れた駅のうち乗り換えの在来線が無い", away[away.no_transfer].station.tolist())
print("離れた駅で DID の外", away[~away.in_did].station.tolist(), "同じ所で外", m[m.same & ~m.in_did].station.tolist())
print("開業が 1977 年以後の離れた駅の 1976 年の農地の中央値", away[away.opened > 1976].farm76.median(), "建物", away[away.opened > 1976].built76.median())

seq = {}
for l, s in {"東海道・山陽": "東京 品川 新横浜 小田原 熱海 三島 新富士 静岡 掛川 浜松 豊橋 三河安城 名古屋 岐阜羽島 米原 京都 新大阪 新神戸 西明石 姫路 相生 岡山 新倉敷 福山 新尾道 三原 東広島 広島 新岩国 徳山 新山口 厚狭 新下関 小倉 博多",
             "九州": "博多 新鳥栖 久留米 筑後船小屋 新大牟田 新玉名 熊本 新八代 新水俣 出水 川内 鹿児島中央", "西九州": "武雄温泉 嬉野温泉 新大村 諫早 長崎",
             "東北・北海道": "東京 上野 大宮 小山 宇都宮 那須塩原 新白河 郡山 福島 白石蔵王 仙台 古川 くりこま高原 一ノ関 水沢江刺 北上 新花巻 盛岡 いわて沼宮内 二戸 八戸 七戸十和田 新青森 奥津軽いまべつ 木古内 新函館北斗",
             "上越": "大宮 熊谷 本庄早稲田 高崎 上毛高原 越後湯沢 浦佐 長岡 燕三条 新潟",
             "北陸": "高崎 安中榛名 軽井沢 佐久平 上田 長野 飯山 上越妙高 糸魚川 黒部宇奈月温泉 富山 新高岡 金沢 小松 加賀温泉 芦原温泉 福井 越前たけふ 敦賀"}.items():
    seq[l] = s.split()
assert set(sum(seq.values(), [])) == set(m.station)
P = {r.station: (r.x, r.y) for r in m.itertuples()}
sap = [shape(f["geometry"]).centroid for f in json.load(open(C / "lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_Station.geojson"))["features"] if f["properties"]["N02_005"] == "札幌"][0]
P["札幌"] = (sap.x, sap.y); seq["東北・北海道"].append("札幌")
det = []
for l, s in seq.items():
    for a, b, d in zip(s, s[1:], s[2:]):
        r = m[m.station == b].iloc[0]
        if r.same or pd.isna(r.cent1_km): continue
        i = "2" if r.cent2_km > r.cent1_km and b != "上越妙高" else "1"  # 2 つの町の名の駅は、遠いほうへ寄る。上越妙高は市役所のある上越市の高田
        q = (r["cent" + i + "_x"], r["cent" + i + "_y"])
        det.append(dict(station=b, via=r["cent" + i], extra=round(km(P[a], q) + km(q, P[d]) - km(P[a], P[b]) - km(P[b], P[d]), 1)))
det = pd.DataFrame(det).sort_values("extra", ascending=False)
print(det.to_string()); print("合計", det.extra.sum(), "中央値", det.extra.median())
m = m.merge(det, on="station", how="left").rename(columns={"extra": "extra_km_via_center"})
m[["station", "opened", "same", "cent_min", "cent_max", "hall_min", "hall_max", "dense_min", "dense_max", "no_transfer", "in_did", "extra_km_via_center", "farm76", "built76", "built21", "pop95", "pop20", "ratio"]].to_csv(R / "summary.csv", index=False)

pref = gpd.read_file(C / "lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_RailroadSection.geojson")
fig = plt.figure(figsize=(19.2, 10.8), dpi=100); ax = fig.add_axes([0, 0, .56, 1])
pref[pref.N02_002 != "1"].plot(ax=ax, color="#d8d8d8", lw=.4); pref[pref.N02_002 == "1"].plot(ax=ax, color="#30558c", lw=1.6)
s = m[m.same]; w = m[~m.same]
ax.scatter(s.x, s.y, s=26, c="#30558c", zorder=3, label=f"中心の駅と同じ所 {len(s)} 駅"); ax.scatter(w.x, w.y, s=46, c="#d9480f", zorder=4, label=f"離れた駅 {len(w)} 駅")
ax.set_xlim(129, 146); ax.set_ylim(30.8, 43.6); ax.set_aspect(1.25); ax.axis("off"); ax.legend(loc="upper left", fontsize=20)
ax2 = fig.add_axes([.72, .07, .26, .88])
T = m.assign(far=m[["hall_max", "cent_max", "dense_max"]].min(axis=1).where(m.cent_max.notna(), m[["hall_max", "dense_max"]].min(axis=1)))
T = T[~T.same].sort_values("hall_max", ascending=False).head(15).iloc[::-1]
y = np.arange(len(T))
for col, lab, k in (("hall_max", "市役所、町役場", "#1b7a5a"), ("cent_max", "在来線の中心の駅", "#30558c"), ("dense_max", "人のいちばん集まる所", "#d9480f")):
    ax2.scatter(T[col], y, s=110, c=k, label=lab, alpha=.85)
ax2.set_yticks(y, T.station, fontsize=18); ax2.tick_params(axis="x", labelsize=15); ax2.set_xlabel("駅からの直線距離 (km)", fontsize=17); ax2.set_xlim(0, 18); ax2.grid(alpha=.3); ax2.legend(fontsize=14, loc="lower right", bbox_to_anchor=(1, .22))
fig.savefig(HERE / "out/station-offset-map.png")

