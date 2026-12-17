"""Colour the density grids of road_raster.py into transparent PNG layers for the renderer's image overlay.

One colour, one meaning, for the whole video:
  expressway  orange   national  blue   prefectural  green   municipal  white

A cell's opacity rises with the km of road in it (log scale), so a lone expressway is as visible as a
dense town. Also writes preview.png, all four layers over a dark background, to judge the look.

Usage: uv run --no-project --with numpy --with pillow python road_layers.py out/road_raster
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

COLOURS = {
    "expressway": (255, 122, 26),
    "national": (79, 195, 255),
    "prefectural": (123, 224, 123),
    "municipal": (240, 240, 240),
}
# km in one cell (about 0.4 km square) that reads as fully lit; a straight road across a cell is about 0.4 km
FULL = {"expressway": 0.25, "national": 0.25, "prefectural": 0.35, "municipal": 1.5}
# cells (0.004 degrees) each side a line is widened by; the main roads more, so they read from the far camera
WIDEN = {"expressway": 2, "national": 2, "prefectural": 1, "municipal": 1}


def widen(a: np.ndarray, r: int) -> np.ndarray:
    """Max over a (2r+1) square: lines stay visible when the far camera shrinks the image."""
    out = a.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out = np.maximum(out, np.roll(np.roll(a, dy, 0), dx, 1))
    return out


def layer(d: np.ndarray, name: str) -> Image.Image:
    a = np.clip(np.log1p(d / FULL[name] * 8) / np.log1p(8), 0, 1) ** 0.8
    a = widen(a, WIDEN[name])
    rgba = np.zeros(d.shape + (4,), np.uint8)
    rgba[..., :3] = COLOURS[name]
    rgba[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def main(out: str) -> None:
    out = Path(out)
    z = np.load(out / "density.npz")
    bbox = [float(v) for v in z["bbox"]]
    bg = Image.new("RGBA", z["municipal"].shape[::-1], (22, 22, 29, 255))
    meta = {"bbox": bbox, "layers": {}}
    for name in ["municipal", "prefectural", "national", "expressway"]:   # bottom to top
        im = layer(z[name], name)
        im.save(out / f"{name}.png", optimize=True)
        meta["layers"][name] = f"{name}.png"
        bg.alpha_composite(im)
    bg.convert("RGB").resize((bg.width // 3, bg.height // 3), Image.LANCZOS).save(out / "preview.png")
    (out / "layers.json").write_text(json.dumps(meta, indent=1))
    print(json.dumps(meta))


if __name__ == "__main__":
    main(sys.argv[1])
