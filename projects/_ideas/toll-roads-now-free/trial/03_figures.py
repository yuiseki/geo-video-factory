"""数の集計と、年ごとの図、全国の地図。
使い方 (リポジトリの根から): python3 projects/_ideas/toll-roads-now-free/trial/03_figures.py
入力: research/*.csv、tmp/.cache/vanished-ski-resorts/pref.geojson (vanished-ski-resorts の trial/pref.py が作る。アドレス・ベース・レジストリと国勢調査の小地域を加工、CC BY 4.0)
出力: trial/out/map.png、trial/out/years.png、research/by-year.csv と、画面に集計"""
import csv, collections as co, re
from datetime import date
from pathlib import Path
import geopandas as gpd, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams["font.family"] = "Noto Sans CJK JP"
P = Path(__file__).resolve().parents[1]; O = P / "trial/out"
rd = lambda n: list(csv.DictReader(open(P / "research" / n)))
F = rd("freed-roads.csv"); L = rd("road-locations.csv"); N = rd("current-toll-roads.csv"); D = date.fromisoformat
EXTRA = [("厳木多久有料道路", "1996-07-30", "2026-07-30", 33.32, 130.10), ("新見沼大橋有料道路", "1996-11-28", "2026-11-28", 35.905, 139.70)]
def exact(a, b):
    for n in range(1, 61):
        try: t = a.replace(year=a.year + n)
        except ValueError: t = date(a.year + n, 3, 1)
        if abs((b - t).days) <= 1: return n
S = [(r["name"], D(r["opened"]), D(r["freed"])) for r in F]
e = co.Counter(exact(a, b) for _, a, b in S); ys = [(b - a).days / 365.2425 for _, a, b in S]
print("ちょうど n 年 (±1 日):", sorted((k, v) for k, v in e.items() if k), "合わない", e[None])
print("中央値 %.1f 年、30 年以内 %d / %d、30 年を 1 日より多く超える %d" % (np.median(ys), sum(y <= 30.01 for y in ys), len(ys), sum(y > 30.01 for y in ys)))
print("4 月 1 日の無料化", sum((b.month, b.day) == (4, 1) for *_, b in S))
A = S + [(n, D(a), D(b)) for n, a, b, *_ in EXTRA]
G = [r for r in N if r["kind"] == "一般有料道路"]; unk = [r["name"] for r in G if not r["opened"]]
yr = range(1953, 2027); rows = []
for y in yr:
    end = date(y, 12, 31)
    old = sum(a <= end < b for _, a, b in A); now = sum(int(r["opened"] or 9999) <= y for r in G)
    rows.append((y, sum(b.year == y for *_, b in A), sum(b <= end for *_, b in A), old, now, old + now))
with open(P / "research/by-year.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["year", "freed", "freed_total", "tolled_later_freed", "tolled_still", "tolled_min"]); w.writerows(rows)
print("供用数の上位", sorted(rows, key=lambda r: -r[5])[:8]); print("1969, 1970", [r for r in rows if r[0] in (1969, 1970)]); print("最多の無料化", sorted(rows, key=lambda r: -r[1])[:5])
print("開通年が分からず数えていない、いまの有料道路", len(unk), unk)
BG = "#10131a"
f, ax = plt.subplots(2, 1, figsize=(19.2, 10.8), facecolor=BG, sharex=True)
ax[0].bar(yr, [r[1] for r in rows], color="#4fc3f7"); ax[0].set_title("その年に無料になった有料道路 (本)", color="w", fontsize=32, loc="left")
ax[1].plot(yr, [r[5] for r in rows], color="#ffb300", lw=5); ax[1].set_title("年末に有料だった一般有料道路 (本、下限の試算)", color="w", fontsize=32, loc="left"); ax[1].set_ylim(0)
ax[0].yaxis.set_major_locator(plt.MultipleLocator(5))
for a in ax:
    a.set_facecolor(BG); a.tick_params(colors="w", labelsize=22); a.grid(axis="y", color="#333"); a.set_axisbelow(True)
    for s in a.spines.values(): s.set_visible(False)
plt.figtext(.99, .005, "国土交通省 道路統計「無料開放された道路」(2026)、県の発表 2 本。下の図のいまも有料の道の開通年は Wikipedia (二次資料)", color="#aaa", ha="right", fontsize=15)
plt.tight_layout(rect=(0, .03, 1, 1)); plt.savefig(O / "years.png", dpi=100, facecolor=BG); plt.close()
g = gpd.read_file(P.parents[2] / "tmp/.cache/vanished-ski-resorts/pref.geojson")
f, ax = plt.subplots(1, 2, figsize=(19.2, 10.8), facecolor=BG)
fl = [(float(r["lat"]), float(r["lon"])) for r in L] + [x[3:] for x in EXTRA]; no = [(float(r["lat"]), float(r["lon"])) for r in N if r["lat"]]
for a, pts, c, t in ((ax[0], fl, "#4fc3f7", f"昔は有料、無料になった道 {len(fl)}"), (ax[1], no, "#ffb300", f"いまも有料の道 {len(no)}")):
    g.plot(ax=a, color="#2b3444", edgecolor="#55627a", lw=.4); a.scatter([p[1] for p in pts], [p[0] for p in pts], s=60, c=c, edgecolors=BG, lw=.6, zorder=3)
    a.set_xlim(128.3, 146); a.set_ylim(30.2, 45.7); a.set_aspect(1 / np.cos(np.radians(37))); a.axis("off"); a.set_title(t, color="w", fontsize=34, fontweight="bold")
plt.figtext(.99, .01, "右は高速自動車国道と都市高速を除く。点の位置は © OpenStreetMap contributors と目安。県の形: アドレス・ベース・レジストリと国勢調査の小地域を加工", color="#aaa", ha="right", fontsize=15)
plt.subplots_adjust(0, .03, 1, .91, 0, 0); plt.savefig(O / "map.png", dpi=100, facecolor=BG)
