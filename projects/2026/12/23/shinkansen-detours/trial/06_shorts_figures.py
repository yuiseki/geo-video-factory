"""Square figures for the Shorts: where the Shinkansen takes the longest way round.

データ: 05_detours_nationwide.py の shinkansen_detours.json と shinkansen_tracks.json (OSM 2026-08-31)、
      02_profile.py の sekigahara_profiles.json、国土地理院 標高タイル、
      県の形は /sata_hdd_24tb/hf_data/__published/jp-admin-2026-09 (国土数値情報 行政区域)
出力: trial/out/ に 1080x1080 の PNG。名前が _base の物は字が無い (動かして使うための下絵)。
      trial/out は .gitignore の対象なので、この台本を流して作り直す。
使い方: systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with numpy --with pillow --with shapely --with pyarrow python -I 06_shorts_figures.py
"""
import json
import pathlib
import sys

import numpy as np
import pyarrow.parquet as pq
import shapely
from PIL import ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from shortsfig import BG, CORAL, GREY, ICE, SAFE, SIZE, WHITE, View, blank, dot, label, line, relief, save  # noqa: E402
from terrain import REPO, Dem  # noqa: E402

CACHE, OUT = REPO / "tmp/.cache/route-terrain", HERE / "out"
PREFS = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet"
tracks = json.loads((CACHE / "shinkansen_tracks.json").read_text())
detours = json.loads((CACHE / "shinkansen_detours.json").read_text())
LAND = "#34343c"


def pair(a, b):
    return next(p for p in detours["pairs"] if {p["from"], p["to"]} == {a, b})


def part(name, a, b):
    """The track of one line between two of its stations, as lon/lat."""
    st = tracks[name]["stations"]
    lo, hi = sorted((st[a][2], st[b][2]))
    return [(x, y) for x, y, km in tracks[name]["track"] if lo - 0.2 <= km <= hi + 0.2]


def both(draw, name):
    """Run a drawing function twice: without letters (base) and with them."""
    for text in (False, True):
        save(draw(text), OUT, f"{name}{'' if text else '_base'}.png")


# 1. 全国の 8 路線。北陸新幹線だけ色を変える。
def japan(text):
    view = View(128.9, 30.9, 145.9, 45.7)
    img = blank()
    d = ImageDraw.Draw(img)
    for wkb in pq.ParquetFile(PREFS).read(columns=["geometry"])["geometry"].to_pylist():
        geom = shapely.simplify(shapely.from_wkb(wkb), 0.01)
        for poly in getattr(geom, "geoms", [geom]):
            if poly.area > 0.0005:
                d.polygon([view.xy(x, y) for x, y in poly.exterior.coords], fill=LAND)
    for name, t in tracks.items():
        if name != "北陸":
            line(d, [view.xy(x, y) for x, y, _ in t["track"]], ICE, 9)
    line(d, [view.xy(x, y) for x, y, _ in tracks["北陸"]["track"]], CORAL, 11)
    if text:
        x, y = view.xy(137.2, 37.6)
        label(d, (x - 20, y - 40), "北陸新幹線", 52, CORAL, "rm")
        label(d, (130, 250), "新幹線 8 路線", 56, ICE, "lm")
    return img


# 2. 東京から新大阪: 線路とまっすぐ。
def tokyo_osaka(text):
    view = View(135.3, 34.0, 139.95, 36.1)
    img = relief(view, Dem(9), high=2800)
    d = ImageDraw.Draw(img)
    st = tracks["東海道"]["stations"]
    a, b = view.xy(*st["東京"][:2]), view.xy(*st["新大阪"][:2])
    line(d, [a, b], WHITE, 8, dash=(26, 18))
    line(d, [view.xy(x, y) for x, y in part("東海道", "東京", "新大阪")], ICE, 11)
    dot(d, a), dot(d, b)
    if text:
        p = pair("東京", "新大阪")
        label(d, (a[0] - 10, a[1] - 62), "東京", 50, WHITE, "rm")
        label(d, (b[0] + 10, b[1] + 62), "新大阪", 50, WHITE, "lm")
        label(d, (505, 870), f"まっすぐ {p['straight_km']:.0f} km", 60, WHITE)
        label(d, (505, 250), f"線路 {p['track_km']:.0f} km", 60, ICE)
    return img


# 3. 長野から富山: 全国でいちばん遠回りの組。
def nagano_toyama(text):
    view = View(137.0, 36.35, 138.45, 37.25)
    img = relief(view, Dem(10), high=2800)
    d = ImageDraw.Draw(img)
    st = tracks["北陸"]["stations"]
    a, b = view.xy(*st["長野"][:2]), view.xy(*st["富山"][:2])
    line(d, [a, b], WHITE, 8, dash=(26, 18))
    line(d, [view.xy(x, y) for x, y in part("北陸", "長野", "富山")], CORAL, 11)
    dot(d, a), dot(d, b)
    if text:
        p = pair("長野", "富山")
        label(d, (a[0] - 10, a[1] + 60), "長野", 50, WHITE)
        label(d, (b[0] + 20, b[1] + 60), "富山", 50, WHITE)
        label(d, (430, 810), f"まっすぐ {p['straight_km']:.0f} km", 60, WHITE)
        label(d, (505, 215), f"線路 {p['track_km']:.0f} km", 60, CORAL)
        label(d, (505, 960), f"{p['ratio']:.2f} 倍", 84, CORAL)
    return img


