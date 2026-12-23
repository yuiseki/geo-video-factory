"""世界: 日付変更線を動かしたキリバスと、それでも先に朝が来るピット島。

  python3 body/ch09/render.py            body/ch09/candidates/ch09.mp4 を書き出す
  python3 body/ch09/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch09.jpg)
"""
import math  # noqa: F401
import sys
from pathlib import Path

from PIL import Image, ImageDraw  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(9)
t_two = v.at('キリバスは、もともと')
t_days = v.at('国の東と西の役所')
t_move = v.at('そこでキリバスは')
t_first = v.at('こうしてキリバスは')
t_navy = v.at('アメリカ海軍')
t_pitt = v.at('答えは、ニュージーランド')
t_last = v.at('人は、時計を')
wide = C.Globe(-14, 190, r=440, cx=1330, cy=510)
KIRI = {'ギルバート諸島': (1.42, 172.98), 'フェニックス諸島': (-2.8, 188.3), 'ライン諸島': (1.87, 202.6)}
PITT = (-44.28, 183.8)
night = C.subsolar(-20)


def dateline(d, u, a=1.0):
    """日付変更線。u=0 は 180 度、u=1 は 1995 年に東へ張り出した形 (概形)。"""
    old = [(66, 180), (12, 180), (5, 180), (0, 180), (-5, 180), (-10, 180), (-15, 180), (-15.1, 187.5), (-45, 187.5), (-51, 180), (-75, 180)]
    new = [(66, 180), (12, 180), (5, 180), (4.9, 210), (-5, 210), (-11.4, 210), (-11.5, 187.5), (-15.1, 187.5), (-45, 187.5), (-51, 180), (-75, 180)]
    pts = [(C.lerp(p[0], q[0], u), C.lerp(p[1], q[1], u)) for p, q in zip(old, new)]
    run = []
    for (a0, o0), (a1, o1) in zip(pts, pts[1:]):
        for k in range(16):
            x, y, vis = wide.xy(C.lerp(a0, a1, k / 16), C.lerp(o0, o1, k / 16))
            if vis:
                run.append((x, y))
    if len(run) > 1:
        d.line(run, fill=C.rgba(C.CLOCK, a), width=9, joint='curve')


def globe(sun, lit=0.72):
    im = C.backdrop().copy()
    wide.frame(im, sun, 1.0, lit)
    return im


def dots(d, a, key=True):
    """島の白い点。key は凡例を出すか。"""
    if key:
        d.ellipse((114, 846, 140, 872), fill=C.rgba(C.WHITE, a))
        C.text(d, (160, 859), 'キリバスの島々', 60, C.SOFT, anchor='lm', a=a)
    for n, p in KIRI.items():
        x, y, _ = wide.xy(*p)
        d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=C.rgba(C.WHITE, a))


def intro(t, s):
    im = globe(night)
    d = C.draw(im)
    a = C.ramp(t, v.at('太平洋の島国'))
    dots(d, a)
    C.text(d, (110, 330), '世界でいちばん早い', 84, kind='serif')
    C.text(d, (110, 440), '初日の出は？', 104, C.SUN, 'serif')
    C.text(d, (110, 620), 'キリバス', 120, kind='serif', a=C.ramp(t, v.at('、キリバスです')))
    return im


def two(t, s):
    im = globe(night)
    d = C.draw(im)
    dots(d, 1)
    dateline(d, 0, C.ramp(t, v.at('日付変更線で')))
    a = C.ramp(t, v.at('日付が1日ずれて'))
    C.text(d, (70, 200), '日付変更線が', 84, C.CLOCK, 'serif', a=C.ramp(t, v.at('日付変更線で')))
    C.text(d, (70, 315), '国を2つに分けていた', 80, kind='serif', a=C.ramp(t, v.at('2つに分かれて')))
    for x, w, n, q in ((60, 320, '国の西', '1月1日'), (400, 480, '国の東', '12月31日')):
        C.panel(d, (x, 510, x + w, 780), a, line=C.CLOCK)
        C.text(d, (x + w / 2, 580), n, 68, kind='serif', anchor='mm', a=a)
        C.text(d, (x + w / 2, 695), q, 88, C.CLOCK, 'black', 'mm', a)
    return im


