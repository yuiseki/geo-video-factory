"""Chapter 7 (人から最も遠い日本). Script: ../../script.md, section "7."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch07.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (by the narration's lines): (write them here)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as c  # noqa: E402
from common import W, H, ease, ramp, text  # noqa: E402

ch = c.Chapter(7)


def frame(t):
    im, d = c.canvas()
    text(d, (W / 2, H / 2), "人から最も遠い日本 (未作成)", 64, anchor="mm")
    c.subtitles(d, t, ch)
    c.credit_bar(d, c.credits(c.CREDIT_CENSUS))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    a = ap.parse_args()
    if a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch07.mp4"))


if __name__ == "__main__":
    main()
