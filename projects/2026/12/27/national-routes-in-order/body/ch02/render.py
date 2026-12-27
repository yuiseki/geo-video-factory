"""全部走ると地球を何周するか

  python3 body/ch02/render.py [--stills | --check]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(2)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)


NORTH = C.fit(138.0, 35.4, 144.6, 43.9, C.BOX)


def cells(t, s):
    im = C.blank()
    m = R(t, '59号から')
    d = C.grid(im, s / 2.4, 330, m)
    if t < at('59号から') - 0.1:
        C.text(d, (960, 270), '507号まで', 90, C.WHITE, 'black', 'rs', 1)
        C.num(d, 1010, 270, '459', '本', 130, C.RUN, R(t, '459本'))
    else:
        C.text(d, (900, 270), '使われていない番号', 80, C.WHITE, 'black', 'rs')
        C.num(d, 950, 270, '48', '個', 130, C.STOP, R(t, '48の番号'))
    return im


def how(t, s):
    c = NORTH
    im = C.shot('nation', c, 0.9)
    C.web(im, c, 0.25)
    C.route(im, c, 4, C.ease(s / 2.2), 13)
    C.leg(im, c, 4, C.ease((s - 2.3) / 1.6), 13)
    C.route(im, c, 5, C.ease((s - 4.0) / 1.8), 13)
    d = C.side(im, 0.6)
    C.sign(im, 1290, 310, 4, 170)
    C.text(d, (1410, 340), 'を走る', 90, C.RUN, 'black', 'ls', 1, 8)
    C.text(d, (C.SIDE, 560), '次の始まりへ移動', 80, C.MOVE, 'black', 'ls', R(t, '次の国道の始まり'), 8)
    a = C.ramp(s, 3.9)
    C.sign(im, 1290, 750, 5, 170, a)
    C.text(d, (1410, 780), 'を走る', 90, C.RUN, 'black', 'ls', a, 8)
    return im


def total(t, s):
    im = C.blank()
    d = C.draw(im)
    a, b = at('合わせておよそ'), at('およそ9万9')
    if t < a - 0.1:
        C.text(d, (960, 420), '国道 459本の長さは', 130, C.WHITE, 'black', 'mm')
        C.text(d, (960, 640), '合わせて何km？', 180, C.RUN, 'black', 'mm', C.ramp(s, 0.6))
        return im
    C.bars(d, [('国道を走る', 6.7, C.RUN, a / 4), ('次の国道へ移動する', 9.9, C.MOVE, b / 4)], t / 4, 120, 330, 1150, 9.9, 130, 290, '万km', 1, 1, 130)
    C.text(d, (120, 860), '移動のほうが、長い', 100, C.MOVE, 'black', 'ls', R(t, '国道へ行く距離'))
    return im


def earth(t, s):
    im = C.blank()
    n = 4 * C.ease((t - at('地球を') + 0.2) / 2.2)
    C.globes(im, n, 500, 165)
    d = C.draw(im)
    C.text(d, (900, 270), '合計 およそ', 84, C.WHITE, 'black', 'rs')
    C.num(d, 930, 270, '16.5', '万km', 130, C.WHITE)
    if t < at('1日に8時間') - 0.1:
        C.text(d, (960, 830), '地球 およそ4周', 120, C.MOVE, 'black', 'ms', R(t, 'およそ4周'))
    else:
        C.text(d, (960, 830), '1日8時間で、390日ほど', 110, C.WHITE, 'black', 'ms')
    return im


def back(t, s):
    c = C.MAIN
    im = C.shot('nation', c, 0.9)
    C.web(im, c, 0.22)
    t1 = at('しかし、3号')
    for i, r in enumerate((1, 2, 3)):
        C.route(im, c, r, C.ease((s - i * 1.1) / 1.2), 13)
    d = C.side(im, 0.6)
    if t < t1 - 0.1:
        for i, r in enumerate((1, 2, 3)):
            C.sign(im, 1290 + i * 210, 400, r, 180, C.ramp(s, i * 1.1))
        C.words(d, t, v, [(660, '移動は', 96, C.WHITE, '移動がまったく')])
        C.num(d, C.SIDE, 840, '0', 'km', 190, C.MOVE, R(t, '移動がまったく'))
        return im
    C.leg(im, c, 3, C.ease((t - at('鹿児島から') - 0.2) / 3), 13)
    C.spot(im, c, 130.55, 31.59, '鹿児島', 'r', 66)
    C.spot(im, c, 139.77, 35.68, '東京', 'r', 66, R(t, '4号が始まる'))
    if t < at('番号順の旅は、早くも') - 0.1:
        C.words(d, t, v, [(480, '東京へ戻る', 110, C.WHITE, '東京へ戻る')])
        C.num(d, C.SIDE, 720, f'{1350 * C.ease((t - at("およそ1350")) / 0.9):,.0f}', 'km', 185, C.MOVE, R(t, 'およそ1350'))
    else:
        C.sign(im, 1330, 380, 4, 260)
        C.words(d, t, v, [(650, '4本目で', 120, C.WHITE, None), (800, 'つまずく', 120, C.MOVE, 'つまずき')])
    return im


def visit(t, s):
    im = C.blank()
    for i, r in enumerate((16, 58, 174, 289, 339, 390)):
        C.sign(im, 480 + i % 3 * 480, 275 + i // 3 * 275, r, 250, C.ramp(s, 0.2 + i * 0.35))
    d = C.draw(im)
    C.text(d, (960, 850), '変わった国道を訪ねる', 100, C.WHITE, 'black', 'ms', R(t, '変わった国道'))
    return im


C.chapter(2, '番号順に全部走ると、地球を何周する？', [
    (0, cells, C.RULE), (at('1本を走り終えたら'), how, C.CALC), (at('計算すると'), total, '国道の長さ: 道路統計年報2025（国土交通省）  |  移動: いちばん早く着く道での計算（© OpenStreetMap contributors）'),
    (at('合計は'), earth, '国道の長さ: 道路統計年報2025（国土交通省）  |  移動: 計算  |  390日は、仮の速さで1日8時間進む場合'), (at('1号から3号'), back, C.CALC), (at('ここからは'), visit, C.RULE)], v)
