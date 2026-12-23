"""答え合わせ (短く): 国道12号は、地図の線から測っても 29.38 km。公表の 29.2 km と 200 m ほどしか違わない。

  python3 body/ch01/render.py            body/ch01/candidates/ch01.mp4 を書き出す
  python3 body/ch01/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch01.jpg)
"""
import math
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402

v = C.chapter_voice(1)
D = C.DATA()
t_sec = v.at('まっすぐな区間は')
t_len = v.at('地図の線から測ると')
t_pub = v.at('公表されている29.2')
t_tky = v.at('東京駅から横浜駅')
t_min = v.at('時速60キロ')
t_mar = v.at('フルマラソン')
t_real = v.at('国道12号の29キロは')
t_next = v.at('では、30.7キロ')

START = C.fit(141.2, 43.1, 142.6, 43.75, (700, 150, 1840, 960))  # 冒頭の終わりと同じカメラ
ROUTE = C.fit(141.0, 42.95, 142.75, 43.9, (640, 150, 1840, 960))
SOR = C.fit(141.5, 43.27, 142.3, 43.585, (760, 150, 1840, 960))
R12F = [(la, lo) for lo, la in D['r12full']]
SAPPORO, ASAHI = (43.0621, 141.3544), (43.7628, 142.3581)
TOKYO, YOKO = (35.6812, 139.7671), (35.4658, 139.6223)


def route(t, s):
    """札幌から旭川へ、国道12号の全体。"""
    c = C.move(START, ROUTE, s / 1.6)
    im = C.over(C.shot('hokkaido', c), 'sorachi', c, C.clamp((c[2] - 700) / 700))
    f = C.clamp((t - v.at('国道12号は、札幌') + 0.3) / 2.6)
    pts = [C.pt(c, p) for p in R12F]
    C.stroke(im, pts, C.mix(C.BG, C.R12, 0.45), 6, 1, 3)
    if f > 0:
        C.stroke(im, C.cut(pts, C.ease(f)), C.R12, 9)
    C.chord(im, c, 'r12', C.R12, 13)
    d = C.draw(im)
    for p, n, sd in ((SAPPORO, '札幌', 'l'), (ASAHI, '旭川', 'r')):
        x, y = C.pt(c, p)
        C.marker(im, x, y, C.WHITE, 10)
        C.plate(C.draw(im), x, y, n, 56, side=sd)
    d = C.draw(im)
    C.text(d, (110, 420), '国道12号', 120, C.R12, 'black', 'ls', stroke=8)
    C.text(d, (114, 520), '札幌 〜 旭川', 60, C.WHITE, 'black', 'ls', C.ramp(t, v.at('札幌と旭川')), 6)
    return im


def section(t, s):
    """まっすぐな区間に寄る。"""
    c = C.move(ROUTE, SOR, s / 1.5)
    im = C.over(C.shot('hokkaido', c), 'sorachi', c, C.clamp((c[2] - 700) / 700))
    C.stroke(im, [C.pt(c, p) for p in R12F], C.mix(C.BG, C.R12, 0.5), 6, 1, 3)
    f = C.clamp((s - 0.9) / 3.2)
    tip = C.chord(im, c, 'r12', C.R12, 14, C.ease(f))
    C.marker(im, *tip, C.WHITE, 11)
    a, b = (C.pt(c, p) for p in C.chord_pts('r12'))
    d = C.draw(im)
    C.plate(d, *a, '美唄市 光珠内', 56, side='r', a=C.ramp(t, v.at('美唄市の') - 0.2))
    C.plate(d, *b, '滝川市の市街地', 56, side='r', a=C.ramp(t, v.at('滝川市の') - 0.2))
    C.text(d, (110, 420), 'まっすぐな区間', 84, C.WHITE, 'black', 'ls', stroke=7)
    return im


