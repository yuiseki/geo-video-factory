"""Where can the summit of Mt Fuji be seen from? A viewshed from 剣ヶ峰 on GSI dem_png, by radial line of sight.

Data: 国土地理院 dem_png at zoom Z (10 = ~125 m pixels, 11 = ~63 m at 35N), cached by fetch_dem.py under
REPO/tmp/.cache/gsi/dem_png/<Z>/. Sea (no data) counts as height 0.

Method:
- Rays from the summit (138.72742E 35.36064N, 3776 m) every AZ_STEP degrees, samples every STEP_M metres up to
  MAX_KM, on a sphere (R = 6371 km). Heights are bilinear from the mosaic.
- Curvature and standard refraction: an object at distance d appears lower by d^2 / (2 R_eff), R_eff = R / (1 - k),
  k = 0.13 (also run with k = 0 and k = 0.2 for sensitivity).
- Summit visible from point T (ground + eye height e) iff the elevation angle from the summit to T is not below the
  running maximum of the angles to the terrain between them (line of sight is symmetric under this model).
  Terrain within SKIP_M (1.5 km) of 剣ヶ峰 is not an obstacle: otherwise the far rim of the crater hides 剣ヶ峰 from
  the foot of the mountain (富士吉田 came out as "not visible"), while people there plainly see the top.
- "Upper third visible": the observer is moved to the point where the ray first drops below 2500 m on Fuji's flank
  (the side of the mountain facing T), and the same test is run from there. That flank point is at 2500 m.
- Buildings, trees, weather and haze are ignored.

Output: npz with vis_top[e], vis_2500[e] (bool, rays x samples), ground height, for eye heights 1.5 m and 10 m.

Usage (from REPO):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    python3 -I projects/_ideas/fuji-visible-population/trial/viewshed.py --zoom 11 --k 0.13
"""
import argparse
import io
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
CACHE = REPO / 'tmp' / '.cache' / 'gsi' / 'dem_png'
OUT = REPO / 'tmp' / '.cache' / 'fuji-visible-population'
SUMMIT_LON, SUMMIT_LAT, SUMMIT_H = 138.72742, 35.36064, 3776.0
R = 6371000.0


def decode(data):
    if not data:
        return np.zeros((256, 256), np.float32)
    rgb = np.asarray(Image.open(io.BytesIO(data)).convert('RGB'), dtype=np.int64)
    raw = (rgb[..., 0] << 16) | (rgb[..., 1] << 8) | rgb[..., 2]
    raw = (raw + 2 ** 23) % 2 ** 24 - 2 ** 23
    h = raw.astype(np.float32) * 0.01
    h[raw == -(2 ** 23)] = 0.0
    return h


def mosaic(z):
    d = CACHE / str(z)
    tiles = [(int(x.name), int(y.stem)) for x in d.iterdir() for y in x.glob('*.png')]
    x0 = min(t[0] for t in tiles); x1 = max(t[0] for t in tiles)
    y0 = min(t[1] for t in tiles); y1 = max(t[1] for t in tiles)
    g = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.float32)
    for x, y in tiles:
        g[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = decode((d / str(x) / f'{y}.png').read_bytes())
    return g, x0, y0


def sampler(z):
    g, x0, y0 = mosaic(z)
    n = 2 ** z
    np.maximum(g, 0, out=g)  # sea and below-sea-level pits as 0 for the line of sight

    def f(lon, lat):
        px = ((lon + 180) / 360 * n - x0) * 256 - 0.5
        py = ((1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * n - y0) * 256 - 0.5
        ix = np.clip(np.floor(px).astype(np.int64), 0, g.shape[1] - 2)
        iy = np.clip(np.floor(py).astype(np.int64), 0, g.shape[0] - 2)
        tx = np.clip(px - ix, 0, 1); ty = np.clip(py - iy, 0, 1)
        return (g[iy, ix] * (1 - tx) + g[iy, ix + 1] * tx) * (1 - ty) + (g[iy + 1, ix] * (1 - tx) + g[iy + 1, ix + 1] * tx) * ty
    return f


def destination(az_deg, d):
    """lon, lat at distance d (m) along azimuth az from the summit on a sphere; az (A,1), d (1,N)."""
    p1 = math.radians(SUMMIT_LAT); l1 = math.radians(SUMMIT_LON)
    a = np.radians(az_deg); dr = d / R
    p2 = np.arcsin(math.sin(p1) * np.cos(dr) + math.cos(p1) * np.sin(dr) * np.cos(a))
    l2 = l1 + np.arctan2(np.sin(a) * np.sin(dr) * math.cos(p1), np.cos(dr) - math.sin(p1) * np.sin(p2))
    return np.degrees(l2), np.degrees(p2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--zoom', type=int, default=11)
    ap.add_argument('--k', type=float, default=0.13)
    ap.add_argument('--az-step', type=float, default=0.02)
    ap.add_argument('--step', type=float, default=100.0)
    ap.add_argument('--max-km', type=float, default=360.0)
    ap.add_argument('--flank', type=float, default=2500.0)
    ap.add_argument('--skip-m', type=float, default=1500.0)
    a = ap.parse_args()
    f = sampler(a.zoom)
    reff = R / (1 - a.k)
    az = np.arange(0, 360, a.az_step)
    d = np.arange(1, int(a.max_km * 1000 / a.step) + 1) * a.step
    eyes = (1.5, 10.0)
    H = np.zeros((az.size, d.size), np.float32)
    vis = {(e, which): np.zeros((az.size, d.size), bool) for e in eyes for which in ('top', 'flank')}
    chunk = 500
    for s in range(0, az.size, chunk):
        A = az[s:s + chunk, None]
        lon, lat = destination(A, d[None, :])
        h = f(lon, lat).astype(np.float64)
        H[s:s + chunk] = h
        # from the summit
        drop = d ** 2 / (2 * reff)
        ang_t = (h - drop - SUMMIT_H) / d
        ang_t[:, d < a.skip_m] = -np.inf  # the crater rim must not hide 剣ヶ峰: the summit area counts as "the top"
        runmax = np.maximum.accumulate(ang_t, axis=1)
        prev = np.concatenate([np.full((A.shape[0], 1), -np.inf), runmax[:, :-1]], axis=1)
        for e in eyes:
            vis[(e, 'top')][s:s + chunk] = (h + e - drop - SUMMIT_H) / d >= prev
        # from the flank point at a.flank metres facing the target
        below = h < a.flank
        i0 = np.argmax(below, axis=1)  # first sample below the flank height
        d0 = d[i0][:, None]
        dd = d[None, :] - d0
        valid = dd > 0
        dds = np.where(valid, dd, 1.0)
        drop2 = dds ** 2 / (2 * reff)
        ang2 = np.where(valid, (h - drop2 - a.flank) / dds, -np.inf)
        run2 = np.maximum.accumulate(ang2, axis=1)
        prev2 = np.concatenate([np.full((A.shape[0], 1), -np.inf), run2[:, :-1]], axis=1)
        for e in eyes:
            vis[(e, 'flank')][s:s + chunk] = valid & ((h + e - drop2 - a.flank) / dds >= prev2)
        print(f'{s}/{az.size}', flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f'viewshed_z{a.zoom}_k{a.k:g}.npz'
    np.savez_compressed(out, az=az, d=d, H=H, **{f'vis_{w}_{e:g}': v for (e, w), v in vis.items()},
                        meta=np.array([a.zoom, a.k, a.az_step, a.step, a.flank]))
    print('== done ==', out, flush=True)


if __name__ == '__main__':
    main()
