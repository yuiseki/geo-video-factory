"""本編の章が共通で使う、色、文字、字幕、出典の帯、地図の下絵、棒、写真、書き出し。

章のスクリプト (chNN/render.py) は、場面の並び [(始まりの秒, 描く関数, 出典)] を作って run() に渡すだけにする。
章どうしは何も共有しない。冒頭 (opening/) もこのファイルを読まない。
"""
from __future__ import annotations

import argparse
import csv
import functools
import json
import math
import os
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
REPO = next(p for p in HERE.parents if (p / "AGENTS.md").exists())
CACHE = REPO / "tmp" / ".cache" / "shrine-names"
DATA = PROJ / "research" / "data"
W, H, FPS = 1920, 1080, 30
CREDIT_H = 36
SERIES = "地理異変探索室"          # 画面に出すシリーズ名。動画の題はどの章にも焼き込まない

# --- 色 (scripts/check_video_colors.py で検査する)。系統の色は冒頭の opening/compose.py と同じ値 -----------------
BG = (22, 22, 29)
PANEL = (28, 28, 36)
LAND = (58, 58, 68)
LINE = (104, 104, 118)
WHITE = (245, 247, 250)
SOFT = (214, 216, 226)
MUTED = (166, 168, 180)
PAPER = (244, 244, 240)

INARI, INARI_T = (217, 20, 30), (255, 84, 76)            # 塗りの色と、暗い地に置く文字の色
HACHIMAN, HACHIMAN_T = (36, 118, 255), (114, 176, 255)
TENJIN = (16, 192, 232)
SHINMEI, SHINMEI_T = (168, 88, 248), (200, 146, 255)
SUWA, SUWA_T = (24, 184, 126), (60, 214, 156)
KATORI = (255, 112, 82)
MISHIMA, MISHIMA_T = (20, 152, 168), (70, 196, 210)
HIKAWA = (52, 216, 235)
HISAIZU = (244, 108, 172)
UTAKI = (134, 134, 148)
RIVER = (132, 208, 240)

FILL = {"稲荷": INARI, "八幡": HACHIMAN, "天神 (天満)": TENJIN, "神明 (伊勢)": SHINMEI, "諏訪": SUWA,
        "鹿島・香取": KATORI, "三島・大山祇": MISHIMA, "御嶽": UTAKI, "氷川": HIKAWA}
TEXT = {**FILL, "稲荷": INARI_T, "八幡": HACHIMAN_T, "神明 (伊勢)": SHINMEI_T, "諏訪": SUWA_T, "三島・大山祇": MISHIMA_T}
SHORT = {"天神 (天満)": "天神", "神明 (伊勢)": "神明", "三島・大山祇": "三島・大山祇"}

# --- 出典の帯 --------------------------------------------------------------------------------------------------
OSM = "神社の位置と名前: © OpenStreetMap contributors (2026-08)"
GSI = "地図: 国土地理院 (地理院タイル) を加工"
NENKAN = "文化庁『宗教年鑑 令和7年版』"
YATA = "矢田浩 (2016)『むなかた電子博物館紀要』第 7 号 表8 (神社本庁 平成7年調査の集計)"

# --- 文字 ------------------------------------------------------------------------------------------------------
NOTO = "/usr/share/fonts/opentype/noto/"     # 描画機では remote_render の venv が同じ Noto のファイルに読み替える
FONTS = {"serif": "NotoSerifCJK-Bold.ttc", "sans": "NotoSansCJK-Bold.ttc", "black": "NotoSansCJK-Black.ttc"}


@functools.lru_cache(maxsize=None)
def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(NOTO + FONTS[kind], size)


def length(s: str, size: int, kind: str = "sans") -> float:
    return font(kind, size).getlength(s)


def clamp(u: float) -> float:
    return min(1.0, max(0.0, u))


def ease(u: float) -> float:
    u = clamp(u)
    return u * u * (3 - 2 * u)


def ramp(t: float, t0: float, dur: float = 0.4) -> float:
    return ease((t - t0) / dur)


def lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def rgba(c: tuple, a: float) -> tuple:
    return (*c[:3], int(round(255 * clamp(a))))


def text(d: ImageDraw.ImageDraw, xy: tuple, s: str, size: int, fill: tuple = WHITE, kind: str = "sans", anchor: str = "la",
         a: float = 1.0, stroke: int = 0) -> None:
    if a > 0.01:
        d.text(xy, s, font=font(kind, size), fill=rgba(fill, a), anchor=anchor, stroke_width=stroke, stroke_fill=rgba(BG, a))


