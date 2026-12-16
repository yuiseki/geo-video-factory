"""Refined 「地理異変探索室」 thumbnails for shibuya-complex-valley (3 A/B test candidates).

    systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
      uv run --no-project --with numpy --with pillow python anomaly.py

Writes 3 distinct A/B test candidates into:
  projects/_release/2026-12/2026-12-19-shibuya-complex-valley/thumbnails/

  1-monitor-xray.jpg       夜間観測モニター型: 透かし3D渋谷+路線網 + 照準 + 「渋谷駅の地下鉄が / 地上3階を走る」 + 警告タグ「異 変」
  2-archive-split.jpg      公的調査ファイル型: 古地図用紙 + 建物あり/消し3D対比 + 黒塗り伏字 + 「渋谷の建物を / 全部消したら」 + 透過朱印
  3-uncanny-valley.jpg     静かな違和感型:     霧の透かし3D渋谷と谷 + 白縁なし不揃い明朝「渋谷駅の構造が / 何かおかしい」 + 透過朱印

Also writes a mobile-scale contact sheet to thumbnails/out/anomaly_small.png.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
TRIAL_OUT = PROJ / "trial/out"
REPO = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
sys.path.insert(0, str(REPO / ".agents/skills/geo-video-thumbnail/assets"))

from ihen_stamp import (  # noqa: E402
    CRIMSON,
    add_grain,
    alert_badge,
    paste_direct_hanko,
    quiet_uneasy_headline,
    vignette_mask,
)

OUT = REPO / "projects/_release/2026-12/2026-12-19-shibuya-complex-valley/thumbnails"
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


def load_clean_frame(rel: str) -> Image.Image:
    """Load a 1920x1080 render frame and crop out the bottom credit strip before scaling to 1280x720."""
    im = Image.open(TRIAL_OUT / rel).convert("RGB")
    w, h = im.size
    # Crop bottom 6% to remove small GSI credit text cleanly while keeping aspect
    crop_h = int(h * 0.94)
    crop_w = int(crop_h * 16 / 9)
    x0 = (w - crop_w) // 2
    return im.crop((x0, 0, x0 + crop_w, crop_h)).resize((TW, TH), Image.LANCZOS)


def make_monitor_xray() -> Image.Image:
    """1. Night Observation Monitor: X-ray 3D Shibuya + transit lines darkened into night telemetry."""
    base = load_clean_frame("thumb-bg-dense-lines/frames/00000.jpg")
    arr = np.asarray(base, np.float32) / 255.0

    # Preserve bright colored transit lines while cooling & darkening the city/terrain into night monitor tones
    sat = arr.max(axis=2, keepdims=True) - arr.min(axis=2, keepdims=True)
    line_mask = np.clip((sat - 0.35) * 3.0, 0.0, 1.0)
    lum = arr.mean(axis=2, keepdims=True)
    dark_city = (lum ** 1.25) * np.array([0.28, 0.40, 0.52], np.float32)
    arr = dark_city * (1.0 - line_mask * 0.78) + arr * (line_mask * 0.78) * 0.95

    # Left-side dark gradient for crisp white/crimson serif readability
    yy, xx = np.mgrid[0:TH, 0:TW]
    left_shade = np.clip(0.24 + 0.76 * np.clip((xx / TW - 0.16) / 0.48, 0.0, 1.0), 0.24, 1.0)[..., None]
    arr *= left_shade

    # CRT scanlines + vignette + grain
    scan = np.ones((TH, 1, 1), np.float32)
    scan[::4, :, :] = 0.88
    arr *= scan
    arr *= vignette_mask(TW, TH, cx=0.62, cy=0.52, strength=0.45, power=1.6)
    arr = add_grain(arr, strength=0.022, seed=211)
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    # Crimson glow + crosshair at Shibuya station core (valley intersection)
    sx, sy = 760, 445
    glow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([sx - 44, sy - 44, sx + 44, sy + 44], fill=(230, 28, 36, 125))
    glow = glow.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(glow)

    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    # Viewfinder corners
    c_col = (180, 198, 215, 125)
    pad, clen = 34, 30
    for x0, y0, dx, dy in [(pad, pad, 1, 1), (TW - pad, pad, -1, 1), (pad, TH - pad, 1, -1), (TW - pad, TH - pad, -1, -1)]:
        dr.line([(x0, y0), (x0 + dx * clen, y0)], fill=c_col, width=2)
        dr.line([(x0, y0), (x0, y0 + dy * clen)], fill=c_col, width=2)

    # Crosshair on Shibuya station
    r = 28
    dr.ellipse([sx - r, sy - r, sx + r, sy + r], outline=(255, 60, 66, 235), width=3)
    dr.line([(sx - r - 14, sy), (sx - r + 6, sy)], fill=(255, 60, 66, 220), width=2)
    dr.line([(sx + r - 6, sy), (sx + r + 14, sy)], fill=(255, 60, 66, 220), width=2)
    dr.line([(sx, sy - r - 14), (sx, sy - r + 6)], fill=(255, 60, 66, 220), width=2)
    dr.line([(sx, sy + r - 6), (sx, sy + r + 14)], fill=(255, 60, 66, 220), width=2)
    dr.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(255, 235, 235, 255))

    # Top-left telemetry indicator
    dr.ellipse([58, 52, 74, 68], fill=(230, 32, 38, 255))
    f_hud = load_font(FONT_SANS_BOLD, 23)
    dr.text((86, 46), "LOC-SHIBUYA  //  地形異常検知", font=f_hud, fill=(215, 224, 232, 225))

    # Headline: sharp white + crimson Serif, soft dark shadow only
    shadow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    f_main = load_font(FONT_SERIF_BLK, 90)
    f_big = load_font(FONT_SERIF_BLK, 108)

    def put_text(x, y, text, font, fill):
        ds.text((x + 4, y + 6), text, font=font, fill=(0, 0, 0, 245))
        dr.text((x, y), text, font=font, fill=fill)

    put_text(52, 140, "渋谷駅の地下鉄が", f_main, (242, 245, 248, 255))
    put_text(52, 272, "地上3階", f_big, (244, 42, 48, 255))
    w3 = dr.textlength("地上3階", font=f_big)
    put_text(52 + w3 + 4, 290, "を走る", f_main, (242, 245, 248, 255))

    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(shadow)
    img.alpha_composite(ov)
    out = img.convert("RGB")
    alert_badge(out, x=58, y=548, w=238, h=94, label="異 変", sub="地理異変探索室")
    return out


def make_archive_split() -> Image.Image:
    """2. Official Archive / Mockumentary File: aged survey sheet with Buildings vs Cleared-Valley 3D plate + redacted bar."""
    paper = np.ones((TH, TW, 3), np.float32) * np.array([0.88, 0.85, 0.78], np.float32)
    paper *= vignette_mask(TW, TH, cx=0.56, cy=0.46, strength=0.44, power=1.7)
    paper = add_grain(paper, strength=0.026, seed=119)
    img = Image.fromarray((paper * 255).astype(np.uint8))

    dr = ImageDraw.Draw(img)
    grid_col = (182, 175, 160)
    for gx in range(120, TW, 160):
        dr.line([(gx, 0), (gx, TH)], fill=grid_col, width=1)
    for gy in range(90, TH, 160):
        dr.line([(0, gy), (TW, gy)], fill=grid_col, width=1)

    # Archival photographic plate on the right half: split Buildings (left) / Cleared 3x Valley (right)
    bldg = load_clean_frame("thumb-bg-buildings-x3/frames/00000.jpg")
    val = load_clean_frame("thumb-bg-valley-x3/frames/00000.jpg")
    pw, ph = 600, 520
    px0, py0 = 640, 152

    # Crop central Shibuya from both and compose split
    b_crop = bldg.crop((240, 80, 960, 704)).resize((pw, ph), Image.LANCZOS)
    v_crop = val.crop((240, 80, 960, 704)).resize((pw, ph), Image.LANCZOS)
    plate = Image.new("RGB", (pw, ph))
    plate.paste(b_crop.crop((0, 0, pw // 2, ph)), (0, 0))
    plate.paste(v_crop.crop((pw // 2, 0, pw, ph)), (pw // 2, 0))

    # Tone plate slightly desaturated/archival so it belongs on the paper
    parr = np.asarray(plate, np.float32) / 255.0
    plum = parr.mean(axis=2, keepdims=True)
    parr = parr * 0.68 + plum * np.array([0.96, 0.93, 0.86], np.float32) * 0.32
    parr = add_grain(parr, strength=0.020, seed=120)
    plate = Image.fromarray((np.clip(parr, 0, 1) * 255).astype(np.uint8))

    # Drop shadow + thin dark archival border around plate
    dr.rectangle([px0 + 6, py0 + 8, px0 + pw + 6, py0 + ph + 8], fill=(130, 124, 112))
    img.paste(plate, (px0, py0))
    dr.rectangle([px0, py0, px0 + pw, py0 + ph], outline=(42, 38, 34), width=3)
    # Center split divider line
    dr.line([(px0 + pw // 2, py0), (px0 + pw // 2, py0 + ph)], fill=(242, 238, 228), width=4)

    # Small plate captions ("現況" / "建物除去")
    f_cap = load_font(FONT_SERIF_BOLD, 20)
    dr.rectangle([px0 + 12, py0 + 12, px0 + 122, py0 + 44], fill=(24, 22, 20))
    dr.text((px0 + 22, py0 + 15), "現況 3D", font=f_cap, fill=(240, 236, 226))
    dr.rectangle([px0 + pw // 2 + 12, py0 + 12, px0 + pw // 2 + 168, py0 + 44], fill=CRIMSON)
    dr.text((px0 + pw // 2 + 22, py0 + 15), "建物除去 (3倍)", font=f_cap, fill=(248, 244, 240))

    # Red circle at the valley bottom on right half + redacted bar above the plate
    vx, vy = px0 + pw // 2 + 135, py0 + 235
    dr.ellipse([vx - 26, vy - 26, vx + 26, vy + 26], outline=CRIMSON, width=4)
    dr.ellipse([vx - 7, vy - 7, vx + 7, vy + 7], fill=CRIMSON)

    dark_ink = (22, 20, 19)
    bx, by, bw, bh = 665, 86, 205, 36
    dr.line([(vx, vy - 26), (bx + bw + 30, by + 18)], fill=CRIMSON, width=2)
    dr.line([(bx + bw, by + 18), (bx + bw + 30, by + 18)], fill=CRIMSON, width=2)
    dr.rectangle([bx, by, bx + bw, by + bh], fill=dark_ink)
    f_lbl = load_font(FONT_SERIF_BOLD, 20)
    dr.text((bx, by - 28), "渋谷駅直下の地形 (非公開)", font=f_lbl, fill=(75, 68, 60))

    # Top-left archival header
    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "調査記録  |  地理異変探索室", font=f_meta, fill=(65, 60, 54))
    dr.line([(54, 82), (520, 82)], fill=(95, 88, 78), width=2)

    # Headline: pure serif, no POP white stroke
    f_main = load_font(FONT_SERIF_BLK, 90)
    f_big = load_font(FONT_SERIF_BLK, 102)
    dr.text((48, 134), "渋谷の建物を", font=f_main, fill=dark_ink)
    dr.text((48, 250), "全部", font=f_big, fill=CRIMSON)
    w0 = dr.textlength("全部", font=f_big)
    dr.text((48 + w0 + 4, 260), "消したら", font=f_main, fill=dark_ink)

    f_sub = load_font(FONT_SERIF_BOLD, 27)
    dr.text((54, 392), "東京都3D点群 × PLATEAU実測", font=f_sub, fill=(75, 70, 62))

    paste_direct_hanko(img, centre=(168, 572), size=182, angle=-8.5, color=CRIMSON, seed=17)
    return img


def make_uncanny_valley() -> Image.Image:
    """3. Quiet Uncanny / Psychological Mystery: moody misty X-ray Shibuya + valley + stroke-free uneasy serif."""
    base = load_clean_frame("thumb-bg-dense/frames/00000.jpg")
    arr = np.asarray(base, np.float32) / 255.0

    # Moody cool-slate fog desaturation so the deep blue valley & white building wireframes feel eerie
    lum = arr.mean(axis=2, keepdims=True)
    arr = arr * 0.48 + lum * np.array([0.46, 0.50, 0.56], np.float32) * 0.52
    arr *= 0.72

    # Upper-left darkening for effortless white serif legibility
    yy, xx = np.mgrid[0:TH, 0:TW]
    ul_shade = np.clip(1.0 - 0.62 * np.exp(-((xx / TW) ** 2 / 0.44 + (yy / TH) ** 2 / 0.50)), 0.28, 1.0)[..., None]
    arr *= ul_shade
    arr *= vignette_mask(TW, TH, cx=0.58, cy=0.52, strength=0.55, power=1.55)
    arr = add_grain(arr, strength=0.025, seed=317)

    canvas = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    # Single unsettling crimson ring marking the bottom of the valley (Shibuya station)
    sx, sy = 765, 455
    dr.ellipse([sx - 34, sy - 34, sx + 34, sy + 34], outline=(235, 38, 46, 230), width=4)
    dr.ellipse([sx - 8, sy - 8, sx + 8, sy + 8], fill=(235, 38, 46, 245))

    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "地理異変探索室", font=f_meta, fill=(210, 216, 224, 220))
    canvas.alpha_composite(ov)

    img = canvas.convert("RGB")
    quiet_uneasy_headline(
        img,
        ["渋谷駅の構造が", "何かおかしい"],
        x=48,
        y=112,
        size=102,
        red={(1, 0)},
        seed=37,
        ink=(242, 244, 246),
        accent=(238, 38, 46),
    )
    paste_direct_hanko(img, centre=(162, 572), size=178, angle=-9.0, color=(232, 36, 44), seed=31)
    return img


def save_release(img: Image.Image, name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.jpg"
    img.convert("RGB").save(p, "JPEG", quality=92)
    assert p.stat().st_size < 2_000_000, p
    return p


def main():
    made = [
        save_release(make_monitor_xray(), "1-monitor-xray"),
        save_release(make_archive_split(), "2-archive-split"),
        save_release(make_uncanny_valley(), "3-uncanny-valley"),
    ]

    SHEET_OUT.parent.mkdir(parents=True, exist_ok=True)
    tw, th = 360, 202
    sheet = Image.new("RGB", (tw * 3 + 80, th + 64), (24, 24, 26))
    ds = ImageDraw.Draw(sheet)
    fl = load_font(FONT_SANS_BLK, 18)
    labels = [
        "1. 夜間観測モニター (透かし+路線網)",
        "2. 公的調査ファイル (建物除去3D対比)",
        "3. 静かな違和感 (透かし渋谷+谷)",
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
