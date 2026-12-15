"""Thumbnail candidates (../thumbs.md), 1280x720 JPG, from the PLATEAU heights this idea already read.

    python3 thumbs.py          # writes candidates/<id>.jpg and out/thumbs-sheet.jpg, out/thumbs-small.png

Input: the shared cache tmp/.cache/plateau-heights/2025/<ward code>.csv (trial/fetch_heights.py writes it):
one row per building with its measured height, roof area and position. Assets (not committed, sources in
../thumbs.md): assets/earth_bluemarble_4096.jpg (NASA Blue Marble), assets/moon_lroc_color_1k.jpg (NASA SVS
CGI Moon Kit), copied from roads-to-the-moon so the two halves of the special share one Moon.

This is the first half of a two-part special (the owner, 2026-12-15): buildings here, roads in roads-to-the-moon.
Both thumbnails aim at the same Moon in the top right. No answer is shown: the tower always leaves the frame,
nothing reaches the Moon, no length, no ward, no colour by use (the share of houses is a finding of the video).
"""
from __future__ import annotations

import math
import sys
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
CACHE = REPO / "tmp" / ".cache" / "plateau-heights" / "2025"
OUT = HERE / "candidates"
SHEETS = HERE / "out"
TW, TH = 1280, 720
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
WHITE, AMBER, YELLOW, RED = (255, 255, 255), (255, 196, 92), (255, 230, 0), (235, 30, 40)
SKY = (2, 4, 10)


# ---------------------------------------------------------------- data

def load() -> dict[str, np.ndarray]:
    cols = {"h": [], "a": [], "lon": [], "lat": []}
    for p in sorted(CACHE.glob("131*.csv")):
        import csv
        with p.open() as f:
            for r in csv.DictReader(f):
                try:
                    h, lon, lat = float(r["height_m"]), float(r["lon"]), float(r["lat"])
                except ValueError:
                    continue
                if not (0 < h < 700):
                    continue
                try:
                    a = float(r["roof_area_m2"])
                except ValueError:
                    a = 60.0
                a = min(max(a, 1.0), 1e6)
                cols["h"].append(h), cols["a"].append(a), cols["lon"].append(lon), cols["lat"].append(lat)
    d = {k: np.asarray(v, np.float32) for k, v in cols.items()}
    print(len(d["h"]), "buildings with a height")
    return d


# ---------------------------------------------------------------- pictures

