"""確認用の地図を trial/out/ に出す (japan.png、overlap.png、kiso.png、saga.png、hiroshima.png、dazaifu.png)。推定の線は点線。
  python3 projects/_ideas/ancient-straight-roads/trial/05_maps.py <jp-admin-2026-09 の prefectures.parquet>   (02〜04 のあと。systemd-run で囲む)
"""
import sys, pickle, numpy as np, pandas as pd, geopandas as gpd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt; from matplotlib import font_manager as fm
fm.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"); plt.rcParams["font.family"] = "Noto Sans CJK JP"
P = "projects/_ideas/ancient-straight-roads/"; O = P + "trial/out/"; L = pickle.load(open("tmp/.cache/ancient-straight-roads/lines.pkl", "rb"))
pref = gpd.read_parquet(sys.argv[1]); simp = pref.set_geometry(pref.geometry.simplify(0.003)); s = pd.read_csv(P + "research/stations.csv")
COL = {"高速道路": "#1f78b4", "江戸の街道": "#d9820f", "国道1〜58号": "#8a8a8a", "新幹線": "#2a9d5c", "在来線": "#555555"}; RED = "#c1121f"
CR = "駅の点: 『延喜式』の駅名と、研究で使われる比定地の大字の中心 (推定)。道路: © OpenStreetMap contributors。江戸の街道: 江戸主要街道データセット (CODH)。県の形: jp-admin-2026-09"
def routes(ax, lw, C=False):
    for r, g in s[s.道筋.notna()].groupby("道筋", sort=False):
        g = g.sort_values("順"); g = g if C else g[g.確かさ != "C"]; ax.plot(g.経度, g.緯度, color=RED, lw=lw, ls=(0, (3, 1.5)), zorder=6)
def dots(ax, sz):
    for k, m, c in (("A", "s", RED), ("B", "o", RED), ("C", "o", "white")):
        g = s[s.確かさ == k]; ax.scatter(g.経度, g.緯度, s=sz, marker=m, c=c, edgecolors=RED if k == "C" else "white", linewidths=.8, zorder=7)
def pts(ax, k, b, sz):
    q = L[k]; q = q[(q[:, 0] > b[0]) & (q[:, 0] < b[1]) & (q[:, 1] > b[2]) & (q[:, 1] < b[3])]; ax.scatter(q[:, 0], q[:, 1], s=sz, c=COL[k], linewidths=0, zorder=4, rasterized=True)
def fin(fig, ax, b, title, f, cr=CR, dpi=110):
    ax.set_xlim(b[0], b[1]); ax.set_ylim(b[2], b[3]); ax.set_aspect(1 / np.cos(np.radians((b[2] + b[3]) / 2))); ax.set_axis_off(); ax.set_title(title, fontsize=19)
    fig.text(.5, .02, cr, fontsize=8, ha="center", color="#444"); fig.savefig(O + f, bbox_inches="tight", dpi=dpi, facecolor="white"); plt.close(fig)
def leg(ax, ks, loc="lower right"):
    ax.plot([], [], color=RED, ls=(0, (3, 1.5)), lw=2.5, label="古代の駅を順に結んだ線 (推定。道の形ではない)")
    for k in ks: ax.plot([], [], color=COL[k], lw=3, label=k)
    ax.legend(loc=loc, fontsize=13, framealpha=.95)
b = (129.3, 142.2, 31.0, 41.0); fig, ax = plt.subplots(figsize=(15, 14)); simp.plot(ax=ax, color="#eef0ea", edgecolor="#cfd3c9", lw=.4)
pts(ax, "高速道路", b, .5); routes(ax, 2.2); dots(ax, 26); leg(ax, ["高速道路"]); fin(fig, ax, b, "『延喜式』の駅 402 のうち、場所を推定できる 325 の駅と、いまの高速道路", "japan.png", dpi=85)
for f, t, b, ks in (("kiso.png", "中津川から松本: 古代の道と高速道路は伊那谷、江戸の中山道は木曽谷", (137.3, 138.35, 35.38, 36.35), ["高速道路", "江戸の街道"]), ("saga.png", "佐賀平野: 古代の道と高速道路は山のふもと、江戸の長崎街道は平野の中", (129.98, 130.62, 33.13, 33.47), ["高速道路", "江戸の街道"]),
                   ("hiroshima.png", "広島: 古代の道は、海だった町の中心をよけて北の谷へ回る (推定)", (132.1, 132.62, 34.18, 34.52), ["高速道路", "江戸の街道"]), ("dazaifu.png", "北九州から福岡: 古代の大路は海ぞいを回る (推定)", (130.3, 131.02, 33.45, 33.98), ["高速道路", "江戸の街道"])):
    fig, ax = plt.subplots(figsize=(13, 11)); pref.clip((b[0] - .1, b[2] - .1, b[1] + .1, b[3] + .1)).plot(ax=ax, color="#eef0ea", edgecolor="#b9beb2", lw=.7)
    for k in ks: pts(ax, k, b, 5)
    routes(ax, 2.4); dots(ax, 80)
    for r in s[(s.経度.between(b[0], b[1])) & (s.緯度.between(b[2], b[3]))].drop_duplicates(["国", "駅"]).itertuples(): ax.annotate(r.駅, (r.経度, r.緯度), xytext=(7, 7), textcoords="offset points", fontsize=14, weight="bold", zorder=9, bbox=dict(fc="white", ec="none", alpha=.75, pad=1))
    leg(ax, ks, {"kiso.png": "upper left", "dazaifu.png": "lower right"}.get(f, "lower left")); fin(fig, ax, b, t, f, dpi=80)
T = pd.read_csv(P + "research/overlap.csv"); fig, axs = plt.subplots(1, 2, figsize=(15, 6.5)); K = ["江戸の街道", "国道1〜58号", "新幹線", "在来線", "高速道路"]
a = T[T.組 == "A+B"].set_index("相手").loc[K[::-1]]; ax = axs[0]; y = np.arange(5); ax.barh(y, a["2km以内%"], color=[COL[k] for k in a.index], height=.6); ax.scatter(a["2km基準%"], y, marker="|", s=900, c="black", lw=3, zorder=3)
for i, r in enumerate(a.itertuples()): ax.text(a["2km以内%"].iloc[i] + 1, i, f"{a['2km以内%'].iloc[i]:.0f}%  偶然の {a['2km倍率'].iloc[i]:.1f} 倍", va="center", fontsize=13)
ax.set_yticks(y, a.index, fontsize=14); ax.set_xlim(0, 85); ax.set_title("古代の駅 304 のうち、2 km 以内にある割合\n(黒い線は、近くの人が住む場所の平均)", fontsize=14)
q = pd.read_csv(P + "research/distances.csv"); q = q[(q.確かさ != "C") & q.道筋.notna() & (q.江戸の街道km > 3)]; ax = axs[1]; K = K[1:]
v = [(q[k + "km"] <= 2).mean() * 100 for k in K[::-1]]; ax.barh(range(4), v, color=[COL[k] for k in K[::-1]], height=.6); [ax.text(x + 1, i, f"{x:.0f}%", va="center", fontsize=13) for i, x in enumerate(v)]
ax.set_yticks(range(4), K[::-1], fontsize=14); ax.set_xlim(0, 85); ax.set_title(f"そのうち、江戸の街道から 3 km より遠い {len(q)} 駅だけだと\n(幹線の駅。結果を見たあとに足した確認)", fontsize=14)
for ax in axs: ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(rect=(0, .04, 1, 1)); fig.text(.5, .01, CR, fontsize=7.5, ha="center"); fig.savefig(O + "overlap.png", dpi=90); plt.close(fig)
