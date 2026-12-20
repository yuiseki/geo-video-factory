from PIL import Image, ImageFont
from functools import lru_cache
import math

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


def person(d, x, y, c, s=1, t=0):
    def p(a, b):
        return (x + a * s, y + b * s)

    for side in (-1, 1):
        swing = 22 * math.sin(t) * side
        d.line([p(side * 10, 73), p(side * 14 + swing, 121)], WHITE, int(s * 13))
        d.line([p(side * 19, 15), p(side * 31 - swing, 60)], c, int(s * 14))
    d.rounded_rectangle((*p(-23, 5), *p(23, 83)), int(14 * s), fill=c)
    circle(d, x, y - 20 * s, 22 * s, "#ffdfc6")
    d.pieslice((*p(-24, -46), *p(24, 1)), 168, 356, c)


def blank():
    return Image.new("RGB", (1080, 1080), BG)
