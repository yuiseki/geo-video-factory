"""The fewest buildings to remove so that a given share of Fuji shows, solved exactly (MILP, HiGHS), against the
greedy order of sightline.py.

    python analysis/min_cover.py [--in=work/sightline] [--targets=0.25,0.5,0.75,0.9,0.95,1]

x_b = 1 removes building b; y_c = 1 counts Fuji cell c as visible, allowed only if every building covering c is
removed (y_c <= x_b). Minimise sum x_b subject to sum y_c >= target * (Fuji cells visible with terrain alone).
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix, vstack

PROJECT = Path(__file__).resolve().parent.parent
o = dict((a[2:].split('=', 1) + [''])[:2] for a in sys.argv[1:] if a.startswith('--'))
src = PROJECT / o.get('in', 'work/sightline')
z = np.load(src / 'cover.npz')
summary = json.loads((src / 'summary.json').read_text())
fuji = z['fuji']
nb = len(z['ids'])
cell_index = {int(c): i for i, c in enumerate(fuji)}
rows, cols = [], []                                     # one row per (cell, covering building): y_c - x_b <= 0
pairs = 0
for b in range(nb):
    for c in z['cells'][z['starts'][b]:z['starts'][b + 1]]:
        rows.append(pairs)
        cols.append(b)
        rows.append(pairs)
        cols.append(nb + cell_index[int(c)])
        pairs += 1
vals = np.tile([-1.0, 1.0], pairs)
A_link = coo_matrix((vals, (rows, cols)), shape=(pairs, nb + len(fuji)))
total = len(fuji)
greedy = summary['greedy_removal']
print(f'{nb} buildings cover Fuji; {total} Fuji cells visible with terrain alone; {pairs} cover pairs')
for t in [float(v) for v in o.get('targets', '0.25,0.5,0.75,0.9,0.95,1').split(',')]:
    need = int(np.ceil(t * total))
    A_share = coo_matrix((np.ones(total), (np.zeros(total, int), nb + np.arange(total))), shape=(1, nb + len(fuji)))
    cons = [LinearConstraint(A_link, -np.inf, 0), LinearConstraint(A_share, need, np.inf)]
    c = np.concatenate([np.ones(nb), np.zeros(total)])
    integ = np.concatenate([np.ones(nb), np.zeros(total)])
    r = milp(c, constraints=cons, integrality=integ, bounds=Bounds(0, 1), options={'time_limit': 300})
    g = next((i + 1 for i, s in enumerate(greedy) if s['fuji_visible_after'] >= need), None)
    chosen = sorted(z['ids'][np.round(r.x[:nb]).astype(bool)].tolist()) if r.x is not None else []
    print(f'{t:5.0%}: exact minimum {round(r.fun) if r.x is not None else "?"} ({r.message.split(".")[0]}), greedy {g}'
          + (f'  {chosen}' if len(chosen) <= 6 else ''))
