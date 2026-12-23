"""確認用の図。地図の線は 2020 年国勢調査の境 (e-Stat、CC BY 4.0) だけを使う。03 の後に、同じ上限で走らせる。"""
import csv

import duckdb
import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import shapely

import geo

plt.rcParams["font.family"] = "Noto Sans CJK JP"
plt.rcParams["font.size"] = 20
BG, LAND, LINE, HOT, OLD, NEW = "#eef3f6", "#ffffff", "#7a8894", "#d9480f", "#4c78a8", "#e8a33d"
SRC = "出典: 2020年国勢調査 (e-Stat) を加工して作成"
m = gpd.read_file(geo.CACHE / "moved_estat.gpkg").set_index("name")
f = geo.published() / "jp-admin-2026-09/data/prefectures.parquet"
r = duckdb.sql(f"select pref, geometry from '{f}'").fetchall()
P = gpd.GeoDataFrame({"pref": [x[0] for x in r]}, geometry=shapely.from_wkb([bytes(x[1]) for x in r]), crs=4612).to_crs(geo.AEA).set_index("pref")


def clean(g, eps=60):
    """小地域をつなげた時に残った細い隙間を消す。"""
    g = shapely.simplify(g, 20).buffer(eps).buffer(-eps)
    ps = [p for p in getattr(g, "geoms", [g]) if p.area > 1e6]
    return shapely.union_all([shapely.Polygon(p.exterior, [i for i in p.interiors if shapely.Polygon(i).area > 5e6]) for p in ps])


P["geometry"] = P.geometry.map(clean)
m["geometry"] = m.geometry.map(clean)


def save(fig, name):
    fig.savefig(geo.OUT / name, dpi=100, facecolor=BG)
    plt.close(fig)


def base(ax, box=None, hide=True):
    P.plot(ax=ax, color=LAND, edgecolor=LINE, lw=1.0)
    ax.set_facecolor(BG)
    ax.set_aspect("equal")
    if box:
        ax.set_xlim(box[0], box[2])
        ax.set_ylim(box[1], box[3])
    ax.set_xticks([]), ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)


def box_of(gs, pad, ratio):
    b = gpd.GeoSeries(gs, crs=geo.AEA).total_bounds
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    h = max(b[3] - b[1], (b[2] - b[0]) / ratio) * (1 + pad)
    return cx - h * ratio / 2, cy - h / 2, cx + h * ratio / 2, cy + h / 2


def label(ax, g, t, dy=0, dx=0, c="#222", size=22):
    p = g.representative_point()
    ax.annotate(t, (p.x + dx, p.y + dy), ha="center", va="center", fontsize=size, color=c, weight="bold",
                path_effects=[matplotlib.patheffects.withStroke(linewidth=5, foreground="white")])


import matplotlib.patheffects  # noqa: E402

# 1 全国
fig = plt.figure(figsize=(19.2, 10.8))
ax = fig.add_axes([0, 0, 1, 0.9])
c = {n: g.centroid for n, g in m.geometry.items()}
base(ax, (-330000, -230000, 480000, 190000))
T = [("石井村", "石井村\n岡山県から兵庫県", 0, 62e3), ("樫田村", "樫田村\n京都府から大阪府", 45e3, -75e3), ("石徹白村", "石徹白村\n福井県から岐阜県", -55e3, 75e3),
     ("山口村", "神坂村と山口村\n長野県から岐阜県", 10e3, -80e3), ("菱村", "菱村\n栃木県から群馬県", -40e3, 75e3),
     ("榑橋村 (のちの大泉村の形)", "元狭山村、榑橋村、保谷村\n埼玉県から東京都", 125e3, -150e3), ("多摩の3郡 91町村", "多摩の3つの郡、91の町村\n神奈川県から東京都", -75e3, -140e3),
     ("十余島村", "十余島村\n千葉県から茨城県", 70e3, 60e3)]
m[m.tag == "A"].plot(ax=ax, color=HOT, edgecolor=HOT, lw=2)
for n, g in m[m.tag == "A"].geometry.items():
    ax.plot(c[n].x, c[n].y, "o", ms=12, mfc="none", mec=HOT, mew=3)
for n, t, dx, dy in T:
    ax.annotate(t, (c[n].x, c[n].y), (c[n].x + dx, c[n].y + dy), ha="center", va="center", fontsize=21, weight="bold",
                arrowprops=dict(arrowstyle="-", color="#333", lw=1.5), bbox=dict(fc="white", ec="#999", boxstyle="round,pad=0.35"))
fig.text(0.5, 0.945, "まるごと別の県へ移った町と村は、1889年4月より後で101", ha="center", va="center", fontsize=36, weight="bold")
fig.text(0.99, 0.012, SRC, ha="right", fontsize=15)
save(fig, "01_japan.png")

