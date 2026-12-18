"""height-cliffs 冒頭 43 秒プロトタイプ (1920x1080, 30 fps) 合成スクリプト。

実寸 3D 都市 (PLATEAU++ 2025年度 LOD2: 麻布台ヒルズ東・西新宿 5 丁目) と、
実測空間データ (PLATEAU 東京 23 区 1,963,285 棟 / 京都市 504,362 棟 / 国土交通省
都市計画決定 GIS 照合結果 / 西新宿 5 丁目実測断面) を 5 カット構成で合成する。

Usage:
    python3 projects/_ideas/height-cliffs/opening/compose.py --stills 2.0
    python3 projects/_ideas/height-cliffs/opening/compose.py
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
CACHE = REPO / "tmp" / ".cache" / "height-cliffs"
OUT_DIR = HERE / "candidates"
W, H, FPS = 1920, 1080, 30

# Official geo-video-factory Color Schema (AI mustard & AI navy strictly banned)
BG = (22, 22, 29)           # Eigengrau #16161D
BG_DEEP = (14, 14, 19)      # Deep Eigengrau #0E0E13
PANEL = (28, 28, 36)        # Panel neutral dark #1C1C24
BORDER = (72, 72, 86)       # Neutral slate border (H=240 deg, safe)
WHITE = (245, 247, 250)     # Pure White #F5F7FA
PAPER = (244, 244, 240)     # Cool White #F4F4F0
MUTED = (182, 186, 196)     # Neutral Muted Light (V>110, S<15%)
DIM = (128, 130, 140)       # Neutral Mid Grey
RED = (217, 20, 30)         # Anomaly Red #D9141E
RED_BRIGHT = (255, 76, 86)  # Highlight Red #FF4C56
RED_DARK = (128, 16, 24)    # Deep Crimson #801018
BLUE = (0, 85, 255)         # Intellectual Blue #0055FF
BLUE_SOFT = (116, 168, 255) # Bright Blue Accent (V=255, safe)

# 2026-12-16 運用ルール: VOICEVOX クレジットは画面下バーに出さず概要欄にのみ記載
CREDIT = (
    "建物: 国土交通省 PLATEAU 建築物モデル (2025年度、東京23区・京都市) を PLATEAU++ で表示  |  "
    "都市計画: 国土交通省 都市計画決定GIS  |  "
    "空中写真・標高: 国土地理院 (地理院タイル)"
)

FONT_CANDIDATES = {
    "sans_k": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", 0),
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W8.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", 0),
    ],
    "sans_b": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", 0),
        ("/System/Library/Fonts/Hiragino Sans GB.ttc", 1),
    ],
    "serif_k": [
        ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc", 0),
        ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc", 2),
    ],
    "serif_b": [
        ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc", 2),
    ],
}

_fonts: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def get_font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    k = (kind, max(10, int(size)))
    if k not in _fonts:
        for path, idx in FONT_CANDIDATES[kind]:
            if Path(path).exists():
                _fonts[k] = ImageFont.truetype(path, k[1], index=idx)
                break
        else:
            raise FileNotFoundError(f"Font not found for {kind}")
    return _fonts[k]


def find_ffmpeg() -> str:
    for cand in (shutil.which("ffmpeg"), "/usr/bin/ffmpeg", "/opt/homebrew/bin/ffmpeg"):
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


def pop(t: float, t0: float, dur: float = 0.28) -> float:
    if t < t0:
        return 1.0
    u = min((t - t0) / dur, 1.0)
    return 1.0 + 0.14 * math.sin(math.pi * u) if u < 1.0 else 1.0


def col_a(rgb: tuple[int, int, int], alpha: float) -> tuple[int, int, int, int]:
    return (rgb[0], rgb[1], rgb[2], int(round(255 * clamp01(alpha))))


def draw_text(
    d: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    s: str,
    size: int,
    *,
    kind: str = "sans_k",
    fill: tuple[int, int, int] = WHITE,
    anchor: str = "la",
    alpha: float = 1.0,
    stroke: int = 0,
    stroke_col: tuple[int, int, int] = BG_DEEP,
) -> None:
    if alpha <= 0.01:
        return
    a = int(round(255 * clamp01(alpha)))
    d.text(
        xy,
        s,
        font=get_font(kind, size),
        fill=fill + (a,),
        anchor=anchor,
        stroke_width=stroke,
        stroke_fill=stroke_col + (int(round(a * 0.92)),) if stroke else None,
    )


def make_left_scrim(width: int = 760, max_alpha: int = 215) -> Image.Image:
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    xs = np.arange(W, dtype=np.float32)
    a = np.clip(1.0 - xs / float(width), 0.0, 1.0) ** 1.35 * max_alpha
    arr[:, :, 0] = BG[0]
    arr[:, :, 1] = BG[1]
    arr[:, :, 2] = BG[2]
    arr[:, :, 3] = a.astype(np.uint8)[None, :]
    return Image.fromarray(arr, "RGBA")


def project_points(
    lons: np.ndarray,
    lats: np.ndarray,
    lon_c: float,
    lat_c: float,
    px_per_deg_lat: float,
    cx: float,
    cy: float,
) -> tuple[np.ndarray, np.ndarray]:
    cos_lat = math.cos(math.radians(lat_c))
    xs = cx + (lons - lon_c) * cos_lat * px_per_deg_lat
    ys = cy - (lats - lat_c) * px_per_deg_lat
    return xs, ys


def rasterize_city_cells(
    cells: pd.DataFrame,
    lon_c: float,
    lat_c: float,
    px_per_deg_lat: float,
    cx: float,
    cy: float,
    size: tuple[int, int],
    dot_r: int = 2,
) -> Image.Image:
    """実測 100 m 升目 (hw) を Eigengrau 背景上に無彩色〜銀白の濃淡で描く。"""
    w, h = size
    arr = np.zeros((h, w, 3), dtype=np.float32)
    arr[..., 0] = BG[0]
    arr[..., 1] = BG[1]
    arr[..., 2] = BG[2]

    # Subtle radial vignette on neutral Eigengrau
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.hypot((xx - cx) / max(w * 0.55, 1.0), (yy - cy) / max(h * 0.55, 1.0))
    lift = np.clip(1.0 - 0.35 * (r ** 1.5), 0.68, 1.0)
    arr = arr * lift[..., None]

    built = cells[cells["built"]].copy()
    xs, ys = project_points(built["lon"].to_numpy(), built["lat"].to_numpy(), lon_c, lat_c, px_per_deg_lat, cx, cy)
    hw = np.clip(built["hw"].to_numpy(), 0.0, 95.0)
    # Neutral luminance ramp (no navy!)
    t_v = np.power(hw / 95.0, 0.58)
    cr = 52.0 + 168.0 * t_v
    cg = 52.0 + 172.0 * t_v
    cb = 60.0 + 174.0 * t_v

    ix = np.round(xs).astype(np.int32)
    iy = np.round(ys).astype(np.int32)
    valid = (ix >= dot_r) & (ix < w - dot_r) & (iy >= dot_r) & (iy < h - dot_r)
    ix, iy, cr, cg, cb = ix[valid], iy[valid], cr[valid], cg[valid], cb[valid]

    # Sort low-to-high so tall clusters sit clearly on top
    order = np.argsort(hw[valid])
    ix, iy, cr, cg, cb = ix[order], iy[order], cr[order], cg[order], cb[order]

    for dy in range(-dot_r, dot_r + 1):
        for dx in range(-dot_r, dot_r + 1):
            arr[iy + dy, ix + dx, 0] = cr
            arr[iy + dy, ix + dx, 1] = cg
            arr[iy + dy, ix + dx, 2] = cb

    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im, "RGBA")
    # Subtle coordinate grid
    step_deg = 0.05
    for lon_g in np.arange(lon_c - 0.30, lon_c + 0.31, step_deg):
        gx = float(project_points(np.array([lon_g]), np.array([lat_c]), lon_c, lat_c, px_per_deg_lat, cx, cy)[0][0])
        if 0 <= gx < w:
            d.line([(gx, 0), (gx, h)], fill=(120, 120, 134, 24), width=1)
    for lat_g in np.arange(lat_c - 0.25, lat_c + 0.26, step_deg):
        gy = float(project_points(np.array([lon_c]), np.array([lat_g]), lon_c, lat_c, px_per_deg_lat, cx, cy)[1][0])
        if 0 <= gy < h:
            d.line([(0, gy), (w, gy)], fill=(120, 120, 134, 24), width=1)
    return im


def make_edge_glow_layer(
    xs: np.ndarray,
    ys: np.ndarray,
    color: tuple[int, int, int],
    core_color: tuple[int, int, int],
    size: tuple[int, int],
    *,
    radius: float = 4.2,
    blur_r: float = 5.0,
) -> Image.Image:
    w, h = size
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for x, y in zip(xs, ys):
        if -10 <= x <= w + 10 and -10 <= y <= h + 10:
            gd.ellipse((x - radius * 1.5, y - radius * 1.5, x + radius * 1.5, y + radius * 1.5), fill=color + (115,))
    glow = glow.filter(ImageFilter.GaussianBlur(blur_r))

    crisp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cd = ImageDraw.Draw(crisp)
    for x, y in zip(xs, ys):
        if -10 <= x <= w + 10 and -10 <= y <= h + 10:
            cd.ellipse((x - radius, y - radius, x + radius, y + radius), fill=color + (245,))
            cd.ellipse((x - radius * 0.42, y - radius * 0.42, x + radius * 0.42, y + radius * 0.42), fill=core_color + (230,))
    glow.alpha_composite(crisp)
    return glow


class HeightCliffsOpening:
    def __init__(self) -> None:
        self.tl = json.loads((HERE / "out" / "voice" / "timing.json").read_text(encoding="utf-8"))
        self.total = float(self.tl["total"])
        self.cuts = self.tl["cuts"]
        self.lines = self.tl["lines"]
        self.L = {l["key"]: l for l in self.lines}

        # 3D rendered frames
        self.f_azabu = self._load_frames("azabudai")
        self.f_shinjuku = self._load_frames("shinjuku")
        self.f_finale = self._load_frames("finale")

        # Real PLATEAU + GIS data
        self.t_cells = pd.read_parquet(CACHE / "tokyo_g100_hw_cells.parquet")
        self.t_edges = pd.read_parquet(CACHE / "tokyo_g100_hw_edges_explained.parquet")
        self.k_cells = pd.read_parquet(CACHE / "kyoto_g100_hw_cells.parquet")
        self.k_edges = pd.read_parquet(CACHE / "kyoto_g100_hw_edges.parquet")
        self.prof_sj = pd.read_csv(CACHE / "profiles" / "shinjuku_w_35694.csv")
        self.prof_sj = self.prof_sj[(self.prof_sj["s0"] >= 900) & (self.prof_sj["s0"] <= 1600)].reset_index(drop=True)

        self.left_scrim = make_left_scrim(width=820, max_alpha=215)
        self.left_scrim_3d = make_left_scrim(width=680, max_alpha=185)

        # Cut 3: Full Tokyo 23 wards map (right-weighted so left side holds HUD cleanly)
        self.t_lon0, self.t_lat0 = 139.745, 35.676
        self.t_scale = 3350.0
        self.t_cx, self.t_cy = 1310.0, 528.0
        self.tokyo_base = rasterize_city_cells(
            self.t_cells, self.t_lon0, self.t_lat0, self.t_scale, self.t_cx, self.t_cy, (W, H), dot_r=2
        )

        # Project all 860 Tokyo cliff edges & sort by distance from central Tokyo for radial reveal
        mx = ((self.t_edges["lon"] + self.t_edges["lon_2"]) * 0.5).to_numpy()
        my = ((self.t_edges["lat"] + self.t_edges["lat_2"]) * 0.5).to_numpy()
        ex, ey = project_points(mx, my, self.t_lon0, self.t_lat0, self.t_scale, self.t_cx, self.t_cy)
        zoning = self.t_edges["zoning"].to_numpy().astype(bool)
        dist = np.hypot(ex - self.t_cx, ey - self.t_cy)
        order = np.argsort(dist)
        self.t_ex = ex[order]
        self.t_ey = ey[order]
        self.t_zoning = zoning[order]

        # Pre-baked glow layers for Cut 3B / 3C
        self.t_glow_all = make_edge_glow_layer(self.t_ex, self.t_ey, RED, PAPER, (W, H), radius=4.3, blur_r=5.5)
        self.t_glow_zoning = make_edge_glow_layer(
            self.t_ex[self.t_zoning], self.t_ey[self.t_zoning], BLUE, BLUE_SOFT, (W, H), radius=4.8, blur_r=6.0
        )
        self.t_glow_non_zoning = make_edge_glow_layer(
            self.t_ex[~self.t_zoning], self.t_ey[~self.t_zoning], RED, PAPER, (W, H), radius=4.5, blur_r=5.8
        )

        # Cut 4: Tokyo vs Kyoto split (each 960 x 1080)
        self.sp_tokyo = rasterize_city_cells(
            self.t_cells, 139.745, 35.676, 3000.0, 480.0, 520.0, (960, H), dot_r=2
        ).convert("RGBA")
        tx2, ty2 = project_points(mx, my, 139.745, 35.676, 3000.0, 480.0, 520.0)
        self.sp_tokyo.alpha_composite(make_edge_glow_layer(tx2, ty2, RED, PAPER, (960, H), radius=3.8, blur_r=4.8))

        self.sp_kyoto = rasterize_city_cells(
            self.k_cells, 135.755, 35.002, 4300.0, 480.0, 520.0, (960, H), dot_r=2
        ).convert("RGBA")
        kmx = ((self.k_edges["lon"] + self.k_edges["lon_2"]) * 0.5).to_numpy()
        kmy = ((self.k_edges["lat"] + self.k_edges["lat_2"]) * 0.5).to_numpy()
        kx2, ky2 = project_points(kmx, kmy, 135.755, 35.002, 4300.0, 480.0, 520.0)
        self.sp_kyoto.alpha_composite(make_edge_glow_layer(kx2, ky2, RED, PAPER, (960, H), radius=4.2, blur_r=5.0))

    def _load_frames(self, name: str) -> list[Path]:
        d = HERE / "out" / name / "frames"
        fs = sorted(d.glob("*.jpg")) or sorted(d.glob("*.png"))
        if not fs:
            raise FileNotFoundError(f"No rendered frames in {d}")
        return fs

    def at(self, key: str, kana: str | None = None) -> float:
        l = self.L[key]
        if kana is None:
            return float(l["start"])
        for k, ts in l["phrases"]:
            if kana in k:
                return float(l["start"]) + float(ts)
        return float(l["start"])

    def frame_from(self, frames: list[Path], t_rel: float) -> Image.Image:
        i = min(len(frames) - 1, max(0, int(round(t_rel * FPS))))
        im = Image.open(frames[i]).convert("RGB")
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        return im

    def draw_viewfinder(self, d: ImageDraw.ImageDraw, t: float, tag: str) -> None:
        c = (196, 200, 210, 96)
        pad, clen = 34, 26
        for x0, y0, dx, dy in [
            (pad, pad, 1, 1),
            (W - pad, pad, -1, 1),
            (pad, H - 56, 1, -1),
            (W - pad, H - 56, -1, -1),
        ]:
            d.line([(x0, y0), (x0 + dx * clen, y0)], fill=c, width=2)
            d.line([(x0, y0), (x0, y0 + dy * clen)], fill=c, width=2)
        a = ramp(t, 0.15, 0.35)
        if a > 0.01:
            pulse = 0.55 + 0.45 * math.sin(t * 3.8)
            d.ellipse((54, 48, 68, 62), fill=RED + (int(255 * a * pulse),))
            draw_text(d, (80, 42), tag, 22, kind="sans_b", fill=PAPER, alpha=a * 0.92, stroke=2)

    # ---------------------------------------------------------------- Cut 1: Azabudai 3D
    def render_azabudai(self, t: float, a: float, b: float) -> Image.Image:
        base = self.frame_from(self.f_azabu, t - a).convert("RGBA")
        base.alpha_composite(self.left_scrim_3d)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        t_an = self.at("anomaly", "イヘン")
        t_r25 = self.at("ratio25")
        t_25x = self.at("ratio25", "ニジュウ")

        # Opening headline & Anomaly stamp
        ha = ramp(t, 0.45, 0.35)
        draw_text(d, (64, 124), "東京の街に、", 64, kind="serif_k", fill=WHITE, alpha=ha, stroke=6)
        if t >= t_an - 0.05:
            ia = ramp(t, t_an - 0.05, 0.16)
            k = pop(t, t_an)
            bw, bh = int(208 * k), int(92 * k)
            cx, cy = 548, 158
            d.rounded_rectangle(
                (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2),
                radius=8,
                fill=RED_DARK + (int(238 * ia),),
                outline=RED_BRIGHT + (int(248 * ia),),
                width=3,
            )
            draw_text(d, (cx, cy), "異 変", int(54 * k), kind="serif_k", fill=WHITE, anchor="mm", alpha=ia)

        # "道1本で 25倍" kinetic callout
        ra = ramp(t, t_r25 - 0.05, 0.30)
        if ra > 0.01:
            d.line([(64, 240), (620, 240)], fill=RED + (int(210 * ra),), width=3)
            draw_text(d, (64, 266), "道1本をはさんで", 44, kind="sans_b", fill=PAPER, alpha=ra, stroke=5)
        xa = ramp(t, t_25x - 0.08, 0.20)
        if xa > 0.01:
            kx = pop(t, t_25x)
            draw_text(d, (58, 326), "25", int(152 * kx), kind="sans_k", fill=RED_BRIGHT, alpha=xa, stroke=9)
            w25 = get_font("sans_k", int(152 * kx)).getlength("25")
            draw_text(d, (58 + w25 + 14, 404), "倍", int(74 * kx), kind="sans_k", fill=WHITE, alpha=xa, stroke=7)
            draw_text(d, (66, 524), "建物の高さが激変する境界", 32, kind="sans_b", fill=MUTED, alpha=xa, stroke=4)

        # Bottom-right real measured comparison bar inset (307m vs 12m, no location name)
        ba = ramp(t, t_r25 + 0.25, 0.35)
        if ba > 0.01:
            px0, py0, pw, ph = W - 490, 610, 424, 286
            d.rounded_rectangle(
                (px0, py0, px0 + pw, py0 + ph),
                radius=12,
                fill=BG + (int(228 * ba),),
                outline=BORDER + (int(220 * ba),),
                width=2,
            )
            draw_text(d, (px0 + 24, py0 + 20), "道1本の両側（実測平均高さ）", 22, kind="sans_b", fill=MUTED, alpha=ba)
            grow = ease_out((t - (t_r25 + 0.40)) / 1.55)
            base_y = py0 + 236
            max_h = 156.0
            h_hi = max_h * grow
            h_lo = max(6.0, max_h * (12.4 / 306.9) * grow)
            # Tall bar
            d.rectangle((px0 + 68, base_y - h_hi, px0 + 162, base_y), fill=RED + (int(245 * ba),))
            draw_text(d, (px0 + 115, base_y - h_hi - 10), f"{307 * grow:.0f}m", 30, kind="sans_k", fill=WHITE, anchor="ms", alpha=ba)
            draw_text(d, (px0 + 115, base_y + 12), "高い側", 22, kind="sans_b", fill=PAPER, anchor="ma", alpha=ba)
            # Road divider
            d.line([(px0 + 212, py0 + 70), (px0 + 212, base_y)], fill=RED_BRIGHT + (int(210 * ba),), width=3)
            draw_text(d, (px0 + 212, py0 + 54), "道1本", 18, kind="sans_b", fill=RED_BRIGHT, anchor="ms", alpha=ba)
            # Low bar
            d.rectangle((px0 + 262, base_y - h_lo, px0 + 356, base_y), fill=BLUE_SOFT + (int(245 * ba),))
            draw_text(d, (px0 + 309, base_y - h_lo - 12), f"{12 * grow:.0f}m", 30, kind="sans_k", fill=BLUE_SOFT, anchor="ms", alpha=ba)
            draw_text(d, (px0 + 309, base_y + 12), "低い側", 22, kind="sans_b", fill=PAPER, anchor="ma", alpha=ba)

        base.alpha_composite(ov)
        return base

    # ---------------------------------------------------------------- Cut 2: Shinjuku 3D + Real Cross-Section
    def render_shinjuku(self, t: float, a: float, b: float) -> Image.Image:
        base = self.frame_from(self.f_shinjuku, t - a).convert("RGBA")
        base.alpha_composite(self.left_scrim_3d)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        t_cl = self.at("cliff_cut")
        t_gake = self.at("cliff_cut", "ミエナイ")

        ha = ramp(t, a + 0.12, 0.30)
        draw_text(d, (64, 126), "超高層ビルのすぐ隣に", 48, kind="serif_k", fill=WHITE, alpha=ha, stroke=6)
        draw_text(d, (64, 192), "広がる低層住宅街", 52, kind="serif_k", fill=PAPER, alpha=ha, stroke=6)

        ga = ramp(t, t_gake - 0.08, 0.25)
        if ga > 0.01:
            kg = pop(t, t_gake)
            d.rounded_rectangle(
                (64, 286, 474, 384),
                radius=10,
                fill=RED_DARK + (int(236 * ga),),
                outline=RED_BRIGHT + (int(248 * ga),),
                width=3,
            )
            draw_text(d, (269, 335), "見えない「高さの崖」", int(40 * kg), kind="serif_k", fill=WHITE, anchor="mm", alpha=ga)

        # Left-bottom real measured cross-section (shinjuku_w_35694.csv: 183.1m -> 7.3m in 50m!)
        pa = ramp(t, t_cl + 0.45, 0.35)
        if pa > 0.01:
            px0, py0, pw, ph = 64, 540, 620, 354
            d.rounded_rectangle(
                (px0, py0, px0 + pw, py0 + ph),
                radius=12,
                fill=BG + (int(232 * pa),),
                outline=BORDER + (int(220 * pa),),
                width=2,
            )
            draw_text(d, (px0 + 24, py0 + 20), "実測 3D 断面（PLATEAU 建物高さ）", 23, kind="sans_b", fill=MUTED, alpha=pa)
            gx0, gy0, gx1, gy1 = px0 + 36, py0 + 74, px0 + pw - 30, py0 + ph - 48
            gw, gh = gx1 - gx0, gy1 - gy0

            # Horizontal guide lines
            for frac, lbl in [(0.0, "0m"), (0.5, "100m"), (1.0, "200m")]:
                gy = gy1 - gh * frac
                d.line([(gx0, gy), (gx1, gy)], fill=BORDER + (int(110 * pa),), width=1)
                draw_text(d, (gx1, gy - 4), lbl, 16, kind="sans_b", fill=DIM, anchor="rs", alpha=pa)

            # Reveal bars left-to-right
            rev_u = ease_out((t - (t_cl + 0.55)) / 2.2)
            rows = self.prof_sj
            n_bars = len(rows)
            bw = gw / max(n_bars, 1) * 0.78
            cliff_x = None
            for idx, r in rows.iterrows():
                if (idx / max(n_bars - 1, 1)) > rev_u:
                    continue
                bx = gx0 + (idx + 0.5) * (gw / n_bars)
                h_val = float(r["hw"])
                bh = min(1.0, h_val / 205.0) * gh
                col = RED if h_val >= 100 else (BLUE_SOFT if h_val >= 35 else (112, 114, 126))
                d.rectangle((bx - bw / 2, gy1 - bh, bx + bw / 2, gy1), fill=col + (int(242 * pa),))
                if float(r["s0"]) == 1200.0:
                    cliff_x = bx + (gw / n_bars) * 0.5

            if cliff_x is not None and rev_u >= 0.45:
                la = ramp(t, t_cl + 1.55, 0.25) * pa
                d.line([(cliff_x, gy0 - 8), (cliff_x, gy1 + 4)], fill=RED_BRIGHT + (int(255 * la),), width=4)
                draw_text(d, (cliff_x + 14, gy0 + 18), "183m → 7m", 32, kind="sans_k", fill=RED_BRIGHT, alpha=la, stroke=3)
                draw_text(d, (cliff_x + 14, gy0 + 58), "わずか50mで25倍急落", 22, kind="sans_b", fill=WHITE, alpha=la, stroke=2)

            draw_text(d, (gx0, gy1 + 14), "← 超高層側", 20, kind="sans_b", fill=PAPER, alpha=pa)
            draw_text(d, (gx1, gy1 + 14), "低層住宅街 →", 20, kind="sans_b", fill=MUTED, anchor="ra", alpha=pa)

        base.alpha_composite(ov)
        return base

    # ---------------------------------------------------------------- Cut 3: Tokyo 860 Cliffs + Law Myth Debunk
    def render_tokyo_map(self, t: float, a: float, b: float) -> Image.Image:
        t_m = self.at("map860")
        t_860 = self.at("map860", "ハッピャク")
        t_my = self.at("myth")
        t_tw = self.at("twist")
        t_80 = self.at("twist", "ハチワリ")

        im = self.tokyo_base.convert("RGBA")

        # Phase 3A: Radial reveal of all 860 cliffs
        if t < t_my - 0.15:
            rev = ease_out((t - (t_m + 1.15)) / 3.4)
            n_show = int(round(len(self.t_ex) * rev))
            if n_show > 0:
                if n_show >= len(self.t_ex):
                    im.alpha_composite(self.t_glow_all)
                else:
                    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    ld = ImageDraw.Draw(lay)
                    for x, y in zip(self.t_ex[:n_show], self.t_ey[:n_show]):
                        ld.ellipse((x - 6.0, y - 6.0, x + 6.0, y + 6.0), fill=RED + (120,))
                        ld.ellipse((x - 3.8, y - 3.8, x + 3.8, y + 3.8), fill=RED_BRIGHT + (245,))
                        ld.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill=PAPER + (230,))
                    im.alpha_composite(lay)
        else:
            # Phase 3B: Dim all cliffs, light up ONLY zoning (107 edges) in Intellectual Blue
            u_myth = ease((t - (t_my - 0.15)) / 0.55)
            u_twist = ease((t - (t_tw + 0.25)) / 0.65)
            # Keep zoning edges blue
            z_im = self.t_glow_zoning.copy()
            z_alpha = clamp01(u_myth)
            z_im.putalpha(z_im.split()[3].point(lambda p: int(p * z_alpha)))
            im.alpha_composite(z_im)

            # Dim non-zoning during myth, then IGNITE non-zoning (753 edges, 87.6%) in blazing red during twist!
            nz_alpha = (1.0 - 0.88 * u_myth) * (1.0 - u_twist) + 1.0 * u_twist
            if nz_alpha > 0.02:
                nz_im = self.t_glow_non_zoning.copy()
                nz_im.putalpha(nz_im.split()[3].point(lambda p: int(p * clamp01(nz_alpha))))
                im.alpha_composite(nz_im)

        im.alpha_composite(self.left_scrim)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        # Map legend (top right)
        la = ramp(t, a + 0.25, 0.35)
        if la > 0.01:
            lx0, ly0 = W - 512, 44
            d.rounded_rectangle(
                (lx0, ly0, W - 44, ly0 + 132),
                radius=10,
                fill=BG + (int(220 * la),),
                outline=BORDER + (int(200 * la),),
                width=2,
            )
            draw_text(d, (lx0 + 22, ly0 + 16), "東京23区 100m 升目実測", 20, kind="sans_b", fill=MUTED, alpha=la)
            d.ellipse((lx0 + 24, ly0 + 54, lx0 + 42, ly0 + 72), fill=RED_BRIGHT + (int(255 * la),))
            lbl_r = "容積率が同じ崖 (8割以上)" if t >= t_tw + 0.3 else "高さの崖 (差30m以上・3倍以上)"
            draw_text(d, (lx0 + 54, ly0 + 63), lbl_r, 21, kind="sans_b", fill=WHITE, anchor="lm", alpha=la)
            ba_leg = ramp(t, t_my + 0.1, 0.35)
            if ba_leg > 0.01:
                d.ellipse((lx0 + 24, ly0 + 92, lx0 + 42, ly0 + 110), fill=BLUE_SOFT + (int(255 * ba_leg),))
                draw_text(d, (lx0 + 54, ly0 + 101), "容積率の線 (法律の境目)", 21, kind="sans_b", fill=BLUE_SOFT, anchor="lm", alpha=ba_leg)

        # Left HUD Phase 3A (map860)
        fa_3a = ramp(t, a + 0.15, 0.30) * (1.0 - ramp(t, t_my - 0.30, 0.30))
        if fa_3a > 0.01:
            cu_b = ease_out((t - (t_m + 0.10)) / 2.2)
            n_bldg = int(round(1_963_285 * cu_b))
            s_bldg = f"{n_bldg:,}"
            draw_text(d, (64, 134), "PLATEAU 全棟解析（東京23区）", 28, kind="sans_b", fill=BLUE_SOFT, alpha=fa_3a, stroke=3)
            draw_text(d, (60, 182), s_bldg, 94, kind="sans_k", fill=WHITE, alpha=fa_3a, stroke=6)
            w_b = get_font("sans_k", 94).getlength(s_bldg)
            draw_text(d, (60 + w_b + 14, 226), "棟", 44, kind="sans_k", fill=PAPER, alpha=fa_3a, stroke=5)

            d.line([(64, 326), (690, 326)], fill=BORDER + (int(200 * fa_3a),), width=2)
            ca_860 = ramp(t, t_m + 1.25, 0.30) * fa_3a
            if ca_860 > 0.01:
                cu_e = ease_out((t - (t_m + 1.25)) / 3.3)
                n_e = int(round(860 * cu_e))
                s_e = f"{n_e:,}"
                k860 = pop(t, t_860) if t >= t_860 else 1.0
                draw_text(d, (64, 356), "検出された「高さの崖」", 34, kind="sans_b", fill=PAPER, alpha=ca_860, stroke=4)
                draw_text(d, (56, 412), s_e, int(146 * k860), kind="sans_k", fill=RED_BRIGHT, alpha=ca_860, stroke=8)
                w_e = get_font("sans_k", int(146 * k860)).getlength(s_e)
                draw_text(d, (56 + w_e + 16, 492), "か所", 58, kind="sans_k", fill=WHITE, alpha=ca_860, stroke=6)
                draw_text(d, (66, 608), "条件：隣り合う100m升目で 差30m以上 かつ 3倍以上", 23, kind="sans_b", fill=MUTED, alpha=ca_860)

        # Left HUD Phase 3B + 3C (myth -> twist)
        fa_3b = ramp(t, t_my - 0.10, 0.30)
        if fa_3b > 0.01:
            draw_text(d, (64, 128), "崖の正体は…", 34, kind="sans_b", fill=MUTED, alpha=fa_3b, stroke=3)
            # Hypothesis box: 「法律の線」 (crossed out at twist!)
            is_tw = t >= t_tw + 0.15
            box_ol = RED_BRIGHT if is_tw else BLUE_SOFT
            d.rounded_rectangle(
                (64, 188, 696, 336),
                radius=12,
                fill=PANEL + (int(238 * fa_3b),),
                outline=box_ol + (int(235 * fa_3b),),
                width=3,
            )
            txt_col = DIM if is_tw else WHITE
            draw_text(d, (96, 220), "「法律の線」", 62, kind="serif_k", fill=txt_col, alpha=fa_3b)
            draw_text(d, (100, 294), "用途地域・指定容積率の境目", 26, kind="sans_b", fill=DIM if is_tw else BLUE_SOFT, alpha=fa_3b)

            # Strike-through + × 違った on twist!
            if t >= t_tw + 0.12:
                su = ease_out((t - (t_tw + 0.12)) / 0.30)
                x_end = 90 + (480 - 90) * su
                d.line([(90, 256), (x_end, 256)], fill=RED_BRIGHT + (255,), width=9)
                ta = ramp(t, t_tw + 0.25, 0.20)
                kt = pop(t, t_tw + 0.25)
                draw_text(d, (504, 256), "× 違った", int(46 * kt), kind="sans_k", fill=RED_BRIGHT, anchor="lm", alpha=ta, stroke=4)

            # Real data reveal card on 8割以上
            wa = ramp(t, t_80 - 0.15, 0.30)
            if wa > 0.01:
                kw = pop(t, t_80)
                d.rounded_rectangle(
                    (64, 378, 696, 764),
                    radius=12,
                    fill=BG + (int(238 * wa),),
                    outline=RED + (int(235 * wa),),
                    width=3,
                )
                draw_text(d, (96, 404), "都市計画 GIS 照合結果", 24, kind="sans_b", fill=MUTED, alpha=wa)
                draw_text(d, (92, 456), "崖の", 44, kind="serif_k", fill=WHITE, alpha=wa)
                draw_text(d, (192, 428), "8割以上", int(82 * kw), kind="sans_k", fill=RED_BRIGHT, alpha=wa, stroke=6)
                draw_text(d, (96, 538), "両側とも同じ容積率の中", 36, kind="serif_k", fill=PAPER, alpha=wa)

                # FAR median comparison (400% vs 379%)
                d.line([(96, 598), (664, 598)], fill=BORDER + (int(190 * wa),), width=2)
                draw_text(d, (96, 614), "指定容積率（中央値）", 21, kind="sans_b", fill=MUTED, alpha=wa)
                draw_text(d, (96, 648), "高い側 400%", 30, kind="sans_k", fill=WHITE, alpha=wa)
                draw_text(d, (330, 650), "≒", 30, kind="sans_k", fill=RED_BRIGHT, alpha=wa)
                draw_text(d, (376, 648), "低い側 379%", 30, kind="sans_k", fill=MUTED, alpha=wa)

                # Redacted true cause
                d.rounded_rectangle((96, 702, 664, 744), radius=6, fill=BG_DEEP + (int(250 * wa),), outline=RED_DARK + (int(230 * wa),), width=2)
                draw_text(d, (380, 723), "真因：［ 非 公 開 ］ — 本編で検証", 22, kind="sans_b", fill=PAPER, anchor="mm", alpha=wa)

        im.alpha_composite(ov)
        return im

    # ---------------------------------------------------------------- Cut 4: Tokyo vs Kyoto Split
    def render_kyoto_compare(self, t: float, a: float, b: float) -> Image.Image:
        u = ease((t - a) / max(b - a, 1e-6))
        t_k8 = self.at("kyoto", "ハチブン")

        # Gentle zoom on both halves
        def zoom_half(src: Image.Image, z: float) -> Image.Image:
            sw, sh = src.size
            vw, vh = sw / z, sh / z
            x0, y0 = (sw - vw) * 0.5, (sh - vh) * 0.5
            return src.transform((sw, sh), Image.AFFINE, (vw / sw, 0, x0, 0, vh / sh, y0), resample=Image.BILINEAR)

        left = zoom_half(self.sp_tokyo, 1.0 + 0.06 * u)
        right = zoom_half(self.sp_kyoto, 1.0 + 0.08 * u)

        im = Image.new("RGBA", (W, H), BG + (255,))
        im.paste(left, (0, 0))
        im.paste(right, (960, 0))

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        # Top subtle dark scrim for headers
        scrim = np.zeros((270, W, 4), dtype=np.uint8)
        for yy in range(270):
            scrim[yy, :, 0:3] = BG
            scrim[yy, :, 3] = int(205 * (1.0 - yy / 270.0) ** 1.3)
        im.alpha_composite(Image.fromarray(scrim, "RGBA"), (0, 0))

        # Center split line
        d.line([(960, 0), (960, H - 30)], fill=PAPER + (180,), width=3)

        # Top pill
        ha = ramp(t, a + 0.12, 0.30)
        d.rounded_rectangle((630, 44, 1290, 108), radius=10, fill=BG + (int(238 * ha),), outline=BORDER + (int(220 * ha),), width=2)
        draw_text(d, (960, 76), "同じ 100m 升目基準で都市を比較", 28, kind="sans_b", fill=PAPER, anchor="mm", alpha=ha)

        # Left card: Tokyo
        d.rounded_rectangle((64, 670, 610, 868), radius=12, fill=BG + (int(236 * ha),), outline=RED + (int(240 * ha),), width=3)
        draw_text(d, (96, 694), "東京 23 区", 44, kind="serif_k", fill=WHITE, alpha=ha)
        draw_text(d, (578, 712), "崖率 0.93%", 24, kind="sans_b", fill=MUTED, anchor="ra", alpha=ha)
        draw_text(d, (96, 758), "860 か所", 68, kind="sans_k", fill=RED_BRIGHT, alpha=ha, stroke=4)

        # Right card: Kyoto
        ka = ramp(t, a + 0.35, 0.35)
        k_pop = pop(t, t_k8) if t >= t_k8 else 1.0
        d.rounded_rectangle((1024, 670, 1600, 868), radius=12, fill=BG + (int(236 * ka),), outline=BLUE_SOFT + (int(240 * ka),), width=3)
        draw_text(d, (1056, 694), "京都市", 44, kind="serif_k", fill=WHITE, alpha=ka)
        draw_text(d, (1568, 712), "崖率 0.12%", 24, kind="sans_b", fill=MUTED, anchor="ra", alpha=ka)
        draw_text(d, (1056, 756), "東京の 1/8", int(68 * k_pop), kind="sans_k", fill=BLUE_SOFT, alpha=ka, stroke=4)

        im.alpha_composite(ov)
        return im

    # ---------------------------------------------------------------- Cut 5: Finale Question & Seal
    def render_finale(self, t: float, a: float, b: float) -> Image.Image:
        base = self.frame_from(self.f_finale, t - a).convert("RGBA")
        # Even darker neutral veil for crisp typography
        veil = Image.new("RGBA", (W, H), BG_DEEP + (108,))
        base.alpha_composite(veil)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        t_q = self.at("question")
        qa = ramp(t, a + 0.18, 0.38)
        if qa > 0.01:
            draw_text(d, (W / 2, 310), "いったい何が、東京に", 62, kind="serif_k", fill=PAPER, anchor="mm", alpha=qa, stroke=7)
            draw_text(d, (W / 2, 424), "「高さの崖」を引いたのか？", 88, kind="serif_k", fill=WHITE, anchor="mm", alpha=qa, stroke=9)

        t_seal = t_q + 1.85
        sa = ramp(t, t_seal, 0.30)
        if sa > 0.01:
            ks = pop(t, t_seal)
            bw, bh = int(560 * ks), int(118 * ks)
            cx, cy = W / 2, 628
            d.rounded_rectangle(
                (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2),
                radius=8,
                fill=RED_DARK + (int(240 * sa),),
                outline=RED_BRIGHT + (int(248 * sa),),
                width=4,
            )
            draw_text(d, (cx, cy - 2), "地理異変探索室", int(64 * ks), kind="serif_k", fill=WHITE, anchor="mm", alpha=sa)
            draw_text(
                d,
                (W / 2, 728),
                "HEIGHT CLIFFS ANOMALY  //  TOKYO 1,963,285 BUILDINGS",
                23,
                kind="sans_b",
                fill=MUTED,
                anchor="mm",
                alpha=sa,
                stroke=3,
            )

        base.alpha_composite(ov)
        return base

    def render_cut(self, name: str, t: float) -> Image.Image:
        a, b = self.cuts[name]
        if name == "azabudai_3d":
            return self.render_azabudai(t, a, b)
        if name == "shinjuku_3d":
            return self.render_shinjuku(t, a, b)
        if name == "tokyo_map":
            return self.render_tokyo_map(t, a, b)
        if name == "kyoto_compare":
            return self.render_kyoto_compare(t, a, b)
        return self.render_finale(t, a, b)

    def frame(self, i: int) -> Image.Image:
        t = i / float(FPS)
        names = list(self.cuts.keys())
        cur = next((n for n in names if self.cuts[n][0] <= t < self.cuts[n][1]), names[-1])
        im = self.render_cut(cur, t)

        # Clean 0.30s crossfade at cut boundaries
        idx = names.index(cur)
        t0 = self.cuts[cur][0]
        if idx > 0 and t < t0 + 0.30:
            prev = names[idx - 1]
            im_prev = self.render_cut(prev, self.cuts[prev][1] - 1.0 / FPS)
            im = Image.blend(im_prev, im, ease((t - t0) / 0.30))

        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        tags = {
            "azabudai_3d": "CLIFF-01  //  3D 実寸観測",
            "shinjuku_3d": "CLIFF-02  //  3D 断面観測",
            "tokyo_map": "TOKYO-23  //  1,963,285 棟解析",
            "kyoto_compare": "CITY-COMP  //  東京 vs 京都",
            "finale": "CASE FILE  //  高さの崖 860か所",
        }
        self.draw_viewfinder(d, t, tags[cur])

        # Subtitles (split long sentence at period when spoken reaches second clause)
        for l in self.lines:
            if l["start"] - 0.04 <= t <= l["start"] + l["dur"] + 0.22:
                s = l["text"]
                if l["key"] == "cliff_cut" and "。" in s:
                    head, tail = s.split("。", 1)
                    t_split = self.at("cliff_cut", "ミエナイ") - 0.08
                    s = tail if t >= t_split else head + "。"
                size = 44
                f = get_font("sans_b", size)
                tw = f.getlength(s)
                if tw > W - 160:
                    size = int(size * (W - 160) / tw)
                    tw = get_font("sans_b", size).getlength(s)
                cy = 998
                d.rounded_rectangle(
                    (W / 2 - tw / 2 - 28, cy - size / 2 - 12, W / 2 + tw / 2 + 28, cy + size / 2 + 12),
                    radius=10,
                    fill=BG_DEEP + (218,),
                    outline=BORDER + (170,),
                    width=1,
                )
                draw_text(d, (W / 2, cy), s, size, kind="sans_b", fill=WHITE, anchor="mm", stroke=4)
                break

        # Bottom credit bar (always on bottom, no VOICEVOX credit per policy)
        d.rectangle((0, H - 30, W, H), fill=BG_DEEP + (255,))
        d.line([(0, H - 30), (W, H - 30)], fill=BORDER + (160,), width=1)
        draw_text(d, (W / 2, H - 15), CREDIT, 15, kind="sans_b", fill=MUTED, anchor="mm")

        im.alpha_composite(ov)
        return im.convert("RGB")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=None, help="N 秒おきの確認用コンタクトシートを生成")
    ap.add_argument("--out", type=str, default=None)
    args = ap.parse_args()

    op = HeightCliffsOpening()
    if args.stills:
        ts = np.arange(0.5, op.total, args.stills)
        cols = 4
        rows = math.ceil(len(ts) / cols)
        sheet = Image.new("RGB", (cols * 480, rows * 270), BG)
        for k, t_s in enumerate(ts):
            im = op.frame(int(round(t_s * FPS))).resize((480, 270), Image.LANCZOS)
            sheet.paste(im, ((k % cols) * 480, (k // cols) * 270))
        sp = Path(args.out) if args.out else (HERE / "out" / "compose-stills.jpg")
        sp.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(sp, quality=90)
        print("Saved:", sp)
        return

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = Path(args.out) if args.out else (OUT_DIR / "opening.mp4")
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    audio_wav = HERE / "out" / "audio_master.wav"
    ffmpeg = find_ffmpeg()
    n_frames = int(round(op.total * FPS))
    cmd = [
        ffmpeg, "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(audio_wav),
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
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
