"""冒頭の 4 つのカットを、pyvista (EGL で GPU) でフレームごとに描く。下絵の作り方は ../packaging/scene.py と同じ。

    python -I anim.py [city flat slope what]     # out/<cut>/frames/00000.png ... と out/cuts.json を書く
実行: uv run --no-project --with numpy --with pyvista --with pillow python -I anim.py ...
      (ホストの規則: systemd-run で MemoryMax と CPUQuota を掛ける。1 カット 5～10 分)

カット (時刻は out/voice/timing.json の語りに合わせる):
  city   0 秒～: 百道から天神を南西の低い空から。「面」で赤い天井の面が現れ、「そろって」で頭が触れた建物が
         手前から奥へ黄色に変わる。「調べました」の間に、街の西半分を見渡す高さへ上がる。空港は画面の外。
  flat   「平らな面」: 博多駅の方位の扇形を、空港からの距離で並べ直した断面 (1.5～4.6 km)。平らな赤い線。
  slope  「坂」: 西の扇形の断面 (1.5～11 km)。平らな所から左の坂へ流れ、百道のタワーで止まる。
  what   「正体は」: 百道の低い空から、タワーの上の赤い面を見上げる。
色: 赤は見えない面、黄は面に頭が触れた建物 (thumbs.md と同じ)。高さの誇張: city と what は 3 倍、flat は 14 倍、
slope は 16 倍。倍率は compose.py が画面の隅に出す。
"""
from __future__ import annotations
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'packaging'))
import scene  # noqa: E402
from scene import RED, ceiling_xy, ground_image, load_buildings, ceiling_surface, xy  # noqa: E402

W, H, FPS = 1920, 1080, 30
STEP = int(__import__('os').environ.get('ANIM_STEP', '1'))   # 試し描き: N フレームおきに描く
OUT = HERE / 'out'


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return tuple(np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u)


def timing():
    tl = json.loads((OUT / 'voice' / 'timing.json').read_text())
    L = {l['key']: l for l in tl['lines']}

    def at(key, kana=None):
        l = L[key]
        return l['start'] if kana is None else l['start'] + next(t for k, t in l['phrases'] if k.startswith(kana))
    return tl, L, at


def cuts():
    tl, L, at = timing()
    c = {'city': (0.0, at('flat') - 0.2), 'flat': (at('flat') - 0.2, at('slope') - 0.2),
         'slope': (at('slope') - 0.2, at('what') - 0.3), 'what': (at('what') - 0.3, tl['total'])}
    return {k: {'start': round(a, 3), 'end': round(b, 3)} for k, (a, b) in c.items()}


def plotter(bg_top='#2a3f66'):
    import pyvista as pv
    p = pv.Plotter(off_screen=True, window_size=(W, H))
    p.set_background('#0b1424', top=bg_top)
    return p


def add_ground(p, ap, box=(-16000, -14000, 12000, 14000), gain=0.55):
    import pyvista as pv
    gx0, gy0, gx1, gy1 = box
    img = ground_image(ap, gx0, gy0, gx1, gy1).point(lambda v: int(v * gain))
    plane = pv.Plane(center=((gx0 + gx1) / 2, (gy0 + gy1) / 2, 0), direction=(0, 0, 1), i_size=gx1 - gx0,
                     j_size=gy1 - gy0, i_resolution=1, j_resolution=1)
    pp = plane.points
    plane.active_texture_coordinates = np.c_[(pp[:, 0] - gx0) / (gx1 - gx0), (pp[:, 1] - gy0) / (gy1 - gy0)]
    p.add_mesh(plane, texture=pv.Texture(np.asarray(img).copy()), lighting=False)


def set_cam(p, pos, foc, fov, parallel=None):
    p.camera.position = tuple(pos)
    p.camera.focal_point = tuple(foc)
    p.camera.up = (0, 0, 1)
    p.camera.view_angle = fov
    if parallel:
        p.enable_parallel_projection()
        p.camera.parallel_scale = parallel
    p.camera.clipping_range = (30, 90000)


def frames_of(name, a, b):
    d = OUT / name / 'frames'
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob('*.png'):
        f.unlink()
    n = int(math.ceil((b - a) * FPS)) + 1
    return d, n


