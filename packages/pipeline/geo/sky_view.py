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


def raster_skyline(dsm, corner, res: float, eyes, bins: int = 360, radius: float = 300.0, start: float = 1.0):
    """Skylines (n, bins) in degrees from a grid of surface heights: dsm[row, col] is the highest point of the cell
    whose north-west corner is `corner` (x, y) + (col, -row) * res, nan where nothing was seen.

    Along each azimuth the grid is read every res/2 metres from `start` to `radius`; the elevation is that of the
    cell's top over the eye. Starting a metre out keeps a wire or a branch right over the eye from closing the sky
    whole: a point cloud's highest point in the eye's own cell is often not what the eye stands under."""
    dsm = np.asarray(dsm, float)
    eyes = np.atleast_2d(np.asarray(eyes, float))
    nr, nc = dsm.shape
    th = (np.arange(bins) + 0.5) * 2 * np.pi / bins
    d = np.arange(start, radius, res / 2)
    dx, dy = np.outer(np.sin(th), d), np.outer(np.cos(th), d)
    out = np.full((len(eyes), bins), np.nan)
    for i, (x, y, z) in enumerate(eyes):
        col = np.floor((x + dx - corner[0]) / res).astype(np.int64)
        row = np.floor((corner[1] - (y + dy)) / res).astype(np.int64)
        inside = (col >= 0) & (col < nc) & (row >= 0) & (row < nr)
        h = np.full(dx.shape, np.nan)
        h[inside] = dsm[row[inside], col[inside]]
        el = np.degrees(np.arctan2(h - z, d[None, :]))
        with np.errstate(all="ignore"):
            out[i] = np.where(np.isnan(el).all(1), np.nan, np.nanmax(np.where(np.isnan(el), -np.inf, el), axis=1))
    return out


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


def recentre(edges, xy, direction, ground, reach: float = 20.0, min_height: float = 2.0,
             offsets=(-2.0, -1.0, 0.0, 1.0, 2.0)):
    """Each point (n, 2) moved across its street to halfway between the walls on its two sides, and the distance
    between those walls (n,): the street's width from wall to wall.

    A street line from OSM and the walls of the model do not lie exactly where each other expects: an eye placed on
    the line can stand against a wall, where the SVF is at most about one half whatever the street. The walls are
    looked for along the line square to `direction` (n, 2, the way the street runs), within `reach` metres on each
    side; a wall is an edge of the model higher than `min_height` above the point's `ground` (n,), seen from above
    (a vertical edge is a point there and is no wall). The distances are the medians over lines through points
    `offsets` metres along the street: houses standing end-on to a street leave slots between them, and a single
    line can run down one to the next street. A point where fewer than half of the lines meet a wall on both sides
    stays where it is, width nan."""
    a, b = edges
    xy = np.atleast_2d(np.asarray(xy, float))
    d = np.atleast_2d(np.asarray(direction, float))
    ground = np.broadcast_to(np.asarray(ground, float), (len(xy),))
    out, width = xy.copy(), np.full(len(xy), np.nan)
    seg = b[:, :2] - a[:, :2]
    long = np.hypot(seg[:, 0], seg[:, 1]) > 1e-6
    top = np.maximum(a[:, 2], b[:, 2])
    if not long.any():
        return out, width
    from scipy.spatial import cKDTree
    keep = np.nonzero(long)[0]
    half = float(np.max(np.hypot(*seg[keep].T)) / 2)
    tree = cKDTree((a[keep, :2] + b[keep, :2]) / 2)
    for i, p in enumerate(xy):
        n = np.array([-d[i, 1], d[i, 0]]) / max(np.hypot(*d[i]), 1e-12)   # square to the street
        c = keep[np.asarray(tree.query_ball_point(p, reach + half), dtype=np.int64)]
        c = c[top[c] > ground[i] + min_height]
        if len(c) == 0:
            continue
        s = seg[c]
        den = n[0] * s[:, 1] - n[1] * s[:, 0]           # q + t n = a + u s
        ok = np.abs(den) > 1e-9
        den = np.where(ok, den, 1.0)
        along = np.array([d[i, 0], d[i, 1]]) / max(np.hypot(*d[i]), 1e-12)
        lefts, rights = [], []
        for off in offsets:
            w = a[c, :2] - (p + off * along)
            t = (w[:, 0] * s[:, 1] - w[:, 1] * s[:, 0]) / den
            u = (w[:, 0] * n[1] - w[:, 1] * n[0]) / den
            hit = ok & (u >= 0) & (u <= 1) & (np.abs(t) <= reach)
            left, right = t[hit & (t > 0)], t[hit & (t < 0)]
            if len(left) and len(right):
                lefts.append(left.min())
                rights.append(right.max())
        if 2 * len(lefts) > len(offsets):
            lo, hi = float(np.median(rights)), float(np.median(lefts))
            out[i] = p + (lo + hi) / 2 * n
            width[i] = hi - lo
    return out, width


