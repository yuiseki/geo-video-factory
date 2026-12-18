"""PLATEAU の建物と、航空法の天井 (制限表面) の面を 3D で描く (pyvista、EGL で GPU)。サムネイルの下絵を作る。

    python -I scene.py <view> [<view> ...]     # out/<view>.png を書く。view は VIEWS のキー
実行: uv run --no-project --with numpy --with pyvista --with pillow python -I scene.py ...
      (ホストの規則: systemd-run で MemoryMax と CPUQuota を掛ける)

入力: mesh.py の npz (REPO/tmp/.cache/invisible-ceiling/mesh/<city>.npz)。座標は標点を原点とする東 m、北 m、標高 T.P. m。
天井: trial/ceiling.py の ceiling_tp (航空法の原文から作った 6 つの表面のうち最も低いもの)。
地面: 地理院のシームレス空中写真 (z14) を共有キャッシュ (REPO/tmp/.cache/gsi/photo/) から敷く。
色の約束 (1 色 1 意味、本編でも同じにする):
- 天井の面は赤 (半透明) と、10 m ごとの赤い等高線。
- 天井に頭が触れている屋根 (天井との差が TOUCH_M の内) だけ黄色に光らせる。ほかの建物は白っぽい灰色。
- 天井を突き抜けた建物に色を付けない (特例承認の話は本編の第 5 章で扱い、サムネイルでは区別しない)。
高さは ZS 倍に誇張する (1/50 の坂は真の縮尺ではほぼ平らに見えるため)。サムネイルの画は誇張した見た目で、本編でも倍率を出す。
"""
from __future__ import annotations
import io
import math
import sys
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
sys.path.insert(0, str(HERE.parent / 'trial'))
from ceiling import AIRPORTS, ceiling_tp  # noqa: E402

CACHE = REPO / 'tmp' / '.cache'
OUT = HERE / 'out'
TOUCH_M = 2.5
RED = (0.93, 0.12, 0.12)
YELLOW = (1.0, 0.86, 0.1)
BLDG = (0.86, 0.87, 0.9)


def to_lonlat(ap, x, y):
    lon0, lat0 = ap['arp']
    return lon0 + np.asarray(x) / (111320.0 * math.cos(math.radians(lat0))), lat0 + np.asarray(y) / 110574.0


def to_xy(ap, lon, lat):
    lon0, lat0 = ap['arp']
    return (lon - lon0) * 111320.0 * math.cos(math.radians(lat0)), (lat - lat0) * 110574.0


def ceiling_xy(ap, x, y):
    lon, lat = to_lonlat(ap, x, y)
    c, _ = ceiling_tp(ap, np.ravel(lon), np.ravel(lat))
    return c.reshape(np.shape(x))


# ---- 地面の写真 ----

def tile_xy(lon, lat, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def gsi_photo(z, x, y):
    p = CACHE / 'gsi' / 'photo' / str(z) / str(x) / f'{y}.jpg'
    if not p.exists():
        url = f'https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg'
        data = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'geo-video-factory'}), timeout=30).read()
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    return p


def ground_image(ap, x0, y0, x1, y1, z=14):
    """[x0, x1] x [y0, y1] (m) の範囲の写真を、東西南北に等間隔の画像にして返す (PIL、上が北)。"""
    from PIL import Image
    lon0, lat0 = to_lonlat(ap, x0, y0)
    lon1, lat1 = to_lonlat(ap, x1, y1)
    tx0, ty1 = tile_xy(lon0, lat0, z)
    tx1, ty0 = tile_xy(lon1, lat1, z)
    ix0, ix1, iy0, iy1 = int(tx0), int(tx1), int(ty0), int(ty1)
    W, H = (ix1 - ix0 + 1) * 256, (iy1 - iy0 + 1) * 256
    mosaic = Image.new('RGB', (W, H), (38, 70, 92))   # 写真の無いタイル (沖の海) は海の色
    for tx in range(ix0, ix1 + 1):
        for ty in range(iy0, iy1 + 1):
            try:
                mosaic.paste(Image.open(gsi_photo(z, tx, ty)).convert('RGB'), ((tx - ix0) * 256, (ty - iy0) * 256))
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
    a[dark] = (38, 70, 92)
    img = a[np.clip(py.astype(int), 0, H - 1)][:, np.clip(px.astype(int), 0, W - 1)]
    return Image.fromarray(img)


