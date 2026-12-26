"""輪の中と外の人口: 250 m のマス目を地図に置いて比べる

  python3 body/ch05/render.py            body/ch05/candidates/ch05.mp4 を書き出す
  python3 body/ch05/render.py --stills   場面ごとの静止画の一覧
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(5)
D = C.DATA()
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)

from functools import lru_cache  # noqa: E402

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

STOPS = ((0, (52, 44, 58)), (400, (104, 92, 128)), (1000, (190, 128, 160)), (1800, (244, 206, 214)))  # 1 マスの人数。水色と朱は輪に使うので使わない


@lru_cache(3)
def grid(region, c):
    im = C.shot(region, c, 0.55)
    a = np.asarray(im).copy()
    for x, y, n in D['density'][region]:
        x0, y1 = C.pt(c, (y, x))
        x1, y0 = C.pt(c, (y + 1 / 480, x + 1 / 320))
        if x1 < 0 or x0 > C.W or y1 < 0 or y0 > C.H:
            continue
        for (n0, c0), (n1, c1) in zip(STOPS, STOPS[1:]):
            if n <= n1 or n1 == STOPS[-1][0]:
                col = C.mix(c0, c1, (n - n0) / (n1 - n0))
                if n <= n1:
                    break
        a[max(0, round(y0)):max(0, round(y1) - 1), max(0, round(x0)):max(0, round(x1) - 1)] = col
    return C.feather(Image.fromarray(a), region, c)


def city(region, line, inn, out, k_in, k_out, k_end, say):
    band = D['loops'][line]['band2']
    c = C.fit_ring(None, C.LEFT, pts=band)

    def f(t, s):
        im = grid(region, c).copy()
        q, b = C.on(c, C.ring_pts(line)), C.on(c, band)
        C.stroke(im, b, C.WHITE, 5, R(t, k_out))
        C.stroke(im, q, C.LOOP, 13)
        d = C.side(im)
        C.text(d, (1190, 240), line, 84, C.WHITE, 'black', 'ls', stroke=8)
        C.text(d, (1190, 345), '1km²あたり', 60, C.WHITE, 'black', 'ls', R(t, k_in), 6)
        C.text(d, (1190, 450), '輪の中', 64, C.LOOP, 'black', 'ls', R(t, k_in), 6)
        C.num(d, 1190, 590, *inn, 140, C.LOOP, R(t, k_in))
        C.text(d, (1190, 680), '外側2kmまで', 64, C.WHITE, 'black', 'ls', R(t, k_out), 6)
        C.num(d, 1190, 820, *out, 140, C.WHITE, R(t, k_out))
        C.plate(d, 595, 860, say, 64, side='u', a=R(t, k_end), gap=-30)
        return im
    return f


def guess(t, s):
    c = C.fit_ring('山手線', C.LEFT)
    im = C.rails(C.shot('tokyo', c), 'tokyo', c, a=0.2)
    q = C.on(c, C.ring_pts('山手線'))
    C.Pen().poly(q).put(im, C.LOOP, 0.32)
    C.stroke(im, q, C.LOOP, 13)
    d = C.side(im)
    C.text(d, (595, 520), '中', 170, C.WHITE, 'black', 'mm', stroke=8)
    C.text(d, (1190, 520), '輪の中のほうが', 92, C.WHITE, 'black', 'ls', stroke=8)
    C.text(d, (1190, 660), '多そう？', 130, C.LOOP, 'black', 'ls', stroke=8)
    return im


def method(t, s):
    """250 m のマス目を、少しずつ寄って見せる。"""
    c = C.zoom(C.fit_ring('山手線', C.LEFT), 1.6)
    im = grid('tokyo', c).copy()
    C.stroke(im, C.on(c, C.ring_pts('山手線')), C.LOOP, 13)
    d = C.side(im)
    C.text(d, (1190, 400), '2020年の国勢調査', 72, C.WHITE, 'black', 'ls', stroke=7)
    C.num(d, 1190, 600, '250', 'm', 190, C.WHITE, R(t, '250メートル'))
    C.text(d, (1190, 710), '四方のマス目', 72, C.WHITE, 'black', 'ls', R(t, '250メートル'), 7)
    C.text(d, (1190, 850), '明るいほど人が多い', 64, C.WHITE, 'black', 'ls', R(t, 'マス目で'), 7)
    return im


def palace(t, s):
    c = C.zoom(C.fit_ring('山手線', C.LEFT), 1.25)
    im = grid('tokyo', c).copy()
    C.stroke(im, C.on(c, C.ring_pts('山手線')), C.LOOP, 13)
    d = C.side(im)
    C.plate(d, *C.pt(c, (35.6838, 139.7530)), '皇居', 64, side='l', a=R(t, '皇居'), gap=0)
    C.plate(d, *C.pt(c, (35.6700, 139.7480)), 'ビルの街', 60, side='l', a=R(t, '会社のビル'), gap=0)
    C.text(d, (1190, 520), '輪の中には', 92, C.WHITE, 'black', 'ls', stroke=8)
    C.text(d, (1190, 660), '人の住まない所', 88, C.WHITE, 'black', 'ls', stroke=8)
    return im


def compare(t, s):
    """3 つの街の、輪の中 (水色) と外 (白) の棒。"""
    im = C.blank()
    d = C.draw(im)
    for i, (n, a, b) in enumerate((('山手線', 1.5, 1.9), ('名城線', 1.0, 0.9), ('大阪環状線', 1.6, 1.5))):
        x = 200 + 570 * i
        g = C.ease((s - 0.25 * i) / 0.8)
        for j, (z, col) in enumerate(((a, C.LOOP), (b, C.WHITE))):
            h = 235 * z * g
            d.rounded_rectangle((x + 190 * j, 790 - h, x + 190 * j + 150, 790), 8, fill=C.rgba(col))
            C.text(d, (x + 190 * j + 75, 775 - h), f'{z * g:.1f}万', 60, col, 'black', 'ms')
        C.text(d, (x + 170, 890), n, 68, C.WHITE, 'black', 'ms')
    C.text(d, (960, 205), '水色が輪の中、白が外側2kmまで', 60, C.WHITE, 'black', 'ms')
    return im


def ask(t, s):
    c = C.fit_ring('大江戸線の輪', C.LEFT)
    im = C.rails(C.shot('tokyo', c), 'tokyo', c, a=0.2)
    C.stroke(im, C.on(c, C.ring_pts('大江戸線の輪')), C.LOOP, 15)
    d = C.side(im)
    C.text(d, (1190, 520), '1周する電車は', 92, C.WHITE, 'black', 'ls', stroke=8)
    C.text(d, (1190, 680), '1日2本', 150, C.LOOP, 'black', 'ls', R(t, '1日に2本'), 8)
    return im


P = f'{C.CREDIT_POP}  |  {C.CREDIT_RAIL}'
C.chapter(5, '輪の中と外、人が多く住むのはどっち？', [(0, guess, C.CITY), (at('2020年の'), method, P),
          (at('山手線の輪の中には、1'), city('tokyo', '山手線', ('1万5千', '人'), ('1万9千', '人'), 'およそ1万5千人が', 'およそ1万9千', '山手線では', '外側のほうが多い'), P), (at('山手線の輪の中には、皇居'), palace, P),
          (at('名古屋の名城線'), city('nagoya', '名城線', ('約1万', '人'), ('約9千', '人'), 'およそ1万人。', 'およそ9千', '名城線では', '中のほうが多い'), P),
          (at('大阪環状線は'), city('osaka', '大阪環状線', ('1万5千', '人台'), ('1万5千', '人台'), '輪の中も', '1万5千人台で', 'ほとんど同じ', 'ほとんど同じ'), P),
          (at('同じ輪の形'), compare, P + '  |  1km²あたり'), (at('ところで'), ask, C.CITY)], v)
