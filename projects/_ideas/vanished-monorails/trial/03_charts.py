"""全国の地図、年ごとの営業中の数、長さと生き残り、1 km あたりの建設費の図を trial/out/ に描く。手順は 01_count.py。"""
import datetime as dt
import importlib.util
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
plt.rcParams["font.family"] = "Noto Sans CJK JP"
BG, LAND, FG, SUB, LIVE, GONE = "#10151f", "#2a3242", "#f2f4f8", "#9aa5b8", "#5cc8ff", "#ff9f43"
CREDIT = "国土交通省、各運輸局、大阪府、各事業者の資料などから集計 (2026 年 12 月)"


def mod(name):
    s = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


count, cost = mod("01_count"), mod("02_cost")
rows = count.load()


def frame(title, box=(.08, .12, .88, .70)):
    fig = plt.figure(figsize=(19.2, 10.8), facecolor=BG)
    fig.text(.04, .92, title, color=FG, fontsize=38, weight="bold", va="center")
    ax = fig.add_axes(box, facecolor=BG)
    ax.spines[:].set_visible(False)
    ax.tick_params(colors=SUB, labelsize=22, length=0)
    return fig, ax


def key(fig, x, y):
    for i, (c, t) in enumerate(((GONE, "消えた"), (LIVE, "いまも走る"))):
        fig.text(x + i * .10, y, "● " + t, color=c, fontsize=26)


def save(fig, name, credit=CREDIT):
    fig.text(.04, .025, credit, color=SUB, fontsize=15)
    fig.savefig(OUT / name, dpi=100, facecolor=BG)
    plt.close(fig)


def national():
    if "JP_ADMIN_DIR" not in os.environ:
        return
    import geopandas as gpd
    import pandas as pd
    import shapely
    g = pd.read_parquet(Path(os.environ["JP_ADMIN_DIR"]) / "prefectures.parquet", columns=["geometry"])
    geo = gpd.GeoSeries(shapely.from_wkb(g.geometry))
    rough, fine = geo.simplify(.01), geo.simplify(.0005)
    fig = plt.figure(figsize=(19.2, 10.8), facecolor=BG)
    views = (([.02, .07, .52, .80], (129.0, 146.0, 31, 45.7), 1.25), ([.56, .07, .42, .66], (139.30, 140.30, 35.20, 35.80), 1.23),
             ([.03, .62, .15, .20], (127.55, 127.95, 26.05, 26.40), 1.11))
    off = {"姫路": (0, 16, "center"), "大阪モノレール": (10, -40, "right"), "スカイレール": (-14, 2, "right"),
           "北九州モノレール": (-12, -40, "center"), "犬山": (0, 16, "center"), "東山公園": (4, -38, "left"),
           "上野": (12, 8, "left"), "東京モノレール": (10, -40, "center"), "よみうりランド": (-10, 16, "center"),
           "向ヶ丘遊園": (-24, -40, "center"), "多摩モノレール": (14, 10, "left"), "ドリームランド": (14, 4, "left"),
           "湘南モノレール": (14, -20, "left"), "ディズニーリゾートライン": (70, 16, "center"),
           "千葉モノレール": (0, -40, "center"), "ゆいレール": (0, 14, "center")}
    for i, (box, (x0, x1, y0, y1), asp) in enumerate(views):
        ax = fig.add_axes(box, facecolor=BG)
        (fine if i else rough).plot(ax=ax, color=LAND, edgecolor=LAND, linewidth=.8)
        ax.set(xlim=(x0, x1), ylim=(y0, y1), xticks=[], yticks=[], aspect=asp)
        ax.spines[:].set_color(SUB if i else BG)
        for r in rows:
            kanto = 139.3 < r["lon"] < 140.3
            if not (x0 < r["lon"] < x1 and y0 < r["lat"] < y1):
                continue
            c = GONE if r["closed"] else LIVE
            ax.scatter(r["lon"], r["lat"], s=60 if (kanto and i == 0) else 260, color=c, edgecolor=BG, linewidth=1.5, zorder=3)
            if kanto and i == 0:
                continue
            dx, dy, ha = off[r["name"]]
            ax.annotate(r["name"], (r["lon"], r["lat"]), (dx, dy), textcoords="offset points", ha=ha, color=c, fontsize=21, weight="bold")
    fig.text(.04, .92, "モノレール 16 本のうち 8 本が消えた", color=FG, fontsize=38, weight="bold", va="center")
    key(fig, .74, .905)
    fig.text(.565, .75, "東京のまわり (9 本)", color=SUB, fontsize=22)
    save(fig, "map-national.png", CREDIT + "。点は路線の真ん中のおおよその位置。県の形: 令和 2 年国勢調査の境界 (総務省統計局、CC BY 4.0) を加工")


