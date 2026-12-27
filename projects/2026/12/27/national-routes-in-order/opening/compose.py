"""冒頭の 1 分の画。声は opening/out/ (body/narration.py opening)、書き出しは opening/candidates/opening.mp4。

  python3 opening/compose.py [--stills | --check]

題の問いは上に出したまま動かさない。番号が飛ぶ理由と、合計の距離は見せない。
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
WEST = C.fit(129.6, 30.9, 141.2, 37.6, C.OBOX)
JP = C.fit(123.2, 24.0, 146.0, 45.6, C.OBOX)


def chain(t, s):
    c = WEST
    im = C.shot('nation', c, 0.9)
    C.web(im, c, 0.22)
    k = (0.0, at('すると、国道2号'), at('2号の終わり') + 1.6)
    n = 0
    for i, r in enumerate((1, 2, 3)):
        if t > k[i]:
            C.route(im, c, r, C.ease((t - k[i]) / 3.2), 15)
            n = i
    d = C.side(im, 0.7)
    names = (('東京', 139.77, 35.68, 'u', '東京から'), ('大阪', 135.5, 34.7, 'u', '大阪まで'), ('北九州', 130.9, 33.9, 'u', '北九州'), ('鹿児島', 130.55, 31.59, 'r', '鹿児島まで'))
    for w, x, y, sd, key in names:
        C.spot(im, c, x, y, w, sd, 66, R(t, key))
    if t < at('まるで') - 0.1:
        C.sign(im, 1490, 560, n + 1, 430)
    else:
        for i in range(3):
            C.sign(im, 1280 + i * 220, 420, i + 1, 200)
        C.words(d, t, v, [(690, '番号順に', 130, C.WHITE, '番号順に'), (840, 'つながる', 130, C.RUN, '走るために')])
    return im


def four(t, s):
    c = WEST
    im = C.shot('nation', c, 0.9)
    C.web(im, c, 0.22)
    for r in (1, 2, 3):
        C.route(im, c, r, 1, 9, a=0.6)
    C.leg(im, c, 3, C.ease((s - 0.9) / 2.2), 15)
    d = C.side(im, 0.7)
    C.spot(im, c, 139.77, 35.68, '東京', 'u', 72, R(t, '東京です'))
    C.spot(im, c, 130.55, 31.59, '鹿児島', 'r', 66)
    C.sign(im, 1490, 440, 4, 330)
    C.words(d, t, v, [(820, 'また東京？', 134, C.MOVE, '東京です')])
    return im


def fly(t, s):
    im = C.japan(JP)
    t1 = at('次の国道は北海道')
    n = 1 if t < at('そんな大移動') - 0.1 else 3
    for i in range(n):
        a = C.JUMPS[(1, 0, 2)[i]][0]
        C.leg(im, JP, a, C.ease((t - t1 + 0.2) / 2.2) if i == 0 else C.ease((t - at('そんな大移動') - i * 0.3) / 1.4), 14)
    d = C.side(im, 0.5)
    C.spot(im, JP, *C.NAHA, '沖縄', 'r', 72, R(t, '沖縄で'))
    C.spot(im, JP, *C.KUSHIRO, '北海道', 'l', 72, R(t, '次の国道は北海道'))
    if n == 1:
        C.words(d, t, v, [(480, '沖縄の次が', 116, C.WHITE, '沖縄で'), (680, '北海道？', 170, C.MOVE, '次の国道は北海道')])
    else:
        C.words(d, t, v, [(480, 'こんな移動が', 108, C.WHITE, None)])
        C.num(d, C.SIDE, 760, '3', '回', 320, C.MOVE, R(t, '3回も'))
    return im


def why(t, s):
    im = C.japan(JP)
    for i, (a, _, _, _) in enumerate(C.JUMPS):
        C.leg(im, JP, a, C.ease(((s + i * 0.5) % 2.6) / 1.9), 13)
    d = C.side(im, 0.5)
    C.words(d, t, v, [(500, 'なぜ', 200, C.WHITE, 'なぜ'), (720, '端から端へ？', 114, C.MOVE, '端から端')])
    return im


def run(t, s):
    im = C.japan(JP, a=0.15)
    n = C.sweep(im, JP, 1, 507, (s - 0.2) / 5.6, 4)
    C.side(im, 0.5)
    C.sign(im, 1490, 560, n, 430)
    return im


def tease(t, s):
    im = C.blank()
    d = C.draw(im)
    for i, (n, k, col) in enumerate((('海の上の国道', '海の上の', C.SEA), ('階段の国道', '階段の国道', C.STOP))):
        a = R(t, k)
        y = 420 + i * 260
        C.text(d, (900, y), n, 170, col, 'black', 'mm', a)
        if a > 0 and i == 0:
            C.dots(im, [(260 + j * 20, y + 128 + 10 * math.sin(j * 0.5 + s * 3)) for j in range(65)], C.SEA, 12, a)
        elif a > 0:
            p = [(1430, y + 110)]
            for j in range(7):
                p += [(1430 + j * 55, y + 110 - (j + 1) * 32), (1430 + (j + 1) * 55, y + 110 - (j + 1) * 32)]
            C.stroke(im, C.cut(p, a), C.STOP, 16)
    return im


C.run(HERE, 'opening', None, [(0, chain, C.MAPS), (at('ところが、国道4号'), four, C.CALC), (at('しかも、この先'), fly, C.CALC), (at('国道の番号は、なぜ'), why, C.CALC),
                              (at('国道1号から507号'), run, C.MAPS), (at('途中には'), tease, C.MAPS)], v, big=True)
