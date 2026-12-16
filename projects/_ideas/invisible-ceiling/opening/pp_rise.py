"""実寸の PLATEAU++ (福岡の中心部) を、本物の面の形をした黒い板が下からせり上がって飲み込む試し。

板は面 (scene.ceiling_surface、建物のある範囲だけ) を下にずらしたもの。ずれ d を、板の全体が地面の下にある所から面の 6 m 下まで上げ、面の 6 m 下と 1 m 上の間を 2 往復して、0 m で止める。
本物の面との差が 2.5 m の内の建物 (冒頭の黄色と同じ) の屋根を、往復が始まってから黄色に灯す (板に覆われると見えない)。板の縁は赤。
左上に「板より上に出ている建物」の数とその割合 (この範囲の全部の建物に対して) と、板の平らな部分の海抜 (地面から出てから) を出す。建物は pp_load.building_tops で ID ごとに数える。
out/pp-rise/ にフレーム、candidates/pp-rise.mp4 (1080p30、H.264 と無音の MP3) に書き出す。
    python pp_rise.py            # 全部
    RISE_STEP=30 python pp_rise.py   # 1 秒に 1 枚だけ (試し)
"""
import os, sys, time, subprocess, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
O = Path(__file__).resolve().parent
BOX = O.parents[3] / 'tmp/.cache/plateau-pp/v0.3.1/boxes/25d35851a4fd9e22'   # --bbox=130.390,33.580,130.425,33.597
sys.path.insert(0, str(O))
import pp_load, anim, scene, pyvista as pv
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
GROUND_TP, GROUND_Z = 2.0, 17
FPS, RISE_S, SWING_S, HOLD_S = 30, 8.0, 7.0, 1.5
NEAR = -6.0
KEYS = [NEAR, 1.0, -6.0, 1.0, 0.0]   # 消える高さの手前まで上げ、面の 6 m 下と 1 m 上の間を往復して、面の高さで止める
STEP = int(os.environ.get('RISE_STEP', '1'))
OUT = O / 'out' / 'pp-rise'; OUT.mkdir(parents=True, exist_ok=True)
ap = scene.AIRPORTS['RJFF']
t0 = time.time()
parts = pp_load.load(BOX)
keys, top, bx, by = pp_load.building_tops(parts)
margin = top - scene.ceiling_xy(ap, bx, by)
print('buildings', len(keys), 'above at d=0', int((margin > 0).sum()), file=sys.stderr)

p = anim.plotter()
gx0, gy0, gx1, gy1 = -7000, -2000, -1000, 4000
img = scene.ground_image(ap, gx0, gy0, gx1, gy1, z=GROUND_Z).point(lambda v: int(v * 0.8))
g = pv.Plane(center=((gx0 + gx1) / 2, (gy0 + gy1) / 2, GROUND_TP), direction=(0, 0, 1), i_size=gx1 - gx0, j_size=gy1 - gy0,
             i_resolution=1, j_resolution=1)
g.active_texture_coordinates = np.c_[(g.points[:, 0] - gx0) / (gx1 - gx0), (g.points[:, 1] - gy0) / (gy1 - gy0)]
p.add_mesh(g, texture=pv.Texture(np.asarray(img).copy()), lighting=False)
for poly, im, _, _ in parts:
    kw = dict(scalars='rgb', rgb=True) if 'rgb' in poly.point_data else dict(color='white')
    if im is not None:
        kw['texture'] = pv.Texture(im)
    p.add_mesh(poly, ambient=0.45, diffuse=0.65, **kw)
ex0, ey0 = scene.xy(130.390, 33.580); ex1, ey1 = scene.xy(130.425, 33.597)
plate = scene.ceiling_surface(ap, 1.0, extent=(ex0 - 300, ey0 - 300, ex1 + 300, ey1 + 300), step=40.0)   # 建物のある範囲だけ
z_true = plate.points[:, 2].copy()
D0 = -(z_true.max() - GROUND_TP + 1.0)              # 板の全体が地面の下から始まる
FLAT = float(z_true.min())                          # 板の平らな部分 (水平表面) の海抜、54.1 m
p.add_mesh(plate, color=(0.03, 0.03, 0.04), ambient=0.3, diffuse=0.4, specular=0.15)
rim = plate.extract_feature_edges(boundary_edges=True, feature_edges=False, manifold_edges=False, non_manifold_edges=False)
rim_z = rim.points[:, 2].copy()
p.add_mesh(rim, color=scene.RED, line_width=5, lighting=False)      # 赤 = 見えない面。板はその面を見えるようにしたもの

