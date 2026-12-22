"""本編（全7章）共通レンダリング基盤 — christmas-timezone（地理異変探索室）。

冒頭 opening/compose.py と完全統一した Eigengrau Global Chronometer 配色・
太平洋中心 NASA Blue Marble 地図・IANA tzdb 418地点ローダー・字幕・クレジット・
ffmpeg 書き出しを提供する。`scripts/check_video_colors.py` 0 findings 準拠。
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
REPO = Path(__file__).resolve().parents[6]
W, H, FPS = 1920, 1080, 30

EARTH_TEX = REPO / "projects" / "2026" / "12" / "16" / "roads-to-the-moon" / "opening" / "assets" / "earth_bluemarble_4096.jpg"
ZONEINFO_ROOT = Path("/usr/share/zoneinfo")

# =============================================================================
# Official Color Schema — Eigengrau Global Chronometer (0 findings)
# =============================================================================
BG_DARK = (22, 22, 29)          # Eigengrau #16161D (H=240°)
PANEL_DARK = (16, 16, 21)       # 深い黒曜パネル (H=240°)
CARD_DARK = (30, 30, 38)        # 補助カード暗色 (H=240°)
BAR_BG = (42, 42, 54)           # ゲージ背景 (H=240°)
GRID_COL = (128, 128, 144)      # 経緯線・枠線 (H=240°)

ANOMALY_RED = (217, 20, 30)     # 異変の赤 #D9141E (12月25日・クリスマス)
CRIMSON_DARK = (140, 14, 21)    # 深紅帯・判子
RED_BRIGHT = (255, 86, 92)      # 赤ハイライト

DATA_BLUE = (0, 85, 255)        # 知性の青 #0055FF (12月24日・イブ)
ICE_BLUE = (122, 168, 255)      # 明るい青ハイライト

PINE_GREEN = (28, 138, 92)      # モミの木の緑 (12月26日・翌日, H=155°)
MINT_BRIGHT = (116, 224, 178)   # 明るい緑ハイライト (H=154°)

WHITE = (245, 247, 250)         # 純白 #F5F7FA
PAPER_WHITE = (244, 244, 240)   # コピー紙白 #F4F4F0
SILVER = (206, 208, 216)        # 銀文字
MUTED = (158, 160, 170)         # 補助ラベル

CREDIT_DEFAULT = (
    "時差データ: IANA Time Zone Database (2026f / zone.tab 418地点) を加工  |  "
    "地球画像: NASA Earth Observatory Blue Marble (Public Domain)  |  "
    "日付変更線は模式"
)
CREDIT_TZ_ONLY = (
    "時差データ: IANA Time Zone Database (2026f / zone.tab 418地点・zone1970.tab 312地点) を加工"
)
CREDIT_KIRIBATI = (
    "時差データ: IANA tzdb (australasia)  |  背景: Utrecht Univ. IDL History  |  "
    "地球画像: NASA Blue Marble (Public Domain)  |  日付変更線は模式"
)
CREDIT_CHATHAM = (
    "時差データ: IANA tzdb (2026f)  |  NZ政府夏時間法制案内・timeanddate (1994)  |  "
    "地球画像: NASA Blue Marble (Public Domain)"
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
_earth_cache: Image.Image | None = None
_locs_cache: list[dict] | None = None
ISO6709_RE = re.compile(r"^([+-])(\d{2})(\d{2})(\d{2})?([+-])(\d{3})(\d{2})(\d{2})?$")

IDL_1994_PTS = [
    (66.0, 191.0), (52.0, 180.0), (20.0, 180.0),
    (5.0, 180.0), (-5.0, 180.0), (-15.0, 187.5),
    (-45.0, 187.5), (-51.5, 180.0), (-60.0, 180.0),
]

IDL_1995_PTS = [
    (66.0, 191.0), (52.0, 180.0), (20.0, 180.0),
    (6.0, 180.0), (5.0, 209.5), (-11.5, 209.5),
    (-11.5, 187.5), (-45.0, 187.5), (-51.5, 180.0), (-60.0, 180.0),
]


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


def lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def ramp(t: float, t0: float, dur: float = 0.38) -> float:
    return ease((t - t0) / max(dur, 1e-6))


def pop(t: float, t0: float, dur: float = 0.28) -> float:
    if t < t0:
        return 0.0
    u = min((t - t0) / dur, 1.0)
    return 1.0 + 0.12 * math.sin(math.pi * u) if u < 1.0 else 1.0


def col_a(rgb: tuple[int, int, int], alpha: float) -> tuple[int, int, int, int]:
    return (int(rgb[0]), int(rgb[1]), int(rgb[2]), int(round(255 * clamp01(alpha))))


def text(
    d: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    s: str,
    size: int,
    fill: tuple[int, int, int] = WHITE,
    kind: str = "sans_b",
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


def dark_bg() -> Image.Image:
    """Eigengrau ベースに微細な方眼と静かな放射グラデーションを重ねた背景。"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = np.hypot((xx / W - 0.50) * 1.15, (yy / H - 0.44) * 1.15)
    glow = np.clip(1.0 - 0.30 * (rr ** 1.5), 0.72, 1.05)[..., None]
    base = np.array(BG_DARK, dtype=np.float32)[None, None, :] * glow
    im = Image.fromarray(np.clip(base, 0.0, 255.0).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for x in range(0, W, 80):
        d.line([(x, 0), (x, H)], fill=GRID_COL + (14,), width=1)
    for y in range(0, H, 80):
        d.line([(0, y), (W, y)], fill=GRID_COL + (14,), width=1)
    im.alpha_composite(ov)
    return im.convert("RGB")


def card(
    d: ImageDraw.ImageDraw,
    box: tuple[float, float, float, float],
    fill: tuple[int, int, int] = PANEL_DARK,
    outline: tuple[int, int, int] = GRID_COL,
    radius: int = 14,
    width: int = 2,
    alpha: float = 1.0,
) -> None:
    if alpha <= 0.01:
        return
    d.rounded_rectangle(
        box,
        radius=radius,
        fill=col_a(fill, 0.94 * alpha),
        outline=col_a(outline, 0.85 * alpha),
        width=width,
    )


def header(
    d: ImageDraw.ImageDraw,
    ch_num: int,
    title: str,
    subtitle: str = "",
    accent: tuple[int, int, int] = ANOMALY_RED,
) -> None:
    """各章の共通トップヘッダー（高さ 126px）。章の問いを 1 行だけ大きく出す。

    章番号は画面に出さない (番号は台本と概要欄だけ)。`ch_num` と `subtitle` は呼び出し側の互換のために
    受け取るが描かない。上端 y 0..34 はクリスマスの電飾 (decor.py) が使うので、題はその下に置く。
    """
    d.rectangle((0, 0, W, 126), fill=PANEL_DARK + (236,))
    d.line([(0, 126), (W, 126)], fill=col_a(accent, 0.75), width=2)
    text(d, (56, 80), title, 50, fill=WHITE, kind="serif_b", anchor="lm")
    text(d, (W - 56, 80), "地理異変探索室", 28, fill=SILVER, kind="serif_b", anchor="rm")


def clock_card(
    d: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    title: str,
    date_str: str,
    time_str: str,
    badge: str,
    accent: tuple[int, int, int],
    alpha: float = 1.0,
    w_c: int = 324,
    h_c: int = 114,
) -> None:
    if alpha <= 0.01:
        return
    x0, y0 = cx - w_c / 2, cy - h_c / 2
    d.rounded_rectangle(
        (x0, y0, x0 + w_c, y0 + h_c),
        radius=10,
        fill=PANEL_DARK + (int(240 * alpha),),
        outline=col_a(accent, 0.92 * alpha),
        width=2,
    )
    d.rectangle((x0 + 2, y0 + 2, x0 + 10, y0 + h_c - 2), fill=col_a(accent, alpha))
    text(d, (x0 + 22, y0 + 14), title, 21, fill=SILVER, kind="sans_b", alpha=alpha)
    text(d, (x0 + w_c - 16, y0 + 15), badge, 18, fill=accent, kind="sans_b", anchor="ra", alpha=alpha)
    text(d, (x0 + 22, y0 + 50), f"{date_str}  {time_str}", 32, fill=WHITE, kind="sans_xb", alpha=alpha)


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
    pa = int(round(165 * alpha * (1.0 - p)))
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
    return lon % 360.0


def load_zone_locations() -> list[dict]:
    global _locs_cache
    if _locs_cache is not None:
        return _locs_cache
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
    _locs_cache = locs
    return locs


def load_pacific_earth_dark() -> Image.Image:
    global _earth_cache
    if _earth_cache is not None:
        return _earth_cache
    raw = Image.open(EARTH_TEX).convert("RGB")
    arr = np.asarray(raw, dtype=np.float32) / 255.0
    arr = np.roll(arr, arr.shape[1] // 2, axis=1)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    land_score = np.clip((lum - 0.10) * 3.8 + (r + g - 1.55 * b) * 1.4, 0.0, 1.0)
    ocean = np.array([20.0, 20.0, 27.0], dtype=np.float32)
    land = np.array([58.0, 58, 68.0], dtype=np.float32)
    relief = np.clip(lum, 0.0, 1.0)[..., None] * np.array([22.0, 22.0, 26.0], dtype=np.float32)
    out = ocean[None, None, :] * (1.0 - land_score[..., None]) + (land[None, None, :] + relief) * land_score[..., None]
    _earth_cache = Image.fromarray(np.clip(out, 0.0, 255.0).astype(np.uint8))
    return _earth_cache


class WorldView:
    """太平洋中心（lon360 ∈ [0, 360)）の正距円筒投影ビュー（任意サイズ対応）。"""

    def __init__(
        self,
        earth_360: Image.Image,
        lon0: float,
        lon1: float,
        lat_max: float,
        lat_min: float,
        out_w: int = W,
        out_h: int = H,
    ):
        self.lon0 = lon0
        self.lon1 = lon1
        self.lat_max = lat_max
        self.lat_min = lat_min
        self.out_w = out_w
        self.out_h = out_h
        ew, eh = earth_360.size
        tiled = Image.new("RGB", (ew * 2, eh))
        tiled.paste(earth_360, (0, 0))
        tiled.paste(earth_360, (ew, 0))
        x0 = (lon0 / 360.0) * ew
        x1 = (lon1 / 360.0) * ew
        y0 = ((90.0 - lat_max) / 180.0) * eh
        y1 = ((90.0 - lat_min) / 180.0) * eh
        crop = tiled.crop((x0, y0, x1, y1)).resize((out_w, out_h), Image.LANCZOS)
        arr = np.asarray(crop, dtype=np.float32)
        yy, xx = np.mgrid[0:out_h, 0:out_w].astype(np.float32)
        rr = np.hypot((xx / out_w - 0.50) * 1.15, (yy / out_h - 0.50) * 1.15)
        vig = np.clip(1.0 - 0.30 * (rr ** 1.6), 0.62, 1.0)[..., None]
        self.base = Image.fromarray(np.clip(arr * vig, 0.0, 255.0).astype(np.uint8))

    def xy(self, lat: float, lon_deg: float, ox: float = 0.0, oy: float = 0.0) -> tuple[float, float]:
        l360 = lon360(lon_deg)
        if l360 < self.lon0:
            l360 += 360.0
        x = ox + (l360 - self.lon0) / (self.lon1 - self.lon0) * self.out_w
        y = oy + (self.lat_max - lat) / (self.lat_max - self.lat_min) * self.out_h
        return x, y

    def draw_grid(self, im: Image.Image, step_lon: float = 15.0, step_lat: float = 15.0) -> Image.Image:
        out = im.convert("RGBA")
        ov = Image.new("RGBA", (self.out_w, self.out_h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        lon_v = math.ceil(self.lon0 / step_lon) * step_lon
        while lon_v <= self.lon1:
            x = (lon_v - self.lon0) / (self.lon1 - self.lon0) * self.out_w
            d.line([(x, 0), (x, self.out_h)], fill=GRID_COL + (30,), width=1)
            lon_v += step_lon
        lat_v = math.ceil(self.lat_min / step_lat) * step_lat
        while lat_v <= self.lat_max:
            y = (self.lat_max - lat_v) / (self.lat_max - self.lat_min) * self.out_h
            alpha = 52 if abs(lat_v) < 1e-6 else 28
            d.line([(0, y), (self.out_w, y)], fill=GRID_COL + (alpha,), width=1)
            lat_v += step_lat
        out.alpha_composite(ov)
        return out.convert("RGB")


def add_left_scrim(im: Image.Image, width: int = 760, max_alpha: float = 0.88, solid_width: int = 420) -> Image.Image:
    w, _ = im.size
    arr = np.asarray(im, dtype=np.float32)
    xs = np.arange(w, dtype=np.float32)
    span = max(float(width - solid_width), 1.0)
    t_fade = np.clip((width - xs) / span, 0.0, 1.0)
    a = (t_fade * t_fade * (3.0 - 2.0 * t_fade)) * max_alpha
    bg = np.array(BG_DARK, dtype=np.float32)[None, None, :]
    out = arr * (1.0 - a[None, :, None]) + bg * a[None, :, None]
    return Image.fromarray(np.clip(out, 0.0, 255.0).astype(np.uint8))


class Chapter:
    """章ごとの音声・タイミング管理。"""

    def __init__(self, num: int, out_dir: Path | None = None) -> None:
        self.num = num
        self.dir = Path(out_dir) if out_dir else HERE / "out" / f"ch{num:02d}"
        meta = json.loads((self.dir / "lines.json").read_text(encoding="utf-8"))
        self.total = float(meta["total"])
        self.lines: list[dict] = meta["lines"]
        self.voice_wav = self.dir / "voice.wav"

    def at(self, idx: int, kana_prefix: str | None = None) -> float:
        """語りの idx 行目 (0 始まり) の始まりの秒。kana_prefix を渡すと、その読みで始まるアクセント句の秒。

        行が無い、または目印の読みが見つからないときは落とす。黙って行頭に合わせると、語りを直したあとで
        場面が気づかれないままずれる (VOICEVOX の版が変わって句の切れ目が動いたときも同じ)。
        """
        if not 0 <= idx < len(self.lines):
            raise IndexError(f"ch{self.num:02d}: line {idx} does not exist ({len(self.lines)} lines)")
        l = self.lines[idx]
        if kana_prefix is None:
            return float(l["start"])
        for k, dt in l.get("phrases", []):
            if k.startswith(kana_prefix):
                return float(l["start"]) + float(dt)
        raise KeyError(f"ch{self.num:02d}: line {idx} has no phrase starting with {kana_prefix!r}: "
                       f"{[k for k, _ in l.get('phrases', [])]}")

    def end(self, idx: int) -> float:
        idx = max(0, min(idx, len(self.lines) - 1))
        l = self.lines[idx]
        return float(l["start"]) + float(l["dur"])


def _wrap_subtitle(s: str, f: ImageFont.FreeTypeFont, max_w: float) -> list[str]:
    """字幕を 1 行に収まらなければ 2 行に分ける。切れ目は読点や句点の直後で、中央にいちばん近い所。"""
    if f.getlength(s) <= max_w:
        return [s]
    cuts = [i + 1 for i, c in enumerate(s[:-1]) if c in "、。，,）」"]
    cuts = [i for i in cuts if f.getlength(s[:i]) <= max_w and f.getlength(s[i:]) <= max_w]
    if not cuts:
        cuts = [i for i in range(1, len(s)) if f.getlength(s[:i]) <= max_w and f.getlength(s[i:]) <= max_w]
    if not cuts:
        return [s]
    i = min(cuts, key=lambda k: abs(f.getlength(s[:k]) - f.getlength(s[k:])))
    return [s[:i], s[i:]]


def subtitles(d: ImageDraw.ImageDraw, t: float, ch: Chapter) -> None:
    """画面下部の字幕ピル。40px 固定で、長い行は縮めずに 2 行へ折り返す。"""
    size = 40
    f = get_font("sans_b", size)
    for l in ch.lines:
        if l["start"] - 0.04 <= t <= l["start"] + l["dur"] + 0.22:
            rows = _wrap_subtitle(l["text"], f, W - 160)
            tw = max(f.getlength(r) for r in rows)
            pitch = size + 10
            y1_p = 1036
            y0_p = y1_p - pitch * len(rows) - 18
            d.rounded_rectangle(
                (W / 2 - tw / 2 - 28, y0_p, W / 2 + tw / 2 + 28, y1_p),
                radius=12,
                fill=PANEL_DARK + (228,),
                outline=(112, 114, 128, 175),
                width=1,
            )
            for k, r in enumerate(rows):
                text(d, (W / 2, y0_p + 9 + pitch * k + pitch / 2), r, size, fill=WHITE, kind="sans_b", anchor="mm", stroke=4)
            break


def credit_bar(d: ImageDraw.ImageDraw, credit: str = CREDIT_DEFAULT) -> None:
    """画面最下部の 36px クレジット帯（VOICEVOX クレジットは含めない）。"""
    d.rectangle((0, H - 36, W, H), fill=PANEL_DARK + (255,))
    d.line([(0, H - 36), (W, H - 36)], fill=col_a(ANOMALY_RED, 0.65), width=1)
    size = 20
    while size > 15 and get_font("sans_b", size).getlength(credit) > W - 60:
        size -= 1
    text(d, (W / 2, H - 18), credit, size, fill=SILVER, kind="sans_b", anchor="mm")


def contact_sheet(frame_fn, ch: Chapter, out_path: Path, step: float = 12.0) -> Path:
    ts = np.arange(1.0, ch.total, step)
    cols = 4
    rows = max(1, math.ceil(len(ts) / cols))
    sheet = Image.new("RGB", (cols * 480, rows * 270), BG_DARK)
    for k, t_s in enumerate(ts):
        fr = frame_fn(float(t_s)).resize((480, 270), Image.LANCZOS)
        sheet.paste(fr, ((k % cols) * 480, (k // cols) * 270))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, quality=88)
    return out_path


def save_keyframes(frame_fn, ch: Chapter, out_dir: Path, ratios: list[float] | None = None) -> list[Path]:
    ratios = ratios or [0.20, 0.55, 0.85]
    out_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []
    for idx, r in enumerate(ratios, 1):
        t_s = max(0.5, min(ch.total - 0.5, ch.total * r))
        p = out_dir / f"kf{idx}_{t_s:05.1f}s.jpg"
        frame_fn(t_s).save(p, quality=90)
        saved.append(p)
    return saved


def render_chapter(frame_fn, ch: Chapter, out_mp4: Path) -> Path:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = find_ffmpeg()
    n_frames = int(round(ch.total * FPS))
    preset = os.environ.get("CTZ_X264_PRESET", "medium")
    crf = os.environ.get("CTZ_X264_CRF", "18")

    cmd = [
        ffmpeg, "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(ch.voice_wav),
        "-c:v", "libx264", "-preset", preset, "-crf", crf, "-pix_fmt", "yuv420p",
        "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest", str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    for i in range(n_frames):
        im = frame_fn(i / float(FPS))
        if im.mode != "RGB":
            im = im.convert("RGB")
        proc.stdin.write(im.tobytes())
    proc.stdin.close()
    proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed with exit code {proc.returncode}")
    return out_mp4
