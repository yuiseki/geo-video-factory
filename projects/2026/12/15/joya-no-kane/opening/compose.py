"""冒頭 39 秒プロトタイプ (1920x1080, 30 fps) 合成スクリプト — joya-no-kane (地理異変探索室)。

実測データ (国土地理院 地理院地図 Vector の寺院記号 66,285 点 × 令和 2 年国勢調査 250 m メッシュ
1,164,622 セル × 音響減衰モデル × 日本行政界データ) から 5 カット構成のオープニングを描画し、
VOICEVOX 四国めたん（ノーマル・標準速度 1.0）のナレーション音声のみ (-14.0 LUFS, MP3 stereo
192 kbps / 48 kHz) と合わせて `candidates/opening.mp4` を書き出す。

Usage:
    python3 projects/2026/12/15/joya-no-kane/opening/compose.py --stills 2.0
    python3 projects/2026/12/15/joya-no-kane/opening/compose.py --keyframes
    python3 projects/2026/12/15/joya-no-kane/opening/compose.py
"""
from __future__ import annotations

import argparse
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
REPO = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").exists())
CACHE = REPO / "tmp" / ".cache" / "joya-no-kane"
OUT_DIR = HERE / "candidates"
W, H, FPS = 1920, 1080, 30

# =============================================================================
# Official Color Schema — New Year's Eve Night Monitor (大みそか観測モニター)
# 厳守: AIマスタード・AIネイビー・生成り紙を完全排除。`scripts/check_video_colors.py` 0 findings。
# =============================================================================
BG_DARK = (22, 22, 29)          # Eigengrau #16161D (標準暗色ベース)
PANEL_DARK = (16, 16, 21)       # 深い黒曜パネル
LAND_DARK = (36, 36, 44)        # 陸地ベース (無彩色寄りの固有灰)
COAST_COL = (108, 108, 122)     # 海岸線・県境 (中立銀灰)
GRID_COL = (128, 128, 144)      # 経緯線

# 250 m 音響メッシュ 3 段階（色覚・グレースケール両対応の明確な輝度差）
MESH_SILENT = (76, 72, 102)     # 届かない領域 (H=248° 紫灰: AIネイビー外)
MESH_SILENT_HI = (94, 88, 124)  # 高密度都市の沈黙コア (H=250°)
MESH_OUTDOOR = (235, 102, 52)   # 屋外で届く鐘の音 (H=16° 篝火・朱橙: AIマスタード外)
MESH_INDOOR = (255, 244, 232)   # 室内でも届く鐘の核 (H=31° S=9% 燭台アイボリー)

# UI・強調色
ANOMALY_RED = (217, 20, 30)     # 異変の赤 #D9141E
CRIMSON_DARK = (140, 14, 21)    # 判子・帯の深紅
RED_BRIGHT = (255, 86, 92)      # 赤ハイライト
LANTERN_GLOW = (242, 125, 66)   # 提灯・鐘の余韻アクセント (H=20°)
DATA_BLUE = (0, 85, 255)        # 知性の青 #0055FF
ICE_BLUE = (122, 168, 255)      # 計測メタ・距離モード用明青 (V=255)
WHITE = (245, 247, 250)         # 純白 #F5F7FA
PAPER_WHITE = (244, 244, 240)   # コピー紙白 #F4F4F0
SILVER = (206, 208, 216)        # 銀文字
MUTED = (158, 160, 170)         # 補助ラベル

# 2026-12-16 運用ルール: VOICEVOX クレジットは画面下バーに出さず credits.txt（概要欄）へ記載
CREDIT = (
    "寺院位置: 国土地理院 地理院地図Vector（寺院記号 66,285 点）を加工  |  "
    "人口: 令和2年国勢調査 250mメッシュ  |  "
    "行政界: 日本行政界データ（jp-admin-2026-09）"
)

FONT_CANDIDATES = {
    "serif_b": [
        ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc", 2),
    ],
    "serif_r": [
        ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc", 0),
    ],
    "sans_xb": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W8.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", 0),
    ],
    "sans_b": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", 0),
    ],
    "sans_r": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc", 0),
    ],
}

_fonts: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}

CITIES_JP = {
    "札幌": (43.062, 141.354),
    "仙台": (38.268, 140.869),
    "東京": (35.681, 139.767),
    "名古屋": (35.171, 136.882),
    "京都": (35.012, 135.768),
    "大阪": (34.694, 135.502),
    "福岡": (33.590, 130.402),
}


def find_ffmpeg() -> str:
    for cand in (shutil.which("ffmpeg"), "/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg", "/usr/bin/ffmpeg"):
        if cand and Path(cand).exists():
            return cand
    raise FileNotFoundError("ffmpeg not found")


def get_font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    k = (kind, max(8, int(size)))
    if k not in _fonts:
        for fpath, idx in FONT_CANDIDATES[kind]:
            try:    # 存在を先に確かめない: 描画機では Noto のパスが読み込みのときだけ読み替えられる
                _fonts[k] = ImageFont.truetype(fpath, k[1], index=idx)
                break
            except OSError:
                continue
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
    return 1.0 + 0.15 * math.sin(math.pi * u) if u < 1.0 else 1.0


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
    stroke_col: tuple[int, int, int] = PANEL_DARK,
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


def draw_pill_label(
    d: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    text: str,
    size: int,
    *, 
    kind: str = "sans_b",
    fill: tuple[int, int, int] = WHITE,
    outline: tuple[int, int, int] = SILVER,
    alpha: float = 1.0,
    pad_x: int = 16,
    pad_y: int = 8,
) -> None:
    if alpha <= 0.01:
        return
    f = get_font(kind, size)
    tw = f.getlength(text)
    hw = tw / 2.0 + pad_x
    hh = size / 2.0 + pad_y
    d.rounded_rectangle(
        [cx - hw, cy - hh, cx + hw, cy + hh],
        radius=8,
        fill=PANEL_DARK + (int(220 * alpha),),
        outline=col_a(outline, 0.72 * alpha),
        width=2,
    )
    draw_text(d, (cx, cy), text, size, kind=kind, fill=fill, anchor="mm", alpha=alpha, stroke=2)


def draw_dashed_line(
    d: ImageDraw.ImageDraw,
    p0: tuple[float, float],
    p1: tuple[float, float],
    fill: tuple[int, int, int, int],
    width: int = 2,
    dash: float = 12.0,
    gap: float = 8.0,
) -> None:
    x0, y0 = p0
    x1, y1 = p1
    dist = math.hypot(x1 - x0, y1 - y0)
    if dist < 1.0:
        return
    ux, uy = (x1 - x0) / dist, (y1 - y0) / dist
    s = 0.0
    while s < dist:
        e = min(s + dash, dist)
        d.line([(x0 + ux * s, y0 + uy * s), (x0 + ux * e, y0 + uy * e)], fill=fill, width=width)
        s += dash + gap


def draw_target_ring(
    d: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r_base: float,
    color: tuple[int, int, int],
    alpha: float = 1.0,
    pulse_phase: float = 0.0,
    crosshair: bool = False,
) -> None:
    if alpha <= 0.01:
        return
    a = int(round(255 * clamp01(alpha)))
    p = pulse_phase % 1.0
    pr = r_base * (1.0 + 1.45 * p)
    pa = int(round(175 * alpha * (1.0 - p)))
    if pa > 4:
        d.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], outline=color + (pa,), width=2)
    d.ellipse([cx - r_base - 2, cy - r_base - 2, cx + r_base + 2, cy + r_base + 2], outline=(12, 12, 16, int(a * 0.85)), width=5)
    d.ellipse([cx - r_base, cy - r_base, cx + r_base, cy + r_base], outline=color + (a,), width=3)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=color + (a,))
    if crosshair:
        c2 = color + (int(a * 0.85),)
        g, ln = r_base + 8, 18
        d.line([(cx - g - ln, cy), (cx - g, cy)], fill=c2, width=3)
        d.line([(cx + g, cy), (cx + g + ln, cy)], fill=c2, width=3)
        d.line([(cx, cy - g - ln), (cx, cy - g)], fill=c2, width=3)
        d.line([(cx, cy + g), (cx, cy + g + ln)], fill=c2, width=3)


