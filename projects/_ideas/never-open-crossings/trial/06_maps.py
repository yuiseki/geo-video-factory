"""確認用の PNG を trial/out に描く (手順は 01_fetch.py の冒頭)。

  national.png     全国の開かずの踏切 539 か所と、東京と大阪の拡大 (同じ縮尺)
  three-lines.png  西武新宿線、神奈川の JR 東海道線、大阪の阪急京都線を、同じ縮尺で並べる
  trains.png       1 日の列車の数と、混む 1 時間に閉まる分
線路と踏切は OpenStreetMap (2026-08-31、ODbL)。県の形も同じデータから作った手元の表 (環境変数 PREF_PARQUET)。
点の位置は 04_osm.py の決め方で、1 つか 2 つ隣の踏切とずれることがある。粗い位置 (city) は路線の図に描かない。
"""
import csv
import json
import math
import os
from pathlib import Path

import matplotlib.pyplot as plt
import pyarrow.parquet as pq
from matplotlib import font_manager
from matplotlib.collections import LineCollection
from shapely import from_wkb

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[3] / "tmp/.cache/never-open-crossings"
FONT = next(f for f in font_manager.findSystemFonts() if "NotoSansCJK-Bold" in f)
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
INK, RED, GREY, LAND, SEA = "#1d2a35", "#d1351b", "#a9b4bc", "#f4f1ea", "#dbe7ee"
CREDIT = "国土交通省「踏切道安全通行カルテ」(数字は2021年9月末時点) をもとに作成  © OpenStreetMap contributors"


def load():
    rows = [r for r in csv.DictReader(open(CACHE / "crossings_geo.csv")) if float(r["peak_min"] or 0) >= 40 and r["lon"]]
    for r in rows:
        r["lon"], r["lat"], r["peak"] = float(r["lon"]), float(r["lat"]), float(r["peak_min"])
    return rows


def rails():
    out = []
    for ln in open(CACHE / "osm/lines.geojsonl"):
        o = json.loads(ln)
        p = o["properties"]
        if p.get("railway") in ("rail", "light_rail") and not p.get("service"):
            out.append((p.get("name", ""), o["geometry"]["coordinates"]))
    return out


def prefs():
    t = pq.read_table(os.environ["PREF_PARQUET"], columns=["geometry"])
    return [g.simplify(0.002) for g in from_wkb(t["geometry"].to_pylist())]


def frame(ax, lon, lat, wkm, hkm):
    dy = hkm / 111.0 / 2
    dx = wkm / (111.32 * math.cos(math.radians(lat))) / 2
    ax.set_xlim(lon - dx, lon + dx)
    ax.set_ylim(lat - dy, lat + dy)
    ax.set_aspect(1 / math.cos(math.radians(lat)))
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_facecolor(SEA)
    for s in ax.spines.values():
        s.set_color(GREY)


def land(ax, geoms):
    for g in geoms:
        for poly in getattr(g, "geoms", [g]):
            ax.fill(*poly.exterior.xy, fc=LAND, ec="#c8c2b4", lw=0.5, zorder=1)


def track(ax, rl, color, lw, keep=lambda n: True, z=2):
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    seg = [c for n, c in rl if keep(n) and any(x0 < p[0] < x1 and y0 < p[1] < y1 for p in c)]
    ax.add_collection(LineCollection(seg, colors=color, linewidths=lw, zorder=z))


def scale(ax, km):
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    d = km / (111.32 * math.cos(math.radians((y0 + y1) / 2)))
    a, b = x0 + (x1 - x0) * 0.04, y0 + (y1 - y0) * 0.05
    ax.plot([a, a + d], [b, b], color=INK, lw=3, zorder=9)
    ax.text(a, b + (y1 - y0) * 0.02, f"{km} km", color=INK, fontsize=12, zorder=9)


def dots(ax, rows, s):
    ax.scatter([r["lon"] for r in rows], [r["lat"] for r in rows], s=s, c=RED, ec="white", lw=0.5, zorder=5)


