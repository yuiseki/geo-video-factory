"""冒頭 44 秒プロトタイプ (1920x1080, 30 fps) 合成スクリプト — white-christmas-odds (地理異変探索室・聖夜エディション)。

実測データ (気象庁 158 地点 (1991–2025 年) と 47 県庁所在地 (積雪 1961–2025 年、降雪の定義 1967–2025 年)・令和2年国勢調査 1km メッシュ投影・国土地理院タイル・
日本行政界 TopoJSON) と CC0 1.0 クリスマス写真素材から 5 カット構成のオープニングを合成する。

Usage:
    python3 projects/2026/12/15/white-christmas-odds/opening/compose.py --stills 2.0
    python3 projects/2026/12/15/white-christmas-odds/opening/compose.py
"""
from __future__ import annotations

import argparse
import io
import json
import math
import os
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
CACHE = HERE / ".cache"
OUT_DIR = HERE / "candidates"
W, H, FPS = 1920, 1080, 30

# Palette — Official geo-video-factory Color Schema × 聖夜エディション (AIマスタード・AIネイビー完全禁止)
OCEAN = np.array([22 / 255.0, 22 / 255.0, 29 / 255.0], np.float32)  # Eigengrau #16161D
CRIMSON = (217, 20, 30)       # Signal Red / Holly Berry #D9141E
CRIMSON_DARK = (140, 14, 21)
PINE_DARK = (18, 42, 33)      # 深いモミの木グリーン (H≈157°)
PINE = (28, 102, 74)          # 北欧パイングリーン (H≈157°)
HOLLY = (46, 152, 106)        # 柊の葉グリーン (H≈154°)
GREEN = (72, 210, 155)        # 柊ハイライト
PINK = (255, 120, 170)        # イルミネーション彩り
SILVER = (214, 222, 232)      # 銀霜・プラチナシルバー
GARLAND_WIRE = (64, 76, 70)   # イルミネーション細線
AMBER = (244, 244, 240)       # Crisp Paper #F4F4F0 (AI mustard banned)
ICE = (118, 166, 255)         # Intellectual Blue #0055FF tint
WHITE = (245, 247, 250)       # Pure White #F5F7FA
SLATE = (176, 176, 186)       # Neutral Muted Ink tint
DARK_BG = (22, 22, 29)        # Eigengrau #16161D

# 2026-12-16 運用ルール: VOICEVOX クレジットは画面下バーには載せず概要欄 (credits.txt) に記載
CREDIT = (
    "気象データ: 気象庁「過去の気象データ検索」158地点(1991–2025年)・47県庁所在地(1961–2025年)を加工  |  "
    "人口: 令和2年国勢調査1kmメッシュ  |  "
    "地図: 国土地理院(地理院タイル)・日本行政界データを加工"
)

CITIES = {
    "札幌": (43.062, 141.354),
    "青森": (40.822, 140.747),
    "仙台": (38.268, 140.869),
    "新潟": (37.916, 139.036),
    "金沢": (36.561, 136.656),
    "東京": (35.689, 139.692),
    "名古屋": (35.181, 136.906),
    "大阪": (34.694, 135.502),
    "広島": (34.385, 132.455),
    "福岡": (33.590, 130.402),
    "鹿児島": (31.597, 130.557),
}

URBAN_CLUSTERS = [
    (35.68, 139.75, 1.00), (35.45, 139.64, 0.72), (35.86, 139.65, 0.60),
    (35.61, 140.11, 0.55), (34.69, 135.50, 0.88), (35.01, 135.77, 0.58),
    (34.69, 135.19, 0.58), (35.18, 136.91, 0.75), (33.59, 130.40, 0.62),
    (33.88, 130.88, 0.45), (34.39, 132.46, 0.50), (34.66, 133.92, 0.42),
    (34.98, 138.38, 0.44), (34.71, 137.73, 0.42), (38.27, 140.87, 0.48),
    (32.80, 130.71, 0.40), (31.60, 130.56, 0.36), (34.34, 134.05, 0.35),
    (33.84, 132.77, 0.35),
]

# 実測 47 県庁所在地 定義 B 年代別積雪観測率 (research/findings.md)
DECADES = ["1960s", "70s", "80s", "90s", "2000s", "10s", "2020s"]
DECADE_B = [15.7, 12.8, 13.4, 15.5, 13.2, 13.6, 15.7]

FONT_CANDIDATES = {
    "serif_b": [
        ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc", 2),
        ("/System/Library/Fonts/Supplemental/Songti.ttc", 0),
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
    "sans_r": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc", 0),
    ],
}

_fonts: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}
_CC0_RAW_CACHE: dict[str, Image.Image] = {}

_FAIRY_COLORS = [WHITE, CRIMSON, GREEN, ICE, PINK, SILVER]
_FAIRY_LIGHTS = [
    (
        int(36 + i * (W - 72) / 25.0),
        int(9 + 8 * abs(math.sin(i * math.pi / 4.2))),
        _FAIRY_COLORS[i % len(_FAIRY_COLORS)],
        1.2 + (i % 5) * 0.35,
        i * 0.95,
    )
    for i in range(26)
]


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


def find_cc0_dir() -> Path | None:
    env = os.environ.get("WCO_CC0_DIR")
    if env and Path(env).is_dir():
        return Path(env)
    for cand in [
        PROJ / "body" / "assets" / "cc0_photos",
        HERE / "cc0_photos",
        Path("/working_dir/c_3974d5431e2ff123/work/cc0_photos"),
    ]:
        if cand.is_dir():
            return cand
    return None


def cool_grade_photo(
    im: Image.Image,
    *,
    warm_suppress: float = 1.0,
    navy_guard: bool = True,
    brightness: float = 1.0,
    contrast: float = 1.05,
) -> Image.Image:
    """CC0写真を聖夜パレットへ整色する（AIマスタード 0%・AIネイビー 0% 保証）。"""
    arr = np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0
    if contrast != 1.0:
        arr = np.clip((arr - 0.5) * contrast + 0.5, 0.0, 1.0)
    if brightness != 1.0:
        arr = np.clip(arr * brightness, 0.0, 1.0)

    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    d = mx - mn
    sat = np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0.0)

    hue = np.zeros_like(mx)
    nz = d > 1e-6
    m_r = nz & (mx == r)
    m_g = nz & (mx == g) & (~m_r)
    m_b = nz & (~m_r) & (~m_g)
    hue[m_r] = (60.0 * ((g[m_r] - b[m_r]) / d[m_r])) % 360.0
    hue[m_g] = 60.0 * ((b[m_g] - r[m_g]) / d[m_g] + 2.0)
    hue[m_b] = 60.0 * ((r[m_b] - g[m_b]) / d[m_b] + 4.0)

    if warm_suppress > 0.0:
        w_mask = (hue >= 20.0) & (hue <= 66.0) & (sat > 0.08)
        w_fade = np.clip(np.minimum((hue - 20.0) / 10.0, (66.0 - hue) / 10.0), 0.0, 1.0)
        w_str = np.where(w_mask, w_fade * warm_suppress, 0.0)
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        cool_r = np.clip(lum * 0.96, 0.0, 1.0)
        cool_g = np.clip(lum * 0.99, 0.0, 1.0)
        cool_b = np.clip(lum * 1.04, 0.0, 1.0)
        r = r * (1.0 - w_str) + cool_r * w_str
        g = g * (1.0 - w_str) + cool_g * w_str
        b = b * (1.0 - w_str) + cool_b * w_str

    if navy_guard:
        mx2 = np.maximum(np.maximum(r, g), b)
        mn2 = np.minimum(np.minimum(r, g), b)
        d2 = mx2 - mn2
        sat2 = np.where(mx2 > 1e-6, d2 / np.maximum(mx2, 1e-6), 0.0)
        n_mask = (hue >= 190.0) & (hue <= 248.0) & (mx2 <= 0.48) & (sat2 > 0.11)
        if np.any(n_mask):
            target_mn = mx2 * 0.90
            r = np.where(n_mask, np.maximum(r, target_mn), r)
            g = np.where(n_mask, np.maximum(g, target_mn), g)

    out = np.stack([r, g, b], axis=-1)
    return Image.fromarray((np.clip(out, 0.0, 1.0) * 255.0).astype(np.uint8))


