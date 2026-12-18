"""冒頭の 4 つのカットを、pyvista (EGL で GPU) でフレームごとに描く。下絵の作り方は ../packaging/scene.py と同じ。

    python -I anim.py [city flat slope what]     # out/<cut>/frames/00000.png ... と out/cuts.json を書く
実行: uv run --no-project --with numpy --with pyvista --with pillow python -I anim.py ...
      (ホストの規則: systemd-run で MemoryMax と CPUQuota を掛ける。1 カット 5～10 分)

カット (時刻は out/voice/timing.json の語りに合わせる):
  plate  0 秒～「坂」の前: 実寸の PLATEAU++ (空港の西から天神) を、博多の東の上空から西へ見る。空港はカメラの後ろ。
         「見えない」で面の等高線 (赤) が現れ、「そろって」で頭が触れたビルの屋根が手前から黄色に変わる。
         「平らな面」で地面に黒い板が現れ、「5125棟」の後の 4 秒の間に、板 (面を下にずらした形) が水のように上がり、面の 6 m 下に着くと坂の所も面の形に
         沿って上がる。往復して「44 棟」の句で面の 1 m 上に止まる。札の数は語りと同じ集まり (out/plate/state.json)。
         見せ方の約束は ../look.md。
  slope  「坂」: 西の扇形の断面 (1.5～11 km)。平らな所から左の坂へ流れ、百道のタワーで止まる。
  what   「正体は」: 百道の低い空から、タワーの上の赤い面を見上げる。
色: 赤は見えない面、黄は面に頭が触れた建物 (thumbs.md と同じ)、黒は面の高さまで上がる板。高さの誇張: plate は実寸、
what は 3 倍、slope は 16 倍。倍率は compose.py が画面の隅に出す。
"""
from __future__ import annotations
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'packaging'))
sys.path.insert(0, str(HERE))
import scene  # noqa: E402
from scene import RED, ceiling_xy, ceiling_surface, xy  # noqa: E402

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
    c = {'plate': (0.0, at('slope') - 0.2),
         'slope': (at('slope') - 0.2, at('what') - 0.3), 'what': (at('what') - 0.3, tl['total'])}
    return {k: {'start': round(a, 3), 'end': round(b, 3)} for k, (a, b) in c.items()}


YELLOW = tuple(c / 255 for c in (255, 238, 84))


def load_buildings(*args, **kwargs):
    return scene.load_buildings(*args, touch_color=YELLOW, **kwargs)


def ground_image(ap, x0, y0, x1, y1, z=14):
    """[x0, x1] x [y0, y1] (m) の範囲の写真を、東西南北に等間隔の画像にして返す (PIL、上が北)。"""
    from PIL import Image
    lon0, lat0 = scene.to_lonlat(ap, x0, y0)
    lon1, lat1 = scene.to_lonlat(ap, x1, y1)
    tx0, ty1 = scene.tile_xy(lon0, lat0, z)
    tx1, ty0 = scene.tile_xy(lon1, lat1, z)
    ix0, ix1, iy0, iy1 = int(tx0), int(tx1), int(ty0), int(ty1)
    W, H = (ix1 - ix0 + 1) * 256, (iy1 - iy0 + 1) * 256
    mosaic = Image.new('RGB', (W, H), (31, 79, 85))   # 写真の無いタイル (沖の海) は海の色
    for tx in range(ix0, ix1 + 1):
        for ty in range(iy0, iy1 + 1):
            try:
                mosaic.paste(Image.open(scene.gsi_photo(z, tx, ty)).convert('RGB'), ((tx - ix0) * 256, (ty - iy0) * 256))
            except Exception as e:  # noqa: BLE001  海の上など写真の無いタイル
                print('no photo', z, tx, ty, e, file=sys.stderr)
    # 等間隔 (正距円筒) に取り直す。範囲が 30 km 程度なのでメルカトルとの差は小さいが、行ごとに合わせる。
    out_w, out_h = 4096, int(4096 * (y1 - y0) / (x1 - x0))
    lons = np.linspace(lon0, lon1, out_w)
    lats = np.linspace(lat1, lat0, out_h)
    px = ((lons + 180) / 360 * 2 ** z - ix0) * 256
    py = ((1 - np.arcsinh(np.tan(np.radians(lats))) / np.pi) / 2 * 2 ** z - iy0) * 256
    a = np.asarray(mosaic).copy()
    dark = a.max(axis=2) < 12                      # 写真の無い所 (黒) は海の色で埋める
    a[dark] = (31, 79, 85)
    img = a[np.clip(py.astype(int), 0, H - 1)][:, np.clip(px.astype(int), 0, W - 1)]
    return Image.fromarray(img)


