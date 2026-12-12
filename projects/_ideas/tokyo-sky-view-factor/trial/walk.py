"""Walking distance along OSM ways, from a station gate to every eye.

A way is cut into pieces of at most `step` metres; ways meet where their vertices coincide (to the millimetre).
A point off the ways (a gate inside the station, an eye in a park) joins the nearest vertex within `snap` metres and
the straight gap is added; the start joins only the largest connected network, so a gate does not land on a stray
piece of footway. Platforms, motorways, ways under construction and ways closed to the public are not walked.
"""
from __future__ import annotations

import numpy as np

NOT_WALKED = {"platform", "motorway", "motorway_link", "construction", "proposed", "raceway", "bus_guideway"}


def walkable(tags):
    if tags.get("highway") in NOT_WALKED or "highway" not in tags:
        return False
    if tags.get("foot") == "no":
        return False
    return tags.get("access") not in ("private", "no", "customers") or tags.get("foot") in ("yes", "designated", "permissive")


class Network:
    def __init__(self, ways, step=5.0, snap=60.0):
        """ways: dicts with "tags" and "xy" (n, 2) in metres."""
        from scipy.sparse import coo_matrix
        from scipy.spatial import cKDTree
        index, pts, a, b, w = {}, [], [], [], []

        def node(p):
            k = (round(p[0], 3), round(p[1], 3))
            if k not in index:
                index[k] = len(pts)
                pts.append(p)
            return index[k]

        for wy in ways:
            if not walkable(wy.get("tags", {})):
                continue
            q = np.asarray(wy["xy"], float)
            for p0, p1 in zip(q[:-1], q[1:]):
                length = float(np.hypot(*(p1 - p0)))
                if length == 0:
                    continue
                k = max(1, int(np.ceil(length / step)))
                ids = [node(p0 + (p1 - p0) * t) for t in np.linspace(0, 1, k + 1)]
                for i, j in zip(ids[:-1], ids[1:]):
                    a.append(i); b.append(j); w.append(length / k)
        self.xy = np.array(pts).reshape(-1, 2)
        self.snap = snap
        n = len(self.xy)
        self.graph = coo_matrix((w, (a, b)), shape=(n, n)).tocsr()
        self.tree = cKDTree(self.xy) if n else None
        self.main_tree = None
        if n:
            from scipy.sparse.csgraph import connected_components
            _, label = connected_components(self.graph, directed=False)
            self.main = np.nonzero(label == np.bincount(label).argmax())[0]
            self.main_tree = cKDTree(self.xy[self.main])

    def from_point(self, start, targets, limit=np.inf):
        """Walking metres from start to each of targets (inf when unreachable or farther than limit)."""
        from scipy.sparse.csgraph import dijkstra
        targets = np.asarray(targets, float).reshape(-1, 2)
        if self.tree is None:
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
