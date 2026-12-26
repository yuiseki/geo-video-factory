"""冒頭の画。声は opening/out/ (body/narration.py opening)。

  python3 opening/compose.py [--stills | --check]

題の問いは上に出したまま動かさない。似た街と比べた答えと、村の名前は見せない。
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'body'))
import common as C  # noqa: E402

v = C.Voice(HERE / 'out')
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)
JP = C.fit(129.4, 31.1, 142.3, 42.3, (50, 275, 1130, 905))


def side(im, a=0.6):
    C.shade(im, (1150, 230, C.W, 920), a)
    return C.draw(im)


def ninety(t, s):
    c = C.zoom(JP, 1 + 0.03 * C.clamp(s / 12))
    im = C.japan(c, 0.7)
    C.spots(im, c, 0.25 + 0.75 * C.ease(s / 5), r=12)
    d = side(im)
    if t < at('2016年') - 0.1:
        C.words(d, t, v, [(520, '駅ができた街は', 92, C.WHITE, None), (700, '大きくなった？', 100, C.UP, '本当に')])
    else:
        C.words(d, t, v, [(460, '駅ができた街', 104, C.WHITE, None)])
        C.num(d, 1190, 740, '90', '', 290, C.WHITE, R(t, '全国に90'))
    return im


def fell(t, s):
    c = C.zoom(JP, 1.03 + 0.03 * C.clamp(s / 12))
    im = C.japan(c, 0.5)
    k, m = R(t, '37だけ', 0.6), R(t, '半分より')
    C.spots(im, c, 1, lambda q: C.mix(C.WHITE, C.UP, k) if C.UPS(q) else C.mix(C.WHITE, C.DOWN, m), r=12)
    d = side(im)
    C.words(d, t, v, [(370, '人口が増えた', 104, C.UP, 'いまの人口')])
    C.num(d, 1190, 610, '37', 'だけ', 250, C.UP, R(t, '37だけ'))
    C.words(d, t, v, [(820, '半分より多くが減った', 70, C.DOWN, '半分より')])
    return im


def village(t, s):
    im = C.blank()
    k = C.ease((t - at('1.6倍') + 0.1) / 0.9)
    C.Pen().dot(520, 580, 170 * C.lerp(1, 1.6 ** 0.5, k)).put(im, C.UP)
    C.Pen().ring(520, 580, 170, 7).put(im, C.WHITE)
    d = C.draw(im)
    C.text(d, (520, 580), '村', 170, C.BG, 'black', 'mm')
    C.text(d, (960, 420), '新幹線の駅がある、ただ1つの村', 60, C.WHITE, 'black', 'ls')
    C.num(d, 960, 730, '1.6', '倍', 300, C.UP, R(t, '1.6倍'))
    return im


def differ(t, s):
    c = C.zoom(JP, 1.06)
    im = C.japan(c, 0.5)
    C.spots(im, c, 1, lambda q: C.UP if C.UPS(q) else C.DOWN, r=12)
    d = side(im)
    if t < at('90の街の') - 0.1:
        C.words(d, t, v, [(440, '伸びた街', 130, C.UP, '伸びた街'), (610, '縮んだ街', 130, C.DOWN, '縮んだ街'), (790, '何が違う？', 120, C.WHITE, '何が違った')])
    else:
        C.words(d, t, v, [(480, '駅ができる前まで', 84, C.WHITE, '駅ができる前まで'), (650, 'さかのぼる', 130, C.WHITE, 'さかのぼって')])
    return im


C.run(HERE, 'opening', None, [(0, ninety, C.MAPS), (at('そのうち、駅'), fell, C.MAPS), (at('ところが、新幹線'), village, C.CENSUS), (at('駅ができて、伸びた'), differ, C.MAPS)], v, big=True)