def load_cc0_photo(
    filename: str,
    size: tuple[int, int] = (W, H),
    *,
    zoom: float = 1.0,
    cx: float = 0.5,
    cy: float = 0.5,
    blur: float = 0.0,
    brightness: float = 1.0,
    contrast: float = 1.05,
) -> Image.Image | None:
    cdir = find_cc0_dir()
    if cdir is None:
        return None
    p = cdir / filename
    if not p.exists():
        return None
    cache_key = f"{filename}:{brightness:.2f}:{contrast:.2f}"
    if cache_key not in _CC0_RAW_CACHE:
        _CC0_RAW_CACHE[cache_key] = cool_grade_photo(Image.open(p).convert("RGB"), brightness=brightness, contrast=contrast)
    src = _CC0_RAW_CACHE[cache_key]
    sw, sh = src.size
    ow, oh = size
    target_ratio = ow / float(oh)
    src_ratio = sw / float(sh)
    if src_ratio > target_ratio:
        base_h = float(sh)
        base_w = base_h * target_ratio
    else:
        base_w = float(sw)
        base_h = base_w / target_ratio
    vw = base_w / max(zoom, 1.0)
    vh = base_h / max(zoom, 1.0)
    x0 = max(0.0, min(sw - vw, sw * cx - vw / 2.0))
    y0 = max(0.0, min(sh - vh, sh * cy - vh / 2.0))
    im = src.transform(size, Image.AFFINE, (vw / ow, 0.0, x0, 0.0, vh / oh, y0), resample=Image.BILINEAR)
    if blur > 0.05:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    return im


def blend_photo_layer(base: Image.Image, photo: Image.Image | None, alpha: float | np.ndarray) -> Image.Image:
    if photo is None:
        return base
    b_arr = np.asarray(base, dtype=np.float32)
    p_arr = np.asarray(photo, dtype=np.float32)
    a = alpha[..., None] if isinstance(alpha, np.ndarray) and alpha.ndim == 2 else alpha
    out = b_arr * (1.0 - a) + p_arr * a
    return Image.fromarray(np.clip(out, 0.0, 255.0).astype(np.uint8))


def draw_snowflake(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, color=WHITE, alpha: float = 1.0, angle: float = 0.0, width: int = 1) -> None:
    if alpha <= 0.01 or r <= 1.0:
        return
    col = col_a(color, alpha)
    bw = max(1, int(width * 0.65))
    for k in range(6):
        a = angle + k * math.pi / 3.0
        ca, sa = math.cos(a), math.sin(a)
        d.line([(cx, cy), (cx + ca * r, cy + sa * r)], fill=col, width=width)
        if r >= 8.0:
            for frac in (0.56, 0.80):
                bx, by = cx + ca * r * frac, cy + sa * r * frac
                blen = r * (0.28 if frac < 0.7 else 0.18)
                for side in (-0.62, 0.62):
                    d.line([(bx, by), (bx + math.cos(a + side) * blen, by + math.sin(a + side) * blen)], fill=col, width=bw)


def draw_holly(d: ImageDraw.ImageDraw, cx: float, cy: float, scale: float = 1.0, alpha: float = 1.0) -> None:
    if alpha <= 0.01:
        return
    s = scale
    for sign in (-1.0, 1.0):
        pts = [
            (cx, cy),
            (cx + sign * 8 * s, cy - 8 * s),
            (cx + sign * 19 * s, cy - 11 * s),
            (cx + sign * 16 * s, cy - 3 * s),
            (cx + sign * 24 * s, cy + 1 * s),
            (cx + sign * 14 * s, cy + 7 * s),
            (cx + sign * 6 * s, cy + 4 * s),
        ]
        d.polygon(pts, fill=col_a(PINE, 0.95 * alpha), outline=col_a(HOLLY, alpha))
        d.line([(cx + sign * 2 * s, cy), (cx + sign * 19 * s, cy - 3 * s)], fill=col_a(GREEN, 0.65 * alpha), width=max(1, int(round(1.4 * s))))
    br = max(2.2, 3.8 * s)
    for ox, oy in [(-3.6 * s, 2.5 * s), (3.6 * s, 2.5 * s), (0.0, -2.8 * s)]:
        bx, by = cx + ox, cy + oy
        d.ellipse((bx - br, by - br, bx + br, by + br), fill=col_a(CRIMSON, alpha), outline=col_a(CRIMSON_DARK, alpha))
        hr = max(0.8, br * 0.30)
        d.ellipse((bx - br * 0.45, by - br * 0.45, bx - br * 0.45 + hr * 2, by - br * 0.45 + hr * 2), fill=col_a(WHITE, 0.75 * alpha))


def draw_star4(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float, color=WHITE, alpha: float = 1.0) -> None:
    if alpha <= 0.01 or r <= 1.0:
        return
    ri = r * 0.24
    pts = [(cx + math.cos(i * math.pi / 4.0) * (r if i % 2 == 0 else ri),
            cy + math.sin(i * math.pi / 4.0) * (r if i % 2 == 0 else ri)) for i in range(8)]
    d.polygon(pts, fill=col_a(color, alpha))


def _resolve_asset_dir() -> Path:
    env = os.environ.get("WCO_WORK_DIR")
    if env and (Path(env) / "japan.topojson").exists():
        return Path(env)
    for cand in [CACHE, Path("/working_dir/c_3974d5431e2ff123/work")]:
        if (cand / "japan.topojson").exists():
            return cand
    return CACHE


def ensure_assets() -> tuple[Path, Path, Path, Path, Path, np.ndarray, np.ndarray]:
    """Ensure japan.topojson, GSI tile mosaics, and Def A/B probability panels exist."""
    adir = _resolve_asset_dir()
    adir.mkdir(parents=True, exist_ok=True)
    topo = adir / "japan.topojson"
    if not topo.exists():
        url = "https://raw.githubusercontent.com/dataofjapan/land/master/japan.topojson"
        urllib.request.urlretrieve(url, topo)

    def fetch_gsi_mosaic(name: str, layer: str, ext: str, z: int, x0: int, y0: int, nx: int, ny: int) -> Path:
        out = adir / name
        meta_p = Path(str(out) + ".json")
        if out.exists() and meta_p.exists():
            return out
        canvas = Image.new("RGB", (nx * 256, ny * 256), (22, 22, 29) if layer == "seamlessphoto" else (0, 0, 0))
        for j in range(ny):
            for i in range(nx):
                x, y = x0 + i, y0 + j
                url = f"https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}"
                try:
                    with urllib.request.urlopen(url, timeout=15) as r:
                        im = Image.open(io.BytesIO(r.read()))
                        if im.mode == "RGBA":
                            bg = Image.new("RGB", im.size, (0, 0, 0))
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

    g6_p = fetch_gsi_mosaic("gsi_japan_photo_z6.jpg", "seamlessphoto", "jpg", 6, 54, 22, 5, 6)
    g6_h = fetch_gsi_mosaic("gsi_japan_hill_z6.png", "hillshademap", "png", 6, 54, 22, 5, 6)
    g7_p = fetch_gsi_mosaic("gsi_west_photo_z7.jpg", "seamlessphoto", "jpg", 7, 109, 49, 6, 4)
    g7_h = fetch_gsi_mosaic("gsi_west_hill_z7.png", "hillshademap", "png", 7, 109, 49, 6, 4)

    pA_path, pB_path = adir / "probA_panel.npy", adir / "probB_panel.npy"
    if not (pA_path.exists() and pB_path.exists()):
        imA = np.asarray(Image.open(PROJ / "thumbnails" / "candidates" / "A-monitor-split.jpg").convert("RGB"), np.float32) / 255.0
        for dst, x_slice in [(pA_path, slice(628, 932)), (pB_path, slice(948, 1252))]:
            panel = imA[142:632, x_slice]
            lum = 0.299 * panel[..., 0] + 0.587 * panel[..., 1] + 0.114 * panel[..., 2]
            prob = np.clip((lum - 0.17) / 0.78, 0.0, 1.0)
            np.save(dst, prob.astype(np.float32))
    return topo, g6_p, g6_h, g7_p, g7_h, np.load(pA_path), np.load(pB_path)


def decode_topojson(path: Path) -> list[np.ndarray]:
    tj = json.loads(path.read_text())
    sx, sy = tj["transform"]["scale"]
    tx, ty = tj["transform"]["translate"]
    arcs = []
    for arc in tj["arcs"]:
        pts = np.cumsum(np.asarray(arc, dtype=np.float64), axis=0)
        pts[:, 0] = pts[:, 0] * sx + tx
        pts[:, 1] = pts[:, 1] * sy + ty
        arcs.append(pts)

    def stitch_ring(arc_ids):
        segs = []
        for aid in arc_ids:
            a = arcs[~aid][::-1] if aid < 0 else arcs[aid]
            segs.append(a[:-1] if segs else a)
        return np.vstack(segs) if segs else np.zeros((0, 2))

    polys = []
    for geom in tj["objects"]["japan"]["geometries"]:
        if geom["type"] == "Polygon":
            r0 = stitch_ring(geom["arcs"][0])
            if len(r0) >= 3:
                polys.append(r0)
        elif geom["type"] == "MultiPolygon":
            for poly in geom["arcs"]:
                r0 = stitch_ring(poly[0])
                if len(r0) >= 3:
                    polys.append(r0)
    return polys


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


