"""Shared helpers: GSI elevation tiles, distances, and a single track picked out of OSM ways.

データ: 国土地理院 標高タイル (dem_png、z14 までは DEM10B、10 m)。地理院タイル利用規約、出典の明記が要る。
      キャッシュは REPO/tmp/.cache/gsi を共有する。
"""
import math
import pathlib
import sys
import time

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[6]
sys.path.insert(0, str(REPO / "packages/pipeline"))
from plateau_pp.gsi_dem_grid import _decode_dem_png_nan  # noqa: E402
from plateau_pp.gsi_footprints import _cached, default_fetch  # noqa: E402

GSI = REPO / "tmp/.cache/gsi"
URL = "https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.png"
R = 6371008.8


def _fetch(url):
    time.sleep(0.05)
    return default_fetch(url)


class Dem:
    def __init__(self, z=14, layer="dem_png"):
        self.z, self.layer, self.tiles = z, layer, {}

    def px(self, lon, lat):
        n = 2 ** self.z * 256
        return (lon + 180) / 360 * n - 0.5, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n - 0.5

    def tile(self, tx, ty):
        if (tx, ty) not in self.tiles:
            try:
                data = _cached(GSI, f"{self.layer}/{self.z}/{tx}/{ty}.png",
                               URL.format(layer=self.layer, z=self.z, x=tx, y=ty), _fetch)
                self.tiles[tx, ty] = _decode_dem_png_nan(data)
            except Exception:  # no tile: open sea
                self.tiles[tx, ty] = np.full((256, 256), np.nan)
        return self.tiles[tx, ty]

    def sample(self, lon, lat):
        x, y = self.px(lon, lat)
        x0, y0 = math.floor(x), math.floor(y)
        fx, fy = x - x0, y - y0
        v = [[self.tile((x0 + i) // 256, (y0 + j) // 256)[(y0 + j) % 256, (x0 + i) % 256] for i in (0, 1)] for j in (0, 1)]
        return v[0][0] * (1 - fx) * (1 - fy) + v[0][1] * fx * (1 - fy) + v[1][0] * (1 - fx) * fy + v[1][1] * fx * fy

    def grid(self, west, south, east, north):
        """Elevation array over a box, with the lon/lat of its pixel centres."""
        x0, y0 = (math.floor(v) for v in self.px(west, north))
        x1, y1 = (math.ceil(v) for v in self.px(east, south))
        out = np.full((y1 - y0, x1 - x0), np.nan)
        for ty in range(y0 // 256, (y1 - 1) // 256 + 1):
            for tx in range(x0 // 256, (x1 - 1) // 256 + 1):
                t = self.tile(tx, ty)
                ax, ay = max(x0, tx * 256), max(y0, ty * 256)
                bx, by = min(x1, tx * 256 + 256), min(y1, ty * 256 + 256)
                out[ay - y0:by - y0, ax - x0:bx - x0] = t[ay - ty * 256:by - ty * 256, ax - tx * 256:bx - tx * 256]
        n = 2 ** self.z * 256
        lons = (np.arange(x0, x1) + 0.5) / n * 360 - 180
        lats = np.degrees(np.arctan(np.sinh(math.pi * (1 - 2 * (np.arange(y0, y1) + 0.5) / n))))
        return out, lons, lats


def dist(a, b):
    """Great-circle metres between (lon, lat) points."""
    (x1, y1), (x2, y2) = a, b
    p1, p2 = math.radians(y1), math.radians(y2)
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(x2 - x1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


def one_track(ways, start, end):
    """Shortest chain of ways between the vertices nearest to start and end.

    ways: list of (coords [(lon, lat), ...], flags dict). Double tracks are mapped as two ways;
    the shortest path follows one of them. Returns a list of (lon, lat, flags) along the path.
    """
    import heapq
    graph, flag = {}, {}
    for coords, flags in ways:
        key = [(round(x, 7), round(y, 7)) for x, y in coords]
        for a, b in zip(key, key[1:]):
            d = dist(a, b)
            graph.setdefault(a, []).append((b, d))
            graph.setdefault(b, []).append((a, d))
            flag[a, b] = flag[b, a] = flags
    nodes = list(graph)
    src = min(nodes, key=lambda n: dist(n, start))
    dst = min(nodes, key=lambda n: dist(n, end))
    best, prev, heap = {src: 0.0}, {}, [(0.0, src)]
    while heap:
        d, u = heapq.heappop(heap)
        if u == dst:
            break
        if d > best[u]:
            continue
        for v, w in graph[u]:
            if d + w < best.get(v, math.inf):
                best[v], prev[v] = d + w, u
                heapq.heappush(heap, (d + w, v))
    if dst not in prev:
        raise SystemExit("the ways do not connect start and end")
    path = [dst]
    while path[-1] != src:
        path.append(prev[path[-1]])
    path.reverse()
    return [(x, y, flag[path[max(i, 1) - 1], path[max(i, 1)]]) for i, (x, y) in enumerate(path)]


def resample(track, step=50.0):
    """Points every `step` metres along a track from one_track: (cum_m, lon, lat, flags)."""
    cum = [0.0]
    for a, b in zip(track, track[1:]):
        cum.append(cum[-1] + dist(a[:2], b[:2]))
    out, i = [], 1
    for s in np.arange(0, cum[-1], step):
        while cum[i] < s:
            i += 1
        t = (s - cum[i - 1]) / max(cum[i] - cum[i - 1], 1e-9)
        a, b = track[i - 1], track[i]
        out.append((float(s), a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), b[2]))
    return out, cum[-1]


def load_ways(path, where):
    import duckdb
    from shapely import wkb
    rows = duckdb.connect().execute(f"select geom, tunnel, bridge, name from '{path}' where {where}").fetchall()
    return [(list(wkb.loads(bytes(g)).coords), {"tunnel": t not in (None, "no"), "bridge": b not in (None, "no")})
            for g, t, b, _ in rows]
