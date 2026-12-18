"""本編（ch01..ch10）の共通描画ライブラリ — 地理異変探索室「white-christmas-odds」

- 1920x1080, 30fps, H.264 (crf=18, yuv420p, +faststart) + MP3 stereo 48kHz 192kbps
- 配色: 固有灰 Eigengrau (#16161D) 基調。AIマスタード・AIネイビー完全禁止。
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

# ---------------------------------------------------------------- Colors (1色 = 1意味, Eigengrau基調)
DARK = (22, 22, 29)          # #16161D 固有灰 Eigengrau
DARK_TOP = (32, 32, 40)
DARK_BOT = (16, 16, 21)
CARD = (30, 30, 38)
CARD_DARK = (20, 20, 26)
GRID = (56, 56, 68)
BAR_BG = (42, 42, 52)

WHITE = (245, 247, 250)      # 雪 / 定義B（地面が白い） / 主文字
PAPER = (244, 244, 240)      # Crisp Paper 対比アクセント
CYAN = (120, 220, 255)       # 定義A（雪が降った） / 寒気 / 札幌
BLUE = (56, 132, 255)        # イギリス気象庁 / 定義C（イブの夜）
ICE = (130, 178, 255)        # 補助アクセント
RED = (217, 20, 30)          # 異変 / ゼロ回 / 福岡・広島逆転 / 65年実測線
RED_DARK = (138, 16, 24)
CORAL = (255, 102, 85)       # 急落 / 暖気 / 自動化の罠強調
PINK = (255, 120, 170)       # 人口 / 1kmメッシュ人口
GREEN = (72, 210, 155)       # 歴史 / 1752年暦変更 / 参照
PALE = (205, 208, 218)       # 補助ラベル
MUTED = (142, 144, 156)      # 目盛り・注記
BLACK = (0, 0, 0)

# 画面下 30px クレジット（データ・地図のみ。VOICEVOXは概要欄へ記載）
CREDIT_JMA = "気象データ: 気象庁「過去の気象データ検索」158地点(1961–2025年)・平年値(1991–2020年)を加工"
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
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
    ],
    "sans_r": [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
    ],
    "serif_b": [
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
        "/System/Library/Fonts/ヒラギノ明朝 ProN.ttc",
    ],
    "serif_r": [
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
        "/System/Library/Fonts/ヒラギノ明朝 ProN.ttc",
    ],
}
_FONT_PATHS: dict[str, str] = {}
_FONTS: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def _resolve_font_path(kind: str) -> str:
    if kind not in _FONT_PATHS:
        for p in _FONT_CANDIDATES[kind]:
            if Path(p).exists():
                _FONT_PATHS[kind] = p
                break
        else:
            raise FileNotFoundError(f"Japanese font not found for {kind}")
    return _FONT_PATHS[kind]


def font(size: int, kind: str = "sans_b") -> ImageFont.FreeTypeFont:
    k = (kind, max(10, int(size)))
    if k not in _FONTS:
        _FONTS[k] = ImageFont.truetype(_resolve_font_path(kind), k[1], index=0)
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
    """body/out/chNN/lines.json と voice.wav を読み込む。"""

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


# ---------------------------------------------------------------- Drawing Primitives
_DARK_BG_CACHE: Image.Image | None = None


def dark_bg() -> Image.Image:
    """固有灰 Eigengrau の落ち着いた縦グラデーション背景 (RGB)。"""
    global _DARK_BG_CACHE
    if _DARK_BG_CACHE is None:
        g = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
        top = np.array(DARK_TOP, dtype=np.float32)
        bot = np.array(DARK_BOT, dtype=np.float32)
        arr = (top * (1.0 - g) + bot * g)[:, None, :].repeat(W, axis=1)
        im = Image.fromarray(arr.astype(np.uint8))
        dr = ImageDraw.Draw(im, "RGBA")
        # さりげない経緯度グリッド線
        for x in range(160, W, 160):
            dr.line([(x, 0), (x, H)], fill=(140, 140, 158, 16), width=1)
        for y in range(120, H, 120):
            dr.line([(0, y), (W, y)], fill=(140, 140, 158, 16), width=1)
        _DARK_BG_CACHE = im
    return _DARK_BG_CACHE.copy()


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
    d.rounded_rectangle(
        box,
        radius=radius,
        fill=col_a(fill, 0.92 * alpha),
        outline=col_a(outline, alpha),
        width=width,
    )


def header(
    d: ImageDraw.ImageDraw,
    title: str,
    subtitle: str = "",
    accent: tuple[int, int, int] = RED,
    alpha: float = 1.0,
) -> None:
    """画面左上の統一タイトル帯（章番号は入れない）。"""
    if alpha <= 0.01:
        return
    d.rectangle((56, 44, 64, 114 if subtitle else 98), fill=col_a(accent, alpha))
    text(d, (82, 42), title, 42, fill=WHITE, kind="serif_b", alpha=alpha, stroke=3)
    if subtitle:
        text(d, (84, 96), subtitle, 23, fill=PALE, kind="sans_b", alpha=alpha, stroke=2)


def def_badge(
    d: ImageDraw.ImageDraw,
    label: str,
    desc: str,
    color: tuple[int, int, int],
    alpha: float = 1.0,
) -> None:
    """画面右上固定の定義バッジ（定義A/B/C/UKの現在地を常時示す）。"""
    if alpha <= 0.01:
        return
    x1, y0 = W - 54, 42
    x0 = x1 - 470
    card(d, (x0, y0, x1, y0 + 96), alpha=alpha, fill=CARD_DARK, outline=color, radius=14, width=2)
    d.rectangle((x0 + 16, y0 + 18, x0 + 24, y0 + 78), fill=col_a(color, alpha))
    text(d, (x0 + 38, y0 + 16), label, 30, fill=color, kind="sans_b", alpha=alpha)
    text(d, (x0 + 38, y0 + 56), desc, 21, fill=PALE, kind="sans_r", alpha=alpha)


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
    """下端安全領域の読みやすい字幕（黒ピル＋白字黒縁）。"""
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
            pad_x, pad_y = 26, 12
            lh = int(fsize * 1.32)
            box_h = lh * len(lines_to_draw) + pad_y * 2 - 4
            y1 = 1032
            y0 = y1 - box_h
            x0 = W / 2 - max_w / 2 - pad_x
            x1 = W / 2 + max_w / 2 + pad_x
            d.rounded_rectangle(
                (x0, y0, x1, y1),
                radius=12,
                fill=(18, 18, 24, 212),
                outline=(74, 74, 88, 160),
                width=1,
            )
            for idx, ln in enumerate(lines_to_draw):
                yy = y0 + pad_y + idx * lh + fsize * 0.52
                text(d, (W / 2, yy), ln, fsize, fill=WHITE, anchor="mm", kind="sans_b", stroke=4)
            break


def credit_bar(d: ImageDraw.ImageDraw, *parts: str) -> None:
    """画面最下部 30px バー（y=1050..1080）。データ・地図の出典のみ表示。"""
    credit = "  |  ".join(p for p in parts if p)
    d.rectangle((0, H - 30, W, H), fill=(16, 16, 22, 255))
    d.line([(0, H - 30), (W, H - 30)], fill=(56, 56, 68, 255), width=1)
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
    land_dark = np.array([0.135, 0.135, 0.160], np.float32) + relief * np.array([0.115, 0.115, 0.130], np.float32)

    ocean_base = np.array([22 / 255.0, 22 / 255.0, 29 / 255.0], np.float32)
    yy, xx = np.mgrid[0:view.h, 0:view.w].astype(np.float32)
    r = np.hypot((xx / view.w - 0.5) * 1.15, (yy / view.h - 0.48) * 1.15)
    vig = np.clip(1.0 - 0.38 * (r ** 1.6), 0.45, 1.0)[..., None]
    ocean = ocean_base * (0.78 + 0.42 * vig)

    halo_im = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))
    halo = np.asarray(halo_im, np.float32)[..., None] / 255.0
    ocean = ocean + halo * np.array([0.032, 0.032, 0.048], np.float32)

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
    edge_col = np.array([0.38, 0.38, 0.44], np.float32)
    arr = arr * (1.0 - 0.44 * e3) + edge_col * (0.44 * e3)

    im = Image.fromarray((np.clip(arr, 0.0, 1.0) * 255).astype(np.uint8))
    dr = ImageDraw.Draw(im, "RGBA")
    for lon in range(125, 150, 5):
        gx = float(view.xy(36.0, lon)[0])
        if 0 <= gx < view.w:
            dr.line([(gx, 0), (gx, view.h)], fill=(156, 156, 172, 22), width=1)
    for lat in range(25, 48, 5):
        gy = float(view.xy(lat, 136.0)[1])
        if 0 <= gy < view.h:
            dr.line([(0, gy), (view.w, gy)], fill=(156, 156, 172, 22), width=1)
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
    cmd = [
        ffmpeg, "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(ch.voice),
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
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
        dr.rectangle((6, 6, 86, 30), fill=(18, 18, 24, 210))
        text(dr, (12, 8), f"{float(t):5.1f}s", 16, fill=CYAN, kind="sans_b")
        sheet.paste(thumb, ((k % cols) * 480, (k // cols) * 270))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, quality=88)
    return out
