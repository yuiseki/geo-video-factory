import sys, time, numpy as np
from pathlib import Path
"""PLATEAU++ (福岡の中心部、天神～博多駅) を実寸で試し描きする。out/pp-try/ に書く。

頭が面に触れた建物 (面との差 2.5 m の内、高さ 30 m 超) は、屋根 (上を向いた面) だけを黄色にする。壁の写真は残す。
通りの高さから見上げる画 (カメラ T.P. 3.6 m) も試したが、壁際に入り込み、LOD2 の写真も粗く、使えなかった。"""
O = Path(__file__).resolve().parent
BOX = O.parents[3] / 'tmp/.cache/plateau-pp/v0.3.1/boxes/25d35851a4fd9e22'   # --bbox=130.390,33.580,130.425,33.597
sys.path.insert(0, str(O))
import pp_load, anim, scene, pyvista as pv
GROUND_TP = 2.0      # 天神の付近の建物の足もと (PLATEAU、中央値 2.1 m)
GROUND_Z = int(__import__('os').environ.get('GROUND_Z', '17'))
t0 = time.time()
parts = pp_load.load(BOX)
print('load', round(time.time() - t0, 1), 's', len(parts), 'parts', sum(p[0].n_cells for p in parts), 'tris', file=sys.stderr)
ap = scene.AIRPORTS['RJFF']


def roofs_of_touching(parts, touch_m=scene.TOUCH_M):
    """触れた建物の屋根の三角形を 1 つのメッシュにして返す。建物は (部品, _BATCHID) で区別する。"""
    out, n_touch, n_bld = [], 0, 0
    for poly, _, _, _ in parts:
        bid = poly.point_data['bid']
        tri = poly.faces.reshape(-1, 4)[:, 1:]
        tb = bid[tri[:, 0]]
        pts = poly.points
        u = np.unique(tb)
        n_bld += len(u)
        top = np.full(u.max() + 1, -np.inf); cx = np.zeros(u.max() + 1); cy = np.zeros(u.max() + 1); cn = np.zeros(u.max() + 1)
        np.maximum.at(top, tb, pts[tri].max(axis=(1))[:, 2])
        cen = pts[tri].mean(axis=1)
        np.add.at(cx, tb, cen[:, 0]); np.add.at(cy, tb, cen[:, 1]); np.add.at(cn, tb, 1)
        c = scene.ceiling_xy(ap, cx[u] / cn[u], cy[u] / cn[u])
        hit = np.zeros(u.max() + 1, bool)
        hit[u] = np.isfinite(c) & (np.abs(c - top[u]) <= touch_m) & (top[u] > 30)
        n_touch += int(hit.sum())
        v = pts[tri]
        nrm = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
        nz = nrm[:, 2] / (np.linalg.norm(nrm, axis=1) + 1e-9)
        sel = hit[tb] & (nz > 0.7)
        if sel.any():
            vv = v[sel].reshape(-1, 3) + (0, 0, 0.4)          # 屋根の写真と重ならないよう少し浮かす
            out.append(pv.PolyData(vv, np.c_[np.full(sel.sum(), 3), np.arange(sel.sum() * 3).reshape(-1, 3)].ravel()))
    print('touching', n_touch, 'of', n_bld, 'buildings', file=sys.stderr)
    return pv.merge(out) if out else None


p = anim.plotter()
gx0, gy0, gx1, gy1 = -7000, -2000, -1000, 4000
img = scene.ground_image(ap, gx0, gy0, gx1, gy1, z=GROUND_Z).point(lambda v: int(v * 0.8))
plane = pv.Plane(center=((gx0 + gx1) / 2, (gy0 + gy1) / 2, GROUND_TP), direction=(0, 0, 1), i_size=gx1 - gx0, j_size=gy1 - gy0,
                 i_resolution=1, j_resolution=1)
plane.active_texture_coordinates = np.c_[(plane.points[:, 0] - gx0) / (gx1 - gx0), (plane.points[:, 1] - gy0) / (gy1 - gy0)]
p.add_mesh(plane, texture=pv.Texture(np.asarray(img).copy()), lighting=False)
print('ground', img.size, round(time.time() - t0, 1), 's', file=sys.stderr)
for poly, img_, kind, _ in parts:
    kw = dict(scalars='rgb', rgb=True) if 'rgb' in poly.point_data else dict(color='white')
    if img_ is not None:
        kw['texture'] = pv.Texture(img_)
    p.add_mesh(poly, ambient=0.45, diffuse=0.65, **kw)
roofs = roofs_of_touching(parts)
if roofs is not None:
    p.add_mesh(roofs, color=scene.YELLOW, ambient=0.6, diffuse=0.5)
surf = scene.ceiling_surface(ap, 1.0, 6000.0, 40.0)
p.add_mesh(surf, color=scene.RED, opacity=0.05, lighting=False)
p.add_mesh(surf.contour(isosurfaces=list(range(55, 120, 5)), scalars='c'), color=scene.RED, line_width=3, opacity=0.9, lighting=False)
p.enable_depth_peeling(12); p.enable_anti_aliasing('ssaa')
tx, ty = scene.xy(130.3990, 33.5905)
for name, pos, foc, fov in [('tenjin-low', (tx - 900, ty - 1300, 160), (tx + 200, ty + 300, 70), 50),
                            ('tenjin-high', (tx - 1600, ty - 2400, 700), (tx + 600, ty + 400, 40), 40),
                            ('street', (tx - 150, ty - 400, 40), (tx + 100, ty + 200, 70), 60)]:
    anim.set_cam(p, pos, foc, fov)
    p.render()
    p.screenshot(str(O / 'out' / 'pp-try' / f'{name}.png'))
print('total', round(time.time() - t0, 1), 's', file=sys.stderr)
