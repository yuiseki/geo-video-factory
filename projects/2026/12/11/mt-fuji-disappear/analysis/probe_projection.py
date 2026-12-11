"""Where does the renderer draw a peak of known position and height? Synthetic peaks on a sea-level plain, an eye
camera at the origin, the drawn top measured in the frame and compared with geometry.

    python analysis/probe_projection.py [--cases=mesa|cone|all] [--out=work/probe]

Mesa: a flat top of known height and radius with a cliff; its drawn top is the near rim, so tile resolution hardly
moves it, and what is left is projection and camera. Cone: a sharp summit, to see what coarse far tiles do to it.
Prints, per case, the measured azimuth and elevation and the differences from: the great-circle bearing, the rhumb
(web-mercator straight line) bearing, and the elevation with and without the curvature drop.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
REPO = PROJECT.parents[4]
RENDER = (REPO / 'packages/renderer/dist/src/render.js').resolve()
R = 6371000.0
ORIGIN = (139.767368, 35.729886)
EYE = 10.0
W, H, FOV = 1280, 720, 8.0
SKY = '#6f9fd6'


def gc_bearing(lon1, lat1, lon2, lat2):
    p1, p2, dl = map(math.radians, (lat1, lat2, lon2 - lon1))
    return (math.degrees(math.atan2(math.sin(dl) * math.cos(p2), math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl))) + 360) % 360


def rhumb_bearing(lon1, lat1, lon2, lat2):
    p1, p2 = map(math.radians, (lat1, lat2))
    dpsi = math.log(math.tan(math.pi / 4 + p2 / 2) / math.tan(math.pi / 4 + p1 / 2))
    return (math.degrees(math.atan2(math.radians(lon2 - lon1), dpsi)) + 360) % 360


def destination(lon, lat, az, d):
    p1, l1, t, dr = math.radians(lat), math.radians(lon), math.radians(az), d / R
    p2 = math.asin(math.sin(p1) * math.cos(dr) + math.cos(p1) * math.sin(dr) * math.cos(t))
    l2 = l1 + math.atan2(math.sin(t) * math.sin(dr) * math.cos(p1), math.cos(dr) - math.sin(p1) * math.sin(p2))
    return math.degrees(l2), math.degrees(p2)


def drop(s, k):
    return s * s / (2 * R) * (1 - k)


def cases(which):
    out = []
    if which in ('mesa', 'all'):
        for az in (0.0, 90.0, 180.0, 246.73):
            for d in (10000.0, 50000.0, 100000.0):
                for k in (None, 0.13):
                    out.append({'shape': 'mesa', 'az': az, 'd': d, 'height': 2000.0, 'radius': 2000.0, 'k': k, 'lod': None})
    if which in ('cone', 'all'):
        out.append({'shape': 'cone', 'az': 246.73, 'd': 100000.0, 'height': 3000.0, 'radius': 10000.0, 'k': 0.13, 'lod': None})
    if which == 'eye':                              # eye-centred terrain against the plain mercator one
        for eye in (False, True):
            for az in (0.0, 45.0, 90.0, 135.0, 180.0, 246.73):
                out.append({'shape': 'mesa', 'az': az, 'd': 100000.0, 'height': 2000.0, 'radius': 2000.0, 'k': 0.13, 'lod': None,
                            'far': {'terrainMeshSize': 250, **({'eyeCentred': True} if eye else {})}})
    if which == 'far':                              # the far tiles: default, finer mesh, zoom floors
        for far in (None, {'terrainMeshSize': 250}, {'demTileZoomFloor': 11}, {'demTileZoomFloor': 13}):
            for az in (0.0, 90.0, 180.0, 246.73):
                out.append({'shape': 'mesa', 'az': az, 'd': 100000.0, 'height': 2000.0, 'radius': 2000.0, 'k': 0.13, 'lod': None, 'far': far})
            out.append({'shape': 'cone', 'az': 246.73, 'd': 100000.0, 'height': 3000.0, 'radius': 10000.0, 'k': 0.13, 'lod': None, 'far': far})
    return out


def measure(frame: Path, pitch: float, bearing: float):
    a = np.asarray(Image.open(frame).convert('RGB')).astype(int)
    sky = np.array([int(SKY[i:i + 2], 16) for i in (1, 3, 5)])
    diff = np.abs(a[: H - 120] - sky).sum(axis=2) > 40           # leave the credit lines at the bottom out
    rows = np.where(diff.any(axis=1))[0]
    if not len(rows):
        return None
    top = int(rows.min())
    # the azimuth from the left and right edges a few rows below the top: the top row alone is a few pixels
    probe = min(top + 6, H - 121)
    cols = np.where(diff[probe])[0]
    cols = cols[np.abs(cols - np.where(diff[top])[0].mean()) < W / 3]
    f = (H / 2) / math.tan(math.radians(FOV / 2))
    el = (pitch - 90) + math.degrees(math.atan((H / 2 - (top + 0.5)) / f))
    x = (cols.min() + cols.max() + 1) / 2
    az = bearing + math.degrees(math.atan((x - W / 2) / f))
    return {'el': el, 'az': az, 'row': top, 'px_deg': math.degrees(math.atan(1 / f))}


def main():
    o = dict((a[2:].split('=', 1) + [''])[:2] for a in sys.argv[1:] if a.startswith('--'))
    out = (PROJECT / o.get('out', 'work/probe')).resolve()
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for c in cases(o.get('cases', 'all')):
        at = destination(*ORIGIN, c['az'], c['d'])
        near = c['d'] - c['radius'] if c['shape'] == 'mesa' else c['d']   # the drawn top: near rim or summit
        k = c['k']
        el_flat = math.degrees(math.atan((c['height'] - EYE) / near))
        el_curved = math.degrees(math.atan((c['height'] - drop(near, k if k is not None else 0) - EYE) / near))
        expect = el_curved if k is not None else el_flat
        gc = gc_bearing(*ORIGIN, *at)
        rb = rhumb_bearing(*ORIGIN, *at)
        pitch = 90 + expect
        name = f"{c['shape']}-az{c['az']:g}-d{c['d'] / 1000:g}km-{'k' + str(k) if k is not None else 'flat'}"
        spec = {
            'width': W, 'height': H, 'fps': 1, 'base': 'seamlessphoto', 'world': False, 'dem': 'synthetic', 'hillshade': False,
            'exaggeration': 1, 'fov': FOV, 'maxPitch': 120, 'drawDistanceM': c['d'] + 20000,
            'sky': {'sky-color': SKY, 'horizon-color': SKY, 'fog-color': SKY, 'sky-horizon-blend': 0, 'horizon-fog-blend': 0, 'fog-ground-blend': 1},
            'syntheticPeaks': [{'at': list(at), 'height': c['height'], 'radiusM': c['radius'], 'shape': c['shape']}],
            'shots': [{'duration': 1, 'eye': {'at': list(ORIGIN), 'altitude': EYE, 'bearing': gc, 'pitch': pitch}}],
        }
        if k is not None:
            spec['earthCurvature'] = {'origin': list(ORIGIN), 'k': k}
        if c.get('far'):
            spec.update(c['far'])
            if spec.get('eyeCentred') is True:
                spec['eyeCentred'] = {'origin': list(ORIGIN)}
            name += '-' + '_'.join(f'{k2}{v}' if v is not True else k2 for k2, v in c['far'].items())
        sp = out / f'{name}.json'
        sp.write_text(json.dumps(spec))
        r = subprocess.run(['node', str(RENDER), str(sp), '--project', str(PROJECT), '--out', str(out / name), '--stills', '1'],
                           capture_output=True, text=True)
        if r.returncode:
            print(name, 'render failed', r.stderr[-400:])
            continue
        m = measure(out / name / 'frames' / '00000.jpg', pitch, gc)
        row = {'name': name, **c, 'gc': gc, 'rhumb': rb, 'el_flat': el_flat, 'el_curved': el_curved, 'measured': m}
        rows.append(row)
        if m:
            print(f"{name:42s} az {m['az']:8.3f} (gc {m['az'] - gc:+.3f}, rhumb {m['az'] - rb:+.3f})  "
                  f"el {m['el']:.3f} (expected {m['el'] - expect:+.3f}, flat {m['el'] - el_flat:+.3f}, curved {m['el'] - el_curved:+.3f})  px {m['px_deg']:.4f}")
        else:
            print(name, 'nothing drawn above the sky')
    (out / 'results.json').write_text(json.dumps(rows, indent=1))


if __name__ == '__main__':
    main()
