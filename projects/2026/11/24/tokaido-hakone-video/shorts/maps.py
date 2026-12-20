from pathlib import Path
from functools import lru_cache
import json
import cv2
import numpy as np
from PIL import Image

cv2.setNumThreads(1)


def geo(path):
    return {
        f["properties"]["id"]: np.array(f["geometry"]["coordinates"])
        for f in json.load(open(path))["features"]
        if f["geometry"]["type"] == "LineString"
    }


rail = geo("../../tokaido-rail-hakone-bypass/routes_wgs84.geojson")
walk = geo("../../tokaido-hakone-least-cost/tokaido_hakone_wgs84.geojson")
old = rail["gotemba_kozu_numazu"]
new = rail["tokaido_rail_kozu_numazu"]
free = rail["grade_free_40m"]
cap = rail["grade_cap_35permille_smooth100m"]
foot = rail["tobler_walk_40m"]
ash = walk["ashigara_walk_odawara_mishima"]
box = walk["least_walk_odawara_mishima"]
routes = json.load(open("../out/calc/yokobashiri_sakamoto_20m.json"))
direct = np.array(routes[0]["line"])
via = np.array(routes[2]["line"])
assert round(routes[0]["km"]) == 17 and round(routes[2]["km"]) == 24


def merc(coords):
    lon, lat = np.asarray(coords).T
    return (
        np.stack(
            [(lon + 180) / 360, (1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2],
            axis=-1,
        )
        * 2**12
    )


def snap(line, point):
    return line[np.linalg.norm(line - point, axis=1).argmin()]


ogi = snap(old, [138.895275, 35.1295])
mishi = snap(new, [138.9108, 35.1264])
atami = snap(new, [139.0777, 35.1037])
got = snap(old, [138.9365, 35.3014])
centers = {
    "all": (139.04, 35.222, 0.451),
    "close": (138.903, 35.128, 0.036),
    "anc": (139.02, 35.287, 0.245),
    "ash": (139.045, 35.237, 0.385),
    "coast": (139.128, 35.178, 0.24),
}


def project(mode, coords):
    a, b, w = centers[mode]
    return (merc(coords) - merc([a, b])) * (1080 * 360 / (4096 * w)) + 540


@lru_cache(None)
def land(mode):
    a, b, w = centers[mode]
    x, y = merc([a, b])
    delta = w * 4096 / 720
    u, v = int(x - delta), int(y - delta)

    def tile(i, j):
        im = cv2.imread(f"../../../../../../tmp/.cache/gsi/dem_png/12/{i}/{j}.png")
        if im is None:
            p = Path(
                f"../../../../../../tmp/.cache/gsi/dem_png/11/{i // 2}/{j // 2}.png"
            )
            if not p.stat().st_size:
                return np.zeros((256, 256), dtype="float32")
            sub = cv2.imread(str(p))[
                j % 2 * 128 : j % 2 * 128 + 128, i % 2 * 128 : i % 2 * 128 + 128
            ]
            im = cv2.resize(sub, (256, 256), interpolation=cv2.INTER_NEAREST)
        z = (
            im[:, :, 0].astype("int32")
            + 256 * im[:, :, 1].astype("int32")
            + 65536 * im[:, :, 2].astype("int32")
        )
        return np.where(z >= 8388608, 0, z).astype("float32") * 0.01

    h = np.vstack(
        [
            np.hstack([tile(i, j) for i in range(u, int(x + delta) + 1)])
            for j in range(v, int(y + delta) + 1)
        ]
    )
    ys, xs = np.mgrid[-540:540, -540:540].astype("float32") * delta / 540
    z = cv2.remap(h, (xs + x - u) * 256, (ys + y - v) * 256, cv2.INTER_LINEAR)
    gy, gx = np.gradient(cv2.GaussianBlur(z, (5, 5), 1.2))
    shade = np.clip(1 + (gx + gy) * 0.048, 0.5, 1.52)
    tints = np.array(
        [[66, 103, 89], [63, 96, 77], [108, 122, 101], [144, 127, 122], [190, 181, 173]]
    )
    rgb = (
        np.stack([np.interp(z, [0, 150, 600, 1100, 1700], k) for k in tints.T], axis=-1)
        * shade[:, :, None]
    )
    rgb[z <= 0] = [32, 78, 96]
    return Image.fromarray(rgb.clip(0, 255).astype("uint8"))


green = "#72ffcd"
blue = "#7ad8ff"
pink = "#ff8274"


def route(d, mode, points, c, u=1, width=11):
    pts = project(mode, points)
    dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    q = dist[-1] * np.clip(u, 0, 1)
    tip = tuple(np.interp(q, dist, col) for col in pts.T)
    coords = [tuple(p) for p in pts[dist < q]] + [tip]
    if len(coords) > 1:
        d.line(coords, fill="#16161d", width=width + 6, joint="curve")
        d.line(coords, fill=c, width=width, joint="curve")
    if u < 1:
        d.ellipse((tip[0] - 13, tip[1] - 13, tip[0] + 13, tip[1] + 13), fill="white")
