"""冒頭 47 秒プロトタイプ (1920x1080, 30 fps) 合成スクリプト — shrine-names (地理異変探索室)。

実データ (OpenStreetMap 神社 39,703 社・名称あり 29,277 社 / 文化庁『宗教年鑑 令和7年版』/
神社本庁調査 / 国土地理院タイル seamlessphoto & hillshademap / 都道府県行政界 jp-admin-2026-09 /
埼玉・東京 OSM 河川データ) から 5 カット構成のオープニング動画を合成する。

Usage:
    python3 projects/_ideas/shrine-names/opening/compose.py --stills 2.5
    python3 projects/_ideas/shrine-names/opening/compose.py
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import os
import shutil
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
REPO = PROJ.parents[4]
DATA_CACHE = REPO / "tmp" / ".cache" / "shrine-names"
TILE_CACHE = DATA_CACHE / "gsi"
OUT_DIR = HERE / "candidates"
W, H, FPS = 1920, 1080, 30

# Official geo-video-factory Color Schema (AI mustard & AI navy strictly prohibited; check_video_colors.py = 0)
BG_DARK = (22, 22, 29)           # Eigengrau #16161D
OCEAN_F = np.array([22 / 255.0, 22 / 255.0, 29 / 255.0], np.float32)
CARD_BG = (26, 26, 34)
CARD_BG_ALT = (34, 34, 44)
BORDER_MUTED = (104, 104, 118)
WHITE = (245, 247, 250)          # Pure White #F5F7FA
PAPER_WHITE = (244, 244, 240)    # Cool White Paper #F4F4F0
MUTED = (178, 180, 192)
SOFT_TEXT = (218, 220, 230)

# Lineage & Semantic Palette (distinct, high-contrast, zero mustard, zero navy)
INARI_RED = (217, 20, 30)        # Anomaly Red / Torii Vermilion #D9141E
INARI_BRIGHT = (255, 68, 58)     # Bright Torii Vermilion
INARI_DARK = (138, 16, 24)       # Deep Shrine Lacquer Red
HACHIMAN_BLUE = (36, 118, 255)   # Intellectual Blue
HACHIMAN_LIGHT = (114, 176, 255)
HACHIMAN_DEEP = (28, 72, 168)    # V=168 > 110 (not navy)
TENJIN_CYAN = (16, 192, 232)     # Tenjin Sky Cyan (H=191)
SHINMEI_VIOLET = (168, 88, 248)  # Shinmei Imperial Violet (H=270)
SUWA_GREEN = (24, 184, 126)      # Suwa Forest Emerald (H=158)
KATORI_CORAL = (255, 112, 82)    # Kashima/Katori Vermilion-Coral (H=10.4, safely <32)
MISHIMA_TEAL = (20, 152, 168)    # Mishima Seto Teal (H=186)
HIKAWA_AQUA = (52, 216, 235)     # Hikawa River Aqua (H=186)
HISAIZU_PINK = (244, 108, 172)   # Hisaizu Rose (H=332)
RIVER_CYAN = (132, 208, 240)     # Saitama Rivers (V=240 > 110)
UTAKI_SLATE = (134, 134, 148)    # Okinawa Utaki Neutral Slate

LINEAGE_COLOR: dict[str, tuple[int, int, int]] = {
    "稲荷": INARI_RED,
    "八幡": HACHIMAN_BLUE,
    "天神 (天満)": TENJIN_CYAN,
    "神明 (伊勢)": SHINMEI_VIOLET,
    "諏訪": SUWA_GREEN,
    "鹿島・香取": KATORI_CORAL,
    "三島・大山祇": MISHIMA_TEAL,
    "御嶽": UTAKI_SLATE,
}

# 2026-12-16 運用ルール: VOICEVOX クレジットは画面下バーに載せず credits.txt (概要欄) へ記載
CREDIT = (
    "データ: OpenStreetMap contributors (2026-08, 神社 39,703社) ・ 文化庁『宗教年鑑 令和7年版』 ・ "
    "神社本庁調査 (岡田ほか 2007/矢田 2015)  |  地図: 国土地理院 (地理院タイル)・都道府県行政界データ"
)

CITIES = {
    "札幌": (43.062, 141.354),
    "仙台": (38.268, 140.869),
    "新潟": (37.916, 139.036),
    "東京": (35.689, 139.692),
    "名古屋": (35.181, 136.906),
    "京都": (35.012, 135.768),
    "広島": (34.385, 132.455),
    "福岡": (33.590, 130.402),
}

FONT_CANDIDATES = {
    "serif_b": [
        ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc", 2),
    ],
    "serif_r": [
        ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc", 0),
    ],
    "sans_b": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", 0),
        ("/System/Library/Fonts/Hiragino Sans GB.ttc", 1),
    ],
    "sans_eb": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W8.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", 0),
    ],
    "sans_r": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc", 0),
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
    for cand in [shutil.which("ffmpeg"), "/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg", "/usr/bin/ffmpeg"]:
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


def ramp(t: float, t0: float, dur: float = 0.35) -> float:
    return ease((t - t0) / max(dur, 1e-6))


def pop(t: float, t0: float, dur: float = 0.28) -> float:
    if t < t0:
        return 0.0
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
    fill: tuple[int, int, int] = WHITE,
    anchor: str = "la",
    alpha: float = 1.0,
    stroke: int = 0,
    stroke_col: tuple[int, int, int] = BG_DARK,
) -> None:
    if alpha <= 0.01:
        return
    a = int(round(255 * clamp01(alpha)))
    f = get_font(kind, size)
    d.text(
        xy, s, font=f, fill=fill + (a,), anchor=anchor,
        stroke_width=stroke, stroke_fill=stroke_col + (int(a * 0.92),) if stroke else None,
    )


def draw_dashed_line(d, p0, p1, fill, width=3, dash=14, gap=10):
    x0, y0 = p0
    x1, y1 = p1
    length = math.hypot(x1 - x0, y1 - y0)
    if length < 1:
        return
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    s = 0.0
    while s < length:
        e = min(s + dash, length)
        d.line([(x0 + ux * s, y0 + uy * s), (x0 + ux * e, y0 + uy * e)], fill=fill, width=width)
        s += dash + gap


def draw_target_ring(d, cx, cy, r_base, color, alpha=1.0, pulse_phase=0.0, crosshair=False):
    if alpha <= 0.01:
        return
    a = int(round(255 * clamp01(alpha)))
    pr = r_base * (1.0 + 1.35 * (pulse_phase % 1.0))
    pa = int(round(170 * clamp01(alpha) * (1.0 - (pulse_phase % 1.0))))
    if pa > 4:
        d.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], outline=color + (pa,), width=2)
    d.ellipse([cx - r_base - 2, cy - r_base - 2, cx + r_base + 2, cy + r_base + 2], outline=(0, 0, 0, int(a * 0.8)), width=4)
    d.ellipse([cx - r_base, cy - r_base, cx + r_base, cy + r_base], outline=color + (a,), width=3)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=color + (a,))
    if crosshair:
        c2 = color + (int(a * 0.75),)
        g, ln = r_base + 5, 11
        d.line([(cx - g - ln, cy), (cx - g, cy)], fill=c2, width=2)
        d.line([(cx + g, cy), (cx + g + ln, cy)], fill=c2, width=2)
        d.line([(cx, cy - g - ln), (cx, cy - g)], fill=c2, width=2)
        d.line([(cx, cy + g), (cx, cy + g + ln)], fill=c2, width=2)


class MapView:
    def __init__(self, w: int, h: int, lon_min: float, lon_span: float, lat_max: float, lat0: float = 36.0):
        self.w, self.h = w, h
        self.c = math.cos(math.radians(lat0))
        self.k = w / (lon_span * self.c)
        self.lon_min = lon_min
        self.lat_max = lat_max

    def xy(self, lat, lon):
        return (np.asarray(lon) - self.lon_min) * self.c * self.k, (self.lat_max - np.asarray(lat)) * self.k

    def latlon_grid(self):
        xs = np.arange(self.w, dtype=np.float32) + 0.5
        ys = np.arange(self.h, dtype=np.float32) + 0.5
        return self.lat_max - ys / self.k, self.lon_min + xs / (self.c * self.k)


def fetch_gsi_mosaic(name: str, layer: str, ext: str, z: int, x0: int, y0: int, nx: int, ny: int) -> Path:
    TILE_CACHE.mkdir(parents=True, exist_ok=True)
    out = TILE_CACHE / name
    meta_p = Path(str(out) + ".json")
    if out.exists() and meta_p.exists():
        return out
    canvas = Image.new("RGB", (nx * 256, ny * 256), BG_DARK if layer == "seamlessphoto" else (128, 128, 128))
    ua = "Mozilla/5.0 (compatible; geo-video-factory)"
    for j in range(ny):
        for i in range(nx):
            x, y = x0 + i, y0 + j
            url = f"https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}"
            try:
                req = urllib.request.Request(url, headers={"User-Agent": ua})
                with urllib.request.urlopen(req, timeout=15) as r:
                    im = Image.open(io.BytesIO(r.read()))
                    if im.mode == "RGBA":
                        bg = Image.new("RGB", im.size, (128, 128, 128))
                        bg.paste(im, mask=im.split()[-1])
                        im = bg
                    else:
                        im = im.convert("RGB")
                    canvas.paste(im, (i * 256, j * 256))
            except urllib.error.HTTPError as e:
                if e.code != 404:
                    raise
    canvas.save(out, quality=92 if ext == "jpg" else None)
    meta_p.write_text(json.dumps({
        "z": z, "x0": x0, "y0": y0, "px0": x0 * 256, "py0": y0 * 256,
        "w": nx * 256, "h": ny * 256,
    }))
    return out


def sample_gsi_to_view(view: MapView, img_path: Path, meta_path: Path) -> np.ndarray:
    meta = json.loads(meta_path.read_text())
    src = np.asarray(Image.open(img_path).convert("RGB"), np.float32) / 255.0
    sh, sw = src.shape[:2]
    z, px0, py0 = meta["z"], meta["px0"], meta["py0"]
    n = 256.0 * (2 ** z)
    lat1d, lon1d = view.latlon_grid()
    mx = (lon1d + 180.0) / 360.0 * n - px0
    rad = np.radians(np.clip(lat1d, -85.0, 85.0))
    my = (1.0 - np.arcsinh(np.tan(rad)) / math.pi) / 2.0 * n - py0
    ix = np.clip(np.round(mx).astype(int), 0, sw - 1)
    iy = np.clip(np.round(my).astype(int), 0, sh - 1)
    return src[iy[:, None], ix[None, :]]


def iter_geojson_rings(geom: dict):
    gtype = geom.get("type")
    coords = geom.get("coordinates", [])
    if gtype == "Polygon":
        if coords:
            yield coords[0]
    elif gtype == "MultiPolygon":
        for poly in coords:
            if poly:
                yield poly[0]


def load_pref_features(geojson_path: Path) -> list[tuple[str, str, list[np.ndarray]]]:
    fc = json.loads(geojson_path.read_text(encoding="utf-8"))
    out = []
    for feat in fc["features"]:
        props = feat["properties"]
        rings = [np.asarray(r, dtype=np.float64) for r in iter_geojson_rings(feat["geometry"]) if len(r) >= 3]
        out.append((str(props["pref_code"]), str(props["pref"]), rings))
    return out


def load_river_lines(geojson_path: Path) -> list[tuple[str, list[np.ndarray]]]:
    fc = json.loads(geojson_path.read_text(encoding="utf-8"))
    out = []
    for feat in fc["features"]:
        name = str(feat["properties"].get("name", ""))
        geom = feat["geometry"]
        gtype = geom.get("type")
        lines = []
        if gtype == "LineString":
            lines.append(np.asarray(geom["coordinates"], dtype=np.float64))
        elif gtype == "MultiLineString":
            for ln in geom["coordinates"]:
                lines.append(np.asarray(ln, dtype=np.float64))
        out.append((name, lines))
    return out


def rasterize_prefs(
    view: MapView,
    pref_feats: list[tuple[str, str, list[np.ndarray]]],
    ss: int = 2,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (land_mask_f32, edge_mask_f32, pref_id_map_u8 [0=ocean, 1..47=pref_code])."""
    w2, h2 = view.w * ss, view.h * ss
    id_img = Image.new("L", (w2, h2), 0)
    edge_img = Image.new("L", (w2, h2), 0)
    di = ImageDraw.Draw(id_img)
    de = ImageDraw.Draw(edge_img)
    for pcode, _, rings in pref_feats:
        pid = int(pcode)
        for ring in rings:
            x, y = view.xy(ring[:, 1], ring[:, 0])
            x *= ss
            y *= ss
            if x.max() < -10 or x.min() > w2 + 10 or y.max() < -10 or y.min() > h2 + 10:
                continue
            pts = list(zip(x.tolist(), y.tolist()))
            if len(pts) > 2:
                di.polygon(pts, fill=pid)
                de.line(pts + [pts[0]], fill=255, width=max(2, ss))
    mask_ss = (np.asarray(id_img, dtype=np.uint8) > 0).astype(np.uint8) * 255
    mask = np.asarray(Image.fromarray(mask_ss).resize((view.w, view.h), Image.LANCZOS), np.float32) / 255.0
    edge = np.asarray(edge_img.resize((view.w, view.h), Image.LANCZOS), np.float32) / 255.0
    pid_map = np.asarray(id_img.resize((view.w, view.h), Image.NEAREST), dtype=np.uint8)
    return mask, edge, pid_map


