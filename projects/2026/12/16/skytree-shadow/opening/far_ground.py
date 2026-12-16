"""The far ground of the 3D cuts: out/kanto_photo.png (kanto_base.py, GSI photo z12) resampled onto a square in the
local frame of the PLATEAU++ scene (east = dlon * 111320 cos(lat0), north = dlat * 110950, as pp_scene uses), and
the points compose.py marks: for each sun of sun.json, where the shadow that hides half the sun ends (trial/shadow.py
visible_end on flat ground) and where the full shadow (umbra) ends, as [e, n, z].

usage: far_ground.py <work dir> [half m] [m per px]   # writes far.png and points.json into the work dir
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "trial"))
Image.MAX_IMAGE_PIXELS = None
LON0, LAT0 = 139.8107, 35.710063
GROUND = 38.61


def main(work, half=40000.0, mpp=20.0):
    work = Path(work)
    meta = json.loads((HERE / "out" / "kanto_photo.json").read_text())
    src = np.asarray(Image.open(HERE / "out" / "kanto_photo.png").convert("RGB"))
    n = int(2 * half / mpp)
    c = (np.arange(n) + 0.5) * mpp - half
    E, N = np.meshgrid(c, -c)                      # top row = north
    lon = LON0 + E / (111_320 * math.cos(math.radians(LAT0)))
    lat = LAT0 + N / 110_950
    world = 256 * 2 ** meta["z"]
    px = (lon + 180) / 360 * world - meta["px0"]
    py = (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * world - meta["py0"]
    px = np.clip(px.astype(int), 0, src.shape[1] - 1)
    py = np.clip(py.astype(int), 0, src.shape[0] - 1)
    Image.fromarray(src[py, px]).save(work / "far.png")
    from shadow import visible_end            # noqa: E402  (imports the DEM helpers, no network)
    sun = json.loads((work / "sun.json").read_text())
    pts = []
    for az, el in zip(sun["az"], sun["el"]):
        b = math.radians((az + 180) % 360)
        for th in (0.5, 0.999):
            d, _ = visible_end(el, th)
            pts.append([d * math.sin(b), d * math.cos(b), GROUND])
    (work / "points.json").write_text(json.dumps(pts))
    print(n, "px;", len(pts), "points")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], *(float(x) for x in a[1:]))
