"""人口: 日の出の線が日本を渡り、迎えた人の割合が増えていく。6 時 50 分の 1 分間と、7 時の半分。

  python3 body/ch04/render.py            body/ch04/candidates/ch04.mp4 を書き出す
  python3 body/ch04/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch04.jpg)
"""
import sys
from pathlib import Path

from PIL import Image  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

import numpy as np  # noqa: E402

v = C.chapter_voice(4)
m_ = C.mesh()
o = np.argsort(m_['rise'])
RISE, CUM = m_['rise'][o], np.cumsum(m_['pop'][o], dtype='f8') / m_['pop'].sum(dtype='f8')
share = lambda m: float(np.interp(m, RISE, CUM)) if m >= RISE[0] else 0.0
t_kanto = v.at('6時50分からの')
t_tokyo = v.at('東京都の人口よりも')
t_seven = v.at('そして、7時')
t_city = v.at('日の出の線は、名古屋')
t_naha = v.at('ここにも、順番')
t_yona = v.at('最後に日の出を')
jp = C.SunMap(34.6, 138.6, 40, 1180, 520, people=True)
kanto = C.SunMap(35.72, 139.75, 640, 1180, 520, people=True)
west = C.SunMap(34.6, 134.6, 100, 1150, 520, people=True)
south = C.SunMap(29.4, 128.0, 62, 1200, 520, people=True)


def path(ks, t):
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b:
            return C.lerp(x, y, C.ease((t - a) / (b - a)))
    return ks[-1][1]


def side(d, m, pct=True):
    """左に時計と、迎えた人の割合。凡例を兼ねる。"""
    C.text(d, (80, 180), C.hm(m), 170, kind='black', stroke=6)
    if pct:
        p = share(m)
        C.text(d, (84, 420), '初日の出を迎えた人', 46, C.SOFT, stroke=5)
        C.text(d, (80, 480), f'{p * 100:.0f}%' if p >= 0.01 or p == 0 else f'{p * 100:.2f}%', 150, C.SUN, 'black', stroke=6)
        d.rounded_rectangle((84, 690, 584, 726), 18, fill=C.PANEL)
        if p > 0.002:
            d.rounded_rectangle((84, 690, 84 + max(36, 500 * p), 726), 18, fill=C.SUN)
        d.line((334, 680, 334, 736), fill=C.WHITE, width=5)
        C.text(d, (334, 762), '半分', 36, anchor='mm', stroke=4)


def japan(t, s):
    ks = [(0, 318), (v.at('5時27分') - 0.5, 318), (v.at('5時27分') + 1.0, 327.8), (v.at('6時46分') - 3.2, 327.8), (v.at('6時46分') + 0.8, 406.2), (v.at('ところが、ここから'), 406.2), (t_kanto, 409.4), (1e9, 409.4)]
    m = path(ks, t)
    im = jp.frame(m)
    C.shade(im, (0, 130, 620, 800), 0.75)
    d = C.draw(im)
    if t < v.at('5時27分') - 0.4:
        C.text(d, (80, 200), '1 km 四方の区画', 60, kind='serif', a=C.ramp(t, v.at('区画について')))
        C.text(d, (80, 280), '約17万8千か所', 76, kind='black', a=C.ramp(t, v.at('およそ17万')))
        a = C.ramp(t, v.at('地図の光の点'))
        d.ellipse((92, 470, 122, 500), fill=C.rgba(C.WHITE, a))
        C.text(d, (150, 485), '人が住む場所（まだ夜）', 44, anchor='lm', a=a)
        a = C.ramp(t, v.at('日の出を迎えた点は'))
        d.ellipse((92, 550, 122, 580), fill=C.rgba(C.SUN, a))
        C.text(d, (150, 565), '日の出を迎えた', 44, anchor='lm', a=a)
    else:
        side(d, m)
    for n, la, lo, tt, e, sd in (('南鳥島', 24.2867, 153.9806, v.at('南鳥島に日が'), v.at('6時46分'), 'u'), ('犬吠埼', 35.7076, 140.8689, v.at('犬吠埼に届き'), 1e9, 'r')):
        x, y = jp.xy(la, lo)
        C.pin(d, float(x), float(y), n, '', sd, C.ramp(t, tt) * (1 - C.ramp(t, e)), C.SUN)
    return im


def minute(t, s):
    """6 時 50 分台の 1 分間を、関東に寄って見る。"""
    u = C.clamp((t - v.at('6時50分からの') - 0.5) / (t_tokyo - t_kanto - 1.8))
    m = 410 + u
    im = kanto.frame(m)
    C.shade(im, (0, 130, 760, 860), 0.86)
    d = C.draw(im)
    x, y = kanto.xy(35.6581, 139.7414)
    C.pin(d, float(x), float(y), '東京', '', 'r', C.ramp(t, v.at('東京の中心')), C.WHITE, 44)
    sec = min(59, int(u * 60))
    C.text(d, (80, 180), '6:50', 170, kind='black')
    C.text(d, (560, 312), f'{sec:02d}秒', 60, kind='black', anchor='ls')
    n = (share(m) - share(410)) * 126146099
    C.text(d, (84, 430), 'この1分間に迎えた人', 46, C.SOFT)
    C.text(d, (80, 500), f'{n / 1e4:,.0f}万人', 128, C.SUN, 'black')
    return im


