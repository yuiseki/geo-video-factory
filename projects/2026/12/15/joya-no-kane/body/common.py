"""本編の章が共有する部品 — joya-no-kane。

章 (body/chNN/render.py) はこのファイルだけを読み、ほかの章や opening/ は読まない。章どうしで状態を持ち合わない。
ここにあるのは、色、字幕、出典の帯、地図の下絵、写真とイラスト、グラフの部品、書き出し。

描き方: 章は `frame(c, t)` で Canvas に命令を積む。前のコマと同じ命令なら描き直さず、変わった命令より前は
控えの絵から続けるので、止まっている画面は速い。
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "AGENTS.md").exists())
CACHE = REPO / "tmp" / ".cache" / "joya-no-kane"
ASSETS = HERE / "assets"
W, H, FPS = 1920, 1080, 30
# 字幕と、図の中の文字の下限 (geo-video-art-direction の原則 F)。これより小さくてよいのは出典の帯だけ
SUB, MIN = 80, 56
FLOOR = 918                     # 図はここより上に収める。下は字幕の板と出典の帯

# 題の文字列を画面に出すときは、必ずこの 1 つを読む (題を差し替えたらここだけ直す)
TITLE = "除夜の鐘は、日本人の何割に聞こえる？"
SERIES = "地理異変探索室"

# ---------------------------------------------------------------- 色 (1 色 1 意味)
BG = (22, 22, 29)               # 背景
PANEL = (16, 16, 21)            # 字幕と札の地
CARD = (34, 34, 42)             # グラフの溝、札
LINE = (108, 108, 122)          # 罫線、海岸線
LAND = (40, 40, 49)
WHITE = (245, 247, 250)         # 主な文字
PAPER = (244, 244, 240)         # イラストの下に敷く紙
SILVER = (206, 208, 216)        # 副の文字
MUTED = (158, 160, 170)         # 注記
BELL = (235, 102, 52)           # 鐘の音、屋外で聞こえる
INDOOR = (255, 244, 232)        # 家の中でも聞こえる
SILENT = (94, 88, 124)          # 聞こえない、届かない
SILENT_LO = (70, 66, 94)        # 同じ (人の少ないマス)
TEMPLE = (122, 168, 255)        # 寺の位置と、寺までの距離
RED = (217, 20, 30)             # 異変 (予想と食い違うところ)、失われたもの
RED_HI = (255, 86, 92)          # 同じ意味の、暗い地に置く文字用

CREDIT_GSI = "寺の位置: 国土地理院 地理院地図Vector（寺院記号）を加工"
CREDIT_POP = "人口: 令和2年国勢調査 250mメッシュ（総務省統計局）"
CREDIT_ADMIN = "県の境と海岸線: e-Stat 令和2年国勢調査 境界データを加工"
CREDIT_MAP = f"{CREDIT_GSI}  |  {CREDIT_POP}  |  {CREDIT_ADMIN}"
CREDIT_IRA = "イラスト: いらすとや"

_NOTO = "/usr/share/fonts/opentype/noto/"
FONTS = {
    "serif": [(_NOTO + "NotoSerifCJK-Bold.ttc", 0), ("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc", 2)],
    "black": [(_NOTO + "NotoSansCJK-Black.ttc", 0), ("/System/Library/Fonts/ヒラギノ角ゴシック W8.ttc", 0)],
    "bold": [(_NOTO + "NotoSansCJK-Bold.ttc", 0), ("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", 0)],
}


@lru_cache(maxsize=None)
def font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    # 存在を先に確かめない: 描画機では Noto のパスが読み込みのときだけ読み替えられる
    for path, index in FONTS[kind]:
        try:
            return ImageFont.truetype(path, size, index=index)
        except OSError:
            continue
    raise FileNotFoundError(f"no Japanese font for {kind}")


def tw(s: str, size: int, kind: str = "bold") -> float:
    return font(kind, size).getlength(s)


# ---------------------------------------------------------------- 時間
def clamp(u: float) -> float:
    return min(1.0, max(0.0, u))


def ease(u: float) -> float:
    u = clamp(u)
    return u * u * (3 - 2 * u)


def out(u: float) -> float:
    return 1 - (1 - clamp(u)) ** 3


def ramp(t: float, t0: float, dur: float = 0.35) -> float:
    return ease((t - t0) / dur)


def grow(t: float, t0: float, dur: float = 0.9) -> float:
    """棒や数が伸びるとき (速く出て静かに止まる)。"""
    return out((t - t0) / dur)


def pop(t: float, t0: float) -> float:
    """見てほしいものだけに使う弾み。"""
    u = (t - t0) / 0.3
    return 0.0 if u < 0 else (1 + 0.14 * math.sin(math.pi * u) if u < 1 else 1.0)


def mix(a, b, u: float):
    return tuple(int(round(x + (y - x) * clamp(u))) for x, y in zip(a, b))


# ---------------------------------------------------------------- Canvas
SS = 3


def _aa(im: Image.Image, box, color, alpha: float, paint) -> None:
    """box の中だけ 3 倍で描いて縮め、縁を滑らかにして重ねる。paint(draw, sx, sy) は 3 倍の座標で L に描く。"""
    x0, y0 = max(0, math.floor(box[0])), max(0, math.floor(box[1]))
    x1, y1 = min(W, math.ceil(box[2])), min(H, math.ceil(box[3]))
    if x1 <= x0 or y1 <= y0 or alpha <= 0.004:
        return
    m = Image.new("L", ((x1 - x0) * SS, (y1 - y0) * SS), 0)
    paint(ImageDraw.Draw(m), lambda x: (x - x0) * SS, lambda y: (y - y0) * SS)
    m = m.reduce(SS)
    if alpha < 1:
        m = m.point(lambda v: int(v * alpha))
    im.paste(color, (x0, y0, x1, y1), m)


def _bg(im, src):
    im.paste(src, (0, 0))


def _img(im, src, x, y, alpha):
    if alpha <= 0.004:
        return
    if src.mode == "RGBA":
        m = src.getchannel("A")
        im.paste(src.convert("RGB"), (x, y), m if alpha >= 1 else m.point(lambda v: int(v * alpha)))
    else:
        im.paste(src, (x, y), None if alpha >= 1 else Image.new("L", src.size, int(255 * alpha)))


def _text(im, x, y, s, size, color, kind, anchor, alpha, stroke):
    if alpha > 0.004:
        ImageDraw.Draw(im, "RGBA").text((x, y), s, font=font(kind, size), fill=color + (int(255 * clamp(alpha)),), anchor=anchor,
                                        stroke_width=stroke, stroke_fill=PANEL + (int(235 * clamp(alpha)),) if stroke else None)


def _rect(im, x0, y0, x1, y1, color, alpha, radius, outline, width):
    if x1 - x0 < 1 or y1 - y0 < 1 or alpha <= 0.004:
        return
    if radius:
        r = min(radius, (x1 - x0) / 2, (y1 - y0) / 2)
        if color is not None:
            _aa(im, (x0, y0, x1, y1), color, alpha, lambda d, sx, sy: d.rounded_rectangle(
                (sx(x0), sy(y0), sx(x1) - 1, sy(y1) - 1), r * SS, fill=255))
        if outline is not None:
            _aa(im, (x0, y0, x1, y1), outline, alpha, lambda d, sx, sy: d.rounded_rectangle(
                (sx(x0), sy(y0), sx(x1) - 1, sy(y1) - 1), r * SS, outline=255, width=width * SS))
    else:
        d = ImageDraw.Draw(im, "RGBA")
        d.rectangle((x0, y0, x1, y1), fill=None if color is None else color + (int(255 * alpha),),
                    outline=None if outline is None else outline + (int(255 * alpha),), width=width)


def _circle(im, x, y, r, color, alpha, width):
    if r > 0.3:
        _aa(im, (x - r - 2, y - r - 2, x + r + 2, y + r + 2), color, alpha, lambda d, sx, sy: d.ellipse(
            (sx(x - r), sy(y - r), sx(x + r), sy(y + r)), **({"fill": 255} if not width else {"outline": 255, "width": int(width * SS)})))


def _line(im, pts, color, width, alpha):
    if len(pts) < 2:
        return
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    _aa(im, (min(xs) - width, min(ys) - width, max(xs) + width, max(ys) + width), color, alpha,
        lambda d, sx, sy: d.line([(sx(x), sy(y)) for x, y in pts], fill=255, width=max(1, int(width * SS)), joint="curve"))


def _poly(im, pts, color, alpha):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    _aa(im, (min(xs) - 1, min(ys) - 1, max(xs) + 1, max(ys) + 1), color, alpha,
        lambda d, sx, sy: d.polygon([(sx(x), sy(y)) for x, y in pts], fill=255))


def _dots(im, key, xs, ys, r, n, color, alpha):
    """たくさんの点。n 個目まで描く。"""
    if n <= 0 or alpha <= 0.004:
        return
    m = np.zeros((H, W), np.uint8)
    x, y = np.round(xs[:n]).astype(int), np.round(ys[:n]).astype(int)
    k = int(math.ceil(r))
    for dy in range(-k, k + 1):
        for dx in range(-k, k + 1):
            a = clamp(r + 0.5 - math.hypot(dx, dy))
            if a > 0:
                ok = (x + dx >= 0) & (x + dx < W) & (y + dy >= 0) & (y + dy < H)
                np.maximum.at(m, (y[ok] + dy, x[ok] + dx), int(255 * a * alpha))
    im.paste(color, (0, 0, W, H), Image.fromarray(m))


def _photo(im, src, box, view, dark):
    x0, y0, x1, y1 = box
    vx, vy, vw = view
    k = vw / (x1 - x0)
    p = src.transform((x1 - x0, y1 - y0), Image.AFFINE, (k, 0, vx, 0, k, vy), resample=Image.BICUBIC)
    if dark < 1:
        p = p.point(lambda v: int(v * dark))
    im.paste(p, (x0, y0))


def _wipe(im, a, b, x):
    im.paste(a, (0, 0))
    if x > 0:
        im.paste(b.crop((0, 0, x, H)), (0, 0))


def _blend(im, a, b, u):
    im.paste(a if u <= 0 else b if u >= 1 else Image.blend(a, b, u), (0, 0))


def _shade(im, side, size, alpha):
    im.paste(BG, (0, 0, W, H), _shade_mask(side, size, round(alpha, 2)))


@lru_cache(maxsize=16)
def _shade_mask(side: str, size: int, alpha: float) -> Image.Image:
    n = W if side in "lr" else H
    u = np.clip((size - np.arange(n)) / (size * 0.55), 0, 1)
    a = (u * u * (3 - 2 * u) * 255 * alpha).astype(np.uint8)
    if side in "rb":
        a = a[::-1]
    return Image.fromarray(np.tile(a, (H, 1)) if side in "lr" else np.tile(a[:, None], (1, W)).copy())


class Canvas:
    def __init__(self) -> None:
        self.ops: list[tuple] = []

    def add(self, fn, *args):
        self.ops.append((fn, *args))

    def bg(self, src): self.add(_bg, src)
    def img(self, src, x, y, alpha=1.0): self.add(_img, src, int(x), int(y), round(clamp(alpha), 3))
    def shade(self, side, size, alpha=0.9): self.add(_shade, side, size, alpha)
    def wipe(self, a, b, x): self.add(_wipe, a, b, int(x))
    def blend(self, a, b, u): self.add(_blend, a, b, round(clamp(u), 3))

    def text(self, x, y, s, size, color=WHITE, kind="bold", anchor="la", alpha=1.0, stroke=0, small=False):
        assert small or size >= MIN, f"{size} px は小さい: {s}"
        self.add(_text, round(x, 1), round(y, 1), s, int(size), color, kind, anchor, round(clamp(alpha), 3), stroke)

    def rect(self, x0, y0, x1, y1, color=CARD, alpha=1.0, radius=0, outline=None, width=2):
        self.add(_rect, round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1), color, round(clamp(alpha), 3), radius, outline, width)

    def circle(self, x, y, r, color=WHITE, alpha=1.0, width=0):
        self.add(_circle, round(x, 1), round(y, 1), round(r, 1), color, round(clamp(alpha), 3), width)

    def line(self, pts, color=LINE, width=2, alpha=1.0):
        self.add(_line, tuple((round(x, 1), round(y, 1)) for x, y in pts), color, width, round(clamp(alpha), 3))

    def poly(self, pts, color=WHITE, alpha=1.0):
        self.add(_poly, tuple((round(x, 1), round(y, 1)) for x, y in pts), color, round(clamp(alpha), 3))

    def dots(self, pts, r, n=None, color=TEMPLE, alpha=1.0):
        """pts は Points (中身を比べずに済むよう、同じ物を使い回す)。"""
        self.add(_dots, pts.key, pts.x, pts.y, r, len(pts.x) if n is None else int(n), color, round(clamp(alpha), 3))

    # ---- 少しまとまった部品
    def photo(self, name, t, t0, dur, box=(0, 0, W, H), focus=(0.5, 0.5), zoom=(1.0, 1.08), to=None, dark=1.0):
        """写真を box いっぱいに出し、zoom[0] から zoom[1] へゆっくり寄る。focus は写真の中の見せたい点 (0〜1)。"""
        src = photo(name)
        u = clamp((t - t0) / dur)
        bw, bh = box[2] - box[0], box[3] - box[1]
        fx, fy = focus if to is None else (focus[0] + (to[0] - focus[0]) * ease(u), focus[1] + (to[1] - focus[1]) * ease(u))
        z = zoom[0] + (zoom[1] - zoom[0]) * u
        vw = min(src.width, src.height * bw / bh) / z
        vh = vw * bh / bw
        vx = min(max(0, src.width * fx - vw / 2), src.width - vw)
        vy = min(max(0, src.height * fy - vh / 2), src.height - vh)
        self.add(_photo, src, box, (round(vx, 2), round(vy, 2), round(vw, 2)), dark)

    def tag(self, x, y, s, size=MIN, color=WHITE, outline=LINE, alpha=1.0, anchor="m", kind="bold"):
        """地図や写真の上の札。x, y は札の中心 (anchor='l' なら左端の中央)。"""
        w = tw(s, size, kind) + 44
        x0 = x - w / 2 if anchor == "m" else x if anchor == "l" else x - w
        self.rect(x0, y - size * 0.82, x0 + w, y + size * 0.82, PANEL, alpha * 0.92, 10, outline, 2)
        self.text(x0 + w / 2, y, s, size, color, kind, "mm", alpha)

    def note(self, s, x=80, y=880, alpha=1.0, anchor="lm", size=MIN):
        """図を読むのに要る注記。"""
        self.text(x, y, s, size, SILVER, alpha=alpha, anchor=anchor, stroke=4)

    def heading(self, s, x=80, y=36, size=68, alpha=1.0, color=WHITE):
        self.text(x, y, s, size, color, "serif", "la", alpha, 5)

    def step(self, n, total):
        """羅列の進み具合 (n/total) を右上に出し続ける。"""
        if n < 1:
            return
        self.text(W - 70, 40, f"{n}/{total}", 72, WHITE, "black", "ra", 1.0, 4)

    def number(self, x, y, value, unit, size=170, color=WHITE, alpha=1.0, anchor="l", unit_size=None, pre=""):
        """大きな数と、小さな単位。y は文字の下の線。pre は数の前に付ける小さな字 (約、など)。"""
        us = unit_size or max(MIN, int(size * 0.42))
        wp, wn, wu = (tw(pre, us) + 10 if pre else 0), tw(value, size, "black"), tw(unit, us)
        w = wp + wn + 12 + wu
        x0 = x if anchor == "l" else x - w / 2 if anchor == "m" else x - w
        if pre:
            self.text(x0, y, pre, us, SILVER, "bold", "ls", alpha, 4)
        self.text(x0 + wp, y, value, size, color, "black", "ls", alpha, 5)
        self.text(x0 + wp + wn + 12, y, unit, us, SILVER, "bold", "ls", alpha, 4)

    def quiz(self, t, tt, x, y, value, unit, size=170, color=WHITE, **kw):
        """答えの数。言う秒 tt までは「？」を置き、答えを見せずに場所だけ示す。"""
        if t < tt:
            kw.pop("pre", None)
            self.number(x, y, "？", unit, size, MUTED, **kw)
        else:
            self.number(x, y, value, unit, size, color, ramp(t, tt), **kw)

    def ranks(self, t, rows, y=160, pitch=150, name_x=460, bar=(490, 1330), full=1.0, rank_x=105):
        """順位の棒。rows は (順位の字, 名前, 値, 数の字, 単位, 出る秒, 色)。いま言っている行の数だけを 160 px にする。

        まだ言っていない行は、名前と数を伏せて「？」で場所だけ示す。
        """
        cur = max((r[5] for r in rows if t >= r[5]), default=None)
        x0, w = bar[0], bar[1] - bar[0]
        for i, (rk, name, v, num, unit, tt, col) in enumerate(rows):
            m, a = y + i * pitch + pitch / 2, ramp(t, tt)
            on = tt == cur
            if t < tt:
                self.text(rank_x, m, rk, 60, MUTED, "black", "mm", 1 if rk else 0)
                self.text(name_x, m, "？", 64, MUTED, "bold", "rm")
                self.rect(x0, m - 42, x0 + w, m + 42, CARD, 1, 6)
                self.text(bar[1] + 40, m, "？", 84, MUTED, "black", "lm")
                continue
            if rk:
                self.text(rank_x, m, rk, 60, WHITE if on else SILVER, "black", "mm", a)
            self.text(name_x, m, name, 64, WHITE, "bold", "rm", a)
            self.hbar(x0, m - 42, w, 84, v / full, col, grow(t, tt), track=t > tt)
            k = 160 if on else 84
            self.number(bar[1] + 30, m + k * 0.37, num, unit, k, WHITE, a, unit_size=64 if on else MIN)

    def ripple(self, x, y, t, max_r, color=BELL, rings=3, period=2.6, alpha=0.8, width=4):
        """鐘の音の広がり。"""
        for k in range(rings):
            p = (t / period + k / rings) % 1.0
            self.circle(x, y, 14 + p * max_r, color, alpha * (1 - p) ** 1.3, width)

    def bell(self, x, y, h, color=SILVER, alpha=1.0):
        """梵鐘の形 (模式)。x は中心、y は下端、h は高さ。"""
        self.poly([(x + px * h, y - py * h) for px, py in BELL_SHAPE], color, alpha)
        self.circle(x, y - 0.94 * h, 0.06 * h, color, alpha, max(2, int(0.03 * h)))
        for py in (0.10, 0.34, 0.60):
            half = 0.245 + 0.03 * (1 - py)
            self.line([(x - half * h, y - py * h), (x + half * h, y - py * h)], BG, max(1.5, 0.012 * h), alpha * 0.8)

    def illust(self, name, x, y, h, alpha=1.0, paper=True, anchor="mb"):
        """いらすとや。暗い地では輪郭が沈むので、白い円の紙を敷く。x, y は絵の下の中央。"""
        im = illust(name, int(h))
        if paper:
            r = max(im.width, im.height) * 0.60
            self.circle(x, y - im.height / 2, r, PAPER, alpha)
        self.img(im, x - im.width / 2, y - im.height, alpha)

    def hbar(self, x, y, w, h, frac, color, u=1.0, frac_hi=None, track=True):
        """横の棒。frac_hi を渡すと、frac から frac_hi までを薄く塗って幅を示す。"""
        if track:
            self.rect(x, y, x + w, y + h, CARD, 1, 6)
        if frac_hi is not None:
            self.rect(x, y, x + w * frac_hi * u, y + h, mix(BG, color, 0.5), 1, 6)
        self.rect(x, y, x + w * frac * u, y + h, color, 1, 6)

    def waffle(self, x, y, cell, n_on, color, n_mid=None, cols=10, total=100, off=SILENT_LO, alpha=1.0, gap=0.22):
        """100 人の升目。n_on 人までを color、n_mid 人までを半分の濃さで塗る。"""
        r = cell * (1 - gap) / 2
        for i in range(total):
            cx, cy = x + (i % cols + 0.5) * cell, y + (i // cols + 0.5) * cell
            c = color if i < n_on else mix(BG, color, 0.52) if n_mid is not None and i < n_mid else off
            self.person(cx, cy, r, c, alpha)

    def person(self, cx, cy, r, color, alpha=1.0):
        self.circle(cx, cy - r * 0.52, r * 0.44, color, alpha)
        self.rect(cx - r * 0.62, cy + r * 0.02, cx + r * 0.62, cy + r, color, alpha, max(2, int(r * 0.5)))

    def legend(self, items, x, y, title="", alpha=1.0, size=MIN):
        """凡例。x, y は左上。"""
        w = max([tw(s, size) + 78 for _, s in items] + [tw(title, size)]) + 44
        self.rect(x, y, x + w, y + 24 + (len(items) + bool(title)) * 72, PANEL, 0.92 * alpha, 10, LINE, 2)
        if title:
            self.text(x + 22, y + 48, title, size, SILVER, "bold", "lm", alpha)
        for i, (c, s) in enumerate(items):
            m = y + 48 + (i + bool(title)) * 72
            self.rect(x + 22, m - 28, x + 78, m + 28, c, alpha)
            self.text(x + 100, m, s, size, WHITE, "bold", "lm", alpha)


BELL_SHAPE = [(-0.31, 0.0), (-0.30, 0.10), (-0.275, 0.30), (-0.262, 0.55), (-0.235, 0.75), (-0.17, 0.86), (0, 0.90),
              (0.17, 0.86), (0.235, 0.75), (0.262, 0.55), (0.275, 0.30), (0.30, 0.10), (0.31, 0.0)]
LEGEND_SOUND = ((INDOOR, "家の中でも聞こえる"), (BELL, "屋外なら聞こえる"), (SILENT, "聞こえない"))
DIST_TITLE = "寺まで"
LEGEND_DIST = ((mix(BG, TEMPLE, 1.0), "500m以内"), (mix(BG, TEMPLE, 0.55), "1km以内"), (SILENT_LO, "1kmより遠い"))


class Points:
    def __init__(self, x, y) -> None:
        self.x, self.y, self.key = np.asarray(x, float), np.asarray(y, float), id(self)


# ---------------------------------------------------------------- 素材
@lru_cache(maxsize=None)
def photo(name: str) -> Image.Image:
    im = Image.open(ASSETS / f"{name}.jpg").convert("RGB")
    k = max(1.0, W * 1.12 / im.width)               # 拡大は先に一度だけ (寄りでちらつかせない)
    return im if k == 1.0 else im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)


@lru_cache(maxsize=None)
def illust(name: str, h: int) -> Image.Image:
    im = Image.open(ASSETS / f"{name}.png").convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    return im.resize((max(1, round(im.width * h / im.height)), h), Image.LANCZOS)


@lru_cache(maxsize=None)
def photo_credit(name: str) -> str:
    row = next(r for r in json.loads((HERE / "credits.json").read_text(encoding="utf-8"))["photos"] if r["file"] == f"{name}.jpg")
    who = {"nihonbashi_snow": "歌川広重", "haibutsu_burn": "横河秋濤『開化乃入口』の挿絵", "haibutsu_bell": "田中長嶺"}.get(
        name, row["creator"].split("(")[0].strip()[:40])
    kind = "絵" if name in ("nihonbashi_snow", "haibutsu_burn", "haibutsu_bell") else "写真"
    return f"{kind}: {who} / Wikimedia Commons（{row['license'].replace('Public domain', 'パブリックドメイン')}）"


@lru_cache(maxsize=1)
def paper_bg() -> Image.Image:
    """図の背景。無地 (暗い濃淡は、書き出すと輪の縞になる)。"""
    return Image.new("RGB", (W, H), BG)


# ---------------------------------------------------------------- データと地図
@lru_cache(maxsize=1)
def stats() -> dict:
    return json.loads((CACHE / "joya_stats.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def mesh() -> dict:
    z = np.load(CACHE / "joya_gsi_mesh.npz")
    return {k: z[k] for k in z.files}


@lru_cache(maxsize=1)
def temples() -> tuple[np.ndarray, np.ndarray]:
    z = np.load(CACHE / "joya_gsi_temples.npz")
    return z["lon"], z["lat"]


@lru_cache(maxsize=2)
def rings(name: str) -> list[np.ndarray]:
    return [np.asarray(p[0], np.float32) for f in json.loads((CACHE / f"joya_jp_{name}.json").read_text(encoding="utf-8"))
            for p in f["geom"]["coordinates"]]


class MapView:
    """正距円筒 (基準の緯度で縦横比を合わせる)。中心と、画面の横幅が何 km かで決める。"""

    def __init__(self, lat: float, lon: float, width_km: float, cx: float = W / 2, cy: float = 470):
        self.k = W / width_km * 111.32          # 緯度 1 度の画素
        self.c = math.cos(math.radians(lat))
        self.lat, self.lon, self.cx, self.cy = lat, lon, cx, cy
        self.px_per_km = W / width_km

    def xy(self, lat, lon):
        return self.cx + (np.asarray(lon, float) - self.lon) * self.c * self.k, self.cy - (np.asarray(lat, float) - self.lat) * self.k

    def p(self, lat: float, lon: float) -> tuple[float, float]:
        x, y = self.xy(lat, lon)
        return float(x), float(y)


def japan_view(cx: float) -> MapView:
    """北海道から九州までが、題と字幕の間に収まる見え方。"""
    return MapView(38.3, 137.0, 3600, cx=cx, cy=462)


def base_map(view: MapView, detail: str = "hi") -> Image.Image:
    land, edge = Image.new("L", (W, H), 0), Image.new("L", (W, H), 0)
    dl, de = ImageDraw.Draw(land), ImageDraw.Draw(edge)
    for r in rings(detail):
        x, y = view.xy(r[:, 1], r[:, 0])
        if x.max() < -20 or x.min() > W + 20 or y.max() < -20 or y.min() > H + 20:
            continue
        pts = list(zip(x.tolist(), y.tolist()))
        dl.polygon(pts, fill=255)
        de.line(pts + pts[:1], fill=255, width=2)
    im = paper_bg().copy()
    im.paste(LAND, (0, 0, W, H), land.filter(ImageFilter.GaussianBlur(0.8)))
    im.paste(LINE, (0, 0, W, H), edge.filter(ImageFilter.GaussianBlur(0.6)).point(lambda v: int(v * 0.6)))
    return im


def mesh_map(base: Image.Image, view: MapView, codes: np.ndarray, colors, min_px: int = 1, glow: tuple[int, ...] = ()) -> Image.Image:
    """250 m マスを塗る。codes は 0 が塗らない、1.. が colors の番号。大きい番号が上に来る。"""
    m = mesh()
    x, y = view.xy(m["lat"], m["lon"])
    w = max(min_px, math.ceil(view.k * view.c / 320))
    h = max(min_px, math.ceil(view.k / 480))
    ok = (x > -w) & (x < W + w) & (y > -h) & (y < H + h) & (codes > 0)
    ix, iy, c = np.floor(x[ok] - w / 2 + 0.5).astype(int), np.floor(y[ok] - h / 2 + 0.5).astype(int), codes[ok].astype(np.uint8)
    grid = np.zeros((H, W), np.uint8)
    for dy in range(h):
        for dx in range(w):
            v = (ix + dx >= 0) & (ix + dx < W) & (iy + dy >= 0) & (iy + dy < H)
            np.maximum.at(grid, (iy[v] + dy, ix[v] + dx), c[v])
    arr = np.asarray(base).copy()
    lut = np.array([(0, 0, 0), *colors], np.uint8)
    arr[grid > 0] = lut[grid[grid > 0]]
    if glow:
        lit = np.where(np.isin(grid, glow)[..., None], np.array(BELL, np.uint8), 0).astype(np.uint8)
        bloom = np.asarray(Image.fromarray(lit).filter(ImageFilter.GaussianBlur(5)), np.float32)
        arr = np.clip(arr + bloom * 0.3, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def code_sound() -> np.ndarray:
    """1: 聞こえない (人が少ない)、2: 聞こえない、3: 屋外なら、4: 家の中でも (鐘から 5 m で 90 dB の場合)。"""
    m = mesh()
    return np.where(m["ok_in"], 4, np.where(m["ok_out"], 3, np.where(m["pop"] >= 350, 2, 1))).astype(np.uint8)


def code_dist() -> np.ndarray:
    """1: 1 km より遠い、2: 1 km 以内、3: 500 m 以内。"""
    d = mesh()["dist"]
    return np.where(d <= 500, 3, np.where(d <= 1000, 2, 1)).astype(np.uint8)


SOUND_COLORS = (SILENT_LO, SILENT, BELL, INDOOR)
DIST_COLORS = (SILENT_LO, mix(BG, TEMPLE, 0.55), TEMPLE)


def sound_map(view: MapView, detail: str = "hi", min_px: int = 1) -> Image.Image:
    return mesh_map(base_map(view, detail), view, code_sound(), SOUND_COLORS, min_px, glow=(3, 4))


def dist_map(view: MapView, detail: str = "hi", min_px: int = 1) -> Image.Image:
    return mesh_map(base_map(view, detail), view, code_dist(), DIST_COLORS, min_px)


def temple_points(view: MapView, order: str | None = None, within=None) -> Points:
    """画面に入る寺。order='north' は北から順、within=(lat, lon, km) はその円の中だけを中心から順に。"""
    lon, lat = temples()
    if within:
        la, lo, km = within
        d = np.hypot((lat - la) * 111.2, (lon - lo) * 111.2 * math.cos(math.radians(la)))
        sel = np.argsort(d)[: int((d <= km).sum())]
        lon, lat = lon[sel], lat[sel]
    x, y = view.xy(lat, lon)
    ok = (x > -5) & (x < W + 5) & (y > -5) & (y < H + 5)
    x, y = x[ok], y[ok]
    if order == "north":
        o = np.argsort(y)
        x, y = x[o], y[o]
    return Points(x, y)


# ---------------------------------------------------------------- 章
class Chapter:
    """1 章ぶんの声と時刻 (body/out/chNN/)。"""

    def __init__(self, num: int) -> None:
        self.num, self.dir = num, HERE / "out" / f"ch{num:02d}"
        meta = json.loads((self.dir / "lines.json").read_text(encoding="utf-8"))
        self.total, self.lines, self.voice = float(meta["total"]), meta["lines"], self.dir / "voice.wav"

    def at(self, i: int, word: str | None = None) -> float:
        """i 行目 (0 始まり) の頭の秒。word を渡すと、字幕の中のその言葉が読まれるころの秒 (その前の文字の読みの長さで見積もる)。

        言葉が行に無ければ止まる。語りを直したのに画が黙ってずれるのを防ぐため。
        """
        l = self.lines[i]
        if word is None:
            return l["start"]
        k = l["text"].find(word)
        if k < 0:
            raise KeyError(f"ch{self.num:02d} line {i}: {word!r} is not in {l['text']!r}")
        return said_at(l, k)

    def cut(self, i: int) -> float:
        """i 行目に合わせて場面を切り替える秒 (声の 0.2 秒前)。"""
        return 0.0 if i == 0 else self.lines[i]["start"] - 0.2


# 字幕。長い語りは読点で分け、80 px のまま 1 行ずつ、声に合わせて出す (farthest-from-station の body/common.py と同じ考え方)
BREAK = "はがをにでともへ"


def chunks(s: str, width, mw: float) -> list[str]:
    """1 行に収まる長さに分ける。句読点で切り、足りなければ助詞のあとで切る。数の途中では切らない。"""
    if "。" in s[:-1]:                      # 文の終わりでは必ず分ける
        i = s.index("。") + 1
        return chunks(s[:i], width, mw) + chunks(s[i:], width, mw)
    if width(s) <= mw:
        return [s]
    best = None
    for i in range(1, len(s)):
        c, nx = s[i - 1], s[i]
        if nx in "、。」』ーっゃゅょァィゥェォッャュョ" or c in "「『" or (c.isdigit() and nx.isdigit()) or \
                (s[max(0, i - 2):i] == "人に" and nx.isdigit()):        # 「5人に1人」も切らない
            continue
        run = all("ァ" <= x <= "ヿ" for x in (c, nx)) or all("一" <= x <= "鿿" for x in (c, nx))    # 片仮名の語、漢字の語の中
        hira = "ぁ" <= nx <= "ん"
        cost = 0 if c in "、。" else 9 if run else 1 if c in BREAK and not hira else \
            2 if c in "はがを" and nx not in BREAK else 3 if c == "の" and not hira else 4 if "ぁ" <= c <= "ん" and not hira else 9
        w0, w1 = width(s[:i]), width(s[i:])
        rows = math.ceil(w0 / mw) + math.ceil(w1 / mw)
        k = ((cost > 3) + (cost > 4), min(i, len(s) - i) < 6, rows, cost, abs(w0 - w1))
        if w0 <= mw or w1 <= mw or rows > 2:
            best = min(best, (k, i)) if best else (k, i)
    i = best[1]
    return chunks(s[:i], width, mw) + chunks(s[i:], width, mw)


def spoken_len(s: str) -> float:
    """声の長さの目安。数字は読むと長く、漢字は仮名のおよそ 2 倍。"""
    return sum(3.0 if c.isdigit() else 1.6 if c in "、。" else 1.0 if "ぁ" <= c <= "ヿ" else 0.2 if c in "「」・." else 1.9 for c in s)


def said_at(l: dict, k: int) -> float:
    """行 l の k 文字目を言い始める秒。読みの長さで見積もり、VOICEVOX のアクセント句の頭に合わせる。

    直前が句読点なら、声が間を置いたあとの句の頭だけから選ぶ。
    """
    if k == 0:
        return l["start"]
    head = l["text"][:k]
    g = l["dur"] * spoken_len(head) / spoken_len(l["text"])
    seps = re.findall(r"[/、？]", l["kana"].rstrip("？"))
    assert len(seps) == len(l["phrases"]) - 1, l["text"]
    ps = [p[1] for p, sep in zip(l["phrases"][1:], seps) if sep != "/" or head[-1] not in "、。"] or [p[1] for p in l["phrases"]]
    near = min(ps, key=lambda u: abs(u - g))
    return l["start"] + (near if abs(near - g) < 1.2 else g)


def cues(lines: list[dict]) -> list[tuple[float, float, str]]:
    """[(始まり, 終わり, 1 行の字幕)]。lines は text、start、dur、kana、phrases を持つ。"""
    out = []
    for l in lines:
        cs = chunks(l["text"], lambda s: tw(s, SUB), W - 90)
        k, ts = 0, [l["start"] - 0.05]
        for c in cs[:-1]:
            k += len(c)
            ts.append(said_at(l, k) - 0.06)
        ts.append(l["start"] + l["dur"] + 0.2)
        assert all(b - a > 0.8 for a, b in zip(ts, ts[1:])), f"字幕が 0.8 秒より短い: {cs} {ts}"
        out += list(zip(ts, ts[1:], cs))
    return out


def subtitles(c: Canvas, t: float, rows: list[tuple[float, float, str]]) -> None:
    for a, b, s in rows:
        if a <= t < b:
            w = tw(s, SUB)
            c.rect(W / 2 - w / 2 - 26, 928, W / 2 + w / 2 + 26, 1036, PANEL, 0.88, 10)
            c.text(W / 2, 982, s, SUB, WHITE, "bold", "mm", 1.0, 3)
            return


def credit_bar(c: Canvas, s: str) -> None:
    c.rect(0, H - 36, W, H, PANEL)
    size = 20
    while size > 14 and tw(s, size) > W - 40:
        size -= 1
    c.text(W / 2, H - 18, s, size, SILVER, "bold", "mm", small=True)


class Renderer:
    """命令の列を絵にする。前のコマと同じ所までは控えから続ける。"""

    def __init__(self) -> None:
        self.prev: list[tuple] = []
        self.prev_im: Image.Image | None = None
        self.snap: Image.Image | None = None
        self.snap_n = 0

    @staticmethod
    def same(a: tuple, b: tuple) -> bool:
        return len(a) == len(b) and all(x is y or (not isinstance(x, np.ndarray) and not isinstance(x, Image.Image) and x == y)
                                        for x, y in zip(a, b))

    def draw(self, ops: list[tuple]) -> Image.Image:
        n = 0
        while n < len(ops) and n < len(self.prev) and self.same(ops[n], self.prev[n]):
            n += 1
        if self.prev_im is not None and n == len(ops) == len(self.prev):
            return self.prev_im
        if self.snap is not None and self.snap_n <= n:
            im, k = self.snap.copy(), self.snap_n
        else:
            im, k, self.snap = Image.new("RGB", (W, H), BG), 0, None
        for i in range(k, len(ops)):
            if i == n and n > self.snap_n * (self.snap is not None):
                self.snap, self.snap_n = im.copy(), n
            fn, *args = ops[i]
            fn(im, *args)
        self.prev, self.prev_im = ops, im
        return im


def scene_at(scenes, t: float):
    """scenes は (始まりの秒, 関数, 出典) の列。t の場面を返す。"""
    cur = scenes[0]
    for s in scenes:
        if t >= s[0]:
            cur = s
    return cur


def check(ops, total: float, name: str) -> int:
    """0.5 秒ごとに、文字どうしの重なり、画面の端へのはみ出し、字幕の場所への入り込みを探す。"""
    bad = {}
    for i in range(int(total * 2)):
        t, seen = i / 2, []
        for fn, *a in ops(t)[:-2]:          # 最後の 2 つは出典の帯
            if fn in (_bg, _wipe, _blend):
                seen = []               # 背景で隠れた字は数えない
            if fn is not _text or a[7] < 0.3 or not a[2].strip():
                continue
            x, y, s, size, _, kind, anchor = a[:7]
            l, tp, rt, bt = font(kind, size).getbbox(s, anchor=anchor)
            seen.append((x + l, y + tp, x + rt, y + bt, s, size))
        for k, (x0, y0, x1, y1, s, size) in enumerate(seen):
            sub = size == SUB and 928 < y0
            if x0 < 20 or x1 > W - 20 or y0 < 8:
                bad.setdefault(("端", s), t)
            if not sub and y1 > FLOOR:
                bad.setdefault(("字幕の場所", s), t)
            for u0, v0, u1, v1, z, _ in seen[k + 1:]:
                if min(x1, u1) - max(x0, u0) > 4 and min(y1, v1) - max(y0, v0) > 4 and z != s:
                    bad.setdefault(("重なり", s, z), t)
    for k, t in bad.items():
        print(f"{name} {t:6.1f} 秒 {k}")
    print(f"{name}: {len(bad)} 件", flush=True)
    return 1 if bad else 0


def run(num: int, build) -> None:
    """章の render.py の入口。build(ch) は scenes [(始まりの秒, fn(c, t), 出典の帯), ...] を返す。

    python3 body/chNN/render.py            candidates/chNN.mp4 を書く
    python3 body/chNN/render.py --stills   場面ごとに 1 枚ずつ candidates/stills.jpg に並べる
    python3 body/chNN/render.py --check    文字の重なり、はみ出し、字幕の場所への入り込みを探す
    python3 body/chNN/render.py --at 12.5  その秒の 1 枚を candidates/at.jpg に書く
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--at", type=float)
    ap.add_argument("--check", action="store_true", help="文字の重なりと、はみ出しを探す")
    a = ap.parse_args()
    ch = Chapter(num)
    scenes = build(ch)
    assert [s[0] for s in scenes] == sorted(s[0] for s in scenes) and scenes[0][0] == 0, "scenes out of order"
    dst = HERE / f"ch{num:02d}" / "candidates"
    dst.mkdir(parents=True, exist_ok=True)
    rows = cues(ch.lines)

    def ops(t: float) -> list[tuple]:
        c = Canvas()
        _, fn, credit = scene_at(scenes, t)
        fn(c, t)
        subtitles(c, t, rows)
        credit_bar(c, credit)
        return c.ops

    if a.check:
        raise SystemExit(check(ops, ch.total, f"ch{num:02d}"))
    r = Renderer()
    if a.at is not None:
        r.draw(ops(a.at)).save(dst / "at.jpg", quality=92)
        return
    if a.stills:
        ends = [s[0] for s in scenes[1:]] + [ch.total]
        ts = [t for s, e in zip(scenes, ends) for t in ([s[0] + (e - s[0]) * 0.45] if e - s[0] > 9 else []) + [e - 0.4]]
        cols = 3
        sheet = Image.new("RGB", (cols * 640, math.ceil(len(ts) / cols) * 360))
        for i, t in enumerate(ts):
            sheet.paste(r.draw(ops(t)).resize((640, 360), Image.LANCZOS), (i % cols * 640, i // cols * 360))
        sheet.save(dst / "stills.jpg", quality=88)
        print(f"ch{num:02d}: {len(ts)} stills", flush=True)
        return
    mp4 = dst / f"ch{num:02d}.mp4"
    part = ch.dir / f"ch{num:02d}.part.mp4"     # candidates/ には、できあがってから移す
    ff = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
    p = subprocess.Popen(
        [ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-i", str(ch.voice), "-c:v", "libx264", "-preset", os.environ.get("X264_PRESET", "medium"), "-crf", "18",
         "-pix_fmt", "yuv420p", "-g", "60", "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-ac", "2",
         "-movflags", "+faststart", str(part)], stdin=subprocess.PIPE)
    last, raw = None, b""
    for i in range(round(ch.total * FPS)):
        im = r.draw(ops(i / FPS))
        if im is not last:
            last, raw = im, im.tobytes()
        p.stdin.write(raw)
    p.stdin.close()
    if p.wait():
        raise RuntimeError(f"ffmpeg failed: {p.returncode}")
    part.replace(mp4)
    print(f"ch{num:02d}: {ch.total:.1f} s -> {mp4.relative_to(REPO)}", flush=True)
