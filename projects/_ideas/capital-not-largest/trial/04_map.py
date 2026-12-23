"""確認用の地図 2 枚。01 と 02 と 03 を先に実行しておく。HF_DATA は 03 と同じ。

出力
- trial/out/map_ever.png: 2025 年に県庁の市が 1 位でない県と、1920 年からの一覧
- trial/out/map_urban.png: 市の境界と、ひと続きの市街地を 6 県で並べた図

実行: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
  python3 projects/_ideas/capital-not-largest/trial/04_map.py
"""
import os
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from importlib import import_module

OFFICE = import_module("03_urban_area").OFFICE
ROOT = Path.cwd()
OUT = ROOT / "projects/_ideas/capital-not-largest/trial/out"
HF = Path(os.environ["HF_DATA"]) / "jp-admin-2026-09/data"
plt.rcParams["font.family"] = "Noto Sans CJK JP"
NOW, PAST, REST = "#d1495b", "#edae49", "#dfe3e6"


def ever():
    h = pd.read_csv(OUT / "history.csv")
    bad = h[h.rank_in_table > 1]
    order = bad.groupby("pref").year.agg(["count", "max"]).sort_values(["count", "max"], ascending=False).index.tolist()
    now = set(bad[bad.year == 2025].pref)
    pref = gpd.read_parquet(HF / "municipalities.parquet")  # 県の面は簡略化で穴が空くので、市町村を塗る
    fig, (a, b) = plt.subplots(1, 2, figsize=(19, 10), gridspec_kw={"width_ratios": [1, 1.25]})
    # 色の列をそのまま渡すと、形の無い行の分だけ塗りがずれるので、色ごとに分けて描く
    color = pref["pref"].map(lambda p: NOW if p in now else PAST if p in order else REST)
    for c in (REST, PAST, NOW):
        pref[color == c].plot(ax=a, color=c, edgecolor=c, linewidth=0.3)
    a.set_xlim(127, 146.5)
    a.set_ylim(29.5, 46)
    a.set_aspect(1.22)
    a.axis("off")
    a.set_title(f"赤: 2025 年に県庁の市が 1 位でない {len(now)} 県\n黄: 1920〜2020 年に一度でもそうだった {len(order) - len(now)} 道県", fontsize=16)
    years = sorted(h.year.unique())
    for i, p in enumerate(order):
        for j, y in enumerate(years):
            r = bad[(bad.pref == p) & (bad.year == y)]
            b.add_patch(plt.Rectangle((j, -i), 0.94, 0.9, color=(NOW if p in now else PAST) if len(r) else REST))
            if len(r):
                b.text(j + 0.47, -i + 0.45, r["first"].iloc[0].strip("()").removesuffix("市"), ha="center", va="center", fontsize=7.5)
    b.set_xlim(0, len(years))
    b.set_ylim(-len(order) + 1, 1)
    b.set_yticks([-i + 0.45 for i in range(len(order))], [f"{p} ({h[h.pref == p].capital.iloc[0]})" for p in order], fontsize=12)
    b.set_xticks([j + 0.47 for j in range(len(years))], [f"{y}\n{bad[bad.year == y].pref.nunique()}" for y in years], fontsize=10)
    b.set_title("その年に、県庁の市を上回っていた最大の市 (下の数は道府県の数)。名前は今の市名 (1920 年の北九州は八幡)", fontsize=14)
    for s in b.spines.values():
        s.set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "map_ever.png", dpi=90)
    print(order)


def urban():
    c = pd.read_parquet(ROOT / "tmp/.cache/capital-not-largest/mesh_components.parquet")
    muni = gpd.read_parquet(HF / "municipalities.parquet")
    muni["nm"] = muni["city"].where(muni["city"].notna() & (muni["city"] != ""), muni["name"])
    pairs = {7: "郡山市", 8: "つくば市", 10: "高崎市", 22: "浜松市", 24: "四日市市", 35: "下関市"}
    fig, axes = plt.subplots(2, 3, figsize=(18, 12))
    for ax, (p, rival) in zip(axes.flat, pairs.items()):
        cap = OFFICE[p][0]
        m = muni[muni.pref_code.astype(str).str[:2] == f"{p:02d}"]
        m.plot(ax=ax, color="#f4f4f2", edgecolor="white", linewidth=0.4)
        for n, col in ((cap, "#f6d5da"), (rival, "#d5e4f0")):
            m[m.nm == n].plot(ax=ax, color=col)
        g = c[c.p == p]
        size = g.groupby("lab").n.sum()
        ax.scatter(g.lon, g.lat, s=1, color="#999999")
        lines = []
        for n, col in ((cap, "#d1495b"), (rival, "#00798c")):
            own = g[g.city == n].groupby("lab").n.sum()
            lab = g[g.office].lab.iloc[0] if n == cap else own.idxmax()
            s = g[g.lab == lab]
            ax.scatter(s.lon, s.lat, s=2, color=col)
            lines.append(f"{n} {size[lab] / 1e4:.1f} 万人")
        ax.set_title(f"{m.pref.iloc[0]}  ひと続きの市街地: " + "、".join(lines), fontsize=12)
        ax.set_aspect(1.22)
        ax.axis("off")
    fig.suptitle("薄い色は市の範囲、濃い色はひと続きの市街地 (1 平方 km に 4,000 人以上、2020 年)。赤が県庁の市", fontsize=15)
    fig.tight_layout()
    fig.savefig(OUT / "map_urban.png", dpi=80)


if __name__ == "__main__":
    ever()
    urban()