# 屋根 (各建物の頂部から 3 m の内の、上を向いた三角形)。板との差が TOUCH_M の内に入った屋根を黄色に灯す
index = {k: i for i, k in enumerate(keys)}
roof_parts = []
for pi, (poly, _, _, ids) in enumerate(parts):
    tri = poly.faces.reshape(-1, 4)[:, 1:]; v = poly.points[tri]
    b = poly.point_data['bid'][tri[:, 0]]
    bi = np.array([index[ids[u] if u < len(ids) else (pi, int(u))] for u in b])
    nrm = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]); nz = nrm[:, 2] / (np.linalg.norm(nrm, axis=1) + 1e-9)
    sel = (nz > 0.7) & (v[:, :, 2].min(1) > top[bi] - 3.0)
    if sel.any():
        vv = v[sel].reshape(-1, 3) + (0, 0, 0.4)
        r = pv.PolyData(vv, np.c_[np.full(sel.sum(), 3), np.arange(sel.sum() * 3).reshape(-1, 3)].ravel())
        r.cell_data['m'] = margin[bi[sel]]
        roof_parts.append(r)
roofs = pv.merge(roof_parts)
print('roof triangles', roofs.n_cells, file=sys.stderr)
p.enable_anti_aliasing('ssaa')
tx, ty = scene.xy(130.4040, 33.5895)
font_l, font_n = ImageFont.truetype(FONT, 40, index=0), ImageFont.truetype(FONT, 96, index=0)
font_p = ImageFont.truetype(FONT, 56, index=0)
n_rise, n_swing = int(RISE_S * FPS), int(SWING_S * FPS)
n_all = n_rise + n_swing + int(HOLD_S * FPS)
for f in range(0, n_all, STEP):
    if f < n_rise:
        u = f / n_rise
        d = NEAR + (D0 - NEAR) * (1 - u) ** 2.2     # 終わりほどゆっくり
    elif f < n_rise + n_swing:
        w = (f - n_rise) / n_swing * (len(KEYS) - 1)  # キーの間を余弦でなめらかにつなぐ
        i = min(int(w), len(KEYS) - 2); e = (1 - np.cos(np.pi * (w - i))) / 2
        d = KEYS[i] + (KEYS[i + 1] - KEYS[i]) * e
    else:
        d = 0.0
    plate.points[:, 2] = z_true + d
    rim.points[:, 2] = rim_z + d + 0.3
    m_ = roofs.cell_data['m']                       # 黄色は本物の面に触れた建物 (差 2.5 m の内) だけ。往復が始まってから、板より上にあるとき
    lit = roofs.extract_cells(np.flatnonzero((np.abs(m_) <= scene.TOUCH_M) & (m_ - d >= 0))) if f >= n_rise else None
    if lit is not None and lit.n_cells:
        p.add_mesh(lit, color=scene.YELLOW, ambient=0.7, diffuse=0.4, name='lit')
    else:
        p.remove_actor('lit')
    k = (f / n_all) ** 1.5                          # 終わりにかけて天神に寄る (残る頭を大きく)
    anim.set_cam(p, (tx - 1900 + 1000 * k, ty - 2700 + 1400 * k, 800 - 450 * k), (tx + 300 - 300 * k, ty + 300 - 100 * k, 30 + 20 * k), 40)
    p.render()
    a = Image.fromarray(p.screenshot(return_img=True))
    dr = ImageDraw.Draw(a)
    n = int((margin > d).sum())
    dr.text((70, 60), '黒い板より上に出ている建物', font=font_l, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
    dr.text((70, 110), f'{n:,} 棟', font=font_n, fill=(255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
    pct = 100 * n / len(margin)                     # この範囲の全部の建物に対する割合
    x_pct = 70 + dr.textlength(f'{n:,} 棟', font=font_n) + 30
    dr.text((x_pct, 150), f'({pct:.2f}%)' if pct < 1 else f'({pct:.1f}%)', font=font_p, fill=(255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0))
    h = FLAT + d                                    # 板の平らな部分の海抜 (T.P.)
    if h > GROUND_TP + 0.5:                         # 地面から出てから出す
        dr.text((70, 250), '板の高さ', font=font_l, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
        dr.text((70, 300), f'海抜 {h:.1f} m', font=font_n, fill=(255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
    a.save(OUT / f'{f:04d}.png')
print('frames', round(time.time() - t0, 1), 's', file=sys.stderr)
if STEP == 1:
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', str(OUT / '%04d.png'),
                    '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-shortest', '-c:v', 'libx264', '-crf', '18',
                    '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'libmp3lame', '-b:a', '128k',
                    str(O / 'candidates' / 'pp-rise.mp4')], check=True)
    print('done', round(time.time() - t0, 1), 's', file=sys.stderr)
