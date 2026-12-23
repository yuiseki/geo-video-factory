"""国土地理院タイルを 1 枚ずつ取り、つなげて返す小さな道具。

置き場は RIVERS_CACHE (既定はリポジトリの tmp/.cache/rivers-new-mouths)。
取ったタイルは置き場に残し、2 回目からは通信しない。
"""
import math, os, time, urllib.request, urllib.error
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
CACHE = Path(os.environ.get("RIVERS_CACHE", ROOT / "tmp/.cache/rivers-new-mouths"))
EXT = {"dem_png": "png", "pale": "png", "std": "png", "ort_USA10": "png", "ort_old10": "png",
       "gazo1": "jpg", "seamlessphoto": "jpg", "hillshademap": "png"}


def px(lon, lat, z):
    n = 256 * 2 ** z
    s = math.sin(math.radians(lat))
    return (lon + 180) / 360 * n, (0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)) * n


def lonlat(x, y, z):
    n = 256 * 2 ** z
    return x / n * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n))))


def tile(layer, z, x, y):
    p = CACHE / "tiles" / layer / str(z) / str(x) / f"{y}.{EXT[layer]}"
    none = p.with_suffix(".none")
    if p.exists():
        return p
    if none.exists():
        return None
    p.parent.mkdir(parents=True, exist_ok=True)
    u = f"https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{EXT[layer]}"
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "geo-research"}), timeout=30).read()
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        none.touch()
        return None
    p.write_bytes(b)
    time.sleep(0.05)
    return p


def mosaic(layer, bbox, z):
    """bbox = 西、南、東、北。画像と、左上の画素の座標 (x0, y0) を返す。"""
    x0, y0 = px(bbox[0], bbox[3], z)
    x1, y1 = px(bbox[2], bbox[1], z)
    x0, y0, x1, y1 = map(int, (x0, y0, x1, y1))
    im = Image.new("RGB", (x1 - x0, y1 - y0), (255, 255, 255))
    for tx in range(x0 // 256, x1 // 256 + 1):
        for ty in range(y0 // 256, y1 // 256 + 1):
            p = tile(layer, z, tx, ty)
            if p:
                im.paste(Image.open(p).convert("RGB"), (tx * 256 - x0, ty * 256 - y0))
    return im, (x0, y0)


def dem(bbox, z=14):
    """dem_png (約 10 m) の標高。水面と欠けは nan。"""
    x0, y0 = map(int, px(bbox[0], bbox[3], z))
    x1, y1 = map(int, px(bbox[2], bbox[1], z))
    im = np.full((y1 - y0, x1 - x0, 3), (128, 0, 0), np.uint8)
    for tx in range(x0 // 256, x1 // 256 + 1):
        for ty in range(y0 // 256, y1 // 256 + 1):
            p = tile("dem_png", z, tx, ty)
            if not p:
                continue
            a = np.asarray(Image.open(p).convert("RGB"))
            oy, ox = ty * 256 - y0, tx * 256 - x0
            sy, sx = max(0, -oy), max(0, -ox)
            ey, ex = min(256, im.shape[0] - oy), min(256, im.shape[1] - ox)
            im[oy + sy:oy + ey, ox + sx:ox + ex] = a[sy:ey, sx:ex]
    v = im[..., 0].astype(np.int64) * 65536 + im[..., 1].astype(np.int64) * 256 + im[..., 2]
    h = np.where(v < 2 ** 23, v, v - 2 ** 24) * 0.01
    h[v == 2 ** 23] = np.nan
    return h, (x0, y0)
