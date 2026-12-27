"""国道58号と海の上の国道

  python3 body/ch04/render.py [--stills | --check]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(4)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)


ISL = C.fit(127.0, 25.95, 131.5, 31.85, C.BOX)
SEAS = (16, 42, 57, 58, 197, 224, 260, 269, 279, 280, 317, 324, 338, 350, 357, 382, 384, 389, 390, 436, 437, 485, 487, 499)  # 道路統計年報 2025 表26 で、海上区間がある国道
PART = (lambda x, y: y > 31, lambda x, y: 30 < y < 31, lambda x, y: 27.5 < y < 29, lambda x, y: y < 27.5)


def isles(t, s, n=None):
    im = C.shot('nansei', ISL)
    k = [-9, at('続きは、種子島'), at('その次') - 2.2, at('その次')]
    for i, l in enumerate(sorted(C.sea_lines(58), key=lambda l: -max(p[1] for p in l))):
        l = l if l[0][1] > l[-1][1] else l[::-1]
        C.dots(im, C.on(ISL, l), C.SEA, 11, C.ease((t - k[i + 1] + 0.6) / 1.1))
    for i, p in enumerate(PART):
        if t > k[i] - 0.1:
            C.fine(im, ISL, 58, 13, keep=p)
    for i, (n, x, y, sd) in enumerate((('鹿児島', 130.56, 31.59, 'l'), ('種子島', 130.95, 30.55, 'l'), ('奄美大島', 129.45, 28.35, 'l'), ('沖縄本島', 128.0, 26.65, 'r'))):
        a = C.ramp(t, k[i] - 0.1)
        C.plate(C.draw(im), *C.pt(ISL, (y, x)), n, 62, C.WHITE, sd, a, gap=34)
    return im


def start(t, s):
    im = isles(t, s)
    d = C.side(im, 0.6)
    C.sign(im, 1490, 360, 58, 320)
    C.words(d, t, v, [(700, '鹿児島市から', 100, C.WHITE, '鹿児島市から'), (840, '那覇市へ', 120, C.RUN, '那覇市へ')])
    return im


def bridge(t, s):
    im = isles(t, s)
    d = C.side(im, 0.6)
    C.words(d, t, v, [(420, '橋はない', 130, C.WHITE, '橋はありません'), (640, 'それでも', 90, C.WHITE, 'それでも'), (800, '1本の国道', 128, C.RUN, '1本の国道です')])
    return im


def length(t, s):
    im = C.blank()
    d = C.draw(im)
    f = C.ease((t - at('およそ880')) / 1.2)
    C.text(d, (120, 290), '国道58号の長さ', 84, C.WHITE, 'black', 'ls')
    C.num(d, 1100, 290, f'{880 * f:.0f}', 'km', 150, C.WHITE)
    x0, x1, y = 120, 1800, 380
    g = C.ease((t - at('その7割')) / 0.8)
    d.rounded_rectangle((x0, y, x0 + (x1 - x0) * f, y + 180), 14, fill=C.rgba(C.RUN))
    if g > 0:
        d.rounded_rectangle((x0 + (x1 - x0) * (1 - 0.691 * g), y, x1, y + 180), 14, fill=C.rgba(C.SEA))
        C.text(d, (1220, y + 90), '海の上 7割', 104, C.BG, 'black', 'mm', g)
        C.text(d, (380, y + 90), '陸', 104, C.BG, 'black', 'mm', g)
    C.text(d, (960, 770), '海も数えると、日本一長い国道', 104, C.WHITE, 'black', 'ms', R(t, '日本でいちばん長い'))
    C.text(d, (960, 880), '陸の道だけなら、一番は4号', 72, C.SOFT, 'black', 'ms', C.ramp(t, at('日本でいちばん長い') + 1.2))
    return im


def rule(t, s):
    im = C.blank()
    if t < at('国土交通省の説明') - 0.1:
        d = C.draw(im)
        C.text(d, (960, 400), '道路がないのに', 150, C.SEA, 'black', 'mm')
        C.text(d, (960, 640), 'なぜ国道？', 210, C.WHITE, 'black', 'mm', R(t, 'なぜ国道'))
        return im
    y = 470
    f = C.ease((t - at('船などで') - 0.1) / 1.6)
    C.stroke(im, [(120, y), (620, y)], C.RUN, 34)
    C.stroke(im, [(1300, y), (1800, y)], C.RUN, 34)
    C.dots(im, [(660, y), (1260, y)], C.SEA, 20, f, 1, 44, 34)
    x = C.lerp(660, 1260, 0.5 + 0.5 * math.sin(s * 0.9 - 1.5))
    if f > 0:
        C.Pen().poly([(x - 90, y - 60), (x + 90, y - 60), (x + 60, y - 10), (x - 60, y - 10)]).poly([(x - 40, y - 108), (x + 40, y - 108), (x + 40, y - 64), (x - 40, y - 64)]).put(im, C.WHITE)
    d = C.draw(im)
    for n, x, c in (('道', 370, C.RUN), ('船', 960, C.SEA), ('道', 1550, C.RUN)):
        C.text(d, (x, 235), n, 130, c, 'black', 'mm', 1 if n == '道' else f)
    C.text(d, (960, 770), '1本の流れなら、国道', 140, C.WHITE, 'black', 'mm', R(t, '1本の交通'))
    return im


def many(t, s):
    c = C.JP
    im = C.japan(a=0.15)
    C.bundle(im, c, SEAS[:int(C.clamp(s / 3) * 24)], 7, C.SEA)
    d = C.side(im, 0.5)
    C.words(d, t, v, [(480, '海の上を通る国道', 80, C.WHITE, None)])
    C.num(d, C.SIDE, 740, str(int(C.clamp(s / 3) * 24)), '本', 260, C.SEA)
    return im


def next_(t, s):
    if t < at('次は101号') - 0.1:
        im = C.blank()
        d = C.grid(im, 1, 330, C.ramp(s, 1.6), only=range(59, 101))
        C.text(d, (960, 270), '59号〜100号は、ない', 110, C.WHITE, 'black', 'ms', R(t, '59号から'))
        return im
    im = C.japan()
    C.leg(im, C.JP, 58, C.ease((t - at('始まりは、青森')) / 2.6), 12)
    p = C.leg_pts(58)
    C.spot(im, C.JP, *p[0], '那覇', 'r', 72)
    C.spot(im, C.JP, *p[-1], '青森', 'l', 72, R(t, '始まりは、青森'))
    d = C.side(im, 0.5)
    C.sign(im, 1490, 360, 101, 320)
    C.num(d, C.SIDE, 780, f'{2600 * C.ease((t - at("また2600")) / 0.9):,.0f}', 'km', 185, C.MOVE, R(t, 'また2600'))
    return im


C.chapter(4, '国道58号は、なぜ海の上を通る？', [
    (0, start, C.MAPS), (at('島と島の間に'), bridge, C.SEAC), (at('長さは'), length, '長さ: 道路統計年報2025（国土交通省）'), (at('道路がないのに'), rule, '国土交通省 北海道開発局「道路の雑学」'),
    (at('海の上を通る国道は'), many, f'{C.MAPS}  |  道路統計年報2025（国土交通省）から数えた'), (at('58号を走り終える'), next_, C.CALC)], v)
