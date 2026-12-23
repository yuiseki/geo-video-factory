"""確認用の図。全国の地図 (map_japan.png)、代表の 4 県 (map_four.png)、昔と今 (then_now.png)。

再現: 05 のあとに、JP_ADMIN を 01 と同じにして、同じ囲みで python3 このファイル。
線路は国土数値情報 鉄道 N02-25 (CC BY 4.0) を tmp/.cache/lost-rail-cities/n02/ から読む。
昔の数は research/history.csv (県の統計年鑑から手で写した値)。
"""
import os
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import pandas as pd
from shapely.geometry import MultiPolygon, Polygon

ROOT = Path.cwd()
CACHE = ROOT / "tmp/.cache/capital-station-not-busiest"
HERE = ROOT / "projects/_ideas/capital-station-not-busiest"
OUT = HERE / "trial/out"
plt.rcParams["font.family"] = "Noto Sans CJK JP"
BG, LAND, INK, RED, ORG, BLUE = "#f4f1ea", "#dcd6c8", "#2b2b2b", "#c8372d", "#e39a2d", "#2f6f9f"
FIX = ["群馬県", "千葉県", "三重県", "滋賀県", "山口県"]
MOVE = ["茨城県", "福島県", "奈良県"]
SHIFT = {"前橋": (12, 8), "新前橋": (-125, 6), "高崎": (24, -4), "西船橋": (-150, 26), "船橋": (-10, 24), "津田沼": (12, -14), "千葉": (14, 10), "大津": (-105, 12), "膳所": (8, 16), "石山": (-30, -28), "瀬田": (14, -10), "草津": (24, 2), "南草津": (20, -2), "徳山": (-40, 26), "防府": (-20, -28), "新下関": (16, 6), "下関": (24, -14), "伊勢崎": (-60, 18), "新山口": (-50, 24)}
SRC = "駅別乗降客数 2024 年度、鉄道 (国土数値情報、国土交通省)、県と市の境 jp-admin-2026-09 をもとに作成"


def tidy(z, tol, small):
    """境の合わせ目に残る細かい穴と、図で見えない小さな島を落としてから粗くする。"""
    if z is None:
        return None
    out = []
    for q in getattr(z, "geoms", [z]):
        if q.geom_type == "Polygon" and q.area > small:
            holes = [h for h in q.interiors if Polygon(h).area > small]
            out.append(Polygon(q.exterior, holes).simplify(tol))
    return MultiPolygon([w for k in out for w in getattr(k, "geoms", [k])]) if out else z.simplify(tol)


