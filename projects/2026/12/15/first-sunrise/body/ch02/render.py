"""山の上: 高い所では地平線が下がり、日の出が早くなる。富士山と東京スカイツリーで、高さと時刻を動かす。

  python3 body/ch02/render.py            body/ch02/candidates/ch02.mp4 を書き出す
  python3 body/ch02/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch02.jpg)
"""
import sys
from pathlib import Path

from PIL import Image  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

import math  # noqa: E402

v = C.chapter_voice(2)
FUJI = (35.3606, 138.7274)
t_fuji = v.at('では、日本でいちばん高い')
t_zero = v.at('もし富士山がなくて')
t_sky = v.at('では、東京の展望台')
t_but = v.at('ただし、どの時刻も')
t_win = v.at('それでも富士山頂は')
INUB = 406.1


def dip(t, s):
    """丸い地球の上の人。高く登るほど、地平線が下がり、低い太陽に視線が届く。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    R, cx, cy = 2200, 700, 2840
    u = C.ramp(t, v.at('高い所に登ると') + 0.4, 3.2)
    h = C.lerp(16, 300, u)
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=C.LAND_N, outline=C.SOFT, width=5)
    d.polygon([(cx - 210, cy - R + 24), (cx - 26, cy - R - 300), (cx + 26, cy - R - 300), (cx + 210, cy - R + 24)], fill=C.rgba((96, 92, 104)))
    ex, ey = cx, cy - R - h
    th = math.acos(R / (R + h))
    tx, ty = cx + R * math.sin(th), cy - R * math.cos(th)
    ux, uy = tx - ex, ty - ey
    n = math.hypot(ux, uy)
    far = 1240
    d.line((ex, ey, 1890, ey), fill=C.rgba(C.MUTED), width=4)
    C.text(d, (1870, ey - 34), '水平', 40, C.MUTED, anchor='rm')
    d.line((ex, ey, ex + ux / n * far, ey + uy / n * far), fill=C.rgba(C.WHITE), width=7)
    d.ellipse((tx - 11, ty - 11, tx + 11, ty + 11), fill=C.WHITE)
    C.text(d, (tx - 34, ty + 22), '地平線', 44, anchor='rm')
    # 太陽は動かない。視線のほうが下がって届く
    sx, sy = 1740, 796
    hit = C.ramp(t, v.at('まだ低い所にある'), 0.4)
    d.ellipse((sx - 44, sy - 44, sx + 44, sy + 44), fill=C.rgba(C.mix((110, 62, 58), C.SUN, hit)))
    d.ellipse((ex - 20, ey - 66, ex + 20, ey - 26), fill=C.WHITE)
    d.rounded_rectangle((ex - 16, ey - 26, ex + 16, ey + 14), 8, fill=C.WHITE)
    C.text(d, (100, 190), '高いほど', 72, kind='serif', a=C.ramp(t, v.at('高い所に登ると')))
    C.text(d, (100, 285), '地平線は下がる', 72, C.SUN, 'serif', a=C.ramp(t, v.at('下がって見えます')))
    return im


def fuji(t, s):
    im = C.photo('fuji', s / 5, fy=0.8)
    C.shade(im, (0, 130, 1000, 480), 0.6)
    d = C.draw(im)
    C.text(d, (100, 210), '日本でいちばん高い', 68, kind='serif', stroke=4)
    C.text(d, (100, 310), '富士山では？', 100, kind='serif', stroke=4)
    return im


X0, X1, T0, T1 = 1740, 330, 402, 415   # 左ほど遅く、右ほど早い
Y0, YT = 840, 190


def tx(m):
    return C.lerp(X1, X0, (T1 - m) / (T1 - T0))


def climb(t, s):
    """横軸は日の出の時刻、縦軸は高さ。山を登る点が、早いほうへ進み、犬吠埼の線を追い抜く。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    u = C.ease((t - v.at('ところが、標高') - 0.6) / (v.at('6時42分') - v.at('ところが、標高') + 0.6))
    h = 3776 * u
    d.line((X1, Y0, X0 + 60, Y0), fill=C.MUTED, width=4)
    for m in range(402, 415, 2):
        d.line((tx(m), Y0, tx(m), Y0 + 14), fill=C.MUTED, width=4)
        C.text(d, (tx(m), Y0 + 44), C.hm(m), 36, C.SOFT, anchor='mm')
    a = C.ramp(t, v.at('犬吠埼より、8分'))
    d.line((tx(INUB), 170, tx(INUB), Y0), fill=C.rgba(C.WHITE, a), width=5)
    C.text(d, (tx(INUB) - 18, 210), '犬吠埼 6:46', 44, anchor='rm', a=a)
    pts = []
    for k in range(0, 61):
        hh = h * k / 60
        pts.append((tx(float(C.sunrise(*FUJI, hh))), Y0 - hh / 3776 * (Y0 - YT)))
    if u > 0:
        d.line(pts, fill=C.SUN, width=12, joint='curve')
    x, y = pts[-1]
    d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=C.SUN)
    lab = f'{int(h):,} m' if u > 0 else '標高 0 m'
    side = 'l' if u < 0.97 else 'l'
    C.pin(d, x, y, f'富士山 {lab}', C.hm(float(C.sunrise(*FUJI, h)) + 0.5), side if x > 760 else 'u', 1, C.SUN, 44, 22)
    if u <= 0:
        C.text(d, (tx(410), 560), '8分遅い', 80, kind='serif', anchor='mm', a=a)
        d.line((tx(413.8), 640, tx(INUB), 640), fill=C.rgba(C.SOFT, a), width=6)
    a = C.ramp(t, v.at('高さだけで12分'))
    C.text(d, (330, 300), '高さだけで', 60, kind='serif', a=a)
    C.text(d, (330, 380), '12分早い', 104, C.SUN, 'serif', a=a)
    return im


