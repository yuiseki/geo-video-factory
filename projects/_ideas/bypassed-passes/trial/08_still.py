"""いまも国道が峠を越える所: 峠の名前の点から 100 m 以内を、トンネルでない国道の線が通り、直線で 1.2 km 以内の同じ番号の道の点のうち、峠より 5 m 以上高い点が 2 割以下の所。車が通れない種類の道 (path、footway、track、steps) は除く。
峠の名前は、国土地理院の注記 (国道の 50 m 以上のトンネルから 2.5 km 以内だけ集めた) と、全国の OSM の峠の点。だから「少なくとも」の数。
今の国道が別のトンネルで下を抜ける所 (05_tally の S、番号が同じ物) は除く。標高は DEM10B。出力: still.pkl"""
import importlib
import math
import pickle
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
T = importlib.import_module('05_tally')
H = importlib.import_module('04_height')
N = importlib.import_module('03_count').NAMES
C = T.C
nat = pickle.load(open(C.parent / 'narrow-national-routes/osm.pkl', 'rb'))
cell = {}
for k, (i, refs, t, xy) in enumerate(nat):
    if t.get('tunnel') or t.get('highway', '').startswith('motorway') or len(xy) < 2 or t.get('highway') in ('path', 'footway', 'track', 'steps', 'cycleway', 'construction', 'proposed'):
        continue
    for p, q in zip(xy, xy[1:]):
        for u in {(int(p[0] * 50), int(p[1] * 50)), (int(q[0] * 50), int(q[1] * 50))}:
            cell.setdefault(u, []).append((p, q, k))
drop = [(r['pts'][0][0], r['pts'][0][1]) for r in T.S]
out = []
for n, pts in N:
    if '峠' not in n:
        continue
    best = (1e9,)
    for x, y, _ in pts:
        kx = 111320 * math.cos(math.radians(y))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for p, q, k in cell.get((int(x * 50) + a, int(y * 50) + b), []):
                    ax, ay, vx, vy = (p[0] - x) * kx, (p[1] - y) * 110950, (q[0] - p[0]) * kx, (q[1] - p[1]) * 110950
                    f = min(1, max(0, -(ax * vx + ay * vy) / (vx * vx + vy * vy + 1e-9)))
                    d = math.hypot(ax + f * vx, ay + f * vy)
                    if d < best[0]:
                        best = (d, p[0] + f * (q[0] - p[0]), p[1] + f * (q[1] - p[1]), k)
    if best[0] > 100 or any(abs(best[1] - u) < .01 and abs(best[2] - v) < .008 for u, v in drop):
        continue
    if any(abs(best[1] - o[1]) < .004 and abs(best[2] - o[2]) < .003 for o in out):
        continue
    refs, h = nat[best[3]][1], H.height(best[1], best[2], False)
    near = set()
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for p, q, k in cell.get((int(best[1] * 50) + a, int(best[2] * 50) + b), []):
                if set(nat[k][1]) & set(refs) and math.hypot((p[0] - best[1]) * 91000, (p[1] - best[2]) * 111000) < 1200:
                    near.add(tuple(p[:2]))
    near = sorted(near)[::max(1, len(near) // 40)]
    if not near or np.mean([(H.height(x, y, False) or 0) > h + 5 for x, y in near]) > .2:
        continue
    t = nat[best[3]][2]
    out.append((n, best[1], best[2], refs, h, {k: v for k, v in t.items() if 'conditional' in k or 'seasonal' in k or k in ('highway', 'lanes', 'width', 'access', 'motor_vehicle')}))
out.sort(key=lambda o: -o[4])
pickle.dump(out, open(C / 'still.pkl', 'wb'))
print('いまも国道が越える峠 (少なくとも)', len(out))
for o in out[:25]:
    print(o[0], o[3], round(o[4]), o[5], round(o[1], 4), round(o[2], 4))
q = np.array([o[4] for o in out])
print('1,000 m 以上', (q >= 1000).sum(), '中央値', np.median(q), '季節の印', [o[0] for o in out if any('cond' in k or 'seas' in k for k in o[5])])