def plotter(bg_top='#45454c'):
    import pyvista as pv
    p = pv.Plotter(off_screen=True, window_size=(W, H))
    p.set_background('#16161d', top=bg_top)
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


PP_BBOX = [130.385, 33.565, 130.452, 33.610]     # 空港の西から天神まで (PLATEAU++ v0.3.1)
GROUND_TP = 2.0                                   # 地面の写真の高さ (博多と天神の建物の足もとの中央値、T.P.)
NEAR, SWING = -6.0, [-6.0, 1.0, -6.0, 1.0]       # 板は面の 6 m 下まで上がり、1 m 上との間を往復して、1 m 上で止まる


def disc_tops():
    """語りの数と同じ集まり: 平らな面 (水平表面) の円の中、高さ 20 m 以上、地盤 20 m 未満。頂部 (T.P.) を返す。"""
    import pyarrow.parquet as pq
    t = pq.read_table(scene.CACHE / 'invisible-ceiling' / 'fukuoka_margin.parquet', columns=['surface', 'zmin', 'top'])
    s = np.array(t.column('surface').to_pylist())
    zmin, top = t.column('zmin').to_numpy(), t.column('top').to_numpy()
    sel = (s == '水平表面') & (top - zmin >= 20) & (zmin < 20)
    return top[sel]


