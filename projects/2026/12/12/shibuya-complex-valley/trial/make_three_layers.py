"""The three layers where Route 246 crosses under the JR line and the Shuto Expressway, south of Shibuya Station
(chapter 4), one GLB per layer, each its own plateauBuildings entry so they can come in one by one:

    python projects/2026/12/12/shibuya-complex-valley/trial/make_three_layers.py

Out: trial/out/layer-{road,jr,shuto}/manifest.json (geo-video-factory.plateau-3d/1).

- Shuto Expressway: the point cloud's cells within 10 m of OSM's 首都高速3号渋谷線 standing 12 m or more above the ground.
- JR line: cells within 10 m (and 80 m of the crossing) of OSM's 山手線, 山手貨物線 and 埼京線 standing 5 to 12 m above the ground (the expressway
  over them is higher), plus the cells under the expressway, which take the nearest JR cell's top.
- Route 246: a slab on the ground (the point cloud's dtm) within 14 m of OSM's 玉川通り.
The point cloud sees tops: lamps, railings and catenary poles stand 1 to 4 m over the deck (research/reasons-facts.md,
[PC]); the median over 7 x 7 cells takes most of them out. Only the box around the crossing is kept.
"""
import json
import sys
from pathlib import Path

import numpy as np
from pyproj import Transformer
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[5] / "packages" / "pipeline"))
from geo.lidar_viaduct import glb_from_ecef, heightfield_triangles, smooth_top  # noqa: E402

PC = HERE / "out" / "pointcloud"
CROSSING = (139.7019, 35.6577)
HALF_M = 150
COLOURS = {"road": "#8a8f98", "jr": "#9acd32", "shuto": "#f2f2f2"}


def rasterize(ways, keep, to_xy, x0, y1, res, shape):
    out = np.zeros(shape, bool)
    for way in ways:
        if not keep(way.get("tags", {})):
            continue
        xs, ys = to_xy.transform([p["lon"] for p in way["geometry"]], [p["lat"] for p in way["geometry"]])
        for (xa, ya), (xb, yb) in zip(zip(xs, ys), list(zip(xs, ys))[1:]):
            n = max(int(np.hypot(xb - xa, yb - ya) / (res / 2)), 1)
            for t in np.linspace(0, 1, n + 1):
                r, c = int((y1 - (ya + t * (yb - ya))) // res), int((xa + t * (xb - xa) - x0) // res)
                if 0 <= r < shape[0] and 0 <= c < shape[1]:
                    out[r, c] = True
    return out


def write(name, tris, epsg):
    to_ecef = Transformer.from_crs(epsg, 4978, always_xy=True)
    p = tris.reshape(-1, 3)
    ex, ey, ez = to_ecef.transform(p[:, 0], p[:, 1], p[:, 2])
    ecef = np.column_stack([ex, ey, ez]).reshape(-1, 3, 3)
    rtc = ecef.reshape(-1, 3).mean(axis=0).round(3).tolist()
    colour = COLOURS[name]
    out = HERE / "out" / f"layer-{name}"
    (out / "models").mkdir(parents=True, exist_ok=True)
    (out / "models" / f"{name}.glb").write_bytes(glb_from_ecef(ecef, rtc, tuple(int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5))))
    manifest = {"format": "geo-video-factory.plateau-3d/1", "source": "point cloud nDSM and OSM, the Route 246 crossing",
                "center": list(CROSSING), "tiles": [{"kind": "layer", "glb": f"models/{name}.glb", "rtc": rtc, "ids": [name]}]}
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    d = np.load(PC / "valley_1m.npz")
    dtm, dsm, nd = d["dtm"], d["dsm"], d["ndsm"]
    x0, y1, res, epsg = float(d["x0"]), float(d["y1"]), float(d["res"]), int(d["epsg"])
    to_xy = Transformer.from_crs(4326, epsg, always_xy=True)
    cx, cy = to_xy.transform(*CROSSING)
    rr, cc = np.mgrid[0:dtm.shape[0], 0:dtm.shape[1]]
    box = (np.abs(x0 + (cc + 0.5) * res - cx) <= HALF_M) & (np.abs(y1 - (rr + 0.5) * res - cy) <= HALF_M)
    near = lambda line, m: ndimage.distance_transform_edt(~line) <= m / res  # noqa: E731
    roads = json.loads((HERE / "out" / "osm" / "roads.json").read_text())["elements"]
    rails = json.loads((PC / "railways_osm.json").read_text())["elements"]

    shuto_line = rasterize(roads, lambda t: t.get("name") == "首都高速3号渋谷線", to_xy, x0, y1, res, dtm.shape)
    shuto = box & near(shuto_line, 11) & (nd >= 12) & (nd <= 40)
    shuto = ndimage.binary_opening(ndimage.binary_closing(shuto, iterations=3), iterations=1) & box
    labels, n = ndimage.label(shuto)
    sizes = ndimage.sum_labels(np.ones_like(labels), labels, range(1, n + 1))
    shuto = np.isin(labels, 1 + np.nonzero(sizes >= 500)[0])   # no stray blocks
    jr_line = rasterize(rails, lambda t: t.get("name") in ("山手線", "山手貨物線", "埼京線", "JR埼京線") and not t.get("tunnel"),
                        to_xy, x0, y1, res, dtm.shape)
    jr_box = box & (np.hypot(x0 + (cc + 0.5) * res - cx, y1 - (rr + 0.5) * res - cy) <= 80)   # the bridge, not the station
    jr_core = jr_box & near(jr_line, 10) & (nd >= 5) & (nd < 12)
    jr = jr_box & near(jr_line, 7)        # the band of the tracks; the laser misses the deck under the expressway
    road_line = rasterize(roads, lambda t: t.get("name") == "玉川通り", to_xy, x0, y1, res, dtm.shape)
    road = box & near(road_line, 14)

    shuto_top = smooth_top(dsm, shuto, 7) - 1.0           # railings and lamps off
    jr_top = np.maximum(smooth_top(dsm, jr_core, 15) - 2.0, dtm + 6.0)   # catenary off; under the expressway the nearest deck
    road_top = ndimage.median_filter(dtm, size=5) + 0.4
    for name, mask, top, thick in (("shuto", shuto, shuto_top, 2.5), ("jr", jr, jr_top, 2.0), ("road", road, road_top, 1.2)):
        tris = heightfield_triangles(top, np.maximum(top - thick, dtm - 1.0), mask, x0, y1, res)
        write(name, tris, epsg)
        print(f"{name}: {int(mask.sum())} cells, top median {np.median(top[mask]):.1f} m, ground {np.median(dtm[mask]):.1f} m")


if __name__ == "__main__":
    main()
