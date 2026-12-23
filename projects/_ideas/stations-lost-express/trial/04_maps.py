"""確認用の図 3 枚を trial/out/ に出す。01_judge.py を先に実行し、リポジトリの根で実行する。

systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
  uv run --no-project --managed-python --with geopandas --with pyarrow --with matplotlib python projects/_ideas/stations-lost-express/trial/04_maps.py
"""
import collections
import json
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pyproj import Geod

plt.rcParams["font.family"] = "Noto Sans CJK JP"
C = Path("tmp/.cache/stations-lost-express")
O = Path("projects/_ideas/stations-lost-express/trial/out")
G = Path("tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8")
CREDIT = "線路と駅: 国土数値情報「鉄道データ」(国土交通省、CC BY 4.0) を加工。境界: 国土数値情報「行政区域データ」を加工。1973 年の停車駅は二次資料"
LOST, KEEP, SHIN, LAND = "#d1495b", "#2e6f95", "#8a8f98", "#e9ebee"
R = json.load(open(C / "points.json"))
land = gpd.read_parquet("tmp/.cache/lost-rail-cities/muni.parquet")[["geometry"]].to_crs(4326)
rail = gpd.read_file(G / "N02-25_RailroadSection.geojson").to_crs(4326)
jr = rail[rail.N02_002.isin(["1", "2"])]


def base(ax, box, simple=0.005):
    x0, y0, x1, y1 = box
    g = land.cx[x0:x1, y0:y1]
    g.assign(geometry=g.geometry.simplify(simple)).plot(ax=ax, color=LAND, edgecolor=LAND, lw=0.6)
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect(1.22); ax.axis("off")


def dots(ax, rows, color, size, z):
    ax.scatter([r["lon"] for r in rows], [r["lat"] for r in rows], s=size, color=color, edgecolor="white", lw=0.5, zorder=z)


def national():
    fig, axs = plt.subplots(1, 2, figsize=(16, 9), dpi=110)
    for ax in axs:
        base(ax, (128.4, 30.8, 146, 45.7), 0.01)
        jr.assign(geometry=jr.geometry.simplify(0.01)).plot(ax=ax, color="#c3c8cf", lw=0.6)
    dots(axs[0], R, KEEP, 26, 3)
    axs[0].set_title(f"1973 年 7 月: 毎日の特急が止まった国鉄の駅 {len(R)}", fontsize=17)
    n = collections.Counter(r["j"] for r in R)
    dots(axs[1], [r for r in R if r["j"] == 1], KEEP, 18, 3)
    dots(axs[1], [r for r in R if r["j"] == 2], SHIN, 18, 3)
    dots(axs[1], [r for r in R if r["j"] == 0], LOST, 42, 4)
    axs[1].set_title(f"その {len(R)} 駅の 2026 年 12 月", fontsize=17)
    for k, (c, t) in enumerate([(LOST, f"特急も新幹線も来ない {n[0]} 駅"), (KEEP, f"在来線の特急が止まる {n[1]} 駅"), (SHIN, f"新幹線だけが止まる {n[2]} 駅")]):
        axs[1].text(0.02, 0.95 - k * 0.055, "● " + t, color=c, fontsize=15, transform=axs[1].transAxes)
    fig.text(0.01, 0.012, CREDIT, fontsize=9, color="#555")
    fig.subplots_adjust(0, 0.03, 1, 0.94, 0.0)
    fig.savefig(O / "01_national.png"); plt.close(fig)


def reasons():
    lab = {3: "新幹線に役目が移り、線路は JR のまま", 5: "昼の特急が廃止か、途中から快速に", 2: "新幹線ができ、線路が別の会社へ", 4: "特急の通り道が別の在来線へ",
           7: "寝台特急だけが止まっていた", 6: "特急は走るが、その駅は通過"}
    n = collections.Counter(r["reason"] for r in R if r["j"] == 0)
    tot = sum(n.values())
    fig, ax = plt.subplots(figsize=(14, 7), dpi=110)
    ks = sorted(lab, key=lambda k: n[k])
    ax.barh([lab[k] for k in ks], [n[k] for k in ks], color=[LOST if k in (2, 3) else SHIN for k in ks], height=0.65)
    for i, k in enumerate(ks):
        ax.text(n[k] + 0.4, i, f"{n[k]} 駅 ({n[k] / tot:.0%})", va="center", fontsize=15)
    ax.set_title(f"特急が来なくなった {tot} 駅の理由。新幹線に関わる 2 つ (赤) で {n[2] + n[3]} 駅", fontsize=18, loc="left", pad=16)
    ax.tick_params(axis="y", labelsize=15, length=0); ax.set_xticks([]); ax.set_xlim(0, max(n.values()) + 6)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.tight_layout(); fig.savefig(O / "02_reasons.png"); plt.close(fig)


def towns():
    st = gpd.read_file(G / "N02-25_Station.geojson").to_crs(4326)
    pos = lambda n, line: st[(st.N02_005 == n) & st.N02_003.str.contains(line)].geometry.iloc[0].centroid
    fig, axs = plt.subplots(1, 3, figsize=(16, 7.6), dpi=110)
    T = [("下関", "新下関", "新幹線", "山陽新幹線は隣の新下関へ", 0.09), ("高岡", "新高岡", "新幹線", "北陸新幹線は南の新高岡へ", 0.09), ("会津若松", "郡山", "東北新幹線", "東北新幹線は郡山へ", 0.34)]
    for ax, (n, m, line, why, w) in zip(axs, T):
        a = next(r for r in R if r["now"] == n); b = pos(m, line)
        d = Geod(ellps="GRS80").inv(a["lon"], a["lat"], b.x, b.y)[2] / 1000
        cx, cy = (a["lon"] + b.x) / 2, (a["lat"] + b.y) / 2
        box = (cx - w, cy - w * 0.85, cx + w, cy + w * 0.85)
        base(ax, box, 0.0002)
        q = rail.cx[box[0]:box[2], box[1]:box[3]]
        q[q.N02_002 != "1"].plot(ax=ax, color="#7b828c", lw=1.6); q[q.N02_002 == "1"].plot(ax=ax, color="#e09f3e", lw=3)
        ax.set_xlim(box[0], box[2]); ax.set_ylim(box[1], box[3])
        ax.scatter(a["lon"], a["lat"], s=150, color=LOST, zorder=5, edgecolor="white"); ax.scatter(b.x, b.y, s=150, color="#e09f3e", zorder=5, edgecolor="white")
        for x, y, t in ((a["lon"], a["lat"], n), (b.x, b.y, m)):
            ax.annotate(t, (x, y), xytext=(10, 8), textcoords="offset points", fontsize=17, bbox=dict(fc="white", ec="none", alpha=0.8, pad=1.5))
        ax.set_title(f"{n}駅\n1973 年: 特急 1 日 {a['trains']} 本\n{why} (直線で {d:.1f} km)", fontsize=15, loc="left")
        print(n, m, round(d, 2))
    fig.text(0.01, 0.015, "橙の線は新幹線、灰色の線はほかの鉄道。1973 年の本数は、毎日走る特急の上下の合計。" + CREDIT.split("。境界")[0], fontsize=9, color="#555")
    fig.subplots_adjust(0.01, 0.05, 0.99, 0.84, 0.03)
    fig.savefig(O / "03_towns.png"); plt.close(fig)


national(); reasons(); towns()