def build_dark_relief_map(
    view: MapView,
    mask: np.ndarray,
    edge: np.ndarray,
    gsi_photo: Path,
    gsi_hill: Path,
    *,
    grid_step: float = 5.0,
    ambient_red: bool = False,
) -> tuple[Image.Image, np.ndarray]:
    """Return (base RGB image, hillshade float32 2D) using strict Eigengrau dark atmosphere."""
    photo = sample_gsi_to_view(view, gsi_photo, Path(str(gsi_photo) + ".json"))
    hill = sample_gsi_to_view(view, gsi_hill, Path(str(gsi_hill) + ".json")).mean(axis=-1, keepdims=True)
    grey = photo.mean(axis=-1, keepdims=True)
    relief = (photo * 0.24 + grey * 0.76) * (0.58 + 0.68 * hill)
    land_dark = np.array([0.135, 0.135, 0.165], np.float32) + relief * np.array([0.105, 0.105, 0.120], np.float32)

    yy, xx = np.mgrid[0:view.h, 0:view.w].astype(np.float32)
    nx, ny = xx / view.w, yy / view.h
    r = np.hypot((nx - 0.62) * 1.12, (ny - 0.48) * 1.12)
    vig = np.clip(1.0 - 0.38 * (r ** 1.6), 0.42, 1.0)[..., None]
    ocean = OCEAN_F * (0.78 + 0.48 * vig)

    if ambient_red:
        glow_red = np.exp(-(((nx - 0.68) / 0.34) ** 2 + ((ny - 0.56) / 0.38) ** 2))[..., None]
        ocean = ocean + glow_red * np.array([0.055, 0.008, 0.012], np.float32)

    halo = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10)), np.float32)[..., None] / 255.0
    ocean = ocean + halo * np.array([0.036, 0.036, 0.048], np.float32)

    m3, e3 = mask[..., None], edge[..., None]
    arr = ocean * (1.0 - m3) + land_dark * m3
    edge_col = np.array([0.40, 0.40, 0.46], np.float32)
    arr = arr * (1.0 - 0.46 * e3) + edge_col * (0.46 * e3)

    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    dr = ImageDraw.Draw(im, "RGBA")
    lon_start = math.floor(view.lon_min / grid_step) * grid_step
    for k in range(30):
        lon = lon_start + k * grid_step
        gx = float(view.xy(36.0, lon)[0])
        if 0 <= gx < view.w:
            dr.line([(gx, 0), (gx, view.h)], fill=(160, 162, 178, 22), width=1)
    lat_start = math.floor((view.lat_max - 20) / grid_step) * grid_step
    for k in range(30):
        lat = lat_start + k * grid_step
        gy = float(view.xy(lat, 136.0)[1])
        if 0 <= gy < view.h:
            dr.line([(0, gy), (view.w, gy)], fill=(160, 162, 178, 22), width=1)
    return im, hill[..., 0]


def render_dot_layer(
    view: MapView,
    lats: np.ndarray,
    lons: np.ndarray,
    color: tuple[int, int, int],
    *,
    core_r: float = 2.6,
    halo_r: float = 8.0,
    halo_alpha: int = 44,
    core_alpha: int = 232,
    hot_center: bool = True,
) -> Image.Image:
    """Pre-render glowing point cloud RGBA layer for fast per-frame compositing."""
    xs, ys = view.xy(lats, lons)
    in_b = (xs >= -12) & (xs < view.w + 12) & (ys >= -12) & (ys < view.h + 12)
    xs, ys = xs[in_b], ys[in_b]

    halo_im = Image.new("RGBA", (view.w, view.h), (0, 0, 0, 0))
    dh = ImageDraw.Draw(halo_im)
    hc = color + (halo_alpha,)
    for x, y in zip(xs.tolist(), ys.tolist()):
        dh.ellipse((x - halo_r, y - halo_r, x + halo_r, y + halo_r), fill=hc)
    if halo_r >= 5.0:
        halo_im = halo_im.filter(ImageFilter.GaussianBlur(max(1.5, halo_r * 0.45)))

    core_im = Image.new("RGBA", (view.w, view.h), (0, 0, 0, 0))
    dc = ImageDraw.Draw(core_im)
    cc = color + (core_alpha,)
    for x, y in zip(xs.tolist(), ys.tolist()):
        dc.ellipse((x - core_r, y - core_r, x + core_r, y + core_r), fill=cc)
    if hot_center:
        hr = max(1.0, core_r * 0.42)
        wc = (255, 242, 242, int(core_alpha * 0.72))
        for x, y in zip(xs.tolist(), ys.tolist()):
            dc.ellipse((x - hr, y - hr, x + hr, y + hr), fill=wc)

    halo_im.alpha_composite(core_im)
    return halo_im


