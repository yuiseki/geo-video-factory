"""Pictures for chapter 2: the 100 km cross-section from Nippori to Fuji, bent by the earth's curvature, and the
direction sketch. Frames go to work/ch02-profile/ and are shown one after another as fullscreen panels
(section_ch02.py), which is how the bend moves without changing the renderer.

    python cowrite/ch02_profile.py

The profile is the GSI elevation (z11, the shared cache that analysis/far_terrain.py fills) along the geodesic
from the top of Nippori Fujimi-zaka to the summit of Fuji. The ground is lowered by c * d^2 / 2R * (1 - k), k = 0.13,
for c from 0 (flat) to 1 (the real earth). The sightline leaves the eye (21.7 m, as the 3D view) and grazes the
highest obstacle on the way (Tanzawa); the part of Fuji above it is drawn white. The "what if Tanzawa were higher"
frames lift the Tanzawa stretch by a smooth bump until Fuji goes under: a made-up case, labelled so.

Images are 1824x920: the area a fullscreen panel gives its image in the 1920x1080 design, so they are not scaled.
tele-dem.png is the terrain-only telephoto (out/eye-tele-dem, from shots/eye-tele-dem.json) without its credit line.
Captions and the credit are drawn into the profile images, because a panel's caption fades in again on every frame.
"""
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from pyproj import Geod  # noqa: E402

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P / 'analysis'))
import far_terrain as ft  # noqa: E402

for f in ('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'):
    if Path(f).exists():
        font_manager.fontManager.addfont(f)
plt.rcParams['font.family'] = 'Noto Sans CJK JP'

OUT = P / 'work' / 'ch02-profile'
NIPPORI = (139.767368, 35.729886)
FUJI = (138.727363, 35.360626)
EYE = 21.73
R, K = 6371000.0, 0.13
W, H, DPI = 1824, 920, 100

BG = '#0e1726'
EARTH = '#2b3445'
GROUND = '#7d8a5c'
HEAD = '#ffffff'
SEA = '#6fb7ff'
TXT = '#f2f5fa'
DIM = '#aab4c4'
CREDIT = '標高: 地理院タイル / 計算図: 地球の丸みと大気の屈折 (k=0.13) で補正'

G = Geod(ellps='WGS84')
AZ, _, D = G.inv(*NIPPORI, *FUJI)
N = 1600
_pts = G.npts(*NIPPORI, *FUJI, N - 2)
LON = np.array([NIPPORI[0]] + [p[0] for p in _pts] + [FUJI[0]])
LAT = np.array([NIPPORI[1]] + [p[1] for p in _pts] + [FUJI[1]])
DIST = np.linspace(0, D, N)
HGT = np.maximum(ft.Dem([138.4, 35.0, 140.0, 36.2], 11)(LON, LAT), 0.0)
DROP = DIST ** 2 / (2 * R) * (1 - K)
TANZ = (DIST > 40000) & (DIST < 85000)
I_TANZ = int(np.argmax(np.where(TANZ, HGT, -1)))
FUJI_ZONE = DIST > 85000
BUMP = np.exp(-((DIST - DIST[I_TANZ]) / 9000) ** 2)       # where the made-up higher Tanzawa rises


def sightline(hh):
    m = (DIST > 3000) & ~FUJI_ZONE
    slope = np.max((hh[m] - EYE) / DIST[m])
    return EYE + slope * DIST


