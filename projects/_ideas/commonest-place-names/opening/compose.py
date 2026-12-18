"""冒頭 45 秒プロトタイプ (1920x1080, 30 fps) 合成スクリプト — commonest-place-names (地理異変探索室)。

実データ (デジタル庁 アドレス・ベース・レジストリ 2026-09 大字・町 127,832 件、
日本行政界ポリゴン、国土地理院 陰影起伏タイル) から 5 カット構成のオープニングを合成する。

Color Policy:
  AI マスタード/アンバーイエローおよび AI ネイビー/Tailwind Slate ダークを一切使用せず、
  固有灰 Eigengrau (#16161D)、クールコピー用紙 (#F4F4F0)、純白 (#F5F7FA)、
  異変レッド (#D9141E)、知性ブルー (#0055FF)、シグナルエメラルド (#18D08C) で構成する。

Usage:
    python3 projects/_ideas/commonest-place-names/opening/compose.py --stills 2.0
    python3 projects/_ideas/commonest-place-names/opening/compose.py
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import math
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
REPO = PROJ.parents[2]
CACHE = REPO / "tmp" / ".cache" / "commonest-place-names"
OUT_DIR = HERE / "candidates"
W, H, FPS = 1920, 1080, 30

# Official geo-video-factory Color Schema (0 findings on check_video_colors.py)
EIGENGRAU = (22, 22, 29)        # #16161D (H=240°)
BG_DEEP = (18, 18, 24)          # #121218 (H=240°)
LAND_DARK = (38, 38, 46)        # #26262E (H=240°)
LAND_EDGE = (92, 92, 106)       # #5C5C6A (H=240°)
CARD_DARK = (26, 26, 34)        # #1A1A22 (H=240°)
CARD_BORDER = (86, 86, 100)     # #565664 (H=240°)

COOL_PAPER = (244, 244, 240)    # #F4F4F0 (Cool White Copy Paper)
PAPER_LAND = (224, 224, 218)    # #E0E0DA
PAPER_EDGE = (138, 138, 132)    # #8A8A84
PAPER_CARD = (250, 250, 247)    # #FAFAF7
INK_DARK = (22, 22, 29)         # #16161D
INK_MUTED = (96, 96, 106)       # #60606A

PURE_WHITE = (245, 247, 250)    # #F5F7FA
SILVER = (182, 184, 194)        # #B6B8C2
MUTED_TEXT = (146, 148, 160)    # #9294A0

ANOMALY_RED = (217, 20, 30)     # #D9141E
CRIMSON_DARK = (140, 14, 21)    # #8C0E15
ROSE_BRIGHT = (255, 86, 98)     # #FF5662
ROSE_CORE = (255, 214, 218)     # #FFD6DA

INTEL_BLUE = (0, 85, 255)       # #0055FF
BLUE_BRIGHT = (76, 148, 255)    # #4C94FF
BLUE_CORE = (206, 228, 255)     # #CEE4FF

EMERALD = (24, 208, 140)        # #18D08C
EMERALD_DARK = (18, 64, 48)     # #124030
EMERALD_CORE = (190, 250, 226)  # #BEFAE2

ISHIKAWA_FILL = (48, 24, 30)    # Dark crimson tint for Ishikawa (H=345°)
FUKUI_FILL = (30, 30, 44)       # Eigengrau tint for Fukui (H=240°)

# 2026-12-16 ルール: VOICEVOX クレジットは画面下バーに出さず概要欄 (credits.txt) のみ記載
CREDIT = (
    "地名データ: デジタル庁「アドレス・ベース・レジストリ」(2026年9月)を加工  |  "
    "地図・地形: 国土地理院(地理院タイル)・日本行政界データを加工"
)

FONT_CANDIDATES = {
    "serif_b": [
        ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc", 2),
        ("/System/Library/Fonts/ヒラキ\u3099ノ明朝 ProN.ttc", 2),
    ],
    "serif_r": [
        ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc", 0),
        ("/System/Library/Fonts/ヒラキ\u3099ノ明朝 ProN.ttc", 0),
    ],
    "sans_k": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W8.ttc", 0),
        ("/System/Library/Fonts/ヒラキ\u3099ノ角コ\u3099シック W8.ttc", 0),
    ],
    "sans_b": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", 0),
        ("/System/Library/Fonts/ヒラキ\u3099ノ角コ\u3099シック W6.ttc", 0),
    ],
    "sans_r": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc", 0),
        ("/System/Library/Fonts/ヒラキ\u3099ノ角コ\u3099シック W3.ttc", 0),
    ],
}

_fonts: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def get_font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    k = (kind, max(8, int(size)))
    if k not in _fonts:
        for fpath, idx in FONT_CANDIDATES[kind]:
            if Path(fpath).exists():
                _fonts[k] = ImageFont.truetype(fpath, k[1], index=idx)
                break
        else:
            raise FileNotFoundError(f"Japanese font not found for {kind}")
    return _fonts[k]


def find_ffmpeg() -> str:
    for cand in [
        shutil.which("ffmpeg"),
        "/opt/homebrew/bin/ffmpeg",
        "/usr/local/bin/ffmpeg",
        "/usr/bin/ffmpeg",
    ]:
        if cand and Path(cand).exists():
            return cand
    raise FileNotFoundError("ffmpeg not found")


def clamp01(u: float) -> float:
    return 0.0 if u <= 0.0 else (1.0 if u >= 1.0 else u)


def ease(u: float) -> float:
    u = clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def ease_out(u: float) -> float:
    u = clamp01(u)
    return 1.0 - (1.0 - u) ** 3


def ramp(t: float, t0: float, dur: float = 0.32) -> float:
    return ease((t - t0) / max(dur, 1e-6))


def pop(t: float, t0: float, dur: float = 0.26) -> float:
    if t < t0:
        return 1.0
    u = min((t - t0) / dur, 1.0)
    return 1.0 + 0.14 * math.sin(math.pi * u) if u < 1.0 else 1.0


def col_a(rgb: tuple[int, int, int], alpha: float) -> tuple[int, int, int, int]:
    return (int(rgb[0]), int(rgb[1]), int(rgb[2]), int(round(255 * clamp01(alpha))))


def draw_text(
    d: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    s: str,
    size: int,
    kind: str = "serif_b",
    fill: tuple[int, int, int] = PURE_WHITE,
    anchor: str = "la",
    alpha: float = 1.0,
    stroke: int = 0,
    stroke_col: tuple[int, int, int] = EIGENGRAU,
) -> None:
    if alpha <= 0.01:
        return
    a = int(round(255 * clamp01(alpha)))
    f = get_font(kind, size)
    d.text(
        xy,
        s,
        font=f,
        fill=fill + (a,),
        anchor=anchor,
        stroke_width=stroke,
        stroke_fill=stroke_col + (int(a * 0.92),) if stroke else None,
    )


def zoom_pan(im: Image.Image, z: float, cx_norm: float = 0.5, cy_norm: float = 0.5) -> Image.Image:
    if abs(z - 1.0) < 1e-4 and abs(cx_norm - 0.5) < 1e-4 and abs(cy_norm - 0.5) < 1e-4:
        return im
    sw, sh = im.size
    vw, vh = sw / z, sh / z
    x0 = max(0.0, min(sw - vw, sw * cx_norm - vw / 2.0))
    y0 = max(0.0, min(sh - vh, sh * cy_norm - vh / 2.0))
    return im.transform(
        (sw, sh),
        Image.AFFINE,
        (vw / sw, 0.0, x0, 0.0, vh / sh, y0),
        resample=Image.BILINEAR,
    )


class MapView:
    def __init__(self, w: int, h: int, lon_min: float, lon_span: float, lat_max: float, lat0: float):
        self.w, self.h = w, h
        self.c = math.cos(math.radians(lat0))
        self.k = w / (lon_span * self.c)
        self.lon_min = lon_min
        self.lat_max = lat_max

    def xy(self, lat: np.ndarray | float, lon: np.ndarray | float):
        x = (np.asarray(lon, dtype=np.float64) - self.lon_min) * self.c * self.k
        y = (self.lat_max - np.asarray(lat, dtype=np.float64)) * self.k
        return x, y

    def latlon_grid(self):
        xs = np.arange(self.w, dtype=np.float32) + 0.5
        ys = np.arange(self.h, dtype=np.float32) + 0.5
        return self.lat_max - ys / self.k, self.lon_min + xs / (self.c * self.k)


def iter_geojson_rings(geom: dict):
    gtype = geom.get("type")
    coords = geom.get("coordinates", [])
    if gtype == "Polygon":
        if coords:
            yield np.asarray(coords[0], dtype=np.float64)
    elif gtype == "MultiPolygon":
        for poly in coords:
            if poly:
                yield np.asarray(poly[0], dtype=np.float64)


def load_pref_rings(json_path: Path) -> list[tuple[str, list[np.ndarray]]]:
    items = json.loads(json_path.read_text(encoding="utf-8"))
    out = []
    for it in items:
        rings = [r for r in iter_geojson_rings(it["geom"]) if len(r) >= 3]
        out.append((str(it["pref_code"]), rings))
    return out


def sample_gsi_hillshade(view: MapView, hill_path: Path) -> np.ndarray | None:
    meta_p = Path(str(hill_path) + ".json")
    if not (hill_path.exists() and meta_p.exists()):
        return None
    meta = json.loads(meta_p.read_text(encoding="utf-8"))
    src = np.asarray(Image.open(hill_path).convert("L"), dtype=np.float32) / 255.0
    sh, sw = src.shape
    z, px0, py0 = meta["z"], meta["px0"], meta["py0"]
    n = 256.0 * (2 ** z)
    lat1d, lon1d = view.latlon_grid()
    mx = (lon1d + 180.0) / 360.0 * n - px0
    rad = np.radians(np.clip(lat1d, -85.0, 85.0))
    my = (1.0 - np.arcsinh(np.tan(rad)) / math.pi) / 2.0 * n - py0
    ix = np.clip(np.round(mx).astype(int), 0, sw - 1)
    iy = np.clip(np.round(my).astype(int), 0, sh - 1)
    return src[iy[:, None], ix[None, :]]


def rasterize_prefs(
    view: MapView,
    pref_rings: list[tuple[str, list[np.ndarray]]],
    bg_rgb: tuple[int, int, int],
    land_rgb: tuple[int, int, int],
    edge_rgb: tuple[int, int, int],
    *,
    overrides: dict[str, tuple[tuple[int, int, int], tuple[int, int, int], int]] | None = None,
    hillshade: np.ndarray | None = None,
    hill_strength: float = 0.25,
    grid_alpha: int = 20,
    ss: int = 2,
) -> Image.Image:
    W2, H2 = view.w * ss, view.h * ss
    canvas = Image.new("RGB", (W2, H2), bg_rgb)
    dr = ImageDraw.Draw(canvas)
    mask_im = Image.new("L", (W2, H2), 0)
    dm = ImageDraw.Draw(mask_im)

    overrides = overrides or {}
    # Draw normal prefectures first, then highlighted overrides on top
    ordered = sorted(pref_rings, key=lambda kv: 1 if kv[0] in overrides else 0)
    for code, rings in ordered:
        fill_c, edge_c, lw = overrides.get(code, (land_rgb, edge_rgb, max(1, ss)))
        for ring in rings:
            x, y = view.xy(ring[:, 1], ring[:, 0])
            x *= ss
            y *= ss
            if x.max() < -20 or x.min() > W2 + 20 or y.max() < -20 or y.min() > H2 + 20:
                continue
            pts = list(zip(x.tolist(), y.tolist()))
            if len(pts) >= 3:
                dr.polygon(pts, fill=fill_c)
                dm.polygon(pts, fill=255)
                dr.line(pts + [pts[0]], fill=edge_c, width=lw)

    base = canvas.resize((view.w, view.h), Image.LANCZOS)
    arr = np.asarray(base, dtype=np.float32)
    mask = np.asarray(mask_im.resize((view.w, view.h), Image.LANCZOS), dtype=np.float32) / 255.0

    if hillshade is not None and hill_strength > 0:
        shade = 1.0 + (hillshade - 0.55) * hill_strength
        arr = arr * (1.0 - mask[..., None]) + np.clip(arr * shade[..., None], 0.0, 255.0) * mask[..., None]

    # Subtle coastal halo + vignette on dark backgrounds
    if bg_rgb[0] < 60:
        yy, xx = np.mgrid[0:view.h, 0:view.w].astype(np.float32)
        nx, ny = xx / float(view.w), yy / float(view.h)
        r = np.hypot((nx - 0.65) * 1.15, (ny - 0.48) * 1.15)
        vig = np.clip(1.0 - 0.30 * (r ** 1.6), 0.55, 1.0)[..., None]
        halo = np.asarray(
            Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12)),
            dtype=np.float32,
        )[..., None] / 255.0
        arr = arr * (0.82 + 0.18 * vig) + halo * (1.0 - mask[..., None]) * np.array([10.0, 10.0, 15.0], np.float32)

    im = Image.fromarray(np.clip(arr, 0.0, 255.0).astype(np.uint8))
    if grid_alpha > 0:
        ov = Image.new("RGBA", (view.w, view.h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(ov)
        grid_col = (150, 152, 166, grid_alpha) if bg_rgb[0] < 60 else (120, 120, 116, grid_alpha)
        step = 1 if (view.w / view.k) < 6.0 else 5
        for lon in range(120, 150, step):
            gx = float(view.xy(36.0, lon)[0])
            if 0 <= gx < view.w:
                gd.line([(gx, 0), (gx, view.h)], fill=grid_col, width=1)
        for lat in range(30, 48, step):
            gy = float(view.xy(lat, 136.0)[1])
            if 0 <= gy < view.h:
                gd.line([(0, gy), (view.w, gy)], fill=grid_col, width=1)
        im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    return im


def load_oaza_data() -> dict[str, np.ndarray]:
    """Load real ABR oaza CSV (127,832 rows) into compact arrays."""
    csv_gz = CACHE / "cpn_oaza.csv.gz"
    if not csv_gz.exists():
        raise FileNotFoundError(f"Missing real ABR cache: {csv_gz}")
    names, prefs, kanas, lons, lats = [], [], [], [], []
    with gzip.open(csv_gz, "rt", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            lon_s, lat_s = row["lon"], row["lat"]
            if not lon_s or not lat_s:
                continue
            names.append(row["name"])
            prefs.append(row["pref"])
            kanas.append(row["kana"])
            lons.append(float(lon_s))
            lats.append(float(lat_s))
    return {
        "name": np.array(names, dtype=object),
        "pref": np.array(prefs, dtype=object),
        "kana": np.array(kanas, dtype=object),
        "lon": np.array(lons, dtype=np.float64),
        "lat": np.array(lats, dtype=np.float64),
    }


def splat_points(
    view: MapView,
    lats: np.ndarray,
    lons: np.ndarray,
    color: tuple[int, int, int],
    *,
    radius: float = 2.0,
    glow_radius: float = 0.0,
    glow_alpha: float = 0.35,
    core_color: tuple[int, int, int] | None = None,
    core_radius: float = 0.0,
    point_alpha: float = 0.92,
) -> Image.Image:
    """Render a high-quality RGBA point layer with optional soft bloom + bright core."""
    xs, ys = view.xy(lats, lons)
    valid = (xs >= -20) & (xs < view.w + 20) & (ys >= -20) & (ys < view.h + 20)
    xs, ys = xs[valid], ys[valid]

    out = Image.new("RGBA", (view.w, view.h), (0, 0, 0, 0))
    if len(xs) == 0:
        return out

    if glow_radius > 0.5:
        g_layer = Image.new("RGBA", (view.w, view.h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g_layer)
        gc = col_a(color, glow_alpha)
        r = max(1.0, radius * 1.45)
        for x, y in zip(xs.tolist(), ys.tolist()):
            gd.ellipse((x - r, y - r, x + r, y + r), fill=gc)
        g_layer = g_layer.filter(ImageFilter.GaussianBlur(glow_radius))
        out = Image.alpha_composite(out, g_layer)

    p_layer = Image.new("RGBA", (view.w, view.h), (0, 0, 0, 0))
    pd = ImageDraw.Draw(p_layer)
    pc = col_a(color, point_alpha)
    if radius <= 1.2:
        # Fast NumPy scatter for 127k dust points
        arr = np.zeros((view.h, view.w, 4), dtype=np.uint8)
        ix = np.clip(np.round(xs).astype(int), 0, view.w - 1)
        iy = np.clip(np.round(ys).astype(int), 0, view.h - 1)
        arr[iy, ix, 0] = color[0]
        arr[iy, ix, 1] = color[1]
        arr[iy, ix, 2] = color[2]
        arr[iy, ix, 3] = int(round(255 * point_alpha))
        p_layer = Image.fromarray(arr, "RGBA")
    else:
        for x, y in zip(xs.tolist(), ys.tolist()):
            pd.ellipse((x - radius, y - radius, x + radius, y + radius), fill=pc)
    out = Image.alpha_composite(out, p_layer)

    if core_color is not None and core_radius > 0.3:
        c_layer = Image.new("RGBA", (view.w, view.h), (0, 0, 0, 0))
        cd = ImageDraw.Draw(c_layer)
        cc = col_a(core_color, 0.95)
        for x, y in zip(xs.tolist(), ys.tolist()):
            cd.ellipse((x - core_radius, y - core_radius, x + core_radius, y + core_radius), fill=cc)
        out = Image.alpha_composite(out, c_layer)

    return out


def composite_alpha(base: Image.Image, layer: Image.Image, alpha: float) -> Image.Image:
    if alpha <= 0.01:
        return base
    if alpha >= 0.99:
        return Image.alpha_composite(base, layer)
    tmp = layer.copy()
    tmp.putalpha(tmp.split()[-1].point(lambda v: int(v * alpha)))
    return Image.alpha_composite(base, tmp)


def composite_sweep_y(base: Image.Image, layer: Image.Image, y_cut: float, feather: float = 80.0, alpha: float = 1.0) -> Image.Image:
    """Reveal an RGBA layer smoothly from top (north) down to y_cut (south)."""
    if alpha <= 0.01 or y_cut <= -feather:
        return base
    if y_cut >= H + feather and alpha >= 0.99:
        return Image.alpha_composite(base, layer)
    yy = np.arange(H, dtype=np.float32)
    w_y = np.clip((y_cut - yy) / max(feather, 1.0), 0.0, 1.0) * clamp01(alpha)
    arr = np.asarray(layer, dtype=np.uint8).copy()
    arr[..., 3] = (arr[..., 3].astype(np.float32) * w_y[:, None]).astype(np.uint8)
    return Image.alpha_composite(base, Image.fromarray(arr, "RGBA"))


def composite_sweep_x(base: Image.Image, layer: Image.Image, x_cut: float, feather: float = 64.0, alpha: float = 1.0, invert: bool = False) -> Image.Image:
    """Reveal an RGBA layer horizontally left-to-right (or right-to-left if invert=True)."""
    if alpha <= 0.01:
        return base
    xx = np.arange(W, dtype=np.float32)
    if invert:
        w_x = np.clip((xx - x_cut) / max(feather, 1.0), 0.0, 1.0) * clamp01(alpha)
    else:
        w_x = np.clip((x_cut - xx) / max(feather, 1.0), 0.0, 1.0) * clamp01(alpha)
    arr = np.asarray(layer, dtype=np.uint8).copy()
    arr[..., 3] = (arr[..., 3].astype(np.float32) * w_x[None, :]).astype(np.uint8)
    return Image.alpha_composite(base, Image.fromarray(arr, "RGBA"))


def extract_shared_border(
    rings_a: list[np.ndarray], rings_b: list[np.ndarray], tol_deg: float = 0.012
) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    """Find boundary segments of pref A that lie within tol_deg of pref B vertices (Ishikawa-Fukui border)."""
    pts_b = np.vstack(rings_b)
    segs: list[tuple[tuple[float, float], tuple[float, float]]] = []
    tol2 = tol_deg * tol_deg
    for ring in rings_a:
        # Compute min squared distance to pts_b for each vertex
        d2_min = np.min(
            (ring[:, 0:1] - pts_b[None, :, 0]) ** 2 + (ring[:, 1:2] - pts_b[None, :, 1]) ** 2,
            axis=1,
        )
        near = d2_min <= tol2
        for i in range(len(ring) - 1):
            if near[i] and near[i + 1]:
                segs.append(((float(ring[i, 0]), float(ring[i, 1])), (float(ring[i + 1, 0]), float(ring[i + 1, 1]))))
    return segs


class CommonestPlaceNamesOpening:
    def __init__(self) -> None:
        timing_p = HERE / "voice" / "timing.json"
        self.meta = json.loads(timing_p.read_text(encoding="utf-8"))
        self.total = float(self.meta["total"])
        self.cuts = self.meta["cuts"]
        self.lines = self.meta["lines"]
        self.L = {l["key"]: l for l in self.lines}

        print("Loading real ABR data (127,832 places) & prefecture polygons...")
        self.data = load_oaza_data()
        pref_main = load_pref_rings(CACHE / "cpn_pref_main.json")
        pref_hoku = load_pref_rings(CACHE / "cpn_pref_hokuriku.json")

        # GSI hillshade tiles (optional enhancement from repo assets)
        wco_assets = REPO / "projects" / "2026" / "12" / "15" / "white-christmas-odds" / "body" / "assets"
        hill6_p = wco_assets / "gsi_japan_hill_z6.png"
        hill7_p = wco_assets / "gsi_west_hill_z7.png"

        # 1. Nationwide view: Japan archipelago sits cleanly in x=860..1760, y=58..935
        self.v_jp = MapView(W, H, lon_min=111.6, lon_span=39.2, lat_max=46.50, lat0=36.5)
        hill_jp = sample_gsi_hillshade(self.v_jp, hill6_p)
        self.jp_dark = rasterize_prefs(
            self.v_jp, pref_main, EIGENGRAU, LAND_DARK, LAND_EDGE,
            hillshade=hill_jp, hill_strength=0.35, grid_alpha=18,
        )
        # Cut 2 cool copy paper base (shifted slightly right for wider left dossier)
        self.v_paper = MapView(W, H, lon_min=109.2, lon_span=40.8, lat_max=46.55, lat0=36.5)
        self.jp_paper = rasterize_prefs(
            self.v_paper, pref_main, COOL_PAPER, PAPER_LAND, PAPER_EDGE,
            hillshade=None, grid_alpha=14,
        )

        # 2. Hokuriku zoom view (Ishikawa 17 & Fukui 18)
        self.v_hoku = MapView(W, H, lon_min=132.15, lon_span=6.55, lat_max=37.72, lat0=36.4)
        hill_hoku = sample_gsi_hillshade(self.v_hoku, hill7_p)
        self.hoku_dark = rasterize_prefs(
            self.v_hoku,
            pref_hoku,
            EIGENGRAU,
            (34, 34, 42),
            (78, 78, 92),
            overrides={
                "17": (ISHIKAWA_FILL, ROSE_BRIGHT, 4),
                "18": (FUKUI_FILL, BLUE_BRIGHT, 4),
            },
            hillshade=hill_hoku,
            hill_strength=0.40,
            grid_alpha=16,
        )
        rings_17 = next(r for c, r in pref_hoku if c == "17")
        rings_18 = next(r for c, r in pref_hoku if c == "18")
        self.border_17_18 = extract_shared_border(rings_17, rings_18, tol_deg=0.015)

        # Subset masks from real ABR data
        names = self.data["name"]
        kanas = self.data["kana"]
        prefs = self.data["pref"]
        lats = self.data["lat"]
        lons = self.data["lon"]

        is_top1 = np.array([n == "本町" for n in names])
        is_machi_sfx = np.array([n.endswith("町") and len(n) > 1 for n in names])
        is_machi_ma = is_machi_sfx & np.array([k.endswith("マチ") for k in kanas])
        is_machi_ch = is_machi_sfx & np.array([k.endswith("チヨウ") for k in kanas])
        is_sawa = np.array([n.endswith("沢") or n.endswith("澤") for n in names])
        is_tani = np.array([n.endswith("谷") for n in names])
        is_shinden = np.array([n.endswith("新田") for n in names])
        is_ishikawa = np.array([p == "石川県" for p in prefs])
        is_fukui = np.array([p == "福井県" for p in prefs])

        print(
            f"Verified real counts: total={len(names):,}, top1={is_top1.sum()}, "
            f"machi_ma={is_machi_ma.sum():,}, machi_ch={is_machi_ch.sum():,}, "
            f"sawa={is_sawa.sum():,}, tani={is_tani.sum():,}, shinden={is_shinden.sum():,}"
        )

        # Pre-bake real-data point layers
        self.layer_all_dust = splat_points(
            self.v_jp, lats, lons, (164, 168, 182), radius=1.0, point_alpha=0.32
        )
        self.layer_top1_dark = splat_points(
            self.v_jp, lats[is_top1], lons[is_top1], ANOMALY_RED,
            radius=4.8, glow_radius=7.5, glow_alpha=0.55,
            core_color=ROSE_CORE, core_radius=2.0, point_alpha=0.96,
        )
        self.layer_top1_paper = splat_points(
            self.v_paper, lats[is_top1], lons[is_top1], ANOMALY_RED,
            radius=4.2, glow_radius=2.5, glow_alpha=0.28,
            core_color=(255, 238, 238), core_radius=1.4, point_alpha=0.92,
        )

        # Cut 3 Hokuriku layers (all regional + Ishikawa red + Fukui blue)
        self.layer_hoku_ma_all = splat_points(
            self.v_hoku, lats[is_machi_ma], lons[is_machi_ma], ROSE_BRIGHT,
            radius=4.4, glow_radius=6.0, glow_alpha=0.38,
            core_color=ROSE_CORE, core_radius=1.6, point_alpha=0.92,
        )
        self.layer_hoku_ch_all = splat_points(
            self.v_hoku, lats[is_machi_ch], lons[is_machi_ch], BLUE_BRIGHT,
            radius=4.4, glow_radius=6.0, glow_alpha=0.38,
            core_color=BLUE_CORE, core_radius=1.6, point_alpha=0.92,
        )
        self.layer_hoku_ishi = splat_points(
            self.v_hoku, lats[is_machi_ma & is_ishikawa], lons[is_machi_ma & is_ishikawa], ROSE_BRIGHT,
            radius=4.8, glow_radius=7.0, glow_alpha=0.45,
            core_color=ROSE_CORE, core_radius=1.8, point_alpha=0.95,
        )
        self.layer_hoku_fukui = splat_points(
            self.v_hoku, lats[is_machi_ch & is_fukui], lons[is_machi_ch & is_fukui], BLUE_BRIGHT,
            radius=4.8, glow_radius=7.0, glow_alpha=0.45,
            core_color=BLUE_CORE, core_radius=1.8, point_alpha=0.95,
        )

        # Cut 4 East-West split layers
        self.layer_sawa = splat_points(
            self.v_jp, lats[is_sawa], lons[is_sawa], ROSE_BRIGHT,
            radius=2.8, glow_radius=4.5, glow_alpha=0.35, point_alpha=0.90,
        )
        self.layer_tani = splat_points(
            self.v_jp, lats[is_tani], lons[is_tani], BLUE_BRIGHT,
            radius=2.8, glow_radius=4.5, glow_alpha=0.35, point_alpha=0.90,
        )
        self.layer_shinden = splat_points(
            self.v_jp, lats[is_shinden], lons[is_shinden], EMERALD,
            radius=3.5, glow_radius=6.5, glow_alpha=0.48,
            core_color=EMERALD_CORE, core_radius=1.4, point_alpha=0.95,
        )

        # Cut 5 national Machi vs Cho mosaic
        self.layer_jp_machi_ch = splat_points(
            self.v_jp, lats[is_machi_ch], lons[is_machi_ch], BLUE_BRIGHT,
            radius=2.0, glow_radius=2.5, glow_alpha=0.22, point_alpha=0.80,
        )
        self.layer_jp_machi_ma = splat_points(
            self.v_jp, lats[is_machi_ma], lons[is_machi_ma], ROSE_BRIGHT,
            radius=2.0, glow_radius=2.5, glow_alpha=0.22, point_alpha=0.86,
        )

        # Pre-render Hokuriku glowing Ishikawa-Fukui shared border layer
        self.layer_hoku_border = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd_glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dg = ImageDraw.Draw(bd_glow)
        dc = ImageDraw.Draw(self.layer_hoku_border)
        for (lon0, lat0), (lon1, lat1) in self.border_17_18:
            x0, y0 = (float(v) for v in self.v_hoku.xy(lat0, lon0))
            x1, y1 = (float(v) for v in self.v_hoku.xy(lat1, lon1))
            dg.line([(x0, y0), (x1, y1)], fill=(255, 255, 255, 230), width=12)
            dc.line([(x0, y0), (x1, y1)], fill=(255, 255, 255, 255), width=4)
        bd_glow = bd_glow.filter(ImageFilter.GaussianBlur(7))
        self.layer_hoku_border = Image.alpha_composite(bd_glow, self.layer_hoku_border)

        # Pre-build Cut 5 base with national Machi/Cho baked in for smooth zoom
        c5_base = self.jp_dark.convert("RGBA")
        c5_base = Image.alpha_composite(c5_base, self.layer_jp_machi_ch)
        c5_base = Image.alpha_composite(c5_base, self.layer_jp_machi_ma)
        self.jp_machi_mosaic = c5_base.convert("RGB")

        # Pre-build left scrims for dark cuts
        scrim = np.zeros((H, W, 4), dtype=np.uint8)
        for x in range(0, 860):
            a = int(205 * (1.0 - x / 860.0) ** 1.35)
            scrim[:, x, 0:3] = EIGENGRAU
            scrim[:, x, 3] = a
        self.left_scrim = Image.fromarray(scrim, "RGBA")

    def at(self, key: str, kana_prefix: str | None = None) -> float:
        line = self.L[key]
        if kana_prefix is None:
            return float(line["start"])
        for k, dt in line["phrases"]:
            if k.startswith(kana_prefix):
                return float(line["start"]) + float(dt)
        return float(line["start"])

    def draw_viewfinder(self, d: ImageDraw.ImageDraw, t: float, light_bg: bool = False) -> None:
        c = (96, 96, 106, 120) if light_bg else (164, 166, 180, 105)
        pad, clen = 34, 26
        for x0, y0, dx, dy in [
            (pad, pad, 1, 1),
            (W - pad, pad, -1, 1),
            (pad, H - 56, 1, -1),
            (W - pad, H - 56, -1, -1),
        ]:
            d.line([(x0, y0), (x0 + dx * clen, y0)], fill=c, width=2)
            d.line([(x0, y0), (x0, y0 + dy * clen)], fill=c, width=2)

        a = ramp(t, 0.12, 0.30)
        if a > 0.01:
            pulse = 0.55 + 0.45 * math.sin(t * 3.8)
            d.ellipse([54, 49, 68, 63], fill=ANOMALY_RED + (int(255 * a * pulse),))
            txt_c = INK_DARK if light_bg else (206, 208, 218)
            st = 0 if light_bg else 2
            draw_text(
                d, (80, 44), "TOPONYM-127K  //  全国大字・町名 観測記録",
                21, kind="sans_b", fill=txt_c, alpha=a * 0.92, stroke=st,
            )

    # ------------------------------------------------------------------
    # Cut 1: 異変の提示・全国 127,832 件スキャン → 1 位地名 303 点の赤い点群
    # ------------------------------------------------------------------
    def render_cut1(self, t: float, a: float, b: float) -> Image.Image:
        t_an = self.L["anomaly"]["start"]
        t_ihen = self.at("anomaly", "イヘン")
        t_td = self.L["top_dots"]["start"]
        t_same = self.at("top_dots", "マッタク")

        im = self.jp_dark.convert("RGBA")

        # All 127,832 oaza dust sweeps north-to-south during first 4.2s
        dust_y = -60.0 + (H + 160.0) * ease((t - 0.25) / 4.2)
        im = composite_sweep_y(im, self.layer_all_dust, dust_y, feather=110.0, alpha=0.95)

        # #1 place name (303 real points) ignites north-to-south on "まったく同じ地名が"
        if t >= t_same - 0.15:
            top_u = ease((t - (t_same - 0.15)) / 2.25)
            top_y = -60.0 + (H + 160.0) * top_u
            im = composite_sweep_y(im, self.layer_top1_dark, top_y, feather=120.0, alpha=1.0)

        im = Image.alpha_composite(im, self.left_scrim)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        # Horizontal scanline while dust is scanning
        if 0.25 < t < 4.55:
            scan_u = ease((t - 0.25) / 4.2)
            sy = int(40 + (H - 120) * scan_u)
            sa = math.sin(math.pi * scan_u)
            d.line([(820, sy), (1840, sy)], fill=(245, 247, 250, int(115 * sa)), width=2)

        # Top-right subtle legend pill
        la = ramp(t, t_same - 0.1, 0.35)
        if la > 0.01:
            px0, py0, pw, ph = W - 468, 44, 414, 62
            d.rounded_rectangle(
                [px0, py0, px0 + pw, py0 + ph], radius=10,
                fill=CARD_DARK + (int(228 * la),), outline=ROSE_BRIGHT + (int(235 * la),), width=2,
            )
            d.ellipse([px0 + 22, py0 + 22, px0 + 40, py0 + 40], fill=ROSE_BRIGHT + (int(255 * la),))
            draw_text(d, (px0 + 54, py0 + ph / 2), "全国1位の地名（正体非公開）", 23, kind="sans_b", fill=PURE_WHITE, anchor="lm", alpha=la)

        # Left editorial header
        ha = 0.85 + 0.15 * ramp(t, 0.0, 0.28)
        draw_text(d, (64, 126), "デジタル庁 公式住所データ", 28, kind="sans_b", fill=BLUE_BRIGHT, alpha=ha, stroke=3)
        draw_text(d, (64, 174), "日本の地図", 88, kind="serif_b", fill=PURE_WHITE, alpha=ha, stroke=6)

        # 「異変」 crimson stamp pops on "イヘンガ"
        if t >= t_ihen - 0.05:
            ia = ramp(t, t_ihen - 0.05, 0.16)
            kp = pop(t, t_ihen)
            bw, bh = int(192 * kp), int(88 * kp)
            cx, cy = 540 + 96, 178 + 44
            d.rectangle(
                [cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2],
                fill=CRIMSON_DARK + (int(240 * ia),),
                outline=ROSE_BRIGHT + (int(245 * ia),),
                width=3,
            )
            draw_text(d, (cx, cy), "異 変", int(52 * kp), kind="serif_b", fill=PURE_WHITE, anchor="mm", alpha=ia)

        # Counter: 0 -> 127,832
        ca = ramp(t, t_td - 0.05, 0.30)
        if ca > 0.01:
            cu = ease_out((t - t_td) / 2.65)
            n_val = int(round(127832 * cu))
            d.line([(64, 304), (690, 304)], fill=CARD_BORDER + (int(180 * ca),), width=2)
            draw_text(d, (64, 326), "全国の大字・町名（全件集計）", 26, kind="sans_b", fill=SILVER, alpha=ca, stroke=3)
            draw_text(d, (64, 366), f"{n_val:,}", 94, kind="sans_k", fill=PURE_WHITE, alpha=ca, stroke=6)
            w_n = get_font("sans_k", 94).getlength(f"{n_val:,}")
            draw_text(d, (64 + w_n + 14, 418), "件", 40, kind="sans_b", fill=SILVER, alpha=ca, stroke=4)

        # Redacted #1 box pops on "まったく同じ地名が"
        if t >= t_same - 0.08:
            ra = ramp(t, t_same - 0.08, 0.24)
            kr = pop(t, t_same)
            rx0, ry0, rw, rh = 64, 514, 646, 232
            d.rounded_rectangle(
                [rx0, ry0, rx0 + rw, ry0 + rh], radius=12,
                fill=CARD_DARK + (int(238 * ra),), outline=ROSE_BRIGHT + (int(240 * ra),), width=3,
            )
            draw_text(d, (rx0 + 28, ry0 + 24), "日本でいちばん多い地名", 30, kind="sans_b", fill=ROSE_CORE, alpha=ra)
            bw2, bh2 = int(336 * kr), 86
            cx_box = rx0 + rw / 2
            bx0, by0 = cx_box - bw2 / 2, ry0 + 78
            d.rectangle([bx0, by0, bx0 + bw2, by0 + bh2], fill=ANOMALY_RED + (int(248 * ra),))
            draw_text(d, (cx_box, by0 + bh2 / 2), "？ ？", int(58 * kr), kind="sans_k", fill=PURE_WHITE, anchor="mm", alpha=ra)
            draw_text(d, (bx0 - 16, by0 + bh2 / 2), "「", 78, kind="serif_b", fill=PURE_WHITE, anchor="rm", alpha=ra)
            draw_text(d, (bx0 + bw2 + 16, by0 + bh2 / 2), "」", 78, kind="serif_b", fill=PURE_WHITE, anchor="lm", alpha=ra)
            draw_text(d, (rx0 + 28, ry0 + 186), "北海道から九州まで埋め尽くす正体とは", 24, kind="sans_b", fill=SILVER, alpha=ra)

        im.alpha_composite(ov)
        return im

    # ------------------------------------------------------------------
    # Cut 2: 公的調査票 — 俗説「中村」「山田」打ち消し × 上位 11 位自然地形ゼロ
    # ------------------------------------------------------------------
    def render_cut2(self, t: float, a: float, b: float) -> Image.Image:
        t_naka = self.at("myth_break", "ナカムラ")
        t_yama = self.at("myth_break", "ヤマダ")
        t_top11 = self.at("myth_break", "ジョオイ")

        im = self.jp_paper.convert("RGBA")
        # Crisp crimson pins on cool copy paper
        pin_a = ramp(t, a + 0.15, 0.45)
        im = composite_alpha(im, self.layer_top1_paper, pin_a)

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        # Archival outer frame
        d.rectangle([22, 22, W - 22, H - 44], outline=(162, 162, 156, 175), width=2)

        ha = ramp(t, a + 0.08, 0.28)
        draw_text(d, (64, 108), "全国大字・町名 集計調査票  [N=127,832]", 26, kind="serif_b", fill=INK_MUTED, alpha=ha)
        d.line([(64, 150), (770, 150)], fill=INK_DARK + (int(210 * ha),), width=2)
        draw_text(d, (64, 172), "日本一多い地名", 82, kind="serif_b", fill=INK_DARK, alpha=ha)

        # #1 Redacted bar (always visible in dossier)
        rx0, ry0, rw, rh = 64, 294, 706, 134
        d.rectangle([rx0, ry0, rx0 + rw, ry0 + rh], fill=PAPER_CARD + (int(248 * ha),), outline=INK_DARK + (int(240 * ha),), width=4)
        draw_text(d, (rx0 + 32, ry0 + rh / 2), "1位", 66, kind="serif_b", fill=ANOMALY_RED, anchor="lm", alpha=ha)
        d.rectangle([rx0 + 188, ry0 + 22, rx0 + rw - 28, ry0 + rh - 22], fill=INK_DARK + (int(255 * ha),))
        draw_text(d, (rx0 + 188 + (rw - 216) / 2, ry0 + rh / 2), "非 公 開", 54, kind="sans_k", fill=COOL_PAPER, anchor="mm", alpha=ha)

        # Myth 1: 「中村」
        na = ramp(t, t_naka - 0.15, 0.22)
        if na > 0.01:
            yy = 472
            draw_text(d, (80, yy), "「中村」", 68, kind="serif_b", fill=(72, 72, 82), alpha=na)
            slash_u = ease((t - (t_naka + 0.18)) / 0.24)
            if slash_u > 0.01:
                x_end = 74 + (390 - 74) * slash_u
                d.line([(74, yy + 35), (x_end, yy + 35)], fill=ANOMALY_RED + (int(245 * na),), width=10)
            if t >= t_naka + 0.35:
                sa = ramp(t, t_naka + 0.35, 0.16)
                draw_text(d, (416, yy + 10), "× 違った", int(50 * pop(t, t_naka + 0.35)), kind="sans_k", fill=ANOMALY_RED, alpha=sa)

        # Myth 2: 「山田」
        ya = ramp(t, t_yama - 0.15, 0.22)
        if ya > 0.01:
            yy = 574
            draw_text(d, (80, yy), "「山田」", 68, kind="serif_b", fill=(72, 72, 82), alpha=ya)
            slash_u = ease((t - (t_yama + 0.18)) / 0.24)
            if slash_u > 0.01:
                x_end = 74 + (390 - 74) * slash_u
                d.line([(74, yy + 35), (x_end, yy + 35)], fill=ANOMALY_RED + (int(245 * ya),), width=10)
            if t >= t_yama + 0.35:
                sa = ramp(t, t_yama + 0.35, 0.16)
                draw_text(d, (416, yy + 10), "× 違った", int(50 * pop(t, t_yama + 0.35)), kind="sans_k", fill=ANOMALY_RED, alpha=sa)

        # Bottom kicker bar: 上位11位に、山も川も入っていない
        if t >= t_top11 - 0.12:
            ka = ramp(t, t_top11 - 0.12, 0.24)
            kx0, ky0, kw, kh = 64, 706, 706, 136
            d.rectangle([kx0, ky0, kx0 + kw, ky0 + kh], fill=INK_DARK + (int(250 * ka),))
            d.rectangle([kx0, ky0, kx0 + 12, ky0 + kh], fill=ANOMALY_RED + (int(255 * ka),))
            draw_text(d, (kx0 + 36, ky0 + 24), "上位11位に、山も川も入っていない", 38, kind="sans_k", fill=PURE_WHITE, alpha=ka)
            draw_text(d, (kx0 + 36, ky0 + 82), "自然地形ではない意外な共通点とは？", 25, kind="sans_b", fill=ROSE_CORE, alpha=ka)

        im.alpha_composite(ov)
        return im

    # ------------------------------------------------------------------
    # Cut 3: 北陸ズーム — 石川「マチ」vs 福井「チョウ」県境で真っ二つ
    # ------------------------------------------------------------------
    def render_cut3(self, t: float, a: float, b: float) -> Image.Image:
        t_ishi = self.at("hokuriku", "イシカワ")
        t_fuku = self.at("hokuriku", "フクイ")
        t_flip = self.at("hokuriku", "トケンザカイ")

        u = (t - a) / max(b - a, 1e-6)
        z = 1.0 + 0.065 * ease(u)

        # Build composite Hokuriku map before applying subtle smooth zoom
        m = self.hoku_dark.convert("RGBA")
        # Soft regional context dots fade in gently after Ishikawa/Fukui
        ctx_a = ramp(t, t_fuku + 0.45, 0.65) * 0.42
        m = composite_alpha(m, self.layer_hoku_ma_all, ctx_a)
        m = composite_alpha(m, self.layer_hoku_ch_all, ctx_a)

        # Ishikawa (red) bursts on "石川はマチ"
        ishi_a = ramp(t, t_ishi - 0.12, 0.35)
        m = composite_alpha(m, self.layer_hoku_ishi, ishi_a)

        # Fukui (blue) bursts on "隣の福井はチョウ"
        fuku_a = ramp(t, t_fuku - 0.12, 0.35)
        m = composite_alpha(m, self.layer_hoku_fukui, fuku_a)

        # Glowing white Ishikawa-Fukui shared border pulses on "県境で反転"
        if t >= t_flip - 0.25:
            ba = ramp(t, t_flip - 0.25, 0.30) * (0.78 + 0.22 * math.sin((t - t_flip) * 8.0))
            m = composite_alpha(m, self.layer_hoku_border, ba)

        # Subtle camera push centered around Ishikawa-Fukui border (cx=0.64, cy=0.50)
        zoomed = zoom_pan(m.convert("RGB"), z, cx_norm=0.64, cy_norm=0.50).convert("RGBA")
        im = Image.alpha_composite(zoomed, self.left_scrim)

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        # Helper to transform Hokuriku coordinates under the same zoom_pan
        vw, vh = W / z, H / z
        x0_z = max(0.0, min(W - vw, W * 0.64 - vw / 2.0))
        y0_z = max(0.0, min(H - vh, H * 0.50 - vh / 2.0))

        def P(lat: float, lon: float) -> tuple[float, float]:
            px, py = (float(v) for v in self.v_hoku.xy(lat, lon))
            return (px - x0_z) * W / vw, (py - y0_z) * H / vh

        # Top-right legend pill
        la = ramp(t, a + 0.15, 0.30)
        if la > 0.01:
            px0, py0, pw, ph = W - 500, 44, 446, 62
            d.rounded_rectangle(
                [px0, py0, px0 + pw, py0 + ph], radius=10,
                fill=CARD_DARK + (int(228 * la),), outline=CARD_BORDER + (int(220 * la),), width=2,
            )
            draw_text(d, (px0 + 22, py0 + ph / 2), "「〜町」の読み：", 22, kind="sans_b", fill=SILVER, anchor="lm", alpha=la)
            d.ellipse([px0 + 202, py0 + 22, px0 + 220, py0 + 40], fill=ROSE_BRIGHT + (int(255 * la),))
            draw_text(d, (px0 + 228, py0 + ph / 2), "マチ", 23, kind="sans_b", fill=ROSE_BRIGHT, anchor="lm", alpha=la)
            d.ellipse([px0 + 304, py0 + 22, px0 + 322, py0 + 40], fill=BLUE_BRIGHT + (int(255 * la),))
            draw_text(d, (px0 + 330, py0 + ph / 2), "チョウ", 23, kind="sans_b", fill=BLUE_BRIGHT, anchor="lm", alpha=la)

        # Left editorial headline
        ha = ramp(t, a + 0.10, 0.30)
        draw_text(d, (64, 126), "「〜町」の読み方を地図に塗ると", 28, kind="sans_b", fill=SILVER, alpha=ha, stroke=3)
        draw_text(d, (64, 178), "県境で", 96, kind="serif_b", fill=PURE_WHITE, alpha=ha, stroke=7)
        draw_text(d, (64, 294), "真っ二つ", 104, kind="serif_b", fill=ROSE_BRIGHT, alpha=ha, stroke=7)

        # Ishikawa badge + pointer to Kanazawa/Kaga
        if ishi_a > 0.01:
            ix, iy = P(36.60, 136.66)
            bx0, by0, bw, bh = 1524, 240, 326, 152
            d.line([(ix + 10, iy), (bx0, by0 + bh / 2)], fill=ROSE_BRIGHT + (int(215 * ishi_a),), width=3)
            d.ellipse([ix - 7, iy - 7, ix + 7, iy + 7], fill=ROSE_BRIGHT + (int(255 * ishi_a),), outline=PURE_WHITE + (int(255 * ishi_a),), width=2)
            d.rounded_rectangle(
                [bx0, by0, bx0 + bw, by0 + bh], radius=12,
                fill=CARD_DARK + (int(238 * ishi_a),), outline=ROSE_BRIGHT + (int(245 * ishi_a),), width=4,
            )
            draw_text(d, (bx0 + 28, by0 + 22), "石川県 ＝", 34, kind="sans_b", fill=ROSE_CORE, alpha=ishi_a)
            draw_text(d, (bx0 + 28, by0 + 70), "マチ", int(62 * pop(t, t_ishi)), kind="sans_k", fill=ROSE_BRIGHT, alpha=ishi_a)

        # Fukui badge + pointer to Fukui city
        if fuku_a > 0.01:
            fx, fy = P(36.04, 136.22)
            bx0, by0, bw, bh = 1490, 620, 360, 152
            d.line([(fx + 10, fy), (bx0, by0 + bh / 2)], fill=BLUE_BRIGHT + (int(215 * fuku_a),), width=3)
            d.ellipse([fx - 7, fy - 7, fx + 7, fy + 7], fill=BLUE_BRIGHT + (int(255 * fuku_a),), outline=PURE_WHITE + (int(255 * fuku_a),), width=2)
            d.rounded_rectangle(
                [bx0, by0, bx0 + bw, by0 + bh], radius=12,
                fill=CARD_DARK + (int(238 * fuku_a),), outline=BLUE_BRIGHT + (int(245 * fuku_a),), width=4,
            )
            draw_text(d, (bx0 + 28, by0 + 22), "福井県 ＝", 34, kind="sans_b", fill=BLUE_CORE, alpha=fuku_a)
            draw_text(d, (bx0 + 28, by0 + 70), "チョウ", int(62 * pop(t, t_fuku)), kind="sans_k", fill=BLUE_BRIGHT, alpha=fuku_a)

        # Border flip callout
        if t >= t_flip - 0.15:
            fa = ramp(t, t_flip - 0.15, 0.25)
            d.line([(64, 448), (640, 448)], fill=ANOMALY_RED + (int(210 * fa),), width=3)
            draw_text(d, (64, 476), "なぜこの県境で", 46, kind="serif_b", fill=PURE_WHITE, alpha=fa, stroke=5)
            draw_text(d, (64, 540), "完全に反転するのか？", 54, kind="serif_b", fill=PURE_WHITE, alpha=fa, stroke=5)
            # Crisp "県境で反転" pill offset into open Sea of Japan with leader to glowing border
            bx_m, by_m = P(36.29, 136.32)
            px_c, py_c = bx_m - 196, by_m - 48
            d.line([(px_c + 80, py_c + 12), (bx_m, by_m)], fill=PURE_WHITE + (int(235 * fa),), width=3)
            d.ellipse([bx_m - 6, by_m - 6, bx_m + 6, by_m + 6], fill=PURE_WHITE + (int(255 * fa),), outline=EIGENGRAU + (int(240 * fa),), width=2)
            d.rounded_rectangle(
                [px_c - 82, py_c - 26, px_c + 82, py_c + 26], radius=8,
                fill=PURE_WHITE + (int(244 * fa),), outline=EIGENGRAU + (int(240 * fa),), width=2,
            )
            draw_text(d, (px_c, py_c), "県境で反転", 24, kind="sans_k", fill=EIGENGRAU, anchor="mm", alpha=fa)

        im.alpha_composite(ov)
        return im

    # ------------------------------------------------------------------
    # Cut 4: 東の「沢」vs 西の「谷」→ 縦スキャンラインで「〜新田」の東偏りへ
    # ------------------------------------------------------------------
    def render_cut4(self, t: float, a: float, b: float) -> Image.Image:
        t_sawa = self.at("sawa_tani", "ヒガシ")
        t_tani = self.at("sawa_tani", "ニシ")
        t_shin = self.L["shinden"]["start"]
        t_vanish = self.at("shinden", "ニシニホン")

        wipe_start, wipe_dur = t_shin - 0.10, 1.85
        wu = ease((t - wipe_start) / wipe_dur)
        scan_x = int(800 + (1860 - 800) * wu)

        im = self.jp_dark.convert("RGBA")
        # Faint dust base stays softly behind Shinden
        im = composite_alpha(im, self.layer_all_dust, 0.35 + 0.45 * wu)

        # Phase A: Sawa (red) & Tani (blue), wiped away as scanline sweeps left-to-right
        sawa_a = ramp(t, t_sawa, 0.40)
        tani_a = ramp(t, t_tani - 0.08, 0.40)
        if wu < 1.0:
            if wu <= 0.0:
                im = composite_alpha(im, self.layer_sawa, sawa_a)
                im = composite_alpha(im, self.layer_tani, tani_a)
            else:
                im = composite_sweep_x(im, self.layer_sawa, scan_x, feather=50.0, alpha=sawa_a, invert=True)
                im = composite_sweep_x(im, self.layer_tani, scan_x, feather=50.0, alpha=tani_a, invert=True)

        # Phase B: Shinden (emerald) revealed behind the scanline
        if wu > 0.0:
            im = composite_sweep_x(im, self.layer_shinden, scan_x, feather=55.0, alpha=1.0, invert=False)

        im = Image.alpha_composite(im, self.left_scrim)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        # Glowing emerald scanline beam during transition
        if 0.0 < wu < 1.0:
            beam_a = math.sin(math.pi * wu)
            for dx, wa in [(-18, 22), (-8, 56), (0, 235), (8, 56), (18, 22)]:
                xx = scan_x + dx
                if 0 <= xx < W:
                    d.line([(xx, 72), (xx, H - 64)], fill=EMERALD + (int(wa * beam_a),), width=3)

        # Phase A typography (fades out cleanly as Shinden starts)
        pa = 1.0 - ramp(t, t_shin - 0.25, 0.32)
        if pa > 0.01:
            sa_t = ramp(t, t_sawa, 0.30) * pa
            draw_text(d, (64, 150), "東は", 76, kind="serif_b", fill=PURE_WHITE, alpha=sa_t, stroke=6)
            draw_text(d, (230, 126), "「沢」", 116, kind="serif_b", fill=ROSE_BRIGHT, alpha=sa_t, stroke=7)

            ta_t = ramp(t, t_tani - 0.05, 0.30) * pa
            draw_text(d, (64, 304), "西は", 76, kind="serif_b", fill=PURE_WHITE, alpha=ta_t, stroke=6)
            draw_text(d, (230, 280), "「谷」", 116, kind="serif_b", fill=BLUE_BRIGHT, alpha=ta_t, stroke=7)

            if ta_t > 0.01:
                d.line([(64, 466), (620, 466)], fill=CARD_BORDER + (int(200 * ta_t),), width=2)
                draw_text(d, (64, 496), "日本列島を二分する", 44, kind="sans_b", fill=SILVER, alpha=ta_t, stroke=4)
                draw_text(d, (64, 558), "地名の東西境界", 58, kind="serif_b", fill=PURE_WHITE, alpha=ta_t, stroke=5)

            # Top-right legend
            px0, py0, pw, ph = W - 436, 44, 382, 62
            d.rounded_rectangle(
                [px0, py0, px0 + pw, py0 + ph], radius=10,
                fill=CARD_DARK + (int(228 * pa),), outline=CARD_BORDER + (int(220 * pa),), width=2,
            )
            d.ellipse([px0 + 26, py0 + 22, px0 + 44, py0 + 40], fill=ROSE_BRIGHT + (int(255 * pa),))
            draw_text(d, (px0 + 54, py0 + ph / 2), "〜沢・澤", 24, kind="sans_b", fill=ROSE_BRIGHT, anchor="lm", alpha=pa)
            d.ellipse([px0 + 210, py0 + 22, px0 + 228, py0 + 40], fill=BLUE_BRIGHT + (int(255 * pa),))
            draw_text(d, (px0 + 238, py0 + ph / 2), "〜谷", 24, kind="sans_b", fill=BLUE_BRIGHT, anchor="lm", alpha=pa)

        # Phase B typography (Shinden east concentration)
        pb = ramp(t, t_shin - 0.05, 0.35)
        if pb > 0.01:
            d.rounded_rectangle(
                [64, 134, 514, 192], radius=8,
                fill=EMERALD_DARK + (int(238 * pb),), outline=EMERALD + (int(240 * pb),), width=2,
            )
            draw_text(d, (88, 163), "全国 1,103 か所「〜新田」の分布", 26, kind="sans_b", fill=EMERALD_CORE, anchor="lm", alpha=pb)

            draw_text(d, (64, 224), "「〜新田」は", 64, kind="serif_b", fill=PURE_WHITE, alpha=pb, stroke=6)
            va = ramp(t, t_vanish - 0.15, 0.28) * pb
            if va > 0.01:
                kp = pop(t, t_vanish)
                draw_text(d, (64, 314), "西日本に", 92, kind="serif_b", fill=PURE_WHITE, alpha=va, stroke=7)
                draw_text(d, (64, 424), "ほぼ無い！？", int(96 * kp), kind="serif_b", fill=EMERALD, alpha=va, stroke=7)
                d.line([(64, 566), (620, 566)], fill=EMERALD + (int(180 * va),), width=2)
                draw_text(d, (64, 594), "なぜ東日本だけに集中したのか", 34, kind="sans_b", fill=SILVER, alpha=va, stroke=4)

            # Top-right legend
            px0, py0, pw, ph = W - 472, 44, 418, 62
            d.rounded_rectangle(
                [px0, py0, px0 + pw, py0 + ph], radius=10,
                fill=EMERALD_DARK + (int(232 * pb),), outline=EMERALD + (int(235 * pb),), width=2,
            )
            d.ellipse([px0 + 24, py0 + 22, px0 + 42, py0 + 40], fill=EMERALD + (int(255 * pb),))
            draw_text(d, (px0 + 56, py0 + ph / 2), "「〜新田」で終わる地名", 24, kind="sans_b", fill=EMERALD_CORE, anchor="lm", alpha=pb)

        im.alpha_composite(ov)
        return im

    # ------------------------------------------------------------------
    # Cut 5: 問いの収束（日本一は？／あなたの町はマチかチョウか）＆シリーズ印
    # ------------------------------------------------------------------
    def render_cut5(self, t: float, a: float, b: float) -> Image.Image:
        t_pr = self.L["promise"]["start"]
        t_your = self.at("promise", "アナタノ")
        t_seal = self.at("promise", "ゼンコク")

        u = (t - a) / max(b - a, 1e-6)
        z = 1.0 + 0.065 * ease(u)
        base = zoom_pan(self.jp_machi_mosaic, z, cx_norm=0.58, cy_norm=0.50).convert("RGBA")
        im = Image.alpha_composite(base, self.left_scrim)

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        # Top-right legend for national Machi vs Cho map
        la = ramp(t, a + 0.15, 0.30)
        if la > 0.01:
            px0, py0, pw, ph = W - 524, 44, 470, 62
            d.rounded_rectangle(
                [px0, py0, px0 + pw, py0 + ph], radius=10,
                fill=CARD_DARK + (int(228 * la),), outline=CARD_BORDER + (int(220 * la),), width=2,
            )
            draw_text(d, (px0 + 22, py0 + ph / 2), "全国の「〜町」：", 22, kind="sans_b", fill=SILVER, anchor="lm", alpha=la)
            d.ellipse([px0 + 216, py0 + 22, px0 + 234, py0 + 40], fill=ROSE_BRIGHT + (int(255 * la),))
            draw_text(d, (px0 + 242, py0 + ph / 2), "マチ", 23, kind="sans_b", fill=ROSE_BRIGHT, anchor="lm", alpha=la)
            d.ellipse([px0 + 318, py0 + 22, px0 + 336, py0 + 40], fill=BLUE_BRIGHT + (int(255 * la),))
            draw_text(d, (px0 + 344, py0 + ph / 2), "チョウ", 23, kind="sans_b", fill=BLUE_BRIGHT, anchor="lm", alpha=la)

        # Question 1: 日本一多い地名は「？？」
        q1a = ramp(t, t_pr - 0.10, 0.30)
        draw_text(d, (64, 134), "日本一多い地名は", 58, kind="serif_b", fill=PURE_WHITE, alpha=q1a, stroke=6)
        w1 = get_font("serif_b", 58).getlength("日本一多い地名は")
        draw_text(d, (64 + w1 + 10, 122), "「？？」", 72, kind="serif_b", fill=ROSE_BRIGHT, alpha=q1a, stroke=6)

        # Question 2: あなたの町は マチ か チョウ か。
        q2a = ramp(t, t_your - 0.10, 0.30)
        if q2a > 0.01:
            draw_text(d, (64, 246), "あなたの町は、", 44, kind="serif_b", fill=SILVER, alpha=q2a, stroke=5)
            draw_text(d, (64, 314), "マチ", 104, kind="serif_b", fill=ROSE_BRIGHT, alpha=q2a, stroke=7)
            draw_text(d, (286, 360), "か、", 50, kind="serif_b", fill=PURE_WHITE, alpha=q2a, stroke=5)
            draw_text(d, (382, 314), "チョウ", 104, kind="serif_b", fill=BLUE_BRIGHT, alpha=q2a, stroke=7)
            draw_text(d, (702, 360), "か。", 50, kind="serif_b", fill=PURE_WHITE, alpha=q2a, stroke=5)

        # Series seal: 地理異変探索室
        if t >= t_seal - 0.05:
            sa = ramp(t, t_seal - 0.05, 0.24)
            ks = pop(t, t_seal)
            bw, bh = int(596 * ks), int(128 * ks)
            cx, cy = 64 + 298, 514 + 64
            d.rectangle(
                [cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2],
                fill=CRIMSON_DARK + (int(242 * sa),),
                outline=ROSE_BRIGHT + (int(248 * sa),),
                width=4,
            )
            draw_text(d, (cx, cy - 2), "地理異変探索室", int(68 * ks), kind="serif_b", fill=PURE_WHITE, anchor="mm", alpha=sa)
            draw_text(d, (68, 672), "TOPONYM ANOMALY  //  ABR 127,832 PLACES", 24, kind="sans_b", fill=SILVER, alpha=sa, stroke=4)

        im.alpha_composite(ov)
        return im

    def render_cut(self, name: str, t: float) -> Image.Image:
        a, b = self.cuts[name]
        fn = {
            "top_dots": self.render_cut1,
            "myth_dossier": self.render_cut2,
            "hokuriku_border": self.render_cut3,
            "east_west_split": self.render_cut4,
            "promise": self.render_cut5,
        }[name]
        return fn(t, a, b)

    def frame(self, i: int) -> Image.Image:
        t = i / float(FPS)
        names = list(self.cuts.keys())
        cur = next((n for n in names if self.cuts[n][0] <= t < self.cuts[n][1]), names[-1])
        im = self.render_cut(cur, t)

        # 0.28s cross-dissolve between cuts
        idx = names.index(cur)
        t0 = self.cuts[cur][0]
        if idx > 0 and t < t0 + 0.28:
            prev = names[idx - 1]
            im_prev = self.render_cut(prev, self.cuts[prev][1] - 1.0 / FPS)
            im = Image.blend(im_prev, im, ease((t - t0) / 0.28))

        light_bg = (cur == "myth_dossier") and (t >= t0 + 0.14)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_viewfinder(d, t, light_bg=light_bg)

        # Subtitles (single crisp line in dark Eigengrau pill)
        for line in self.lines:
            if line["start"] - 0.04 <= t <= line["start"] + line["dur"] + 0.22:
                s = line["text"]
                size = 42
                tw = get_font("sans_b", size).getlength(s)
                if tw > W - 150:
                    size = int(size * (W - 150) / tw)
                    tw = get_font("sans_b", size).getlength(s)
                cy = 1002
                x0_p, y0_p = W / 2 - tw / 2 - 28, cy - size / 2 - 11
                x1_p, y1_p = W / 2 + tw / 2 + 28, cy + size / 2 + 11
                d.rounded_rectangle(
                    [x0_p, y0_p, x1_p, y1_p], radius=12,
                    fill=EIGENGRAU + (226,), outline=CARD_BORDER + (190,), width=1,
                )
                draw_text(d, (W / 2, cy), s, size, kind="sans_b", fill=PURE_WHITE, anchor="mm", stroke=3)
                break

        # Bottom 30px credit bar
        d.rectangle([0, H - 30, W, H], fill=BG_DEEP + (255,))
        d.line([(0, H - 30), (W, H - 30)], fill=CARD_BORDER + (140,), width=1)
        draw_text(d, (W / 2, H - 15), CREDIT, 15, kind="sans_b", fill=SILVER, anchor="mm")

        im.alpha_composite(ov)
        return im.convert("RGB")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=None, help="N 秒ごとの一覧画像を出力")
    ap.add_argument("--out", type=str, default=None, help="出力ファイルパス")
    args = ap.parse_args()

    op = CommonestPlaceNamesOpening()
    if args.stills:
        ts = np.arange(0.5, op.total, args.stills)
        cols = 4
        rows = math.ceil(len(ts) / cols)
        sheet = Image.new("RGB", (cols * 480, rows * 270), EIGENGRAU)
        for k, t_s in enumerate(ts):
            fr = op.frame(int(round(t_s * FPS))).resize((480, 270), Image.LANCZOS)
            sheet.paste(fr, ((k % cols) * 480, (k // cols) * 270))
        sp = Path(args.out) if args.out else (HERE / "compose-stills.jpg")
        sp.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(sp, quality=90)
        print("STILLS_SAVED:", sp)
        return

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = Path(args.out) if args.out else (OUT_DIR / "opening.mp4")
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    audio_wav = HERE / "audio_master.wav"
    if not audio_wav.exists():
        raise FileNotFoundError(f"Missing mastered audio: {audio_wav} (run narration.py first)")

    ffmpeg = find_ffmpeg()
    n_frames = int(round(op.total * FPS))
    preset = os.environ.get("CPN_X264_PRESET", "medium")
    crf = os.environ.get("CPN_X264_CRF", "18")
    cmd = [
        ffmpeg, "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(audio_wav),
        "-c:v", "libx264", "-preset", preset, "-crf", crf, "-pix_fmt", "yuv420p",
        "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest", str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    for i in range(n_frames):
        proc.stdin.write(op.frame(i).tobytes())
        if (i + 1) % 300 == 0:
            print(f"  encoded {i + 1}/{n_frames} frames...", flush=True)
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed with {proc.returncode}")
    print(f"VIDEO_DONE: {out_mp4} ({op.total:.2f}s, {n_frames} frames)")


if __name__ == "__main__":
    main()
