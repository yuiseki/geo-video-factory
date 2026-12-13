"""Body section 11: the ending (station to visit, subscribe and like, the call for ideas). Cards only.
Narration is cached in out/sec11_ending/. Writes out/sec11_ending.mp4.

    cd body && uv run --no-project -q --with numpy --with shapely --with pyproj --with matplotlib --with pillow python sec11_ending.py
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "opening"))
import render_openings as ro  # noqa: E402
from render_openings import BG, SUN, ease, outline, render  # noqa: E402

# The narration alone is read differently from the caption (spoken() runs on the narration only).

CARD, EDGE, GREY = "#1a2650", "#8a93b8", "#c9d2e8"


def _wrap2(text, width=40):
    if len(text) <= width:
        return text
    cuts = [i + 1 for i, c in enumerate(text) if c in "。、" and i + 1 < len(text)]
    n = 2 if len(text) <= 78 else 3
    best, score = None, None
    for a in cuts:
        for b in (cuts if n == 3 else [len(text)]):
            if n == 3 and b <= a:
                continue
            parts = [text[:a], text[a:b]] + ([text[b:]] if n == 3 else [])
            m = max(map(len, parts))
            if score is None or m < score:
                best, score = parts, m
    return "\n".join(best) if best else text


def caption(fig, text):
    t = _wrap2(text)
    size = 32 if t.count("\n") < 2 else 28
    outline(fig.text(0.5, 0.09 if size == 32 else 0.10, t, color="white", fontsize=size, weight="bold", ha="center",
                     va="center", linespacing=1.3), size)


def canvas(fig):
    """One axes over the whole frame in units of 0.1 inch: x 0..19.2, y 0..10.8 (y up)."""
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_facecolor(BG)
    ax.set_xlim(0, 19.2); ax.set_ylim(0, 10.8); ax.axis("off")
    return ax


def card(ax, cx, cy, w, h, fc=CARD, ec=EDGE, lw=3):
    ax.add_patch(ro.plt.matplotlib.patches.FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.3",
                                                          fc=fc, ec=ec, lw=lw, zorder=2))


def say(ax, x, y, s, size, color="white", ha="center", va="center", **kw):
    return ax.text(x, y, s, color=color, fontsize=size, weight="black", ha=ha, va=va, zorder=6, linespacing=1.25, **kw)




def s0(f, u, l):
    ax = canvas(f)
    p = ease(u / 0.2)
    card(ax, 9.6, 5.6, 6.0 + 9.0 * p, 5.8)
    if p > 0.8:
        say(ax, 9.6, 7.5, "冬至の日だまり 1 位", 52)
        say(ax, 9.6, 5.7, "日暮里駅", 96)
        say(ax, 9.6, 3.7, "8.0 時間", 84, color=SUN)
    caption(f, l)


def s1(f, u, l):
    ax = canvas(f)
    for i, (cx, t) in enumerate(((5.6, "チャンネル登録"), (14.0, "高評価"))):
        p = ease((u - 0.15 - 0.2 * i) / 0.2)
        if p > 0.01:
            card(ax, cx, 5.6, 3.0 + 5.2 * p, 3.6)
            if p > 0.8:
                say(ax, cx, 5.6, t, 56)
    caption(f, l)


def s2(f, u, l):
    ax = canvas(f)
    p = ease(u / 0.2)
    card(ax, 9.6, 5.6, 6.0 + 10.4 * p, 5.0)
    if p > 0.8:
        say(ax, 9.6, 6.7, "こんな地理の調査も してほしい", 56)
        say(ax, 9.6, 4.6, "アイデアは コメント欄へ", 62, color=SUN)
    caption(f, l)


def main():
    ro.CREDIT = "VOICEVOX:雀松朱司"
    lines = [
        "冬至の駅前で日に当たりたいなら、日暮里駅の南改札口を出て、歩いてみてください。",
        "この動画が面白いと思ったら、チャンネル登録と、高評価を、よろしくお願いします。",
        "こんな地理の調査もしてほしい、というアイデアがあったら、ぜひコメント欄に書いてください。",
    ]
    return render("sec11", lines, [s0, s1, s2], out=HERE / "out" / "sec11_ending", mp4=HERE / "out" / "sec11_ending.mp4")


if __name__ == "__main__":
    sys.exit(main())
