"""How much of the sky Tokyo Skytree covers, seen along one bearing: its outline and its opaque (steel) width at each
height. A far shadow is blurred by the sun's 0.53-degree disc into the average of what is behind, so the darkness of
a distant shadow follows the opaque width, not the outline.

view_az: the compass bearing (0 north, clockwise) the viewer looks from, e.g. the sun's azimuth for its shadow.
"""
import math

import numpy as np
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

from . import lattice, shell


def _across(view_az: float) -> np.ndarray:
    """Unit vector across the line of sight (x east, y north), to the viewer's right."""
    a = math.radians(view_az)
    return np.array([-math.cos(a), math.sin(a)])


def _section_span(h: float, across: np.ndarray) -> tuple:
    d = shell.section(h, 192) @ across
    return float(d.min()), float(d.max())


def outer_width(view_az: float, heights) -> np.ndarray:
    across = _across(view_az)
    return np.array([np.ptp(shell.section(h, 192) @ across) for h in heights])


def _solid_band(lo: float, hi: float, across: np.ndarray):
    hs = sorted({lo, hi, *(h for h, _ in shell.load_profile() if lo < h < hi)})
    spans = [_section_span(h, across) for h in hs]
    left = [(s[0], h) for s, h in zip(spans, hs)]
    right = [(s[1], h) for s, h in zip(spans, hs)][::-1]
    return Polygon(left + right)


def opaque_shape(view_az: float):
    across = _across(view_az)
    shapes = []
    for m in lattice.members():
        a, b = np.array(m.a), np.array(m.b)
        seg = LineString([(float(a[:2] @ across), a[2]), (float(b[:2] @ across), b[2])])
        shapes.append(seg.buffer(m.diameter / 2, cap_style="flat") if seg.length > 1e-9 else seg)
    for lo, hi in (*lattice.DECKS, *shell.gain_solid_bands()):
        shapes.append(_solid_band(lo, hi, across))
    return unary_union(shapes)


def opaque_width(view_az: float, heights) -> np.ndarray:
    shape = opaque_shape(view_az)
    out = []
    for h in heights:
        cut = shape.intersection(box(-200, h - 1e-3, 200, h + 1e-3))
        out.append(cut.area / 2e-3)
    return np.array(out)
