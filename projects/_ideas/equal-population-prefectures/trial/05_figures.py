"""確認用の図。04 の後に実行する。出力: trial/out/*.png (1 枚 1 MB 以下)"""
import importlib

import geopandas as gpd
import matplotlib
import networkx as nx
import numpy as np
import pandas as pd
import shapely

matplotlib.use("Agg")
import matplotlib.pyplot as plt

m, d4 = importlib.import_module("03_analyse"), importlib.import_module("04_detail")
OUT = m.P / "trial/out"
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 20, "axes.spines.top": False, "axes.spines.right": False})
COL = ["#4C78A8", "#F2A541", "#6BAF6B", "#D9705E", "#B8A1D9", "#E8D25C", "#7CC4C4", "#C98BB0"]  # 隣どうしを別の色にする
CREDIT = "人口: 国勢調査 (2020 年の境への組み替えは 都道府県市区町村 uub.jp)　境: jp-admin-2026-09 (CC BY 4.0)"


def shapes(g, geo, D):
    f = gpd.GeoDataFrame({"d": np.asarray(D)}, geometry=geo, crs=g.crs).dissolve("d")
    # 境の線を簡単にした時にできる小さな穴をふさぐ (20 平方 km より小さい物だけ)
    fill = lambda q: shapely.Polygon(q.exterior, [r for r in q.interiors if shapely.Polygon(r).area > 2e7])
    f["geometry"] = [shapely.union_all([fill(q) for q in shapely.get_parts(x)]) for x in f.geometry]
    return f


def color(D, e):
    G = nx.Graph(); G.add_nodes_from(set(D)); G.add_edges_from((D[a], D[b]) for a, b in zip(e.a, e.b) if D[a] != D[b])
    return nx.greedy_color(G, "DSATUR")


def draw(ax, f, c, box, lw=.7, seams=None):
    f.plot(ax=ax, color=[COL[c[i] % len(COL)] for i in f.index], edgecolor="white", linewidth=lw)
    if seams is not None:
        seams.boundary.plot(ax=ax, color="#222222", linewidth=.8, linestyle=(0, (3, 2)))
    ax.set_xlim(box[0], box[1]); ax.set_ylim(box[2], box[3]); ax.set_aspect("equal"); ax.axis("off")


