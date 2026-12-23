"""全国の地図、年ごとの数、客の数の変化の図を作る。
再現: 01〜04 のあとに、リポジトリの根で
  tmp/.cache/lost-rail-cities/venv/bin/python projects/_ideas/kokutetsu-83-lines/trial/05_figures.py <Natural Earth の国境の geojson か parquet>
入力: lines.geojson、鉄道統計年報 令和5年度 (２) 運輸成績表の「平均通過数量 (旅客)」001977414.xlsx。結果: trial/out/map.png、years.png、density.png、research/density.csv
"""
import csv, json, sys
from collections import Counter
from pathlib import Path
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import openpyxl
from matplotlib import font_manager as fm

H = Path(__file__).resolve().parents[1]
C = H.parents[2] / "tmp/.cache/kokutetsu-83-lines"
O = H / "trial/out"
O.mkdir(exist_ok=True)
f = next(x for x in fm.fontManager.ttflist if "Noto Sans CJK JP" in x.name)
plt.rcParams.update({"font.family": f.name, "font.size": 15, "axes.spines.top": False, "axes.spines.right": False})
RUN, LATER, BUS, STOP, INK = "#1f6fd6", "#e07b00", "#8b8f96", "#c2185b", "#22262c"
fs = json.load(open(C / "lines.geojson"))["features"]
kind = lambda p: STOP if "運休" in p["now"] else RUN if p["now"] == "列車が走る" else LATER if "廃止" in p["now"] else BUS
land = gpd.read_parquet(sys.argv[1]) if sys.argv[1].endswith("parquet") else gpd.read_file(sys.argv[1])
land = land[land["ADMIN"] == "Japan"]
fig, ax = plt.subplots(figsize=(16, 15))
land.plot(ax=ax, color="#f1efe9", edgecolor="#c9c5ba", linewidth=.5)
for want in (BUS, LATER, RUN, STOP):
    for x in fs:
        if kind(x["properties"]) == want:
            for g in x["geometry"]["coordinates"]:
                ax.plot(*zip(*g), color=want, lw=3.6, solid_capstyle="round")
ax.set(xlim=(128.6, 146.2), ylim=(30.6, 45.8), aspect=1.25)
ax.axis("off")
n = Counter(kind(x["properties"]) for x in fs)
for i, (c, t) in enumerate([(RUN, f"いまも列車が走る {n[RUN]} 本"), (STOP, f"線路はあるが全線で運休中 {n[STOP]} 本 (いすみ鉄道)"), (LATER, f"鉄道で残り、あとで廃止 {n[LATER]} 本"), (BUS, f"切り離された時にバスになった {n[BUS]} 本")]):
    y = .925 - i * .042
    ax.plot([.03, .075], [y, y], color=c, lw=7, transform=ax.transAxes)
    ax.text(.09, y, t, transform=ax.transAxes, va="center", fontsize=21, color=INK)
ax.text(.03, .995, "国鉄が切り離した 83 本 (2026 年 12 月 23 日)", transform=ax.transAxes, va="top", fontsize=27, color=INK, weight="bold")
ax.text(.99, .01, "いまの線路: 国土数値情報 鉄道 (N02-25)。消えた線: 駅の位置を結んだ折れ線\n国の形: Natural Earth", transform=ax.transAxes, ha="right", fontsize=12, color="#666")
fig.savefig(O / "map.png", dpi=110, bbox_inches="tight", facecolor="white")

# 年の終わりに、国鉄か JR、引き継いだ鉄道、線路の無い線が何本か
P = [x["properties"] for x in fs]
ys = range(1982, 2027)
jr = [sum(p["converted"] > f"{y}-12-31" for p in P) for y in ys]
kept = [sum(p["to"] == "鉄道" and p["converted"] <= f"{y}-12-31" and not (p["closed_later"] and p["closed_later"] <= f"{y}-12-31") for p in P) for y in ys]
fig, ax = plt.subplots(figsize=(15, 7.5))
ax.bar(ys, kept, color=RUN, width=.82, label="別の会社の鉄道")
ax.bar(ys, jr, bottom=kept, color="#9ec5f3", width=.82, label="まだ国鉄か JR")
for y in (1982, 1986, 1990, 2008, 2026):
    k = y - 1982
    ax.text(y, kept[k] + jr[k] + 1.2, f"{kept[k] + jr[k]} 本", ha="center" if y in (1982, 2026) else "left", fontsize=17, color=INK)
