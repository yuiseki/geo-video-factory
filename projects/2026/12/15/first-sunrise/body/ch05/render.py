"""2 つの標準時: 東経 135 度の時計と、1896〜1937 年の西部標準時 (東経 120 度)。

  python3 body/ch05/render.py            body/ch05/candidates/ch05.mp4 を書き出す
  python3 body/ch05/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch05.jpg)
"""
import math  # noqa: F401
import sys
from pathlib import Path

from PIL import Image, ImageDraw  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(5)
YONA, TOKYO = (24.4494, 122.934), (35.6581, 139.7414)
t_one = v.at('日本中が、同じ1つ')
t_but = v.at('ところが、日本の時計は')
t_area = v.at('西部標準時は、当時')
t_two = v.at('東京の時計が7時')
t_if = v.at('もし、いまも')
t_end = v.at('西部標準時は、1937年')
mp = C.SunMap(29.6, 129.2, 56, 960, 500)
T2 = (238, 236, 233)  # 西部標準時の線は白、中央の標準時は緑


def yona(t, s):
    im = C.photo('yonaguni', s / 8)
    C.shade(im, (0, 120, 1000, 800), 0.72)
    d = C.draw(im)
    C.text(d, (100, 170), '与那国島', 120, kind='serif', stroke=5)
    C.bigtime(d, 92, 330, 452, 250, a=C.ramp(t, v.at('7時32分')), anchor='la', stroke=6)
    C.text(d, (100, 700), '遅いのは太陽のせいだけ？', 84, kind='serif', a=C.ramp(t, v.at('太陽のせいだけ')), stroke=5)
    return im


def meridian(d, lon, col, label, a, y=880):
    if a <= 0.01:
        return
    x = float(mp.xy(30, lon)[0])
    d.line((x, 120, x, C.lerp(120, y, a)), fill=C.rgba(col, a), width=10)
    w = C.font(56).getlength(label) + 40
    d.rounded_rectangle((x - w / 2, 118, x + w / 2, 194), 10, fill=C.rgba(C.BG, a), outline=C.rgba(col, a), width=4)
    C.text(d, (x, 155), label, 56, col, anchor='mm', a=a)


def one(t, s):
    im = mp.frame(200)
    d = C.draw(im)
    meridian(d, 135, C.CLOCK, '東経135度', C.ramp(t, v.at('東経135度'), 0.8))
    x, y = (float(q) for q in mp.xy(34.65, 135.0))
    C.pin(d, x, y, '兵庫県明石市', '', 'd', C.ramp(t, v.at('兵庫県明石市')), C.CLOCK)
    C.analog(d, 400, 350, 180, 540, '日本中が同じ時計', a=C.ramp(t, v.at('日本中が、同じ1つ')))
    a = C.ramp(t, v.at('1886年、明治'))
    C.text(d, (110, 670), '1886年', 180, kind='black', a=a, stroke=5)
    return im


def second(t, s):
    im = mp.frame(200)
    d = C.draw(im)
    meridian(d, 135, C.CLOCK, '東経135度', 1)
    meridian(d, 120, T2, '東経120度', C.ramp(t, v.at('東経120度'), 0.8))
    a = C.ramp(t, v.at('1896年の元日'))
    C.text(d, (572, 240), '1896年', 170, kind='black', a=a, stroke=6)
    C.text(d, (580, 440), '元日', 110, kind='serif', a=a, stroke=6)
    C.text(d, (580, 620), '西部標準時', 110, kind='serif', a=C.ramp(t, v.at('西部標準時です')), stroke=6)
    return im


