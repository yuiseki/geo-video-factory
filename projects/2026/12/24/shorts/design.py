from PIL import Image, ImageFont
from functools import lru_cache

BG = "#16161d"
WHITE = "#fffefa"
MINT = "#65f2cc"
CORAL = "#ff887c"
ICE = "#98dcff"


@lru_cache(100)
def font(n):
    return ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", n)


def label(d, x, y, msg, size=52, color=WHITE, limit=966, stroke=4):
    while font(size).getlength(msg) > limit:
        size -= 2
    d.text(
        (x, y),
        msg,
        fill=color,
        font=font(size),
        anchor="mm",
        stroke_width=stroke,
        stroke_fill=BG,
    )


def ease(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def circle(d, x, y, r, c):
    d.ellipse((x - r, y - r, x + r, y + r), fill=c)


def blank():
    return Image.new("RGB", (1080, 1080), BG)
