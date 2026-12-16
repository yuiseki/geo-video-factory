import sys, time, numpy as np
from pathlib import Path
"""PLATEAU++ (福岡の中心部、天神～博多駅) を実寸で 3 枚試し描きする。out/pp-try/ に書く。"""
O = Path(__file__).resolve().parent
BOX = O.parents[3] / 'tmp/.cache/plateau-pp/v0.3.0/boxes/25d35851a4fd9e22'   # --bbox=130.390,33.580,130.425,33.597
sys.path.insert(0, str(O))
import pp_load, anim, scene, pyvista as pv
t0 = time.time()
parts = pp_load.load(BOX)
print('load', round(time.time() - t0, 1), 's', len(parts), 'parts', sum(p[0].n_cells for p in parts), 'tris', file=sys.stderr)
for k in ('plateau', 'proxy'):
    z = np.concatenate([p[0].points[:, 2] for p in parts if p[2] == k]); print(k, 'z p1/p50', np.percentile(z, [1, 50]).round(1), file=sys.stderr)
ap = scene.AIRPORTS['RJFF']
p = anim.plotter()
anim.add_ground(p, ap, box=(-7000, -2000, -1000, 4000), gain=0.8)
for poly, img, kind, _ in parts:
    kw = dict(scalars='rgb', rgb=True) if 'rgb' in poly.point_data else dict(color='white')
    if img is not None:
        kw['texture'] = pv.Texture(img)
    p.add_mesh(poly, ambient=0.45, diffuse=0.65, **kw)
surf = scene.ceiling_surface(ap, 1.0, 6000.0, 40.0)
p.add_mesh(surf, color=scene.RED, opacity=0.10, lighting=False)
p.add_mesh(surf.contour(isosurfaces=list(range(55, 120, 5)), scalars='c'), color=scene.RED, line_width=3, opacity=0.9, lighting=False)
p.enable_depth_peeling(12); p.enable_anti_aliasing('ssaa')
tx, ty = scene.xy(130.3990, 33.5905)
for name, pos, foc, fov in [('tenjin-low', (tx - 900, ty - 1300, 160), (tx + 200, ty + 300, 70), 50),
                            ('tenjin-high', (tx - 1600, ty - 2400, 700), (tx + 600, ty + 400, 40), 40),
                            ('street', (tx - 150, ty - 400, 40), (tx + 100, ty + 200, 70), 60)]:
    anim.set_cam(p, pos, foc, fov); p.render()
    p.screenshot(str(O / 'out' / 'pp-try' / f'{name}.png'))
print('total', round(time.time() - t0, 1), 's', file=sys.stderr)
