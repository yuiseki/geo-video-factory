"""Refined 「地理異変探索室」 thumbnails for centre-of-japan (3 A/B test candidates).

    systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
      uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow --with shapely \
      python anomaly.py <T001100.parquet>

Writes 3 distinct A/B test candidates into:
  projects/_release/2026-12/2026-12-16-centre-of-japan/thumbnails/anomaly/

  1-archive-seven.jpg       公的調査ファイル型: 「日本の中心が / 7か所ある」 (aged map, redacted bars, direct red seal)
  2-monitor-no-tokyo.jpg    夜間観測モニター型: 「日本の中心に / 東京が無い」 (night monitor, crosshairs, Tokyo X, alert badge)
  3-uncanny-something.jpg   静かな違和感型:     「日本地図が / 何かおかしい」 (overcast wall, stroke-free uneasy serif, direct seal)

No answer is written: place names of the 7 centres are never shown (redacted in 1).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / ".agents/skills/geo-video-thumbnail/assets"))

import thumbs  # noqa: E402
from ihen_stamp import (  # noqa: E402
    CRIMSON,
    add_grain,
    alert_badge,
    paste_direct_hanko,
    quiet_uneasy_headline,
    vignette_mask,
)

OUT = REPO / "projects/_release/2026-12/2026-12-16-centre-of-japan/thumbnails/anomaly"
CENTRES_JSON = HERE.parent / "trial/japan_centres_2020.json"
PREFS = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet"

TW, TH, SS = thumbs.TW, thumbs.TH, thumbs.SS
W, H = TW * SS, TH * SS

# Frame includes Hokkaido (45.5N) down to the southernmost offshore centre (30.65N) with clean margin.
FRAME = thumbs.Frame(lon_min=112.2, lon_span=36.0, lat_max=46.15)

FONT_SERIF_BLK = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc"
FONT_SERIF_BOLD = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
FONT_SANS_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_SANS_BLK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"


def load_font(path: str, px: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, px)
    except OSError:
        return ImageFont.truetype(FONT_SERIF_BLK, px)


def load_seven_centres() -> list[tuple[float, float]]:
    data = json.loads(CENTRES_JSON.read_text())
    pts = [(v["lat"], v["lon"]) for v in data.values()]
    # 7th centre: smallest enclosing circle of 50% of population (Saku, Nagano)
    pts.append((36.248, 138.477))
    return pts


def land_mask(frame):
    """The land of the 47 prefectures, filled, at the supersampled size (coast drawn separately)."""
    import duckdb
    import shapely

    con = duckdb.connect()
    con.execute("LOAD spatial")
    rows = con.execute(
        f"SELECT ST_AsWKB(ST_SimplifyPreserveTopology(geometry, 0.004)) FROM read_parquet('{PREFS}')"
    ).fetchall()
    mask = Image.new("L", (W, H), 0)
    edge = Image.new("L", (W, H), 0)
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


def make_archive_seven(lat, lon, pop, mask, edge, centres) -> Image.Image:
    """1. Official Archive / Mockumentary File: aged map, 7 red rings, redacted bars, direct red seal."""
    lit = np.asarray(thumbs.lights(lat, lon, pop, FRAME), np.float32).max(axis=2, keepdims=True) / 255.0
    m = (np.asarray(mask, np.float32) / 255.0)[..., None]
    e = (np.asarray(edge, np.float32) / 255.0)[..., None]

    paper = np.ones((H, W, 3), np.float32) * np.array([0.88, 0.85, 0.78], np.float32)
    paper *= vignette_mask(W, H, cx=0.58, cy=0.46, strength=0.48, power=1.7)
    paper = add_grain(paper, strength=0.028, seed=101)

    img = Image.fromarray((paper * 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    grid_col = (182, 175, 160)
    for gx in range(120 * SS, W, 160 * SS):
        d.line([(gx, 0), (gx, H)], fill=grid_col, width=1)
    for gy in range(90 * SS, H, 160 * SS):
        d.line([(0, gy), (W, gy)], fill=grid_col, width=1)

    arr = np.asarray(img, np.float32) / 255.0
    arr = arr * (1.0 - 0.16 * m)
    arr = arr * (1.0 - 0.78 * np.clip(lit - 0.03, 0, 1))
    arr = arr * (1.0 - 0.65 * e)
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))

    d = ImageDraw.Draw(img)
    dark_ink = (22, 20, 19)
    pts_xy = [tuple(float(v) for v in FRAME.xy(la, lo)) for la, lo in centres]
    for px, py in pts_xy:
        r1, r2 = 9 * SS, 20 * SS
        d.ellipse([px - r2, py - r2, px + r2, py + r2], outline=CRIMSON, width=3 * SS)
        d.ellipse([px - r1, py - r1, px + r1, py + r1], fill=CRIMSON)

    # Redacted black bars hiding place names (inland cluster + offshore southern point)
    inland_pt = pts_xy[0]
    offshore_pt = pts_xy[5]  # 32.04N, 138.52E (upper of the two southern offshore points)
    callouts = [
        (inland_pt, (inland_pt[0] - 255 * SS, inland_pt[1] - 88 * SS), 165 * SS),
        (offshore_pt, (offshore_pt[0] - 235 * SS, offshore_pt[1] - 18 * SS), 145 * SS),
    ]
    for (px, py), (lx, ly), bw in callouts:
        d.line([(px - 14 * SS, py), (lx + bw, ly + 17 * SS)], fill=CRIMSON, width=2 * SS)
        d.rectangle([lx, ly, lx + bw, ly + 34 * SS], fill=dark_ink)

    # Top-left archival header
    f_meta = load_font(FONT_SERIF_BOLD, 24 * SS)
    d.text((54 * SS, 42 * SS), "調査記録 001  |  地理異変探索室", font=f_meta, fill=(65, 60, 54))
    d.line([(54 * SS, 82 * SS), (520 * SS, 82 * SS)], fill=(95, 88, 78), width=2 * SS)

    # Main headline: pure serif, no POP white stroke
    f_main = load_font(FONT_SERIF_BLK, 102 * SS)
    f_big = load_font(FONT_SERIF_BLK, 130 * SS)
    d.text((48 * SS, 118 * SS), "日本の中心が", font=f_main, fill=dark_ink)
    x2, y2 = 48 * SS, 246 * SS
    d.text((x2, y2 - 16 * SS), "7", font=f_big, fill=CRIMSON)
    w7 = d.textlength("7", font=f_big)
    d.text((x2 + w7 + 6 * SS, y2 + 12 * SS), "か所ある", font=f_main, fill=dark_ink)

    f_sub = load_font(FONT_SERIF_BOLD, 29 * SS)
    d.text((54 * SS, 396 * SS), "国勢調査 1億2614万人 ── 地点名非公開", font=f_sub, fill=(75, 70, 62))

    paste_direct_hanko(img, centre=(168, 572), size=185, angle=-8.5, color=CRIMSON, seed=7)
    return img


def make_monitor_no_tokyo(lat, lon, pop, mask, edge, centres) -> Image.Image:
    """2. Night Observation Monitor: dark void, scanlines, 7 crimson crosshairs, Tokyo struck through."""
    lit = np.asarray(thumbs.lights(lat, lon, pop, FRAME), np.float32) / 255.0
    m = (np.asarray(mask, np.float32) / 255.0)[..., None]
    e = (np.asarray(edge, np.float32) / 255.0)[..., None]

    bg = np.ones((H, W, 3), np.float32) * np.array([0.025, 0.038, 0.052], np.float32)
    land_col = np.array([0.08, 0.115, 0.145], np.float32)
    coast_col = np.array([0.28, 0.38, 0.46], np.float32)

    lum = lit.max(axis=2, keepdims=True)
    cold_lit = lit * 0.45 + lum * np.array([0.65, 0.72, 0.78], np.float32) * 0.65
    arr = bg + m * (land_col - bg) + cold_lit * 0.92
    arr = arr * (1.0 - 0.55 * e) + 0.55 * e * coast_col

    scan = np.ones((H, 1, 1), np.float32)
    scan[::4, :, :] = 0.88
    arr *= scan
    arr *= vignette_mask(W, H, cx=0.62, cy=0.50, strength=0.55, power=1.6)
    arr = add_grain(arr, strength=0.022, seed=202)
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    # Crimson glow on the 7 centres
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow)
    pts_xy = [tuple(float(v) for v in FRAME.xy(la, lo)) for la, lo in centres]
    for px, py in pts_xy:
        r = 24 * SS
        dg.ellipse([px - r, py - r, px + r, py + r], fill=(220, 24, 32, 125))
    glow = glow.filter(ImageFilter.GaussianBlur(13 * SS))
    img.alpha_composite(glow)

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Viewfinder corners
    c_col = (180, 195, 210, 110)
    pad, clen = 34 * SS, 32 * SS
    for x0, y0, dx, dy in [
        (pad, pad, 1, 1),
        (W - pad, pad, -1, 1),
        (pad, H - pad, 1, -1),
        (W - pad, H - pad, -1, -1),
    ]:
        d.line([(x0, y0), (x0 + dx * clen, y0)], fill=c_col, width=2 * SS)
        d.line([(x0, y0), (x0, y0 + dy * clen)], fill=c_col, width=2 * SS)

    # Crosshairs on the 7 centres
    for px, py in pts_xy:
        r = 14 * SS
        d.ellipse([px - r, py - r, px + r, py + r], outline=(255, 58, 64, 220), width=2 * SS)
        d.line([(px - r - 7 * SS, py), (px - r + 3 * SS, py)], fill=(255, 58, 64, 200), width=2 * SS)
        d.line([(px + r - 3 * SS, py), (px + r + 7 * SS, py)], fill=(255, 58, 64, 200), width=2 * SS)
        d.line([(px, py - r - 7 * SS), (px, py - r + 3 * SS)], fill=(255, 58, 64, 200), width=2 * SS)
        d.line([(px, py + r - 3 * SS), (px, py + r + 7 * SS)], fill=(255, 58, 64, 200), width=2 * SS)
        d.ellipse([px - 3 * SS, py - 3 * SS, px + 3 * SS, py + 3 * SS], fill=(255, 225, 225, 255))

    # Tokyo struck through (high-contrast X + label to the right of Tokyo)
    tx, ty = (float(v) for v in FRAME.xy(*thumbs.TOKYO_STATION))
    xs = 26 * SS
    for dx in (-1, 1):
        d.line([(tx - xs, ty - dx * xs), (tx + xs, ty + dx * xs)], fill=(8, 10, 14, 240), width=16 * SS)
    for dx in (-1, 1):
        d.line([(tx - xs, ty - dx * xs), (tx + xs, ty + dx * xs)], fill=(255, 48, 54, 255), width=9 * SS)
    f_tk = load_font(FONT_SERIF_BLK, 42 * SS)
    d.text((tx + 34 * SS, ty - 26 * SS), "東京", font=f_tk, fill=(245, 248, 250, 255),
           stroke_width=5 * SS, stroke_fill=(8, 10, 14, 230))

    # Top-left telemetry REC indicator
    d.ellipse([58 * SS, 52 * SS, 76 * SS, 70 * SS], fill=(230, 32, 38, 255))
    f_hud = load_font(FONT_SANS_BOLD, 24 * SS)
    d.text((88 * SS, 46 * SS), "FILE-001  //  異常値検知", font=f_hud, fill=(210, 218, 224, 215))

    # Main headline: white + crimson Serif, soft dark shadow only
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    f_main = load_font(FONT_SERIF_BLK, 104 * SS)
    f_big = load_font(FONT_SERIF_BLK, 120 * SS)

    def draw_text_shadow(x, y, text, font, fill):
        ds.text((x + 4 * SS, y + 6 * SS), text, font=font, fill=(0, 0, 0, 235))
        d.text((x, y), text, font=font, fill=fill)

    draw_text_shadow(54 * SS, 128 * SS, "日本の中心に", f_main, (238, 242, 245, 255))
    draw_text_shadow(54 * SS, 260 * SS, "東京が", f_main, (238, 242, 245, 255))
    wt = d.textlength("東京が", font=f_main)
    draw_text_shadow(54 * SS + wt + 4 * SS, 246 * SS, "無い", f_big, (240, 38, 46, 255))

    shadow = shadow.filter(ImageFilter.GaussianBlur(10 * SS))
    img.alpha_composite(shadow)
    img.alpha_composite(ov)
    out = img.convert("RGB")
    alert_badge(out, x=58, y=540, w=250, h=100, label="異 変", sub="地理異変探索室")
    return out


def make_uncanny_something(lat, lon, pop, mask, edge, centres) -> Image.Image:
    """3. Quiet Uncanny / Psychological Mystery: dim overcast wall, bleeding ink Japan, 7 dots, stroke-free uneasy serif."""
    lit = np.asarray(thumbs.lights(lat, lon, pop, FRAME), np.float32).max(axis=2, keepdims=True) / 255.0
    m = (np.asarray(mask, np.float32) / 255.0)[..., None]
    e = (np.asarray(edge, np.float32) / 255.0)[..., None]

    wall = np.ones((H, W, 3), np.float32) * np.array([0.78, 0.79, 0.80], np.float32)
    wall *= vignette_mask(W, H, cx=0.58, cy=0.46, strength=0.62, power=1.55)
    wall = add_grain(wall, strength=0.032, seed=303)

    m_bleed = np.asarray(mask.filter(ImageFilter.GaussianBlur(4 * SS)), np.float32)[..., None] / 255.0
    arr = wall * (1.0 - 0.14 * m_bleed) * (1.0 - 0.20 * m)
    arr = arr * (1.0 - 0.78 * np.clip(lit - 0.03, 0, 1))
    arr = arr * (1.0 - 0.65 * e)
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))

    d = ImageDraw.Draw(img)
    for la, lo in centres:
        px, py = (float(v) for v in FRAME.xy(la, lo))
        d.ellipse([px - 9 * SS, py - 9 * SS, px + 9 * SS, py + 9 * SS], fill=CRIMSON)
        d.ellipse([px - 17 * SS, py - 17 * SS, px + 17 * SS, py + 17 * SS], outline=CRIMSON, width=2 * SS)

    quiet_uneasy_headline(img, ["日本地図が", "何かおかしい"], x=52, y=96, size=114, red={(1, 0)}, seed=19)
    paste_direct_hanko(img, centre=(160, 572), size=178, angle=-9.0, color=CRIMSON, seed=23)
    return img


def save(img: Image.Image, name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{name}.jpg"
    img.resize((TW, TH), Image.LANCZOS).convert("RGB").save(out, "JPEG", quality=92)
    assert out.stat().st_size < 2_000_000, out
    return out


def main(parquet: str):
    lat, lon, pop = thumbs.load(parquet)
    assert round(pop.sum()) == 126_146_099
    mask, edge = land_mask(FRAME)
    centres = load_seven_centres()

    made = [
        save(make_archive_seven(lat, lon, pop, mask, edge, centres), "1-archive-seven"),
        save(make_monitor_no_tokyo(lat, lon, pop, mask, edge, centres), "2-monitor-no-tokyo"),
        save(make_uncanny_something(lat, lon, pop, mask, edge, centres), "3-uncanny-something"),
    ]

    # Mobile-scale contact sheet (3 thumbnails side-by-side)
    tw, th = 360, 202
    sheet = Image.new("RGB", (tw * 3 + 80, th + 64), (24, 24, 26))
    ds = ImageDraw.Draw(sheet)
    fl = load_font(FONT_SANS_BLK, 18)
    labels = ["1. 公的調査ファイル (7か所)", "2. 夜間観測モニター (東京が無い)", "3. 静かな違和感 (何かおかしい)"]
    for i, (p, lbl) in enumerate(zip(made, labels)):
        x = 20 + i * (tw + 20)
        ds.text((x, 14), lbl, font=fl, fill=(235, 235, 235))
        sheet.paste(Image.open(p).resize((tw, th), Image.LANCZOS), (x, 42))
    sheet.save(OUT / "_small.png")
    for p in made:
        print(p, p.stat().st_size)


if __name__ == "__main__":
    main(sys.argv[1])
