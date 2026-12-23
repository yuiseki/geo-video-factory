"""全国の地図、同じ縮尺の比べ、人口と税の線を PNG にする (01〜04 の後に実行)。

人口: 国勢調査 時系列データ (1990〜2015 年)、令和2年、令和7年国勢調査 第1-1表。
宮若市の 1960〜1985 年は市の広報「宮若生活」No.11 (2006年12月) の表 (国勢調査、旧2町の合計)、釜石市の 1955〜1985 年は東京大学社会科学研究所紀要 59巻2号の表 1。
HF_PUBLISHED=<手元の公開データの親フォルダ> を渡す。
"""
from pathlib import Path
import os, sys
import numpy as np, pandas as pd, geopandas as gpd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import ListedColormap, BoundaryNorm
fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"); plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 15, "axes.spines.top": False, "axes.spines.right": False})
ROOT = Path(__file__).resolve().parents[4]; C = ROOT / "tmp/.cache/company-towns"; OUT = Path(__file__).parent / "out"
PUB = Path(os.environ["HF_PUBLISHED"])

# 人口と昼の人口
f = pd.ExcelFile(C / "census/daynight_ts.xlsx"); W = {"宮若市": [40403, 40404, 40226], "釜石市": [3211], "武蔵村山市": [13223], "府中町": [34302], "竜王町": [25384], "田原市": [23621, 23622, 23623, 23231], "豊田市": [23211], "有田市": [30204]}
L = []
for s, y, day in [("平成2年", 1990, 11), ("平成7年", 1995, 11), ("平成12年", 2000, 11), ("平成17年", 2005, 11), ("平成22年", 2010, 12), ("平成27年_原数値", 2015, 12), ("令和2年_原数値", 2020, 13)]:
    d = f.parse(s, header=None, skiprows=9); c = pd.to_numeric(d[3].astype(str).str[:5], errors="coerce")
    for n, ks in W.items():
        q = d[c.isin(ks)]; L.append((n, y, pd.to_numeric(q[4], errors="coerce").sum(), pd.to_numeric(q[day], errors="coerce").sum()))
d = pd.read_excel(C / "census/c2025.xlsx", header=None)
for n, ks in W.items():
    q = d[(d[0].astype(str).isin(["2", "3"])) & (d[5].astype(str).str.zfill(5) == f"{ks[-1]:05d}")]; L.append((n, 2025, float(q[7].iloc[0]), np.nan))
for y, v in zip(range(1960, 1990, 5), (64113, 48857, 38562, 35428, 33670, 33165)): L.append(("宮若市", y, v, np.nan))
for y, v in zip(range(1955, 1990, 5), (81006, 87511, 82104, 72923, 68981, 65250, 60005)): L.append(("釜石市", y, v, np.nan))
P = pd.DataFrame(L, columns=["town", "year", "night", "day"]).sort_values(["town", "year"]); P["ratio"] = 100 * P.day / P.night
P.to_csv(OUT / "population.csv", index=False, float_format="%.6g"); print(P.pivot(index="year", columns="town", values="night").to_string()); print(P.pivot(index="year", columns="town", values="ratio").round(1).dropna().to_string())

fig, ax = plt.subplots(figsize=(13, 7.5)); COL = {"釜石市": "#777777", "武蔵村山市": "#1b7f79", "宮若市": "#c8501e"}
for n, c in COL.items():
    q = P[P.town == n]; ax.plot(q.year, q.night / 1e4, "-o", color=c, lw=3.5); ax.text(2026, q.night.iloc[-1] / 1e4 + (.12 if n == "釜石市" else -.12 if n == "宮若市" else 0), n, color=c, va="center", fontsize=18, weight="bold")
for x, y, t, tx, ty in [(1976, 3.52, "1976 年 宮若\n炭鉱が閉じる", 1968, 1.6), (1992, 3.25, "1992 年 宮若\n自動車工場が動く", 1986, 1.6), (1989, 5.35, "1989 年 釜石\n高炉が止まる", 1977, 4.3), (2001, 6.6, "2001 年 武蔵村山\n自動車工場が閉じる", 1999, 7.6)]:
    ax.annotate(t, (x, y), (tx, ty), arrowprops=dict(arrowstyle="->", color="#444"), fontsize=14)
