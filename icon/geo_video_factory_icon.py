from math import cos, sin, radians
from pathlib import Path
from PIL import Image, ImageDraw

SIZE = 1024
S = 4  # supersampling for anti-aliasing
C = SIZE / 2
NAVY = '#102B42'
CYAN = '#56DFDC'
WHITE = '#FFFFFF'

im = Image.new('RGB', (SIZE * S, SIZE * S), NAVY)
d = ImageDraw.Draw(im)


def xy(x, y):
    return (round((C + x) * S), round((C + y) * S))


def circle(r, fill=None, outline=None, width=1):
    d.ellipse([xy(-r, -r), xy(r, r)], fill=fill,
              outline=outline, width=round(width * S))


def line(points, color, width):
    d.line([xy(x, y) for x, y in points], fill=color,
           width=round(width * S), joint='curve')


def polar(r, deg):
    a = radians(deg)
    return r * cos(a), r * sin(a)


# 1. Eight-tooth gear: circular root and trapezoidal teeth.
circle(338, fill=CYAN)
for i in range(8):
    a = i * 45
    tooth = [polar(320, a - 14), polar(418, a - 8),
             polar(418, a + 8), polar(320, a + 14)]
    d.polygon([xy(*p) for p in tooth], fill=CYAN)

# 2. Dark gap, then the white globe outline and graticule.
circle(283, fill=NAVY)
r = 250
w = 22
circle(r, outline=WHITE, width=w)
# Place grid-line endpoints on the centre of the outline stroke.
g = r - w / 2
d.ellipse([xy(-g * .55, -g), xy(g * .55, g)],
          outline=WHITE, width=round(w * S))
line([(0, -g), (0, g)], WHITE, w)
line([(-g, 0), (g, 0)], WHITE, w)

# Symmetric curved latitude bands, meeting the globe outline.
for sign in (-1, 1):
    a = radians(32)
    half = g * cos(a)
    edge = g * sin(a)
    points = []
    for j in range(241):
        t = -1 + 2 * j / 240
        points.append((half * t, sign * (edge - 42 * (1 - t*t))))
    line(points, WHITE, w)

# 3. Play symbol with a navy clearance around it.
# Its centroid is exactly at the centre of the globe.
tri = [(-57, -90), (-57, 90), (114, 0)]
p = [xy(*v) for v in tri]
d.polygon(p, fill=NAVY)
d.line(p + [p[0]], fill=NAVY, width=round(44 * S), joint='curve')
# Round the outer clearance at each vertex.
for x, y in tri:
    d.ellipse([xy(x-22, y-22), xy(x+22, y+22)], fill=NAVY)
d.polygon(p, fill=CYAN)
d.line(p + [p[0]], fill=CYAN, width=round(12 * S), joint='curve')
for x, y in tri:
    d.ellipse([xy(x-6, y-6), xy(x+6, y+6)], fill=CYAN)

# 4. Export a static PNG, with a solid background for circular cropping.
out = Path(__file__).with_name('geo_video_factory_icon.png')
im.resize((SIZE, SIZE), Image.Resampling.LANCZOS).save(out, optimize=True)
print(f'{out}: {out.stat().st_size:,} bytes')
