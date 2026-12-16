"""Refined 「地理異変探索室」 thumbnails for roads-to-the-moon (3 A/B test candidates, Part 2).

    systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
      uv run --no-project --with numpy --with pillow python anomaly.py

Paired with Part 1 (stack-tokyo-buildings/thumbnails/anomaly.py): same three refined worldviews
and the same Moon in the top right.

Writes 3 distinct A/B test candidates into:
  projects/_release/2026-12/2026-12-18-roads-to-the-moon/thumbnails/

  1-monitor-space.jpg      夜間観測モニター型: 地球と月、日本から月へ向かう高速道路軌道 + 照準 + 警告タグ「異 変」
  2-archive-roads.jpg      公的調査ファイル型: 古地図用紙に墨と朱の日本全国道路網 + 総延長の黒塗り伏字 + 透過朱印「異変」
  3-uncanny-junction.jpg   静かな違和感型:     暗く霧がかった吹田JCT空撮 + 月 + 白縁なし不揃い明朝 + 透過朱印「異変」

Also writes a mobile-scale contact sheet to thumbnails/out/anomaly_small.png.
No answer is shown: no distance to the Moon, no 1.23M km, no verdict on reaching the Moon, no municipal share.
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
OPENING = PROJ / "opening"
REPO = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
sys.path.insert(0, str(OPENING))
sys.path.insert(0, str(REPO / ".agents/skills/geo-video-thumbnail/assets"))

from compose import Space  # noqa: E402
from ihen_stamp import (  # noqa: E402
    CRIMSON,
    add_grain,
    alert_badge,
    paste_direct_hanko,
    quiet_uneasy_headline,
    vignette_mask,
)

OUT = REPO / "projects/_release/2026-12/2026-12-18-roads-to-the-moon/thumbnails"
SHEET_OUT = HERE / "out/anomaly_small.png"
ASSETS = OPENING / "assets"
ROADS = ASSETS / "roads"
MAP_FRAMES = OPENING / "out/map/frames"
SUITA_LL = (135.5435, 34.8085)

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


def render_moon(r: int = 86) -> Image.Image:
    """Same NASA CGI Moon Kit rendering as Part 1 (stack-tokyo-buildings)."""
    tex = np.asarray(Image.open(ASSETS / "moon_lroc_color_1k.jpg").convert("RGB")).astype(np.float32) / 255.0
    size = 2 * r + 80
    big = np.zeros((1080, 1920, 3), np.float32)
    Space.sphere(big, tex, size / 2, size / 2, r, 0, 0, light=(-0.35, -0.2, 0.9), amb=0.3)
    img = big[:size, :size]
    a = (img.max(2) > 0.01).astype(np.float32)
    m = Image.fromarray(np.dstack([np.clip(img, 0, 1) * 255, a * 255]).astype(np.uint8))
    halo = Image.new("RGBA", m.size, (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse(
        (size / 2 - r - 10, size / 2 - r - 10, size / 2 + r + 10, size / 2 + r + 10),
        fill=(255, 250, 225, 115),
    )
    halo = halo.filter(ImageFilter.GaussianBlur(18))
    halo.alpha_composite(m)
    return halo


def stars(seed: int = 17, n: int = 220) -> Image.Image:
    im = Image.new("RGB", (TW, TH), (6, 9, 14))
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    for _ in range(n):
        x, y, b = rnd.uniform(0, TW), rnd.uniform(0, TH), rnd.randint(60, 190)
        d.point((x, y), fill=(b, b, min(255, b + 18)))
    return im


def make_monitor_space(moon_img: Image.Image) -> Image.Image:
    """1. Night Observation Monitor: Earth + Moon + expressway trajectory leaving Japan + crimson telemetry + alert badge."""
    base = stars(seed=17, n=220)
    arr = np.asarray(base, np.float32) / 255.0
    arr = arr * 0.65 + np.array([0.022, 0.035, 0.050], np.float32)
    canvas = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    # Earth in bottom-right showing Japan near the top of the arc
    tex = np.asarray(Image.open(ASSETS / "earth_bluemarble_4096.jpg").convert("RGB")).astype(np.float32) / 255.0
    lum = tex.mean(axis=2, keepdims=True)
    tex = tex * 0.78 + lum * np.array([0.85, 0.92, 1.0], np.float32) * 0.22
    big = np.zeros((1080, 1920, 3), np.float32)
    cx, cy, r, lon0, lat0 = 1120, 1340, 810, 136.6, 2.0
    Space.sphere(big, tex * 1.45, cx, cy, r, lon0, lat0, light=(-0.45, -0.35, 0.85), amb=0.30)
    earth_rgb = Image.fromarray((np.clip(big, 0, 1) * 255).astype(np.uint8)).resize((TW, TH), Image.LANCZOS)
    ea = (np.asarray(earth_rgb).max(axis=2) > 4).astype(np.uint8) * 255
    earth = earth_rgb.convert("RGBA")
    earth.putalpha(Image.fromarray(ea))

    # Atmospheric rim glow
    rim = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    scx, scy, sr = cx * TW / 1920, cy * TH / 1080, r * TW / 1920
    ImageDraw.Draw(rim).ellipse((scx - sr - 6, scy - sr - 6, scx + sr + 6, scy + sr + 6), outline=(110, 175, 240, 125), width=12)
    rim = rim.filter(ImageFilter.GaussianBlur(14))
    rim.alpha_composite(earth)
    canvas.alpha_composite(rim)

    # Moon top-right (same position as Part 1)
    canvas.alpha_composite(moon_img, (1030, 20))

    # CRT scanlines + vignette + grain
    arr = np.asarray(canvas.convert("RGB"), np.float32) / 255.0
    scan = np.ones((TH, 1, 1), np.float32)
    scan[::4, :, :] = 0.90
    arr *= scan
    arr *= vignette_mask(TW, TH, cx=0.60, cy=0.46, strength=0.46, power=1.6)
    arr = add_grain(arr, strength=0.020, seed=208)
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    # Japan launch point (Suita) on this Earth projection
    p0, l = math.radians(lat0), math.radians(SUITA_LL[0] - lon0)
    ph = math.radians(SUITA_LL[1])
    jx = (cx + r * math.cos(ph) * math.sin(l)) * TW / 1920
    jy = (cy - r * (math.cos(p0) * math.sin(ph) - math.sin(p0) * math.cos(ph) * math.cos(l))) * TH / 1080
    mx, my = 1110.0, 178.0  # edge of Moon

    # Crimson/amber glow along the road segment leaving Japan (stops well short — no spoiler!)
    glow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow)
    u_road = 0.30
    rx, ry = jx + (mx - jx) * u_road, jy + (my - jy) * u_road
    dg.line([(jx, jy), (rx, ry)], fill=(255, 110, 38, 180), width=18)
    dg.ellipse([jx - 22, jy - 22, jx + 22, jy + 22], fill=(235, 36, 44, 150))
    glow = glow.filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(glow)

    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    # Viewfinder corners
    c_col = (180, 195, 210, 115)
    pad, clen = 34, 30
    for x0, y0, dx, dy in [(pad, pad, 1, 1), (TW - pad, pad, -1, 1), (pad, TH - pad, 1, -1), (TW - pad, TH - pad, -1, -1)]:
        dr.line([(x0, y0), (x0 + dx * clen, y0)], fill=c_col, width=2)
        dr.line([(x0, y0), (x0, y0 + dy * clen)], fill=c_col, width=2)

    # Dashed crimson telemetry trajectory to the Moon
    for i in range(22):
        u0 = (i + 0.2) / 22.0
        u1 = (i + 0.6) / 22.0
        if u0 > u_road + 0.03:
            dr.line(
                [(jx + (mx - jx) * u0, jy + (my - jy) * u0), (jx + (mx - jx) * u1, jy + (my - jy) * u1)],
                fill=(245, 72, 78, 190),
                width=3,
            )

    # Bright highway-orange solid ribbon leaving Japan
    dr.line([(jx, jy), (rx, ry)], fill=(255, 152, 48, 255), width=8)
    dr.line([(jx, jy), (rx, ry)], fill=(255, 232, 185, 255), width=2)

    # Crosshair at Japan launch point & tip of road
    for px, py, rad in ((jx, jy, 15), (rx, ry, 11)):
        dr.ellipse([px - rad, py - rad, px + rad, py + rad], outline=(255, 64, 70, 235), width=2)
        dr.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 235, 235, 255))

    # Top-left telemetry indicator
    dr.ellipse([58, 52, 74, 68], fill=(230, 32, 38, 255))
    f_hud = load_font(FONT_SANS_BOLD, 23)
    dr.text((86, 46), "EXP-JAPAN  //  思考実験・後編", font=f_hud, fill=(210, 218, 224, 215))

    # Main headline: sharp white + crimson Serif, soft dark shadow only
    shadow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    f_main = load_font(FONT_SERIF_BLK, 94)
    f_big = load_font(FONT_SERIF_BLK, 102)

    def put_text(x, y, text, font, fill):
        ds.text((x + 4, y + 6), text, font=font, fill=(0, 0, 0, 240))
        dr.text((x, y), text, font=font, fill=fill)

    put_text(54, 134, "高速道路を", f_main, (240, 244, 248, 255))
    put_text(54, 254, "全部つなげたら", f_main, (240, 244, 248, 255))
    put_text(54, 376, "月まで行ける！？", f_big, (242, 42, 48, 255))

    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    # Subtle dark scrim behind bottom-left sub-label so 地理異変探索室 reads crisply over the Earth
    scrim = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    ImageDraw.Draw(scrim).rectangle([40, 534, 520, 662], fill=(6, 9, 14, 150))
    scrim = scrim.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(scrim)
    img.alpha_composite(shadow)
    img.alpha_composite(ov)
    out = img.convert("RGB")
    alert_badge(out, x=58, y=552, w=238, h=94, label="異 変", sub="地理異変探索室")
    return out


def make_archive_roads(moon_img: Image.Image) -> Image.Image:
    """2. Official Archive / Mockumentary File: aged survey paper, ink road network of all Japan, redacted total length."""
    paper = np.ones((TH, TW, 3), np.float32) * np.array([0.88, 0.85, 0.78], np.float32)
    paper *= vignette_mask(TW, TH, cx=0.58, cy=0.46, strength=0.46, power=1.7)
    paper = add_grain(paper, strength=0.028, seed=107)
    img = Image.fromarray((paper * 255).astype(np.uint8))

    dr = ImageDraw.Draw(img)
    grid_col = (182, 175, 160)
    for gx in range(120, TW, 160):
        dr.line([(gx, 0), (gx, TH)], fill=grid_col, width=1)
    for gy in range(90, TH, 160):
        dr.line([(0, gy), (TW, gy)], fill=grid_col, width=1)

    # Composite Japan's real OSM road rasters (cropped to Hokkaido..Kyushu) as dark ink + crimson expressways
    # Positioned slightly left/lower so Hokkaido never touches the Moon in the top-right
    crop_box = (1150, 150, 5600, 4650)
    target_size = (565, 570)

    def load_alpha(name: str) -> np.ndarray:
        im = Image.open(ROADS / name).crop(crop_box).resize(target_size, Image.LANCZOS)
        return np.asarray(im, np.float32)[..., 3] / 255.0

    muni = load_alpha("municipal.png")
    pref = load_alpha("prefectural.png")
    nat = load_alpha("national.png")
    exp = load_alpha("expressway.png")

    ink_density = np.clip(muni * 0.72 + pref * 0.85 + nat * 0.95, 0.0, 1.0)
    exp_density = np.clip(exp * 1.15, 0.0, 1.0)

    arr = np.asarray(img, np.float32) / 255.0
    ox, oy = 602, 134
    h_d, w_d = ink_density.shape
    patch = arr[oy : oy + h_d, ox : ox + w_d]
    a_ink = (ink_density * 0.88)[..., None]
    patch = patch * (1.0 - a_ink) + np.array([0.09, 0.09, 0.10], np.float32) * a_ink
    a_exp = (exp_density * 0.85)[..., None]
    patch = patch * (1.0 - a_exp) + np.array([0.72, 0.10, 0.12], np.float32) * a_exp
    arr[oy : oy + h_d, ox : ox + w_d] = patch

    # Subtle monochrome etched Moon in top-right (clean margin from Hokkaido)
    m_small = moon_img.resize((148, 148), Image.LANCZOS)
    m_arr = np.asarray(m_small, np.float32) / 255.0
    m_lum = m_arr[..., :3].mean(axis=2, keepdims=True)
    m_a = np.clip((m_arr[..., 3:4] - 0.25) / 0.75, 0.0, 1.0) * 0.60
    mx, my = 1106, 16
    mp = arr[my : my + 148, mx : mx + 148]
    arr[my : my + 148, mx : mx + 148] = mp * (1.0 - m_a) + (0.18 + 0.50 * m_lum) * m_a

    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    dr = ImageDraw.Draw(img)
    dark_ink = (22, 20, 19)

    # Crimson measurement axis from central Honshu up to top + redacted total length bar (hides 123万 km!)
    axis_x, axis_y0, axis_y1 = 878, 466, 22
    dr.line([(axis_x, axis_y0), (axis_x, axis_y1)], fill=CRIMSON, width=3)
    dr.polygon([(axis_x, axis_y1 - 8), (axis_x - 8, axis_y1 + 10), (axis_x + 8, axis_y1 + 10)], fill=CRIMSON)
    dr.ellipse([axis_x - 15, axis_y0 - 15, axis_x + 15, axis_y0 + 15], outline=CRIMSON, width=3)
    dr.ellipse([axis_x - 6, axis_y0 - 6, axis_x + 6, axis_y0 + 6], fill=CRIMSON)

    bx, by, bw, bh = 618, 74, 175, 36
    dr.line([(axis_x, 92), (bx + bw + 56, 92)], fill=CRIMSON, width=2)
    dr.rectangle([bx, by, bx + bw, by + bh], fill=dark_ink)
    f_km = load_font(FONT_SERIF_BOLD, 28)
    dr.text((bx + bw + 8, by + 2), "km", font=f_km, fill=CRIMSON)
    f_lbl = load_font(FONT_SERIF_BOLD, 20)
    dr.text((bx, by - 28), "実測総延長 (非公開)", font=f_lbl, fill=(75, 68, 60))

    # Top-left archival header
    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "調査記録  |  地理異変探索室【後編】", font=f_meta, fill=(65, 60, 54))
    dr.line([(54, 82), (520, 82)], fill=(95, 88, 78), width=2)

    # Main headline: pure serif, no POP white stroke
    f_main = load_font(FONT_SERIF_BLK, 90)
    f_big = load_font(FONT_SERIF_BLK, 102)
    dr.text((48, 126), "日本の", font=f_main, fill=dark_ink)
    w0 = dr.textlength("日本の", font=f_main)
    dr.text((48 + w0 + 2, 114), "道路", font=f_big, fill=CRIMSON)
    w1 = dr.textlength("道路", font=f_big)
    dr.text((48 + w0 + w1 + 4, 126), "を", font=f_main, fill=dark_ink)
    dr.text((48, 246), "全部つなげたら", font=f_main, fill=dark_ink)

    f_sub = load_font(FONT_SERIF_BOLD, 27)
    dr.text((54, 382), "道路統計年報実測 ── ビルでは届かない月へ", font=f_sub, fill=(75, 70, 62))

    paste_direct_hanko(img, centre=(168, 572), size=182, angle=-8.5, color=CRIMSON, seed=13)
    return img


def make_uncanny_junction(moon_img: Image.Image) -> Image.Image:
    """3. Quiet Uncanny / Psychological Mystery: moody dark aerial Suita JCT + Moon + stroke-free uneasy serif."""
    # Frame 117 (3.9s) of opening map is Suita JCT with glowing orange expressway
    raw = Image.open(MAP_FRAMES / "00117.jpg").convert("RGB")
    raw = raw.crop((0, 0, 1920, 1046)).resize((TW, TH), Image.LANCZOS)
    arr = np.asarray(raw, np.float32) / 255.0

    # Moody dark slate desaturation while preserving the orange highway glow
    lum = arr.mean(axis=2, keepdims=True)
    orange_mask = np.clip((arr[..., 0] - arr[..., 2]) * 2.2 - 0.35, 0.0, 1.0)[..., None]
    cool_base = lum * np.array([0.42, 0.46, 0.52], np.float32)
    arr = cool_base * (1.0 - orange_mask * 0.85) + arr * (orange_mask * 0.85)

    # Darken upper-left for effortless white serif legibility + strong vignette + grain
    yy, xx = np.mgrid[0:TH, 0:TW]
    ul_shade = np.clip(1.0 - 0.62 * np.exp(-((xx / TW) ** 2 / 0.42 + (yy / TH) ** 2 / 0.48)), 0.32, 1.0)[..., None]
    arr *= ul_shade
    arr *= vignette_mask(TW, TH, cx=0.60, cy=0.54, strength=0.55, power=1.55)
    arr = add_grain(arr, strength=0.025, seed=311)

    canvas = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    # Moon top-right (same position as Part 1)
    canvas.alpha_composite(moon_img, (1030, 20))

    # Subtle crimson anomaly dashed line & crosshair from Suita JCT toward the Moon
    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    jx, jy = 640.0, 498.0
    mx, my = 1068.0, 165.0
    for i in range(14):
        u0 = (i + 0.15) / 14.0
        u1 = (i + 0.55) / 14.0
        dr.line(
            [(jx + (mx - jx) * u0, jy + (my - jy) * u0), (jx + (mx - jx) * u1, jy + (my - jy) * u1)],
            fill=(235, 42, 50, 195),
            width=3,
        )
    dr.ellipse([jx - 16, jy - 16, jx + 16, jy + 16], outline=(240, 48, 56, 230), width=3)
    dr.ellipse([jx - 5, jy - 5, jx + 5, jy + 5], fill=(240, 48, 56, 245))

    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "【後編】地理異変探索室", font=f_meta, fill=(210, 216, 222, 220))
    canvas.alpha_composite(ov)

    img = canvas.convert("RGB")
    quiet_uneasy_headline(
        img,
        ["日本の道路なら", "月まで届く！？"],
        x=48,
        y=108,
        size=102,
        red={(1, 0)},
        seed=31,
        ink=(242, 244, 246),
        accent=(238, 38, 46),
    )
    paste_direct_hanko(img, centre=(162, 572), size=178, angle=-9.0, color=(232, 36, 44), seed=29)
    return img


def save_release(img: Image.Image, name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.jpg"
    img.convert("RGB").save(p, "JPEG", quality=92)
    assert p.stat().st_size < 2_000_000, p
    return p


def main():
    moon_img = render_moon(86)
    made = [
        save_release(make_monitor_space(moon_img), "1-monitor-space"),
        save_release(make_archive_roads(moon_img), "2-archive-roads"),
        save_release(make_uncanny_junction(moon_img), "3-uncanny-junction"),
    ]

    SHEET_OUT.parent.mkdir(parents=True, exist_ok=True)
    tw, th = 360, 202
    sheet = Image.new("RGB", (tw * 3 + 80, th + 64), (24, 24, 26))
    ds = ImageDraw.Draw(sheet)
    fl = load_font(FONT_SANS_BLK, 18)
    labels = [
        "1. 夜間観測モニター (高速道路・宇宙)",
        "2. 公的調査ファイル (日本全国道路網)",
        "3. 静かな違和感 (吹田JCT空撮・月)",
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