def plate():
    """実寸の PLATEAU++ を博多の東の上空から西へ見る。面の等高線が現れ、頭が触れたビルの屋根が黄色に変わり、
    「平らな面」で黒い板 (面を下にずらした形) が水のように地面から上がって、面の 1 m 上で止まる。"""
    import pyvista as pv
    import pp_load
    _, L, at = timing()
    c = cuts()['plate']
    ap = scene.AIRPORTS['RJFF']
    parts = pp_load.load(pp_load.find_box(PP_BBOX))
    keys, top, bx, by = pp_load.building_tops(parts)
    pmargin = top - ceiling_xy(ap, bx, by)
    dtop = disc_tops()
    flat_tp = float(np.nanmin(ceiling_xy(ap, np.array([-1000.0]), np.array([0.0]))))   # 平らな面の高さ 54.1 m
    print('PLATEAU++ buildings', len(keys), 'disc tall', len(dtop), 'above flat+1', int((dtop > flat_tp + 1).sum()), file=sys.stderr)
    p = plotter()
    gx0, gy0, gx1, gy1 = -12000, -5000, 0, 7000
    img = ground_image(ap, gx0, gy0, gx1, gy1, z=17).point(lambda v: int(v * 0.8))
    g = pv.Plane(center=((gx0 + gx1) / 2, (gy0 + gy1) / 2, GROUND_TP), direction=(0, 0, 1), i_size=gx1 - gx0,
                 j_size=gy1 - gy0, i_resolution=1, j_resolution=1)
    g.active_texture_coordinates = np.c_[(g.points[:, 0] - gx0) / (gx1 - gx0), (g.points[:, 1] - gy0) / (gy1 - gy0)]
    p.add_mesh(g, texture=pv.Texture(np.asarray(img).copy()), lighting=False)
    # PLATEAU++ の外 (大濠、百道など) は分析と同じ LOD1 を実寸で、写真の無い灰色で
    ex0, ey0 = xy(PP_BBOX[0], PP_BBOX[1]); ex1, ey1 = xy(PP_BBOX[2], PP_BBOX[3])
    out = lambda cc: (((cc[:, 0] < ex0) | (cc[:, 0] > ex1) | (cc[:, 1] < ey0) | (cc[:, 1] > ey1))
                      & (cc[:, 0] > gx0) & (cc[:, 0] < gx1) & (cc[:, 1] > gy0) & (cc[:, 1] < gy1))
    _, far = load_buildings('fukuoka', 1.0, out, touch_m=-1)
    far.cell_data['rgb'] = (np.array([0.62, 0.6, 0.58])[None, :] * far.cell_data['shade'][:, None] * 255).astype(np.uint8)
    p.add_mesh(far, scalars='rgb', rgb=True, ambient=0.45, diffuse=0.6)
    for poly, im, _, _ in parts:
        kw = dict(scalars='rgb', rgb=True) if 'rgb' in poly.point_data else dict(color='white')
        if im is not None:
            kw['texture'] = pv.Texture(im)
        p.add_mesh(poly, ambient=0.45, diffuse=0.65, **kw)
    # 頭が面に触れた建物 (差 2.5 m の内、30 m 超) の屋根
    index = {k: i for i, k in enumerate(keys)}
    touch = (np.abs(pmargin) <= scene.TOUCH_M) & (top > 30)
    rp = []
    for pi, (poly, _, _, ids) in enumerate(parts):
        tri = poly.faces.reshape(-1, 4)[:, 1:]; v = poly.points[tri]
        bi = np.array([index[ids[u] if u < len(ids) else (pi, int(u))] for u in poly.point_data['bid'][tri[:, 0]]])
        nrm = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); nz = nrm[:, 2] / (np.linalg.norm(nrm, axis=1) + 1e-9)
        sel = touch[bi] & (nz > 0.7) & (v[:, :, 2].min(1) > top[bi] - 3.0)
        if sel.any():
            r = pv.PolyData(v[sel].reshape(-1, 3) + (0, 0, 0.4), np.c_[np.full(sel.sum(), 3), np.arange(sel.sum() * 3).reshape(-1, 3)].ravel())
            r.cell_data['m'] = pmargin[bi[sel]]
            rp.append(r)
    roofs = pv.merge(rp)
    print('touching', int(touch.sum()), 'roof triangles', roofs.n_cells, file=sys.stderr)
    # 見えない面: 平らな面の縁 (円) と坂の 10 m ごとの等高線
    surf = ceiling_surface(ap, 1.0, extent=(gx0, gy0, gx1, gy1), step=40.0)
    cont = surf.contour(isosurfaces=[flat_tp + 0.3] + list(range(60, 130, 10)), scalars='c')
    cont.points[:, 2] += 0.5
    ca = p.add_mesh(cont, color=RED, line_width=3, opacity=0.0, lighting=False)
    plate_m = surf.copy()
    z_true = plate_m.points[:, 2].copy()
    pa = p.add_mesh(plate_m, color=(0.03, 0.03, 0.04), ambient=0.3, diffuse=0.4, specular=0.15)
    p.enable_anti_aliasing('ssaa')
    hak = xy(130.4206, 33.5897)
    cam0 = np.array((-800.0, -1600.0, 700.0))
    rc = roofs.cell_centers().points
    rdist = np.hypot(rc[:, 0] - cam0[0], rc[:, 1] - cam0[1])
    t_face, t_soro, t_meas, t_flat = at('face', 'ミエ'), at('face', 'ソロ'), at('measure'), at('flat')
    t_gose = at('flat', 'ゴセ')
    t44 = at('over', 'ヨンジュウ')
    t_r = L['flat']['start'] + L['flat']['dur']   # 「5125棟」を言い終えてから上がる
    t_l1 = t_r + 1.5                         # 水位が平らな面の 6 m 下に着く
    t_l2 = t_l1 + 0.8                        # 坂の所も面の 6 m 下の形に着く
    zmax = float(z_true.max())
    d, n = frames_of('plate', *c.values())
    keys_cam = [(0.0, cam0, (-3800, 450, 40), 40), (t_meas, (-900, -1500, 680), (-3900, 500, 40), 40),
                (t_flat, (-700, -1900, 820), (-4000, 500, 30), 40), (t_r, (-800, -1800, 780), (-4000, 500, 30), 40),
                (c['end'], (-2000, -700, 430), (hak[0] - 500, hak[1] + 300, 50), 40)]
    state = []
    for i in range(n):
        t = c['start'] + i / FPS
        j = max(k for k in range(len(keys_cam) - 1) if keys_cam[k][0] <= t) if t >= keys_cam[0][0] else 0
        u = ease((t - keys_cam[j][0]) / (keys_cam[j + 1][0] - keys_cam[j][0]))
        set_cam(p, lerp(keys_cam[j][1], keys_cam[j + 1][1], u), lerp(keys_cam[j][2], keys_cam[j + 1][2], u),
                keys_cam[j][3] + (keys_cam[j + 1][3] - keys_cam[j][3]) * u)
        ca.GetProperty().SetOpacity(0.9 * ease((t - (t_face - 0.2)) / 0.8))
        # 板: 高さ = min(面 + e, 水位)
        if t < t_flat:
            lvl, e = GROUND_TP - 5.0, NEAR
        elif t < t_r:
            lvl, e = GROUND_TP - 1.0, NEAR            # 板は地面の下で待つ (地面の写真とちらつかないよう)
        elif t < t_l1:
            lvl, e = GROUND_TP + (flat_tp + NEAR - GROUND_TP) * ease((t - t_r) / (t_l1 - t_r)), NEAR
        elif t < t_l2:
            lvl, e = flat_tp + NEAR + (zmax - flat_tp - NEAR) * ease((t - t_l1) / (t_l2 - t_l1)), NEAR
        elif t < t44:
            w = (t - t_l2) / (t44 - t_l2) * (len(SWING) - 1)
            k = min(int(w), len(SWING) - 2)
            lvl, e = 1e9, SWING[k] + (SWING[k + 1] - SWING[k]) * (1 - math.cos(math.pi * (w - k))) / 2
        else:
            lvl, e = 1e9, SWING[-1]
        plate_m.points[:, 2] = np.minimum(z_true + e, lvl)
        pa.SetVisibility(t >= t_flat)
        h = min(flat_tp + e, lvl)
        # 黄: 「そろって」から 1.6 秒で手前から奥へ。板より上にあるものだけ見える (板の下は隠れる)
        w = (t - t_soro) / 1.6
        if w > 0:
            lim = np.percentile(rdist, min(100, w * 100)) if w < 1 else np.inf
            lit = roofs.extract_cells(np.flatnonzero(rdist <= lim))
            p.add_mesh(lit, color=YELLOW, ambient=0.7, diffuse=0.4, name='lit')
        state.append({'t': round(t, 3), 'plate': bool(t >= t_flat), 'h': round(h, 2),
                      'n': int((dtop > h).sum()), 'total': int(len(dtop))})
        if i % STEP == 0:
            p.render()   # screenshot だけでは描き直さず、前のフレームを返す
            p.screenshot(str(d / f'{i:05d}.png'))
        if i % 60 == 0:
            print('plate', i, n, round(h, 1), state[-1]['n'], file=sys.stderr)
    (OUT / 'plate' / 'state.json').write_text(json.dumps(state))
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


ALL = dict(plate=plate, slope=slope, what=what)

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'cuts.json').write_text(json.dumps(cuts(), indent=1))
    for k in (sys.argv[1:] or list(ALL)):
        ALL[k]()
    print('== done ==')
