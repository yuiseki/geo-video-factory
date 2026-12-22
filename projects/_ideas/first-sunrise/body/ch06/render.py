"""大気の屈折: 日の出の瞬間、本当の太陽は地平線の下にある。大きな太陽の図で、35 分角の浮き上がりを動かす。

  python3 body/ch06/render.py            body/ch06/candidates/ch06.mp4 を書き出す
  python3 body/ch06/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch06.jpg)
"""
import math  # noqa: F401
import sys
from pathlib import Path

from PIL import Image, ImageDraw  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(6)
t_real = v.at('ところが、その瞬間')
t_ray = v.at('地球の空気が')
t_deg = v.at('浮き上がる角度は')
t_no = v.at('もし地球に空気が')
t_last = v.at('初日の出の最初の光は')
HZ, R = 560, 150           # 地平線の高さと太陽の半径 (px)。半径 16.27 分角
K = R / 16.27              # 1 分角の px
LIFT = 35.13 * K
GHOST = (150, 140, 152)


def ring(im, x, y, r, col, a, fill=None):
    d = C.draw(im)
    if fill:
        d.ellipse((x - r, y - r, x + r, y + r), fill=C.rgba(fill, a * 0.35))
    for k in range(0, 360, 15):
        d.arc((x - r, y - r, x + r, y + r), k, k + 9, fill=C.rgba(col, a), width=7)


def define(t, s):
    """上の端が地平線にそろう瞬間が日の出。"""
    m = C.ease((t - v.at('太陽の上の端が')) / 2.2)
    im = C.sea(C.lerp(-2.2, -0.97, m), sx=0.62, r=R, hz=HZ / H)
    d = C.draw(im)
    a = C.ramp(t, v.at('地平線にそろう'))
    cy = HZ + R * C.lerp(2.2, 1.0, m)
    ring(im, W * 0.62, cy, R, C.SUN, C.ramp(t, v.at('太陽の上の端が')))
    d.line((W * 0.62 - 330, HZ, W * 0.62 + 330, HZ), fill=C.rgba(C.WHITE, a), width=7)
    C.text(d, (110, 300), '太陽の上の端が', 66, kind='serif', a=C.ramp(t, v.at('太陽の上の端が')), stroke=5)
    C.text(d, (110, 390), '地平線にそろう', 66, kind='serif', a=a, stroke=5)
    a = C.ramp(t, v.at('日の出と決めて'))
    C.text(d, (110, 640), '日の出', 110, C.SUN_SOFT, 'black', a=a, stroke=5)
    a = C.ramp(t, v.at('6時50分'))
    C.text(d, (110, 780), '東京 6:50', 90, kind='black', a=a, stroke=5)
    return im


def lifted(t, s):
    """見える太陽 (朱の点線) と、本当の太陽 (灰)。どちらも地平線の下から始まり、空気が見える太陽だけを持ち上げる。"""
    HZ, R = 400, 105
    LIFT = 35.13 * R / 16.27
    im = C.backdrop().copy()
    d = C.draw(im)
    d.rectangle((0, 0, W, HZ), fill=(64, 48, 58))
    d.rectangle((0, HZ, W, H), fill=C.PANEL)
    x = 1230
    up = C.ease((t - v.at('太陽を浮き上がらせて')) / 1.6)
    y_real = HZ + R + LIFT
    y_seen = y_real - LIFT * up
    d.ellipse((x - R, y_real - R, x + R, y_real + R), fill=C.rgba(GHOST, C.ramp(t, v.at('本当の太陽は'))))
    if up > 0:
        d.ellipse((x - R, y_seen - R, x + R, y_seen + R), fill=C.rgba(C.SUN, up * 0.92))
        d.line((x + R + 60, y_real, x + R + 60, y_seen), fill=C.WHITE, width=8)
        d.polygon([(x + R + 60, y_seen - 24), (x + R + 38, y_seen + 14), (x + R + 82, y_seen + 14)], fill=C.WHITE)
        C.text(d, (x - R - 40, y_seen), '見える太陽', 56, C.SUN, 'serif', 'rm', up)
    C.text(d, (x - R - 40, y_real), '本当の太陽', 56, C.SOFT, 'serif', 'rm', C.ramp(t, v.at('本当の太陽は')))
    d.line((0, HZ, W, HZ), fill=C.WHITE, width=5)
    C.text(d, (1880, HZ - 40), '地平線', 46, anchor='rm')
    C.text(d, (110, 135), '日の出の瞬間', 72, kind='serif')
    C.text(d, (110, 230), '太陽はまだ下にいる', 72, C.SUN, 'serif', a=C.ramp(t, v.at('まだ地平線の下')))
    return im