def sample_prob_to_view(view: MapView, prob_panel: np.ndarray) -> np.ndarray:
    sc = math.cos(math.radians(36.0))
    sk = 304.0 / (19.8 * sc)
    lat1d, lon1d = view.latlon_grid()
    sx = (lon1d - 127.0) * sc * sk
    sy = (45.9 - lat1d) * sk
    ph, pw = prob_panel.shape
    valid_x = (sx >= 0) & (sx <= pw - 1.001)
    valid_y = (sy >= 0) & (sy <= ph - 1.001)
    x0 = np.clip(np.floor(sx).astype(int), 0, pw - 2)
    y0 = np.clip(np.floor(sy).astype(int), 0, ph - 2)
    fx = np.clip(sx - x0, 0.0, 1.0)[None, :]
    fy = np.clip(sy - y0, 0.0, 1.0)[:, None]
    p00 = prob_panel[y0[:, None], x0[None, :]]
    p01 = prob_panel[y0[:, None], x0[None, :] + 1]
    p10 = prob_panel[y0[:, None] + 1, x0[None, :]]
    p11 = prob_panel[y0[:, None] + 1, x0[None, :] + 1]
    out = (p00 * (1 - fx) + p01 * fx) * (1 - fy) + (p10 * (1 - fx) + p11 * fx) * fy
    out *= (valid_y[:, None] & valid_x[None, :]).astype(np.float32)
    return np.clip((out - 0.055) / 0.945, 0.0, 1.0)


def rasterize_land(view: MapView, polys: list[np.ndarray], ss: int = 2) -> tuple[np.ndarray, np.ndarray]:
    W2, H2 = view.w * ss, view.h * ss
    mask = Image.new("L", (W2, H2), 0)
    edge = Image.new("L", (W2, H2), 0)
    dm, de = ImageDraw.Draw(mask), ImageDraw.Draw(edge)
    for ring in polys:
        x, y = view.xy(ring[:, 1], ring[:, 0])
        x *= ss
        y *= ss
        if x.max() < -10 or x.min() > W2 + 10 or y.max() < -10 or y.min() > H2 + 10:
            continue
        pts = list(zip(x.tolist(), y.tolist()))
        if len(pts) > 2:
            dm.polygon(pts, fill=255)
            de.line(pts + [pts[0]], fill=255, width=max(2, ss))
    mask = mask.resize((view.w, view.h), Image.LANCZOS)
    edge = edge.resize((view.w, view.h), Image.LANCZOS)
    return np.asarray(mask, np.float32) / 255.0, np.asarray(edge, np.float32) / 255.0


def build_base_map(view: MapView, polys, gsi_photo: Path, gsi_hill: Path, prob, snow_boost=1.0, urban_glow=False):
    mask, edge = rasterize_land(view, polys, ss=2)
    photo = sample_gsi_to_view(view, gsi_photo, Path(str(gsi_photo) + ".json"))
    hill = sample_gsi_to_view(view, gsi_hill, Path(str(gsi_hill) + ".json")).mean(axis=-1, keepdims=True)
    grey = photo.mean(axis=-1, keepdims=True)
    relief = (photo * 0.28 + grey * 0.72) * (0.55 + 0.70 * hill)
    land_dark = np.array([0.135, 0.145, 0.145], np.float32) + relief * np.array([0.112, 0.120, 0.120], np.float32)

    yy, xx = np.mgrid[0:view.h, 0:view.w].astype(np.float32)
    nx, ny = xx / view.w, yy / view.h
    r = np.hypot((nx - 0.62) * 1.15, (ny - 0.48) * 1.15)
    vig = np.clip(1.0 - 0.42 * (r ** 1.6), 0.35, 1.0)[..., None]
    ocean = OCEAN * (0.75 + 0.55 * vig)

    # 聖夜アンビエント（左上: モミの深緑、右上: ベルベット深紅、控えめに）
    glow_pine_tl = np.exp(-(((nx - 0.08) / 0.36) ** 2 + ((ny - 0.08) / 0.40) ** 2))[..., None]
    glow_red_tr = np.exp(-(((nx - 0.92) / 0.34) ** 2 + ((ny - 0.08) / 0.38) ** 2))[..., None]
    ocean = ocean + glow_pine_tl * np.array([0.012, 0.082, 0.052], np.float32) + glow_red_tr * np.array([0.088, 0.012, 0.028], np.float32)

    halo = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10)), np.float32)[..., None] / 255.0
    ocean = ocean + halo * np.array([0.038, 0.038, 0.050], np.float32)

    land = land_dark.copy()
    if prob is not None:
        p = np.clip((prob * snow_boost) ** 0.70, 0.0, 1.0)[..., None]
        snow_shaded = np.array([245 / 255.0, 247 / 255.0, 250 / 255.0], np.float32) * (0.86 + 0.18 * hill)
        land = land * (1.0 - p) + np.clip(snow_shaded, 0, 1) * p

    if urban_glow:
        ug = np.zeros((view.h, view.w), np.float32)
        for ulat, ulon, wgt in URBAN_CLUSTERS:
            ux, uy = (float(v) for v in view.xy(ulat, ulon))
            if -80 <= ux < view.w + 80 and -80 <= uy < view.h + 80:
                rad = 26.0 * (0.65 + 0.55 * wgt)
                d2 = ((xx - ux) ** 2 + (yy - uy) ** 2) / (rad * rad)
                ug = np.maximum(ug, wgt * np.exp(-d2 * 1.4))
        snow_mask = 0.0 if prob is None else np.clip(prob * 2.5, 0.0, 1.0)
        ug *= (1.0 - 0.8 * snow_mask)
        land += ug[..., None] * np.array([0.62, 0.06, 0.09], np.float32)

    m3, e3 = mask[..., None], edge[..., None]
    arr = ocean * (1.0 - m3) + land * m3
    edge_col = np.array([0.40, 0.42, 0.45], np.float32)
    arr = arr * (1.0 - 0.42 * e3) + edge_col * (0.42 * e3)

    im = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))
    dr = ImageDraw.Draw(im, "RGBA")
    for lon in range(125, 150, 5):
        gx = float(view.xy(36.0, lon)[0])
        if 0 <= gx < view.w:
            dr.line([(gx, 0), (gx, view.h)], fill=(156, 168, 164, 22), width=1)
    for lat in range(30, 48, 5):
        gy = float(view.xy(lat, 136.0)[1])
        if 0 <= gy < view.h:
            dr.line([(0, gy), (view.w, gy)], fill=(156, 168, 164, 22), width=1)
    return im


def draw_text(d, xy, s, size, kind="serif_b", fill=WHITE, anchor="la", alpha=1.0, stroke=0, stroke_col=(22, 22, 29)):
    if alpha <= 0.01:
        return
    a = int(255 * clamp01(alpha))
    f = get_font(kind, size)
    d.text(xy, s, font=f, fill=fill + (a,), anchor=anchor,
           stroke_width=stroke, stroke_fill=stroke_col + (int(a * 0.92),) if stroke else None)


def draw_dashed_line(d, p0, p1, fill, width=3, dash=14, gap=10):
    x0, y0 = p0
    x1, y1 = p1
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 1:
        return
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    s = 0.0
    while s < L:
        e = min(s + dash, L)
        d.line([(x0 + ux * s, y0 + uy * s), (x0 + ux * e, y0 + uy * e)], fill=fill, width=width)
        s += dash + gap


def draw_target_ring(d, cx, cy, r_base, color, alpha=1.0, pulse_phase=0.0, crosshair=False):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    pr = r_base * (1.0 + 1.35 * (pulse_phase % 1.0))
    pa = int(170 * alpha * (1.0 - (pulse_phase % 1.0)))
    if pa > 4:
        d.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], outline=color + (pa,), width=2)
    d.ellipse([cx - r_base - 2, cy - r_base - 2, cx + r_base + 2, cy + r_base + 2], outline=(0, 0, 0, int(a * 0.8)), width=5)
    d.ellipse([cx - r_base, cy - r_base, cx + r_base, cy + r_base], outline=color + (a,), width=3)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=color + (a,))
    if crosshair:
        c2 = color + (int(a * 0.75),)
        g, ln = r_base + 6, 12
        d.line([(cx - g - ln, cy), (cx - g, cy)], fill=c2, width=2)
        d.line([(cx + g, cy), (cx + g + ln, cy)], fill=c2, width=2)
        d.line([(cx, cy - g - ln), (cx, cy - g)], fill=c2, width=2)
        d.line([(cx, cy + g), (cx, cy + g + ln)], fill=c2, width=2)


