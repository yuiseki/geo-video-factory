"""Drawing helpers for 1080x1080 figures that the Shorts are built from.

色と字の大きさは projects/2026/12/23/shorts/design.py と BRIEF.md に合わせる:
背景 #16161d、字は 44 px 以上、右端の 120 px には大事な物を置かない、1 色 1 意味、黄色と青みの強い暗色は使わない。
地図は Web メルカトル。地形の陰影は国土地理院の標高タイルから作る。
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BG, WHITE, MINT, CORAL, ICE = "#16161d", "#fffefa", "#65f2cc", "#ff887c", "#98dcff"
GREY = "#8d8d96"
SIZE, SAFE = 1080, (70, 150, 940, 1010)  # left, top, right, bottom of the area that holds the subject
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"


def font(n):
    return ImageFont.truetype(FONT, n)


def merc(lat):
    return math.degrees(math.asinh(math.tan(math.radians(lat))))


class View:
    """Fits a lon/lat box into the safe area; the background still covers the whole square."""

    def __init__(self, west, south, east, north):
        w, h = east - west, merc(north) - merc(south)
        self.k = min((SAFE[2] - SAFE[0]) / w, (SAFE[3] - SAFE[1]) / h)
        self.cx, self.cy = (west + east) / 2, (merc(north) + merc(south)) / 2
        self.ox, self.oy = (SAFE[0] + SAFE[2]) / 2, (SAFE[1] + SAFE[3]) / 2

    def xy(self, lon, lat):
        return self.ox + (lon - self.cx) * self.k, self.oy - (merc(lat) - self.cy) * self.k

    def box(self):
        """The lon/lat box that the whole 1080 square covers."""
        west, east = self.cx - self.ox / self.k, self.cx + (SIZE - self.ox) / self.k
        top, bottom = self.cy + self.oy / self.k, self.cy - (SIZE - self.oy) / self.k
        inv = lambda m: math.degrees(math.atan(math.sinh(math.radians(m))))  # noqa: E731
        return west, inv(bottom), east, inv(top)


def relief(view, dem, low=0.0, high=2500.0):
    """A dark shaded relief of the whole square. Sea and missing tiles stay as the background colour."""
    west, south, east, north = view.box()
    z, lons, lats = dem.grid(west - 0.01, south - 0.01, east + 0.01, north + 0.01)
    xs = np.interp(view.cx + (np.arange(SIZE) + 0.5 - view.ox) / view.k, lons, np.arange(len(lons)))
    m = view.cy + (view.oy - (np.arange(SIZE) + 0.5)) / view.k
    la = np.degrees(np.arctan(np.sinh(np.radians(m))))
    ys = np.interp(la, lats[::-1], np.arange(len(lats))[::-1])
    z = np.where(np.isnan(z) | (z <= 0), 0, z)
    xi, yi = np.clip(np.floor(xs).astype(int), 0, z.shape[1] - 2), np.clip(np.floor(ys).astype(int), 0, z.shape[0] - 2)
    fx, fy = np.clip(xs - xi, 0, 1)[None, :], np.clip(ys - yi, 0, 1)[:, None]
    g = ((z[yi][:, xi] * (1 - fx) + z[yi][:, xi + 1] * fx) * (1 - fy)
         + (z[yi + 1][:, xi] * (1 - fx) + z[yi + 1][:, xi + 1] * fx) * fy)  # bilinear: nearest leaves a grid when enlarged
    sea = g <= 0
    metres = 111320 * math.cos(math.radians((south + north) / 2)) / view.k  # metres per pixel
    n = int(12 / metres) | 1  # enlarged past the 10 m grid of the source: smooth away its steps
    if n >= 3:
        box = np.ones(n) / n
        for _ in range(2):
            g = np.apply_along_axis(lambda v: np.convolve(np.pad(v, n // 2, mode="edge"), box, "valid"), 0, g)
            g = np.apply_along_axis(lambda v: np.convolve(np.pad(v, n // 2, mode="edge"), box, "valid"), 1, g)
    dy, dx = np.gradient(g, metres)
    exaggerate = max(1.0, metres / 60)  # coarse maps need steeper light to show the mountains
    shade = np.clip(0.5 + (dx - dy) * 0.9 * exaggerate, 0.0, 1.0)  # light from the north-west
    t = np.clip((g - low) / (high - low), 0, 1)
    base = np.array([44, 44, 52])[None, None] + (np.array([104, 100, 96]) - np.array([44, 44, 52]))[None, None] * t[..., None]
    rgb = base * (0.45 + 0.85 * shade[..., None])
    rgb[sea] = (22, 22, 29)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB")


def blank():
    return Image.new("RGB", (SIZE, SIZE), BG)


def line(d, pts, color, width=10, dash=None, halo=True):
    """A polyline with round joints. dash=(on, off) in pixels draws a dashed line."""
    pts = [tuple(p) for p in pts]
    if dash:
        on, off = dash
        run, draw, seg = 0.0, True, [pts[0]]
        for a, b in zip(pts, pts[1:]):
            length = math.dist(a, b)
            pos = 0.0
            while length - pos > 1e-9:
                step = min((on if draw else off) - run, length - pos)
                pos += step
                run += step
                q = (a[0] + (b[0] - a[0]) * pos / length, a[1] + (b[1] - a[1]) * pos / length)
                if draw:
                    seg.append(q)
                if run >= (on if draw else off) - 1e-9:
                    if draw and len(seg) > 1:
                        line(d, seg, color, width, None, halo)
                    draw, run, seg = not draw, 0.0, [q]
            if draw and seg[-1] != b:
                seg.append(b)
        if draw and len(seg) > 1:
            line(d, seg, color, width, None, halo)
        return
    if halo:
        d.line(pts, fill=BG, width=width + 8, joint="curve")
    d.line(pts, fill=color, width=width, joint="curve")
    r = width / 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse((x - r, y - r, x + r, y + r), fill=color)


def dot(d, xy, color=WHITE, r=13):
    x, y = xy
    d.ellipse((x - r - 4, y - r - 4, x + r + 4, y + r + 4), fill=BG)
    d.ellipse((x - r, y - r, x + r, y + r), fill=color)


def label(d, xy, msg, size=52, color=WHITE, anchor="mm"):
    assert size >= 44, "letters in a Short must be 44 px or larger"
    d.text(xy, msg, fill=color, font=font(size), anchor=anchor, stroke_width=6, stroke_fill=BG)


def save(img, out, name):
    out.mkdir(parents=True, exist_ok=True)
    img.save(out / name)
    print("wrote", (out / name).relative_to(out.parents[6]))