def area(t, s):
    """西部標準時が使われた島。台湾は海岸線の資料に無いので、名前だけを位置に置く。"""
    im = mp.frame(200)
    d = C.draw(im)
    meridian(d, 135, C.CLOCK, '東経135度', 1)
    meridian(d, 120, T2, '東経120度', 1)
    for n, la, lo, k, sd in (('台湾', 23.8, 121.0, '台湾と、', 'l'), ('宮古列島', 24.8, 125.3, '宮古列島', 'r'), ('八重山列島', 24.4, 124.1, '八重山列島', 'd')):
        x, y = (float(q) for q in mp.xy(la, lo))
        C.pin(d, x, y, n, '', sd, C.ramp(t, v.at(k)), T2, dx=90)
    x, y = (float(q) for q in mp.xy(*YONA))
    C.pin(d, x, y, '与那国島', '', 'u', C.ramp(t, v.at('与那国島も')), C.SUN, dx=-75)
    C.text(d, (556, 300), '西部標準時の範囲', 80, kind='serif', stroke=6)
    return im


def two(t, s):
    im = C.backdrop().copy()
    d = C.draw(im)
    u = C.lerp(-20, 0, C.ease(s / 1.8))
    C.analog(d, 470, 350, 200, 420 + u, '東京の時計')
    C.analog(d, 1450, 350, 200, 360 + u, '与那国島の時計', T2)
    a = C.ramp(t, v.at('7時を指す'))
    C.text(d, (470, 775), '7時', 190, C.CLOCK, 'black', 'mm', a)
    C.text(d, (1450, 775), '6時', 190, T2, 'black', 'mm', C.ramp(t, v.at('6時でした')))
    C.text(d, (960, 350), '1時間', 165, kind='black', anchor='mm', a=C.ramp(t, v.at('6時でした')))
    return im


def what_if(t, s):
    """太陽の高さは変えず、時計の針だけを 1 時間戻す。"""
    im = C.sea(0.55, sx=0.75, r=120, hz=0.66)
    d = C.draw(im)
    u = C.ease((t - v.at('続いていたら')) / 1.6)
    m = 452 - 60 * u
    C.analog(d, 400, 430, 220, m, '', C.CLOCK if u < 0.5 else T2)
    C.text(d, (700, 180), '与那国島', 100, kind='serif', stroke=5)
    C.bigtime(d, 692, 320, m, 230, anchor='la', stroke=6)
    a = C.ramp(t, v.at('東京の6時50分'))
    C.text(d, (560, 755), '東京 6:50 より早い', 100, kind='serif', a=a, stroke=6)
    return im


def end(t, s):
    """1896 年から 1937 年までの帯。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    x = lambda y: C.lerp(200, 1720, (y - 1886) / 60)
    for y0, y1, y, c, n in ((1886, 1946, 450, C.CLOCK, '東経135度の標準時'), (1896, 1937.75, 655, T2, '西部標準時')):
        u = C.ease(s / 1.6)
        d.rounded_rectangle((x(y0), y, x(y0) + (x(y1) - x(y0)) * u, y + 76), 10, fill=C.rgba(c))
        C.text(d, (x(y0), y - 46), n, 60, c, anchor='lm')
    C.text(d, (x(1896), 790), '1896年', 80, kind='black', anchor='mm')
    C.text(d, (x(1937.75), 790), '1937年', 80, kind='black', anchor='mm', a=C.ramp(t, v.at('1937年')))
    C.text(d, (110, 250), '2つの時計があった', 84, kind='serif', anchor='lm', a=C.ramp(t, v.at('日本に2つの')))
    C.text(d, (1820, 245), '41年あまり', 180, kind='black', anchor='rm', a=C.ramp(t, v.at('41年あまり')))
    return im


ARC = '出典: 国立公文書館ニュース Vol.10、国立天文台 暦Wiki「標準時」、e-Gov 法令検索'
C.chapter(5, '日本の時計は、2つあった？', [
    (0, yona, f'{C.CREDIT_NAO}  |  {C.photo_credit("yonaguni")}'), (t_one, one, f'{ARC}  |  {C.CREDIT_COAST}'), (t_but, second, f'{ARC}  |  {C.CREDIT_COAST}'),
    (t_area, area, f'{ARC}  |  {C.CREDIT_COAST}'), (t_two, two, ARC), (t_if, what_if, f'{C.CREDIT_NAO}  |  海と太陽は模式図'), (t_end, end, ARC)], v)
