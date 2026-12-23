"""全国の地図、混み具合の順位、昔といまの図を作る。

入力: 02 と 06 の出力 (<cache_dir>/main.parquet、b2.parquet)、bridged-islands の islands.parquet (陸の形、OpenStreetMap)、../research/past.csv
使い方 (リポジトリの根で、02 と同じ囲み。--with に matplotlib と shapely を足す):
  python -I projects/_ideas/most-crowded-islands/trial/07_figures.py <cache_dir> <bridged_cache>
出力: out/map.png、out/ranking.png、out/past.png
"""
import sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, pandas as pd, shapely
from matplotlib import font_manager as fm

CACHE, BR = map(Path, sys.argv[1:3]); H = Path(__file__).resolve().parent; OUT = H / "out"
fp = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"; fm.fontManager.addfont(fp)
plt.rcParams.update({"font.family": fm.FontProperties(fname=fp).get_name(), "figure.facecolor": "#101820", "axes.facecolor": "#101820", "text.color": "white", "axes.labelcolor": "white", "xtick.color": "#b9c6d2", "ytick.color": "white", "font.size": 17})
CR = "人口: 令和2年国勢調査 (総務省) を加工  島の形: © OpenStreetMap contributors"
m = pd.read_parquet(CACHE / "main.parquet").merge(pd.read_parquet(CACHE / "b2.parquet"), on="poly", how="left").sort_values("dA", ascending=False).reset_index(drop=True)
m["pref"] = m.muni.str.extract(r"^(..[都道府県]|...県)")[0]; m["lab"] = m.name.str.replace(r"\(.*", "", regex=True) + " (" + m.pref.str.replace(r"[都府県]$", "", regex=True) + ")"

def bare(ax):
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(length=0)

# 順位
fig, ax = plt.subplots(1, 2, figsize=(16, 9), dpi=100)
for a, d, c, t, hi in ((ax[0], m.head(12), "dA", "島の全部の広さで割る", "#4fb3ff"), (ax[1], m.sort_values("dB2", ascending=False).head(12), "dB2", "家並みの広さだけで割る", "#ffb54a")):
    d = d[::-1]; v = d[c].values
    a.barh(d.lab, v, color=[hi if n.startswith(("日間賀島", "篠島", "坊勢島")) else "#5d6f80" for n in d.lab], height=.7)
    for i, x in enumerate(v): a.text(x + v.max() * .015, i, f"{x:,.0f}", va="center", fontsize=16)
    a.set_title(t + " (人/km²)", loc="left", fontsize=21); a.set_xticks([]); a.set_xlim(0, v.max() * 1.16); bare(a)
fig.suptitle("混み具合の順位は、割り算の相手で入れ替わる", x=.02, ha="left", fontsize=30)
fig.text(.02, .015, CR + "  建物: 国土地理院 最適化ベクトルタイル  橋で本土とつながる島を除く、人口 100 人以上の 167 島", fontsize=12, color="#b9c6d2")
fig.tight_layout(rect=(0, .04, 1, .94)); fig.savefig(OUT / "ranking.png"); plt.close(fig)

# 地図
g = pd.read_parquet(BR / "islands.parquet", columns=["wkb"]).wkb; R = 20037508.342789244
P = []
for b in g:
    if len(b) > 1500:
        q = shapely.from_wkb(b)
        if q.area > 6e6: P.append(shapely.simplify(q, 700))
