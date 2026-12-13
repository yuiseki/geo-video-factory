"""python -m geo.lidar_ndsm <out.npz> --bbox=w,s,e,n --las-dir=<dir of .las> [--res=1] [--epsg=6677]
Ground (DTM), top (DSM) and height above ground (nDSM = DSM - DTM) from an airborne laser point cloud, on one grid.

Made for Tokyo's digital-twin point cloud (23 wards, 2023): LAS 1.2 per 400 x 300 m sheet, JGD2011 plane IX
(EPSG:6677), heights above sea level, about 50 points/m2 of which about 10 are classified ground (2). Its classes are
only 1 (everything else), 2 (ground) and 3, so the nDSM holds buildings, trees, viaducts and bridges alike.

DTM: the lowest ground point of each cell; cells without one (under buildings, about half of central Shibuya at 1 m)
are filled by linear interpolation over the ground cells around them (a Delaunay triangulation per block), and the
few beyond every ground cell take the nearest. DSM: the highest point of any class.

The npz holds dtm, dsm, ndsm (float32, row 0 = north), and x0, y1, res, epsg: cell (r, c) covers
x0 + c*res .. +res, y1 - (r+1)*res .. y1 - r*res in the EPSG's metres. Only the .las sheets that touch the box are read.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np


@dataclass(frozen=True)
class Grid:
    x0: float       # west edge
    y1: float       # north edge
    res: float
    width: int
    height: int

    def rasterize(self, x: np.ndarray, y: np.ndarray, z: np.ndarray, mode: str) -> np.ndarray:
        """Per cell the highest ("max") or lowest ("min") z; NaN where no point falls."""
        c = np.floor((x - self.x0) / self.res).astype(np.int64)
        r = np.floor((self.y1 - y) / self.res).astype(np.int64)
        ok = (c >= 0) & (c < self.width) & (r >= 0) & (r < self.height)
        flat = r[ok] * self.width + c[ok]
        out = np.full(self.width * self.height, -np.inf if mode == "max" else np.inf)
        (np.maximum if mode == "max" else np.minimum).at(out, flat, z[ok])
        out[~np.isfinite(out)] = np.nan
        return out.reshape(self.height, self.width)


def merge(a: np.ndarray, b: np.ndarray, mode: str) -> np.ndarray:
    """Cell-wise max or min of two grids, ignoring NaN."""
    return (np.fmax if mode == "max" else np.fmin)(a, b)


def fill_holes(dtm: np.ndarray, block: int = 200, margin: int = 60) -> np.ndarray:
    """NaN cells filled linearly from the known cells within `margin` of their block; the rest from the nearest."""
    from scipy import ndimage
    from scipy.interpolate import LinearNDInterpolator

    out = dtm.copy()
    h, w = dtm.shape
    for r0 in range(0, h, block):
        for c0 in range(0, w, block):
            r1, c1 = min(r0 + block, h), min(c0 + block, w)
            hole = np.isnan(dtm[r0:r1, c0:c1])
            if not hole.any():
                continue
            wr0, wc0, wr1, wc1 = max(r0 - margin, 0), max(c0 - margin, 0), min(r1 + margin, h), min(c1 + margin, w)
            win = dtm[wr0:wr1, wc0:wc1]
            kr, kc = np.nonzero(~np.isnan(win))
            if len(kr) < 3:
                continue
            try:
                f = LinearNDInterpolator(np.column_stack([kr + wr0, kc + wc0]), win[kr, kc])
            except Exception:   # all known cells on one line
                continue
            hr, hc = np.nonzero(hole)
            out[hr + r0, hc + c0] = f(np.column_stack([hr + r0, hc + c0]))
    left = np.isnan(out)
    if left.any() and not left.all():
        idx = ndimage.distance_transform_edt(left, return_distances=False, return_indices=True)
        out = out[tuple(idx)]
    return out


def ndsm(dsm: np.ndarray, dtm: np.ndarray) -> np.ndarray:
    """Height above ground, at least 0; a cell with no point at all is ground."""
    return np.clip(np.where(np.isnan(dsm), dtm, dsm) - dtm, 0, None)


def grid_for_bbox(bbox: list[float], epsg: int, res: float) -> Grid:
    from pyproj import Transformer

    t = Transformer.from_crs(4326, epsg, always_xy=True)
    w, s, e, n = bbox
    xs, ys = t.transform([w, e, w, e], [s, s, n, n])
    x0, x1 = np.floor(min(xs)), np.ceil(max(xs))
    y0, y1 = np.floor(min(ys)), np.ceil(max(ys))
    return Grid(float(x0), float(y1), res, int(np.ceil((x1 - x0) / res)), int(np.ceil((y1 - y0) / res)))


def build(grid: Grid, las_paths: list[Path], log=print) -> dict[str, np.ndarray]:
    import laspy

    shape = (grid.height, grid.width)
    dsm = np.full(shape, np.nan); low = np.full(shape, np.nan)
    x1, y0 = grid.x0 + grid.width * grid.res, grid.y1 - grid.height * grid.res
    used = 0
    for p in las_paths:
        with laspy.open(p) as f:
            mn, mx = f.header.mins, f.header.maxs
            if mx[0] < grid.x0 or mn[0] > x1 or mx[1] < y0 or mn[1] > grid.y1:
                continue
            pts = f.read()
        x, y, z = np.asarray(pts.x), np.asarray(pts.y), np.asarray(pts.z)
        g = np.asarray(pts.classification) == 2
        dsm = merge(dsm, grid.rasterize(x, y, z, "max"), "max")
        low = merge(low, grid.rasterize(x[g], y[g], z[g], "min"), "min")
        used += 1
        log(f"{p.name}: {len(x)} points, {int(g.sum())} ground")
    if not used:
        raise SystemExit("no .las sheet touches the box")
    log(f"{used} sheets; ground cells {np.mean(~np.isnan(low)):.1%}, top cells {np.mean(~np.isnan(dsm)):.1%}")
    dtm = fill_holes(low)
    return {"dtm": dtm.astype(np.float32), "dsm": dsm.astype(np.float32), "ndsm": ndsm(dsm, dtm).astype(np.float32)}


def main(argv: list[str]) -> None:
    args = {a.split("=", 1)[0]: a.split("=", 1)[1] for a in argv if a.startswith("--") and "=" in a}
    rest = [a for a in argv if not a.startswith("--")]
    if len(rest) != 1 or "--bbox" not in args or "--las-dir" not in args:
        raise SystemExit(__doc__)
    epsg, res = int(args.get("--epsg", 6677)), float(args.get("--res", 1))
    grid = grid_for_bbox([float(v) for v in args["--bbox"].split(",")], epsg, res)
    out = build(grid, sorted(Path(args["--las-dir"]).glob("*.las")))
    np.savez_compressed(rest[0], **out, x0=grid.x0, y1=grid.y1, res=grid.res, epsg=epsg)
    print(rest[0])


if __name__ == "__main__":
    main(sys.argv[1:])
