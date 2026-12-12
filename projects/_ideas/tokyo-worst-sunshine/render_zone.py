"""Close-up of one 町丁目 across the tiles it lies in: hours of sun on the ground (dark blue 0 h, yellow 8 h),
buildings grey, the 町丁目 outlined in red, other borders white.
python render_zone.py <町丁目 name, e.g. 千代田区麹町三丁目> <out.png> [pad metres]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

WORK = Path(__file__).resolve().parent / "work"
name, out = sys.argv[1], sys.argv[2]
pad = float(sys.argv[3]) if len(sys.argv) > 3 else 300.0
zones = json.loads((WORK / "chome23.geojson").read_text())["features"]
ids = {i + 1 for i, f in enumerate(zones) if f["properties"]["CITY_NAME"] + (f["properties"]["S_NAME"] or "") == name}
tiles = json.loads((WORK / "tiles.json").read_text())
cell = 2.0
k = 2000
rows_j = sorted({j for j, _ in tiles})
cols_i = sorted({i for _, i in tiles})
hit = []
for j, i in tiles:
    d = np.load(WORK / "tiles" / f"{j}_{i}.npz")
    if np.isin(d["zone"], list(ids)).any():
        hit.append((j, i))
j0, j1 = min(j for j, _ in hit), max(j for j, _ in hit)
i0, i1 = min(i for _, i in hit), max(i for _, i in hit)
j0, i0, j1, i1 = j0 - 1, i0 - 1, j1 + 1, i1 + 1
H = np.zeros(((j1 - j0 + 1) * k, (i1 - i0 + 1) * k), np.float32)
B = np.zeros(H.shape, bool)
Z = np.zeros(H.shape, np.int32)
for j in range(j0, j1 + 1):
    for i in range(i0, i1 + 1):
        p = WORK / "tiles" / f"{j}_{i}.npz"
        if not p.exists():
            continue
        d = np.load(p)
        sl = (slice((j - j0) * k, (j - j0 + 1) * k), slice((i - i0) * k, (i - i0 + 1) * k))
        H[sl] = d["steps"] * float(d["step_minutes"]) / 60
        B[sl] = d["building"]
        Z[sl] = d["zone"]
inside = np.isin(Z, list(ids))
r, c = np.nonzero(inside)
m = int(pad / cell)
r0, r1, c0, c1 = max(0, r.min() - m), r.max() + m, max(0, c.min() - m), c.max() + m
H, B, Z, inside = H[r0:r1, c0:c1], B[r0:r1, c0:c1], Z[r0:r1, c0:c1], inside[r0:r1, c0:c1]
v = np.clip(H / 8.0, 0, 1)
rgb = np.stack([40 + 215 * v, 30 + 190 * v, 110 - 70 * v], -1)
rgb[B] = (150, 150, 150)
edge = np.zeros(Z.shape, bool)
edge[1:] |= Z[1:] != Z[:-1]
edge[:, 1:] |= Z[:, 1:] != Z[:, :-1]
rgb[edge] = (255, 255, 255)
own = np.zeros(Z.shape, bool)
own[1:] |= inside[1:] != inside[:-1]
own[:, 1:] |= inside[:, 1:] != inside[:, :-1]
from scipy.ndimage import binary_dilation
rgb[binary_dilation(own, iterations=2)] = (230, 30, 30)
img = Image.fromarray(rgb.astype(np.uint8))
img = img.resize((img.width * 2, img.height * 2), Image.NEAREST)
img.save(out)
g = H[inside & ~B]
print(name, "ground cells", g.size, "mean hours", round(float(g.mean()), 2), "size", img.size)
