"""Triangle meshes from stacked rings: the lofts of the tower and its members."""
import numpy as np


def loft(rings, heights, cap: bool = True):
    """Join rings (each an (n, 2) array, anticlockwise seen from above) at the given heights into a closed surface.
    Returns (vertices (m, 3), triangles (k, 3)) with the faces wound outwards."""
    n = len(rings[0])
    verts = np.vstack([np.column_stack([r, np.full(n, z)]) for r, z in zip(rings, heights)])
    faces = []
    j = np.arange(n)
    for i in range(len(rings) - 1):
        a, b = i * n + j, (i + 1) * n + j
        a1, b1 = i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n
        faces.append(np.stack([a, a1, b1], axis=1))
        faces.append(np.stack([a, b1, b], axis=1))
    if cap:
        bottom_c, top_c = len(verts), len(verts) + 1
        bottom = np.append(np.asarray(rings[0]).mean(0), heights[0]).reshape(1, 3)
        top = np.append(np.asarray(rings[-1]).mean(0), heights[-1]).reshape(1, 3)
        verts = np.vstack([verts, bottom, top])
        faces.append(np.stack([np.full(n, bottom_c), (j + 1) % n, j], axis=1))
        last = (len(rings) - 1) * n
        faces.append(np.stack([np.full(n, top_c), last + j, last + (j + 1) % n], axis=1))
    return verts, np.vstack(faces).astype(np.int64)


def tube(a, b, diameter: float, sides: int = 8):
    """A closed prism of `sides` faces around the segment a-b, as wide as `diameter` across its corners."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    axis = b - a
    w = axis / np.linalg.norm(axis)
    helper = np.array([1.0, 0.0, 0.0]) if abs(w[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    u = np.cross(w, helper)
    u /= np.linalg.norm(u)
    v = np.cross(w, u)
    th = 2 * np.pi * np.arange(sides) / sides
    ring = (np.cos(th)[:, None] * u + np.sin(th)[:, None] * v) * diameter / 2
    verts = np.vstack([a + ring, b + ring, a, b])
    j = np.arange(sides)
    j1 = (j + 1) % sides
    faces = np.vstack([
        np.stack([j, j1, sides + j1], axis=1),
        np.stack([j, sides + j1, sides + j], axis=1),
        np.stack([np.full(sides, 2 * sides), j1, j], axis=1),
        np.stack([np.full(sides, 2 * sides + 1), sides + j, sides + j1], axis=1),
    ])
    return verts, faces.astype(np.int64)


def merge(pieces):
    """Join (vertices, triangles) pairs into one mesh."""
    verts, faces, n = [], [], 0
    for v, f in pieces:
        verts.append(v)
        faces.append(f + n)
        n += len(v)
    return np.vstack(verts), np.vstack(faces)
