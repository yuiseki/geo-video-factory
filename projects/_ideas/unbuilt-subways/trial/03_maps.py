"""全国の地図、3 つの街の計画の線、人口と歩ける人の図を描く。

再現の手順 (リポジトリの根で、01 と 02 のあと):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    env ADMIN=<jp-admin-2026-09 の data/municipalities.parquet> PREF=<同 prefectures.parquet> \
    python3 projects/_ideas/unbuilt-subways/trial/03_maps.py
計画の線は、駅のおよその場所 (plan_stations.csv) をまっすぐ結んだもの。本当の線形ではない。
"""
import os
from pathlib import Path

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import patheffects as pe
from shapely import MultiPolygon, Polygon

plt.rcParams["font.family"] = "Noto Sans CJK JP"
ROOT = Path(__file__).resolve().parents[4]
N02 = ROOT / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8"
HERE = Path(__file__).parent
OUT = HERE / "out"
INK, SEA, LAND = "#22303c", "#dfe9ef", "#f7f5ef"
BUILT, PLAN, GREY = "#2a78b5", "#d1495b", "#9aa5ad"
HALO = [pe.withStroke(linewidth=4, foreground="white")]
SRC = "国土数値情報 (鉄道データ) (国土交通省)、令和2年国勢調査 (総務省統計局) を加工して作成"
# 街、開業の年 (無い街は None)、開業の直前の国勢調査の年と人口
CITIES = [("東京", 1927, 1925, 1995567, 139.75, 35.68), ("大阪", 1933, 1930, 2453573, 135.50, 34.69),
          ("名古屋", 1957, 1955, 1336780, 136.90, 35.17), ("札幌", 1971, 1970, 1010123, 141.35, 43.06),
          ("横浜", 1972, 1970, 2238264, 139.62, 35.45), ("神戸", 1977, 1975, 1360605, 135.19, 34.69),
          ("京都", 1981, 1980, 1473065, 135.76, 35.01), ("福岡", 1981, 1980, 1088588, 130.40, 33.59),
          ("仙台", 1987, 1985, 700254, 140.87, 38.26), ("川崎", None, 1985, 1088624, 139.70, 35.53),
          ("北九州", None, 1985, 1056402, 130.88, 33.88), ("広島", None, 1985, 1044118, 132.46, 34.39)]


def no_holes(g):
    """小さい区域のあいだのすきま (斑点に見える穴) を消す"""
    b = g.buffer(0.00005)
    # 1 km2 ほどより広い穴は、広島市に囲まれた府中町のような、ほかの町なので残す
    return MultiPolygon([Polygon(p.exterior, [r for r in p.interiors if Polygon(r).area > 1e-4]) for p in getattr(b, "geoms", [b])])


# 駅名が重なる駅だけ、書く場所を手で決める (点からの右と上のずれ)
PLACE = {"蔵敷": (12, 6, "left"), "医大前": (0, 13, "center"), "犬蔵": (-6, -26, "right"), "八丁堀": (4, 13, "center"), "紙屋町": (-8, 13, "right"),
         "平和大通り": (0, -30, "center"), "稲荷町": (14, -8, "left"), "広島": (0, 13, "center"), "鯉城": (12, 0, "left")}


