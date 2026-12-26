"""予算の付き方。遠ざかるゴール

  python3 body/ch03/render.py            書き出す
  python3 body/ch03/render.py --stills   場面ごとの静止画、--check で文字の検査
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(3)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)

SRC = '国会会議録 1967年7月18日、1974年3月7日、1978年6月14日'


def grid(t, s):
    """1 マス 1 億円。153 マスのうち、その年に付いた分だけを塗る。"""
    im = C.blank()
    d = C.draw(im)
    if t < at('1967年') - 0.15:
        C.text(d, (960, 330), '真ん中まで届かなかった理由', 96, C.WHITE, 'black', 'mm')
        C.text(d, (960, 580), 'お金の付き方', 200, C.RAIL, 'black', 'mm', R(t, 'お金の'))
        return im
    n = int(153 * C.ease((t - at('1967年') + 0.2) / 2.5))
    b = C.ease((t - at('その年に')) / 1.2)
    for i in range(n):
        x, y = 90 + 60 * (i % 17), 210 + 74 * (i // 17)
        d.rectangle((x, y, x + 50, y + 62), fill=C.rgba((74, 71, 82)))
        w = C.clamp(5.9 * b - i)
        if w > 0:
            d.rectangle((x, y, x + 50 * w, y + 62), fill=C.rgba(C.RAIL))
    C.words(d, t, v, [(270, '1967年', 90, C.WHITE, '1967年'), (385, '全部の工事費', 64, C.WHITE, '工事費は'), (660, 'その年の予算', 64, C.RAIL, 'その年に')])
    C.num(d, 1190, 560, '153', '億円', 180, C.WHITE, R(t, '153億'))
    C.num(d, 1190, 840, '5.9', '億円', 180, C.RAIL, R(t, '5億9'))
    return im


def thirty(t, s):
    im = C.blank()
    d = C.draw(im)
    C.text(d, (960, 270), 'このままでは、完成まで', 92, C.WHITE, 'black', 'mm')
    C.num(d, 960, 620, C.count(s / 2.5, 30, 0), '年', 380, C.GAP, 1, 'm')
    C.text(d, (960, 800), '高知の議員の訴え', 80, C.WHITE, 'black', 'mm', C.ramp(s, 0.4))
    return im


def swell(t, s):
    im = C.blank()
    d = C.draw(im)
    u = 0.25 + (t - at('7年後')) / 6 if t > at('7年後') - 0.5 else min(0.25, s / 8)
    C.bars(d, [('1967年の工事費', 153, C.WHITE, 0), ('1974年の工事費', 380, C.GAP, 0.3)], u, wmax=1180, y0=330, h=150, gap=280, unit='億円', nd=0, size=130)
    C.text(d, (960, 850), 'ゴールが遠ざかる', 96, C.WHITE, 'black', 'mm', R(t, '造るより'))
    return im


def share(t, s):
    """38 本の線路が、少しずつしか伸びない。"""
    im = C.blank()
    f = C.ease((s - 0.5) / 5)
    a, b = C.Pen(), C.Pen()
    for i in range(38):
        x, y = 90 + 540 * (i // 19), 160 + 40 * (i % 19)
        a.line([(x, y), (x + 480, y)], 8)
        b.line([(x, y), (x + 480 * (0.06 + 0.10 * ((i * 7) % 5) / 4) * (0.2 + 0.8 * f), y)], 16)
    a.put(im, (70, 67, 78))
    b.put(im, C.RAIL)
    d = C.draw(im)
    C.words(d, t, v, [(270, '1978年', 90, C.WHITE, None)])
    C.num(d, 1190, 450, '約38', '路線', 150, C.WHITE, R(t, 'およそ38'))
    C.words(d, t, v, [(600, '1年に、全部で', 72, C.WHITE, '1年に350')])
    C.num(d, 1190, 760, '350', '億円', 170, C.RAIL, R(t, '1年に350'))
    return im


def sixty(t, s):
    im = C.blank()
    d = C.draw(im)
    late = t > at('その2年後') - 0.15
    if not late:
        C.text(d, (960, 290), '完成は', 100, C.WHITE, 'black', 'mm')
        C.text(d, (960, 510), '50年も60年も先', 200, C.GAP, 'black', 'mm', R(t, '50年も'))
        C.text(d, (960, 720), '別の議員の嘆き', 80, C.WHITE, 'black', 'mm', R(t, 'と嘆く'))
    else:
        C.num(d, 960, 470, '1980', '年', 260, C.WHITE, 1, 'm')
        C.text(d, (960, 700), '工事が止まる', 170, C.GAP, 'black', 'mm', R(t, '工事が止まります'))
    return im


C.chapter(3, '完成まで、なぜ「あと30年」と言われた？', [
    (0, grid, SRC + '  |  1マスが1億円'), (at('高知の議員'), thirty, SRC), (at('ところが、待って'), swell, SRC), (at('1978年には'), share, SRC + '  |  線の長さは模式図'),
    (at('完成は50年'), sixty, SRC)], v)
