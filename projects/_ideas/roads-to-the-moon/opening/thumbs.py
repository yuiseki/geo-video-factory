"""Thumbnail candidates (../thumbs.md), 1280x720, from the opening's own pictures.

    python3 thumbs.py lanes-shot    # writes shots/thumb-lanes.json (needs --osm once), then render it:
        node <renderer>/dist/src/render.js shots/thumb-lanes.json --project . --out out/thumb-lanes --layer map --stills 1
    python3 thumbs.py               # composes ../thumbnails/candidates/<id>.jpg

The owner's direction (2026-12-15): lift, drop, lift again. The thumbnail and the title lift: "the expressways will
surely take us to the Moon!". The video drops that (not even once round the Earth), then lifts again with every road.
  A 宇宙   高速道路をつなげば、月まで行ける！？ the Earth with Japan lit, an orange line leaving Japan for the Moon
  B 網     この高速道路で、月まで行ける！？     Japan's expressways lit orange (the opening at "行けるはずです"), the Moon
  D 高速   高速道路で、月まで行ける！？         the Suita junction lit orange (the opening's first seconds), the Moon
  C 路地   家の前の道で、月へ？                narrow streets lit white: the second lift, kept back (it gives it away)
No answer is shown: no length past the Earth, nothing reaching the Moon, no distance to the Moon.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from compose import COLOURS, Space  # noqa: E402

TW, TH = 1280, 720
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
LANES = [135.4705, 34.7480]          # 豊中市の住宅街 (the densest residential streets near Suita in the OSM grid)
OUT = HERE.parent / "thumbnails" / "candidates"
SUITA_LL = (135.5435, 34.8085)


def lanes_shot(parquet: str) -> None:
    cache = HERE / "out" / "lanes_osm.json"
    if not cache.exists():
        w, s, e, n = LANES[0] - 0.008, LANES[1] - 0.005, LANES[0] + 0.008, LANES[1] + 0.005
        sql = f"""INSTALL spatial; LOAD spatial;
          COPY (SELECT ST_AsGeoJSON(ST_Transform(way, 'EPSG:3857', 'EPSG:4326', always_xy := true)) AS g
                FROM read_parquet('{parquet}')
                WHERE highway IN ('residential', 'living_street', 'unclassified', 'tertiary')
                  AND ST_Intersects(way, ST_Transform(ST_MakeEnvelope({w}, {s}, {e}, {n}),
                                                      'EPSG:4326', 'EPSG:3857', always_xy := true)))
          TO '{cache}' (FORMAT json, ARRAY true);"""
        subprocess.run(["uv", "run", "--no-project", "-q", "--with", "duckdb>=1.5.5", "python", "-c",
                        f"import duckdb; duckdb.connect().execute({sql!r})"], check=True)
    ov = [{"type": "image", "src": "assets/roads/dim.png", "bbox": [-180, -85, 180, 85], "maxzoom": 6}]
    for r in json.loads(cache.read_text()):
        g = r["g"] if isinstance(r["g"], dict) else json.loads(r["g"])
        for part in ([g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]):
            ov.append({"type": "line", "coords": part, "color": "#ffffff", "width": 3})
    spec = {"width": 1920, "height": 1080, "fps": 30, "base": "seamlessphoto", "world": False, "dem": "gsi",
            "hillshade": False, "creditBar": True,
            "shots": [{"duration": 1, "from": {"center": LANES, "zoom": 16.6, "pitch": 40, "bearing": 20},
                       "to": {"center": LANES, "zoom": 16.6, "pitch": 40, "bearing": 20}, "overlays": ov}]}
    (HERE / "shots" / "thumb-lanes.json").write_text(json.dumps(spec))


def crop(path: Path, bottom=34) -> Image.Image:
    """A 1920x1080 frame without the renderer's credit bar, scaled to the thumbnail."""
    im = Image.open(path).convert("RGB")
    im = im.crop((0, 0, 1920, 1080 - bottom)).resize((TW, round(TW * (1080 - bottom) / 1920)), Image.LANCZOS)
    out = Image.new("RGB", (TW, TH))
    out.paste(im, (0, 0))
    return im.resize((TW, TH), Image.LANCZOS)


