"""確認用の地図 (01、02 のあとで流す)。
出力: trial/out/all-pairs.png (355 の名前を線で結ぶ)、trial/out/six-cases.png (代表の 6 組)、
      trial/out/provinces.png (旧国名の付く 560 駅)
"""
from pathlib import Path
import geopandas as gpd, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from scipy.sparse.csgraph import minimum_spanning_tree

ROOT = Path(__file__).resolve().parents[4]; C = ROOT / "tmp/.cache/same-name-far-stations"
HERE = Path(__file__).resolve().parents[1]; OUT = HERE / "trial/out"
plt.rcParams["font.family"] = "Noto Sans CJK JP"
CRS = "+proj=lcc +lat_1=33 +lat_2=43 +lat_0=37 +lon_0=136.5 +ellps=GRS80"
BG, LAND, EDGE = "#0f1722", "#26364a", "#3d5068"
CREDIT = "国土数値情報（鉄道 2025年度）を加工"

m = gpd.read_parquet(ROOT / "tmp/.cache/lost-rail-cities/muni.parquet")[["pref", "geometry"]].to_crs(CRS)
pref = m.assign(geometry=m.buffer(0)).dissolve("pref"); pref["geometry"] = pref.buffer(150).buffer(-150).simplify(250).buffer(0)
st = pd.read_parquet(C / "stations_read.parquet")
g = gpd.GeoDataFrame(st, geometry=gpd.points_from_xy(st.lon, st.lat), crs=4326).to_crs(CRS)
g["x"], g["y"] = g.geometry.x, g.geometry.y


def base(ax, ext):
    pref.plot(ax=ax, color=LAND, edgecolor=EDGE, lw=.5)
    ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_axis_off(); ax.set_facecolor(BG)


JP = (-950e3, 800e3, -760e3, 1010e3)
NAHA = g[(g.pref == "沖縄県")]

# 全国
p = pd.read_parquet(C / "pairs.parquet"); far = p.groupby("name").km.max(); names = far[far >= 10].index
fig = plt.figure(figsize=(16, 19.6), facecolor=BG); ax = fig.add_axes([0, 0, 1, 1]); base(ax, (-1080e3, 800e3, -1290e3, 1010e3))
for n in names:
    q = g[g.name == n]; xy = q[["x", "y"]].values
    D = np.hypot(*(xy[:, None] - xy[None]).transpose(2, 0, 1)); T = minimum_spanning_tree(D).tocoo()
    for i, j in zip(T.row, T.col): ax.plot(*zip(xy[i], xy[j]), color="#ffb454", lw=.7, alpha=.38)
q = g[g.name.isin(names)]; ax.scatter(q.x, q.y, s=9, color="#fff3d6", zorder=5, lw=0)
ax.text(.03, .96, f"同じ名前で10km以上離れている駅名  {len(names)}", transform=ax.transAxes, color="w", fontsize=34, weight="bold", va="top")
ax.text(.03, .915, "線は、同じ名前の駅を近い順に結んだもの", transform=ax.transAxes, color="#b8c4d2", fontsize=20, va="top")
ax.text(.98, .02, CREDIT, transform=ax.transAxes, color="#b8c4d2", fontsize=14, ha="right")
fig.savefig(OUT / "all-pairs.png", dpi=110, facecolor=BG); plt.close(fig)

# 旧国名
v = pd.read_csv(HERE / "research/provinces.csv"); v = v[~v.略した国名]
q = g.merge(v[["駅名", "国", "外した名の駅が今ある"]], left_on="name", right_on="駅名")
fig = plt.figure(figsize=(16, 16.2), facecolor=BG); ax = fig.add_axes([0, 0, 1, 1]); base(ax, JP)
ax.scatter(q.x, q.y, s=26, color="#7fd1c7", lw=0, zorder=5)
for k, c in (("伊予", "#ffb454"), ("紀伊", "#ff7a7a")):
    w = q[q.国 == k]; ax.scatter(w.x, w.y, s=60, color=c, zorder=6, lw=0); ax.annotate(f"{k} {len(w)}駅", (w.x.mean(), w.y.mean() - 110e3), color=c, fontsize=24, weight="bold", ha="center")
