"""Refined 「地理異変探索室」 thumbnails for stack-tokyo-buildings (3 A/B test candidates).

    systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
      uv run --no-project --with numpy --with pillow python anomaly.py

Writes 3 distinct A/B test candidates into:
  projects/_release/2026-12/2026-12-17-stack-tokyo-buildings/thumbnails/

  1-monitor-space.jpg      夜間観測モニター型: 地球と月、宇宙へ突き抜ける187万件の塔 + 赤い照準 + 警告タグ「異 変」
  2-archive-dots.jpg       公的調査ファイル型: 古地図用紙に墨の東京23区187万件 + 到達高度の黒塗り伏字 + 透過朱印「異変」
  3-uncanny-skyline.jpg    静かな違和感型:     東京23区スカイラインから天を貫く塔 + 白縁なし不揃い明朝 + 透過朱印「異変」

Also writes a mobile-scale contact sheet to thumbnails/out/anomaly_small.png.
No answer is shown: no final height (17,137 km), no GPS/Moon verdict, no ward name, no use-share.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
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

OUT = REPO / "projects/_release/2026-12/2026-12-17-stack-tokyo-buildings/thumbnails"
SHEET_OUT = HERE / "out/anomaly_small.png"
TW, TH = 1280, 720

FONT_SERIF_BLK = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc"
FONT_SERIF_BOLD = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
FONT_SANS_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_SANS_BLK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"


def load_font(path: str, px: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, px)
    except OSError:
        return ImageFont.truetype(FONT_SERIF_BLK, px)


def render_earth_arc() -> Image.Image:
    """Earth curving along the bottom-right, centred near Japan, toned slightly cool for suspense."""
    tex = np.asarray(Image.open(HERE / "assets/earth_bluemarble_4096.jpg").convert("RGB")).astype(np.float32) / 255.0
    # Slightly cool & desaturated earth so the tower and crimson telemetry stand out
    lum = tex.mean(axis=2, keepdims=True)
    tex = tex * 0.78 + lum * np.array([0.85, 0.92, 1.0], np.float32) * 0.22
    arr = thumbs.sphere(TW, TH, tex, cx=825, cy=1130, r=555, lon0=139.7, lat0=35.7, light=(-0.45, -0.30, 0.85), amb=0.26)
    a = (arr.max(2) > 0.008).astype(np.float32)
    earth = Image.fromarray(np.dstack([np.clip(arr, 0, 1) * 255, a * 255]).astype(np.uint8))

    # Subtle cool atmospheric rim glow
    rim = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(rim)
    dr.ellipse((825 - 562, 1130 - 562, 825 + 562, 1130 + 562), outline=(110, 175, 240, 130), width=14)
    rim = rim.filter(ImageFilter.GaussianBlur(14))
    rim.alpha_composite(earth)
    return rim


def make_monitor_space(d: dict[str, np.ndarray], moon_img: Image.Image) -> Image.Image:
    """1. Night Observation Monitor: Earth + Moon + tower piercing space + crimson telemetry + alert badge."""
    base = thumbs.stars(seed=11, n=220).convert("RGB")
    arr = np.asarray(base, np.float32) / 255.0
    # Deep cool night void
    arr = arr * 0.65 + np.array([0.022, 0.035, 0.050], np.float32)

    # Composite Earth & Moon
    canvas = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    canvas.alpha_composite(render_earth_arc())
    canvas.alpha_composite(moon_img, (1030, 20))

    # Tower piercing straight out of Tokyo into space
    tx = 825
    t_img = thumbs.tower(d, TW, top_y=-20, base_y=645, cx=tx, width_px=38, seed=13, px_per_m=0.44)
    canvas.alpha_composite(t_img)

    # Apply subtle CRT scanlines + vignette + grain
    arr = np.asarray(canvas.convert("RGB"), np.float32) / 255.0
    scan = np.ones((TH, 1, 1), np.float32)
    scan[::4, :, :] = 0.90
    arr *= scan
    arr *= vignette_mask(TW, TH, cx=0.60, cy=0.46, strength=0.48, power=1.6)
    arr = add_grain(arr, strength=0.020, seed=202)
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    # Crimson glow + crosshairs along the tower trajectory
    glow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow)
    for py in (585, 360, 155):
        dg.ellipse([tx - 24, py - 24, tx + 24, py + 24], fill=(230, 28, 36, 115))
    glow = glow.filter(ImageFilter.GaussianBlur(12))
    img.alpha_composite(glow)

    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    # Viewfinder corners
    c_col = (180, 195, 210, 115)
    pad, clen = 34, 30
    for x0, y0, dx, dy in [
        (pad, pad, 1, 1),
        (TW - pad, pad, -1, 1),
        (pad, TH - pad, 1, -1),
        (TW - pad, TH - pad, -1, -1),
    ]:
        dr.line([(x0, y0), (x0 + dx * clen, y0)], fill=c_col, width=2)
        dr.line([(x0, y0), (x0, y0 + dy * clen)], fill=c_col, width=2)

    # Fine crimson altitude ruler & crosshairs next to the tower
    dr.line([(tx + 34, 48), (tx + 34, 595)], fill=(245, 55, 62, 165), width=2)
    for py in range(70, 590, 40):
        tick = 14 if (py - 70) % 120 == 0 else 7
        dr.line([(tx + 34, py), (tx + 34 + tick, py)], fill=(245, 55, 62, 185), width=2)
    # Crosshair at Earth launch point (Tokyo)
    r = 16
    dr.ellipse([tx - r, 585 - r, tx + r, 585 + r], outline=(255, 64, 70, 230), width=2)
    dr.ellipse([tx - 4, 585 - 4, tx + 4, 585 + 4], fill=(255, 230, 230, 255))

    # Dashed crimson trajectory toward the Moon with '?'
    for step in range(1, 7):
        u0 = step / 8.0
        u1 = (step + 0.45) / 8.0
        x0 = tx + 34 + (1085 - (tx + 34)) * u0
        y0 = 155 + (115 - 155) * u0
        x1 = tx + 34 + (1085 - (tx + 34)) * u1
        y1 = 155 + (115 - 155) * u1
        dr.line([(x0, y0), (x1, y1)], fill=(245, 58, 64, 175), width=2)

    # Top-left telemetry indicator (no episode numbering)
    dr.ellipse([58, 52, 74, 68], fill=(230, 32, 38, 255))
    f_hud = load_font(FONT_SANS_BOLD, 23)
    dr.text((86, 46), "EXP-TOKYO  //  思考実験・前編", font=f_hud, fill=(210, 218, 224, 215))

    # Main headline: sharp white + crimson Serif, dark soft shadow only
    shadow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    f_main = load_font(FONT_SERIF_BLK, 94)
    f_big = load_font(FONT_SERIF_BLK, 102)

    def put_text(x, y, text, font, fill):
        ds.text((x + 4, y + 6), text, font=font, fill=(0, 0, 0, 240))
        dr.text((x, y), text, font=font, fill=fill)

    put_text(54, 134, "東京の建物を", f_main, (240, 244, 248, 255))
    put_text(54, 254, "全部積んだら", f_main, (240, 244, 248, 255))
    put_text(54, 376, "月まで届く！？", f_big, (242, 42, 48, 255))

    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(shadow)
    img.alpha_composite(ov)
    out = img.convert("RGB")
    alert_badge(out, x=58, y=552, w=238, h=94, label="異 変", sub="地理異変探索室")
    return out


def make_archive_dots(d: dict[str, np.ndarray], moon_img: Image.Image) -> Image.Image:
    """2. Official Archive / Mockumentary File: aged survey paper, 1.87M ink dots of Tokyo 23 wards, redacted height."""
    paper = np.ones((TH, TW, 3), np.float32) * np.array([0.88, 0.85, 0.78], np.float32)
    paper *= vignette_mask(TW, TH, cx=0.58, cy=0.46, strength=0.46, power=1.7)
    paper = add_grain(paper, strength=0.028, seed=101)
    img = Image.fromarray((paper * 255).astype(np.uint8))

    # Survey grid
    dr = ImageDraw.Draw(img)
    grid_col = (182, 175, 160)
    for gx in range(120, TW, 160):
        dr.line([(gx, 0), (gx, TH)], fill=grid_col, width=1)
    for gy in range(90, TH, 160):
        dr.line([(0, gy), (TW, gy)], fill=grid_col, width=1)

    # Render 1.87M Tokyo buildings as dark archival ink on the right
    dots_rgba = thumbs.dots(d, 580, 560)
    dots_v = np.asarray(dots_rgba, np.float32)[..., 3] / 255.0
    arr = np.asarray(img, np.float32) / 255.0
    ox, oy = 655, 130
    h_d, w_d = dots_v.shape
    patch = arr[oy : oy + h_d, ox : ox + w_d]
    # Multiply paper with charcoal ink density
    ink_strength = np.clip(dots_v * 0.90, 0.0, 0.90)[..., None]
    arr[oy : oy + h_d, ox : ox + w_d] = patch * (1.0 - ink_strength) + np.array([0.08, 0.08, 0.09], np.float32) * ink_strength

    # Subtle monochrome etched Moon in top-right (matching two-part Moon motif)
    m_small = moon_img.resize((165, 165), Image.LANCZOS)
    m_arr = np.asarray(m_small, np.float32) / 255.0
    m_lum = m_arr[..., :3].mean(axis=2, keepdims=True)
    m_a = np.clip((m_arr[..., 3:4] - 0.25) / 0.75, 0.0, 1.0) * 0.58
    mx, my = 1078, 22
    mp = arr[my : my + 165, mx : mx + 165]
    arr[my : my + 165, mx : mx + 165] = mp * (1.0 - m_a) + (0.18 + 0.50 * m_lum) * m_a

    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    dr = ImageDraw.Draw(img)
    dark_ink = (22, 20, 19)

    # Crimson vertical measurement axis rising from central Tokyo + redacted height bar (clear of text & map!)
    axis_x, axis_y0, axis_y1 = 955, 435, 22
    dr.line([(axis_x, axis_y0), (axis_x, axis_y1)], fill=CRIMSON, width=3)
    dr.polygon([(axis_x, axis_y1 - 8), (axis_x - 8, axis_y1 + 10), (axis_x + 8, axis_y1 + 10)], fill=CRIMSON)
    dr.ellipse([axis_x - 16, axis_y0 - 16, axis_x + 16, axis_y0 + 16], outline=CRIMSON, width=3)
    dr.ellipse([axis_x - 7, axis_y0 - 7, axis_x + 7, axis_y0 + 7], fill=CRIMSON)

    # Redacted altitude callout in the clean upper-middle paper margin (hides 17,137 km!)
    bx, by, bw, bh = 682, 74, 175, 36
    dr.line([(axis_x, 92), (bx + bw, 92)], fill=CRIMSON, width=2)
    dr.rectangle([bx, by, bx + bw, by + bh], fill=dark_ink)
    f_km = load_font(FONT_SERIF_BOLD, 28)
    dr.text((bx + bw + 8, by + 2), "km", font=f_km, fill=CRIMSON)
    f_lbl = load_font(FONT_SERIF_BOLD, 20)
    dr.text((bx, by - 28), "実測到達高度 (非公開)", font=f_lbl, fill=(75, 68, 60))

    # Top-left archival header
    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "調査記録  |  地理異変探索室【前編】", font=f_meta, fill=(65, 60, 54))
    dr.line([(54, 82), (520, 82)], fill=(95, 88, 78), width=2)

    # Main headline: pure serif, no POP white stroke, clean separation from map
    f_main = load_font(FONT_SERIF_BLK, 88)
    f_big = load_font(FONT_SERIF_BLK, 102)
    dr.text((48, 128), "建物", font=f_main, fill=dark_ink)
    w0 = dr.textlength("建物", font=f_main)
    dr.text((48 + w0 + 4, 116), "187万件", font=f_big, fill=CRIMSON)
    dr.text((48, 246), "全部積んだら", font=f_main, fill=dark_ink)

    f_sub = load_font(FONT_SERIF_BOLD, 28)
    dr.text((54, 382), "東京23区 PLATEAU実測 ── 宇宙へ届くか", font=f_sub, fill=(75, 70, 62))

    paste_direct_hanko(img, centre=(168, 572), size=182, angle=-8.5, color=CRIMSON, seed=7)
    return img


def make_uncanny_skyline(d: dict[str, np.ndarray], moon_img: Image.Image) -> Image.Image:
    """3. Quiet Uncanny / Psychological Mystery: dim foggy Tokyo skyline, lone tower piercing the sky, stroke-free uneasy serif."""
    # Dim misty night-overcast gradient (moody slate, neither flat grey nor loud black)
    yy, _ = np.mgrid[0:TH, 0:TW]
    t = (yy / TH)[..., None].astype(np.float32)
    bg = (1.0 - t) * np.array([0.10, 0.12, 0.15], np.float32) + t * np.array([0.22, 0.23, 0.25], np.float32)
    bg *= vignette_mask(TW, TH, cx=0.62, cy=0.50, strength=0.58, power=1.55)
    bg = add_grain(bg, strength=0.026, seed=303)
    canvas = Image.fromarray((np.clip(bg, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    # Moon in top-right (slightly dimmed into the mist)
    m_arr = np.asarray(moon_img, np.float32)
    m_arr[..., 3] *= 0.85
    canvas.alpha_composite(Image.fromarray(m_arr.astype(np.uint8)), (1040, 22))

    # 3D Tokyo skyline from PLATEAU (toned cooler & starker)
    c_img = thumbs.city(d, TW, TH, horizon=545, cam_back_km=9.5, cam_up_km=2.2, exag=6.2, scale=1.02)
    c_arr = np.asarray(c_img, np.float32)
    c_arr[..., 0] *= 0.85
    c_arr[..., 1] *= 0.88
    c_arr[..., 2] *= 1.05
    canvas.alpha_composite(Image.fromarray(np.clip(c_arr, 0, 255).astype(np.uint8)))

    # Stark tower rising vertically from the skyline
    tx = 905
    t_img = thumbs.tower(d, TW, top_y=-20, base_y=645, cx=tx, width_px=42, seed=19, px_per_m=0.48)
    canvas.alpha_composite(t_img)

    # Subtle crimson anomaly vertical hairline & base marker
    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    dr.line([(tx - 32, 0), (tx - 32, 640)], fill=(225, 36, 44, 150), width=2)
    dr.ellipse([tx - 12, 632 - 12, tx + 12, 632 + 12], outline=(235, 42, 50, 220), width=2)
    dr.ellipse([tx - 5, 632 - 5, tx + 5, 632 + 5], fill=(235, 42, 50, 240))

    # Small quiet header top-left
    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "【前編】地理異変探索室", font=f_meta, fill=(200, 206, 212, 210))
    canvas.alpha_composite(ov)

    img = canvas.convert("RGB")
    # Stroke-free uneasy serif in pale bone-white + crimson accent on "全"
    quiet_uneasy_headline(
        img,
        ["この街の建物を", "全部積んだら？"],
        x=48,
        y=112,
        size=102,
        red={(1, 0)},
        seed=29,
        ink=(238, 240, 242),
        accent=(232, 34, 42),
    )
    paste_direct_hanko(img, centre=(162, 572), size=178, angle=-9.0, color=(224, 34, 42), seed=23)
    return img


def save_release(img: Image.Image, name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.jpg"
    img.convert("RGB").save(p, "JPEG", quality=92)
    assert p.stat().st_size < 2_000_000, p
    return p


def main():
    d = thumbs.load()
    moon_img = thumbs.moon(86)

    made = [
        save_release(make_monitor_space(d, moon_img), "1-monitor-space"),
        save_release(make_archive_dots(d, moon_img), "2-archive-dots"),
        save_release(make_uncanny_skyline(d, moon_img), "3-uncanny-skyline"),
    ]

    # Contact sheet at mobile scale
    SHEET_OUT.parent.mkdir(parents=True, exist_ok=True)
    tw, th = 360, 202
    sheet = Image.new("RGB", (tw * 3 + 80, th + 64), (24, 24, 26))
    ds = ImageDraw.Draw(sheet)
    fl = load_font(FONT_SANS_BLK, 18)
    labels = [
        "1. 夜間観測モニター (宇宙・月)",
        "2. 公的調査ファイル (23区187万件)",
        "3. 静かな違和感 (東京スカイライン)",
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
