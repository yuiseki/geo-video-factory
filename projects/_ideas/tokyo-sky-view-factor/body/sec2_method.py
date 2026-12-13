"""Section 2 (structure.md, about 15 s): how it was computed. The eyes of 池袋 appear on the walkways, spreading out
from the station, then the best spot's skyline with the solstice sun crossing it every 10 minutes.
Writes out/sec2_method.mp4."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "opening"))
from render_openings import SUN, StationMap, caption, outline, render, scene_one  # noqa: E402


def main():
    m = StationMap("池袋", "池袋")
    order = np.argsort(np.hypot(m.xy[:, 0], m.xy[:, 1]))       # nearest the station first
    lines = [
        "計算には、東京都が公開している3D点群を使いました。",
        "駅から200メートルまでの歩道に、5メートルおきに、人の目の高さの点を置きます。",
        "それぞれの点から、冬至の8時から16時まで、10分ごとに、太陽がビルに隠れていないかを確かめました。",
    ]

    def s0(f, u, l, grow=True):
        ax = m.axes(f)
        k = int(np.clip(u / 0.8, 0, 1) * len(order)) if grow else 0
        p = m.xy[order[:k]]
        ax.scatter(p[:, 0], p[:, 1], s=30, color="white", lw=0, zorder=3)
        outline(f.text(0.03, 0.92, "池袋駅前", color="white", fontsize=48, weight="black", va="center"), 48)
        if not grow:
            caption(f, l)
            return
        outline(f.text(0.03, 0.62, "歩道の目", color="white", fontsize=30, weight="bold", va="center"), 30)
        outline(f.text(0.03, 0.53, f"{k} 点", color="white", fontsize=64, weight="black", va="center"), 64)
        outline(f.text(0.03, 0.44, "5 m おき、高さ 1.5 m", color="white", fontsize=28, weight="bold", va="center"), 28)
        caption(f, l)

    scenes = [lambda f, u, l: s0(f, u, l, grow=False), s0, lambda f, u, l: scene_one(f, "池袋", "池袋駅前の 1 つの点から", SUN, u, 0.85, l)]
    return render("sec2", lines, scenes, out=HERE / "out" / "sec2_method", mp4=HERE / "out" / "sec2_method.mp4")


if __name__ == "__main__":
    sys.exit(main())
