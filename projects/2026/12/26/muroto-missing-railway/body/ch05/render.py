"""奈半利にあった魚梁瀬森林鉄道

  python3 body/ch05/render.py            書き出す
  python3 body/ch05/render.py --stills   場面ごとの静止画、--check で文字の検査
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(5)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)

YANASE = (33.600, 134.105)


def arrive(t, s):
    c = C.cam(33.4245, 134.0165, C._layers()['nahari']['k'] * (0.95 + 0.02 * s), 600, 500)
    im = C.shot('nahari', c)
    q = C.on(c, C.WEST)
    C.stroke(im, q, C.RAIL, 14)
    x, y = C.pt(c, C.station('奈半利'))
    C.marker(im, x, y, C.WHITE, 16)
    d = C.side(im)
    C.plate(d, x, y, '奈半利駅', 64, side='r')
    C.words(d, t, v, [(480, '奈半利', 170, C.WHITE, None), (640, '線路の終わり', 100, C.RAIL, '西から来た')])
    return im


def forest(t, s):
    c = C.zoom(C.fit(133.92, 33.38, 134.26, 33.66, (70, 150, 1120, 900)), 1 + 0.02 * C.clamp(s / 10))
    im = C.ground(c)
    C.stroke(im, C.on(c, C.WEST), C.RAIL, 12)
    a, b = C.pt(c, YANASE), C.pt(c, C.station('奈半利'))
    f = R(t, '山で切った', 0)
    if f > 0:
        g = C.ease((t - at('山で切った')) / 3)
        p = (C.lerp(a[0], b[0], g), C.lerp(a[1], b[1], g))
        C.Pen().line([a, p], 26).put(im, C.OLD)
        if g > 0.97:
            u = math.atan2(b[1] - a[1], b[0] - a[0])
            C.Pen().poly([(b[0] + 6 * math.cos(u), b[1] + 6 * math.sin(u))] + [(b[0] - 70 * math.cos(u + w), b[1] - 70 * math.sin(u + w)) for w in (0.5, -0.5)]).put(im, C.OLD)
    d = C.side(im)
    C.plate(d, *a, '魚梁瀬', 64, C.OLD, 'u', f)
    C.plate(d, *b, '奈半利', 64, side='d')
    C.words(d, t, v, [(400, '別の鉄道？', 116, C.WHITE, '別の鉄道'), (570, '杉を海まで運ぶ', 92, C.WHITE, '山で切った'), (720, '魚梁瀬森林鉄道', 96, C.OLD, '魚梁瀬森林'), (850, '矢印はおよその向き', 60, C.SOFT, '魚梁瀬森林')])
    return im


def laps(t, s):
    """山手線の輪を 7 周と少し。"""
    im = C.blank()
    n = 250 / 34.5 * C.ease((t - at('枝分かれ') - 0.5) / 7)
    q = C.D['yamanote'] + [C.D['yamanote'][0]]
    for i in range(8):
        k = C.clamp(n - i)
        x, y = 170 + 250 * (i % 4), 340 + 350 * (i // 4)
        C.glyph(im, None, x, y, 24, (70, 67, 78), 8, 1, fill=0, pts=q)
        if k > 0:
            C.glyph(im, None, x, y, 24, C.OLD, 13, k, fill=0, pts=q)
    d = C.draw(im)
    C.num(d, 1190, 450, '約250', 'km', 190, C.OLD, R(t, 'およそ250'))
    C.words(d, t, v, [(630, '山手線の', 96, C.WHITE, '山手線の'), (770, '7周分を超える', 100, C.WHITE, '7周分')])
    return im


def dam(t, s):
    c = C.cam(33.590, 134.108, C._layers()['yanase']['k'] * (0.92 + 0.012 * s), 620, 540)
    im = C.shot('yanase', c)
    d = C.side(im)
    C.words(d, t, v, [(400, '山にダム', 124, C.WHITE, None), (800, '森林鉄道が消える', 84, C.OLD, '森林鉄道は、1963')])
    C.num(d, 1190, 640, '1963', '年', 190, C.WHITE, R(t, '1963年'))
    return im


def gap39(t, s):
    im = C.blank()
    x0, x1, y = 260, 1660, 500
    f = C.ease((s - 0.3) / 3)
    C.Pen().line([(x0, y), (C.lerp(x0, x1, f), y)], 20).put(im, C.GAP)
    C.marker(im, x0, y, C.OLD, 22)
    if f > 0.98:
        C.marker(im, x1, y, C.RAIL, 22)
    d = C.draw(im)
    C.text(d, (x0, 370), '1963年', 110, C.WHITE, 'black', 'mm')
    C.text(d, (x0, 610), '森林鉄道', 72, C.OLD, 'black', 'mm')
    b = C.ramp(f, 0.95, 0.05)
    C.text(d, (x1, 370), '2002年', 110, C.WHITE, 'black', 'mm', b)
    C.text(d, (x1, 610), '次の鉄道', 72, C.RAIL, 'black', 'mm', b)
    C.num(d, 960, 740, '39', '年', 230, C.GAP, C.ramp(s, 1.5), 'm')
    C.text(d, (960, 850), 'なぜ、そんなに待った？', 88, C.WHITE, 'black', 'mm', R(t, 'なぜ、そんなに'))
    return im


S2 = 'GetNavi web 2022年6月27日'
C.chapter(5, '線路の終わりの奈半利に、昔、別の鉄道があったのはなぜ？', [
    (0, arrive, C.PHOTO), (at('ところが、奈半利'), forest, f'{C.MAPS}  |  {S2}'), (at('枝分かれ'), laps, f'{S2}  |  山手線の輪は34.5km'), (at('山にダム'), dam, f'空中写真: 国土地理院（加工）  |  {S2}'),
    (at('奈半利に次の'), gap39, f'{S2}  |  土佐くろしお鉄道')], v)
