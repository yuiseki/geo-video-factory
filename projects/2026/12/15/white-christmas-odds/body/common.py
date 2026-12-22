"""本編（ch01..ch10）の共通描画ライブラリ — 地理異変探索室「white-christmas-odds」（聖夜エディション）

- 1920x1080, 30fps, H.264 (yuv420p, +faststart) + MP3 stereo 48kHz 192kbps
- 配色: 固有灰 Eigengrau (#16161D) 基調 × 柊の深緑(Pine/Holly) × 異変の紅(Crimson) × 銀霜(Frost Silver)。
  AIマスタード（H 32–52°）・AIネイビー（H 195–240°暗色）完全禁止。
- クレジットバー (y=1050..1080): データ・地図の出典のみ記載（VOICEVOXは概要欄のみ）。
- すべてのフレームは RGB 画像 + ImageDraw.Draw(im, "RGBA") で高速かつ正確に合成する。
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

BODY = Path(__file__).resolve().parent
PROJ = BODY.parent

W, H, FPS = 1920, 1080, 30

# ---------------------------------------------------------------- Colors (1色 = 1意味, Eigengrau × 聖夜パレット)
DARK = (22, 22, 29)          # #16161D 固有灰 Eigengrau (H=240.0°)
DARK_TOP = (30, 30, 38)      # 固有灰ベース（上端）
DARK_BOT = (16, 16, 21)
CARD = (30, 30, 38)          # 固有灰カード地
CARD_DARK = (20, 20, 26)
GRID = (56, 56, 68)
BAR_BG = (42, 42, 52)

# クリスマス・聖夜アクセント（すべて AIマスタード / AIネイビー 判定外の純粋な深緑・深紅・銀霜）
PINE_DARK = (18, 42, 33)     # 深いモミの木グリーン (H≈157°)
PINE = (28, 102, 74)         # 北欧パイングリーン (H≈157°)
HOLLY = (46, 152, 106)       # 柊の葉グリーン (H≈154°)
CRIMSON_BG = (52, 18, 24)    # ベルベット深紅 (H≈349°)
CRIMSON_DARK = (122, 18, 28) # 深いクリスマスレッド (H≈354°)
SILVER = (214, 222, 232)     # 銀霜・プラチナシルバー (低彩度)
GARLAND_WIRE = (64, 76, 70)  # イルミネーション細線

WHITE = (245, 247, 250)      # 雪 / 定義B（地面が白い） / 主文字
PAPER = (244, 244, 240)      # Crisp Paper 対比アクセント
CYAN = (120, 220, 255)       # 定義A（雪が降った） / 寒気 / 札幌
BLUE = (56, 132, 255)        # イギリス気象庁 / 定義C（イブの夜）
ICE = (130, 178, 255)        # 補助アクセント
RED = (217, 20, 30)          # 異変 / 柊の実 / ゼロ回 / 福岡・広島逆転 / 65年実測線
RED_DARK = (138, 16, 24)
CORAL = (255, 102, 85)       # 急落 / 暖気 / 自動化の罠強調
PINK = (255, 120, 170)       # 人口 / 1kmメッシュ人口 / イルミネーション彩り
GREEN = (72, 210, 155)       # 歴史 / 1752年暦変更 / 柊ハイライト
PALE = (206, 212, 220)       # 補助ラベル
MUTED = (142, 148, 156)      # 目盛り・注記
BLACK = (0, 0, 0)

# 画面下 30px クレジット（データ・地図のみ。VOICEVOXは概要欄へ記載）
CREDIT_JMA = "気象データ: 気象庁「過去の気象データ検索」158地点(1991–2025年)・47県庁所在地(1961–2025年)を加工"
CREDIT_MAP = "地図: 国土地理院(地理院タイル)・日本行政界データを加工"
CREDIT_POP = "人口: 令和2年国勢調査 1kmメッシュ(総務省統計局)を加工"
CREDIT_UK = "海外資料: UK Met Office「White Christmas」"
CREDIT_LOC = "資料: 米国議会図書館(National Recording Registry)"
CREDIT_JMA_DOC = "資料: 気象庁 予報用語・気候変動監視レポート2023・目視観測通報の自動化について"
CREDIT_FUKUSHIMA = "資料: 福島地方気象台「災害時気象資料 平成22年12月24日〜26日の大雪」"
CREDIT_TOKYO = "資料: 気象庁東京管区「南岸低気圧による大雪の仕組みと予報の難しさ」"

# 実測座標 (lat, lon)
CITIES: dict[str, tuple[float, float]] = {
    "札幌": (43.062, 141.354),
    "旭川": (43.771, 142.365),
    "岩見沢": (43.196, 141.776),
    "倶知安": (42.902, 140.758),
    "留萌": (43.941, 141.637),
    "帯広": (42.924, 143.196),
    "釧路": (42.985, 144.382),
    "苫小牧": (42.636, 141.605),
    "浦河": (42.168, 142.768),
    "青森": (40.822, 140.747),
    "八戸": (40.512, 141.488),
    "秋田": (39.720, 140.103),
    "盛岡": (39.702, 141.154),
    "宮古": (39.641, 141.957),
    "大船渡": (39.082, 141.708),
    "酒田": (38.914, 139.836),
    "山形": (38.255, 140.340),
    "仙台": (38.268, 140.869),
    "石巻": (38.434, 141.303),
    "福島": (37.761, 140.475),
    "会津若松": (37.495, 139.930),
    "小名浜": (36.947, 140.903),
    "新潟": (37.916, 139.036),
    "高田": (37.110, 138.245),
    "長野": (36.648, 138.194),
    "富山": (36.696, 137.214),
    "金沢": (36.561, 136.656),
    "福井": (36.064, 136.219),
    "水戸": (36.366, 140.471),
    "熊谷": (36.147, 139.389),
    "千葉": (35.607, 140.106),
    "東京": (35.689, 139.692),
    "横浜": (35.444, 139.638),
    "静岡": (34.976, 138.383),
    "名古屋": (35.181, 136.906),
    "彦根": (35.274, 136.259),
    "大阪": (34.694, 135.502),
    "広島": (34.385, 132.455),
    "下関": (33.958, 130.941),
    "高知": (33.560, 133.531),
    "福岡": (33.590, 130.402),
    "佐賀": (33.264, 130.301),
    "長崎": (32.750, 129.878),
    "熊本": (32.803, 130.708),
    "宮崎": (31.908, 131.420),
    "鹿児島": (31.597, 130.557),
    "那覇": (26.212, 127.681),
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

# ---------------------------------------------------------------- Fonts (Linux & macOS 両対応)
_FONT_CANDIDATES = {
    "sans_b": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", 0),
        ("/System/Library/Fonts/Hiragino Sans GB.ttc", 1),
    ],
    "sans_r": [
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc", 0),
    ],
    "serif_b": [
        ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc", 2),
    ],
    "serif_r": [
        ("/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc", 0),
        ("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc", 0),
    ],
}
_FONT_PATHS: dict[str, tuple[str, int]] = {}
_FONTS: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def _resolve_font_path(kind: str) -> tuple[str, int]:
    if kind not in _FONT_PATHS:
        for p, idx in _FONT_CANDIDATES[kind]:
            if Path(p).exists():
                _FONT_PATHS[kind] = (p, idx)
                break
        else:
            raise FileNotFoundError(f"Japanese font not found for {kind}")
    return _FONT_PATHS[kind]


def font(size: int, kind: str = "sans_b") -> ImageFont.FreeTypeFont:
    k = (kind, max(10, int(size)))
    if k not in _FONTS:
        fpath, idx = _resolve_font_path(kind)
        _FONTS[k] = ImageFont.truetype(fpath, k[1], index=idx)
    return _FONTS[k]


def find_work_dir() -> Path:
    env = os.environ.get("WCO_WORK_DIR")
    if env and Path(env).is_dir():
        return Path(env)
    for cand in [
        BODY / "assets",
        PROJ / "opening" / "assets",
        Path("/working_dir/c_3974d5431e2ff123/work"),
    ]:
        if (cand / "japan.topojson").exists():
            return cand
    raise FileNotFoundError("Map asset directory (japan.topojson / GSI tiles) not found")


def find_cc0_dir() -> Path | None:
    env = os.environ.get("WCO_CC0_DIR")
    if env and Path(env).is_dir():
        return Path(env)
    for cand in [
        BODY / "assets" / "cc0_photos",
        PROJ / "body" / "assets" / "cc0_photos",
        Path("/working_dir/c_3974d5431e2ff123/work/cc0_photos"),
    ]:
        if cand.is_dir():
            return cand
    return None


_CC0_RAW_CACHE: dict[str, Image.Image] = {}


def cool_grade_photo(
    im: Image.Image,
    *,
    warm_suppress: float = 1.0,
    navy_guard: bool = True,
    brightness: float = 1.0,
    contrast: float = 1.04,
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
    contrast: float = 1.04,
) -> Image.Image | None:
    """CC0写真を銀霜トーン補正し、指定サイズへカバークロップ＆ズームして返す。"""
    cdir = find_cc0_dir()
    if cdir is None:
        return None
    p = cdir / filename
    if not p.exists():
        return None
    cache_key = f"{filename}:{brightness:.2f}:{contrast:.2f}"
    if cache_key not in _CC0_RAW_CACHE:
        raw = Image.open(p).convert("RGB")
        _CC0_RAW_CACHE[cache_key] = cool_grade_photo(raw, brightness=brightness, contrast=contrast)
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


def blend_photo_layer(
    base: Image.Image,
    photo: Image.Image | None,
    alpha: float | np.ndarray,
) -> Image.Image:
    """base RGB画像へ photo をスカラーまたは2Dマスク alpha [0..1] で滑らかに合成する。"""
    if photo is None:
        return base
    b_arr = np.asarray(base, dtype=np.float32)
    p_arr = np.asarray(photo, dtype=np.float32)
    if isinstance(alpha, np.ndarray):
        a = alpha[..., None] if alpha.ndim == 2 else alpha
    else:
        if alpha <= 0.005:
            return base
        a = float(clamp01(alpha))
    out = b_arr * (1.0 - a) + p_arr * a
    return Image.fromarray(np.clip(out, 0.0, 255.0).astype(np.uint8))


def find_ffmpeg() -> str:
    for cand in [shutil.which("ffmpeg"), "/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg", "/usr/bin/ffmpeg"]:
        if cand and Path(cand).exists():
            return cand
    raise FileNotFoundError("ffmpeg not found")


# ---------------------------------------------------------------- Easing & Math
def clamp01(u: float) -> float:
    return 0.0 if u <= 0.0 else (1.0 if u >= 1.0 else u)


def ease(u: float) -> float:
    u = clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def ease_out(u: float) -> float:
    u = clamp01(u)
    return 1.0 - (1.0 - u) ** 3


def ramp(t: float, t0: float, dur: float = 0.40) -> float:
    return ease((t - t0) / max(dur, 1e-6))


def lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def col_a(rgb: tuple[int, int, int], alpha: float) -> tuple[int, int, int, int]:
    return (int(rgb[0]), int(rgb[1]), int(rgb[2]), int(round(255 * clamp01(alpha))))


# ---------------------------------------------------------------- Chapter Timing
class Chapter:
    """body/out/chNN/lines.json と voice.wav/mp3 を読み込む。"""

    def __init__(self, n: int):
        self.n = n
        self.dir = BODY / "out" / f"ch{n:02d}"
        wav_p = self.dir / "voice.wav"
        mp3_p = self.dir / "voice.mp3"
        self.voice = wav_p if wav_p.exists() else mp3_p
        raw = json.loads((self.dir / "lines.json").read_text(encoding="utf-8"))
        self.lines = raw["lines"]
        self.total = float(raw["total"])
        if wav_p.exists():
            with wave.open(str(wav_p), "rb") as w:
                self.total = w.getnframes() / float(w.getframerate())
        self.phrases = [
            [(re.sub(r"['_]", "", k), float(t)) for k, t in l.get("phrases", [])]
            for l in self.lines
        ]

    def at(self, i: int, kana: str | None = None) -> float:
        l = self.lines[i]
        if kana is None:
            return float(l["start"])
        for k, t in self.phrases[i]:
            if k.startswith(kana):
                return float(l["start"]) + t
        return float(l["start"])

    def end(self, i: int) -> float:
        l = self.lines[i]
        return float(l["start"]) + float(l["dur"])


# ---------------------------------------------------------------- Christmas Motifs (Nordic Editorial Style)
def draw_snowflake(
    d: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r: float,
    color: tuple[int, int, int] = WHITE,
    alpha: float = 1.0,
    angle: float = 0.0,
    width: int = 2,
) -> None:
    """幾何学的で端正な6角の雪の結晶。"""
    if alpha <= 0.01 or r <= 1.0:
        return
    col = col_a(color, alpha)
    bw = max(1, int(width * 0.65))
    for k in range(6):
        a = angle + k * math.pi / 3.0
        ca, sa = math.cos(a), math.sin(a)
        d.line([(cx, cy), (cx + ca * r, cy + sa * r)], fill=col, width=width)
        if r >= 9.0:
            for frac in (0.55, 0.80):
                bx, by = cx + ca * r * frac, cy + sa * r * frac
                blen = r * (0.28 if frac < 0.7 else 0.18)
                for side in (-0.62, 0.62):
                    d.line([(bx, by), (bx + math.cos(a + side) * blen, by + math.sin(a + side) * blen)], fill=col, width=bw)


def draw_holly(
    d: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    scale: float = 1.0,
    alpha: float = 1.0,
) -> None:
    """端正な北欧幾何スタイルの柊（ひいらぎ）の葉と赤い実（3粒）。"""
    if alpha <= 0.01:
        return
    s = scale
    # 左右の柊の葉（深緑＋明るい葉脈）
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
    # 中央の赤い実 3粒
    br = max(2.2, 3.8 * s)
    for ox, oy in [(-3.6 * s, 2.5 * s), (3.6 * s, 2.5 * s), (0.0, -2.8 * s)]:
        bx, by = cx + ox, cy + oy
        d.ellipse((bx - br, by - br, bx + br, by + br), fill=col_a(RED, alpha), outline=col_a(CRIMSON_DARK, alpha))
        hr = max(0.8, br * 0.30)
        d.ellipse((bx - br * 0.45, by - br * 0.45, bx - br * 0.45 + hr * 2, by - br * 0.45 + hr * 2), fill=col_a(WHITE, 0.75 * alpha))


def draw_star4(
    d: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r: float,
    color: tuple[int, int, int] = WHITE,
    alpha: float = 1.0,
) -> None:
    """銀白の4光芒スター（クリスマス・スター）。"""
    if alpha <= 0.01 or r <= 1.0:
        return
    ri = r * 0.24
    pts = []
    for i in range(8):
        ang = i * math.pi / 4.0
        rad = r if i % 2 == 0 else ri
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    d.polygon(pts, fill=col_a(color, alpha))


def draw_nordic_tree(
    d: ImageDraw.ImageDraw,
    cx: float,
    base_y: float,
    height: float,
    alpha: float = 1.0,
    ornaments: bool = True,
) -> None:
    """北欧ミニマルなモミの木シルエット（雪の縁取り＋紅・氷青・桃・銀のオーナメント、金/黄なし）。"""
    if alpha <= 0.01:
        return
    # 幹
    tw = height * 0.08
    th = height * 0.14
    d.rectangle((cx - tw / 2, base_y - th, cx + tw / 2, base_y), fill=col_a(CRIMSON_BG, 0.9 * alpha))
    # 3段のモミの葉
    tiers = [
        (0.12, 0.50, 0.48, PINE_DARK, PINE),
        (0.36, 0.72, 0.38, PINE, HOLLY),
        (0.60, 0.96, 0.26, PINE, GREEN),
    ]
    for b_frac, t_frac, w_frac, fcol, ocol in tiers:
        y_bot = base_y - height * b_frac
        y_top = base_y - height * t_frac
        hw = height * w_frac
        tri = [(cx, y_top), (cx - hw, y_bot), (cx + hw, y_bot)]
        d.polygon(tri, fill=col_a(fcol, 0.92 * alpha), outline=col_a(ocol, 0.85 * alpha))
        # 上縁にうっすら雪の縁取り
        d.line([(cx - hw * 0.55, lerp(y_top, y_bot, 0.55)), (cx, y_top), (cx + hw * 0.55, lerp(y_top, y_bot, 0.55))], fill=col_a(WHITE, 0.55 * alpha), width=2)
    # 頂点の銀星
    top_y = base_y - height * 0.99
    draw_star4(d, cx, top_y, height * 0.085, color=SILVER, alpha=0.55 * alpha)
    draw_star4(d, cx, top_y, height * 0.055, color=WHITE, alpha=alpha)
    if ornaments:
        baubles = [
            (-0.18, 0.24, RED), (0.16, 0.28, CYAN), (0.00, 0.34, WHITE),
            (-0.14, 0.46, PINK), (0.12, 0.50, RED), (-0.06, 0.64, CYAN), (0.08, 0.72, WHITE),
        ]
        br = max(3.0, height * 0.022)
        for ox, oy, bcol in baubles:
            bx = cx + ox * height
            by = base_y - oy * height
            d.ellipse((bx - br * 1.8, by - br * 1.8, bx + br * 1.8, by + br * 1.8), fill=col_a(bcol, 0.22 * alpha))
            d.ellipse((bx - br, by - br, bx + br, by + br), fill=col_a(bcol, 0.92 * alpha))


# ---------------------------------------------------------------- Drawing Primitives & Christmas Atmosphere
_DARK_BG_CACHE: Image.Image | None = None

# 決定的シードの雪片（34粒：2レイヤー）と上端フェアリーライト（26球）
_SNOW_FLAKES = [
    (
        (k * 197 + 53) % W,
        (k * 131 + 29) % H,
        1.6 + (k % 4) * 0.75,
        18.0 + (k % 5) * 9.5,
        0.5 + (k % 7) * 0.22,
        k % 6 == 0,  # 6個に1個はミニ結晶
    )
    for k in range(34)
]

_FAIRY_COLORS = [WHITE, RED, GREEN, CYAN, PINK, SILVER]
_FAIRY_LIGHTS = [
    (
        int(36 + i * (W - 72) / 25.0),
        int(9 + 9 * abs(math.sin(i * math.pi / 4.2))),
        _FAIRY_COLORS[i % len(_FAIRY_COLORS)],
        1.2 + (i % 5) * 0.35,
        i * 0.95,
    )
    for i in range(26)
]


def dark_bg() -> Image.Image:
    """固有灰 Eigengrau にモミの深緑・柊の深紅・銀霜ボケを重ねた聖夜背景 (RGB)。"""
    global _DARK_BG_CACHE
    if _DARK_BG_CACHE is None:
        g = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        top = np.array(DARK_TOP, dtype=np.float32)
        bot = np.array(DARK_BOT, dtype=np.float32)
        arr = (top * (1.0 - g) + bot * g)[:, None, :].repeat(W, axis=1)

        # 左上: モミの深緑アンビエント / 右上: ベルベット深紅アンビエント / 下央: ほのかな森の深緑
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx, ny = xx / W, yy / H
        glow_pine_tl = np.exp(-(((nx - 0.08) / 0.38) ** 2 + ((ny - 0.06) / 0.42) ** 2))
        glow_red_tr = np.exp(-(((nx - 0.92) / 0.36) ** 2 + ((ny - 0.08) / 0.40) ** 2))
        glow_pine_bc = np.exp(-(((nx - 0.50) / 0.55) ** 2 + ((ny - 0.96) / 0.32) ** 2))

        arr += glow_pine_tl[..., None] * np.array([4.0, 26.0, 16.0], dtype=np.float32)
        arr += glow_red_tr[..., None] * np.array([30.0, 4.0, 9.0], dtype=np.float32)
        arr += glow_pine_bc[..., None] * np.array([2.0, 14.0, 9.0], dtype=np.float32)

        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

        # CC0 クリスマスライト玉ボケ写真を極薄ベールとして合成（周辺やや濃く、中央データ域は控えめ）
        bokeh_photo = load_cc0_photo("cc0_bokeh.jpg", (W, H), blur=3.5, brightness=0.88, contrast=1.06)
        if bokeh_photo is not None:
            dist_c = np.hypot((nx - 0.5) * 1.4, (ny - 0.52) * 1.35)
            top_lift = np.exp(-((ny / 0.24) ** 2))
            veil_a = np.clip(0.06 + 0.13 * np.clip(dist_c, 0.0, 1.0) + 0.08 * top_lift, 0.0, 0.22).astype(np.float32)
            im = blend_photo_layer(im, bokeh_photo, veil_a)

        # 柔らかいイルミネーションボケ層（上辺・四隅にのみ控えめに配置）
        bokeh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bokeh, "RGBA")
        orbs = [
            (110, 48, 42, HOLLY, 0.24),
            (290, 24, 28, WHITE, 0.16),
            (520, 32, 34, RED, 0.16),
            (840, 22, 26, CYAN, 0.15),
            (1180, 28, 30, HOLLY, 0.18),
            (1480, 24, 32, PINK, 0.16),
            (1760, 46, 46, RED, 0.24),
            (1860, 140, 34, WHITE, 0.12),
            (54, 180, 32, CYAN, 0.11),
            (70, 960, 48, PINE, 0.22),
            (1850, 960, 48, CRIMSON_DARK, 0.20),
        ]
        for ox, oy, rad, ocol, oa in orbs:
            bd.ellipse((ox - rad, oy - rad, ox + rad, oy + rad), fill=col_a(ocol, oa))
        bokeh = bokeh.filter(ImageFilter.GaussianBlur(16))
        im = Image.alpha_composite(im.convert("RGBA"), bokeh).convert("RGB")

        dr = ImageDraw.Draw(im, "RGBA")
        # 地理異変探索室の経緯度グリッド線（極薄）
        for x in range(160, W, 160):
            dr.line([(x, 0), (x, H)], fill=(156, 168, 164, 14), width=1)
        for y in range(120, H, 120):
            dr.line([(0, y), (W, y)], fill=(156, 168, 164, 14), width=1)

        # 四隅の控えめな雪結晶透かし
        draw_snowflake(dr, 36, 986, 56, color=SILVER, alpha=0.08, angle=0.25, width=2)
        draw_snowflake(dr, W - 36, 986, 56, color=SILVER, alpha=0.08, angle=-0.25, width=2)
        draw_snowflake(dr, W - 44, 152, 42, color=WHITE, alpha=0.06, angle=0.5, width=2)

        # 最上端の聖夜リボン帯 (y=0..4: 紅×柊緑×銀霜)
        seg = 120
        for sx in range(0, W, seg):
            col_seg = RED if (sx // seg) % 2 == 0 else HOLLY
            dr.rectangle((sx, 0, min(sx + seg, W), 4), fill=col_a(col_seg, 0.85))
        dr.line([(0, 4), (W, 4)], fill=col_a(SILVER, 0.35), width=1)

        _DARK_BG_CACHE = im
    return _DARK_BG_CACHE.copy()


def christmas_overlay(d: ImageDraw.ImageDraw, t: float) -> None:
    """全章共通の聖夜ライブ演出：上端の繊細なイルミネーションと静かに舞う粉雪（文字を邪魔しない低透過）。"""
    # 1) 上端のフェアリーライト（y=5..24, ヘッダー y=42 より完全に上）
    wire_pts = [(lx, ly - 2) for lx, ly, _, _, _ in _FAIRY_LIGHTS]
    d.line([(0, 6)] + wire_pts + [(W, 6)], fill=col_a(GARLAND_WIRE, 0.65), width=1)
    for lx, ly, lcol, freq, phase in _FAIRY_LIGHTS:
        tw = 0.58 + 0.42 * math.sin(t * freq + phase)
        # 柔らかな光輪
        d.ellipse((lx - 9, ly - 9, lx + 9, ly + 9), fill=col_a(lcol, 0.16 * tw))
        d.ellipse((lx - 5, ly - 5, lx + 5, ly + 5), fill=col_a(lcol, 0.34 * tw))
        # 球体の芯
        d.ellipse((lx - 2.6, ly - 2.6, lx + 2.6, ly + 2.6), fill=col_a(lcol, 0.92 * tw))
        d.ellipse((lx - 1.1, ly - 1.1, lx + 1.1, ly + 1.1), fill=col_a(WHITE, 0.85 * tw))

    # 2) 静かに舞う粉雪（画面端をやや濃く、中央の可読ゾーンは極控えめに）
    for fx0, fy0, rad, spd, freq, is_crystal in _SNOW_FLAKES:
        fx = (fx0 + math.sin(t * freq + fy0 * 0.015) * 24.0) % W
        fy = (fy0 + t * spd) % (H - 36)
        # 中央の情報領域は控えめに透過
        edge_boost = 1.0 if (fx < 110 or fx > W - 110 or fy < 140) else 0.55
        if is_crystal:
            draw_snowflake(d, fx, fy, rad * 2.4, color=WHITE, alpha=0.28 * edge_boost, angle=t * 0.35 + freq, width=1)
        else:
            d.ellipse((fx - rad, fy - rad, fx + rad, fy + rad), fill=col_a(WHITE, 0.34 * edge_boost))


def text(
    d: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    s: str,
    size: int,
    fill: tuple[int, int, int] = WHITE,
    anchor: str = "la",
    kind: str = "sans_b",
    alpha: float = 1.0,
    stroke: int = 0,
) -> None:
    if alpha <= 0.01:
        return
    a = clamp01(alpha)
    f = font(size, kind)
    d.text(
        xy,
        s,
        font=f,
        fill=col_a(fill, a),
        anchor=anchor,
        stroke_width=stroke,
        stroke_fill=(0, 0, 0, int(225 * a)) if stroke else None,
    )


def card(
    d: ImageDraw.ImageDraw,
    box: tuple[float, float, float, float],
    alpha: float = 1.0,
    fill: tuple[int, int, int] = CARD,
    outline: tuple[int, int, int] = GRID,
    radius: int = 16,
    width: int = 2,
) -> None:
    if alpha <= 0.01:
        return
    x0, y0, x1, y1 = box
    d.rounded_rectangle(
        box,
        radius=radius,
        fill=col_a(fill, 0.92 * alpha),
        outline=col_a(outline, alpha),
        width=width,
    )
    # 繊細な銀霜のハイライト上辺（フロストガラス感）
    if x1 - x0 > 60:
        d.line([(x0 + radius, y0 + 2), (x1 - radius, y0 + 2)], fill=col_a(SILVER, 0.16 * alpha), width=1)


def header(
    d: ImageDraw.ImageDraw,
    title: str,
    subtitle: str = "",
    accent: tuple[int, int, int] = RED,
    alpha: float = 1.0,
) -> None:
    """画面左上の統一タイトル帯（章番号なし・聖夜デュアルアクセント＋雪結晶印）。"""
    if alpha <= 0.01:
        return
    y_bot = 114 if subtitle else 98
    # 主アクセント帯＋柊グリーンの細い添え線（クリスマス調）
    companion = HOLLY if accent != GREEN else RED
    d.rectangle((54, 44, 62, y_bot), fill=col_a(accent, alpha))
    d.rectangle((65, 44, 68, y_bot), fill=col_a(companion, 0.85 * alpha))
    # 帯の上端に小さな雪の結晶
    draw_snowflake(d, 59, 34, 7.5, color=SILVER, alpha=0.85 * alpha, angle=0.52, width=1)
    text(d, (84, 42), title, 42, fill=WHITE, kind="serif_b", alpha=alpha, stroke=3)
    if subtitle:
        text(d, (86, 96), subtitle, 23, fill=PALE, kind="sans_b", alpha=alpha, stroke=2)


def def_badge(
    d: ImageDraw.ImageDraw,
    label: str,
    desc: str,
    color: tuple[int, int, int],
    alpha: float = 1.0,
) -> None:
    """画面右上固定の定義バッジ（定義A/B/C/UKの現在地を常時示す・小さな柊アクセント付き）。"""
    if alpha <= 0.01:
        return
    x1, y0 = W - 54, 42
    x0 = x1 - 470
    card(d, (x0, y0, x1, y0 + 96), alpha=alpha, fill=CARD_DARK, outline=color, radius=14, width=2)
    d.rectangle((x0 + 16, y0 + 18, x0 + 24, y0 + 78), fill=col_a(color, alpha))
    text(d, (x0 + 38, y0 + 16), label, 30, fill=color, kind="sans_b", alpha=alpha)
    text(d, (x0 + 38, y0 + 56), desc, 21, fill=PALE, kind="sans_r", alpha=alpha)
    draw_holly(d, x1 - 28, y0 + 22, scale=0.68, alpha=0.92 * alpha)


def hbars(
    d: ImageDraw.ImageDraw,
    x: float,
    y: float,
    w: float,
    rows: list[tuple[str, float, tuple[int, int, int]]],
    vmax: float,
    *,
    row_h: int = 58,
    size: int = 28,
    fmt: str = "{:.0f}%",
    alpha: float = 1.0,
    grow: float = 1.0,
    label_w: int = 190,
    val_w: int = 115,
    sub_values: list[str] | None = None,
) -> None:
    """0基点の水平棒グラフ。"""
    if alpha <= 0.01:
        return
    bar_max = max(40.0, w - label_w - val_w)
    for k, (lab, v, col) in enumerate(rows):
        yy = y + k * row_h
        cy = yy + row_h * 0.5
        text(d, (x + label_w - 16, cy), lab, size, fill=WHITE, anchor="rm", alpha=alpha)
        d.rounded_rectangle(
            (x + label_w, yy + 10, x + label_w + bar_max, yy + row_h - 10),
            radius=6,
            fill=col_a(BAR_BG, 0.75 * alpha),
        )
        bw = max(4.0, bar_max * (v / max(vmax, 1e-6)) * clamp01(grow)) if v > 0 else 4.0
        d.rounded_rectangle(
            (x + label_w, yy + 10, x + label_w + bw, yy + row_h - 10),
            radius=6,
            fill=col_a(col, alpha),
        )
        vs = sub_values[k] if sub_values else fmt.format(v)
        text(d, (x + label_w + bw + 14, cy), vs, size, fill=col if v > 0 else MUTED, anchor="lm", alpha=alpha)


def subtitles(d: ImageDraw.ImageDraw, t: float, ch: Chapter) -> None:
    """聖夜ライブ演出（上端ライト＆粉雪）を背後に描き、最前面に読みやすい字幕を描画する。"""
    christmas_overlay(d, t)
    for l in ch.lines:
        if l["start"] - 0.04 <= t <= l["start"] + l["dur"] + 0.22:
            s = l["text"]
            lines_to_draw: list[str]
            if len(s) > 38:
                mid = len(s) // 2
                cands = [i for i, ch_ in enumerate(s) if ch_ in "、。" and 10 <= i <= len(s) - 6]
                cut = min(cands, key=lambda i: abs(i - mid)) if cands else mid
                lines_to_draw = [s[: cut + 1], s[cut + 1 :]]
                fsize = 34 if max(len(lines_to_draw[0]), len(lines_to_draw[1])) <= 36 else 31
            else:
                lines_to_draw = [s]
                fsize = 38 if len(s) <= 32 else 35

            f = font(fsize, "sans_b")
            max_w = max(f.getlength(ln) for ln in lines_to_draw)
            pad_x, pad_y = 28, 12
            lh = int(fsize * 1.32)
            box_h = lh * len(lines_to_draw) + pad_y * 2 - 4
            y1 = 1032
            y0 = y1 - box_h
            x0 = W / 2 - max_w / 2 - pad_x
            x1 = W / 2 + max_w / 2 + pad_x
            d.rounded_rectangle(
                (x0, y0, x1, y1),
                radius=12,
                fill=(18, 22, 20, 218),
                outline=(76, 134, 110, 175),
                width=1,
            )
            # 字幕ピル両端の小さな銀星アクセント
            cy_pill = (y0 + y1) / 2
            draw_star4(d, x0 + 11, cy_pill, 4.5, color=SILVER, alpha=0.65)
            draw_star4(d, x1 - 11, cy_pill, 4.5, color=SILVER, alpha=0.65)
            for idx, ln in enumerate(lines_to_draw):
                yy = y0 + pad_y + idx * lh + fsize * 0.52
                text(d, (W / 2, yy), ln, fsize, fill=WHITE, anchor="mm", kind="sans_b", stroke=4)
            break


def credit_bar(d: ImageDraw.ImageDraw, *parts: str) -> None:
    """画面最下部 30px バー（y=1050..1080）。データ・地図の出典のみ表示。"""
    credit = "  |  ".join(p for p in parts if p)
    d.rectangle((0, H - 30, W, H), fill=(16, 22, 20, 255))
    # 紅×柊緑の極細仕切り線
    seg = 120
    for sx in range(0, W, seg):
        col_seg = CRIMSON_DARK if (sx // seg) % 2 == 0 else PINE
        d.line([(sx, H - 30), (min(sx + seg, W), H - 30)], fill=col_a(col_seg, 0.9), width=2)
    size = 15
    f = font(size, "sans_b")
    if f.getlength(credit) > W - 48:
        size = max(12, int(size * (W - 48) / f.getlength(credit)))
    text(d, (W / 2, H - 14), credit, size, fill=PALE, anchor="mm", kind="sans_b")


# ---------------------------------------------------------------- Real Map Renderer (GSI + TopoJSON + 1km Mesh)
_TOPO_CACHE: list[np.ndarray] | None = None
_PROB_CACHE: dict[str, np.ndarray] = {}


def load_topo() -> list[np.ndarray]:
    global _TOPO_CACHE
    if _TOPO_CACHE is None:
        tj = json.loads((find_work_dir() / "japan.topojson").read_text(encoding="utf-8"))
        sx, sy = tj["transform"]["scale"]
        tx, ty = tj["transform"]["translate"]
        arcs = []
        for arc in tj["arcs"]:
            pts = np.cumsum(np.asarray(arc, dtype=np.float64), axis=0)
            pts[:, 0] = pts[:, 0] * sx + tx
            pts[:, 1] = pts[:, 1] * sy + ty
            arcs.append(pts)

        def stitch(arc_ids):
            segs = []
            for aid in arc_ids:
                a = arcs[~aid][::-1] if aid < 0 else arcs[aid]
                segs.append(a[:-1] if segs else a)
            return np.vstack(segs) if segs else np.zeros((0, 2))

        polys = []
        for geom in tj["objects"]["japan"]["geometries"]:
            if geom["type"] == "Polygon":
                r0 = stitch(geom["arcs"][0])
                if len(r0) >= 3:
                    polys.append(r0)
            elif geom["type"] == "MultiPolygon":
                for poly in geom["arcs"]:
                    r0 = stitch(poly[0])
                    if len(r0) >= 3:
                        polys.append(r0)
        _TOPO_CACHE = polys
    return _TOPO_CACHE


def load_prob(kind: str) -> np.ndarray:
    """kind: 'A' or 'B'"""
    if kind not in _PROB_CACHE:
        _PROB_CACHE[kind] = np.load(find_work_dir() / f"prob{kind}_panel.npy")
    return _PROB_CACHE[kind]


class MapView:
    def __init__(self, w: int, h: int, lon_min: float, lon_span: float, lat_max: float, lat0: float = 36.0):
        self.w, self.h = w, h
        self.c = math.cos(math.radians(lat0))
        self.k = w / (lon_span * self.c)
        self.lon_min = lon_min
        self.lat_max = lat_max

    def xy(self, lat, lon):
        return (np.asarray(lon) - self.lon_min) * self.c * self.k, (self.lat_max - np.asarray(lat)) * self.k

    def city_xy(self, name: str) -> tuple[float, float]:
        lat, lon = CITIES[name]
        x, y = self.xy(lat, lon)
        return float(x), float(y)

    def latlon_grid(self):
        xs = np.arange(self.w, dtype=np.float32) + 0.5
        ys = np.arange(self.h, dtype=np.float32) + 0.5
        return self.lat_max - ys / self.k, self.lon_min + xs / (self.c * self.k)


def _sample_gsi(view: MapView, img_path: Path) -> np.ndarray:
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


def _sample_prob(view: MapView, prob_panel: np.ndarray) -> np.ndarray:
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


def _rasterize_land(view: MapView, polys: list[np.ndarray], ss: int = 2) -> tuple[np.ndarray, np.ndarray]:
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


def build_map(
    view: MapView,
    prob_kind: str | None = "B",
    *,
    gsi_set: str = "japan",
    snow_color: tuple[int, int, int] = WHITE,
    snow_boost: float = 1.0,
    urban_glow: bool = False,
) -> Image.Image:
    """国土地理院タイル＋日本行政界＋1kmメッシュ確率を合成した固有灰ベース地図(RGB)を返す。"""
    wdir = find_work_dir()
    if gsi_set == "west":
        photo_p = wdir / "gsi_west_photo_z7.jpg"
        hill_p = wdir / "gsi_west_hill_z7.png"
    else:
        photo_p = wdir / "gsi_japan_photo_z6.jpg"
        hill_p = wdir / "gsi_japan_hill_z6.png"

    polys = load_topo()
    mask, edge = _rasterize_land(view, polys, ss=2)
    photo = _sample_gsi(view, photo_p)
    hill = _sample_gsi(view, hill_p).mean(axis=-1, keepdims=True)

    grey = photo.mean(axis=-1, keepdims=True)
    relief = (photo * 0.25 + grey * 0.75) * (0.55 + 0.72 * hill)
    land_dark = np.array([0.130, 0.145, 0.145], np.float32) + relief * np.array([0.110, 0.120, 0.120], np.float32)

    ocean_base = np.array([22 / 255.0, 22 / 255.0, 29 / 255.0], np.float32)
    yy, xx = np.mgrid[0:view.h, 0:view.w].astype(np.float32)
    r = np.hypot((xx / view.w - 0.5) * 1.15, (yy / view.h - 0.48) * 1.15)
    vig = np.clip(1.0 - 0.38 * (r ** 1.6), 0.45, 1.0)[..., None]
    ocean = ocean_base * (0.78 + 0.42 * vig)

    # 銀霜の沿岸ハロー（スノードーム風の澄んだ冬夜の輪郭）
    halo_im = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))
    halo = np.asarray(halo_im, np.float32)[..., None] / 255.0
    ocean = ocean + halo * np.array([0.046, 0.046, 0.056], np.float32)

    land = land_dark.copy()
    prob = _sample_prob(view, load_prob(prob_kind)) if prob_kind else None
    if prob is not None:
        p = np.clip((prob * snow_boost) ** 0.72, 0.0, 1.0)[..., None]
        sc = np.array([snow_color[0] / 255.0, snow_color[1] / 255.0, snow_color[2] / 255.0], np.float32)
        snow_shaded = sc * (0.86 + 0.18 * hill)
        land = land * (1.0 - p) + np.clip(snow_shaded, 0.0, 1.0) * p

    if urban_glow:
        ug = np.zeros((view.h, view.w), np.float32)
        for ulat, ulon, wgt in URBAN_CLUSTERS:
            ux, uy = (float(v) for v in view.xy(ulat, ulon))
            if -80 <= ux < view.w + 80 and -80 <= uy < view.h + 80:
                rad = 26.0 * (0.65 + 0.55 * wgt)
                d2 = ((xx - ux) ** 2 + (yy - uy) ** 2) / (rad * rad)
                ug = np.maximum(ug, wgt * np.exp(-d2 * 1.4))
        snow_mask = 0.0 if prob is None else np.clip(prob * 2.5, 0.0, 1.0)
        ug *= 1.0 - 0.8 * snow_mask
        land += ug[..., None] * np.array([0.68, 0.10, 0.28], np.float32)

    m3 = mask[..., None]
    e3 = edge[..., None]
    arr = ocean * (1.0 - m3) + land * m3
    edge_col = np.array([0.42, 0.45, 0.48], np.float32)
    arr = arr * (1.0 - 0.44 * e3) + edge_col * (0.44 * e3)

    im = Image.fromarray((np.clip(arr, 0.0, 1.0) * 255).astype(np.uint8))
    dr = ImageDraw.Draw(im, "RGBA")
    for lon in range(125, 150, 5):
        gx = float(view.xy(36.0, lon)[0])
        if 0 <= gx < view.w:
            dr.line([(gx, 0), (gx, view.h)], fill=(166, 178, 174, 22), width=1)
    for lat in range(25, 48, 5):
        gy = float(view.xy(lat, 136.0)[1])
        if 0 <= gy < view.h:
            dr.line([(0, gy), (view.w, gy)], fill=(166, 178, 174, 22), width=1)
    # 地図四隅の繊細な銀霜L字装飾
    c_len = 18
    for (cx, cy, dx, dy) in [
        (8, 8, 1, 1), (view.w - 9, 8, -1, 1),
        (8, view.h - 9, 1, -1), (view.w - 9, view.h - 9, -1, -1),
    ]:
        dr.line([(cx, cy), (cx + dx * c_len, cy)], fill=col_a(SILVER, 0.48), width=2)
        dr.line([(cx, cy), (cx, cy + dy * c_len)], fill=col_a(SILVER, 0.48), width=2)
    return im


def city_pin(
    d: ImageDraw.ImageDraw,
    view: MapView,
    name: str,
    val_text: str = "",
    *,
    color: tuple[int, int, int] = WHITE,
    dx: float = 14,
    dy: float = -18,
    alpha: float = 1.0,
    size: int = 24,
    r: int = 7,
    align_right: bool = False,
) -> None:
    if alpha <= 0.01:
        return
    x, y = view.city_xy(name)
    d.ellipse((x - r - 3, y - r - 3, x + r + 3, y + r + 3), fill=(0, 0, 0, int(210 * alpha)))
    d.ellipse((x - r, y - r, x + r, y + r), fill=col_a(color, alpha))
    label = f"{name} {val_text}".strip()
    anchor = "rm" if align_right else "lm"
    tx = x - abs(dx) if align_right else x + dx
    ty = y + dy
    text(d, (tx, ty), label, size, fill=color, anchor=anchor, kind="sans_b", alpha=alpha, stroke=4)


# ---------------------------------------------------------------- Video & Contact Sheet Export
def render_chapter(frame_fn, ch: Chapter, out: Path) -> Path:
    """frame_fn(t) -> RGB Image (1920x1080) を H.264 + MP3 stereo 48kHz 192k へ出力する。"""
    out.parent.mkdir(parents=True, exist_ok=True)
    n = int(round(ch.total * FPS))
    ffmpeg = find_ffmpeg()
    audio_args = (
        ["-c:a", "copy"]
        if ch.voice.suffix.lower() == ".mp3"
        else ["-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
    )
    preset = os.environ.get("WCO_X264_PRESET", "medium")
    crf = os.environ.get("WCO_X264_CRF", "18")
    cmd = [
        ffmpeg, "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(ch.voice),
        "-c:v", "libx264", "-preset", preset, "-crf", crf, "-pix_fmt", "yuv420p",
        *audio_args,
        "-movflags", "+faststart", "-shortest", str(out),
    ]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert p.stdin is not None
    for i in range(n):
        im = frame_fn(i / FPS)
        if im.mode != "RGB":
            im = im.convert("RGB")
        p.stdin.write(im.tobytes())
    p.stdin.close()
    rc = p.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed with exit code {rc}")
    return out


def contact_sheet(frame_fn, ch: Chapter, out: Path, step: float = 8.0) -> Path:
    """章全体の視覚検品用コンタクトシート（4列グリッド）を保存する。"""
    ts = np.arange(0.5, max(0.6, ch.total - 0.4), step)
    cols = 4
    rows = math.ceil(len(ts) / cols)
    sheet = Image.new("RGB", (cols * 480, rows * 270), DARK)
    for k, t in enumerate(ts):
        im = frame_fn(float(t))
        if im.mode != "RGB":
            im = im.convert("RGB")
        thumb = im.resize((480, 270), Image.LANCZOS)
        dr = ImageDraw.Draw(thumb, "RGBA")
        dr.rectangle((6, 6, 86, 30), fill=(18, 22, 20, 210))
        text(dr, (12, 8), f"{float(t):5.1f}s", 16, fill=CYAN, kind="sans_b")
        sheet.paste(thumb, ((k % cols) * 480, (k // cols) * 270))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)
    return out
