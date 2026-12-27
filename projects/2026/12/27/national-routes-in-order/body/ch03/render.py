"""国道16号の輪

  python3 body/ch03/render.py [--stills | --check]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(3)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)


BAY = C.fit(138.95, 34.98, 140.55, 36.18, C.BOX)
MOUTH = C.fit(139.58, 35.13, 139.98, 35.42, C.BOX)
NGY = C.fit(136.68, 35.00, 137.14, 35.32, C.BOX)
TOWN = (('町田', 139.447, 35.545, 'l'), ('八王子', 139.33, 35.66, 'l'), ('川越', 139.485, 35.905, 'l'), ('春日部', 139.755, 35.965, 'u'), ('千葉', 140.125, 35.60, 'r'))
YOKO = (139.629, 35.4525)


def bay(c=BAY):
    im = C.shot('bay', c)
    return C.web(im, c, 0.25)


def run(t, s):
    im = bay()
    f = C.clamp((t - at('町田、') + 0.3) / (at('では、終わりは') + 2.4 - at('町田、')))
    done = t > at('答えは') - 0.1
    if f > 0:
        C.loop(im, BAY, 16, 1 if done else f * 0.86)
    if done:
        C.sea(im, BAY, 16)
    for n, x, y, sd in TOWN:
        C.spot(im, BAY, x, y, n, sd, 56, R(t, n, 0.1))
    C.spot(im, BAY, *YOKO, '横浜', 'r', 64, R(t, '始まりは'))
    d = C.side(im, 0.6)
    C.sign(im, 1490, 330, 16, 300)
    if t < at('では、終わりは') - 0.1:
        C.words(d, t, v, [(650, '始まりは', 96, C.WHITE, '始まりは'), (800, '横浜市', 140, C.RUN, '始まりは')])
    elif not done:
        C.words(d, t, v, [(740, '終わりは？', 130, C.WHITE, None)])
    else:
        C.words(d, t, v, [(650, '終わりも', 96, C.WHITE, None), (800, '横浜市', 140, C.RUN, None)])
    return im


def gap(t, s):
    c = C.move(BAY, MOUTH, s / 2.6)
    im = C.shot('bay', c)
    im = C.over(im, 'uraga', c, C.ramp(s, 0.8, 1.2))
    C.loop(im, c, 16, 1, 12)
    C.sea(im, c, 16, C.ease((t - at('東京湾の入り口')) / 1.4), 14)
    d = C.side(im, 0.6)
    C.words(d, t, v, [(420, '道のない場所', 104, C.WHITE, '道のない')])
    C.num(d, C.SIDE, 650, '5', 'km', 220, C.SEA, R(t, '5キロ'))
    C.words(d, t, v, [(820, '海の上も国道', 104, C.SEA, '海の上が')])
    return im


def nagoya(t, s):
    c = NGY
    im = C.shot('nagoya', c)
    C.web(im, c, 0.3)
    C.loop(im, c, 302, C.clamp(s / 4.2), 14)
    C.spot(im, c, 136.8186, 35.1578, '中川区', 'r', 64, R(t, '名古屋市中川区'))
    d = C.side(im, 0.6)
    C.sign(im, 1490, 330, 302, 300)
    C.words(d, t, v, [(650, '中川区から', 110, C.WHITE, '名古屋市中川区'), (800, '中川区まで', 110, C.RUN, '中川区で終わり')])
    return im


def round_(t, s):
    im = bay()
    C.loop(im, BAY, 16)
    C.sea(im, BAY, 16)
    u = (s / 7) % 1
    q = [l for w, l in C._loops(16) if abs(w - u * 0.93) < 0.012]
    if q:
        C.train(im, *C.pt(BAY, q[0][0][::-1]), C.WHITE, 17)
    C.spot(im, BAY, *YOKO, '横浜', 'r', 64)
    d = C.side(im, 0.6)
    if t < at('それでも') - 0.1:
        C.words(d, t, v, [(480, 'どれだけ走っても', 82, C.WHITE, None), (640, 'もとのまち', 124, C.RUN, 'もとのまち')])
    else:
        C.words(d, t, v, [(480, '番号順の旅では', 88, C.WHITE, None), (640, '1本 前進', 140, C.RUN, '進んだこと')])
    return im


C.chapter(3, '国道16号は、走り終えるとどこに着く？', [
    (0, run, C.MAPS), (at('ただし、この輪'), gap, C.SEAC), (at('名古屋にも'), nagoya, C.MAPS), (at('何百キロ走っても'), round_, C.MAPS)], v)
