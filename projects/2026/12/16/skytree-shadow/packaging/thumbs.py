"""Packaging thumbnail candidates (6 distinct designs) for skytree-shadow (地理異変探索室).

    systemd-run --user --scope -q -p MemoryMax=8G -p MemorySwapMax=0 -p CPUQuota=400% -- \
      uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow --with shapely \
      python thumbs.py

Writes 6 candidates into projects/2026/12/16/skytree-shadow/thumbnails/candidates/
and a mobile-scale contact sheet into thumbnails/candidates/_small.png:

  A-archive-vanish.jpg     公的調査ファイル型: 関東古地図 + 途中で消える実測の影 + 黒塗り伏字バー
  B-monitor-sweep.jpg      夜間観測モニター型: 関東夜景 + 冬至1日の影の扇状軌跡 + 警告タグ「異 変」
  C-uncanny-tower.jpg      静かな違和感型:     東京23区スカイライン + 634m塔から伸びて途中で消える影
  D-monitor-speed.jpg      夜間観測モニター型: 朝の影の先端が急減速する実測点列 + 警告タグ「異 変」
  E-archive-sunlight.jpg   公的調査ファイル型: スカイツリー周辺PLATEAU建物墨地図 + 北側の日影 + 黒塗り伏字
  F-uncanny-fuji.jpg       静かな違和感型:     スカイツリー(消える影) vs 富士山(伸び続ける影) のシルエット対比

No answer is shown: no distances (55/71/15/6 km), no municipalities, no speeds (325 km/h), no 18 min, no "width".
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
WINTER_JSON = PROJ / "trial/out/winter_minutes.json"
PARQUET_CENSUS = REPO / "tmp/.cache/estat-census-mesh-2020/T001100.parquet"
PLATEAU_DIR = REPO / "tmp/.cache/plateau-heights/2025"
PREFS = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet"

SKYTREE = (35.710063, 139.810700)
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


class KantoFrame:
    """Equirectangular frame over Kanto shifted right so the left half holds clean typography."""

    def __init__(self, lon_min=138.25, lon_span=2.75, lat_max=36.38):
        self.c = math.cos(math.radians(35.71))
        self.k = TW / (lon_span * self.c)
        self.lon_min = lon_min
        self.lat_max = lat_max

    def xy(self, lat, lon):
        return (np.asarray(lon) - self.lon_min) * self.c * self.k, (self.lat_max - np.asarray(lat)) * self.k


def dest_latlon(lat0: float, lon0: float, bearing_deg: float, dist_m: float) -> tuple[float, float]:
    r_m = 6371000.0
    br = math.radians(bearing_deg)
    dlat = (dist_m * math.cos(br)) / r_m
    dlon = (dist_m * math.sin(br)) / (r_m * math.cos(math.radians(lat0)))
    return lat0 + math.degrees(dlat), lon0 + math.degrees(dlon)


def load_kanto_base(frame: KantoFrame):
    """Load Kanto prefectural land/coast masks and 1 km census population density."""
    import duckdb
    import shapely

    con = duckdb.connect()
    con.execute("LOAD spatial")
    rows = con.execute(
        f"""
        SELECT ST_AsWKB(ST_SimplifyPreserveTopology(geometry, 0.002))
        FROM read_parquet('{PREFS}')
        WHERE ST_Intersects(geometry, ST_MakeEnvelope(138.0, 34.8, 141.2, 36.8))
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

    # Census 1 km mesh lights over Kanto
    crows = con.execute(
        f"SELECT KEY_CODE, CAST(T001100001 AS BIGINT) FROM read_parquet('{PARQUET_CENSUS}')"
    ).fetchall()
    code = np.array([int(c) for c, _ in crows])
    pop = np.array([p for _, p in crows], dtype=np.float64)
    p1, p2 = code // 1000000, (code // 10000) % 100
    s1, s2 = (code // 1000) % 10, (code // 100) % 10
    t1, t2 = (code // 10) % 10, code % 10
    lat = p1 / 1.5 + s1 / 12.0 + (t1 + 0.5) / 120.0
    lon = p2 + 100.0 + s2 / 8.0 + (t2 + 0.5) / 80.0
    ok = (lat >= 34.8) & (lat <= 36.6) & (lon >= 138.0) & (lon <= 141.2)
    px, py = frame.xy(lat[ok], lon[ok])
    inb = (px >= 0) & (px < TW) & (py >= 0) & (py < TH)
    acc = np.zeros((TH, TW), np.float64)
    np.add.at(acc, (py[inb].astype(int), px[inb].astype(int)), pop[ok][inb])
    v = np.clip(np.log1p(acc) / np.log1p(35000), 0.0, 1.0)
    core = Image.fromarray((v * 255).astype(np.uint8))
    glow = np.asarray(core.filter(ImageFilter.GaussianBlur(3.0)), np.float32) / 255.0
    pop_map = np.clip(v * 0.85 + glow * 0.75, 0.0, 1.0).astype(np.float32)
    return mask, edge, pop_map


def load_tokyo_buildings_near(lat0: float, lon0: float, max_km: float = 4.0) -> dict[str, np.ndarray]:
    """Load PLATEAU buildings from wards around Skytree (Sumida, Taito, Arakawa, Katsushika, Edogawa, Koto, Chuo, Chiyoda)."""
    wards = ["13107", "13106", "13118", "13122", "13123", "13108", "13102", "13101"]
    cols = {"h": [], "lon": [], "lat": []}
    dlat_lim = max_km / 111.0
    dlon_lim = max_km / (111.0 * math.cos(math.radians(lat0)))
    for w in wards:
        p = PLATEAU_DIR / f"{w}.csv"
        if not p.exists():
            continue
        with p.open() as f:
            for r in csv.DictReader(f):
                try:
                    h, lo, la = float(r["height_m"]), float(r["lon"]), float(r["lat"])
                except ValueError:
                    continue
                if abs(la - lat0) <= dlat_lim and abs(lo - lon0) <= dlon_lim and 0 < h < 700:
                    cols["h"].append(h)
                    cols["lon"].append(lo)
                    cols["lat"].append(la)
    return {k: np.asarray(v, np.float32) for k, v in cols.items()}


def draw_fading_beam(ov: Image.Image, x0: float, y0: float, x1: float, y1: float,
                     color_rgb: tuple[int, int, int], width0: int = 16, fade_end: float = 0.65):
    """Draw a shadow beam that starts solid and eerie, then fades away partway before the geometric tip."""
    d = ImageDraw.Draw(ov)
    steps = 40
    for i in range(steps):
        u0 = i / steps
        u1 = (i + 1.15) / steps
        if u0 > fade_end:
            break
        alpha = int(225 * max(0.0, 1.0 - (u0 / fade_end) ** 1.35))
        w = max(2, int(width0 * (1.0 - 0.55 * (u0 / fade_end))))
        px0, py0 = x0 + (x1 - x0) * u0, y0 + (y1 - y0) * u0
        px1, py1 = x0 + (x1 - x0) * min(u1, fade_end), y0 + (y1 - y0) * min(u1, fade_end)
        d.line([(px0, py0), (px1, py1)], fill=color_rgb + (alpha,), width=w)
    # Faint dashed geometric extension past where the visible shadow vanishes
    for i in range(int(steps * fade_end), steps, 2):
        u0 = i / steps
        u1 = min(1.0, (i + 0.8) / steps)
        px0, py0 = x0 + (x1 - x0) * u0, y0 + (y1 - y0) * u0
        px1, py1 = x0 + (x1 - x0) * u1, y0 + (y1 - y0) * u1
        d.line([(px0, py0), (px1, py1)], fill=CRIMSON + (155,), width=2)


def tip_latlon(row: dict) -> tuple[float, float]:
    pt = row.get("terrain_634_pt")
    if pt:
        return float(pt[0]), float(pt[1])
    return float(row["flat_634_lat"]), float(row["flat_634_lon"])


def make_A_archive_vanish(frame: KantoFrame, mask, edge, pop_map, wm: list[dict]) -> Image.Image:
    """A. Official Archive File: Kanto aged map, winter shadow beams fading mid-way + redacted visible limit."""
    paper = np.ones((TH, TW, 3), np.float32) * np.array([0.88, 0.85, 0.78], np.float32)
    paper *= vignette_mask(TW, TH, cx=0.60, cy=0.50, strength=0.45, power=1.7)
    paper = add_grain(paper, strength=0.026, seed=101)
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
    arr = arr * (1.0 - 0.14 * m)
    arr = arr * (1.0 - 0.56 * pop_map[..., None])
    arr = arr * (1.0 - 0.58 * e)
    canvas = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    sx, sy = (float(v) for v in frame.xy(*SKYTREE))

    # Morning (first) and evening (last) real winter shadow endpoints
    morning_pt = tip_latlon(wm[0])
    evening_pt = tip_latlon(wm[-1])
    mx, my = (float(v) for v in frame.xy(*morning_pt))
    ex, ey = (float(v) for v in frame.xy(*evening_pt))

    # Fading ink shadows that vanish partway while crimson dashed geometric line continues
    draw_fading_beam(ov, sx, sy, mx, my, (20, 18, 18), width0=20, fade_end=0.38)
    draw_fading_beam(ov, sx, sy, ex, ey, (20, 18, 18), width0=20, fade_end=0.32)

    dr = ImageDraw.Draw(ov)
    # Skytree origin crosshair
    dr.ellipse([sx - 18, sy - 18, sx + 18, sy + 18], outline=CRIMSON + (240,), width=3)
    dr.ellipse([sx - 6, sy - 6, sx + 6, sy + 6], fill=CRIMSON + (255,))

    # Vanishing point ring on morning beam + redacted bar in clean upper-middle space
    vx, vy = sx + (mx - sx) * 0.36, sy + (my - sy) * 0.36
    dr.ellipse([vx - 16, vy - 16, vx + 16, vy + 16], outline=CRIMSON + (240,), width=3)
    bx, by, bw, bh = 660, 86, 175, 36
    dr.line([(vx, vy - 16), (bx + bw, by + 18)], fill=CRIMSON + (230,), width=2)
    dr.rectangle([bx, by, bx + bw, by + bh], fill=(22, 20, 19, 255))
    f_km = load_font(FONT_SERIF_BOLD, 26)
    dr.text((bx + bw + 8, by + 3), "km", font=f_km, fill=CRIMSON + (255,))
    f_lbl = load_font(FONT_SERIF_BOLD, 20)
    dr.text((bx, by - 28), "可視限界距離 (非公開)", font=f_lbl, fill=(75, 68, 60, 255))

    canvas.alpha_composite(ov)
    img = canvas.convert("RGB")
    dr = ImageDraw.Draw(img)
    dark_ink = (22, 20, 19)

    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "調査記録  |  地理異変探索室", font=f_meta, fill=(65, 60, 54))
    dr.line([(54, 82), (520, 82)], fill=(95, 88, 78), width=2)

    f_main = load_font(FONT_SERIF_BLK, 84)
    f_big = load_font(FONT_SERIF_BLK, 102)
    dr.text((48, 130), "スカイツリーの影が", font=f_main, fill=dark_ink)
    dr.text((48, 250), "途中で", font=f_main, fill=dark_ink)
    w0 = dr.textlength("途中で", font=f_main)
    dr.text((48 + w0 + 4, 236), "消える", font=f_big, fill=CRIMSON)

    f_sub = load_font(FONT_SERIF_BOLD, 26)
    dr.text((54, 384), "冬至 634m 実測シミュレーション", font=f_sub, fill=(75, 70, 62))

    paste_direct_hanko(img, centre=(168, 572), size=182, angle=-8.5, color=CRIMSON, seed=7)
    return img


def make_B_monitor_sweep(frame: KantoFrame, mask, edge, pop_map, wm: list[dict]) -> Image.Image:
    """B. Night Observation Monitor: Kanto night lights + full winter-solstice shadow sweep fan + crimson telemetry."""
    m = (np.asarray(mask, np.float32) / 255.0)[..., None]
    e = (np.asarray(edge, np.float32) / 255.0)[..., None]
    bg = np.ones((TH, TW, 3), np.float32) * np.array([0.025, 0.038, 0.052], np.float32)
    land_col = np.array([0.075, 0.105, 0.135], np.float32)
    coast_col = np.array([0.28, 0.38, 0.46], np.float32)

    arr = bg + m * (land_col - bg) + pop_map[..., None] * np.array([0.62, 0.70, 0.78], np.float32) * 0.85
    arr = arr * (1.0 - 0.55 * e) + 0.55 * e * coast_col

    # Left dark scrim for headline
    yy, xx = np.mgrid[0:TH, 0:TW]
    left_shade = np.clip(0.24 + 0.76 * np.clip((xx / TW - 0.16) / 0.44, 0.0, 1.0), 0.24, 1.0)[..., None]
    arr *= left_shade

    scan = np.ones((TH, 1, 1), np.float32)
    scan[::4, :, :] = 0.88
    arr *= scan
    arr *= vignette_mask(TW, TH, cx=0.64, cy=0.52, strength=0.48, power=1.6)
    arr = add_grain(arr, strength=0.022, seed=205)
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    sx, sy = (float(v) for v in frame.xy(*SKYTREE))
    # Build swept fan polygon from real winter_minutes.json
    fan_pts = [(sx, sy)]
    for row in wm[::4]:
        px, py = (float(v) for v in frame.xy(*tip_latlon(row)))
        fan_pts.append((px, py))
    fan_pts.append((sx, sy))

    fan_layer = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    df = ImageDraw.Draw(fan_layer)
    df.polygon(fan_pts, fill=(215, 24, 34, 72))
    df.line(fan_pts[1:-1], fill=(255, 72, 78, 220), width=3)
    img.alpha_composite(fan_layer)

    # Radial rays at key times (morning, mid-morning, noon, evening)
    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    for idx in (0, 12, 45, len(wm) // 2, len(wm) - 45, len(wm) - 1):
        px, py = (float(v) for v in frame.xy(*tip_latlon(wm[idx])))
        dr.line([(sx, sy), (px, py)], fill=(255, 92, 96, 130), width=2)

    # Skytree crimson crosshair
    glow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([sx - 36, sy - 36, sx + 36, sy + 36], fill=(235, 32, 40, 140))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    dr.ellipse([sx - 18, sy - 18, sx + 18, sy + 18], outline=(255, 68, 74, 245), width=3)
    dr.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(255, 240, 240, 255))

    # Viewfinder corners
    c_col = (180, 198, 215, 125)
    pad, clen = 34, 30
    for x0, y0, dx, dy in [(pad, pad, 1, 1), (TW - pad, pad, -1, 1), (pad, TH - pad, 1, -1), (TW - pad, TH - pad, -1, -1)]:
        dr.line([(x0, y0), (x0 + dx * clen, y0)], fill=c_col, width=2)
        dr.line([(x0, y0), (x0, y0 + dy * clen)], fill=c_col, width=2)

    dr.ellipse([58, 52, 74, 68], fill=(230, 32, 38, 255))
    f_hud = load_font(FONT_SANS_BOLD, 23)
    dr.text((86, 46), "SOLSTICE-1222  //  光学異常検知", font=f_hud, fill=(215, 224, 232, 225))

    shadow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    f_main = load_font(FONT_SERIF_BLK, 86)
    f_big = load_font(FONT_SERIF_BLK, 102)

    def put_text(x, y, text, font, fill):
        ds.text((x + 4, y + 6), text, font=font, fill=(0, 0, 0, 245))
        dr.text((x, y), text, font=font, fill=fill)

    put_text(52, 134, "冬至のスカイツリー", f_main, (242, 245, 248, 255))
    put_text(52, 260, "影はどこまで", f_big, (244, 42, 48, 255))
    put_text(52, 382, "届くのか？", f_main, (242, 245, 248, 255))

    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(ov)
    out = img.convert("RGB")
    alert_badge(out, x=58, y=552, w=238, h=94, label="異 変", sub="地理異変探索室")
    return out


def make_C_uncanny_tower(bldg: dict[str, np.ndarray]) -> Image.Image:
    """C. Quiet Uncanny: moody foggy Tokyo skyline, lone 634m Skytree casting a long dark shadow that vanishes mid-way."""
    yy, _ = np.mgrid[0:TH, 0:TW]
    t = (yy / TH)[..., None].astype(np.float32)
    bg = (1.0 - t) * np.array([0.11, 0.13, 0.16], np.float32) + t * np.array([0.23, 0.24, 0.26], np.float32)
    bg *= vignette_mask(TW, TH, cx=0.64, cy=0.52, strength=0.56, power=1.55)
    bg = add_grain(bg, strength=0.026, seed=307)
    canvas = Image.fromarray((np.clip(bg, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    # Simple perspective Tokyo skyline along the lower third from real PLATEAU buildings
    sky_lay = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(sky_lay)
    horizon = 560
    # Sample 45k buildings for fast, dense crisp skyline
    step = max(1, len(bldg["h"]) // 45000)
    lon = bldg["lon"][::step]
    lat = bldg["lat"][::step]
    h = bldg["h"][::step]
    kx = 111.32 * math.cos(math.radians(SKYTREE[0]))
    x_km = (lon - SKYTREE[1]) * kx
    z_km = (lat - (SKYTREE[0] - 0.032)) * 110.57 + 2.2
    sx = TW * 0.62 + 950.0 * x_km / z_km
    sb = horizon + 420.0 / z_km
    st = sb - (h / 1000.0 * 4.5) * 950.0 / z_km
    keep = (sx > -5) & (sx < TW + 5) & (z_km > 0.6)
    order = np.argsort(-z_km[keep])
    for X, B, T, Z, H_m in zip(sx[keep][order].tolist(), sb[keep][order].tolist(), st[keep][order].tolist(), z_km[keep][order].tolist(), h[keep][order].tolist()):
        fade = max(0.2, 1.0 - Z / 10.0)
        k = fade * (0.30 + 0.70 * min(1.0, H_m / 60.0))
        col = (int(165 * k), int(175 * k), int(190 * k), 220)
        dr.line([(X, B), (X, min(T, B - 1))], fill=col, width=1)
    canvas.alpha_composite(sky_lay)

    # Tall iconic Skytree silhouette on the right (x=1010, base=620, top=60)
    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    tx, ty_base, ty_top = 1015, 625, 68
    # Long eerie shadow stretching from base to left across the city, fading out mid-way!
    for i in range(42):
        u0 = i / 42.0
        u1 = (i + 1.2) / 42.0
        if u0 > 0.62:
            break
        alpha = int(235 * max(0.0, 1.0 - (u0 / 0.62) ** 1.4))
        w = max(4, int(36 * (1.0 - 0.65 * (u0 / 0.62))))
        x0 = tx - 720 * u0
        y0 = ty_base - 95 * u0
        x1 = tx - 720 * min(u1, 0.62)
        y1 = ty_base - 95 * min(u1, 0.62)
        dr.line([(x0, y0), (x1, y1)], fill=(6, 7, 9, alpha), width=w)

    # Faint crimson dashed continuation showing where the shadow SHOULD be, plus vanishing circle
    vx, vy = tx - 720 * 0.56, ty_base - 95 * 0.56
    for i in range(24, 42, 2):
        u0, u1 = i / 42.0, min(1.0, (i + 0.8) / 42.0)
        dr.line([(tx - 720 * u0, ty_base - 95 * u0), (tx - 720 * u1, ty_base - 95 * u1)], fill=(235, 42, 48, 175), width=2)
    dr.ellipse([vx - 24, vy - 24, vx + 24, vy + 24], outline=(235, 42, 48, 235), width=3)
    dr.ellipse([vx - 5, vy - 5, vx + 5, vy + 5], fill=(235, 42, 48, 245))

    # Draw crisp Skytree silhouette (tapered tripod body + 2 observation decks + gain tower)
    tower_col = (210, 218, 228, 245)
    body_pts = [
        (tx - 26, ty_base),
        (tx - 15, ty_base - 240),
        (tx - 12, ty_base - 380),
        (tx - 5, ty_base - 430),
        (tx - 2, ty_top),
        (tx + 2, ty_top),
        (tx + 5, ty_base - 430),
        (tx + 12, ty_base - 380),
        (tx + 15, ty_base - 240),
        (tx + 26, ty_base),
    ]
    dr.polygon(body_pts, fill=tower_col)
    # Tembo Deck (350m) and Tembo Galleria (450m)
    dr.rectangle([tx - 22, ty_base - 318, tx + 22, ty_base - 294], fill=(235, 240, 246, 255))
    dr.rectangle([tx - 16, ty_base - 404, tx + 16, ty_base - 388], fill=(235, 240, 246, 255))
    # Subtle red aviation light at top
    dr.ellipse([tx - 5, ty_top - 5, tx + 5, ty_top + 5], fill=(245, 42, 48, 255))

    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "地理異変探索室", font=f_meta, fill=(210, 218, 226, 220))
    canvas.alpha_composite(ov)

    img = canvas.convert("RGB")
    quiet_uneasy_headline(
        img,
        ["634mの塔の影が", "途中で消える"],
        x=48,
        y=112,
        size=98,
        red={(1, 3)},
        seed=43,
        ink=(242, 244, 246),
        accent=(238, 38, 46),
    )
    paste_direct_hanko(img, centre=(162, 572), size=178, angle=-9.0, color=(232, 36, 44), seed=31)
    return img


def make_D_monitor_speed(frame: KantoFrame, mask, edge, pop_map, wm: list[dict]) -> Image.Image:
    """D. Night Observation Monitor: morning shadow tip decelerating wildly across Kanto (dots spaced wide -> tight)."""
    m = (np.asarray(mask, np.float32) / 255.0)[..., None]
    e = (np.asarray(edge, np.float32) / 255.0)[..., None]
    bg = np.ones((TH, TW, 3), np.float32) * np.array([0.025, 0.038, 0.052], np.float32)
    land_col = np.array([0.075, 0.105, 0.135], np.float32)
    coast_col = np.array([0.28, 0.38, 0.46], np.float32)
    arr = bg + m * (land_col - bg) + pop_map[..., None] * np.array([0.62, 0.70, 0.78], np.float32) * 0.85
    arr = arr * (1.0 - 0.55 * e) + 0.55 * e * coast_col

    yy, xx = np.mgrid[0:TH, 0:TW]
    left_shade = np.clip(0.22 + 0.78 * np.clip((xx / TW - 0.16) / 0.44, 0.0, 1.0), 0.22, 1.0)[..., None]
    arr *= left_shade
    scan = np.ones((TH, 1, 1), np.float32)
    scan[::4, :, :] = 0.88
    arr *= scan
    arr *= vignette_mask(TW, TH, cx=0.62, cy=0.50, strength=0.48, power=1.6)
    arr = add_grain(arr, strength=0.022, seed=219)
    img = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    # Real morning tip path every 5 minutes (6:50, 6:55, 7:00, 7:05, 7:15, 7:30, 8:00)
    # Shows huge initial jump then sudden compression — no speed number revealed!
    target_mins = [410, 415, 420, 425, 435, 450, 480]
    pts = []
    for tm in target_mins:
        row = min(wm, key=lambda r: abs(r["jst_min"] - tm))
        px, py = (float(v) for v in frame.xy(*tip_latlon(row)))
        pts.append((px, py, tm))

    glow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow)
    dg.line([(p[0], p[1]) for p in pts], fill=(240, 38, 46, 170), width=14)
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10)))

    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    dr.line([(p[0], p[1]) for p in pts], fill=(255, 78, 82, 240), width=4)
    f_t = load_font(FONT_SANS_BOLD, 20)
    for i, (px, py, tm) in enumerate(pts):
        r = 12 if i == 0 else 8
        dr.ellipse([px - r, py - r, px + r, py + r], fill=(255, 58, 64, 255), outline=(255, 240, 240, 255), width=2)
        if tm in (410, 415, 420, 480):
            hh, mm = divmod(tm, 60)
            dr.text((px + 14, py - 24), f"{hh}:{mm:02d}", font=f_t, fill=(240, 244, 248, 235),
                    stroke_width=3, stroke_fill=(6, 9, 14, 220))

    # Viewfinder corners
    c_col = (180, 198, 215, 125)
    pad, clen = 34, 30
    for x0, y0, dx, dy in [(pad, pad, 1, 1), (TW - pad, pad, -1, 1), (pad, TH - pad, 1, -1), (TW - pad, TH - pad, -1, -1)]:
        dr.line([(x0, y0), (x0 + dx * clen, y0)], fill=c_col, width=2)
        dr.line([(x0, y0), (x0, y0 + dy * clen)], fill=c_col, width=2)

    dr.ellipse([58, 52, 74, 68], fill=(230, 32, 38, 255))
    f_hud = load_font(FONT_SANS_BOLD, 23)
    dr.text((86, 46), "VELOCITY  //  移動速度異常", font=f_hud, fill=(215, 224, 232, 225))

    shadow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    ds = ImageDraw.Draw(shadow)
    f_main = load_font(FONT_SERIF_BLK, 78)
    f_big = load_font(FONT_SERIF_BLK, 84)

    def put_text(x, y, text, font, fill):
        ds.text((x + 4, y + 6), text, font=font, fill=(0, 0, 0, 245))
        dr.text((x, y), text, font=font, fill=fill)

    put_text(52, 134, "スカイツリーの影", f_main, (242, 245, 248, 255))
    put_text(52, 258, "ありえない速さ", f_big, (244, 42, 48, 255))
    put_text(52, 378, "で東京を横切る", f_main, (242, 245, 248, 255))

    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
    img.alpha_composite(ov)
    out = img.convert("RGB")
    alert_badge(out, x=58, y=552, w=238, h=94, label="異 変", sub="地理異変探索室")
    return out


