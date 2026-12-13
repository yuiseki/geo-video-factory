"""A low-poly street tree drawn from code, and the colour of its leaves by season.

    tree_mesh(form, height, crown, seed, leaves=True) -> {"verts": (n, 3), "faces": (m, 3), "part": (m,)}
    leaf_colour(genus, leaf_cycle, season) -> (r, g, b) in 0..1 (linear), or None when the tree is bare

The tree stands on its origin, z up, in metres: a six-sided trunk up to where the crown starts, limbs from there to
points on the crown's outline, and leaf clumps (once-subdivided icosahedra, jittered) filling the outline of the form:

    column  narrow and upright, widest low in the crown (ginkgo)
    vase    spreading up from a short trunk, widest high (zelkova, cherry)
    round   an ellipsoid (most broadleaves)
    cone    a conifer, widest at the bottom
    weep    round, with clumps hanging below the limbs (willow)

part is WOOD (trunk and limbs) or LEAVES per face, so a renderer gives each its material. Everything comes from
this code and the seed (one per tree, e.g. its OSM id): no asset from elsewhere, so the trees are ours to give away.
A bare tree (winter, leaves=False) keeps its limbs, which reach up to the crown's outline.
"""
from __future__ import annotations

import numpy as np

WOOD, LEAVES = 0, 1
FORMS = ("column", "vase", "round", "cone", "weep")
SEASONS = ("spring", "summer", "autumn", "winter")
CROWN_BASE = {"column": 0.25, "vase": 0.3, "round": 0.3, "cone": 0.15, "weep": 0.3}   # share of the height
CLUMPS = 16


def _icosphere():
    t = (1 + 5 ** 0.5) / 2
    v = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
         (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
         (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10),
         (8, 6, 7), (9, 8, 1)]
    verts = [np.array(p, float) / np.linalg.norm(p) for p in v]
    mid, faces = {}, []

    def middle(a, b):
        k = (min(a, b), max(a, b))
        if k not in mid:
            p = verts[a] + verts[b]
            verts.append(p / np.linalg.norm(p))
            mid[k] = len(verts) - 1
        return mid[k]

    for a, b, c in f:
        ab, bc, ca = middle(a, b), middle(b, c), middle(c, a)
        faces += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
    return np.array(verts), np.array(faces)


_SPHERE = _icosphere()


def _radius(form, t):
    """The crown's radius (share of half the crown) at t, 0 at the crown's base, 1 at the top."""
    t = np.clip(t, 0.0, 1.0)
    if form == "cone":
        return 1.0 - t
    if form == "column":
        return np.sqrt(np.clip(1 - ((t - 0.35) / 0.65) ** 2, 0, 1))
    if form == "vase":
        return np.where(t < 0.75, 0.45 + 0.55 * t / 0.75, np.sqrt(np.clip(1 - ((t - 0.75) / 0.25) ** 2, 0, 1)))
    return np.sqrt(np.clip(1 - ((t - 0.5) / 0.5) ** 2, 0, 1))          # round, weep


