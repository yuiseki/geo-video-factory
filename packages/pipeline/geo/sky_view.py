"""How much of the sky a standing point sees: the sky view factor of a horizontal patch, from a city model.

The sky view factor (SVF) is the share of the radiation a horizontal patch would receive from a uniformly bright
sky that comes from the sky and not from the buildings: 1 on open ground, 0 under a roof. With h(phi) the elevation
of the skyline in the azimuth phi, it is

    SVF = 1 - (1 / 2 pi) * integral of sin^2 h(phi) dphi

(Oke 1988; Zaksek et al. 2011), summed here over equal azimuth bins. A skyline below the eye counts as open.
For checks: the centre of an endless street canyon gives cos(beta), one endless wall (1 + cos(beta)) / 2 and the
centre of a round court cos^2(beta), with beta the elevation of the wall top seen square on.

It is geometry only: the model has buildings and nothing else (no trees, no elevated roads or railways), and the
weight is the cosine weight of a horizontal patch, not the share of a fisheye photo's pixels.

Coordinates are metres east, north, up in one local frame (plateau_mesh.manifest_triangles gives PLATEAU++ in it).
The skyline comes from geo.skyline_match.model_skyline, which reads the elevation off triangle edges.
"""
from __future__ import annotations

import numpy as np

from geo.skyline_match import model_skyline, skyline_edges, unique_edges


def svf_from_skyline(elevation_deg) -> float:
    """SVF of one skyline: elevations in degrees at the centres of equal azimuth bins, nan where nothing stands."""
    el = np.nan_to_num(np.asarray(elevation_deg, float), nan=0.0)
    el = np.clip(el, 0.0, 90.0)
    return float(1.0 - np.mean(np.sin(np.radians(el)) ** 2))


def _segment_distance_xy(a, b, p):
    """Distance on the ground from the point p (2,) to every segment a-b, (n,)."""
    d = b[:, :2] - a[:, :2]
    ap = p[None, :] - a[:, :2]
    den = np.einsum("ij,ij->i", d, d)
    t = np.where(den > 0, np.einsum("ij,ij->i", ap, d) / np.where(den > 0, den, 1.0), 0.0)
    t = np.clip(t, 0.0, 1.0)
    q = a[:, :2] + t[:, None] * d
    return np.hypot(q[:, 0] - p[0], q[:, 1] - p[1])


def model_edges(tris):
    """The edges of the model that can be part of a skyline, as two arrays (e, 3) of end points."""
    tris = np.asarray(tris, float)
    if len(tris) == 0:
        return np.zeros((0, 3)), np.zeros((0, 3))
    return skyline_edges(*unique_edges(tris))


def sky_view_factors(tris, eyes, bins: int = 360, radius: float = 300.0, edges=None):
    """SVF of every eye (n, 3) and its skyline (n, bins) in degrees, from the triangles (m, 3, 3).

    Only edges that come within `radius` metres of the eye on the ground are read: a building farther away is left
    out (a 200 m tower 300 m off stands 34 degrees high over the few degrees of azimuth it spans). Edges wholly
    below the eye are skipped, they cannot raise the skyline above the horizontal. `edges` takes model_edges(tris)
    computed once when many calls share one model."""
    eyes = np.atleast_2d(np.asarray(eyes, float))
    a, b = model_edges(tris) if edges is None else edges
    sky = np.full((len(eyes), bins), np.nan)
    if len(a):
        from scipy.spatial import cKDTree
        mid = (a[:, :2] + b[:, :2]) / 2
        half = float(np.max(np.hypot(*(b[:, :2] - a[:, :2]).T)) / 2)
        tree = cKDTree(mid)
        top = np.maximum(a[:, 2], b[:, 2])
        for i, eye in enumerate(eyes):
            near = np.asarray(tree.query_ball_point(eye[:2], radius + half), dtype=np.int64)
            if len(near) == 0:
                continue
            near = near[top[near] > eye[2]]
            near = near[_segment_distance_xy(a[near], b[near], eye[:2]) <= radius]
            if len(near):
                sky[i] = model_skyline(a[near], b[near], eye, bins=bins)
    svf = np.array([svf_from_skyline(s) for s in sky])
    return svf, sky


def covered(tris, eyes, clearance: float = 0.3):
    """Whether something of the model stands straight above each eye (n, 3): under a roof, a deck or a passage.

    A triangle covers an eye when the eye's ground point falls inside it and all of it is more than `clearance`
    metres above the eye, so a building's own floor under the eye does not count."""
    tris = np.asarray(tris, float)
    eyes = np.atleast_2d(np.asarray(eyes, float))
    out = np.zeros(len(eyes), bool)
    if len(tris) == 0:
        return out
    lo = tris[:, :, 2].min(1)
    x0, x1 = tris[:, :, 0].min(1), tris[:, :, 0].max(1)
    y0, y1 = tris[:, :, 1].min(1), tris[:, :, 1].max(1)
    for i, (x, y, z) in enumerate(eyes):
        c = np.nonzero((lo > z + clearance) & (x0 <= x) & (x1 >= x) & (y0 <= y) & (y1 >= y))[0]
        if len(c) == 0:
            continue
        p, q, r = tris[c, 0, :2], tris[c, 1, :2], tris[c, 2, :2]
        def side(u, v):
            return (v[:, 0] - u[:, 0]) * (y - u[:, 1]) - (v[:, 1] - u[:, 1]) * (x - u[:, 0])
        s1, s2, s3 = side(p, q), side(q, r), side(r, p)
        inside = ((s1 >= 0) & (s2 >= 0) & (s3 >= 0)) | ((s1 <= 0) & (s2 <= 0) & (s3 <= 0))
        flat = np.abs(side(p, q) + side(q, r) + side(r, p)) == 0   # a vertical face has no ground area
        out[i] = bool((inside & ~flat).any())
    return out


def ground_heights(tris, xy, radius: float = 40.0, percentile: float = 2.0):
    """The ground height near each point (n, 2): the low end of the model's vertex heights within `radius` metres.

    A building's walls start at the ground, so on flat streets the lowest vertices around a point are its ground.
    On a slope the low end lies downhill of the point; a terrain model would do better there. nan where the model
    has no vertex within the radius."""
    from scipy.spatial import cKDTree
    v = np.asarray(tris, float).reshape(-1, 3)
    xy = np.atleast_2d(np.asarray(xy, float))
    out = np.full(len(xy), np.nan)
    if len(v) == 0:
        return out
    tree = cKDTree(v[:, :2])
    for i, idx in enumerate(tree.query_ball_point(xy, radius)):
        if idx:
            out[i] = float(np.percentile(v[idx, 2], percentile))
    return out