# ---- 場面 ----

def load_buildings(city, zs, keep=None, touch_m=TOUCH_M, touch_color=YELLOW, warp=None, agl=False):
    """建物の三角形を読み、建物ごとに頂部を計測高さ (bldg:measuredHeight) に合わせて縦に伸縮する。

    LOD1 の形状の高さは計測高さと数 m 違う (ブリリアタワー西新で形状 135.6 m、属性 142.1 m)。分析 (trial/analyze.py) は
    属性の頂部 = _zmin + 計測高さ で天井と比べたので、画もそれに合わせる。天井との差が touch_m の内の建物を黄色にする。"""
    import pyvista as pv
    d = np.load(CACHE / 'invisible-ceiling' / 'mesh' / f'{city}.npz')
    tris = d['tris'].astype(np.float64)
    bld, a_zmin, a_mh = d['bld'], d['zmin'].astype(np.float64), d['mh'].astype(np.float64)
    ap = AIRPORTS[str(d['airport'])]
    # 建物ごとの形状の上下
    nb = int(bld.max()) + 1
    b = np.where(bld >= 0, bld, nb)
    gz0 = np.full(nb + 1, np.inf); gz1 = np.full(nb + 1, -np.inf)
    np.minimum.at(gz0, b, tris[:, :, 2].min(1)); np.maximum.at(gz1, b, tris[:, :, 2].max(1))
    lo, hi = gz0[b], gz1[b]
    ok = (bld >= 0) & np.isfinite(a_zmin) & np.isfinite(a_mh) & (a_mh > 0) & (hi - lo > 0.5)
    scale = np.where(ok, a_mh / np.where(hi - lo > 0, hi - lo, 1), 1.0)
    z = tris[:, :, 2]
    tris[:, :, 2] = np.where(ok[:, None], a_zmin[:, None] + (z - lo[:, None]) * scale[:, None], z)
    top_attr = np.where(ok, a_zmin + a_mh, hi)
    if agl:   # 地面からの高さで描く (地盤の違う都市を並べるとき)。天井との比較には使わない
        tris[:, :, 2] -= np.where(ok, a_zmin, lo)[:, None]
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    nz = n[:, 2] / (np.linalg.norm(n, axis=1) + 1e-9)
    sel = nz > -0.5           # 底の面は見えないので落とす
    cen = tris.mean(axis=1)
    if keep is not None:
        sel &= keep(cen)
    tris, nz, cen, top_attr, b, ok = tris[sel], nz[sel], cen[sel], top_attr[sel], b[sel], ok[sel]
    # 建物の中心 (三角形の重心の平均) で天井を測る
    sx = np.zeros(nb + 1); sy = np.zeros(nb + 1); cnt = np.zeros(nb + 1)
    np.add.at(sx, b, cen[:, 0]); np.add.at(sy, b, cen[:, 1]); np.add.at(cnt, b, 1)
    bx, by = sx[b] / np.maximum(cnt[b], 1), sy[b] / np.maximum(cnt[b], 1)
    c = ceiling_xy(ap, bx, by)
    margin = c - top_attr
    touch = ok & (np.abs(margin) <= touch_m) & (top_attr > 30)
    col = np.tile(np.array(BLDG), (len(tris), 1))
    col[touch] = touch_color
    shade = np.clip(0.72 + 0.28 * nz, 0, 1)[:, None]       # 壁を少し暗く
    col = col * shade
    pts = tris.reshape(-1, 3).copy()
    if warp is not None:
        # 扇形 (中心の方位 warp[0] 度、半幅 warp[1] 度) の建物だけを、標点からの距離 r で並べ直す: x = -r、y = r * 方位の差。
        # どの建物も、同じ x の天井 (方位 warp[0] に沿った天井) と比べられる。円盤と円錐の表面は距離だけで決まる。
        bb = (np.degrees(np.arctan2(bx, by)) - warp[0] + 180) % 360 - 180
        inside = np.abs(bb) <= warp[1]
        pts = pts.reshape(-1, 3, 3)[inside].reshape(-1, 3)
        col = col[inside]
        r = np.hypot(pts[:, 0], pts[:, 1])
        th = (np.degrees(np.arctan2(pts[:, 0], pts[:, 1])) - warp[0] + 180) % 360 - 180
        pts = np.c_[-r, r * np.radians(th), pts[:, 2]]
        tris = pts.reshape(-1, 3, 3)
    pts[:, 2] *= zs
    faces = np.c_[np.full(len(tris), 3), np.arange(len(tris) * 3).reshape(-1, 3)].ravel()
    mesh = pv.PolyData(pts, faces)
    mesh.cell_data['rgb'] = (np.clip(col, 0, 1) * 255).astype(np.uint8)
    if warp is not None:
        touch, b, shade = touch[inside], b[inside], shade[inside]
    mesh.cell_data['touch'] = touch.astype(np.uint8)            # 冒頭の動き (opening/anim.py) で色を変えるため
    mesh.cell_data['bid'] = b
    mesh.cell_data['shade'] = shade[:, 0].astype(np.float32)
    print(f'{len(tris)} faces, {len(np.unique(b[touch]))} touching buildings', file=sys.stderr)
    return ap, mesh


