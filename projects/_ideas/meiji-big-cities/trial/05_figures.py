"""確認用の図を 4 枚作る。01、02、03 を先に実行する。実行の仕方は 01 と同じ (HF_DATA が要る)。

out/rank_lines.png   1886 年から 2025 年までの順位の線 (灰色は 1886 年の 50 の街、色つきは代表の街)
out/map_japan.png    順位が上がった街と下がった街、いまの 50 位に新しく入った市
out/towns.png        代表の 8 か所。250m のマスの 2020 年の人口に、明治の街の人口を円で重ねる
out/factors.png      条件ごとの、50 位に残った割合
円の大きさは、1 平方キロに 1 万人が住むと仮に置いた目安で、明治の街の本当の範囲ではない。海岸線はいまのもの。
昔の街の形は、手元に使える地図のデータが無いので描いていない。
"""
import importlib
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection
from matplotlib.colors import LogNorm

HERE = Path(__file__).parent
OUT = HERE / "out"
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 15, "axes.spines.top": False, "axes.spines.right": False})
UP, DOWN, NEW, GRAY = "#1f6fb4", "#d9731a", "#2a8c5a", "#c9c9c9"


def lines():
    hist, two = pd.read_csv(OUT / "history.csv"), importlib.import_module("02_history")
    p, r = two.pre(), pd.read_csv(OUT / "ranks_1920_2025.csv")
    p["rank"] = p.groupby("year")["pop"].rank(ascending=False, method="min")
    f, ax = plt.subplots(figsize=(16, 9.5))
    for _, g in hist.groupby("town"):
        ax.plot(g.year, g["rank"], color=GRAY, lw=1, zorder=1)
    show = {"金沢": DOWN, "函館": DOWN, "徳島": DOWN, "米沢": DOWN, "福岡": UP}
    ends = []
    for t, c in show.items():
        g = hist[hist.town == t]
        ax.plot(g.year, g["rank"], color=c, lw=3)
        ends.append((t, g["rank"].iloc[-1], c))
    t11 = pd.read_csv(HERE / "table11_1886.csv")
    rk = t11.set_index("town").pop1886.rank(ascending=False, method="min")
    for t, c in {"札幌": NEW, "川崎": NEW, "浜松": NEW, "相模原": NEW, "呉": "#8a4fa3", "小樽": "#8a4fa3"}.items():
        a = p[p.name.isin([t + x for x in ("区", "市", "町")]) & (p.year < 1920)][["year", "rank"]]
        b = r[r.name.astype(str).str.fullmatch(rf"(.*郡)?{t}[町区市]") & (r.year != 1945)][["year", "rank"]]
        g = pd.concat([a, b]).drop_duplicates("year")
        if t == "川崎":
            g = b  # 1919 年までの一覧は小さな町がそろっておらず、100 位より下の順位は当てにならない
        if t in rk.index:
            g = pd.concat([g, pd.DataFrame({"year": [1886], "rank": [rk[t]]})])
        g = g.sort_values("year")
        print(t, g[g.year.isin([1886, 1889, 1908, 1920, 1940, 2025])].values.tolist())
        ax.plot(g.year, g["rank"], color=c, lw=3)
        ends.append((t, g["rank"].iloc[-1], c))
    y0 = 0
    for t, y, c in sorted(ends, key=lambda x: x[1]):
        y0 = max(y, y0 * 1.2)
        ax.text(2027, y0, f"{t} {int(y)}位", color=c, va="center", weight="bold")
    ax.axhline(50, color="#333", ls="--", lw=1.3)
    ax.text(1887, 47, "50 位の線", va="bottom", fontsize=13)
    ax.set(yscale="log", ylim=(700, 0.9), xlim=(1884, 2045), xlabel="年", ylabel="人口の順位 (対数の目盛り)")
    ax.set_yticks([1, 2, 5, 10, 20, 50, 100, 200, 500], [1, 2, 5, 10, 20, 50, 100, 200, 500])
    ax.set_xticks([1886, 1908, 1920, 1940, 1960, 1980, 2000, 2025])
    ax.set_title("明治の大きな 50 の街は、いつ順位が入れ替わったか", loc="left", weight="bold")
    f.text(0.01, 0.01, "1886 年は内閣統計局の表の現住人口、2025 年は国勢調査。1889〜2020 年は二次資料 (ウィキペディア)。市の範囲は年ごとに違う", fontsize=12)
    f.tight_layout(rect=(0, 0.03, 1, 1))
    f.savefig(OUT / "rank_lines.png", dpi=100)


