"""The Ginza Line from Omotesando to Shibuya as one band at the height of its track (chapter 1), for x-ray:

    python projects/2026/12/12/shibuya-complex-valley/trial/make_ginza_ribbon.py

Out: trial/out/ginza-ribbon/ and trial/out/ginza-section/ (manifests, geo-video-factory.plateau-3d/1): the band, and a
section wall of the ground along it. Give both xray: the section first, then the viaduct, then the band.

The band follows OSM's 東京メトロ銀座線 (tunnel and viaduct alike), ordered along the line from Shibuya's west end to
the grid's east edge near Omotesando. Its height is a schematic estimate, drawn as such on screen:
- at the Omotesando end, the ground (point cloud dtm) less 8 m: 「表参道付近のトンネルは地下8m」(乗りものニュース
  2019-12-27, research/reasons-facts.md [F1]);
- at the Shibuya end, the viaduct in Shibuya Mark City: the point cloud's top there (about 27 m) less 2 m;
- straight between the two. Measured tops in between (the new station's M roof about 34 m, the viaduct deck) all lie
  within a few metres of that line, the roof above it.
"""
import json
import sys
from pathlib import Path

import numpy as np
from pyproj import Transformer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[5] / "packages" / "pipeline"))
from geo.lidar_viaduct import glb_from_ecef  # noqa: E402

PC = HERE / "out" / "pointcloud"
OUT = HERE / "out" / "ginza-ribbon"
WIDTH, THICK, STEP = 7.0, 3.0, 10.0
COLOUR = "#f39700"   # the Ginza Line's colour, as in the opening's tag
EARTH = "#a0703c"     # the cut through the ground
SECTION_BASE = 0.0     # metres above sea level, the bottom of the section wall


def write(out, name, tris, colour, epsg, centre):
    to_ecef = Transformer.from_crs(epsg, 4978, always_xy=True)
    p = tris.reshape(-1, 3)
    ex, ey, ez = to_ecef.transform(p[:, 0], p[:, 1], p[:, 2])
    ecef = np.column_stack([ex, ey, ez]).reshape(-1, 3, 3)
    rtc = ecef.reshape(-1, 3).mean(axis=0).round(3).tolist()
    (out / "models").mkdir(parents=True, exist_ok=True)
    (out / "models" / f"{name}.glb").write_bytes(glb_from_ecef(ecef, rtc, tuple(int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5))))
    manifest = {"format": "geo-video-factory.plateau-3d/1", "source": "OSM line; schematic track height; point cloud ground",
                "center": [round(centre[0], 6), round(centre[1], 6)],
                "tiles": [{"kind": name, "glb": f"models/{name}.glb", "rtc": rtc, "ids": [name]}]}
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    d = np.load(PC / "valley_1m.npz")
    dtm, dsm, x0, y1, res, epsg = d["dtm"], d["dsm"], float(d["x0"]), float(d["y1"]), float(d["res"]), int(d["epsg"])
    to_xy = Transformer.from_crs(4326, epsg, always_xy=True)
    at = lambda grid, x, y: float(grid[int((y1 - y) / res), int((x - x0) / res)])  # noqa: E731
    pts = []
    for way in json.loads((PC / "railways_osm.json").read_text())["elements"]:
        if "銀座" in way["tags"].get("name", ""):
            xs, ys = to_xy.transform([p["lon"] for p in way["geometry"]], [p["lat"] for p in way["geometry"]])
            pts += list(zip(xs, ys))
    pts = np.array(pts)
    h, w = dtm.shape
    inside = (pts[:, 0] > x0 + 5) & (pts[:, 0] < x0 + w * res - 5) & (pts[:, 1] < y1 - 5) & (pts[:, 1] > y1 - h * res + 5)
    pts = pts[inside]                                   # the point cloud's grid ends short of Omotesando Station
    west, east = pts[pts[:, 0].argmin()], pts[pts[:, 0].argmax()]
    axis = (east - west) / np.linalg.norm(east - west)
    s = (pts - west) @ axis
    order = np.argsort(s)
    pts, s = pts[order], s[order]
    # one point per STEP metres along the line: the mean of the vertices of both tracks in that bin
    bins = np.arange(0, s.max() + STEP, STEP)
    idx = np.digitize(s, bins)
    line = np.array([pts[idx == i].mean(axis=0) for i in np.unique(idx)])
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    z_west = at(dsm, *line[0]) - 2.0
    z_east = at(dtm, *line[-1]) - 8.0
    z = z_west + (z_east - z_west) * seg / seg[-1]
    ground = np.array([at(dtm, x, y) for x, y in line])
    print(f"{len(line)} points over {seg[-1]:.0f} m; track {z_west:.1f} -> {z_east:.1f} m; ground {ground.min():.1f} to {ground.max():.1f} m")

    tris = []
    for i in range(len(line) - 1):
        (xa, ya), (xb, yb) = line[i], line[i + 1]
        t = np.array([xb - xa, yb - ya]); t /= np.linalg.norm(t)
        n = np.array([-t[1], t[0]]) * WIDTH / 2
        a_l, a_r, b_l, b_r = line[i] + n, line[i] - n, line[i + 1] + n, line[i + 1] - n
        za, zb = z[i], z[i + 1]
        quad = lambda p, q, r, u: tris.extend([(p, q, r), (p, r, u)])  # noqa: E731
        top = lambda p, h: (p[0], p[1], h)  # noqa: E731
        quad(top(a_r, za), top(b_r, zb), top(b_l, zb), top(a_l, za))                                   # top
        quad(top(a_l, za - THICK), top(b_l, zb - THICK), top(b_r, zb - THICK), top(a_r, za - THICK))   # bottom
        quad(top(a_r, za - THICK), top(b_r, zb - THICK), top(b_r, zb), top(a_r, za))                   # right side
        quad(top(b_l, zb - THICK), top(a_l, za - THICK), top(a_l, za), top(b_l, zb))                   # left side
    to_ll = Transformer.from_crs(epsg, 4326, always_xy=True)
    mid = to_ll.transform(*line[len(line) // 2])
    write(OUT, "ribbon", np.array(tris, dtype=np.float64), COLOUR, epsg, mid)
    # The section: a wall along the line from the ground (dtm, every metre) down to SECTION_BASE, the earth the band
    # runs through or leaves. In x-ray before the band, where the band is inside it, it is in a tunnel.
    wall = []
    dense = np.array([np.interp(np.arange(0, seg[-1], 2.0), seg, line[:, k]) for k in (0, 1)]).T
    g = np.array([at(dtm, x, y) for x, y in dense])
    for i in range(len(dense) - 1):
        (xa, ya), (xb, yb) = dense[i], dense[i + 1]
        wall += [((xa, ya, SECTION_BASE), (xb, yb, SECTION_BASE), (xb, yb, g[i + 1])), ((xa, ya, SECTION_BASE), (xb, yb, g[i + 1]), (xa, ya, g[i]))]
        wall += [((xa, ya, SECTION_BASE), (xa, ya, g[i]), (xb, yb, g[i + 1])), ((xa, ya, SECTION_BASE), (xb, yb, g[i + 1]), (xb, yb, SECTION_BASE))]
    write(HERE / "out" / "ginza-section", "section", np.array(wall, dtype=np.float64), EARTH, epsg, mid)
    ends = [to_ll.transform(*line[0]), to_ll.transform(*line[-1])]
    print("ends", [(round(a, 5), round(b, 5)) for a, b in ends])


if __name__ == "__main__":
    main()