ax.set(xlim=(1953, 2033), ylim=(0, 9.5), title="工場や炭鉱が閉じた 3 つの街の人口 (万人)"); ax.grid(axis="y", alpha=.3)
fig.text(.01, .01, "出典: 国勢調査 (総務省)、宮若市広報 2006 年 12 月、東京大学社会科学研究所紀要 59 巻 2 号。宮若市の 2005 年までは旧 2 町の合計", fontsize=11); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(OUT / "population.png", dpi=100); plt.close()

# 宮若市の昼と夜の人口
q = P[(P.town == "宮若市") & P.day.notna()]; fig, ax = plt.subplots(figsize=(11, 6.5))
ax.plot(q.year, q.night / 1e4, "-o", color="#3b5b92", lw=3.5); ax.plot(q.year, q.day / 1e4, "-o", color="#e0a100", lw=3.5)
ax.text(2020.5, q.night.iloc[-1] / 1e4, "夜 (住む人)", color="#3b5b92", va="center", fontsize=17); ax.text(2020.5, q.day.iloc[-1] / 1e4, "昼", color="#b88400", va="center", fontsize=17)
ax.axvline(1992.97, color="#999", ls="--"); ax.text(1993.3, 2.45, "工場が動く", fontsize=14); ax.set(xlim=(1989, 2028), ylim=(2.3, 3.9), title="宮若市の昼の人口と夜の人口 (万人)"); ax.grid(axis="y", alpha=.3)
fig.text(.01, .01, "出典: 国勢調査 (原数値)。2005 年までは旧 2 町の合計で、2 町の間の通勤も含む。縦の軸は 0 から始まらない", fontsize=11); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(OUT / "daynight.png", dpi=100); plt.close()

# 税
a = pd.read_parquet(C / "tax_series.parquet"); fig, ax = plt.subplots(figsize=(13, 7))
for k, n, c, dy in [(23231, "田原市", "#c8501e", 0), (23211, "豊田市", "#3b5b92", 0), (40226, "宮若市", "#1b7f79", 0), (13223, "武蔵村山市", "#999999", 0)]:
    q = a[(a.code == k) & (a.fy >= 2004)].sort_values("fy"); y = 100 * q.corp / q.tax; full = y.set_axis(q.fy).reindex(range(2004, 2025))
    ax.plot(full.index, full, "-o", color=c, lw=3); ax.text(2024.3, full.iloc[-1], n, color=c, va="center", fontsize=17)
ax.set(xlim=(2003.5, 2028), ylim=(0, 48), title="市の税のうち、会社の利益で動く税 (法人の市民税) の割合 (%)"); ax.grid(axis="y", alpha=.3); ax.set_xticks(range(2004, 2025, 4))
fig.text(.01, .01, "出典: 総務省 市町村別決算状況調。年度。2012 年度は表が無く空けた", fontsize=11); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(OUT / "tax.png", dpi=100); plt.close()

# 全国の地図
b = pd.read_csv(OUT / "municipalities.csv").set_index("code")
m = gpd.read_parquet(PUB / "jp-admin-2026-09/data/municipalities.parquet", columns=["code5", "city", "ward", "geometry"]); m["code"] = m.code5.astype(int)
m = m[m.code.isin(b.index)].copy(); mm = m.to_crs(6933); m["m2"] = m.code.map(b.m2) * 100
s = m.copy(); s["geometry"] = m.geometry.simplify(.004); s = s.to_crs("+proj=lcc +lat_1=33 +lat_2=44 +lat_0=38 +lon_0=137")
fig, ax = plt.subplots(figsize=(12, 12)); cm = ListedColormap(["#ececec", "#f6d5b8", "#eea76f", "#d96a2b", "#8f2d0b"]); nm = BoundaryNorm([0, 5, 10, 20, 30, 60], 5)
s.plot(column="m2", ax=ax, cmap=cm, norm=nm, linewidth=0)
from shapely.geometry import Point
for k, (dx, dy) in {40226: (-250, 210), 34302: (-170, 330), 25384: (-90, 420), 24214: (60, -330), 23231: (190, -230), 23211: (320, -110), 9345: (260, 40), 9301: (260, -50), 3381: (190, 0), 40621: (-60, -260)}.items():
    p = s[s.code == k].geometry.iloc[0].representative_point(); ax.annotate(f"{b.loc[k, 'name']} {b.loc[k, 'm2'] * 100:.0f}%", (p.x, p.y), (p.x + dx * 1e3, p.y + dy * 1e3), fontsize=15, arrowprops=dict(arrowstyle="-", color="#333"), ha="center")
