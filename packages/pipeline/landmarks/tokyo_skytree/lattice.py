"""The steel lattice of Tokyo Skytree: the twelve outer columns, the rings, the braces, the core and the gain tower.

From research/sources.md:
- 鼎トラス, a built-up column of 4 tubes, at each corner of the triangular foot (official structure page), so 12 columns
  at the foot; at H294.5 m the builder's survey table lists 12 column heads every 30 degrees on a radius of about
  16.8 m (大林組 2013), the groups C1 (at the corner's bearing), C3-A (+30), C3-B (-30) and C5 (-60).
- リングトラス every layer, 12.5 m; the ridges are straight tubes kinked at each joint (駒井ハルテック 2011).
- the largest tubes are 2.3 m across at the foot (公式, 日建設計 2013); the member table (SCTT No.31, 2010) gives
  outer-tower columns 1016-1100 mm, braces 508-1000 mm, rings 300-500 mm square tubes, gain-tower columns 900-1200 mm.
- 心柱: 8.0 m across, 375 m tall (日建設計 2013, 大林組).
- the gain tower: 6 columns in a hexagon, about 6 m across, in sections of about 10 m (大林組, 読売 2010).

Assumed, not published (keep them here so they can be replaced): how the four columns of each corner gather at the
foot (spread 25 % of their spacing at the top), the column centre 0.6 m inside the outer surface, the X braces in
every panel, the three inner legs meeting at 50 m on a radius of 6 m (大林組: 3 本の脚は地上 50 m で一体化), member
sizes interpolated linearly with height, and the shaft through the decks taken as the straight line between the
widths below and above them.
"""
import math
from dataclasses import dataclass

import numpy as np

from . import shell

LAYER = 12.5
TOP_OF_SHAFT = 497.0           # the gain tower's root
GAIN_TOP = 620.0               # the bottom of the machine room at the top
GAIN_SECTION = 10.0
GAIN_RADIUS = 3.0              # the outer face: 「ゲイン塔外周の直径約6m」 (読売 2010)
GAIN_COLUMN = 1.2              # the thickest gain-tower column (SCTT No.31: 900-1200 mm)
INSET = 0.6
CORNERS = (90.0, 210.0, 330.0)            # bearings from east, anticlockwise: the apex north, the side south
OFFSETS = (0.0, 30.0, -30.0, -60.0)       # C1, C3-A, C3-B, C5 relative to their corner
FOOT_SPREAD = 0.25
DECKS = ((335.0, 385.0), (440.0, 470.0))  # 天望デッキ, 天望回廊: solid shells, not lattice


@dataclass(frozen=True)
class Member:
    kind: str
    a: tuple
    b: tuple
    diameter: float


def _gather(h: float) -> float:
    k = min(max(h / shell.ROUND_AT, 0.0), 1.0)
    return k * k * (3 - 2 * k)


def column_bearings(h: float) -> list:
    """Bearings (degrees from east, anticlockwise) of the 12 outer columns at height h."""
    t = _gather(h)
    spread = FOOT_SPREAD + (1 - FOOT_SPREAD) * t
    out = []
    for v in CORNERS:
        centre = v - 15.0 * t                 # the group's middle runs from the corner to between C1 and C3-B
        for o in OFFSETS:
            out.append(centre + (o + 15.0) * spread)
    return out


def shaft_width(h: float) -> float:
    """The width of the lattice, which passes straight through the decks."""
    prof = [(z, shell.width(z)) for z, _ in shell.load_profile()
            if not any(lo < z < hi for lo, hi in DECKS)]
    return float(np.interp(h, [p[0] for p in prof], [p[1] for p in prof]))


def column_points(h: float) -> np.ndarray:
    th = np.radians(column_bearings(h))
    if h > shell.ROUND_AT:
        r = np.full(len(th), shaft_width(h) / 2)
    else:
        r = shell.radius_at(h, th)
    r = r - INSET
    return np.stack([r * np.cos(th), r * np.sin(th)], axis=1)


def _lerp(h, pts):
    return float(np.interp(h, [p[0] for p in pts], [p[1] for p in pts]))


def _p(xy, z):
    return (float(xy[0]), float(xy[1]), float(z))


def _outer_tower(out):
    levels = [k * LAYER for k in range(int(TOP_OF_SHAFT // LAYER) + 1)] + [TOP_OF_SHAFT]
    cols = [column_points(z) for z in levels]
    n = len(cols[0])
    for i, (z0, z1) in enumerate(zip(levels, levels[1:])):
        mid = (z0 + z1) / 2
        dc = _lerp(z0, [(0, 2.3), (50, 1.1), (TOP_OF_SHAFT, 0.8)])   # each tube as thick as its foot
        db = _lerp(mid, [(0, 1.0), (TOP_OF_SHAFT, 0.5)])
        for c in range(n):
            d = (c + 1) % n
            out.append(Member("column", _p(cols[i][c], z0), _p(cols[i + 1][c], z1), dc))
            out.append(Member("brace", _p(cols[i][c], z0), _p(cols[i + 1][d], z1), db))
            out.append(Member("brace", _p(cols[i][d], z0), _p(cols[i + 1][c], z1), db))
    for i, z in enumerate(levels):
        if 0 < z < TOP_OF_SHAFT and abs(z / LAYER - round(z / LAYER)) < 1e-9:
            for c in range(n):
                out.append(Member("ring", _p(cols[i][c], z), _p(cols[i][(c + 1) % n], z),
                                  _lerp(z, [(0, 0.5), (TOP_OF_SHAFT, 0.3)])))


def _inner(out):
    out.append(Member("core", (0.0, 0.0, 0.0), (0.0, 0.0, 375.0), 8.0))
    foot = column_points(0.0)
    for g in range(3):
        corner = foot[4 * g:4 * g + 4].mean(0)
        th = math.atan2(corner[1], corner[0])
        out.append(Member("leg", _p(corner, 0.0), (6 * math.cos(th), 6 * math.sin(th), 50.0), 2.3))


def _gain_tower(out):
    th = np.radians(np.arange(6) * 60.0 + 30.0)
    rc = GAIN_RADIUS - GAIN_COLUMN / 2          # column centres, so the columns stay inside the 6 m outline
    hexagon = np.stack([rc * np.cos(th), rc * np.sin(th)], axis=1)
    zs = list(np.arange(TOP_OF_SHAFT, GAIN_TOP, GAIN_SECTION)) + [GAIN_TOP]
    for z0, z1 in zip(zs, zs[1:]):
        dc = _lerp(z0, [(TOP_OF_SHAFT, GAIN_COLUMN), (GAIN_TOP, 0.9)])
        for c in range(6):
            d = (c + 1) % 6
            out.append(Member("gain_column", _p(hexagon[c], z0), _p(hexagon[c], z1), dc))
            out.append(Member("gain_brace", _p(hexagon[c], z0), _p(hexagon[d], z1), 0.4))
    for z in zs:
        for c in range(6):
            out.append(Member("gain_ring", _p(hexagon[c], z), _p(hexagon[(c + 1) % 6], z), 0.4))
    out.append(Member("rod", (0.0, 0.0, GAIN_TOP), (0.0, 0.0, shell.HEIGHT), 0.3))   # 避雷針, tip at 634 m


def members() -> list:
    out = []
    _outer_tower(out)
    _inner(out)
    _gain_tower(out)
    return out
