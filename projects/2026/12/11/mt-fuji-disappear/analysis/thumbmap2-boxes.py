"""PLATEAU++ boxes to widen the mapA frame south-west to Shinjuku and Shibuya.

    python analysis/thumbmap2-boxes.py [--write]

The frame: lat FRAME_S..FRAME_N centred on lon FRAME_CX, its width set so that a SIZE (636x540) Web Mercator panel
holds it exactly (thumbnail/simple_map.py fits the bbox with the smaller zoom). The area needed: the frame plus, for
every point of it, UPSTREAM_M metres toward Mt Fuji's summit (analysis/viewshed_map.py calls a cell 'unknown' when
its 3 km line toward Fuji leaves the covered boxes), i.e. the convex hull of the frame's corners and of their ends
along both the corner's own geodesic bearing to the summit and the frame centre's (viewshed_map uses one direction).

Less the union of analysis/thumbmap-boxes.txt and analysis/slope-boxes.txt, the rest is cut by the thumbmap grid
extended outward (same origin and cell size, slope-boxes.py's grid()), each cell keeping the bounding box of its
part, and slivers merged as in slope-boxes.py. --write puts the new boxes in analysis/thumbmap2-boxes.txt (W,S,E,N,
4 decimals rounded outward), the list analysis/build_thumbmap2.sh reads. Prints the frame and the DSM bbox (the
needed area's bounds) for viewshed_map.py --map and --dsm.
"""
from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

from pyproj import Geod
from shapely.geometry import MultiPoint, box as sbox
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
_spec = importlib.util.spec_from_file_location('slope_boxes', HERE / 'slope-boxes.py')
sb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sb)

THUMBMAP = HERE / 'thumbmap-boxes.txt'
SLOPES = HERE / 'slope-boxes.txt'
OUT = HERE / 'thumbmap2-boxes.txt'
FUJI = (138.727363, 35.360626)
FRAME_S, FRAME_N, FRAME_CX = 35.645, 35.785, 139.76
SIZE = (636, 540)
UPSTREAM_M = 3200.0
G = Geod(ellps='WGS84')


def _merc_y(lat: float) -> float:
    r = math.radians(lat)
    return math.log(math.tan(r) + 1 / math.cos(r))


def frame() -> tuple[float, float, float, float]:
    """(W, S, E, N) of the mapA frame, the width fitted to SIZE in Web Mercator, rounded to 4 decimals."""
    dlon = math.degrees((_merc_y(FRAME_N) - _merc_y(FRAME_S)) * SIZE[0] / SIZE[1])
    return (round(FRAME_CX - dlon / 2, 4), FRAME_S, round(FRAME_CX + dlon / 2, 4), FRAME_N)


def needed(fr=None, upstream: float = UPSTREAM_M):
    """The frame plus every point's `upstream` metres toward the summit (a convex polygon in lon/lat)."""
    w, s, e, n = fr or frame()
    corners = [(w, s), (e, s), (e, n), (w, n)]
    cx, cy = (w + e) / 2, (s + n) / 2
    az_c = G.inv(cx, cy, *FUJI)[0]
    pts = list(corners)
    for lon, lat in corners:
        for az in (G.inv(lon, lat, *FUJI)[0], az_c):
            lo, la, _ = G.fwd(lon, lat, az, upstream)
            pts.append((lo, la))
    return MultiPoint(pts).convex_hull


def plan() -> tuple[list, list]:
    """(existing boxes: thumbmap + slope, new boxes)."""
    thumb = sb.read_boxes(THUMBMAP)
    existing = thumb + sb.read_boxes(SLOPES)
    rest = needed().difference(unary_union([sbox(*b) for b in existing]))
    w0, s0, dx, dy = sb.grid(thumb)
    W, S, E, N = rest.bounds
    new = []
    for j in range(math.floor((N - s0) / dy), math.floor((S - s0) / dy) - 1, -1):      # north to south
        for i in range(math.floor((W - w0) / dx), math.floor((E - w0) / dx) + 1):       # west to east
            part = rest.intersection(sbox(w0 + i * dx, s0 + j * dy, w0 + (i + 1) * dx, s0 + (j + 1) * dy))
            if part.area > 1e-8:                                                       # > about 0.1 ha
                c = part.bounds
                new.append((math.floor(c[0] * 1e4) / 1e4, math.floor(c[1] * 1e4) / 1e4,
                            math.ceil(c[2] * 1e4) / 1e4, math.ceil(c[3] * 1e4) / 1e4))
    return existing, sb.merge(new)


def main() -> None:
    existing, new = plan()
    fr = frame()
    dsm = needed().bounds
    print(f'frame (--map) {sb.fmt(fr)}')
    print(f'dsm   (--dsm) {",".join(f"{v:.4f}" for v in (math.floor(dsm[0] * 1e4) / 1e4, math.floor(dsm[1] * 1e4) / 1e4, math.ceil(dsm[2] * 1e4) / 1e4, math.ceil(dsm[3] * 1e4) / 1e4))}')
    for i, b in enumerate(new):
        print(f'new#{i + 1} {sb.fmt(b)}  ({b[2] - b[0]:.4f} x {b[3] - b[1]:.4f} deg)')
    print(f'{len(new)} new boxes, {len(existing)} existing')
    if '--write' in sys.argv[1:]:
        OUT.write_text(''.join(sb.fmt(b) + '\n' for b in new))
        print(f'wrote {OUT.relative_to(PROJECT)}')


if __name__ == '__main__':
    main()