def ray(t, s):
    """丸い地球と空気の層。光が層で曲がり、見る人には、まっすぐ延ばした先に太陽が見える。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    R0, cx, cy = 1900, 560, 2560
    d.ellipse((cx - R0 - 170, cy - R0 - 170, cx + R0 + 170, cy + R0 + 170), fill=(48, 62, 62))
    d.ellipse((cx - R0, cy - R0, cx + R0, cy + R0), fill=C.LAND_N, outline=C.SOFT, width=4)
    ex, ey = cx, cy - R0 - 34
    p0, p2, p1 = (ex, ey), (1760, 850), (1180, ey)
    q = [((1 - k) ** 2 * p0[0] + 2 * k * (1 - k) * p1[0] + k * k * p2[0], (1 - k) ** 2 * p0[1] + 2 * k * (1 - k) * p1[1] + k * k * p2[1]) for k in [i / 60 for i in range(61)]]
    u = C.ease((t - v.at('太陽の光を曲げて') + 0.3) / 1.4)
    n = int(60 * u)
    if n > 1:
        d.line(q[60 - n:], fill=C.SUN_SOFT, width=9, joint='curve')
    d.ellipse((1760 - 56, 850 - 56, 1760 + 56, 850 + 56), fill=GHOST)
    C.text(d, (1680, 896), '本当の太陽', 46, C.SOFT, anchor='rm')
    a = C.ramp(t, v.at('太陽を浮き上がらせて'))
    for i in range(0, 36):
        x = ex + 40 + i * 32
        if x < 1690:
            d.line((x, ey, x + 18, ey), fill=C.rgba(C.SUN, a), width=6)
    d.ellipse((1760 - 56, ey - 56, 1760 + 56, ey + 56), fill=C.rgba(C.SUN, a))
    C.text(d, (1760, ey - 96), '見える太陽', 46, C.SUN, anchor='mm', a=a)
    d.ellipse((ex - 20, ey - 36, ex + 20, ey + 4), fill=C.WHITE)
    d.rounded_rectangle((ex - 17, ey + 2, ex + 17, ey + 40), 8, fill=C.WHITE)
    C.text(d, (300, 610), '空気の層', 46, (150, 190, 184), anchor='mm')
    C.text(d, (110, 210), '空気が光を曲げる', 84, kind='serif', a=C.ramp(t, v.at('太陽の光を曲げて')))
    return im


def degrees(t, s):
    """浮き上がり 35 分角と、太陽の直径 32.5 分角を並べる。"""
    im = C.backdrop().copy()
    d = C.draw(im)
    x = 1300
    y_real, y_seen = HZ + R + LIFT, HZ + R
    y_real, y_seen = y_real - 245, y_seen - 245
    d.ellipse((x - R, y_real - R, x + R, y_real + R), fill=GHOST)
    d.ellipse((x - R, y_seen - R, x + R, y_seen + R), fill=C.SUN)
    X = x + R + 70
    a = C.ramp(t, v.at('およそ35分角'))
    d.line((X, y_real, X, y_seen), fill=C.rgba(C.WHITE, a), width=8)
    for y in (y_real, y_seen):
        d.line((X - 24, y, X + 24, y), fill=C.rgba(C.WHITE, a), width=8)
    C.text(d, (X + 40, (y_real + y_seen) / 2), '35分角', 76, kind='black', anchor='lm', a=a)
    a = C.ramp(t, v.at('太陽の見かけの直径'))
    X = x - R - 70
    d.line((X, y_seen - R, X, y_seen + R), fill=C.rgba(C.SUN, a), width=8)
    for y in (y_seen - R, y_seen + R):
        d.line((X - 24, y, X + 24, y), fill=C.rgba(C.SUN, a), width=8)
    C.text(d, (X - 40, y_seen), '直径 32.5分角', 66, C.SUN, 'black', 'rm', a)
    a = C.ramp(t, v.at('太陽を丸ごと1つぶん'))
    C.text(d, (110, 700), '空気が太陽を', 76, kind='serif', a=a)
    C.text(d, (110, 800), '1つぶん持ち上げる', 76, kind='serif', a=a)
    return im


def no_air(t, s):
    im = Image.new('RGB', (W, H), C.BG)
    w = W // 2
    im.paste(C.sea(C.lerp(-0.9, -0.1, C.clamp(s / 4)), w, H, r=110, hz=0.6), (0, 0))
    im.paste(C.sea(-2.6, w, H, r=110, hz=0.6), (w, 0))
    d = C.draw(im)
    d.rectangle((w - 3, 0, w + 3, H), fill=C.WHITE)
    a = C.ramp(t, v.at('東京の初日の出は、およそ'))
    C.text(d, (w / 2, 240), '空気がある東京', 62, kind='serif', anchor='mm', stroke=4)
    C.text(d, (w * 1.5, 240), '空気がない東京', 62, kind='serif', anchor='mm', stroke=4)
    C.bigtime(d, w / 2, 400, 410, 180, stroke=5)
    C.text(d, (w * 1.5, 400), '約3分遅い', 130, C.WHITE, 'black', 'mm', C.ramp(t, v.at('およそ3分')), 5)
    return im


def last(t, s):
    im = C.photo('hatsuhi', s / 7)
    C.shade(im, (0, 120, W, 520), 0.8)
    d = C.draw(im)
    C.text(d, (W / 2, 240), '最初の光は', 84, kind='serif', anchor='mm', a=C.ramp(t, v.at('初日の出の最初')), stroke=5)
    C.text(d, (W / 2, 370), 'まだ昇っていない太陽から', 84, kind='serif', anchor='mm', a=C.ramp(t, v.at('まだ昇っていない太陽')), stroke=5)
    return im


DEF = '定義と角度: 国立天文台 こよみ用語解説'
C.chapter(6, '昇った太陽は、本当にそこにある？', [
    (0, define, f'{DEF}  |  時刻: 国立天文台暦計算室'), (t_real, lifted, f'{DEF}  |  太陽と角度は同じ縮尺の図'), (t_ray, ray, '地球の丸みと光の曲がりは誇張した模式図'),
    (t_deg, degrees, f'{DEF}  |  太陽と角度は同じ縮尺の図'), (t_no, no_air, '空気がある時刻: 国立天文台暦計算室  |  空気がない場合: 同じ定義から大気の屈折を除いた計算'), (t_last, last, C.photo_credit('hatsuhi'))], v)