def days(t, s):
    """東西の曜日を並べる。どちらも平日なのは 4 日。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    wk = '月火水木金土日'
    C.text(d, (110, 180), '連絡を取り合える日は', 84, kind='serif')
    a = C.ramp(t, v.at('1週間に4日'))
    C.text(d, (1815, 235), '週に4日', 175, C.CLOCK, 'black', 'rm', a)
    for r, (n, off) in enumerate((('国の西', 0), ('国の東', -1))):
        y = 400 + r * 190
        C.text(d, (330, y + 70), n, 60, kind='serif', anchor='rm')
        for i in range(7):
            w = wk[(i + off) % 7]
            x = 390 + i * 202
            ok = w not in '土日' and wk[i] not in '土日' and wk[(i - 1) % 7] not in '土日'
            work = w not in '土日'
            col = C.mix((92, 88, 100), C.CLOCK, a) if ok else ((92, 88, 100) if work else (44, 41, 50))
            d.rounded_rectangle((x, y, x + 182, y + 140), 12, fill=col)
            C.text(d, (x + 91, y + 70), w, 72, C.BG if ok and a > 0.5 else C.WHITE if work else C.MUTED, 'black', 'mm')
    C.text(d, (390, 800), '明るい札は平日、暗い札は土曜と日曜', 60, C.SOFT)
    return im


def move(t, s):
    im = globe(night)
    d = C.draw(im)
    dots(d, 1, False)
    dateline(d, C.ease((t - v.at('日付変更線を東へ')) / 1.8))
    C.text(d, (104, 140), '1995年', 170, kind='black')
    C.text(d, (712, 205), '元日', 100, kind='serif')
    C.text(d, (110, 380), '日付変更線を東へ', 88, C.CLOCK, 'serif', a=C.ramp(t, v.at('日付変更線を東へ')))
    a = C.ramp(t, v.at('12月30日の次の日'))
    C.text(d, (110, 530), '国の東側では', 68, kind='serif', a=a)
    C.text(d, (110, 620), '12月30日', 88, kind='black', a=a)
    b = C.ramp(t, v.at('1月1日になり'))
    d.line((116, 775, 196, 775), fill=C.rgba(C.CLOCK, b), width=10)
    d.polygon([(226, 775), (190, 748), (190, 802)], fill=C.rgba(C.CLOCK, b))
    C.text(d, (260, 718), '1月1日', 100, C.CLOCK, 'black', a=b)
    return im


def first(t, s):
    im = C.photo('kiritimati', s / 9)
    C.shade(im, (0, 120, W, 640), 0.66)
    d = C.draw(im)
    C.text(d, (110, 180), 'キリバス', 120, kind='serif', stroke=5)
    C.text(d, (110, 360), '世界でいちばん早い元日', 96, C.CLOCK, 'serif', a=C.ramp(t, v.at('世界でいちばん早く元日')), stroke=5)
    C.text(d, (110, 500), '初日の出も世界一？', 96, C.WHITE, 'serif', a=C.ramp(t, v.at('初日の出も')), stroke=5)
    return im


def navy(t, s):
    im = globe(C.subsolar(C.lerp(20, 50, C.ease(s / 8))), 0.42)
    d = C.draw(im)
    dots(d, 1)
    C.text(d, (110, 200), 'いちばん早い', 88, kind='serif')
    C.text(d, (110, 315), '初日の出は', 88, kind='serif')
    C.text(d, (110, 440), 'キリバスではない', 96, C.SUN, 'serif', a=C.ramp(t, v.at('キリバスではありません')))
    C.text(d, (110, 620), '人が定住する場所のうち', 68, C.SOFT, 'serif', a=C.ramp(t, v.at('人が定住する')))
    return im


def pitt(t, s):
    """日の出の線がピット島、クリスマス島の順に触れる。線は南ほど先に進む。"""
    k = v.at('キリバスのクリスマス島')
    m = C.lerp(52, 65, C.ease(s / 3.0)) if t < k else C.lerp(65, 90, C.ease((t - k) / 3.2))
    im = globe(C.subsolar(m), 0.42)
    d = C.draw(im)
    x, y, _ = wide.xy(*PITT)
    C.pin(d, x, y, 'ピット島', '1:05', 'l', C.ramp(t, v.at('ピット島。')), C.SUN)
    x, y, _ = wide.xy(*KIRI['ライン諸島'])
    C.pin(d, x, y, 'クリスマス島', '1:30' if m >= 89.5 else '', 'u', C.ramp(t, k), C.SUN if m >= 89.5 else C.WHITE)
    C.text(d, (110, 150), '日本時間 元日', 68, C.SOFT, 'serif')
    C.text(d, (104, 235), C.hm(m), 210, kind='black')
    C.text(d, (110, 510), 'ピット島が先', 110, C.SUN, 'serif', a=C.ramp(t, v.at('ピット島。')))
    a = C.ramp(t, v.at('ここでも斜めに'))
    b = C.ramp(t, v.at('犬吠埼が納沙布岬に'))
    for k, (p, q) in enumerate((('斜めの線は', '犬吠埼が勝った'), ('南へ先に届く', '理由と同じ'))):
        C.text(d, (110, 680 + 108 * k), p, 84, kind='serif', a=a * (1 - b))
        C.text(d, (110, 680 + 108 * k), q, 84, kind='serif', a=b)
    return im


def last(t, s):
    im = C.sea(C.lerp(-1.4, 0.9, C.ease(s / 6)), sx=0.72, r=150, hz=0.66)
    d = C.draw(im)
    C.analog(d, 430, 400, 210, C.lerp(60, 0, C.ease(s / 2)) + 360)
    C.text(d, (430, 730), '時計は動かせる', 92, kind='serif', anchor='mm', stroke=5)
    C.text(d, (W * 0.72, 260), '太陽は動かせない', 92, kind='serif', anchor='mm', a=C.ramp(t, v.at('太陽は動かせません')), stroke=5)
    return im


G = C.CREDIT_EARTH
DL = '日付変更線: van Gent「A History of the International Date Line」をもとにした概形'
US = '出典: 米国海軍天文台「First Sunrise of the New Year」'
C.chapter(9, '世界でいちばん早い初日の出は？', [
    (0, intro, G), (t_two, two, f'{DL}  |  {G}'), (t_days, days, DL.replace('をもとにした概形', '')), (t_move, move, f'{DL}  |  {G}'), (t_first, first, C.photo_credit('kiritimati')),
    (t_navy, navy, f'{US}  |  {G}'), (t_pitt, pitt, f'{US}  |  {C.CREDIT_CALC}  |  {G}'), (t_last, last, '海と太陽は模式図')], v)