def composite_alpha(dst: Image.Image, src: Image.Image, alpha: float) -> None:
    if alpha <= 0.01:
        return
    if alpha >= 0.99:
        dst.alpha_composite(src)
        return
    tmp = src.copy()
    tmp.putalpha(tmp.split()[-1].point(lambda v: int(v * alpha)))
    dst.alpha_composite(tmp)


def apply_left_scrim(im: Image.Image, width: int = 740, max_alpha: int = 216) -> None:
    grad = np.zeros((H, W, 4), dtype=np.uint8)
    xs = np.arange(width, dtype=np.float32)
    a = (max_alpha * ((1.0 - xs / float(width)) ** 1.35)).astype(np.uint8)
    grad[:, :width, 0] = BG_DARK[0]
    grad[:, :width, 1] = BG_DARK[1]
    grad[:, :width, 2] = BG_DARK[2]
    grad[:, :width, 3] = a[None, :]
    im.alpha_composite(Image.fromarray(grad, "RGBA"))


def zoom_pan(im: Image.Image, z: float, cx_norm: float = 0.5, cy_norm: float = 0.5, out_size=(W, H)) -> Image.Image:
    sw, sh = im.size
    ow, oh = out_size
    vw = sw / z
    vh = vw * oh / ow
    if vh > sh / z:
        vh = sh / z
        vw = vh * ow / oh
    x0 = max(0.0, min(sw - vw, sw * cx_norm - vw / 2))
    y0 = max(0.0, min(sh - vh, sh * cy_norm - vh / 2))
    return im.transform(out_size, Image.AFFINE, (vw / ow, 0, x0, 0, vh / oh, y0), resample=Image.BILINEAR)


