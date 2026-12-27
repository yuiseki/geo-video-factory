"""番号が沖縄から北海道へ飛ぶ理由

  python3 body/ch01/render.py [--stills | --check]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(1)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)


KEYS = (('国道332号は', '次の333号'), ('390号も', '次の391号'), ('449号は', '次の450号'))
SETS = ((272, 332), (333, 390), (391, 449), (450, 507))


def jumps(t, s):
    k = max([i for i, q in enumerate(KEYS) if t >= at(q[0]) - 0.15] or [-1])
    im = C.japan()
    for i in range(max(k, 0)):
        C.leg(im, C.JP, C.JUMPS[i][0], 1, 6, 0.4)
    d = C.side(im, 0.5)
    if k < 0:
        C.words(d, t, v, [(480, '沖縄から', 130, C.WHITE, None), (650, '北海道へ', 130, C.MOVE, '北海道へ')])
        return im
    a, b, n0, n1 = C.JUMPS[k]
    t1 = at(KEYS[k][1])
    C.leg(im, C.JP, a, C.ease((t - t1 + 0.2) / 2.2), 12)
    p, q = C.leg_pts(a)[0], C.leg_pts(a)[-1]
    C.spot(im, C.JP, *p, n0, 'r', 72)
    C.spot(im, C.JP, *q, n1, 'l', 72, C.ramp(t, t1 - 0.1))
    C.sign(im, 1310, 330, a, 230)
    C.text(d, (1460, 365), f'{n0}で終わる', 72, C.WHITE, 'black', 'ls', 1, 8)
    g = C.ramp(t, t1 - 0.1)
    C.sign(im, 1310, 680, b, 230, g)
    C.text(d, (1460, 715), f'{n1}から', 72, C.MOVE, 'black', 'ls', g, 8)
    return im


def three(t, s):
    im = C.japan()
    for i, (a, _, _, _) in enumerate(C.JUMPS):
        C.leg(im, C.JP, a, C.ease((s - i * 0.5) / 2), 10)
    d = C.side(im, 0.5)
    C.words(d, t, v, [(400, '南の端から', 110, C.WHITE, None), (540, '北の端へ', 110, C.WHITE, '北の端へ'), (790, '3回', 230, C.MOVE, None)])
    return im


def reason(t, s):
    im = C.blank()
    d = C.draw(im)
    if t < at('国道は、一度に') - 0.1:
        C.text(d, (960, 420), '理由は', 110, C.WHITE, 'black', 'mm')
        C.text(d, (960, 620), '番号の付け方', 220, C.RUN, 'black', 'mm', R(t, '番号の付け方'))
        return im
    t0 = at('何度かに')
    C.text(d, (120, 230), '何度かに分けて追加', 84, C.WHITE, 'black', 'ls')
    for i, (a, b) in enumerate(SETS):
        g = C.ramp(t, t0 + i * 0.55 - 0.2)
        y = 290 + i * 150
        x = 120 + i * 60
        if g > 0:
            d.rounded_rectangle((x, y, x + 1300 * g, y + 116), 14, fill=C.rgba(C.RUN, 0.9 * g))
            C.text(d, (x + 40, y + 58), f'{a}号 〜 {b}号', 84, C.BG, 'black', 'lm', g)
            C.text(d, (x + 1260, y + 58), '1つの追加' if i == 0 else 'また追加', 60, C.BG, 'black', 'rm', C.ramp(t, t0 + i * 0.55 + 0.1))
    return im


def order(t, s):
    im = C.japan(a=0.22)
    t1 = at('次の追加では')
    if t < t1 - 0.1:
        n = C.sweep(im, C.JP, 391, 449, s / (t1 - at('そして、272号') - 0.8))
        d = C.side(im, 0.5)
        C.words(d, t, v, [(300, '北から順に', 116, C.WHITE, '北にある道'), (850, '沖縄で終わる', 100, C.WHITE, '沖縄で終わります')])
    else:
        n = C.sweep(im, C.JP, 450, 507, (t - t1) / 9)
        d = C.side(im, 0.5)
        C.words(d, t, v, [(300, '次の追加は', 100, C.WHITE, None), (850, 'また北海道から', 92, C.WHITE, 'また北海道')])
    C.sign(im, 1480, 540, n, 380)
    return im


def back(t, s):
    im = C.japan()
    for a, _, _, _ in C.JUMPS:
        C.leg(im, C.JP, a, C.ease((s % 3.6) / 2.4), 11)
    d = C.side(im, 0.5)
    if t < at('この3回の移動') - 0.1:
        C.words(d, t, v, [(450, '追加の切れ目で', 92, C.WHITE, '追加の切れ目'), (620, '沖縄から', 120, C.WHITE, '沖縄から北海道'), (770, '北海道へ', 120, C.MOVE, '沖縄から北海道')])
    else:
        C.words(d, t, v, [(420, '3回の移動だけで', 86, C.WHITE, None)])
        C.num(d, C.SIDE, 680, f'{9600 * C.ease((t - at("およそ9600")) / 0.9):,.0f}', 'km', 185, C.MOVE, R(t, 'およそ9600'))
    return im


def ask(t, s):
    im = C.japan(a=0.2)
    C.sweep(im, C.JP, 1, 507, s / 5.5, 3)
    d = C.side(im, 0.5)
    C.words(d, t, v, [(460, '507号まで', 120, C.WHITE, None), (680, '何キロ？', 170, C.MOVE, '何キロ')])
    return im


C.chapter(1, '国道の番号は、なぜ沖縄から北海道へ飛ぶ？', [
    (0, jumps, C.CALC), (at('3回とも'), three, C.CALC), (at('理由は'), reason, C.RULE), (at('そして、272号'), order, f'{C.MAPS}  |  {C.RULE}'),
    (at('だから、番号順'), back, C.CALC), (at('では、507号'), ask, C.MAPS)], v)
