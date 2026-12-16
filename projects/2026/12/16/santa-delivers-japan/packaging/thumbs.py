"""Packaging thumbnail candidates (6 distinct designs) for santa-delivers-japan (地理異変探索室).

    systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
      uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow --with shapely \
      python thumbs.py

Writes 6 candidates into projects/2026/12/16/santa-delivers-japan/thumbnails/candidates/
and a mobile-scale contact sheet into thumbnails/candidates/_small.png:

  A-monitor-radar.jpg      夜間観測モニター型: NORADレーダー風 + 日本列島127,058マスの実測最短ルート
  B-archive-route.jpg      公的調査ファイル型: 古地図用紙に墨の日本列島 + 深紅の1本道 + 総距離の黒塗り伏字
  C-uncanny-detour.jpg     静かな違和感型:     太平洋へ不自然に突き抜ける最大の遠回り線 (島名・距離非公開)
  D-monitor-speed.jpg      夜間観測モニター型: 夜の日本列島 + 速度超過テレメトリ「時速何キロ？」
  E-archive-tokyo.jpg      公的調査ファイル型: 関東平野の一筆書き最短ルート拡大図 + 1人あたり滞在時間の黒塗り
  F-uncanny-night.jpg      静かな違和感型:     霧の夜の日本列島 + 12万マスの光と赤い軌跡「聖夜の日本地図が何かおかしい」

No answer is shown: no total distance (197,367 km / 4.9 Earths), no speed (16,400 km/h / 3 ms), no Ogasawara / 1,083 km.
"""
from __future__ import annotations

import csv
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
ROUTE_CSV = REPO / "tmp/.cache/santa-route/route.csv"
PREFS = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet"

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
    def __init__(self, lon_min: float, lon_span: float, lat_max: float, lat0: float = 35.5):
        self.c = math.cos(math.radians(lat0))
        self.k = TW / (lon_span * self.c)
        self.lon_min = lon_min
        self.lat_max = lat_max

    def xy(self, lat, lon):
        return (np.asarray(lon) - self.lon_min) * self.c * self.k, (self.lat_max - np.asarray(lat)) * self.k


def load_route() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    lons, lats, kids = [], [], []
    with ROUTE_CSV.open() as f:
        for r in csv.DictReader(f):
            lons.append(float(r["lon"]))
            lats.append(float(r["lat"]))
            kids.append(float(r["children"]))
    return np.asarray(lats, np.float64), np.asarray(lons, np.float64), np.asarray(kids, np.float64)


def load_land(frame: Frame, bbox=(122.0, 23.5, 146.5, 46.0), simplify=0.006):
    import duckdb
    import shapely

    con = duckdb.connect()
    con.execute("LOAD spatial")
    w, s, e, n = bbox
    rows = con.execute(
        f"""
        SELECT ST_AsWKB(ST_SimplifyPreserveTopology(geometry, {simplify}))
        FROM read_parquet('{PREFS}')
        WHERE ST_Intersects(geometry, ST_MakeEnvelope({w}, {s}, {e}, {n}))
        """
    ).fetchall()
    mask = Image.new("L", (TW, TH), 0)
    edge = Image.new("L", (TW, TH), 0)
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


def kids_density(frame: Frame, lats: np.ndarray, lons: np.ndarray, kids: np.ndarray) -> np.ndarray:
    px, py = frame.xy(lats, lons)
    ok = (px >= 0) & (px < TW) & (py >= 0) & (py < TH)
    acc = np.zeros((TH, TW), np.float64)
    np.add.at(acc, (py[ok].astype(int), px[ok].astype(int)), kids[ok])
    v = np.clip(np.log1p(acc) / np.log1p(4500.0), 0.0, 1.0)
    core = Image.fromarray((v * 255).astype(np.uint8))
    glow = np.asarray(core.filter(ImageFilter.GaussianBlur(2.5)), np.float32) / 255.0
    return np.clip(v * 0.9 + glow * 0.65, 0.0, 1.0).astype(np.float32)


