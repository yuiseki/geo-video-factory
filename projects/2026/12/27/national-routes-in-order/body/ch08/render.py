"""国道390号への行き方

  python3 body/ch08/render.py [--stills | --check]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(8)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)

SKI = C.fit(122.7, 23.85, 128.35, 27.0, C.BOX)
ISG, MYK, NHA = (124.158, 24.338), (125.28, 24.80), (127.675, 26.211)


def base(links=1.0):
    im = C.shot('nansei', SKI)
    C.fine(im, SKI, 390, 14)
    for i, l in enumerate(sorted(C.sea_lines(390), key=lambda l: min(p[0] for p in l))):
        l = l if l[0][0] < l[-1][0] else l[::-1]
        C.dots(im, C.on(SKI, l), C.SEA, 12, C.clamp(links * 2 - i))
    return im


def isles(t, s):
    im = base(C.clamp((t - at('石垣島から、')) / 3.4))
    d = C.side(im, 0.6)
    for n, p, sd, k in (('石垣島', ISG, 'u', '石垣島。'), ('宮古島', MYK, 'u', '宮古島を'), ('那覇', NHA, 'u', '那覇へ')):
        C.plate(d, *C.pt(SKI, p[::-1]), n, 66, C.WHITE, sd, R(t, k), gap=34)
    C.sign(im, 1490, 330, 390, 290)
    C.words(d, t, v, [(680, '石垣島から', 116, C.WHITE, '始まりは、'), (840, '那覇へ', 140, C.RUN, '那覇へ')])
    return im


def length(t, s):
    im = C.blank()
    d = C.draw(im)
    f = C.ease((t - at('全長552')) / 1.0)
    g = C.ease((t - at('わずか63') + 0.1) / 0.8)
    C.text(d, (120, 290), '国道390号の長さ', 84, C.WHITE, 'black', 'ls')
    C.num(d, 1100, 290, f'{552 * f:.0f}', 'km', 150, C.WHITE)
    x0, x1, y = 120, 1800, 380
    m = x0 + (x1 - x0) * 63.2 / 552.2
    d.rounded_rectangle((x0, y, x0 + (x1 - x0) * f, y + 180), 14, fill=C.rgba(C.MUTED))
    if g > 0:
        d.rounded_rectangle((x0, y, m, y + 180), 14, fill=C.rgba(C.RUN, g))
        C.num(d, x0, 730, '63', 'km だけが陸', 150, C.RUN, g)
    h = R(t, '残りの')
    if h > 0:
        d.rounded_rectangle((m + 8, y, m + 8 + (x1 - m - 8) * h, y + 180), 14, fill=C.rgba(C.SEA))
        C.text(d, ((m + x1) / 2, y + 90), '海の上 およそ9割', 110, C.BG, 'black', 'mm', h)
    return im


def ship(t, s):
    im = base()
    t1, t2 = at('那覇から石垣島へは'), at('車は船で')
    a, b = C.pt(SKI, NHA[::-1]), C.pt(SKI, ISG[::-1])
    arc = lambda h: [(C.lerp(a[0], b[0], i / 40), C.lerp(a[1], b[1], i / 40) + h * math.sin(math.pi * i / 40)) for i in range(41)]
    if t > t1:
        C.stroke(im, C.cut(arc(150), C.ease((t - t1) / 2.4)), C.MOVE, 13)
    if t > t2:
        C.stroke(im, C.cut(arc(-190), C.ease((t - at('人は飛行機')) / 1.8)), C.MOVE, 13)
    d = C.side(im, 0.75)
    for n, p in (('石垣島', b), ('那覇', a)):
        C.plate(d, *p, n, 66, C.WHITE, 'u' if n == '那覇' else 'l', 1, gap=30)
    if t < t1 - 0.1:
        C.words(d, t, v, [(460, '車でどうやって', 92, C.WHITE, 'どうやって'), (650, '石垣島へ？', 134, C.MOVE, '石垣島へ渡る')])
        return im
    q = arc(150)[22]
    C.plate(d, q[0], q[1], '車は貨物船', 62, C.WHITE, 'd', 1, gap=20)
    if t < t2 - 0.1:
        C.words(d, t, v, [(440, '貨物船がある', 108, C.WHITE, '車を運ぶ'), (640, '運転する人は', 108, C.WHITE, '運転する人'), (800, '乗れない', 160, C.STOP, '乗れません')])
        return im
    q = arc(-190)[20]
    C.plate(d, q[0], q[1], '人は飛行機', 62, C.WHITE, 'u', R(t, '人は飛行機'), gap=20)
    if t < at('船で道と道を結ぶ') - 0.1:
        C.words(d, t, v, [(500, '人と車が', 124, C.WHITE, None), (680, '別々に行く', 134, C.MOVE, '別々に')])
    else:
        C.words(d, t, v, [(420, '船で結ぶ国道なのに', 76, C.WHITE, None), (600, '人が乗れる', 116, C.WHITE, '人を乗せる'), (750, '定期の船は', 116, C.WHITE, '人を乗せる'), (880, '見つからない', 104, C.STOP, '見つかりません')])
    return im


def far(t, s):
    im = C.japan()
    t1 = at('次の391号')
    C.leg(im, C.JP, 390, C.ease((t - t1 + 0.2) / 6.5), 13)
    C.spot(im, C.JP, *C.leg_pts(390)[0], '那覇', 'r', 72)
    C.spot(im, C.JP, *C.leg_pts(390)[-1], '釧路', 'l', 72, R(t, '釧路から'))
    d = C.side(im, 0.5)
    if t < t1 - 0.1:
        C.words(d, t, v, [(480, 'いちばん遠い', 112, C.WHITE, 'いちばん遠い'), (700, '移動', 200, C.MOVE, 'いちばん遠い')])
        return im
    C.sign(im, 1490, 330, 391, 290)
    C.num(d, C.SIDE, 700, f'{3260 * C.ease((t - at("およそ3260")) / 1):,.0f}', 'km', 185, C.MOVE, R(t, 'およそ3260'))
    C.words(d, t, v, [(850, '459本の旅で最長', 84, C.WHITE, 'いちばん長い')])
    return im


C.chapter(8, '国道390号へは、車でどうやって行く？', [
    (0, isles, C.MAPS), (at('全長552'), length, '長さ: 道路統計年報2025（国土交通省）'), (at('では、番号順の旅の車'), ship, f'{C.MAPS}  |  船の情報は2026年12月に確認  |  藤色の線は模式'), (at('390号を終えた'), far, C.CALC)], v)
