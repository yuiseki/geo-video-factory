"""Refined 「地理異変探索室」 thumbnails for east-west-lines (3 A/B test candidates).

    systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
      uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow python anomaly.py

Writes 3 distinct A/B test candidates into:
  projects/_release/2026-12/2026-12-22-east-west-lines/thumbnails/

  1-archive-11lines.jpg       公的調査ファイル型: 古地図用紙に墨の日本列島 + 11本の深紅境界線 + 黒塗り伏字 + 透過朱印
  2-monitor-nagoya.jpg        夜間観測モニター型: 暗闇の中部地方 + 光る11本の線 + 名古屋の赤照準 + 警告タグ「異 変」
  3-uncanny-sekigahara.jpg    静かな違和感型:     霧の3D関ヶ原 + 山野を裂く1本の赤い線 + 白縁なし不揃い明朝 + 透過朱印

Also writes a mobile-scale contact sheet to packaging/out/anomaly_small.png.
No answer is shown: no legend, no Nagoya tally, no 138.24E line, no population range.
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

OUT = REPO / "projects/_release/2026-12/2026-12-22-east-west-lines/thumbnails"
SHEET_OUT = HERE / "out/anomaly_small.png"
W, H = thumbs.W, thumbs.H
TW, TH = thumbs.TW, thumbs.TH

FONT_SERIF_BLK = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc"
FONT_SERIF_BOLD = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
FONT_SANS_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_SANS_BLK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"


def load_font(path: str, px: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, px)
    except OSError:
        return ImageFont.truetype(FONT_SERIF_BLK, px)


def draw_crimson_lines(view, width: int = 7, spread: float = 4.2) -> Image.Image:
    """Draw the 11 boundary lines in varied shades of deep crimson/vermilion/charcoal ink for archival look."""
    gj = json.loads((thumbs.CACHE / "line_geoms.geojson").read_text())
    shades = [
        (178, 18, 24, 235),
        (145, 16, 22, 225),
        (205, 28, 32, 235),
        (120, 18, 24, 220),
        (190, 22, 28, 230),
        (160, 14, 20, 225),
        (215, 34, 38, 235),
        (132, 16, 22, 220),
        (172, 20, 26, 230),
        (196, 26, 30, 225),
        (150, 18, 24, 220),
    ]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for f in gj["features"]:
        lid = f["properties"]["id"]
        i = thumbs.ORDER.index(lid)
        dx = (i - (len(thumbs.ORDER) - 1) / 2) * spread
        g = f["geometry"]
        parts = []
        if g["type"] == "LineString":
            parts = [g["coordinates"]]
        elif g["type"] == "MultiLineString":
            parts = g["coordinates"]
        elif g["type"] == "GeometryCollection":
            for gg in g["geometries"]:
                if gg["type"] == "LineString":
                    parts.append(gg["coordinates"])
                elif gg["type"] == "MultiLineString":
                    parts.extend(gg["coordinates"])
        col = shades[i % len(shades)]
        for p in parts:
            if len(p) < 2:
                continue
            a = np.asarray(p)
            x, y = thumbs.to_px(view, a[:, 0], a[:, 1])
            d.line(list(zip((x + dx).tolist(), y.tolist())), fill=col, width=width, joint="curve")
    return lay


def make_archive_11lines() -> Image.Image:
    """1. Official Archive / Mockumentary File: aged map paper, ink Japan, 11 crimson boundary lines, redacted bar."""
    # Shift Japan slightly right so the left half holds clean serif typography
    view = {"center": [132.2, 38.4], "zoom": 5.35}

    import duckdb

    lon, lat, pop = duckdb.connect().execute(
        f"select lon, lat, pop from '{thumbs.CACHE / 'mesh_muni.parquet'}'"
    ).fetchnumpy().values()
    x, y = thumbs.to_px(view, lon, lat)
    ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
    acc = np.zeros((H, W), np.float64)
    np.add.at(acc, (y[ok].astype(int), x[ok].astype(int)), pop[ok])
    v = np.clip(np.log1p(acc) / np.log1p(40000), 0, 1)
    core = Image.fromarray((v * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
    pop_ink = np.asarray(core, np.float32)[..., None] / 255.0

    # Land mask & coast
    land = Image.new("L", (W, H), 0)
    coast = Image.new("L", (W, H), 0)
    ld, cd = ImageDraw.Draw(land), ImageDraw.Draw(coast)
    gj = json.loads((thumbs.CACHE / "land.geojson").read_text())
    for f in gj["features"]:
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"] if g["type"] == "MultiPolygon" else []
        for poly in polys:
            a = np.asarray(poly[0])
            px, py = thumbs.to_px(view, a[:, 0], a[:, 1])
            if px.max() < 0 or px.min() > W or py.max() < 0 or py.min() > H:
                continue
            pts = list(zip(px.tolist(), py.tolist()))
            if len(pts) > 2:
                ld.polygon(pts, fill=255)
                cd.line(pts + [pts[0]], fill=255, width=3)

    lm = np.asarray(land, np.float32)[..., None] / 255.0
    cm = np.asarray(coast, np.float32)[..., None] / 255.0

    # Aged paper base at 1920x1080 then scale cleanly to 1280x720
    paper = np.ones((H, W, 3), np.float32) * np.array([0.88, 0.85, 0.78], np.float32)
    paper *= vignette_mask(W, H, cx=0.58, cy=0.46, strength=0.46, power=1.7)
    paper = add_grain(paper, strength=0.026, seed=131)

    img = Image.fromarray((paper * 255).astype(np.uint8))
    dr = ImageDraw.Draw(img)
    grid_col = (182, 175, 160)
    for gx in range(180, W, 240):
        dr.line([(gx, 0), (gx, H)], fill=grid_col, width=1)
    for gy in range(135, H, 240):
        dr.line([(0, gy), (W, gy)], fill=grid_col, width=1)

    arr = np.asarray(img, np.float32) / 255.0
    arr = arr * (1.0 - 0.16 * lm)
    arr = arr * (1.0 - 0.68 * pop_ink)
    arr = arr * (1.0 - 0.62 * cm)
    base_rgba = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    # Overlay the 11 crimson boundary lines
    lines = draw_crimson_lines(view, width=6, spread=4.5)
    base_rgba.alpha_composite(lines)
    img = base_rgba.resize((TW, TH), Image.LANCZOS).convert("RGB")

    dr = ImageDraw.Draw(img)
    dark_ink = (22, 20, 19)

    # Redacted callout in the clean Sea-of-Japan margin above Honshu (clear of headline & sub-caption)
    nx, ny = thumbs.to_px(view, *thumbs.NAGOYA)
    nx, ny = float(nx) * TW / W, float(ny) * TH / H
    bx, by, bw, bh = 668, 290, 178, 34
    dr.line([(nx - 14, ny - 10), (bx + bw, by + 17)], fill=CRIMSON, width=2)
    dr.rectangle([bx, by, bx + bw, by + bh], fill=dark_ink)
    f_lbl = load_font(FONT_SERIF_BOLD, 19)
    dr.text((bx, by - 26), "境界線11本 (内訳非公開)", font=f_lbl, fill=(75, 68, 60))

    # Top-left archival header
    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "調査記録  |  地理異変探索室", font=f_meta, fill=(65, 60, 54))
    dr.line([(54, 82), (520, 82)], fill=(95, 88, 78), width=2)

    # Headline: pure serif, no POP white stroke
    f_main = load_font(FONT_SERIF_BLK, 80)
    f_big = load_font(FONT_SERIF_BLK, 110)
    dr.text((48, 124), "東日本と西日本の", font=f_main, fill=dark_ink)
    dr.text((48, 240), "境目が", font=f_main, fill=dark_ink)
    w0 = dr.textlength("境目が", font=f_main)
    dr.text((48 + w0 + 4, 218), "11本", font=f_big, fill=CRIMSON)
    w1 = dr.textlength("11本", font=f_big)
    dr.text((48 + w0 + w1 + 4, 240), "ある", font=f_main, fill=dark_ink)

    f_sub = load_font(FONT_SERIF_BOLD, 25)
    dr.text((54, 376), "電気・方言・気象庁・食文化を重ねた結果", font=f_sub, fill=(75, 70, 62))

    paste_direct_hanko(img, centre=(168, 572), size=182, angle=-8.5, color=CRIMSON, seed=19)
    return img


def make_monitor_nagoya() -> Image.Image:
    """2. Night Observation Monitor: darkened Chubu aerial + 11 glowing lines + crimson crosshair on Nagoya."""
    # Shift view slightly right so Nagoya and both line clusters sit in the right 55%
    view = thumbs.VIEWS["chubu"]
    bg = thumbs.frame("chubu").convert("RGB")
    arr = np.asarray(bg, np.float32) / 255.0

    # Cool dark night-telemetry grade
    lum = arr.mean(axis=2, keepdims=True)
    arr = arr * 0.35 + lum * np.array([0.24, 0.34, 0.44], np.float32) * 0.65
    arr *= 0.68

    # Composite the 11 bright lines at 1920x1080
    base_rgba = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    lines = thumbs.lines_layer(view, width=10, spread=9.5, glow=True)
    base_rgba.alpha_composite(lines)

    # Crop credit strip and resize to 1280x720
    im = thumbs.finish(base_rgba.convert("RGB"))
    arr = np.asarray(im, np.float32) / 255.0

    # Left-side dark gradient for crisp white/crimson serif readability
    yy, xx = np.mgrid[0:TH, 0:TW]
    left_shade = np.clip(0.18 + 0.82 * np.clip((xx / TW - 0.14) / 0.44, 0.0, 1.0), 0.18, 1.0)[..., None]
    arr *= left_shade

    scan = np.ones((TH, 1, 1), np.float32)
    scan[::4, :, :] = 0.88
    arr *= scan
    arr *= vignette_mask(TW, TH, cx=0.62, cy=0.52, strength=0.48, power=1.6)
    arr = add_grain(arr, strength=0.022, seed=223)
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    # Crimson glow + crosshair on Nagoya
    nx, ny = thumbs.to_px(view, *thumbs.NAGOYA)
    nx = float(nx) * TW / W
    ny = float(ny) * TH / (H - thumbs.CREDIT)

    glow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([nx - 42, ny - 42, nx + 42, ny + 42], fill=(235, 28, 36, 130))
    glow = glow.filter(ImageFilter.GaussianBlur(16))
    img.alpha_composite(glow)

    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    # Viewfinder corners
    c_col = (180, 198, 215, 125)
    pad, clen = 34, 30
    for x0, y0, dx, dy in [(pad, pad, 1, 1), (TW - pad, pad, -1, 1), (pad, TH - pad, 1, -1), (TW - pad, TH - pad, -1, -1)]:
        dr.line([(x0, y0), (x0 + dx * clen, y0)], fill=c_col, width=2)
        dr.line([(x0, y0), (x0, y0 + dy * clen)], fill=c_col, width=2)

    r = 32
    dr.ellipse([nx - r, ny - r, nx + r, ny + r], outline=(255, 58, 64, 240), width=4)
    dr.line([(nx - r - 14, ny), (nx - r + 6, ny)], fill=(255, 58, 64, 225), width=2)
    dr.line([(nx + r - 6, ny), (nx + r + 14, ny)], fill=(255, 58, 64, 225), width=2)
    dr.line([(nx, ny - r - 14), (nx, ny - r + 6)], fill=(255, 58, 64, 225), width=2)
    dr.line([(nx, ny + r - 6), (nx, ny + r + 14)], fill=(255, 58, 64, 225), width=2)
    dr.ellipse([nx - 4, ny - 4, nx + 4, ny + 4], fill=(255, 235, 235, 255))

    f_ng = load_font(FONT_SERIF_BLK, 36)
    dr.text((nx - 54, ny + 42), "名古屋", font=f_ng, fill=(248, 248, 250, 255),
            stroke_width=5, stroke_fill=(6, 9, 14, 235))

    # Top-left telemetry indicator
    dr.ellipse([58, 52, 74, 68], fill=(230, 32, 38, 255))
    f_hud = load_font(FONT_SANS_BOLD, 23)
    dr.text((86, 46), "LOC-CHUBU  //  境界異常検知", font=f_hud, fill=(215, 224, 232, 225))

    # Main headline (left column, clean separation from Nagoya)
    shadow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    f_sub = load_font(FONT_SERIF_BLK, 86)
    f_big = load_font(FONT_SERIF_BLK, 104)

    def put_text(x, y, text, font, fill):
        ds.text((x + 4, y + 6), text, font=font, fill=(0, 0, 0, 245))
        dr.text((x, y), text, font=font, fill=fill)

    put_text(52, 128, "名古屋は", f_sub, (240, 244, 248, 255))
    put_text(52, 244, "東日本？", f_big, (244, 42, 48, 255))
    put_text(52, 372, "西日本？", f_big, (240, 244, 248, 255))

    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(shadow)
    img.alpha_composite(ov)
    out = img.convert("RGB")
    alert_badge(out, x=58, y=548, w=238, h=94, label="異 変", sub="地理異変探索室")
    return out


def make_uncanny_sekigahara() -> Image.Image:
    """3. Quiet Uncanny / Psychological Mystery: moody foggy 3D Sekigahara split by a stark crimson line."""
    raw = thumbs.finish(thumbs.frame("sekigahara"))
    arr = np.asarray(raw, np.float32) / 255.0

    # Keep the vivid crimson boundary line intact while muting terrain into foggy dark slate
    red_mask = np.clip((arr[..., 0] - np.maximum(arr[..., 1], arr[..., 2])) * 3.0 - 0.25, 0.0, 1.0)[..., None]
    lum = arr.mean(axis=2, keepdims=True)
    fog_terrain = (lum * 0.72) * np.array([0.74, 0.78, 0.84], np.float32)
    vivid_red = np.array([0.86, 0.11, 0.14], np.float32)
    arr = fog_terrain * (1.0 - red_mask) + vivid_red * red_mask

    # Upper-left darkening for crisp white serif legibility
    yy, xx = np.mgrid[0:TH, 0:TW]
    ul_shade = np.clip(1.0 - 0.64 * np.exp(-((xx / TW) ** 2 / 0.45 + (yy / TH) ** 2 / 0.48)), 0.26, 1.0)[..., None]
    arr *= ul_shade
    arr *= vignette_mask(TW, TH, cx=0.58, cy=0.54, strength=0.54, power=1.55)
    arr = add_grain(arr, strength=0.025, seed=329)

    canvas = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "地理異変探索室", font=f_meta, fill=(215, 222, 228, 225))
    canvas.alpha_composite(ov)

    img = canvas.convert("RGB")
    quiet_uneasy_headline(
        img,
        ["日本の境目は", "本当に関ヶ原？"],
        x=48,
        y=108,
        size=102,
        red={(1, 0)},
        seed=41,
        ink=(242, 244, 246),
        accent=(238, 38, 46),
    )
    paste_direct_hanko(img, centre=(162, 572), size=178, angle=-9.0, color=(232, 36, 44), seed=37)
    return img


def save_release(img: Image.Image, name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.jpg"
    img.convert("RGB").save(p, "JPEG", quality=92)
    assert p.stat().st_size < 2_000_000, p
    return p


def main():
    made = [
        save_release(make_archive_11lines(), "1-archive-11lines"),
        save_release(make_monitor_nagoya(), "2-monitor-nagoya"),
        save_release(make_uncanny_sekigahara(), "3-uncanny-sekigahara"),
    ]

    SHEET_OUT.parent.mkdir(parents=True, exist_ok=True)
    tw, th = 360, 202
    sheet = Image.new("RGB", (tw * 3 + 80, th + 64), (24, 24, 26))
    ds = ImageDraw.Draw(sheet)
    fl = load_font(FONT_SANS_BLK, 18)
    labels = [
        "1. 公的調査ファイル (日本11本の線)",
        "2. 夜間観測モニター (中部・名古屋)",
        "3. 静かな違和感 (3D関ヶ原)",
    ]
    for i, (p, lbl) in enumerate(zip(made, labels)):
        x = 20 + i * (tw + 20)
        ds.text((x, 14), lbl, font=fl, fill=(235, 235, 235))
        sheet.paste(Image.open(p).resize((tw, th), Image.LANCZOS), (x, 42))
    sheet.save(SHEET_OUT)
    for p in made:
        print(p, p.stat().st_size)
    print("SHEET:", SHEET_OUT)


if __name__ == "__main__":
    main()
