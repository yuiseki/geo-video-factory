"""岬を回る道は、昔もいまも遠回り

  python3 body/ch07/render.py            書き出す
  python3 body/ch07/render.py --stills   場面ごとの静止画、--check で文字の検査
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(7)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)

SIK = C.fit(133.40, 33.18, 134.72, 34.16, (70, 150, 1120, 900))
INLAND = C.L['徳島阿波池田'] + C.L['阿波池田高知']
SEAWAY = C.EAST + C.MISS + C.WEST[::-1]
NONE = C.fit(133.96, 33.22, 134.36, 33.60, (70, 150, 1120, 900))
FEE = '所要時間: JR四国の時刻表と、特急の速さを当てた計算'


def race(t, s):
    c = C.zoom(SIK, 1 + 0.02 * C.clamp(s / 20))
    im = C.ground(c, 'cape')
    a, b = C.on(c, INLAND), C.on(c, SEAWAY)
    C.dots(im, b, C.GAP, 11)
    u = C.ease((t - at('いまの列車は')) / 3.5)
    C.stroke(im, a, (150, 146, 152), 8)
    if u > 0:
        C.stroke(im, C.cut(a, u), C.RAIL, 14)
        C.train(im, *C.along(a, u))
    w = C.clamp((t - at('特急と同じ')) / 5)
    if w > 0:
        C.train(im, *C.along(b, w), C.GAP)
    d = C.side(im)
    for n, p in (('徳島', C.EAST[0]), ('高知', C.WEST[0])):
        C.marker(im, *C.pt(c, p[::-1]), C.WHITE)
        C.plate(d, *C.pt(c, p[::-1]), n, 64, side='u' if n == '高知' else 'r')
    if t < at('いまの列車は') - 0.1:
        C.words(d, t, v, [(480, 'つながっていたら', 84, C.WHITE, None), (630, '早く着いた？', 112, C.GAP, '早く着けた')])
        return im
    C.words(d, t, v, [(260, '山を通る', 72, C.RAIL, None), (390, '2時間30分', 124, C.RAIL, '2時間30'), (540, '海沿い', 72, C.GAP, '海沿いの線路は'), (640, '39km 遠回り', 92, C.GAP, '39キロ'), (780, '約3時間20分', 112, C.GAP, 'およそ3時間20')])
    C.words(d, t, v, [(890, '山のほうが早い', 84, C.WHITE, 'つながっていても')])
    return im


def old_road(t, s):
    c = C.zoom(NONE, 1 + 0.02 * C.clamp(s / 20))
    im = C.ground(c)
    C.dots(im, C.on(c, C.L['海岸']), C.GAP, 9, 1, 0.8)
    a, b = C.pt(c, C.station('奈半利')), C.pt(c, C.station('野根'))
    f = C.ease((t - at('奈半利から東へ')) / 3)
    m = ((a[0] + b[0]) / 2 + 50, (a[1] + b[1]) / 2 + 45)  # 尾根の道のおよその向き
    P = [((1 - u) ** 2 * a[0] + 2 * u * (1 - u) * m[0] + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * m[1] + u * u * b[1]) for u in [i / 40 for i in range(41)]]
    if f > 0:
        C.stroke(im, C.cut(P, f), C.ROAD, 14)
    d = C.side(im)
    C.ends(im, c, 1, ('奈半利', '野根'), 64)
    C.words(d, t, v, [(300, '岬を回ると遠回り', 84, C.GAP, None), (460, '野根山街道', 124, C.ROAD, '野根山街道'), (850, '殿様も山を越えた', 84, C.WHITE, '土佐の殿様も'), (740, '参勤交代の道', 96, C.WHITE, '江戸時代には')])
    C.num(d, 1190, 610, '約35', 'km', 130, C.WHITE, R(t, 'およそ35'))
    return im


def new_road(t, s):
    c = C.zoom(NONE, 1.02)
    im = C.ground(c)
    C.dots(im, C.on(c, C.L['海岸']), C.GAP, 9, 1, 0.5)
    q = C.on(c, C.L['山越'])
    f = C.ease((t - at('甲浦の先の')) / 5)
    if f > 0:
        C.dots(im, q, C.ROAD, 13, f)
    d = C.side(im)
    C.ends(im, c, 1, ('奈半利', '甲浦', '野根'), 64)
    C.plate(d, *C.pt(c, (33.455, 134.160)), '北川村', 60, C.ROAD, 'd', R(t, '北川村'))
    C.words(d, t, v, [(380, 'いま造る道路も', 92, C.WHITE, None), (530, '岬を回らない', 108, C.ROAD, '岬を回らない'), (740, '昔も今も', 112, C.WHITE, '昔も今も'), (880, '山を越える', 112, C.ROAD, '昔も今も')])
    return im


def waiting(t, s):
    c = C.zoom(C.GAPCAM, 1 + 0.03 * C.clamp(s / 6))
    im = C.ground(c)
    C.tracks(im, c, 1, 1, 1)
    d = C.side(im)
    for i, n in enumerate(('野根', '佐喜浜', '室戸', '吉良川', '羽根')):
        a = C.ramp(s, 0.4 + 0.35 * i)
        x, y = C.pt(c, C.station(n))
        C.marker(im, x, y, C.WHITE, 14, a)
        C.plate(d, x, y, n, 60, side='r' if n in ('野根', '佐喜浜') else 'l', a=a)
    C.words(d, t, v, [(440, '鉄道を待って', 100, C.WHITE, None), (560, 'いたのは', 100, C.WHITE, None), (740, '海沿いのまち', 112, C.GAP, '海沿いのまち')])
    return im


C.chapter(7, '土佐の殿様は、なぜ室戸岬を回らなかった？', [
    (0, race, f'{C.MODEL}  |  {FEE}'), (at('岬を回る道は'), old_road, C.MAPS + '  |  街道の線はおよその向き  |  るるぶ&more.、三菱電機、四国森林管理局'),
    (at('そして、いま造'), new_road, C.MAPS + '  |  緑の点線は、近くを通る国道493号  |  四国地方整備局 2026年3月'), (at('岬を回る鉄道を'), waiting, C.MODEL)], v)
