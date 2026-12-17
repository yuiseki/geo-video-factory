"""Check the deck eyes of one station on the GSI seamless photo (全国最新写真): the photo with the deck eyes coloured by
winter sun hours, the OSM decks (cyan; named ones magenta), the car parks (yellow) and the picks (red, numbered).
Rooftops and corridors indoors look like decks to the point cloud; the photo shows which they are.

usage: deck_photo.py <out dir with eyes.csv, sunlit.npz, picks.json> [half-size m]
Writes <out dir>/deck_photo.png (the picks' surroundings) and caches tiles under <out dir>/../_gsi_photo/.
"""
import csv
import json
import math
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
Z = 18
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
OVERPASS = "https://overpass.yuiseki.net/api/interpreter"
FIRST = False            # --first: only the first pick and its surroundings
ALL = False              # --all: every eye read, not only the deck ones


def tile_xy(lon, lat):
    n = 2 ** Z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def hours_rgb(v):
    from matplotlib.colors import to_rgb
    from sun_palette import hcol
    return tuple(int(255 * q) for q in to_rgb(hcol(v)))


def main(out, half=None):
    out = Path(out)
    eyes = list(csv.DictReader(open(out / "eyes.csv")))
    z = np.load(out / "sunlit.npz")
    h = z["lit"].sum(1) / 6
    picks = json.loads((out / "picks.json").read_text())
    if FIRST:
        picks = picks[:1]
    lon = np.array([p["lon"] for p in picks]); lat = np.array([p["lat"] for p in picks])
    pad = half or 120
    kx = 111320 * math.cos(math.radians(lat.mean()))
    W, E = lon.min() - pad / kx, lon.max() + pad / kx
    S, N = lat.min() - pad / 110574, lat.max() + pad / 110574
    x0, y1 = tile_xy(W, S); x1, y0 = tile_xy(E, N)
    tx0, ty0, tx1, ty1 = int(x0), int(y0), int(x1), int(y1)
    cache = out.parent / "_gsi_photo"; cache.mkdir(exist_ok=True)
    img = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            f = cache / f"{Z}_{tx}_{ty}.jpg"
            if not f.exists():
                req = urllib.request.Request(f"https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{Z}/{tx}/{ty}.jpg",
                                             headers={"User-Agent": "geo-video-factory"})
                f.write_bytes(urllib.request.urlopen(req, timeout=30).read())
            img.paste(Image.open(f).convert("RGB"), ((tx - tx0) * 256, (ty - ty0) * 256))
    SC = 2
    img = img.resize((img.width * SC, img.height * SC), Image.LANCZOS)
    d = ImageDraw.Draw(img)

    def px(lo, la):
        x, y = tile_xy(lo, la)
        return (x - tx0) * 256 * SC, (y - ty0) * 256 * SC

    q = (f'[out:json][timeout:60];(way["amenity"="parking"]({S},{W},{N},{E});'
         f'way["highway"]["layer"~"^[1-9]"]({S},{W},{N},{E});way["highway"]["bridge"]({S},{W},{N},{E}););out geom tags;')
    req = urllib.request.Request(OVERPASS, data=urllib.parse.urlencode({"data": q}).encode(),
                                 headers={"User-Agent": "geo-video-factory"})
    osm = json.loads(urllib.request.urlopen(req, timeout=90).read())
    for el in osm["elements"]:
        pts = [px(g["lon"], g["lat"]) for g in el.get("geometry", [])]
        if len(pts) < 2:
            continue
        t = el.get("tags", {})
        if t.get("amenity") == "parking":
            d.line(pts + [pts[0]], fill="yellow", width=4)
        else:
            d.line(pts, fill="magenta" if t.get("name") else "cyan", width=4 if t.get("name") else 2)
    for i, v in zip(z["rows"], h):
        if eyes[i]["kind"] != "deck" and not ALL:
            continue
        x, y = px(float(eyes[i]["lon"]), float(eyes[i]["lat"]))
        d.rectangle((x - 5, y - 5, x + 5, y + 5), fill=hours_rgb(v), outline="black")
    f = ImageFont.truetype(FONT, 34)
    for p in picks:
        x, y = px(p["lon"], p["lat"])
        d.polygon([(x - 18, y - 32), (x + 18, y - 32), (x, y)], fill="red", outline="white")
        d.text((x + 20, y - 44), f"{p['rank']} {p['winter_sun_h_pointcloud']:.1f} h {p['kind']}", font=f,
               fill="white", stroke_width=3, stroke_fill="black")
    a, b = px(W, N); c, e = px(E, S)
    img = img.crop((int(a), int(b), int(c), int(e)))
    ImageDraw.Draw(img).text((10, img.height - 40), "地理院タイル (全国最新写真 シームレス) を加工",
                             font=ImageFont.truetype(FONT, 26), fill="white", stroke_width=3, stroke_fill="black")
    img.save(out / "deck_photo.png")
    print(out / "deck_photo.png", img.size)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x not in ("--first", "--all")]
    FIRST = "--first" in sys.argv
    ALL = "--all" in sys.argv
    main(a[0], *(float(x) for x in a[1:]))
