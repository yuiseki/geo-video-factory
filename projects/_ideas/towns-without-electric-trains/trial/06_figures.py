"""確認用の図 4 枚。全国の地図、街の順位、年ごとの広がり、割合 (県と会社、線の客の数)。

再現の手順: 05 のあとに、リポジトリの根で
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル>
出力: trial/out/*.png (1 枚 1 MB 以下)
"""
from pathlib import Path
import geopandas as gpd, matplotlib, numpy as np, pandas as pd
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
C = Path("tmp/.cache/towns-without-electric-trains"); H = Path(__file__).resolve().parents[1]; R = H / "research"; O = H / "trial/out"
fp = [f.fname for f in fm.fontManager.ttflist if "Noto Sans CJK JP" in f.name][:1]; plt.rcParams["font.family"] = "Noto Sans CJK JP"
BG, EL, NO, INK = "#f7f5ef", "#1f6fb2", "#e4572e", "#222222"; plt.rcParams.update({"figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG, "text.color": INK})
SRC = "国土数値情報 鉄道 (N02、国土交通省、CC BY 4.0)、© OpenStreetMap contributors、2025 年国勢調査"
s = gpd.read_parquet(C / "sections.parquet").set_crs(4326, allow_override=True).to_crs(3857); s["geometry"] = s.simplify(300)
g = gpd.read_parquet(C / "muni.parquet"); g["geometry"] = g.simplify(.003); g = g.to_crs(3857)
def base(ax, z=None):
    g.plot(ax=ax, color="#e6e2d6", linewidth=0)
    ax.set_xlim(14.36e6, 16.25e6); ax.set_ylim(3.58e6, 5.72e6); ax.set_axis_off(); ax.set_aspect("equal")
def save(f, n):
    f.savefig(O / n, dpi=110, bbox_inches="tight", pil_kwargs=dict(quantize=None) if False else {}); plt.close(f)
    from PIL import Image
    im = Image.open(O / n).convert("RGB").quantize(128); im.save(O / n, optimize=True); print(n, im.size, (O / n).stat().st_size // 1024, "KB")
top = pd.read_csv(R / "top20.csv")
# 1 全国の地図
f, ax = plt.subplots(figsize=(12, 13)); base(ax)
s[s.elec == 1].plot(ax=ax, color=EL, linewidth=.9); s[s.elec == 0].plot(ax=ax, color=NO, linewidth=.9)
OFF = {"徳島市": (60, -70), "鳥取市": (-40, 80), "帯広市": (30, -45), "釧路市": (35, 25), "北見市": (30, 45), "津山市": (-190, 50), "関市": (-150, 110), "高山市": (-120, 130), "真岡市": (90, -10), "阿南市": (75, -115)}
for i, r in top.head(10).iterrows():
    c = g[(g["name"] == r["name"]) & (g.pref == r.pref)].geometry.iloc[0].representative_point()
    ax.plot(c.x, c.y, "o", ms=8, mfc="white", mec=INK, mew=1.6); ax.annotate(f"{i + 1} {r['name']}", (c.x, c.y), xytext=OFF[r["name"]], textcoords="offset points", fontsize=15, weight="bold", arrowprops=dict(arrowstyle="-", color=INK, lw=.8))
ax.text(.02, .97, "電気が来ている線路と、来ていない線路", transform=ax.transAxes, fontsize=23, weight="bold", va="top")
ax.text(.02, .925, "青 = 電化 19,086 km (69 %)", transform=ax.transAxes, fontsize=16, color=EL, va="top", weight="bold"); ax.text(.02, .895, "橙 = 非電化 8,707 km (31 %)", transform=ax.transAxes, fontsize=16, color=NO, va="top", weight="bold")
ax.text(.02, .865, "白い丸 = 電化した駅が無い街の人口の上位 10", transform=ax.transAxes, fontsize=13, va="top"); ax.text(.99, .01, SRC, transform=ax.transAxes, fontsize=9, ha="right"); save(f, "map_electrified.png")
# 2 順位
f, ax = plt.subplots(figsize=(12, 9)); d = top.head(15)[::-1]
ax.barh(range(len(d)), d.pop2025 / 1e4, color=[NO if n in ("徳島市", "鳥取市") else "#c9a88f" for n in d["name"]])
for y, (n, p, v) in enumerate(zip(d["name"], d.pref, d.pop2025)): ax.text(v / 1e4 + .2, y, f"{v / 1e4:.1f} 万人", va="center", fontsize=13)
ax.set_yticks(range(len(d)), [f"{len(d) - i}  {n} ({p})" for i, (n, p) in enumerate(zip(d["name"], d.pref))], fontsize=14); ax.set_xticks([]); [ax.spines[k].set_visible(False) for k in ax.spines]; ax.tick_params(length=0)
ax.set_title("線路はあるのに、電化した駅が無い街 (濃い色は県庁のある市)", fontsize=19, weight="bold", loc="left"); f.text(.99, .02, SRC, ha="right", fontsize=9); save(f, "rank.png")
# 3 年ごとの広がり
p = gpd.read_parquet(C / "spread.parquet").set_crs(4326, allow_override=True).to_crs(3857); p["geometry"] = p.simplify(400)
Y = pd.read_csv(R / "electrified-by-year.csv").set_index(pd.read_csv(R / "electrified-by-year.csv").columns[0])["km"]
f, axs = plt.subplots(2, 3, figsize=(16, 12.4))
for ax, y in zip(axs.flat, (1945, 1960, 1970, 1980, 1993, 2020)):
    base(ax); p.plot(ax=ax, color="#b9b3a3", linewidth=.45); q = p[(p.elec == 1) & (p.year <= y)]; q.plot(ax=ax, color=EL, linewidth=1.3)
    ax.text(.03, .95, f"{y} 年", transform=ax.transAxes, fontsize=24, weight="bold", va="top"); ax.text(.03, .85, f"約 {round(Y[y], -2):,.0f} km", transform=ax.transAxes, fontsize=16, color=EL, va="top", weight="bold")
f.suptitle("もとの国鉄の在来線に、電車の架線が広がった順番 (いまも電化している区間だけ)", fontsize=20, weight="bold", y=.95)
f.text(.99, .05, SRC + "、区間の年はウィキペディア日本語版の各線の年表から", ha="right", fontsize=10); f.subplots_adjust(wspace=.02, hspace=.02, top=.92, bottom=.07); save(f, "spread.png")
# 4 客の数と電化
f, ax = plt.subplots(figsize=(13, 8.5))
D = [("予讃線 今治〜松山", 6133, 1), ("山陰線 米子〜出雲市", 5192, 1), ("予讃線 観音寺〜今治", 4977, 1), ("牟岐線 徳島〜阿南", 3844, 0), ("高徳線 高松〜徳島", 3744, 0), ("山陰線 鳥取〜米子", 3666, 0), ("津山線 津山〜岡山", 3280, 0), ("石勝・根室線 南千歳〜帯広", 2770, 0), ("根室線 帯広〜釧路", 1250, 0), ("日豊線 佐伯〜延岡", 992, 1), ("小野田線", 405, 1)][::-1]
ax.barh(range(len(D)), [d[1] for d in D], color=[EL if d[2] else NO for d in D])
for i, d in enumerate(D): ax.text(d[1] + 60, i, f"{d[1]:,} 人", va="center", fontsize=13)
ax.set_yticks(range(len(D)), [d[0] for d in D], fontsize=14); ax.set_xticks([]); [ax.spines[k].set_visible(False) for k in ax.spines]; ax.tick_params(length=0)
ax.set_title("客の数だけでは決まらない (1 日 1 km あたりの平均、青 = 電化、橙 = 非電化)", fontsize=18, weight="bold", loc="left")
f.text(.99, .02, "JR 四国 2024 年度、JR 西日本・JR 北海道・JR 九州 2025 年度の公表値", ha="right", fontsize=10); save(f, "density.png")