def make_E_archive_sunlight(bldg: dict[str, np.ndarray]) -> Image.Image:
    """E. Official Archive File: dense ink map of buildings north of Skytree + winter noon shadow strip + redacted bar."""
    paper = np.ones((TH, TW, 3), np.float32) * np.array([0.88, 0.85, 0.78], np.float32)
    paper *= vignette_mask(TW, TH, cx=0.58, cy=0.46, strength=0.45, power=1.7)
    paper = add_grain(paper, strength=0.026, seed=141)
    img = Image.fromarray((paper * 255).astype(np.uint8))

    dr = ImageDraw.Draw(img)
    grid_col = (182, 175, 160)
    for gx in range(120, TW, 160):
        dr.line([(gx, 0), (gx, TH)], fill=grid_col, width=1)
    for gy in range(90, TH, 160):
        dr.line([(0, gy), (TW, gy)], fill=grid_col, width=1)

    # Plot local PLATEAU buildings within ~2.6 km of Skytree as archival ink map on right half
    ox, oy, pw, ph = 640, 140, 595, 530
    lon0, lon1 = SKYTREE[1] - 0.024, SKYTREE[1] + 0.024
    lat0, lat1 = SKYTREE[0] - 0.008, SKYTREE[0] + 0.028
    px = ((bldg["lon"] - lon0) / (lon1 - lon0) * pw).astype(int)
    py = ((lat1 - bldg["lat"]) / (lat1 - lat0) * ph).astype(int)
    ok = (px >= 0) & (px < pw) & (py >= 0) & (py < ph)
    acc = np.zeros((ph, pw), np.float32)
    np.add.at(acc, (py[ok], px[ok]), 1.0)
    v = np.clip(np.log1p(acc) / math.log1p(6.0), 0.0, 1.0)

    arr = np.asarray(img, np.float32) / 255.0
    patch = arr[oy : oy + ph, ox : ox + pw]
    a_ink = (v * 0.82)[..., None]
    arr[oy : oy + ph, ox : ox + pw] = patch * (1.0 - a_ink) + np.array([0.11, 0.11, 0.12], np.float32) * a_ink
    canvas = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    dr.rectangle([ox, oy, ox + pw, oy + ph], outline=(55, 50, 44, 220), width=2)

    # Skytree position inside local box
    sx = ox + (SKYTREE[1] - lon0) / (lon1 - lon0) * pw
    sy = oy + (lat1 - SKYTREE[0]) / (lat1 - lat0) * ph
    # Winter shadow fan sweeping north (drawn semi-transparent crimson-black)
    # 1 km north is ~0.009 deg lat
    y_1km = oy + (lat1 - (SKYTREE[0] + 0.0095)) / (lat1 - lat0) * ph
    fan = [(sx, sy), (ox + 18, oy + 20), (sx, y_1km), (ox + pw - 18, oy + 20)]
    dr.polygon(fan, fill=(178, 18, 24, 58))
    # Noon 1.06 km shadow needle pointing straight north
    dr.polygon([(sx - 12, sy), (sx - 3, y_1km), (sx + 3, y_1km), (sx + 12, sy)], fill=(20, 18, 18, 210))
    dr.ellipse([sx - 14, sy - 14, sx + 14, sy + 14], outline=CRIMSON + (245,), width=3)
    dr.ellipse([sx - 5, sy - 5, sx + 5, sy + 5], fill=CRIMSON + (255,))

    # Redacted callout above map box (hides "18分")
    bx, by, bw, bh = 665, 76, 165, 34
    dr.line([(sx, y_1km), (bx + bw + 20, by + 17)], fill=CRIMSON + (230,), width=2)
    dr.line([(bx + bw, by + 17), (bx + bw + 20, by + 17)], fill=CRIMSON + (230,), width=2)
    dr.rectangle([bx, by, bx + bw, by + bh], fill=(22, 20, 19, 255))
    f_lbl = load_font(FONT_SERIF_BOLD, 20)
    dr.text((bx, by - 26), "1km先の最長日影時間 (非公開)", font=f_lbl, fill=(75, 68, 60, 255))

    canvas.alpha_composite(ov)
    img = canvas.convert("RGB")
    dr = ImageDraw.Draw(img)
    dark_ink = (22, 20, 19)

    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "調査記録  |  地理異変探索室", font=f_meta, fill=(65, 60, 54))
    dr.line([(54, 82), (520, 82)], fill=(95, 88, 78), width=2)

    f_main = load_font(FONT_SERIF_BLK, 82)
    f_big = load_font(FONT_SERIF_BLK, 98)
    dr.text((48, 130), "スカイツリー北側", font=f_main, fill=dark_ink)
    dr.text((48, 248), "日当たり", font=f_main, fill=dark_ink)
    w0 = dr.textlength("日当たり", font=f_main)
    dr.text((48 + w0 + 4, 236), "最悪？", font=f_big, fill=CRIMSON)

    f_sub = load_font(FONT_SERIF_BOLD, 26)
    dr.text((54, 384), "東京23区 PLATEAU建物 10m格子実測", font=f_sub, fill=(75, 70, 62))

    paste_direct_hanko(img, centre=(168, 572), size=182, angle=-8.5, color=CRIMSON, seed=29)
    return img


