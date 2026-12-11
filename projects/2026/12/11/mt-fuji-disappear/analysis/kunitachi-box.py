"""PLATEAU++ box for the Kunitachi chapter: the view down 富士見通り (Fujimi-dori) toward Mt Fuji.

    python analysis/kunitachi-box.py [--write] [--condo=<height m>]

The view point is the centre of the 円形公園 (the round park in the roundabout of the JR Kunitachi south exit plaza),
the point MLIT's 関東の富士見百景 No. 62 names and from which Fujimi-dori was laid out toward Fuji. Its position is
the mean of the roundabout way's vertices in OpenStreetMap (self-hosted Overpass, 2026-12-12).

The box is the one of analysis/slope-boxes.py: the segment from the view point 3.0 km along the bearing to Fuji's
summit, padded 400 m, split only if it exceeds the grid cell size. --write appends the boxes not yet listed to
analysis/kunitachi-boxes.txt (W,S,E,N, 4 decimals rounded outward), the format build_slopes.sh reads with BOXES=.

--condo=<h>: writes work/kunitachi-condo-<h>.geojson, the 2024 condominium's lot (CONDO below) as one prism <h> m
tall, for viewshed_map.py --extra. The lot is read by eye from the GSI seamless ortho photo (before the building;
the house, the 4 m road on the west and Fujimi-dori on the south), z18 enlarged, error about 2 to 3 m. Its area
(about 410 m2) is close to the 464.42 m2 reported for the lot. The building, seen under construction in other
imagery, stands on this lot; its own outline (setbacks) is not known, so the lot is an upper bound.
"""
from __future__ import annotations

import importlib.util
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('slope_boxes', HERE / 'slope-boxes.py')
sb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sb)

VIEW = (139.446593, 35.698573)       # 円形公園, JR Kunitachi south exit
FUJIMI_DORI_START = (139.446082, 35.698312)   # where Fujimi-dori leaves the roundabout (OSM way 1427279858)
OUT = HERE / 'kunitachi-boxes.txt'
CONDO = [(139.439684, 35.695588), (139.439847, 35.695588), (139.439847, 35.695389), (139.439708, 35.695349),
         (139.439684, 35.695358)]


def boxes() -> list[tuple[float, float, float, float]]:
    fuji = tuple(json.loads(sb.SLOPES.read_text())['fuji'])
    out = []
    for c in sb.corridor_boxes(*VIEW, fuji):
        out.append((math.floor(c[0] * 1e4) / 1e4, math.floor(c[1] * 1e4) / 1e4,
                    math.ceil(c[2] * 1e4) / 1e4, math.ceil(c[3] * 1e4) / 1e4))
    return out


def main() -> None:
    fuji = tuple(json.loads(sb.SLOPES.read_text())['fuji'])
    bs = boxes()
    end = sb.corridor_end(*VIEW, fuji)
    print(f'view {VIEW} az {sb.bearing_to(*VIEW, *fuji):.2f} end {end[0]:.5f},{end[1]:.5f}')
    for b in bs:
        print(f'{sb.fmt(b)}  ({b[2] - b[0]:.4f} x {b[3] - b[1]:.4f} deg)')
    if '--write' in sys.argv[1:]:
        have = OUT.read_text().split() if OUT.exists() else []
        new = [sb.fmt(b) for b in bs if sb.fmt(b) not in have]
        with OUT.open('a') as f:
            f.write(''.join(line + '\n' for line in new))
        print(f'appended {len(new)} boxes to {OUT.name}')
    for a in sys.argv[1:]:
        if a.startswith('--condo='):
            h = float(a.split('=', 1)[1])
            path = HERE.parent / 'work' / f'kunitachi-condo-{h:g}.geojson'
            path.parent.mkdir(exist_ok=True)
            ring = [list(c) for c in CONDO + CONDO[:1]]
            path.write_text(json.dumps({'type': 'FeatureCollection', 'features': [{
                'type': 'Feature', 'properties': {'name': 'condo 2024 (lot)', 'height': h},
                'geometry': {'type': 'Polygon', 'coordinates': [ring]}}]}))
            print(f'wrote {path.relative_to(HERE.parent)}')


if __name__ == '__main__':
    main()
