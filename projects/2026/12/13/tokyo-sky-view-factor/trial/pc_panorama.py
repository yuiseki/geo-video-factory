"""What one eye sees to the south, painted with the colours of the point cloud.

usage: pc_panorama.py <pc_dir> <station label> [reach m]

Reads every sheet in pc_dir whose bounds come within reach of the station's first pick (out/open_sky/<label>/picks.json),
keeps the points above the eye's horizon, and paints them far to near into an azimuth by elevation image: 90 to 270
degrees (east, south, west) and 0 to 62 degrees, 10 pixels a degree. A point is a square whose side shrinks with its
distance, so the near walls close up and the far ones stay sharp. Pixels nothing landed on stay transparent: that is the
sky. Writes out/open_sky/<label>/panorama_rgba.npz (rgba uint8, lo, hi, top) for opening/render_openings.py.
"""
import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EYE_M = 1.5
LO, HI, TOP, PX = 90, 270, 62, 10           # degrees and pixels a degree
SPACING_M = 0.25                            # the side a point covers, about the cloud's spacing on a wall
MAX_SIDE = 6                                # pixels; a nearer point is a leaf or a passer-by, not the view


def fill_under_skyline(img, out):
    """Glass gives few returns, so a wall shows the sky through it. Below the skyline the sun is counted as hidden
    (skylines.npz, the first pick), so paint the gaps there with the nearest point's colour: the picture's buildings
    then have the shape the hours were computed from."""
    from scipy import ndimage
    sky = np.nan_to_num(np.load(out / "skylines.npz")["skyline"][0])
    H, W = img.shape[:2]
    deg = (np.arange(len(sky)) + 0.5) * 360 / len(sky)
    cols = LO + (np.arange(W) + 0.5) / PX
    top_el = np.interp(cols, deg, sky, period=360)
    rows_el = TOP - (np.arange(H) + 0.5) / PX
    under = rows_el[:, None] <= top_el[None, :]
    empty = img[..., 3] == 0
    idx = ndimage.distance_transform_edt(empty, return_distances=False, return_indices=True)
    near = img[idx[0], idx[1]]
    fill = under & empty
    img = img.copy()
    img[fill] = near[fill]
    return img


def main(pc_dir, label, reach=300.0):
    import laspy
    from pyproj import Transformer
    out = HERE / "out" / "open_sky" / label
    p = json.loads((out / "picks.json").read_text())[0]
    ex, ey = Transformer.from_crs(4326, 6677, always_xy=True).transform(p["lon"], p["lat"])
    keep, ground = [], []
    for zp in sorted(Path(pc_dir).glob("*.zip")):
        z = zipfile.ZipFile(zp)
        with z.open(z.namelist()[0]) as f:
            h = laspy.open(f).header
        if h.maxs[0] < ex - reach or h.mins[0] > ex + reach or h.maxs[1] < ey - reach or h.mins[1] > ey + reach:
            continue
        with z.open(z.namelist()[0]) as f:
            las = laspy.read(io.BytesIO(f.read()))
        X, Y, Z = np.asarray(las.x) - ex, np.asarray(las.y) - ey, np.asarray(las.z)
        d = np.hypot(X, Y)
        near = d < reach
        g = near & (d < 4) & (np.asarray(las.classification) == 2)
        ground.append(Z[g])
        rgb = np.c_[las.red, las.green, las.blue][near]
        keep.append(np.c_[X[near], Y[near], Z[near], rgb])
        print("read", zp.stem, near.sum(), flush=True)
    pts = np.concatenate(keep)
    z0 = float(np.median(np.concatenate(ground))) + EYE_M
    x, y, zz = pts[:, 0], pts[:, 1], pts[:, 2] - z0
    d = np.hypot(x, y)
    az = np.degrees(np.arctan2(x, y)) % 360
    el = np.degrees(np.arctan2(zz, d))
    ok = (d > 1) & (az >= LO) & (az <= HI) & (el >= 0) & (el <= TOP)
    x, y, zz, d, az, el, rgb = x[ok], y[ok], zz[ok], d[ok], az[ok], el[ok], pts[ok, 3:]
    rgb = rgb / (256.0 if rgb.max() > 255 else 1.0)          # LAS stores 16-bit colour
    W, H = (HI - LO) * PX, TOP * PX
    img = np.zeros((H, W, 4), np.uint8)
    col = ((az - LO) * PX).astype(int)
    row = ((TOP - el) * PX).astype(int)
    side = np.clip(np.degrees(SPACING_M / np.hypot(d, zz)) * PX, 1, MAX_SIDE).astype(int)
    order = np.argsort(-d)                                    # far first, near paints over
    # paint in distance bands so a near point always lands after a far one; within a band squares of one size at once
    bands = np.array_split(order, 64)
    for b in bands:
        for s in np.unique(side[b]):
            k = b[side[b] == s]
            r0, c0 = row[k] - s // 2, col[k] - s // 2
            for dr in range(s):
                for dc in range(s):
                    rr, cc = r0 + dr, c0 + dc
                    m = (rr >= 0) & (rr < H) & (cc >= 0) & (cc < W)
                    img[rr[m], cc[m], :3] = rgb[k[m]].astype(np.uint8)
                    img[rr[m], cc[m], 3] = 255
    img = fill_under_skyline(img, out)
    np.savez_compressed(out / "panorama_rgba.npz", rgba=img, lo=LO, hi=HI, top=TOP, eye_z=z0)
    print("panorama", label, img.shape, "points", len(order), "eye z", round(z0, 2))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], *(float(a) for a in sys.argv[3:]))
