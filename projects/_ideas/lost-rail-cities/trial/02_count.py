"""過去に旅客駅があり、いまは無い市区町村を数え、地図と年のグラフを書き出す。

再現の手順 (リポジトリの根で、01_no_station_now.py のあとに実行する)
  1. 国勢調査 2025 の表 1-1 (e-Stat statInfId=000040506423) を $CACHE/census2025_1-1.xlsx に置く
  2. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     uv run --no-project --with geopandas --with pyarrow --with matplotlib --with openpyxl python <このファイル>
入力の lost.txt は、01 で出た町を 1 つずつ読んで作った一覧。
  手がかり: Wikidata の廃駅の座標 (CC0)、Wikipedia 日本語版の市町村と路線の記事、OSM の廃線 (ODbL)。
  国土数値情報の鉄道時系列データ (N05) は非商用なので使っていない。
出力: trial/out/map.png、trial/out/years.png、research/lost_list.txt
"""
from collections import Counter
from pathlib import Path

import geopandas as gpd
import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Patch

matplotlib.use("Agg")
matplotlib.rcParams["font.family"] = "Noto Sans CJK JP"
HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
C = Path("tmp/.cache/lost-rail-cities")

rows = [l.rstrip("\n").split("|") for l in open(HERE / "lost.txt", encoding="utf-8") if not l.startswith("#")]
L = pd.DataFrame(rows, columns=["pref", "name", "line", "kind", "group", "year", "note"])
L["year"] = L["year"].astype(int)
m = gpd.read_parquet(C / "muni.parquet")
c = pd.read_excel(C / "census2025_1-1.xlsx", header=None, skiprows=14, dtype=str)
# 5 列目が 2025 年の地域コード、7 列目が 2025 年の人口、10 列目が 2020 年の人口 (いまの境域に組み替えた値)
c = c[~c[6].astype(str).str.contains("旧：")].drop_duplicates(5).set_index(5)
m["pop25"] = pd.to_numeric(m["code5"].map(c[7]), errors="coerce")
m["pop20"] = pd.to_numeric(m["code5"].map(c[10]), errors="coerce")