def panel(d: ImageDraw.ImageDraw, box: tuple, edge: tuple | None = None, a: float = 1.0, fill: tuple = PANEL, opacity: float = 0.93) -> None:
    if a > 0.01:
        d.rounded_rectangle(box, radius=14, fill=rgba(fill, opacity * a), outline=rgba(edge, a) if edge else None, width=3)


def title(d: ImageDraw.ImageDraw, s: str, a: float = 1.0, size: int = 60, xy: tuple = (72, 56)) -> None:
    """場面の問いか見出し。左上に 1 行。"""
    text(d, xy, s, size, kind="serif", a=a, stroke=6)


def number(d: ImageDraw.ImageDraw, xy: tuple, s: str, unit: str, size: int, fill: tuple = WHITE, a: float = 1.0, anchor: str = "ls",
           stroke: int = 0) -> float:
    """大きな数字と小さな単位を基線でそろえて置く。幅を返す。"""
    us = max(28, int(size * 0.42))
    wn, wu = length(s, size, "black"), length(unit, us) + (8 if unit else 0)
    x = xy[0] - (wn + wu if anchor == "rs" else (wn + wu) / 2 if anchor == "ms" else 0)
    text(d, (x, xy[1]), s, size, fill, "black", "ls", a, stroke)
    text(d, (x + wn + 8, xy[1]), unit, us, fill, "sans", "ls", a, stroke)
    return wn + wu


def counter(d: ImageDraw.ImageDraw, k: int, n: int, a: float = 1.0) -> None:
    """並べて見せるときの n/N。右上に置く。"""
    text(d, (W - 64, 64), f"{k}/{n}", 48, SOFT, "black", "ra", a, 5)


def bars(d: ImageDraw.ImageDraw, rows: list[tuple], x: int, y: int, w: int, vmax: float, t: float, bar_h: int = 76, pitch: int = 124,
         label_w: int = 220, size: int = 44, unit: str = "社", fmt=lambda v: f"{v:,.0f}") -> None:
    """横棒。rows = [(名前, 値, 塗り, 文字の色, 現れる秒)]。値に合わせて伸ばし、先端に数字を置く。"""
    for k, (name, v, fill, ink, t0) in enumerate(rows):
        a, u = ramp(t, t0, 0.3), ease((t - t0) / 0.9)
        if a <= 0.01:
            continue
        yy = y + k * pitch
        text(d, (x + label_w - 24, yy + bar_h / 2), name, size, ink, "serif", "rm", a, 4)
        x1 = x + label_w + max(4.0, w * v / vmax * u)
        d.rectangle((x + label_w, yy, x1, yy + bar_h), fill=rgba(fill, a))
        number(d, (x1 + 18, yy + bar_h / 2 + size * 0.42), fmt(v * u) if u < 1 else fmt(v), unit, int(size * 1.2), WHITE, a, stroke=4)


def legend(d: ImageDraw.ImageDraw, keys: list[str], x: int, y: int, a: float = 1.0, pitch: int = 58, focus: str | None = None) -> None:
    for k, key in enumerate(keys):
        aa = a * (1.0 if focus in (None, key) else 0.4)
        d.rounded_rectangle((x, y + k * pitch, x + 40, y + k * pitch + 40), 6, fill=rgba(FILL[key], aa))
        text(d, (x + 56, y + k * pitch + 20), SHORT.get(key, key), 34, WHITE, "sans", "lm", aa, 4)


def tag(d: ImageDraw.ImageDraw, p: tuple, dx: float, dy: float, name: str, value: str, ink: tuple, a: float = 1.0, size: int = 32) -> None:
    """地図の 1 点から線を引いて、名前と数字の札を置く。(dx, dy) は札の中心までのずれ。"""
    if a <= 0.01:
        return
    w = max(length(name, size), length(value, int(size * 1.25), "black") if value else 0) + 36
    h = size + 26 + (int(size * 1.25) + 6 if value else 0)
    cx, cy = p[0] + dx, p[1] + dy
    if dx or dy:
        d.line((p, (cx, cy)), fill=rgba(ink, a), width=3)
        d.ellipse((p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7), fill=rgba(WHITE, a), outline=rgba(ink, a), width=3)
    panel(d, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), ink, a)
    text(d, (cx, cy - h / 2 + 10 + size / 2), name, size, WHITE, "sans", "mm", a)
    if value:
        text(d, (cx, cy + h / 2 - 12 - size * 0.62), value, int(size * 1.25), ink, "black", "mm", a)


