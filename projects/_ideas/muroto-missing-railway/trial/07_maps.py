"""確認用の地図 2 枚。1: 室戸岬の手前で止まった線路と標高、2: 全国の 8 組。"""
import json
import math
import sys
from pathlib import Path

import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from shapely import wkb

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "tmp/.cache/muroto-missing-railway"
OUT = Path(__file__).parent / "out"
plt.rcParams["font.family"] = "Noto Sans CJK JP"
L = json.load(open(C / "lines.json"))
M = json.load(open(C / "model.json"))
H = np.load(C / "dem.npy")[::3, ::3]
n = 2**13
lon0, lon1 = 7136 / n * 360 - 180, 7155 / n * 360 - 180
lat = lambda y: math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n))))
fig, ax = plt.subplots(figsize=(14, 9.5), dpi=110)
ax.set_facecolor("#cfe3ee")
ax.imshow(np.where(np.isfinite(H), H, np.nan), extent=(lon0, lon1, lat(3294), lat(3281)), cmap="Greys", vmin=-200, vmax=2200, aspect="auto")


def line(p, **k):
    a = np.array([q[:2] for q in p])
    ax.plot(a[:, 0], a[:, 1], **k)


line(L["海岸"], color="#8a6d3b", lw=1.5, label="国道55号 70.9 km")
line(L["山越"], color="#8a6d3b", lw=1.5, ls=":", label="国道493号の山越え 47.3 km")
for i, k in enumerate(("甲浦-室戸", "室戸-奈半利")):
    line(M["routes"][k], color="#c0392b", lw=3, ls="--", label=None if i else "造られなかった区間 (標高から引いた仮の線、約 54 km)")
for i, k in enumerate(("後免奈半利", "牟岐阿波海南", "海部甲浦")):
    line(L[k], color="#1b4f9c", lw=4, label=None if i else "走っている、または線路がある区間")
for s, q in list(M["stops"].items()) + [(s, L["stations"][s]) for s in ("奈半利", "甲浦", "安芸")]:
    ax.plot(*q, "o", color="#c0392b" if s in M["stops"] else "#1b4f9c", ms=8)
    ax.annotate(s, q, xytext=(8, 6), textcoords="offset points", fontsize=17, weight="bold", bbox=dict(fc="white", ec="none", alpha=0.75, pad=1))
ax.set_xlim(133.85, 134.42)
ax.set_ylim(33.22, 33.66)
ax.set_aspect(1 / math.cos(math.radians(33.4)))
ax.legend(loc="upper left", fontsize=12, framealpha=1)
ax.set_title("四国の海沿いの鉄道は、室戸岬の手前で両側とも止まっている", fontsize=19)
fig.text(0.5, 0.02, "標高: 国土地理院 標高タイル　線路と道路: © OpenStreetMap contributors", ha="center", fontsize=10)
fig.savefig(OUT / "muroto-gap.png")

N = ROOT / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_Station.geojson"
S = {}
for f in json.load(open(N))["features"]:
    p, g = f["properties"], f["geometry"]["coordinates"]
    S.setdefault(p["N02_005"] + "|" + p["N02_003"], g[len(g) // 2])
at = lambda s, l: next(v for k, v in S.items() if k.startswith(s + "|") and l in k)
PAIRS = [("三厩", "津軽", "津軽中里", "津軽", 1), ("左沢", "左沢", "荒砥", "フラワー", 0), ("茂木", "真岡", "烏山", "烏山", 0), ("上総亀山", "久留里", "上総中野", "いすみ", 1),
         ("修善寺", "駿豆", "伊豆急下田", "伊豆", 0), ("九頭竜湖", "越美北", "北濃", "越美南", 0), ("甲浦", "阿佐", "奈半利", "阿佐", 0), ("宇和島", "", "宿毛", "宿毛", 0)]
fig, ax = plt.subplots(figsize=(13, 11), dpi=100)
ax.set_facecolor("#cfe3ee")
duckdb.sql("load spatial")
for (b,) in duckdb.sql(f"select st_aswkb(st_simplify(geometry, 0.01)) from '{sys.argv[1]}'").fetchall():
    g = wkb.loads(bytes(b))
    for q in getattr(g, "geoms", [g]):
        if q.geom_type == "Polygon":
            ax.fill(*np.array(q.exterior.coords).T[:2], fc="#f4f1ea", ec="#bbb", lw=0.5)
OFF = {"三厩": (-190, 0), "左沢": (-230, 10), "茂木": (40, 25), "上総亀山": (50, 0), "修善寺": (40, -40), "九頭竜湖": (-240, 40), "甲浦": (40, -50), "宇和島": (-75, -150)}
for a, la, b, lb, x in PAIRS:
    p, q = at(a, la), at(b, lb)
    c = "#c0392b" if x else "#1b4f9c"
    d = 111.2 * math.hypot((p[0] - q[0]) * math.cos(math.radians(p[1])), p[1] - q[1])
    ax.plot([p[0], q[0]], [p[1], q[1]], "-o", color=c, lw=3, ms=6)
    ax.annotate(f"{a} - {b}\n直線 {d:.1f} km", ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), xytext=OFF[a], textcoords="offset points", fontsize=15, color=c, weight="bold", arrowprops=dict(arrowstyle="-", color=c))
    print(a, b, round(d, 1))
ax.set_xlim(127.5, 146)
ax.set_ylim(30.8, 45.7)
ax.set_aspect(1 / math.cos(math.radians(37)))
ax.set_title("両側の終点まで線路があり、間がつながらなかった 8 組\n赤い 2 組は、片側が 2027 年 4 月 1 日に廃止の予定", fontsize=18)
fig.text(0.5, 0.02, "鉄道: 国土数値情報 N02-25 (国土交通省、CC BY 4.0) を加工　県の形: © OpenStreetMap contributors", ha="center", fontsize=10)
fig.savefig(OUT / "japan-eight-gaps.png")
