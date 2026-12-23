"""章をまたいで使う場面の部品 (声は読まない)。輪の地形、水上から越後中里までの広い地形、線路の高さの図。"""
import math

import numpy as np

import common as C
from common import H, W  # noqa: F401

OLD, NEW = C.track('old'), C.track('new')
LOOPS = {
    'yubiso': dict(span=C.YUBISO, centre=C.loop_centre(C.YUBISO), name='湯檜曽の輪', rise=C.RISE_YUBISO),
    'matsukawa': dict(span=C.MATSUKAWA, centre=C.loop_centre(C.MATSUKAWA), name='松川の輪', rise=C.RISE_MATSUKAWA),
}
for _k, _v in LOOPS.items():
    a, b = C.at_km(OLD, _v['span'][0]), C.at_km(OLD, _v['span'][1])
    _v.update(cross=(float(a[3]), float(a[4])), z=(float(min(a[1], b[1])), float(max(a[1], b[1]))),
              near=OLD[(OLD[:, 0] > _v['span'][0] - 2.6) & (OLD[:, 0] < _v['span'][1] + 2.6)])


def loop_cam(name='yubiso', az=30.0, tilt=60.0, s=0.66, cy=560, cx=W / 2, exag=3.0, at=None):
    L = LOOPS[name]
    lon, lat = at if at is not None else L['centre']
    return C.terrain(name).view(lon, lat, s, az, tilt, exag, h0=L['z'][0], cy=cy, cx=cx)


def loop_rail(im, cam, name='yubiso', col=C.OLD, w=11, a=1.0, upto=None):
    return C.rail(im, cam, LOOPS[name]['near'], C.mix(col, C.BG, 1 - a), w, upto=upto)


def gap(im, cam, name='yubiso', a=1.0):
    L = LOOPS[name]
    p0, p1 = cam.xy(*L['cross'], L['z'][0]), cam.xy(*L['cross'], L['z'][1])
    C.stroke(im, [p0, p1], C.WHITE, 10, a, halo=3)
    for p in (p0, p1):
        C.dot(im, p[0], p[1], 11, C.WHITE, a=a)
    return p0, p1


def straight(im, cam, name='yubiso', g=1.0, col=C.WHITE):
    """輪の前後 500 m を含む区間の、入口と出口をまっすぐ結ぶ線 (計算の上の線)。"""
    lo, hi = LOOPS[name]['span']
    a, b = C.at_km(OLD, lo - 0.5), C.at_km(OLD, hi + 0.5)
    p0, p1 = cam.xy(a[3], a[4], a[1]), cam.xy(b[3], b[4], b[1])
    C.dot(im, p0[0], p0[1], 12, col)
    if g > 0:
        q = p0 + (p1 - p0) * g
        C.stroke(im, [p0, q], col, 12, 1, halo=3)
        C.dot(im, q[0], q[1], 14, col)
    return p0, p1


def wide_cam(s=0.082, az=40.0, tilt=60.0, lon=138.905, lat=36.842, exag=2.0, cy=620):
    return C.terrain('wide').view(lon, lat, s, az, tilt, exag, h0=600, cy=cy)


def shin_rows():
    """上越新幹線の上毛高原から越後湯沢まで (経度、緯度)。高さは分からないので、地図の上の位置だけ。"""
    p = C.shinkansen()
    st = C.lines()['shinkansen_stations']
    return p[(p[:, 0] >= st['上毛高原'][2] - 0.2) & (p[:, 0] <= st['越後湯沢'][2] + 0.2)]


def wide_base(cam, old=1.0, new=0.0, shin=0.0, labels=('水上駅', '越後中里駅'), fade=1.0, new_upto=None, shin_g=1.0):
    im = cam.image(fade=fade)
    if shin > 0:
        r = shin_rows()
        n = max(2, int(len(r) * shin_g))
        C.stroke(im, cam.xy(r[:n, 1], r[:n, 2], 480.0), C.mix(C.SHIN, C.BG, 1 - shin), 9, 1, (16, 11), 3)
    if old > 0:
        C.rail(im, cam, OLD, C.mix(C.OLD, C.BG, 1 - old), 9)
    if new > 0:
        C.rail(im, cam, NEW, C.mix(C.NEW, C.BG, 1 - new), 9, upto=new_upto)
    d = C.draw(im)
    for name in labels:
        lon, lat = C.PLACES[name]
        p = cam.xy(lon, lat, float(C.terrain('wide').height(lon, lat)))
        C.dot(im, p[0], p[1], 12, C.WHITE)
        C.tag(d, p[0], p[1] + C.LABEL_DY.get(name, 60), name)
    return im, d


def loops_xy(cam):
    return [cam.xy(L['centre'][0], L['centre'][1], sum(L['z']) / 2) for L in LOOPS.values()]


def runner(im, cam, rows, km, r=18, col=C.WHITE):
    q = C.at_km(rows, km)
    p = cam.xy(q[3], q[4], q[1])
    C.dot(im, p[0], p[1], r, col)
    return p


