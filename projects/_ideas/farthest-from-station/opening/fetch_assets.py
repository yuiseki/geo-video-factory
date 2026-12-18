"""Fetch japan.topojson and GSI tile mosaics (Japan z6 + Kanto z8) into opening/.cache/."""
from __future__ import annotations

import io
import json
import urllib.error
import urllib.request
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
CACHE = HERE / ".cache"
UA = "Mozilla/5.0 (compatible; geo-video-factory/1.0)"


def fetch_url(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def fetch_gsi_mosaic(name: str, layer: str, ext: str, z: int, x0: int, y0: int, nx: int, ny: int) -> Path:
    out = CACHE / name
    meta_p = Path(str(out) + ".json")
    if out.exists() and meta_p.exists():
        print(f"Cached: {out.name}")
        return out
    bg_col = (22, 22, 29) if layer == "seamlessphoto" else (0, 0, 0)
    canvas = Image.new("RGB", (nx * 256, ny * 256), bg_col)
    ok = 0
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + i, y0 + j
            url = f"https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}"
            try:
                data = fetch_url(url, timeout=15)
                im = Image.open(io.BytesIO(data))
                if im.mode == "RGBA":
                    bg = Image.new("RGB", im.size, (0, 0, 0))
                    bg.paste(im, mask=im.split()[-1])
                    im = bg
                else:
                    im = im.convert("RGB")
                canvas.paste(im, (i * 256, j * 256))
                ok += 1
            except urllib.error.HTTPError as e:
                if e.code != 404:
                    raise
    canvas.save(out, quality=92 if ext == "jpg" else None)
    meta_p.write_text(json.dumps({
        "z": z, "x0": x0, "y0": y0,
        "px0": x0 * 256, "py0": y0 * 256,
        "w": nx * 256, "h": ny * 256,
    }), encoding="utf-8")
    print(f"Fetched {out.name}: {ok}/{nx * ny} tiles")
    return out


def main() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    topo = CACHE / "japan.topojson"
    if not topo.exists():
        topo.write_bytes(fetch_url("https://raw.githubusercontent.com/dataofjapan/land/master/japan.topojson", timeout=30))
        print(f"Fetched japan.topojson ({topo.stat().st_size:,} bytes)")
    else:
        print("Cached: japan.topojson")

    # Japan z6: lon 123.75..151.875, lat 24.5..47.0 -> x=54..58 (5), y=22..27 (6)
    fetch_gsi_mosaic("gsi_japan_photo_z6.jpg", "seamlessphoto", "jpg", 6, 54, 22, 5, 6)
    fetch_gsi_mosaic("gsi_japan_hill_z6.png", "hillshademap", "png", 6, 54, 22, 5, 6)

    # Kanto z8: lon 137.8..142.0, lat 34.3..37.2 -> x=226..228 (3), y=99..101 (3)
    fetch_gsi_mosaic("gsi_kanto_photo_z8.jpg", "seamlessphoto", "jpg", 8, 226, 99, 3, 3)
    fetch_gsi_mosaic("gsi_kanto_hill_z8.png", "hillshademap", "png", 8, 226, 99, 3, 3)


if __name__ == "__main__":
    main()
