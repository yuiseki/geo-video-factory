"""沼田の「できなかった湖」、徳山の沈む前の空中写真、東京の 3 つの湖の移転先を描く。

再現の手順 (リポジトリの根で実行する):
1. 先に 02_numata.py を走らせる (numata_lake.npz を使う) 。dams.geojsonseq は 03_sum_map.py の手順で作る。
2. python3 projects/_ideas/dam-submerged-homes/trial/04_places.py
空中写真は国土地理院の地理院タイル gazo1 (1974 年から 1978 年の撮影)。1 枚ずつ間をあけて取る。
"""
import io
import json
import math
import time
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from PIL import Image
from shapely.geometry import shape

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache/dam-submerged-homes"
OUT = Path(__file__).resolve().parent / "out"
for p in font_manager.findSystemFonts():
    if "NotoSansCJK" in p and "Regular" in p:
        font_manager.fontManager.addfont(p)
plt.rcParams["font.family"] = "Noto Sans CJK JP"


def px(lat, lon, z):
    n = 256 * 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def mosaic(layer, ext, z, s, w, n, e):
    x0, y0 = (int(v // 256) for v in px(n, w, z))
    x1, y1 = (int(v // 256) for v in px(s, e, z))
    im = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256), "#ddd")
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            p = CACHE / "tiles" / layer / str(z) / str(x) / f"{y}.{ext}"
            if not p.exists():
                p.parent.mkdir(parents=True, exist_ok=True)
                try:
                    p.write_bytes(urllib.request.urlopen(
                        f"https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}", timeout=30).read())
                except urllib.error.HTTPError as err:
                    if err.code != 404:
                        raise
                    p.write_bytes(b"")
                time.sleep(0.2)
            if p.stat().st_size:
                im.paste(Image.open(io.BytesIO(p.read_bytes())).convert("RGB"), ((x - x0) * 256, (y - y0) * 256))
    return im, x0 * 256, y0 * 256


def lakes(name):
    for line in open(CACHE / "dams.geojsonseq", encoding="utf8"):
        f = json.loads(line.lstrip("\x1e"))
        if f["properties"].get("name") == name and "Polygon" in f["geometry"]["type"]:
            yield shape(f["geometry"])


def outline(ax, name, z, ox, oy, **kw):
    for g in lakes(name):
        for poly in getattr(g, "geoms", [g]):
            q = np.array([px(la, lo, z) for lo, la in poly.exterior.coords])
            ax.plot(q[:, 0] - ox, q[:, 1] - oy, **kw)


OUT.mkdir(exist_ok=True)
CREDIT = "国土地理院 地理院タイル"

# 沼田
d = np.load(CACHE / "numata_lake.npz")
h, m, ox, oy = d["h"], d["m"], int(d["ox"]), int(d["oy"])
gy, gx = np.gradient(h, 6.0)
hill = np.clip(.75 + .5 * (-gx - gy) / np.sqrt(1 + gx ** 2 + gy ** 2), .2, 1)
rgb = np.dstack([hill * c for c in (.93, .91, .84)])
rgb[m] = rgb[m] * .35 + np.array([.10, .42, .72]) * .65
fig, ax = plt.subplots(figsize=(10, 12), dpi=120)
ax.imshow(np.clip(rgb, 0, 1))
for n, la, lo in [("沼田駅", 36.6425, 139.0357), ("沼田の中心市街 (台地の上)", 36.6461, 139.0460), ("仮定した堤", 36.5800, 139.0500)]:
    x, y = px(la, lo, 14)
    ax.plot(x - ox, y - oy, "o", color="#c00", ms=7)
    ax.annotate(n, (x - ox, y - oy), (-70, -6) if n == "沼田駅" else (12, -4), textcoords="offset points", fontsize=14, color="#111",
                bbox=dict(fc="white", alpha=.8, lw=0, pad=2))
a = px(36.80, 138.94, 14)
b = px(36.56, 139.14, 14)
ax.set_xlim(a[0] - ox, b[0] - ox)
ax.set_ylim(b[1] - oy, a[1] - oy)
ax.axis("off")
ax.set_title("造られなかった沼田ダムの湖 (満水位 標高 375 m の再現)", fontsize=15)
ax.text(.01, .01, "標高: " + CREDIT + " / 計画の諸元: 産業計画会議 第 8 次勧告 (1959)", transform=ax.transAxes, fontsize=9)
fig.savefig(OUT / "02_numata.png", bbox_inches="tight")

# 徳山の沈む前
im, ox, oy = mosaic("gazo1", "jpg", 14, 35.66, 136.42, 35.74, 136.52)
fig, ax = plt.subplots(figsize=(12, 12), dpi=120)
ax.imshow(im)
outline(ax, "徳山湖", 14, ox, oy, color="#38bdf8", lw=2)
ax.axis("off")
ax.set_xlim(0, im.width)
ax.set_ylim(im.height, 0)
ax.set_title("沈む前の徳山村と、いまの徳山湖の岸 (水色)", fontsize=15)
ax.text(.01, .01, "写真: " + CREDIT + " (1974 年から 1978 年) / 湖岸 © OpenStreetMap contributors", transform=ax.transAxes,
        fontsize=9, color="w")
fig.savefig(OUT / "03_tokuyama_before.png", bbox_inches="tight")

# 東京の 3 つの湖と移転先
im, ox, oy = mosaic("pale", "png", 10, 35.50, 138.35, 36.00, 139.80)
fig, ax = plt.subplots(figsize=(15, 8), dpi=120)
ax.imshow(im, alpha=.75)
P = {"小河内ダム 945世帯 (1957)": (35.79, 139.05, "#c05621"), "山口貯水池 282戸 (1934)": (35.777, 139.405, "#c05621"),
     "村山貯水池 162戸 (1927)": (35.764, 139.425, "#c05621"), "清里へ 28戸 (1938)": (35.920, 138.446, "#2b6cb0"),
     "東京都庁": (35.6896, 139.6917, "#333")}
for i, (n, (la, lo, c)) in enumerate(P.items()):
    x, y = px(la, lo, 10)
    ax.plot(x - ox, y - oy, "o", color=c, ms=11)
    ax.annotate(n, (x - ox, y - oy), [(10, 10), (10, 26), (10, -28), (10, 10), (-40, -30)][i], textcoords="offset points", fontsize=13,
                bbox=dict(fc="white", alpha=.85, lw=0, pad=2))
A, B = px(35.79, 139.05, 10), px(35.920, 138.446, 10)
ax.annotate("", (B[0] - ox, B[1] - oy), (A[0] - ox, A[1] - oy), arrowprops=dict(arrowstyle="->", color="#2b6cb0", lw=2.5))
ax.axis("off")
ax.set_title("東京の水のために 3 つの湖で移った家と、清里への移住", fontsize=15)
ax.text(.01, .01, CREDIT, transform=ax.transAxes, fontsize=9)
fig.savefig(OUT / "04_tokyo.png", bbox_inches="tight")
r = 6371 * math.pi / 180
print("小河内ダムから清里駅まで直線 km",
      round(math.hypot((35.920 - 35.79) * r, (139.05 - 138.446) * r * math.cos(math.radians(35.85)))))
