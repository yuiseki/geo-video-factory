"""Shots of the 30-second opening (opening.md) at eye level on the top of Nippori Fujimizaka.

    python opening/shots.py     # writes shots/opening-eye-a.json, shots/opening-eye-b.json, work/opening/manifest.json

The camera, the buildings and the 78 buildings that hide Fuji (5 red, 73 orange) are those of shots/eye-tele-focus.json.
The far terrain is the ECEF mesh of work/far/mesh-tele (analysis/far_terrain.py glb), so Fuji's skyline is exact.
Both go into one manifest under work/opening/ (links pp -> the PLATEAU++ box, far -> the mesh), since the renderer
reads one manifest.

eye-a (cuts 1-3): the hiding buildings start hidden (Fuji in view, the computed view without them), come back on
"ビルの壁です" and turn see-through on "裏にあります". eye-b (cut 6): the same buildings in red and orange.
Times come from the measured narration (opening/timeline.json).
"""
import hashlib
import json
import os
from pathlib import Path

P = Path(__file__).resolve().parent.parent
T = json.loads((P / 'opening/timeline.json').read_text())

base = json.loads((P / 'shots/eye-tele-focus.json').read_text())
red, orange = (g['ids'] for g in base['plateauBuildings']['focus'])

# one manifest: the PLATEAU++ tiles and the far-terrain mesh
w = P / 'work/opening'
w.mkdir(parents=True, exist_ok=True)
for name, target in (('pp', '../../assets/plateau-pp'), ('far', '../far/mesh-tele')):
    link = w / name
    if not link.is_symlink():
        os.symlink(target, link)
pp = json.loads((w / 'pp/manifest.json').read_text())
far = json.loads((w / 'far/manifest.json').read_text())
tiles = [dict(t, glb='pp/' + t['glb']) for t in pp['tiles']] + [dict(t, glb='far/' + t['glb']) for t in far['tiles']]
(w / 'manifest.json').write_text(json.dumps(dict(pp, tiles=tiles, tile_count=len(tiles))))


def shot(duration: float, focus: list[dict]) -> dict:
    s = {k: v for k, v in base.items() if k not in ('shots', 'plateauBuildings', 'fps')}
    s['fps'] = 30
    s['plateauBuildings'] = dict(base['plateauBuildings'], manifest='work/opening/manifest.json', focus=focus)
    s['credits'] = base['credits']
    s['shots'] = [dict(base['shots'][0], duration=duration)]
    return s


a = T['eye_a']
# the hiding buildings sprout in waves: the 73 orange ones in 7 waves (order by a hash of the id, so it reads as
# scattered), then the 5 red ones, the nearest and tallest, so the wall closes last
WAVES, RISE = 7, 0.7
waves = [sorted(orange, key=lambda i: hashlib.md5(i.encode()).hexdigest())[k::WAVES] for k in range(WAVES)] + [red]
r0, r1 = a['rise']
step = (r1 - r0 - RISE) / (len(waves) - 1)
t0, t1 = a['through']
see = [[0, 1], [t0, 1], [t1, a['through_opacity']], [a['duration'], a['through_opacity']]]
focus_a = []
for k, ids in enumerate(waves):
    s0 = round(r0 + k * step, 3)
    focus_a.append({'ids': ids, 'rise': [[0, 0], [s0, 0], [round(s0 + RISE, 3), 1]], 'opacity': see})
(P / 'shots/opening-eye-a.json').write_text(json.dumps(shot(a['duration'], focus_a), ensure_ascii=False, indent=1))

b = T['eye_b']
(P / 'shots/opening-eye-b.json').write_text(json.dumps(shot(b['duration'], [
    {'ids': red, 'color': '#ff3020', 'opacity': 1},
    {'ids': orange, 'color': '#ff9020', 'opacity': 1},
]), ensure_ascii=False, indent=1))
print('eye-a', a['duration'], 's, eye-b', b['duration'], 's,', len(tiles), 'tiles')