def draw_route_lines(img: Image.Image, frame: Frame, lats: np.ndarray, lons: np.ndarray,
                     color=(235, 38, 46, 175), width: int = 1, stride: int = 2,
                     highlight_jumps: bool = True):
    """Draw the real 127k-cell tour onto an RGBA image, optionally emphasizing long ocean jumps."""
    px, py = frame.xy(lats[::stride], lons[::stride])
    pts = list(zip(px.tolist(), py.tolist()))
    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    # Draw segments
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        if (x0 < -50 and x1 < -50) or (x0 > TW + 50 and x1 > TW + 50) or (y0 < -50 and y1 < -50) or (y0 > TH + 50 and y1 > TH + 50):
            continue
        dist = math.hypot(x1 - x0, y1 - y0)
        if highlight_jumps and dist > 45:
            d.line([(x0, y0), (x1, y1)], fill=(255, 64, 70, 235), width=max(2, width + 1))
        else:
            d.line([(x0, y0), (x1, y1)], fill=color, width=width)
    img.alpha_composite(ov)


def make_A_monitor_radar(frame_jp: Frame, mask, edge, kmap, lats, lons) -> Image.Image:
    """A. Night Observation Monitor / NORAD Radar: Japan night lights + real 127k-cell crimson tour."""
    m = (np.asarray(mask, np.float32) / 255.0)[..., None]
    e = (np.asarray(edge, np.float32) / 255.0)[..., None]
    bg = np.ones((TH, TW, 3), np.float32) * np.array([0.022, 0.036, 0.050], np.float32)
    land_col = np.array([0.075, 0.110, 0.145], np.float32)
    coast_col = np.array([0.28, 0.40, 0.48], np.float32)

    arr = bg + m * (land_col - bg) + kmap[..., None] * np.array([0.70, 0.78, 0.86], np.float32) * 0.90
    arr = arr * (1.0 - 0.55 * e) + 0.55 * e * coast_col
    scan = np.ones((TH, 1, 1), np.float32)
    scan[::4, :, :] = 0.88
    arr *= scan
    arr *= vignette_mask(TW, TH, cx=0.64, cy=0.50, strength=0.48, power=1.6)
    arr = add_grain(arr, strength=0.022, seed=201)
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    # Subtle radar range rings centred on Honshu
    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    rcx, rcy = 910, 415
    for rad in (120, 240, 360):
        dr.ellipse([rcx - rad, rcy - rad, rcx + rad, rcy + rad], outline=(110, 165, 195, 42), width=1)
    img.alpha_composite(ov)

    # Real 127k-cell tour in crisp crimson laser
    draw_route_lines(img, frame_jp, lats, lons, color=(240, 46, 54, 175), width=2, stride=4, highlight_jumps=True)

    ov2 = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov2)
    c_col = (180, 198, 215, 125)
    pad, clen = 34, 30
    for x0, y0, dx, dy in [(pad, pad, 1, 1), (TW - pad, pad, -1, 1), (pad, TH - pad, 1, -1), (TW - pad, TH - pad, -1, -1)]:
        dr.line([(x0, y0), (x0 + dx * clen, y0)], fill=c_col, width=2)
        dr.line([(x0, y0), (x0, y0 + dy * clen)], fill=c_col, width=2)

    dr.ellipse([58, 52, 74, 68], fill=(230, 32, 38, 255))
    f_hud = load_font(FONT_SANS_BOLD, 23)
    dr.text((86, 46), "RADAR-1224  //  未確認飛翔体追跡", font=f_hud, fill=(215, 224, 232, 225))

    shadow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    f_main = load_font(FONT_SERIF_BLK, 90)
    f_big = load_font(FONT_SERIF_BLK, 98)

    def put_text(x, y, text, font, fill):
        ds.text((x + 4, y + 6), text, font=font, fill=(0, 0, 0, 245))
        dr.text((x, y), text, font=font, fill=fill)

    put_text(52, 134, "サンタは一晩で", f_main, (242, 245, 248, 255))
    put_text(52, 260, "日本の子ども", f_main, (242, 245, 248, 255))
    put_text(52, 382, "全員に届く？", f_big, (244, 42, 48, 255))

    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(ov2)
    out = img.convert("RGB")
    alert_badge(out, x=58, y=552, w=238, h=94, label="異 変", sub="地理異変探索室")
    return out


