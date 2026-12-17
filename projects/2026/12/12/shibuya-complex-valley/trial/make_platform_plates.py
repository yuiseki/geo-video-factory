"""The platforms of Shibuya Station as plates stacked by floor, a schematic for chapter 2:

    python3 make_platform_plates.py

Out: trial/out/plates/<name>/manifest.json, one plate per line, out/plates/section (a wall of earth behind them) and
out/plates/core (chapter 5's vertical passage).

The floors come from research/reasons-facts.md [N9]: 3F 銀座線; 2F JR 山手線, JR 埼京線, 京王井の頭線; B3 半蔵門線・田園都市線;
B5 副都心線・東横線. A company's 「何階」 is not a shared height, so the plates stand at equal steps per floor
(FLOOR_M), over or under the ground at the station, not at the platforms' real heights or places: each plate runs
east-west, the ones on the same floor side by side, west to east as their lines lie, like a section of a building. The wall of earth stands north of them, from the
ground down below the deepest plate, so a view from the south shows which plates are under the ground.
"""
import json
import sys
from pathlib import Path

import numpy as np
from pyproj import Transformer
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[5] / "packages" / "pipeline"))
from geo.lidar_viaduct import glb_from_ecef  # noqa: E402

OUT = HERE / "out" / "plates"
STATION = (139.7016, 35.6582)
FLOOR_M = 5.0
LENGTH, WIDTH, THICK = 50.0, 20.0, 2.0     # east-west, north-south, up-down m
# name, floor (B3 = -3), east of the station m, colour (the opening's line colours); west to east as on the ground
PLATES = [
    ("ginza", 3, 40, "#ff7900"),
    ("inokashira", 2, -55, "#b46ad1"),
    ("saikyo", 2, 0, "#00ac9a"),
    ("yamanote", 2, 55, "#9acd32"),
    ("hanzomon", -3, 0, "#8f76d6"),
    ("fukutoshin", -5, 30, "#9c5e31"),
]
# chapter 5: a vertical passage (an urban core, schematic: not any one building), from the deepest platform up to the
# uplands' height; centre [lon, lat], side m, top m above sea level; pink like the opening's pedestrian decks
CORE = ([139.7030, 35.6588], 10.0, 34.0, "#ff6ec7")
WALL = (0.00025, 110.0, -25.0)   # north of the station deg, half its length m, its base m


def box(cx, cy, w, l, z0, z1):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - l / 2, cy + l / 2
    v = {(i, j, k): (x, y, z) for i, x in enumerate((x0, x1)) for j, y in enumerate((y0, y1)) for k, z in enumerate((z0, z1))}
    quads = [((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)),
             ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), ((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)),
             ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))]
    return np.array([t for a, b, c, d in quads for t in ((v[a], v[b], v[c]), (v[a], v[c], v[d]))], dtype=np.float64)


def write(name, tris, colour, to_ecef, centre):
    p = tris.reshape(-1, 3)
    ex, ey, ez = to_ecef.transform(p[:, 0], p[:, 1], p[:, 2])
    ecef = np.column_stack([ex, ey, ez]).reshape(-1, 3, 3)
    rtc = ecef.reshape(-1, 3).mean(axis=0).round(3).tolist()
    out = OUT / name
    (out / "models").mkdir(parents=True, exist_ok=True)
    (out / "models" / f"{name}.glb").write_bytes(glb_from_ecef(ecef, rtc, tuple(int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5))))
    manifest = {"format": "geo-video-factory.plateau-3d/1", "source": "schematic: the floors of the platforms ([N9])",
                "center": list(centre), "tiles": [{"kind": "plate", "glb": f"models/{name}.glb", "rtc": rtc, "ids": [name]}]}
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    d = np.load(HERE / "out" / "pointcloud" / "valley_1m.npz")
    x0, y1, res, epsg = float(d["x0"]), float(d["y1"]), float(d["res"]), int(d["epsg"])
    dtm = ndimage.median_filter(d["dtm"], size=5)
    to_xy = Transformer.from_crs(4326, epsg, always_xy=True)
    to_ecef = Transformer.from_crs(epsg, 4978, always_xy=True)
    ground_at = lambda x, y: float(dtm[int((y1 - y) / res), int((x - x0) / res)])  # noqa: E731
    sx, sy = to_xy.transform(*STATION)
    g = ground_at(sx, sy)
    for name, floor, east, colour in PLATES:
        top = g + (floor - 0.5) * FLOOR_M if floor > 0 else g + floor * FLOOR_M
        write(name, box(sx + east, sy, LENGTH, WIDTH, top - THICK, top), colour, to_ecef, STATION)
        print(f"{name}: floor {floor}, top {top:.1f} m (ground {g:.1f} m)")
    (clon, clat), side, ctop, colour = CORE
    cx, cy = to_xy.transform(clon, clat)
    bottom = g - 5 * FLOOR_M - THICK
    write("core", box(cx, cy, side, side, bottom, ctop), colour, to_ecef, [clon, clat])
    print(f"core: {bottom:.1f} to {ctop:.1f} m")
    north, half, base = WALL
    wx, wy = to_xy.transform(STATION[0], STATION[1] + north)
    xs = np.linspace(wx - half, wx + half, int(2 * half / 2))
    tops = [ground_at(x, wy) for x in xs]
    wall = []
    for i in range(len(xs) - 1):
        a0, a1, b0, b1 = (xs[i], wy, base), (xs[i + 1], wy, base), (xs[i], wy, tops[i]), (xs[i + 1], wy, tops[i + 1])
        wall += [(a0, a1, b1), (a0, b1, b0), (a0, b0, b1), (a0, b1, a1)]   # both faces
    write("section", np.array(wall, dtype=np.float64), "#a0703c", to_ecef, STATION)
    print(f"section: ground {min(tops):.1f} to {max(tops):.1f} m, base {base} m")


if __name__ == "__main__":
    main()
