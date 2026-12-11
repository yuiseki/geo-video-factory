"""PLATEAU++ boxes for the sight corridors of the 富士見坂 slopes (thumbnail/slopes.json), toward Mt Fuji.

    python analysis/slope-boxes.py [--write]

For each slope: the corridor is the segment from the slope 3.0 km along the bearing to Fuji's summit, and its box
is that segment's bounding box padded 400 m on every side (room for the approximate slope positions). Metres are
a local flat-earth approximation at the slope's latitude, fine at this scale. A box larger than MAX_DLON x MAX_DLAT
(the size of the analysis/thumbmap-boxes.txt grid cells) is split into pieces along the segment.

Then the corridors' union, less the union of the existing boxes (analysis/thumbmap-boxes.txt), is cut by the
existing boxes' grid extended outward (same origin and cell size), and each cell keeps the bounding box of its part.
Corridors that overlap thus share boxes instead of making near-duplicates. Slivers left at the cell edges are then
merged into a neighbour, smallest merged area first, while the merged box stays within the size limit and is at
most MERGE_WASTE times the area of the pieces it replaces. --write puts the result in analysis/slope-boxes.txt (W,S,E,N, 4 decimals rounded outward, the format
build_slopes.sh reads). Prints, per slope, the boxes (existing or new) that its corridor touches.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from shapely.geometry import box as sbox
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
SLOPES = PROJECT / 'thumbnail' / 'slopes.json'
EXISTING = HERE / 'thumbmap-boxes.txt'
OUT = HERE / 'slope-boxes.txt'

LENGTH_M = 3000.0
PAD_M = 400.0
MAX_DLON = 0.041               # 0.040 in the grid; a corridor running almost due west needs 0.0406
MAX_DLAT = 0.030
M_PER_DEG_LAT = 110_950.0       # WGS84 at 35.6 deg N
MERGE_WASTE = 1.25


def m_per_deg_lon(lat: float) -> float:
    return 111_320.0 * math.cos(math.radians(lat))


def bearing_to(lon: float, lat: float, lon2: float, lat2: float) -> float:
    """Flat-earth bearing (deg clockwise from north), scaled at the mean latitude of the two points."""
    kx = m_per_deg_lon((lat + lat2) / 2)
    dx = (lon2 - lon) * kx
    dy = (lat2 - lat) * M_PER_DEG_LAT
    return math.degrees(math.atan2(dx, dy)) % 360


def corridor_end(lon: float, lat: float, fuji: tuple[float, float], length: float = LENGTH_M) -> tuple[float, float]:
    az = math.radians(bearing_to(lon, lat, *fuji))
    return (lon + length * math.sin(az) / m_per_deg_lon(lat), lat + length * math.cos(az) / M_PER_DEG_LAT)


def padded_box(a: tuple[float, float], b: tuple[float, float], pad: float = PAD_M) -> tuple[float, float, float, float]:
    lat0 = (a[1] + b[1]) / 2
    px, py = pad / m_per_deg_lon(lat0), pad / M_PER_DEG_LAT
    return (min(a[0], b[0]) - px, min(a[1], b[1]) - py, max(a[0], b[0]) + px, max(a[1], b[1]) + py)


def fits(b: tuple[float, float, float, float]) -> bool:
    return b[2] - b[0] <= MAX_DLON + 1e-9 and b[3] - b[1] <= MAX_DLAT + 1e-9


def corridor_boxes(lon: float, lat: float, fuji: tuple[float, float]) -> list[tuple[float, float, float, float]]:
    """The padded box of the corridor, split along the segment into as few pieces as keep each within the limit."""
    end = corridor_end(lon, lat, fuji)
    for n in range(1, 20):
        pts = [(lon + (end[0] - lon) * i / n, lat + (end[1] - lat) * i / n) for i in range(n + 1)]
        pieces = [padded_box(pts[i], pts[i + 1]) for i in range(n)]
        if all(fits(p) for p in pieces):
            return pieces
    raise ValueError('corridor cannot be split to fit')


def read_boxes(path: Path) -> list[tuple[float, float, float, float]]:
    return [tuple(float(v) for v in line.split(',')) for line in path.read_text().split() if line.strip()]


def grid(existing: list) -> tuple[float, float, float, float]:
    """(origin lon, origin lat, cell width, cell height) of the existing boxes' grid."""
    w0, s0 = min(b[0] for b in existing), min(b[1] for b in existing)
    dx = sorted(b[2] - b[0] for b in existing)[len(existing) // 2]
    dy = (max(b[3] for b in existing) - s0) / round((max(b[3] for b in existing) - s0) / (existing[0][3] - existing[0][1]))
    return w0, s0, dx, dy


def plan() -> tuple[list, list, list]:
    """(slopes, existing boxes, new boxes)."""
    data = json.loads(SLOPES.read_text())
    fuji = tuple(data['fuji'])
    existing = read_boxes(EXISTING)
    covered = unary_union([sbox(*b) for b in existing])
    corridors = unary_union([sbox(*b) for s in data['slopes'] for b in corridor_boxes(*s['at'], fuji)])
    rest = corridors.difference(covered)
    w0, s0, dx, dy = grid(existing)
    W, S, E, N = rest.bounds
    new = []
    for j in range(math.floor((N - s0) / dy), math.floor((S - s0) / dy) - 1, -1):      # north to south
        for i in range(math.floor((W - w0) / dx), math.floor((E - w0) / dx) + 1):       # west to east
            part = rest.intersection(sbox(w0 + i * dx, s0 + j * dy, w0 + (i + 1) * dx, s0 + (j + 1) * dy))
            if part.area > 1e-8:                                                       # > about 0.1 ha
                c = part.bounds
                new.append((math.floor(c[0] * 1e4) / 1e4, math.floor(c[1] * 1e4) / 1e4,
                            math.ceil(c[2] * 1e4) / 1e4, math.ceil(c[3] * 1e4) / 1e4))
    return data['slopes'], existing, merge(new)


def merge(boxes: list) -> list:
    boxes = list(boxes)
    while True:
        best = None
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a, b = boxes[i], boxes[j]
                m = (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
                area = (m[2] - m[0]) * (m[3] - m[1])
                if fits(m) and area <= MERGE_WASTE * unary_union([sbox(*a), sbox(*b)]).area:
                    if best is None or area < best[0]:
                        best = (area, i, j, m)
        if best is None:
            return boxes
        _, i, j, m = best
        boxes[i] = m
        del boxes[j]


def fmt(b) -> str:
    return ','.join(f'{v:.4f}' for v in b)


def main() -> None:
    slopes, existing, new = plan()
    fuji = tuple(json.loads(SLOPES.read_text())['fuji'])
    if '--write' in sys.argv[1:]:
        OUT.write_text(''.join(fmt(b) + '\n' for b in new))
        print(f'wrote {len(new)} boxes to {OUT.relative_to(PROJECT)}')
    labelled = [(f'existing#{i + 1}', b) for i, b in enumerate(existing)] + \
               [(f'new#{i + 1}', b) for i, b in enumerate(new)]
    for i, b in enumerate(new):
        print(f'new#{i + 1} {fmt(b)}  ({b[2] - b[0]:.4f} x {b[3] - b[1]:.4f} deg)')
    for s in slopes:
        lon, lat = s['at']
        end = corridor_end(lon, lat, fuji)
        corr = unary_union([sbox(*b) for b in corridor_boxes(lon, lat, fuji)])
        hits = [name for name, b in labelled if corr.intersection(sbox(*b)).area > 1e-10]
        print(f"{s['name']}: az {bearing_to(lon, lat, *fuji):.1f} end {end[0]:.4f},{end[1]:.4f} -> {' '.join(hits)}")


if __name__ == '__main__':
    main()