# 4. 路線ごとの遠回りの倍率。
def bars(text):
    img = blank()
    d = ImageDraw.Draw(img)
    rows = sorted(((n, pair(t["stations"][0], t["stations"][-1])) for n, t in detours["lines"].items()), key=lambda r: -r[1]["ratio"])
    top, step, x0, x1 = 170, 105, 330, 800
    for i, (name, p) in enumerate(rows):
        y = top + i * step
        color = CORAL if i == 0 else ICE
        d.rounded_rectangle((x0, y - 26, x0 + (p["ratio"] - 1) / 0.75 * (x1 - x0), y + 26), 8, fill=color)
        if text:
            label(d, (x0 - 24, y), name, 48, WHITE, "rm")
            label(d, (x0 + (p["ratio"] - 1) / 0.75 * (x1 - x0) + 20, y), f"{p['ratio']:.2f}", 48, color, "lm")
    d.line((x0, top - 50, x0, top + 7 * step + 50), fill=GREY, width=4)
    if text:
        label(d, (x0, 80), "まっすぐ = 1.00", 44, GREY)
    return img


# 5. 名古屋から京都: まっすぐ行くと越える山と、新幹線の線路の高さ。
def sekigahara(text):
    prof = json.loads((CACHE / "sekigahara_profiles.json").read_text())
    img = blank()
    d = ImageDraw.Draw(img)
    x0, x1, y0, y1 = SAFE[0] + 30, SAFE[2], 880, 260
    xy = lambda km, m, total: (x0 + km / total * (x1 - x0), y0 - m / 900 * (y0 - y1))  # noqa: E731
    for rows, total, color in ((prof["straight"]["profile"], prof["straight_km"], CORAL), (prof["東海道新幹線"]["profile"], prof["東海道新幹線"]["km"], ICE)):
        rows = [list(r) for r in rows]
        if color == ICE:  # in a tunnel the profile holds the ground above it: join the two portals instead
            open_air = [r for r in rows if not r[2]]
            for r in rows:
                if r[2]:
                    r[1] = float(np.interp(r[0], [o[0] for o in open_air], [o[1] for o in open_air]))
        pts = [xy(r[0], max(r[1], 0), total) for r in rows]
        if color == CORAL:
            d.polygon([(x0, y0)] + pts + [(x1, y0)], fill="#4a3230")
        line(d, pts, color, 9, halo=color == ICE)
    d.line((x0, y0, x1, y0), fill=GREY, width=4)
    if text:
        s, t = prof["straight"], prof["東海道新幹線"]
        px = xy(s["max_at_km"], s["max_m"], prof["straight_km"])
        label(d, (px[0] + 40, px[1] - 50), f"まっすぐ {s['max_m']:.0f} m", 56, CORAL)
        qx = xy(t["summit_at_km"], t["summit_m"], t["km"])
        d.line((qx[0], qx[1] - 10, 690, 560), fill=ICE, width=4)
        label(d, (700, 520), f"関ケ原 {t['summit_m']:.0f} m", 56, ICE)
        label(d, (x0, y0 + 60), "名古屋", 50, WHITE, "lm")
        label(d, (x1, y0 + 60), "京都", 50, WHITE, "rm")
    return img


# 6. 駅と駅の間を 1 つずつ: 線路とまっすぐ。数の問い (いちばん長い駅の間、いちばん短い駅の間) の下絵。
def segment(name, a, b, zoom, color=ICE):
    st = tracks[name]["stations"]
    pts = part(name, a, b)
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    pad = max(max(xs) - min(xs), max(ys) - min(ys)) * 0.22 + 0.004
    view = View(min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)

    def draw(text):
        img = relief(view, Dem(zoom), high=1500)
        d = ImageDraw.Draw(img)
        pa, pb = view.xy(*st[a][:2]), view.xy(*st[b][:2])
        line(d, [pa, pb], WHITE, 8, dash=(26, 18))
        line(d, [view.xy(x, y) for x, y in pts], color, 11)
        dot(d, pa), dot(d, pb)
        if text:
            p = pair(a, b)
            for q, word in ((pa, a), (pb, b)):
                up = q[1] > 540
                label(d, (min(max(q[0], 200), 800), q[1] + (-62 if up else 62)), word, 50, WHITE)
            label(d, (505, 90), f"線路 {p['track_km']:.1f} km", 60, color)
            label(d, (505, 1010), f"まっすぐ {p['straight_km']:.1f} km", 60, WHITE)
        return img
    return draw


for draw, name in ((segment("北海道", "奥津軽いまべつ", "木古内", 10), "s_longest_gap_okutsugaru_kikonai"),
                   (segment("東北", "東京", "上野", 14), "s_shortest_gap_tokyo_ueno"),
                   (segment("東海道", "米原", "京都", 10), "s_tokaido_longest_gap_maibara_kyoto"),
                   (segment("山陽", "新下関", "小倉", 12, CORAL), "s_kanmon_shinshimonoseki_kokura"),
                   (segment("東海道", "東京", "名古屋", 8), "s_tokyo_nagoya"),
                   (segment("東北", "大宮", "郡山", 9), "s_straightest_omiya_koriyama")):
    both(draw, name)

for draw, name in ((japan, "n1_japan_lines"), (tokyo_osaka, "n1_tokyo_osaka"), (nagano_toyama, "n1_nagano_toyama"),
                   (bars, "n1_ratio_bars"), (sekigahara, "n2_sekigahara_profile")):
    both(draw, name)
assert BG and SIZE
