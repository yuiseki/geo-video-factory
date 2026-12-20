"""冒頭 43 秒プロトタイプ (1920x1080, 30 fps) 合成スクリプト — christmas-timezone (地理異変探索室)。

実測データ (IANA tzdb `zone.tab` 418 地点の経緯度・1994/1995/2026 年ローカル時刻 ×
NASA Earth Observatory Blue Marble 4096x2048 太平洋中心投影) から 5 カット構成の
オープニングを描画し、VOICEVOX 四国めたん（ノーマル・標準速度 1.0）のナレーション音声のみ
(-14.0 LUFS, MP3 stereo 192 kbps / 48 kHz) と合わせて `candidates/opening.mp4` を書き出す。

Usage:
    python3 projects/_ideas/christmas-timezone/opening/compose.py --stills 2.0
    python3 projects/_ideas/christmas-timezone/opening/compose.py --keyframes
    python3 projects/_ideas/christmas-timezone/opening/compose.py
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
REPO = Path(__file__).resolve().parents[6]
OUT_DIR = HERE / "candidates"
W, H, FPS = 1920, 1080, 30

EARTH_TEX = REPO / "projects" / "2026" / "12" / "16" / "roads-to-the-moon" / "opening" / "assets" / "earth_bluemarble_4096.jpg"
ZONEINFO_ROOT = Path("/usr/share/zoneinfo")

# =============================================================================
# Official Color Schema — Eigengrau Global Chronometer (固有灰・世界時計観測)
# 厳守: AIマスタード・AIネイビー・生成り紙を完全排除。`scripts/check_video_colors.py` 0 findings。
# =============================================================================
BG_DARK = (22, 22, 29)          # Eigengrau #16161D (標準暗色ベース, H=240°)
PANEL_DARK = (16, 16, 21)       # 深い黒曜パネル (H=240°)
CARD_DARK = (30, 30, 38)        # 補助カード暗色 (H=240°)
GRID_COL = (128, 128, 144)      # 経緯線 (H=240°)

ANOMALY_RED = (217, 20, 30)     # 異変の赤 #D9141E (12月25日・クリスマス)
CRIMSON_DARK = (140, 14, 21)    # 判子・帯の深紅
RED_BRIGHT = (255, 86, 92)      # 赤ハイライト

DATA_BLUE = (0, 85, 255)        # 知性の青 #0055FF (12月24日・イブ)
ICE_BLUE = (122, 168, 255)      # 明るい青ハイライト

PINE_GREEN = (28, 138, 92)      # モミの木の緑 (12月26日・翌日, H=155°)
MINT_BRIGHT = (116, 224, 178)   # 明るい緑ハイライト (H=154°)

WHITE = (245, 247, 250)         # 純白 #F5F7FA
PAPER_WHITE = (244, 244, 240)   # コピー紙白 #F4F4F0
SILVER = (206, 208, 216)        # 銀文字
MUTED = (158, 160, 170)         # 補助ラベル

# 2026-12-16 運用ルール: VOICEVOX クレジットは画面下バーに出さず credits.txt（概要欄）へ記載
CREDIT = (
    "時差データ: IANA Time Zone Database (zone.tab 418地点) を加工  |  "
    "地球画像: NASA Earth Observatory Blue Marble (Public Domain)  |  "
    "日付変更線は模式"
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
ISO6709_RE = re.compile(r"^([+-])(\d{2})(\d{2})(\d{2})?([+-])(\d{3})(\d{2})(\d{2})?$")


def find_ffmpeg() -> str:
    for cand in (shutil.which("ffmpeg"), "/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg", "/usr/bin/ffmpeg"):
        if cand and Path(cand).exists():
            return cand
    raise FileNotFoundError("ffmpeg not found")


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


def draw_dashed_polyline(
    d: ImageDraw.ImageDraw,
    pts: list[tuple[float, float]],
    fill: tuple[int, int, int, int],
    width: int = 3,
    dash: float = 14.0,
    gap: float = 9.0,
) -> None:
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        dist = math.hypot(x1 - x0, y1 - y0)
        if dist < 1.0:
            continue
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
    pa = int(round(170 * alpha * (1.0 - p)))
    if pa > 4:
        d.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], outline=color + (pa,), width=2)
    d.ellipse([cx - r_base - 2, cy - r_base - 2, cx + r_base + 2, cy + r_base + 2], outline=PANEL_DARK + (int(a * 0.85),), width=5)
    d.ellipse([cx - r_base, cy - r_base, cx + r_base, cy + r_base], outline=color + (a,), width=3)
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=color + (a,))
    if crosshair:
        c2 = color + (int(a * 0.85),)
        g, ln = r_base + 7, 16
        d.line([(cx - g - ln, cy), (cx - g, cy)], fill=c2, width=3)
        d.line([(cx + g, cy), (cx + g + ln, cy)], fill=c2, width=3)
        d.line([(cx, cy - g - ln), (cx, cy - g)], fill=c2, width=3)
        d.line([(cx, cy + g), (cx, cy + g + ln)], fill=c2, width=3)


def parse_iso6709(coord: str) -> tuple[float, float]:
    m = ISO6709_RE.match(coord)
    if not m:
        raise ValueError(f"Bad ISO6709 coord: {coord}")
    s_lat, d_lat, m_lat, sec_lat, s_lon, d_lon, m_lon, sec_lon = m.groups()
    lat = int(d_lat) + int(m_lat) / 60.0 + (int(sec_lat) / 3600.0 if sec_lat else 0.0)
    lon = int(d_lon) + int(m_lon) / 60.0 + (int(sec_lon) / 3600.0 if sec_lon else 0.0)
    if s_lat == "-":
        lat = -lat
    if s_lon == "-":
        lon = -lon
    return lat, lon


def lon360(lon: float) -> float:
    """経度を [0, 360) へ変換（太平洋 180° を中央に連続表示するため）。"""
    return lon % 360.0


def load_zone_locations() -> list[dict]:
    """/usr/share/zoneinfo/zone.tab から 418 地点の実座標と UTC オフセットを読み込む。"""
    jst = ZoneInfo("Asia/Tokyo")
    ref_2026 = datetime(2026, 12, 25, 19, 0, tzinfo=jst)
    ref_1994 = datetime(1994, 12, 25, 19, 0, tzinfo=jst)
    ref_1995 = datetime(1995, 12, 25, 19, 0, tzinfo=jst)

    locs: list[dict] = []
    for line in (ZONEINFO_ROOT / "zone.tab").read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        lat, lon = parse_iso6709(parts[1])
        key = parts[2]
        tz = ZoneInfo(key)
        off26 = ref_2026.astimezone(tz).utcoffset()
        off94 = ref_1994.astimezone(tz).utcoffset()
        off95 = ref_1995.astimezone(tz).utcoffset()
        assert off26 is not None and off94 is not None and off95 is not None
        locs.append({
            "key": key,
            "lat": lat,
            "lon": lon,
            "lon360": lon360(lon),
            "off26_h": off26.total_seconds() / 3600.0,
            "off94_h": off94.total_seconds() / 3600.0,
            "off95_h": off95.total_seconds() / 3600.0,
        })
    return locs


def load_pacific_earth_dark() -> Image.Image:
    """NASA Blue Marble を 180° 中心（太平洋中央）へシフトし、Eigengrau 暗色地図化する。"""
    raw = Image.open(EARTH_TEX).convert("RGB")
    arr = np.asarray(raw, dtype=np.float32) / 255.0
    # 0°..360° へ横ロール（元画像は -180°..+180° なので幅の半分ロールすると 0° が左端、180° が中央）
    arr = np.roll(arr, arr.shape[1] // 2, axis=1)

    # 輝度と陸地判定（Blue Marble は海が暗く青が強く、陸は相対的に赤緑が高い）
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    land_score = np.clip((lum - 0.10) * 3.8 + (r + g - 1.55 * b) * 1.4, 0.0, 1.0)

    # 固有灰 Eigengrau ベース（海は暗い固有灰、陸は少し明るい中立灰、AIネイビー・AIマスタード一切なし）
    ocean = np.array([20.0, 20.0, 27.0], dtype=np.float32)
    land = np.array([58.0, 58.0, 68.0], dtype=np.float32)
    relief = np.clip(lum, 0.0, 1.0)[..., None] * np.array([22.0, 22.0, 26.0], dtype=np.float32)
    out = ocean[None, None, :] * (1.0 - land_score[..., None]) + (land[None, None, :] + relief) * land_score[..., None]
    return Image.fromarray(np.clip(out, 0.0, 255.0).astype(np.uint8))


class WorldView:
    """太平洋中心（lon360 ∈ [0, 360)）の正距円筒投影ビュー。"""

    def __init__(self, earth_360: Image.Image, lon0: float, lon1: float, lat_max: float, lat_min: float):
        self.lon0 = lon0
        self.lon1 = lon1
        self.lat_max = lat_max
        self.lat_min = lat_min
        ew, eh = earth_360.size
        # 経度ラップ対応のため 2 枚横に繋いでクロップ
        tiled = Image.new("RGB", (ew * 2, eh))
        tiled.paste(earth_360, (0, 0))
        tiled.paste(earth_360, (ew, 0))

        x0 = (lon0 / 360.0) * ew
        x1 = (lon1 / 360.0) * ew
        y0 = ((90.0 - lat_max) / 180.0) * eh
        y1 = ((90.0 - lat_min) / 180.0) * eh
        crop = tiled.crop((x0, y0, x1, y1)).resize((W, H), Image.LANCZOS)

        # 微細な経緯線とビネット
        arr = np.asarray(crop, dtype=np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        rr = np.hypot((xx / W - 0.60) * 1.15, (yy / H - 0.50) * 1.15)
        vig = np.clip(1.0 - 0.34 * (rr ** 1.6), 0.58, 1.0)[..., None]
        self.base = Image.fromarray(np.clip(arr * vig, 0.0, 255.0).astype(np.uint8))

    def xy(self, lat: float, lon_deg: float) -> tuple[float, float]:
        l360 = lon360(lon_deg)
        if l360 < self.lon0:
            l360 += 360.0
        x = (l360 - self.lon0) / (self.lon1 - self.lon0) * W
        y = (self.lat_max - lat) / (self.lat_max - self.lat_min) * H
        return x, y

    def draw_grid(self, im: Image.Image, step_lon: float = 15.0, step_lat: float = 15.0) -> Image.Image:
        out = im.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        lon_v = math.ceil(self.lon0 / step_lon) * step_lon
        while lon_v <= self.lon1:
            x = (lon_v - self.lon0) / (self.lon1 - self.lon0) * W
            d.line([(x, 0), (x, H)], fill=GRID_COL + (28,), width=1)
            lon_v += step_lon
        lat_v = math.ceil(self.lat_min / step_lat) * step_lat
        while lat_v <= self.lat_max:
            y = (self.lat_max - lat_v) / (self.lat_max - self.lat_min) * H
            alpha = 48 if abs(lat_v) < 1e-6 else 26
            d.line([(0, y), (W, y)], fill=GRID_COL + (alpha,), width=1)
            lat_v += step_lat
        out.alpha_composite(ov)
        return out.convert("RGB")


def add_left_scrim(im: Image.Image, width: int = 800, max_alpha: float = 0.90, solid_width: int = 440) -> Image.Image:
    w, _ = im.size
    arr = np.asarray(im, dtype=np.float32)
    xs = np.arange(w, dtype=np.float32)
    span = max(float(width - solid_width), 1.0)
    t_fade = np.clip((width - xs) / span, 0.0, 1.0)
    a = (t_fade * t_fade * (3.0 - 2.0 * t_fade)) * max_alpha
    bg = np.array(BG_DARK, dtype=np.float32)[None, None, :]
    out = arr * (1.0 - a[None, :, None]) + bg * a[None, :, None]
    return Image.fromarray(np.clip(out, 0.0, 255.0).astype(np.uint8))


def zoom_pan(im: Image.Image, z: float, cx_norm: float = 0.5, cy_norm: float = 0.5) -> Image.Image:
    sw, sh = im.size
    vw, vh = sw / z, sh / z
    x0 = max(0.0, min(sw - vw, sw * cx_norm - vw / 2.0))
    y0 = max(0.0, min(sh - vh, sh * cy_norm - vh / 2.0))
    return im.transform((W, H), Image.AFFINE, (vw / W, 0.0, x0, 0.0, vh / H, y0), resample=Image.BILINEAR)


# 模式的な日付変更線の座標列 (lat, lon360)
IDL_1994_PTS = [
    (66.0, 191.0), (52.0, 180.0), (20.0, 180.0),
    (5.0, 180.0), (-5.0, 180.0), (-15.0, 187.5),
    (-45.0, 187.5), (-51.5, 180.0), (-60.0, 180.0),
]

# 1995年以降（キリバス東端キリティマティ・カロライン諸島を含む東への張り出し・模式）
IDL_1995_PTS = [
    (66.0, 191.0), (52.0, 180.0), (20.0, 180.0),
    (6.0, 180.0), (5.0, 209.5), (-11.5, 209.5),
    (-11.5, 187.5), (-45.0, 187.5), (-51.5, 180.0), (-60.0, 180.0),
]


class ChristmasTimezoneOpening:
    def __init__(self) -> None:
        timing_p = HERE / "out" / "voice" / "timing.json"
        self.meta = json.loads(timing_p.read_text(encoding="utf-8"))
        self.total = float(self.meta["total"])
        self.cuts = self.meta["cuts"]
        self.lines = self.meta["lines"]
        self.L = {l["key"]: l for l in self.lines}

        self.locs = load_zone_locations()
        earth_dark = load_pacific_earth_dark()

        # 広域太平洋ビュー（日本が左HUDの右側に綺麗に収まり、太平洋全域〜米西海岸まで見える画角）
        self.v_global = WorldView(earth_dark, lon0=18.0, lon1=288.0, lat_max=66.0, lat_min=-58.0)
        g_grid = self.v_global.draw_grid(self.v_global.base, step_lon=15.0, step_lat=15.0)
        self.global_scrim = add_left_scrim(g_grid, width=760, max_alpha=0.88, solid_width=430)
        self.global_dim = Image.fromarray((np.asarray(g_grid, np.float32) * 0.42).astype(np.uint8))

        # 中部太平洋ズームビュー（Cut 3 日付変更線移動用: 118°E〜222°E で西側・東側の島とも右半分へ配置）
        self.v_pacific = WorldView(earth_dark, lon0=118.0, lon1=222.0, lat_max=26.0, lat_min=-26.0)
        p_grid = self.v_pacific.draw_grid(self.v_pacific.base, step_lon=10.0, step_lat=10.0)
        self.pacific_scrim = add_left_scrim(p_grid, width=740, max_alpha=0.88, solid_width=420)

        # 418 地点の 2026 年オフセット一覧（ユニークなオフセット帯でガントチャート描画用）
        self.unique_offsets_2026 = sorted({loc["off26_h"] for loc in self.locs}, reverse=True)

        # 静かな冬の夜気パーティクル
        rng = np.random.default_rng(1225)
        self.mote_x0 = rng.uniform(0, W, 34)
        self.mote_y0 = rng.uniform(0, H, 34)
        self.mote_vx = rng.uniform(-6, 6, 34)
        self.mote_vy = rng.uniform(-14, -4, 34)
        self.mote_r = rng.uniform(1.2, 2.4, 34)
        self.mote_a = rng.uniform(24, 66, 34)

    def at(self, key: str, kana_prefix: str | None = None) -> float:
        l = self.L[key]
        if kana_prefix is None:
            return float(l["start"])
        for k, dt in l.get("phrases", []):
            if k.startswith(kana_prefix):
                return float(l["start"]) + float(dt)
        return float(l["start"])

    def draw_motes(self, d: ImageDraw.ImageDraw, t: float, mult: float = 0.7) -> None:
        xs = (self.mote_x0 + self.mote_vx * t) % W
        ys = (self.mote_y0 + self.mote_vy * t) % (H - 36)
        for x, y, r, a in zip(xs, ys, self.mote_r, self.mote_a):
            aa = clamp01((a / 255.0) * mult)
            if aa > 0.02:
                d.ellipse([x - r, y - r, x + r, y + r], fill=col_a(PAPER_WHITE, aa))

    def draw_viewfinder(self, d: ImageDraw.ImageDraw, t: float) -> None:
        c = (168, 170, 182, 88)
        pad, clen = 34, 24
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
                "CHRONO-1225  //  IANA TZDB 418地点 同期観測",
                22,
                kind="sans_b",
                fill=SILVER,
                alpha=a * 0.90,
                stroke=2,
            )

    def draw_clock_card(
        self,
        d: ImageDraw.ImageDraw,
        cx: float,
        cy: float,
        title: str,
        date_str: str,
        time_str: str,
        badge: str,
        accent: tuple[int, int, int],
        alpha: float = 1.0,
    ) -> None:
        if alpha <= 0.01:
            return
        w_c, h_c = 316, 114
        x0, y0 = cx - w_c / 2, cy - h_c / 2
        d.rounded_rectangle(
            [x0, y0, x0 + w_c, y0 + h_c],
            radius=10,
            fill=PANEL_DARK + (int(238 * alpha),),
            outline=col_a(accent, 0.90 * alpha),
            width=2,
        )
        d.rectangle([x0 + 2, y0 + 2, x0 + 10, y0 + h_c - 2], fill=col_a(accent, alpha))
        draw_text(d, (x0 + 22, y0 + 15), title, 21, kind="sans_b", fill=SILVER, alpha=alpha)
        draw_text(d, (x0 + w_c - 16, y0 + 16), badge, 18, kind="sans_b", fill=accent, anchor="ra", alpha=alpha)
        draw_text(d, (x0 + 22, y0 + 52), f"{date_str}  {time_str}", 32, kind="sans_xb", fill=WHITE, alpha=alpha)

    # -------------------------------------------------------------------------
    # Cut 1: 12月25日 19:00 JST — 地球に3つの日付（24/25/26日）が同時に並ぶ瞬間
    # -------------------------------------------------------------------------
    def render_cut1(self, t: float, a: float, b: float) -> Image.Image:
        t_ihen = self.at("anomaly_1", "イヘンガ")
        t_jp = self.at("anomaly_2", "ニッポンノ")
        t_eve = self.at("anomaly_2", "イブノ")
        t_26 = self.at("anomaly_2", "ニジュウ")

        u = (t - a) / max(b - a, 1e-6)
        z = 1.0 + 0.045 * ease(u)
        cx_n, cy_n = 0.54, 0.50
        base = zoom_pan(self.global_scrim, z, cx_n, cy_n)

        vw, vh = W / z, H / z
        x0_v = max(0.0, min(W - vw, W * cx_n - vw / 2.0))
        y0_v = max(0.0, min(H - vh, H * cy_n - vh / 2.0))

        def p_g(lat: float, lon_deg: float) -> tuple[float, float]:
            px, py = self.v_global.xy(lat, lon_deg)
            return (px - x0_v) * W / vw, (py - y0_v) * H / vh

        im = base.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_motes(d, t, 0.65)

        # 時刻進行: 18:58 JST → 19:00 JST（t_ihen でちょうど 19:00 に到達！）→ 19:15 JST
        if t < t_ihen:
            min_offset = -2.0 * (1.0 - ease(t / max(t_ihen, 0.1)))
        else:
            min_offset = 15.0 * ease((t - t_ihen) / max(b - t_ihen, 0.1))
        jst_now = datetime(2026, 12, 25, 19, 0, tzinfo=timezone(timedelta(hours=9))) + timedelta(minutes=min_offset)
        utc_hours = (jst_now.hour - 9) + jst_now.minute / 60.0 + jst_now.second / 3600.0

        # 模式日付変更線（1995以降）
        idl_pts = [p_g(lat, l360) for lat, l360 in IDL_1995_PTS]
        idl_glow = 0.85 if t >= t_ihen else 0.45
        draw_dashed_polyline(d, idl_pts, col_a(PAPER_WHITE, idl_glow), width=3, dash=12.0, gap=8.0)

        # 418 地点の実座標を日付（24日=青 / 25日=赤 / 26日=緑）でリアルタイム点灯
        for loc in self.locs:
            px, py = p_g(loc["lat"], loc["lon"])
            if px < 560 or px > W - 20 or py < 30 or py > H - 40:
                continue
            local_h = utc_hours + loc["off26_h"]
            if local_h < 0.0:
                col = DATA_BLUE
                r_pt = 4
            elif local_h >= 24.0:
                col = MINT_BRIGHT
                r_pt = 6
            else:
                col = ANOMALY_RED
                r_pt = 4
            d.ellipse([px - r_pt, py - r_pt, px + r_pt, py + r_pt], fill=col_a(col, 0.88))

        # 右上ライブ日本時間時計
        ca = ramp(t, 0.12, 0.30)
        if ca > 0.01:
            bx0, by0, bw, bh = W - 472, 42, 418, 92
            is_3 = jst_now >= datetime(2026, 12, 25, 19, 0, tzinfo=timezone(timedelta(hours=9)))
            ol = ANOMALY_RED if is_3 else ICE_BLUE
            d.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=10, fill=PANEL_DARK + (int(238 * ca),), outline=col_a(ol, 0.90 * ca), width=2)
            draw_text(d, (bx0 + 22, by0 + 14), "日本時間（JST）", 21, kind="sans_b", fill=SILVER, alpha=ca)
            draw_text(d, (bx0 + bw - 20, by0 + 14), "3日付 同時存在" if is_3 else "2日付（24・25日）", 20, kind="sans_b", fill=RED_BRIGHT if is_3 else ICE_BLUE, anchor="ra", alpha=ca)
            draw_text(d, (bx0 + 22, by0 + 44), jst_now.strftime("12/25  %H:%M:%S"), 38, kind="sans_xb", fill=WHITE, alpha=ca)

        # 左側タイポグラフィ
        ha = 0.90 + 0.10 * ramp(t, 0.0, 0.25)
        draw_text(d, (62, 128), "12月25日  夜7時", 42, kind="sans_b", fill=ICE_BLUE, alpha=ha, stroke=4)
        draw_text(d, (62, 192), "地球の時計に、", 74, kind="serif_b", fill=WHITE, alpha=ha, stroke=6)
        draw_text(d, (62, 286), "同じ瞬間", 82, kind="serif_b", fill=PAPER_WHITE, alpha=ha, stroke=7)

        if t >= t_ihen - 0.05:
            k = pop(t, t_ihen - 0.05)
            ia = ramp(t, t_ihen - 0.05, 0.14)
            bw2, bh2 = int(192 * k), int(86 * k)
            cx2, cy2 = 446 + 96, 288 + 43
            d.rectangle(
                [cx2 - bw2 / 2, cy2 - bh2 / 2, cx2 + bw2 / 2, cy2 + bh2 / 2],
                fill=CRIMSON_DARK + (int(242 * ia),),
                outline=RED_BRIGHT + (int(248 * ia),),
                width=3,
            )
            draw_text(d, (cx2, cy2), "異 変", int(50 * k), kind="serif_b", fill=WHITE, anchor="mm", alpha=ia)

        # 3日付バッジ（左下HUD）
        ba = ramp(t, t_jp - 0.10, 0.30)
        if ba > 0.01:
            d.line([(62, 408), (640, 408)], fill=(120, 122, 136, int(160 * ba)), width=2)
            draw_text(d, (62, 430), "地球上に3つの日付が同時に並ぶ", 31, kind="sans_b", fill=PAPER_WHITE, alpha=ba, stroke=3)
            pills = [
                ("12月24日", "まだイブ", DATA_BLUE, ICE_BLUE, t_eve - 0.15),
                ("12月25日", "クリスマス", ANOMALY_RED, RED_BRIGHT, t_jp - 0.10),
                ("12月26日", "もう翌日", PINE_GREEN, MINT_BRIGHT, t_26 - 0.15),
            ]
            for idx, (d_lbl, sub_lbl, bg_c, tx_c, t_p) in enumerate(pills):
                pa = ramp(t, t_p, 0.25)
                if pa <= 0.01:
                    continue
                px0 = 62 + idx * 198
                py0 = 488
                d.rounded_rectangle([px0, py0, px0 + 184, py0 + 108], radius=10, fill=PANEL_DARK + (int(236 * pa),), outline=col_a(bg_c, 0.92 * pa), width=3)
                draw_text(d, (px0 + 92, py0 + 36), d_lbl, 30, kind="sans_xb", fill=WHITE, anchor="mm", alpha=pa)
                draw_text(d, (px0 + 92, py0 + 80), sub_lbl, 22, kind="sans_b", fill=tx_c, anchor="mm", alpha=pa)

        # 3地点の同期時計カード（地図上の重なりゼロ配置）
        # 1. 東京 (35.68, 139.77)
        a_jp = ramp(t, t_jp - 0.15, 0.28)
        if a_jp > 0.01:
            tx, ty = p_g(35.68, 139.77)
            draw_target_ring(d, tx, ty, 16, ANOMALY_RED, alpha=a_jp, pulse_phase=t * 0.7)
            cx_c, cy_c = tx + 96, ty - 118
            d.line([(tx + 8, ty - 14), (cx_c - 40, cy_c + 57)], fill=col_a(ANOMALY_RED, 0.85 * a_jp), width=2)
            self.draw_clock_card(d, cx_c, cy_c, "東京（日本）", "12/25", jst_now.strftime("%H:%M"), "クリスマス", ANOMALY_RED, a_jp)

        # 2. パゴパゴ (米領サモア: -14.27, -170.70)
        a_ev = ramp(t, t_eve - 0.20, 0.28)
        if a_ev > 0.01:
            ex, ey = p_g(-14.27, -170.70)
            draw_target_ring(d, ex, ey, 16, DATA_BLUE, alpha=a_ev, pulse_phase=t * 0.7 + 0.3)
            cx_c, cy_c = ex + 140, ey + 132
            d.line([(ex + 10, ey + 12), (cx_c - 70, cy_c - 57)], fill=col_a(ICE_BLUE, 0.85 * a_ev), width=2)
            pp_now = jst_now.astimezone(timezone(timedelta(hours=-11)))
            self.draw_clock_card(d, cx_c, cy_c, "米領サモア", "12/24", pp_now.strftime("%H:%M"), "まだイブ", ICE_BLUE, a_ev)

        # 3. 先頭の島 (キリティマティ: 1.87, -157.33)
        a_26 = ramp(t, t_26 - 0.20, 0.28)
        if a_26 > 0.01:
            kx, ky = p_g(1.87, -157.33)
            draw_target_ring(d, kx, ky, 18 * pop(t, t_26 - 0.20), MINT_BRIGHT, alpha=a_26, pulse_phase=t * 0.8, crosshair=True)
            cx_c, cy_c = kx + 195, ky - 118
            d.line([(kx + 14, ky - 12), (cx_c - 90, cy_c + 57)], fill=col_a(MINT_BRIGHT, 0.90 * a_26), width=2)
            ki_now = jst_now.astimezone(timezone(timedelta(hours=14)))
            self.draw_clock_card(d, cx_c, cy_c, "太平洋の先頭の島", "12/26", ki_now.strftime("%H:%M"), "もう翌日", MINT_BRIGHT, a_26)

        im.alpha_composite(ov)
        return im

    # -------------------------------------------------------------------------
    # Cut 2: 24時間 + 24時間 = 48時間？ → IANA 418地点実測で「違った」
    # -------------------------------------------------------------------------
    def render_cut2(self, t: float, a: float, b: float) -> Image.Image:
        t_m1 = self.at("math_1")
        t_m2 = self.at("math_2")
        t_diff = self.at("math_2", "ジッソク")
        t_chigau = self.at("math_2", "チガイマス")

        im = self.global_dim.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_motes(d, t, 0.45)

        # 上部: 素朴な足し算式（24h + 24h = 48時間？）
        ha = ramp(t, a + 0.10, 0.30)
        draw_text(d, (88, 118), "素朴な計算", 28, kind="sans_b", fill=ICE_BLUE, alpha=ha)
        draw_text(d, (88, 158), "1日（24時間） ＋ 地球一周の時差（24時間） ＝", 42, kind="serif_b", fill=SILVER, alpha=ha, stroke=4)

        k48 = pop(t, t_m2 - 0.05) if t >= t_m2 - 0.05 else 1.0
        t_strike = t_chigau - 0.45
        col_48 = MUTED if t >= t_strike else WHITE
        draw_text(d, (1120, 134), "48時間？", int(84 * k48), kind="sans_xb", fill=col_48, alpha=ha, stroke=6)

        # 赤打ち消し線（実測すると違います）
        if t >= t_strike:
            sa = ramp(t, t_strike, 0.18)
            su = ease((t - t_strike) / 0.22)
            x1_s, y1_s = 1104, 212
            x2_s, y2_s = 1104 + 390 * su, 212 - 74 * su
            d.line([(x1_s, y1_s), (x2_s, y2_s)], fill=col_a(ANOMALY_RED, sa), width=10)
            kx = pop(t, t_strike + 0.05)
            d.rounded_rectangle([1524, 140, 1796, 216], radius=10, fill=CRIMSON_DARK + (int(242 * sa),), outline=RED_BRIGHT + (int(245 * sa),), width=3)
            draw_text(d, (1660, 178), "× 違った", int(42 * kx), kind="serif_b", fill=WHITE, anchor="mm", alpha=sa)

        # メインタイムラインパネル (JST 12/24 19:00 〜 12/26 20:00, 全49時間幅)
        px0, py0, pw, ph = 88, 276, 1744, 608
        d.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=14, fill=PANEL_DARK + (236,), outline=(104, 106, 122, 185), width=2)

        # 時間軸定義: h=0 が 12/24 19:00 JST、h=49 が 12/26 20:00 JST
        gx0, gx1 = px0 + 250, px0 + pw - 56
        gy0, gy1 = py0 + 82, py0 + ph - 76

        def tx_of(hour_from_start: float) -> float:
            return gx0 + (hour_from_start / 50.0) * (gx1 - gx0)

        # 縦の目盛り線 (0h, 12h, 24h, 36h, 48h)
        ticks = [
            (0.0, "12/24 19:00"),
            (5.0, "12/25 00:00\n(日本開始)"),
            (24.0, "24時間経過"),
            (29.0, "12/26 00:00\n(日本終了)"),
            (48.0, "48時間ライン"),
        ]
        for hv, lbl in ticks:
            xx = tx_of(hv)
            is_48 = abs(hv - 48.0) < 0.1
            l_col = col_a(ICE_BLUE, 0.85) if is_48 else col_a(GRID_COL, 0.35)
            d.line([(xx, gy0 - 14), (xx, gy1 + 8)], fill=l_col, width=3 if is_48 else 1)
            draw_text(d, (xx, gy1 + 18), lbl.split("\n")[0], 20, kind="sans_b", fill=ICE_BLUE if is_48 else SILVER, anchor="ma")

        # 418 地点の実測オフセット帯が上から下へ階段状に展開！
        # 各帯は長さ 24 時間: 開始時刻は (14 - off_h) 時間目 (off_h=+14 → 0h, off_h=+9 → 5h, off_h=-11 → 25h)
        sweep_u = ease_out((t - (t_m1 + 0.55)) / 4.2)
        n_bands = len(self.unique_offsets_2026)
        n_vis = max(1, int(round(n_bands * sweep_u)))
        bar_h = (gy1 - gy0 - 16) / float(n_bands)

        for idx in range(n_vis):
            off_h = self.unique_offsets_2026[idx]
            start_h = 14.0 - off_h
            end_h = start_h + 24.0
            bx_a = tx_of(start_h)
            bx_b = tx_of(end_h)
            by_a = gy0 + 8 + idx * bar_h
            by_b = by_a + max(bar_h - 3.0, 4.0)

            is_tokyo = abs(off_h - 9.0) < 0.01
            is_first = idx == 0
            is_last = idx == n_bands - 1
            if is_tokyo:
                c_bar = PAPER_WHITE
            elif is_first:
                c_bar = MINT_BRIGHT
            elif is_last:
                c_bar = ICE_BLUE
            else:
                c_bar = ANOMALY_RED
            d.rectangle([bx_a, by_a, bx_b, by_b], fill=col_a(c_bar, 0.92 if (is_tokyo or is_first or is_last) else 0.72))

            if is_first:
                draw_text(d, (px0 + 28, (by_a + by_b) / 2), "先頭 UTC+14", 22, kind="sans_b", fill=MINT_BRIGHT, anchor="lm")
            elif is_tokyo:
                draw_text(d, (px0 + 28, (by_a + by_b) / 2), "日本 UTC+9", 22, kind="sans_b", fill=PAPER_WHITE, anchor="lm")
            elif is_last:
                draw_text(d, (px0 + 28, (by_a + by_b) / 2), "最後尾 UTC-11", 22, kind="sans_b", fill=ICE_BLUE, anchor="lm")

        # 48時間ラインをはみ出す領域を赤で強調（具体的な「49時間」は伏せて「48時間超」で止める）
        if t >= t_diff - 0.10:
            oa = ramp(t, t_diff - 0.10, 0.35)
            x48 = tx_of(48.0)
            x49 = tx_of(49.0)
            d.rectangle([x48, gy0, x49, gy1], fill=col_a(ANOMALY_RED, 0.36 * oa), outline=col_a(RED_BRIGHT, 0.95 * oa), width=3)
            # カウントアップ表示 & はみ出し吹き出し
            n_loc = int(round(418 * ease_out((t - (t_m1 + 0.55)) / 3.8)))
            draw_text(d, (px0 + 28, py0 + 24), f"IANA tzdb 実測：{n_loc} 地点の12月25日（日本時間換算）", 26, kind="sans_b", fill=WHITE, alpha=oa)
            d.rounded_rectangle([x48 - 350, gy0 + 18, x48 - 18, gy0 + 126], radius=10, fill=CRIMSON_DARK + (int(240 * oa),), outline=RED_BRIGHT + (int(245 * oa),), width=2)
            draw_text(d, (x48 - 184, gy0 + 50), "48時間ラインを突破", 28, kind="sans_b", fill=WHITE, anchor="mm", alpha=oa)
            draw_text(d, (x48 - 184, gy0 + 92), "実測の総時間：［ 非公開 ］", 23, kind="sans_b", fill=PAPER_WHITE, anchor="mm", alpha=oa)

        im.alpha_composite(ov)
        return im

    # -------------------------------------------------------------------------
    # Cut 3: 日付変更線の移動（1994→1995、暦を丸一日進めた国）
    # -------------------------------------------------------------------------
    def render_cut3(self, t: float, a: float, b: float) -> Image.Image:
        t_move = self.at("shift_1", "ウゴカシ")
        t_koyo = self.at("shift_1", "コヨミオ")

        u = (t - a) / max(b - a, 1e-6)
        z = 1.0 + 0.06 * ease(u)
        cx_n, cy_n = 0.56, 0.50
        base = zoom_pan(self.pacific_scrim, z, cx_n, cy_n)

        vw, vh = W / z, H / z
        x0_v = max(0.0, min(W - vw, W * cx_n - vw / 2.0))
        y0_v = max(0.0, min(H - vh, H * cy_n - vh / 2.0))

        def p_p(lat: float, lon_deg: float) -> tuple[float, float]:
            px, py = self.v_pacific.xy(lat, lon_deg)
            return (px - x0_v) * W / vw, (py - y0_v) * H / vh

        im = base.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_motes(d, t, 0.55)

        # 旧日付変更線（1994年・180°沿いの破線）
        old_line = [p_p(lat, l360) for lat, l360 in [(26.0, 180.0), (5.0, 180.0), (-12.0, 180.0), (-26.0, 180.0)]]
        draw_dashed_polyline(d, old_line, col_a(SILVER, 0.55), width=3, dash=12.0, gap=8.0)
        ox, oy = p_p(20.0, 180.0)
        draw_text(d, (ox - 16, oy), "旧・日付変更線 (180°)", 22, kind="sans_b", fill=SILVER, anchor="rm", stroke=3)

        # 東へ張り出す新日付変更線アニメーション
        mu = ease((t - (t_move - 0.25)) / 1.45)
        bulge_lon = 180.0 + (209.5 - 180.0) * mu
        new_line = [
            p_p(26.0, 180.0),
            p_p(6.0, 180.0),
            p_p(5.0, bulge_lon),
            p_p(-11.5, bulge_lon),
            p_p(-11.5, 187.5),
            p_p(-26.0, 187.5),
        ]
        # 張り出し領域を半透明の赤でハイライト
        if mu > 0.02:
            poly_zone = [p_p(6.0, 180.0), p_p(5.0, bulge_lon), p_p(-11.5, bulge_lon), p_p(-11.5, 180.0)]
            d.polygon(poly_zone, fill=col_a(ANOMALY_RED, 0.24 * mu))
        d.line(new_line, fill=col_a(RED_BRIGHT, 0.96), width=5)

        # 島の位置マーカー（タラワとキリティマティ — 国名・島名は控えめに「西側」「東側」で示す）
        tx, ty = p_p(1.42, 173.0)
        kx, ky = p_p(1.87, -157.33)
        draw_target_ring(d, tx, ty, 14, PAPER_WHITE, alpha=0.90, pulse_phase=t * 0.5)
        draw_text(d, (tx, ty - 38), "西側の島（今日）", 23, kind="sans_b", fill=PAPER_WHITE, anchor="mm", stroke=4)

        k_col = ANOMALY_RED if mu > 0.72 else ICE_BLUE
        draw_target_ring(d, kx, ky, 18, k_col, alpha=0.95, pulse_phase=t * 0.8, crosshair=mu > 0.72)
        k_lbl = "東側の島（+24時間！）" if mu > 0.72 else "東側の島（昨日）"
        draw_text(d, (kx, ky - 42), k_lbl, 25, kind="sans_b", fill=RED_BRIGHT if mu > 0.72 else ICE_BLUE, anchor="mm", stroke=4)

        # 左側タイポグラフィ ＋ カレンダーめくりカード
        ha = ramp(t, a + 0.12, 0.30)
        d.rounded_rectangle([62, 122, 412, 170], radius=8, fill=CRIMSON_DARK + (int(232 * ha),), outline=RED_BRIGHT + (int(230 * ha),), width=2)
        draw_text(d, (237, 146), "1994年末 → 1995年", 25, kind="sans_b", fill=WHITE, anchor="mm", alpha=ha)

        draw_text(d, (62, 198), "日付変更線を", 74, kind="serif_b", fill=WHITE, alpha=ha, stroke=6)
        draw_text(d, (62, 292), "丸一日、動かした", 74, kind="serif_b", fill=RED_BRIGHT, alpha=ha, stroke=7)

        # カレンダーめくり演出（12月30日 → 1月1日、大晦日スキップ）
        ca = ramp(t, t_koyo - 0.35, 0.30)
        if ca > 0.01:
            cx0, cy0, cw, ch = 62, 428, 560, 260
            d.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + ch], radius=14, fill=PANEL_DARK + (int(242 * ca),), outline=col_a(SILVER, 0.65 * ca), width=2)
            draw_text(d, (cx0 + 26, cy0 + 22), "東側の島のカレンダー変更", 24, kind="sans_b", fill=SILVER, alpha=ca)

            # 左ボックス: 12/30
            d.rounded_rectangle([cx0 + 28, cy0 + 74, cx0 + 224, cy0 + 196], radius=10, fill=CARD_DARK + (int(255 * ca),), outline=col_a(ICE_BLUE, 0.85 * ca), width=2)
            draw_text(d, (cx0 + 126, cy0 + 104), "1994年", 22, kind="sans_b", fill=ICE_BLUE, anchor="mm", alpha=ca)
            draw_text(d, (cx0 + 126, cy0 + 154), "12/30", 48, kind="sans_xb", fill=WHITE, anchor="mm", alpha=ca)

            # 矢印
            draw_text(d, (cx0 + 278, cy0 + 136), "→", 52, kind="sans_xb", fill=RED_BRIGHT, anchor="mm", alpha=ca)

            # 右ボックス: 1/1
            k_cal = pop(t, t_koyo) if t >= t_koyo else 1.0
            d.rounded_rectangle([cx0 + 332, cy0 + 74, cx0 + 528, cy0 + 196], radius=10, fill=CRIMSON_DARK + (int(242 * ca),), outline=col_a(RED_BRIGHT, 0.95 * ca), width=3)
            draw_text(d, (cx0 + 430, cy0 + 104), "1995年", 22, kind="sans_b", fill=PAPER_WHITE, anchor="mm", alpha=ca)
            draw_text(d, (cx0 + 430, cy0 + 154), "1/1", int(50 * k_cal), kind="sans_xb", fill=WHITE, anchor="mm", alpha=ca)

            draw_text(d, (cx0 + 28, cy0 + 216), "大みそか（12月31日）を丸ごと飛ばして ＋24時間", 22, kind="sans_b", fill=PAPER_WHITE, alpha=ca)

        im.alpha_composite(ov)
        return im

    # -------------------------------------------------------------------------
    # Cut 4: 変更前 vs 変更後の比較（＋24時間延びた？ → 違った → ［非公開］）
    # -------------------------------------------------------------------------
    def render_cut4(self, t: float, a: float, b: float) -> Image.Image:
        t_no = self.at("shift_2", "マル")
        t_not = self.at("shift_2", "イチニチデワ")

        im = self.global_dim.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_motes(d, t, 0.45)

        ha = ramp(t, a + 0.10, 0.30)
        draw_text(d, (96, 114), "暦を丸一日（＋24時間）進めた結果", 32, kind="sans_b", fill=ICE_BLUE, alpha=ha)
        draw_text(d, (96, 162), "世界のクリスマスも、丸一日延びたのか？", 54, kind="serif_b", fill=WHITE, alpha=ha, stroke=5)

        # メイン比較パネル
        px0, py0, pw, ph = 96, 268, 1728, 602
        d.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=14, fill=PANEL_DARK + (240,), outline=(112, 114, 128, 190), width=2)

        # 2本の帯（右端＝最後尾 12/26 20:00 JST は共通で固定！）
        bar_right = px0 + pw - 52
        bar_len_94 = 840.0
        bar_left_94 = bar_right - bar_len_94
        # 実測の延びはごくわずか（15分 / 48.75時間 ≒ 0.5% → 視覚的に最小スリバー 18px で表現）
        sliver_px = 18.0
        ghost_24h_px = bar_len_94 * (24.0 / 48.75)

        # 上段: 1994年（変更前）
        y94 = py0 + 128
        draw_text(d, (px0 + 42, y94 + 26), "1994年（変更前）", 30, kind="sans_b", fill=SILVER, anchor="lm")
        d.rounded_rectangle([bar_left_94, y94, bar_right, y94 + 68], radius=8, fill=CARD_DARK + (255,), outline=col_a(SILVER, 0.85), width=2)
        draw_text(d, ((bar_left_94 + bar_right) / 2, y94 + 34), "地球に12月25日がある時間（変更前）", 26, kind="sans_b", fill=PAPER_WHITE, anchor="mm")

        # 下段: 1995年（変更後）
        y95 = py0 + 286
        draw_text(d, (px0 + 42, y95 + 26), "1995年（変更後）", 30, kind="sans_b", fill=WHITE, anchor="lm")

        # 予想バー（＋24時間延びる？）→ t_no で打ち消し＆スナップバック
        snap_u = ease((t - (t_no - 0.10)) / 0.45)
        cur_extra = ghost_24h_px * (1.0 - snap_u) + sliver_px * snap_u

        # 予想ゴースト枠（薄く残す）
        d.rounded_rectangle(
            [bar_left_94 - ghost_24h_px, y95, bar_left_94, y95 + 68],
            radius=6,
            fill=col_a(DATA_BLUE, 0.16),
            outline=col_a(ICE_BLUE, 0.65),
            width=2,
        )
        draw_text(d, (bar_left_94 - ghost_24h_px / 2, y95 + 34), "予想：＋24時間？", 26, kind="sans_b", fill=ICE_BLUE, anchor="mm", alpha=0.85 if snap_u < 0.5 else 0.40)

        # 1995年本体バー
        d.rounded_rectangle([bar_left_94, y95, bar_right, y95 + 68], radius=8, fill=CARD_DARK + (255,), outline=col_a(WHITE, 0.85), width=2)
        # 先端の延びた部分（赤で発光）
        d.rectangle([bar_left_94 - cur_extra, y95, bar_left_94, y95 + 68], fill=col_a(ANOMALY_RED, 0.96), outline=col_a(RED_BRIGHT, 1.0), width=2)
        draw_text(d, ((bar_left_94 + bar_right) / 2, y95 + 34), "変更後の12月25日（最後尾は変わらず）", 26, kind="sans_b", fill=WHITE, anchor="mm")

        # 打ち消し × と「非公開」拡大ボックス
        if t >= t_not - 0.15:
            na = ramp(t, t_not - 0.15, 0.25)
            # 予想ボックスに赤のバツ
            gx_m = bar_left_94 - ghost_24h_px / 2
            d.line([(gx_m - 120, y95 + 6), (gx_m + 120, y95 + 62)], fill=col_a(ANOMALY_RED, na), width=7)
            d.line([(gx_m - 120, y95 + 62), (gx_m + 120, y95 + 6)], fill=col_a(ANOMALY_RED, na), width=7)

            # 下段に拡大コールアウト（極小の赤いスリバーを指す）
            tip_x = bar_left_94 - sliver_px / 2
            box_x0, box_y0, box_w, box_h = px0 + 460, py0 + 412, 810, 146
            d.line([(tip_x, y95 + 72), (tip_x, box_y0 + 72)], fill=col_a(RED_BRIGHT, na), width=3)
            d.line([(tip_x, box_y0 + 72), (box_x0, box_y0 + 72)], fill=col_a(RED_BRIGHT, na), width=3)
            d.ellipse([tip_x - 6, y95 + 68, tip_x + 6, y95 + 80], fill=col_a(RED_BRIGHT, na))

            k_sec = pop(t, t_not - 0.10)
            d.rounded_rectangle(
                [box_x0, box_y0, box_x0 + box_w, box_y0 + box_h],
                radius=12,
                fill=CRIMSON_DARK + (int(242 * na),),
                outline=RED_BRIGHT + (int(248 * na),),
                width=3,
            )
            draw_text(d, (box_x0 + 32, box_y0 + 26), "実際に増えたのは、先端のほんのわずかだけ", 26, kind="sans_b", fill=PAPER_WHITE, alpha=na)
            draw_text(d, (box_x0 + 32, box_y0 + 78), "世界のクリスマスが延びた時間：", 30, kind="serif_b", fill=WHITE, alpha=na)
            # 黒塗りボックス
            rx0 = box_x0 + 498
            d.rectangle([rx0, box_y0 + 68, rx0 + 276, box_y0 + 126], fill=PANEL_DARK + (int(255 * na),), outline=PAPER_WHITE + (int(220 * na),), width=2)
            draw_text(d, (rx0 + 138, box_y0 + 97), "＋ 非 公 開", int(34 * k_sec), kind="serif_b", fill=RED_BRIGHT, anchor="mm", alpha=na)

        im.alpha_composite(ov)
        return im

    # -------------------------------------------------------------------------
    # Cut 5: 開いた問い ＋ 世界の時計タイムラプス ＋ 地理異変探索室の印
    # -------------------------------------------------------------------------
    def render_cut5(self, t: float, a: float, b: float) -> Image.Image:
        t_q1 = self.at("question_1")
        t_q2 = self.at("question_2")
        t_end = self.at("question_2", "タシカメマス")

        u = (t - a) / max(b - a, 1e-6)
        z = 1.02 + 0.055 * ease(u)
        cx_n, cy_n = 0.54, 0.50
        base = zoom_pan(self.global_scrim, z, cx_n, cy_n)

        vw, vh = W / z, H / z
        x0_v = max(0.0, min(W - vw, W * cx_n - vw / 2.0))
        y0_v = max(0.0, min(H - vh, H * cy_n - vh / 2.0))

        def p_g(lat: float, lon_deg: float) -> tuple[float, float]:
            px, py = self.v_global.xy(lat, lon_deg)
            return (px - x0_v) * W / vw, (py - y0_v) * H / vh

        im = base.convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        self.draw_motes(d, t, 0.80)

        # 418地点を 49時間のタイムラプス波で塗り分ける（12/24 19:00 → 12/26 20:00 JST）
        sim_h = -14.0 + 49.0 * u  # UTC hours relative to Dec 25 00:00 UTC
        for loc in self.locs:
            px, py = p_g(loc["lat"], loc["lon"])
            if px < 640 or px > W - 20 or py < 30 or py > H - 40:
                continue
            lh = sim_h + loc["off26_h"]
            if lh < 0.0:
                col = DATA_BLUE
            elif lh >= 24.0:
                col = PINE_GREEN
            else:
                col = ANOMALY_RED
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=col_a(col, 0.88))

        # 世界の主要都市に ? ピン点灯
        world_pins = [
            ("東京", 35.68, 139.77, 18, 0),
            ("シドニー", -33.87, 151.21, -18, 0),
            ("先頭の島", 1.87, -157.33, 18, -8),
            ("パゴパゴ", -14.27, -170.70, 18, 8),
            ("ロサンゼルス", 34.05, -118.24, -18, 0),
        ]
        for idx, (cname, clat, clon, dx, dy) in enumerate(world_pins):
            tp = a + 0.30 + idx * 0.32
            pa = ramp(t, tp, 0.25)
            if pa > 0.01:
                px, py = p_g(clat, clon)
                c_pin = ANOMALY_RED if cname == "東京" else (MINT_BRIGHT if cname == "先頭の島" else ICE_BLUE)
                draw_target_ring(d, px, py, 10, c_pin, alpha=pa * 0.92, pulse_phase=(t - tp) * 0.6)
                anc = "rm" if dx < 0 else "lm"
                draw_text(d, (px + dx, py + dy), f"{cname} ？", 24, kind="sans_b", fill=WHITE, anchor=anc, alpha=pa * 0.96, stroke=4)

        # 左側ヒーロー問いかけ
        q1_a = ramp(t, t_q1 - 0.15, 0.35)
        draw_text(d, (64, 128), "1日進めたのに、なぜ？", 46, kind="serif_b", fill=SILVER, alpha=q1_a, stroke=5)
        q2_a = ramp(t, t_q2 - 0.15, 0.35)
        if q2_a > 0.01:
            draw_text(d, (62, 206), "地球のクリスマスは", 64, kind="serif_b", fill=WHITE, alpha=q2_a, stroke=6)
            k_q = pop(t, t_q2 + 1.0) if t >= t_q2 + 1.0 else 1.0
            draw_text(d, (62, 294), "全部で何時間？", int(88 * k_q), kind="serif_b", fill=RED_BRIGHT, alpha=q2_a, stroke=8)

        # 地理異変探索室プレート着地
        t_seal = t_end - 0.20
        if t >= t_seal:
            sa = ramp(t, t_seal, 0.22)
            ks = pop(t, t_seal)
            bw, bh = int(586 * ks), int(124 * ks)
            cx, cy = 64 + 293, 474 + 62
            d.rectangle(
                [cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2],
                fill=CRIMSON_DARK + (int(242 * sa),),
                outline=RED_BRIGHT + (int(248 * sa),),
                width=4,
            )
            draw_text(d, (cx, cy - 2), "地理異変探索室", int(68 * ks), kind="serif_b", fill=WHITE, anchor="mm", alpha=sa)
            draw_text(
                d,
                (66, 622),
                "DEC 25 TIMEZONE ANOMALY  //  418 LOCATIONS",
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
            "three_dates": self.render_cut1,
            "forty_eight_myth": self.render_cut2,
            "idl_shift": self.render_cut3,
            "spoiler_gap": self.render_cut4,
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

    op = ChristmasTimezoneOpening()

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
            ("01_cut1_three_dates.jpg", 9.5),
            ("02_cut2_48h_myth.jpg", 20.5),
            ("03_cut3_idl_shift.jpg", 26.5),
            ("04_cut4_spoiler_gap.jpg", 32.0),
            ("05_cut5_closing.jpg", 41.5),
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
    preset = os.environ.get("CTZ_X264_PRESET", "medium")
    crf = os.environ.get("CTZ_X264_CRF", "18")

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
