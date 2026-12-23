"""地図、順位、線のグラフを trial/out/ に PNG で出す。1 枚 1 MB 以下。

再現の手順: 01_peaks.py、02_check.py、03_patterns.py、04_tests.py を先に動かし、同じ囲みで実行する。
境は tmp/.cache/lost-rail-cities/muni.parquet (jp-admin-2026-09、元は国勢調査の小地域境界) を使う。
"""
import importlib
import math
import sys

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image

sys.path.insert(0, "projects/_ideas/cities-past-their-peak/trial")
m = importlib.import_module("01_peaks")
OUT = m.P / "trial/out"
INK, SUB, BG = "#1f2933", "#5b6770", "#f7f5f0"
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 15, "text.color": INK, "axes.labelcolor": INK, "xtick.color": SUB,
                     "ytick.color": INK, "figure.facecolor": BG, "axes.facecolor": BG})
SRC = "人口: 国勢調査。2020 年の区域への組み替えは「都道府県市区町村」(uub.jp)"
# 頂点の年の組。昔ほど濃い青、今ほど濃い橙
BINS = [(1920, 1940, "1940 年まで", "#0b2545"), (1947, 1960, "1947〜1960 年", "#2f6fa8"), (1965, 1980, "1965〜1980 年", "#8fbcdb"),
        (1985, 2000, "1985〜2000 年", "#d9cfb8"), (2005, 2020, "2005〜2020 年", "#f0a868"), (2025, 2025, "2025 年 (いまがいちばん多い)", "#c0390b")]


def col(y):
    return next(c for a, b, _, c in BINS if a <= y <= b)