def japan():
    p = gpd.read_parquet(os.environ["PREF"]).to_crs(4326)
    p["geometry"] = p.geometry.simplify(0.01).map(no_holes)
    fig, ax = plt.subplots(figsize=(16, 9), dpi=120, facecolor=SEA)
    p.plot(ax=ax, color=LAND, edgecolor="#c9ccc6", lw=0.5)
    off = {"東京": (0.6, 0.9), "川崎": (1.6, 0.0), "横浜": (0.8, -0.95), "京都": (-0.5, 1.35), "大阪": (0.1, -2.1), "神戸": (-1.4, -1.5),
           "名古屋": (0.6, -1.35), "札幌": (0.9, 0.7), "仙台": (1.0, 0.2), "福岡": (-1.6, -0.6), "北九州": (-1.0, 0.7), "広島": (-1.0, 1.9)}
    for n, y, _, _, lo, la in CITIES:
        c = BUILT if y else PLAN
        ax.plot(lo, la, "o" if y else "X", ms=11 if y else 15, color=c, mec="white", mew=1.5, zorder=5)
        dx, dy = off[n]
        ax.annotate(f"{n} {y}年" if y else f"{n} 地下鉄なし", (lo, la), (lo + dx, la + dy), fontsize=17, color=c, weight="bold",
                    ha="right" if dx < -0.9 else "left", va="center", path_effects=HALO, arrowprops=dict(arrowstyle="-", color=c, lw=1.2), zorder=6)
    ax.set_xlim(125.5, 149.5)
    ax.set_ylim(31, 45.8)
    ax.set_aspect(1.24)
    ax.axis("off")
    fig.text(0.04, 0.90, "国の答申に市の高速鉄道がのった 12 の街", fontsize=30, weight="bold", color=INK)
    fig.text(0.04, 0.85, "丸は地下鉄が開いた街と開業の年 (9)、×はいま市の地下鉄がない街 (3)", fontsize=17, color=INK)
    fig.text(0.04, 0.03, "北九州は、答申の線のうち 1 本がモノレールになった。東京、大阪、名古屋は、答申の前から地下鉄があった。\n" + SRC, fontsize=11, color=INK)
    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(OUT / "01_japan.png")
    plt.close(fig)


def city_maps():
    adm = gpd.read_parquet(os.environ["ADMIN"]).to_crs(4326)
    rail = gpd.read_file(N02 / "N02-25_RailroadSection.geojson")
    plan = pd.read_csv(HERE / "plan_stations.csv", comment="#")
    tram = pd.read_csv(OUT / "tram_lines.csv")
    trams = set(zip(tram.N02_004, tram.N02_003))
    rail["tram"] = [(a, b) in trams for a, b in zip(rail.N02_004, rail.N02_003)]
    jobs = [("川崎市", (139.465, 139.725, 35.515, 35.63), "川崎: 国が 2001 年に許可した地下鉄", "許可の区間 15.4 km。市の事業再評価の図の駅をまっすぐ結んだ"),
            ("広島市", (132.39, 132.525, 34.363, 34.423), "広島: 1973 年に提案された 2 本の地下鉄", "東西線 9.7 km と鯉城線 8.1 km。駅の場所は駅名からの推定、線は駅をまっすぐ結んだ"),
            ("北九州市", (130.68, 131.02, 33.77, 33.93), "北九州: 地下鉄でなくモノレールになった", "答申の 3 本のうち、小倉線だけが 1985 年に開いた。黒崎線と東西線は、場所が確かでないので描かない")]
    for i, (c, (x0, x1, y0, y1), title, note) in enumerate(jobs):
        fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=SEA)
        ax = fig.add_axes([0, 0, 1, 1])
        k = 1 / __import__("math").cos(__import__("math").radians((y0 + y1) / 2))
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        w, h = x1 - x0, y1 - y0 + (y1 - y0) * 0.32
        w = max(w, h * k * 16 / 9)
        h = w / k * 9 / 16
        ax.set_xlim(cx - w / 2, cx + w / 2)
        ax.set_ylim(cy - h * 0.46, cy + h * 0.54)
        near = adm.cx[cx - w:cx + w, cy - h:cy + h]
        near = near[near.ward.isna()]
        near = near.assign(geometry=near.geometry.map(no_holes))
        near.plot(ax=ax, color="#eceae3", edgecolor="#cfcdc4", lw=0.6)
        near[near.city == c].plot(ax=ax, color="#fffdf6", edgecolor="#8b8f86", lw=1.4)
        r = rail.cx[cx - w:cx + w, cy - h:cy + h]
        r[~r.tram].plot(ax=ax, color=GREY, lw=2.2)
        if r.tram.any():
            r[r.tram].plot(ax=ax, color="#c79a3b", lw=2)
        if c == "北九州市":
            r[r.N02_004.str.contains("北九州高速鉄道")].plot(ax=ax, color=BUILT, lw=6)
            for t, lo, la in (("小倉", 130.8825, 33.8868), ("黒崎", 130.7660, 33.8668), ("企救丘", 130.8745, 33.8205)):
                ax.annotate(t, (lo, la), (8, 8), textcoords="offset points", fontsize=17, color=INK, weight="bold", path_effects=HALO)
        # 重なる駅名 (2 本の線が同じ駅を通る) は 1 度だけ書く
        seen = set()
        for j, (n, q) in enumerate(plan[plan.city == c].groupby("plan", sort=False)):
            col = [PLAN, "#7b4ba0"][j]
            ax.plot(q.lon, q.lat, "--", color=col, lw=5, zorder=4)
            ax.plot(q.lon, q.lat, "o", color="white", mec=col, mew=3, ms=11, zorder=5)
            for s in q.itertuples():
                if s.station in seen:
                    continue
                seen.add(s.station)
                up = (s.seq + j) % 2 == 0
                dx, dy, ha = PLACE.get(s.station, (0, 13 if up else -30, "center"))
                ax.annotate(s.station, (s.lon, s.lat), (dx, dy), textcoords="offset points", ha=ha, va="bottom", fontsize=15, color=INK, weight="bold", path_effects=HALO, zorder=6)
            fig.text(0.04, 0.80 - 0.04 * j, f"点線: {n}", fontsize=16, color=col, weight="bold", path_effects=HALO)
        fig.text(0.04, 0.91, title, fontsize=30, weight="bold", color=INK, path_effects=HALO)
        fig.text(0.04, 0.86, note, fontsize=15, color=INK, path_effects=HALO)
        leg = "灰色: いまの鉄道" + ("  黄土色: いまの路面電車" if c == "広島市" else "") + ("  青: 北九州モノレール" if c == "北九州市" else "")
        fig.text(0.04, 0.05, leg, fontsize=14, color=INK, path_effects=HALO)
        fig.text(0.04, 0.02, SRC, fontsize=10, color=INK, path_effects=HALO)
        ax.set_aspect(k)
        ax.axis("off")
        fig.savefig(OUT / f"0{i + 2}_{['kawasaki', 'hiroshima', 'kitakyushu'][i]}.png")
        plt.close(fig)


