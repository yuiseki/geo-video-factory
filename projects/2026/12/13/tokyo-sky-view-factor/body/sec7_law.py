"""Body section 7: why the calculation is 8:00 to 16:00 on the winter solstice (建築基準法 日影規制, 真太陽時).
Cards and clocks only, no map. Narration is cached in out/sec7_law/. Writes out/sec7_law.mp4.

    cd body && uv run --no-project -q --with numpy --with shapely --with pyproj --with matplotlib --with pillow python sec7_law.py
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
ro.SPEECH["日影規制"] = "ニチエイ規制"
ro.SPEECH["日影"] = "ニチエイ"
ro.SPEECH["真太陽時"] = "シンタイヨオジ"

CARD, EDGE, GREY = "#25252d", "#8a93b8", "#c9d2e8"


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


def dial(ax, cx, cy, r, sector=None):
    """A 12-hour dial. `sector` = fraction of the 8:00 to 16:00 span to colour (clockwise from 8)."""
    from matplotlib.patches import Circle, Wedge
    ax.add_patch(Circle((cx, cy), r, fc=CARD, ec=EDGE, lw=4, zorder=2))
    if sector:
        a0 = 210.0                                   # 8 o'clock, in degrees counter-clockwise from 3 o'clock
        ax.add_patch(Wedge((cx, cy), r * 0.98, a0 - 240 * sector, a0, fc=SUN, ec="none", alpha=0.9, zorder=3))
    for h in range(12):
        a = math.radians(90 - 30 * h)
        ax.plot([cx + r * 0.86 * math.cos(a), cx + r * 0.96 * math.cos(a)],
                [cy + r * 0.86 * math.sin(a), cy + r * 0.96 * math.sin(a)], color="white", lw=3, zorder=5)


def hands(ax, cx, cy, r, hh, mm):
    for ang, ln, lw in ((90 - (hh % 12 + mm / 60) * 30, 0.52, 9), (90 - mm * 6, 0.80, 5)):
        a = math.radians(ang)
        ax.plot([cx, cx + r * ln * math.cos(a)], [cy, cy + r * ln * math.sin(a)], color="white", lw=lw,
                solid_capstyle="round", zorder=7)
    ax.scatter([cx], [cy], s=160, color="white", zorder=8)


def s0(f, u, l):
    ax = canvas(f)
    cx, cy, r = 6.2, 6.0, 3.3
    p = ease((u - 0.25) / 0.6)
    dial(ax, cx, cy, r, sector=p)
    for h, lab in ((8, "8時"), (16, "16時")):
        a = math.radians(90 - 30 * h)
        outline(say(ax, cx + (r + 0.9) * math.cos(a), cy + (r + 0.75) * math.sin(a), lab, 44), 44)
    say(ax, 13.4, 6.9, "冬至の日の", 52)
    say(ax, 13.4, 5.7, "8時から16時", 66, color=SUN)
    say(ax, 13.4, 4.5, "を計算した", 52)
    caption(f, l)


def s1(f, u, l):
    ax = canvas(f)
    a = ease(u / 0.25)
    if a > 0.01:
        card(ax, 9.6, 8.55, 9.4, 1.5)
        say(ax, 9.6, 8.55, "建築基準法 第56条の2", 56)
    if u > 0.3:
        card(ax, 9.6, 5.4, 16.2, 3.4)
        say(ax, 9.6, 6.15, "冬至日の真太陽時による", 66)
        say(ax, 9.6, 4.65, "午前八時から午後四時まで", 66, color=SUN)
    caption(f, l)


def s2(f, u, l):
    ax = canvas(f)
    ease_in = ease(u / 0.15)
    # left: true solar time 12:00; right: the clock 11:39 (its hands run 11:00 to 11:39)
    dial(ax, 3.9, 6.3, 2.7)
    hands(ax, 3.9, 6.3, 2.7, 12, 0)
    say(ax, 3.9, 2.85, "真太陽時 12:00", 46)
    rx = 15.3
    if u > 0.25:
        dial(ax, rx, 6.3, 2.7)
        m = float(np.interp(ease((u - 0.3) / 0.35), [0, 1], [0, 39]))
        hands(ax, rx, 6.3, 2.7, 11, m)
        say(ax, rx, 2.85, "時計 11:39" if m > 38.5 else "時計", 46)
    # centre: the sun due south at the highest point of the day
    from matplotlib.patches import Circle
    ax.plot([7.3, 11.9], [4.2, 4.2], color=EDGE, lw=4, zorder=3)
    ax.add_patch(Circle((9.6, 6.6), 0.6, fc=SUN, ec="none", zorder=4))
    for k in range(12):
        t = math.radians(30 * k)
        ax.plot([9.6 + 0.85 * math.cos(t), 9.6 + 1.15 * math.cos(t)], [6.6 + 0.85 * math.sin(t), 6.6 + 1.15 * math.sin(t)],
                color=SUN, lw=4, zorder=4)
    ax.plot([9.6, 9.6], [4.2, 5.7], color=SUN, lw=2.5, ls="--", zorder=3)
    say(ax, 9.6, 3.6, "南", 44)
    say(ax, 9.6, 8.55, "太陽が真南に来る", 44)
    if u > 0.72:
        say(ax, 9.6, 9.75, "真太陽時は時計より 約 20 分 進んでいる", 40)
    caption(f, l)


def s3(f, u, l):
    ax = canvas(f)
    p = ease(u / 0.2)
    card(ax, 9.6, 5.5, 5.0 + 11.4 * p, 5.6)
    if p > 0.8:
        say(ax, 9.6, 7.1, "商業地域は", 78)
        say(ax, 9.6, 5.5, "日影規制の", 78)
        say(ax, 9.6, 3.9, "対象外 (原則)", 78, color=SUN)
    caption(f, l)


def main():
    ro.CREDIT = ("建築基準法 第56条の2、国土交通省『建築基準法(集団規定)』、国立天文台 暦計算室 (東京 2026年12月22日の南中 11:39)、"
                 "VOICEVOX:雀松朱司")
    lines = [
        "ところで、この動画の計算は、なぜ冬至の8時から16時なのでしょうか。",
        "建築基準法の日影規制が、冬至の日の、真太陽時の8時から16時までの日影を測るからです。この動画も、同じ時間で計算しました。",
        "真太陽時は、太陽が真南に来る時刻を、12時とする時刻です。2026年の冬至の東京では、太陽が真南に来るのは、時計で11時39分。"
        "画面の時刻は、時計より約20分進んでいます。",
        "ちなみに、駅前に多い商業地域は、原則として、この日影規制の対象外です。",
    ]
    return render("sec7", lines, [s0, s1, s2, s3], out=HERE / "out" / "sec7_law", mp4=HERE / "out" / "sec7_law.mp4")


if __name__ == "__main__":
    sys.exit(main())
