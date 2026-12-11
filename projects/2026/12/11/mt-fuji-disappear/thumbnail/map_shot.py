"""Shot JSON for the S4 thumbnail map: Tokyo's slopes called 富士見坂, each with a short sightline toward Fuji.

    python thumbnail/map_shot.py   # writes shots/thumb-fujimizaka-map.json

The lines are WGS84 geodesics from each slope toward the summit, drawn only for the first few kilometres and ending in
"?": the map asks whether Fuji is still visible and does not answer it. Slope positions are approximate (slopes.json).
"""
import json
import math
from pathlib import Path

from pyproj import Geod

P = Path(__file__).resolve().parent.parent
G = Geod(ellps='WGS84')
d = json.loads((P / 'thumbnail/slopes.json').read_text())
fx, fy = d['fuji']
LINE_M, STEP_M, DOT_M = 9000, 500, 300

# Eye on the extension of the Fuji -> central Tokyo line, behind Tokyo, looking back toward Fuji.
cx, cy = 139.725, 35.685
az_back, _, _ = G.inv(fx, fy, cx, cy, return_back_azimuth=False)
ex, ey, _ = G.fwd(cx, cy, az_back, 15000)
bearing, _, _ = G.inv(ex, ey, fx, fy, return_back_azimuth=False)

ov = []
for s in d['slopes']:
    x, y = s['at']
    az, _, _ = G.inv(x, y, fx, fy, return_back_azimuth=False)
    n = LINE_M // STEP_M
    pts = G.fwd_intermediate(x, y, az, npts=n, del_s=STEP_M, return_back_azimuth=False)
    coords = [[x, y]] + [[a, b] for a, b in zip(pts.lons, pts.lats)]
    ov.append({'type': 'line', 'coords': coords, 'color': '#ffd84a', 'width': 6})
    ring = [list(G.fwd(x, y, a, DOT_M)[:2]) for a in range(0, 361, 20)]
    ov.append({'type': 'polygon', 'coords': ring, 'fill': '#ffffff', 'fillOpacity': 1, 'outline': '#182338', 'width': 2})
    ov.append({'type': 'label', 'text': '?', 'at': coords[-1], 'style': 'tag', 'color': '#ffd84a'})

shot = {
    'width': 1280, 'height': 720, 'fps': 1, 'base': 'seamlessphoto', 'world': False, 'dem': 'gsi', 'hillshade': False,
    'fov': 36.87, 'maxPitch': 120, 'drawDistanceM': 400000,
    'earthCurvature': {'origin': [cx, cy], 'k': 0.13},
    'sky': {'sky-color': '#6f9fd6', 'horizon-color': '#dfe9f3', 'fog-color': '#dfe9f3', 'sky-horizon-blend': 0.5,
            'horizon-fog-blend': 0.1, 'fog-ground-blend': 1},
    'credits': ['坂の位置は概略 (OpenStreetMap、地理院の住所検索)'],
    'shots': [{'duration': 2, 'eye': {'at': [ex, ey], 'altitude': 4500, 'bearing': (bearing - 9) % 360, 'pitch': 77},
               'overlays': ov}],
}
(P / 'shots/thumb-fujimizaka-map.json').write_text(json.dumps(shot, ensure_ascii=False, indent=1))
print('eye', round(ex, 5), round(ey, 5), 'bearing', round(bearing % 360, 3))