def zoom_pan(im: Image.Image, z: float, cx_norm=0.5, cy_norm=0.5, out_size=(W, H)) -> Image.Image:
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


def _make_rounded_photo_card(filename: str, w: int, h: int, caption: str, *, cx: float = 0.5, cy: float = 0.45, zoom: float = 1.05) -> Image.Image | None:
    """銀霜枠・下部キャプション付きの丸角CC0写真インセットカードを事前生成する。"""
    photo = load_cc0_photo(filename, (w, h), zoom=zoom, cx=cx, cy=cy, brightness=1.18, contrast=1.14)
    if photo is None:
        return None
    card_im = photo.convert("RGBA")
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    # 下部キャプション帯（暗緑×固有灰）
    bar_h = 38
    od.rectangle((0, h - bar_h, w, h), fill=(18, 22, 20, 220))
    od.line([(0, h - bar_h), (w, h - bar_h)], fill=col_a(HOLLY, 0.85), width=2)
    draw_text(od, (w / 2, h - bar_h / 2), caption, 19, kind="sans_b", fill=WHITE, anchor="mm", stroke=2)
    # 繊細な銀霜外枠
    od.rounded_rectangle((1, 1, w - 2, h - 2), radius=12, outline=col_a(SILVER, 0.72), width=2)
    card_im.alpha_composite(ov)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=12, fill=255)
    card_im.putalpha(mask)
    return card_im