def ceiling_surface(ap, zs, r_max=11500.0, step=60.0, extent=None):
    import pyvista as pv
    x0, y0, x1, y1 = extent or (-r_max, -r_max, r_max, r_max)
    xs = np.arange(x0, x1 + step, step)
    ys = np.arange(y0, y1 + step, step)
    X, Y = np.meshgrid(xs, ys)
    C = ceiling_xy(ap, X, Y)
    C = np.where(np.isfinite(C), C, np.nan)
    grid = pv.StructuredGrid(X, Y, np.nan_to_num(C, nan=0) * zs)
    grid.point_data['c'] = np.nan_to_num(C, nan=-1).ravel(order='F')
    inside = (np.hypot(X, Y) <= r_max) & np.isfinite(C)
    grid.point_data['in'] = inside.ravel(order='F').astype(float)
    surf = grid.threshold(0.5, scalars='in').extract_surface(algorithm='dataset_surface')
    return surf


def render(view: dict, out: Path):
    import pyvista as pv
    zs = view.get('zs', 3.0)
    ap, bld = load_buildings(view.get('city', 'fukuoka'), zs, view.get('keep'), touch_m=view.get('touch_m', TOUCH_M), warp=view.get('warp'), agl=view.get('agl', False))
    p = pv.Plotter(off_screen=True, window_size=view.get('size', (2560, 1440)))
    p.set_background(view.get('bg', '#0b1424'), top=view.get('bg_top', '#2a3f66'))
    gx0, gy0, gx1, gy1 = view.get('ground') or (-16000, -14000, 12000, 14000)
    img = ground_image(ap, gx0, gy0, gx1, gy1) if view.get('ground', True) is not False else None
    if img is not None:
        img = img.point(lambda v: int(v * view.get('ground_gain', 0.55)))
    if img is not None:
        plane = pv.Plane(center=((gx0 + gx1) / 2, (gy0 + gy1) / 2, 0), direction=(0, 0, 1), i_size=gx1 - gx0, j_size=gy1 - gy0,
                         i_resolution=1, j_resolution=1)
        pp = plane.points
        plane.active_texture_coordinates = np.c_[(pp[:, 0] - gx0) / (gx1 - gx0), (pp[:, 1] - gy0) / (gy1 - gy0)]
        tex = pv.Texture(np.asarray(img).copy())   # 画像は上が北 (pyvista は行 0 を v=1 に置く)
        p.add_mesh(plane, texture=tex, lighting=False)
    p.add_mesh(bld, scalars='rgb', rgb=True, lighting=True, ambient=0.35, diffuse=0.7, specular=0.05)
    if view.get('warp') is not None:
        th = math.radians(view['warp'][0])
        rr = np.linspace(view.get('r_min', 0.0), view.get('r_max', 11500.0), 1500)
        cz = ceiling_xy(ap, rr * math.sin(th), rr * math.cos(th))
        v0, v1 = view.get('ribbon', (-1500, 1500))
        X, Y = np.meshgrid(-rr, [v0, v1])
        Z = np.vstack([cz, cz]) * zs
        p.add_mesh(pv.StructuredGrid(X, Y, Z), color=RED, opacity=view.get('ceil_opacity', 0.22), lighting=False)
        p.add_mesh(pv.lines_from_points(np.c_[-rr, np.full_like(rr, v0), cz * zs]), color=RED,
                   line_width=view.get('edge_width', 9), lighting=False)
    elif view.get('ceiling', True):
        surf = ceiling_surface(ap, zs, view.get('r_max', 11500.0), extent=view.get('extent'))
        if view.get('ceil_opacity', 0.28) > 0:
            p.add_mesh(surf, color=RED, opacity=view.get('ceil_opacity', 0.28), lighting=False, show_scalar_bar=False)
        if view.get('grid'):
            g = view['grid']; ex = view.get('extent') or (-4000, -4000, 4000, 4000)
            for v in np.arange(math.ceil(ex[0] / g) * g, ex[2], g):
                ys = np.linspace(ex[1], ex[3], 400); xs = np.full_like(ys, v)
                cz = ceiling_xy(ap, xs, ys); m = np.isfinite(cz) & (np.hypot(xs, ys) <= view.get('r_max', 11500.0))
                if m.sum() > 2:
                    p.add_mesh(pv.lines_from_points(np.c_[xs[m], ys[m], cz[m] * zs]), color=RED, line_width=view.get('line_width', 3), opacity=0.8, lighting=False)
            for v in np.arange(math.ceil(ex[1] / g) * g, ex[3], g):
                xs = np.linspace(ex[0], ex[2], 400); ys = np.full_like(xs, v)
                cz = ceiling_xy(ap, xs, ys); m = np.isfinite(cz) & (np.hypot(xs, ys) <= view.get('r_max', 11500.0))
                if m.sum() > 2:
                    p.add_mesh(pv.lines_from_points(np.c_[xs[m], ys[m], cz[m] * zs]), color=RED, line_width=view.get('line_width', 3), opacity=0.8, lighting=False)
        if view.get('spokes'):
            r_max = view.get('r_max', 11500.0)
            for b in np.arange(0, 360, view['spokes']):
                rr = np.linspace(0, r_max, 600)
                xs, ys = rr * np.sin(np.radians(b)), rr * np.cos(np.radians(b))
                ex = view.get('extent')
                m = np.ones_like(rr, bool) if not ex else (xs >= ex[0]) & (xs <= ex[2]) & (ys >= ex[1]) & (ys <= ex[3])
                cz = ceiling_xy(ap, xs, ys)
                m &= np.isfinite(cz)
                if m.sum() > 2:
                    p.add_mesh(pv.lines_from_points(np.c_[xs[m], ys[m], cz[m] * zs]), color=RED,
                               line_width=view.get('line_width', 3), opacity=0.85, lighting=False)
        levels = view.get('levels', np.arange(60, 300, 10))
        cont = surf.contour(isosurfaces=list(levels), scalars='c')
        if cont.n_points:
            p.add_mesh(cont, color=RED, line_width=view.get('line_width', 3), opacity=0.85, lighting=False)
        if view.get('extent') and view.get('edge_width', 10) > 0:
            ex0, ey0, ex1, ey1 = view['extent']
            xs = np.linspace(ex0, ex1, 2000)
            ys = np.full_like(xs, ey0)
            cz = ceiling_xy(ap, xs, ys)
            m = np.isfinite(cz) & (np.hypot(xs, ys) <= view.get('r_max', 11500.0))
            line = pv.lines_from_points(np.c_[xs[m], ys[m], cz[m] * zs])
            p.add_mesh(line, color=RED, line_width=view.get('edge_width', 10), lighting=False)
    p.enable_depth_peeling(12)
    p.enable_anti_aliasing('ssaa')
    cam = view['camera']
    pos = np.array(cam['pos'], float); foc = np.array(cam['focus'], float)
    pos[2] *= 1; foc[2] *= 1
    p.camera.position = tuple(pos)
    p.camera.focal_point = tuple(foc)
    p.camera.up = (0, 0, 1)
    p.camera.view_angle = cam.get('fov', 30)
    if cam.get('parallel'):
        p.enable_parallel_projection()
        p.camera.parallel_scale = cam['parallel']
    p.camera.clipping_range = (50, 80000)
    OUT.mkdir(parents=True, exist_ok=True)
    p.screenshot(str(out))
    p.close()
    print('wrote', out, file=sys.stderr)


