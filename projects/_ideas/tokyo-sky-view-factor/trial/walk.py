"""Walking distance along OSM ways, from a station gate to every eye.

A way is cut into pieces of at most `step` metres; ways meet where their vertices coincide (to the millimetre).
A point off the ways (a gate inside the station, an eye in a park) joins the nearest vertex within `snap` metres and
the straight gap is added; the start joins only a way at street level (not a tunnel, a bridge, a deck or a corridor
indoors) in the connected network with the most of them, so a gate does not land on a stray
piece of footway. Platforms, motorways, ways under construction, ways closed to the public and corridors indoors (inside a station:
at Ueno they joined the park side to the far side) are not walked. A station concourse open to its customers is.
"""
from __future__ import annotations

import numpy as np

NOT_WALKED = {"platform", "motorway", "motorway_link", "construction", "proposed", "raceway", "bus_guideway"}


def at_ground(tags):
    """A way a gate can open onto: outdoors and at street level (not a tunnel, a bridge or a deck, not indoors)."""
    return (tags.get("tunnel", "no") == "no" and tags.get("bridge", "no") == "no" and tags.get("covered", "no") == "no"
            and tags.get("indoor", "no") == "no" and tags.get("layer", "0") == "0")


def walkable(tags):
    if tags.get("highway") in NOT_WALKED or "highway" not in tags:
        return False
    if tags.get("foot") == "no" or tags.get("indoor", "no") != "no":
        return False
    return tags.get("access") not in ("private", "no") or tags.get("foot") in ("yes", "designated", "permissive")


class Network:
    def __init__(self, ways, step=5.0, snap=60.0, join=0.0):
        """ways: dicts with "tags" and "xy" (n, 2) in metres. join: vertices of different ways closer than this are
        joined by a straight step (a sidewalk drawn beside a road or a square without a shared node); 0 joins none."""
        from scipy.sparse import coo_matrix
        from scipy.spatial import cKDTree
        index, pts, a, b, w, ground, owner = {}, [], [], [], [], set(), []

        def node(p):
            k = (round(p[0], 3), round(p[1], 3))
            if k not in index:
                index[k] = len(pts)
                pts.append(p)
                owner.append(current[0])
            return index[k]

        current = [0]
        for number, wy in enumerate(ways):
            if not walkable(wy.get("tags", {})):
                continue
            current[0] = number
            q = np.asarray(wy["xy"], float)
            for p0, p1 in zip(q[:-1], q[1:]):
                length = float(np.hypot(*(p1 - p0)))
                if length == 0:
                    continue
                k = max(1, int(np.ceil(length / step)))
                ids = [node(p0 + (p1 - p0) * t) for t in np.linspace(0, 1, k + 1)]
                if at_ground(wy.get("tags", {})):
                    ground.update(ids)
                for i, j in zip(ids[:-1], ids[1:]):
                    a.append(i); b.append(j); w.append(length / k)
        self.xy = np.array(pts).reshape(-1, 2)
        if join > 0 and len(self.xy):
            owner = np.array(owner)
            for i, j in cKDTree(self.xy).query_pairs(join, output_type="ndarray"):
                if owner[i] != owner[j]:
                    a.append(i); b.append(j); w.append(float(np.hypot(*(self.xy[i] - self.xy[j]))))
        self.snap = snap
        n = len(self.xy)
        edges = {}                       # one edge per pair, the shortest: coo_matrix would add duplicates up
        for i, j, x in zip(a, b, w):
            key = (min(i, j), max(i, j))
            edges[key] = min(x, edges.get(key, np.inf))
        ij = np.array(list(edges), dtype=np.int64).reshape(-1, 2)
        self.graph = coo_matrix((list(edges.values()), (ij[:, 0], ij[:, 1])), shape=(n, n)).tocsr()
        self.tree = cKDTree(self.xy) if n else None
        self.main_tree = None
        if n:
            from scipy.sparse.csgraph import connected_components
            _, label = connected_components(self.graph, directed=False)
            start = np.zeros(n, bool)
            start[list(ground)] = True
            biggest = np.bincount(label[start], minlength=label.max() + 1).argmax() if start.any() else -1
            self.main = np.nonzero((label == biggest) & start)[0]
            self.main_tree = cKDTree(self.xy[self.main]) if len(self.main) else None

    def from_point(self, start, targets, limit=np.inf):
        """Walking metres from start to each of targets (inf when unreachable or farther than limit)."""
        from scipy.sparse.csgraph import dijkstra
        targets = np.asarray(targets, float).reshape(-1, 2)
        if self.main_tree is None:
            return np.full(len(targets), np.inf)
        g0, s = self.main_tree.query(start)
        s = self.main[s]
        if g0 > self.snap:
            return np.full(len(targets), np.inf)
        d = dijkstra(self.graph, directed=False, indices=int(s), limit=limit)
        gap, t = self.tree.query(targets)
        out = d[t] + g0 + gap
        out[gap > self.snap] = np.inf
        out[out > limit] = np.inf
        return out
