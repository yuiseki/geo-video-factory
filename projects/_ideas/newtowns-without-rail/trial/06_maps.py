"""全国の地図 (national.png) と、1992 年の答申の図といまの写真を並べた図 (plan_vs_now.png) を描く。

  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/newtowns-without-rail/trial/06_maps.py
先に 02_distance.py と 07_wider.py を流す。答申の図は国土交通省の PDF (tetudo/content/001420211.pdf) を
tmp/.cache/newtowns-without-rail/docs/ に置き、pdftoppm -r 200 で hi211-1.png にした物。
計画の線は自分では引かず、答申の図をそのまま並べる (図は略図で、線の位置は正確ではない)。
"""
import importlib.util, math, sys
from pathlib import Path
import geopandas as gpd, matplotlib, numpy as np, pandas as pd
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
plt.rcParams["font.family"] = "Noto Sans CJK JP"
H = Path(__file__).resolve().parent; ROOT = H.parents[3]; C = ROOT / "tmp/.cache/newtowns-without-rail"
N = ROOT / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8"
T = pd.read_csv(H.parent / "research/towns.csv"); rail = gpd.read_file(N / "N02-25_RailroadSection.geojson").to_crs(4326)
A = {40, 42, 41}; BC = {14, 38, 28, 37}
W = pd.read_csv(H.parent / "research/wider.csv"); W = W[W.no == 1445].iloc[0]  # 100 ha 以上まで広げた時に足す洛西
no = T[T.in_or_500m.isna()]
fig, (a, b) = plt.subplots(1, 2, figsize=(22, 14), gridspec_kw=dict(width_ratios=[1.5, 1]))
rail.plot(ax=a, color="#c9c9c9", lw=.5); a.set_xlim(129.5, 145.8); a.set_ylim(31, 44.2); a.set_aspect(1.22); a.axis("off")
def col(i): return "#d62728" if i in A else "#ff9f1c" if i in BC else "#1f5fa8"
y = T[T.in_or_500m.notna()]; a.scatter(y.lon, y.lat, s=45, c="#8a8a8a", ec="white", zorder=3)
s = no[~no.id.isin(A | BC)]; a.scatter(s.lon, s.lat, s=110, c="#1f5fa8", ec="white", zorder=4)
s = T[T.id.isin(A)]; a.scatter(s.lon, s.lat, s=190, c="#d62728", ec="white", zorder=6)
s = T[T.id.isin(BC)]; a.scatter(s.lon, s.lat, s=150, c="#ff9f1c", ec="white", zorder=5)
a.scatter(W.lon, W.lat, s=230, c="#d62728", ec="black", lw=2, marker="D", zorder=7); a.annotate("洛西", (W.lon, W.lat), (W.lon - .2, W.lat + 1.5), fontsize=18, ha="center", arrowprops=dict(arrowstyle="-", lw=1.5))
a.annotate("桃花台・高蔵寺・志段味", (137, 35.3), (138.9, 32.9), fontsize=18, ha="center", arrowprops=dict(arrowstyle="-", lw=1.5))
a.set_title("国の一覧に載る 300 ha 以上のニュータウン 64", fontsize=24)
for i, (c, t) in enumerate([("#8a8a8a", "街の中か端から 500 m 以内に駅がある"), ("#1f5fa8", "駅が無い。鉄道の予定は、調べた範囲で見つからなかった"), ("#d62728", "鉄道の予定を公的な資料で確かめたが、街を通る鉄道はいま無い"), ("#ff9f1c", "検討どまり、鉄道と書いた原文が無い、二次資料だけ、のどれか")]):
    a.scatter(130, 43.6 - i * .5, s=150, c=c); a.text(130.3, 43.6 - i * .5, t, va="center", fontsize=16)
