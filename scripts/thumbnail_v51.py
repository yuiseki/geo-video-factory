"""地理異変探索室 v5.1。v5 の 3 案の型のまま、見出しを大きくし、読めない小さい字をなくす。

字が決まりより小さくなる見出しは、縮めずに ValueError で止める。言葉を短くすること。
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from thumbnail_v5 import INK, LANCZOS, ROOT, SANS, SERIF, SIZE, fade, save_set, stamp

__all__ = ["INK", "RED", "YELLOW", "ROOT", "SIZE", "fit", "paper", "observe", "ask", "label", "save_set"]

# お嬢様の絶対の決まり (2026-12-23)。強調の字は純色だけ。近い色に「調整」しない。
RED = "#ff0000"  # 明るい背景の強調。255,0,0
YELLOW = "#ffff00"  # 暗い背景の強調。255,255,0
HEADLINE_COLOURS = (INK, "white", RED, YELLOW)
DARK = "#191918"
MIN_HEADLINE = 150  # 1280 幅での px。一覧の幅 168 px に縮めて約 20 px
MIN_LABEL = 72


def fit(s, width, size, font=SANS):
    """幅に収まる最大の字の大きさ。MIN_HEADLINE を下回るなら止める。"""
    size = min(size, int(size * width / ImageFont.truetype(font, size).getlength(s)))
    if size < MIN_HEADLINE:
        raise ValueError(f"見出し「{s}」は {size}px になる。{MIN_HEADLINE}px 以上になるよう短くする")
    return size


def column(d, x, y, s, size, fill):
    """縦書きの 1 列。字の墨ではなく枠をそろえ、「ー」などは縦書き用の字形にする。"""
    f = ImageFont.truetype(SERIF, size, layout_engine=ImageFont.Layout.RAQM)
    for i, c in enumerate(s):
        # 1 字ずつ em の枠に置く。CJK の枠は、基線の上 0.88 em から下 0.12 em まで。
        d.text((x - size / 2, y + i * size + 0.88 * size), c, fill, f, anchor="ls", features=["vert"])


def paper(first, second, figure, seal=(1175, 104)):
    """A 調査記録。右の列 first (墨) と左の列 second (真っ赤) を縦書きにする。各 4 文字まで。

    印の中心 seal は、図版の空いた所へ動かせる (日本全図なら左上の (533, 104))。
    """
    longest = max(len(first), len(second))
    if longest > 4:
        raise ValueError("縦書きは 1 列 4 文字まで")
    noise = np.random.default_rng(20).normal(0, 4, (720, 1280, 1))
    im = Image.fromarray((noise + [239, 231, 211]).astype("uint8"))
    d = ImageDraw.Draw(im)
    for x, s, col in ((345, first, INK), (125, second, RED)):
        size = 204 if longest <= 3 else 160 if s is first else 168
        column(d, x, 28, s, size, col)
    im.paste(figure.convert("RGB").resize((800, 668), LANCZOS), (454, 26))
    d.rectangle((454, 26, 1253, 693), outline=INK, width=3)
    stamp(im, centre=seal, size=120, color=(181, 37, 26))
    return im


def observe(im, *lines, font=SERIF):
    """B 異変観測。左に 2 行まで。最後の行が真っ黄色。主役は画の右側 (x 900 以上) に置く。"""
    if not 1 <= len(lines) <= 2:
        raise ValueError("見出しは 2 行まで")
    im = fade(im.convert("RGB").resize(SIZE, LANCZOS))
    d = ImageDraw.Draw(im)
    y = 40
    for i, s in enumerate(lines):
        last = i == len(lines) - 1
        size = fit(s, 860, 250 if last else 200, font)
        d.text((38, y), s, YELLOW if last else "white", ImageFont.truetype(font, size), anchor="lt",
               stroke_width=10, stroke_fill=DARK)
        y += size + 40
    stamp(im, centre=(105, 630), size=125, color=(243, 63, 47))
    return im


def ask(im, *words, seal=(95, 630)):
    """C 地理ミステリー。上に横 1 行。words は (文, 色)。主役は画の下側 (y 290 以上) に置く。印は seal で空いた所へ動かせる。"""
    for _, col in words:
        if col not in HEADLINE_COLOURS:
            raise ValueError(f"見出しの色 {col} は使えない。使えるのは {HEADLINE_COLOURS} だけ")
    im = fade(im.convert("RGB").resize(SIZE, LANCZOS), False)
    f = ImageFont.truetype(SANS, fit("".join(s for s, _ in words), 1210, 210))
    x = (1280 - sum(f.getlength(s) for s, _ in words)) / 2
    d = ImageDraw.Draw(im)
    for s, col in words:
        d.text((x, 122), s, col, f, anchor="lm")
        x += f.getlength(s)
    stamp(im, centre=seal, size=125)
    return im


def label(im, x, y, s, size=80):
    """地図の地名。1 枚に 2 つまで。"""
    if size < MIN_LABEL:
        raise ValueError(f"地名は {MIN_LABEL}px 以上にする")
    ImageDraw.Draw(im).text((x, y), s, "white", ImageFont.truetype(SANS, size), anchor="mm",
                            stroke_width=7, stroke_fill=INK)
