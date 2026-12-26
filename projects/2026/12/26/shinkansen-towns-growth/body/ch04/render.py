"""駅ができる前の勢い

  python3 body/ch04/render.py [--stills | --check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(4)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)


def same(t, s):
    c = C.zoom(C.JP, 1 + 0.02 * C.clamp(s / 6))
    im = C.japan(c)
    C.spots(im, c, C.ease(s / 3), rows=C.VS)
    d = C.side(im, 0.6)
    C.words(d, t, v, [(450, '同じことは', 100, C.WHITE, None), (610, '全国でも', 130, C.WHITE, '全国の'), (770, '起きている？', 112, C.WHITE, '起きて')])
    return im


def split(t, s):
    im = C.blank()
    f = R(t, '2つに分けました', 0.4)
    p, q = C.ease((t - at('そのうち23') - 0.2) / 1.2), C.ease((t - at('13だけ') + 0.2) / 0.8)
    a, b = R(t, '前から似た街'), R(t, '残りの49')
    C.grid(im, (110, 330, 850, 880), 34, 8, lambda i: C.UP if i < 23 * p else C.WHITE, f)
    C.grid(im, (1070, 330, 1810, 880), 49, 10, lambda i: C.UP if i < 13 * q else C.WHITE, f)
    d = C.draw(im)
    C.text(d, (110, 270), '前から伸びていた', 80, C.WHITE, 'black', 'ls', a)
    C.text(d, (1070, 270), '前は伸びていない', 80, C.WHITE, 'black', 'ls', b)
    if t < at('前から似た街') - 0.1:
        C.middle(d, 240, '駅ができる前の10年の勢いで分ける', 88, C.WHITE)
    C.num(d, 110, 890, '34のうち23', '', 116, C.UP, R(t, 'そのうち23'))
    C.num(d, 1070, 890, '49のうち13', '', 116, C.UP, R(t, '13だけ'))
    return im


def which(t, s):
    im = C.blank()
    d = C.draw(im)
    C.middle(d, 250, '駅ができる前に、もう分かれていた', 100, C.WHITE)
    C.middle(d, 460, '伸びる街だから、駅が置かれた？', 104, C.UP, R(t, '伸びる街だから'))
    C.middle(d, 630, '前の勢いが、続いただけ？', 104, C.RIVAL, R(t, 'あるいは'))
    C.middle(d, 820, '人口だけでは決められない', 96, C.WHITE, R(t, 'どちらなのか'))
    return im


C.chapter(4, '駅が街を伸ばした？伸びる街に駅ができた？', [(0, same, C.MAPS), (at('83の街を'), split, C.CALC), (at('駅ができる前の勢いで、その'), which, C.CALC)], v)
