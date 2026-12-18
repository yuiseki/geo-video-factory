"""Christmas decoration laid over the whole preview (opening and all chapters), after the example of
projects/2026/12/15/white-christmas-odds/body/common.py (christmas_overlay: fairy lights on the top edge).
No snow (the owner, 2026-12-18: Santa and the reindeer already make it Christmas). The season's colours of the
backgrounds and cards are in common.py (DARK, night()); maps, charts and the data colours stay serious.

The decoration depends only on time, so it is drawn once as a 20-second loop of transparent PNGs
(out/decor/0000.png ..) and join.sh lays it over the joined video with ffmpeg. Chapters are not re-rendered.

Rules kept (STYLE.md): red is Santa's road and yellow is a square with children, so neither appears here;
light blue (HILITE) is the thing being talked about, so it does not appear either. The decoration stays out of
the middle of the frame: only the top edge (y 0..34) is used, above every heading.

    python3 decor.py            # out/decor/*.png (600 frames)
    python3 decor.py --still 7  # out/decor_still.png, one frame laid over a dark background, to look at
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

W, H, FPS, LOOP = 1920, 1080, 30, 20.0
HERE = Path(__file__).resolve().parent
OUT = HERE / "out" / "decor"

WHITE = (255, 255, 255)
SILVER = (214, 222, 232)
PINE = (28, 102, 74)
HOLLY = (46, 152, 106)
GREEN = (90, 200, 140)
PINK = (255, 160, 200)
BERRY = (200, 40, 70)       # holly berries only, tiny and in the two top corners, darker than the road's red
WIRE = (64, 76, 70)


def ca(c, a):
    return (*c, max(0, min(255, int(255 * a))))


def w(k):
    """An angular frequency that repeats exactly over the loop."""
    return 2 * math.pi * k / LOOP


LIGHT_COLOURS = [WHITE, GREEN, PINK, SILVER, HOLLY]
LIGHTS = [(int(90 + i * (W - 180) / 29.0), int(10 + 9 * abs(math.sin(i * math.pi / 4.2))),
           LIGHT_COLOURS[i % len(LIGHT_COLOURS)], w(1 + i % 4), i * 0.95) for i in range(30)]


def holly(d, cx, cy, s, flip=1):
    for sign in (-1, 1):
        sg = sign * flip
        pts = [(cx, cy), (cx + sg * 8 * s, cy - 8 * s), (cx + sg * 19 * s, cy - 11 * s), (cx + sg * 16 * s, cy - 3 * s),
               (cx + sg * 24 * s, cy + 1 * s), (cx + sg * 14 * s, cy + 7 * s), (cx + sg * 6 * s, cy + 4 * s)]
        d.polygon(pts, fill=ca(PINE, 0.95), outline=ca(HOLLY, 1))
        d.line([(cx + sg * 2 * s, cy), (cx + sg * 19 * s, cy - 3 * s)], fill=ca(GREEN, 0.6), width=1)
    br = 3.6 * s
    for ox, oy in [(-3.6 * s, 2.5 * s), (3.6 * s, 2.5 * s), (0, -2.8 * s)]:
        d.ellipse((cx + ox - br, cy + oy - br, cx + ox + br, cy + oy + br), fill=ca(BERRY, 1))
        d.ellipse((cx + ox - br * 0.5, cy + oy - br * 0.5, cx + ox - br * 0.1, cy + oy - br * 0.1), fill=ca(WHITE, 0.7))


_STATIC = None


def static_layer():
    """The ribbon on the very top edge and the holly in the two top corners."""
    global _STATIC
    if _STATIC is None:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        seg = 120
        for sx in range(0, W, seg):
            d.rectangle((sx, 0, min(sx + seg, W), 3), fill=ca(HOLLY if (sx // seg) % 2 == 0 else SILVER, 0.8))
        holly(d, 40, 22, 1.25)
        holly(d, W - 40, 22, 1.25, flip=-1)
        _STATIC = im
    return _STATIC


def frame(t):
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    sharp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(sharp)
    # fairy lights on a thin wire along the top edge (y 5..26, above every heading)
    d.line([(0, 6)] + [(x, y - 2) for x, y, *_ in LIGHTS] + [(W, 6)], fill=ca(WIRE, 0.7), width=1)
    for x, y, c, f, ph in LIGHTS:
        tw = 0.58 + 0.42 * math.sin(t * f + ph)
        g.ellipse((x - 10, y - 10, x + 10, y + 10), fill=ca(c, 0.35 * tw))
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=ca(c, 0.95 * tw))
        d.ellipse((x - 1.2, y - 1.2, x + 1.2, y + 1.2), fill=ca(WHITE, 0.9 * tw))
    glow = glow.filter(ImageFilter.GaussianBlur(5))
    im = Image.alpha_composite(glow, static_layer())
    return Image.alpha_composite(im, sharp)


if __name__ == "__main__":
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        bg = Image.new("RGBA", (W, H), (22, 22, 29, 255))
        Image.alpha_composite(bg, frame(t)).convert("RGB").save(HERE / "out" / "decor_still.png")
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        for i in range(int(LOOP * FPS)):
            frame(i / FPS).save(OUT / f"{i:04d}.png", compress_level=1)
        print(OUT, int(LOOP * FPS))
