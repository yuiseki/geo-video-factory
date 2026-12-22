"""How much of each Shinkansen line lies in each prefecture, and figures for two Shorts.

問い: 東海道新幹線の線路の 3 分の 1 は静岡県なのに、のぞみは 1 本も止まらない。
      東北新幹線は茨城県を 10 km 走るのに、茨城県に駅は無い。
データ: 05_detours_nationwide.py の shinkansen_tracks.json (OSM 2026-08-31)、
      県の形は /sata_hdd_24tb/hf_data/__published/jp-admin-2026-09 (国土数値情報 行政区域)、国土地理院 標高タイル
出力: tmp/.cache/route-terrain/shinkansen_by_prefecture.json と、trial/out/ の s_shizuoka_*.png、s_ibaraki_*.png
使い方: systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with numpy --with pillow --with shapely --with pyarrow python -I 07_prefecture_share.py
"""
import json
import pathlib
import sys

import pyarrow.parquet as pq
import shapely
from PIL import ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from shortsfig import CORAL, GREY, ICE, WHITE, View, blank, dot, label, line, relief, save  # noqa: E402
from terrain import REPO, Dem  # noqa: E402

CACHE, OUT = REPO / "tmp/.cache/route-terrain", HERE / "out"
PREFS = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet"
tracks = json.loads((CACHE / "shinkansen_tracks.json").read_text())
table = pq.ParquetFile(PREFS).read(columns=["pref", "geometry"]).to_pydict()
prefs = {n: shapely.from_wkb(g) for n, g in zip(table["pref"], table["geometry"])}
for g in prefs.values():
    shapely.prepare(g)


def where(lon, lat):
    p = shapely.Point(lon, lat)
    return next((n for n, g in prefs.items() if g.contains(p)), None)


# 1. 路線ごと、県ごとの線路の長さ。線の区切り 1 つを、その中点がある県に数える。
share = {}
for name, t in tracks.items():
    km, tr = {}, t["track"]
    for a, b in zip(tr, tr[1:]):
        n = where((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        km[n] = km.get(n, 0.0) + b[2] - a[2]
    stations = {}
    for s, (x, y, _) in t["stations"].items():
        stations.setdefault(where(x, y), []).append(s)
    share[name] = dict(total_km=round(tr[-1][2], 1),
                       prefectures=[dict(pref=n, km=round(v, 1), stations=stations.get(n, []))
                                    for n, v in sorted(km.items(), key=lambda kv: -kv[1]) if n])
    print(name, share[name]["total_km"], [(p["pref"], p["km"], len(p["stations"])) for p in share[name]["prefectures"]])
(CACHE / "shinkansen_by_prefecture.json").write_text(json.dumps(share, ensure_ascii=False, indent=1))


def both(draw, name):
    for text in (False, True):
        save(draw(text), OUT, f"{name}{'' if text else '_base'}.png")


def outline(d, view, pref, width=4):
    geom = shapely.simplify(prefs[pref], 0.002)
    for poly in getattr(geom, "geoms", [geom]):
        if poly.area > 0.0005:
            line(d, [view.xy(x, y) for x, y in poly.exterior.coords], WHITE, width, halo=False)


def inside(name, pref):
    """Runs of track points that lie in one prefecture."""
    runs, run = [], []
    for x, y, _ in tracks[name]["track"]:
        if where(x, y) == pref:
            run.append((x, y))
        elif run:
            runs.append(run)
            run = []
    return runs + ([run] if run else [])


def of(name, pref):
    return next(p for p in share[name]["prefectures"] if p["pref"] == pref)


# 2. 東海道新幹線と静岡県。
def shizuoka(text):
    view = View(136.6, 34.15, 139.95, 35.95)
    img = relief(view, Dem(9), high=2800)
    d = ImageDraw.Draw(img)
    outline(d, view, "静岡県")
    line(d, [view.xy(x, y) for x, y, _ in tracks["東海道"]["track"]], ICE, 9)
    for run in inside("東海道", "静岡県"):
        line(d, [view.xy(x, y) for x, y in run], CORAL, 12)
    st = tracks["東海道"]["stations"]
    for s in of("東海道", "静岡県")["stations"]:
        dot(d, view.xy(*st[s][:2]), r=11)
    if text:
        p = of("東海道", "静岡県")
        label(d, (505, 250), f"静岡県の中 {p['km']:.0f} km", 62, CORAL)
        label(d, (505, 330), f"東海道新幹線の {100 * p['km'] / share['東海道']['total_km']:.0f}%", 52, WHITE)
        label(d, (505, 900), f"駅は {len(p['stations'])} つ", 56, WHITE)
    return img


# 3. 県ごとの長さの棒。
def bars(text):
    img = blank()
    d = ImageDraw.Draw(img)
    rows = share["東海道"]["prefectures"]
    top = rows[0]["km"]
    for i, p in enumerate(rows):
        y = 230 + i * 92
        color = CORAL if p["pref"] == "静岡県" else ICE
        d.rounded_rectangle([330, y - 26, 330 + 520 * p["km"] / top, y + 26], 8, fill=color)
        if text:
            label(d, (310, y), p["pref"], 46, WHITE, "rm")
            label(d, (346 + 520 * p["km"] / top, y), f"{p['km']:.0f}", 46, color, "lm")
    if text:
        label(d, (505, 130), "東海道新幹線の線路 (km)", 52, WHITE)
    return img


# 4. 東北新幹線と茨城県。
def ibaraki(text):
    view = View(139.35, 35.85, 140.15, 36.5)
    img = relief(view, Dem(11), high=400)
    d = ImageDraw.Draw(img)
    outline(d, view, "茨城県")
    line(d, [view.xy(x, y) for x, y, _ in tracks["東北"]["track"]], ICE, 9)
    for run in inside("東北", "茨城県"):
        line(d, [view.xy(x, y) for x, y in run], CORAL, 13)
    st = tracks["東北"]["stations"]
    for s in ("大宮", "小山"):
        dot(d, view.xy(*st[s][:2]))
    if text:
        p = of("東北", "茨城県")
        for s in ("大宮", "小山"):
            x, y = view.xy(*st[s][:2])
            label(d, (x - 40, y), s, 50, WHITE, "rm")
        label(d, (700, 560), "茨城県", 56, WHITE)
        label(d, (330, 200), f"茨城県の中 {p['km']:.1f} km", 54, CORAL)
        label(d, (330, 280), f"茨城県の駅は {len(p['stations'])}", 56, WHITE)
    return img


for draw, name in ((shizuoka, "s_shizuoka_share"), (bars, "s_shizuoka_bars"), (ibaraki, "s_ibaraki_pass")):
    both(draw, name)
