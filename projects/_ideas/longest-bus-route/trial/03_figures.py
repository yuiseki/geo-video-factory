"""確認用の図を作る。route-map.png (路線と線路までの距離)、profile.png (標高と谷の断面)。

再現の手順: 02_route.py のあとに、リポジトリの根で python3 projects/_ideas/longest-bus-route/trial/03_figures.py
標高タイル (地理院 dem_png、ズーム 11 と 13) は足りない分だけ 1 枚ずつ取る。
"""
import json, math, time, urllib.request, urllib.error
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "tmp/.cache/longest-bus-route"; OUT = Path(__file__).parent / "out"
plt.rcParams["font.family"] = "Noto Sans CJK JP"
d = np.load(C / "route.npz"); st = json.load(open(OUT / "stops.json"))["stops"]
P = {s[0]: s for s in st}


def tile(z, x, y):
    f = C / f"dem/{z}_{x}_{y}.png"
    if not f.exists():
        try:
            f.write_bytes(urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{x}/{y}.png", timeout=30).read())
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            f.write_bytes(b"")
        time.sleep(0.15)
    if f.stat().st_size == 0: return np.zeros((256, 256))
    a = np.asarray(Image.open(f).convert("RGB")).astype(np.int64); v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    return np.where(v == 2 ** 23, 0, np.where(v < 2 ** 23, v, v - 2 ** 24)) * 0.01


def fx(lon, z): return (lon + 180) / 360 * 2 ** z
def fy(lat, z): return (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * 2 ** z


def mosaic(w, s, e, n, z):
    x0, x1, y0, y1 = int(fx(w, z)), int(fx(e, z)), int(fy(n, z)), int(fy(s, z))
    return np.vstack([np.hstack([tile(z, x, y) for x in range(x0, x1 + 1)]) for y in range(y0, y1 + 1)]), x0, y0


W, S, E, N, z = 135.35, 33.42, 136.35, 34.58, 11
h, x0, y0 = mosaic(W, S, E, N, z)
gy, gx = np.gradient(h, 60.0); sh = np.clip(0.75 + (-gx * 0.6 + gy * 0.6) * 0.9, 0.35, 1.05)
sea = h <= 0.5
rgb = np.dstack([sh * 0.93, sh * 0.95, sh * 0.9]); rgb[sea] = (0.80, 0.88, 0.94)
px = lambda lon, lat: ((fx(lon, z) - x0) * 256, (fy(lat, z) - y0) * 256)
fig, ax = plt.subplots(figsize=(10, 13)); ax.imshow(np.clip(rgb, 0, 1))
seg = []
for l in open(C / "osm/net.geojsonl"):
    if '"railway":"rail"' not in l: continue
    q = json.loads(l.lstrip("\x1e"))
    if q["properties"].get("service"): continue
    co = q["geometry"]["coordinates"]
    if W < co[0][0] < E and S < co[0][1] < N: seg.append([px(*c) for c in co])
ax.add_collection(LineCollection(seg, colors="#333", linewidths=1.3))
q = np.array([px(a, b) for a, b in zip(d["x"], d["y"])])
lc = LineCollection(np.stack([q[:-1], q[1:]], 1), cmap="YlOrRd", linewidths=4.5); lc.set_array(d["rd"][:-1]); lc.set_clim(0, 31); ax.add_collection(lc)
plt.colorbar(lc, ax=ax, shrink=0.45, label="いちばん近い線路までの直線距離 (km)")
for n, dx in (("大和八木駅（南）", 14), ("五条駅", 14), ("城戸", 14), ("阪本", 14), ("上野地", 14), ("十津川村役場", 14), ("本宮大社前", -14), ("新宮駅", 14)):
    a, b = px(*P[n][1:3]); ax.plot(a, b, "o", c="w", mec="k", ms=6)
    ax.text(a + dx, b, n, fontsize=12, ha="left" if dx > 0 else "right", va="center", bbox=dict(fc="w", ec="none", alpha=.8, pad=1.5))
a, b = px(W, N); c_, d_ = px(E, S); ax.set_xlim(a, c_); ax.set_ylim(d_, b); ax.axis("off")
ax.set_title("八木新宮線と、いまの線路 (黒)", fontsize=16)
fig.text(0.02, 0.01, "出典: 国土数値情報 バス停留所データ (国土交通省)、地理院タイル (標高) を加工、© OpenStreetMap contributors", fontsize=8)
fig.savefig(OUT / "route-map.png", dpi=110, bbox_inches="tight"); plt.close(fig)

fig, ax = plt.subplots(2, 1, figsize=(13, 9), gridspec_kw=dict(hspace=0.35))
s = d["s"] / 1000; ax[0].fill_between(s, d["h"], color="#8fae8b"); ax[0].plot(s, d["h"], c="#345", lw=1)
for n in ("大和八木駅（南）", "五条駅", "城戸", "天辻", "阪本", "上野地", "十津川村役場", "本宮大社前", "新宮駅"):
    k = P[n][3]; ax[0].axvline(k, c="#999", lw=.7); ax[0].text(k, 830, n, rotation=60, fontsize=9)
ax[0].set_ylim(0, 820); ax[0].set_xlabel("大和八木駅からの道のり (km)"); ax[0].set_ylabel("標高 (m)")


def section(name, half=5.0):
    lon, lat = P[name][1:3]; t = np.linspace(-half, half, 501); hs = []
    for v in t:
        o = lon + v * 1000 / (111320 * math.cos(math.radians(lat))); X, Y = fx(o, 13), fy(lat, 13)
        hs.append(tile(13, int(X), int(Y))[int(Y % 1 * 256), int(X % 1 * 256)])
    return t, np.array(hs)


for n, c in (("上野地", "#b5483a"), ("十津川村役場", "#2f6f9f"), ("五条駅", "#777")):
    t, hs = section(n); ax[1].plot(t, hs, c=c, label=f"{n}を通る東西の断面")
    print(n, "底", round(hs.min()), "m 両側の最高", round(hs[t < 0].max()), round(hs[t > 0].max()), "差", round(min(hs[t < 0].max(), hs[t > 0].max()) - hs.min()))
ax[1].legend(); ax[1].set_xlabel("停留所からの東西の距離 (km)"); ax[1].set_ylabel("標高 (m)")
fig.text(0.02, 0.01, "出典: 地理院タイル (標高) を加工、国土数値情報 (国土交通省)、© OpenStreetMap contributors", fontsize=8)
fig.savefig(OUT / "profile.png", dpi=100, bbox_inches="tight")
for n in ("五条駅", "城戸", "永谷", "天辻", "星のくに", "阪本", "上野地", "十津川村役場", "本宮大社前", "新宮駅"):
    i = int(P[n][3] * 10); print(n, P[n][3], "km 標高", round(float(d["h"][min(i, len(s) - 1)])), "線路まで", P[n][4])
i0, i1 = int(P["永谷"][3] * 10), int(P["天辻"][3] * 10)
print("永谷〜天辻", [(round(float(a), 1), round(float(b)), bool(t)) for a, b, t in zip(s[i0:i1 + 1:2], d["raw"][i0:i1 + 1:2], d["tun"][i0:i1 + 1:2])])