def tokyo(t, s):
    """1 分間に迎える人と、東京都の人口を、同じ物差しの棒で比べる。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    k = 1450 / 1700
    for y, n, val, c, tt in ((330, '6時50分からの1分間に初日の出を迎える人', 1622, C.SUN, 0.1), (620, '東京都の人口（2020年）', 1405, C.SOFT, 0.5)):
        u = C.ease((s - tt) / 0.9)
        C.text(d, (110, y - 50), n, 50, anchor='lm')
        d.rounded_rectangle((110, y, 110 + max(20, val * k * u), y + 130), 12, fill=C.rgba(c))
        C.text(d, (150, y + 65), f'{val * u:,.0f}万人', 84, C.BG, 'black', 'lm', C.ramp(s, tt + 0.5))
    return im


def seven(t, s):
    m = C.lerp(411, 420, C.ease(s / (v.at('日本人の半分が、初日') - t_seven)))
    im = jp.frame(m)
    C.shade(im, (0, 130, 760, 860), 0.8)
    d = C.draw(im)
    C.text(d, (80, 180), C.hm(m), 230, kind='black', stroke=6)
    C.text(d, (84, 490), '日本人の半分が', 72, kind='serif', a=C.ramp(t, v.at('日本人の半分が、初日')))
    C.text(d, (84, 590), '迎え終わった', 88, C.SUN, 'serif', a=C.ramp(t, v.at('迎え終わりました')))
    return im


def cities(t, s):
    cs = [('名古屋', 35.18, 136.91, 421, '名古屋に7時', 'u'), ('大阪', 34.69, 135.50, 425, '大阪に7時', 'd'), ('広島', 34.39, 132.46, 436, '広島に7時', 'u'), ('福岡', 33.59, 130.40, 443, '福岡に7時', 'd')]
    ks = [(t_city, 420.2)] + [(v.at(k) + 0.9, float(C.sunrise(la, lo)) + 0.15) for _, la, lo, _, k, _ in cs] + [(1e9, 443.3)]
    m = path(ks, t)
    im = west.frame(m)
    C.shade(im, (0, 130, 560, 800), 0.75)
    d = C.draw(im)
    side(d, m)
    for n, la, lo, r, k, sd in cs:
        x, y = west.xy(la, lo)
        C.pin(d, float(x), float(y), n, C.hm(r), sd, C.ramp(t, v.at(k) + 0.6), C.SUN, 40)
    return im


FUKU, NAHA, YONA = (33.59, 130.40), (26.2124, 127.6809), (24.4494, 122.934)


def naha(t, s):
    """那覇は福岡より西なのに、斜めの線が先に触れる。"""
    m = path([(t_naha, 430), (v.at('7時17分で') + 0.8, 436.9), (v.at('6分早い') + 0.5, 443.3), (1e9, 443.3)], t)
    im = south.frame(m)
    C.shade(im, (0, 130, 560, 500), 0.6)
    d = C.draw(im)
    C.text(d, (80, 180), C.hm(m), 170, kind='black', stroke=6)
    for p, n, r, tt in ((NAHA, '那覇', '7:17', 436.57), (FUKU, '福岡', '7:23', 443.0)):
        x, y = south.xy(*p)
        C.pin(d, float(x), float(y), n, r if m >= tt - 0.1 else '', 'l', C.ramp(t, v.at('那覇は福岡より')), C.SUN if m >= tt - 0.1 else C.WHITE, 44, 12)
    C.text(d, (84, 440), '6分早い', 100, C.SUN, 'serif', a=C.ramp(t, v.at('6分早い')), stroke=6)
    return im


def yona(t, s):
    m = path([(t_yona, 443.3), (v.at('7時32分') + 0.4, 452.0), (1e9, 452.0)], t)
    im = south.frame(m)
    C.shade(im, (0, 130, 700, 860), 0.7)
    d = C.draw(im)
    x, y = south.xy(*YONA)
    C.pin(d, float(x), float(y), '与那国島', '7:32' if m >= 451.8 else '日本のいちばん西', 'u', C.ramp(t, v.at('日本のいちばん西')), C.SUN if m >= 451.8 else C.WHITE, 44, 12)
    C.text(d, (80, 180), C.hm(m), 170, kind='black', stroke=6)
    a = C.ramp(t, v.at('南鳥島の朝から'))
    C.text(d, (84, 460), '南鳥島の朝から', 60, kind='serif', a=a, stroke=5)
    C.text(d, (84, 550), '2時間あまり', 96, C.SUN, 'serif', a=a, stroke=5)
    return im


L = f'{C.CREDIT_CALC}  |  {C.CREDIT_POP}  |  {C.CREDIT_COAST}'
LN = f'{C.CREDIT_NAO}  |  {L}'
C.chapter(4, '日本人の半分が迎えるのは、何時何分？', [
    (0, japan, L), (t_kanto, minute, L), (t_tokyo, tokyo, f'{C.CREDIT_CALC}  |  人口: 令和2年国勢調査（総務省統計局）'), (t_seven, seven, L), (t_city, cities, LN), (t_naha, naha, LN), (t_yona, yona, LN)], v)