def tower(t, s):
    """東京スカイツリーの足元から天望回廊へ。上がるにつれて時刻が早くなる。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    u = C.ease((t - v.at('高さ450メートル')) / 3.0)
    h = 450 * u
    base, k = 870, 1.08
    for i in range(46):  # 足元の街
        x = i * 44 - 20
        hh = 18 + (i * 37 % 53)
        d.rectangle((x, base - hh, x + 36, base), fill=C.LAND_N)
    cx = 760
    prof = [(0, 34), (150, 22), (300, 15), (345, 15), (350, 30), (375, 32), (380, 13), (440, 12), (445, 22), (455, 22), (460, 9), (497, 8), (500, 4), (634, 3)]
    d.polygon([(cx - w * 1.6, base - z * k) for z, w in prof] + [(cx + w * 1.6, base - z * k) for z, w in prof[::-1]], fill=(120, 116, 128))
    y = base - h * k
    d.rectangle((0, base, W, H), fill=C.PANEL)
    d.line((cx - 260, y, cx + 330, y), fill=C.SUN, width=8)
    C.text(d, (cx + 350, y - 4), f'高さ {int(h)} m', 52, anchor='lm')
    m = float(C.sunrise(35.7101, 139.8107, h)) + (0 if u < 1 else 0)
    C.text(d, (1330, 480), '東京スカイツリー', 56, kind='serif')
    C.bigtime(d, 1320, 550, round(m), 230, anchor='la', a=C.ramp(t, v.at('6時50分')))
    a = C.ramp(t, v.at('犬吠埼に並びました'))
    C.text(d, (110, 330), '犬吠埼', 56, kind='serif', a=a)
    C.bigtime(d, 100, 410, 406, 190, C.WHITE, a, 'la')
    C.text(d, (110, 650), '並んだ', 80, C.SUN, 'serif', a=a)
    return im


def but(t, s):
    im = C.photo('fuji', 0.3 + s / 14, fy=0.8)
    C.shade(im, (0, 130, 1300, 640), 0.68)
    d = C.draw(im)
    C.text(d, (100, 210), 'さえぎる物が無い場合の計算', 64, kind='serif', a=C.ramp(t, v.at('山や建物')), stroke=4)
    a = C.ramp(t, v.at('計算のしかたによって'))
    C.text(d, (100, 380), '高い所の時刻の幅', 56, kind='serif', a=a, stroke=4)
    C.text(d, (100, 460), '2分ほど', 130, C.WHITE, 'black', a=a, stroke=5)
    return im


def win(t, s):
    im = C.photo('fuji', 0.8 + s / 40, fy=0.8)
    C.shade(im, (0, 120, 1100, 860), 0.7)
    d = C.draw(im)
    C.text(d, (110, 250), '本土の山の上で', 72, kind='serif', stroke=4)
    C.text(d, (110, 345), 'いちばん早い初日の出', 72, kind='serif', stroke=4)
    C.text(d, (110, 480), '富士山頂', 110, kind='black', stroke=4)
    C.bigtime(d, 100, 600, 402, 220, anchor='la', stroke=5)
    return im


PH = C.photo_credit('fuji')
NAO = '時刻: 国立天文台暦計算室'
C.chapter(2, '高い所に登れば、もっと早い？', [
    (0, dip, '地球の丸みと高さは誇張した模式図'), (t_fuji, fuji, PH), (t_zero, climb, f'{NAO}と、同じ定義による計算'),
    (t_sky, tower, f'{NAO}（標高 0 m と 450 m）  |  高さ: 東京スカイツリー公式サイト  |  塔の形は模式図'), (t_but, but, f'{NAO}  |  {PH}'), (t_win, win, f'{NAO}（標高 3776 m）  |  {PH}')],
    v, lambda t: (2, 3, '答え'))
