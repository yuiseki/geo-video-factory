"""走る順番を変える

  python3 body/ch09/render.py [--stills | --check]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(9)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)



def goal(t, s):
    im = C.japan(a=0.15)
    C.paths(im, C.JP, 'legs', 3, 0.85 * C.ease(s / 2))
    C.spot(im, C.JP, 127.68, 26.2, '那覇', 'r', 72, R(t, '那覇です'))
    d = C.side(im, 0.5)
    C.sign(im, 1490, 330, 507, 290)
    C.text(d, (C.SIDE, 610), '東京から およそ', 80, C.WHITE, 'black', 'ls', R(t, '東京を出て'), 8)
    C.num(d, C.SIDE, 820, '16.5', '万km', 190, C.MOVE, R(t, 'およそ16万5'))
    return im


def free(t, s):
    im = C.japan(a=0.15)
    t1 = at('同じ459本を')
    u = C.ramp(t, t1 + 0.6, 1.2)
    C.paths(im, C.JP, 'legs', 3, 0.85 * (1 - u))
    C.bundle(im, C.JP, C.ORDER, 3, C.RUN, 0.55 * u)
    C.paths(im, C.JP, 'best', 4, u)
    d = C.side(im, 0.5)
    if t < t1 - 0.1:
        C.words(d, t, v, [(480, '番号を気にせず', 96, C.WHITE, '番号を気に'), (660, '走ったら？', 134, C.MOVE, '自由に')])
    else:
        C.words(d, t, v, [(480, '移動が少ない', 112, C.WHITE, '移動の少ない'), (650, '順番に並べ替え', 96, C.MOVE, '並べ替えて')])
    return im


def bars(t, s):
    im = C.blank()
    d = C.draw(im)
    x0, k = 120, 80
    t1, t2 = at('国道から国道への移動'), at('国道の長さは')
    g = C.ease((t - at('合計およそ7万')) / 1.0)
    for y, n, a, b, tot, f in ((290, '番号順', 6.7, 9.9, '16.5', C.ease(s / 1.0) if t < t1 - 0.4 else 1), (590, '見つけた最短の順番', 6.7, 0.7, '7.3', g)):
        C.text(d, (x0, y), n, 76, C.WHITE, 'black', 'ls', min(1, f * 3))
        w = a * k * min(1, f * 1.6)
        d.rounded_rectangle((x0, y + 30, x0 + w, y + 160), 10, fill=C.rgba(C.RUN, 0.5 if t1 - 0.1 < t < t2 - 0.1 else 1))
        if f > 0.6:
            d.rounded_rectangle((x0 + w + 4, y + 30, x0 + w + 4 + b * k * (f - 0.6) / 0.4, y + 160), 10, fill=C.rgba(C.MOVE))
            C.num(d, x0 + (a + b) * k + 30, y + 145, tot, '万km', 110, C.WHITE, C.clamp((f - 0.6) / 0.4), stroke=0)
    if t > t1 - 0.1:
        q = R(t, '国道から国道への移動')
        C.text(d, (x0 + 6.7 * k + 30, 390), '移動 9.9万km', 84, C.BG, 'black', 'lm', q)
        C.text(d, (x0 + 7.4 * k + 430, 690), '移動は0.7万km足らず', 66, C.MOVE, 'black', 'lm', R(t, '7千キロ足らず'))
    if t > t2 - 0.1:
        q = R(t, '国道の長さは')
        for y in (385, 685):
            C.text(d, (x0 + 3.35 * k, y), '国道は同じ', 84, C.BG, 'black', 'mm', q)
    return im


def earth(t, s):
    im = C.blank()
    f = C.ease(s / 2)
    C.globes(im, 4 - 2.2 * f, 500, 165)
    d = C.draw(im)
    C.text(d, (960, 270), '地球 4周 → 2周足らず', 120, C.WHITE, 'black', 'ms')
    return im


def extra(t, s):
    im = C.blank()
    d = C.draw(im)
    if t < at('番号を守る') - 0.1:
        C.text(d, (960, 400), '違うのは', 120, C.WHITE, 'black', 'mm')
        C.text(d, (960, 620), '順番だけ', 250, C.MOVE, 'black', 'mm', R(t, '順番だけ'))
        return im
    C.text(d, (960, 270), '番号を守るために', 110, C.WHITE, 'black', 'ms')
    C.globes(im, 2 * C.ease((t - at('地球2周')) / 1.6), 500, 170, slots=2)
    C.text(d, (960, 850), '地球2周ぶん、余計に走った', 116, C.MOVE, 'black', 'ms', R(t, '余計に'))
    return im


NOTE = '国道の長さ: 道路統計年報2025（国土交通省）  |  移動: 計算（© OpenStreetMap contributors）  |  最短だという証明はない'
C.chapter(9, '走る順番を変えたら、旅はどれだけ短くなる？', [
    (0, goal, C.CALC), (at('では、番号を気に'), free, C.CALC), (at('見つけた中で'), bars, NOTE), (at('地球4周だった'), earth, NOTE), (at('国道から国道への移動'), bars, NOTE), (at('違うのは、'), extra, NOTE)], v)