def _prism(a, b, ra, rb, sides=6):
    """A tapered prism from point a (radius ra) to b (radius rb): its verts and its side faces."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    axis = b - a
    axis /= np.linalg.norm(axis)
    side = np.cross(axis, [0, 0, 1.0]) if abs(axis[2]) < 0.99 else np.array([1.0, 0, 0])
    side /= np.linalg.norm(side)
    up = np.cross(axis, side)
    ang = np.arange(sides) * 2 * np.pi / sides
    ring = np.cos(ang)[:, None] * side + np.sin(ang)[:, None] * up
    verts = np.concatenate([a + ra * ring, b + rb * ring])
    faces = []
    for i in range(sides):
        j = (i + 1) % sides
        faces += [(i, j, sides + j), (i, sides + j, sides + i)]
    return verts, np.array(faces)


def tree_mesh(form, height, crown, seed, leaves=True):
    if form not in FORMS:
        raise ValueError(f"unknown tree form {form!r}: one of {FORMS}")
    rng = np.random.default_rng(int(seed) & 0xFFFFFFFF)
    R = crown / 2
    base = CROWN_BASE[form] * height
    span = height - base
    parts = []                                                      # (verts, faces, part)
    trunk_r = max(0.12, 0.02 * height)
    trunk_top = base + (0.35 if form in ("column", "cone") else 0.1) * span
    parts.append((*_prism((0, 0, 0), (0, 0, trunk_top), trunk_r, trunk_r * 0.7), WOOD))
    # limbs: from the trunk's top out to the crown's outline, spread round the tree
    n_limbs = 3 if form in ("column", "cone") else 5
    for k in range(n_limbs):
        ang = 2 * np.pi * (k + rng.uniform(-0.25, 0.25)) / n_limbs
        t = rng.uniform(0.55, 0.85) if form != "cone" else rng.uniform(0.2, 0.4)
        r = 0.8 * R * _radius(form, t)
        tip = (r * np.cos(ang), r * np.sin(ang), base + t * span)
        parts.append((*_prism((0, 0, trunk_top - 0.3), tip, trunk_r * 0.55, trunk_r * 0.15, sides=4), WOOD))
    if form in ("column", "cone"):                                  # a leader up the middle
        parts.append((*_prism((0, 0, trunk_top - 0.1), (0, 0, base + 0.9 * span), trunk_r * 0.6, trunk_r * 0.15,
                              sides=4), WOOD))
    if leaves:
        sv, sf = _SPHERE
        for k in range(CLUMPS):
            # clumps on a jittered spiral, from the crown's base to its top, out toward its outline
            t = (k + 0.5) / CLUMPS + rng.uniform(-0.03, 0.03)
            ang = k * 2.399963 + rng.uniform(-0.3, 0.3)              # golden angle
            outline = R * _radius(form, t)
            size = max(0.3 * R, 0.55 * outline) * rng.uniform(0.85, 1.1)
            reach = max(outline - size, 0.0) * rng.uniform(0.7, 1.0)
            z = base + t * span
            z = float(np.clip(z, base + size * 0.6, height - size * 0.75))
            if form == "weep":
                z -= 0.25 * size
            centre = np.array([reach * np.cos(ang), reach * np.sin(ang), z])
            squash = np.array([1.0, 1.0, 0.75]) * size
            jitter = 1 + rng.uniform(-0.12, 0.12, size=(len(sv), 1))
            parts.append((centre + sv * jitter * squash, sf, LEAVES))
    verts, faces, part, off = [], [], [], 0
    for v, f, p in parts:
        verts.append(v)
        faces.append(f + off)
        part.append(np.full(len(f), p, np.int8))
        off += len(v)
    verts = np.concatenate(verts)
    verts[:, 2] -= verts[:, 2].min()                                # stands on the origin
    top = verts[:, 2].max()
    verts[:, 2] *= height / top                                     # exactly as tall as asked
    return {"verts": verts, "faces": np.concatenate(faces), "part": np.concatenate(part)}


GREEN = {"spring": (0.30, 0.55, 0.12), "summer": (0.12, 0.30, 0.06), "autumn": (0.13, 0.27, 0.06),
         "winter": (0.09, 0.21, 0.06)}
AUTUMN = {"Ginkgo": (0.85, 0.62, 0.04), "Zelkova": (0.55, 0.22, 0.05), "Cornus": (0.50, 0.06, 0.05),
          "Acer": (0.70, 0.08, 0.03), "Cerasus": (0.62, 0.18, 0.06), "Prunus": (0.62, 0.18, 0.06),
          "Platanus": (0.45, 0.30, 0.08), "Liriodendron": (0.75, 0.55, 0.08)}
SPRING_FLOWER = {"Cerasus": (0.95, 0.80, 0.84), "Prunus": (0.95, 0.80, 0.84), "Cornus": (0.92, 0.88, 0.88)}
DEFAULT_AUTUMN = (0.50, 0.32, 0.07)


def leaf_colour(genus, leaf_cycle, season):
    if season not in SEASONS:
        raise ValueError(f"unknown season {season!r}: one of {SEASONS}")
    if leaf_cycle == "evergreen":
        return GREEN["summer"] if season != "winter" else GREEN["winter"]
    if season == "winter":
        return None
    if season == "autumn":
        return AUTUMN.get(genus, DEFAULT_AUTUMN)
    if season == "spring":
        return SPRING_FLOWER.get(genus, GREEN["spring"])
    return GREEN["summer"]