ax.set(xlim=(-760e3, 800e3), ylim=(-820e3, 890e3)); ax.axis("off"); ax.set_title("街で働く人のうち、いちばん多い製造業 1 つで働く人の割合", fontsize=20)
for i, t in enumerate(["5% まで", "5〜10%", "10〜20%", "20〜30%", "30% から"]): ax.add_patch(plt.Rectangle((350e3, -600e3 - i * 45e3), 50e3, 34e3, color=cm(i))); ax.text(415e3, -583e3 - i * 45e3, t, va="center", fontsize=14)
fig.text(.03, .02, "出典: 令和3年経済センサス‐活動調査 (総務省、経済産業省) を加工。境: 令和2年国勢調査の境界データ。産業は中分類。沖縄県と南の島は枠の外", fontsize=11); fig.tight_layout(); fig.savefig(OUT / "map.png", dpi=85); plt.close()

# 工場と街を同じ縮尺で
SITE = {40226: ("宮若市", ["トヨタ自動車 九州工場"]), 25384: ("竜王町", ["ダイハツ工業滋賀工場第2地区", "ダイハツ工業滋賀工場第1地区"]), 23231: ("田原市", ["トヨタ自動車 田原工場"]), 34302: ("府中町", ["マツダ"]), 24214: ("いなべ市", ["デンソー 大安製作所", "トヨタ車体 いなべ工場"]), 23211: ("豊田市", None)}
cells = pd.read_parquet(ROOT / "tmp/.cache/narrowest-towns/cells.parquet"); cells["lat"] = 20 + (cells.r + .5) / 480; cells["lon"] = 122 + (cells.c + .5) / 320
fig, axs = plt.subplots(2, 3, figsize=(16, 11.6)); R = 9000
for ax, (k, (n, names)) in zip(axs.flat, SITE.items()):
    g = m[m.code == k]; bb = g.geometry.iloc[0]
    q = gpd.read_file(C / "osm/ind.gpkg", bbox=bb.bounds); q = q[q.name.isin(names)] if names else q[q.name.fillna("").str.startswith("トヨタ自動車") | (q.name == "トヨタ自動車株 本社工場")]
    q = q[q.to_crs(6668).representative_point().within(bb.buffer(.004))]
    x = cells[(cells.lon > bb.bounds[0]) & (cells.lon < bb.bounds[2]) & (cells.lat > bb.bounds[1]) & (cells.lat < bb.bounds[3])]
    x = x[x["pop"] >= 65]; x = gpd.GeoDataFrame(x, geometry=gpd.points_from_xy(x.lon, x.lat), crs=6668); x = x[x.within(bb)]
    cx, cy = np.average([x.lon.mean(), q.union_all().centroid.x], weights=[1, 1]), np.average([x.lat.mean(), q.union_all().centroid.y], weights=[1, 1])
    pr = f"+proj=laea +lat_0={cy} +lon_0={cx}"
    g.to_crs(pr).plot(ax=ax, color="#f3f1ec", edgecolor="#888", lw=1.2); e = x.to_crs(pr).geometry
    ax.add_collection(matplotlib.collections.PatchCollection([plt.Rectangle((p.x - 143, p.y - 116), 286, 232) for p in e], color="#6f9bd1", lw=0)); q.to_crs(pr).plot(ax=ax, color="#d2451e")
    ax.set(xlim=(-R, R), ylim=(-R, R), aspect="equal", xticks=[], yticks=[]); ax.axis("off"); ax.set_title(f"{n}　敷地 {q.to_crs(6933).area.sum() / 1e4:.0f} ha", fontsize=20); ax.plot([R - 5600, R - 600], [-R + 700] * 2, color="k", lw=4); ax.text(R - 3100, -R + 1000, "5 km", ha="center", fontsize=13)
fig.text(.01, .012, "赤: 工場の敷地 (© OpenStreetMap contributors、2026 年 8 月)。青: 1 km² に 1,000 人ほどより多く住む 250 m マス (令和2年国勢調査)。\n豊田市と田原市といなべ市は一部だけを写した。豊田市はトヨタ自動車の名の付く敷地だけ。府中町の敷地は OSM で一部だけ", fontsize=12)
fig.tight_layout(rect=(0, .05, 1, 1)); fig.savefig(OUT / "same-scale.png", dpi=80); plt.close()
for p in OUT.glob("*.png"): print(p.name, p.stat().st_size)