def arrow(d: ImageDraw.ImageDraw, p: tuple, q: tuple, u: float, color: tuple = WHITE, width: int = 7, bend: float = 0.18) -> None:
    """p から q へ伸びる弧の矢印。u は伸びの割合 (広がりや移動の向きを表すときだけ使う)。"""
    if u <= 0.02:
        return
    mx, my = (p[0] + q[0]) / 2 + (q[1] - p[1]) * bend, (p[1] + q[1]) / 2 - (q[0] - p[0]) * bend
    pts = [((1 - s) ** 2 * p[0] + 2 * s * (1 - s) * mx + s * s * q[0], (1 - s) ** 2 * p[1] + 2 * s * (1 - s) * my + s * s * q[1])
           for s in np.linspace(0, u, 40)]
    d.line(pts, fill=BG, width=width + 6, joint="curve")
    d.line(pts, fill=color, width=width, joint="curve")
    (x0, y0), (x1, y1) = pts[-4], pts[-1]
    g, r = math.atan2(y1 - y0, x1 - x0), width * 3.4
    d.polygon([(x1 + r * math.cos(g), y1 + r * math.sin(g))] +
              [(x1 + r * math.cos(g + s), y1 + r * math.sin(g + s)) for s in (2.3, -2.3)], fill=color)


# --- 面 --------------------------------------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def plain() -> Image.Image:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.clip(1.12 - 0.34 * np.hypot((xx / W - 0.5) * 1.1, yy / H - 0.42) ** 1.4, 0.8, 1.12)[..., None]
    return Image.fromarray(np.clip(np.array(BG, np.float32) * g, 0, 255).astype(np.uint8))


@functools.lru_cache(maxsize=None)
def source(key: str) -> Image.Image:
    return Image.open(CACHE / "photos" / f"{key}.jpg").convert("RGB")


