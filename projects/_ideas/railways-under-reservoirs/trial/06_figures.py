"""図を作る。先に 03_lines.py と 05_stations.py を実行する。
systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル>
入力: research/*.csv、lines.geojson、lakes.gpkg、旧版地図 (oldmap.py)、OSM の海岸線 coast.geojsonseq
  (osmium tags-filter japan-260831.osm.pbf w/natural=coastline のあと osmium export)、国土地理院の標高タイル (dem5a_png、八ッ場の断面)
出力: trial/out/*.png (どれも 1 MB 以下)
"""
import csv, io, json, math, subprocess
from functools import lru_cache
from pathlib import Path
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import shape, box
import oldmap

HERE = Path(__file__).resolve().parents[1]; ROOT = HERE.parents[2]
C = ROOT / "tmp/.cache/railways-under-reservoirs"; OUT = HERE / "trial/out"; OUT.mkdir(exist_ok=True)
FP = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
matplotlib.font_manager.fontManager.addfont(FP); plt.rcParams["font.family"] = "Noto Sans CJK JP"
ST = list(csv.DictReader(open(HERE / "research/stations.csv", encoding="utf8")))
LN = {f["properties"]["dam"]: shape(f["geometry"]) for f in json.load(open(HERE / "research/lines.geojson", encoding="utf8"))["features"]}
LK = gpd.read_file(C / "lakes.gpkg")
F = lambda s: ImageFont.truetype(FP, s)


