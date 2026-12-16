"""Chapter 10 of the body (../../script.md, ## 10.). Rules: ../STYLE.md. Shared parts: ../common.py (read only).

usage (from this folder, under the caps in STYLE.md):
  python render.py              -> candidates/ch10.mp4
  python render.py --stills 2   -> out/stills.jpg (one frame every 2 s)
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402

ch = C.Chapter(10)


def frame(t):
    base = C.dark_bg()                                   # TODO: the chapter's scenes
    lay = Image.new("RGBA", (C.W, C.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    C.subtitles(d, t, ch)
    C.credit_bar(d, C.credits())
    base.alpha_composite(lay)
    return base


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float, default=0)
    a = ap.parse_args()
    if a.stills:
        C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=a.stills)
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch10.mp4"))
