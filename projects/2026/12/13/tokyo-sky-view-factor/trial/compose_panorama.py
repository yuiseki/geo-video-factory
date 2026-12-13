"""One picture of what an eye sees to the south: PLATEAU++'s textured walls, the point cloud where PLATEAU++ has nothing
(trees, decks, buildings it lacks), and the sky above the point cloud's skyline, the one the hours were computed from.

usage: compose_panorama.py <label> <plateau render.png>

Reads out/open_sky/<label>/panorama_rgba.npz (pc_panorama.py) and skylines.npz, and the PLATEAU++ render
(pp_panorama_blender.py, same angles); writes out/open_sky/<label>/panorama_composed.png (RGBA, sky transparent).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent


def under_skyline(shape, sky, lo, top, px):
    H, W = shape
    deg = (np.arange(len(sky)) + 0.5) * 360 / len(sky)
    top_el = np.interp(lo + (np.arange(W) + 0.5) / px, deg, sky, period=360)
    return (top - (np.arange(H) + 0.5) / px)[:, None] <= top_el[None, :]


def compose(pp, pc, under):
    """PLATEAU++ where it is opaque, else the point cloud, and nothing above the skyline."""
    a = pp[..., 3:] / 255.0
    rgb = pp[..., :3] * a + pc[..., :3] * (1 - a)
    out = np.zeros(pp.shape, np.uint8)
    out[..., :3] = rgb.astype(np.uint8)
    out[..., 3] = np.where(under, 255, 0)
    return out


def main(label, render):
    out = HERE / "out" / "open_sky" / label
    z = np.load(out / "panorama_rgba.npz")
    pc = z["rgba"]
    pp = np.asarray(Image.open(render).convert("RGBA"))
    sky = np.nan_to_num(np.load(out / "skylines.npz")["skyline"][0])
    px = pc.shape[1] // (int(z["hi"]) - int(z["lo"]))
    under = under_skyline(pc.shape[:2], sky, int(z["lo"]), int(z["top"]), px)
    Image.fromarray(compose(pp, pc, under)).save(out / "panorama_composed.png")
    print("composed", label, out / "panorama_composed.png")


if __name__ == "__main__":
    main(*sys.argv[1:3])