def save(fig, name):
    fig.savefig(OUT / name, dpi=100); plt.close(fig)
    Image.open(OUT / name).convert("RGB").quantize(200).save(OUT / name, optimize=True)
    print(name, (OUT / name).stat().st_size // 1000, "KB")


u, t, bad, ys = m.cities()
o = m.peaks(t, ys)
g = gpd.read_parquet("tmp/.cache/lost-rail-cities/muni.parquet")
g["code5"] = g.code5.astype(str)
pt = g.set_index("code5")[["rep_lon", "rep_lat"]].astype(float); pt.loc["13100"] = [139.75, 35.69]
g = g[["pref", "geometry"]].copy(); g["geometry"] = g.make_valid().buffer(.0005)
g = g.dissolve("pref"); g["geometry"] = g.simplify(.01)

# 1 地図
q = o[o.peak >= 100_000].join(pt).sort_values("peak", ascending=False)
q = pd.concat([q[q["name"] != "大阪市"], q[q["name"] == "大阪市"]])  # 大阪市を最後に描いて、まわりの市の円に隠れないようにする
fig, ax = plt.subplots(figsize=(16, 9)); fig.subplots_adjust(0, 0, 1, 1)
g.plot(ax=ax, color="#e4e0d6", edgecolor="white", linewidth=.6)
ax.scatter(q.rep_lon, q.rep_lat, s=(q.peak / 1e4) ** .72 * 9, c=[col(y) for y in q.peak_year], edgecolors="white", linewidths=.7, alpha=.93, zorder=3)
ax.set_xlim(121.5, 147.8); ax.set_ylim(30.6, 45.7); ax.set_aspect(1 / math.cos(math.radians(37))); ax.axis("off"); ax.set_anchor("E")
lab = {"大阪市": (5, -110), "呉市": (-20, -95), "佐世保市": (-115, 20), "大牟田市": (-165, -50), "長崎市": (-110, -15), "北九州市": (-60, 60), "函館市": (-95, 5),
       "室蘭市": (-90, 25), "尼崎市": (-55, 75), "小樽市": (-85, 40), "釧路市": (20, -45), "福岡市": (-120, 30), "名古屋市": (15, -95), "東京 23 区": (90, -30)}
for n, d in lab.items():
    for _, r in q[q.name == n].iterrows():
        ax.annotate(f"{n} {r.peak_year}", (r.rep_lon, r.rep_lat), xytext=d, textcoords="offset points", fontsize=15, fontweight="bold", ha="center",
                    arrowprops=dict(arrowstyle="-", color=INK, lw=.9), zorder=5)
fig.text(.03, .915, "人口がいちばん多かったのは、いつ？", fontsize=34, fontweight="bold")
fig.text(.03, .87, f"いちばん多い時に 10 万人以上だった {len(q)} の市。円の大きさは、その時の人口", fontsize=17, color=SUB)
for i, (a, b, s, c) in enumerate(BINS):
    k = int(q.peak_year.between(a, b).sum())
    fig.text(.035, .79 - i * .05, "●", color=c, fontsize=25, va="center"); fig.text(.065, .79 - i * .05, f"{s}  {k} 市", fontsize=18, va="center")
fig.text(.03, .03, SRC + "。沖縄県の市は 1947 年の値が無いので入れていない", fontsize=12, color=SUB)
save(fig, "map_peak_year.png")

# 2 順位
r = o[o.peak >= 200_000].sort_values(["peak_year", "peak"], ascending=[True, False]).head(12)
fig, ax = plt.subplots(figsize=(16, 9)); fig.subplots_adjust(.2, .09, .95, .84)
for i, (_, x) in enumerate(r.iterrows()):
    ax.barh(i, 2025 - x.peak_year, .52, left=x.peak_year, color=col(x.peak_year))
    ax.text(1919, i, f"{i + 1}  {x['name']}", ha="right", va="center", fontsize=21, fontweight="bold")
    ax.text(x.peak_year - .8, i, f"{x.peak_year}", ha="right", va="center", fontsize=17)
    dark = x.peak_year < 1965
    ax.text((x.peak_year + 2025) / 2, i, f"{x.peak / 1e4:.1f}万 → {x.now / 1e4:.1f}万人", ha="center", va="center_baseline", fontsize=15, color="white" if dark else INK)
ax.set_ylim(len(r) - .4, -.6); ax.set_xlim(1920, 2026); ax.set_yticks([]); ax.set_xticks(range(1920, 2026, 20)); [s.set_visible(False) for s in ax.spines.values()]
fig.text(.03, .925, "人口の頂点が昔だった大きな街", fontsize=34, fontweight="bold")
fig.text(.03, .88, "いちばん多い時に 20 万人以上だった市。左の年が頂点。3 位の上越市は、まわりの町や村を合わせた 2020 年の広さで数えた値", fontsize=16, color=SUB)
fig.text(.03, .02, SRC, fontsize=12, color=SUB); save(fig, "rank_peak_year.png")

# 3 線
names = ["大阪市", "呉市", "佐世保市", "大牟田市", "尼崎市", "長崎市", "北九州市", "函館市", "室蘭市"]
fig, axs = plt.subplots(3, 3, figsize=(16, 9), sharex=True); fig.subplots_adjust(.05, .08, .98, .82, .14, .38)
for a, n in zip(axs.flat, names):
    v = t[t.name == n].iloc[0][ys].astype(float) / 1e4; p = int(v.idxmax()); a.plot(ys, v, color=col(p), lw=3.2)
    a.scatter([p], [v[p]], s=75, color="#c0390b", zorder=4); a.set_title(f"{n}　頂点 {p} 年 {v[p]:.1f} 万人", fontsize=16, loc="left", fontweight="bold")
    a.set_ylim(0, v.max() * 1.15); a.axvspan(1941, 1945, color="#d9d4c7", lw=0); a.tick_params(labelsize=12); a.locator_params(axis="y", nbins=4)
    [a.spines[s].set_visible(False) for s in ("top", "right")]
fig.text(.03, .93, "早く頂点を迎えた街の 105 年", fontsize=32, fontweight="bold")
fig.text(.03, .885, "単位は万人。縦の目盛りは街ごとに違う。灰色は 1941〜1945 年で、国勢調査が無い", fontsize=16, color=SUB); fig.text(.03, .015, SRC, fontsize=12, color=SUB)
save(fig, "lines_100years.png")

# 4 分布
big, al = o[o.peak >= 1e5].peak_year.value_counts(), m.peaks(u.dropna(subset=ys), ys).peak_year.value_counts()
fig, axs = plt.subplots(2, 1, figsize=(16, 9), sharex=True); fig.subplots_adjust(.06, .08, .98, .85, .1, .25)
for a, s, ti in ((axs[0], al, f"全部の市町村 {al.sum():,}"), (axs[1], big, f"いちばん多い時に 10 万人以上だった市 {big.sum()}")):
    s = s.reindex(ys).fillna(0); a.bar(ys, s, width=2.2, color=[col(y) for y in ys])
    for y in ys:
        a.text(y, s[y], f"{int(s[y])}" if s[y] else "", ha="center", va="bottom", fontsize=13)
    a.set_title(ti, loc="left", fontsize=18, fontweight="bold"); a.set_yticks([]); [a.spines[k].set_visible(False) for k in ("top", "right", "left")]
fig.text(.03, .92, "人口の頂点は、いつの街がいちばん多い？", fontsize=32, fontweight="bold"); fig.text(.03, .015, SRC, fontsize=12, color=SUB); save(fig, "distribution.png")

# 5 戻った街と戻らなかった街
fig, ax = plt.subplots(figsize=(16, 9)); fig.subplots_adjust(.06, .09, .86, .83)
for n, c in {"東京 23 区": "#c0390b", "大阪市": "#0b2545", "名古屋市": "#8a8f94", "神戸市": "#8a8f94", "北九州市": "#8a8f94"}.items():
    v = t[t.name == n].iloc[0][ys].astype(float); v = v / v[1940] * 100; ax.plot(ys, v, color=c, lw=5 if n[:2] in ("東京", "大阪") else 2.5)
    ax.text(2026.5, v[2025], f"{n} {v[2025]:.0f}", va="center", fontsize=17, color=c if c[1] != "8" else SUB, fontweight="bold")
ax.axhline(100, color=INK, lw=1.2, ls="--"); ax.set_xlim(1920, 2026); ax.set_ylim(0, 175); [ax.spines[k].set_visible(False) for k in ("top", "right")]
fig.text(.03, .925, "戦争の前の人口に、大阪市だけが戻っていない", fontsize=32, fontweight="bold")
fig.text(.03, .88, "1940 年に 50 万人以上だった 7 つの街のうち 5 つ (京都市と横浜市も、超えた)。1940 年の人口を 100 とする。いまの市の広さで比べた", fontsize=16, color=SUB)
fig.text(.03, .015, SRC, fontsize=12, color=SUB); save(fig, "after_war.png")

# 6 人と世帯
z = pd.read_csv(OUT / "households.csv", dtype={"code": str}).set_index("name")
fig, ax = plt.subplots(figsize=(16, 9)); fig.subplots_adjust(.17, .1, .96, .82)
for i, n in enumerate(["大阪市", "尼崎市", "北九州市", "長崎市", "佐世保市", "函館市", "大牟田市", "呉市", "室蘭市"]):
    a, b = z.dp[n] * 100, z.dh[n] * 100
    ax.barh(i - .19, a, .34, color="#2f6fa8"); ax.barh(i + .19, b, .34, color="#e08a3c"); ax.text(-62, i, n, ha="right", va="center", fontsize=20, fontweight="bold")
    for v, d in ((a, -.19), (b, .19)):
        ax.text(v + (1 if v >= 0 else -1), i + d, f"{v:+.0f}%", va="center", ha="left" if v >= 0 else "right", fontsize=14)
ax.axvline(0, color=INK, lw=1); ax.set_ylim(8.6, -.6); ax.set_xlim(-60, 78); ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]
fig.text(.03, .925, "人口と世帯は、同じ向きに動くとは限らない", fontsize=32, fontweight="bold")
fig.text(.03, .875, "1980 年から 2025 年までの増減", fontsize=17, color=SUB); fig.text(.27, .875, "■ 人口", fontsize=18, color="#2f6fa8"); fig.text(.34, .875, "■ 世帯", fontsize=18, color="#e08a3c")
fig.text(.03, .015, "国勢調査と、社会・人口統計体系 (総務省統計局)", fontsize=12, color=SUB); save(fig, "people_households.png")
