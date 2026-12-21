from pathlib import Path
import math
import json
import requests
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from functools import lru_cache

K = Path("../tokyo-dominated-by-konbini")


def lines(c, i):
    return [
        o["coords"]
        for o in json.loads((K / f"chapters/ch0{c}.json").read_text())["shots"][i][
            "overlays"
        ]
        if o["type"] == "line"
    ][0]


pairs = {"nerima": lines(7, 0), "noge": lines(7, 1), "pair": lines(6, 6)}


def project(x, y, z):
    return (
        (x + 180) / 360 * 2**z,
        (1 - math.asinh(math.tan(math.radians(y))) / math.pi) / 2 * 2**z,
    )


def tiles(k):
    z = 18 if k == "pair" else 17 if k in ("bridge", "shops") else 16
    pts = [project(*p, z) for p in pairs[k]]
    x, y = [sum(a) / 2 for a in zip(*pts)]
    a, b = int(x - 1.1), int(y - 1.1)
    return (
        [
            (z, i, j)
            for i in range(a, int(x + 1.1) + 1)
            for j in range(b, int(y + 1.1) + 1)
        ],
        x,
        y,
        pts,
    )


def fetch(t):
    z, i, j = t
    name = Path(f"out/photo/{z}_{i}_{j}.jpg")
    if not name.exists():
        r = requests.get(
            f"https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{i}/{j}.jpg",
            timeout=35,
        )
        r.raise_for_status()
        name.write_bytes(r.content)
    return name


@lru_cache(None)
def background(k):
    ts, x, y, pts = tiles(k)
    _, a, b = ts[0]
    pic = Image.new("RGB", (1024, 1024))
    for z, i, j in ts:
        pic.paste(Image.open(fetch((z, i, j))), ((i - a) * 256, (j - b) * 256))
    left, top = round((x - a) * 256) - 270, round((y - b) * 256) - 270
    return pic.crop((left, top, left + 540, top + 540)).resize((1080, 1080)), [
        ((xx - a) * 512 - left * 2, (yy - b) * 512 - top * 2) for xx, yy in pts
    ]


if __name__ == "__main__":
    Path("out/photo").mkdir(exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(fetch, [t for k in pairs for t in tiles(k)[0]]))
    for k in pairs:
        print(k, background(k)[1])
