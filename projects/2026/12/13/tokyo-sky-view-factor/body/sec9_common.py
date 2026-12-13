"""Section 9 (structure.md): what the sunny spots share. The south sky (azimuth 120 to 240 degrees, where the
solstice sun runs) of the top 5 picks against the bottom 3, each skyline with the whole day's sun path (yellow where
it reached the pick, navy where it was hidden). The mean height of the skyline over that arc: top 5 8.0 to 18.3
degrees, bottom 3 34.3 to 47.2, the noon sun 30.9. Writes out/sec9_common.mp4."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "opening"))
from render_openings import SUN, caption, outline, panorama, render, skyline  # noqa: E402

LO, HI, TOP = 120, 240, 42
TOP5 = [("日暮里", "日暮里", "1 位"), ("原宿", "原宿", "2 位"), ("ueno", "上野", "3 位"), ("目白", "目白", "4 位"),
        ("駒込", "駒込", "5 位")]
LOW3 = [("渋谷", "渋谷", "28 位"), ("有楽町", "有楽町", "29 位"), ("神田", "神田", "30 位")]


def south_mean(name):
    sky = skyline(name)[0]
    deg = (np.arange(len(sky)) + 0.5) * 360 / len(sky)
    return float(sky[(deg >= LO) & (deg <= HI)].mean())


CELLS = [(0.02, 0.69), (0.51, 0.69), (0.02, 0.43), (0.51, 0.43), (0.02, 0.17), (0.51, 0.17)]
CW, CH = 0.47, 0.215


def grid(fig, stations, colour, show):
    for k, (name, label, rank) in enumerate(stations):
        if k >= show:
            break
        x, y = CELLS[k]
        sky, az, el, h = skyline(name)
        ax = fig.add_axes([x, y, CW, CH])
        panorama(ax, sky, az, el, 16 - 1e-6, lo=LO, hi=HI, top=TOP, name=name)
        outline(fig.text(x + 0.008, y + CH - 0.03, f"{rank} {label}駅前", color=colour, fontsize=28, weight="black",
                         va="center"), 28)
        outline(fig.text(x + CW - 0.008, y + CH - 0.03, f"南の空 {int(south_mean(name) + 0.5)}°", color="white", fontsize=28,
                         weight="black", ha="right", va="center"), 28)


def note(fig, cell, head, body, colour=SUN):
    x, y = CELLS[cell]
    outline(fig.text(x + 0.02, y + CH * 0.68, head, color="white", fontsize=34, weight="black", va="center"), 34)
    outline(fig.text(x + 0.02, y + CH * 0.30, body, color=colour, fontsize=34, weight="black", va="center"), 34)


def main():
    lines = [
        "日だまりの上位5か所で、太陽が通る南の空を、見比べてみます。",
        "どの場所も、南の建物や木が低く、南の空の平均の高さは、8度から18度。冬至のお昼の太陽、30.9度より、ずっと下です。",
        "一方、日陰の3駅では、南の空の平均の高さが、34度から47度。お昼の太陽より高い壁が、南に立っています。",
        "冬の日だまりの条件は、南の空が、低く開けていることでした。",
    ]
    top_note = ("南の空の平均の高さ", "8〜18°  < 正午の太陽 30.9°")
    low_note = ("南の空の平均の高さ", "34〜47°  > 正午の太陽 30.9°")
    scenes = [
        lambda f, u, l: (grid(f, TOP5, SUN, 1 + int(min(u / 0.8, 1) * 4)), caption(f, l)),
        lambda f, u, l: (grid(f, TOP5, SUN, 5), note(f, 5, *top_note) if u > 0.45 else None, caption(f, l)),
        lambda f, u, l: (grid(f, LOW3, "#8fb4ff", 3), note(f, 4, *low_note, colour="#8fb4ff") if u > 0.4 else None, caption(f, l)),
        lambda f, u, l: (grid(f, TOP5, SUN, 5), note(f, 5, *top_note), caption(f, l)),
    ]
    return render("sec9", lines, [lambda f, u, l, s=s: (s(f, u, l), None)[1] for s in scenes],
                  out=HERE / "out" / "sec9_common", mp4=HERE / "out" / "sec9_common.mp4")


if __name__ == "__main__":
    sys.exit(main())
