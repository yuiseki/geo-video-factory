"""Picture of one computed tile: hours of sun on the ground from dark blue (0 h) to yellow (8 h), buildings grey,
町丁目 borders white. python render_tile.py <tile.npz> <out.png>"""
import sys

import numpy as np
from PIL import Image

d = np.load(sys.argv[1])
hours = d["steps"] * float(d["step_minutes"]) / 60
v = np.clip(hours / 8.0, 0, 1)
rgb = np.stack([40 + 215 * v, 30 + 190 * v, 110 - 70 * v], -1)
rgb[d["building"]] = (150, 150, 150)
z = d["zone"]
edge = np.zeros(z.shape, bool)
edge[1:] |= z[1:] != z[:-1]
edge[:, 1:] |= z[:, 1:] != z[:, :-1]
rgb[edge] = (255, 255, 255)
Image.fromarray(rgb.astype(np.uint8)).save(sys.argv[2])