def main():
    g, plans = m.load()
    for q in plans:
        q["dev"], q["m"] = m.score(g, q)
    e = pd.read_csv(m.C / "edges.csv")
    geo = shapely.buffer(shapely.buffer(shapely.simplify(g.geometry.values, 150), 120), -100)
    P = {y: d4.pick(plans, y)["D"] for y in (1920, 2025)}
    F = {y: shapes(g, geo, P[y]) for y in P}
    Cc = {y: color(P[y], e) for y in P}
    real = shapes(g, geo, g.pref.values)
    J, okn, izu = (-760e3, 850e3, -560e3, 1080e3), (-1000e3, -760e3, -1060e3, -900e3), None
    ok = g[(g.pref == "沖縄県") & g.name.eq("那覇市")]; ox, oy = ok.x.iloc[0] * 1e3, ok.y.iloc[0] * 1e3
    # 1 並べた地図
    fig, axs = plt.subplots(1, 2, figsize=(19.2, 10.8), dpi=100)
    for ax, y in zip(axs, P):
        draw(ax, F[y], Cc[y], J); ax.set_title(f"{y} 年  1 県 約 {g[f'p{y}'].sum() / 47 / 1e4:.0f} 万人", fontsize=30, weight="bold")
        i = ax.inset_axes([0.02, .62, .3, .22]); draw(i, F[y], Cc[y], (ox - 60e3, ox + 260e3, oy - 40e3, oy + 230e3), .5); i.axis("on"); i.set_xticks([]); i.set_yticks([])
    fig.suptitle("47 の県を、住む人の数が同じになるように引き直した地図", fontsize=34, weight="bold")
    fig.text(.5, .015, "ずれは 5% まで。人が県の中心の近くに住む割り方を探した結果の 1 つ。" + CREDIT, ha="center", fontsize=13)
    fig.tight_layout(rect=(0, .03, 1, .97)); fig.savefig(OUT / "01_two_maps.png"); plt.close(fig)
    # 2 地方の拡大: 東京のあたり、東北、四国と中国
    t = g[g.name.eq("千代田区")]; tx, ty = t.x.iloc[0] * 1e3, t.y.iloc[0] * 1e3
    for n, box, name in ((2, (tx - 95e3, tx + 95e3, ty - 75e3, ty + 75e3), "tokyo"), (3, (120e3, 480e3, 80e3, 640e3), "tohoku"), (4, (-480e3, -110e3, -390e3, -20e3), "shikoku")):
        fig, axs = plt.subplots(1, 2, figsize=(19.2, 9.6), dpi=100)
        for ax, y in zip(axs, P):
            draw(ax, F[y], Cc[y], box, 2, real); ax.set_title(f"{y} 年", fontsize=30, weight="bold")
        fig.suptitle({"tokyo": "東京のあたり", "tohoku": "東北", "shikoku": "四国と中国"}[name] + "  (点線はいまの本物の県境)", fontsize=28, weight="bold")
        fig.text(.5, .015, CREDIT, ha="center", fontsize=13); fig.tight_layout(rect=(0, .03, 1, .97)); fig.savefig(OUT / f"{n:02}_{name}.png"); plt.close(fig)
    # 5 地方ごとの数
    d = pd.read_csv(OUT / "regions.csv").set_index(["地方", "年"]); R = ["1都3県", "大阪のまわり", "北海道", "中部", "中国", "四国", "東北", "九州"]
    cols = [c for c in d.columns if c not in ("人口÷1県分", "中だけの県5%")]
    fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100)
    for k, r in enumerate(R[::-1]):
        for y, c, o in ((1920, "#8A8F98", .17), (2025, "#D9705E", -.17)):
            v = [int(x) for s in d.loc[(r, y), cols] for x in str(s).split("-")]; p = d.loc[(r, y), "人口÷1県分"]
            ax.barh(k + o, p, .3, color=c, label=f"{y} 年" if k == 0 else None); ax.plot([min(v), max(v)], [k + o] * 2, color="#222222", lw=5, solid_capstyle="round")
            ax.text(max(p, max(v)) + .25, k + o, f"{p:.1f} 県分   {min(v)}〜{max(v)} 県" if min(v) < max(v) else f"{p:.1f} 県分   {min(v)} 県", va="center", fontsize=20)
    ax.set_yticks(range(len(R)), R[::-1], fontsize=26); ax.set_xlim(0, 19); ax.legend(fontsize=24, loc="lower right", frameon=False); ax.set_xlabel("県の数")
    ax.set_title("地方ごとに、県はいくつできる？ (棒: 人口で割った数、黒い線: 全部の割り方での幅)", fontsize=26, weight="bold")
    fig.text(.5, .01, CREDIT, ha="center", fontsize=13); fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(OUT / "05_regions.png"); plt.close(fig)
    # 6 広さの比べ: いちばん広い県と、いちばん狭い県を同じ縮尺で
    fig, axs = plt.subplots(1, 3, figsize=(19.2, 8.6), dpi=100)
    rr = real.loc[["北海道", "香川県"]]
    items = [("いまの本物の県", rr, g.km2.groupby(g.pref).sum())] + [(f"{y} 年の人口で引き直した県", F[y], g.km2.groupby(P[y]).sum()) for y in P]
    for ax, (n, f, a) in zip(axs, items):
        hi, lo = a.idxmax(), a.idxmin()
        for i, c, dx in ((hi, "#4C78A8", 0), (lo, "#D9705E", 330e3)):
            s = f.geometry[i]; b = s.representative_point(); b = shapely.box(*s.bounds).centroid
            gpd.GeoSeries([shapely.affinity.translate(s, dx - b.x, -b.y)]).plot(ax=ax, color=c)
        ax.set_xlim(-300e3, 420e3); ax.set_ylim(-270e3, 270e3); ax.axis("off")
        ax.set_title(f"{n}\n{a[hi]:,.0f} km² と {a[lo]:,.0f} km²\n約 {a[hi] / a[lo]:.0f} 倍", fontsize=24, weight="bold")
    fig.text(.5, .02, "青がいちばん広い県、赤がいちばん狭い県。同じ縮尺。北方領土は入れていない。1920 年の大阪市の中は推計。" + CREDIT, ha="center", fontsize=13)
    fig.tight_layout(rect=(0, .04, 1, 1)); fig.savefig(OUT / "06_area.png"); plt.close(fig)
    # 7 1871 年の案の石高
    k = pd.read_csv(m.P / "research/kokudaka-1871.csv").sort_values("石高_万石")
    fig, ax = plt.subplots(figsize=(19.2, 9), dpi=100); ax.bar(range(len(k)), k["石高_万石"], color=["#6BAF6B" if 30 <= v <= 60 else "#C9CCD1" for v in k["石高_万石"]])
    ax.axhline(k["石高_万石"].mean(), color="#222222", ls="--"); ax.set_xticks(range(len(k)), k["県"], rotation=90, fontsize=13); ax.set_ylabel("石高 (万石)")
    ax.set_title("1871 年 9 月、大蔵省が出した 3 府 73 県の案。緑は 30 万石から 60 万石", fontsize=28, weight="bold")
    fig.text(.5, .01, "国立公文書館「諸県廃置御布告伺」(公文録、公00468100) の表を読み取り。水戸県は石高の表に無いので 75 府県", ha="center", fontsize=14)
    fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(OUT / "07_kokudaka.png"); plt.close(fig)


if __name__ == "__main__":
    main()