ax.text(.03, .96, f"頭に昔の国の名が付く駅  {len(q)}", transform=ax.transAxes, color="w", fontsize=34, weight="bold", va="top")
ax.text(.98, .02, CREDIT, transform=ax.transAxes, color="#b8c4d2", fontsize=14, ha="right")
fig.savefig(OUT / "provinces.png", dpi=90, facecolor=BG); plt.close(fig)

# 代表の 6 組
rail = gpd.read_file(ROOT / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_RailroadSection.geojson").to_crs(CRS)
fig, axs = plt.subplots(2, 3, figsize=(21, 14.5), facecolor=BG); plt.subplots_adjust(0.01, .02, .99, .97, .03, .06)


def panel(ax, name, title, pad, lab, sub=None, local=False):
    q = g[g.name == name]; q = q[q.pref.isin(sub)] if sub else q
    cx, cy = (q.x.min() + q.x.max()) / 2, (q.y.min() + q.y.max()) / 2; r = max(np.ptp(q.x), np.ptp(q.y)) / 2 * pad
    base(ax, (cx - r, cx + r, cy - r * .95, cy + r * .95))
    if local: rail.cx[cx - r:cx + r, cy - r:cy + r].plot(ax=ax, color="#8fa3ba", lw=1.6)
    xy = q[["x", "y"]].values; D = np.hypot(*(xy[:, None] - xy[None]).transpose(2, 0, 1)); T = minimum_spanning_tree(D).tocoo()
    for i, j in zip(T.row, T.col): ax.plot(*zip(xy[i], xy[j]), color="#ffb454", lw=2.5, alpha=.8)
    ax.scatter(q.x, q.y, s=110, color="#fff3d6", zorder=5, lw=0)
    for t in q.itertuples():
        s, dx, dy = lab(t); ax.annotate(s, (t.x + dx * r, t.y + dy * r), color="w", fontsize=17, ha="center", va="center", zorder=6)
    ax.set_title(title, color="w", fontsize=23, weight="bold", loc="left")


yomi = {"新潟県": ("たかだ\n上越市", 0, .16), "神奈川県": ("たかた\n横浜市", .16, -.17), "奈良県": ("たかだ\n大和高田市", .17, -.15), "香川県": ("たかた\n高松市", .02, -.17), "福岡県": ("たかた\n筑前町", -.02, .17), "長崎県": ("こうだ\n長与町", -.02, -.17)}
panel(axs[0, 0], "高田", "高田は6駅、読みは3つ", 1.3, lambda t: yomi[t.pref])
panel(axs[0, 1], "白石", "白石 札幌の名は宮城の白石から来た", 1.25, lambda t: (f"{t.muni}", .16, .06 if "札幌市" in t.ops else -.06) if t.muni == "札幌市" else (t.muni, .17, 0) if t.pref != "熊本県" else (t.muni, 0, -.09))
panel(axs[0, 2], "御影", "御影 石の名が北海道へ", 1.25, lambda t: ("神戸市", 0, -.09) if t.pref == "兵庫県" else ("清水町", -.05, .1))
panel(axs[1, 0], "柏原", "柏原 3駅とも読みが違う", 1.7, lambda t: {"滋賀県": ("かしわばら\n米原市", 0, .17), "兵庫県": ("かいばら\n丹波市", 0, .17), "大阪府": ("かしわら\n柏原市", 0, -.17)}[t.pref])
panel(axs[1, 1], "尼崎", "尼崎 同じ市で2.0km", 2.2, lambda t: ("JR", .13, .1) if "西日本" in t.ops else ("阪神", -.16, .1), local=True)
panel(axs[1, 2], "高井田", "高井田 同じ大阪府で13.4km", 1.7, lambda t: ("Osaka Metro\n東大阪市", -.1, .17) if "大阪市" in t.ops else ("JR\n柏原市", .17, -.12), local=True)
fig.text(.985, .006, CREDIT, color="#b8c4d2", fontsize=14, ha="right")
fig.savefig(OUT / "six-cases.png", dpi=80, facecolor=BG)
