"""Summary of analysis/slope_views.sh: per slope, the share of open ground near the slope point from which Fuji's
summit is in sight, with and without buildings. Slope points are approximate (some are chome centres), so it looks
at a disc of --r metres (default 250) around the point, not at the point itself.

    <pipeline venv python> analysis/slope_views_summary.py [--r=250] > work/slope-views-summary.json
"""
import json, sys
from pathlib import Path
import numpy as np
from pyproj import Transformer

P = Path(__file__).resolve().parent.parent
TO_PLANE = Transformer.from_crs('EPSG:4326', 'EPSG:6677', always_xy=True)
r = float(dict(a[2:].split('=') for a in sys.argv[1:] if a.startswith('--')).get('r', 250))
out = []
for i, s in enumerate(json.loads((P / 'thumbnail/slopes.json').read_text())['slopes']):
    row = {'i': i, 'name': s['name'], 'src': s['src']}
    for m in ('with', 'without'):
        z = np.load(P / f'work/slope-views/{i}-{m}/viewshed.npz')
        vis, unk, bld = z['visible'], z['unknown'], z['building']
        x0, y1 = z['origin']; res = float(z['res'])
        x, y = TO_PLANE.transform(*s['at'])
        yy, xx = np.mgrid[0:vis.shape[0], 0:vis.shape[1]]
        d = np.hypot(x0 + (xx + 0.5) * res - x, y1 - (yy + 0.5) * res - y)
        disc = (d <= r) & ~unk & ~bld
        row[m] = {'open_cells': int(disc.sum()), 'visible_share': round(float(vis[disc].mean()) if disc.any() else -1, 4),
                  'nearest_visible_m': round(float(d[vis].min()), 0) if vis.any() else None}
    out.append(row)
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