def draw_sound_ripple(
    d: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    max_r: float,
    color: tuple[int, int, int],
    phase: float,
    rings: int = 3,
    alpha: float = 1.0,
) -> None:
    if alpha <= 0.01:
        return
    for k in range(rings):
        p = (phase + k / float(rings)) % 1.0
        r = 10.0 + p * max_r
        a = int(round(150 * alpha * ((1.0 - p) ** 1.4)))
        if a > 4:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color + (a,), width=2)


class MapView:
    """正距円筒（基準緯度補正付き）の画面投影。"""

    def __init__(self, w: int, h: int, lon_min: float, lon_span: float, lat_max: float, lat0: float):
        self.w = w
        self.h = h
        self.lat0 = lat0
        self.c = math.cos(math.radians(lat0))
        self.k = w / (lon_span * self.c)
        self.lon_min = lon_min
        self.lat_max = lat_max
        self.lon_max = lon_min + lon_span
        self.lat_min = lat_max - h / self.k

    def xy(self, lat, lon):
        return (np.asarray(lon, dtype=np.float64) - self.lon_min) * self.c * self.k, (
            self.lat_max - np.asarray(lat, dtype=np.float64)
        ) * self.k


def load_polygons(path: Path) -> list[np.ndarray]:
    feats = json.loads(path.read_text(encoding="utf-8"))
    rings: list[np.ndarray] = []
    for f in feats:
        g = f["geom"]
        gtype = g["type"]
        if gtype == "Polygon":
            for ring in g["coordinates"][:1]:
                if len(ring) >= 3:
                    rings.append(np.asarray(ring, dtype=np.float32))
        elif gtype == "MultiPolygon":
            for poly in g["coordinates"]:
                ring = poly[0]
                if len(ring) >= 3:
                    rings.append(np.asarray(ring, dtype=np.float32))
    return rings


def render_coast_canvas(
    view: MapView,
    polys: list[np.ndarray],
    *,
    grid_step: float = 0.0,
    coast_width: int = 2,
    halo_blur: int = 10,
) -> tuple[Image.Image, np.ndarray]:
    """固有灰の夜海・海岸ハロー・陸地ポリゴン・経緯線を描いたベースキャンバスを作る。"""
    w, h = view.w, view.h
    land_mask = Image.new("L", (w, h), 0)
    edge_mask = Image.new("L", (w, h), 0)
    dl = ImageDraw.Draw(land_mask)
    de = ImageDraw.Draw(edge_mask)

    for ring in polys:
        x, y = view.xy(ring[:, 1], ring[:, 0])
        if x.max() < -15 or x.min() > w + 15 or y.max() < -15 or y.min() > h + 15:
            continue
        pts = list(zip(x.tolist(), y.tolist()))
        if len(pts) > 2:
            dl.polygon(pts, fill=255)
            de.line(pts + [pts[0]], fill=255, width=coast_width)

    lm = np.asarray(land_mask, dtype=np.float32) / 255.0
    em = np.asarray(edge_mask, dtype=np.float32) / 255.0
    halo = np.asarray(land_mask.filter(ImageFilter.GaussianBlur(halo_blur)), dtype=np.float32) / 255.0

    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx, ny = xx / float(w), yy / float(h)
    r = np.hypot((nx - 0.62) * 1.15, (ny - 0.50) * 1.15)
    vig = np.clip(1.0 - 0.36 * (r ** 1.6), 0.55, 1.0)[..., None]

    ocean = (np.array(BG_DARK, dtype=np.float32) / 255.0) * (0.82 + 0.25 * vig)
    ocean = ocean + halo[..., None] * np.array([0.030, 0.028, 0.042], dtype=np.float32)
    land = np.array(LAND_DARK, dtype=np.float32) / 255.0
    arr = ocean * (1.0 - lm[..., None]) + land * lm[..., None]
    edge_col = np.array(COAST_COL, dtype=np.float32) / 255.0
    arr = arr * (1.0 - 0.48 * em[..., None]) + edge_col * (0.48 * em[..., None])

    im = Image.fromarray((np.clip(arr, 0.0, 1.0) * 255.0).astype(np.uint8))
    if grid_step > 0.0:
        dr = ImageDraw.Draw(im, "RGBA")
        lon_s = math.floor(view.lon_min / grid_step) * grid_step
        lon_v = lon_s
        while lon_v <= view.lon_max + grid_step:
            gx = float(view.xy(view.lat0, lon_v)[0])
            if 0 <= gx < w:
                dr.line([(gx, 0), (gx, h)], fill=GRID_COL + (22,), width=1)
            lon_v += grid_step
        lat_s = math.floor(view.lat_min / grid_step) * grid_step
        lat_v = lat_s
        while lat_v <= view.lat_max + grid_step:
            gy = float(view.xy(lat_v, view.lon_min)[1])
            if 0 <= gy < h:
                dr.line([(0, gy), (w, gy)], fill=GRID_COL + (22,), width=1)
            lat_v += grid_step
    return im, lm


