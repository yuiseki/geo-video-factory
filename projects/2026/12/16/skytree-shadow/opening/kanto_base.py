"""The Kanto map under the 2D cuts: GSI seamless photo (全国最新写真) tiles stitched in Web Mercator.

usage: kanto_base.py            # writes out/kanto_photo.png and out/kanto_photo.json (zoom, top-left tile pixel)
Tiles are kept in REPO/tmp/.cache/gsi/photo/<z>/<x>/<y>.jpg (the shared cache). Credit: 地理院タイル (全国最新写真) を加工.
"""
import io
import json
import math
import time
import urllib.request
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
CACHE = REPO / "tmp" / ".cache" / "gsi" / "photo"
Z = 12
WEST, EAST, SOUTH, NORTH = 138.95, 140.75, 35.30, 36.30      # 毛呂山町 (139.28 E) to 行方市 (140.5 E) with room


def world_px(lon, lat, z=Z):
    n = 256 * 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def tile(x, y):
    p = CACHE / str(Z) / str(x) / f"{y}.jpg"
    if not p.exists():
        url = f"https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{Z}/{x}/{y}.jpg"
        req = urllib.request.Request(url, headers={"User-Agent": "geo-video-factory"})
        data = urllib.request.urlopen(req, timeout=30).read()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        time.sleep(0.05)
    return Image.open(p).convert("RGB")


def main():
    x0, y0 = world_px(WEST, NORTH)
    x1, y1 = world_px(EAST, SOUTH)
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
    img = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            try:
                img.paste(tile(tx, ty), ((tx - tx0) * 256, (ty - ty0) * 256))
            except Exception as e:  # sea tiles may be missing
                print("missing", tx, ty, e)
    img.save(HERE / "out" / "kanto_photo.png")
    (HERE / "out" / "kanto_photo.json").write_text(json.dumps({"z": Z, "px0": tx0 * 256, "py0": ty0 * 256,
                                                               "w": img.width, "h": img.height}))
    print(img.size)


if __name__ == "__main__":
    main()