class ShrineNamesOpening:
    def __init__(self) -> None:
        timing_p = HERE / "voice" / "timing.json"
        self.meta = json.loads(timing_p.read_text(encoding="utf-8"))
        self.total = float(self.meta["total"])
        self.cuts = self.meta["cuts"]
        self.lines = self.meta["lines"]
        self.L = {l["key"]: l for l in self.lines}

        # Load real OSM shrine data & prefecture top lineage table (stdlib csv, zero pandas dependency)
        rows: list[tuple[str, str, float, float, str, float]] = []
        with (DATA_CACHE / "shrines_classified.csv").open("r", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                try:
                    lat_v = float(r["lat"])
                    lon_v = float(r["lon"])
                except (KeyError, ValueError):
                    continue
                area_raw = r.get("area_m2", "")
                try:
                    area_v = float(area_raw) if area_raw != "" else -1.0
                except ValueError:
                    area_v = -1.0
                rows.append((r.get("src", ""), r.get("name", "") or "", lat_v, lon_v, r.get("kei", ""), area_v))

        self.top_by_pid: dict[int, str] = {}
        with (PROJ / "research" / "data" / "pref_top_lineage.csv").open("r", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                self.top_by_pid[int(r["pref_code"])] = str(r["top1"])

        def _latlon(sub_rows):
            if not sub_rows:
                return np.empty(0, dtype=np.float64), np.empty(0, dtype=np.float64)
            return (
                np.fromiter((x[2] for x in sub_rows), dtype=np.float64, count=len(sub_rows)),
                np.fromiter((x[3] for x in sub_rows), dtype=np.float64, count=len(sub_rows)),
            )

        # Fetch / load GSI relief mosaics (z6 Japan, z9 Kanto/Saitama)
        g6_p = fetch_gsi_mosaic("gsi_japan_photo_z6.jpg", "seamlessphoto", "jpg", 6, 54, 22, 5, 6)
        g6_h = fetch_gsi_mosaic("gsi_japan_hill_z6.png", "hillshademap", "png", 6, 54, 22, 5, 6)
        g9_p = fetch_gsi_mosaic("gsi_kanto_photo_z9.jpg", "seamlessphoto", "jpg", 9, 453, 200, 4, 3)
        g9_h = fetch_gsi_mosaic("gsi_kanto_hill_z9.png", "hillshademap", "png", 9, 453, 200, 4, 3)

        # Load prefecture & river vector data
        prefs_jp = load_pref_features(DATA_CACHE / "prefectures_japan.geojson")
        prefs_kt = load_pref_features(DATA_CACHE / "prefectures_kanto.geojson")
        self.rivers_kt = load_river_lines(DATA_CACHE / "saitama_rivers.geojson")

        # Main Japan MapView (shifted right so left x=0..700 is clean typography space)
        self.v_jp = MapView(W, H, lon_min=110.2, lon_span=37.6, lat_max=46.38, lat0=36.0)
        self.jp_mask, self.jp_edge, self.jp_pid = rasterize_prefs(self.v_jp, prefs_jp, ss=2)
        self.jp_base, self.jp_hill = build_dark_relief_map(
            self.v_jp, self.jp_mask, self.jp_edge, g6_p, g6_h, grid_step=5.0, ambient_red=True
        )
        self.jp_base_clean, _ = build_dark_relief_map(
            self.v_jp, self.jp_mask, self.jp_edge, g6_p, g6_h, grid_step=5.0, ambient_red=False
        )

        # Pre-render real OSM point clouds on Japan MapView
        self.dots_all_bg = render_dot_layer(
            self.v_jp, *_latlon(rows),
            (156, 158, 174), core_r=1.1, halo_r=2.0, halo_alpha=12, core_alpha=58, hot_center=False
        )
        inari_all = [x for x in rows if x[4] == "稲荷"]
        hachi_all = [x for x in rows if x[4] == "八幡"]
        self.dots_inari_all = render_dot_layer(
            self.v_jp, *_latlon(inari_all),
            INARI_BRIGHT, core_r=2.5, halo_r=7.5, halo_alpha=46, core_alpha=232, hot_center=True
        )
        self.dots_hachi_all = render_dot_layer(
            self.v_jp, *_latlon(hachi_all),
            HACHIMAN_LIGHT, core_r=2.4, halo_r=7.0, halo_alpha=42, core_alpha=225, hot_center=True
        )

        # Size-filtered real OSM polygons for Cut 2B live reversal (<30 m2 vs >=150 m2)
        poly = [x for x in rows if x[0] == "polygon" and x[5] >= 0.0]
        in_small = [x for x in poly if x[4] == "稲荷" and x[5] < 30.0]
        ha_small = [x for x in poly if x[4] == "八幡" and x[5] < 30.0]
        in_large = [x for x in poly if x[4] == "稲荷" and x[5] >= 150.0]
        ha_large = [x for x in poly if x[4] == "八幡" and x[5] >= 150.0]

        self.dots_inari_small = render_dot_layer(
            self.v_jp, *_latlon(in_small),
            INARI_BRIGHT, core_r=3.4, halo_r=10.5, halo_alpha=68, core_alpha=245, hot_center=True
        )
        self.dots_hachi_small = render_dot_layer(
            self.v_jp, *_latlon(ha_small),
            HACHIMAN_LIGHT, core_r=3.2, halo_r=9.0, halo_alpha=54, core_alpha=220, hot_center=True
        )
        self.dots_inari_large = render_dot_layer(
            self.v_jp, *_latlon(in_large),
            INARI_BRIGHT, core_r=3.2, halo_r=9.0, halo_alpha=52, core_alpha=225, hot_center=True
        )
        self.dots_hachi_large = render_dot_layer(
            self.v_jp, *_latlon(ha_large),
            HACHIMAN_LIGHT, core_r=3.6, halo_r=11.0, halo_alpha=72, core_alpha=248, hot_center=True
        )

        # Cut 5 multi-lineage shimmering archipelago (top 5 lineages)
        self.dots_multi = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for kei, col in [
            ("諏訪", SUWA_GREEN),
            ("神明 (伊勢)", SHINMEI_VIOLET),
            ("天神 (天満)", TENJIN_CYAN),
            ("八幡", HACHIMAN_LIGHT),
            ("稲荷", INARI_BRIGHT),
        ]:
            sub = [x for x in rows if x[4] == kei]
            layer = render_dot_layer(
                self.v_jp, *_latlon(sub),
                col, core_r=2.0, halo_r=5.2, halo_alpha=28, core_alpha=205, hot_center=False
            )
            self.dots_multi.alpha_composite(layer)

        # Cut 3: Precompute per-pixel prefecture lineage color array & prefecture wave order
        self.jp_base_clean_arr = np.asarray(self.jp_base_clean, dtype=np.float32) / 255.0
        self.pref_color_lut = np.zeros((48, 3), dtype=np.float32)
        for pid in range(1, 48):
            fam = self.top_by_pid.get(pid, "稲荷")
            rgb = LINEAGE_COLOR.get(fam, UTAKI_SLATE)
            self.pref_color_lut[pid] = np.array(rgb, dtype=np.float32) / 255.0
        self.pref_rgb_map = self.pref_color_lut[self.jp_pid]  # (H, W, 3)
        # Shaded choropleth with GSI relief texture preserved
        relief_shade = (0.76 + 0.34 * self.jp_hill)[..., None]
        self.pref_shaded = np.clip(self.pref_rgb_map * relief_shade, 0.0, 1.0)
        # Map each pixel to prefecture reveal rank (0=south-west 47..1 -> normalized 0..1)
        self.pid_order = np.where(self.jp_pid > 0, (47.0 - self.jp_pid.astype(np.float32)) / 46.0, 2.0)

        # Regional masks for Cut 3B spotlights
        west_hachi_pids = {17, 18, 22, 25, 28, 29, 30, 32, 33, 34, 35, 36, 37, 39, 45, 46}
        kyushu_tenjin_pids = {40, 41, 42, 43, 44}
        tokai_shinmei_pids = {16, 21, 23}
        kanto_inari_pids = {9, 10, 11, 12, 13, 14}
        self.mask_west = np.isin(self.jp_pid, list(west_hachi_pids))
        self.mask_kyushu = np.isin(self.jp_pid, list(kyushu_tenjin_pids))
        self.mask_tokai = np.isin(self.jp_pid, list(tokai_shinmei_pids))
        self.mask_kanto = np.isin(self.jp_pid, list(kanto_inari_pids))

        # Cut 4: High-detail Saitama/Tokyo zoom MapView
        self.v_kt = MapView(W, H, lon_min=138.68, lon_span=1.68, lat_max=36.30, lat0=35.90)
        self.kt_mask, self.kt_edge, _ = rasterize_prefs(self.v_kt, prefs_kt, ss=2)
        self.kt_base, _ = build_dark_relief_map(
            self.v_kt, self.kt_mask, self.kt_edge, g9_p, g9_h, grid_step=0.25, ambient_red=False
        )

        kt_rows = [x for x in rows if 138.9 <= x[3] <= 140.4 and 35.4 <= x[2] <= 36.4]
        self.kt_dots_bg = render_dot_layer(
            self.v_kt, *_latlon(kt_rows),
            (148, 150, 166), core_r=1.5, halo_r=2.5, halo_alpha=12, core_alpha=68, hot_center=False
        )
        hk = [x for x in kt_rows if "氷川" in x[1]]
        ka = [x for x in kt_rows if "香取" in x[1]]
        hi = [x for x in kt_rows if "久伊豆" in x[1]]

        self.kt_dots_hikawa = render_dot_layer(
            self.v_kt, *_latlon(hk),
            HIKAWA_AQUA, core_r=4.6, halo_r=14.0, halo_alpha=72, core_alpha=248, hot_center=True
        )
        self.kt_dots_katori = render_dot_layer(
            self.v_kt, *_latlon(ka),
            KATORI_CORAL, core_r=4.6, halo_r=14.0, halo_alpha=72, core_alpha=248, hot_center=True
        )
        self.kt_dots_hisaizu = render_dot_layer(
            self.v_kt, *_latlon(hi),
            HISAIZU_PINK, core_r=5.0, halo_r=13.0, halo_alpha=72, core_alpha=248, hot_center=True
        )

        # Pre-render Saitama/Tokyo OSM rivers layer (glowing silver-cyan)
        riv_glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        drg = ImageDraw.Draw(riv_glow)
        riv_core = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        drc = ImageDraw.Draw(riv_core)
        for rname, lines in self.rivers_kt:
            lw = 4 if rname in ("荒川", "利根川", "江戸川", "中川") else 3
            for ln in lines:
                xs, ys = self.v_kt.xy(ln[:, 1], ln[:, 0])
                pts = list(zip(xs.tolist(), ys.tolist()))
                if len(pts) >= 2:
                    drg.line(pts, fill=RIVER_CYAN + (72,), width=lw + 6)
                    drc.line(pts, fill=RIVER_CYAN + (228,), width=lw)
        riv_glow = riv_glow.filter(ImageFilter.GaussianBlur(4.0))
        riv_glow.alpha_composite(riv_core)
        self.kt_rivers_im = riv_glow

        # Subtle floating paper/ember dust motes (very restrained, atmospheric)
        rng = np.random.default_rng(20261230)
        self.mote_x0 = rng.uniform(0, W, 32)
        self.mote_y0 = rng.uniform(0, H - 40, 32)
        self.mote_vx = rng.uniform(-8, 8, 32)
        self.mote_vy = rng.uniform(-16, -6, 32)
        self.mote_r = rng.uniform(1.4, 2.8, 32)
        self.mote_a = rng.uniform(28, 76, 32)

    def phrase_at(self, key: str, prefix: str, fallback_offset: float) -> float:
        l = self.L[key]
        for kana, rel_t in l.get("phrases", []):
            if kana.startswith(prefix):
                return float(l["start"]) + float(rel_t)
        return float(l["start"]) + fallback_offset

    def draw_motes(self, d: ImageDraw.ImageDraw, t: float, color=INARI_BRIGHT, mult: float = 0.65) -> None:
        xs = (self.mote_x0 + self.mote_vx * t) % W
        ys = (self.mote_y0 + self.mote_vy * t) % (H - 36)
        for x, y, r, a in zip(xs, ys, self.mote_r, self.mote_a):
            aa = clamp01((a / 255.0) * mult)
            if aa > 0.02:
                d.ellipse((x - r, y - r, x + r, y + r), fill=col_a(color, aa))

    def draw_viewfinder(self, d: ImageDraw.ImageDraw, t: float) -> None:
        c = (168, 170, 186, 98)
        pad, clen = 34, 26
        for x0, y0, dx, dy in [(pad, pad, 1, 1), (W - pad, pad, -1, 1), (pad, H - 56, 1, -1), (W - pad, H - 56, -1, -1)]:
            d.line([(x0, y0), (x0 + dx * clen, y0)], fill=c, width=2)
            d.line([(x0, y0), (x0, y0 + dy * clen)], fill=c, width=2)
        a = ramp(t, 0.10, 0.35)
        if a > 0.01:
            pulse = 0.55 + 0.45 * math.sin(t * 3.8)
            d.ellipse((54, 48, 68, 62), fill=(INARI_RED[0], INARI_RED[1], INARI_RED[2], int(255 * a * pulse)))
            draw_text(d, (80, 42), "SHRINE-80570  //  全国神社 系統分布検証", 21, kind="sans_b", fill=SOFT_TEXT, alpha=a * 0.92, stroke=2)

    # ------------------------------------------------------------------
    # Cut 1: 稲荷の異変 — 朱色に染まる日本列島
    # ------------------------------------------------------------------
    def render_cut1(self, t: float, a: float, b: float) -> Image.Image:
        t_an = self.L["anomaly"]["start"]
        t_ihen = self.phrase_at("anomaly", "イヘン", 1.7)
        t_inari = self.phrase_at("anomaly", "マチカド", 3.2)

        im = self.jp_base.convert("RGBA")
        composite_alpha(im, self.dots_all_bg, 0.85 * ramp(t, 0.0, 0.45))

        # Ignite Inari dots across Japan (accelerating from south-west & surging on "お稲荷さん")
        in_a = 0.22 * ramp(t, 0.15, 0.8) + 0.78 * ramp(t, t_inari - 0.25, 1.15)
        composite_alpha(im, self.dots_inari_all, clamp01(in_a))
        apply_left_scrim(im, width=740, max_alpha=215)

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_motes(d, t, color=INARI_BRIGHT, mult=0.60)

        # Right-top subtle map badge
        ba = ramp(t, t_inari - 0.1, 0.40)
        if ba > 0.01:
            bx0, by0, bw, bh = W - 446, 44, 392, 64
            d.rounded_rectangle((bx0, by0, bx0 + bw, by0 + bh), radius=10, fill=INARI_DARK + (int(228 * ba),), outline=INARI_BRIGHT + (int(235 * ba),), width=2)
            d.ellipse((bx0 + 22, by0 + 22, bx0 + 42, by0 + 42), fill=INARI_BRIGHT + (int(255 * ba),))
            draw_text(d, (bx0 + 56, by0 + bh / 2), "稲荷の神社（OSM実データ）", 24, kind="sans_b", fill=WHITE, anchor="lm", alpha=ba)

        # Left title block
        ha = 0.88 + 0.12 * ramp(t, 0.0, 0.30)
        draw_text(d, (64, 134), "全国 80,570 社の神社データ", 30, kind="sans_b", fill=HACHIMAN_LIGHT, alpha=ha, stroke=4)
        draw_text(d, (62, 192), "日本の神社に", 78, kind="serif_b", fill=WHITE, alpha=ha, stroke=6)
        draw_text(d, (62, 286), "奇妙な", 84, kind="serif_b", fill=WHITE, alpha=ha, stroke=7)

        if t >= t_ihen:
            k, ia = pop(t, t_ihen), ramp(t, t_ihen, 0.14)
            bw, bh = int(196 * k), int(92 * k)
            cx, cy = 342 + 98, 294 + 46
            d.rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2),
                        fill=INARI_DARK + (int(238 * ia),), outline=INARI_BRIGHT + (int(248 * ia),), width=3)
            draw_text(d, (cx, cy), "異 変", int(56 * k), kind="serif_b", fill=WHITE, anchor="mm", alpha=ia)

        # Second beat: お稲荷さん
        qa = ramp(t, t_inari - 0.15, 0.38)
        if qa > 0.01:
            d.line([(64, 424), (660, 424)], fill=col_a(INARI_BRIGHT, 0.72 * qa), width=2)
            draw_text(d, (64, 452), "街角に並ぶ", 44, kind="serif_b", fill=SOFT_TEXT, alpha=qa, stroke=5)
            k2 = pop(t, t_inari + 0.55) if t >= t_inari + 0.55 else 1.0
            draw_text(d, (62, 514), "お稲荷さん", int(94 * k2), kind="serif_b", fill=INARI_BRIGHT, alpha=qa, stroke=7)
            draw_text(d, (64, 636), "なぜ、こんなに身近なのか？", 38, kind="sans_b", fill=PAPER_WHITE, alpha=qa, stroke=4)

            # Live counter of OSM Inari shrines
            cu = ease_out((t - (t_inari - 0.1)) / 1.10)
            cnt = int(round(2675 * cu))
            rx0, ry0, rw, rh = 64, 712, 470, 96
            d.rounded_rectangle((rx0, ry0, rx0 + rw, ry0 + rh), radius=10, fill=CARD_BG + (int(232 * qa),), outline=INARI_RED + (int(215 * qa),), width=2)
            draw_text(d, (rx0 + 24, ry0 + 18), "地図データ（OSM）で抽出された稲荷", 20, kind="sans_b", fill=MUTED, alpha=qa)
            draw_text(d, (rx0 + 24, ry0 + 46), f"{cnt:,}", 40, kind="sans_eb", fill=WHITE, alpha=qa)
            w_num = get_font("sans_eb", 40).getlength(f"{cnt:,}")
            draw_text(d, (rx0 + 24 + w_num + 10, ry0 + 56), "社（名称あり全社中 1位）", 22, kind="sans_b", fill=INARI_BRIGHT, alpha=qa)

        im.alpha_composite(ov)
        return im

    # ------------------------------------------------------------------
    # Cut 2: 公式資料の食い違い → 社の大きさフィルターで1位逆転
    # ------------------------------------------------------------------
    def render_cut2(self, t: float, a: float, b: float) -> Image.Image:
        t_con = self.L["contradiction"]["start"]
        t_hachi = self.phrase_at("contradiction", "ハチマン", 2.6)
        t_docs = self.phrase_at("contradiction", "ジツワ", 3.6)
        t_flip = self.L["size_flip"]["start"]
        t_sweep = self.phrase_at("size_flip", "ヤシロ", 2.3)
        t_rev = self.phrase_at("size_flip", "イチイガ", 4.6)

        # Phase 2A (contradiction) -> Phase 2B (size filter flip)
        p2b = ease((t - (t_flip - 0.20)) / 0.45)
        sweep_u = ease((t - (t_sweep + 0.30)) / max(1.3, (t_rev - t_sweep - 0.15)))

        im = self.jp_base_clean.convert("RGBA")
        composite_alpha(im, self.dots_all_bg, 0.72)

        if p2b < 0.99:
            # Phase 2A map: all Inari (red) vs all Hachiman (blue)
            composite_alpha(im, self.dots_inari_all, 0.95 * (1.0 - p2b))
            ha_a = ramp(t, t_hachi - 0.25, 0.55) * (1.0 - p2b)
            composite_alpha(im, self.dots_hachi_all, ha_a)

        if p2b > 0.01:
            # Phase 2B map: real size-filtered polygons (<30 m2 -> >=150 m2)
            small_w = (1.0 - sweep_u) * p2b
            large_w = sweep_u * p2b
            composite_alpha(im, self.dots_hachi_small, 0.85 * small_w)
            composite_alpha(im, self.dots_inari_small, 1.00 * small_w)
            composite_alpha(im, self.dots_inari_large, 0.82 * large_w)
            composite_alpha(im, self.dots_hachi_large, 1.00 * large_w)

        apply_left_scrim(im, width=760, max_alpha=225)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        # Top-right active mode pill
        is_large = p2b > 0.5 and sweep_u >= 0.5
        pill_x, pill_y, pill_w, pill_h = W - 564, 44, 510, 66
        if p2b < 0.5:
            p_bg = CARD_BG + (232,)
            p_ol = BORDER_MUTED + (220,)
            p_txt = "稲荷 (朱)  vs  八幡 (青)  全国分布"
        elif not is_large:
            p_bg = INARI_DARK + (236,)
            p_ol = INARI_BRIGHT + (245,)
            p_txt = "フィルター：小さな祠（30m²未満）"
        else:
            p_bg = HACHIMAN_DEEP + (236,)
            p_ol = HACHIMAN_LIGHT + (245,)
            p_txt = "フィルター：境内のある社（150m²以上）"
        d.rounded_rectangle((pill_x, pill_y, pill_x + pill_w, pill_y + pill_h), radius=10, fill=p_bg, outline=p_ol, width=2)
        draw_text(d, (pill_x + pill_w / 2, pill_y + pill_h / 2), p_txt, 24, kind="sans_b", fill=WHITE, anchor="mm")

        # Left Panel Phase 2A: Official Data Contradiction
        a2a = ramp(t, a + 0.12, 0.30) * (1.0 - p2b)
        if a2a > 0.01:
            draw_text(d, (64, 128), "日本一多い神社は？", 44, kind="serif_b", fill=PAPER_WHITE, alpha=a2a, stroke=5)
            draw_text(d, (62, 190), "稲荷", 104, kind="serif_b", fill=INARI_BRIGHT, alpha=a2a, stroke=7)
            draw_text(d, (292, 232), "vs", 56, kind="sans_eb", fill=PAPER_WHITE, alpha=a2a, stroke=5)
            h_in = ramp(t, t_hachi - 0.15, 0.30) * (1.0 - p2b)
            draw_text(d, (382, 190), "八幡", 104, kind="serif_b", fill=HACHIMAN_LIGHT, alpha=h_in, stroke=7)

            # Dossier cards (redacted numbers to keep main episode suspense)
            d1 = ramp(t, t_docs - 0.10, 0.32) * (1.0 - p2b)
            d2 = ramp(t, t_docs + 0.65, 0.32) * (1.0 - p2b)
            if d1 > 0.01:
                cx0, cy0, cw, ch = 64, 348, 624, 134
                d.rounded_rectangle((cx0, cy0, cx0 + cw, cy0 + ch), radius=12, fill=CARD_BG + (int(240 * d1),), outline=INARI_RED + (int(230 * d1),), width=2)
                d.rectangle((cx0, cy0 + 14, cx0 + 10, cy0 + ch - 14), fill=INARI_BRIGHT + (int(255 * d1),))
                draw_text(d, (cx0 + 32, cy0 + 22), "文化庁『宗教年鑑 令和7年版』", 25, kind="sans_b", fill=MUTED, alpha=d1)
                draw_text(d, (cx0 + 32, cy0 + 62), "最多：稲荷", 46, kind="serif_b", fill=INARI_BRIGHT, alpha=d1, stroke=4)
                d.rounded_rectangle((cx0 + 340, cy0 + 64, cx0 + 586, cy0 + 114), radius=6, fill=CARD_BG_ALT + (int(240 * d1),), outline=INARI_RED + (int(180 * d1),), width=1)
                draw_text(d, (cx0 + 463, cy0 + 89), "約 ████ 社", 24, kind="sans_b", fill=SOFT_TEXT, anchor="mm", alpha=d1)

            if d2 > 0.01:
                cx0, cy0, cw, ch = 64, 504, 624, 134
                d.rounded_rectangle((cx0, cy0, cx0 + cw, cy0 + ch), radius=12, fill=CARD_BG + (int(240 * d2),), outline=HACHIMAN_BLUE + (int(230 * d2),), width=2)
                d.rectangle((cx0, cy0 + 14, cx0 + 10, cy0 + ch - 14), fill=HACHIMAN_LIGHT + (int(255 * d2),))
                draw_text(d, (cx0 + 32, cy0 + 22), "神社本庁 全国調査（社名分類）", 25, kind="sans_b", fill=MUTED, alpha=d2)
                draw_text(d, (cx0 + 32, cy0 + 62), "最多：八幡", 46, kind="serif_b", fill=HACHIMAN_LIGHT, alpha=d2, stroke=4)
                d.rounded_rectangle((cx0 + 340, cy0 + 64, cx0 + 586, cy0 + 114), radius=6, fill=CARD_BG_ALT + (int(240 * d2),), outline=HACHIMAN_BLUE + (int(180 * d2),), width=1)
                draw_text(d, (cx0 + 463, cy0 + 89), "████ 社", 24, kind="sans_b", fill=SOFT_TEXT, anchor="mm", alpha=d2)

            if d2 > 0.25:
                draw_text(d, (66, 678), "なぜ公的資料どうしで 1位が食い違う？", 32, kind="sans_b", fill=PAPER_WHITE, alpha=d2, stroke=4)

        # Left Panel Phase 2B: Live Size-Threshold Filter Flip
        if p2b > 0.01:
            draw_text(d, (64, 128), "全国 29,277 社（名称ありOSM）", 26, kind="sans_b", fill=HACHIMAN_LIGHT, alpha=p2b, stroke=3)
            draw_text(d, (62, 174), "社の大きさで", 66, kind="serif_b", fill=WHITE, alpha=p2b, stroke=6)
            draw_text(d, (62, 256), "1位が逆転する", 68, kind="serif_b", fill=HACHIMAN_LIGHT if is_large else INARI_BRIGHT, alpha=p2b, stroke=6)

            # Threshold Slider Bar
            sx0, sy0, sw = 66, 376, 590
            draw_text(d, (sx0, sy0 - 34), "小さな祠 (<30m²)", 22, kind="sans_b", fill=INARI_BRIGHT if not is_large else MUTED, alpha=p2b)
            draw_text(d, (sx0 + sw, sy0 - 34), "境内のある社 (150m²以上)", 22, kind="sans_b", fill=HACHIMAN_LIGHT if is_large else MUTED, anchor="ra", alpha=p2b)
            d.rounded_rectangle((sx0, sy0, sx0 + sw, sy0 + 16), radius=8, fill=CARD_BG_ALT + (int(245 * p2b),), outline=BORDER_MUTED + (int(180 * p2b),), width=1)
            fill_w = max(16, int(sw * sweep_u))
            bar_col = HACHIMAN_BLUE if is_large else INARI_RED
            d.rounded_rectangle((sx0, sy0, sx0 + fill_w, sy0 + 16), radius=8, fill=bar_col + (int(245 * p2b),))
            kx = sx0 + sw * sweep_u
            d.ellipse((kx - 15, sy0 - 7, kx + 15, sy0 + 23), fill=WHITE + (int(255 * p2b),), outline=bar_col + (int(255 * p2b),), width=4)

            # Live Crossing Bar Chart (ratios from real data: <30m2 485 vs 110 -> >=150m2 301 vs 636; numbers hidden as bar lengths)
            in_share = 0.815 * (1.0 - sweep_u) + 0.321 * sweep_u
            ha_share = 0.185 * (1.0 - sweep_u) + 0.679 * sweep_u
            bx0, by_in, by_ha, max_bw = 66, 444, 540, 440

            # Card backdrop for live rank bars
            d.rounded_rectangle((54, 422, 688, 646), radius=12, fill=CARD_BG + (int(238 * p2b),), outline=BORDER_MUTED + (int(180 * p2b),), width=2)

            # Inari bar
            draw_text(d, (bx0 + 14, by_in + 16), "稲荷", 34, kind="serif_b", fill=INARI_BRIGHT, alpha=p2b)
            d.rounded_rectangle((bx0 + 114, by_in + 12, bx0 + 114 + int(max_bw * in_share), by_in + 64), radius=8, fill=INARI_RED + (int(240 * p2b),))
            if not is_large:
                draw_text(d, (bx0 + 128 + int(max_bw * in_share), by_in + 38), "1位", 30, kind="sans_eb", fill=INARI_BRIGHT, anchor="lm", alpha=p2b)

            # Hachiman bar
            draw_text(d, (bx0 + 14, by_ha + 16), "八幡", 34, kind="serif_b", fill=HACHIMAN_LIGHT, alpha=p2b)
            d.rounded_rectangle((bx0 + 114, by_ha + 12, bx0 + 114 + int(max_bw * ha_share), by_ha + 64), radius=8, fill=HACHIMAN_BLUE + (int(240 * p2b),))
            if is_large:
                kp = pop(t, t_rev - 0.15) if t >= t_rev - 0.15 else 1.0
                draw_text(d, (bx0 + 128 + int(max_bw * ha_share), by_ha + 38), "1位 逆転!", int(30 * kp), kind="sans_eb", fill=HACHIMAN_LIGHT, anchor="lm", alpha=p2b)

            # Teaser stamp below chart (keeps exact 4x / 2x multipliers for main episode)
            if t >= t_rev - 0.10:
                ra = ramp(t, t_rev - 0.10, 0.25)
                kr = pop(t, t_rev - 0.10)
                rx0, ry0, rw, rh = 64, 678, 616, 114
                d.rounded_rectangle((rx0, ry0, rx0 + rw, ry0 + rh), radius=12, fill=HACHIMAN_DEEP + (int(228 * ra),), outline=HACHIMAN_LIGHT + (int(245 * ra),), width=2)
                draw_text(d, (rx0 + 28, ry0 + 22), "祠では稲荷が ？倍  →  境内のある社では八幡が ？倍", 23, kind="sans_b", fill=PAPER_WHITE, alpha=ra)
                draw_text(d, (rx0 + 28, ry0 + 62), "どちらも正しい（正確な倍率は本編で）", int(28 * kr), kind="serif_b", fill=WHITE, alpha=ra)

        im.alpha_composite(ov)
        return im

    # ------------------------------------------------------------------
    # Cut 3: 47都道府県「神様の勢力図」塗り分け＆地域スポットライト
    # ------------------------------------------------------------------
    def render_cut3(self, t: float, a: float, b: float) -> Image.Image:
        t_ter = self.L["territory"]["start"]
        t_reg = self.L["regions"]["start"]
        t_west = self.phrase_at("regions", "ニシニホン", 0.0)
        t_kyushu = self.phrase_at("regions", "キュウシュウ", 1.55)
        t_tokai = self.phrase_at("regions", "トオカイ", 3.30)
        t_kanto = self.phrase_at("regions", "カントオ", 4.75)

        # Wave paint progress (south-west -> north-east across Japan)
        wave_u = ease((t - (t_ter + 0.35)) / 4.2)
        paint_m = np.clip((wave_u * 1.25 - self.pid_order) / 0.22, 0.0, 1.0)
        paint_m = np.where(self.jp_pid > 0, paint_m, 0.0)

        # Active regional spotlight during Line 5
        active_region = None
        if t >= t_kanto - 0.15:
            active_region = "kanto"
        elif t >= t_tokai - 0.15:
            active_region = "tokai"
        elif t >= t_kyushu - 0.15:
            active_region = "kyushu"
        elif t >= t_west - 0.15:
            active_region = "west"

        col_arr = self.pref_shaded.copy()
        if active_region is not None:
            rmask = {
                "west": self.mask_west,
                "kyushu": self.mask_kyushu,
                "tokai": self.mask_tokai,
                "kanto": self.mask_kanto,
            }[active_region]
            dim = np.where(rmask, 1.18, 0.42)[..., None].astype(np.float32)
            col_arr = np.clip(col_arr * dim, 0.0, 1.0)

        # Blend painted choropleth onto clean dark relief base + preserve sharp dark borders
        p3 = (paint_m * 0.90)[..., None]
        arr = self.jp_base_clean_arr * (1.0 - p3) + col_arr * p3
        e3 = (self.jp_edge * paint_m * 0.72)[..., None]
        arr = arr * (1.0 - e3) + OCEAN_F * e3

        im = Image.fromarray((np.clip(arr, 0.0, 1.0) * 255).astype(np.uint8)).convert("RGBA")
        apply_left_scrim(im, width=720, max_alpha=210)

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        ha = ramp(t, a + 0.10, 0.30)
        draw_text(d, (64, 126), "47都道府県  最多系統マップ（割合比較）", 26, kind="sans_b", fill=TENJIN_CYAN, alpha=ha, stroke=4)
        draw_text(d, (60, 174), "神様の", 92, kind="serif_b", fill=WHITE, alpha=ha, stroke=7)
        draw_text(d, (60, 278), "勢力図", 104, kind="serif_b", fill=PAPER_WHITE, alpha=ha, stroke=7)
        draw_text(d, (64, 404), "名前で塗ると、日本列島が割れた", 32, kind="sans_b", fill=SOFT_TEXT, alpha=ha, stroke=4)

        # Legend Chips (highlight active region's chip cleanly)
        chips = [
            ("八幡", HACHIMAN_BLUE, "west"),
            ("稲荷", INARI_RED, "kanto"),
            ("天神", TENJIN_CYAN, "kyushu"),
            ("神明", SHINMEI_VIOLET, "tokai"),
            ("諏訪", SUWA_GREEN, None),
            ("鹿島・香取", KATORI_CORAL, None),
            ("三島", MISHIMA_TEAL, None),
        ]
        la = ramp(t, t_ter + 0.75, 0.40)
        if la > 0.01:
            for idx, (lbl, col, reg_key) in enumerate(chips):
                r_i, c_i = divmod(idx, 2)
                cx0 = 64 + c_i * 236
                cy0 = 472 + r_i * 74
                cw, ch = 220, 56
                is_act = (active_region is not None and reg_key == active_region)
                bg_a = int((242 if is_act else 190) * la)
                ol_c = WHITE + (int(255 * la),) if is_act else BORDER_MUTED + (int(150 * la),)
                d.rounded_rectangle((cx0, cy0, cx0 + cw, cy0 + ch), radius=10, fill=CARD_BG + (bg_a,), outline=ol_c, width=3 if is_act else 1)
                d.rounded_rectangle((cx0 + 12, cy0 + 12, cx0 + 44, cy0 + 44), radius=6, fill=col + (int(255 * la),))
                draw_text(d, (cx0 + 58, cy0 + ch / 2), lbl, 26, kind="sans_b", fill=WHITE if is_act else SOFT_TEXT, anchor="lm", alpha=la)

        # Regional callouts directly on the map synced to Line 5
        callouts = [
            ("west", t_west, (34.45, 132.45), (-145, -155), "西日本・北陸", "八幡", HACHIMAN_LIGHT),
            ("kyushu", t_kyushu, (33.25, 130.65), (-135, 22), "九州北部", "天神", TENJIN_CYAN),
            ("tokai", t_tokai, (35.30, 137.00), (135, 118), "東海・富山", "神明（伊勢）", SHINMEI_VIOLET),
            ("kanto", t_kanto, (35.85, 139.75), (135, -72), "関東・東日本", "稲荷", INARI_BRIGHT),
        ]
        for rkey, t_on, (lat, lon), (dx, dy), rtitle, rfam, rcol in callouts:
            if t >= t_on - 0.12:
                ca = ramp(t, t_on - 0.12, 0.25)
                if active_region != rkey:
                    ca *= 0.72
                px, py = (float(v) for v in self.v_jp.xy(lat, lon))
                tx, ty = px + dx, py + dy
                d.line([(px, py), (tx, ty)], fill=rcol + (int(235 * ca),), width=3)
                d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=rcol + (int(255 * ca),), outline=WHITE + (int(240 * ca),), width=2)
                box_w = max(210, int(get_font("serif_b", 32).getlength(rfam) + 56))
                bx0 = tx - box_w if dx < 0 else tx
                by0 = ty - 38
                d.rounded_rectangle((bx0, by0, bx0 + box_w, by0 + 78), radius=10, fill=CARD_BG + (int(238 * ca),), outline=rcol + (int(245 * ca),), width=2)
                draw_text(d, (bx0 + 18, by0 + 12), rtitle, 20, kind="sans_b", fill=MUTED, alpha=ca)
                draw_text(d, (bx0 + 18, by0 + 36), rfam, 30, kind="serif_b", fill=rcol, alpha=ca)

        im.alpha_composite(ov)
        return im

    # ------------------------------------------------------------------
    # Cut 4: 埼玉・東京ズーム — 川を境にすみ分ける氷川・久伊豆・香取
    # ------------------------------------------------------------------
    def render_cut4(self, t: float, a: float, b: float) -> Image.Image:
        u = (t - a) / max(b - a, 1e-6)
        t_sai = self.L["saitama"]["start"]
        t_riv = self.phrase_at("saitama", "カワオ", 1.7)
        t_sw = self.phrase_at("saitama", "キリカワ", 3.6)

        # Gentle zoom-in over the Saitama/Tokyo river basin
        z = 1.0 + 0.08 * ease(u)
        cx_n, cy_n = 0.54, 0.50

        # Composite rivers + shrines in full map space, then zoom cleanly
        scene = self.kt_base.convert("RGBA")
        composite_alpha(scene, self.kt_dots_bg, 0.85)
        composite_alpha(scene, self.kt_rivers_im, 0.35 + 0.65 * ramp(t, t_riv - 0.30, 0.70))
        composite_alpha(scene, self.kt_dots_hikawa, ramp(t, a + 0.25, 0.55))
        composite_alpha(scene, self.kt_dots_hisaizu, ramp(t, t_riv + 0.35, 0.50))
        composite_alpha(scene, self.kt_dots_katori, ramp(t, t_riv + 0.10, 0.65))

        base_z = zoom_pan(scene.convert("RGB"), z, cx_n, cy_n)
        vw, vh = W / z, H / z
        x0 = max(0.0, min(W - vw, W * cx_n - vw / 2))
        y0 = max(0.0, min(H - vh, H * cy_n - vh / 2))

        def P(lat: float, lon: float) -> tuple[float, float]:
            px, py = (float(v) for v in self.v_kt.xy(lat, lon))
            return (px - x0) * W / vw, (py - y0) * H / vh

        im = base_z.convert("RGBA")
        apply_left_scrim(im, width=720, max_alpha=225)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        # River boundary dashed emphasis along Moto-Arakawa / Ayase / Naka corridor
        ba = ramp(t, t_riv - 0.05, 0.55)
        if ba > 0.01:
            p_top = P(36.16, 139.65)
            p_mid = P(35.93, 139.74)
            p_bot = P(35.66, 139.84)
            draw_dashed_line(d, p_top, p_mid, WHITE + (int(205 * ba),), width=3, dash=14, gap=10)
            draw_dashed_line(d, p_mid, p_bot, WHITE + (int(205 * ba),), width=3, dash=14, gap=10)

            # Crisp on-map cluster tags with clean dark pill plates
            for (lat_l, lon_l, txt_l, fsz, fkind, fcol) in [
                (35.92, 139.46, "氷川エリア", 32, "serif_b", HIKAWA_AQUA),
                (35.90, 139.98, "香取エリア", 32, "serif_b", KATORI_CORAL),
                (36.13, 139.78, "河川境界", 22, "sans_b", RIVER_CYAN),
            ]:
                lx, ly = P(lat_l, lon_l)
                tw_l = get_font(fkind, fsz).getlength(txt_l)
                pw_l, ph_l = tw_l + 28, fsz + 18
                d.rounded_rectangle(
                    (lx - pw_l / 2, ly - ph_l / 2, lx + pw_l / 2, ly + ph_l / 2),
                    radius=8, fill=CARD_BG + (int(224 * ba),), outline=fcol + (int(225 * ba),), width=2,
                )
                draw_text(d, (lx, ly), txt_l, fsz, kind=fkind, fill=fcol, anchor="mm", alpha=ba)

        # Left Typography
        ha = ramp(t, a + 0.12, 0.30)
        draw_text(d, (64, 128), "埼玉・東京  流域ズーム（OSM実データ）", 26, kind="sans_b", fill=HIKAWA_AQUA, alpha=ha, stroke=4)
        draw_text(d, (60, 180), "川を境に", 86, kind="serif_b", fill=WHITE, alpha=ha, stroke=7)
        draw_text(d, (60, 282), "神様が分かれる", 78, kind="serif_b", fill=PAPER_WHITE, alpha=ha, stroke=7)

        # Comparison cards
        ca = ramp(t, t_riv - 0.15, 0.35)
        if ca > 0.01:
            k_sw = pop(t, t_sw - 0.10) if t >= t_sw - 0.10 else 1.0
            # West = Hikawa
            d.rounded_rectangle((64, 412, 344, 524), radius=12, fill=CARD_BG + (int(238 * ca),), outline=HIKAWA_AQUA + (int(245 * ca),), width=3)
            draw_text(d, (88, 430), "西（荒川流域）", 22, kind="sans_b", fill=MUTED, alpha=ca)
            draw_text(d, (88, 464), "氷川神社", int(42 * k_sw), kind="serif_b", fill=HIKAWA_AQUA, alpha=ca)
            # East = Katori
            d.rounded_rectangle((368, 412, 648, 524), radius=12, fill=CARD_BG + (int(238 * ca),), outline=KATORI_CORAL + (int(245 * ca),), width=3)
            draw_text(d, (392, 430), "東（利根川流域）", 22, kind="sans_b", fill=MUTED, alpha=ca)
            draw_text(d, (392, 464), "香取神社", int(42 * k_sw), kind="serif_b", fill=KATORI_CORAL, alpha=ca)

            # Middle = Hisaizu + rivers note
            d.rounded_rectangle((64, 548, 648, 636), radius=10, fill=CARD_BG + (int(228 * ca),), outline=BORDER_MUTED + (int(190 * ca),), width=2)
            d.ellipse((88, 582, 108, 602), fill=HISAIZU_PINK + (int(255 * ca),))
            draw_text(d, (124, 592), "間の流域：久伊豆神社    —  荒川・元荒川・中川・利根川", 22, kind="sans_b", fill=SOFT_TEXT, anchor="lm", alpha=ca)
            draw_text(d, (66, 676), "なぜ川を一本挟むだけで切り替わるのか？", 28, kind="sans_b", fill=PAPER_WHITE, alpha=ca, stroke=4)

        im.alpha_composite(ov)
        return im

    # ------------------------------------------------------------------
    # Cut 5: 初詣の前に — あなたの地元の神社は何系？ + 地理異変探索室
    # ------------------------------------------------------------------
    def render_cut5(self, t: float, a: float, b: float) -> Image.Image:
        u = (t - a) / max(b - a, 1e-6)
        t_pr = self.L["promise"]["start"]
        t_seal = self.phrase_at("promise", "ゼンコク", 3.6)

        z = 1.0 + 0.05 * ease(u)
        cx_n, cy_n = 0.54, 0.50
        scene = self.jp_base.convert("RGBA")
        composite_alpha(scene, self.dots_all_bg, 0.65)
        composite_alpha(scene, self.dots_multi, 0.92)

        base_z = zoom_pan(scene.convert("RGB"), z, cx_n, cy_n)
        vw, vh = W / z, H / z
        x0 = max(0.0, min(W - vw, W * cx_n - vw / 2))
        y0 = max(0.0, min(H - vh, H * cy_n - vh / 2))

        def P(lat: float, lon: float) -> tuple[float, float]:
            px, py = (float(v) for v in self.v_jp.xy(lat, lon))
            return (px - x0) * W / vw, (py - y0) * H / vh

        im = base_z.convert("RGBA")
        apply_left_scrim(im, width=740, max_alpha=220)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_motes(d, t, color=PAPER_WHITE, mult=0.55)

        # Sequential pulsing "?系" pins across 8 cities (carefully non-overlapping offsets)
        pin_specs = [
            ("札幌", -22, 0, "rm", INARI_BRIGHT),
            ("仙台", 22, -4, "lm", HACHIMAN_LIGHT),
            ("新潟", -22, -10, "rm", SUWA_GREEN),
            ("東京", 22, 6, "lm", INARI_BRIGHT),
            ("名古屋", 18, 28, "lm", SHINMEI_VIOLET),
            ("京都", -20, -22, "rm", INARI_BRIGHT),
            ("広島", -20, -18, "rm", HACHIMAN_LIGHT),
            ("福岡", -20, 16, "rm", TENJIN_CYAN),
        ]
        for idx, (cname, dx, dy, anc, pcol) in enumerate(pin_specs):
            t_p = a + 0.25 + idx * 0.24
            ca = ramp(t, t_p, 0.26)
            if ca > 0.01:
                px, py = P(*CITIES[cname])
                draw_target_ring(d, px, py, 10, pcol, alpha=ca * 0.94, pulse_phase=(t - t_p) * 0.55)
                draw_text(d, (px + dx, py + dy), f"{cname} ？系", 25, kind="sans_b", fill=WHITE, anchor=anc, alpha=ca, stroke=4)

        # Left Headline & Series Seal
        qa = ramp(t, a + 0.14, 0.35)
        draw_text(d, (64, 134), "初詣の前に知りたい", 38, kind="serif_b", fill=HACHIMAN_LIGHT, alpha=qa, stroke=5)
        draw_text(d, (60, 198), "あなたの地元の", 78, kind="serif_b", fill=WHITE, alpha=qa, stroke=7)
        draw_text(d, (60, 294), "神社は", 84, kind="serif_b", fill=WHITE, alpha=qa, stroke=7)
        w_j = get_font("serif_b", 84).getlength("神社は")
        draw_text(d, (60 + w_j + 8, 286), "何系？", 96, kind="serif_b", fill=INARI_BRIGHT, alpha=qa, stroke=8)

        if t >= t_seal - 0.15:
            sa, ks = ramp(t, t_seal - 0.15, 0.24), pop(t, t_seal - 0.15)
            bw, bh = int(580 * ks), int(124 * ks)
            cx, cy = 64 + 290, 466 + 62
            d.rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2),
                        fill=INARI_DARK + (int(240 * sa),), outline=INARI_BRIGHT + (int(248 * sa),), width=4)
            draw_text(d, (cx, cy - 2), "地理異変探索室", int(66 * ks), kind="serif_b", fill=WHITE, anchor="mm", alpha=sa)
            draw_text(d, (66, 622), "SHRINE-NAMES  //  全国 80,570 社 × 地図データ検証", 23, kind="sans_b", fill=SOFT_TEXT, alpha=sa, stroke=4)

        im.alpha_composite(ov)
        return im

    def render_cut_by_name(self, name: str, t: float) -> Image.Image:
        a, b = self.cuts[name]
        fn = {
            "inari_anomaly": self.render_cut1,
            "size_reversal": self.render_cut2,
            "pref_territory": self.render_cut3,
            "saitama_river": self.render_cut4,
            "promise": self.render_cut5,
        }[name]
        return fn(t, a, b)

    def frame(self, i: int) -> Image.Image:
        t = i / FPS
        names = list(self.cuts.keys())
        cur = next((n for n in names if self.cuts[n][0] <= t < self.cuts[n][1]), names[-1])
        im = self.render_cut_by_name(cur, t)

        # Clean 0.28s cross-dissolve between cuts
        idx = names.index(cur)
        t0 = self.cuts[cur][0]
        if idx > 0 and t < t0 + 0.28:
            prev = names[idx - 1]
            prev_im = self.render_cut_by_name(prev, self.cuts[prev][1] - 1.0 / FPS)
            im = Image.blend(prev_im, im, ease((t - t0) / 0.28))

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_viewfinder(d, t)

        # Subtitles (auto-sized, dark Eigengrau pill)
        for l in self.lines:
            if l["start"] - 0.04 <= t <= l["start"] + l["dur"] + 0.22:
                s, size = l["text"], 42
                f = get_font("sans_b", size)
                tw = f.getlength(s)
                if tw > W - 160:
                    size = int(size * (W - 160) / tw)
                    tw = get_font("sans_b", size).getlength(s)
                cy = 1002
                x0_p, y0_p = W / 2 - tw / 2 - 28, cy - size / 2 - 12
                x1_p, y1_p = W / 2 + tw / 2 + 28, cy + size / 2 + 12
                d.rounded_rectangle((x0_p, y0_p, x1_p, y1_p), radius=12, fill=BG_DARK + (226,), outline=BORDER_MUTED + (170,), width=1)
                draw_text(d, (W / 2, cy), s, size, kind="sans_b", fill=WHITE, anchor="mm", stroke=4)
                break

        # Bottom credit bar (30px, no VOICEVOX credit on-screen)
        d.rectangle((0, H - 30, W, H), fill=(18, 18, 24, 255))
        d.line([(0, H - 30), (W, H - 30)], fill=BORDER_MUTED + (140,), width=1)
        f_cr = get_font("sans_b", 15)
        cr_sz = 15 if f_cr.getlength(CREDIT) < W - 44 else int(15 * (W - 44) / f_cr.getlength(CREDIT))
        draw_text(d, (W / 2, H - 15), CREDIT, cr_sz, kind="sans_b", fill=SOFT_TEXT, anchor="mm")

        im.alpha_composite(ov)
        return im.convert("RGB")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=None, help="Contact sheet sampling interval (sec)")
    ap.add_argument("--keyframes", action="store_true", help="Export 1920x1080 QA frames for each cut")
    ap.add_argument("--out", type=str, default=None, help="Custom output path")
    args = ap.parse_args()

    op = ShrineNamesOpening()
    if args.stills or args.keyframes:
        if args.stills:
            ts = np.arange(0.5, op.total, args.stills)
            cols = 4
            rows = math.ceil(len(ts) / cols)
            sheet = Image.new("RGB", (cols * 480, rows * 270), BG_DARK)
            for k, t_s in enumerate(ts):
                fr = op.frame(int(round(t_s * FPS))).resize((480, 270), Image.LANCZOS)
                sheet.paste(fr, ((k % cols) * 480, (k // cols) * 270))
            sp = Path(args.out) if args.out else (HERE / "compose-stills.jpg")
            sp.parent.mkdir(parents=True, exist_ok=True)
            sheet.save(sp, quality=90)
            print("Saved:", sp)
        if args.keyframes:
            kf_dir = HERE / "qa_frames"
            kf_dir.mkdir(parents=True, exist_ok=True)
            specs = [
                ("01_cut1_inari.png", 5.1),
                ("02_cut2a_contradiction.png", 11.8),
                ("03_cut2b_flip.png", 19.7),
                ("04_cut3a_territory.png", 29.6),
                ("05_cut3b_kanto.png", 32.6),
                ("06_cut4_saitama.png", 37.5),
                ("07_cut5_promise.png", 45.5),
            ]
            for fname, t_s in specs:
                fr = op.frame(int(round(t_s * FPS)))
                fr.save(kf_dir / fname)
            print("Saved keyframes:", kf_dir)
        return

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = Path(args.out) if args.out else (OUT_DIR / "opening.mp4")
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    audio_wav = HERE / "audio_master.wav"
    ffmpeg = find_ffmpeg()
    n_frames = int(round(op.total * FPS))
    preset = os.environ.get("SHRINE_X264_PRESET", "medium")
    crf = os.environ.get("SHRINE_X264_CRF", "18")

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
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed with {proc.returncode}")
    print(f"DONE: {out_mp4} ({op.total:.2f}s, {n_frames} frames)")


if __name__ == "__main__":
    main()