def xy(lon, lat):
    return to_xy(AIRPORTS['RJFF'], lon, lat)


VIEWS = {}


def _views():
    # 座標は空港の標点を原点とする東 m、北 m。カメラの高さは誇張した後の値。
    mx, my = xy(130.3600, 33.5890)       # 百道 (ブリリアタワー西新とヒルトンの間)
    hx, hy = xy(130.4207, 33.5897)       # 博多駅
    # A: 全景。南南西の上空から、天井の鉢 (半透明の赤と 20 m ごとの輪) と、頭が触れた建物 (黄)。
    VIEWS['bowl'] = dict(camera=dict(pos=(-6000, -21000, 2600), focus=(-2500, 1000, 500), fov=36), zs=8.0,
                         ceil_opacity=0.10, levels=list(range(60, 360, 20)), spokes=15, line_width=4)
    # B: 断面。空港から百道を通る東西の帯 (北に -1.2～+1.8 km) だけを、南から平行投影で見る。
    strip = lambda c: (c[:, 1] > -1200) & (c[:, 1] < 1800)
    VIEWS['slice'] = dict(camera=dict(pos=(-4300, -40000, 1900), focus=(-4300, 0, 1900), fov=10, parallel=3000), zs=16.0,
                          ceil_opacity=0.22, extent=(-11500, -1200, 11500, 1800), levels=[], keep=strip, edge_width=9,
                          r_max=11500.0)
    # C: 博多駅前。水平表面 (54.1 m) の平らな天井の下に頭がそろう。
    VIEWS['hakata'] = dict(camera=dict(pos=(hx - 600, hy - 1500, 105), focus=(hx + 200, hy + 600, 175), fov=60), zs=3.0,
                           ceil_opacity=0.30, levels=[], r_max=4000.0, extent=(-4000, -4000, 4000, 4000),
                           keep=lambda c: np.hypot(c[:, 0] - hx, c[:, 1] - hy) < 6000, edge_width=0)
    # 空港を写さない版 (シリーズの決まり: 題とサムネイルで答えの空港を明かさない)。
    west = lambda c: (c[:, 1] > -1200) & (c[:, 1] < 1800) & (c[:, 0] < -1500)
    VIEWS['slice-west'] = dict(camera=dict(pos=(-6100, -40000, 1700), focus=(-6100, 0, 1700), fov=10, parallel=2750), zs=16.0,
                               ceil_opacity=0.22, extent=(-11000, -1200, -1500, 1800), levels=[], keep=west, edge_width=9)
    VIEWS['bowl-west'] = dict(camera=dict(pos=(-11000, -9000, 2000), focus=(-9000, 3000, 700), fov=40), zs=6.0,
                              ceil_opacity=0.10, levels=list(range(60, 360, 10)), spokes=10, line_width=4)
    VIEWS['hakata-west'] = dict(camera=dict(pos=(hx + 700, hy - 700, 215), focus=(hx - 1500, hy + 400, 150), fov=55), zs=3.0,
                                ceil_opacity=0.14, levels=[], r_max=4000.0, extent=(-4000, -4000, 4000, 4000), grid=100,
                                line_width=2, edge_width=0, keep=lambda c: np.hypot(c[:, 0] - hx, c[:, 1] - hy) < 5000)
    # A: 西の扇形 (方位 270 度の両側 25 度) を、標点からの距離で並べ直した断面。左端が遠く、右端は 1.5 km まで (空港を写さない)。
    VIEWS['profile'] = dict(camera=dict(pos=(-6400, -60000, 1650), focus=(-6400, 0, 1650), fov=10, parallel=2800), zs=16.0,
                            warp=(270.0, 25.0), r_min=1500.0, r_max=11000.0, ribbon=(-4000, 4000), ceil_opacity=0.12,
                            edge_width=10, ceiling=False, ground=False,
                            keep=lambda c: np.hypot(c[:, 0], c[:, 1]) > 1500)
    VIEWS['hakata-grid'] = dict(camera=dict(pos=(hx + 600, hy - 900, 178), focus=(hx - 1500, hy + 500, 150), fov=60), zs=3.0,
                                ceil_opacity=0.0, levels=[], r_max=4000.0, extent=(-4000, -4000, 4000, 4000), grid=120,
                                line_width=3, edge_width=0, keep=lambda c: np.hypot(c[:, 0] - hx, c[:, 1] - hy) < 5000)
    # D: 博多駅の方位 (278 度) の扇形を距離で並べ直し、円盤 (水平表面) の平らな天井に寄る。
    VIEWS['profile-flat'] = dict(camera=dict(pos=(-3050, -60000, 640), focus=(-3050, 0, 640), fov=10, parallel=880), zs=14.0,
                                 warp=(278.0, 40.0), r_min=1500.0, r_max=4600.0, ribbon=(-4000, 4000), ceil_opacity=0.12,
                                 edge_width=10, ceiling=False, ground=False, keep=lambda c: (np.hypot(c[:, 0], c[:, 1]) > 1500) & (np.hypot(c[:, 0], c[:, 1]) < 4600))
    # C: 西の半分を網 (10 m ごとの輪と放射の線) だけで。空港は画面の外。
    VIEWS['net-west'] = dict(camera=dict(pos=(-11000, -9000, 2000), focus=(-9000, 3000, 700), fov=40), zs=6.0,
                             ceil_opacity=0.0, levels=list(range(60, 360, 10)), spokes=10, line_width=3)
    # F: 何も足さない街 (異変を探す案)。百道から天神を南西の低い空から。
    VIEWS['plain'] = dict(camera=dict(pos=(mx - 2200, my - 4200, 900), focus=(mx + 2500, my + 1200, 150), fov=42), zs=3.0,
                          ceiling=False, touch_m=-1, keep=lambda c: np.hypot(c[:, 0] - mx, c[:, 1] - my) < 12000)
    fc = xy(130.410, 33.5905)
    VIEWS['core-fukuoka'] = dict(camera=dict(pos=(fc[0], fc[1] - 40000, 1200), focus=(fc[0], fc[1], 1200), fov=10, parallel=1500), ground=False,
                                 zs=5.0, ceiling=False, touch_m=-1, agl=True, keep=lambda c: np.hypot(c[:, 0] - fc[0], c[:, 1] - fc[1]) < 2600)
    # D: 百道のタワー。天井の坂 (1/50) が頭のすぐ上を通る。カメラは天井より下。
    VIEWS['momochi'] = dict(camera=dict(pos=(mx - 500, my - 1500, 250), focus=(mx + 100, my + 300, 400), fov=50), zs=3.0,
                            ceil_opacity=0.30, levels=list(range(100, 240, 5)), line_width=3, r_max=16500.0,
                            keep=lambda c: np.hypot(c[:, 0] - mx, c[:, 1] - my) < 9000)


_views()


def _sendai():
    from ceiling import AIRPORTS as A
    lon0, lat0 = A['RJSS']['arp']
    k = math.cos(math.radians(lat0))
    sc = ((140.8760 - lon0) * 111320.0 * k, (38.2620 - lat0) * 110574.0)
    VIEWS['core-sendai'] = dict(city='sendai', camera=dict(pos=(sc[0], sc[1] - 40000, 1200), focus=(sc[0], sc[1], 1200), fov=10, parallel=1500),
                                zs=5.0, ceiling=False, touch_m=-1, agl=True, ground=False,
                                keep=lambda c: np.hypot(c[:, 0] - sc[0], c[:, 1] - sc[1]) < 2600)


_sendai()

if __name__ == '__main__':
    for name in sys.argv[1:]:
        render(VIEWS[name], OUT / f'{name}.png')
    print('== done ==')