def make_F_uncanny_fuji() -> Image.Image:
    """F. Quiet Uncanny: ink silhouettes comparing Skytree (vanishing shadow) vs Mt. Fuji (solid endless shadow)."""
    wall = np.ones((TH, TW, 3), np.float32) * np.array([0.80, 0.81, 0.82], np.float32)
    wall *= vignette_mask(TW, TH, cx=0.58, cy=0.50, strength=0.56, power=1.55)
    wall = add_grain(wall, strength=0.030, seed=331)
    canvas = Image.fromarray((np.clip(wall, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

    ov = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    ink = (22, 22, 24, 240)

    # Upper-right strip: Skytree + shadow that fades away halfway
    y_top_base = 355
    tx = 1130
    dr.line([(650, y_top_base), (1235, y_top_base)], fill=(70, 72, 76, 180), width=2)
    for i in range(36):
        u0 = i / 36.0
        if u0 > 0.52:
            break
        alpha = int(215 * (1.0 - (u0 / 0.52) ** 1.3))
        x0 = tx - 440 * u0
        x1 = tx - 440 * min((i + 1.2) / 36.0, 0.52)
        dr.line([(x0, y_top_base - 4), (x1, y_top_base - 4)], fill=(20, 20, 22, alpha), width=14)
    # Dashed red where Skytree shadow disappears
    for i in range(19, 36, 2):
        u0, u1 = i / 36.0, min(1.0, (i + 0.8) / 36.0)
        dr.line([(tx - 440 * u0, y_top_base - 4), (tx - 440 * u1, y_top_base - 4)], fill=CRIMSON + (200,), width=3)
    dr.ellipse([tx - 440 * 0.48 - 18, y_top_base - 22, tx - 440 * 0.48 + 18, y_top_base + 14], outline=CRIMSON + (235,), width=3)
    # Skytree silhouette
    dr.polygon([(tx - 14, y_top_base), (tx - 5, y_top_base - 170), (tx - 2, y_top_base - 255),
                (tx + 2, y_top_base - 255), (tx + 5, y_top_base - 170), (tx + 14, y_top_base)], fill=ink)
    dr.rectangle([tx - 12, y_top_base - 155, tx + 12, y_top_base - 142], fill=ink)

    # Lower-right strip: Mt. Fuji + dark solid shadow stretching all the way left!
    y_bot_base = 635
    fx = 1100
    dr.line([(650, y_bot_base), (1235, y_bot_base)], fill=(70, 72, 76, 180), width=2)
    # Solid dark shadow stretching relentlessly across the frame
    dr.polygon([(fx - 95, y_bot_base), (fx - 95, y_bot_base - 20), (650, y_bot_base - 8), (650, y_bot_base)], fill=(18, 18, 20, 220))
    # Fuji concave silhouette
    f_pts = []
    for i in range(61):
        u = i / 60.0 * 2.0 - 1.0
        a = abs(u)
        y = y_bot_base - 185 * (1.0 - a) ** 2.1 if a > 0.08 else y_bot_base - 185 * 0.92 ** 2.1
        f_pts.append((fx + u * 130, y))
    dr.polygon(f_pts + [(fx + 130, y_bot_base), (fx - 130, y_bot_base)], fill=ink)

    f_lbl = load_font(FONT_SERIF_BOLD, 22)
    dr.text((1038, y_top_base + 12), "スカイツリー", font=f_lbl, fill=(50, 50, 54, 240))
    dr.text((1062, y_bot_base + 12), "富士山", font=f_lbl, fill=(50, 50, 54, 240))

    f_meta = load_font(FONT_SERIF_BOLD, 24)
    dr.text((54, 42), "地理異変探索室", font=f_meta, fill=(65, 65, 70, 235))
    canvas.alpha_composite(ov)

    img = canvas.convert("RGB")
    quiet_uneasy_headline(
        img,
        ["スカイツリーと", "富士山の影の", "決定的な違い"],
        x=48,
        y=98,
        size=88,
        red={(2, 4)},
        seed=47,
        ink=(18, 18, 20),
        accent=CRIMSON,
    )
    paste_direct_hanko(img, centre=(162, 578), size=175, angle=-9.0, color=CRIMSON, seed=41)
    return img


def save_candidate(img: Image.Image, name: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.jpg"
    img.convert("RGB").save(p, "JPEG", quality=92)
    assert p.stat().st_size < 2_000_000, p
    return p


def main():
    wm = json.loads(WINTER_JSON.read_text())
    frame = KantoFrame()
    mask, edge, pop_map = load_kanto_base(frame)
    bldg = load_tokyo_buildings_near(*SKYTREE, max_km=3.6)

    # Use a wider-left frame for B & D so Kanto & the morning shadow sit cleanly in the right half
    frame_wide = KantoFrame(lon_min=137.45, lon_span=3.30, lat_max=36.50)
    mask_w, edge_w, pop_w = load_kanto_base(frame_wide)

    made = [
        save_candidate(make_A_archive_vanish(frame, mask, edge, pop_map, wm), "A-archive-vanish"),
        save_candidate(make_B_monitor_sweep(frame_wide, mask_w, edge_w, pop_w, wm), "B-monitor-sweep"),
        save_candidate(make_C_uncanny_tower(bldg), "C-uncanny-tower"),
        save_candidate(make_D_monitor_speed(frame_wide, mask_w, edge_w, pop_w, wm), "D-monitor-speed"),
        save_candidate(make_E_archive_sunlight(bldg), "E-archive-sunlight"),
        save_candidate(make_F_uncanny_fuji(), "F-uncanny-fuji"),
    ]

    # Mobile-scale contact sheet (3x2 grid)
    tw, th = 360, 202
    sheet = Image.new("RGB", (tw * 3 + 80, (th + 46) * 2 + 30), (24, 24, 26))
    ds = ImageDraw.Draw(sheet)
    fl = load_font(FONT_SANS_BLK, 18)
    labels = [
        "A. 調査ファイル (途中で消える影)",
        "B. 観測モニター (関東の影の軌跡)",
        "C. 静かな違和感 (634m塔と消える影)",
        "D. 観測モニター (影の移動速度異常)",
        "E. 調査ファイル (北側の日当たり)",
        "F. 静かな違和感 (富士山との違い)",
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