# 2 年の図
R = list(csv.DictReader(open(geo.OUT.parent / "moves.csv")))
by = {}
for x in R:
    if x["札"] == "A":
        by.setdefault(int(x["移った日"][:4]), []).append(x["町村"])
fig, ax = plt.subplots(figsize=(19.2, 10.8))
fig.subplots_adjust(0.04, 0.12, 0.97, 0.86)
UP = {1891: 8, 1893: 0, 1896: 22, 1899: 36, 1907: 8, 1958: 26, 1959: 12, 2005: 8}
for y, v in by.items():
    ax.bar(y, len(v), width=1.0, color=HOT)
    t = f"{y}年 多摩の91町村" if y == 1893 else f"{y}年 " + "、".join(v)
    if y == 1893:
        ax.text(y + 1.5, 86, t, fontsize=28, weight="bold", va="center")
    else:
        ha = "right" if y == 1891 else "left"
        ax.annotate(t, (y, len(v)), (y + (0.8 if y != 1891 else -0.8), len(v) + UP[y]), fontsize=22, weight="bold", ha=ha, va="center",
                    arrowprops=dict(arrowstyle="-", color="#777"))
ax.set_xlim(1876, 2028), ax.set_ylim(0, 98)
ax.set_facecolor(BG)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.set_ylabel("県を移った町村の数")
fig.text(0.5, 0.93, "101のうち91は、1893年4月1日の1日で移った", ha="center", va="center", fontsize=36, weight="bold")
fig.text(0.99, 0.015, "出典: 明治の法律、昭和55年国勢調査 付表4、総務省", ha="right", fontsize=15)
save(fig, "02_years.png")

# 3 多摩の前と後
tama = m.geometry["多摩の3郡 91町村"]
tk, kn = P.geometry["東京都"], P.geometry["神奈川県"]
fig, axs = plt.subplots(1, 2, figsize=(19.2, 10.8))
fig.subplots_adjust(0.01, 0.05, 0.99, 0.86, 0.02)
b = gpd.GeoSeries([tama, kn], crs=geo.AEA).total_bounds
bx = (b[0] - 5000, b[1] - 4000, b[2] + 32000, b[3] + 6000)
for ax, t, a, k, pa, pk in ((axs[0], "多摩が神奈川県のままなら", tk.difference(tama.buffer(40)), kn.union(tama.buffer(40)), "960万人", "1368万人"),
                            (axs[1], "いま", tk, kn, "1405万人", "924万人")):
    base(ax, bx)
    gpd.GeoSeries([k], crs=geo.AEA).plot(ax=ax, color=OLD, edgecolor="white", lw=1)
    gpd.GeoSeries([a], crs=geo.AEA).plot(ax=ax, color=NEW, edgecolor="white", lw=1)
    gpd.GeoSeries([tama], crs=geo.AEA).boundary.plot(ax=ax, color="#222", lw=1.2)
    ax.set_xlim(bx[0], bx[2]), ax.set_ylim(bx[1], bx[3])
    ax.set_title(t, fontsize=30, weight="bold")
    label(ax, kn, f"神奈川県\n{pk}", dy=-8000, size=28)
    p = tk.difference(tama)
    ax.annotate(f"東京都\n{pa}", (bx[2] - 14000, bx[3] - 9000), ha="center", va="center", fontsize=28, weight="bold", color="#8a5200",
                path_effects=[matplotlib.patheffects.withStroke(linewidth=5, foreground="white")])
fig.text(0.5, 0.955, "多摩が移らなかったら、いちばん人が多いのは神奈川県", ha="center", va="center", fontsize=36, weight="bold")
fig.text(0.99, 0.012, SRC + "。2020年の人口の足し引き", ha="right", fontsize=15)
save(fig, "03_tama.png")

# 4 神坂、山口、馬籠
f = geo.published() / "estat-boundary-2020/data/parquet/r2ka21.parquet"
r = duckdb.sql(f"select S_NAME, geometry from '{f}' where CITY_NAME='中津川市' and S_NAME in ('神坂','馬籠','山口') and HCODE='8101'").fetchall()
S = gpd.GeoSeries({a: shapely.from_wkb(bytes(b)) for a, b in r}, crs=4612).to_crs(geo.AEA)
gifu, nagano = P.geometry["岐阜県"], P.geometry["長野県"]
fig, axs = plt.subplots(1, 3, figsize=(19.2, 10.8))
fig.subplots_adjust(0.01, 0.05, 0.99, 0.84, 0.02)
bx = box_of(list(S), 0.35, 0.72)
for ax, t, inn in ((axs[0], "1958年10月13日まで", ["神坂", "馬籠", "山口"]), (axs[1], "1958年10月15日から", ["馬籠", "山口"]), (axs[2], "2005年2月13日から", [])):
    base(ax, bx)
    part = shapely.union_all([S[x].buffer(60) for x in inn]) if inn else shapely.Polygon()
    gpd.GeoSeries([gifu.difference(part)], crs=geo.AEA).plot(ax=ax, color="#f6d9a8", edgecolor="none")
    gpd.GeoSeries([nagano.union(part)], crs=geo.AEA).plot(ax=ax, color="#bcd3e8", edgecolor="none")
    S.boundary.plot(ax=ax, color="#555", lw=1.2)
    gpd.GeoSeries([nagano.union(part)], crs=geo.AEA).boundary.plot(ax=ax, color="#c1121f", lw=4)
    ax.set_xlim(bx[0], bx[2]), ax.set_ylim(bx[1], bx[3])
    ax.set_title(t, fontsize=26, weight="bold")
    for n, s in S.items():
        label(ax, s, {"神坂": "湯舟沢"}.get(n, n), size=24)
    ax.text(bx[0] + 700, bx[1] + 700, "岐阜県", fontsize=26, weight="bold", color="#8a5200")
    ax.text(bx[2] - 700, bx[3] - 1200, "長野県", fontsize=26, weight="bold", color="#1f4e79", ha="right")