def coast():
    three = importlib.import_module("03_factors")
    g = [json.loads(x.lstrip("\x1e"))["geometry"] for x in open(three.COAST) if x.strip()]
    return [np.array(x["coordinates"])[:, :2] for x in g if x["type"] == "LineString"]


def japan(cs):
    t, now = pd.read_csv(OUT / "factors.csv"), pd.read_csv(OUT / "cities_now.csv")
    t = t[~t.town.isin(["首里", "伏見"])]
    new = now[(now.rank2025 <= 50) & ~now.city.isin(t.now)]
    print("新しく入った市", len(new), "残った街", (t.rank2025 <= 50).sum())
    f, ax = plt.subplots(figsize=(13, 13))
    thin = [c[::max(1, len(c) // 40)] if len(c) > 80 else c[[0, len(c) // 2, -1]] for c in cs]
    ax.add_collection(LineCollection(thin, colors="#9aa5ad", lw=0.6))
    up = t[t["drop"] <= 0]
    dn = t[t["drop"] > 0]
    ax.scatter(new.lon, new.lat, s=45, marker="^", color=NEW, label=f"1886 年は 50 位の外で、いまは 50 位に入る市 ({len(new)})", zorder=3)
    for d, c, l in ((up, UP, "順位が上がったか同じ街"), (dn, DOWN, "順位が下がった街")):
        k = d.rank2025 <= 50
        ax.scatter(d.lon[k], d.lat[k], s=130, color=c, edgecolor="w", zorder=4, label=f"{l}、いまも 50 位の中 ({k.sum()})")
        if (~k).any():
            ax.scatter(d.lon[~k], d.lat[~k], s=110, facecolor="w", edgecolor=c, lw=2.5, zorder=4, label=f"{l}、いまは 50 位の外 ({(~k).sum()})")
    for n, dx, dy in (("函館", 9, 0), ("弘前", -9, 0), ("秋田", -9, 0), ("酒田", -9, 0), ("米沢", 9, 0), ("銚子", 9, 0), ("金沢", -9, 8), ("鳥取", -9, 8), ("萩", -9, 8),
                      ("徳島", 9, -8), ("山田", 9, -8), ("福岡", -9, 6), ("鹿児島", -9, 0), ("仙台", 9, 0), ("広島", 0, 17), ("高知", 0, -18), ("新潟", -9, 6)):
        r = t[t.town == n].iloc[0]
        ax.annotate(f"{n} {r.rank1886}→{r.rank2025}", (r.lon, r.lat), (dx, dy), textcoords="offset points", ha="left" if dx > 0 else "right" if dx else "center", va="center", fontsize=13)
    r = now[now.city == "札幌市"].iloc[0]
    ax.annotate("札幌 78→5", (r.lon, r.lat), (9, 0), textcoords="offset points", va="center", color=NEW, fontsize=13)
    ax.set(xlim=(128.3, 146), ylim=(30.6, 45.8), xticks=[], yticks=[], aspect=1 / np.cos(np.radians(37)))
    for s in ax.spines.values():
        s.set_visible(False)
    n = t[t.town == "那覇"].iloc[0]
    ax.text(140.2, 31.2, f"地図の外: 那覇 {n.rank1886}→{n.rank2025}\n首里と伏見は、いまは別の市の一部", fontsize=13)
    ax.legend(loc="upper left", fontsize=13, frameon=False)
    ax.set_title("明治の大きな街の順位 (1886 年 → 2025 年、市の全体)", loc="left", weight="bold")
    f.text(0.02, 0.01, "海岸線 © OpenStreetMap contributors。人口は内閣統計局と国勢調査", fontsize=12)
    f.tight_layout(rect=(0, 0.02, 1, 1))
    f.savefig(OUT / "map_japan.png", dpi=90)


def towns(cs):
    one = importlib.import_module("01_rank")
    d = one.cells()
    t11 = pd.read_csv(HERE / "table11_1886.csv").set_index("town").pop1886
    pts = [("萩", 34.413, 131.399, t11["萩"], "44 位 → 587 位"), ("酒田", 38.914, 139.836, t11["酒田"], "45 位 → 276 位"), ("米沢", 37.909, 140.105, t11["米沢"], "30 位 → 329 位"),
           ("銚子", 35.735, 140.835, t11["銚子"], "35 位 → 475 位"), ("札幌", 43.060, 141.354, t11["札幌"], "78 位 → 5 位"), ("川崎", 35.533, 139.704, 4031, "表に無い → 7 位"),
           ("浜松", 34.706, 137.731, t11["浜松"], "96 位 → 16 位"), ("相模原", 35.571, 139.373, None, "村 → 19 位")]
    f, axs = plt.subplots(2, 4, figsize=(19, 10.6))
    for ax, (n, la, lo, p, s) in zip(axs.flat, pts):
        kx = np.cos(np.radians(la)) * 111.3
        x, y = (d.lon - lo) * kx, (d.lat - la) * 111.2
        k = (abs(x) < 10.2) & (abs(y) < 10.2)
        im = ax.scatter(x[k], y[k], c=d.n[k], s=9.5, marker="s", cmap="YlOrRd", norm=LogNorm(5, 2000), lw=0)
        near = [np.c_[(c[:, 0] - lo) * kx, (c[:, 1] - la) * 111.2] for c in cs if (abs(c[:, 0] - lo).min() < .2) and (abs(c[:, 1] - la).min() < .2)]
        ax.add_collection(LineCollection(near, colors="#4a6a80", lw=1))
        if p:
            ax.add_patch(plt.Circle((0, 0), np.sqrt(p / 1e4 / np.pi), fill=False, color=UP, lw=3))
        ax.set(xlim=(-10, 10), ylim=(-10, 10), xticks=[], yticks=[], aspect=1)
        ax.set_title(f"{n} {s}\n1886 年 " + (f"{p:,} 人" if p else "1 つの町ではなかった"), fontsize=15, loc="left")
        for q in ax.spines.values():
            q.set_visible(True)
    ax.plot([4, 9], [-9, -9], color="k", lw=3)
    ax.text(6.5, -8.5, "5 km", ha="center", bbox={"fc": "w", "ec": "none", "pad": 2})
    f.tight_layout(rect=(0, 0.04, 0.94, 1))
    f.colorbar(im, cax=f.add_axes((0.95, 0.2, 0.01, 0.6)), label="250m のマスの人口 (2020 年)")
    f.text(0.01, 0.012, "青い円: 1886 年の人口を 1 平方キロ 1 万人で描いた目安 (街の本当の範囲ではない)。人口は国勢調査、海岸線 © OpenStreetMap contributors", fontsize=13)
    f.savefig(OUT / "towns.png", dpi=85)


def factors():
    d = pd.read_csv(OUT / "factors.csv")
    d = d[~d.town.isin(["首里", "伏見", "東京", "大阪", "名古屋"])]
    names = {"capital1890": "県庁", "rail1900": "1900 年までに鉄道", "metro": "大都市から 100 km 以内", "sea": "海から 5 km 以内", "castle": "城下町", "kitamae": "北前船"}
    f, ax = plt.subplots(figsize=(13, 7))
    for i, (c, n) in enumerate(names.items()):
        a, b = d[d[c] == 1], d[d[c] == 0]
        x, y = (a.rank2025 <= 50).mean() * 100, (b.rank2025 <= 50).mean() * 100
        ax.plot([x, y], [i, i], color=GRAY, lw=5, zorder=1)
        ax.scatter(x, i, s=230, color=UP, zorder=2, label="あてはまる街" if i == 0 else None)
        ax.scatter(y, i, s=230, facecolor="w", edgecolor="#555", lw=2.5, zorder=2, label="あてはまらない街" if i == 0 else None)
        for v, w, g in ((x, y, a), (y, x, b)):
            ax.text(v + (2 if v > w else -2), i, f"{v:.0f}% ({len(g)} 街)", ha="left" if v > w else "right", va="center", fontsize=14)
    ax.set(xlim=(0, 80), ylim=(5.6, -0.6), xlabel="いまも 50 位に入る街の割合 (%)")
    ax.set_yticks(range(6), names.values())
    ax.legend(frameon=False, loc="lower right")
    ax.set_title("1886 年の 45 の街を、同じ条件で分ける (原因を示すものではない)", loc="left", weight="bold")
    f.tight_layout()
    f.savefig(OUT / "factors.png", dpi=90)


if __name__ == "__main__":
    lines()
    factors()
    c = coast()
    japan(c)
    towns(c)