@functools.lru_cache(maxsize=None)
def cutout(key: str, height: int) -> Image.Image:
    im = Image.open(CACHE / "irasutoya" / f"{key}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    return im.resize((round(im.width * height / im.height), height), Image.LANCZOS)


def sticker(im: Image.Image, key: str, height: int, x: float, y: float, a: float = 1.0) -> None:
    """いらすとやの絵。(x, y) は足元の中央。"""
    if a <= 0.01:
        return
    s = cutout(key, height)
    im.paste(s, (round(x - s.width / 2), round(y - height)), s.getchannel("A").point(lambda v: int(v * a)))


def photo(key: str, u: float, size: tuple = (W, H), focus: tuple = (0.5, 0.5), z0: float = 1.0, z1: float = 1.07) -> Image.Image:
    """写真を枠いっぱいに切り抜き、u (0〜1) に合わせてゆっくり寄る。"""
    src, (w, h) = source(key), size
    k = min(src.width / w, src.height / h) / lerp(z0, z1, clamp(u))
    cw, ch = w * k, h * k
    x0 = max(0.0, min(src.width * focus[0] - cw / 2, src.width - cw))
    y0 = max(0.0, min(src.height * focus[1] - ch / 2, src.height - ch))
    return src.resize((w, h), Image.BILINEAR, (x0, y0, min(x0 + cw, src.width), min(y0 + ch, src.height)), reducing_gap=2.0)


@functools.lru_cache(maxsize=None)
def _shade(w: int, h: int, side: str, reach: float, strength: float) -> Image.Image:
    n = w if side in "lr" else h
    v = np.clip(1 - np.arange(n) / (n * reach), 0, 1) ** 1.2 * 255 * strength
    v = v[::-1] if side in "rb" else v
    m = np.broadcast_to(v if side in "lr" else v[:, None], (h, w))
    return Image.fromarray(m.astype(np.uint8))


def shade(im: Image.Image, side: str = "l", reach: float = 0.5, strength: float = 0.88) -> None:
    """文字を置く側 (l, r, t, b) を暗くする。"""
    im.paste(BG, (0, 0, im.width, im.height), _shade(im.width, im.height, side, reach, strength))


def caption(d: ImageDraw.ImageDraw, s: str, a: float = 1.0, x: int = W - 48, y: int = 40, anchor: str = "ra") -> None:
    """写真に写っている物の名前。"""
    w = length(s, 30) + 32
    x0 = x - w if anchor == "ra" else x
    d.rounded_rectangle((x0, y, x0 + w, y + 50), 8, fill=rgba(BG, 0.82 * a))
    text(d, (x0 + 16, y + 25), s, 30, WHITE, "sans", "lm", a)


# --- 地図 ------------------------------------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def _features(name: str) -> list[dict]:
    return json.loads((CACHE / name).read_text(encoding="utf-8"))["features"]


@functools.lru_cache(maxsize=None)
def shrines() -> dict[str, np.ndarray]:
    with (CACHE / "shrines_classified.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return {"name": np.array([r["name"] for r in rows]), "kei": np.array([r["kei"] for r in rows]),
            "lat": np.array([float(r["lat"]) for r in rows]), "lon": np.array([float(r["lon"]) for r in rows]),
            "area": np.array([float(r["area_m2"] or -1) for r in rows])}


def table(name: str) -> dict[int, dict]:
    with (DATA / name).open(encoding="utf-8", newline="") as f:
        return {int(r["pref_code"]): r for r in csv.DictReader(f)}


def top_colors() -> dict[int, tuple]:
    """都道府県の 1 位の系統の色 (名前の付いた社の全部で数えたもの)。"""
    return {k: FILL[r["top1"]] for k, r in table("pref_top_lineage.csv").items()}


def _mosaic(name: str, lat: np.ndarray, lon: np.ndarray) -> np.ndarray:
    m = json.loads((CACHE / "gsi" / (name + ".json")).read_text())
    src = np.asarray(Image.open(CACHE / "gsi" / name).convert("L"), np.float32) / 255
    n = 256.0 * 2 ** m["z"]
    ix = np.clip(((lon + 180) / 360 * n - m["px0"]).round().astype(int), 0, src.shape[1] - 1)
    iy = np.clip(((1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n - m["py0"]).round().astype(int), 0, src.shape[0] - 1)
    return src[iy[:, None], ix[None, :]]


class Map:
    """都道府県の塗り分け地図。lon0 は左端の経度、lat1 は上端の緯度、k は緯度 1 度あたりの画素。

    inset=(x, y, 倍率) を渡すと、沖縄島を枠に入れて置く。塗りと光らせ方は paint() が 1 枚の画像で返し、場面の移りは Image.blend で作る。
    """
    OKI = (127.55, 128.40, 26.05, 26.92)

    def __init__(self, lon0: float, lat1: float, k: float, detail: str = "japan", inset: tuple | None = None, lat0: float = 36.0):
        self.lon0, self.lat1, self.k, self.c, self.inset = lon0, lat1, k, math.cos(math.radians(lat0)), inset
        ss, pid, edge = 2, Image.new("L", (W * 2, H * 2)), Image.new("L", (W * 2, H * 2))
        dp, de = ImageDraw.Draw(pid), ImageDraw.Draw(edge)
        for f in _features(f"prefectures_{detail}.geojson"):
            code = int(f["properties"]["pref_code"])
            g = f["geometry"]
            for poly in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
                ring = np.asarray(poly[0])
                if code == 47 and not (inset and self._oki(ring[:, 1].mean(), ring[:, 0].mean())):
                    continue
                pts = [(x * ss, y * ss) for x, y in (self.xy(la, lo) for lo, la in ring)]
                dp.polygon(pts, fill=code)
                de.line([*pts, pts[0]], fill=255, width=3)
        self.pid = np.asarray(pid.resize((W, H), Image.NEAREST))
        self.land = np.asarray(Image.fromarray((np.asarray(pid) > 0).astype(np.uint8) * 255).resize((W, H), Image.LANCZOS), np.float32)[..., None] / 255
        self.edge = np.asarray(edge.resize((W, H), Image.LANCZOS), np.float32)[..., None] / 255
        lat, lon = lat1 - (np.arange(H) + 0.5) / k, lon0 + (np.arange(W) + 0.5) / (k * self.c)
        self.hill = _mosaic("gsi_kanto_hill_z9.png" if detail == "kanto" else "gsi_japan_hill_z6.png", lat, lon)[..., None]

    def _oki(self, lat: float, lon: float) -> bool:
        a, b, c, d = self.OKI
        return a <= lon <= b and c <= lat <= d

    def xy(self, lat: float, lon: float) -> tuple[float, float]:
        if self.inset and self._oki(lat, lon):
            x, y, m = self.inset
            return x + (lon - self.OKI[0]) * self.c * self.k * m, y + (self.OKI[3] - lat) * self.k * m
        return (lon - self.lon0) * self.c * self.k, (self.lat1 - lat) * self.k

    @functools.lru_cache(maxsize=None)
    def _paint(self, colors: tuple, focus: frozenset | None) -> Image.Image:
        lut = np.tile(np.array(LAND, np.float32), (48, 1))
        for code, c in colors:
            lut[code] = c
        if focus is not None:
            for code in range(1, 48):
                if code not in focus:
                    lut[code] = lut[code] * 0.30 + np.array(LAND, np.float32) * 0.42
        land = lut[self.pid] * (0.70 + 0.36 * self.hill)
        sea = np.array(BG, np.float32)
        m = self.land
        arr = sea * (1 - m) + land * m
        arr = arr * (1 - 0.75 * self.edge) + sea * 0.75 * self.edge
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        if self.inset:
            (x, y, k), o = self.inset, self.OKI
            ImageDraw.Draw(im).rectangle((x - 14, y - 14, x + (o[1] - o[0]) * self.c * self.k * k + 14, y + (o[3] - o[2]) * self.k * k + 14), outline=LINE, width=2)
        return im

    def paint(self, colors: dict[int, tuple] | None = None, focus=None) -> Image.Image:
        """colors の県を塗り、focus を渡すとその県だけを明るく残す。"""
        return self._paint(tuple(sorted((colors or {}).items())), None if focus is None else frozenset(focus))

    def center(self, code: int) -> tuple[float, float]:
        ys, xs = np.nonzero(self.pid == code)
        i = np.argmin((xs - xs.mean()) ** 2 + (ys - ys.mean()) ** 2)
        return float(xs[i]), float(ys[i])

    def dots(self, mask: np.ndarray, color: tuple, r: float = 2.6, glow: float = 0.25) -> Image.Image:
        """点の層 (RGBA)。"""
        s, im = shrines(), Image.new("RGBA", (W, H), (*color, 0))
        d = ImageDraw.Draw(im)
        pts = [self.xy(la, lo) for la, lo in zip(s["lat"][mask], s["lon"][mask]) if lo > self.lon0]
        if glow:
            for x, y in pts:
                d.ellipse((x - 3 * r, y - 3 * r, x + 3 * r, y + 3 * r), fill=rgba(color, glow))
            im = im.filter(ImageFilter.GaussianBlur(r))
            d = ImageDraw.Draw(im)
        for x, y in pts:
            d.ellipse((x - r, y - r, x + r, y + r), fill=(*color, 240))
        return im


def japan() -> Map:
    """本編の標準の全国地図。左の 640 px ほどが文字の場所になる。"""
    return Map(lon0=110.6, lat1=46.0, k=57.5, inset=(1560, 560, 2.4))


def lay(im: Image.Image, layer: Image.Image, a: float = 1.0) -> None:
    if a > 0.01:
        im.paste(layer, (0, 0), layer if a > 0.99 else layer.getchannel("A").point(lambda v: int(v * a)))


def steps(t: float, states: list[tuple[float, Image.Image]], dur: float = 0.6) -> Image.Image:
    """[(秒, 画像)] を順に切り替え、変わり目を dur 秒で溶かす。"""
    k = max((i for i, s in enumerate(states) if t >= s[0]), default=0)
    if k and t < states[k][0] + dur:
        return Image.blend(states[k - 1][1], states[k][1], ramp(t, states[k][0], dur))
    return states[k][1].copy()


# --- 章 --------------------------------------------------------------------------------------------------------
class Chapter:
    def __init__(self, num: int):
        self.num, self.dir = num, HERE / f"ch{num:02d}"
        meta = json.loads((self.dir / "voice" / "lines.json").read_text(encoding="utf-8"))
        self.total, self.lines = meta["total"], meta["lines"]
        self.caps = []
        for ln in self.lines:
            cs = ln["captions"]
            for k, (i, s) in enumerate(cs):
                end = ln["start"] + (cs[k + 1][1] if k + 1 < len(cs) else ln["dur"] + 0.25)
                self.caps.append((ln["start"] + (s if k else -0.05), end, ln["text"][i: cs[k + 1][0] if k + 1 < len(cs) else None]))

    def at(self, line: int, words: str | None = None) -> float:
        """line 行目 (0 始まり) が始まる秒。words を渡すと、その語句を言い始める秒。語句が台本から消えていたら落とす。"""
        ln = self.lines[line]
        if words is None:
            return ln["start"]
        i = ln["text"].find(words)
        if i < 0:
            raise KeyError(f"ch{self.num:02d} の {line} 行目に「{words}」がありません: {ln['text']}")
        return ln["start"] + max((m for m in ln["marks"] if m[0] <= i), key=lambda m: m[0])[1]


def _wrap(s: str, size: int, w: float) -> list[str]:
    if length(s, size) <= w:
        return [s]
    cuts = [i for i in range(4, len(s) - 3) if not re.match(r"[、。」』ぁ-んァ-ヶー0-9.]", s[i]) or s[i - 1] == "、"]
    best = min(cuts or range(1, len(s)), key=lambda i: abs(length(s[:i], size) - length(s[i:], size)) - (260 if s[i - 1] == "、" else 0))
    return [s[:best], s[best:]]


def _subtitle(d: ImageDraw.ImageDraw, ch: Chapter, t: float) -> None:
    for t0, t1, s in ch.caps:
        if t0 <= t < t1:
            rows = _wrap(s, 42, W - 200)
            w = max(length(r, 42) for r in rows)
            y1 = H - CREDIT_H - 14
            y0 = y1 - 54 * len(rows) - 16
            d.rounded_rectangle((W / 2 - w / 2 - 28, y0, W / 2 + w / 2 + 28, y1), 12, fill=rgba(BG, 0.88))
            for k, r in enumerate(rows):
                text(d, (W / 2, y0 + 8 + 27 + 54 * k), r, 42, anchor="mm")
            return


def _credit(d: ImageDraw.ImageDraw, s: str) -> None:
    d.rectangle((0, H - CREDIT_H, W, H), fill=(18, 18, 24))
    size = 20
    while length(s, size) > W - 40 and size > 14:
        size -= 1
    text(d, (W / 2, H - CREDIT_H / 2), s, size, SOFT, anchor="mm")


def run(ch: Chapter, scenes: list[tuple]) -> None:
    """場面を並べて chNN/candidates/chNN.mp4 (音声付き) を書く。scenes = [(始まりの秒, 描く関数(t) -> RGB 画像, 出典)]。

    --stills 秒,秒,...  その時刻の静止画だけを candidates/stills/ に書く
    --sheet             各場面の終わり際を 1 枚に並べた一覧だけを書く
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills")
    ap.add_argument("--sheet", action="store_true")
    args = ap.parse_args()
    scenes = [(0.0, *scenes[0][1:])] + scenes[1:]
    starts = [s[0] for s in scenes]
    assert starts == sorted(starts) and starts[-1] < ch.total, starts

    def frame(t: float) -> Image.Image:
        k = max(i for i, s in enumerate(starts) if t >= s)
        im = scenes[k][1](t).convert("RGB")
        if k and t < starts[k] + 0.3:
            im = Image.blend(scenes[k - 1][1](starts[k]).convert("RGB"), im, ramp(t, starts[k], 0.3))
        d = ImageDraw.Draw(im, "RGBA")
        _credit(d, scenes[k][2])
        _subtitle(d, ch, t)
        return im

    out = ch.dir / "candidates"
    out.mkdir(exist_ok=True)
    if args.stills:
        (out / "stills").mkdir(exist_ok=True)
        for s in args.stills.split(","):
            frame(float(s)).save(out / "stills" / f"{float(s):06.1f}.jpg", quality=90)
        return
    if args.sheet:
        ts = [e - 0.4 for e in [*starts[1:], ch.total]]
        sheet = Image.new("RGB", (3 * 640, -(-len(ts) // 3) * 360))
        for k, t in enumerate(ts):
            sheet.paste(frame(t).resize((640, 360), Image.LANCZOS), (k % 3 * 640, k // 3 * 360))
        sheet.save(out / "sheet.jpg", quality=88)
        return
    exe = shutil.which("ffmpeg")
    if not exe:
        raise FileNotFoundError("ffmpeg not found in PATH")
    n, tmp = round(ch.total * FPS), ch.dir / "out" / "part.mp4"          # 書きかけは持ち帰りの対象 (candidates/) の外に置く
    tmp.parent.mkdir(exist_ok=True)
    p = subprocess.Popen([exe, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", str(ch.dir / "voice" / "voice.wav"), "-c:v", "libx264", "-preset", os.environ.get("X264_PRESET", "medium"),
                          "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                          "-t", f"{n / FPS:.4f}", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("ffmpeg failed")
    tmp.replace(out / f"ch{ch.num:02d}.mp4")
    print(f"ch{ch.num:02d}.mp4 {n / FPS:.2f} s", flush=True)