def moon(r: int) -> Image.Image:
    tex = np.asarray(Image.open(HERE / "assets" / "moon_lroc_color_1k.jpg").convert("RGB")).astype(np.float32) / 255
    size = 2 * r + 80
    img = sphere(size, size, tex, size / 2, size / 2, r, 0, 0, light=(-0.35, -0.2, 0.9), amb=0.3)
    a = (img.max(2) > 0.01).astype(np.float32)
    m = Image.fromarray(np.dstack([np.clip(img, 0, 1) * 255, a * 255]).astype(np.uint8))
    halo = Image.new("RGBA", m.size, (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse((size / 2 - r - 10, size / 2 - r - 10, size / 2 + r + 10, size / 2 + r + 10),
                                 fill=(255, 250, 225, 120))
    halo = halo.filter(ImageFilter.GaussianBlur(18))
    halo.alpha_composite(m)
    return halo


def sphere(w, h, tex, cx, cy, r, lon0, lat0, light=(-0.55, -0.25, 0.8), amb=0.35) -> np.ndarray:
    """An orthographic sphere (same maths as roads-to-the-moon/opening/compose.py Space.sphere)."""
    img = np.zeros((h, w, 3), np.float32)
    x0, x1 = max(0, int(cx - r - 2)), min(w, int(cx + r + 3))
    y0, y1 = max(0, int(cy - r - 2)), min(h, int(cy + r + 3))
    ss = 3
    yy, xx = np.mgrid[y0:y1:1 / ss, x0:x1:1 / ss]
    nx, ny = (xx + 0.5 / ss - cx) / r, -(yy + 0.5 / ss - cy) / r
    rho2 = nx * nx + ny * ny
    inside = rho2 <= 1
    nz = np.sqrt(np.clip(1 - rho2, 0, 1))
    p0, l0 = math.radians(lat0), math.radians(lon0)
    lat = np.arcsin(np.clip(nz * math.sin(p0) + ny * math.cos(p0), -1, 1))
    lon = l0 + np.arctan2(nx, nz * math.cos(p0) - ny * math.sin(p0))
    th, tw = tex.shape[:2]
    u = ((np.degrees(lon) + 180) % 360 / 360 * tw).astype(int) % tw
    v = np.clip(((90 - np.degrees(lat)) / 180 * th).astype(int), 0, th - 1)
    lx, ly, lz = light
    n = math.sqrt(lx * lx + ly * ly + lz * lz)
    shade = amb + (1 - amb) * np.clip((nx * lx + ny * -ly + nz * lz) / n, 0, 1)
    col = tex[v, u] * shade[..., None] * inside[..., None]
    hh, ww = y1 - y0, x1 - x0
    img[y0:y1, x0:x1] = col.reshape(hh, ss, ww, ss, 3).mean((1, 3))
    return img


def stars(seed=3, n=260) -> Image.Image:
    im = Image.new("RGBA", (TW, TH), SKY + (255,))
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    for _ in range(n):
        x, y, b = rnd.uniform(0, TW), rnd.uniform(0, TH), rnd.randint(70, 200)
        d.point((x, y), fill=(b, b, b + 20, 255))
    return im


def city(d, w, h, horizon, cam_back_km=9.0, cam_up_km=2.4, exag=6.0, scale=1.0, cx_lon=139.745) -> Image.Image:
    """The 23 wards from the south, in perspective, every building a vertical stroke of its own height
    (exaggerated). One warm colour, fading with distance. Returns an RGBA image w x h."""
    lat0 = 35.52                                      # southern edge of the wards
    kx = 111.32 * math.cos(math.radians(35.68))
    x = (d["lon"] - cx_lon) * kx                     # km east
    z = (d["lat"] - lat0) * 110.57 + cam_back_km      # km in front of the camera
    f = w * 0.9 * scale
    sx = w / 2 + f * x / z
    sb = horizon + f * cam_up_km / z                  # the ground under each building
    st = sb - f * (d["h"] / 1000 * exag) / z          # its top
    keep = (sx > -5) & (sx < w + 5) & (z > 0.5)
    order = np.argsort(-z[keep])                     # far first
    sx, sb, st, z = sx[keep][order], sb[keep][order], st[keep][order], z[keep][order]
    near = (z.min(), z.max())
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    hm = d["h"][keep][order]
    for X, B, T, Z, H in zip(sx.tolist(), sb.tolist(), st.tolist(), z.tolist(), hm.tolist()):
        t = (Z - near[0]) / (near[1] - near[0])       # 0 near, 1 far
        k = (1.0 - 0.72 * t) * (0.28 + 0.72 * min(1.0, H / 80))   # low roofs stay dim, so the skyline reads
        col = (int(255 * k), int(190 * k), int(110 * k), 255)
        wd = max(1, int(2.0 * (1 - t) + 0.5))
        if B - T < 1:
            T = B - 1
        dr.line((X, B, X, T), fill=col, width=wd)
        dr.point((X, T), fill=(int(255 * k), int(236 * k), int(190 * k), 255))
    return im


def tower(d, w, top_y, base_y, cx, width_px=46, seed=7, px_per_m=0.5) -> Image.Image:
    """A column of real buildings stacked one on another, from base_y up past top_y: each block is one
    building of the data, its height and the width of its roof (square root of the roof area), to one scale."""
    rnd = np.random.default_rng(seed)
    idx = rnd.permutation(len(d["h"]))
    im = Image.new("RGBA", (w, base_y + 4), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    y = float(base_y)
    i = 0
    while y > top_y:
        j = idx[i]; i += 1
        hp = max(2.0, float(d["h"][j]) * px_per_m)
        side = math.sqrt(max(20.0, float(d["a"][j])))
        wp = min(width_px * 1.25, max(width_px * 0.45, width_px * side / 14))
        x0, x1 = cx - wp / 2, cx + wp / 2
        g = 0.72 + 0.28 * rnd.random()
        body = (int(250 * g), int(214 * g), int(150 * g), 255)
        dr.rectangle((x0, y - hp, x1, y), fill=body, outline=(60, 40, 20, 255))
        if hp > 9:                                    # a row of windows, so a block reads as a building
            for wy in np.arange(y - hp + 4, y - 3, 6):
                for wx in np.arange(x0 + 4, x1 - 4, 7):
                    dr.rectangle((wx, wy, wx + 3, wy + 2), fill=(90, 70, 40, 255))
        y -= hp
    glow = im.filter(ImageFilter.GaussianBlur(10))
    a = np.asarray(glow).astype(np.float32)
    a[..., 3] *= 0.8
    out = Image.fromarray(a.astype(np.uint8))
    out.alpha_composite(im)
    return out


def dots(d, w, h) -> Image.Image:
    """Every building from above, one warm colour, brighter where they crowd."""
    lon0, lon1, lat0, lat1 = 139.55, 139.93, 35.515, 35.83
    kx = math.cos(math.radians(35.68))
    s = min(w / ((lon1 - lon0) * kx), h / (lat1 - lat0))
    px = ((d["lon"] - lon0) * kx * s + (w - (lon1 - lon0) * kx * s) / 2).astype(int)
    py = ((lat1 - d["lat"]) * s + (h - (lat1 - lat0) * s) / 2).astype(int)
    ok = (px >= 0) & (px < w) & (py >= 0) & (py < h)
    acc = np.zeros((h, w), np.float32)
    np.add.at(acc, (py[ok], px[ok]), 1.0)
    v = np.clip(np.log1p(acc) / math.log1p(np.percentile(acc[acc > 0], 99)), 0, 1)
    glow = np.asarray(Image.fromarray((v * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))) / 255
    v = np.clip(v * 0.95 + glow * 0.6, 0, 1)
    rgb = np.stack([v * 255, v * 196, v * 100], -1)
    return Image.fromarray(np.dstack([rgb, v * 255]).astype(np.uint8))


def fuji(w, h, peak_x, base_y, peak_h, half_w) -> Image.Image:
    """Mt Fuji as a silhouette: a concave cone with a flat top and snow on the upper third."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    pts = []
    for i in range(201):
        u = i / 200 * 2 - 1                          # -1 .. 1
        a = abs(u)
        y = base_y - peak_h * (1 - a) ** 2.2 if a > 0.05 else base_y - peak_h * 0.95 ** 2.2
        pts.append((peak_x + u * half_w, y))
    dr.polygon(pts + [(peak_x + half_w, base_y), (peak_x - half_w, base_y)], fill=(48, 62, 96, 255))
    snow = [(x, y) for x, y in pts if y < base_y - peak_h * 0.55]
    if snow:
        jag = [(x, base_y - peak_h * 0.55 + 10 * math.sin(x * 0.15)) for x, _ in reversed(snow)]
        dr.polygon(snow + jag, fill=(236, 242, 250, 255))
    return im


# ---------------------------------------------------------------- type

def font(size):
    return ImageFont.truetype(FONT, size, index=0)


def title(im, lines, xy=(48, 40), size=100, shade=True, stroke=9):
    if shade:
        g = Image.new("L", (TW, TH), 0)
        gd = ImageDraw.Draw(g)
        hh = xy[1] + len(lines) * size * 1.22 + 60
        for y in range(int(hh)):
            gd.line((0, y, TW, y), fill=int(170 * (1 - y / hh)))
        im.paste(Image.new("RGBA", (TW, TH), SKY + (255,)), (0, 0), g)
    d = ImageDraw.Draw(im)
    y = xy[1]
    f = font(size)
    for s, c in lines:
        d.text((xy[0], y), s, font=f, fill=c, stroke_width=stroke, stroke_fill=(0, 0, 0))
        y += int(size * 1.2)


def badge(im, text, xy, size=54, fill=RED):
    d = ImageDraw.Draw(im)
    f = font(size)
    x0, y0, x1, y1 = d.textbbox(xy, text, font=f)
    d.rounded_rectangle((x0 - 18, y0 - 12, x1 + 18, y1 + 14), radius=12, fill=fill, outline=WHITE, width=5)
    d.text(xy, text, font=f, fill=WHITE)


# where each candidate carries the series mark 「異変」 (地理異変探索室, the owner, 2026-12-16): clear of the
# headline, the tower, the Moon and the bottom-right corner (the duration badge)
STAMP_AT = {"A-space": (170, 560), "B-dots": (170, 560), "C-tower": (170, 470), "D-skyline": (1010, 330),
            "E-arrow-zenpen": (560, 190), "F-fuji": (1100, 420)}


def save(im, name):
    sys.path.insert(0, str(REPO / ".agents" / "skills" / "geo-video-thumbnail" / "assets"))
    from ihen_stamp import paste_stamp
    im = im.convert("RGB")
    paste_stamp(im, "hanko", centre=STAMP_AT[name], size=220)
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / f"{name}.jpg"
    im.convert("RGB").save(p, quality=90)
    print(p.name, p.stat().st_size // 1024, "KB")
    return p


# ---------------------------------------------------------------- the six

def main():
    d = load()
    made = []
    m_big, m_small = moon(84), moon(62)

    # A: the Earth from space, a tower leaving Tokyo out of the top of the frame, the Moon aside
    tex = np.asarray(Image.open(HERE / "assets" / "earth_bluemarble_4096.jpg").convert("RGB")).astype(np.float32) / 255
    cx, cy, r, lon0, lat0 = 820, 1230, 640, 139.75, 18.0
    e = sphere(TW, TH, tex * 1.35, cx, cy, r, lon0, lat0, light=(-0.4, -0.5, 0.8), amb=0.4)
    a = stars()
    a.alpha_composite(Image.fromarray(np.dstack([np.clip(e, 0, 1) * 255, (e.max(2) > 0) * 255]).astype(np.uint8)))
    p0, ph = math.radians(lat0), math.radians(35.68)
    jx, jy = cx, cy - r * (math.cos(p0) * math.sin(ph) - math.sin(p0) * math.cos(ph))
    t = tower(d, TW, -10, int(jy), jx, width_px=34, px_per_m=0.25, seed=1)
    a.alpha_composite(t, (0, 0))
    a.alpha_composite(m_small, (1150 - m_small.width // 2, 120 - m_small.height // 2))
    title(a, [("建物を全部積んだら、", AMBER), ("月まで届く！？", WHITE)], size=88)
    made.append(save(a, "A-space"))

    # B: all 1.96 million buildings from above, glowing, the Moon
    b = stars(seed=5, n=120)
    b.alpha_composite(dots(d, 760, 700), (500, 20))
    b.alpha_composite(m_big, (1150 - m_big.width // 2, 110 - m_big.height // 2))
    title(b, [("建物187万件を積んだら、", AMBER), ("月まで届く！？", WHITE)], size=100)
    made.append(save(b, "B-dots"))

    # C: the real buildings stacked into a tower rising from the city, out of the frame
    c = stars(seed=7)
    c.alpha_composite(city(d, TW, TH, horizon=520, exag=8.0), (0, 0))
    c.alpha_composite(tower(d, TW, -10, 600, 930, width_px=48, px_per_m=0.55, seed=2), (0, 0))
    c.alpha_composite(m_big, (1160 - m_big.width // 2, 100 - m_big.height // 2))
    title(c, [("東京の建物を積み上げて、", AMBER), ("月まで届く！？", WHITE)], size=88)
    made.append(save(c, "C-tower"))

    # D: the skyline only, every building a stroke of its height: "this city, in one column?"
    dd = stars(seed=11)
    dd.alpha_composite(city(d, TW, TH, horizon=470, exag=9.0, cam_back_km=6.0, cam_up_km=2.0), (0, 0))
    dd.alpha_composite(m_small, (1170 - m_small.width // 2, 95 - m_small.height // 2))
    title(dd, [("この街を全部", WHITE), ("1本に積んだら？", AMBER)], size=104)
    made.append(save(dd, "D-skyline"))

    # E: the usual YouTube parts on C's picture: a red arrow up the tower, a big question mark by the Moon,
    #    two-colour words, and the 前編 badge the second half will mirror
    ee = stars(seed=7)
    ee.alpha_composite(city(d, TW, TH, horizon=540, exag=8.0), (0, 0))
    ee.alpha_composite(tower(d, TW, -10, 620, 790, width_px=52, px_per_m=0.55, seed=4), (0, 0))
    ee.alpha_composite(m_big, (1110 - m_big.width // 2, 130 - m_big.height // 2))
    dr = ImageDraw.Draw(ee)
    dr.line((900, 500, 900, 200), fill=RED + (255,), width=22)
    dr.polygon([(858, 215), (942, 215), (900, 135)], fill=RED + (255,))
    dr.text((960, 210), "？", font=font(170), fill=YELLOW, stroke_width=10, stroke_fill=(0, 0, 0))
    title(ee, [("建物で", WHITE), ("月まで", YELLOW), ("届くはず！？", YELLOW)], xy=(40, 130), size=100, shade=False, stroke=12)
    badge(ee, "前編", (52, 26), size=58)
    made.append(save(ee, "E-arrow-zenpen"))

    # F: the tower beside Mt Fuji, already past the summit and still going: the scale to start from
    f = Image.new("RGBA", (TW, TH), (0, 0, 0, 255))
    grad = np.linspace(0, 1, TH)[:, None]
    top, bot = np.array([6, 10, 30]), np.array([40, 92, 160])
    f.paste(Image.fromarray((top + (bot - top) * grad[..., None] * np.ones((TH, TW, 1))).astype(np.uint8)))
    f.alpha_composite(fuji(TW, TH, 360, 720, 330, 520), (0, 0))
    f.alpha_composite(tower(d, TW, -10, 720, 880, width_px=56, px_per_m=0.6, seed=6), (0, 0))
    f.alpha_composite(m_small, (1180 - m_small.width // 2, 90 - m_small.height // 2))
    title(f, [("富士山を越えて、", WHITE), ("月まで届く！？", AMBER)], size=96)
    made.append(save(f, "F-fuji"))

    # contact sheets: full size, and at 240 px wide (what a phone shows)
    SHEETS.mkdir(exist_ok=True)
    ims = [Image.open(p) for p in made]
    sheet = Image.new("RGB", (TW * 3 // 2 + 10, TH * 2 // 2 + 5), (30, 30, 30))
    for i, im in enumerate(ims):
        sheet.paste(im.resize((TW // 2, TH // 2)), ((i % 3) * (TW // 2 + 5), (i // 3) * (TH // 2 + 5)))
    sheet.save(SHEETS / "thumbs-sheet.jpg", quality=88)
    small = Image.new("RGB", (240 * 6 + 50, 135), (255, 255, 255))
    for i, im in enumerate(ims):
        small.paste(im.resize((240, 135), Image.LANCZOS), (i * 250, 0))
    small.save(SHEETS / "thumbs-small.png")


if __name__ == "__main__":
    main()
