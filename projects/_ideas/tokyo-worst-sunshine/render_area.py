"""Sun hours on the ground around one place, from the 23-ward tiles, with the darkest 町丁目 of the view ranked.
Dark blue 0 h to yellow 8 h, buildings grey, 町丁目 borders white, the N darkest outlined in red and numbered.
python render_area.py <out.png> <lon> <lat> [half size m] [N]
Prints every 町丁目 mostly inside the view with its 23-ward rank (rank.csv)."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_dilation

from tokyo23_sun_hours import CELL, CORE_M, KX, KY, NW, WORK

out, lon, lat = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
half = float(sys.argv[4]) if len(sys.argv) > 4 else 800.0
top_n = int(sys.argv[5]) if len(sys.argv) > 5 else 5
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

k = int(CORE_M / CELL)
# global cell index of the centre; cell (R, C) is centred at NW - (R + 0.5) * CELL
R = int((NW[1] - lat) * KY / CELL)
C = int((lon - NW[0]) * KX / CELL)
m = int(half / CELL)
r0, c0 = R - m, C - m
H = np.full((2 * m, 2 * m), np.nan, np.float32)
B = np.zeros(H.shape, bool)
Z = np.zeros(H.shape, np.int32)
for j in range(r0 // k, (r0 + 2 * m - 1) // k + 1):
    for i in range(c0 // k, (c0 + 2 * m - 1) // k + 1):
        p = WORK / "tiles" / f"{j}_{i}.npz"
        if not p.exists():
            continue
        d = np.load(p)
        a0, a1 = max(r0, j * k), min(r0 + 2 * m, (j + 1) * k)
        b0, b1 = max(c0, i * k), min(c0 + 2 * m, (i + 1) * k)
        src = (slice(a0 - j * k, a1 - j * k), slice(b0 - i * k, b1 - i * k))
        dst = (slice(a0 - r0, a1 - r0), slice(b0 - c0, b1 - c0))
        H[dst] = d["steps"][src] * float(d["step_minutes"]) / 60
        B[dst] = d["building"][src]
        Z[dst] = d["zone"][src]

zones = json.loads((WORK / "chome23.geojson").read_text())["features"]
ranks = {}
with open(WORK / "rank.csv") as f:
    for n, row in enumerate(csv.DictReader(f), 1):
        ranks[row["key"]] = (n, row)
ground = ~B & (Z > 0)
# 町丁目 whose ground lies mostly inside the view (one 町丁目 may be several polygons)
zs, counts = np.unique(Z[ground], return_counts=True)
by_key = {}
for z, c in zip(zs, counts):
    key = zones[z - 1]["properties"]["KEY_CODE"]
    by_key[key] = by_key.get(key, 0) + int(c)
listing = sorted(ranks[key] for key, c in by_key.items()
                 if key in ranks and c * CELL * CELL >= 0.8 * float(ranks[key][1]["ground_m2"]))
dark = [row["key"] for _, row in listing[:top_n]]

v = np.clip(np.nan_to_num(H) / 8.0, 0, 1)
rgb = np.stack([40 + 215 * v, 30 + 190 * v, 110 - 70 * v], -1)
rgb[B] = (150, 150, 150)
rgb[np.isnan(H)] = (0, 0, 0)
edge = np.zeros(Z.shape, bool)
edge[1:] |= Z[1:] != Z[:-1]
edge[:, 1:] |= Z[:, 1:] != Z[:, :-1]
rgb[edge] = (255, 255, 255)
keys = np.array([""] + [f["properties"]["KEY_CODE"] for f in zones])
img = Image.fromarray(rgb.astype(np.uint8))
draw = ImageDraw.Draw(img)
font = ImageFont.truetype(FONT, max(18, m // 25))
for idx, key in enumerate(dark, 1):
    inside = keys[Z] == key
    own = np.zeros(Z.shape, bool)
    own[1:] |= inside[1:] != inside[:-1]
    own[:, 1:] |= inside[:, 1:] != inside[:, :-1]
    rgb_red = binary_dilation(own, iterations=2)
    a = np.asarray(img).copy()
    a[rgb_red] = (230, 30, 30)
    img = Image.fromarray(a)
    draw = ImageDraw.Draw(img)
    r, c = np.nonzero(inside & ~B)
    if r.size:
        y, x = int(np.median(r)), int(np.median(c))
        draw.text((x, y), str(idx), font=font, fill=(255, 255, 255), stroke_width=3, stroke_fill=(200, 0, 0), anchor="mm")
img.save(out)
for idx, (n, row) in enumerate(listing, 1):
    mark = f"[{idx}] " if idx <= top_n else ""
    print(f"{mark}{row['ward']}{row['name']}  23区で {n} 位  {float(row['mean_hours']):.2f} 時間  0時間の地面 {float(row['zero_share']) * 100:.0f}%")