def make_B_archive_route(frame_jp: Frame, mask, edge, kmap, lats, lons) -> Image.Image:
    """B. Official Archive File: aged map paper, ink Japan, 127k-cell crimson tour, redacted total distance."""
    paper = np.ones((TH, TW, 3), np.float32) * np.array([0.88, 0.85, 0.78], np.float32)
    paper *= vignette_mask(TW, TH, cx=0.60, cy=0.48, strength=0.45, power=1.7)
    paper = add_grain(paper, strength=0.026, seed=109)
    img = Image.fromarray((paper * 255).astype(np.uint8))

    dr = ImageDraw.Draw(img)
    grid_col = (182, 175, 160)
    for gx in range(120, TW, 160):
        dr.line([(gx, 0), (gx, TH)], fill=grid_col, width=1)
    for gy in range(90, TH, 160):
        dr.line([(0, gy), (TW, gy)], fill=grid_col, width=1)

    m = (np.asarray(mask, np.float32) / 255.0)[..., None]
    e = (np.asarray(edge, np.float32) / 255.0)[..., None]
    arr = np.asarray(img, np.float32) / 255.0
    arr = arr * (1.0 - 0.16 * m)
    arr = arr * (1.0 - 0.55 * kmap[..., None])
    arr = arr * (1.0 - 0.62 * e)
    canvas = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    draw_route_lines(canvas, frame_jp, lats, lons, color=(178, 18, 24, 185), width=2, stride=4, highlight_jumps=True)

    img = canvas.convert("RGB")
    dr = ImageDraw.Draw(img)
    dark_ink = (22, 20, 19)

    # Redacted total distance bar in clean upper Sea-of-Japan margin (clear of headline)
    bx, by, bw, bh = 688, 86, 175, 34
    tx, ty = (float(v) for v in frame_jp.xy(35.68, 139.76))
    dr.line([(tx - 40, ty - 35), (bx + bw + 20, by + 17)], fill=CRIMSON, width=2)
    dr.line([(bx + bw, by + 17), (bx + bw + 20, by + 17)], fill=CRIMSON, width=2)
    dr.rectangle([bx, by, bx + bw, by + bh], fill=dark_ink)
    f_km = load_font(FONT_SERIF_BOLD, 25)
    dr.text((bx + bw + 8, by + 2), "km", font=f_km, fill=CRIMSON)
    f_lbl = load_font(FONT_SERIF_BOLD, 19)
    dr.text((bx, by - 26), "実測総飛行距離 (非公開)", font=f_lbl, fill=(75, 68, 60))

    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "調査記録  |  地理異変探索室", font=f_meta, fill=(65, 60, 54))
    dr.line([(54, 82), (520, 82)], fill=(95, 88, 78), width=2)

    f_main = load_font(FONT_SERIF_BLK, 82)
    f_big = load_font(FONT_SERIF_BLK, 96)
    dr.text((48, 126), "子ども", font=f_main, fill=dark_ink)
    w0 = dr.textlength("子ども", font=f_main)
    dr.text((48 + w0 + 4, 114), "1496万人", font=f_big, fill=CRIMSON)
    dr.text((48, 244), "サンタ最短ルート", font=f_main, fill=dark_ink)

    f_sub = load_font(FONT_SERIF_BOLD, 25)
    dr.text((54, 376), "国勢調査12万7058か所 ── 一筆書き実測", font=f_sub, fill=(75, 70, 62))

    paste_direct_hanko(img, centre=(168, 572), size=182, angle=-8.5, color=CRIMSON, seed=11)
    return img


