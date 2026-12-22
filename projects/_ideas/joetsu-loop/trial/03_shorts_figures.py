"""Square figures for the Shorts: why the Joetsu Line makes a full circle inside the mountain.

データ: 02_loops.py の joetsu_loops.json (OSM 2026-08-31 の線、国土地理院 標高タイル DEM10B)
出力: trial/out/ に 1080x1080 の PNG。名前が _base の物は字が無い (動かして使うための下絵)。
      trial/out は .gitignore の対象なので、この台本を流して作り直す。
注意: トンネルの中の線路の高さは、前後の地上の点からの補間である (02_loops.py と同じ)。
使い方: systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with numpy --with pillow python -I 03_shorts_figures.py
"""
import json
import pathlib
import sys

from PIL import ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from shortsfig import CORAL, GREY, ICE, MINT, SAFE, WHITE, View, blank, dot, label, line, relief, save  # noqa: E402
from terrain import REPO, Dem  # noqa: E402

OUT = HERE / "out"
data = json.loads((REPO / "tmp/.cache/route-terrain/joetsu_loops.json").read_text())
old, new = data["古い線 (1931 年、ループあり)"], data["新しい線 (1967 年)"]
LOOPS = dict(zip(("湯檜曽", "松川"), old["loops"]))


def track(d, view, rows, color, width):
    """Open-air track as a solid line, tunnels as a dashed line."""
    run = [rows[0]]
    for r in rows[1:]:
        if r[2] != run[-1][2]:
            line(d, [view.xy(q[3], q[4]) for q in run + [r]], color, width, dash=(14, 12) if run[-1][2] else None)
            run = [r]
        else:
            run.append(r)
    line(d, [view.xy(q[3], q[4]) for q in run], color, width, dash=(14, 12) if run[-1][2] else None)


def both(draw, name):
    for text in (False, True):
        save(draw(text), OUT, f"{name}{'' if text else '_base'}.png")


# 1. 水上から越後中里まで: 輪のある古い線と、輪の無い新しい線。
def whole(text):
    view = View(138.815, 36.770, 139.015, 36.910)
    img = relief(view, Dem(13), low=300, high=2000)
    d = ImageDraw.Draw(img)
    track(d, view, new["profile"], ICE, 8)
    track(d, view, old["profile"], CORAL, 10)
    a, b = view.xy(*old["profile"][0][3:5]), view.xy(*old["profile"][-1][3:5])
    dot(d, a), dot(d, b)
    if text:
        label(d, (a[0] - 30, a[1] + 55), "水上", 50, WHITE, "rm")
        label(d, (b[0] + 30, b[1] - 55), "越後中里", 50, WHITE, "lm")
        for name, loop in LOOPS.items():
            x, y = view.xy(*loop["lonlat"])
            label(d, (x + (-120 if name == "湯檜曽" else 150), y + (-110 if name == "湯檜曽" else 110)), "輪", 64, CORAL)
        label(d, (500, 70), "1931 年の線", 50, CORAL)
        label(d, (500, 1030), "1967 年の線", 50, ICE)
    return img


# 2 と 3. 輪を 1 つずつ大きく。交わる所の上と下の高さ。
def loop(name):
    info = LOOPS[name]
    lon, lat = info["lonlat"]
    rows = old["profile"]
    cross = min(range(len(rows)), key=lambda i: (rows[i][3] - lon) ** 2 + (rows[i][4] - lat) ** 2)
    near = [r for r in rows if abs(r[0] - rows[cross][0]) < 4.5]
    xs, ys = [r[3] for r in near if abs(r[0] - rows[cross][0]) < 3.2], [r[4] for r in near if abs(r[0] - rows[cross][0]) < 3.2]

    def draw(text):
        view = View(min(xs) - 0.004, min(ys) - 0.003, max(xs) + 0.004, max(ys) + 0.003)
        img = relief(view, Dem(14), low=300, high=1600)
        d = ImageDraw.Draw(img)
        track(d, view, near, CORAL, 12)
        x, y = view.xy(lon, lat)
        dot(d, (x, y), MINT, 16)
        if text:
            side = 1 if x < 540 else -1
            label(d, (x + side * 40, y - 46), f"上の線路 {info['upper_m']:.0f} m", 52, MINT, "lm" if side > 0 else "rm")
            label(d, (x + side * 40, y + 46), f"下の線路 {info['lower_m']:.0f} m", 52, MINT, "lm" if side > 0 else "rm")
            label(d, (500, 1000), f"1 周 {info['lap_km']:.1f} km", 60, CORAL)
        return img
    return draw


