"""Section 3 (structure.md): the Yamanote loop filled from the shadiest station up, the top 2 kept as "?".
Writes out/sec3_ring.mp4 with VOICEVOX narration through ../opening/render_openings.render."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "opening"))
from render_openings import render, scene_ring  # noqa: E402
from thumbs import TOP_HIDDEN, stations  # noqa: E402

HEAD = ("山手線 30 駅", "冬の日だまり")
IN = ("巣鴨",)          # its name would sit under 駒込's circle


def main():
    rows = stations()
    hidden = tuple(r["name"] for r in rows if r["rank"] <= TOP_HIDDEN)
    shown = [r["name"] for r in sorted(rows, key=lambda r: -r["rank"]) if r["rank"] > TOP_HIDDEN]  # 30th first

    def upto(u):
        return tuple(shown[:int(np.clip(u / 0.85, 0, 1) * len(shown) + 0.999)])
    lines = [
        "山手線の30駅で、駅前の一番の日だまりを、1駅ずつ計算しました。日の短い駅から、順に並べます。",
        "あなたの駅の前は、冬至の日に、何時間日が当たるでしょうか。",
        "残るのは2駅。日だまり1位の駅は、最後に発表します。",
    ]
    scenes = [
        lambda f, u, l: scene_ring(f, u, l, rows, filled=upto(u), hidden=hidden, headline=HEAD, light=False,
                                   inward=IN),
        lambda f, u, l: scene_ring(f, u, l, rows, filled=tuple(shown), hidden=hidden, headline=HEAD,
                                   light=False, inward=IN),
        lambda f, u, l: scene_ring(f, u, l, rows, filled=tuple(shown), hidden=hidden,
                                   headline=(f"残り {len(hidden)} 駅", "日だまり 1 位は？"), light=False, inward=IN),
    ]
    return render("sec3", lines, scenes, out=HERE / "out" / "sec3_ring", mp4=HERE / "out" / "sec3_ring.mp4")


if __name__ == "__main__":
    sys.exit(main())