def save(im, name):
    im.convert("RGB").quantize(160, dither=0).save(OUT / name, optimize=True); print(name, (OUT / name).stat().st_size // 1024, "KB")


def overlay(name, sid, lon, lat, wm, hm, res, dam, title, credit, lakes):
    im, f = oldmap.crop(sid, lon, lat, wm, hm, res)
    im = Image.blend(im, Image.new("RGB", im.size, "white"), .15)
    dy = hm / 111000 / 2; dx = dy * wm / hm / math.cos(math.radians(lat))
    m = Image.new("L", im.size); d = ImageDraw.Draw(m)
    for g in LK[LK.lake.isin(lakes)].cx[lon - dx:lon + dx, lat - dy:lat + dy].geometry:
        for p in getattr(g, "geoms", [g]):
            q = np.array(p.exterior.coords); d.polygon(list(zip(*f(q[:, 0], q[:, 1]))), fill=105)
    im = Image.composite(Image.new("RGB", im.size, (20, 110, 230)), im, m); d = ImageDraw.Draw(im)
    g = LN[dam]
    for p in getattr(g, "geoms", [g]):
        q = np.array(p.coords); xy = list(zip(*f(q[:, 0], q[:, 1]))); d.line(xy, fill="white", width=11, joint="curve"); d.line(xy, fill=(215, 25, 28), width=6, joint="curve")
    for s in ST:
        if s["dam"] == dam:
            x, y = f(float(s["lon"]), float(s["lat"])); d.ellipse([x - 13, y - 13, x + 13, y + 13], fill="white", outline="black", width=4)
            t = s["station"].split(" ")[0] + "駅"; d.text((x + 20, y - 46), t, font=F(34), fill="black", stroke_width=5, stroke_fill="white")
    W, H = im.size; d.rectangle([0, 0, W, 62], fill="white"); d.text((16, 6), title, font=F(34), fill="black")
    k = 1000 / res; d.rectangle([W - k - 40, H - 80, W - 20, H - 34], fill="white"); d.line([(W - k - 30, H - 44), (W - 30, H - 44)], fill="black", width=6); d.text((W - k / 2 - 60, H - 80), "1 km", font=F(24), fill="black")
    d.rectangle([0, H - 30, W, H], fill="white"); d.text((8, H - 28), credit, font=F(18), fill="black")
    save(im, name)


CR = "五万分一地形圖 (陸地測量部、スタンフォード大学公開)、湖 © OpenStreetMap contributors。赤は昔の線路、青はいまの湖"
overlay("map_yuda.png", "qh269yy5828", 140.853, 39.300, 6800, 3300, 5, "湯田", "錦秋湖 (湯田ダム、岩手県) と昔の横黒線", CR, ["錦秋湖"])
overlay("map_takisato.png", "bx561dj9658", 142.315, 43.434, 6200, 5600, 5, "滝里", "滝里湖 (滝里ダム、北海道) と昔の根室本線", CR, ["滝里湖"])
overlay("map_numata.png", "rv108zz9254", 141.92, 43.928, 5600, 4600, 4.5, "沼田", "ホロピリ湖 (沼田ダム、北海道) と昔の留萠鉄道", CR, ["ホロピリ湖"])
overlay("map_kusaki.png", "xt277cd7769", 139.380, 36.560, 5600, 5000, 4.5, "草木", "草木湖 (草木ダム、群馬県) と昔の足尾線", CR, ["草木湖"])
overlay("map_yamba.png", "ts682bh2068", 138.690, 36.548, 5600, 3600, 4.5, "八ッ場", "八ッ場あがつま湖 (群馬県) と昔の吾妻線", CR.replace("赤は昔の線路", "赤は昔の線路 (OSM)"), ["八ッ場あがつま湖"])

# 全国の地図
fig, ax = plt.subplots(figsize=(12, 12)); ax.set_facecolor("#dcebf5")
cs = []
for l in open(ROOT / "tmp/.cache/expressways-over-rivers/coast.geojsonseq", encoding="utf8"):
    g = shape(json.loads(l.lstrip("\x1e"))["geometry"])
    if g.geom_type == "LineString" and g.bounds[1] > 30.5 and g.length > .01: cs.append(np.array(g.simplify(.004).coords))
ax.add_collection(matplotlib.collections.LineCollection(cs, colors="#445", linewidths=.7))
LEN = {r["dam"]: float(r["km_in_lake"]) for r in csv.DictReader(open(HERE / "research/lengths.csv", encoding="utf8"))}
off = {"佐久間": (-1.2, -1.3, "right"), "長島": (.6, -1.1, "left"), "八ッ場": (-1.4, 1.5, "right"), "草木": (2.0, -.6, "left"), "大川": (1.9, .1, "left"), "湯田": (1.6, 0, "left"), "八田原": (-.4, 1.6, "right"),
       "滝里": (-3.4, -.35, "right"), "金山": (-3.4, -1.05, "right"), "沼田": (-3.4, .3, "right"), "夕張シューパロ": (1.4, -1.6, "left"), "糠平": (1.0, 1.7, "left")}
for dam, (dx, dy, ha) in off.items():
    s = [r for r in ST if r["dam"] == dam]; g = LN[dam].centroid; n = len(s)
    ax.plot([g.x, g.x + dx], [g.y, g.y + dy], color="#555", lw=1)
    ax.scatter([g.x], [g.y], s=70 + 110 * n, c="#d7191c" if not s or s[0]["cls"] == "A" else "#1f5fa8", edgecolors="white", linewidths=1.5, zorder=3)
    ax.text(g.x + dx, g.y + dy, f"{dam}ダム\n" + (f"沈んだ駅 {n}" if n else "駅は未確認"), ha=ha, va="center", fontsize=17, bbox=dict(fc="white", ec="none", alpha=.85, pad=2))
ax.set_xlim(129, 146.5); ax.set_ylim(31, 45.8); ax.set_aspect(1 / math.cos(math.radians(38))); ax.set_xticks([]); ax.set_yticks([])
ax.text(129.3, 45.6, f"湖の底に沈んだ、客を扱った駅\n見つかった {len(ST)} 駅", fontsize=22, va="top")
ax.text(129.3, 44.2, "赤: 国鉄とJR   青: 私鉄", fontsize=18, va="top")
ax.text(129.2, 31.1, "海岸線 © OpenStreetMap contributors", fontsize=11)
fig.savefig(C / "j.png", dpi=95, bbox_inches="tight"); save(Image.open(C / "j.png"), "map_japan.png")

# 深さの図 (縦は同じ縮尺)
R = sorted([r for r in ST if r["depth_mid"]], key=lambda r: -int(r["depth_mid"]))
fig, ax = plt.subplots(figsize=(14, 8))
for i, r in enumerate(R):
    m, a, b = (int(r[k]) for k in ("depth_mid", "depth_min", "depth_max"))
    ax.bar(i, -m, color="#4a90d0", width=.72); ax.plot([i, i], [-a, -b], color="black", lw=2.5)
    if r["low_m"]: v = float(r["full_m"]) - float(r["low_m"]); ax.plot([i - .36, i + .36], [-v, -v], color="#e67700", lw=3.5) if v < 60 else None
    ax.text(i, 2, f"{r['station'].split(' ')[0]}\n({r['dam']})", ha="center", va="bottom", fontsize=13); ax.text(i, -b - 2, f"約 {m} m", ha="center", va="top", fontsize=17, bbox=dict(fc="white", ec="none", pad=1))
ax.set_ylim(-118, 16); ax.set_xticks([]); ax.set_ylabel("満水の水面からの深さ (m)", fontsize=16); ax.spines[["top", "right", "bottom"]].set_visible(False)
ax.text(len(R) - .5, -84, "黒い線: 計算の幅\n橙の線: 最低水位 (これより上の駅は、水が減ると出うる)\n線路の標高を決められた駅だけ", ha="right", fontsize=15)
fig.savefig(C / "j.png", dpi=95, bbox_inches="tight"); save(Image.open(C / "j.png"), "depth.png")


@lru_cache(None)
def tile(x, y):
    b = subprocess.run(["curl", "-s", "-f", "-m", "20", f"https://cyberjapandata.gsi.go.jp/xyz/dem5a_png/15/{x}/{y}.png"], capture_output=True).stdout
    return np.asarray(Image.open(io.BytesIO(b)).convert("RGB")).astype(int) if b else None


def dem(lo, la):
    n = 2 ** 15; x = (lo + 180) / 360 * n; y = (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n
    t = tile(int(x), int(y))
    if t is None: return np.nan
    r, g, b = t[int(y % 1 * 256), int(x % 1 * 256)]; v = r * 65536 + g * 256 + b
    return np.nan if v == 2 ** 23 else (v if v < 2 ** 23 else v - 2 ** 24) * .01


# 八ッ場の谷の横断 (湖ができる前の地面が標高タイルに残っている)。旧川原湯温泉駅の少し西を南北に切る。縦横同じ縮尺
la = np.linspace(36.5405, 36.5570, 420); z = np.array([dem(138.6874, a) for a in la]); x = (la - la[0]) * 111000
fig, ax = plt.subplots(figsize=(15, 5)); ax.fill_between(x, 583, z, where=z < 583, color="#7db8e8", alpha=.8, interpolate=True); ax.fill_between(x, 440, z, color="#8a7a66")
ax.axhline(583, color="#1f5fa8", lw=1.5); ax.axhline(555.2, color="#e67700", lw=1.2, ls="--"); ax.axhline(536.3, color="#c00", lw=1.2, ls="--")
ax.text(x[-1], 586, "満水 583.0 m", ha="right", fontsize=14, color="white"); ax.text(x[-1], 558, "夏の制限水位 555.2 m", ha="right", fontsize=12, color="white"); ax.text(x[-1], 526, "最低水位 536.3 m", ha="right", fontsize=12, color="white")
i = np.nanargmin(np.abs(la - 36.5479)); print("旧線の所の地面", z[i], "谷底", np.nanmin(z))
ax.plot([x[i]], [z[i]], "o", ms=13, color="#d7191c", mec="white"); ax.annotate(f"昔の線路 約 {z[i]:.0f} m", (x[i], z[i]), (x[i] - 60, z[i] + 90), ha="right", fontsize=16, arrowprops=dict(arrowstyle="-"))
ax.set_aspect("equal"); ax.set_ylim(490, 700); ax.set_xlabel("南から北へ (m)。縦と横は同じ縮尺。標高は国土地理院の標高タイル (湖ができる前の地面)", fontsize=12)
fig.savefig(C / "j.png", dpi=95, bbox_inches="tight"); save(Image.open(C / "j.png"), "section_yamba.png")