def frame(c, lift=0.0, path=None, arrow=False, title=None, what_if=False):
    hh = HGT + lift * BUMP - c * DROP
    sea = -c * DROP
    line = sightline(hh)
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=BG)
    ax = fig.add_axes([0.075, 0.17, 0.89, 0.66], facecolor=BG)
    x = DIST / 1000
    ymin = -1300
    ax.fill_between(x, ymin, sea, color=EARTH, lw=0)
    ax.fill_between(x, sea, hh, where=hh >= sea, color=GROUND, lw=0)
    ax.plot(x, sea, color=SEA, lw=2.5)
    head = FUJI_ZONE & (hh > line)
    ax.fill_between(x, np.where(head, line, hh), hh, where=head, color=HEAD, lw=0)
    if c > 0 or lift > 0:
        ax.plot(x, HGT, color=DIM, lw=1.6, ls=(0, (3, 3)), alpha=0.8)
    ax.plot(x, line, color='#ffd84a', lw=3, ls=(0, (8, 6)))
    ax.plot([0], [EYE], 'o', color='#ffd84a', ms=14, mec=BG, mew=2, clip_on=False)
    # labels
    ax.text(0.8, 380, '日暮里', color=TXT, fontsize=26, ha='left', va='bottom', weight='bold')
    ax.text(x[I_TANZ], hh[I_TANZ] + 260, '丹沢' if not what_if else '丹沢 (もしも)', color=TXT, fontsize=26,
            ha='center', va='bottom', weight='bold')
    if arrow:
        ax.text(x[-1] - 3, hh[-1], '富士山', color=TXT, fontsize=26, ha='right', va='center', weight='bold')
    else:
        ax.text(x[-1] - 1.0, hh[-1] + 220, '富士山', color=TXT, fontsize=26, ha='right', va='bottom', weight='bold')
    if c > 0.02:
        j = int(N * 0.45)
        ax.text(x[j], sea[j] - 140, '海面 (地球の丸み)', color=SEA, fontsize=21, ha='center', va='top')
    if arrow:
        top0, top1 = HGT[-1], hh[-1]
        ax.annotate('', xy=(x[-1] + 2.5, top1), xytext=(x[-1] + 2.5, top0),
                    arrowprops=dict(arrowstyle='-|>', color='#ff9f40', lw=4, mutation_scale=34), annotation_clip=False)
        ax.text(x[-1] - 3, top0 + 80, '約 700 m 沈む', color='#ff9f40', fontsize=28, ha='right', va='bottom', weight='bold')
    ax.set_xlim(0, D / 1000 + 1.5)
    ax.set_ylim(ymin, 4500)
    p0, p1 = ax.transData.transform([(0, line[0]), (x[-1], line[-1])])
    rot = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
    j = int(np.searchsorted(x, 30))
    ax.text(x[j], line[j] + 120, '日暮里から富士山を見通す線', color='#ffd84a', fontsize=21, ha='center', va='bottom',
            rotation=rot, rotation_mode='anchor')
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(['0 km', '25 km', '50 km', '75 km', '100 km'])
    ax.set_yticks([0, 1000, 2000, 3000])
    ax.set_yticklabels(['0 m', '1000 m', '2000 m', '3000 m'])
    ax.tick_params(colors=DIM, labelsize=19, length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.grid(axis='y', color='#ffffff', alpha=0.07)
    if title:
        fig.text(0.075, 0.93, title, color=TXT, fontsize=32, ha='left', va='center', weight='bold')
    bb = ax.get_window_extent()
    ex = ((D / 1000 + 1.5) * 1000 / bb.width) / ((4500 - ymin) / bb.height)
    fig.text(0.075, 0.06, f'高さは横の約 {ex:.0f} 倍に強調' + ('。丹沢を高くしたのは、もしもの話' if what_if else 'した断面図'),
             color=DIM, fontsize=19, ha='left', va='center')
    fig.text(0.965, 0.06, CREDIT, color=DIM, fontsize=17, ha='right', va='center')
    fig.savefig(path, facecolor=BG)
    plt.close(fig)
    return float(hh[-1] - line[-1])


def ease(u):
    return 0.5 - 0.5 * math.cos(math.pi * u)


def direction_sketch(path):
    """Two rays from Nippori toward Fuji: the bearing measured on a Mercator map, and the geodesic azimuth. The
    angle between them (0.4 deg) is drawn 15 times wider."""
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1], facecolor=BG)
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis('off')
    o = np.array([1640.0, 760.0])
    L = 1450
    rhumb = 246.42
    geo = 246.82
    wide = 15

    def ray(az_deg):
        # screen: up is north; az from north clockwise; spread the difference around the mean
        a = math.radians(az_deg)
        return o + L * np.array([math.sin(a), math.cos(a)])

    mid = (rhumb + geo) / 2
    a1, a2 = mid + (rhumb - mid) * wide, mid + (geo - mid) * wide
    p1, p2 = ray(a1), ray(a2)
    ax.annotate('', xy=p1, xytext=o, arrowprops=dict(arrowstyle='-|>', color='#6fb7ff', lw=6, mutation_scale=40))
    ax.annotate('', xy=p2, xytext=o, arrowprops=dict(arrowstyle='-|>', color='#ffd84a', lw=6, mutation_scale=40))
    ax.plot(*o, 'o', color=TXT, ms=20)
    ax.text(o[0] + 10, o[1] + 40, '日暮里', color=TXT, fontsize=32, ha='center', va='bottom', weight='bold')
    def along(a_deg, f, off, text, color):
        a = math.radians(a_deg)
        u = np.array([math.sin(a), math.cos(a)])
        q = o + L * f * u + off
        rot = math.degrees(math.atan2(u[1], u[0])) + 180
        ax.text(q[0], q[1], text, color=color, fontsize=30, ha='center', va='center', weight='bold', rotation=rot,
                rotation_mode='anchor')

    along(a1, 0.75, np.array([30, -62]), '地図アプリの上で測った方角', '#6fb7ff')
    along(a2, 0.6, np.array([-25, 55]), '本当に富士山が見える方角', '#ffd84a')
    r = 700
    th = np.radians(np.linspace(a1, a2, 50))
    ax.plot(o[0] + r * np.sin(th), o[1] + r * np.cos(th), color=TXT, lw=3)
    e = o + r * np.array([math.sin(math.radians(a1)), math.cos(math.radians(a1))])
    ax.text(e[0] + 110, e[1] - 60, '約 0.4 度', color=TXT, fontsize=40, ha='left', va='top', weight='bold')
    ax.text(60, H - 50, '角度は 15 倍に広げて描いた。Web 地図 (メルカトル図法) の上の方角と、丸い地球の上の方角の差',
            color=DIM, fontsize=19, ha='left', va='center')
    fig.savefig(path, facecolor=BG)
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    info = {'distance_km': D / 1000, 'azimuth': AZ, 'tanzawa_km': DIST[I_TANZ] / 1000, 'tanzawa_m': float(HGT[I_TANZ]),
            'drop_at_fuji_m': float(DROP[-1])}
    info['head_flat_m'] = frame(0.0, path=OUT / 'flat.png', title='日暮里から富士山までの断面 (地球が平らだとしたら)')
    bend = []
    for i in range(25):
        c = ease(i / 24)
        bend.append(frame(c, path=OUT / f'bend_{i:02d}.png', title='地球の丸みを入れると'))
    info['head_curved_m'] = bend[-1]
    frame(1.0, path=OUT / 'bent_arrow.png', arrow=True, title='地球の丸みを入れると')
    # made-up higher Tanzawa: raise until Fuji is just under the line
    need = next(l for l in range(0, 3000, 10) if frame_head(1.0, l) <= 0)
    info['tanzawa_lift_to_hide_m'] = need
    lifts = []
    for i in range(17):
        lift = need * 1.08 * ease(i / 16)
        lifts.append(frame(1.0, lift, path=OUT / f'lift_{i:02d}.png', title='もし丹沢が、もっと高かったら', what_if=True))
    direction_sketch(OUT / 'direction.png')
    # the terrain-only telephoto from the top of the slope (render shots/eye-tele-dem.json --stills 1 first):
    # its baked-in credit line is cut off, the credit goes on the panel instead
    from PIL import Image
    tele = P / 'out' / 'eye-tele-dem' / 'frames' / '00000.jpg'
    Image.open(tele).crop((0, 0, 1280, 660)).resize((1784, 920), Image.LANCZOS).save(OUT / 'tele-dem.png')
    (OUT / 'info.json').write_text(json.dumps(info, ensure_ascii=False, indent=1))
    print(json.dumps(info, ensure_ascii=False))


def frame_head(c, lift):
    hh = HGT + lift * BUMP - c * DROP
    return float(hh[-1] - sightline(hh)[-1])


if __name__ == '__main__':
    main()
