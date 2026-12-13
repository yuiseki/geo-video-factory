"""Body section 10: the three limits of the calculation (clear-sky day, trees and viaducts counted as walls, 1.5 m instead
of the law's planes). Cards and simple figures, no map. Narration is cached in out/sec10_limits/. Writes out/sec10_limits.mp4.

    cd body && uv run --no-project -q --with numpy --with shapely --with pyproj --with matplotlib --with pillow python sec10_limits.py
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "opening"))
import render_openings as ro  # noqa: E402
from render_openings import BG, SHADE, SUN, ease, outline, render  # noqa: E402

# The narration alone is read differently from the caption (spoken() runs on the narration only).
ro.SPEECH["日照"] = "ニッショウ"
ro.SPEECH["別表"] = "別表"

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




def counter(f, k):
    outline(f.text(0.97, 0.95, f"{k}/3", color="white", fontsize=44, weight="black", ha="right", va="center"), 44)


def s0(f, u, l):
    ax = canvas(f)
    p = ease(u / 0.2)
    card(ax, 9.6, 5.5, 4.0 + 8.4 * p, 4.2)
    if p > 0.8:
        say(ax, 9.6, 6.3, "この計算の", 60)
        say(ax, 9.6, 4.5, "限界は 3 つ", 84, color=SUN)
    caption(f, l)


def s1(f, u, l):
    ax = canvas(f)
    x0, per = 3.2, 1.1                                   # 1.1 units per hour: 9 h 45 min = 10.7 units
    a = ease(u / 0.3); b = ease((u - 0.3) / 0.4)
    say(ax, x0, 8.7, "冬至の昼の長さ", 52, ha="left")
    say(ax, x0 + 7.0, 8.7, "日の出 6:47 から日の入り 16:32", 34, ha="left")
    ax.add_patch(ro.plt.Rectangle((x0, 6.6), 9.75 * per * a, 1.2, fc=SUN, ec="none", zorder=4))
    if a > 0.99:
        say(ax, x0 + 9.75 * per + 0.3, 7.2, "9 時間 45 分", 48, ha="left")
    if u > 0.3:
        say(ax, x0, 5.0, "日照時間の平年値 (気象庁)", 52, ha="left")
        ax.add_patch(ro.plt.Rectangle((x0, 3.2), 5.9 * per * b, 1.2, fc=SUN, ec="none", zorder=4))
        if b > 0.99:
            say(ax, x0 + 5.9 * per + 0.3, 3.8, "約 5.9 時間", 48, ha="left")
    counter(f, 1)
    caption(f, l)


def tree(ax, x, fill):
    from matplotlib.patches import Circle, Rectangle
    ax.add_patch(Rectangle((x - 0.12, 2.4), 0.24, 2.2, fc=GREY, ec="none", zorder=4))
    ax.add_patch(Circle((x, 5.4), 1.2, fc=GREY, ec="none", zorder=4))
    if fill:
        ax.add_patch(Rectangle((x - 1.2, 2.4), 2.4, 3.0, fc=SHADE, ec="#8fa0ff", lw=2, hatch="//", alpha=fill, zorder=3))


def viaduct(ax, x, fill):
    from matplotlib.patches import Rectangle
    ax.add_patch(Rectangle((x - 2.8, 4.7), 5.6, 0.7, fc=GREY, ec="none", zorder=4))
    for px in (x - 2.2, x + 2.2 - 0.3):
        ax.add_patch(Rectangle((px, 2.4), 0.3, 2.3, fc=GREY, ec="none", zorder=4))
    if fill:
        ax.add_patch(Rectangle((x - 2.8, 2.4), 5.6, 2.3, fc=SHADE, ec="#8fa0ff", lw=2, hatch="//", alpha=fill, zorder=3))


def s2(f, u, l):
    ax = canvas(f)
    ax.plot([0.8, 18.4], [2.4, 2.4], color=EDGE, lw=4, zorder=3)
    fill = ease((u - 0.35) / 0.3)
    tree(ax, 5.2, fill)
    viaduct(ax, 13.2, fill)
    say(ax, 5.2, 7.6, "木", 52); say(ax, 13.2, 7.6, "高架", 52)
    if fill > 0.9:
        say(ax, 9.2, 9.5, "点群は、下まで壁として数える", 48)
    if u > 0.7:
        say(ax, 9.2, 8.5, "実際より、日陰の側に寄る", 48)
    counter(f, 2)
    caption(f, l)


def s3(f, u, l):
    from matplotlib.patches import Rectangle, Circle
    ax = canvas(f)
    g, k = 2.3, 0.85                                   # ground y, units per metre
    for x0, x1 in ((0.8, 8.6), (10.6, 18.4)):
        ax.plot([x0, x1], [g, g], color=EDGE, lw=4, zorder=3)
    say(ax, 4.7, 9.7, "この動画の測り方", 46)
    say(ax, 14.0, 9.7, "法律の測り方", 46)
    # left: a person; the video measures at their eye height
    px = 3.0
    ax.add_patch(Circle((px, g + 1.7 * k - 0.25), 0.25, fc=GREY, ec="none", zorder=4))
    ax.plot([px, px], [g + 1.7 * k - 0.5, g + 0.8 * k], color=GREY, lw=7, zorder=4, solid_capstyle="round")
    ax.plot([px, px - 0.3], [g + 0.8 * k, g], color=GREY, lw=7, zorder=4, solid_capstyle="round")
    ax.plot([px, px + 0.3], [g + 0.8 * k, g], color=GREY, lw=7, zorder=4, solid_capstyle="round")
    a = ease(u / 0.25)
    if a > 0.01:
        ax.add_patch(Rectangle((1.2, g + 1.5 * k - 0.06), 7.0 * a, 0.12, fc=SUN, ec="none", zorder=5))
        if a > 0.99:
            say(ax, 5.2, g + 1.5 * k + 0.55, "1.5 m", 52, color=SUN, ha="left")
            say(ax, 4.7, 8.5, "歩道に立つ人の目の高さ", 36)
    b = ease((u - 0.3) / 0.5)
    for i, h in enumerate((1.5, 4.0, 6.5)):
        if b > i / 3:
            ax.add_patch(Rectangle((12.2, g + h * k - 0.06), 6.0, 0.12, fc=EDGE, ec="none", zorder=5))
            say(ax, 11.9, g + h * k, f"{h:g} m", 46, ha="right")
    if b > 0.95:
        say(ax, 14.9, 8.5, "地面から 3 つの高さの面", 36)
    counter(f, 3)
    caption(f, l)


def _credit(fig, extra=None):
    fig.text(0.5, 0.012, ro.CREDIT + (f"、{extra}" if extra else ""), color="#9aa6c8", fontsize=11.5, ha="center", va="bottom")


ro.credit = _credit      # this credit line is longer than the default 14 pt allows


def main():
    ro.CREDIT = ("国立天文台 暦計算室 (東京 2026年12月22日の昼の長さ)、気象庁 過去の気象データ (東京 12月22日の日照時間 平年値)、建築基準法 別表第四、"
                 "3D 点群: 東京都デジタルツイン実現プロジェクト (2024)、VOICEVOX:雀松朱司")
    lines = [
        "最後に、この計算の限界を3つ、お伝えします。",
        "1つめ。計算したのは、雲のない、晴れた冬至の日です。気象庁の平年値では、冬至のころの東京の日照時間は、約5.9時間。昼の長さの、約6割です。",
        "2つめ。3D点群は、上から見た形なので、木や高架の下も、壁として数えています。実際より、日陰の側に寄った数字です。",
        "3つめ。法律の日影は、敷地から離れた決まった範囲で、地面から1.5メートル、4メートル、6.5メートルの高さの面で測ります。"
        "この動画は、歩道に立つ人の目の高さ、1.5メートルで測ったもので、法律の測り方そのものではありません。",
    ]
    return render("sec10", lines, [s0, s1, s2, s3], out=HERE / "out" / "sec10_limits", mp4=HERE / "out" / "sec10_limits.mp4")


if __name__ == "__main__":
    sys.exit(main())