def bars(rows, title, sub, foot, out, fmt, xmax):
    fig, ax = plt.subplots(figsize=(16, 9), dpi=120, facecolor="white")
    for i, (n, v, c) in enumerate(rows):
        ax.barh(i, v, color=c, height=0.68)
        ax.text(v + xmax * 0.008, i, fmt(v), va="center", fontsize=15, color=INK)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=15, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, xmax)
    ax.set_xticks([])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
    fig.text(0.04, 0.92, title, fontsize=28, weight="bold", color=INK)
    fig.text(0.04, 0.875, sub, fontsize=15, color=INK)
    fig.text(0.04, 0.025, foot, fontsize=11, color=INK)
    fig.subplots_adjust(0.18, 0.08, 0.97, 0.85)
    fig.savefig(OUT / out)
    plt.close(fig)


def main():
    japan()
    city_maps()
    rows = [(f"{n} ({y}年に開業)" if y else f"{n} (1985年)", p / 1e4, BUILT if y else PLAN) for n, y, _, p, _, _ in CITIES]
    rows.sort(key=lambda r: -r[1])
    bars(rows, "仙台は、3 つの街より人が少ないときに地下鉄を開いた", "青: 開業の直前の国勢調査の人口 (万人)。赤: 市の地下鉄がない 3 つの街の、仙台と同じ 1985 年の人口",
         "国勢調査。当時の市域。東京は、1925 年の旧東京市の人口", "05_population.png", lambda v: f"{v:.0f}万人", 270)
    w = pd.read_csv(OUT / "walk_share.csv").sort_values("rail_800m", ascending=False)
    col = {"1": BUILT, "2": PLAN, "3": GREY, "4": "#7fb2d6"}
    bars([(r.city, r.rail_800m * 100, col[r.kind[0]]) for r in w.itertuples()], "地下鉄がない川崎は、地下鉄がある 4 つの街より駅が近い",
         "駅から直線で 800 m 以内に住む人の割合 (%)。路面電車の電停は入れない。青: 地下鉄がある、赤: 計画で終わった 3 つ、灰: ほか、水色: 隣の街の地下鉄が入る",
         SRC, "06_walk_share.png", lambda v: f"{v:.0f}%", 100)


if __name__ == "__main__":
    main()
