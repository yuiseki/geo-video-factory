"""山手線の輪の大きさと、大きな輪の 1 位から 4 位まで

  python3 body/ch01/render.py            body/ch01/candidates/ch01.mp4 を書き出す
  python3 body/ch01/render.py --stills   場面ごとの静止画の一覧
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(1)
D = C.DATA()
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)
BIG4 = (('山手線', '34.5'), ('大江戸線の輪', '約28'), ('名城線', '26.4'), ('大阪環状線', '21.7'))
MID = ('大江戸線の輪', '名城線')  # 広さを比べる場面で薄くする輪
SAME = f'{C.CREDIT_RAIL}  |  {C.CREDIT_CALC}  |  同じ縮尺'

def yamanote(t, s):
    """輪が伸びて、34.5 km、30 駅、1 周 1 時間、中の人口を順に出す。"""
    c = C.zoom(C.fit_ring('山手線', C.LEFT), 1 + 0.03 * C.clamp(s / 20))
    im = C.rails(C.shot('tokyo', c), 'tokyo', c, a=0.22)
    q = C.on(c, C.ring_pts('山手線'))
    if t > at('輪の中には') - 0.2:
        C.Pen().poly(q).put(im, C.LOOP, 0.3 * R(t, '輪の中には'))
    C.stroke(im, C.cut(q, C.ease((s + 0.3) / 3)), C.LOOP, 14)
    for i, p in enumerate(D['stations']['山手線'].values()):
        if t > at('駅は30') + i * 0.03:
            C.marker(im, *C.pt(c, (p[1], p[0])), C.WHITE, 7)
    if t > at('山手線の電車は'):
        C.train(im, *C.along(q, ((t - at('山手線の電車は')) / 6) % 1))
    d = C.side(im)
    C.num(d, 1190, 330, C.count(s / 3, 34.5), 'km', 190, C.LOOP)
    C.num(d, 1190, 500, '30', '駅', 150, C.WHITE, R(t, '駅は30'))
    C.text(d, (1190, 660), '1周 約1時間', 96, C.WHITE, 'black', 'ls', R(t, '1時間で'), 7)
    C.text(d, (1190, 780), '輪の中に住む人', 60, C.WHITE, 'black', 'ls', R(t, '輪の中には'), 6)
    C.num(d, 1190, 895, '約93', '万人', 120, C.LOOP, R(t, '93万人') if t > at('93万人') - 0.2 else 0)
    return im


def ranking(t, s):
    im = C.blank()
    d = C.draw(im)
    u = lambda k: (t - at(k)) / 4
    for i, (n, km, k) in enumerate((('1位 山手線', 34.5, '乗り換えずに'), ('2位 大江戸線の輪（東京の地下鉄）', 28, '2番目に'), ('3位 名城線（名古屋の地下鉄）', 26.4, '3番目は'), ('4位 大阪環状線', 21.7, '4番目は'))):
        if u(k) > 0:
            C.bars(d, [(n, km, C.LOOP, 0)], u(k), 120, 285 + i * 170, 1180, 34.5, 76, 0, nd=0 if km == 28 else 1, size=110)
    return im


def four(t, s):
    """4 つの輪を、同じ縮尺で並べる。"""
    im = C.blank()
    X = (260, 710, 1200, 1640)
    half = t > at('大阪環状線の輪の広さ') - 0.2
    for i, ((n, _), x) in enumerate(zip(BIG4, X)):
        C.glyph(im, n, x, 465, 43, C.LOOP, 11, C.ease((s - 0.4 * i) / 1.5), a=0.35 if half and n in MID else 1, fill=0.34 if half else 0.14)
    d = C.draw(im)
    for (n, _), x in zip(BIG4, X):
        C.text(d, (x, 465), n.replace('の輪', ''), 60, C.WHITE, 'black', 'mm', C.ramp(s, 0.6) * (0.25 if half and n in MID else 1), 6)
    if half:
        a = C.ramp(t, at('大阪環状線の輪の広さ'))
        C.num(d, 260, 880, '約63', 'km²', 110, C.WHITE, a, 'm')
        C.num(d, 1640, 880, '約30', 'km²', 110, C.WHITE, a, 'm')
        C.text(d, (950, 880), 'およそ半分', 84, C.LOOP, 'black', 'ms', R(t, 'およそ半分'))
    return im


def rest(t, s):
    c = C.fit(128.8, 30.6, 146.2, 45.7, (60, 130, 1130, 915))
    im = C.shot('japan', C.zoom(c, 1 + 0.03 * C.clamp(s / 4)))
    d = C.side(im, 0.5)
    C.text(d, (1190, 540), '残りの輪は、', 104, C.WHITE, 'black', 'ls', stroke=8)
    C.text(d, (1190, 690), 'どこに？', 150, C.LOOP, 'black', 'ls', stroke=8)
    return im


C.chapter(1, '山手線は、日本でいちばん長い輪？', [(0, yamanote, f'{C.CITY}  |  {C.CREDIT_POP}'), (at('乗り換えずに1周'), ranking, SAME.replace('  |  同じ縮尺', '')),
          (at('4つの輪を'), four, SAME), (at('では、残りの'), rest, C.MAPC)], v)
