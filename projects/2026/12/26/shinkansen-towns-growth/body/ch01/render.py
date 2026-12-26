"""題の答え: 似た街と比べる

  python3 body/ch01/render.py [--stills | --check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(1)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)


def shrink(t, s):
    c = C.zoom(C.JP, 1 + 0.02 * C.clamp(s / 10))
    im = C.japan(c)
    C.spots(im, c, 1, lambda q: C.DOWN if not C.UPS(q) else None)
    d = C.side(im, 0.6)
    C.words(d, t, v, [(330, '駅ができても', 100, C.WHITE, None), (470, '減った', 150, C.DOWN, '人口が減った'), (670, '駅が無い街も', 100, C.WHITE, '駅が無い街'), (810, '減っている', 120, C.DOWN, '減っています')])
    return im


def similar(t, s):
    im = C.blank()
    a = R(t, 'よく似た街')
    C.Pen().dot(480, 500, 190).put(im, C.WHITE)
    for i in range(5):
        x, y = 1180 + 250 * (i % 3) + 125 * (i // 3), 430 + 225 * (i // 3)
        C.Pen().dot(x, y, 98).put(im, C.RIVAL, C.ramp(t, at('よく似た街') + 0.12 * i))
    d = C.draw(im)
    C.text(d, (480, 500), '駅の街', 84, C.BG, 'black', 'mm')
    C.text(d, (850, 500), '比べる', 84, C.WHITE, 'black', 'mm', a)
    C.text(d, (1430, 230), '駅の無い、似た街 5つ', 76, C.RIVAL, 'black', 'mm', a)
    C.text(d, (960, 860), '人口が近い' if t < at('できるだけ') - 0.1 else '人口が近い・できるだけ同じ地方', 84, C.WHITE, 'black', 'mm', R(t, '人口が近い'))
    return im


def result(t, s):
    im = C.blank()
    k = R(t, '似た街より伸びた街')
    q = int(round(36 * C.ease((t - at('似た街より伸びた街')) / 1.6)))
    C.grid(im, (110, 170, 1080, 900), 83, 12, lambda i: C.UP if i < q else (C.mix(C.WHITE, C.DOWN, k)), C.ease(s / 2.5))
    d = C.draw(im)
    C.text(d, (1160, 270), '比べた街', 80, C.WHITE, 'black', 'ls')
    C.num(d, 1160, 430, '83', '', 170, C.WHITE, R(t, '比べられたのは'))
    C.text(d, (1160, 570), '似た街より伸びた', 80, C.UP, 'black', 'ls', k)
    C.num(d, 1160, 740, '36', '', 190, C.UP, R(t, 'そのうち36'))
    C.text(d, (1430, 740), '約4割', 120, C.UP, 'black', 'ls', R(t, '4割ほど'))
    C.text(d, (1160, 890), 'これは少ない？', 92, C.WHITE, 'black', 'ls', R(t, 'これは、少ない'))
    return im


def lottery(t, s):
    """くじの割合の幅を帯で、駅の街を点で置く。"""
    im = C.blank()
    X = lambda p: 160 + 1600 * p / 100
    b = R(t, '36パーセント', 0.15)
    d = C.draw(im)
    C.text(d, (160, 240), 'くじで選んだ、駅の無い街', 84, C.RIVAL, 'black', 'ls')
    C.num(d, 1760, 240, f'{int(300 * C.ease((t - at("同じ計算を")) / 2))}', '回', 130, C.RIVAL, R(t, '同じ計算を'), 'r')
    C.Pen().line([(X(0), 560), (X(100), 560)], 8).put(im, C.MUTED)
    if b > 0:
        d.rounded_rectangle((X(36), 490, X(36) + (X(59) - X(36)) * b, 630), 20, fill=C.rgba(C.RIVAL, 0.85))
        C.text(d, (X(36), 460), '36%', 88, C.RIVAL, 'black', 'ms', b)
        C.text(d, (X(59), 460), '59%', 88, C.RIVAL, 'black', 'ms', b)
    for p in (0, 100):
        C.text(d, (X(p), 640), f'{p}%', 60, C.SOFT, 'black', 'ma')
    a = R(t, '駅の街の4割')
    if a > 0:
        C.marker(im, X(43.4), 560, C.WHITE, 34, a)
        C.text(d, (X(43.4), 700), '駅の街', 92, C.WHITE, 'black', 'ma', a)
    C.text(d, (960, 862), 'くじと区別がつかない', 100, C.WHITE, 'black', 'mm', R(t, '区別が'))
    return im


def answer(t, s):
    c = C.zoom(C.JP, 1.02 + 0.03 * C.clamp(s / 12))
    im = C.japan(c)
    C.spots(im, c, 1, lambda q: C.UP if q['gap'] > 0 else C.DOWN, rows=C.VS)
    d = C.side(im, 0.6)
    if t < at('ところが、国会') - 0.1:
        C.words(d, t, v, [(480, '特に大きくなった', 84, C.WHITE, '特に大きく'), (640, 'とは言えない', 112, C.WHITE, '言えません')])
    else:
        C.words(d, t, v, [(330, '国会の説明', 100, C.WHITE, None), (470, '沿線の街のほうが', 84, C.UP, '沿線の街'), (600, '人口が増えた', 110, C.UP, '人口が増えた、'), (800, 'なぜ食い違う？', 98, C.WHITE, '答えは、なぜ')])
    return im


C.chapter(1, '駅ができた街は、似た街より伸びた？', [
    (0, shrink, C.MAPS), (at('そこで、駅の街'), similar, C.CALC), (at('大きすぎて'), result, C.CALC), (at('駅の無い街を、くじ'), lottery, C.CALC), (at('新幹線の駅の街が、特に'), answer, C.MAPS)], v)
