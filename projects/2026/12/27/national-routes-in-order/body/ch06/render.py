"""車で通れない峠

  python3 body/ch06/render.py [--stills | --check]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(6)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)

ALL = C.fit(138.5, 36.72, 141.05, 38.0, C.BOX)
HCH = C.fit(139.02, 37.255, 139.46, 37.575, C.BOX)
TIGHT = C.fit(139.13, 37.345, 139.33, 37.475, C.BOX)
SMZ = C.fit(138.74, 36.765, 139.11, 37.035, C.BOX)
G0, G1 = C.D['gap289']
OLDW = lambda x, y: x < 139.19 and y > 37.42 or x > 139.2727 or y > 37.45 or x < 139.187
NEWW = lambda x, y: not OLDW(x, y)
KANETSU = [(138.8759, 36.8656), (138.8785, 36.8643), (138.8805, 36.8623), (138.8823, 36.8597), (138.9043, 36.8276)]


def road(im, c, w=12, new=0.0):
    """いま車で走れる 289 号。new は、2027 年に開く新しい道の濃さ。"""
    C.fine(im, c, 289, w, keep=OLDW)
    if new > 0:
        C.fine(im, c, 289, w + 2, C.WHITE, NEWW, a=new)
    return im


def cut(im, c, r=34, a=1.0):
    x0, y0 = C.pt(c, G0[::-1])
    x1, y1 = C.pt(c, G1[::-1])
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    C.Pen().line([(x - r, y - r), (x + r, y + r)], 18).line([(x - r, y + r), (x + r, y - r)], 18).put(im, C.STOP, a)


def intro(t, s):
    c = C.move(ALL, HCH, (t - at('ところが、県')) / 3.2)
    im = C.over(C.shot('echigo', c), 'hachiju', c, C.ramp(t, at('ところが、県') + 1.4, 1.2))
    C.web(im, ALL, 0.2 * (1 - C.ramp(t, at('ところが、県') - 0.4)))
    if t > at('国道289号は') - 0.2:
        road(im, c)
    a = R(t, '途切れています')
    cut(im, c, 34, a)
    d = C.side(im, 0.7)
    C.sign(im, 1490, 330, 289, 290)
    e = 1 - C.ramp(t, at('ところが、県'))
    for n, x, y, sd in (('新潟市', *C.D['ends']['289'][0], 'r'), ('いわき市', *C.D['ends']['289'][1], 'l')):
        if e > 0.01:
            C.spot(im, c, x, y, n, sd, 62, R(t, n) * e)
    if t < at('ところが、県') - 0.1:
        C.words(d, t, v, [(680, '新潟の山で', 110, C.WHITE, '新潟の山'), (840, '止められる', 124, C.STOP, '止められます')])
    else:
        C.words(d, t, v, [(680, '車の道が', 124, C.WHITE, '車の通れる'), (840, '途切れる', 150, C.STOP, '途切れています')])
    return im


def pass_(t, s):
    c = C.move(HCH, TIGHT, s / 6)
    im = C.shot('hachiju', c)
    road(im, c, 13)
    C.fine(im, c, 289, 9, C.STOP, None, True)
    d = C.side(im, 0.75)
    C.words(d, t, v, [(400, '八十里越', 160, C.STOP, '八十里越')])
    C.text(d, (C.SIDE, 520), 'はちじゅうりごえ', 72, C.WHITE, 'black', 'ls', R(t, '八十里越'), 8)
    C.words(d, t, v, [(690, '険しい山道なので', 84, C.WHITE, 'あまりに'), (830, '1里 → 10里', 120, C.WHITE, '1里を')])
    return im


def detour(t, s):
    t1 = at('それを車で')
    c = C.move(TIGHT, C.fit(138.99, 37.17, 139.42, 37.52, C.BOX), (t - t1 + 0.4) / 1.6)
    im = C.shot('hachiju', c)
    road(im, c, 12)
    p, q = C.pt(c, G0[::-1]), C.pt(c, G1[::-1])
    C.dots(im, [p, q], C.STOP, 13, C.ease(s / 1.6))
    f = C.ease((t - t1 - 0.6) / 3)
    if f > 0:
        C.stroke(im, C.cut(C.on(c, C.D['detour289']), f), C.MOVE, 14)
    for z in (p, q):
        C.marker(im, *z, C.WHITE, 14)
    d = C.side(im, 0.75)
    C.text(d, (C.SIDE, 330), 'まっすぐなら', 84, C.WHITE, 'black', 'ls', 1, 8)
    C.num(d, C.SIDE, 500, '9', 'kmほど', 170, C.STOP, R(t, '9キロほど'))
    C.text(d, (C.SIDE, 660), '車で回ると', 84, C.WHITE, 'black', 'ls', R(t, 'それを車で'), 8)
    C.num(d, C.SIDE, 840, '100', 'km余り', 170, C.MOVE, R(t, '100キロ'))
    return im


def soon(t, s):
    c = TIGHT
    im = C.shot('hachiju', c)
    road(im, c, 13, C.ease((t - at('もうすぐ')) / 1.4))
    d = C.side(im, 0.75)
    C.words(d, t, v, [(420, 'もうすぐ', 130, C.WHITE, 'もうすぐ'), (570, 'つながる', 130, C.WHITE, 'もうすぐ'), (740, '2027年の夏', 110, C.RUN, '2027年'), (850, '開通の予定', 92, C.WHITE, '開通する')])
    return im


def shimizu(im=None, stop=1.0, live=0.0, c=SMZ):
    im = C.shot('shimizu', c)
    C.fine(im, c, 291, 13)
    if stop > 0:
        C.fine(im, c, 291, 13, C.STOP, None, True, stop)
    if live > 0:
        C.fine(im, c, 291, 13, C.RUN, None, True, live, 0)
    return im


def second(t, s):
    im = shimizu()
    d = C.side(im, 0.75)
    C.sign(im, 1490, 330, 291, 290)
    C.plate(d, *C.pt(SMZ, (36.897, 138.953)), '清水峠', 68, C.WHITE, 'l', R(t, '清水峠'))
    C.words(d, t, v, [(680, 'ここも', 130, C.WHITE, None), (840, '車で通れない', 108, C.STOP, '車の通れない峠')])
    return im


def history(t, s):
    a = C.ramp(t, at('一度は完成') - 0.2)
    b = C.ramp(t, at('数年で'), 1.2)
    im = shimizu(stop=1 - a + a * b if a else 1.0, live=a * (1 - b))
    d = C.side(im, 0.8)
    row = ((300, '1885年', 'こちらは', '馬車の道が完成', '馬車の', C.RUN), (510, '数年後', '数年で', '通れなくなる', '数年で', C.STOP), (720, '1970年', '1970年', 'ふたたび国道に', 'もう一度', C.WHITE))
    for y, h, k0, w, k1, col in row:
        C.text(d, (C.SIDE, y), h, 96, C.WHITE, 'black', 'ls', R(t, k0), 8)
        C.text(d, (C.SIDE, y + 100), w, 88, col, 'black', 'ls', R(t, k1), 8)
    return im


def left(t, s):
    if t < at('清水峠の道の完成') - 0.1:
        im = shimizu(stop=0.65 + 0.35 * math.sin(s * 4))
        d = C.side(im, 0.8)
        C.words(d, t, v, [(440, '車で通れない', 104, C.WHITE, None)])
        C.num(d, C.SIDE, 700, f'{29 * C.ease((t - at("29キロ")) / 0.7):.0f}', 'kmほど', 220, C.STOP, R(t, '29キロ'))
        return im
    im = shimizu()
    f = C.ease((t - at('近くの山の下')) / 2.2)
    C.stroke(im, C.cut(C.on(SMZ, KANETSU), f), C.WHITE, 16)
    d = C.side(im, 0.8)
    C.plate(d, *C.pt(SMZ, (36.845, 138.892)), '関越トンネル', 62, C.WHITE, 'l', R(t, '関越トンネル'))
    C.words(d, t, v, [(380, 'ちょうど', 92, C.WHITE, 'ちょうど')])
    C.num(d, C.SIDE, 590, '100', '年後', 210, C.WHITE, R(t, '100年後'))
    C.words(d, t, v, [(810, '1985年', 150, C.WHITE, '1985年')])
    return im


STP = f'{C.MAPS}  |  車で通れない区間: 国土交通省（2026年6月末）'
C.chapter(6, '国道なのに、なぜ車で通れない山がある？', [
    (0, intro, C.MAPS), (at('途切れた場所は'), pass_, f'{STP}  |  名前の由来: 八十里越街道（諸説あり）'), (at('道の端から端'), detour, f'{STP}  |  距離: 計算'), (at('その国道が、もうすぐ'), soon, f'{C.MAPS}  |  国土交通省 長岡国道事務所'),
    (at('2本あとの'), second, STP), (at('こちらは、明治'), history, f'{STP}  |  観光庁 多言語解説文データベース'), (at('車の通れない場所は、いまも'), left, f'{STP}  |  新潟日報 2025年10月27日')], v)
