"""Star field, skyline and plan view shared by the opening and the chapters."""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TW, TH = 1280, 720  # sampling grid before scaling the stars to the frame
SKY = (22, 22, 29)
CORAL = (255, 102, 85)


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
        col = (*(int(c * k) for c in CORAL), 255)
        wd = max(1, int(2.0 * (1 - t) + 0.5))
        if B - T < 1:
            T = B - 1
        dr.line((X, B, X, T), fill=col, width=wd)
        dr.point((X, T), fill=(int(255 * k), int(208 * k), int(196 * k), 255))
    return im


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
    rgb = v[..., None] * CORAL
    return Image.fromarray(np.dstack([rgb, v * 255]).astype(np.uint8))
