"""Write the models under the east exit of Shibuya Station for the x-ray trial (chapter 6), one GLB per object:

    python projects/2026/12/12/shibuya-complex-valley/trial/make_underground.py

Out: trial/out/underground/manifest.json (geo-video-factory.plateau-3d/1), all the boxes, and one manifest per object
under trial/out/underground/<name>/ so chapter 6 can bring them in one by one: river, plaza, tank, pipe (the west
exit's storage pipe) and ground (a thin sheet on the ground) and section (a wall of
earth behind the east exit's objects, its top edge on the ground). Give each
plateauBuildings entry heightOffset 0, appearance false and xray, after the buildings, the deepest first. Heights are metres above sea level, as the renderer's
terrain is; the ground is read from the point cloud (out/pointcloud/valley_1m.npz) at each object's centre.

Sizes from the official figures (research/reasons-facts.md): the storage tank about 25 m down, 45 m north-south and
22 m east-west (Tokyu and UR, 2020-08-19); the river moved over about 160 m, about 10 m wide, 3 to 4 m under the
floor (Shibuya Keizai Shimbun). The west exit's pipe holds about 4,000 m3 (Tokyo, [N6]); its place, depth and size
are not published in what we read, so it is drawn as a pipe 4.75 m across and 226 m long (4,000 m3) about 15 m down
under the west exit. Places and the depths of the plaza, the river and the pipe are schematic: draw them as 模式図.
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


# the west exit's pipe, schematic: from, to [lon, lat], diameter m, depth of its axis below the ground m, colour
PIPE = ([139.69905, 35.65905], [139.70020, 35.65725], 4.75, 15.0, "#1f5fbf")
GROUND_BOX = (139.6982, 35.6568, 139.7042, 35.6606)   # the sheet on the ground: west, south, east, north
GROUND_RES = 4.0
SECTION = (139.70300, (35.65800, 35.66020), -30.0)   # the wall of earth: its longitude, from-to latitude, base m


def tube_triangles(a, b, radius, sides=12):
    """A closed tube from a to b ((x, y, z) each), counter-clockwise seen from outside."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    axis = (b - a) / np.linalg.norm(b - a)
    u = np.cross(axis, [0, 0, 1.0]); u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    ring = [radius * (np.cos(t) * u + np.sin(t) * v) for t in np.linspace(0, 2 * np.pi, sides, endpoint=False)]
    tris = []
    for i in range(sides):
        p, q = ring[i], ring[(i + 1) % sides]
        tris += [(a + p, b + p, b + q), (a + p, b + q, a + q)]
        tris += [(a, a + q, a + p), (b, b + p, b + q)]
    return np.array(tris, dtype=np.float64)


def write_tile(out, name, tris, colour, to_ecef, centre):
    p = tris.reshape(-1, 3)
    ex, ey, ez = to_ecef.transform(p[:, 0], p[:, 1], p[:, 2])
    ecef = np.column_stack([ex, ey, ez]).reshape(-1, 3, 3)
    rtc = ecef.reshape(-1, 3).mean(axis=0).round(3).tolist()
    rgb = tuple(int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    (out / "models").mkdir(parents=True, exist_ok=True)
    (out / "models" / f"{name}.glb").write_bytes(glb_from_ecef(ecef, rtc, rgb))
    tile = {"kind": "underground", "glb": f"models/{name}.glb", "rtc": rtc, "ids": [name]}
    manifest = {"format": "geo-video-factory.plateau-3d/1", "source": "schematic, official sizes", "center": centre, "tiles": [tile]}
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    return tile


def extras(dtm, x0, y1, res, to_xy, to_ecef):
    """The west exit's pipe and the sheet on the ground, each in its own manifest."""
    from geo.lidar_viaduct import heightfield_triangles
    from scipy import ndimage
    ground_at = lambda x, y: float(dtm[int((y1 - y) / res), int((x - x0) / res)])  # noqa: E731
    (la, pa), (lb, pb), diameter, depth, colour = PIPE
    ax, ay = to_xy.transform(la, pa); bx, by = to_xy.transform(lb, pb)
    g = (ground_at(ax, ay) + ground_at(bx, by)) / 2
    write_tile(OUT / "pipe", "pipe", tube_triangles((ax, ay, g - depth), (bx, by, g - depth), diameter / 2), colour, to_ecef,
               [(la + lb) / 2, (pa + pb) / 2])
    print(f"pipe: {np.hypot(bx - ax, by - ay):.0f} m long, axis at {g - depth:.1f} m (ground {g:.1f} m)")
    w, s, e, n = GROUND_BOX
    (gx0, gy0), (gx1, gy1) = to_xy.transform(w, s), to_xy.transform(e, n)
    c0, c1, r0, r1 = int((gx0 - x0) / res), int((gx1 - x0) / res), int((y1 - gy1) / res), int((y1 - gy0) / res)
    k = int(GROUND_RES / res)
    top = ndimage.median_filter(dtm, size=5)[r0:r1:k, c0:c1:k] + 0.3
    mask = np.ones_like(top, bool)
    tris = heightfield_triangles(top, top - 0.6, mask, x0 + c0 * res, y1 - r0 * res, GROUND_RES)
    write_tile(OUT / "ground", "ground", tris, "#ffffff", to_ecef, [(w + e) / 2, (s + n) / 2])
    print(f"ground sheet: {top.shape} cells of {GROUND_RES:.0f} m")
    # the section: a wall of earth just east of the east exit's objects (behind them seen from the west), from the
    # ground down to below the tank, so the side view shows where the surface is and that all three lie under it
    lon, (la, lb), base = SECTION
    xa, ya = to_xy.transform(lon, la); xb, yb = to_xy.transform(lon, lb)
    n = int(np.hypot(xb - xa, yb - ya) / 2)
    xs, ys = np.linspace(xa, xb, n), np.linspace(ya, yb, n)
    gs = ndimage.median_filter(dtm, size=5)
    top = [float(gs[int((y1 - y) / res), int((x - x0) / res)]) for x, y in zip(xs, ys)]
    wall = []
    for i in range(n - 1):
        p0, p1 = (xs[i], ys[i]), (xs[i + 1], ys[i + 1])
        a0, a1, b0, b1 = (*p0, base), (*p1, base), (*p0, top[i]), (*p1, top[i + 1])
        wall += [(a0, a1, b1), (a0, b1, b0), (a0, b0, b1), (a0, b1, a1)]   # both faces
    write_tile(OUT / "section", "section", np.array(wall, dtype=np.float64), "#a0703c", to_ecef, [lon, (la + lb) / 2])
    print(f"section: {n * 2} m long, ground {min(top):.1f} to {max(top):.1f} m, base {base} m")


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
        write_tile(OUT / name, name, tris, colour, to_ecef, [lon, lat])
        print(f"{name}: ground {ground:.1f} m, {ground - bottom:.1f} to {ground - top:.1f} m")
    manifest = {"format": "geo-video-factory.plateau-3d/1", "source": "schematic, official sizes",
                "center": OBJECTS[2][1], "tiles": tiles}
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    extras(dtm, x0, y1, res, to_xy, to_ecef)


if __name__ == "__main__":
    main()