geo = lambda c: (c[:, 0] / R * 180, np.degrees(2 * np.arctan(np.exp(c[:, 1] / R * np.pi)) - np.pi / 2))
fig = plt.figure(figsize=(16, 9), dpi=100)
axs = [fig.add_axes((.02, .07, .96, .80)), fig.add_axes((.60, .09, .37, .27))]
for a, (x0, x1, y0, y1) in zip(axs, ((128.3, 141.3, 30.9, 36.6), (122.8, 131.4, 24.0, 28.9))):
    for q in P:
        for s in shapely.get_parts(q):
            x, y = geo(np.asarray(s.exterior.coords))
            if x.max() > x0 and x.min() < x1 and y.max() > y0 and y.min() < y1: a.fill(x, y, color="#33424f", lw=0)
    a.scatter(m.lon, m.lat, s=np.maximum(m.dA * .55, 6), color="#4fb3ff", alpha=.75, lw=.6, edgecolor="white", zorder=3)
    a.set_xlim(x0, x1); a.set_ylim(y0, y1); a.set_aspect(1 / np.cos(np.radians((y0 + y1) / 2)), adjustable="datalim"); a.set_xticks([]); a.set_yticks([])
for s in axs[0].spines.values(): s.set_visible(False)
for s in axs[1].spines.values(): s.set_color("#5d6f80")
OFF = {"日間賀島": (30, 34), "篠島": (42, -18), "坊勢島": (-30, 46), "保戸島": (26, -34), "初島": (24, -14), "前島(土庄町)": (22, -52), "横浦島": (-150, -30), "神島": (30, -66), "直島": (-150, 60), "伊吹島": (-90, -56)}
for i, r in m.iterrows():
    if r["name"] in OFF and i < 20:
        axs[0].annotate(f"{i + 1} 位 {r['name'].split('(')[0]} {r.dA:,.0f}", (r.lon, r.lat), xytext=OFF[r["name"]], textcoords="offset points", fontsize=17, zorder=5, arrowprops=dict(arrowstyle="-", color="white", lw=1), bbox=dict(fc="#101820", ec="none", alpha=.75, pad=2))
fig.text(.02, .92, "円が大きい島ほど混み合う (島の広さで割った人口、人/km²)", fontsize=28)
fig.text(.02, .02, CR + "  伊豆諸島の南と日本海の北の島は枠の外", fontsize=12, color="#b9c6d2"); fig.savefig(OUT / "map.png"); plt.close(fig)

# 昔
h = pd.read_csv(H.parent / "research/past.csv"); h["d"] = h["pop"] / h.area_km2
S = [("端島", 1960), ("高島町 (高島と端島など)", 1960), ("篠島", 1960), ("伊吹島", 1950), ("日間賀島", 1960), ("湯島", 1950), ("保戸島", 1950), ("池島", 2001), ("日間賀島", 2020), ("篠島", 2020)]
d = pd.DataFrame([h[(h.island == a) & (h.year == b)].iloc[0] for a, b in S]).sort_values("d")
fig, a = plt.subplots(figsize=(16, 9), dpi=100)
a.barh([f"{r.island.replace(' (高島と端島など)', '')} {r.year} 年" for r in d.itertuples()], d.d, color=["#ff7a66" if n.startswith(("端島", "高島", "池島")) else ("#4fb3ff" if y == 2020 else "#8fa3b5") for n, y in zip(d.island, d.year)], height=.7)
for i, r in enumerate(d.itertuples()): a.text(r.d + 900, i, f"{r.d:,.0f}  ({r.pop if False else int(d['pop'].iloc[i]):,} 人)", va="center", fontsize=18)
a.set_xlim(0, 100000); a.set_xticks([]); bare(a)
a.text(.98, .32, "赤: 炭鉱の島\n灰: 漁業が中心の島、昔\n青: いまの 1 位と 2 位", transform=a.transAxes, ha="right", fontsize=20, linespacing=1.6)
fig.suptitle("昔の島は、いまの 1 位よりずっと混み合っていた (人/km²)", x=.02, ha="left", fontsize=30)
fig.text(.02, .015, "人口: 国勢調査 (1950、1960、2020 年)、端島は専修大学の論文、池島は長崎市の資料  広さ: 1960 年国勢調査、国土交通省の離島一覧ほか", fontsize=13, color="#b9c6d2")
fig.tight_layout(rect=(0, .04, 1, .94)); fig.savefig(OUT / "past.png")
for f in OUT.glob("*.png"): print(f.name, f.stat().st_size)