# 4. 古い線の高さ。輪の区間に色を付ける。
def profile(text):
    img = blank()
    d = ImageDraw.Draw(img)
    rows = old["profile"]
    x0, x1, y0, y1 = SAFE[0] + 30, SAFE[2], 860, 280
    xy = lambda km, m: (x0 + km / old["km"] * (x1 - x0), y0 - (m - 400) / 300 * (y0 - y1))  # noqa: E731
    pts = [xy(r[0], r[1]) for r in rows]
    d.polygon([(x0, y0)] + pts + [(x1, y0)], fill="#34343c")
    line(d, pts, WHITE, 7, halo=False)
    for name, info in LOOPS.items():
        lon, lat = info["lonlat"]
        hits = [r for r in rows if (r[3] - lon) ** 2 + (r[4] - lat) ** 2 < 0.0004 ** 2]
        lo, hi = min(h[0] for h in hits), max(h[0] for h in hits)
        line(d, [xy(r[0], r[1]) for r in rows if lo <= r[0] <= hi], CORAL, 11, halo=False)
        if text:
            cx = (xy(lo, 0)[0] + xy(hi, 0)[0]) / 2
            label(d, (cx, xy(0, min(info["upper_m"], info["lower_m"]))[1] + 70), f"{name}の輪", 48, CORAL)
    d.line((x0, y0, x1, y0), fill=GREY, width=4)
    if text:
        label(d, (x0, y0 + 60), "水上", 50, WHITE, "lm")
        label(d, (x1, y0 + 60), "越後中里", 50, WHITE, "rm")
        top = max(rows, key=lambda r: r[1])  # the summit in the open air is Doai station; the tunnel starts right after it
        label(d, (xy(top[0], 0)[0] - 20, xy(0, top[1])[1] - 45), "土合", 50, WHITE, "rm")
        label(d, (xy(14.0, 0)[0], xy(0, 655)[1] - 75), "清水トンネル", 50, WHITE, "lm")
        label(d, (x0 + 10, xy(0, 420)[1]), "標高 400 m", 44, GREY, "lm")
        d.line((x0, xy(0, 600)[1], x1, xy(0, 600)[1]), fill=GREY, width=2)
        label(d, (x1, xy(0, 600)[1] + 34), "600 m", 44, GREY, "rm")
    return img


# 5. 同じ高さを登る坂: まっすぐ結んだ場合と、輪を描いた場合 (湯檜曽)。横と縦の比は実物と違う。
def slopes(text):
    info = LOOPS["湯檜曽"]
    img = blank()
    d = ImageDraw.Draw(img)
    x0, rise, scale = SAFE[0] + 20, 190, 235  # pixels per km along the ground
    for y, km, color, word in ((420, info["direct_km"], CORAL, "まっすぐ"), (840, info["track_km"], MINT, "輪を描く")):
        permil = abs(info["rise_m"]) / km
        d.polygon([(x0, y), (x0 + km * scale, y), (x0 + km * scale, y - rise)], fill=color)
        if text:
            label(d, (x0, y + 55), f"{word} {km:.1f} km", 50, WHITE, "lm")
            label(d, (x0, y - rise - 20), f"{permil:.0f}‰", 84, color, "lm")
    if text:
        label(d, (SAFE[2], 130), f"登る高さ {abs(info['rise_m']):.0f} m", 50, WHITE, "rm")
    return img


for draw, name in ((whole, "n3_minakami_nakazato"), (loop("湯檜曽"), "n3_loop_yubiso"), (loop("松川"), "n3_loop_matsukawa"),
                   (profile, "n3_profile"), (slopes, "n3_slopes")):
    both(draw, name)
