"""Chapter 8 (あなたの街に来るのは何時). Script: ../../script.md, section "8."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch08.mp4
    python3 render.py --stills 2   # out/stills.jpg

The skeleton draws the subtitles and the credit bar on the night background; the chapter's pictures go in frame().
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as c  # noqa: E402

ch = c.Chapter(8)


def frame(t: float):
    im, d = c.canvas()
    # the chapter's pictures here
    c.subtitles(d, t, ch)
    c.credit_bar(d, c.credits(c.CREDIT_CENSUS, c.CREDIT_ROUTE))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    a = ap.parse_args()
    if a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch08.mp4"))


if __name__ == "__main__":
    main()