class WhiteChristmasOpening:
    def __init__(self):
        timing_p = HERE / "voice" / "timing.json"
        if not timing_p.exists():
            timing_p = Path("/working_dir/c_3974d5431e2ff123/work/voice/timing.json")
        self.meta = json.loads(timing_p.read_text(encoding="utf-8"))
        self.total = self.meta["total"]
        self.cuts = self.meta["cuts"]
        self.lines = self.meta["lines"]
        self.L = {l["key"]: l for l in self.lines}

        topo, g6_p, g6_h, g7_p, g7_h, self.probA, self.probB = ensure_assets()
        self.polys = decode_topojson(topo)

        self.v_jp = MapView(W, H, lon_min=114.2, lon_span=33.2, lat_max=46.15, lat0=36.0)
        pA_jp = sample_prob_to_view(self.v_jp, self.probA)
        pB_jp = sample_prob_to_view(self.v_jp, self.probB)
        jp_A_raw = build_base_map(self.v_jp, self.polys, g6_p, g6_h, pA_jp, snow_boost=1.08)
        jp_B_raw = build_base_map(self.v_jp, self.polys, g6_p, g6_h, pB_jp, snow_boost=1.08)
        jp_B_pop_raw = build_base_map(self.v_jp, self.polys, g6_p, g6_h, pB_jp, snow_boost=1.08, urban_glow=True)

        # Cut 1 & Cut 4: CC0 クリスマス玉ボケ写真を左余白〜周辺へ滑らかに溶け込ませる
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx, ny = xx / float(W), yy / float(H)
        bokeh = load_cc0_photo("cc0_bokeh.jpg", (W, H), blur=1.8, brightness=1.06, contrast=1.10)
        if bokeh is not None:
            left_fade = np.clip((0.54 - nx) / 0.24, 0.0, 1.0)
            c1_mask = np.clip(0.05 + 0.26 * left_fade, 0.0, 0.31).astype(np.float32)
            self.jp_A = blend_photo_layer(jp_A_raw, bokeh, c1_mask)
            self.jp_B = blend_photo_layer(jp_B_raw, bokeh, c1_mask)
            c4_mask = np.clip(0.04 + 0.14 * left_fade, 0.0, 0.18).astype(np.float32)
            self.jp_B_pop = blend_photo_layer(jp_B_pop_raw, bokeh, c4_mask)
        else:
            self.jp_A, self.jp_B, self.jp_B_pop = jp_A_raw, jp_B_raw, jp_B_pop_raw

        self.v_end = MapView(W, H, lon_min=118.2, lon_span=34.6, lat_max=45.85, lat0=36.0)
        self.end_A = build_base_map(self.v_end, self.polys, g6_p, g6_h, sample_prob_to_view(self.v_end, self.probA), snow_boost=1.10)
        self.end_B = build_base_map(self.v_end, self.polys, g6_p, g6_h, sample_prob_to_view(self.v_end, self.probB), snow_boost=1.10)

        self.v_west = MapView(W, H, lon_min=127.6, lon_span=15.8, lat_max=38.45, lat0=34.6)
        self.west_A = build_base_map(self.v_west, self.polys, g7_p, g7_h, sample_prob_to_view(self.v_west, self.probA), snow_boost=1.18)

        self.v_tyo = MapView(960, H, lon_min=137.45, lon_span=4.6, lat_max=37.75, lat0=35.69)
        self.tyo_B = build_base_map(self.v_tyo, self.polys, g7_p, g7_h, sample_prob_to_view(self.v_tyo, self.probB), snow_boost=1.0)

        self.v_spk = MapView(960, H, lon_min=138.75, lon_span=5.2, lat_max=45.15, lat0=43.06)
        self.spk_B = build_base_map(self.v_spk, self.polys, g6_p, g6_h, sample_prob_to_view(self.v_spk, self.probB), snow_boost=1.12)

        # Cut 3 東京側インセット: 2024-12-23 撮影の東京タワークリスマスライトアップ（CC0）
        self.tokyo_xmas_card = _make_rounded_photo_card(
            "cc0_tokyo_tower_xmas.jpg", 344, 218, "雪のない東京の聖夜（東京タワー）", cx=0.50, cy=0.38, zoom=1.12
        )
        # Cut 5 左余白の雪が積もったクリスマスツリー写真マスク（右の日本地図には被らず左の聖夜空間へ溶け込む）
        left_zone = np.clip((0.50 - nx) / 0.22, 0.0, 1.0)
        v_soft = np.clip(1.0 - np.abs(ny - 0.48) * 0.50, 0.58, 1.0)
        self.c5_tree_mask = (0.42 * left_zone * v_soft).astype(np.float32)

        rng = np.random.default_rng(1225)
        self.snow_x0 = rng.uniform(0, W, 52)
        self.snow_y0 = rng.uniform(0, H, 52)
        self.snow_vx = rng.uniform(-20, -6, 52)
        self.snow_vy = rng.uniform(22, 54, 52)
        self.snow_r = rng.uniform(1.6, 3.6, 52)
        self.snow_a = rng.uniform(42, 118, 52)
        self.snow_crystal = (np.arange(52) % 7 == 0)

    def draw_snow_motes(self, d, t: float, alpha_mult=1.0):
        if alpha_mult <= 0.02:
            return
        xs = (self.snow_x0 + self.snow_vx * t) % W
        ys = (self.snow_y0 + self.snow_vy * t) % (H - 34)
        for idx, (x, y, r, a, is_c) in enumerate(zip(xs, ys, self.snow_r, self.snow_a, self.snow_crystal)):
            aa = clamp01((a / 255.0) * alpha_mult)
            if aa > 0.02:
                if is_c:
                    draw_snowflake(d, float(x), float(y), float(r * 2.5), color=WHITE, alpha=aa * 0.85, angle=t * 0.4 + idx, width=1)
                else:
                    d.ellipse([x - r, y - r, x + r, y + r], fill=col_a(WHITE, aa))

    def draw_christmas_chrome(self, d: ImageDraw.ImageDraw, t: float) -> None:
        """上端リボン(y=0..4)＋繊細なフェアリーライト(y=5..21)。ビューファインダー(y=34..)の上へ収める。"""
        seg = 120
        for sx in range(0, W, seg):
            col_seg = CRIMSON if (sx // seg) % 2 == 0 else HOLLY
            d.rectangle((sx, 0, min(sx + seg, W), 4), fill=col_a(col_seg, 0.88))
        d.line([(0, 4), (W, 4)], fill=col_a(SILVER, 0.35), width=1)

        wire_pts = [(lx, ly - 2) for lx, ly, _, _, _ in _FAIRY_LIGHTS]
        d.line([(0, 6)] + wire_pts + [(W, 6)], fill=col_a(GARLAND_WIRE, 0.65), width=1)
        for lx, ly, lcol, freq, phase in _FAIRY_LIGHTS:
            tw = 0.58 + 0.42 * math.sin(t * freq + phase)
            d.ellipse((lx - 9, ly - 9, lx + 9, ly + 9), fill=col_a(lcol, 0.16 * tw))
            d.ellipse((lx - 5, ly - 5, lx + 5, ly + 5), fill=col_a(lcol, 0.34 * tw))
            d.ellipse((lx - 2.6, ly - 2.6, lx + 2.6, ly + 2.6), fill=col_a(lcol, 0.92 * tw))
            d.ellipse((lx - 1.1, ly - 1.1, lx + 1.1, ly + 1.1), fill=col_a(WHITE, 0.85 * tw))

    def draw_viewfinder(self, d, t: float):
        c = (176, 186, 182, 102)
        pad, clen = 34, 28
        for x0, y0, dx, dy in [(pad, pad, 1, 1), (W - pad, pad, -1, 1), (pad, H - 56, 1, -1), (W - pad, H - 56, -1, -1)]:
            d.line([(x0, y0), (x0 + dx * clen, y0)], fill=c, width=2)
            d.line([(x0, y0), (x0, y0 + dy * clen)], fill=c, width=2)
        a = ramp(t, 0.15, 0.35)
        if a > 0.01:
            pulse = 0.55 + 0.45 * math.sin(t * 3.8)
            d.ellipse([54, 50, 68, 64], fill=(217, 20, 30, int(255 * a * pulse)))
            draw_text(d, (80, 44), "METEO-1225  //  12月25日 観測記録", 22, kind="sans_b", fill=(212, 218, 222), alpha=a * 0.92, stroke=2)
            draw_snowflake(d, 488, 57, 8.5, color=SILVER, alpha=0.80 * a, angle=t * 0.35, width=1)

    def render_cut1(self, t: float, a: float, b: float) -> Image.Image:
        t_an, t_fl = self.L["anomaly"]["start"], self.L["flip"]["start"]
        sweep_start, sweep_dur = t_fl + 1.65, 2.25
        su = ease((t - sweep_start) / sweep_dur)
        scan_x = int(760 + (1860 - 760) * su)

        if su <= 0.0:
            base = self.jp_A.copy()
        elif su >= 1.0:
            base = self.jp_B.copy()
        else:
            out = np.asarray(self.jp_A).copy()
            out[:, :scan_x] = np.asarray(self.jp_B)[:, :scan_x]
            base = Image.fromarray(out)

        im = base.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_snow_motes(d, t, 0.88)

        if 0.0 < su < 1.0:
            beam_a = math.sin(math.pi * su)
            for dx, w_a in [(-24, 18), (-12, 42), (-4, 90), (0, 235), (4, 90), (12, 42)]:
                xx = scan_x + dx
                if 0 <= xx < W:
                    d.line([(xx, 76), (xx, H - 64)], fill=(217, 20, 30, int(w_a * beam_a)), width=3)
            draw_text(d, (min(scan_x + 16, W - 260), 140), "定義B 切替中", 24, kind="sans_b", fill=(255, 112, 118), alpha=beam_a, stroke=3)

        pill_a = ramp(t, 0.25, 0.35)
        if pill_a > 0.01:
            px0, py0, pw, ph = W - 490, 44, 434, 68
            is_b = su >= 0.45
            bg_c = (140, 14, 21, int(235 * pill_a)) if is_b else (0, 64, 192, int(230 * pill_a))
            ol_c = (217, 20, 30, int(245 * pill_a)) if is_b else (102, 152, 255, int(230 * pill_a))
            d.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=10, fill=bg_c, outline=ol_c, width=2)
            lbl = "定義B：地面が白い (積雪1cm+)" if is_b else "定義A：雪が降った (24・25日)"
            draw_text(d, (px0 + pw / 2, py0 + ph / 2), lbl, 26, kind="sans_b", fill=WHITE, anchor="mm", alpha=pill_a)
            draw_holly(d, px0 + pw - 16, py0 + 10, scale=0.68, alpha=0.92 * pill_a)

        ta_head = 0.88 + 0.12 * ramp(t, 0.0, 0.30)
        draw_text(d, (62, 138), "12月25日", 46, kind="sans_b", fill=ICE, alpha=ta_head, stroke=4)
        draw_text(d, (62, 198), "クリスマスの", 78, kind="serif_b", fill=WHITE, alpha=ta_head, stroke=6)
        draw_text(d, (62, 290), "日本地図", 92, kind="serif_b", fill=WHITE, alpha=ta_head, stroke=7)

        t_ihen = t_an + 2.85
        if t >= t_ihen:
            k, ia = pop(t, t_ihen), ramp(t, t_ihen, 0.14)
            bw, bh = int(186 * k), int(86 * k)
            cx, cy = 468 + 93, 298 + 43
            d.rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2],
                        fill=CRIMSON_DARK + (int(235 * ia),), outline=(255, 82, 88, int(245 * ia)), width=3)
            draw_text(d, (cx, cy), "異 変", int(52 * k), kind="serif_b", fill=WHITE, anchor="mm", alpha=ia)

        ca = ramp(t, t_fl + 0.65, 0.35)
        if ca > 0.01:
            d.line([(62, 434), (660, 434)], fill=col_a(HOLLY, 0.65 * ca), width=2)
            draw_text(d, (62, 456), "65年で一度も無し（47県庁所在地）", 30, kind="sans_b", fill=SLATE, alpha=ca, stroke=3)
            draw_text(d, (66, 514), "定義A（降った）", 26, kind="sans_b", fill=ICE, alpha=ca, stroke=3)
            c_a = (170, 190, 210) if su > 0.65 else WHITE
            draw_text(d, (66, 554), "3", 104, kind="sans_b", fill=c_a, alpha=ca, stroke=6)
            draw_text(d, (136, 616), "都市", 36, kind="sans_b", fill=c_a, alpha=ca, stroke=4)
            if su > 0.15:
                ba = ramp(t, sweep_start + 0.3, 0.35)
                draw_text(d, (254, 588), "→", 72, kind="sans_b", fill=CRIMSON, alpha=ba, stroke=5)
                val = int(round(3 + 18 * ease_out(min(1.0, (su - 0.15) / 0.78))))
                kp = pop(t, sweep_start + sweep_dur - 0.15) if su >= 0.92 else 1.0
                draw_text(d, (356, 514), "定義B（地面が白い）", 26, kind="sans_b", fill=(255, 122, 126), alpha=ba, stroke=3)
                draw_text(d, (356, 550), f"{val}", int(116 * kp), kind="sans_b", fill=CRIMSON if val >= 21 else WHITE, alpha=ba, stroke=7)
                w_num = get_font("sans_b", int(116 * kp)).getlength(f"{val}")
                draw_text(d, (356 + w_num + 12, 618), "都市", 40, kind="sans_b", fill=WHITE, alpha=ba, stroke=4)
                if su > 0.75:
                    sa = ramp(t, sweep_start + sweep_dur * 0.75, 0.35)
                    draw_text(d, (66, 718), "新潟 67% → 27%    仙台 53% → 20%", 28, kind="sans_b", fill=(220, 220, 228), alpha=sa, stroke=3)

        la = ramp(t, 0.15, 0.35)
        if la > 0.01:
            lx0, ly0, lw = W - 340, H - 182, 260
            for k_i in range(lw):
                frac = (k_i / (lw - 1)) ** 0.72
                d.line([(lx0 + k_i, ly0), (lx0 + k_i, ly0 + 14)],
                       fill=(int(34 + 211 * frac), int(34 + 213 * frac), int(42 + 208 * frac), int(235 * la)))
            d.rectangle([lx0, ly0, lx0 + lw, ly0 + 14], outline=(120, 120, 134, int(180 * la)), width=1)
            draw_text(d, (lx0, ly0 - 24), "確率 0%", 19, kind="sans_b", fill=SLATE, alpha=la, stroke=2)
            draw_text(d, (lx0 + lw, ly0 - 24), "100%", 19, kind="sans_b", fill=WHITE, anchor="ra", alpha=la, stroke=2)

        im.alpha_composite(ov)
        return im

    def render_cut2(self, t: float, a: float, b: float) -> Image.Image:
        u = (t - a) / max(b - a, 1e-6)
        z, cx_n, cy_n = 1.0 + 0.08 * ease(u), 0.52 - 0.03 * ease(u), 0.50 + 0.015 * ease(u)
        base = zoom_pan(self.west_A, z, cx_n, cy_n)
        vw, vh = W / z, H / z
        x0 = max(0.0, min(W - vw, W * cx_n - vw / 2))
        y0 = max(0.0, min(H - vh, H * cy_n - vh / 2))

        def P(lat, lon):
            px, py = (float(v) for v in self.v_west.xy(lat, lon))
            return (px - x0) * W / vw, (py - y0) * H / vh

        im = base.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_snow_motes(d, t, 0.75)

        t_q = self.L["question"]["start"]
        t_ans = self.L["answer"]["start"]
        t_an = self.L["anomaly"]["start"]
        tx, ty = P(*CITIES["東京"])
        fx, fy = P(*CITIES["福岡"])
        ans = ramp(t, t_ans + 0.55, 0.25)  # 「南の福岡です」で答えを開ける

        lat_a = ramp(t, a + 0.35, 0.45)
        if lat_a > 0.01:
            draw_dashed_line(d, (160, ty), (W - 70, ty), (180, 180, 192, int(155 * lat_a)), width=2, dash=14, gap=10)
            draw_text(d, (W - 76, ty - 12), "北緯 35.7°", 30, kind="sans_b", fill=(210, 210, 218), anchor="rs", alpha=lat_a, stroke=3)
            draw_dashed_line(d, (160, fy), (W - 70, fy), (255, 86, 92, int(195 * lat_a)), width=2, dash=14, gap=10)
            draw_text(d, (W - 76, fy + 10), "北緯 33.6°（南）", 30, kind="sans_b", fill=(255, 122, 126), anchor="ra", alpha=lat_a, stroke=3)

        ta = ramp(t, t_q + 0.45, 0.30)
        if ta > 0.01:
            draw_target_ring(d, tx, ty, 24, (196, 196, 206), alpha=ta)
            draw_text(d, (tx + 32, ty - 28), "東京", 58, kind="serif_b", fill=WHITE, alpha=ta, stroke=6)
            if ans > 0.01:
                draw_text(d, (min(tx + 32, W - 380), ty + 40), "59年で 5%", 40, kind="sans_b", fill=(218, 218, 226), alpha=ans, stroke=5)

        fa = ramp(t, t_q + 0.85, 0.30)
        if fa > 0.01:
            if ans > 0.01:
                glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(glow).ellipse([fx - 54, fy - 54, fx + 54, fy + 54], fill=(217, 20, 30, int(115 * ans)))
                im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
                draw_target_ring(d, fx, fy, 30 * pop(t, t_ans + 0.55), CRIMSON, alpha=ans, pulse_phase=(t - t_ans) * 0.75, crosshair=True)
                draw_text(d, (max(56.0, fx - 240), fy + 40), "59年で 27%", 44, kind="sans_b", fill=(255, 92, 96), anchor="la", alpha=ans, stroke=5)
            else:
                draw_target_ring(d, fx, fy, 24, (196, 196, 206), alpha=fa)
            f_col = tuple(int(245 + (c - 245) * ans) for c in (255, 92, 96))
            draw_text(d, (fx - 46, fy - 34), "福岡", 64, kind="serif_b", fill=f_col, anchor="ra", alpha=fa, stroke=6)

        mx, my = (tx + fx) / 2, (ty + fy) / 2 - 125
        tq = t_q + 3.0
        if t >= tq and ans < 0.99:
            draw_text(d, (mx, my), "どちら？", int(64 * pop(t, tq)), kind="serif_b", fill=AMBER, anchor="mm",
                      alpha=ramp(t, tq, 0.20) * (1.0 - ans), stroke=7)
        if ans > 0.01:
            arc_u = ease((t - (t_ans + 0.75)) / 0.85)
            pts = [(tx + (fx - tx) * (k / 40), ty + (fy - ty) * (k / 40) - 95.0 * math.sin(math.pi * k / 40))
                   for k in range(int(40 * arc_u) + 1)]
            if len(pts) >= 2:
                d.line(pts, fill=(217, 20, 30, 235), width=4)
            draw_text(d, (mx, my), "南の福岡が およそ5倍", int(58 * pop(t, t_ans + 0.55)), kind="serif_b", fill=AMBER, anchor="mm",
                      alpha=ans, stroke=7)

        ha = ramp(t, a + 0.10, 0.30)
        draw_text(d, (62, 124), "クリスマスに雪が降りやすいのは？", 62, kind="serif_b", fill=WHITE, alpha=ha, stroke=6)
        draw_text(d, (62, 206), "北の東京  それとも  南の福岡", 40, kind="sans_b", fill=ICE, alpha=ha, stroke=4)

        t_ihen = t_an + 2.45  # 「異変が」の所で判子
        if t >= t_ihen:
            k, ia = pop(t, t_ihen), ramp(t, t_ihen, 0.14)
            bw, bh = int(232 * k), int(108 * k)
            cx, cy = 62 + 116, 286 + 54
            d.rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2],
                        fill=CRIMSON_DARK + (int(235 * ia),), outline=(255, 82, 88, int(245 * ia)), width=3)
            draw_text(d, (cx, cy), "異 変", int(66 * k), kind="serif_b", fill=WHITE, anchor="mm", alpha=ia)
        im.alpha_composite(ov)
        return im

    def render_cut3(self, t: float, a: float, b: float) -> Image.Image:
        t_ts = self.L["tokyo_sapporo"]["start"]
        t_spk = t_ts + 3.55
        u_l = (t - a) / max(b - a, 1e-6)
        u_r = max(0.0, (t - t_spk) / max(b - t_spk, 1e-6))
        zl, zr = 1.0 + 0.09 * ease(u_l), 1.0 + 0.09 * ease(u_r)
        left_bg = zoom_pan(self.tyo_B, zl, 0.50, 0.50, out_size=(960, H))
        right_bg = zoom_pan(self.spk_B, zr, 0.50, 0.50, out_size=(960, H))

        def P_half(view, lat, lon, z_val, x_off=0):
            px, py = (float(v) for v in view.xy(lat, lon))
            vw, vh = 960.0 / z_val, H / z_val
            return x_off + (px - (960.0 - vw) / 2.0) * 960.0 / vw, (py - (H - vh) / 2.0) * H / vh

        r_rev = ease((t - (t_spk - 0.15)) / 0.45)
        dark_r = Image.fromarray((np.asarray(right_bg, np.float32) * (0.15 + 0.85 * r_rev)).astype(np.uint8)) if r_rev < 1.0 else right_bg
        base = Image.new("RGB", (W, H), DARK_BG)
        base.paste(left_bg, (0, 0))
        base.paste(dark_r, (960, 0))

        im = base.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        scrim = np.zeros((340, W, 4), np.uint8)
        for yy in range(340):
            scrim[yy, :, 0:3] = [22, 22, 29]
            scrim[yy, :, 3] = int(205 * (1.0 - yy / 340.0) ** 1.3)
        im.alpha_composite(Image.fromarray(scrim, "RGBA"), (0, 0))
        d.line([(960, 0), (960, H - 30)], fill=col_a(SILVER, 0.68), width=3)

        la = ramp(t, a + 0.15, 0.30)
        tx, ty = P_half(self.v_tyo, *CITIES["東京"], zl, x_off=0)
        draw_target_ring(d, tx, ty, 32, CRIMSON, alpha=la, pulse_phase=(t - a) * 0.65, crosshair=True)
        draw_text(d, (tx + 46, ty - 22), "東京", 44, kind="serif_b", fill=WHITE, alpha=la, stroke=5)
        draw_text(d, (64, 122), "東京｜12月25日の積雪（定義B）", 32, kind="sans_b", fill=SLATE, alpha=la, stroke=4)
        k1 = pop(t, t_ts + 1.95) if t >= t_ts + 1.95 else 1.0
        draw_text(d, (64, 178), "115年で", 56, kind="serif_b", fill=WHITE, alpha=la, stroke=6)
        draw_text(d, (318, 166), "たった1回", int(76 * k1), kind="serif_b", fill=CRIMSON, alpha=la, stroke=7)
        ya = ramp(t, t_ts + 2.35, 0.30)
        if ya > 0.01:
            d.rounded_rectangle([64, 272, 370, 320], radius=6, fill=(22, 22, 29, int(232 * ya)), outline=(180, 70, 75, int(200 * ya)), width=2)
            draw_text(d, (84, 296), "最後の積雪：████年", 24, kind="sans_b", fill=(236, 204, 206), anchor="lm", alpha=ya)

        # 東京側右下の太平洋余白に、実際の東京タワークリスマスライトアップ(CC0・12/23撮影)を配置
        ia_card = ramp(t, t_ts + 0.55, 0.45)
        if self.tokyo_xmas_card is not None and ia_card > 0.02:
            card_im = self.tokyo_xmas_card
            if ia_card < 0.99:
                card_im = card_im.copy()
                card_im.putalpha(card_im.split()[-1].point(lambda v: int(v * ia_card)))
            im.alpha_composite(card_im, (588, 678))

        ra = ramp(t, t_spk - 0.05, 0.30)
        if ra > 0.01:
            sx, sy = P_half(self.v_spk, *CITIES["札幌"], zr, x_off=960)
            draw_target_ring(d, sx, sy, 32, (0, 85, 255), alpha=ra, pulse_phase=(t - t_spk) * 0.65, crosshair=True)
            draw_text(d, (sx + 46, sy - 22), "札幌", 44, kind="serif_b", fill=WHITE, alpha=ra, stroke=6)
            draw_text(d, (1024, 122), "札幌｜12月25日の積雪（定義B）", 32, kind="sans_b", fill=ICE, alpha=ra, stroke=4)
            k2 = pop(t, t_spk + 2.05) if t >= t_spk + 2.05 else 1.0
            draw_text(d, (1024, 178), "136年間", 56, kind="serif_b", fill=WHITE, alpha=ra, stroke=6)
            draw_text(d, (1288, 166), "毎年", int(82 * k2), kind="serif_b", fill=ICE, alpha=ra, stroke=7)
            d.rounded_rectangle([1024, 272, 1345, 320], radius=6, fill=(0, 58, 178, int(225 * ra)), outline=(102, 152, 255, int(220 * ra)), width=2)
            draw_text(d, (1044, 296), "観測開始以来 100% 積雪", 24, kind="sans_b", fill=WHITE, anchor="lm", alpha=ra)

        self.draw_snow_motes(d, t, 0.60)
        im.alpha_composite(ov)
        return im

    def render_cut4(self, t: float, a: float, b: float) -> Image.Image:
        t_pop, t_tr = self.L["population"]["start"], self.L["trend"]["start"]
        phase_b = ease((t - (t_tr - 0.25)) / 0.50)
        base_arr = np.asarray(self.jp_B_pop, np.float32) * (1.0 - 0.52 * phase_b)
        im = Image.fromarray(base_arr.astype(np.uint8)).convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_snow_motes(d, t, 0.55)

        pa = ramp(t, a + 0.15, 0.35) * (1.0 - phase_b)
        if pa > 0.01:
            cu = ease_out((t - (t_pop + 0.15)) / 2.1)
            n_st, n_pop = int(round(158 * cu)), int(round(12614 * cu))
            draw_text(d, (62, 130), "全国実測データ × 居住人口", 34, kind="sans_b", fill=ICE, alpha=pa, stroke=4)
            draw_text(d, (62, 186), f"気象庁 {n_st} 地点", 72, kind="serif_b", fill=WHITE, alpha=pa, stroke=6)
            draw_text(d, (62, 276), f"人口 1億{n_pop % 10000:04d}万人" if n_pop >= 10000 else f"人口 {n_pop:,}万人",
                      58, kind="serif_b", fill=AMBER, alpha=pa, stroke=6)
            draw_text(d, (64, 356), "令和2年国勢調査 1kmメッシュ重ね合わせ", 26, kind="sans_b", fill=SLATE, alpha=pa, stroke=3)
            d.ellipse([66, 412, 86, 432], fill=(217, 20, 30, int(235 * pa)))
            draw_text(d, (98, 422), "雪が積もらない大都市圏（人口集中域）", 24, kind="sans_b", fill=(244, 244, 240), anchor="lm", alpha=pa, stroke=3)

            t_red = t_pop + 3.45
            if t >= t_red:
                ra = ramp(t, t_red, 0.18) * (1.0 - phase_b)
                kr = pop(t, t_red)
                rx0, ry0, rw, rh = 62, 500, 620, 214
                d.rounded_rectangle([rx0, ry0, rx0 + rw, ry0 + rh], radius=12, fill=(22, 22, 29, int(238 * ra)), outline=CRIMSON + (int(235 * ra),), width=3)
                draw_text(d, (rx0 + 28, ry0 + 24), "30年間 積雪ゼロ地域に住む日本人", 28, kind="sans_b", fill=(244, 244, 240), alpha=ra)
                bx, by, bw, bh = rx0 + 28, ry0 + 82, int(280 * kr), 84
                d.rectangle([bx, by, bx + bw, by + bh], fill=(34, 34, 42, int(255 * ra)), outline=(220, 44, 52, int(230 * ra)), width=2)
                draw_text(d, (bx + bw / 2, by + bh / 2), "非 公 開", 34, kind="serif_b", fill=(140, 148, 160), anchor="mm", alpha=ra)
                draw_text(d, (bx + bw + 18, by + 16), "%", 64, kind="sans_b", fill=WHITE, alpha=ra, stroke=4)
                draw_text(d, (bx + bw + 104, by - 2), "？", int(86 * kr), kind="serif_b", fill=CRIMSON, alpha=ra, stroke=5)
                draw_text(d, (rx0 + 28, ry0 + 176), "※ 大半の居住地が30年積雪ゼロ（正確な割合は本編で）", 20, kind="sans_b", fill=SLATE, alpha=ra)

        if phase_b > 0.01:
            draw_text(d, (62, 168), "温暖化なのに", 76, kind="serif_b", fill=WHITE, alpha=phase_b, stroke=6)
            draw_text(d, (62, 266), "聖夜の積雪は", 76, kind="serif_b", fill=WHITE, alpha=phase_b, stroke=6)
            draw_text(d, (62, 368), "減っていない？", 80, kind="serif_b", fill=CRIMSON, alpha=phase_b, stroke=7)
            draw_text(d, (66, 488), "1961年 → 2025年（65年間）", 32, kind="sans_b", fill=AMBER, alpha=phase_b, stroke=4)
            draw_text(d, (66, 536), "全国47県庁所在地・12月25日の積雪観測率", 26, kind="sans_b", fill=SLATE, alpha=phase_b, stroke=3)

            cx0, cy0, cw, ch = 664, 152, 1188, 690
            d.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=14, fill=(22, 22, 29, int(242 * phase_b)), outline=col_a(HOLLY, 0.72 * phase_b), width=2)
            draw_text(d, (cx0 + 36, cy0 + 28), "12月25日 積雪観測率の65年推移（気象庁実測）", 30, kind="sans_b", fill=WHITE, alpha=phase_b)

            px0, py0, px1, py1 = cx0 + 112, cy0 + 118, cx0 + cw - 60, cy0 + ch - 92
            pw, ph = px1 - px0, py1 - py0
            for k_i in range(5):
                gy = py0 + ph * k_i / 4
                d.line([(px0, gy), (px1, gy)], fill=(82, 82, 94, int(115 * phase_b)), width=1)
                d.rectangle([cx0 + 28, gy - 11, cx0 + 94, gy + 11], fill=(38, 38, 46, int(230 * phase_b)))
            draw_text(d, (cx0 + 30, py0 - 32), "実測値（非公開）", 18, kind="sans_b", fill=SLATE, anchor="lm", alpha=phase_b)

            xs = [px0 + pw * i / (len(DECADES) - 1) for i in range(len(DECADES))]
            for x_v, lbl in zip(xs, DECADES):
                draw_text(d, (x_v, py1 + 22), lbl, 26, kind="sans_b", fill=(212, 212, 220), anchor="ma", alpha=phase_b)
            ys = [py1 - (v / 26.0) * ph for v in DECADE_B]

            exp_u = ease((t - (t_tr + 0.55)) / 1.2)
            if exp_u > 0.01:
                ex0, ey0, ex1, ey1 = xs[0], ys[0], xs[-1], py1 - (4.2 / 26.0) * ph
                draw_dashed_line(d, (ex0, ey0), (ex0 + (ex1 - ex0) * exp_u, ey0 + (ey1 - ey0) * exp_u),
                                 (158, 158, 170, int(195 * phase_b)), width=4, dash=14, gap=10)
                if exp_u > 0.7:
                    draw_text(d, (ex1 - 8, ey1 + 18), "予想：温暖化で減少 ↘", 26, kind="sans_b",
                              fill=(182, 182, 194), anchor="ra", alpha=ramp(t, t_tr + 1.2, 0.35) * phase_b)

            line_u = ease((t - (t_tr + 1.75)) / 2.55)
            if line_u > 0.01:
                seg_f = line_u * (len(xs) - 1)
                seg_i = int(seg_f)
                pts_draw = [(xs[i], ys[i]) for i in range(min(seg_i + 1, len(xs)))]
                if seg_i < len(xs) - 1:
                    frac = seg_f - seg_i
                    pts_draw.append((xs[seg_i] + (xs[seg_i + 1] - xs[seg_i]) * frac, ys[seg_i] + (ys[seg_i + 1] - ys[seg_i]) * frac))
                if len(pts_draw) >= 2:
                    d.line(pts_draw, fill=(217, 20, 30, int(95 * phase_b)), width=14)
                    d.line(pts_draw, fill=CRIMSON + (int(255 * phase_b),), width=6)
                for i in range(min(seg_i + 1, len(xs))):
                    d.ellipse([xs[i] - 9, ys[i] - 9, xs[i] + 9, ys[i] + 9], fill=CRIMSON + (int(255 * phase_b),), outline=WHITE + (int(240 * phase_b),), width=2)
                t_end = t_tr + 4.30
                if t >= t_end:
                    ka = ramp(t, t_end, 0.22) * phase_b
                    draw_target_ring(d, xs[-1], ys[-1], 24, CRIMSON, alpha=ka, pulse_phase=(t - t_end) * 0.9)
                    draw_text(d, (xs[-1] - 10, ys[-1] - 62), "実測：ほぼ横ばい！？", int(42 * pop(t, t_end)),
                              kind="serif_b", fill=AMBER, anchor="rs", alpha=ka, stroke=5)

        im.alpha_composite(ov)
        return im

    def render_cut5(self, t: float, a: float, b: float) -> Image.Image:
        u = (t - a) / max(b - a, 1e-6)
        t_pr = self.L["promise"]["start"]
        z = 1.0 + 0.10 * ease(u)
        base = zoom_pan(Image.blend(self.end_A, self.end_B, 0.35 + 0.35 * math.sin(u * math.pi)), z, 0.56, 0.50)

        # 左の暗部空間へ 雪が積もったクリスマスツリー近景(CC0)を緩やかなズームで溶け込ませる
        tree_bg = load_cc0_photo(
            "cc0_snow_tree_breslauer.jpg",
            (W, H),
            zoom=1.08 + 0.07 * ease(u),
            cx=0.46,
            cy=0.44,
            blur=0.6,
            brightness=1.02,
            contrast=1.10,
        )
        if tree_bg is not None:
            base = blend_photo_layer(base, tree_bg, self.c5_tree_mask * ramp(t, a, 0.65))

        vw, vh = W / z, H / z
        x0 = max(0.0, min(W - vw, W * 0.56 - vw / 2))
        y0 = max(0.0, min(H - vh, H * 0.50 - vh / 2))

        def P(lat, lon):
            px, py = (float(v) for v in self.v_end.xy(lat, lon))
            return (px - x0) * W / vw, (py - y0) * H / vh

        im = base.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_snow_motes(d, t, 0.95)

        for idx, cname in enumerate(["札幌", "仙台", "新潟", "東京", "名古屋", "大阪", "広島", "福岡"]):
            t_p = a + 0.20 + idx * 0.22
            ca = ramp(t, t_p, 0.25)
            if ca > 0.01:
                px, py = P(*CITIES[cname])
                draw_target_ring(d, px, py, 10, ICE if cname in ("札幌", "新潟") else AMBER, alpha=ca * 0.92, pulse_phase=(t - t_p) * 0.55)
                dx = -18 if cname in ("札幌", "新潟", "福岡", "広島") else 18
                draw_text(d, (px + dx, py), f"{cname} ?%", 26, kind="sans_b", fill=WHITE, anchor="rm" if dx < 0 else "lm", alpha=ca * 0.95, stroke=4)

        qa = ramp(t, a + 0.15, 0.35)
        draw_text(d, (64, 152), "あなたの街の", 82, kind="serif_b", fill=WHITE, alpha=qa, stroke=8)
        draw_text(d, (64, 254), "確率は", 88, kind="serif_b", fill=WHITE, alpha=qa, stroke=8)
        w_k = get_font("serif_b", 88).getlength("確率は")
        draw_text(d, (64 + w_k + 8, 240), "？%", 102, kind="serif_b", fill=CRIMSON, alpha=qa, stroke=8)

        t_seal = t_pr + 0.35
        if t >= t_seal:
            sa, ks = ramp(t, t_seal, 0.22), pop(t, t_seal)
            bw, bh = int(580 * ks), int(126 * ks)
            cx, cy = 64 + 290, 428 + 63
            d.rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2],
                        fill=CRIMSON_DARK + (int(238 * sa),), outline=(255, 86, 92, int(245 * sa)), width=4)
            draw_text(d, (cx, cy - 2), "地理異変探索室", int(68 * ks), kind="serif_b", fill=WHITE, anchor="mm", alpha=sa)
            draw_holly(d, cx + bw / 2 - 22, cy - bh / 2 + 12, scale=0.95 * ks, alpha=sa)
            draw_text(d, (66, 580), "WHITE CHRISTMAS ANOMALY  //  1961–2025", 24, kind="sans_b", fill=SILVER, alpha=sa, stroke=4)

        im.alpha_composite(ov)
        return im

    def render_cut_by_name(self, name: str, t: float) -> Image.Image:
        a, b = self.cuts[name]
        return getattr(self, {
            "fukuoka_inversion": "render_cut2",
            "tokyo_vs_sapporo": "render_cut3",
            "promise": "render_cut5",
        }[name])(t, a, b)

    def frame(self, i: int) -> Image.Image:
        t = i / FPS
        names = list(self.cuts.keys())
        cur = next((n for n in names if self.cuts[n][0] <= t < self.cuts[n][1]), names[-1])
        im = self.render_cut_by_name(cur, t)

        idx = names.index(cur)
        t0 = self.cuts[cur][0]
        if idx > 0 and t < t0 + 0.30:
            prev = names[idx - 1]
            im = Image.blend(self.render_cut_by_name(prev, self.cuts[prev][1] - 1.0 / FPS), im, ease((t - t0) / 0.30))

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_christmas_chrome(d, t)
        self.draw_viewfinder(d, t)

        for l in self.lines:
            if l["start"] - 0.04 <= t <= l["start"] + l["dur"] + 0.22:
                s, size = l["text"], 44
                f = get_font("sans_b", size)
                tw = f.getlength(s)
                if tw > W - 160:
                    size = int(size * (W - 160) / tw)
                    tw = get_font("sans_b", size).getlength(s)
                cy = 1002
                x0_p, y0_p = W / 2 - tw / 2 - 28, cy - size / 2 - 12
                x1_p, y1_p = W / 2 + tw / 2 + 28, cy + size / 2 + 12
                d.rounded_rectangle([x0_p, y0_p, x1_p, y1_p], radius=12, fill=(18, 22, 20, 218), outline=(76, 134, 110, 175), width=1)
                draw_star4(d, x0_p + 11, cy, 4.5, color=SILVER, alpha=0.65)
                draw_star4(d, x1_p - 11, cy, 4.5, color=SILVER, alpha=0.65)
                draw_text(d, (W / 2, cy), s, size, kind="sans_b", fill=WHITE, anchor="mm", stroke=4)
                break

        d.rectangle([0, H - 30, W, H], fill=(16, 22, 20, 255))
        seg = 120
        for sx in range(0, W, seg):
            col_seg = CRIMSON_DARK if (sx // seg) % 2 == 0 else PINE
            d.line([(sx, H - 30), (min(sx + seg, W), H - 30)], fill=col_a(col_seg, 0.9), width=2)
        draw_text(d, (W / 2, H - 15), CREDIT, 15, kind="sans_b", fill=(206, 212, 220), anchor="mm")
        im.alpha_composite(ov)
        return im.convert("RGB")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=None)
    ap.add_argument("--out", type=str, default=None)
    args = ap.parse_args()

    op = WhiteChristmasOpening()
    if args.stills:
        ts = np.arange(0.5, op.total, args.stills)
        cols = 4
        rows = math.ceil(len(ts) / cols)
        sheet = Image.new("RGB", (cols * 480, rows * 270), (22, 22, 29))
        for k, t_s in enumerate(ts):
            sheet.paste(op.frame(int(round(t_s * FPS))).resize((480, 270), Image.LANCZOS), ((k % cols) * 480, (k // cols) * 270))
        sp = Path(args.out) if args.out else (HERE / "compose-stills.jpg")
        sp.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(sp, quality=90)
        print("Saved:", sp)
        return

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = Path(args.out) if args.out else (OUT_DIR / "opening.mp4")
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    audio_wav = HERE / "audio_master.wav"
    if not audio_wav.exists():
        audio_wav = Path("/working_dir/c_3974d5431e2ff123/work/audio_master.wav")
    n_frames = int(round(op.total * FPS))
    preset = os.environ.get("WCO_X264_PRESET", "medium")
    crf = os.environ.get("WCO_X264_CRF", "18")
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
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
    print(f"DONE: {out_mp4} ({op.total:.2f}s)")


if __name__ == "__main__":
    main()
