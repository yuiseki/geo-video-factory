"""階段国道

  python3 body/ch07/render.py [--stills | --check]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(7)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)

WIDE = C.fit(139.95, 40.50, 141.10, 41.32, C.BOX)
CAPE = C.fit(140.18, 41.12, 140.50, 41.33, C.BOX)
SITE = C.fit(140.3412, 41.2567, 140.3482, 41.2603, C.BOX)
TOP, FOOT = (140.34387, 41.25767), (140.34534, 41.25951)
STEPS = [q for k, l in C.D['detail']['339'] if k for q in l][::-1]  # 漁港の側から、丘の上へ


def site(f=1.0, z=1.0, dim=0.92):
    c = C.zoom(SITE, z)
    im = C.over(C.shot('tappi16', c), 'tappi', c)
    im = C.Image.blend(C.blank(), im, dim)
    if f > 0:
        C.stroke(im, C.cut(C.on(c, STEPS), f), C.STOP, 15)
    return im, c


def north(t, s):
    c = C.move(WIDE, CAPE, (t - at('青森県の')) / 3.6)
    im = C.shot('tsugaru', c)
    C.fine(im, c, 339, 13)
    d = C.side(im, 0.7)
    C.spot(im, c, 140.344, 41.2585, '竜飛崎', 'r', 72, R(t, '竜飛崎'), C.STOP)
    C.sign(im, 1490, 330, 339, 290)
    if t < at('青森県の') - 0.1:
        C.words(d, t, v, [(680, 'とうとう', 110, C.WHITE, 'とうとう'), (840, '車を降りる', 124, C.STOP, '車を降りる')])
    else:
        C.words(d, t, v, [(680, '津軽半島の', 110, C.WHITE, '津軽半島'), (840, '北の端', 160, C.WHITE, '北の端')])
    return im


def stairs(t, s):
    im, c = site(C.ease((t - at('階段。') + 0.3) / 2.2), 1 + 0.015 * C.clamp(s / 16))
    d = C.side(im, 0.85)
    if t < at('362段') - 0.1:
        C.sign(im, 1490, 330, 339, 290)
        C.words(d, t, v, [(790, '階段！', 230, C.STOP, '階段。')])
        return im
    C.num(d, C.SIDE, 360, f'{362 * C.ease((t - at("362段")) / 0.8):.0f}', '段', 220, C.STOP)
    C.num(d, C.SIDE, 560, f'{388 * C.ease((t - at("388")) / 0.8):.0f}', 'm', 170, C.WHITE, R(t, '長さ388'))
    C.text(d, (C.SIDE, 730), '高さの差 およそ', 80, C.WHITE, 'black', 'ls', R(t, '上と下の'), 8)
    C.num(d, C.SIDE, 890, '70', 'm', 150, C.WHITE, R(t, 'およそ70'))
    return im


def slope(im, f=1.0):
    """丘の上と漁港を結ぶ階段の模式図。"""
    n, x0, y0, x1, y1 = 14, 430, 800, 1330, 380
    w, h = (x1 - x0) / n, (y0 - y1) / n
    P = [(60, y0), (x0, y0)]
    for i in range(n):
        P += [(x0 + i * w, y0 - (i + 1) * h), (x0 + (i + 1) * w, y0 - (i + 1) * h)]
    P += [(1860, y1)]
    C.Pen().poly(P + [(1860, 905), (60, 905)]).put(im, C.PANEL)
    C.Pen().line([(60, y0), (x0, y0)], 10).line([(x1, y1), (1860, y1)], 10).put(im, C.WHITE)
    if f > 0:
        C.Pen().line(C.cut(P[1:-1], f), 16).put(im, C.STOP)
    return P[1:-1]


def life(t, s):
    im = C.blank()
    if t < at('この道は、もともと') - 0.1:
        slope(im)
        d = C.draw(im)
        C.text(d, (110, 330), 'なぜ階段が国道に？', 124, C.WHITE, 'black', 'ls')
        return im
    P = slope(im)
    d = C.draw(im)
    C.text(d, (240, 740), '漁港の集落', 66, C.WHITE, 'black', 'ms', R(t, '漁港のそば'))
    C.text(d, (1600, 320), '丘の上の学校', 76, C.WHITE, 'black', 'ms', R(t, '丘の上の'))
    u = C.clamp((t - at('結ぶ、') + 0.2) / 3.0)
    for i in range(3):
        g = u - i * 0.06
        if 0 < g < 1:
            x, y = C.along(P, g)
            C.train(im, x, y - 30, C.WHITE, 17)
    C.text(d, (110, 270), '暮らしの道だった', 110, C.WHITE, 'black', 'ls', R(t, '暮らしの道'))
    if t > at('国道に選ばれたのは') - 0.1:
        C.text(d, (110, 420), '1974年 国道に', 110, C.RUN, 'black', 'ls', R(t, '国道に選ばれた'))
    return im


def plan(t, s):
    im = C.blank()
    slope(im)
    t1 = at('ところが、車は')
    a = R(t, '車の通れる') * (1 - C.ramp(t, t1 + 0.4))
    if a > 0:
        C.dots(im, [(430, 800), (700, 730), (1000, 560), (1330, 380)], C.RUN, 20, C.ease((t - at('車の通れる')) / 1.6), a, 40, 26)
    b = C.ease((t - at('近くの別の道')) / 1.8)
    if b > 0:
        C.stroke(im, C.cut([(430, 800), (900, 755), (1400, 610), (1780, 380)], b), C.WHITE, 22)
    d = C.draw(im)
    if t < t1 - 0.1:
        C.text(d, (110, 270), '車の道に直すはずが…', 116, C.WHITE, 'black', 'ls', R(t, 'いずれは'))
    elif t < at('それで、階段') - 0.1:
        C.text(d, (110, 270), '車は別の道で足りた', 116, C.WHITE, 'black', 'ls', R(t, '近くの別の道'))
    else:
        C.text(d, (110, 270), '階段のまま残った', 128, C.STOP, 'black', 'ls', R(t, '階段のまま'))
        C.text(d, (110, 390), '経緯には、ほかの説も', 76, C.SOFT, 'black', 'ls', R(t, '経緯には'))
    return im


def visit(t, s):
    im, c = site(1, 1.0 + 0.03 * C.clamp(s / 6))
    p = C.on(c, STEPS)
    for i in range(4):
        C.train(im, *C.along(p, (s / 7 + i * 0.25) % 1), C.WHITE, 14)
    d = C.side(im, 0.85)
    C.words(d, t, v, [(460, '階段を見に', 124, C.STOP, '階段を見る'), (630, '人が訪れる', 124, C.WHITE, '人が訪れる'), (800, '国道', 180, C.RUN, '人が訪れる')])
    return im


TOWN = '外ヶ浜町の観光案内'
C.chapter(7, '青森の国道は、なぜ途中で階段になる？', [
    (0, north, C.MAPS), (at('国道339号を示す'), stairs, f'{C.PHOTO}  |  段数と長さ: {TOWN}  |  高さ: 朝日新聞 2026年6月21日'), (at('階段が、なぜ'), life, '朝日新聞 2026年6月21日（青森県と外ヶ浜町への取材）  |  模式図。実際の段数とは違う'),
    (at('新聞の取材'), plan, '朝日新聞 2026年6月21日（青森県と外ヶ浜町への取材）  |  模式図。経緯には諸説ある'), (at('直されなかった'), visit, C.PHOTO)], v)