def make_C_uncanny_detour(lats, lons, kids) -> Image.Image:
    """C. Quiet Uncanny: wider Pacific frame exposing the bizarre long-distance ocean detour (redacted island!)."""
    # Frame includes Hokkaido down to Okinawa & Ogasawara (26.6N) so the huge Pacific detour ring sits cleanly inside
    frame_pac = Frame(lon_min=105.0, lon_span=43.0, lat_max=46.8, lat0=34.0)
    mask_p, edge_p = load_land(frame_pac, bbox=(122.0, 23.0, 146.5, 46.0), simplify=0.01)
    kmap_p = kids_density(frame_pac, lats, lons, kids)

    wall = np.ones((TH, TW, 3), np.float32) * np.array([0.80, 0.81, 0.82], np.float32)
    wall *= vignette_mask(TW, TH, cx=0.60, cy=0.50, strength=0.56, power=1.55)
    wall = add_grain(wall, strength=0.028, seed=313)

    m = (np.asarray(mask_p, np.float32) / 255.0)[..., None]
    e = (np.asarray(edge_p, np.float32) / 255.0)[..., None]
    arr = wall * (1.0 - 0.18 * m) * (1.0 - 0.55 * kmap_p[..., None]) * (1.0 - 0.65 * e)
    canvas = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    # Draw main tour in muted dark charcoal, and the Pacific ocean jumps in stark crimson!
    px, py = frame_pac.xy(lats[::4], lons[::4])
    pts = list(zip(px.tolist(), py.tolist()))
    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    longest_seg = None
    max_d = 0.0
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        d_px = math.hypot(x1 - x0, y1 - y0)
        if d_px > 42:
            dr.line([(x0, y0), (x1, y1)], fill=CRIMSON + (245,), width=4)
            if d_px > max_d:
                max_d = d_px
                longest_seg = (x0, y0, x1, y1)
        else:
            dr.line([(x0, y0), (x1, y1)], fill=(26, 26, 30, 160), width=1)

    if longest_seg:
        x0, y0, x1, y1 = longest_seg
        # Mark the far Pacific endpoint with a crimson ring (no island name!)
        far_x, far_y = (x1, y1) if x1 > x0 else (x0, y0)
        dr.ellipse([far_x - 24, far_y - 24, far_x + 24, far_y + 24], outline=CRIMSON + (240,), width=4)
        dr.ellipse([far_x - 6, far_y - 6, far_x + 6, far_y + 6], fill=CRIMSON + (255,))

    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "地理異変探索室", font=f_meta, fill=(65, 65, 70, 235))
    canvas.alpha_composite(ov)

    img = canvas.convert("RGB")
    quiet_uneasy_headline(
        img,
        ["サンタのルートに", "異常な遠回り"],
        x=48,
        y=110,
        size=96,
        red={(1, 0), (1, 1)},
        seed=53,
        ink=(18, 18, 20),
        accent=CRIMSON,
    )
    paste_direct_hanko(img, centre=(162, 572), size=178, angle=-9.0, color=CRIMSON, seed=43)
    return img


def make_D_monitor_speed(frame_jp: Frame, mask, edge, kmap, lats, lons) -> Image.Image:
    """D. Night Observation Monitor: velocity anomaly over Japan's glowing night corridor (no speed spoiler)."""
    m = (np.asarray(mask, np.float32) / 255.0)[..., None]
    e = (np.asarray(edge, np.float32) / 255.0)[..., None]
    bg = np.ones((TH, TW, 3), np.float32) * np.array([0.022, 0.036, 0.050], np.float32)
    land_col = np.array([0.075, 0.110, 0.145], np.float32)
    coast_col = np.array([0.28, 0.40, 0.48], np.float32)
    arr = bg + m * (land_col - bg) + kmap[..., None] * np.array([0.85, 0.72, 0.55], np.float32) * 0.95
    arr = arr * (1.0 - 0.55 * e) + 0.55 * e * coast_col
    scan = np.ones((TH, 1, 1), np.float32)
    scan[::4, :, :] = 0.88
    arr *= scan
    arr *= vignette_mask(TW, TH, cx=0.64, cy=0.50, strength=0.48, power=1.6)
    arr = add_grain(arr, strength=0.022, seed=217)
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    draw_route_lines(img, frame_jp, lats, lons, color=(255, 68, 72, 165), width=2, stride=5, highlight_jumps=True)

    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    c_col = (180, 198, 215, 125)
    pad, clen = 34, 30
    for x0, y0, dx, dy in [(pad, pad, 1, 1), (TW - pad, pad, -1, 1), (pad, TH - pad, 1, -1), (TW - pad, TH - pad, -1, -1)]:
        dr.line([(x0, y0), (x0 + dx * clen, y0)], fill=c_col, width=2)
        dr.line([(x0, y0), (x0, y0 + dy * clen)], fill=c_col, width=2)

    dr.ellipse([58, 52, 74, 68], fill=(230, 32, 38, 255))
    f_hud = load_font(FONT_SANS_BOLD, 23)
    dr.text((86, 46), "VELOCITY-1224  //  速度限界超過", font=f_hud, fill=(215, 224, 232, 225))

    shadow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    f_main = load_font(FONT_SERIF_BLK, 84)
    f_big = load_font(FONT_SERIF_BLK, 102)

    def put_text(x, y, text, font, fill):
        ds.text((x + 4, y + 6), text, font=font, fill=(0, 0, 0, 245))
        dr.text((x, y), text, font=font, fill=fill)

    put_text(52, 132, "日本の夜12時間", f_main, (242, 245, 248, 255))
    put_text(52, 248, "サンタのソリは", f_main, (242, 245, 248, 255))
    put_text(52, 372, "時速何キロ？", f_big, (244, 42, 48, 255))

    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(ov)
    out = img.convert("RGB")
    alert_badge(out, x=58, y=552, w=238, h=94, label="異 変", sub="地理異変探索室")
    return out


