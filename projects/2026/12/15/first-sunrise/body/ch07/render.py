"""冬至のあとも朝が遅くなる: 東京の日の出と南中と日の入りを、日ごとの線で描く。

  python3 body/ch07/render.py            body/ch07/candidates/ch07.mp4 を書き出す
  python3 body/ch07/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch07.jpg)
"""
import math  # noqa: F401
import sys
from pathlib import Path

from PIL import Image, ImageDraw  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

import datetime as D  # noqa: E402

v = C.chapter_voice(7)
t_g = v.at('東京の日の出は、2026年')
t_noon = v.at('理由は、太陽が真南')
t_bar = v.at('1日の真ん中が')
LAT, LON = 35.6581, 139.7414
D0 = D.date(2026, 12, 10)
DAYS = [D0 + D.timedelta(k) for k in range(48)]
RISE = [float(C.sunrise(LAT, LON, date=(q.year, q.month, q.day))) for q in DAYS]
X = lambda k: C.lerp(330, 1800, k / (len(DAYS) - 1))
Y = lambda m: C.lerp(270, 800, (412.5 - m) / 14)   # 上ほど遅い
IX = lambda y, m, d: (D.date(y, m, d) - D0).days


def ask(t, s):
    """昼の長さの帯が縮み、冬至でいちばん短くなる。"""
    if t < v.at('1年でいちばん'):
        im = C.sea(C.lerp(-1.6, 0.6, C.ease(s / v.at('1年でいちばん'))), r=140, hz=0.68)
        C.text(C.draw(im), (W / 2, 300), '元日の朝の、もう1つの異変', 104, kind='serif', anchor='mm', stroke=5)
        return im
    im = C.backdrop().copy()
    d = C.draw(im)
    a = C.ramp(t, v.at('1年でいちばん'))
    for i, (mo, n) in enumerate(((9, '9月'), (10, '10月'), (11, '11月'), (12, '冬至'))):
        aa = C.ramp(t, v.at('1年でいちばん') + i * 0.3)
        date = (2026, mo, 22)
        r = float(C.sunrise(LAT, LON, date=date))
        noon = {9: 694, 10: 686, 11: 687, 12: 699}[mo]
        half = noon - r
        x = lambda m: C.lerp(320, 1780, (m - 300) / 780)
        y = 330 + i * 130
        d.rounded_rectangle((x(r), y, x(noon + half), y + 76), 10, fill=C.rgba(C.SUN if i == 3 else (150, 96, 88), aa))
        C.text(d, (280, y + 38), n, 64, anchor='rm', a=aa)
    C.text(d, (320, 230), '東京の昼の長さ', 64, kind='serif', anchor='lm', a=a)
    q = C.ramp(t, v.at('日の出がいちばん遅いのも'))
    C.text(d, (1780, 230), '日の出も冬至が最も遅い？', 64, C.WHITE, 'serif', 'rm', q)
    q = C.ramp(t, v.at('実は、そうでは'), 0.15)
    C.text(d, (960, 540), '違います', 220, C.WHITE, 'serif', 'mm', q, 12)
    return im


def graph(t, s):
    im = C.backdrop().copy()
    d = C.draw(im)
    C.text(d, (110, 135), '東京の日の出（↑遅い）', 60, C.SOFT)
    for m in range(400, 413, 3):
        d.line((330, Y(m), 1800, Y(m)), fill=(70, 66, 78), width=3)
        C.text(d, (300, Y(m)), C.hm(m), 56, C.SOFT, anchor='rm')
    for q, n in ((D.date(2026, 12, 10), '12月10日'), (D.date(2026, 12, 22), '22日'), (D.date(2027, 1, 1), '1月1日'), (D.date(2027, 1, 13), '13日'), (D.date(2027, 1, 25), '25日')):
        C.text(d, (X((q - D0).days), 860), n, 56, C.SOFT, anchor='mm')
    ks = [(t_g, 4), (v.at('冬至には、6時47分') + 0.8, IX(2026, 12, 22)), (v.at('元日の日の出は6時50分'), IX(2026, 12, 22)), (v.at('元日の日の出は6時50分') + 1.8, IX(2027, 1, 1)),
          (v.at('日の出はさらに'), IX(2027, 1, 1)), (v.at('6時51分が続き') + 1.0, IX(2027, 1, 13)), (v.at('初日の出は、1年'), IX(2027, 1, 13)), (v.at('初日の出は、1年') + 2, 47), (1e9, 47)]
    k = 4.0
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if a <= t < b:
            k = C.lerp(x, y, C.ease((t - a) / (b - a)))
    n = int(k)
    val = lambda q: C.lerp(RISE[int(q)], RISE[min(int(q) + 1, 47)], q - int(q))
    a = C.ramp(t, v.at('1月2日から'))
    d.rectangle((X(IX(2027, 1, 2)) - 10, 230, X(IX(2027, 1, 13)) + 10, 810), fill=C.rgba(C.SUN, 0.16 * a))
    C.text(d, (X(IX(2027, 1, 7)) + 16, 475), '6:51', 170, C.SUN, 'black', 'mm', C.ramp(t, v.at('6時51分が続き')), 6)
    C.text(d, (X(IX(2027, 1, 7)) + 16, 610), 'が続く', 84, C.SUN, 'serif', 'mm', C.ramp(t, v.at('6時51分が続き')), 6)
    pts = [(X(q), Y(RISE[q])) for q in range(n + 1)] + [(X(k), Y(val(k)))]
    d.line(pts, fill=C.SUN, width=12, joint='curve')
    x, y = pts[-1]
    d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=C.SUN)
    for q, name, tm, tt, side in ((IX(2026, 12, 22), '冬至', '6:47', v.at('冬至には、6時47分'), 'd'), (IX(2027, 1, 1), '元日', '6:50', v.at('元日の日の出は6時50分') + 1.4, 'u')):
        C.pin(d, X(q), Y(RISE[q]), name, tm, side, C.ramp(t, tt), C.SUN, 56, 14)
    a = C.ramp(t, v.at('冬至から10日')) * (1 - C.ramp(t, v.at('日の出はさらに'), 0.3))
    C.text(d, (1800, 440), '10日で', 88, kind='serif', anchor='ra', a=a)
    C.text(d, (1806, 550), '3分遅い', 180, C.SUN, 'black', 'ra', C.ramp(t, v.at('3分遅くなり')) * a)
    C.text(d, (1800, 690), '朝がいちばん遅い時期', 88, kind='serif', anchor='ra', a=C.ramp(t, v.at('朝がいちばん遅い')))
    return im