def main():
    t = pd.read_csv(OUT / "ranks_2024.csv")
    d = pd.read_parquet(CACHE / "stations.parquet")
    d["muni"] = d.city.fillna(d.name_y)
    g = d.groupby(["grp"]).agg(name=("name_x", "first"), pref=("pref", "first"), n=("n2024", "sum"), lon=("lon", "mean"), lat=("lat", "mean")).reset_index()
    a = gpd.read_parquet(os.environ["JP_ADMIN"], columns=["pref", "city", "name", "ward", "geometry"]).to_crs(4326)
    a["geometry"] = a.geometry.apply(lambda z: tidy(z, 0.001, 0.00001))
    p = gpd.read_parquet(Path(os.environ["JP_ADMIN"]).with_name("prefectures.parquet")).to_crs(4326)
    p["geometry"] = p.geometry.apply(lambda z: tidy(z, 0.004, 0.0008))
    # 全国
    fig, ax = plt.subplots(figsize=(12, 12), facecolor=BG)
    col = p.pref.map(lambda x: RED if x in FIX else ORG if x in MOVE else LAND)
    p.plot(ax=ax, color=col, edgecolor="white", lw=.8)
    ax.set_xlim(128.2, 146.2)
    ax.set_ylim(30.8, 45.7)
    pos = {"群馬県": (136.0, 39.3), "千葉県": (142.0, 34.6), "三重県": (138.0, 32.6), "滋賀県": (132.4, 37.6), "山口県": (128.6, 36.0), "茨城県": (142.4, 36.2), "福島県": (142.3, 37.6), "奈良県": (132.9, 31.6)}
    lab = {"福島県": "福島県  福島 34,419\n  郡山 33,752\n  会社ごとに分けると郡山", "奈良県": "奈良県  近鉄奈良 56,935\n  王寺 51,976\n  隣の新王寺を足すと王寺"}
    for q, (x, y) in pos.items():
        r = t[t.pref == q].iloc[0]
        s = lab.get(q, f"{q}  {r.top} {r.top_n:,.0f}\n  {r.cap}の 1 番は{r.cap_top} {r.cap_n:,.0f}" + ("\n  会社ごとに分けると水戸" if q == "茨城県" else ""))
        c = p[p.pref == q].geometry.iloc[0]
        c = max(getattr(c, "geoms", [c]), key=lambda z: z.area).representative_point()
        ax.annotate(s, (c.x, c.y), (x, y), fontsize=13, color=INK, arrowprops=dict(arrowstyle="-", color=INK, lw=1), bbox=dict(fc="white", ec=RED if q in FIX else ORG, lw=1.6, pad=4))
    ax.text(128.5, 45.0, "県庁のある市の駅が、県で 1 番ではない県", fontsize=23, weight="bold", color=INK)
    ax.text(128.5, 44.35, "赤: 数え方を変えても入る 5 県", fontsize=16, color=RED, weight="bold")
    ax.text(128.5, 43.8, "橙: 数え方で入れ替わる 3 県", fontsize=16, color="#a8660b", weight="bold")
    ax.text(128.5, 43.3, "数は 2024 年度の 1 日の乗り降りの人数。沖縄県と離島の一部は枠の外", fontsize=11, color=INK)
    ax.text(128.5, 30.95, SRC, fontsize=9, color=INK)
    ax.set_aspect(1.22)
    ax.axis("off")
    fig.savefig(OUT / "map_japan.png", dpi=110, bbox_inches="tight", facecolor=BG)
    # 4 県
    n = gpd.read_file(ROOT / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_RailroadSection.geojson").set_crs(4326, allow_override=True)
    jobs = [("群馬県", "前橋市", (138.85, 139.25, 36.22, 36.52), ["高崎", "前橋", "新前橋", "伊勢崎", "渋川"], "群馬県: 高崎は幹線の分かれ目"),
            ("千葉県", "千葉市", (139.85, 140.30, 35.50, 35.90), ["西船橋", "柏", "船橋", "松戸", "千葉", "津田沼", "海浜幕張"], "千葉県: 東京に近い駅ほど多い"),
            ("滋賀県", "大津市", (135.80, 136.08, 34.92, 35.13), ["草津", "南草津", "石山", "瀬田", "大津", "膳所", "守山"], "滋賀県: 大津市の中は駅が分かれる"),
            ("山口県", "山口市", (130.85, 131.95, 33.85, 34.45), ["下関", "新山口", "徳山", "山口", "新下関", "防府"], "山口県: 県庁の近くの山口は 2,952")]
    off = pd.read_csv(OUT / "office_distance.csv").drop_duplicates("pref").set_index("pref")
    fig, axs = plt.subplots(2, 2, figsize=(16, 15), facecolor=BG)
    for ax, (q, cap, (x0, x1, y0, y1), names, ttl) in zip(axs.flat, jobs):
        ax.set_facecolor("#cfdfe6")
        a.cx[x0:x1, y0:y1].plot(ax=ax, color=LAND, edgecolor="white", lw=.5)
        k = a[(a.pref == q) & (a.city == cap)]
        k.plot(ax=ax, color="#f0dfa8", edgecolor="none")
        n.cx[x0:x1, y0:y1].plot(ax=ax, color="#777", lw=1)
        s = g[(g.pref == q) & (g.n > 0)].sort_values("n", ascending=False)
        mx = s.n.max()
        ax.scatter(s.lon, s.lat, s=1500 * s.n / mx, color=BLUE, alpha=.45, lw=0, zorder=3)
        for m in names:
            r = s[s.name == m].iloc[0]
            ax.annotate(f"{m} {r.n:,.0f}", (r.lon, r.lat), SHIFT.get(m, (6, 7)), textcoords="offset points", fontsize=14, weight="bold", color=RED if m == s.name.iloc[0] else INK, zorder=5, bbox=dict(fc="white", ec="none", alpha=.75, pad=1))
        o = off.loc[q]
        ax.scatter([o.office_lon], [o.office_lat], marker="*", s=330, color=RED, edgecolor="white", zorder=6)
        ax.set_xlim(x0, x1)
        ax.set_ylim(y0, y1)
        ax.set_aspect(1.22)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(ttl, fontsize=19, weight="bold", color=INK)
    fig.text(.5, .075, "薄い黄は県庁のある市、星は県庁。円の広さは 2024 年度の 1 日の乗り降りの人数 (県ごとに縮尺が違う)\n" + SRC, ha="center", fontsize=12, color=INK)
    fig.savefig(OUT / "map_four.png", dpi=85, bbox_inches="tight", facecolor=BG)
    # 昔と今
    h = pd.read_csv(HERE / "research/history.csv")
    fig, axs = plt.subplots(1, 2, figsize=(15, 6.5), facecolor=BG)
    for ax, (q, ns, ttl) in zip(axs, [("千葉県", ["千葉", "船橋"], "国鉄の千葉駅と船橋駅は 1970 年度に入れ替わった"), ("群馬県", ["高崎", "前橋"], "高崎駅は 1953 年から前橋駅より多い")]):
        for m, c in zip(ns, (BLUE, RED) if q == "千葉県" else (RED, BLUE)):
            x = h[(h.pref == q) & (h.station == m)]
            ax.plot(x.fy, x.per_day / 1000, "o-", color=c, lw=3)
            ax.text(x.fy.iloc[-1] + .4, x.per_day.iloc[-1] / 1000, m, color=c, fontsize=17, weight="bold", va="center")
        ax.set_ylim(0)
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
        ax.set_facecolor(BG)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_title(ttl, fontsize=16, weight="bold")
        ax.set_ylabel("1 日に乗る人 (千人)", fontsize=12)
    fig.text(.5, -.02, "千葉県統計年鑑、群馬県統計年鑑から。国鉄と JR の乗る人だけ", ha="center", fontsize=11)
    fig.savefig(OUT / "then_now.png", dpi=90, bbox_inches="tight", facecolor=BG)


if __name__ == "__main__":
    main()
