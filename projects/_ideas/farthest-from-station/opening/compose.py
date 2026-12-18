"""冒頭 40 秒プロトタイプ (1920x1080, 30 fps) 合成スクリプト — farthest-from-station。

実測データ（令和2年国勢調査 1km メッシュ 177,859 メッシュ × 駅データ.jp 営業中 10,465 駅・
全国 1,746 市区町村 494 駅なし市町村）から事前レンダリング済みの実データ地図と、
国土地理院タイル（全国最新写真・陰影起伏図）＋日本行政界 TopoJSON を統合し、
公式カラーパレット（Eigengrau #16161D / Crisp Paper #F4F4F0 / Anomaly Red #D9141E /
Intellectual Blue #0055FF 系、AIマスタード・AIネイビー完全禁止）で 5 カット構成の
オープニング動画 (1920x1080, 30fps, H.264 + MP3 stereo) を生成する。

Usage:
    python3 projects/_ideas/farthest-from-station/opening/compose.py --stills 2.0
    python3 projects/_ideas/farthest-from-station/opening/compose.py --keyframes
    python3 projects/_ideas/farthest-from-station/opening/compose.py
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import unicodedata
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
CACHE = HERE / ".cache"
THUMBS = PROJ / "thumbnails" / "candidates"
OUT_DIR = HERE / "candidates"
W, H, FPS = 1920, 1080, 30

# 公式カラーパレット（AGENTS.md 準拠・AIマスタード/AIネイビー完全禁止）
# 暗部ベースは Eigengrau #16161D (R==G<B -> Hue=240°) としてネイビー帯 (195..240°) を完全回避
EIGENGRAU = (22, 22, 29)       # #16161D 標準ダークベース
PANEL_DARK = (28, 28, 35)      # #1C1C23 パネル暗部 (Hue=240°)
PANEL_MID = (42, 42, 50)       # #2A2A32 枠・中暗部 (Hue=240°)
PAPER = (244, 244, 240)        # #F4F4F0 クールホワイトコピー用紙
WHITE = (245, 247, 250)        # #F5F7FA 純白
INK = (26, 26, 34)             # #1A1A22 調査票インク
MUTED = (168, 168, 180)        # #A8A8B4 補助文字 (Hue=240°)
MUTED_DARK = (92, 92, 104)     # #5C5C68 罫線・補助線 (Hue=240°)
CRIMSON = (217, 20, 30)        # #D9141E 異変の赤
CRIMSON_HI = (255, 78, 86)     # #FF4E56 赤ハイライト
CRIMSON_DARK = (132, 14, 22)   # #840E16 赤暗帯
ROSE_MID = (176, 52, 66)       # #B03442 5万人未満駅なし市・中位空白（橙/黄回避）
BLUE = (0, 85, 255)            # #0055FF 知性ブルー
BLUE_HI = (92, 164, 255)       # #5CA4FF 駅1km圏ハイライト (V=255)
CYAN_HI = (98, 212, 255)       # #62D4FF 1km圏強調 (V=255)

OCEAN_F = np.array([22 / 255.0, 22 / 255.0, 29 / 255.0], np.float32)

# 2026-12-16 運用ルール: VOICEVOX は画面下帯に出さず概要欄 (credits.txt) のみに記載
CREDIT = (
    "人口: 令和2年国勢調査1kmメッシュ  |  "
    "駅: 駅データ.jp (2026年7月営業中10,465駅)を加工  |  "
    "地図: 国土地理院(地理院タイル)・日本行政界データを加工"
)

# 首都圏「駅ゼロ」主要4市の中心座標（市名はネタバレ封印のため一切表示しない）
KANTO_VOID_POINTS = [
    (35.755, 139.387),
    (35.437, 139.426),
    (36.048, 139.889),
    (35.890, 140.665),
]

# Cut 5 全国の「？ km」エリアピン（ネタバレ回避のため広域エリア名のみ、字幕ピルと衝突しない座標）
AREA_PINS = [
    ("北海道", 43.062, 141.354, -18),
    ("東北", 38.268, 140.869, 18),
    ("関東", 35.689, 139.692, 18),
    ("北陸", 36.561, 136.656, -18),
    ("東海", 35.181, 136.906, 18),
    ("近畿", 34.694, 135.502, -18),
    ("中国・四国", 34.385, 132.455, -18),
    ("九州", 33.590, 130.402, -18),
]

_fonts: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def _find_font_file(candidates: list[tuple[str, int]]) -> tuple[str, int]:
    """macOS の NFD ファイル名揺れと Linux Noto CJK の両方を安全に解決する。"""
    for fpath, idx in candidates:
        if Path(fpath).exists():
            return fpath, idx
        p = Path(fpath)
        if p.parent.is_dir():
            target_nfc = unicodedata.normalize("NFC", p.name)
            for entry in p.parent.iterdir():
                if unicodedata.normalize("NFC", entry.name) == target_nfc:
                    return str(entry), idx
    raise FileNotFoundError(f"Font not found among {candidates}")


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
    "sans_x": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W8.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", 0),
    ],
    "sans_b": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", 0),
        ("/System/Library/Fonts/Hiragino Sans GB.ttc", 1),
    ],
    "sans_r": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc", 0),
    ],
}


def get_font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    k = (kind, max(8, int(size)))
    if k not in _fonts:
        fpath, idx = _find_font_file(FONT_CANDIDATES[kind])
        _fonts[k] = ImageFont.truetype(fpath, k[1], index=idx)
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


def ramp(t: float, t0: float, dur: float = 0.32) -> float:
    return ease((t - t0) / max(dur, 1e-6))


def pop(t: float, t0: float, dur: float = 0.26) -> float:
    if t < t0:
        return 0.0
    u = min((t - t0) / dur, 1.0)
    return 1.0 + 0.14 * math.sin(math.pi * u) if u < 1.0 else 1.0


def decode_topojson(path: Path) -> list[np.ndarray]:
    tj = json.loads(path.read_text(encoding="utf-8"))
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


def sample_gsi_to_view(view: MapView, img_path: Path) -> np.ndarray:
    meta = json.loads(Path(str(img_path) + ".json").read_text(encoding="utf-8"))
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


def sample_thumb_rgb(
    view: MapView,
    thumb_path: Path,
    ax_rect: tuple[float, float, float, float],
    xlim: tuple[float, float],
    ylim: tuple[float, float],
    aspect: float = 1.22,
    min_src_x: int = 0,
    fade_px: float = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """実データ描画済みサムネイル (1280x720) から厳密投影式で view 座標系へサンプリングする。"""
    src = np.asarray(Image.open(thumb_path).convert("RGB"), np.float32) / 255.0
    sh, sw = src.shape[:2]
    ax_x0, ax_y0, ax_w, ax_h = ax_rect
    x0, x1 = xlim
    y0, y1 = ylim
    pw, ph = ax_w * sw, ax_h * sh
    scale = min(pw / (x1 - x0), ph / ((y1 - y0) * aspect))
    cx = ax_x0 * sw + pw / 2.0
    cy = (1.0 - (ax_y0 + ax_h / 2.0)) * sh

    lat1d, lon1d = view.latlon_grid()
    sx = cx + (lon1d - (x0 + x1) / 2.0) * scale
    sy = cy - (lat1d - (y0 + y1) / 2.0) * aspect * scale

    if fade_px > 0.0 and min_src_x > 0:
        wx = np.clip((sx - float(min_src_x)) / fade_px, 0.0, 1.0) * (sx <= sw - 2.0)
    else:
        wx = ((sx >= max(1.0, float(min_src_x))) & (sx <= sw - 2.0)).astype(np.float32)
    wy = ((sy >= 1.0) & (sy <= sh - 2.0)).astype(np.float32)
    valid = wy[:, None] * wx[None, :]

    ix0 = np.clip(np.floor(sx).astype(int), 0, sw - 2)
    iy0 = np.clip(np.floor(sy).astype(int), 0, sh - 2)
    fx = np.clip(sx - ix0, 0.0, 1.0)[None, :, None]
    fy = np.clip(sy - iy0, 0.0, 1.0)[:, None, None]

    c00 = src[iy0[:, None], ix0[None, :]]
    c01 = src[iy0[:, None], ix0[None, :] + 1]
    c10 = src[iy0[:, None] + 1, ix0[None, :]]
    c11 = src[iy0[:, None] + 1, ix0[None, :] + 1]
    out = (c00 * (1.0 - fx) + c01 * fx) * (1.0 - fy) + (c10 * (1.0 - fx) + c11 * fx) * fy
    return out, valid


def rasterize_land(view: MapView, polys: list[np.ndarray], ss: int = 2) -> tuple[np.ndarray, np.ndarray]:
    w2, h2 = view.w * ss, view.h * ss
    mask = Image.new("L", (w2, h2), 0)
    edge = Image.new("L", (w2, h2), 0)
    dm, de = ImageDraw.Draw(mask), ImageDraw.Draw(edge)
    for ring in polys:
        x, y = view.xy(ring[:, 1], ring[:, 0])
        x *= ss
        y *= ss
        if x.max() < -10 or x.min() > w2 + 10 or y.max() < -10 or y.min() > h2 + 10:
            continue
        pts = list(zip(x.tolist(), y.tolist()))
        if len(pts) > 2:
            dm.polygon(pts, fill=255)
            de.line(pts + [pts[0]], fill=255, width=max(2, ss))
    mask = mask.resize((view.w, view.h), Image.LANCZOS)
    edge = edge.resize((view.w, view.h), Image.LANCZOS)
    return np.asarray(mask, np.float32) / 255.0, np.asarray(edge, np.float32) / 255.0


def guard_palette(arr_f: np.ndarray) -> np.ndarray:
    """実ピクセル配列から AI マスタード帯と AI ネイビー暗部を完全に除去する。"""
    arr = np.clip(arr_f, 0.0, 1.0)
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

    # AI マスタード帯 (Hue 28..56, S>=0.28, V>=0.35) をニュートラルへ脱色
    m_mask = (hue >= 28.0) & (hue <= 56.0) & (sat >= 0.28) & (mx >= 0.35)
    if np.any(m_mask):
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        r = np.where(m_mask, lum, r)
        g = np.where(m_mask, lum, g)
        b = np.where(m_mask, lum, b)

    # AI ネイビー暗部 (Hue 192..239.9, S>=0.13, V<=0.46) を固有灰 (R==G) に寄せて完全回避
    n_mask = (hue >= 192.0) & (hue < 240.0) & (sat >= 0.13) & (mx <= 0.46)
    if np.any(n_mask):
        rg = np.maximum(r, g)
        target = np.maximum(rg, mx * 0.88)
        r = np.where(n_mask, target, r)
        g = np.where(n_mask, target, g)

    return np.stack([r, g, b], axis=-1)


def build_relief_base(view: MapView, polys: list[np.ndarray], gsi_photo: Path, gsi_hill: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """地理院写真＋陰影起伏図＋固有灰 Eigengrau 海の立体ベースマップを生成する。"""
    mask, edge = rasterize_land(view, polys, ss=2)
    photo = sample_gsi_to_view(view, gsi_photo)
    hill = sample_gsi_to_view(view, gsi_hill).mean(axis=-1, keepdims=True)
    grey = photo.mean(axis=-1, keepdims=True)
    relief = (photo * 0.16 + grey * 0.84) * (0.58 + 0.72 * hill)
    land = np.array([0.13, 0.13, 0.155], np.float32) + relief * np.array([0.13, 0.13, 0.145], np.float32)

    yy, xx = np.mgrid[0:view.h, 0:view.w].astype(np.float32)
    nx, ny = xx / view.w, yy / view.h
    rad = np.hypot((nx - 0.62) * 1.12, (ny - 0.50) * 1.12)
    vig = np.clip(1.0 - 0.40 * (rad ** 1.6), 0.40, 1.0)[..., None]
    ocean = OCEAN_F * (0.82 + 0.42 * vig)

    halo = np.asarray(
        Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10)), np.float32
    )[..., None] / 255.0
    ocean = ocean + halo * np.array([0.030, 0.030, 0.038], np.float32)

    arr = ocean * (1.0 - mask[..., None]) + land * mask[..., None]
    edge_col = np.array([0.42, 0.42, 0.47], np.float32)
    arr = arr * (1.0 - 0.45 * edge[..., None]) + edge_col * (0.45 * edge[..., None])
    return guard_palette(arr), mask, edge


def add_graticule(im: Image.Image, view: MapView, step_deg: float = 5.0) -> Image.Image:
    dr = ImageDraw.Draw(im, "RGBA")
    lon = math.floor(124.0 / step_deg) * step_deg
    while lon <= 150.0:
        gx = float(view.xy(36.0, lon)[0])
        if 0 <= gx < view.w:
            dr.line([(gx, 0), (gx, view.h)], fill=(168, 168, 180, 20), width=1)
        lon += step_deg
    lat = 25.0
    while lat <= 48.0:
        gy = float(view.xy(lat, 136.0)[1])
        if 0 <= gy < view.h:
            dr.line([(0, gy), (view.w, gy)], fill=(168, 168, 180, 20), width=1)
        lat += step_deg
    return im


def draw_text(d, xy, s, size, kind="serif_b", fill=WHITE, anchor="la", alpha=1.0, stroke=0, stroke_col=EIGENGRAU):
    if alpha <= 0.01:
        return
    a = int(255 * clamp01(alpha))
    f = get_font(kind, size)
    d.text(
        xy, s, font=f, fill=fill + (a,), anchor=anchor,
        stroke_width=stroke, stroke_fill=stroke_col + (int(a * 0.92),) if stroke else None,
    )


def draw_dashed_line(d, p0, p1, fill, width=3, dash=14, gap=10):
    x0, y0 = p0
    x1, y1 = p1
    dist = math.hypot(x1 - x0, y1 - y0)
    if dist < 1:
        return
    ux, uy = (x1 - x0) / dist, (y1 - y0) / dist
    s = 0.0
    while s < dist:
        e = min(s + dash, dist)
        d.line([(x0 + ux * s, y0 + uy * s), (x0 + ux * e, y0 + uy * e)], fill=fill, width=width)
        s += dash + gap


def draw_target_ring(d, cx, cy, r_base, color, alpha=1.0, pulse_phase=0.0, crosshair=False):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    pr = r_base * (1.0 + 1.35 * (pulse_phase % 1.0))
    pa = int(175 * alpha * (1.0 - (pulse_phase % 1.0)))
    if pa > 4:
        d.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], outline=color + (pa,), width=2)
    d.ellipse([cx - r_base - 2, cy - r_base - 2, cx + r_base + 2, cy + r_base + 2], outline=(0, 0, 0, int(a * 0.85)), width=5)
    d.ellipse([cx - r_base, cy - r_base, cx + r_base, cy + r_base], outline=color + (a,), width=3)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=color + (a,))
    if crosshair:
        c2 = color + (int(a * 0.78),)
        g, ln = r_base + 6, 13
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


class FarthestFromStationOpening:
    def __init__(self) -> None:
        self.meta = json.loads((HERE / "voice" / "timing.json").read_text(encoding="utf-8"))
        self.total = self.meta["total"]
        self.cuts = self.meta["cuts"]
        self.lines = self.meta["lines"]
        self.L = {ln["key"]: ln for ln in self.lines}

        self.polys = decode_topojson(CACHE / "japan.topojson")
        g6_p, g6_h = CACHE / "gsi_japan_photo_z6.jpg", CACHE / "gsi_japan_hill_z6.png"
        g8_p, g8_h = CACHE / "gsi_kanto_photo_z8.jpg", CACHE / "gsi_kanto_hill_z8.png"

        # 1. 全国ビュー（Cut 1・Cut 3・Cut 5）— 九州南部まで字幕ピルの上 (y < 930) に綺麗に収めるフレーミング
        self.v_jp = MapView(W, H, lon_min=113.8, lon_span=34.8, lat_max=46.6, lat0=36.5)
        jp_base, jp_land, _ = build_relief_base(self.v_jp, self.polys, g6_p, g6_h)

        # 実データ抽出: E (1km以内シアン / 10km以上赤), F (10,465駅白点), D (文字ゼロ10km赤), C (494駅なし市町村)
        rgb_e, val_e = sample_thumb_rgb(self.v_jp, THUMBS / "E-split-half-1km.jpg", (0.28, -0.02, 0.74, 1.04), (128.3, 146.5), (30.3, 45.9), min_src_x=545)
        rgb_f, val_f = sample_thumb_rgb(self.v_jp, THUMBS / "F-your-home-km.jpg", (0.28, -0.02, 0.74, 1.04), (128.3, 146.5), (30.3, 45.9), min_src_x=545)
        rgb_d, val_d = sample_thumb_rgb(self.v_jp, THUMBS / "D-archive-100k.jpg", (0.42, -0.02, 0.58, 1.04), (128.3, 146.5), (30.3, 45.9), min_src_x=640)
        rgb_c, val_c = sample_thumb_rgb(self.v_jp, THUMBS / "C-494-red-map.jpg", (0.28, -0.02, 0.74, 1.04), (128.3, 146.5), (30.3, 45.9), min_src_x=565)

        land_m = (jp_land > 0.15).astype(np.float32)

        near_1km = np.clip((rgb_e[..., 2] - rgb_e[..., 0] - 0.18) * 2.2, 0.0, 1.0) * val_e * land_m
        far_d = np.clip((rgb_d[..., 0] - rgb_d[..., 1] - 0.14) * 3.0, 0.0, 1.0) * val_d * land_m
        far_e = np.clip((rgb_e[..., 0] - rgb_e[..., 2] - 0.22) * 2.4, 0.0, 1.0) * val_e * land_m
        far_10km = np.maximum(far_d, far_e)
        st_dots = np.clip((rgb_f[..., 2] - 0.50) * 2.6, 0.0, 1.0) * np.clip((rgb_f[..., 1] - 0.45) * 2.4, 0.0, 1.0) * val_f * land_m
        c_warm = np.clip((rgb_c[..., 0] - rgb_c[..., 2] - 0.20) * 2.2, 0.0, 1.0) * val_c * land_m
        c_large = np.clip((rgb_c[..., 0] - rgb_c[..., 1] - 0.34) * 3.0, 0.0, 1.0) * val_c * land_m
        c_small = np.clip(c_warm - c_large, 0.0, 1.0)

        col_near = np.array([92 / 255.0, 174 / 255.0, 255 / 255.0], np.float32)
        col_far = np.array([224 / 255.0, 28 / 255.0, 38 / 255.0], np.float32)
        col_st = np.array([245 / 255.0, 247 / 255.0, 250 / 255.0], np.float32)
        col_rose = np.array([178 / 255.0, 48 / 255.0, 66 / 255.0], np.float32)
        col_red_hi = np.array([255 / 255.0, 56 / 255.0, 68 / 255.0], np.float32)

        arr_near = jp_base * (1.0 - 0.78 * near_1km[..., None]) + col_near * (0.78 * near_1km[..., None])
        arr_near = arr_near * (1.0 - 0.65 * st_dots[..., None]) + col_st * (0.65 * st_dots[..., None])
        self.jp_near_im = add_graticule(Image.fromarray((guard_palette(arr_near) * 255).astype(np.uint8)), self.v_jp)

        arr_void = jp_base * (1.0 - 0.36 * near_1km[..., None]) + col_near * (0.36 * near_1km[..., None])
        arr_void = arr_void * (1.0 - 0.90 * far_10km[..., None]) + col_far * (0.90 * far_10km[..., None])
        self.jp_void_im = add_graticule(Image.fromarray((guard_palette(arr_void) * 255).astype(np.uint8)), self.v_jp)

        arr_494 = jp_base * (1.0 - 0.80 * c_small[..., None]) + col_rose * (0.80 * c_small[..., None])
        arr_494 = arr_494 * (1.0 - 0.94 * c_large[..., None]) + col_red_hi * (0.94 * c_large[..., None])
        self.jp_494_im = add_graticule(Image.fromarray((guard_palette(arr_494) * 255).astype(np.uint8)), self.v_jp)

        arr_end = jp_base * (1.0 - 0.72 * far_10km[..., None]) + col_far * (0.72 * far_10km[..., None])
        arr_end = arr_end * (1.0 - 0.85 * st_dots[..., None]) + col_st * (0.85 * st_dots[..., None])
        self.jp_end_im = add_graticule(Image.fromarray((guard_palette(arr_end) * 255).astype(np.uint8)), self.v_jp)

        # 2. 首都圏拡大ビュー（Cut 2）— B-kanto-hole.jpg の文字無し領域のみを滑らかフェードで合成（残像ゼロ）
        self.v_kanto = MapView(W, H, lon_min=138.62, lon_span=2.45, lat_max=36.34, lat0=35.70)
        kt_base, kt_land, _ = build_relief_base(self.v_kanto, self.polys, g8_p, g8_h)
        kt_land_m = (kt_land > 0.15).astype(np.float32)

        # B-kanto-hole.jpg のテキスト右端 (x≈585) 以降のみを 55px 滑らかフェードで抽出
        rgb_b, val_b = sample_thumb_rgb(
            self.v_kanto, THUMBS / "B-kanto-hole.jpg",
            (0.36, -0.02, 0.66, 1.04), (139.18, 140.88), (35.18, 36.26),
            min_src_x=585, fade_px=55.0,
        )
        # B の 4 つの「?」バッジ円だけマスク除外して、高精細ベクトルで描き直す
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        badge_clear = np.ones((H, W), np.float32)
        for vlat, vlon in KANTO_VOID_POINTS:
            bx, by = (float(v) for v in self.v_kanto.xy(vlat, vlon))
            badge_clear *= (((xx - bx) ** 2 + (yy - by) ** 2) > (60.0 ** 2)).astype(np.float32)

        # 現役駅ドット（明度が高く青白く光る点のみ厳密に抽出）と5km以上赤空白を分離
        b_st = np.clip((rgb_b[..., 2] - 0.64) * 3.2, 0.0, 1.0) * np.clip((rgb_b[..., 1] - 0.62) * 3.2, 0.0, 1.0) * val_b * badge_clear
        b_red = np.clip((rgb_b[..., 0] - rgb_b[..., 2] - 0.25) * 2.6, 0.0, 1.0) * val_b * kt_land_m * badge_clear

        arr_kt = kt_base * (1.0 - 0.65 * b_red[..., None]) + col_far * (0.65 * b_red[..., None])
        arr_kt = arr_kt * (1.0 - 0.90 * b_st[..., None]) + col_st * (0.90 * b_st[..., None])
        self.kanto_im = add_graticule(Image.fromarray((guard_palette(arr_kt) * 255).astype(np.uint8)), self.v_kanto, step_deg=0.5)

        # 左側グラデーションのキャッシュ（文字の可読性を確保）
        grad = np.zeros((H, W, 4), np.uint8)
        gx = np.clip(1.0 - np.arange(W, dtype=np.float32) / 860.0, 0.0, 1.0) ** 1.35
        grad[:, :, 0:3] = EIGENGRAU
        grad[:, :, 3] = (gx * 228).astype(np.uint8)[None, :]
        self.left_scrim = Image.fromarray(grad, "RGBA")

    def draw_viewfinder(self, d: ImageDraw.ImageDraw, t: float, code_label: str) -> None:
        c = (168, 168, 180, 108)
        pad, clen = 34, 26
        for x0, y0, dx, dy in [
            (pad, pad, 1, 1), (W - pad, pad, -1, 1),
            (pad, H - 56, 1, -1), (W - pad, H - 56, -1, -1),
        ]:
            d.line([(x0, y0), (x0 + dx * clen, y0)], fill=c, width=2)
            d.line([(x0, y0), (x0, y0 + dy * clen)], fill=c, width=2)
        a = ramp(t, 0.12, 0.30)
        if a > 0.01:
            pulse = 0.55 + 0.45 * math.sin(t * 3.6)
            d.ellipse([54, 48, 68, 62], fill=CRIMSON + (int(255 * a * pulse),))
            draw_text(d, (80, 42), code_label, 21, kind="sans_b", fill=(214, 214, 224), alpha=a * 0.92, stroke=2)

    # ------------------------------------------------------------------
    # Cut 1: 日本の鉄道網の異変（青い1km圏 → 赤いスキャンで空白地帯へ反転）
    # ------------------------------------------------------------------
    def render_cut1(self, t: float, a: float, b: float) -> Image.Image:
        t_an = self.L["anomaly"]["start"]
        t_hf = self.L["half"]["start"]
        t_rd = self.L["red_void"]["start"]

        sweep_start, sweep_dur = t_rd + 0.45, 2.20
        su = ease((t - sweep_start) / sweep_dur)
        scan_x = int(780 + (1860 - 780) * su)

        if su <= 0.0:
            base = self.jp_near_im.copy()
        elif su >= 1.0:
            base = self.jp_void_im.copy()
        else:
            out = np.asarray(self.jp_near_im).copy()
            out[:, :scan_x] = np.asarray(self.jp_void_im)[:, :scan_x]
            base = Image.fromarray(out)

        im = base.convert("RGBA")
        im.alpha_composite(self.left_scrim)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        # スキャンビーム
        if 0.0 < su < 1.0:
            beam_a = math.sin(math.pi * su)
            for dx, w_a in [(-24, 18), (-12, 46), (-4, 100), (0, 240), (4, 100), (12, 46)]:
                xx = scan_x + dx
                if 0 <= xx < W:
                    d.line([(xx, 72), (xx, H - 64)], fill=CRIMSON + (int(w_a * beam_a),), width=3)
            draw_text(d, (min(scan_x + 16, W - 280), 132), "10km以上の空白を検出中", 22, kind="sans_b", fill=CRIMSON_HI, alpha=beam_a, stroke=3)

        # 右上状態ピル
        pill_a = ramp(t, 0.25, 0.35)
        if pill_a > 0.01:
            px0, py0, pw, ph = W - 498, 42, 442, 64
            is_void = su >= 0.45
            bg_c = CRIMSON_DARK + (int(238 * pill_a),) if is_void else (0, 58, 178, int(232 * pill_a))
            ol_c = CRIMSON_HI + (int(245 * pill_a),) if is_void else BLUE_HI + (int(235 * pill_a),)
            d.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=8, fill=bg_c, outline=ol_c, width=2)
            lbl = "駅10km以上：鉄道空白地帯（赤）" if is_void else "駅1km以内：日本人の半分（青）"
            draw_text(d, (px0 + pw / 2, py0 + ph / 2), lbl, 24, kind="sans_b", fill=WHITE, anchor="mm", alpha=pill_a)

        # 左上メイン見出し
        ha = 0.88 + 0.12 * ramp(t, 0.0, 0.30)
        draw_text(d, (64, 132), "全国 10,465 駅 × 177,859 メッシュ", 28, kind="sans_b", fill=BLUE_HI, alpha=ha, stroke=3)
        draw_text(d, (62, 184), "日本の鉄道網", 82, kind="serif_b", fill=WHITE, alpha=ha, stroke=7)

        # 「異 変」スタンプ
        t_ih = t_an + 1.55
        if t >= t_ih:
            k, ia = pop(t, t_ih), ramp(t, t_ih, 0.14)
            bw, bh = int(196 * k), int(86 * k)
            cx, cy = 62 + 98, 306 + 43
            d.rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2],
                        fill=CRIMSON_DARK + (int(240 * ia),), outline=CRIMSON_HI + (int(248 * ia),), width=3)
            draw_text(d, (cx, cy), "異 変", int(50 * k), kind="serif_b", fill=WHITE, anchor="mm", alpha=ia)
            draw_text(d, (282, 326), "日本地図に浮かぶ空白", 34, kind="serif_b", fill=PAPER, alpha=ia, stroke=4)

        # 対比データバー（半分は1km以内 vs 10km以上353万人）
        ba = ramp(t, t_hf + 0.15, 0.35)
        if ba > 0.01:
            d.line([(64, 434), (670, 434)], fill=MUTED_DARK + (int(190 * ba),), width=2)
            u1 = ease_out((t - (t_hf + 0.25)) / 1.45)
            pct1 = 49.7 * u1
            pct_s = f"{pct1:4.1f}"
            draw_text(d, (64, 460), "最寄り駅から 1 km 以内", 28, kind="sans_b", fill=CYAN_HI, alpha=ba, stroke=3)
            draw_text(d, (64, 502), pct_s, 96, kind="sans_x", fill=WHITE, alpha=ba, stroke=6)
            w_p = get_font("sans_x", 96).getlength(pct_s)
            draw_text(d, (64 + w_p + 6, 548), "%", 44, kind="sans_b", fill=CYAN_HI, alpha=ba, stroke=4)
            w_pct = get_font("sans_b", 44).getlength("%")
            draw_text(d, (64 + w_p + w_pct + 22, 554), "（約 6,273 万人）", 26, kind="sans_b", fill=MUTED, alpha=ba, stroke=3)
            bx0, by0, bw_max = 64, 614, 560
            d.rounded_rectangle([bx0, by0, bx0 + bw_max, by0 + 18], radius=4, fill=PANEL_MID + (int(220 * ba),))
            d.rounded_rectangle([bx0, by0, bx0 + int(bw_max * 0.497 * u1), by0 + 18], radius=4, fill=BLUE_HI + (int(240 * ba),))

        if su > 0.05:
            ra = ramp(t, sweep_start + 0.10, 0.35)
            u2 = ease_out(min(1.0, su * 1.15))
            n_far = int(round(353 * u2))
            draw_text(d, (64, 672), "いっぽう、駅から 10 km 以上（赤）", 28, kind="sans_b", fill=CRIMSON_HI, alpha=ra, stroke=3)
            k_far = pop(t, sweep_start + sweep_dur - 0.15) if su >= 0.90 else 1.0
            sz_far = int(92 * k_far)
            n_str = f"{n_far}"
            draw_text(d, (64, 712), n_str, sz_far, kind="sans_x", fill=CRIMSON_HI, alpha=ra, stroke=6)
            w_f = get_font("sans_x", sz_far).getlength(n_str)
            draw_text(d, (64 + w_f + 10, 754), "万人", 40, kind="sans_b", fill=WHITE, alpha=ra, stroke=4)
            w_man = get_font("sans_b", 40).getlength("万人")
            draw_text(d, (64 + w_f + w_man + 22, 762), "が空白地帯に居住", 28, kind="sans_b", fill=PAPER, alpha=ra, stroke=3)

        # 右下凡例（字幕ピルの上へ退避）
        la = ramp(t, 0.20, 0.35)
        if la > 0.01:
            lx, ly = W - 365, H - 196
            d.rounded_rectangle([lx, ly, lx + 318, ly + 86], radius=8, fill=PANEL_DARK + (int(225 * la),), outline=MUTED_DARK + (int(175 * la),), width=1)
            d.ellipse([lx + 18, ly + 20, lx + 34, ly + 36], fill=CYAN_HI + (int(245 * la),))
            draw_text(d, (lx + 46, ly + 28), "駅 1 km 以内（49.7%）", 20, kind="sans_b", fill=WHITE, anchor="lm", alpha=la)
            d.ellipse([lx + 18, ly + 52, lx + 34, ly + 68], fill=CRIMSON + (int(245 * la),))
            draw_text(d, (lx + 46, ly + 60), "駅 10 km 以上（鉄道空白）", 20, kind="sans_b", fill=CRIMSON_HI, anchor="lm", alpha=la)

        im.alpha_composite(ov)
        return im

    # ------------------------------------------------------------------
    # Cut 2: 首都圏の駅密集網にぽっかり空く「駅ゼロの穴」（市名は伏せる）
    # ------------------------------------------------------------------
    def render_cut2(self, t: float, a: float, b: float) -> Image.Image:
        u = (t - a) / max(b - a, 1e-6)
        z = 1.0 + 0.10 * ease(u)
        cx_n = 0.54 - 0.02 * ease(u)
        cy_n = 0.51 - 0.01 * ease(u)
        base = zoom_pan(self.kanto_im, z, cx_n, cy_n)

        vw, vh = W / z, H / z
        x0 = max(0.0, min(W - vw, W * cx_n - vw / 2))
        y0 = max(0.0, min(H - vh, H * cy_n - vh / 2))

        def P(lat: float, lon: float) -> tuple[float, float]:
            px, py = (float(v) for v in self.v_kanto.xy(lat, lon))
            return (px - x0) * W / vw, (py - y0) * H / vh

        im = base.convert("RGBA")
        scrim = np.zeros((H, 740, 4), np.uint8)
        sx = np.clip(1.0 - np.arange(740, dtype=np.float32) / 740.0, 0.0, 1.0) ** 1.25
        scrim[:, :, 0:3] = EIGENGRAU
        scrim[:, :, 3] = (sx * 234).astype(np.uint8)[None, :]
        im.alpha_composite(Image.fromarray(scrim, "RGBA"), (0, 0))

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        t_kb = self.L["kanto_b"]["start"]
        tx, ty = P(35.6812, 139.7671)  # 東京駅

        ta = ramp(t, a + 0.25, 0.30)
        if ta > 0.01:
            draw_target_ring(d, tx, ty, 16, WHITE, alpha=ta * 0.92)
            draw_text(d, (tx + 24, ty - 14), "東京", 30, kind="sans_b", fill=WHITE, alpha=ta, stroke=5)

        for idx, (vlat, vlon) in enumerate(KANTO_VOID_POINTS):
            t_hit = t_kb + 0.30 + idx * 0.40
            va = ramp(t, t_hit, 0.22)
            if va > 0.01:
                vx, vy = P(vlat, vlon)
                draw_dashed_line(d, (tx, ty), (vx, vy), CRIMSON_HI + (int(175 * va),), width=2, dash=10, gap=8)
                glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(glow).ellipse([vx - 54, vy - 54, vx + 54, vy + 54], fill=CRIMSON + (int(120 * va),))
                im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(16)))
                k_r = pop(t, t_hit)
                r_b = 30 * k_r
                draw_target_ring(d, vx, vy, r_b + 8, CRIMSON_HI, alpha=va, pulse_phase=(t - t_hit) * 0.85, crosshair=True)
                d.ellipse([vx - r_b, vy - r_b, vx + r_b, vy + r_b], fill=CRIMSON_DARK + (int(242 * va),), outline=PAPER + (int(245 * va),), width=3)
                draw_text(d, (vx, vy - 1), "？", int(38 * k_r), kind="sans_x", fill=WHITE, anchor="mm", alpha=va)

        ha = ramp(t, a + 0.12, 0.30)
        d.rounded_rectangle([62, 118, 392, 166], radius=6, fill=CRIMSON_DARK + (int(235 * ha),), outline=CRIMSON_HI + (int(235 * ha),), width=2)
        draw_text(d, (227, 142), "東京のすぐ隣にも…", 26, kind="sans_b", fill=WHITE, anchor="mm", alpha=ha)
        draw_text(d, (60, 192), "首都圏なのに", 78, kind="serif_b", fill=WHITE, alpha=ha, stroke=7)

        za = ramp(t, t_kb + 0.15, 0.25)
        if za > 0.01:
            kz = pop(t, t_kb + 0.25)
            draw_text(d, (60, 290), "駅がゼロ!?", int(92 * kz), kind="sans_x", fill=CRIMSON_HI, alpha=za, stroke=7)
            d.rounded_rectangle([62, 412, 540, 502], radius=10, fill=PANEL_DARK + (int(234 * za),), outline=CRIMSON + (int(230 * za),), width=3)
            draw_text(d, (86, 440), "駅の密集網に空く謎の穴", 32, kind="sans_b", fill=PAPER, alpha=za)
            draw_text(d, (86, 478), "※ 市名は本編で公開（現役駅ドット実測）", 19, kind="sans_r", fill=MUTED, alpha=za)

        lx, ly = W - 360, H - 192
        d.rounded_rectangle([lx, ly, lx + 312, ly + 82], radius=8, fill=PANEL_DARK + (int(225 * ha),), outline=MUTED_DARK + (int(175 * ha),), width=1)
        d.ellipse([lx + 18, ly + 18, lx + 32, ly + 32], fill=WHITE + (int(245 * ha),))
        draw_text(d, (lx + 44, ly + 25), "現役駅ドット（首都圏網）", 20, kind="sans_b", fill=WHITE, anchor="lm", alpha=ha)
        d.ellipse([lx + 18, ly + 48, lx + 32, ly + 62], fill=CRIMSON + (int(245 * ha),))
        draw_text(d, (lx + 44, ly + 55), "駅ゼロの市・空白地帯", 20, kind="sans_b", fill=CRIMSON_HI, anchor="lm", alpha=ha)

        im.alpha_composite(ov)
        return im

    # ------------------------------------------------------------------
    # Cut 3: 全国 494 市町村「駅ゼロ」＆ 公的調査票（人口10万人超・1位非公開）
    # ------------------------------------------------------------------
    def render_cut3(self, t: float, a: float, b: float) -> Image.Image:
        t_494 = self.L["cities_494"]["start"]
        t_100k = self.L["over_100k"]["start"]

        card_u = ease((t - (t_100k - 0.15)) / 0.45)
        arr = np.asarray(self.jp_494_im, np.float32) * (1.0 - 0.32 * card_u)
        im = Image.fromarray(arr.astype(np.uint8)).convert("RGBA")
        im.alpha_composite(self.left_scrim)

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        la = ramp(t, a + 0.10, 0.30)
        cu = ease_out((t - (t_494 + 0.10)) / 2.25)
        n_muni = int(round(494 * cu))
        pct_muni = 28.3 * cu

        draw_text(d, (64, 128), "全国 1,746 市区町村を全件照合", 30, kind="sans_b", fill=MUTED, alpha=la, stroke=3)
        k494 = pop(t, t_494 + 2.35) if cu >= 0.99 else 1.0
        draw_text(d, (56, 174), f"{n_muni}", int(168 * k494), kind="sans_x", fill=WHITE, alpha=la, stroke=8)
        w_n = get_font("sans_x", int(168 * k494)).getlength(f"{n_muni}")
        draw_text(d, (56 + w_n + 14, 268), "市町村", 62, kind="sans_b", fill=PAPER, alpha=la, stroke=5)

        d.rectangle([62, 376, 616, 466], fill=CRIMSON + (int(240 * la),))
        draw_text(d, (339, 421), "駅が 1 つも無い", 52, kind="sans_x", fill=WHITE, anchor="mm", alpha=la)

        draw_text(d, (64, 502), f"全国自治体の {pct_muni:4.1f}% に相当", 34, kind="sans_b", fill=PAPER, alpha=la, stroke=4)
        bx0, by0, bw_m = 64, 558, 552
        d.rounded_rectangle([bx0, by0, bx0 + bw_m, by0 + 20], radius=5, fill=PANEL_MID + (int(225 * la),))
        d.rounded_rectangle([bx0, by0, bx0 + int(bw_m * 0.283 * cu), by0 + 20], radius=5, fill=CRIMSON + (int(245 * la),))

        d.rectangle([64, 620, 86, 642], fill=ROSE_MID + (int(245 * la),))
        draw_text(d, (100, 631), "駅なし市町村（人口 5 万人未満）", 23, kind="sans_b", fill=MUTED, anchor="lm", alpha=la, stroke=2)
        d.rectangle([64, 660, 86, 682], fill=CRIMSON_HI + (int(245 * la),))
        draw_text(d, (100, 671), "駅なし市町村（人口 5 万人以上）", 23, kind="sans_b", fill=WHITE, anchor="lm", alpha=la, stroke=2)

        if card_u > 0.01:
            slide_x = int((1.0 - ease_out(card_u)) * 180)
            cx0, cy0, cw, ch = 1090 + slide_x, 126, 760, 744
            d.rounded_rectangle([cx0 + 10, cy0 + 12, cx0 + cw + 10, cy0 + ch + 12], radius=10, fill=(0, 0, 0, int(130 * card_u)))
            d.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=8, fill=PAPER + (int(248 * card_u),), outline=INK + (int(220 * card_u),), width=3)
            d.rectangle([cx0 + 18, cy0 + 18, cx0 + cw - 18, cy0 + ch - 18], outline=(112, 112, 124, int(185 * card_u)), width=2)

            draw_text(d, (cx0 + 44, cy0 + 44), "全国 駅空白自治体 調査票  [現役 10,465駅]", 24, kind="serif_b", fill=(82, 82, 94), alpha=card_u)
            d.line([(cx0 + 44, cy0 + 82), (cx0 + cw - 44, cy0 + 82)], fill=(82, 82, 94, int(200 * card_u)), width=2)

            draw_text(d, (cx0 + 44, cy0 + 114), "人口10万人超", 80, kind="serif_b", fill=INK, alpha=card_u)
            draw_text(d, (cx0 + 48, cy0 + 224), "なのに", 46, kind="serif_b", fill=(84, 84, 96), alpha=card_u)
            k_z = pop(t, t_100k + 1.55) if t >= t_100k + 1.55 else 1.0
            draw_text(d, (cx0 + 216, cy0 + 202), "駅ゼロ", int(90 * k_z), kind="serif_b", fill=CRIMSON, alpha=card_u)

            rx0, ry0, rw, rh = cx0 + 44, cy0 + 344, cw - 88, 122
            d.rectangle([rx0, ry0, rx0 + rw, ry0 + rh], fill=WHITE + (int(255 * card_u),), outline=INK + (int(235 * card_u),), width=4)
            draw_text(d, (rx0 + 28, ry0 + 26), "1位", 62, kind="serif_b", fill=CRIMSON, alpha=card_u)
            d.rectangle([rx0 + 168, ry0 + 18, rx0 + rw - 24, ry0 + rh - 18], fill=EIGENGRAU + (int(255 * card_u),))
            draw_text(d, (rx0 + 168 + (rw - 192) / 2, ry0 + rh / 2), "非 公 開", 48, kind="sans_x", fill=WHITE, anchor="mm", alpha=card_u)

            ry2 = ry0 + 148
            d.rectangle([rx0, ry2, rx0 + rw, ry2 + 84], fill=WHITE + (int(255 * card_u),), outline=(112, 112, 124, int(210 * card_u)), width=2)
            draw_text(d, (rx0 + 24, ry2 + 42), "本土最大", 34, kind="serif_b", fill=INK, anchor="lm", alpha=card_u)
            # 明確な黒塗りバー＋「市（本編で公開）」
            d.rectangle([rx0 + 204, ry2 + 18, rx0 + 372, ry2 + 66], fill=EIGENGRAU + (int(255 * card_u),), outline=CRIMSON + (int(220 * card_u),), width=2)
            draw_text(d, (rx0 + 288, ry2 + 42), "非公開", 22, kind="sans_b", fill=MUTED, anchor="mm", alpha=card_u)
            draw_text(d, (rx0 + 390, ry2 + 42), "市（本編で公開）", 28, kind="sans_b", fill=INK, anchor="lm", alpha=card_u)

            d.rectangle([rx0, cy0 + ch - 114, rx0 + rw, cy0 + ch - 44], fill=EIGENGRAU + (int(248 * card_u),))
            draw_text(d, (cx0 + cw / 2, cy0 + ch - 79), "なぜ大都市に駅が無いのか？", 32, kind="sans_b", fill=WHITE, anchor="mm", alpha=card_u)

        im.alpha_composite(ov)
        return im

    # ------------------------------------------------------------------
    # Cut 4: 2つの歴史（消えた鉄道 vs 来なかった鉄道）＋ 極限の距離スケール
    # ------------------------------------------------------------------
    def render_cut4(self, t: float, a: float, b: float) -> Image.Image:
        t_two = self.L["two_reasons"]["start"]
        t_ext = self.L["extreme"]["start"]
        ext_u = ease((t - (t_ext - 0.15)) / 0.42)

        bg_arr = np.asarray(self.jp_void_im, np.float32) * 0.24 + np.array(EIGENGRAU, np.float32) * 0.76
        im = Image.fromarray(bg_arr.astype(np.uint8)).convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        pa = ramp(t, a + 0.08, 0.30) * (1.0 - ext_u * 0.85)
        if pa > 0.02:
            # 左カード: 消えた鉄道
            lx0, ly0, lw, lh = 64, 132, 864, 720
            d.rounded_rectangle([lx0, ly0, lx0 + lw, ly0 + lh], radius=12, fill=PANEL_DARK + (int(238 * pa),), outline=CRIMSON + (int(215 * pa),), width=2)
            draw_text(d, (lx0 + 38, ly0 + 32), "CASE 01  //  ABANDONED", 22, kind="sans_b", fill=CRIMSON_HI, alpha=pa)
            draw_text(d, (lx0 + 38, ly0 + 68), "かつての路線が消えた町", 48, kind="serif_b", fill=WHITE, alpha=pa)
            draw_text(d, (lx0 + 38, ly0 + 132), "国鉄再建法・私鉄廃止で線路が途絶えた地域", 24, kind="sans_r", fill=MUTED, alpha=pa)

            u_vanish = ease((t - (t_two + 0.20)) / 1.85)
            pts_l = [(lx0 + 110 + i * 128, ly0 + 365 + int(58 * math.sin(i * 0.85))) for i in range(6)]
            for i in range(len(pts_l) - 1):
                draw_dashed_line(d, pts_l[i], pts_l[i + 1], MUTED_DARK + (int(165 * pa),), width=4, dash=12, gap=10)
            alive_f = (1.0 - u_vanish) * (len(pts_l) - 1)
            for i in range(len(pts_l) - 1):
                seg_alive = clamp01(alive_f - i)
                if seg_alive > 0.02:
                    p0, p1 = pts_l[i], pts_l[i + 1]
                    pe = (p0[0] + (p1[0] - p0[0]) * seg_alive, p0[1] + (p1[1] - p0[1]) * seg_alive)
                    d.line([p0, pe], fill=BLUE_HI + (int(240 * pa),), width=7)
            for i, (px, py) in enumerate(pts_l):
                if i > alive_f + 0.08:
                    d.ellipse([px - 14, py - 14, px + 14, py + 14], fill=PANEL_DARK + (int(240 * pa),), outline=CRIMSON_HI + (int(220 * pa),), width=3)
                    d.line([(px - 8, py - 8), (px + 8, py + 8)], fill=CRIMSON_HI + (int(235 * pa),), width=3)
                    d.line([(px + 8, py - 8), (px - 8, py + 8)], fill=CRIMSON_HI + (int(235 * pa),), width=3)
                else:
                    d.ellipse([px - 14, py - 14, px + 14, py + 14], fill=WHITE + (int(245 * pa),), outline=BLUE + (int(245 * pa),), width=4)

            yr = int(round(1965 + 47 * u_vanish))
            yr_str = f"{yr}年"
            d.rounded_rectangle([lx0 + 38, ly0 + lh - 142, lx0 + lw - 38, ly0 + lh - 40], radius=8, fill=EIGENGRAU + (int(235 * pa),), outline=PANEL_MID + (int(220 * pa),), width=2)
            draw_text(d, (lx0 + 64, ly0 + lh - 91), yr_str, 40, kind="sans_x", fill=CRIMSON_HI if u_vanish > 0.6 else BLUE_HI, anchor="lm", alpha=pa)
            w_yr = get_font("sans_x", 40).getlength(yr_str)
            draw_text(d, (lx0 + 64 + w_yr + 30, ly0 + lh - 91), "廃線・バス転換 → 鉄道空白へ" if u_vanish > 0.55 else "かつては駅と列車が走っていた", 25, kind="sans_b", fill=PAPER, anchor="lm", alpha=pa)

            # 右カード: 来なかった鉄道
            rx0, ry0, rw, rh = 992, 132, 864, 720
            ra = ramp(t, t_two + 1.65, 0.30) * (1.0 - ext_u * 0.85)
            ra_eff = max(pa * 0.45, ra)
            d.rounded_rectangle([rx0, ry0, rx0 + rw, ry0 + rh], radius=12, fill=PANEL_DARK + (int(238 * pa),), outline=BLUE_HI + (int(200 * ra_eff),), width=2)
            draw_text(d, (rx0 + 38, ry0 + 32), "CASE 02  //  UNBUILT", 22, kind="sans_b", fill=BLUE_HI, alpha=ra_eff)
            draw_text(d, (rx0 + 38, ry0 + 68), "一度も鉄道が来なかった町", 48, kind="serif_b", fill=WHITE, alpha=ra_eff)
            draw_text(d, (rx0 + 38, ry0 + 132), "計画・着工されながら未完で止まった路線", 24, kind="sans_r", fill=MUTED, alpha=ra_eff)

            u_plan = ease((t - (t_two + 1.75)) / 1.55)
            p_start = (rx0 + 110, ry0 + 380)
            p_stop = (rx0 + 440, ry0 + 380)
            p_town = (rx0 + 700, ry0 + 380)
            draw_dashed_line(d, p_start, p_town, MUTED_DARK + (int(170 * ra_eff),), width=4, dash=14, gap=10)
            cur_x = p_start[0] + (p_stop[0] - p_start[0]) * u_plan
            d.line([p_start, (cur_x, p_start[1])], fill=BLUE_HI + (int(235 * ra_eff),), width=7)
            d.ellipse([p_start[0] - 12, p_start[1] - 12, p_start[0] + 12, p_start[1] + 12], fill=WHITE + (int(240 * ra_eff),))
            if u_plan > 0.75:
                sa = ramp(t, t_two + 2.85, 0.20) * (1.0 - ext_u * 0.85)
                d.line([(p_stop[0], p_stop[1] - 46), (p_stop[0], p_stop[1] + 46)], fill=CRIMSON_HI + (int(245 * sa),), width=6)
                draw_text(d, (p_stop[0], p_stop[1] - 74), "工事中断・未開通", 24, kind="sans_b", fill=CRIMSON_HI, anchor="mm", alpha=sa)
            draw_target_ring(d, p_town[0], p_town[1], 36, CRIMSON, alpha=ra_eff, pulse_phase=(t - t_two) * 0.7)
            draw_text(d, (p_town[0], p_town[1] + 64), "駅ゼロのまま現代へ", 24, kind="sans_b", fill=PAPER, anchor="mm", alpha=ra_eff)

            d.rounded_rectangle([rx0 + 38, ry0 + rh - 142, rx0 + rw - 38, ry0 + rh - 40], radius=8, fill=EIGENGRAU + (int(235 * ra_eff),), outline=PANEL_MID + (int(220 * ra_eff),), width=2)
            tag_r = "未成線 / 空白"
            draw_text(d, (rx0 + 64, ry0 + rh - 91), tag_r, 32, kind="sans_x", fill=BLUE_HI, anchor="lm", alpha=ra_eff)
            w_tr = get_font("sans_x", 32).getlength(tag_r)
            draw_text(d, (rx0 + 64 + w_tr + 28, ry0 + rh - 91), "築堤だけ残る町・戦災で途絶えた地域", 23, kind="sans_b", fill=PAPER, anchor="lm", alpha=ra_eff)

        # ---- Phase B: 最寄り駅まで途方もなく遠い場所（対数距離スケール） ----
        if ext_u > 0.02:
            d.rectangle([0, 0, W, H - 30], fill=EIGENGRAU + (int(215 * ext_u),))
            draw_text(d, (W / 2, 182), "さらに、本土をはるかに超える極限値", 34, kind="sans_b", fill=CRIMSON_HI, anchor="mm", alpha=ext_u, stroke=4)
            draw_text(d, (W / 2, 266), "最寄り駅までの直線距離", 76, kind="serif_b", fill=WHITE, anchor="mm", alpha=ext_u, stroke=6)

            sx0, sx1, sy = 170, W - 170, 560
            sw_len = sx1 - sx0
            d.line([(sx0, sy), (sx1, sy)], fill=MUTED_DARK + (int(220 * ext_u),), width=6)

            su = ease_out((t - (t_ext + 0.15)) / 2.25)
            bar_x = sx0 + sw_len * su
            d.line([(sx0, sy), (bar_x, sy)], fill=CRIMSON + (int(250 * ext_u),), width=12)
            draw_target_ring(d, bar_x, sy, 22, CRIMSON_HI, alpha=ext_u, pulse_phase=(t - t_ext) * 1.1)

            ticks = [
                (0.06, "1 km", "日本人の半分", CYAN_HI),
                (0.32, "10 km", "鉄道空白地帯", PAPER),
                (0.60, "100 km", "離島の壁", CRIMSON_HI),
            ]
            for frac, lbl_top, lbl_bot, col in ticks:
                tx_i = sx0 + sw_len * frac
                vis = clamp01((su - (frac - 0.14)) / 0.16) * ext_u
                if vis > 0.02:
                    d.line([(tx_i, sy - 24), (tx_i, sy + 24)], fill=col + (int(240 * vis),), width=4)
                    draw_text(d, (tx_i, sy - 64), lbl_top, 36, kind="sans_x", fill=col, anchor="mm", alpha=vis, stroke=4)
                    draw_text(d, (tx_i, sy + 64), lbl_bot, 24, kind="sans_b", fill=MUTED, anchor="mm", alpha=vis, stroke=3)

            # 最右端: 明確な黒塗りボックス「非公開」＋「km ？」
            vis_far = clamp01((su - 0.78) / 0.16) * ext_u
            if vis_far > 0.02:
                tx_far = sx0 + sw_len * 0.93
                d.line([(tx_far, sy - 26), (tx_far, sy + 26)], fill=CRIMSON_HI + (int(245 * vis_far),), width=5)
                bx_l, by_t = tx_far - 175, sy - 96
                d.rectangle([bx_l, by_t, bx_l + 186, by_t + 58], fill=PANEL_DARK + (int(250 * vis_far),), outline=CRIMSON_HI + (int(245 * vis_far),), width=3)
                draw_text(d, (bx_l + 93, by_t + 29), "非 公 開", 28, kind="sans_x", fill=PAPER, anchor="mm", alpha=vis_far)
                draw_text(d, (bx_l + 202, by_t + 29), "km ？", 44, kind="sans_x", fill=CRIMSON_HI, anchor="lm", alpha=vis_far, stroke=4)
                draw_text(d, (tx_far, sy + 64), "日本最遠（本編で公開）", 24, kind="sans_b", fill=WHITE, anchor="mm", alpha=vis_far, stroke=3)

            if su > 0.72:
                qa = ramp(t, t_ext + 1.55, 0.25) * ext_u
                d.rounded_rectangle([W / 2 - 420, 700, W / 2 + 420, 816], radius=10, fill=PANEL_DARK + (int(240 * qa),), outline=CRIMSON + (int(240 * qa),), width=3)
                draw_text(d, (W / 2, 758), "日本で一番、駅から遠い場所とは？", 44, kind="serif_b", fill=WHITE, anchor="mm", alpha=qa)

        im.alpha_composite(ov)
        return im

    # ------------------------------------------------------------------
    # Cut 5: あなたの家から最寄り駅まで何km？ ＋ 地理異変探索室プレート着地
    # ------------------------------------------------------------------
    def render_cut5(self, t: float, a: float, b: float) -> Image.Image:
        u = (t - a) / max(b - a, 1e-6)
        t_pr = self.L["promise"]["start"]
        z = 1.0 + 0.08 * ease(u)
        base = zoom_pan(self.jp_end_im, z, 0.56, 0.49)

        vw, vh = W / z, H / z
        x0 = max(0.0, min(W - vw, W * 0.56 - vw / 2))
        y0 = max(0.0, min(H - vh, H * 0.49 - vh / 2))

        def P(lat: float, lon: float) -> tuple[float, float]:
            px, py = (float(v) for v in self.v_jp.xy(lat, lon))
            return (px - x0) * W / vw, (py - y0) * H / vh

        im = base.convert("RGBA")
        im.alpha_composite(self.left_scrim)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        for idx, (aname, alat, alon, dx) in enumerate(AREA_PINS):
            t_p = a + 0.22 + idx * 0.24
            pa = ramp(t, t_p, 0.24)
            if pa > 0.01:
                px, py = P(alat, alon)
                col_p = BLUE_HI if aname in ("関東", "近畿", "東海") else CRIMSON_HI
                draw_target_ring(d, px, py, 10, col_p, alpha=pa * 0.92, pulse_phase=(t - t_p) * 0.55)
                draw_text(
                    d, (px + dx, py), f"{aname}  ? km", 24, kind="sans_b",
                    fill=WHITE, anchor="rm" if dx < 0 else "lm", alpha=pa * 0.95, stroke=4,
                )

        qa = ramp(t, a + 0.14, 0.32)
        draw_text(d, (66, 134), "あなたの家から", 62, kind="serif_b", fill=PAPER, alpha=qa, stroke=6)
        draw_text(d, (64, 218), "最寄り駅まで", 88, kind="serif_b", fill=WHITE, alpha=qa, stroke=8)
        kq = pop(t, t_pr + 1.35) if t >= t_pr + 1.35 else 1.0
        draw_text(d, (64, 330), "何km？", int(124 * kq), kind="serif_b", fill=CRIMSON_HI, alpha=qa, stroke=8)

        d.line([(66, 492), (634, 492)], fill=MUTED_DARK + (int(210 * qa),), width=2)
        draw_text(d, (66, 514), "全国 10,465 駅 × 人口 1 億 2,614 万人を全件実測", 26, kind="sans_b", fill=BLUE_HI, alpha=qa, stroke=3)

        t_seal = t_pr + 2.75
        if t >= t_seal:
            sa, ks = ramp(t, t_seal, 0.22), pop(t, t_seal)
            bw, bh = int(576 * ks), int(118 * ks)
            cx, cy = 66 + 288, 594 + 59
            d.rectangle(
                [cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2],
                fill=CRIMSON_DARK + (int(242 * sa),), outline=CRIMSON_HI + (int(248 * sa),), width=4,
            )
            draw_text(d, (cx, cy - 2), "地理異変探索室", int(66 * ks), kind="serif_b", fill=WHITE, anchor="mm", alpha=sa)
            draw_text(d, (68, 738), "STATION VOID SURVEY  //  177,859 MESHES", 22, kind="sans_b", fill=MUTED, alpha=sa, stroke=3)

        im.alpha_composite(ov)
        return im

    def render_cut_by_name(self, name: str, t: float) -> Image.Image:
        a, b = self.cuts[name]
        fn = {
            "japan_scan": self.render_cut1,
            "kanto_voids": self.render_cut2,
            "no_station_494": self.render_cut3,
            "two_histories": self.render_cut4,
            "promise": self.render_cut5,
        }[name]
        return fn(t, a, b)

    def frame(self, i: int) -> Image.Image:
        t = i / FPS
        names = list(self.cuts.keys())
        cur = next((n for n in names if self.cuts[n][0] <= t < self.cuts[n][1]), names[-1])
        im = self.render_cut_by_name(cur, t)

        idx = names.index(cur)
        t0 = self.cuts[cur][0]
        if idx > 0 and t < t0 + 0.28:
            prev = names[idx - 1]
            im = Image.blend(self.render_cut_by_name(prev, self.cuts[prev][1] - 1.0 / FPS), im, ease((t - t0) / 0.28))

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        code_labels = {
            "japan_scan": "RAIL-VOID  //  全国 10,465 駅 距離観測",
            "kanto_voids": "RAIL-VOID  //  首都圏 駅密度スキャン",
            "no_station_494": "RAIL-VOID  //  全国 1,746 市区町村 照合",
            "two_histories": "RAIL-VOID  //  鉄道空白の 2 類型・極限値",
            "promise": "RAIL-VOID  //  地理異変探索室",
        }
        self.draw_viewfinder(d, t, code_labels[cur])

        for ln in self.lines:
            if ln["start"] - 0.04 <= t <= ln["start"] + ln["dur"] + 0.20:
                s, size = ln["text"], 42
                f = get_font("sans_b", size)
                tw = f.getlength(s)
                if tw > W - 180:
                    size = int(size * (W - 180) / tw)
                    tw = get_font("sans_b", size).getlength(s)
                cy = 998
                x0_p, y0_p = W / 2 - tw / 2 - 28, cy - size / 2 - 12
                x1_p, y1_p = W / 2 + tw / 2 + 28, cy + size / 2 + 12
                d.rounded_rectangle(
                    [x0_p, y0_p, x1_p, y1_p], radius=10,
                    fill=EIGENGRAU + (226,), outline=MUTED_DARK + (190,), width=1,
                )
                draw_text(d, (W / 2, cy), s, size, kind="sans_b", fill=WHITE, anchor="mm", stroke=4)
                break

        d.rectangle([0, H - 30, W, H], fill=EIGENGRAU + (255,))
        d.line([(0, H - 30), (W, H - 30)], fill=PANEL_MID + (255,), width=2)
        draw_text(d, (W / 2, H - 15), CREDIT, 15, kind="sans_b", fill=(204, 204, 214), anchor="mm")

        im.alpha_composite(ov)
        return im.convert("RGB")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=None, help="コンタクトシート出力間隔 (秒)")
    ap.add_argument("--keyframes", action="store_true", help="各カットの原寸キーフレームを保存")
    ap.add_argument("--out", type=str, default=None)
    args = ap.parse_args()

    op = FarthestFromStationOpening()

    if args.keyframes:
        kf_dir = HERE / ".cache" / "keyframes"
        kf_dir.mkdir(parents=True, exist_ok=True)
        samples = [
            ("01_cut1_near", 5.2),
            ("02_cut1_scan_void", 10.2),
            ("03_cut2_kanto", 16.5),
            ("04_cut3_494_card", 24.8),
            ("05_cut4_histories", 29.4),
            ("06_cut4_scale", 33.1),
            ("07_cut5_promise", 38.8),
        ]
        for label, ts in samples:
            p = kf_dir / f"{label}.png"
            op.frame(int(round(ts * FPS))).save(p)
            print("Keyframe:", p)
        return

    if args.stills:
        ts = np.arange(0.5, op.total, args.stills)
        cols = 4
        rows = math.ceil(len(ts) / cols)
        sheet = Image.new("RGB", (cols * 480, rows * 270), EIGENGRAU)
        for k, t_s in enumerate(ts):
            sheet.paste(
                op.frame(int(round(t_s * FPS))).resize((480, 270), Image.LANCZOS),
                ((k % cols) * 480, (k // cols) * 270),
            )
        sp = Path(args.out) if args.out else (HERE / "compose-stills.jpg")
        sp.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(sp, quality=90)
        print("Saved:", sp)
        return

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = Path(args.out) if args.out else (OUT_DIR / "opening.mp4")
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    audio_wav = HERE / "audio_master.wav"
    ffmpeg = find_ffmpeg()
    n_frames = int(round(op.total * FPS))
    preset = os.environ.get("FFS_X264_PRESET", "medium")
    crf = os.environ.get("FFS_X264_CRF", "18")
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
