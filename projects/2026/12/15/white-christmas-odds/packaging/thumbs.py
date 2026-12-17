"""Packaging thumbnail candidates (6 distinct designs) for white-christmas-odds (地理異変探索室).

    systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
      uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow --with shapely \
      python thumbs.py

Writes 6 candidates into projects/_ideas/white-christmas-odds/thumbnails/candidates/
and a mobile-scale contact sheet into thumbnails/candidates/_small.png:

  A-monitor-split.jpg      夜間観測モニター型: 定義A(降った) vs 定義B(積もった) の2面比較マップ
  B-archive-zero.jpg       公的調査ファイル型: 定義B実測日本地図 + 30年0回の人口割合の黒塗り伏字バー
  C-uncanny-map.jpg        静かな違和感型:     霧の夜の日本列島(北だけ白く南が真っ暗) + 東京の赤輪
  D-monitor-fukuoka.jpg    夜間観測モニター型: 定義Aマップ + 福岡 vs 東京の赤い照準(緯度逆転)
  E-archive-65years.jpg    公的調査ファイル型: 1961-2025年(65年)の横ばい実測グラフ(縦軸黒塗り) + 古地図
  F-uncanny-yourtown.jpg   静かな違和感型:     霧の古地図に定義Aの雪が染み出す日本列島「あなたの街の確率は？」

No answer is shown: no 61.7%, no 5x, no 3->21, no 1918 / 136 years, no exact station percentages.
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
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

OUT = PROJ / "thumbnails/candidates"
CACHE = REPO / "tmp/.cache/white-christmas-odds"
SUMMARY_ST = PROJ / "trial/out/summary_station.json"
PREFS = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet"

TOKYO = (35.6895, 139.6917)
FUKUOKA = (33.5902, 130.4017)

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


class Frame:
    def __init__(self, w: int, h: int, lon_min: float, lon_span: float, lat_max: float, lat0: float = 36.0):
        self.w, self.h = w, h
        self.c = math.cos(math.radians(lat0))
        self.k = w / (lon_span * self.c)
        self.lon_min = lon_min
        self.lat_max = lat_max

    def xy(self, lat, lon):
        return (np.asarray(lon) - self.lon_min) * self.c * self.k, (self.lat_max - np.asarray(lat)) * self.k


def load_mesh_probs():
    """Load 1 km populated mesh coordinates and real JMA 1991-2020 probabilities for Def A and Def B."""
    S = json.loads(SUMMARY_ST.read_text())
    st_map = {s["block"]: s["name"] for s in json.loads((CACHE / "stations.json").read_text())}
    codes, va, vb = [], [], []
    with (CACHE / "mesh_station.csv").open() as f:
        for m in csv.DictReader(f):
            if float(m["pop"]) <= 0:
                continue
            name = st_map.get(m["block"], "")
            rec = S.get(name, {})
            pa = (rec.get("A_9120") or [None])[0]
            pb = (rec.get("B_9120") or [None])[0]
            codes.append(int(m["KEY_CODE"]))
            va.append(float(pa) if pa is not None else np.nan)
            vb.append(float(pb) if pb is not None else np.nan)
    c = np.asarray(codes, np.int64)
    p = c // 1000000
    u = (c // 10000) % 100
    q = (c // 1000) % 10
    r = (c // 100) % 10
    s = (c // 10) % 10
    t = c % 10
    lat = p / 1.5 + q / 12.0 + s / 120.0 + 1.0 / 240.0
    lon = u + 100.0 + r / 8.0 + t / 80.0 + 1.0 / 160.0
    return lat, lon, np.asarray(va, np.float32), np.asarray(vb, np.float32)


def load_land(frame: Frame):
    import duckdb
    import shapely

    con = duckdb.connect()
    con.execute("LOAD spatial")
    rows = con.execute(
        f"SELECT ST_AsWKB(ST_SimplifyPreserveTopology(geometry, 0.006)) FROM read_parquet('{PREFS}')"
    ).fetchall()
    mask = Image.new("L", (frame.w, frame.h), 0)
    edge = Image.new("L", (frame.w, frame.h), 0)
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
                de.line(pts + [pts[0]], fill=255, width=2)
    return mask, edge


def rasterize_prob(frame: Frame, lat, lon, vals) -> tuple[np.ndarray, np.ndarray]:
    """Return (prob_grid, valid_mask) in [0, 1] at frame resolution."""
    ok = ~np.isnan(vals)
    px, py = frame.xy(lat[ok], lon[ok])
    inb = (px >= 0) & (px < frame.w) & (py >= 0) & (py < frame.h)
    ix, iy = px[inb].astype(int), py[inb].astype(int)
    v = vals[ok][inb]
    sum_v = np.zeros((frame.h, frame.w), np.float32)
    cnt = np.zeros((frame.h, frame.w), np.float32)
    np.add.at(sum_v, (iy, ix), v)
    np.add.at(cnt, (iy, ix), 1.0)
    avg = np.divide(sum_v, np.maximum(cnt, 1.0))
    # Slight dilation/blur so snow probability reads cleanly across pixels
    avg_img = Image.fromarray((np.clip(avg, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    avg_blur = np.asarray(avg_img.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255.0
    valid = (cnt > 0).astype(np.float32)
    return avg_blur, valid


def render_snow_panel(pw: int, ph: int, lat, lon, vals) -> Image.Image:
    """Render a compact dark-navy snow probability panel of Japan (Hokkaido..Kyushu)."""
    fr = Frame(pw, ph, lon_min=127.0, lon_span=19.8, lat_max=45.9, lat0=36.0)
    mask, edge = load_land(fr)
    prob, _ = rasterize_prob(fr, lat, lon, vals)
    m = (np.asarray(mask, np.float32) / 255.0)[..., None]
    e = (np.asarray(edge, np.float32) / 255.0)[..., None]

    bg = np.ones((ph, pw, 3), np.float32) * np.array([0.030, 0.048, 0.072], np.float32)
    dry_land = np.array([0.085, 0.125, 0.175], np.float32)
    snow_col = np.array([0.94, 0.97, 1.00], np.float32)
    p = np.clip(prob[..., None] ** 0.72, 0.0, 1.0)
    land_rgb = dry_land * (1.0 - p) + snow_col * p
    arr = bg + m * (land_rgb - bg)
    arr = arr * (1.0 - 0.45 * e) + 0.45 * e * np.array([0.35, 0.48, 0.62], np.float32)
    return Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))


def make_A_monitor_split(lat, lon, va, vb) -> Image.Image:
    """A. Night Observation Monitor: Def A (Snowed) vs Def B (Snow on Ground) side-by-side comparison."""
    bg = np.ones((TH, TW, 3), np.float32) * np.array([0.022, 0.036, 0.052], np.float32)
    scan = np.ones((TH, 1, 1), np.float32)
    scan[::4, :, :] = 0.88
    bg *= scan
    bg *= vignette_mask(TW, TH, cx=0.58, cy=0.50, strength=0.46, power=1.6)
    bg = add_grain(bg, strength=0.020, seed=201)
    img = Image.fromarray((np.clip(bg, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    pw, ph = 304, 490
    pA = render_snow_panel(pw, ph, lat, lon, va)
    pB = render_snow_panel(pw, ph, lat, lon, vb)
    xA, xB, y0 = 610, 932, 148
    img.paste(pA, (xA, y0))
    img.paste(pB, (xB, y0))

    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    dr.rectangle([xA, y0, xA + pw, y0 + ph], outline=(140, 180, 210, 190), width=2)
    dr.rectangle([xB, y0, xB + pw, y0 + ph], outline=(245, 58, 64, 220), width=3)

    f_cap = load_font(FONT_SERIF_BOLD, 24)
    dr.rectangle([xA, y0 - 42, xA + pw, y0], fill=(32, 46, 66, 235))
    dr.text((xA + 18, y0 - 36), "定義A: 雪が降った", font=f_cap, fill=(235, 244, 252, 255))
    dr.rectangle([xB, y0 - 42, xB + pw, y0], fill=(165, 20, 28, 240))
    dr.text((xB + 18, y0 - 36), "定義B: 地面が白い", font=f_cap, fill=(252, 244, 244, 255))

    # Viewfinder corners
    c_col = (180, 198, 215, 125)
    pad, clen = 34, 30
    for x0, y_c, dx, dy in [(pad, pad, 1, 1), (TW - pad, pad, -1, 1), (pad, TH - pad, 1, -1), (TW - pad, TH - pad, -1, -1)]:
        dr.line([(x0, y_c), (x0 + dx * clen, y_c)], fill=c_col, width=2)
        dr.line([(x0, y_c), (x0, y_c + dy * clen)], fill=c_col, width=2)

    dr.ellipse([58, 52, 74, 68], fill=(230, 32, 38, 255))
    f_hud = load_font(FONT_SANS_BOLD, 23)
    dr.text((86, 46), "METEO-1225  //  観測定義異常", font=f_hud, fill=(215, 224, 232, 225))

    shadow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    f_main = load_font(FONT_SERIF_BLK, 76)
    f_big = load_font(FONT_SERIF_BLK, 78)

    def put_text(x, y, text, font, fill):
        ds.text((x + 4, y + 6), text, font=font, fill=(0, 0, 0, 245))
        dr.text((x, y), text, font=font, fill=fill)

    put_text(48, 134, "白いクリスマス", f_main, (242, 245, 248, 255))
    put_text(48, 248, "定義を変えると", f_big, (244, 42, 48, 255))
    put_text(48, 366, "地図が激変する", f_main, (242, 245, 248, 255))

    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(ov)
    out = img.convert("RGB")
    alert_badge(out, x=58, y=552, w=238, h=94, label="異 変", sub="地理異変探索室")
    return out


def make_B_archive_zero(frame_jp: Frame, mask, edge, pb_grid) -> Image.Image:
    """B. Official Archive File: aged paper Japan showing snowy north vs zero-snow south + redacted population %."""
    paper = np.ones((TH, TW, 3), np.float32) * np.array([0.88, 0.85, 0.78], np.float32)
    paper *= vignette_mask(TW, TH, cx=0.60, cy=0.48, strength=0.45, power=1.7)
    paper = add_grain(paper, strength=0.026, seed=111)
    img = Image.fromarray((paper * 255).astype(np.uint8))

    dr = ImageDraw.Draw(img)
    grid_col = (182, 175, 160)
    for gx in range(120, TW, 160):
        dr.line([(gx, 0), (gx, TH)], fill=grid_col, width=1)
    for gy in range(90, TH, 160):
        dr.line([(0, gy), (TW, gy)], fill=grid_col, width=1)

    m = (np.asarray(mask, np.float32) / 255.0)[..., None]
    e = (np.asarray(edge, np.float32) / 255.0)[..., None]
    p = np.clip(pb_grid[..., None] ** 0.75, 0.0, 1.0)

    # Zero-snow land = dark charcoal ink; snowy land = stark pale white on aged paper!
    arr = np.asarray(img, np.float32) / 255.0
    dry_ink = np.array([0.22, 0.21, 0.20], np.float32)
    snow_white = np.array([0.96, 0.97, 0.98], np.float32)
    land_col = dry_ink * (1.0 - p) + snow_white * p
    arr = arr * (1.0 - m) + land_col * m
    arr = arr * (1.0 - 0.65 * e)
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))

    dr = ImageDraw.Draw(img)
    dark_ink = (22, 20, 19)

    # Redacted population % bar pointing to dark snowless Honshu
    tx, ty = (float(v) for v in frame_jp.xy(*TOKYO))
    dr.ellipse([tx - 16, ty - 16, tx + 16, ty + 16], outline=CRIMSON, width=3)
    dr.ellipse([tx - 5, ty - 5, tx + 5, ty + 5], fill=CRIMSON)
    bx, by, bw, bh = 682, 86, 155, 34
    dr.line([(tx - 12, ty - 12), (bx + bw + 26, by + 17)], fill=CRIMSON, width=2)
    dr.line([(bx + bw, by + 17), (bx + bw + 26, by + 17)], fill=CRIMSON, width=2)
    dr.rectangle([bx, by, bx + bw, by + bh], fill=dark_ink)
    f_pct = load_font(FONT_SERIF_BOLD, 25)
    dr.text((bx + bw + 8, by + 2), "%", font=f_pct, fill=CRIMSON)
    f_lbl = load_font(FONT_SERIF_BOLD, 19)
    dr.text((bx, by - 26), "30年積雪ゼロ地域人口 (非公開)", font=f_lbl, fill=(75, 68, 60))

    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "調査記録  |  地理異変探索室", font=f_meta, fill=(65, 60, 54))
    dr.line([(54, 82), (520, 82)], fill=(95, 88, 78), width=2)

    f_main = load_font(FONT_SERIF_BLK, 82)
    f_big = load_font(FONT_SERIF_BLK, 96)
    dr.text((48, 126), "日本人の", font=f_main, fill=dark_ink)
    w0 = dr.textlength("日本人の", font=f_main)
    dr.text((48 + w0 + 4, 114), "大半", font=f_big, fill=CRIMSON)
    w1 = dr.textlength("大半", font=f_big)
    dr.text((48 + w0 + w1 + 4, 126), "は", font=f_main, fill=dark_ink)
    dr.text((48, 244), "白い聖夜を見ない", font=f_main, fill=dark_ink)

    f_sub = load_font(FONT_SERIF_BOLD, 25)
    dr.text((54, 378), "気象庁158地点 × 国勢調査1億2614万人", font=f_sub, fill=(75, 70, 62))

    paste_direct_hanko(img, centre=(168, 572), size=182, angle=-8.5, color=CRIMSON, seed=13)
    return img


def make_C_uncanny_map(frame_jp: Frame, mask, edge, pb_grid) -> Image.Image:
    """C. Quiet Uncanny: misty dark Japan where only the far north glows white, Tokyo marked by a crimson ring."""
    m = (np.asarray(mask, np.float32) / 255.0)[..., None]
    e = (np.asarray(edge, np.float32) / 255.0)[..., None]
    p = np.clip(pb_grid[..., None] ** 0.70, 0.0, 1.0)

    bg = np.ones((TH, TW, 3), np.float32) * np.array([0.07, 0.085, 0.105], np.float32)
    dark_land = np.array([0.12, 0.135, 0.155], np.float32)
    snow_glow = np.array([0.92, 0.95, 0.98], np.float32)
    land_rgb = dark_land * (1.0 - p) + snow_glow * p
    arr = bg + m * (land_rgb - bg)
    arr = arr * (1.0 - 0.50 * e) + 0.50 * e * np.array([0.36, 0.42, 0.48], np.float32)
    arr *= vignette_mask(TW, TH, cx=0.60, cy=0.50, strength=0.58, power=1.55)
    arr = add_grain(arr, strength=0.026, seed=319)

    canvas = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    tx, ty = (float(v) for v in frame_jp.xy(*TOKYO))
    dr.ellipse([tx - 24, ty - 24, tx + 24, ty + 24], outline=(235, 38, 46, 235), width=4)
    dr.ellipse([tx - 6, ty - 6, tx + 6, ty + 6], fill=(235, 38, 46, 245))

    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "地理異変探索室", font=f_meta, fill=(210, 218, 226, 220))
    canvas.alpha_composite(ov)

    img = canvas.convert("RGB")
    quiet_uneasy_headline(
        img,
        ["聖夜の日本地図", "白い場所が少なすぎる"],
        x=48,
        y=112,
        size=84,
        red={(1, 5)},
        seed=61,
        ink=(242, 244, 246),
        accent=(238, 38, 46),
    )
    paste_direct_hanko(img, centre=(162, 572), size=178, angle=-9.0, color=(232, 36, 44), seed=41)
    return img


def make_D_monitor_fukuoka(frame_jp: Frame, mask, edge, pa_grid) -> Image.Image:
    """D. Night Observation Monitor: Def A snow map highlighting Fukuoka vs Tokyo latitude inversion."""
    m = (np.asarray(mask, np.float32) / 255.0)[..., None]
    e = (np.asarray(edge, np.float32) / 255.0)[..., None]
    p = np.clip(pa_grid[..., None] ** 0.72, 0.0, 1.0)

    bg = np.ones((TH, TW, 3), np.float32) * np.array([0.022, 0.036, 0.052], np.float32)
    dry_land = np.array([0.08, 0.115, 0.155], np.float32)
    snow_col = np.array([0.88, 0.94, 0.99], np.float32)
    arr = bg + m * (dry_land * (1.0 - p) + snow_col * p - bg)
    arr = arr * (1.0 - 0.50 * e) + 0.50 * e * np.array([0.30, 0.42, 0.52], np.float32)
    scan = np.ones((TH, 1, 1), np.float32)
    scan[::4, :, :] = 0.88
    arr *= scan
    arr *= vignette_mask(TW, TH, cx=0.64, cy=0.52, strength=0.46, power=1.6)
    arr = add_grain(arr, strength=0.022, seed=227)
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    fx, fy = (float(v) for v in frame_jp.xy(*FUKUOKA))
    tx, ty = (float(v) for v in frame_jp.xy(*TOKYO))

    glow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([fx - 36, fy - 36, fx + 36, fy + 36], fill=(235, 32, 40, 145))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))

    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    # Crosshair on Fukuoka & muted marker on Tokyo
    dr.ellipse([fx - 22, fy - 22, fx + 22, fy + 22], outline=(255, 62, 68, 245), width=3)
    dr.ellipse([fx - 5, fy - 5, fx + 5, fy + 5], fill=(255, 238, 238, 255))
    dr.ellipse([tx - 16, ty - 16, tx + 16, ty + 16], outline=(190, 208, 224, 210), width=3)

    f_city = load_font(FONT_SERIF_BLK, 34)
    dr.text((fx - 105, fy - 42), "福岡", font=f_city, fill=(255, 88, 92, 255), stroke_width=5, stroke_fill=(6, 9, 14, 235))
    dr.text((tx + 24, ty - 18), "東京", font=f_city, fill=(225, 232, 240, 240), stroke_width=5, stroke_fill=(6, 9, 14, 235))

    c_col = (180, 198, 215, 125)
    pad, clen = 34, 30
    for x0, y0, dx, dy in [(pad, pad, 1, 1), (TW - pad, pad, -1, 1), (pad, TH - pad, 1, -1), (TW - pad, TH - pad, -1, -1)]:
        dr.line([(x0, y0), (x0 + dx * clen, y0)], fill=c_col, width=2)
        dr.line([(x0, y0), (x0, y0 + dy * clen)], fill=c_col, width=2)

    dr.ellipse([58, 52, 74, 68], fill=(230, 32, 38, 255))
    f_hud = load_font(FONT_SANS_BOLD, 23)
    dr.text((86, 46), "ANOMALY-WEST  //  緯度逆転検知", font=f_hud, fill=(215, 224, 232, 225))

    shadow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    f_main = load_font(FONT_SERIF_BLK, 82)
    f_big = load_font(FONT_SERIF_BLK, 96)

    def put_text(x, y, text, font, fill):
        ds.text((x + 4, y + 6), text, font=font, fill=(0, 0, 0, 245))
        dr.text((x, y), text, font=font, fill=fill)

    put_text(50, 130, "なぜ九州の", f_main, (242, 245, 248, 255))
    w0 = dr.textlength("なぜ九州の", font=f_main)
    put_text(50 + w0, 118, "福岡", f_big, (244, 42, 48, 255))
    put_text(50, 252, "は東京より", f_main, (242, 245, 248, 255))
    put_text(50, 370, "雪が降るのか？", f_main, (242, 245, 248, 255))

    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(ov)
    out = img.convert("RGB")
    alert_badge(out, x=58, y=552, w=238, h=94, label="異 変", sub="地理異変探索室")
    return out


def make_E_archive_65years(frame_jp: Frame, mask, edge) -> Image.Image:
    """E. Official Archive File: 65-year flat trend chart (1961-2025 real JMA decade rates) over aged map paper."""
    paper = np.ones((TH, TW, 3), np.float32) * np.array([0.88, 0.85, 0.78], np.float32)
    paper *= vignette_mask(TW, TH, cx=0.58, cy=0.46, strength=0.45, power=1.7)
    paper = add_grain(paper, strength=0.026, seed=157)
    img = Image.fromarray((paper * 255).astype(np.uint8))

    dr = ImageDraw.Draw(img)
    grid_col = (182, 175, 160)
    for gx in range(120, TW, 160):
        dr.line([(gx, 0), (gx, TH)], fill=grid_col, width=1)
    for gy in range(90, TH, 160):
        dr.line([(0, gy), (TW, gy)], fill=grid_col, width=1)

    # Faint ink silhouette of Japan in the background
    m = (np.asarray(mask, np.float32) / 255.0)[..., None]
    arr = np.asarray(img, np.float32) / 255.0
    arr = arr * (1.0 - 0.08 * m)
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    dr = ImageDraw.Draw(img)

    # Archival chart box on the right showing real 1961-2025 Def B decade rates (flat!)
    cx0, cy0, cw, ch = 635, 155, 600, 460
    dr.rectangle([cx0, cy0, cx0 + cw, cy0 + ch], fill=(232, 226, 212), outline=(45, 40, 36), width=3)

    # Horizontal grid lines inside chart (y-axis values redacted!)
    for k in range(1, 5):
        gy = cy0 + int(ch * k / 5)
        dr.line([(cx0 + 55, gy), (cx0 + cw - 28, gy)], fill=(196, 190, 176), width=1)

    # Real JMA 47-city Def B decade rates: 15.7, 12.8, 13.4, 15.5, 13.2, 13.6, 15.7
    decades = ["1960s", "70s", "80s", "90s", "2000s", "10s", "2020s"]
    vals = [15.7, 12.8, 13.4, 15.5, 13.2, 13.6, 15.7]
    pts = []
    f_ax = load_font(FONT_SERIF_BOLD, 20)
    for i, (lbl, v) in enumerate(zip(decades, vals)):
        px = cx0 + 75 + int((cw - 115) * i / (len(vals) - 1))
        py = cy0 + ch - 70 - int((v / 25.0) * (ch - 130))
        pts.append((px, py))
        dr.text((px - 22, cy0 + ch - 46), lbl, font=f_ax, fill=(60, 55, 50))

    # Expected downward trend (dashed grey) vs actual flat crimson line!
    dr.line([(pts[0][0], pts[0][1]), (pts[-1][0], cy0 + ch - 110)], fill=(120, 115, 108), width=3)
    dr.line(pts, fill=CRIMSON, width=6)
    for px, py in pts:
        dr.ellipse([px - 8, py - 8, px + 8, py + 8], fill=CRIMSON, outline=(245, 240, 232), width=2)

    f_note = load_font(FONT_SERIF_BOLD, 22)
    dr.text((cx0 + 24, cy0 + 18), "12月25日 積雪観測率の65年推移 (47都市)", font=f_note, fill=(38, 34, 30))
    # Redacted bar covering exact rate in top-right of chart
    dr.rectangle([cx0 + 445, cy0 + 62, cx0 + 568, cy0 + 94], fill=(22, 20, 19))
    dr.text((cx0 + 430, cy0 + 102), "実測値 (非公開)", font=load_font(FONT_SERIF_BOLD, 18), fill=(75, 68, 60))

    dark_ink = (22, 20, 19)
    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "調査記録  |  地理異変探索室", font=f_meta, fill=(65, 60, 54))
    dr.line([(54, 82), (520, 82)], fill=(95, 88, 78), width=2)

    f_main = load_font(FONT_SERIF_BLK, 82)
    f_big = load_font(FONT_SERIF_BLK, 86)
    dr.text((48, 128), "温暖化なのに", font=f_main, fill=dark_ink)
    dr.text((48, 242), "聖夜の雪は", font=f_main, fill=dark_ink)
    dr.text((48, 354), "減っていない？", font=f_big, fill=CRIMSON)

    paste_direct_hanko(img, centre=(168, 578), size=176, angle=-8.5, color=CRIMSON, seed=37)
    return img


def make_F_uncanny_yourtown(frame_jp: Frame, mask, edge, pa_grid) -> Image.Image:
    """F. Quiet Uncanny: misty pale grey Japan with Def A snow probability bleeding southward."""
    m = (np.asarray(mask, np.float32) / 255.0)[..., None]
    e = (np.asarray(edge, np.float32) / 255.0)[..., None]
    p = np.clip(pa_grid[..., None] ** 0.72, 0.0, 1.0)

    wall = np.ones((TH, TW, 3), np.float32) * np.array([0.78, 0.79, 0.81], np.float32)
    wall *= vignette_mask(TW, TH, cx=0.60, cy=0.50, strength=0.58, power=1.55)
    wall = add_grain(wall, strength=0.028, seed=341)

    dry_ink = np.array([0.16, 0.17, 0.19], np.float32)
    snow_white = np.array([0.96, 0.98, 1.00], np.float32)
    land_rgb = dry_ink * (1.0 - p) + snow_white * p
    arr = wall * (1.0 - m) + land_rgb * m
    arr = arr * (1.0 - 0.60 * e)

    canvas = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)

    for pt in (TOKYO, FUKUOKA):
        px, py = (float(v) for v in frame_jp.xy(*pt))
        dr.ellipse([px - 18, py - 18, px + 18, py + 18], outline=CRIMSON + (235,), width=3)
        dr.ellipse([px - 5, py - 5, px + 5, py + 5], fill=CRIMSON + (245,))

    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "地理異変探索室", font=f_meta, fill=(65, 65, 70, 235))
    canvas.alpha_composite(ov)

    img = canvas.convert("RGB")
    quiet_uneasy_headline(
        img,
        ["あなたの街の", "白い聖夜の", "確率は？"],
        x=48,
        y=102,
        size=92,
        red={(2, 0), (2, 1)},
        seed=67,
        ink=(18, 18, 20),
        accent=CRIMSON,
    )
    paste_direct_hanko(img, centre=(162, 578), size=175, angle=-9.0, color=CRIMSON, seed=51)
    return img


def save_candidate(img: Image.Image, name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.jpg"
    img.convert("RGB").save(p, "JPEG", quality=92)
    assert p.stat().st_size < 2_000_000, p
    return p


def main():
    lat, lon, va, vb = load_mesh_probs()
    frame_jp = Frame(TW, TH, lon_min=113.0, lon_span=34.5, lat_max=45.9, lat0=36.0)
    mask, edge = load_land(frame_jp)
    pa_grid, _ = rasterize_prob(frame_jp, lat, lon, va)
    pb_grid, _ = rasterize_prob(frame_jp, lat, lon, vb)

    made = [
        save_candidate(make_A_monitor_split(lat, lon, va, vb), "A-monitor-split"),
        save_candidate(make_B_archive_zero(frame_jp, mask, edge, pb_grid), "B-archive-zero"),
        save_candidate(make_C_uncanny_map(frame_jp, mask, edge, pb_grid), "C-uncanny-map"),
        save_candidate(make_D_monitor_fukuoka(frame_jp, mask, edge, pa_grid), "D-monitor-fukuoka"),
        save_candidate(make_E_archive_65years(frame_jp, mask, edge), "E-archive-65years"),
        save_candidate(make_F_uncanny_yourtown(frame_jp, mask, edge, pa_grid), "F-uncanny-yourtown"),
    ]

    tw, th = 360, 202
    sheet = Image.new("RGB", (tw * 3 + 80, (th + 46) * 2 + 30), (24, 24, 26))
    ds = ImageDraw.Draw(sheet)
    fl = load_font(FONT_SANS_BLK, 18)
    labels = [
        "A. 観測モニター (定義A vs 定義B)",
        "B. 調査ファイル (日本人の大半は見ない)",
        "C. 静かな違和感 (白い場所が少なすぎる)",
        "D. 観測モニター (福岡 vs 東京の逆転)",
        "E. 調査ファイル (65年減っていない謎)",
        "F. 静かな違和感 (あなたの街の確率は？)",
    ]
    for i, (p, lbl) in enumerate(zip(made, labels)):
        col, row = i % 3, i // 3
        x = 20 + col * (tw + 20)
        y = 18 + row * (th + 46)
        ds.text((x, y), lbl, font=fl, fill=(235, 235, 235))
        sheet.paste(Image.open(p).resize((tw, th), Image.LANCZOS), (x, y + 30))
    sheet.save(OUT / "_small.png")
    for p in made:
        print(p, p.stat().st_size)
    print("SHEET:", OUT / "_small.png")


if __name__ == "__main__":
    main()