def yearly():
    fig, ax = frame("年末に走っていたモノレールの数は、いま 1966 年と同じ 8 本")
    ys = list(range(1957, 2027))
    n = [len(count.running(rows, min(dt.date(y, 12, 31), count.TODAY))) for y in ys]
    ax.bar(ys, n, color="#4a5870", width=.8)
    for y in (1966, 2026):
        ax.bar(y, n[ys.index(y)], color=LIVE, width=.8)
    for y, t in ((1966, "1966 年\n8 本"), (1981.3, "1978〜84 年\n5 本"), (2005, "2003〜07 年\nいちばん多い 11 本"), (2026, "2026 年\n8 本")):
        ax.text(y, n[ys.index(int(y))] + .25, t, ha="center", color=FG, fontsize=23)
    ax.axvline(1972.5, color=GONE, lw=2, ls="--", ymax=.86)
    ax.text(1973, 11.4, "1972 年\nモノレールを助ける法律", color=GONE, fontsize=22, va="center")
    ax.set(ylim=(0, 13), xlim=(1956, 2028.5), yticks=[0, 4, 8, 12])
    ax.grid(axis="y", color=LAND)
    ax.set_axisbelow(True)
    save(fig, "yearly.png", CREDIT + "。休止中の路線と 1970 年の万博のモノレールは数えていない")


def lengths():
    fig, ax = frame("2 km より短い 6 本はすべて消え、6 km より長い 7 本はすべて走る", (.23, .08, .72, .77))
    s = sorted(rows, key=lambda r: r["length_km"])
    for i, r in enumerate(s):
        c = GONE if r["closed"] else LIVE
        ax.barh(i, r["length_km"], color=c, height=.68)
        ax.text(r["length_km"] + .25, i, f"{r['length_km']:.1f} km", va="center", color=FG, fontsize=20)
    ax.set_yticks(range(len(s)), [r["name"] for r in s], color=FG, fontsize=20)
    ax.set_xticks([])
    ax.invert_yaxis()
    key(fig, .74, .60)
    save(fig, "lengths.png")


def costs():
    colors = {"地下鉄": "#b08cff", "モノレール": LIVE, "新交通": "#6ddc9a", "路面電車": "#ffd166"}
    fig, ax = frame("1 km あたりの建設費 (2023 年度の物価にそろえた)", (.30, .10, .64, .74))
    s = sorted(cost.table(), key=lambda r: r["per_km_2023"])
    for i, r in enumerate(s):
        ax.barh(i, r["per_km_2023"], color=colors[r["kind"]], height=.66)
        ax.text(r["per_km_2023"] + 5, i, f"約 {r['per_km_2023']:.0f} 億円", va="center", color=FG, fontsize=23)
    ax.set_yticks(range(len(s)), [f"{r['kind']}  {r['name']} ({r['fy']})" for r in s], color=FG, fontsize=20)
    ax.set(xticks=[], xlim=(0, 460))
    ax.invert_yaxis()
    save(fig, "costs.png", "かっこ内は開業の年度。日本地下鉄協会、北九州市、沖縄県、宇都宮ライトレールなどの資料の額を、国土交通省の建設工事費デフレーター (土木総合) で換算")


national()
yearly()
lengths()
costs()
