"""「異変」-first thumbnails for centre-of-japan, the first episode of the series 地理異変探索室.

    uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow python anomaly.py <T001100.parquet>

Writes projects/_release/2026-12/2026-12-16-centre-of-japan/thumbnails/anomaly/ (the owner asked for that
place, 2026-12-16). The pictures are the same lights of Japan as thumbs.py; what changes is the words and
the series mark: every thumbnail of the series carries the two characters 「異変」 as a stamp or a sticker
(.agents/skills/geo-video-thumbnail/assets/ihen_stamp.py). The words do not repeat 「異変」 (the mark says
it); they state the anomaly itself, in the series' lettering (yellow, red edge, white outer edge).

  1  日本の中心が / 7か所ある           the lights alone
  2  日本の中心に / 東京が無い           Tokyo struck through (thumbs.py C/H)
  3  1億2614万人の / 真ん中が7つ        the lights alone, the census total

Layout: Japan whole and smaller on the right, over a dim land so the shape reads; the words top left;
the mark bottom left (the bottom right is under YouTube's duration badge).
Each in two marks: -hanko (a red seal on a paper slip) and -sticker (a round yellow sticker).
No answer is written: no place names of the centres.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / ".agents/skills/geo-video-thumbnail/assets"))
import thumbs  # noqa: E402
from ihen_stamp import headline, paste_stamp, uneasy_headline  # noqa: E402

OUT = REPO / "projects/_release/2026-12/2026-12-16-centre-of-japan/thumbnails/anomaly"
TW, TH, SS = thumbs.TW, thumbs.TH, thumbs.SS
PREFS = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet"
# Japan whole and smaller, on the right (the owner, 2026-12-16: the shape must read even if small).
# Hokkaido to southern Kyushu fits in the height; the left half is sea, for the words and the mark.
FRAME = thumbs.Frame(lon_min=113.85, lon_span=33.66, lat_max=45.8)
LAND = np.array([0.13, 0.17, 0.26])
COAST = (120, 140, 180)


def land_mask(frame) -> Image.Image:
    """The land of the 47 prefectures, filled, at the supersampled size (the coast is drawn separately)."""
    import duckdb
    import shapely
    con = duckdb.connect()
    con.execute("LOAD spatial")
    rows = con.execute(f"SELECT ST_AsWKB(ST_SimplifyPreserveTopology(geometry, 0.004)) FROM read_parquet('{PREFS}')").fetchall()
    mask = Image.new("L", (TW * SS, TH * SS), 0)
    edge = Image.new("L", (TW * SS, TH * SS), 0)
    dm, de = ImageDraw.Draw(mask), ImageDraw.Draw(edge)
    for (wkb,) in rows:
        for poly in shapely.get_parts(shapely.from_wkb(bytes(wkb))):
            if poly.geom_type != "Polygon":
                continue
            ring = np.asarray(poly.exterior.coords)
            x, y = frame.xy(ring[:, 1], ring[:, 0])
            pts = list(zip(x.tolist(), y.tolist()))
            if len(pts) > 2:
                dm.polygon(pts, fill=255)
                de.line(pts + [pts[0]], fill=255, width=2 * SS)
    return mask, edge


def base(lat, lon, pop, mask, edge) -> Image.Image:
    """The census lights over a dim land, so the shape of Japan reads even where few people live."""
    lit = np.asarray(thumbs.lights(lat, lon, pop, FRAME), np.float32) / 255
    bg = np.array([0.02, 0.03, 0.07])
    m = (np.asarray(mask, np.float32) / 255)[..., None]
    img = lit + m * (LAND - bg)
    e = (np.asarray(edge, np.float32) / 255)[..., None]
    img = img * (1 - 0.55 * e) + 0.55 * e * np.array(COAST) / 255
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))


def pale(lat, lon, pop, mask, edge) -> Image.Image:
    """A pale grey room: a soft light in the middle, Japan as a grey land with a dark coast, where people
    live in darker ink. The same frame and data as base()."""
    W, H = TW * SS, TH * SS
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot((xx - W * 0.62) / W, (yy - H * 0.45) / H)
    room = np.clip(0.93 - 0.32 * r ** 1.4, 0, 1)[..., None] * np.array([1.0, 1.0, 1.01])
    lit = np.asarray(thumbs.lights(lat, lon, pop, FRAME), np.float32).max(axis=2, keepdims=True) / 255
    m = (np.asarray(mask, np.float32) / 255)[..., None]
    e = (np.asarray(edge, np.float32) / 255)[..., None]
    img = room * (1 - 0.22 * m)            # the land a shade darker than the room
    img = img * (1 - 0.75 * np.clip(lit - 0.04, 0, 1))   # people as ink
    img = img * (1 - 0.6 * e)              # the coast
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))


def tokyo_cross(img: Image.Image):
    d = ImageDraw.Draw(img)
    x, y = (float(v) for v in FRAME.xy(*thumbs.TOKYO_STATION))
    thumbs.pin(d, x, y, r=34, fill="#ffffff", mark="")
    s, cy = 44 * SS, y - 71 * SS
    for dx in (-1, 1):
        d.line([(x - s, cy - dx * s), (x + s, cy + dx * s)], fill="#05060c", width=26 * SS)
    for dx in (-1, 1):
        d.line([(x - s, cy - dx * s), (x + s, cy + dx * s)], fill="#ff3b3b", width=15 * SS)
    f = thumbs.font(72)
    d.text((x + 52 * SS, cy - 46 * SS), "東京", font=f, fill="#ffffff", stroke_width=7 * SS, stroke_fill="#05060c")


def save(img: Image.Image, name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{name}.jpg"
    img.resize((TW, TH), Image.LANCZOS).convert("RGB").save(out, "JPEG", quality=90)
    assert out.stat().st_size < 2_000_000, out
    return out


def main(parquet: str):
    lat, lon, pop = thumbs.load(parquet)
    assert round(pop.sum()) == 126_146_099
    mask, edge = land_mask(FRAME)
    designs = [
        ("1-seven", ["日本の中心が", "7か所ある"], 112, False),
        ("2-no-tokyo", ["日本の中心に", "東京が無い"], 112, True),
        ("3-everyone", ["1億2614万人の", "真ん中が7つ"], 98, False),
    ]
    made = []
    for name, lines, size_, cross in designs:
        for mark, centre, size in (("hanko", (215, 515), 340), ("sticker", (215, 520), 330)):
            img = base(lat, lon, pop, mask, edge)
            if cross:
                tokyo_cross(img)
            headline(img, lines, x=36, y=28, size=size_, gap=6)
            paste_stamp(img, mark, centre=centre, size=size)
            made.append(save(img, f"{name}-{mark}"))
    # "something is off" (the owner, 2026-12-16): a pale room instead of the night, Japan in ink, and letters
    # that do not sit right; no blood
    uneasy = [
        ("4-off-something", ["日本地図が", "何かおかしい"], {(1, 0)}, False),
        ("5-off-seven", ["日本の中心が", "7か所ある"], {(1, 0)}, False),
        ("6-off-no-tokyo", ["日本の中心に", "東京が無い"], {(1, 3)}, True),
    ]
    for name, lines, red, cross in uneasy:
        img = pale(lat, lon, pop, mask, edge)
        if cross:
            tokyo_cross(img)
        uneasy_headline(img, lines, x=40, y=34, size=124, gap=14, red=red, seed=len(name))
        paste_stamp(img, "hanko", centre=(215, 548), size=290)
        made.append(save(img, name))
    small = [Image.open(p).resize((320, 180), Image.LANCZOS) for p in made]
    sheet = Image.new("RGB", (340 * 2 + 20, 200 * ((len(small) + 1) // 2) + 20), "#ffffff")
    for i, s in enumerate(small):
        sheet.paste(s, (20 + 340 * (i % 2), 20 + 200 * (i // 2)))
    sheet.save(OUT / "_small.png")
    for p in made:
        print(p, p.stat().st_size)


if __name__ == "__main__":
    main(sys.argv[1])
