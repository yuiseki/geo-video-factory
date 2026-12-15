"""The boxed labels are centred on the ink: equal top and bottom margins, equal left and right margins (to the pixel).

    uv run --no-project --with numpy --with pillow python -I test_centring.py
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import thumbs as T  # noqa: E402


def margins(s, size, **kw):
    im = Image.new("RGB", (1400, 400), (0, 0, 0))
    d = ImageDraw.Draw(im)
    rect = T.boxed(d, s, ImageFont.truetype(T.FONT, size, index=0), cx=700, cy=200, fill=(200, 0, 0), ow=0, **kw)
    a = np.asarray(im).astype(int)
    white = a.min(-1) > 128
    ys, xs = np.nonzero(white)
    x0, y0, x1, y1 = rect
    return ys.min() - y0, y1 - ys.max(), xs.min() - x0, x1 - xs.max()


def headline_margins():
    """The headline's ink starts exactly at (x, y): left edge of every row at x, top of the first row at y."""
    im = Image.new("RGB", (1920, 1080), (90, 90, 90))
    T.text(im, [[("富士山", T.YELLOW), ("が", T.WHITE)], [("見えない町", T.WHITE)], [("56km", T.WHITE)]], size=110,
           x=48, y=60, shade=False)
    a = np.asarray(im).astype(int)
    ink = np.abs(a - 90).max(-1) > 40
    ys, xs = np.nonzero(ink)
    return xs.min(), ys.min()


def main():
    bad = 0
    for s, size in [("地理異変探索室", 60), ("地理異変探索室", 110), ("56km", 76), ("たった56km", 76), ("？", 88),
                    ("208km", 84)]:
        top, bottom, left, right = margins(s, size)
        ok = top == bottom and left == right
        bad += not ok
        print(f"{'ok ' if ok else 'BAD'} {s:10s} {size:4d}  top {top:5.1f} bottom {bottom:5.1f}  left {left:5.1f} right {right:5.1f}")
    x, y = headline_margins()
    ok = (x, y) == (48, 60)
    bad += not ok
    print(f"{'ok ' if ok else 'BAD'} headline ink starts at ({x}, {y}), wanted (48, 60)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
