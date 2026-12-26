"""先に消えた安芸線と、28 年の空白

  python3 body/ch06/render.py            書き出す
  python3 body/ch06/render.py --stills   場面ごとの静止画、--check で文字の検査
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(6)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)

AKI = C.fit(133.60, 33.40, 134.06, 33.62, (70, 150, 1120, 900))
SRC = 'ごめん・なはり線の歴史（公式サイト）'


def line(t, s):
    c = C.zoom(AKI, 1 + 0.03 * C.clamp(s / 8))
    im = C.ground(c)
    C.stroke(im, C.cut(C.on(c, C.NEW_W[::-1]), C.ease(s / 3)), C.RAIL, 14)
    d = C.side(im)
    C.ends(im, c, 1, ('後免', '奈半利'), 64)
    C.words(d, t, v, [(430, 'ごめん・なはり線', 84, C.RAIL, 'ごめん・なはり線'), (620, '先に消えた', 116, C.WHITE, 'じつは'), (760, '電車がある', 116, C.OLD, 'じつは')])
    return im


def aki(t, s):
    c = C.zoom(AKI, 1.03)
    im = C.ground(c)
    gone = t > at('安芸線は、新しい') + 0.2
    if gone:
        C.stroke(im, C.on(c, C.NEW_W), (92, 88, 102), 9)
    for l in C.D['old']['aki']:
        C.stroke(im, C.on(c, l), C.OLD, 14, 1 - 0.75 * R(t, '廃止されました'))
    d = C.side(im)
    C.ends(im, c, 1, ('後免', '安芸'), 64)
    C.words(d, t, v, [(360, '安芸線', 150, C.OLD, '安芸線です'), (500, '新しい鉄道に', 88, C.WHITE, '安芸線は、新しい'), (605, '役目をゆずる', 88, C.WHITE, '安芸線は、新しい'), (890, 'で廃止', 80, C.GAP, '廃止されました')])
    C.num(d, 1190, 790, '1974', '年', 170, C.WHITE, R(t, '1974年'))
    return im


X = lambda y: 200 + 1520 * (y - 1974) / 28


def blankyears(t, s):
    """1974 年から 2002 年までの、鉄道の無い 28 年。"""
    im = C.blank()
    y = 470
    now = 1974
    for key, yr in (('その6年後', 1980), ('西側の工事も', 1981), ('列車が走ったのは', 2002)):
        now = C.lerp(now, yr, C.ease((t - at(key) + 0.1) / (2.5 if yr == 2002 else 1)))
    C.Pen().line([(X(1974), y), (X(2002), y)], 8).put(im, (70, 67, 78))
    C.Pen().line([(X(1974), y), (X(now), y)], 22).put(im, C.GAP)
    C.marker(im, X(1974), y, C.OLD, 22)
    d = C.draw(im)
    C.text(d, (X(1974), 350), '1974年', 90, C.WHITE, 'black', 'mm')
    C.text(d, (60, 570), '電車が消える', 60, C.OLD, 'black', 'lm')
    a = R(t, 'その6年後')
    C.text(d, (X(1980) + 30, 350), '1980年', 90, C.WHITE, 'black', 'mm', a)
    C.text(d, (X(1980) + 30, 250), '国鉄を立て直す法律', 60, C.WHITE, 'black', 'mm', a)
    b = R(t, '西側の工事も')
    C.text(d, (X(1981) - 40, 570), '1981年 工事が止まる', 60, C.GAP, 'black', 'lm', b)
    e = R(t, '2002年の7月')
    if e > 0:
        C.marker(im, X(2002), y, C.RAIL, 22, e)
    C.text(d, (X(2002), 350), '2002年', 90, C.WHITE, 'black', 'mm', e)
    C.text(d, (1860, 570), '新しい鉄道', 60, C.RAIL, 'black', 'rm', e)
    k = R(t, 'この時にできて') * (1 - R(t, '列車が走ったのは'))
    if k > 0.01:
        d.rounded_rectangle((200, 690, 1300, 780), 10, fill=C.rgba((70, 67, 78), k))
        d.rounded_rectangle((200, 690, 200 + 1100 * 0.44 * C.ease((t - at('この時にできて')) / 1.5), 780), 10, fill=C.rgba(C.RAIL, k))
        C.num(d, 1360, 790, '44', '%だけ', 150, C.RAIL, k)
        C.text(d, (200, 860), 'できていた線路', 64, C.WHITE, 'black', 'lm', k)
    C.num(d, 960, 850, '28', '年', 260, C.GAP, R(t, '28年が'), 'm')
    return im


def over(t, s):
    c = C.zoom(C.fit(133.62, 33.44, 133.93, 33.62, (70, 150, 1120, 900)), 1 + 0.02 * C.clamp(s / 8))
    im = C.ground(c)
    for l in C.D['old']['aki']:
        C.stroke(im, C.on(c, l), C.OLD, 34, 0.95, 0)
    C.stroke(im, C.on(c, C.L['後免安芸']), C.RAIL, 9, R(t, '後免から安芸'))
    d = C.side(im)
    C.ends(im, c, 1, ('後免', '安芸'), 64)
    C.words(d, t, v, [(400, 'いまの線路の', 100, C.RAIL, None), (520, '大半が', 100, C.RAIL, 'その大半'), (700, '安芸線の跡', 124, C.OLD, '消えた安芸線')])
    return im


C.chapter(6, '安芸のまちから、なぜ28年間も線路が消えた？', [
    (0, line, C.MAPS), (at('後免と安芸の間'), aki, f'{C.MAPS}  |  {SRC}'), (at('ところが、その6'), blankyears, f'{SRC}  |  44%: 国会会議録 1986年3月7日'),
    (at('後免から安芸までの'), over, C.MAPS + '  |  乗りものニュース 2019年6月15日')], v)