a.scatter(130, 41.6, s=150, c="#d62728", ec="black", lw=2, marker="D"); a.text(130.3, 41.6, "100 ha 以上まで広げた時に足した街 (赤と同じ条件)", va="center", fontsize=16)
q = T[T.in_or_500m.isna() | T.id.isin(A | BC)]; q = pd.concat([q, pd.DataFrame([dict(id=41, name="洛西ニュータウン (おおよそ)", km=W.km, station=W.station)])]).sort_values("km")
b.barh(q.name, q.km, color=[col(i) for i in q.id])
for k, (v, p) in enumerate(zip(q.km, q.station)): b.text(v + .1, k, f"{v:.1f} km  {p.split(' (')[0]}", va="center", fontsize=14)
b.set_xlim(0, 16); b.tick_params(axis="y", labelsize=14); b.set_xticks([]); [z.set_visible(False) for z in b.spines.values()]
b.set_title("街の中心からいちばん近い駅まで (直線)", fontsize=20)
fig.text(.01, .01, "出典: 国土交通省「主な大規模ニュータウン」、2020 年国勢調査、国土数値情報 鉄道データ (2025 年) を加工", fontsize=14)
fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(H / "out/national.png", dpi=80); plt.close()

src = (H / "05_airphotos.py").read_text().split("for PP, name in")[0]; g = {"__file__": str(H / "05_airphotos.py")}; exec(src, g)
z, x0, y0, nx, ny = 13, 7208, 3229, 7, 5
xy = g["xy"]; cx, cy = xy(136.915, 35.32, z); x0, y0 = int(cx), int(cy)
im = Image.new("RGB", (256 * nx, 256 * ny))
for i in range(nx):
    for j in range(ny): im.paste(g["tile"](z, x0 + i, y0 + j), (256 * i, 256 * j))
fig, (p, a) = plt.subplots(1, 2, figsize=(26, 11), gridspec_kw=dict(width_ratios=[1.1, 1.4]))
m = Image.open(C / "docs/hi211-1.png"); w, h = m.size; p.imshow(m.crop((int(w * .44), 0, int(w * .84), int(h * .42)))); p.axis("off"); p.set_title("1992 年の答申の図 (国土交通省。略図)", fontsize=22)
a.imshow(im, extent=(0, nx, ny, 0)); a.set_xlim(0, nx); a.set_ylim(ny, 0); a.axis("off"); a.set_title("いまの線路と 3 つの街", fontsize=22)
def pl(q, **k):
    for r in getattr(q, "geoms", [q]):
        r = getattr(r, "exterior", r); c = np.array([xy(*v[:2], z) for v in r.coords]); a.plot(c[:, 0] - x0, c[:, 1] - y0, **k)
bx = g["box"](g["lon"](x0, z), g["lat"](y0 + ny, z), g["lon"](x0 + nx, z), g["lat"](y0, z))
for q in rail.geometry[rail.intersects(bx)]: pl(q, color="#ff4040", lw=2)
for r in g["town"][g["town"].name.str.contains("桃花台|高蔵寺|志段味")].itertuples():
    pl(r.geometry, color="#ffe14d", lw=3); c = r.geometry.centroid; u, v = xy(c.x, c.y, z); a.text(u - x0, v - y0, r.name.replace("ヒューマンサイエンスタウン", ""), color="white", fontsize=18, ha="center", bbox=dict(fc="black", alpha=.7, lw=0))
for r in g["sta"][g["sta"].N02_005.isin(["小牧", "高蔵寺", "小幡緑地", "大曽根"]) & g["sta"].intersects(bx)].drop_duplicates("N02_005").itertuples():
    c = r.geometry.centroid; u, v = xy(c.x, c.y, z); a.scatter(u - x0, v - y0, c="white", s=90, zorder=9); a.text(u - x0 + .07, v - y0, r.N02_005 + "駅", color="white", fontsize=16, bbox=dict(fc="#b00000", alpha=.8, lw=0))
fig.text(.01, .01, "写真: 地理院タイル (国土地理院。Landsat8画像 (GSI,TSIC,GEO Grid/AIST))。黄 = 街の区域、赤 = 営業中の線路 (国土数値情報 2025 年。小幡緑地まではガイドウェイバス)", fontsize=16)
fig.tight_layout(rect=(0, .03, 1, .96)); fig.savefig(H / "out/plan_vs_now.png", dpi=48)