def city():
    """百道から天神へ。面が現れ、頭が黄色に変わり、西半分を見渡す高さへ上がる。"""
    _, L, at = timing()
    c = cuts()['city']
    zs = 3.0
    mx, my = xy(130.3600, 33.5890)
    ap, bld = load_buildings('fukuoka', zs)
    rgb0 = bld.cell_data['rgb'].copy()
    touch = bld.cell_data['touch'].astype(bool)
    white = (np.array(scene.BLDG)[None, :] * bld.cell_data['shade'][:, None] * 255).astype(np.uint8)
    # 黄に変わる順: 建物の中心のカメラからの距離 (手前から奥へ)
    cen = bld.cell_centers().points
    cam0 = np.array((mx - 2200, my - 4200, 900))
    dist = np.hypot(cen[:, 0] - cam0[0], cen[:, 1] - cam0[1])
    p = plotter()
    add_ground(p, ap)
    bld.cell_data['rgb'] = white.copy()
    p.add_mesh(bld, scalars='rgb', rgb=True, lighting=True, ambient=0.35, diffuse=0.7, specular=0.05)
    surf = ceiling_surface(ap, zs, 11500.0)
    sa = p.add_mesh(surf, color=RED, opacity=0.0, lighting=False)
    cont = surf.contour(isosurfaces=list(range(60, 300, 10)), scalars='c')
    ca = p.add_mesh(cont, color=RED, line_width=3, opacity=0.0, lighting=False)
    p.enable_depth_peeling(12)
    p.enable_anti_aliasing('ssaa')
    t_face, t_soro, t_meas = at('face', 'ミエ'), at('face', 'ソロ'), at('measure')
    d, n = frames_of('city', *c.values())
    # カメラ: 0 秒から「調べました」の前までゆっくり右へ流れ、そこから西半分を見渡す高さへ上がる
    p0, f0 = (mx - 2200, my - 4200, 900), (mx + 1500, my + 2500, 150)
    p1, f1 = (mx - 1500, my - 4400, 820), (mx + 2100, my + 2400, 160)
    p2, f2 = (-12500, -9500, 3500), (-8000, 3000, 300)
    for i in range(n):
        t = c['start'] + i / FPS
        if t < t_meas:
            u = ease(t / t_meas)
            pos, foc, fov = lerp(p0, p1, u), lerp(f0, f1, u), 42
        else:
            u = ease((t - t_meas) / (c['end'] - t_meas))
            pos, foc, fov = lerp(p1, p2, u), lerp(f1, f2, u), 42 - 8 * u
        set_cam(p, pos, foc, fov)
        a = ease((t - (t_face - 0.2)) / 0.8)
        sa.GetProperty().SetOpacity(0.06 * a)
        ca.GetProperty().SetOpacity(0.9 * a)
        # 頭の黄: 「そろって」から 1.6 秒で手前から奥へ
        w = (t - t_soro) / 1.6
        if w > 0:
            lim = np.percentile(dist[touch], min(100, w * 100)) if w < 1 else np.inf
            on = touch & (dist <= lim)
            rgb = white.copy()
            rgb[on] = rgb0[on]
            bld.cell_data['rgb'] = rgb
        if i % STEP == 0:
            p.render()   # screenshot だけでは描き直さず、前のフレームを返す
            p.screenshot(str(d / f'{i:05d}.png'))
        if i % 60 == 0:
            print('city', i, n, file=sys.stderr)
    p.close()