def cover_heights(tris, eyes, clearance: float = 0.3):
    """The height of the lowest face of the model straight above each eye (n, 3), read off the face at the eye's
    ground point; nan where nothing is above: the underside of the roof, deck or passage the eye stands under.

    A face counts when the eye's ground point falls inside it and all of it is more than `clearance` metres above
    the eye, so a building's own floor under the eye does not count."""
    tris = np.asarray(tris, float)
    eyes = np.atleast_2d(np.asarray(eyes, float))
    out = np.full(len(eyes), np.nan)
    if len(tris) == 0:
        return out
    lo = tris[:, :, 2].min(1)
    x0, x1 = tris[:, :, 0].min(1), tris[:, :, 0].max(1)
    y0, y1 = tris[:, :, 1].min(1), tris[:, :, 1].max(1)
    for i, (x, y, z) in enumerate(eyes):
        c = np.nonzero((lo > z + clearance) & (x0 <= x) & (x1 >= x) & (y0 <= y) & (y1 >= y))[0]
        if len(c) == 0:
            continue
        p, q, r = tris[c, 0], tris[c, 1], tris[c, 2]

        def side(u, v):
            return (v[:, 0] - u[:, 0]) * (y - u[:, 1]) - (v[:, 1] - u[:, 1]) * (x - u[:, 0])
        s1, s2, s3 = side(p, q), side(q, r), side(r, p)
        area = s1 + s2 + s3                                    # twice the face's area on the ground
        inside = (((s1 >= 0) & (s2 >= 0) & (s3 >= 0)) | ((s1 <= 0) & (s2 <= 0) & (s3 <= 0))) & (area != 0)
        if inside.any():
            k = np.nonzero(inside)[0]
            # barycentric weights: s2 belongs to p, s3 to q, s1 to r
            zs = (s2[k] * p[k, 2] + s3[k] * q[k, 2] + s1[k] * r[k, 2]) / area[k]
            out[i] = float(zs.min())
    return out


def covered(tris, eyes, clearance: float = 0.3):
    """Whether something of the model stands straight above each eye (n, 3): under a roof, a deck or a passage
    (cover_heights is not nan)."""
    return np.isfinite(cover_heights(tris, eyes, clearance))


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


def sunlit(skylines, azimuth, elevation):
    """(n eyes, m sun positions) True where the sun stands above the eye's skyline. skylines (n, bins) in degrees,
    bin k spanning azimuths k..k+1 times 360/bins clockwise from north, nan for open sky; azimuth and elevation (m,)
    in degrees, as geo.sun_hours.sun_position gives them."""
    sky = np.nan_to_num(np.atleast_2d(np.asarray(skylines, float)), nan=0.0)
    bins = sky.shape[1]
    k = np.floor(np.asarray(azimuth, float) % 360 / (360 / bins)).astype(int) % bins
    el = np.asarray(elevation, float)
    return (el[None, :] > 0) & (el[None, :] > sky[:, k])
