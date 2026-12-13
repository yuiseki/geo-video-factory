"""Write the models under the east exit of Shibuya Station for the x-ray trial (chapter 6), one GLB per object:

    python projects/_ideas/shibuya-complex-valley/trial/make_underground.py

Out: trial/out/underground/manifest.json (geo-video-factory.plateau-3d/1). Give its plateauBuildings entry
heightOffset 0, appearance false and xray, last in the list. Heights are metres above sea level, as the renderer's
terrain is; the ground is read from the point cloud (out/pointcloud/valley_1m.npz) at each object's centre.

Sizes from the official figures (research/reasons-facts.md): the storage tank about 25 m down, 45 m north-south and
22 m east-west (Tokyu and UR, 2020-08-19); the river moved over about 160 m, about 10 m wide, 3 to 4 m under the
floor (Shibuya Keizai Shimbun). Places and the depths of the plaza and the river are schematic: draw them as 模式図.
"""
import json
import sys
from pathlib import Path

import numpy as np
from pyproj import Transformer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "packages" / "pipeline"))
from geo.lidar_viaduct import glb_from_ecef  # noqa: E402

OUT = HERE / "out" / "underground"
# name, centre [lon, lat], (east-west m, north-south m), (top, bottom) in metres below the ground, colour
OBJECTS = [
    ("river", [139.70285, 35.6591], (10, 160), (1.0, 4.0), "#3fa9f5"),
    ("plaza", [139.70265, 35.6591], (40, 70), (5.0, 12.0), "#f2c14e"),
    ("tank", [139.70265, 35.6591], (22, 45), (13.0, 25.0), "#1f5fbf"),
]


def box_triangles(cx, cy, w, l, z0, z1):
    """A closed box, (12, 3, 3), counter-clockwise seen from outside."""
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - l / 2, cy + l / 2
    v = {(i, j, k): (x, y, z) for i, x in enumerate((x0, x1)) for j, y in enumerate((y0, y1)) for k, z in enumerate((z0, z1))}
    quads = [((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), ((0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)),
             ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), ((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)),
             ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1))]
    tris = []
    for a, b, c, d in quads:
        tris += [(v[a], v[b], v[c]), (v[a], v[c], v[d])]
    return np.array(tris, dtype=np.float64)


def main():
    d = np.load(HERE / "out" / "pointcloud" / "valley_1m.npz")
    dtm, x0, y1, res, epsg = d["dtm"], float(d["x0"]), float(d["y1"]), float(d["res"]), int(d["epsg"])
    to_xy = Transformer.from_crs(4326, epsg, always_xy=True)
    to_ecef = Transformer.from_crs(epsg, 4978, always_xy=True)   # (x, y, height) taken as on the ellipsoid
    (OUT / "models").mkdir(parents=True, exist_ok=True)
    tiles = []
    for name, (lon, lat), (w, l), (top, bottom), colour in OBJECTS:
        cx, cy = to_xy.transform(lon, lat)
        ground = float(dtm[int((y1 - cy) / res), int((cx - x0) / res)])
        tris = box_triangles(cx, cy, w, l, ground - bottom, ground - top)
        p = tris.reshape(-1, 3)
        ex, ey, ez = to_ecef.transform(p[:, 0], p[:, 1], p[:, 2])
        ecef = np.column_stack([ex, ey, ez]).reshape(-1, 3, 3)
        rtc = ecef.reshape(-1, 3).mean(axis=0).round(3).tolist()
        rgb = tuple(int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
        (OUT / "models" / f"{name}.glb").write_bytes(glb_from_ecef(ecef, rtc, rgb))
        tiles.append({"kind": "underground", "glb": f"models/{name}.glb", "rtc": rtc, "ids": [name]})
        print(f"{name}: ground {ground:.1f} m, {ground - bottom:.1f} to {ground - top:.1f} m")
    manifest = {"format": "geo-video-factory.plateau-3d/1", "source": "schematic, official sizes",
                "center": OBJECTS[2][1], "tiles": tiles}
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