def profile(im, box, grow=1.0, new=0.0, zr=(380, 720), marks=True, old=1.0):
    """水上からの道のりと線路の高さ。トンネルの中 (破線) は、前後の地上の点からの補間。縦を強調した模式図。"""
    x0, y0, x1, y1 = box
    d = C.draw(im)
    X = lambda km: x0 + (x1 - x0) * km / 27.3  # noqa: E731
    Y = lambda z: y1 - (y1 - y0) * (z - zr[0]) / (zr[1] - zr[0])  # noqa: E731
    d.line((x0, y1, x1, y1), fill=C.rgba(C.MUTED), width=3)
    for z in range(400, zr[1], 100):
        d.line((x0, Y(z), x1, Y(z)), fill=C.rgba(C.MUTED, 0.35), width=2)
        C.text(d, (x0 - 14, Y(z)), f'{z}m', C.MIN, C.SOFT, anchor='rm')
    for rows, col, a, g in ((OLD, C.OLD, old, grow), (NEW, C.NEW, new, 1.0)):
        if a <= 0:
            continue
        r = rows[rows[:, 0] <= rows[-1, 0] * g]
        if len(r) < 2:
            continue
        p = np.stack([X(r[:, 0]), Y(r[:, 1])], 1)
        edges = [0, *(np.flatnonzero(np.diff(r[:, 2])) + 1), len(r) - 1]
        for i0, i1 in zip(edges, edges[1:]):
            if i1 > i0:
                C.stroke(im, p[i0:i1 + 1], C.mix(col, C.BG, 1 - a), 8, 1, (14, 10) if r[i0, 2] else None)
    if marks:
        d = C.draw(im)
        C.text(d, (X(0) - 60, y1 + 10), '水上駅', C.MIN, anchor='la')
        C.text(d, (W / 2, y1 + 10), '縦を強調した模式図', C.MIN, C.SOFT, anchor='ma')
        C.text(d, (X(27.27) + 100, y1 + 10), '越後中里駅', C.MIN, anchor='ra')
    return X, Y


# 山の模式図: 高さ z (m) で山を横に切った幅が、その高さに掘るトンネルの長さ (km) になるように作った形
_MZ = np.array([380, 450, 525, 618, 676, 900, 1400, 1977], float)
_MW = np.array([30.0, 26.0, 22.2, 13.5, 9.7, 5.5, 2.0, 0.0])
TUNNELS = [('清水トンネル', 1931, 9.7, 676, C.OLD), ('新清水トンネル', 1967, 13.5, 618, C.NEW), ('大清水トンネル', 1982, 22.2, 525, C.SHIN)]


def mountain(im, box=(160, 200, 1760, 820), show=(1, 0, 0), grow=(1, 1, 1), labels=True, zr=(380, 2050)):
    """山を横から見た模式図。トンネルは、掘る高さが低いほど長くなる。show: 3 本の濃さ、grow: 伸び。"""
    x0, y0, x1, y1 = box
    d = C.draw(im)
    cx, kx = (x0 + x1) / 2, (x1 - x0) / 30.0
    Y = lambda z: y1 - (y1 - y0) * (z - zr[0]) / (zr[1] - zr[0])  # noqa: E731
    zs = np.linspace(380, min(1977, zr[1]), 80)
    ws = np.interp(zs, _MZ, _MW)
    left = [(cx - w / 2 * kx, Y(z)) for z, w in zip(zs, ws)]
    right = [(cx + w / 2 * kx, Y(z)) for z, w in zip(zs, ws)]
    d.polygon(left + right[::-1], fill=C.rgba((58, 56, 64)))
    d.line((x0, y1, x1, y1), fill=C.rgba(C.MUTED), width=3)
    out = []
    for (name, year, km, z, col), a, g in zip(TUNNELS, show, grow):
        if a <= 0.01:
            out.append(None)
            continue
        xa, xb = cx - km / 2 * kx, cx + km / 2 * kx
        C.stroke(im, [(xa, Y(z)), (xa + (xb - xa) * max(g, 0.01), Y(z))], C.mix(col, C.BG, 1 - a), 14, 1)
        if labels:
            d = C.draw(im)
            C.text(d, (xb + 30, Y(z) + (-30 if len(out) == 0 else 34)), f'{name}', C.MIN, col, anchor='lm', a=a)
        out.append((xa, xb, Y(z)))
    C.text(C.draw(im), (60, y1 + 14), '模式図（山の形は、トンネルの長さと高さに合わせて描いた）', C.MIN, C.SOFT)
    return out, Y


def cards(d, items, x0=60, y0=130, w=580, h=276, gap=30, sel=None, a=None):
    """案を横に並べる札。items: [(題, 大きな字, 小さな字)]。sel: 枠を光らせる札。"""
    for i, (title, big, small) in enumerate(items):
        al = 1.0 if a is None else a[i]
        x = x0 + i * (w + gap)
        dim = sel is not None and sel != i
        C.panel(d, (x, y0, x + w, y0 + h), 1, line=C.WHITE if sel == i else C.MUTED, w=7 if sel == i else 3)
        C.text(d, (x + w / 2, y0 + 44), title, C.MIN, C.SOFT, anchor='mm')
        if al > 0.01:
            C.text(d, (x + w / 2, y0 + 140), big, 116, C.MUTED if dim else C.WHITE, 'black', 'mm', al)
            C.text(d, (x + w / 2, y0 + 232), small, C.MIN, C.MUTED if dim else C.SOFT, anchor='mm', a=al)
        else:
            C.text(d, (x + w / 2, y0 + 160), '？', 116, C.MUTED, 'black', 'mm')
