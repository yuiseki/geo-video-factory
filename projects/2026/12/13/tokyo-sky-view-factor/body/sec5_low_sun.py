"""Section 5 (structure.md): why the winter station fronts are so shaded. A side view of a 100 m building under the
solstice sun: 30.9 degrees at noon (国立天文台, Tokyo 2026-12-22; trivia 12), a shadow 1.67 times its height, and at
8:00 true solar time 8.1 degrees and 7.0 times (computed for 35.66 N, close to Setagaya's table for 36 N: 7.22; trivia
13). The summer-solstice noon sun (about 78 degrees, computed) stays as a faint ghost for scale.
Writes out/sec5_low_sun.mp4."""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "opening"))
import render_openings as ro  # noqa: E402
from render_openings import BG, SHADE, SUN, caption, ease, outline, render  # noqa: E402

LAT, DEC = 35.6581, -23.44
TALL = 100.0                       # the building, m
X0, X1 = -120.0, 800.0             # ground shown, m from the building's north face


def sun_el(hour_angle):
    s = (math.sin(math.radians(LAT)) * math.sin(math.radians(DEC))
         + math.cos(math.radians(LAT)) * math.cos(math.radians(DEC)) * math.cos(math.radians(hour_angle)))
    return math.degrees(math.asin(s))


NOON, EIGHT, SUMMER = sun_el(0), sun_el(-60), 90 - LAT + 23.44


def side(fig, el, label=None, ghost=False, tag=None):
    """The building (south of x=0), the ground, the sun at `el` degrees to the south, the shadow to the north."""
    ax = fig.add_axes([0.03, 0.20, 0.94, 0.70]); ax.set_facecolor(BG)
    ax.set_xlim(X1, -330)          # north on the left, the sun on the right (south)
    ax.set_ylim(-45, 275); ax.set_aspect("equal"); ax.axis("off")
    ax.plot([X1, -330], [0, 0], color="#8a93b8", lw=3, zorder=2)
    ax.add_patch(ro.plt.Rectangle((-40, 0), 40, TALL, color="#c9d2e8", zorder=4))
    outline(ax.text(-48, TALL / 2, "高さ\n100 m", color="white", fontsize=30, weight="bold", ha="left", va="center",
                    linespacing=1.2, zorder=6), 30)
    R = 240                         # the sun drawn this far from the roof edge, along the ray
    if ghost:
        gx, gy = -R * math.cos(math.radians(SUMMER)), TALL + R * math.sin(math.radians(SUMMER)) * 0.72
        ax.plot([0, gx], [TALL, gy], color="#6b7399", lw=2, ls="--", zorder=3)
        ax.text(gx - 10, gy, "夏至 約 78°", color="#8a93b8", fontsize=26, ha="left", va="center")
    shadow = TALL / math.tan(math.radians(el))
    tip = min(shadow, X1)
    ax.add_patch(ro.plt.Rectangle((0, -9), tip, 9, color=SHADE, zorder=3))
    sx, sy = -R * math.cos(math.radians(el)), TALL + R * math.sin(math.radians(el))
    sy = min(sy, 255)
    ax.plot([sx, tip], [sy, TALL - TALL * tip / shadow], color=SUN, lw=3, zorder=5)
    ax.scatter([sx], [sy], s=2600, color=SUN, zorder=6)
    outline(ax.text(sx, sy - 22, f"{el:.1f}°", color=SUN, fontsize=44, weight="black", ha="center", va="top",
                    zorder=7), 44)
    if label:
        outline(ax.text(tip / 2, -18, label, color="white", fontsize=38, weight="black", ha="center", va="top",
                        zorder=7), 38)
    if tag:
        outline(fig.text(0.05, 0.90, tag, color="white", fontsize=52, weight="black", va="center"), 52)
    return shadow


def main():
    ro.CREDIT = "太陽の高さ: 国立天文台 暦計算室 (東京 2026年12月22日の南中高度 30.9°、朝 8 時は計算)、VOICEVOX:雀松朱司"
    lines = [
        "なぜ、冬の駅前には、日陰がこんなに多いのでしょうか。冬至のお昼、東京の太陽の高さは、30.9度しかありません。",
        "この低い太陽では、建物の影は、お昼でも高さの約1.7倍。100メートルのビルなら、170メートル近い影を落とします。",
        "朝8時には、影は高さの約7倍。100メートルのビルの影が、700メートル先まで届きます。",
        "冬の駅前のビル街で、日だまりは、それだけ貴重なのです。",
    ]

    def s0(f, u, l):     # the sun sinks from the summer noon to the winter noon
        side(f, float(np.interp(ease(u / 0.8), [0, 1], [SUMMER, NOON])), ghost=True, tag="冬至の正午")
        caption(f, l)

    def s1(f, u, l):     # the shadow grows to its noon length
        side(f, NOON, label=f"影 {TALL / math.tan(math.radians(NOON)) * ease(u / 0.5):.0f} m", tag="冬至の正午")
        caption(f, l)

    def s2(f, u, l):     # the sun goes down to its 8:00 height, the shadow runs out to 700 m
        el = float(np.interp(ease(u / 0.6), [0, 1], [NOON, EIGHT]))
        side(f, el, label=f"影 {TALL / math.tan(math.radians(el)):.0f} m", tag="冬至の朝 8 時" if u > 0.3 else "冬至の正午")
        caption(f, l)

    def s3(f, u, l):
        side(f, EIGHT, label=f"影 {TALL / math.tan(math.radians(EIGHT)):.0f} m", tag="冬至の朝 8 時")
        caption(f, l)
    return render("sec5", lines, [s0, s1, s2, s3], out=HERE / "out" / "sec5_low_sun",
                  mp4=HERE / "out" / "sec5_low_sun.mp4")


if __name__ == "__main__":
    sys.exit(main())