x = m.merge(L, on=["pref", "name"], how="left")
assert x["line"].notna().sum() == len(L), set(L["name"]) - set(x["name"])
late = {"沼田町", "秩父別町"}  # N02 の基準日 (2025-12-31) のあと、2026-03-31 に廃止
none = (x["n_no_cable"] == 0) | ((x["pref"] == "北海道") & x["name"].isin(late))
x["cls"] = "駅がある"
x.loc[none, "cls"] = "見つからない"
main = none & x["kind"].isin(["鉄道", "軌道"])
x.loc[none & x["kind"].isin(["馬車", "簡易"]), "cls"] = "馬車、簡易軌道だけ"
x.loc[main, "cls"] = "消えた"
print("人口の欠け", x["pop25"].isna().sum(), "総人口", int(x["pop25"].sum()))
print(x["cls"].value_counts().to_dict(), "駅が無い", int(none.sum()))
M = x[main].copy()
suf = M["name"].str[-1]
print("消えた", len(M), suf.value_counts().to_dict(), "人口", int(M["pop25"].sum()))
print("鉄道だけに絞る", (M["kind"] == "鉄道").sum(), "馬車と簡易も入れる", int(x["line"].notna().sum()))
print("無い所の市の数", int((x[none]["name"].str[-1] == "市").sum()))
print("\n市", M[suf == "市"].sort_values("pop25", ascending=False)[["pref", "name", "pop25", "line", "year"]].to_string(index=False))
print("\n人口の順", M.sort_values("pop25", ascending=False).head(15)[["pref", "name", "pop20", "pop25"]].to_string(index=False))
print("5 年で増えた", M[M["pop25"] > M["pop20"]][["name", "pop20", "pop25"]].values.tolist())
print("分類", M["group"].value_counts().to_dict())
print("県", M["pref"].value_counts().head(12).to_dict())
print("県の全市町村と無い数", {p: (int((x["pref"] == p).sum()), int(none[x["pref"] == p].sum())) for p in ["北海道", "沖縄県", "鹿児島県"]})
print("年", sorted(Counter(M["year"]).items(), key=lambda t: -t[1])[:12])
print("10 年ごと", dict(sorted(Counter(M["year"] // 10 * 10).items())))
print("1983-1990", int(M["year"].between(1983, 1990).sum()), "災害", M["note"].str.contains("災害").sum(), M[M["note"].str.contains("災害")]["name"].tolist())
print("北海道を除く 10 年ごと", dict(sorted(Counter(M[M["pref"] != "北海道"]["year"] // 10 * 10).items())))
with open(HERE.parent / "research/lost_list.txt", "w", encoding="utf-8") as f:
    f.write("# 県|市町村|2025年国勢調査の人口|路線|種類|分類|旅客列車が無くなった年|そのほか\n")
    for _, r in x[x["line"].notna()].sort_values("code5").iterrows():
        f.write(f"{r['pref']}|{r['name']}|{int(r['pop25'])}|{r['line']}|{r['kind']}|{r['group']}|{r['year']:.0f}|{r['note']}\n")

g = x[["cls", "geometry"]].copy()
g = gpd.GeoDataFrame(g, geometry="geometry", crs=4326).to_crs(3857)
g["geometry"] = g.simplify(800)
col = {"駅がある": "#d9dde2", "見つからない": "#8fa3b8", "馬車、簡易軌道だけ": "#e8a33d", "消えた": "#c8102e"}
fig, ax = plt.subplots(figsize=(16, 12), dpi=100)
for k, v in col.items():
    g[g["cls"] == k].plot(ax=ax, color=v, edgecolor="white", linewidth=0.15)
b = gpd.GeoSeries(gpd.points_from_xy([128.3, 146.0], [30.8, 45.7]), crs=4326).to_crs(3857)
ax.set_xlim(b.x[0], b.x[1]); ax.set_ylim(b.y[0], b.y[1]); ax.axis("off")
ax.set_title("昔は旅客駅があったのに、いまは無い市町村 (赤)", fontsize=24)
n = x["cls"].value_counts()
ax.legend(handles=[Patch(color=v, label=f"{k} {n[k]}") for k, v in col.items()], loc="lower right", fontsize=17, frameon=False)
ins = ax.inset_axes([0.02, 0.60, 0.30, 0.34])
for k, v in col.items():
    g[g["cls"] == k].plot(ax=ins, color=v, edgecolor="white", linewidth=0.3)
b = gpd.GeoSeries(gpd.points_from_xy([127.55, 128.4], [26.02, 26.95]), crs=4326).to_crs(3857)
ins.set_xlim(b.x[0], b.x[1]); ins.set_ylim(b.y[0], b.y[1]); ins.set_xticks([]); ins.set_yticks([]); ins.set_xlabel(""); ins.set_ylabel(""); ins.set_title("沖縄本島", fontsize=16)
fig.text(0.02, 0.02, "国土数値情報 鉄道 (2025年度)、行政区域は jp-admin-2026-09 を加工。過去の駅は Wikidata、Wikipedia、OpenStreetMap から作った一覧", fontsize=11)
fig.savefig(OUT / "map.png", bbox_inches="tight"); plt.close(fig)

fig, ax = plt.subplots(figsize=(16, 7), dpi=100)
y = range(1930, 2027)
bot = [0] * len(y)
for k, v, f in [("北海道", "#c8102e", M["pref"] == "北海道"), ("北海道のほか", "#5b7083", M["pref"] != "北海道")]:
    h = [int((f & (M["year"] == i)).sum()) for i in y]
    ax.bar(y, h, bottom=bot, color=v, label=k); bot = [a + b for a, b in zip(bot, h)]
ax.set_title("その町から最後の旅客列車が消えた年 (市町村の数)", fontsize=22); ax.legend(fontsize=16, frameon=False)
ax.tick_params(labelsize=14); ax.spines[["top", "right"]].set_visible(False)
fig.savefig(OUT / "years.png", bbox_inches="tight")