def moon(r: int, glow=True) -> Image.Image:
    sp = Space.__new__(Space)
    sp.moon = np.asarray(Image.open(HERE / "assets" / "moon_lroc_color_1k.jpg").convert("RGB")).astype(np.float32) / 255
    size = 2 * r + 80
    img = np.zeros((size, size, 3), np.float32)
    # draw into a small canvas: Space.sphere clips to the video frame, which is larger than this canvas
    big = np.zeros((1080, 1920, 3), np.float32)
    Space.sphere(big, sp.moon, size / 2, size / 2, r, 0, 0, light=(-0.35, -0.2, 0.9), amb=0.3)
    img = big[:size, :size]
    a = (img.max(2) > 0.01).astype(np.float32)
    rgba = np.dstack([np.clip(img, 0, 1) * 255, a * 255]).astype(np.uint8)
    m = Image.fromarray(rgba)
    if glow:
        halo = Image.new("RGBA", m.size, (0, 0, 0, 0))
        ImageDraw.Draw(halo).ellipse((size / 2 - r - 10, size / 2 - r - 10, size / 2 + r + 10, size / 2 + r + 10),
                                     fill=(255, 250, 225, 120))
        halo = halo.filter(ImageFilter.GaussianBlur(18))
        halo.alpha_composite(m)
        m = halo
    return m


def title(im: Image.Image, lines: list[tuple[str, tuple]], xy=(48, 40), size=104, shade=True) -> None:
    d = ImageDraw.Draw(im, "RGBA")
    f = ImageFont.truetype(FONT, size, index=0)
    if shade:
        g = Image.new("L", (TW, TH), 0)
        gd = ImageDraw.Draw(g)
        h = xy[1] + len(lines) * size * 1.22 + 60
        for y in range(int(h)):
            gd.line((0, y, TW, y), fill=int(170 * (1 - y / h)))
        im.paste(Image.new("RGB", (TW, TH), (2, 4, 10)), (0, 0), g)
    y = xy[1]
    for s, c in lines:
        d.text((xy[0], y), s, font=f, fill=c, stroke_width=9, stroke_fill=(0, 0, 0))
        y += int(size * 1.2)


def badge(im: Image.Image, label="後編", xy=(48, 26)) -> None:
    """The red tag the first part (stack-tokyo-buildings) wears as 前編."""
    d = ImageDraw.Draw(im, "RGBA")
    f = ImageFont.truetype(FONT, 58, index=0)
    w = f.getlength(label)
    d.rounded_rectangle((xy[0], xy[1], xy[0] + w + 36, xy[1] + 84), 14, fill=(214, 28, 36, 255),
                        outline=(255, 255, 255, 255), width=4)
    d.text((xy[0] + 18, xy[1] + 6), label, font=f, fill=(255, 255, 255))


