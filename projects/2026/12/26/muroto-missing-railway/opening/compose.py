"""冒頭の 1 分の画。声は opening/out/ (body/narration.py opening)、書き出しは opening/candidates/opening.mp4。

  python3 opening/compose.py [--stills | --check]

題の問いは上に出したまま動かさない。止まった理由 (法律と会社) と、全国の組の数は見せない。
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'body'))
import common as C  # noqa: E402

v = C.Voice(HERE / 'out')
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)
BOX = (70, 250, 1120, 900)
WIDE = C.fit(133.45, 33.18, 134.75, 34.14, BOX)
NEAR = C.fit(133.72, 33.20, 134.46, 33.66, BOX)


def side(im, a=0.8):
    C.shade(im, (1150, 230, C.W, 920), a)
    return C.draw(im)


def stop(t, s):
    c = C.move(WIDE, NEAR, s / 7)
    im = C.ground(c)
    f = 0.45 + 0.55 * C.ease(s / 2.4)
    C.tracks(im, c, f, f, 0, 15)
    a = R(t, '両側とも')
    for n in ('甲浦', '奈半利'):
        C.cross(im, *C.pt(c, C.station(n)), a, 30)
    d = side(im)
    C.plate(d, *C.pt(c, (33.262, 134.175)), '室戸岬', 72, side='r', a=R(t, '室戸岬の'))
    C.words(d, t, v, [(480, '両側とも', 130, C.WHITE, '両側とも'), (650, '止まった', 150, C.GAP, '止まって')])
    return im


def two(t, s):
    c = C.zoom(NEAR, 1 + 0.02 * C.clamp(s / 9))
    im = C.ground(c)
    C.tracks(im, c, 1, 1, 0, 15)
    d = side(im)
    k = t > at('西から') - 0.1
    C.ends(im, c, 1, ('甲浦', '奈半利') if k else ('甲浦',), 72)
    n = '奈半利' if k else '甲浦'
    C.Pen().ring(*C.pt(c, C.station(n)), 30 + 4 * math.sin(s * 5), 7).put(im, C.WHITE)
    C.words(d, t, v, [(480, '西から来た線路' if k else '東から来た線路', 88, C.WHITE, None), (650, f'{n}駅まで', 116, C.RAIL, None)])
    return im


def one(t, s):
    c = C.zoom(NEAR, 1.02 + 0.03 * C.clamp(s / 9))
    im = C.ground(c)
    C.tracks(im, c, 1, 1, C.ease((t - at('もともと')) / 2.5), 15)
    d = side(im)
    C.ends(im, c, 1, size=72)
    if t < at('つながらなかった区間') - 0.1:
        C.words(d, t, v, [(500, '1本につながる', 92, C.WHITE, '1本に'), (670, '計画だった', 124, C.WHITE, '1本に')])
    else:
        C.words(d, t, v, [(440, 'つながらない区間', 80, C.WHITE, None), (820, 'あまり', 90, C.GAP, '50キロ')])
        C.num(d, 1190, 690, '50', 'km', 270, C.GAP, R(t, '50キロ'))
    return im


def share(t, s):
    c = C.zoom(NEAR, 1.05)
    im = C.ground(c)
    a = R(t, '線路が来なかった2つ')
    for n in ('室戸市', '東洋町'):
        C.town(im, c, n, C.WHITE, 0.55 * a)
    C.tracks(im, c, 1, 1, 1, 15)
    d = side(im)
    C.words(d, t, v, [(440, '線路の来ない', 100, C.GAP, None), (570, '2つのまちが', 100, C.WHITE, None), (730, '鉄道の株主？', 112, C.WHITE, '鉄道の会社')])
    return im


def why(t, s):
    c = C.zoom(C.move(NEAR, WIDE, 0.35), 1 + 0.03 * C.clamp(s / 6))
    im = C.ground(c)
    C.tracks(im, c, 1, 1, 0, 15)
    C.dots(im, C.on(c, C.MISS), C.GAP, 16, 1, 0.55 + 0.45 * math.sin(s * 4))
    d = side(im)
    C.words(d, t, v, [(480, 'なぜ', 170, C.WHITE, 'なぜ'), (680, '真ん中だけ？', 116, C.GAP, 'なぜ')])
    return im


def trip(t, s):
    c = WIDE
    im = C.ground(c)
    C.tracks(im, c, 1, 1, 1, 13)
    q = C.on(c, C.EAST + C.MISS + C.WEST[::-1])
    C.train(im, *C.along(q, C.ease(s / 5)), C.WHITE, 18)
    d = side(im)
    for n, p in (('徳島', C.EAST[0]), ('高知', C.WEST[0])):
        C.plate(d, *C.pt(c, p[::-1]), n, 72, side='l' if n == '徳島' else 'u')
    C.words(d, t, v, [(520, '徳島から高知へ', 92, C.WHITE, None), (680, 'たどる旅', 130, C.RAIL, 'たどります')])
    return im


def many(t, s):
    c = C.zoom(C.fit(128.8, 30.6, 146.2, 45.7, (60, 235, 1130, 915)), 1 + 0.03 * C.clamp(s / 6))
    im = C.shot('japan', c)
    C.rails(im, 'japan', c, C.RAIL, 0.7, 2)
    d = side(im, 0.5)
    C.words(d, t, v, [(480, 'よく似た途切れは', 84, C.WHITE, None), (660, 'いくつある？', 116, C.GAP, 'いくつも')])
    return im


C.run(HERE, 'opening', None, [(0, stop, C.MAPS), (at('東から'), two, C.MAPS), (at('ところが、この'), one, C.MODEL), (at('しかも'), share, C.MODEL + '  |  土佐くろしお鉄道 企業情報'),
                              (at('四国の海沿いの鉄道は、なぜ'), why, C.MODEL), (at('徳島から高知へ'), trip, C.MODEL), (at('旅の終わり'), many, C.JAPANC)], v, big=True)