ax.set(ylim=(0, 92), ylabel="鉄道のまま残る本数 (年末)")
ax.set_title("83 本のうち、鉄道のまま残る本数。2026 年の 31 本のうち 1 本 (いすみ鉄道) は全線で運休中", loc="left", fontsize=17)
ax.legend(frameon=False, loc="upper right")
fig.savefig(O / "years.png", dpi=110, bbox_inches="tight", facecolor="white")
print("年末の本数", {y: (jr[y - 1982], kept[y - 1982]) for y in ys if y <= 1991 or y in (1998, 2001, 2005, 2006, 2008, 2026)})
print("転換した年", sorted(Counter(p["converted"][:4] for p in P).items()), "バス", sorted(Counter(p["converted"][:4] for p in P if p["to"] == "バス").items()))

# 引き継いだ会社ごとに、選ばれた時の客の数 (キロで重みを付けた平均) と、2023 年度の客の数
CO = {"三陸鉄道": "久慈線 宮古線 盛線", "樽見鉄道": "樽見線", "北条鉄道": "北条線", "由利高原鉄道": "矢島線", "明知鉄道": "明知線", "甘木鉄道": "甘木線", "南阿蘇鉄道": "高森線",
      "阿武隈急行": "丸森線", "秋田内陸縦貫鉄道": "角館線 阿仁合線", "信楽高原鐵道": "信楽線", "若桜鉄道": "若桜線", "いすみ鉄道": "木原線", "長良川鉄道": "越美南線",
      "天竜浜名湖鉄道": "二俣線", "伊勢鉄道": "伊勢線", "会津鉄道": "会津線", "真岡鐵道": "真岡線", "わたらせ渓谷鐵道": "足尾線", "錦川鉄道": "岩日線", "松浦鉄道": "松浦線",
      "山形鉄道": "長井線", "愛知環状鉄道": "岡多線", "ＷＩＬＬＥＲ\u3000ＴＲＡＩＮＳ": "宮津線", "土佐くろしお鉄道": "中村線", "平成筑豊鉄道線": "伊田線 糸田線 田川線", "くま川鉄道": "湯前線"}
SAME = set("北条鉄道 由利高原鉄道 明知鉄道 甘木鉄道 南阿蘇鉄道 信楽高原鐵道 若桜鉄道 いすみ鉄道 長良川鉄道 天竜浜名湖鉄道 伊勢鉄道 会津鉄道 真岡鐵道 わたらせ渓谷鐵道 錦川鉄道 松浦鉄道 山形鉄道 くま川鉄道 平成筑豊鉄道線".split())
v = {}
for r in openpyxl.load_workbook(C / "src/001977414.xlsx", data_only=True).active.iter_rows(values_only=True):
    for nm in r[:2]:
        if nm in CO and isinstance(r[12], (int, float)):
            v[nm] = r[12]
by = {p["name"]: p for p in P}
rows = []
for c, ls in CO.items():
    q = [by[x] for x in ls.split()]
    b = sum(float(p["km"]) * int(p["density"]) for p in q) / sum(float(p["km"]) for p in q)
    rows.append((c.replace("ＷＩＬＬＥＲ\u3000ＴＲＡＩＮＳ", "京都丹後鉄道").replace("平成筑豊鉄道線", "平成筑豊鉄道"), ls, round(b), v[c], round(v[c] / b, 2), "ほぼ同じ区間" if c in SAME else "長さや路線が変わった"))
rows.sort(key=lambda r: -r[4])
with open(H / "research/density.csv", "w", newline="") as fo:
    w = csv.writer(fo, lineterminator="\n")
    w.writerow(["会社", "もとの線", "1977〜79年度の1日1kmあたりの客", "2023年度", "倍", "区間"])
    w.writerows(rows)
fig, ax = plt.subplots(figsize=(13, 12))
for i, r in enumerate(rows[::-1]):
    up = r[3] > r[2]
    ax.plot([r[2], r[3]], [i, i], color=RUN if up else "#b9bdc4", lw=3, zorder=1)
    ax.scatter(r[2], i, s=70, facecolor="white", edgecolor=INK, zorder=2)
    ax.scatter(r[3], i, s=90, color=RUN if up else LATER, zorder=3)
ax.set_yticks(range(len(rows)), [r[0] + ("" if r[5] == "ほぼ同じ区間" else " ※") for r in rows[::-1]])
ax.set_xscale("log")
ax.set_xticks([200, 500, 1000, 2000, 4000, 10000], ["200", "500", "1,000", "2,000", "4,000", "10,000"])
ax.minorticks_off()
ax.set_xlabel("1 日 1 km あたりの客の数 (人、目盛りは対数)")
ax.set_title("白い丸は国鉄の 1977〜79 年度、色の丸は 2023 年度。青は増えた会社\n※ は線路が延びたり、ほかの路線と合わせた数字", loc="left", fontsize=16)
fig.savefig(O / "density.png", dpi=110, bbox_inches="tight", facecolor="white")
for r in rows:
    print(*r)
