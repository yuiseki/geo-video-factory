"""The outer shape of Tokyo Skytree (東京スカイツリー): the section at each height, and the closed envelope.

The width seen from the side every 5 m comes from data/profile.csv (measured on a public-domain silhouette and
checked against the published diameters; sources in research/sources.md). The section is an equilateral triangle at
the foot, side 68 m, one side running east-west on the south (parallel to 北十間川), and rounds into a circle by
315 m (大林組 2013, the builder's newest figure; ja.wikipedia: 「正三角形（1辺68メートル）で次第に丸くなり、H320でほぼ真円」).

The silhouette reads 70.2 m at the foot against the published 68 m, so the widths below 320 m are scaled by a factor
that runs from 68 / 70.2 at the foot to 1 at 315 m. Coordinates: x east, y north, z up, metres, origin at the centre
of the foot.
"""
import math
from functools import lru_cache
from pathlib import Path

import numpy as np

from . import mesh

HEIGHT = 634.0
BASE_SIDE = 68.0
ROUND_AT = 315.0            # 大林組 2013; SCTT No.31 (2010) says about 300 m, ja.wikipedia H320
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
    """0 at the foot (the triangle), 1 from 315 m (the circle), smooth in between."""
    k = min(max(h / ROUND_AT, 0.0), 1.0)
    return k * k * (3 - 2 * k)


def _unit_radius(k: float, th) -> np.ndarray:
    """Distance from the axis to the edge along bearing th (radians from east, anticlockwise) of the shape blended
    k of the way from an equilateral triangle (inradius 1, apex to the north) to the unit circle."""
    th = np.asarray(th, dtype=float)
    normals = np.radians([-90.0, 30.0, 150.0])
    c = np.cos(th[..., None] - normals)
    tri = np.nanmin(1.0 / np.where(c > 1e-9, c, np.nan), axis=-1)
    return (1 - k) * tri + k


@lru_cache(maxsize=4096)
def _unit_extent(k: float) -> float:
    th = np.linspace(0, 2 * math.pi, 1441)
    return float(np.ptp(_unit_radius(k, th) * np.cos(th)))


def radius_at(h: float, th, rotation_deg: float = 0.0) -> np.ndarray:
    """Distance (m) from the axis to the outer surface at height h along bearing th (radians from east,
    anticlockwise), for a tower turned rotation_deg clockwise."""
    k = roundness(h)
    return _unit_radius(k, np.asarray(th) + math.radians(rotation_deg)) * width(h) / _unit_extent(k)


def section(h: float, n: int = 96, rotation_deg: float = 0.0) -> np.ndarray:
    """n points anticlockwise from east, the shape at height h scaled so its east-west extent is width(h)."""
    th = 2 * math.pi * np.arange(n) / n
    r = radius_at(h, th, rotation_deg)
    return np.stack([r * np.cos(th), r * np.sin(th)], axis=1)


def envelope(step: float = 5.0, n: int = 96, rotation_deg: float = 0.0):
    """The closed outer surface: (vertices, triangles)."""
    heights = sorted({*np.arange(0.0, HEIGHT, step).tolist(), *(h for h, _ in load_profile()), HEIGHT})
    return mesh.loft([section(h, n, rotation_deg) for h in heights], heights)


def band(h0: float, h1: float, step: float = 2.5, n: int = 96, rotation_deg: float = 0.0):
    """The closed outer surface between two heights (a deck, an antenna stage)."""
    heights = sorted({h0, h1, *(h for h, _ in load_profile() if h0 < h < h1), *np.arange(h0, h1, step).tolist()})
    return mesh.loft([section(h, n, rotation_deg) for h in heights], heights)


def gain_solid_bands(bare: float = 6.9, root: float = 497.0) -> list:
    """Height ranges above the gain tower's root where the outline is wider than the bare 6 m tower: the antenna
    stages and the machine room at the top."""
    out, start, prev = [], None, None
    for h, _ in load_profile():
        if h <= root:
            continue
        wide = width(h) > bare
        if wide and start is None:
            start = prev if prev is not None else h
        if not wide and start is not None:
            out.append((start, h))
            start = None
        prev = h
    if start is not None:
        out.append((start, HEIGHT))
    return out
