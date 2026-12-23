"""冒頭 26 秒 (1920x1080, 30 fps) の合成 — joya-no-kane (地理異変探索室)。

国土地理院 地理院地図 Vector の寺院記号 66,285 点、令和 2 年国勢調査 250 m メッシュ、音の広がりの計算
(trial/09_export_render_cache.py が書く描画用データ) から 4 カットを描き、VOICEVOX 四国めたんの語りだけの
音声 (narration.py が書く out/audio_master.wav) と合わせて candidates/opening.mp4 を書く。

2026-12-23 の検品で作り直した: 最初の画が東京都の寺と鐘の届く範囲の地図、最初の一声に数を 1 つ、
調べ方は 1 文、問いは 1 つ。画面の字は 44 px 以上 (出典の帯だけ本編と同じ 20 px)。

Usage:
    python3 projects/2026/12/15/joya-no-kane/opening/compose.py --stills 2.0
    python3 projects/2026/12/15/joya-no-kane/opening/compose.py --at 0.5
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
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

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
    "寺の位置: 国土地理院 地理院地図Vector（寺院記号 66,285 点）を加工  |  "
    "人口: 令和2年国勢調査 250mメッシュ（総務省統計局）  |  "
    "県の境と海岸線: e-Stat 令和2年国勢調査 境界データを加工"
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


TEMPLE_BLUE = ICE_BLUE           # 寺の位置 (本編の common.TEMPLE と同じ色)
SUB_SIZE = 50                    # 字幕


def load_pref_rings(path: Path, pref_code: str) -> list[np.ndarray]:
    rings: list[np.ndarray] = []
    for f in json.loads(path.read_text(encoding="utf-8")):
        if f.get("pref_code") != pref_code:
            continue
        g = f["geom"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        rings += [np.asarray(poly[0], dtype=np.float32) for poly in polys if len(poly[0]) >= 3]
    return rings


def overlay_outline(im: Image.Image, view: MapView, rings: list[np.ndarray], others: list[np.ndarray], color=WHITE,
                    width: int = 4) -> Image.Image:
    """rings (1 つの都道府県の陸) の外周の線。

    ほかの都道府県 (others) の陸に接する所は太い線、海に面した所は細い線にする。
    海岸まで太くすると、埋立地と運河の並ぶ港が線で埋まる。海の上には線を引かない。
    """
    def visible(rs: list[np.ndarray]) -> list[list[tuple[float, float]]]:
        out = []
        for r in rs:
            x, y = view.xy(r[:, 1], r[:, 0])
            if x.max() >= 0 and x.min() <= view.w and y.max() >= 0 and y.min() <= view.h:
                out.append(list(zip(x.tolist(), y.tolist())))
        return out

    near = Image.new("L", im.size, 0)
    dn = ImageDraw.Draw(near)
    for pts in visible(others):
        dn.polygon(pts, fill=255)
    near = near.filter(ImageFilter.MaxFilter(4 * width - 1))
    out = im.convert("RGB")
    own = visible(rings)
    for extra, col, a in ((4, PANEL_DARK, 230), (0, color, 255)):
        border, coast = Image.new("L", im.size, 0), Image.new("L", im.size, 0)
        for layer, w in ((border, width + extra), (coast, width // 2 + extra // 2)):
            d = ImageDraw.Draw(layer)
            for pts in own:
                d.line(pts + [pts[0]], fill=a, width=w, joint="curve")
        out.paste(col, (0, 0), ImageChops.lighter(ImageChops.multiply(border, near), coast))
    return out


def overlay_temple_dots(im: Image.Image, view: MapView, t_lon: np.ndarray, t_lat: np.ndarray, radius: int) -> Image.Image:
    """寺の位置。白と朱色と紫のどのマスの上でも見えるように、暗い縁の付いた青い点で描く。"""
    m = (t_lon >= view.lon_min) & (t_lon <= view.lon_max) & (t_lat >= view.lat_min) & (t_lat <= view.lat_max)
    xs, ys = view.xy(t_lat[m], t_lon[m])
    out = im.convert("RGBA")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    r = radius
    for x, y in zip(xs.tolist(), ys.tolist()):
        d.ellipse((x - r - 1.5, y - r - 1.5, x + r + 1.5, y + r + 1.5), fill=PANEL_DARK + (235,))
        d.ellipse((x - r, y - r, x + r, y + r), fill=DATA_BLUE + (255,))
    out.alpha_composite(ov)
    return out.convert("RGB")


def add_top_scrim(im: Image.Image, height: int, max_alpha: float = 0.90, solid: int = 0) -> Image.Image:
    arr = np.asarray(im, dtype=np.float32)
    ys = np.arange(im.size[1], dtype=np.float32)
    u = np.clip((height - ys) / max(float(height - solid), 1.0), 0.0, 1.0)
    a = (u * u * (3.0 - 2.0 * u)) * max_alpha
    bg = np.array(BG_DARK, dtype=np.float32)[None, None, :]
    out = arr * (1.0 - a[:, None, None]) + bg * a[:, None, None]
    return Image.fromarray(np.clip(out, 0.0, 255.0).astype(np.uint8))


def wrap_subtitle(s: str, size: int, max_w: float) -> list[str]:
    f = get_font("sans_b", size)
    if f.getlength(s) <= max_w:
        return [s]
    cuts = [i + 1 for i, c in enumerate(s[:-1]) if c == "、"]
    ok = [i for i in cuts if f.getlength(s[:i]) <= max_w and f.getlength(s[i:]) <= max_w]
    if not ok:
        raise ValueError(f"subtitle too long for two rows: {s}")
    i = min(ok, key=lambda k: abs(f.getlength(s[:k]) - f.getlength(s[k:])))
    return [s[:i], s[i:]]


def draw_person(d: ImageDraw.ImageDraw, cx: float, top: float, h: float, color, alpha: float) -> None:
    c = col_a(color, alpha)
    r = h * 0.19
    d.ellipse([cx - r, top, cx + r, top + 2 * r], fill=c)
    bw = h * 0.30
    d.rounded_rectangle([cx - bw, top + 2 * r + h * 0.05, cx + bw, top + h], radius=int(bw * 0.7), fill=c)


class JoyaOpening:
    def __init__(self) -> None:
        self.meta = json.loads((HERE / "out" / "voice" / "timing.json").read_text(encoding="utf-8"))
        self.total = float(self.meta["total"])
        self.cuts = self.meta["cuts"]
        self.lines = self.meta["lines"]
        self.L = {l["key"]: l for l in self.lines}

        mesh = np.load(CACHE / "joya_gsi_mesh.npz")
        self.m_pref, self.m_pop = mesh["pref"], mesh["pop"]
        self.m_lon, self.m_lat = mesh["lon"], mesh["lat"]
        # 音の計算 (trial/09: 5 m で 90 dB、人口密度ごとの届く距離): 家の中でも届く 2、屋外なら届く 1、届かない 0
        self.state = np.where(mesh["ok_in"], 2, np.where(mesh["ok_out"], 1, 0)).astype(np.uint8)

        # 画面に出す数は、描くのと同じデータから数える。本編 8 章の値 (19.4 %、66,285) と食い違ったら止める。
        tokyo = self.m_pref == "13"
        pop = self.m_pop.astype(np.float64)
        self.tokyo_out = float((pop[tokyo] * mesh["ok_out"][tokyo]).sum() / pop[tokyo].sum())
        temples = np.load(CACHE / "joya_gsi_temples.npz")
        self.t_lon, self.t_lat = temples["lon"], temples["lat"]
        self.n_temples = int(len(self.t_lon))
        assert round(self.tokyo_out * 100, 1) == 19.4, self.tokyo_out
        assert self.n_temples == 66285, self.n_temples

        self.polys_low = load_polygons(CACHE / "joya_jp_low.json")
        self.polys_hi = load_polygons(CACHE / "joya_jp_hi.json")
        self.tokyo_rings = load_pref_rings(CACHE / "joya_jp_hi.json", "13")
        self.other_rings = [r for c in ("08", "11", "12", "14", "19") for r in load_pref_rings(CACHE / "joya_jp_hi.json", c)]
        self._build_bases()

    def at(self, key: str, kana_prefix: str | None = None) -> float:
        l = self.L[key]
        if kana_prefix is None:
            return float(l["start"])
        for k, dt in l.get("phrases", []):
            if k.startswith(kana_prefix):
                return float(l["start"]) + float(dt)
        raise KeyError(f"{key}: no phrase starts with {kana_prefix}")

    def _mesh(self, coast: Image.Image, view: MapView, cell_px=None, glow: float = 2.6) -> Image.Image:
        return rasterize_mesh_layer(coast, view, self.m_lon, self.m_lat, self.state, self.m_pop, cell_px=cell_px, glow_sigma=glow)

    def _build_bases(self) -> None:
        # カット 1 と 4: 東京都 (島を除く) が画面の右 6 割に収まる地図。左 700 px は字の場所
        self.v_tokyo = MapView(W, H, lon_min=138.25, lon_span=1.75, lat_max=36.08, lat0=35.68)
        coast, _ = render_coast_canvas(self.v_tokyo, self.polys_hi, grid_step=0.0, coast_width=2, halo_blur=10)
        im = self._mesh(coast, self.v_tokyo)
        im = overlay_temple_dots(im, self.v_tokyo, self.t_lon, self.t_lat, radius=2)
        im = overlay_outline(im, self.v_tokyo, self.tokyo_rings, self.other_rings, WHITE, 4)
        lx, ly = self.v_tokyo.xy(35.835, 139.06)     # 都の西の、人の住むマスが無い山の上に名前を置く
        draw_text(ImageDraw.Draw(im, "RGBA"), (float(lx), float(ly)), "東京都", 56, kind="serif_b", fill=WHITE, anchor="mm", stroke=6)
        self.tokyo_base = add_left_scrim(im, width=800, max_alpha=0.94, solid_width=620)

        # カット 2: 全国
        self.v_jp = MapView(W, H, lon_min=113.4, lon_span=37.6, lat_max=46.65, lat0=36.5)
        jp_coast, _ = render_coast_canvas(self.v_jp, self.polys_low, grid_step=0.0, coast_width=2, halo_blur=12)
        self.jp_coast = add_left_scrim(jp_coast, width=860, max_alpha=0.86, solid_width=560)
        self.jp_ac = add_left_scrim(self._mesh(jp_coast, self.v_jp, cell_px=2, glow=2.2), width=860, max_alpha=0.86, solid_width=560)
        tx, ty = self.v_jp.xy(self.t_lat, self.t_lon)
        inb = (tx >= 0) & (tx < W) & (ty >= 0) & (ty < H - 40)
        order = np.argsort(ty[inb])
        self.jp_tx = np.round(tx[inb][order]).astype(np.int32)
        self.jp_ty = np.round(ty[inb][order]).astype(np.int32)

        # カット 3: 京都と東京を同じ縮尺 (どちらも経度の幅 0.56 度を 960 px) で並べる
        self.v_kyoto = MapView(960, H, lon_min=135.48, lon_span=0.56, lat_max=35.24, lat0=35.01)
        self.v_tokyo_c = MapView(960, H, lon_min=139.46, lon_span=0.56, lat_max=35.91, lat0=35.68)
        halves = []
        for v in (self.v_kyoto, self.v_tokyo_c):
            c, _ = render_coast_canvas(v, self.polys_hi, grid_step=0.0, coast_width=2, halo_blur=8)
            halves.append(add_top_scrim(overlay_temple_dots(self._mesh(c, v, glow=3.0), v, self.t_lon, self.t_lat, radius=2), 300, 0.94, 150))
        self.split_base = Image.new("RGB", (W, H), BG_DARK)
        self.split_base.paste(halves[0], (0, 0))
        self.split_base.paste(halves[1], (960, 0))

    # 凡例。字は 44 px
    def draw_legend(self, d: ImageDraw.ImageDraw, x: float, y: float, alpha: float = 1.0, size: int = 44) -> None:
        rows = [((MESH_INDOOR, MESH_OUTDOOR), "計算で鐘が届く所"), ((MESH_SILENT_HI,), "計算で鐘が届かない所"), (None, "寺")]
        for k, (cols, label) in enumerate(rows):
            cy = y + k * (size + 22) + size / 2
            if cols is None:
                d.ellipse([x + 28, cy - 12, x + 52, cy + 12], fill=col_a(PANEL_DARK, alpha))
                d.ellipse([x + 31, cy - 9, x + 49, cy + 9], fill=col_a(DATA_BLUE, alpha))
            else:
                w = 80 // len(cols)
                for j, c in enumerate(cols):
                    d.rectangle([x + j * w, cy - 20, x + (j + 1) * w, cy + 20], fill=col_a(c, alpha))
                d.rectangle([x, cy - 20, x + 80, cy + 20], outline=col_a(SILVER, 0.7 * alpha), width=2)
            draw_text(d, (x + 100, cy), label, size, kind="sans_b", fill=WHITE, anchor="lm", alpha=alpha, stroke=3)

    @staticmethod
    def _zoomed(base: Image.Image, z: float, cy: float = 0.47) -> Image.Image:
        return base if z <= 1.0005 else zoom_pan(base, z, 0.0, cy)

    # カット 1: 東京都の寺と、鐘が届く範囲。最初のコマから地図と題と凡例が出ている
    def render_tokyo_gap(self, t: float, a: float, b: float) -> Image.Image:
        # 数は、声が「5人に1人」と言う (4.8 秒) より少し前、「計算では」の声の途中から画面に出す
        t_num = self.at("gap", "ケエサンデワ") + 0.45
        im = self._zoomed(self.tokyo_base, 1.0 + 0.035 * ease((t - a) / (b - a))).convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        draw_text(d, (56, 34), "東京都の寺と", 62, kind="serif_b", fill=WHITE, stroke=5)
        draw_text(d, (56, 110), "除夜の鐘が届く範囲", 62, kind="serif_b", fill=WHITE, stroke=5)
        self.draw_legend(d, 60, 206)

        na = ramp(t, t_num - 0.25, 0.3)
        if na > 0.01:
            d.line([(56, 412), (640, 412)], fill=col_a(SILVER, 0.6 * na), width=2)
            draw_text(d, (56, 426), "東京都で鐘が届く人は", 52, kind="sans_b", fill=WHITE, alpha=na, stroke=4)
            k = pop(t, t_num - 0.1)
            draw_text(d, (50, 486), "5人に1人", int(132 * k), kind="serif_b", fill=LANTERN_GLOW, alpha=na, stroke=8)
            for i in range(5):
                pa = ramp(t, t_num + 0.15 + 0.07 * i, 0.2)
                draw_person(d, 100 + i * 112, 666, 84, MESH_OUTDOOR if i == 0 else MESH_SILENT_HI, pa)
            draw_text(d, (56, 776), "屋外、計算の値 19.4%", 46, kind="sans_b", fill=SILVER, alpha=ramp(t, t_num + 0.5, 0.3), stroke=4)
        im.alpha_composite(ov)
        return im

    # カット 2: 調べ方は 1 文。全国の寺が北から灯り、音の計算の地図に替わる
    def render_japan_method(self, t: float, a: float, b: float) -> Image.Image:
        u = clamp01((t - a) / 1.5)
        arr = np.asarray(self.jp_coast).copy()
        n = int(len(self.jp_tx) * (0.25 + 0.75 * u))
        x, y = self.jp_tx[:n], self.jp_ty[:n]
        arr[y, x] = MESH_INDOOR
        arr[np.clip(y + 1, 0, H - 1), x] = MESH_OUTDOOR
        base = Image.fromarray(arr)
        mix_u = ease((t - (a + 1.7)) / 0.9)
        if mix_u > 0.0:
            base = Image.blend(base, self.jp_ac, mix_u)
        im = base.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        draw_text(d, (56, 250), "この動画は、全国の寺", 60, kind="serif_b", fill=WHITE, stroke=5)
        draw_text(d, (50, 330), f"{self.n_temples:,}", 170, kind="serif_b", fill=LANTERN_GLOW, stroke=8)
        draw_text(d, (56, 540), "か所で、鐘の音の", 60, kind="serif_b", fill=WHITE, stroke=5)
        draw_text(d, (56, 620), "広がりを計算した", 60, kind="serif_b", fill=WHITE, stroke=5)
        im.alpha_composite(ov)
        return im

    # カット 3: 京都と東京を同じ縮尺で並べる
    def render_kyoto_vs_tokyo(self, t: float, a: float, b: float) -> Image.Image:
        t_tokyo = self.at("kyoto_tokyo", "トオキョオノ")
        im = self.split_base.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.line([(960, 0), (960, H - 36)], fill=WHITE + (235,), width=4)
        draw_text(d, (56, 36), "京都", 110, kind="serif_b", fill=WHITE, stroke=7)
        draw_text(d, (1016, 36), "東京", 110, kind="serif_b", fill=WHITE, stroke=7)
        draw_pill_label(d, 960, 222, "同じ縮尺、同じ計算", 46, fill=WHITE, outline=SILVER, pad_x=26, pad_y=14)
        ta = ramp(t, t_tokyo - 0.1, 0.35)
        draw_text(d, (1250, 64), "鐘の届かない", 54, kind="sans_b", fill=WHITE, alpha=ta, stroke=5)
        draw_text(d, (1250, 126), "紫色が広い", 54, kind="sans_b", fill=WHITE, alpha=ta, stroke=5)
        im.alpha_composite(ov)
        return im

    # カット 4: 東京の地図へ戻って、問いを 1 つ
    def render_question(self, t: float, a: float, b: float) -> Image.Image:
        t_ihen = self.at("anomaly", "オオミソカノ")
        t_q = self.at("question")
        t_naze = self.at("question", "ナゼ")
        im = self._zoomed(self.tokyo_base, 1.035 - 0.035 * ease((t - a) / (b - a))).convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        ia = ramp(t, t_ihen - 0.15, 0.25)
        if ia > 0.01:
            d.rectangle([56, 60, 646, 150], fill=col_a(CRIMSON_DARK, 0.96 * ia), outline=col_a(RED_BRIGHT, ia), width=4)
            draw_text(d, (351, 103), "大みそかの東京の異変", 54, kind="serif_b", fill=WHITE, anchor="mm", alpha=ia)
        qa = ramp(t, t_q - 0.1, 0.3)
        draw_text(d, (56, 214), "東京で、除夜の鐘が", 62, kind="serif_b", fill=WHITE, alpha=qa, stroke=5)
        draw_text(d, (56, 296), "届かないのは", 62, kind="serif_b", fill=WHITE, alpha=qa, stroke=5)
        za = ramp(t, t_naze - 0.1, 0.25)
        draw_text(d, (46, 380), "なぜ？", int(200 * pop(t, t_naze - 0.1)), kind="serif_b", fill=LANTERN_GLOW, alpha=za, stroke=9)
        sa = ramp(t, t_naze + 0.55, 0.3)
        draw_text(d, (56, 700), "地理異変探索室", 64, kind="serif_b", fill=SILVER, alpha=sa, stroke=5)
        im.alpha_composite(ov)
        return im

    def render_cut_by_name(self, name: str, t: float) -> Image.Image:
        a, b = self.cuts[name]
        fn = {
            "tokyo_gap": self.render_tokyo_gap,
            "japan_method": self.render_japan_method,
            "kyoto_vs_tokyo": self.render_kyoto_vs_tokyo,
            "question": self.render_question,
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
            im = Image.blend(self.render_cut_by_name(prev, self.cuts[prev][1] - 1.0 / FPS), im, ease((t - t0) / 0.28))

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        # 字幕。長い行は読点で 2 行に割る
        for k, l in enumerate(self.lines):
            end = self.lines[k + 1]["start"] - 0.1 if k + 1 < len(self.lines) else l["start"] + l["dur"] + 0.4
            if l["start"] - 0.05 <= t < end:
                rows = wrap_subtitle(l["text"], SUB_SIZE, W - 160)
                f = get_font("sans_b", SUB_SIZE)
                tw = max(f.getlength(r) for r in rows)
                step = SUB_SIZE + 14
                y0 = 1034 - step * len(rows) - 14
                d.rounded_rectangle([W / 2 - tw / 2 - 30, y0, W / 2 + tw / 2 + 30, 1034], radius=12, fill=PANEL_DARK + (230,))
                for j, r in enumerate(rows):
                    draw_text(d, (W / 2, y0 + 7 + step * j + step / 2), r, SUB_SIZE, kind="sans_b", fill=WHITE, anchor="mm", stroke=3)
                break

        # 出典の帯 (本編の common.credit_bar と同じ高さと字の大きさ)。VOICEVOX は概要欄 (credits.txt) に書く
        d.rectangle([0, H - 36, W, H], fill=PANEL_DARK + (255,))
        draw_text(d, (W / 2, H - 18), CREDIT, 20, kind="sans_b", fill=SILVER, anchor="mm")

        im.alpha_composite(ov)
        return im.convert("RGB")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=None, help="N 秒ごとの一覧を 1 枚に書く")
    ap.add_argument("--at", type=float, nargs="+", default=None, help="その秒の原寸の 1 枚を out/keyframes/ に書く")
    ap.add_argument("--out", type=str, default=None)
    args = ap.parse_args()

    op = JoyaOpening()

    if args.stills:
        ts = np.arange(0.0, op.total, args.stills)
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

    if args.at:
        kf_dir = Path(args.out) if args.out else (HERE / "out" / "keyframes")
        kf_dir.mkdir(parents=True, exist_ok=True)
        for t_s in args.at:
            fp = kf_dir / f"at_{t_s:05.2f}.jpg"
            op.frame(int(round(t_s * FPS))).save(fp, quality=92)
            print("Saved:", fp)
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