def length(t, s):
    """長さを測る。29.38 km と、公表の 29.2 km。"""
    c = C.zoom(SOR, 1 + 0.02 * C.clamp(s / 9))
    im = C.shot('sorachi', c)
    C.stroke(im, [C.pt(c, p) for p in R12F], C.mix(C.BG, C.R12, 0.5), 6, 1, 3)
    C.chord(im, c, 'r12', C.R12, 14)
    f = C.clamp((s - 0.2) / 2.4)
    a, b = (C.pt(c, p) for p in C.chord_pts('r12'))
    n = (b[1] - a[1], a[0] - b[0])
    k = 46 / math.hypot(*n)
    off = (n[0] * k, n[1] * k)
    p0, p1 = (a[0] + off[0], a[1] + off[1]), (b[0] + off[0], b[1] + off[1])
    C.stroke(im, C.cut([p0, p1], C.ease(f)), C.WHITE, 5)  # 物差し。5 km ごとに目盛り
    pen = C.Pen()
    for km in range(0, 30, 5):
        if km / 29.38 <= C.ease(f):
            q = (C.lerp(p0[0], p1[0], km / 29.38), C.lerp(p0[1], p1[1], km / 29.38))
            pen.line([q, (q[0] + off[0] * 0.5, q[1] + off[1] * 0.5)], 5)
    pen.put(im, C.WHITE)
    C.shade(im, (0, 150, 720, 960), 0.7)
    d = C.draw(im)
    C.text(d, (110, 330), '地図の線から測ると', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.num(d, 110, 520, f'{29.38 * C.ease(f):.2f}', 'km', 180, C.R12)
    g = C.ramp(t, t_pub)
    C.text(d, (110, 640), '公表の値', 56, C.WHITE, 'black', 'ls', g, 6)
    C.num(d, 110, 783, '29.2', 'km', 160, C.WHITE, g)
    C.text(d, (110, 890), '差は約200m', 80, C.R12, 'black', 'ls', C.ramp(t, v.at('差は、200') - 0.2), 6)
    return im


def tokyo(t, s):
    """東京駅〜横浜駅の直線距離と、同じ縮尺で比べる。"""
    c = C.fit(139.25, 35.3, 140.2, 35.85, (500, 150, 1840, 960))
    c = C.zoom(c, 1 + 0.03 * C.clamp(s / 8))
    im = C.shot('kanto', c)
    a, b = C.pt(c, TOKYO), C.pt(c, YOKO)
    f = C.clamp((s - 0.3) / 1.6)
    C.stroke(im, C.cut([a, b], C.ease(f)), C.WHITE, 9)
    # 国道12号の長さの線を、東京駅から同じ向きに置く
    e = (a[0] + (b[0] - a[0]) * 29.38 / 27.3 + 70, a[1] + (b[1] - a[1]) * 29.38 / 27.3)
    a2 = (a[0] + 70, a[1])
    g = C.clamp((s - 1.3) / 1.6)
    if g > 0:
        C.stroke(im, C.cut([a2, e], C.ease(g)), C.R12, 12)
    if t >= t_min:
        u = C.clamp((t - t_min - 0.3) / 3.6)
        C.marker(im, C.lerp(a2[0], e[0], u), C.lerp(a2[1], e[1], u), C.WHITE, 13)
    C.marker(im, *a, C.WHITE, 10)
    C.marker(im, *b, C.WHITE, 10)
    C.shade(im, (0, 150, 800, 960), 0.75)
    d = C.draw(im)
    C.plate(d, *a, '東京駅', 56, side='u')
    C.plate(d, *b, '横浜駅', 56, side='l', a=C.ramp(f, 0.8, 0.1))
    C.text(d, (110, 205), '東京駅〜横浜駅（直線）', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.num(d, 110, 345, f'{27.3 * C.ease(f):.1f}', 'km', 160, C.WHITE)
    C.text(d, (110, 455), '国道12号の直線', 56, C.R12, 'black', 'ls', C.ramp(g, 0.05, 0.2), 6)
    C.num(d, 110, 595, f'{29.4 * C.ease(g):.1f}', 'km', 160, C.R12, C.ramp(g, 0.05, 0.2))
    if t >= t_min:
        u = C.clamp((t - t_min - 0.3) / 2.2)
        q = 1 - C.ramp(t, t_mar - 0.3, 0.25)
        C.text(d, (110, 710), '時速60kmで', 56, C.WHITE, 'black', 'ls', q, 6)
        C.num(d, 110, 860, f'約{30 * C.ease(u):.0f}', '分', 160, C.WHITE, q)
        q = C.ramp(t, t_mar)
        C.text(d, (110, 710), 'フルマラソンの', 56, C.WHITE, 'black', 'ls', q, 6)
        C.num(d, 110, 860, f'約{7 * C.ease((t - t_mar) / 0.8):.0f}', '割', 160, C.WHITE, q)
    return im


def real(t, s):
    """国道12号の 29 キロは本物。"""
    c = C.zoom(SOR, 1.02 + 0.04 * C.clamp(s / 4))
    im = C.shot('sorachi', c)
    C.stroke(im, [C.pt(c, p) for p in R12F], C.mix(C.BG, C.R12, 0.5), 6, 1, 3)
    C.chord(im, c, 'r12', C.R12, 14)
    C.shade(im, (0, 150, 720, 960), 0.7)
    d = C.draw(im)
    C.text(d, (110, 330), '国道12号の直線', 60, C.WHITE, 'black', 'ls', stroke=6)
    C.num(d, 110, 540, '29.38', 'km', 180, C.R12)
    g = C.ease((s - 0.9) / 0.4)
    C.text(d, (110, 740 + 30 * (1 - g)), '本物', 170, C.WHITE, 'black', 'ls', g, 8)
    return im


MIDC = C.fit(141.3, 42.85, 144.0, 43.8, (80, 150, 1840, 960))


def nxt(t, s):
    """では、30.7 km の道は。"""
    c = C.zoom(MIDC, 1 + 0.04 * C.clamp(s / 4))
    im = C.shot('hokkaido', c)
    C.chord(im, c, 'r12', C.R12, 9)
    C.chord(im, c, 'tok30', C.RIVAL, 11, C.clamp(s / 1.2))
    x, y = C.pt(c, C.chord_pts('tok30', 3)[1])
    C.Pen().ring(x, y, 60 + 10 * math.sin(s * 6), 7).put(im, C.WHITE)
    d = C.draw(im)
    C.num(d, x - 100, y + 10, '30.7', 'km', 160, C.RIVAL, anchor='r')
    C.text(d, (x - 100, y + 110 + 6 * math.sin(s * 5)), '何者？', 84, C.WHITE, 'black', 'rs', stroke=7)
    x, y = C.pt(c, C.chord_pts('r12')[1])
    C.plate(d, x, y, '国道12号 29.4km', 56, C.R12, 'r')
    return im


CALC = f'{C.CREDIT_CALC}  |  {C.MAPC}'
C.chapter(1, '国道12号は、測っても日本一？', [
    (0, route, C.MAPC), (t_sec, section, C.MAPC), (t_len, length, f'{CALC}  |  公表の値: 29.2 km'),
    (t_tky, tokyo, f'東京駅〜横浜駅は直線距離（自前の計算）  |  {C.CREDIT_GSI}  |  {C.CREDIT_COAST}'),
    (t_real, real, f'{CALC}  |  公表の値: 29.2 km'),
    (t_next, nxt, CALC)], v)