def rasterize_mesh_layer(
    base_im: Image.Image,
    view: MapView,
    lon: np.ndarray,
    lat: np.ndarray,
    state: np.ndarray,
    pop_arr: np.ndarray,
    *,
    cell_px: int | None = None,
    glow_sigma: float = 2.5,
) -> Image.Image:
    """250m 実測メッシュを NumPy で高速・高精細に描画する。

    cell_px=None のときは投影倍率から 250m メッシュの実際のピクセル幅・高さを自動計算し、
    ズーム地図でも隙間（網目）の出ないシームレスな面描画を行う。
    """
    w, h = view.w, view.h
    pad_lon = (view.lon_max - view.lon_min) * 0.03
    pad_lat = (view.lat_max - view.lat_min) * 0.03
    m = (
        (lon >= view.lon_min - pad_lon)
        & (lon <= view.lon_max + pad_lon)
        & (lat >= view.lat_min - pad_lat)
        & (lat <= view.lat_max + pad_lat)
    )
    if not np.any(m):
        return base_im.copy()

    xs, ys = view.xy(lat[m], lon[m])
    ix = np.round(xs).astype(np.int32)
    iy = np.round(ys).astype(np.int32)
    st = state[m]
    pp = pop_arr[m]

    inb = (ix >= 0) & (ix < w) & (iy >= 0) & (iy < h)
    ix, iy, st, pp = ix[inb], iy[inb], st[inb], pp[inb]

    # 高優先度 (indoor > outdoor > silent) を上書き描画するためのコードグリッド (0=empty, 1=silent, 2=silent_hi, 3=out, 4=in)
    grid = np.zeros((h, w), dtype=np.uint8)
    s_code = np.where(st == 2, 4, np.where(st == 1, 3, np.where(pp >= 350, 2, 1))).astype(np.uint8)

    if cell_px is None:
        cw = max(2, int(math.ceil((1.0 / 320.0) * view.c * view.k)) + 1)
        ch = max(2, int(math.ceil((1.0 / 480.0) * view.k)) + 1)
    else:
        cw = ch = int(cell_px)

    rx0, ry0 = -(cw // 2), -(ch // 2)
    for dy in range(ry0, ry0 + ch):
        yy = iy + dy
        vy = (yy >= 0) & (yy < h)
        for dx in range(rx0, rx0 + cw):
            xx = ix + dx
            v = vy & (xx >= 0) & (xx < w)
            np.maximum.at(grid, (yy[v], xx[v]), s_code[v])

    arr = np.asarray(base_im, dtype=np.float32).copy()
    lut = np.array(
        [
            [0.0, 0.0, 0.0],
            MESH_SILENT,
            MESH_SILENT_HI,
            MESH_OUTDOOR,
            MESH_INDOOR,
        ],
        dtype=np.float32,
    )
    occ = grid > 0
    arr[occ] = lut[grid[occ]]

    # 鐘の届く領域に繊細な夜灯りブルームを加える
    if glow_sigma > 0.2:
        bright = np.zeros((h, w, 3), dtype=np.uint8)
        m_out = grid == 3
        m_in = grid == 4
        bright[m_out] = MESH_OUTDOOR
        bright[m_in] = LANTERN_GLOW
        bloom = np.asarray(Image.fromarray(bright).filter(ImageFilter.GaussianBlur(glow_sigma)), dtype=np.float32)
        arr = np.clip(arr + bloom * 0.42, 0.0, 255.0)

    return Image.fromarray(arr.astype(np.uint8))


def overlay_temples_points(
    im: Image.Image,
    view: MapView,
    t_lon: np.ndarray,
    t_lat: np.ndarray,
    *,
    color: tuple[int, int, int] = PAPER_WHITE,
    radius: int = 2,
    alpha: float = 0.85,
) -> Image.Image:
    """実測の地理院寺院記号の座標点を重ねる。"""
    m = (
        (t_lon >= view.lon_min)
        & (t_lon <= view.lon_max)
        & (t_lat >= view.lat_min)
        & (t_lat <= view.lat_max)
    )
    if not np.any(m):
        return im
    xs, ys = view.xy(t_lat[m], t_lon[m])
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    c_fill = col_a(color, alpha)
    c_halo = col_a(LANTERN_GLOW, alpha * 0.35)
    r = radius
    for x, y in zip(xs.tolist(), ys.tolist()):
        if r >= 2:
            d.ellipse((x - r - 1, y - r - 1, x + r + 1, y + r + 1), fill=c_halo)
        d.ellipse((x - r, y - r, x + r, y + r), fill=c_fill)
    out = im.convert("RGBA")
    out.alpha_composite(ov)
    return out.convert("RGB")


def add_left_scrim(
    im: Image.Image,
    width: int = 820,
    max_alpha: float = 0.92,
    solid_width: int = 440,
) -> Image.Image:
    w, h = im.size
    arr = np.asarray(im, dtype=np.float32)
    xs = np.arange(w, dtype=np.float32)
    span = max(float(width - solid_width), 1.0)
    t_fade = np.clip((width - xs) / span, 0.0, 1.0)
    a = (t_fade * t_fade * (3.0 - 2.0 * t_fade)) * max_alpha
    bg = np.array(BG_DARK, dtype=np.float32)[None, None, :]
    out = arr * (1.0 - a[None, :, None]) + bg * a[None, :, None]
    return Image.fromarray(np.clip(out, 0.0, 255.0).astype(np.uint8))


def zoom_pan(im: Image.Image, z: float, cx_norm: float = 0.5, cy_norm: float = 0.5, out_size: tuple[int, int] = (W, H)) -> Image.Image:
    sw, sh = im.size
    ow, oh = out_size
    vw = sw / z
    vh = vw * oh / ow
    if vh > sh / z:
        vh = sh / z
        vw = vh * ow / oh
    x0 = max(0.0, min(sw - vw, sw * cx_norm - vw / 2.0))
    y0 = max(0.0, min(sh - vh, sh * cy_norm - vh / 2.0))
    return im.transform(out_size, Image.AFFINE, (vw / ow, 0.0, x0, 0.0, vh / oh, y0), resample=Image.BILINEAR)


class JoyaOpening:
    def __init__(self) -> None:
        timing_p = HERE / "out" / "voice" / "timing.json"
        self.meta = json.loads(timing_p.read_text(encoding="utf-8"))
        self.total = float(self.meta["total"])
        self.cuts = self.meta["cuts"]
        self.lines = self.meta["lines"]
        self.L = {l["key"]: l for l in self.lines}

        mesh = np.load(CACHE / "joya_gsi_mesh.npz")
        self.m_pref = mesh["pref"]
        self.m_pop = mesh["pop"]
        self.m_lon = mesh["lon"]
        self.m_lat = mesh["lat"]
        self.m_dist = mesh["dist"]
        self.m_n1k = mesh["n1k"]
        self.m_ok_out = mesh["ok_out"]
        self.m_ok_in = mesh["ok_in"]

        temples = np.load(CACHE / "joya_gsi_temples.npz")
        self.t_lon = temples["lon"]
        self.t_lat = temples["lat"]
        self.t_pref = temples["pref"]

        self.polys_low = load_polygons(CACHE / "joya_jp_low.json")
        self.polys_hi = load_polygons(CACHE / "joya_jp_hi.json")

        # 状態配列: 音響モデル (ok_in=2, ok_out=1, silent=0) vs 距離のみ (<=500m=2, <=1000m=1, >1000m=0)
        self.state_acoustic = np.where(self.m_ok_in, 2, np.where(self.m_ok_out, 1, 0)).astype(np.uint8)
        self.state_distance = np.where(self.m_dist <= 500.0, 2, np.where(self.m_dist <= 1000.0, 1, 0)).astype(np.uint8)

        self._build_cut_bases()

        # 静かな冬の夜気パーティクル（極めて控えめな光の粒）
        rng = np.random.default_rng(1231)
        self.mote_x0 = rng.uniform(0, W, 38)
        self.mote_y0 = rng.uniform(0, H, 38)
        self.mote_vx = rng.uniform(-8, 6, 38)
        self.mote_vy = rng.uniform(-16, -5, 38)
        self.mote_r = rng.uniform(1.2, 2.6, 38)
        self.mote_a = rng.uniform(28, 76, 38)

    def at(self, key: str, kana_prefix: str | None = None) -> float:
        l = self.L[key]
        if kana_prefix is None:
            return float(l["start"])
        for k, dt in l.get("phrases", []):
            if k.startswith(kana_prefix):
                return float(l["start"]) + float(dt)
        return float(l["start"])

    def _build_cut_bases(self) -> None:
        # --- Cut 1: 関東マップ (距離のみ vs 実測音響ドーナツ) ---
        self.v_kanto = MapView(W, H, lon_min=138.32, lon_span=2.28, lat_max=36.18, lat0=35.68)
        kanto_coast, _ = render_coast_canvas(self.v_kanto, self.polys_hi, grid_step=0.25, coast_width=2, halo_blur=10)
        kanto_dist_raw = rasterize_mesh_layer(
            kanto_coast, self.v_kanto, self.m_lon, self.m_lat, self.state_distance, self.m_pop, cell_px=None, glow_sigma=2.2
        )
        kanto_dist_raw = overlay_temples_points(
            kanto_dist_raw, self.v_kanto, self.t_lon, self.t_lat, color=PAPER_WHITE, radius=1, alpha=0.50
        )
        kanto_ac_raw = rasterize_mesh_layer(
            kanto_coast, self.v_kanto, self.m_lon, self.m_lat, self.state_acoustic, self.m_pop, cell_px=None, glow_sigma=2.6
        )
        self.kanto_dist = add_left_scrim(kanto_dist_raw, width=850, max_alpha=0.92, solid_width=470)
        self.kanto_ac = add_left_scrim(kanto_ac_raw, width=850, max_alpha=0.92, solid_width=470)

        # --- Cut 2 & Cut 5: 全国日本列島マップ（北海道〜九州が字幕帯の上へ綺麗に収まる画角） ---
        self.v_jp = MapView(W, H, lon_min=113.4, lon_span=37.6, lat_max=46.65, lat0=36.5)
        jp_coast, _ = render_coast_canvas(self.v_jp, self.polys_low, grid_step=5.0, coast_width=2, halo_blur=12)
        self.jp_coast = add_left_scrim(jp_coast, width=740, max_alpha=0.78, solid_width=420)

        jp_ac_raw = rasterize_mesh_layer(
            jp_coast, self.v_jp, self.m_lon, self.m_lat, self.state_acoustic, self.m_pop, cell_px=2, glow_sigma=2.2
        )
        self.jp_ac = add_left_scrim(jp_ac_raw, width=760, max_alpha=0.84, solid_width=440)

        # 66,285 寺の北→南ソート済みスクリーン座標（Cut 2 の点灯アニメーション用）
        tx, ty = self.v_jp.xy(self.t_lat, self.t_lon)
        inb = (tx >= 540) & (tx < W - 20) & (ty >= 20) & (ty < H - 40)
        order = np.argsort(ty[inb])
        self.jp_tx = np.round(tx[inb][order]).astype(np.int32)
        self.jp_ty = np.round(ty[inb][order]).astype(np.int32)

        # --- Cut 3: 京都盆地 vs 東京中心（同一緯度経度スケール 0.56° 幅・シームレス 250m 面描画） ---
        self.v_kyoto = MapView(960, H, lon_min=135.48, lon_span=0.56, lat_max=35.24, lat0=35.01)
        ky_coast, _ = render_coast_canvas(self.v_kyoto, self.polys_hi, grid_step=0.1, coast_width=2, halo_blur=8)
        ky_ac = rasterize_mesh_layer(
            ky_coast, self.v_kyoto, self.m_lon, self.m_lat, self.state_acoustic, self.m_pop, cell_px=None, glow_sigma=3.2
        )
        self.kyoto_base = overlay_temples_points(
            ky_ac, self.v_kyoto, self.t_lon, self.t_lat, color=WHITE, radius=2, alpha=0.80
        )

        self.v_tokyo_c = MapView(960, H, lon_min=139.46, lon_span=0.56, lat_max=35.91, lat0=35.68)
        tyo_coast, _ = render_coast_canvas(self.v_tokyo_c, self.polys_hi, grid_step=0.1, coast_width=2, halo_blur=8)
        tyo_ac = rasterize_mesh_layer(
            tyo_coast, self.v_tokyo_c, self.m_lon, self.m_lat, self.state_acoustic, self.m_pop, cell_px=None, glow_sigma=3.0
        )
        # 東京の暗い中心部にも「寺は確かに存在する」ことを示す微小寺院点
        self.tokyo_c_base = overlay_temples_points(
            tyo_ac, self.v_tokyo_c, self.t_lon, self.t_lat, color=ICE_BLUE, radius=2, alpha=0.64
        )

        # --- Cut 4: 東京湾岸ズーム（江東湾岸・浦安・幕張の空白・シームレス 250m 面描画） ---
        self.v_bay = MapView(W, H, lon_min=139.44, lon_span=0.76, lat_max=35.81, lat0=35.64)
        bay_coast, _ = render_coast_canvas(self.v_bay, self.polys_hi, grid_step=0.1, coast_width=2, halo_blur=10)
        bay_ac = rasterize_mesh_layer(
            bay_coast, self.v_bay, self.m_lon, self.m_lat, self.state_acoustic, self.m_pop, cell_px=None, glow_sigma=3.2
        )
        bay_ac = overlay_temples_points(
            bay_ac, self.v_bay, self.t_lon, self.t_lat, color=PAPER_WHITE, radius=2, alpha=0.80
        )
        self.bay_base = add_left_scrim(bay_ac, width=840, max_alpha=0.93, solid_width=470)

        # Cut 4 右下の「ある地域」シークレット・ミニプレビュー（名称・数値は完全非公開）
        v_south = MapView(382, 208, lon_min=127.00, lon_span=1.72, lat_max=26.92, lat0=26.45)
        s_coast, _ = render_coast_canvas(v_south, self.polys_hi, grid_step=0.0, coast_width=2, halo_blur=6)
        s_ac = rasterize_mesh_layer(
            s_coast, v_south, self.m_lon, self.m_lat, self.state_acoustic, self.m_pop, cell_px=3, glow_sigma=2.0
        )
        self.secret_inset = s_ac

    def draw_night_motes(self, d: ImageDraw.ImageDraw, t: float, alpha_mult: float = 0.75) -> None:
        xs = (self.mote_x0 + self.mote_vx * t) % W
        ys = (self.mote_y0 + self.mote_vy * t) % (H - 36)
        for x, y, r, a in zip(xs, ys, self.mote_r, self.mote_a):
            aa = clamp01((a / 255.0) * alpha_mult)
            if aa > 0.02:
                d.ellipse([x - r, y - r, x + r, y + r], fill=col_a(PAPER_WHITE, aa))

    def draw_viewfinder(self, d: ImageDraw.ImageDraw, t: float) -> None:
        c = (168, 170, 182, 92)
        pad, clen = 34, 26
        for x0, y0, dx, dy in [
            (pad, pad, 1, 1),
            (W - pad, pad, -1, 1),
            (pad, H - 56, 1, -1),
            (W - pad, H - 56, -1, -1),
        ]:
            d.line([(x0, y0), (x0 + dx * clen, y0)], fill=c, width=2)
            d.line([(x0, y0), (x0, y0 + dy * clen)], fill=c, width=2)
        a = ramp(t, 0.10, 0.35)
        if a > 0.01:
            pulse = 0.55 + 0.45 * math.sin(t * 3.6)
            d.ellipse([54, 48, 68, 62], fill=col_a(ANOMALY_RED, a * pulse))
            draw_text(
                d,
                (80, 42),
                "ACOUSTIC-1231  //  大みそか 23:45 音響観測",
                22,
                kind="sans_b",
                fill=SILVER,
                alpha=a * 0.90,
                stroke=2,
            )

    def draw_legend(self, d: ImageDraw.ImageDraw, alpha: float, x0: int = W - 360, y0: int = H - 224) -> None:
        if alpha <= 0.01:
            return
        d.rounded_rectangle(
            [x0, y0, x0 + 308, y0 + 132],
            radius=10,
            fill=PANEL_DARK + (int(224 * alpha),),
            outline=(116, 116, 128, int(190 * alpha)),
            width=1,
        )
        items = [
            (MESH_INDOOR, "家の中でも聞こえる"),
            (MESH_OUTDOOR, "屋外なら聞こえる"),
            (MESH_SILENT_HI, "聞こえない（騒音・距離）"),
        ]
        for idx, (col, lbl) in enumerate(items):
            yy = y0 + 24 + idx * 36
            d.rectangle([x0 + 18, yy, x0 + 42, yy + 20], fill=col_a(col, alpha), outline=col_a(SILVER, 0.45 * alpha))
            draw_text(d, (x0 + 54, yy + 10), lbl, 21, kind="sans_b", fill=PAPER_WHITE, anchor="lm", alpha=alpha)

    # -------------------------------------------------------------------------
    # Cut 1: 関東マップ（距離のみ → 実測音響ドーナツへのライブ切替）
    # -------------------------------------------------------------------------
    def render_cut1(self, t: float, a: float, b: float) -> Image.Image:
        t_ihen = self.at("anomaly_1", "イヘンガ")
        t_tera = self.at("anomaly_2", "テラワ")
        t_kane = self.at("anomaly_2", "ジョヤノカネガ")
        t_kiko = self.at("anomaly_2", "キコエマセン")

        sweep_start = t_kane - 0.55
        sweep_dur = 1.55
        su = ease((t - sweep_start) / sweep_dur)
        scan_x = int(660 + (1890 - 660) * su)

        if su <= 0.0:
            base = self.kanto_dist.copy()
        elif su >= 1.0:
            base = self.kanto_ac.copy()
        else:
            out = np.asarray(self.kanto_dist).copy()
            out[:, :scan_x] = np.asarray(self.kanto_ac)[:, :scan_x]
            base = Image.fromarray(out)

        im = base.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_night_motes(d, t, 0.70)

        # スキャンライン演出
        if 0.0 < su < 1.0:
            ba = math.sin(math.pi * su)
            for dx, wa in [(-24, 20), (-12, 46), (-4, 110), (0, 240), (4, 110), (12, 46)]:
                xx = scan_x + dx
                if 0 <= xx < W:
                    d.line([(xx, 78), (xx, H - 64)], fill=(217, 20, 30, int(wa * ba)), width=3)
            draw_text(
                d,
                (min(scan_x + 18, W - 290), 144),
                "夜の騒音・ビル街を加味",
                25,
                kind="sans_b",
                fill=RED_BRIGHT,
                alpha=ba,
                stroke=3,
            )

        # 右上モードピル
        pa = ramp(t, 0.20, 0.30)
        if pa > 0.01:
            px0, py0, pw, ph = W - 520, 44, 464, 62
            is_ac = su >= 0.42
            bg_c = CRIMSON_DARK + (int(238 * pa),) if is_ac else (0, 62, 186, int(232 * pa))
            ol_c = RED_BRIGHT + (int(240 * pa),) if is_ac else ICE_BLUE + (int(235 * pa),)
            d.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=10, fill=bg_c, outline=ol_c, width=2)
            lbl = "音の計算（騒音・ビル街を加味）" if is_ac else "距離だけ（最寄りの寺から 1 km 以内）"
            draw_text(d, (px0 + pw / 2, py0 + ph / 2), lbl, 24, kind="sans_b", fill=WHITE, anchor="mm", alpha=pa)

        # 左側タイポグラフィ
        ha = 0.88 + 0.12 * ramp(t, 0.0, 0.25)
        draw_text(d, (62, 134), "12月31日  大みそか", 40, kind="sans_b", fill=ICE_BLUE, alpha=ha, stroke=4)
        draw_text(d, (62, 196), "東京の夜に、", 78, kind="serif_b", fill=WHITE, alpha=ha, stroke=6)
        draw_text(d, (62, 290), "除夜の鐘", 92, kind="serif_b", fill=PAPER_WHITE, alpha=ha, stroke=7)

        # 異変スタンプ
        if t >= t_ihen - 0.05:
            k = pop(t, t_ihen - 0.05)
            ia = ramp(t, t_ihen - 0.05, 0.14)
            bw, bh = int(192 * k), int(88 * k)
            cx, cy = 468 + 96, 294 + 44
            d.rectangle(
                [cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2],
                fill=CRIMSON_DARK + (int(240 * ia),),
                outline=RED_BRIGHT + (int(248 * ia),),
                width=3,
            )
            draw_text(d, (cx, cy), "異 変", int(52 * k), kind="serif_b", fill=WHITE, anchor="mm", alpha=ia)

        # 事前常識カード（「寺はすぐ近くにある」→「聞こえない」へ反転）
        ca = ramp(t, t_tera - 0.15, 0.28)
        if ca > 0.01:
            d.line([(62, 424), (664, 424)], fill=(120, 122, 136, int(160 * ca)), width=2)
            if su < 0.55:
                draw_text(d, (62, 448), "歩いて行ける距離に、寺が密集", 34, kind="sans_b", fill=PAPER_WHITE, alpha=ca, stroke=4)
                draw_text(d, (62, 502), "距離だけで見れば、都心は一面の明かり", 26, kind="sans_b", fill=SILVER, alpha=ca, stroke=3)
            else:
                ra = ramp(t, sweep_start + sweep_dur * 0.45, 0.25)
                draw_text(d, (62, 448), "東京のど真ん中だけ、暗く沈む", 36, kind="sans_b", fill=RED_BRIGHT, alpha=ra, stroke=4)
                # 黒塗り調査票カード（順位の数字は非公開で伏せる）
                rx0, ry0, rw, rh = 62, 514, 596, 178
                d.rounded_rectangle(
                    [rx0, ry0, rx0 + rw, ry0 + rh],
                    radius=12,
                    fill=PANEL_DARK + (int(240 * ra),),
                    outline=ANOMALY_RED + (int(235 * ra),),
                    width=3,
                )
                draw_text(d, (rx0 + 26, ry0 + 22), "除夜の鐘が聞こえる人の割合｜東京都", 26, kind="sans_b", fill=SILVER, alpha=ra)
                draw_text(d, (rx0 + 26, ry0 + 76), "全国順位", 36, kind="serif_b", fill=WHITE, alpha=ra)
                bx, by, bw2, bh2 = rx0 + 196, ry0 + 68, 250, 62
                d.rectangle([bx, by, bx + bw2, by + bh2], fill=(32, 32, 40, int(255 * ra)), outline=ANOMALY_RED + (int(220 * ra),), width=2)
                draw_text(d, (bx + bw2 / 2, by + bh2 / 2), "非 公 開", 30, kind="serif_b", fill=SILVER, anchor="mm", alpha=ra)
                draw_text(d, (bx + bw2 + 16, by + 6), "位", 44, kind="serif_b", fill=WHITE, alpha=ra)
                draw_text(d, (rx0 + 26, ry0 + 144), "※ 寺は近いのに、都心だけ「沈黙のドーナツ」に", 21, kind="sans_b", fill=MUTED, alpha=ra)

        # 東京中心部への赤照準ロック（スキャン通過後・東京湾の暗海域へラベル配置）
        tx, ty = (float(v) for v in self.v_kanto.xy(35.681, 139.740))
        if su > 0.48:
            ta = ramp(t, t_kiko - 0.35, 0.25)
            draw_target_ring(d, tx, ty, 64 * pop(t, t_kiko - 0.35), ANOMALY_RED, alpha=ta, pulse_phase=(t - t_kane) * 0.7, crosshair=True)
            lx, ly = tx + 164, ty + 112
            d.line([(tx + 46, ty + 46), (lx - 84, ly - 24)], fill=col_a(ANOMALY_RED, 0.90 * ta), width=2)
            d.rounded_rectangle(
                [lx - 110, ly - 48, lx + 110, ly + 48],
                radius=10,
                fill=PANEL_DARK + (int(232 * ta),),
                outline=ANOMALY_RED + (int(225 * ta),),
                width=2,
            )
            draw_text(d, (lx, ly - 16), "東京23区", 34, kind="serif_b", fill=WHITE, anchor="mm", alpha=ta)
            draw_text(d, (lx, ly + 22), "沈黙の中心", 24, kind="sans_b", fill=RED_BRIGHT, anchor="mm", alpha=ta)
        else:
            ta0 = ramp(t, 0.35, 0.30)
            draw_target_ring(d, tx, ty, 36, ICE_BLUE, alpha=ta0 * 0.85, pulse_phase=t * 0.45)
            draw_pill_label(d, tx + 136, ty + 4, "東京23区", 30, kind="serif_b", fill=WHITE, outline=ICE_BLUE, alpha=ta0)

        self.draw_legend(d, ramp(t, 0.25, 0.35))
        im.alpha_composite(ov)
        return im

    # -------------------------------------------------------------------------
    # Cut 2: 全国 66,285 寺 × 1 億 2,614 万人 250 m 音響実測スケール
    # -------------------------------------------------------------------------
    def render_cut2(self, t: float, a: float, b: float) -> Image.Image:
        t_s1 = self.at("scale_1")
        t_s2 = self.at("scale_2")
        t_oto = self.at("scale_2", "オトノ")

        u = (t - a) / max(b - a, 1e-6)
        bloom_u = ease((t - (t_oto - 0.35)) / 1.45)

        # 寺院の北→南点灯フェーズ + 音響メッシュ展開フェーズ
        if bloom_u <= 0.01:
            base = self.jp_coast.copy()
        elif bloom_u >= 0.99:
            base = self.jp_ac.copy()
        else:
            base = Image.blend(self.jp_coast, self.jp_ac, bloom_u)

        z = 1.0 + 0.05 * ease(u)
        base = zoom_pan(base, z, 0.54, 0.49)

        im = base.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        # 66,285 寺が北海道から九州へ光点として点灯する（bloom 完了にかけて音響マップへ溶け込む）
        dot_u = ease_out((t - (t_s1 + 0.35)) / 3.85)
        dot_vis = 1.0 - 0.65 * bloom_u
        if dot_u > 0.01 and dot_vis > 0.02:
            n_show = int(len(self.jp_tx) * dot_u)
            vw, vh = W / z, H / z
            x0 = max(0.0, min(W - vw, W * 0.54 - vw / 2.0))
            y0 = max(0.0, min(H - vh, H * 0.49 - vh / 2.0))
            # 66,285 点をサブサンプリングせず配列演算で高速描画
            pts_x = np.round((self.jp_tx[:n_show] - x0) * W / vw).astype(np.int32)
            pts_y = np.round((self.jp_ty[:n_show] - y0) * H / vh).astype(np.int32)
            ok = (pts_x >= 560) & (pts_x < W - 4) & (pts_y >= 4) & (pts_y < H - 34)
            dot_buf = np.zeros((H, W, 4), dtype=np.uint8)
            a_val = int(round(230 * dot_vis))
            dot_buf[pts_y[ok], pts_x[ok]] = [LANTERN_GLOW[0], LANTERN_GLOW[1], LANTERN_GLOW[2], a_val]
            # 1px 広げて視認性確保
            dot_buf[np.minimum(pts_y[ok] + 1, H - 1), pts_x[ok]] = [PAPER_WHITE[0], PAPER_WHITE[1], PAPER_WHITE[2], int(a_val * 0.85)]
            im.alpha_composite(Image.fromarray(dot_buf, "RGBA"))

        self.draw_night_motes(d, t, 0.65)

        # 左側データ実測カウントアップ
        c1_a = ramp(t, a + 0.15, 0.35)
        n_temples = int(round(66285 * ease_out((t - (t_s1 + 0.30)) / 3.2)))
        draw_text(d, (62, 128), "全国音響シミュレーション", 34, kind="sans_b", fill=ICE_BLUE, alpha=c1_a, stroke=4)
        draw_text(d, (62, 184), "国土地理院 地図記号「寺院」", 26, kind="sans_b", fill=SILVER, alpha=c1_a, stroke=3)
        draw_text(d, (62, 224), f"{n_temples:,}", 94, kind="sans_xb", fill=PAPER_WHITE, alpha=c1_a, stroke=6)
        w_nt = get_font("sans_xb", 94).getlength(f"{n_temples:,}")
        draw_text(d, (62 + w_nt + 14, 272), "か寺", 42, kind="serif_b", fill=LANTERN_GLOW, alpha=c1_a, stroke=5)

        c2_a = ramp(t, t_s2 - 0.10, 0.35)
        if c2_a > 0.01:
            n_pop = int(round(12614 * ease_out((t - t_s2) / 2.2)))
            d.line([(62, 356), (636, 356)], fill=(120, 122, 136, int(150 * c2_a)), width=2)
            draw_text(d, (62, 378), "令和2年国勢調査 250mメッシュ", 26, kind="sans_b", fill=SILVER, alpha=c2_a, stroke=3)
            if n_pop >= 10000:
                s4 = f"{n_pop % 10000:04d}"
                pop_str = f"1億{s4[0]},{s4[1:]}万人"
            else:
                pop_str = f"{n_pop:,}万人"
            draw_text(d, (62, 420), pop_str, 70, kind="serif_b", fill=WHITE, alpha=c2_a, stroke=6)

        # 音の減衰モデル小図（科学的精度の裏付け）
        m_a = ramp(t, t_oto - 0.25, 0.40)
        if m_a > 0.01:
            mx0, my0, mw, mh = 62, 536, 566, 250
            d.rounded_rectangle(
                [mx0, my0, mx0 + mw, my0 + mh],
                radius=12,
                fill=PANEL_DARK + (int(232 * m_a),),
                outline=(104, 106, 122, int(200 * m_a)),
                width=2,
            )
            draw_text(d, (mx0 + 24, my0 + 20), "梵鐘の音響伝搬モデル", 27, kind="sans_b", fill=WHITE, alpha=m_a)
            draw_text(d, (mx0 + 24, my0 + 56), "倍距離 -6 dB ＋ 空気吸収 ＋ 夜の暗騒音・建物遮音", 20, kind="sans_b", fill=MUTED, alpha=m_a)
            # 減衰カーブ描画（田舎 vs ビル街）
            gx0, gy0, gx1, gy1 = mx0 + 36, my0 + 104, mx0 + mw - 36, my0 + mh - 46
            d.line([(gx0, gy1), (gx1, gy1)], fill=col_a(SILVER, 0.55 * m_a), width=2)
            d.line([(gx0, gy0), (gx0, gy1)], fill=col_a(SILVER, 0.55 * m_a), width=2)
            curve_u = ease((t - (t_oto - 0.05)) / 1.4)
            n_seg = max(2, int(40 * curve_u))
            pts_rural, pts_city = [], []
            for k in range(n_seg):
                frac = k / 39.0
                xx = gx0 + (gx1 - gx0) * frac
                y_r = gy0 + (gy1 - gy0) * (1.0 - math.exp(-1.5 * frac)) * 0.72
                y_c = gy0 + (gy1 - gy0) * (1.0 - math.exp(-5.2 * frac)) * 0.94
                pts_rural.append((xx, y_r))
                pts_city.append((xx, y_c))
            if len(pts_rural) >= 2:
                d.line(pts_rural, fill=col_a(LANTERN_GLOW, m_a), width=4)
                d.line(pts_city, fill=col_a(ANOMALY_RED, m_a), width=4)
            draw_text(d, (gx1, gy0 + 18), "静かな郊外（遠くまで届く）", 19, kind="sans_b", fill=LANTERN_GLOW, anchor="ra", alpha=m_a)
            draw_text(d, (gx1, gy1 - 10), "都心のビル街（急減衰）", 19, kind="sans_b", fill=RED_BRIGHT, anchor="rs", alpha=m_a)
            draw_text(d, (gx0, gy1 + 10), "寺 0m", 18, kind="sans_b", fill=MUTED, alpha=m_a)
            draw_text(d, (gx1, gy1 + 10), "距離", 18, kind="sans_b", fill=MUTED, anchor="ra", alpha=m_a)

        if bloom_u > 0.35:
            self.draw_legend(d, ramp(t, t_oto + 0.4, 0.35))

        im.alpha_composite(ov)
        return im

    # -------------------------------------------------------------------------
    # Cut 3: 京都（一面が鐘） vs 東京（寺があるのに沈黙の中心） 2分割比較
    # -------------------------------------------------------------------------
    def render_cut3(self, t: float, a: float, b: float) -> Image.Image:
        t_ky = self.at("kyoto_tokyo", "キョオトワ")
        t_tyo = self.at("kyoto_tokyo", "トオキョオノ")
        t_dark = self.at("kyoto_tokyo", "クラクヌケマス")

        u_l = (t - a) / max(b - a, 1e-6)
        u_r = max(0.0, (t - (t_tyo - 0.35)) / max(b - (t_tyo - 0.35), 1e-6))
        zl = 1.0 + 0.08 * ease(u_l)
        zr = 1.0 + 0.08 * ease(u_r)

        left_bg = zoom_pan(self.kyoto_base, zl, 0.50, 0.50, out_size=(960, H))
        right_bg = zoom_pan(self.tokyo_c_base, zr, 0.50, 0.50, out_size=(960, H))

        r_rev = ease((t - (t_tyo - 0.45)) / 0.55)
        if r_rev < 1.0:
            right_bg = Image.fromarray((np.asarray(right_bg, np.float32) * (0.24 + 0.76 * r_rev)).astype(np.uint8))

        base = Image.new("RGB", (W, H), BG_DARK)
        base.paste(left_bg, (0, 0))
        base.paste(right_bg, (960, 0))

        def p_half(view: MapView, lat: float, lon: float, z_val: float, x_off: int) -> tuple[float, float]:
            px, py = (float(v) for v in view.xy(lat, lon))
            vw, vh = 960.0 / z_val, H / z_val
            return x_off + (px - (960.0 - vw) / 2.0) * 960.0 / vw, (py - (H - vh) / 2.0) * H / vh

        im = base.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        # 上部スクリム（パネル見出しの可読性確保）
        scrim_h = 315
        scrim = np.zeros((scrim_h, W, 4), dtype=np.uint8)
        for yy in range(scrim_h):
            scrim[yy, :, 0:3] = PANEL_DARK
            u_sc = clamp01((scrim_h - yy) / 145.0) if yy > 170 else 1.0
            scrim[yy, :, 3] = int(234 * (u_sc * u_sc * (3.0 - 2.0 * u_sc)))
        im.alpha_composite(Image.fromarray(scrim, "RGBA"), (0, 0))

        # 中央仕切り線＋同一スケールバッジ
        d.line([(960, 0), (960, H - 30)], fill=col_a(SILVER, 0.78), width=3)
        ba = ramp(t, a + 0.15, 0.30)
        if ba > 0.01:
            d.rounded_rectangle([720, 38, 1200, 92], radius=10, fill=PANEL_DARK + (int(242 * ba),), outline=col_a(SILVER, 0.78 * ba), width=2)
            draw_text(d, (960, 65), "同一スケール・同一条件 250m 音響比較", 24, kind="sans_b", fill=PAPER_WHITE, anchor="mm", alpha=ba)

        # 左: 京都盆地
        la = ramp(t, a + 0.15, 0.35)
        kx, ky = p_half(self.v_kyoto, 35.005, 135.776, zl, 0)
        draw_sound_ripple(d, kx, ky, 150, PAPER_WHITE, (t - a) * 0.42, rings=3, alpha=la * 0.90)
        draw_text(d, (64, 118), "京都盆地", 74, kind="serif_b", fill=PAPER_WHITE, alpha=la, stroke=6)
        k_ky = pop(t, t_ky) if t >= t_ky else 1.0
        draw_text(d, (382, 134), "一面の鐘", int(50 * k_ky), kind="serif_b", fill=LANTERN_GLOW, alpha=la, stroke=6)
        draw_text(d, (66, 208), "盆地全体がいくつもの鐘の音に重なって包まれる", 25, kind="sans_b", fill=SILVER, alpha=la, stroke=3)
        draw_pill_label(d, kx + 150, ky + 66, "京都中心部（寺院密集地）", 22, kind="sans_b", fill=PAPER_WHITE, outline=LANTERN_GLOW, alpha=la)

        # 右: 東京中心
        ra = ramp(t, t_tyo - 0.35, 0.35)
        if ra > 0.01:
            tx, ty = p_half(self.v_tokyo_c, 35.681, 139.740, zr, 960)
            draw_text(d, (1016, 118), "東京中心", 74, kind="serif_b", fill=WHITE, alpha=ra, stroke=6)
            k_tyo = pop(t, t_dark) if t >= t_dark else 1.0
            draw_text(d, (1334, 134), "沈黙の中心", int(50 * k_tyo), kind="serif_b", fill=RED_BRIGHT, alpha=ra, stroke=6)
            draw_text(d, (1018, 208), "青い点＝実在する寺院（寺はあるのに音が消える）", 25, kind="sans_b", fill=ICE_BLUE, alpha=ra, stroke=3)
            if t >= t_dark - 0.25:
                da = ramp(t, t_dark - 0.25, 0.25)
                draw_target_ring(d, tx, ty, 78 * pop(t, t_dark - 0.25), ANOMALY_RED, alpha=da, pulse_phase=(t - t_dark) * 0.75, crosshair=True)
                draw_pill_label(d, tx, ty + 114, "夜の騒音・ビル街で届かない", 24, kind="sans_b", fill=RED_BRIGHT, outline=ANOMALY_RED, alpha=da)

        im.alpha_composite(ov)
        return im

    # -------------------------------------------------------------------------
    # Cut 4: 東京湾岸ズーム（埋立地の静かな空白 ＋ ある地域の気配）
    # -------------------------------------------------------------------------
    def render_cut4(self, t: float, a: float, b: float) -> Image.Image:
        t_bay = self.at("bay_void", "トオキョオワンガンノ")
        t_ume = self.at("bay_void", "ウメタテチヤ")
        t_aru = self.at("bay_void", "アル")
        t_void = self.at("bay_void", "クウハクガ")

        u = (t - a) / max(b - a, 1e-6)
        z = 1.0 + 0.09 * ease(u)
        cx_n = 0.52 + 0.03 * ease(u)
        cy_n = 0.50 + 0.01 * ease(u)
        base = zoom_pan(self.bay_base, z, cx_n, cy_n)

        vw, vh = W / z, H / z
        x0 = max(0.0, min(W - vw, W * cx_n - vw / 2.0))
        y0 = max(0.0, min(H - vh, H * cy_n - vh / 2.0))

        def p_bay(lat: float, lon: float) -> tuple[float, float]:
            px, py = (float(v) for v in self.v_bay.xy(lat, lon))
            return (px - x0) * W / vw, (py - y0) * H / vh

        im = base.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_night_motes(d, t, 0.55)

        # 左側タイポグラフィ
        ha = ramp(t, a + 0.15, 0.35)
        d.rounded_rectangle([62, 122, 424, 170], radius=8, fill=DATA_BLUE + (int(230 * ha),), outline=ICE_BLUE + (int(220 * ha),), width=2)
        draw_text(d, (243, 146), "東京湾岸 250m 拡大地図", 25, kind="sans_b", fill=WHITE, anchor="mm", alpha=ha)

        draw_text(d, (62, 196), "埋立地では", 86, kind="serif_b", fill=WHITE, alpha=ha, stroke=7)
        k_ume = pop(t, t_ume) if t >= t_ume else 1.0
        draw_text(d, (62, 304), "鐘が鳴らない", int(82 * k_ume), kind="serif_b", fill=ICE_BLUE, alpha=ha, stroke=7)

        sub_a = ramp(t, t_ume + 0.25, 0.35)
        if sub_a > 0.01:
            d.rounded_rectangle([62, 430, 610, 520], radius=10, fill=PANEL_DARK + (int(235 * sub_a),), outline=ICE_BLUE + (int(220 * sub_a),), width=2)
            draw_text(d, (88, 475), "新しい街に、寺は移らなかった", 32, kind="sans_b", fill=PAPER_WHITE, anchor="lm", alpha=sub_a)
            draw_text(d, (66, 550), "白い点＝国土地理院の寺院（旧市街の縁で止まる）", 23, kind="sans_b", fill=SILVER, alpha=sub_a, stroke=3)

        # 湾岸3地点の空白ラベル（字幕帯にかからない上〜中段に配置）
        spots = [
            ("江東湾岸", 35.642, 139.798, (0, 82), t_bay + 0.5),
            ("浦安", 35.645, 139.908, (0, -80), t_ume + 0.1),
            ("幕張", 35.648, 140.042, (0, -80), t_ume + 0.45),
        ]
        for nm, slat, slon, (dx, dy), t_s in spots:
            sa = ramp(t, t_s, 0.30)
            if sa > 0.01:
                px, py = p_bay(slat, slon)
                draw_target_ring(d, px, py, 24, ICE_BLUE, alpha=sa, pulse_phase=(t - t_s) * 0.55)
                lx, ly = px + dx, py + dy
                d.line([(px, py + (24 if dy > 0 else -24)), (lx, ly + (-22 if dy > 0 else 22))], fill=col_a(ICE_BLUE, 0.85 * sa), width=2)
                draw_pill_label(d, lx, ly, nm, 28, kind="serif_b", fill=WHITE, outline=ICE_BLUE, alpha=sa)

        # 「ある地域には」のシークレット・インセット（名称・数値は完全非公開）
        sec_a = ramp(t, t_aru, 0.35)
        if sec_a > 0.01:
            ix0, iy0, iw, ih = W - 448, 622, 396, 268
            d.rounded_rectangle(
                [ix0, iy0, ix0 + iw, iy0 + ih],
                radius=12,
                fill=PANEL_DARK + (int(244 * sec_a),),
                outline=ANOMALY_RED + (int(238 * sec_a),),
                width=2,
            )
            ins_rgba = self.secret_inset.convert("RGBA")
            ins_rgba.putalpha(int(248 * sec_a))
            ov.alpha_composite(ins_rgba, (ix0 + 7, iy0 + 48))
            d.rectangle([ix0 + 7, iy0 + 48, ix0 + 7 + 382, iy0 + 48 + 208], outline=col_a(SILVER, 0.35 * sec_a), width=1)
            draw_text(d, (ix0 + iw / 2, iy0 + 24), "さらに「ある地域」にも巨大な空白", 22, kind="sans_b", fill=RED_BRIGHT, anchor="mm", alpha=sec_a)
            if t >= t_void:
                va = ramp(t, t_void, 0.25)
                d.rounded_rectangle([ix0 + 98, iy0 + 196, ix0 + 298, iy0 + 240], radius=6, fill=PANEL_DARK + (int(232 * va),), outline=ANOMALY_RED + (int(230 * va),), width=2)
                draw_text(d, (ix0 + 198, iy0 + 218), "地域名：非公開", 22, kind="sans_b", fill=PAPER_WHITE, anchor="mm", alpha=va)

        im.alpha_composite(ov)
        return im

    # -------------------------------------------------------------------------
    # Cut 5: 全国マップ回帰 ＋ 開いた問い ＋ 地理異変探索室の印
    # -------------------------------------------------------------------------
    def render_cut5(self, t: float, a: float, b: float) -> Image.Image:
        t_q1 = self.at("question_1")
        t_nan = self.at("question_1", "ナンワリニ")
        t_q2 = self.at("question_2")
        t_end = self.at("question_2", "キコエマスカ")

        u = (t - a) / max(b - a, 1e-6)
        z = 1.02 + 0.06 * ease(u)
        base = zoom_pan(self.jp_ac, z, 0.54, 0.49)

        vw, vh = W / z, H / z
        x0 = max(0.0, min(W - vw, W * 0.54 - vw / 2.0))
        y0 = max(0.0, min(H - vh, H * 0.49 - vh / 2.0))

        def p_jp(lat: float, lon: float) -> tuple[float, float]:
            px, py = (float(v) for v in self.v_jp.xy(lat, lon))
            return (px - x0) * W / vw, (py - y0) * H / vh

        im = base.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_night_motes(d, t, 0.85)

        # 全国主要都市に順次 `?` レーダーピン点灯（ネタバレなし・ラベル重なりゼロ配置）
        pin_list = [
            ("札幌", -18, 0),
            ("仙台", 18, 0),
            ("東京", 20, 4),
            ("名古屋", 22, 26),
            ("京都", -22, -22),
            ("大阪", -22, 26),
            ("福岡", -20, -4),
        ]
        for idx, (cname, dx, dy) in enumerate(pin_list):
            tp = a + 0.25 + idx * 0.26
            pa = ramp(t, tp, 0.25)
            if pa > 0.01:
                px, py = p_jp(*CITIES_JP[cname])
                c_pin = ANOMALY_RED if cname == "東京" else LANTERN_GLOW
                draw_target_ring(d, px, py, 10, c_pin, alpha=pa * 0.92, pulse_phase=(t - tp) * 0.55)
                anc = "rm" if dx < 0 else "lm"
                draw_text(d, (px + dx, py + dy), f"{cname} ？", 26, kind="sans_b", fill=WHITE, anchor=anc, alpha=pa * 0.96, stroke=4)

        # 左側ヒーロー問いかけ
        q1_a = ramp(t, t_q1 - 0.15, 0.35)
        draw_text(d, (64, 132), "除夜の鐘は、日本人の", 52, kind="serif_b", fill=SILVER, alpha=q1_a, stroke=5)
        k_nan = pop(t, t_nan) if t >= t_nan else 1.0
        draw_text(d, (62, 206), "何割に届く？", int(96 * k_nan), kind="serif_b", fill=PAPER_WHITE, alpha=q1_a, stroke=8)

        q2_a = ramp(t, t_q2 - 0.10, 0.35)
        if q2_a > 0.01:
            d.line([(64, 342), (648, 342)], fill=col_a(LANTERN_GLOW, 0.72 * q2_a), width=3)
            draw_text(d, (64, 368), "大みそかの夜、あなたの家に", 48, kind="serif_b", fill=WHITE, alpha=q2_a, stroke=5)
            draw_text(d, (64, 434), "鐘は聞こえますか？", 58, kind="serif_b", fill=LANTERN_GLOW, alpha=q2_a, stroke=6)

        # 地理異変探索室プレート着地
        t_seal = t_end - 0.15
        if t >= t_seal:
            sa = ramp(t, t_seal, 0.22)
            ks = pop(t, t_seal)
            bw, bh = int(586 * ks), int(124 * ks)
            cx, cy = 64 + 293, 558 + 62
            d.rectangle(
                [cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2],
                fill=CRIMSON_DARK + (int(240 * sa),),
                outline=RED_BRIGHT + (int(248 * sa),),
                width=4,
            )
            draw_text(d, (cx, cy - 2), "地理異変探索室", int(68 * ks), kind="serif_b", fill=WHITE, anchor="mm", alpha=sa)
            draw_text(
                d,
                (66, 706),
                "DEC 31 ACOUSTIC ANOMALY  //  66,285 TEMPLES",
                24,
                kind="sans_b",
                fill=SILVER,
                alpha=sa,
                stroke=4,
            )

        im.alpha_composite(ov)
        return im

    def render_cut_by_name(self, name: str, t: float) -> Image.Image:
        a, b = self.cuts[name]
        fn = {
            "tokyo_donut": self.render_cut1,
            "japan_scale": self.render_cut2,
            "kyoto_vs_tokyo": self.render_cut3,
            "bay_landfill": self.render_cut4,
            "closing_question": self.render_cut5,
        }[name]
        return fn(t, a, b)

    def frame(self, i: int) -> Image.Image:
        t = i / float(FPS)
        names = list(self.cuts.keys())
        cur = next((n for n in names if self.cuts[n][0] <= t < self.cuts[n][1]), names[-1])
        im = self.render_cut_by_name(cur, t)

        idx = names.index(cur)
        t0 = self.cuts[cur][0]
        if idx > 0 and t < t0 + 0.28:
            prev = names[idx - 1]
            im = Image.blend(
                self.render_cut_by_name(prev, self.cuts[prev][1] - 1.0 / FPS),
                im,
                ease((t - t0) / 0.28),
            )

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_viewfinder(d, t)

        # 字幕ピル
        for l in self.lines:
            if l["start"] - 0.04 <= t <= l["start"] + l["dur"] + 0.22:
                s = l["text"]
                size = 44
                f = get_font("sans_b", size)
                tw = f.getlength(s)
                if tw > W - 160:
                    size = int(size * (W - 160) / tw)
                    tw = get_font("sans_b", size).getlength(s)
                cy = 998
                x0_p, y0_p = W / 2 - tw / 2 - 30, cy - size / 2 - 12
                x1_p, y1_p = W / 2 + tw / 2 + 30, cy + size / 2 + 12
                d.rounded_rectangle(
                    [x0_p, y0_p, x1_p, y1_p],
                    radius=12,
                    fill=PANEL_DARK + (224,),
                    outline=(112, 114, 128, 175),
                    width=1,
                )
                draw_text(d, (W / 2, cy), s, size, kind="sans_b", fill=WHITE, anchor="mm", stroke=4)
                break

        # 画面下クレジット帯（VOICEVOX は含めない）
        d.rectangle([0, H - 30, W, H], fill=PANEL_DARK + (255,))
        d.line([(0, H - 30), (W, H - 30)], fill=col_a(ANOMALY_RED, 0.65), width=1)
        draw_text(d, (W / 2, H - 15), CREDIT, 15, kind="sans_b", fill=SILVER, anchor="mm")

        im.alpha_composite(ov)
        return im.convert("RGB")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=None, help="N秒ごとのコンタクトシートを書き出す")
    ap.add_argument("--keyframes", action="store_true", help="各カットの代表原寸フレーム(1920x1080)を書き出す")
    ap.add_argument("--out", type=str, default=None)
    args = ap.parse_args()

    op = JoyaOpening()

    if args.stills:
        ts = np.arange(0.5, op.total, args.stills)
        cols = 4
        rows = math.ceil(len(ts) / cols)
        sheet = Image.new("RGB", (cols * 480, rows * 270), BG_DARK)
        for k, t_s in enumerate(ts):
            fr = op.frame(int(round(t_s * FPS))).resize((480, 270), Image.LANCZOS)
            sheet.paste(fr, ((k % cols) * 480, (k // cols) * 270))
        sp = Path(args.out) if args.out else (HERE / "out" / "compose-stills.jpg")
        sp.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(sp, quality=90)
        print("Saved:", sp)
        return

    if args.keyframes:
        kf_dir = HERE / "out" / "keyframes"
        kf_dir.mkdir(parents=True, exist_ok=True)
        picks = [
            ("01_cut1_before.jpg", 4.4),
            ("02_cut1_after.jpg", 7.1),
            ("03_cut2_scale.jpg", 15.8),
            ("04_cut3_split.jpg", 22.8),
            ("05_cut4_bay.jpg", 28.8),
            ("06_cut5_close.jpg", 37.6),
        ]
        for fn, t_s in picks:
            op.frame(int(round(t_s * FPS))).save(kf_dir / fn, quality=92)
            print("Saved:", kf_dir / fn)
        return

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = Path(args.out) if args.out else (OUT_DIR / "opening.mp4")
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    audio_wav = HERE / "out" / "audio_master.wav"
    ffmpeg = find_ffmpeg()
    n_frames = int(round(op.total * FPS))
    preset = os.environ.get("JNK_X264_PRESET", "medium")
    crf = os.environ.get("JNK_X264_CRF", "18")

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
        raise RuntimeError(f"ffmpeg failed with exit code {proc.returncode}")
    print(f"DONE: {out_mp4} ({op.total:.2f}s, {n_frames} frames)")


if __name__ == "__main__":
    main()