def save(im: Image.Image, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.jpg"
    im.convert("RGB").save(p, quality=90)
    print(p, p.stat().st_size // 1024, "KB")


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "lanes-shot":
        lanes_shot(sys.argv[2] if len(sys.argv) > 2 else None)
        return
    tl = json.loads((HERE / "out" / "timeline.json").read_text())
    frames = sorted((HERE / "out" / "map" / "frames").glob("*.jpg"))
    white, orange = (255, 255, 255), COLOURS["expressway"]

    # A: the Earth, Japan lit, a line leaving Japan toward a far Moon
    def earth_and_moon(road=0.1, tower=0.0):
        """The Earth from space, the Moon upper right, a dotted way between; an orange road `road` of the way, an
        amber tower of buildings `tower` of the way just beside it (the first part)."""
        sp = Space(tl)
        big = np.zeros((1080, 1920, 3), np.float32)
        cx, cy, r, lon0, lat0 = 560, 1300, 820, 136.6, 2.0          # Japan near the top of the visible cap
        Space.sphere(big, sp.earth * 1.6, cx, cy, r, lon0, lat0, light=(-0.4, -0.5, 0.8), amb=0.45)
        im = Image.fromarray((np.clip(big, 0, 1) * 255).astype(np.uint8)).resize((TW, TH), Image.LANCZOS).convert(
            "RGBA")
        d = ImageDraw.Draw(im)
        m = moon(70)
        im.alpha_composite(m, (1060 - m.width // 2, 150 - m.height // 2))
        # Japan (Suita) on this Earth, by the same orthographic projection, in thumbnail pixels
        p0, l = np.radians(lat0), np.radians(SUITA_LL[0] - lon0)
        ph = np.radians(SUITA_LL[1])
        jx = (cx + r * np.cos(ph) * np.sin(l)) * TW / 1920
        jy = (cy - r * (np.cos(p0) * np.sin(ph) - np.sin(p0) * np.cos(ph) * np.cos(l))) * TH / 1080
        for i in range(26):
            u = i / 26
            x, y = jx + (1040 - jx) * u, jy + (175 - jy) * u
            if u > max(road, tower) + 0.02:
                d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(255, 255, 255, 210))
        if tower:
            n = np.array([-(175 - jy), 1040 - jx]); n = n / np.hypot(*n) * 16
            d.line((jx + n[0], jy + n[1], jx + n[0] + (1040 - jx) * tower, jy + n[1] + (175 - jy) * tower),
                   fill=(255, 196, 92, 255), width=9)
        d.line((jx, jy, jx + (1040 - jx) * road, jy + (175 - jy) * road), fill=orange + (255,), width=9)
        return im

    a = earth_and_moon()
    title(a, [("高速道路をつなげば、", orange), ("月まで行ける！？", white)], xy=(48, 124), size=96)
    badge(a)
    save(a, "A-space")

    # E: the two parts in one picture: the buildings' tower stopped short, the roads going on toward the Moon
    e = earth_and_moon(road=0.34, tower=0.16)
    title(e, [("ビルでは届かない月に、", white), ("道路なら届く！？", orange)], xy=(48, 124), size=92)
    badge(e)
    save(e, "E-buildings-then-roads")

    # B: Japan's roads all lit (the opening's last Japan frame), the Moon
    L = {l["key"]: l for l in tl["lines"]}
    i = int((L["peel"]["start"] - 0.4 - tl["map_start"]) * 30)          # Japan with every expressway lit, before they are peeled
    b = crop(frames[min(i, len(frames) - 1)]).convert("RGBA")
    b = b.resize((int(TW * 1.25), int(TH * 1.25)), Image.LANCZOS).crop((int(TW * 0.22), int(TH * 0.12),
                                                                       int(TW * 0.22) + TW, int(TH * 0.12) + TH))
    m = moon(84)
    b.alpha_composite(m, (1130 - m.width // 2, 130 - m.height // 2))
    title(b, [("この高速道路で、", orange), ("月まで行ける！？", white)], xy=(48, 124))
    badge(b)
    save(b, "B-network")

    # C: narrow streets lit white, the Moon above them
    lanes = HERE / "out" / "thumb-lanes" / "frames" / "00000.jpg"
    if lanes.exists():
        c = crop(lanes).convert("RGBA")
        m = moon(96)
        c.alpha_composite(m, (1100 - m.width // 2, 150 - m.height // 2))
        title(c, [("家の前の道で、", white), ("月へ？", white)])
        save(c, "C-lanes")

    # D: the Suita junction lit orange, the Moon
    dd = crop(frames[int(3.9 * 30)]).convert("RGBA")          # map frames count from the map's own start
    m = moon(96)
    dd.alpha_composite(m, (1100 - m.width // 2, 150 - m.height // 2))
    title(dd, [("高速道路で、", orange), ("月まで行ける！？", white)], xy=(48, 124))
    badge(dd)
    save(dd, "D-junction")


if __name__ == "__main__":
    main()