fig.text(0.5, 0.94, "馬籠は、隣の湯舟沢より47年おくれて岐阜県へ移った", ha="center", va="center", fontsize=36, weight="bold")
fig.text(0.99, 0.012, SRC + "。赤い線が県境", ha="right", fontsize=15)
save(fig, "04_magome.png")

# 5 菱と矢場川
h, y = m.geometry["菱村"], m.geometry["矢場川村の東部"]
gu, to = P.geometry["群馬県"], P.geometry["栃木県"]
fig, axs = plt.subplots(1, 2, figsize=(19.2, 10.8))
fig.subplots_adjust(0.01, 0.05, 0.99, 0.86, 0.02)
bx = box_of([h, y], 0.12, 1.0)
for ax, t, g0, t0 in ((axs[0], "1958年まで", gu.difference(h.buffer(40)).union(y.buffer(40)), to.union(h.buffer(40)).difference(y.buffer(40))), (axs[1], "1960年7月から", gu, to)):
    base(ax, bx)
    gpd.GeoSeries([g0], crs=geo.AEA).plot(ax=ax, color="#cfe5cf", edgecolor="none")
    gpd.GeoSeries([t0], crs=geo.AEA).plot(ax=ax, color="#ead2e4", edgecolor="none")
    gpd.GeoSeries([h, y], crs=geo.AEA).plot(ax=ax, color=HOT, alpha=0.55)
    gpd.GeoSeries([g0], crs=geo.AEA).boundary.plot(ax=ax, color="#c1121f", lw=4)
    ax.set_xlim(bx[0], bx[2]), ax.set_ylim(bx[1], bx[3])
    ax.set_title(t, fontsize=28, weight="bold")
    label(ax, h, "菱", size=28), label(ax, y, "矢場川の東部", dy=-3300, size=24)
    ax.text(bx[0] + 800, bx[1] + 1000, "群馬県", fontsize=28, weight="bold", color="#2f6b2f")
    ax.text(bx[2] - 800, bx[3] - 1600, "栃木県", fontsize=28, weight="bold", color="#7b2d6b", ha="right")
fig.text(0.5, 0.945, "栃木県の菱は群馬県へ、群馬県の矢場川の東部は栃木県へ", ha="center", va="center", fontsize=36, weight="bold")
fig.text(0.99, 0.012, SRC + "。赤い線が県境", ha="right", fontsize=15)
save(fig, "05_kiryu_ashikaga.png")

# 6 移った時の人と、2020 年の人
D = [("樫田村", 889), ("元狭山村", 2130), ("石徹白村", 1297), ("神坂村", 1432), ("菱村", 5724), ("山口村", 2040)]
fig, ax = plt.subplots(figsize=(19.2, 10.8))
fig.subplots_adjust(0.05, 0.12, 0.98, 0.84)
for i, (n, a) in enumerate(D):
    b = int(m.people[n])
    ax.bar(i - 0.2, a, 0.38, color="#9aa7b1")
    ax.bar(i + 0.2, b, 0.38, color=HOT)
    ax.text(i - 0.2, a + 80, f"{a}人", ha="center", fontsize=22), ax.text(i + 0.2, b + 80, f"{b}人", ha="center", fontsize=22, weight="bold")
ax.set_xticks(range(6), [f"{n}\n{'2005' if n == '山口村' else '1959' if n == '菱村' else '1958'}年" for n, _ in D], fontsize=24)
ax.set_facecolor(BG)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.text(0.5, 0.93, "戦後に県を移った6つの村で、いま人が増えているのは2つ", ha="center", va="center", fontsize=36, weight="bold")
fig.text(0.98, 0.87, "灰色は移った人 (直前の国勢調査)、赤は2020年", ha="right", fontsize=22)
fig.text(0.99, 0.012, "出典: 昭和55年国勢調査 付表4、2000年と2020年の国勢調査", ha="right", fontsize=15)
save(fig, "06_then_now.png")