def main():
    rows, rl, pf = load(), rails(), prefs()
    (HERE / "out").mkdir(exist_ok=True)

    fig = plt.figure(figsize=(16, 9), facecolor="white")
    fig.text(0.03, 0.94, "開かずの踏切 539 か所のうち 513 か所は、5 つの都府県にある", fontsize=26, color=INK)
    ax = fig.add_axes([0.03, 0.06, 0.48, 0.85])
    frame(ax, 136.8, 37.9, 1560, 1690)
    land(ax, pf)
    dots(ax, rows, 26)
    for (lon, lat, t) in ((139.35, 35.7, "東京を中心とする 70 km"), (135.35, 34.75, "大阪を中心とする 70 km")):
        box = [0.53, 0.50 if lon > 137 else 0.06, 0.44, 0.41]
        a = fig.add_axes(box)
        frame(a, lon + 0.2, lat, 70 * 1.72, 70)
        land(a, pf)
        track(a, rl, GREY, 0.6)
        dots(a, rows, 20)
        scale(a, 20)
        a.text(0.02, 0.97, t.split("を")[0] + "のまわり", transform=a.transAxes, va="top", fontsize=16, color=INK, zorder=9)
    fig.text(0.03, 0.02, CREDIT, fontsize=10, color=INK)
    fig.savefig(HERE / "out/national.png", dpi=110)

    near = [r for r in rows if r["how"] != "city"]
    pan = [
        ("西武新宿線", "52 か所。線路はほとんどが 2 本", 139.575, 35.785, lambda n: "西武新宿線" in n,
         lambda r: r["line"] == "新宿線" and r["operator"] == "西武鉄道"),
        ("JR東海道線 (神奈川県)", "", 139.52, 35.42, lambda n: "東海道本線" in n,
         lambda r: "東海道線" in r["line"] and r["pref"] == "神奈川県"),
        ("阪急京都線 (大阪府)", "", 135.575, 34.80, lambda n: "阪急電鉄京都線" in n,
         lambda r: r["line"] == "京都線" and r["operator"] == "阪急電鉄" and r["pref"] == "大阪府"),
    ]
    fig = plt.figure(figsize=(16, 9), facecolor="white")
    fig.text(0.03, 0.94, "開かずの踏切の並び方は、路線で違う (3 枚とも同じ縮尺)", fontsize=26, color=INK)
    allrows = [r for r in csv.DictReader(open(CACHE / "crossings.csv")) if float(r["peak_min"] or 0) >= 40]
    for i, (name, _, lon, lat, keep, sel) in enumerate(pan):
        a = fig.add_axes([0.03 + i * 0.32, 0.12, 0.305, 0.70])
        frame(a, lon, lat, 40, 40 * (0.70 * 9) / (0.305 * 16))
        land(a, pf)
        track(a, rl, GREY, 0.7)
        track(a, rl, INK, 2.4, keep, 3)
        dots(a, [r for r in near if sel(r)], 60)
        scale(a, 10)
        g = [r for r in allrows if sel(r)]
        two = sum(float(r["tracks"]) <= 2 for r in g)
        print(name, len(g), "線路 2 本以下", two, "点", sum(sel(r) for r in near), "列車", sorted(float(r["trains"]) for r in g)[len(g) // 2])
        a.set_title(f"{name}  {len(g)} か所\nうち線路 2 本は {two} か所", fontsize=17, color=INK, loc="left")
    fig.text(0.03, 0.04, CREDIT, fontsize=10, color=INK)
    fig.savefig(HERE / "out/three-lines.png", dpi=110)

    al = [r for r in csv.DictReader(open(CACHE / "crossings.csv")) if r["trains"]]
    fig = plt.figure(figsize=(16, 9), facecolor="white")
    fig.text(0.05, 0.93, "列車が 1 日 600 本を超えると、混む 1 時間に 40 分以上閉まる踏切が並ぶ", fontsize=25, color=INK)
    a = fig.add_axes([0.07, 0.12, 0.88, 0.76])
    for flag, c in ((False, GREY), (True, RED)):
        g = [r for r in al if (float(r["peak_min"]) >= 40) == flag]
        a.scatter([float(r["trains"]) for r in g], [float(r["peak_min"]) for r in g], s=26, c=c, alpha=0.7, lw=0)
    a.axhline(40, color=INK, lw=1.2)
    a.text(1395, 40.8, "40 分: 開かずの踏切の線", ha="right", fontsize=14, color=INK)
    a.set_xlabel("1 日に通る列車 (本)", fontsize=15)
    a.set_ylabel("混む 1 時間に閉まる時間 (分)", fontsize=15)
    a.set_xlim(0, 1400)
    a.set_ylim(0, 60)
    a.spines[["top", "right"]].set_visible(False)
    a.tick_params(labelsize=13)
    fig.text(0.05, 0.03, "国がカルテを作った 1,336 か所だけ。全国のふつうの踏切は入っていない。" + CREDIT.split("  ")[0], fontsize=10, color=INK)
    fig.savefig(HERE / "out/trains.png", dpi=110)


if __name__ == "__main__":
    main()