def noon(t, s):
    """太陽の弧。真南に来る時刻が、冬至より元日のほうが遅い。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    cx, cy = 960, 800
    d.line((200, cy, 1720, cy), fill=C.SOFT, width=5)
    d.arc((cx - 560, cy - 430, cx + 560, cy + 430), 180, 360, fill=C.MUTED, width=5)
    u = C.ease(s / 3.0)
    th = math.pi * (1 - 0.5 * u)
    x, y = cx + 560 * math.cos(th), cy - 430 * math.sin(th)
    d.ellipse((x - 46, y - 46, x + 46, y + 46), fill=C.SUN)
    C.text(d, (360, cy + 46), '東', 60, anchor='mm')
    C.text(d, (cx, cy + 46), '真南', 60, anchor='mm')
    C.text(d, (1560, cy + 46), '西', 60, anchor='mm')
    a = C.ramp(t, v.at('冬至には11時39分'))
    C.text(d, (700, 530), '冬至', 80, kind='serif', anchor='mm', a=a)
    C.text(d, (700, 670), '11:39', 165, C.WHITE, 'black', 'mm', a)
    a = C.ramp(t, v.at('元日には11時44分'))
    C.text(d, (1220, 530), '元日', 80, C.SUN, 'serif', 'mm', a)
    C.text(d, (1220, 670), '11:44', 165, C.SUN, 'black', 'mm', a)
    C.text(d, (110, 160), '真南に来る時刻が遅れていく', 88, kind='serif', a=C.ramp(t, v.at('毎日少しずつ')))
    return im


def bar(t, s):
    """東京の昼の帯。冬至と元日を重ね、伸びたのが夕方の側だと見せる。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    L = lambda m: C.lerp(520, 880, (m - 404) / 10)     # 朝の側を拡大
    Rr = lambda m: C.lerp(1240, 1660, (m - 989) / 12)   # 夕方の側を拡大
    u = C.ease((t - t_bar - 0.4) / 2.4)
    for y, n, r, e, c in ((250, '冬至', 407, 992, (150, 96, 88)), (430, '元日', C.lerp(407, 410, u), C.lerp(992, 998, u), C.SUN)):
        d.rounded_rectangle((L(r), y, Rr(e), y + 130), 12, fill=c)
        d.rectangle((1040, y - 6, 1080, y + 136), fill=(34, 29, 37))
        C.text(d, (430, y + 65), n, 84, kind='serif', anchor='rm')
        C.text(d, (L(r) + 24, y + 65), C.hm(r + 1e-3), 80, C.WHITE, 'black', 'lm')
        C.text(d, (Rr(e) - 24, y + 65), C.hm(e + 1e-3), 80, C.WHITE, 'black', 'rm')
    C.text(d, (L(407), 200), '日の出', 60, C.SOFT, anchor='lm')
    C.text(d, (Rr(992), 200), '日の入り', 60, C.SOFT, anchor='rm')
    a = C.ramp(t, v.at('冬至を過ぎて伸びた'))
    C.text(d, (540, 660), '朝は', 88, kind='serif', anchor='mm', a=a)
    C.text(d, (540, 800), '3分遅い', 175, kind='black', anchor='mm', a=a)
    a = C.ramp(t, v.at('夕方の側に'))
    C.text(d, (1370, 660), '夕方は', 88, C.SUN, 'serif', 'mm', a)
    C.text(d, (1370, 800), '6分伸びた', 175, C.SUN, 'black', 'mm', a)
    return im


NAO = '時刻: 国立天文台暦計算室「各地のこよみ」東京'
C.chapter(7, '冬至を過ぎたのに、朝が遅くなる？', [
    (0, ask, '昼の長さ: 国立天文台の定義による計算（東京、各月22日）'), (t_g, graph, f'{NAO}  |  線: 同じ定義による計算'), (t_noon, noon, NAO), (t_bar, bar, f'{NAO}  |  帯は朝と夕方の部分を拡大')], v)
