from functools import lru_cache
from pathlib import Path
import json
import numpy as np
import cv2
from PIL import Image

cv2.setNumThreads(1)
root = Path("../../../11/24")


def geo(name):
    return {
        f["properties"]["id"]: np.array(f["geometry"]["coordinates"])
        for f in json.loads((root / name).read_text())["features"]
        if f["geometry"]["type"] == "LineString"
    }


rail = geo("tokaido-rail-hakone-bypass/routes_wgs84.geojson")
ash = geo("tokaido-hakone-least-cost/tokaido_hakone_wgs84.geojson")[
    "ashigara_walk_odawara_mishima"
]
free = rail["grade_free_40m"]
cap = rail["grade_cap_35permille_smooth100m"]
fuji = [138.7274, 35.3606]
tokyo = [139.762, 35.73]
meguro = [139.71, 35.63]
kami = [139.02, 35.234]
lake = [139.004, 35.206]
settings = {
    "eruption-802": (139.009, 35.228, 0.78, 11, 0.091),
    "lake-dam": (139.006, 35.226, 0.133, 12, 0.28),
    "limit": (139.05, 35.21, 0.52, 11, 0.14),
    "foreground": (139.237, 35.53, 1.42, 10, 0.085),
    "meguro-two": (139.23, 35.47, 1.38, 10, 0.085),
}


def merc(a, z):
    x, y = np.asarray(a).T
    return (
        np.stack(
            [(x + 180) / 360, (1 - np.arcsinh(np.tan(np.radians(y))) / np.pi) / 2],
            axis=-1,
        )
        * 2**z
    )


cache = Path("../../../../../tmp/.cache/gsi/dem_png")


@lru_cache(180)
def tile(z, i, j):
    p = cache / f"{z}/{i}/{j}.png"
    if not p.exists() and z > 8:
        sub = tile(z - 1, i // 2, j // 2)
        return cv2.resize(
            sub[(j % 2) * 128 : (j % 2 + 1) * 128, (i % 2) * 128 : (i % 2 + 1) * 128],
            (256, 256),
        )
    if not p.exists():
        raise FileNotFoundError(p)
    if not p.stat().st_size:
        return np.zeros((256, 256), np.float32)
    rgb = cv2.imread(str(p)).astype(np.int32)
    a = rgb[:, :, 0] + 256 * rgb[:, :, 1] + 65536 * rgb[:, :, 2]
    return np.where(a >= 8388608, 0, a).astype("float32") * 0.01


@lru_cache(2)
def land(name):
    lon, lat, w, z, k = settings[name]
    center = merc([lon, lat], z)
    step = w * 2**z / 360 / 1080
    lo = np.floor(center - step * np.array([550, 1050])).astype(int)
    hi = np.ceil(center + step * np.array([550, 1050])).astype(int)
    mosaic = np.vstack(
        [
            np.hstack([tile(z, i, j) for i in range(lo[0], hi[0])])
            for j in range(lo[1], hi[1])
        ]
    )
    y, x = np.mgrid[-1040:1040, -540:540].astype("float32")
    h = cv2.remap(
        mosaic,
        ((center[0] - lo[0] + x * step) * 256).astype("float32"),
        ((center[1] - lo[1] + y * step) * 256).astype("float32"),
        cv2.INTER_LINEAR,
    )

    def point(coords):
        a = (merc(coords, z) - center) / step
        xx, yy = a.T
        elev = h[
            np.clip(np.rint(yy + 1040).astype(int), 0, 2079),
            np.clip(np.rint(xx + 540).astype(int), 0, 1079),
        ]
        return np.stack([540 + xx, 650 + yy * 0.71 - k * elev], axis=-1)

    gy, gx = np.gradient(cv2.GaussianBlur(h, (7, 7), 1.4))
    shade = np.clip(0.98 + (gx + gy) * k * 0.49, 0.42, 1.54)
    palette = np.array(
        [
            [41, 102, 94],
            [80, 137, 104],
            [156, 166, 119],
            [157, 134, 115],
            [243, 244, 244],
        ]
    )
    rgb = (
        np.stack(
            [np.interp(h, [0, 260, 850, 1600, 3300], c) for c in palette.T], axis=-1
        )
        * shade[:, :, None]
    )
    rgb[h <= 0] = [26, 63, 83]
    if name == "lake-dam":
        rgb[(abs(h - 723) < 3) & (abs(gx) + abs(gy) < 0.3)] = [54, 166, 209]
    # Orthographic projection with a depth buffer, looking north from the south.
    yy = np.rint(650 + y * 0.71 - k * h).astype("int32")
    xx = x.astype("int32") + 540
    mask = (yy >= 0) & (yy < 1080)
    idx = np.full((1080, 1080), -1, np.int32)
    np.maximum.at(idx, (yy[mask], xx[mask]), np.where(mask)[0].astype("int32"))
    idx = np.maximum.accumulate(idx, axis=0)
    im = Image.fromarray(rgb[idx, np.arange(1080)].clip(0, 255).astype("uint8"))
    return im, point


if __name__ == "__main__":
    for name in settings:
        im, point = land(name)
        im.resize((300, 300)).save("out/" + name + ".jpg")
        print(name, point([fuji, kami, lake, meguro, tokyo]).round(), flush=True)
    print(free[[0, -1]], cap[[0, -1]], ash[[0, -1]])
