"""The outer shape of Tokyo Skytree (東京スカイツリー): the section at each height, and the closed envelope.

The width seen from the side every 5 m comes from data/profile.csv (measured on a public-domain silhouette and
checked against the published diameters; sources in research/sources.md). The section is an equilateral triangle at
the foot, side 68 m, one side running east-west on the south (parallel to 北十間川), and rounds into a circle by
320 m (ja.wikipedia: 「正三角形（1辺68メートル）で次第に丸くなり、H320でほぼ真円」).

The silhouette reads 70.2 m at the foot against the published 68 m, so the widths below 320 m are scaled by a factor
that runs from 68 / 70.2 at the foot to 1 at 320 m. Coordinates: x east, y north, z up, metres, origin at the centre
of the foot.
"""
import math
from functools import lru_cache
from pathlib import Path

import numpy as np

from . import mesh

HEIGHT = 634.0
BASE_SIDE = 68.0
ROUND_AT = 320.0
DATA = Path(__file__).resolve().parent / "data"


@lru_cache(maxsize=None)
def load_profile() -> tuple[tuple[float, float], ...]:
    rows = []
    for line in (DATA / "profile.csv").read_text(encoding="utf-8").splitlines():
        if line and line[0].isdigit():
            h, w = line.split(",")
            rows.append((float(h), float(w)))
    if rows[-1][0] < HEIGHT:                       # the silhouette's last ring is the top of the cap
        rows.append((HEIGHT, rows[-1][1]))
    return tuple(rows)


def _raw_width(h: float) -> float:
    prof = load_profile()
    return float(np.interp(h, [p[0] for p in prof], [p[1] for p in prof]))


def width(h: float) -> float:
    """Width (m) seen from the south at height h, after pinning the foot to the published 68 m."""
    k = min(max(h / ROUND_AT, 0.0), 1.0)
    scale = (1 - k) * BASE_SIDE / _raw_width(0.0) + k
    return _raw_width(h) * scale


def roundness(h: float) -> float:
    """0 at the foot (the triangle), 1 from 320 m (the circle), smooth in between."""
    k = min(max(h / ROUND_AT, 0.0), 1.0)
    return k * k * (3 - 2 * k)


def section(h: float, n: int = 96, rotation_deg: float = 0.0) -> np.ndarray:
    """n points anticlockwise from east, the shape at height h scaled so its east-west extent is width(h)."""
    th = 2 * math.pi * np.arange(n) / n
    # an equilateral triangle with inradius 1 and its apex to the north: the distance to its edge along th
    normals = np.radians([-90.0, 30.0, 150.0])
    c = np.cos(th[:, None] - normals[None, :])
    tri = (1.0 / np.where(c > 1e-9, c, np.nan))
    tri = np.nanmin(tri, axis=1)
    k = roundness(h)
    r = (1 - k) * tri + k
    pts = np.stack([r * np.cos(th), r * np.sin(th)], axis=1)
    pts *= width(h) / np.ptp(pts[:, 0])
    a = math.radians(rotation_deg)
    rot = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])   # clockwise, as compass bearings turn
    return pts @ rot.T


def envelope(step: float = 5.0, n: int = 96, rotation_deg: float = 0.0):
    """The closed outer surface: (vertices, triangles)."""
    heights = sorted({*np.arange(0.0, HEIGHT, step).tolist(), *(h for h, _ in load_profile()), HEIGHT})
    return mesh.loft([section(h, n, rotation_deg) for h in heights], heights)