def make_E_archive_tokyo(lats, lons) -> Image.Image:
    """E. Official Archive File: zoomed-in Kanto TSP single-stroke maze (real route.csv) + redacted dwell time."""
    paper = np.ones((TH, TW, 3), np.float32) * np.array([0.88, 0.85, 0.78], np.float32)
    paper *= vignette_mask(TW, TH, cx=0.58, cy=0.46, strength=0.45, power=1.7)
    paper = add_grain(paper, strength=0.026, seed=151)
    img = Image.fromarray((paper * 255).astype(np.uint8))

    dr = ImageDraw.Draw(img)
    grid_col = (182, 175, 160)
    for gx in range(120, TW, 160):
        dr.line([(gx, 0), (gx, TH)], fill=grid_col, width=1)
    for gy in range(90, TH, 160):
        dr.line([(0, gy), (TW, gy)], fill=grid_col, width=1)

    # Local framed plate of Kanto's dense single-stroke tour (Tokyo/Kanagawa/Saitama/Chiba)
    ox, oy, pw, ph = 640, 146, 595, 524
    lon0, lon1 = 139.25, 140.25
    lat0, lat1 = 35.25, 36.05
    in_kanto = (lons >= lon0) & (lons <= lon1) & (lats >= lat0) & (lats <= lat1)

    # Subtle inset paper contrast
    arr = np.asarray(img, np.float32) / 255.0
    arr[oy : oy + ph, ox : ox + pw] *= 0.96
    canvas = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    dr.rectangle([ox, oy, ox + pw, oy + ph], outline=(55, 50, 44, 225), width=2)

    # Plot actual contiguous route segments inside Kanto
    px = ox + (lons - lon0) / (lon1 - lon0) * pw
    py = oy + (lat1 - lats) / (lat1 - lat0) * ph
    idxs = np.where(in_kanto)[0]
    for k in range(len(idxs) - 1):
        i0, i1 = idxs[k], idxs[k + 1]
        if i1 == i0 + 1:
            x0, y0, x1, y1 = float(px[i0]), float(py[i0]), float(px[i1]), float(py[i1])
            if math.hypot(x1 - x0, y1 - y0) < 40:
                dr.line([(x0, y0), (x1, y1)], fill=(178, 18, 24, 195), width=1)

    # Redacted bar above the plate (hides "2.9ミリ秒")
    bx, by, bw, bh = 665, 80, 175, 34
    dr.line([(ox + pw // 2, oy + 120), (bx + bw + 24, by + 17)], fill=CRIMSON + (230,), width=2)
    dr.line([(bx + bw, by + 17), (bx + bw + 24, by + 17)], fill=CRIMSON + (230,), width=2)
    dr.rectangle([bx, by, bx + bw, by + bh], fill=(22, 20, 19, 255))
    f_lbl = load_font(FONT_SERIF_BOLD, 20)
    dr.text((bx, by - 26), "1人あたり滞在時間 (非公開)", font=f_lbl, fill=(75, 68, 60, 255))

    canvas.alpha_composite(ov)
    img = canvas.convert("RGB")
    dr = ImageDraw.Draw(img)
    dark_ink = (22, 20, 19)

    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "調査記録  |  地理異変探索室", font=f_meta, fill=(65, 60, 54))
    dr.line([(54, 82), (520, 82)], fill=(95, 88, 78), width=2)

    f_main = load_font(FONT_SERIF_BLK, 82)
    f_big = load_font(FONT_SERIF_BLK, 96)
    dr.text((48, 126), "全", font=f_main, fill=dark_ink)
    w0 = dr.textlength("全", font=f_main)
    dr.text((48 + w0 + 2, 114), "12万か所", font=f_big, fill=CRIMSON)
    w1 = dr.textlength("12万か所", font=f_big)
    dr.text((48 + w0 + w1 + 2, 126), "を", font=f_main, fill=dark_ink)
    dr.text((48, 244), "一筆書きしたら", font=f_main, fill=dark_ink)

    f_sub = load_font(FONT_SERIF_BOLD, 25)
    dr.text((54, 378), "関東拡大 ── 子どものいる全メッシュ巡回", font=f_sub, fill=(75, 70, 62))

    paste_direct_hanko(img, centre=(168, 572), size=182, angle=-8.5, color=CRIMSON, seed=31)
    return img


def make_F_uncanny_night(frame_jp: Frame, mask, edge, kmap, lats, lons) -> Image.Image:
    """F. Quiet Uncanny: moody misty night Japan lit by children's cells + single crimson route + uneasy serif."""
    m = (np.asarray(mask, np.float32) / 255.0)[..., None]
    e = (np.asarray(edge, np.float32) / 255.0)[..., None]
    bg = np.ones((TH, TW, 3), np.float32) * np.array([0.08, 0.09, 0.11], np.float32)
    land_col = np.array([0.14, 0.15, 0.17], np.float32)
    coast_col = np.array([0.36, 0.39, 0.43], np.float32)
    arr = bg + m * (land_col - bg) + kmap[..., None] * np.array([0.75, 0.77, 0.80], np.float32) * 0.75
    arr = arr * (1.0 - 0.50 * e) + 0.50 * e * coast_col
    arr *= vignette_mask(TW, TH, cx=0.60, cy=0.50, strength=0.58, power=1.55)
    arr = add_grain(arr, strength=0.028, seed=337)
    canvas = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    draw_route_lines(canvas, frame_jp, lats, lons, color=(232, 38, 46, 175), width=2, stride=5, highlight_jumps=True)

    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    f_meta = load_font(FONT_SERIF_BOLD, 24)
    ImageDraw.Draw(ov).text((54, 42), "地理異変探索室", font=f_meta, fill=(210, 216, 224, 220))
    canvas.alpha_composite(ov)

    img = canvas.convert("RGB")
    quiet_uneasy_headline(
        img,
        ["聖夜の日本地図が", "何かおかしい"],
        x=48,
        y=112,
        size=96,
        red={(1, 0)},
        seed=59,
        ink=(242, 244, 246),
        accent=(238, 38, 46),
    )
    paste_direct_hanko(img, centre=(162, 572), size=178, angle=-9.0, color=(232, 36, 44), seed=47)
    return img


def save_candidate(img: Image.Image, name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.jpg"
    img.convert("RGB").save(p, "JPEG", quality=92)
    assert p.stat().st_size < 2_000_000, p
    return p


def main():
    lats, lons, kids = load_route()
    frame_jp = Frame(lon_min=113.0, lon_span=34.5, lat_max=45.9, lat0=36.0)
    mask, edge = load_land(frame_jp)
    kmap = kids_density(frame_jp, lats, lons, kids)

    made = [
        save_candidate(make_A_monitor_radar(frame_jp, mask, edge, kmap, lats, lons), "A-monitor-radar"),
        save_candidate(make_B_archive_route(frame_jp, mask, edge, kmap, lats, lons), "B-archive-route"),
        save_candidate(make_C_uncanny_detour(lats, lons, kids), "C-uncanny-detour"),
        save_candidate(make_D_monitor_speed(frame_jp, mask, edge, kmap, lats, lons), "D-monitor-speed"),
        save_candidate(make_E_archive_tokyo(lats, lons), "E-archive-tokyo"),
        save_candidate(make_F_uncanny_night(frame_jp, mask, edge, kmap, lats, lons), "F-uncanny-night"),
    ]

    tw, th = 360, 202
    sheet = Image.new("RGB", (tw * 3 + 80, (th + 46) * 2 + 30), (24, 24, 26))
    ds = ImageDraw.Draw(sheet)
    fl = load_font(FONT_SANS_BLK, 18)
    labels = [
        "A. 観測モニター (NORADレーダー)",
        "B. 調査ファイル (1496万人最短ルート)",
        "C. 静かな違和感 (太平洋の異常な遠回り)",
        "D. 観測モニター (時速何キロ？)",
        "E. 調査ファイル (関東12万か所一筆書き)",
        "F. 静かな違和感 (聖夜の日本地図)",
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