def profile(name, warp, r_min, r_max, zs, cam_keys, keep_r=None, flash=None):
    """扇形の断面 (scene.py の warp)。cam_keys = [(秒, 中心の x, 中心の z, parallel_scale), ...]。"""
    import pyvista as pv
    c = cuts()[name]
    keep = (lambda cc: (np.hypot(cc[:, 0], cc[:, 1]) > keep_r[0]) & (np.hypot(cc[:, 0], cc[:, 1]) < keep_r[1])) if keep_r else None
    ap, bld = load_buildings('fukuoka', zs, keep, warp=warp)
    p = plotter()
    p.add_mesh(bld, scalars='rgb', rgb=True, lighting=True, ambient=0.35, diffuse=0.7, specular=0.05)
    th = math.radians(warp[0])
    rr = np.linspace(r_min, r_max, 1500)
    cz = ceiling_xy(ap, rr * math.sin(th), rr * math.cos(th))
    X, Y = np.meshgrid(-rr, [-4000, 4000])
    p.add_mesh(pv.StructuredGrid(X, Y, np.vstack([cz, cz]) * zs), color=RED, opacity=0.12, lighting=False)
    line_pts = np.c_[-rr, np.full_like(rr, -4000), cz * zs]
    line = p.add_mesh(pv.lines_from_points(line_pts), color=RED, line_width=10, lighting=False)
    p.enable_depth_peeling(12)
    p.enable_anti_aliasing('ssaa')
    d, n = frames_of(name, *c.values())
    ks = cam_keys
    for i in range(n):
        t = i / FPS
        j = max(k for k in range(len(ks)) if ks[k][0] <= t) if t >= ks[0][0] else 0
        if j >= len(ks) - 1:
            _, x, z, ps = ks[-1]
        else:
            u = ease((t - ks[j][0]) / (ks[j + 1][0] - ks[j][0]))
            x, z, ps = lerp(ks[j][1:], ks[j + 1][1:], u)
        set_cam(p, (x, -60000, z), (x, 0, z), 10, parallel=ps)
        if i % STEP == 0:
            p.render()   # screenshot だけでは描き直さず、前のフレームを返す
            p.screenshot(str(d / f'{i:05d}.png'))
        if i % 60 == 0:
            print(name, i, n, file=sys.stderr)
    p.close()
    _ = line, flash


def flat():
    c = cuts()['flat']
    dur = c['end'] - c['start']
    profile('flat', (278.0, 40.0), 1500.0, 4600.0, 14.0,
            [(0.0, -3300, 640, 820), (dur, -2900, 640, 880)], keep_r=(1500, 4600))


def slope():
    c = cuts()['slope']
    _, L, at = timing()
    dur = c['end'] - c['start']
    t_tower = at('slope', 'フク') - c['start']
    # 平らな所 (右) から坂を左へたどり、「福岡でいちばん高いタワーたち」で百道 (8.4～9.6 km) に止まる
    profile('slope', (270.0, 25.0), 1500.0, 11000.0, 16.0,
            [(0.0, -3600, 1150, 1500), (t_tower, -6800, 1650, 2300), (dur, -8600, 2050, 1500)], keep_r=(1500, 11000))


def what():
    """百道の低い空から、タワーの上の赤い面を見上げる。"""
    c = cuts()['what']
    zs = 3.0
    mx, my = xy(130.3600, 33.5890)
    ap, bld = load_buildings('fukuoka', zs, lambda cc: np.hypot(cc[:, 0] - mx, cc[:, 1] - my) < 9000)
    p = plotter()
    add_ground(p, ap)
    p.add_mesh(bld, scalars='rgb', rgb=True, lighting=True, ambient=0.35, diffuse=0.7, specular=0.05)
    surf = ceiling_surface(ap, zs, 16500.0)
    p.add_mesh(surf, color=RED, opacity=0.30, lighting=False)
    cont = surf.contour(isosurfaces=list(range(100, 240, 5)), scalars='c')
    p.add_mesh(cont, color=RED, line_width=3, opacity=0.85, lighting=False)
    p.enable_depth_peeling(12)
    p.enable_anti_aliasing('ssaa')
    d, n = frames_of('what', *c.values())
    for i in range(n):
        u = ease(i / max(1, n - 1))
        pos = lerp((mx - 700, my - 1900, 230), (mx - 450, my - 1450, 250), u)
        foc = lerp((mx + 100, my + 300, 330), (mx + 100, my + 300, 470), u)
        set_cam(p, pos, foc, 50)
        if i % STEP == 0:
            p.render()   # screenshot だけでは描き直さず、前のフレームを返す
            p.screenshot(str(d / f'{i:05d}.png'))
    p.close()


ALL = dict(city=city, flat=flat, slope=slope, what=what)

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'cuts.json').write_text(json.dumps(cuts(), indent=1))
    for k in (sys.argv[1:] or list(ALL)):
        ALL[k]()
    print('== done ==')
