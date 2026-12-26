"""まとめ

  python3 body/ch07/render.py [--stills | --check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(7)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)


def answer(t, s):
    c = C.zoom(C.JP, 1 + 0.02 * C.clamp(s / 14))
    im = C.japan(c)
    k = R(t, '人口が増えた街')
    C.spots(im, c, 1, lambda q: C.mix(C.WHITE, C.UP if C.UPS(q) else C.DOWN, k))
    d = C.side(im, 0.6)
    C.text(d, (1190, 320), '人口が増えた街', 84, C.WHITE, 'black', 'ls', k, 8)
    C.num(d, 1190, 500, '90のうち37', '', 122, C.UP, k)
    C.words(d, t, v, [(690, '似た街と比べると', 84, C.WHITE, '似た街と'), (830, '特に伸びたとは言えない', 62, C.WHITE, '特に伸びた')])
    return im


def power(t, s):
    im = C.blank()
    d = C.draw(im)
    C.middle(d, 280, '新幹線に力が無い、ではない', 108)
    C.middle(d, 500, '駅の近くほど人口が多い、という研究も', 88, C.UP, R(t, '駅に近い'))
    C.middle(d, 750, '比べ方で、答えは変わる', 120, C.WHITE, R(t, '比べ方で'))
    return im


def start(t, s):
    c = C.zoom(C.JP, 1.02 + 0.05 * C.clamp(s / 20))
    im = C.japan(c)
    C.spots(im, c, 1, lambda q: C.UP if C.UPS(q) else C.DOWN)
    d = C.side(im, 0.6)
    if t < at('駅は、街を') - 0.1:
        C.words(d, t, v, [(480, '同じ日に駅ができても', 68, C.WHITE, '同じ日に'), (640, '違う道', 170, C.WHITE, '違う道')])
    elif t < at('あなたの街') - 0.1:
        C.words(d, t, v, [(400, '約束ではなく', 104, C.WHITE, '約束では'), (570, '始まり', 190, C.UP, '始まり')])
    else:
        C.words(d, t, v, [(440, 'あなたの街の駅は', 84, C.WHITE, None), (610, '何が', 130, C.WHITE, '何が変わった'), (770, '変わった？', 130, C.WHITE, '何が変わった')])
    return im


C.chapter(7, '新幹線の駅ができた街は、本当に大きくなった？', [(0, answer, C.MAPS), (at('これは、新幹線に'), power, '落合ら（2019）、村田・瀬谷（2021）の紹介による'), (at('それでも'), start, C.MAPS)], v)
