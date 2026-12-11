"""Whether the summit of Mt Fuji is in sight at points on 富士見通り (Fujimi-dori), read from viewshed_map.py outputs.

    python analysis/kunitachi_probe.py work/kunitachi-view-with [work/kunitachi-view-without ...]

Points: the 円形公園 (the view point), then every 25 m along Fujimi-dori's centre line in OpenStreetMap (self-hosted
Overpass, 2026-12-12) from the roundabout to the corner of the 2024 condominium's lot (about 650 m). For each point the
cells within RADIUS metres are read: 'vis' is the share of known ground cells there from which the summit is in sight;
'unk' and 'bld' count unknown and building cells. A centre line can run under a cell that is a building in the data
(a bridge, an overhang, a misplaced footprint), hence the neighbourhood.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from pyproj import Geod, Transformer

PROJECT = Path(__file__).resolve().parent.parent
VIEW = (139.446593, 35.698573)
FUJIMI_DORI = [(139.446082, 35.6983124), (139.4460194, 35.6982932), (139.4459609, 35.6982707),
               (139.4457639, 35.698174), (139.4442105, 35.6974251), (139.4437345, 35.697196),
               (139.4426299, 35.6966668), (139.4411385, 35.6959532), (139.4410944, 35.6959342),
               (139.4398367, 35.6953252)]
STEP = 25.0
RADIUS = 4.0
G = Geod(ellps='WGS84')
TO_PLANE = Transformer.from_crs('EPSG:4326', 'EPSG:6677', always_xy=True)


def points() -> list[tuple[str, float, float]]:
    out = [('円形公園', *VIEW)]
    d_done, carry = 0.0, 0.0
    for a, b in zip(FUJIMI_DORI[:-1], FUJIMI_DORI[1:]):
        az, _, d = G.inv(*a, *b)
        s = carry
        while s <= d:
            lon, lat, _ = G.fwd(*a, az, s)
            out.append((f'{d_done + s:4.0f} m', lon, lat))
            s += STEP
        carry = s - d
        d_done += d
    return out


def read(path: Path, lon: float, lat: float) -> tuple[float, int, int]:
    z = np.load(path / 'viewshed.npz')
    x0, y1 = z['origin']
    res = float(z['res'])
    x, y = TO_PLANE.transform(lon, lat)
    c, r = int((x - x0) / res), int((y1 - y) / res)
    k = max(1, int(RADIUS / res))
    sl = (slice(r - k, r + k + 1), slice(c - k, c + k + 1))
    vis, unk, bld = z['visible'][sl], z['unknown'][sl], z['building'][sl]
    ground = ~unk & ~bld
    return (float(vis[ground].mean()) if ground.any() else float('nan')), int(unk.sum()), int(bld.sum())


def main() -> None:
    dirs = [PROJECT / a for a in sys.argv[1:]]
    print('point     ' + '  '.join(f'{d.name:>28}' for d in dirs))
    for name, lon, lat in points():
        cols = []
        for d in dirs:
            v, u, b = read(d, lon, lat)
            cols.append(f'vis {v:4.2f} unk {u:3d} bld {b:3d}'.rjust(28))
        print(f'{name:8} ' + '  '.join(cols) + f'   {lon:.6f},{lat:.6f}')


if __name__ == '__main__':
    main()
