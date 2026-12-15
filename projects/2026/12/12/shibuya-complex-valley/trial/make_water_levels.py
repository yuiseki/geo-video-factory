"""Where the ground lies below a level, at a few rising levels, for chapter 6's schematic of rain gathering in the
valley (not a flood forecast, and drawn as 模式図):

    python projects/2026/12/12/shibuya-complex-valley/trial/make_water_levels.py

Out: trial/out/water-levels.json, {"levels": [{"level": m, "rings": [[[lon, lat], ...], ...]}, ...]}: the outer rings
of the areas below each level that touch the valley floor at the station (pockets elsewhere, such as dips in the
uplands, are left out), from the point cloud's ground (dtm) at 4 m, closed and opened by 8 m, simplified by 3 m.
Holes are dropped: a polygon overlay has one ring.
"""
import json
from pathlib import Path

import numpy as np
from pyproj import Transformer
from rasterio import features
from rasterio.transform import from_origin
from scipy import ndimage
from shapely.geometry import Point, Polygon, shape
from shapely.ops import transform as shp_transform

HERE = Path(__file__).resolve().parent
LEVELS = [15.0, 17.0, 19.0, 21.0, 23.0]
STATION = (139.7016, 35.6582)
RES = 4.0


def main():
    d = np.load(HERE / "out" / "pointcloud" / "valley_1m.npz")
    dtm, x0, y1, res, epsg = d["dtm"], float(d["x0"]), float(d["y1"]), float(d["res"]), int(d["epsg"])
    k = int(RES / res)
    g = ndimage.median_filter(np.nan_to_num(d["dtm"], nan=99.0), size=k)[::k, ::k]
    tr = from_origin(x0, y1, RES, RES)
    to_xy = Transformer.from_crs(4326, epsg, always_xy=True)
    to_ll = Transformer.from_crs(epsg, 4326, always_xy=True)
    station = Point(*to_xy.transform(*STATION))
    out = []
    for level in LEVELS:
        below = ndimage.binary_opening(ndimage.binary_closing(g < level, iterations=2), iterations=2)
        rings = []
        for geom, val in features.shapes(below.astype(np.uint8), mask=below, transform=tr):
            poly = Polygon(shape(geom).exterior).simplify(3.0)
            if poly.area < 400 or poly.distance(station) > 60:
                continue
            ll = shp_transform(lambda x, y: to_ll.transform(x, y), poly)
            rings.append([[round(a, 6), round(b, 6)] for a, b in ll.exterior.coords])
        out.append({"level": level, "rings": rings})
        print(f"{level:.0f} m: {len(rings)} rings, {sum(len(r) for r in rings)} points")
    (HERE / "out" / "water-levels.json").write_text(json.dumps({"levels": out}), encoding="utf-8")


if __name__ == "__main__":
    main()
