"""トンネルの前は、どこを回っていた？ 信越線と磐越西線の遠回り、碓氷峠、1931 年の上越線で 4 時間短縮。

  python3 body/ch05/render.py            body/ch05/candidates/ch05.mp4 を書き出す
  python3 body/ch05/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch05.jpg)
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
import scenes as S  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(5)
L = [l['start'] for l in v.lines] + [v.total]
P = {'東京': (139.777, 35.714), '大宮': (139.624, 35.906), '高崎': (139.013, 36.322), '軽井沢': (138.63, 36.34), '長野': (138.19, 36.64),
     '直江津': (138.24, 37.17), '柏崎': (138.56, 37.37), '長岡': (138.85, 37.45), '新潟': (139.06, 37.91), '宇都宮': (139.90, 36.56),
     '郡山': (140.39, 37.40), '会津若松': (139.93, 37.50), '新津': (139.12, 37.80), '水上': (138.97, 36.78), '碓氷峠': (138.70, 36.345)}
ROUTES = {  # 主な駅を直線で結んだ模式図
    'shinetsu': ('信越線ルート', ['東京', '大宮', '高崎', '軽井沢', '長野', '直江津', '柏崎', '長岡', '新潟'], C.MUTED, 1904, 445),
    'banetsu': ('磐越西線ルート', ['東京', '大宮', '宇都宮', '郡山', '会津若松', '新津', '新潟'], C.SOFT, 1914, 420),
    'joetsu': ('上越線ルート', ['東京', '大宮', '高崎', '水上', '長岡', '新潟'], C.OLD, 1931, 335),
}
M = C.JapanMap(139.25, 36.78, 300, 660, 572)


def part(pts, g):
    p = np.asarray(pts, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    x = s[-1] * g
    k = s <= x
    return np.vstack([p[k], [np.interp(x, s, p[:, 0]), np.interp(x, s, p[:, 1])]])


def base(t, gs, names=('東京', '新潟'), w=(10, 10, 12)):
    im = M.frame()
    for (key, (name, st, col, year, km)), g, ww in zip(ROUTES.items(), gs, w):
        if g > 0:
            pts = M.xy(*zip(*[P[n] for n in st]))
            q = part(pts, g)
            C.stroke(im, q, col, ww, 1, halo=3)
            C.dot(im, q[-1][0], q[-1][1], 12, col)
    d = C.draw(im)
    for n in names:
        p = M.xy(*P[n])
        C.dot(im, p[0], p[1], 13, C.WHITE)
        dx, dy = {'新潟': (-108, 20), '長野': (-90, -46), '郡山': (76, 50), '会津若松': (-96, 58), '直江津': (-122, -8), '東京': (112, -20), '水上': (100, 0), '長岡': (108, 10), '高崎': (90, -40)}.get(n, (60, -48))
        C.tag(C.draw(im), p[0] + dx, p[1] + dy, n)
    C.tag(C.draw(im), 40, 164, '模式図（主な駅を直線で結んだ線）', C.MIN, C.SOFT, anchor='lm')
    return im, C.draw(im)


def side(d, rows):
    """右に、ルートの名前と年と長さを積む。"""
    for i, (name, col, year, km, a) in enumerate(rows):
        y = 225 + 200 * i
        if a > 0.01:
            C.panel(d, (1260, y, 1890, y + 182), a)
            d.rectangle((1260, y, 1274, y + 182), fill=C.rgba(col, a))
            C.text(d, (1296, y + 50), f'{name}', C.MIN, anchor='lm', a=a)
            C.text(d, (1296, y + 130), f'{year}年', 64, col if col != C.MUTED else C.WHITE, 'black', 'lm', a)
            C.text(d, (1872, y + 130), f'約{km}km', 76, kind='black', anchor='rm', a=a)


def detour(t, s):
    """東京から新潟へ。信越線、磐越西線の順に線が伸びる。"""
    g1 = C.seg(t, L[2] + 0.2, v.at('1904年に') + 0.4)
    g2 = C.seg(t, L[3] + 0.2, v.at('1914年に') + 0.4)
    names = ['東京', '新潟'] + (['高崎', '長野', '直江津'] if t > L[2] else []) + (['郡山', '会津若松'] if t > L[3] else [])
    im, d = base(t, (g1, g2, 0), names)
    side(d, [('信越線ルート', C.MUTED, 1904, 445, C.ramp(t, v.at('1904年に') - 0.3)), ('磐越西線ルート', C.SOFT, 1914, 420, C.ramp(t, v.at('1914年に') - 0.3))])
    if t < L[2]:
        C.bignum(d, 1580, 420, '東京 → 新潟', 96, a=C.ramp(s, 0.3), stroke=0)
        C.bignum(d, 1580, 580, '道は2つ', 130, a=C.ramp(t, L[1] + 0.1), stroke=0)
    C.bignum(d, 1585, 720, '大きな遠回り', 96, a=C.ramp(t, L[4] + 0.2), stroke=0)
    return im


def usui(t, s):
    """碓氷峠の 66.7 パーミル。歯車をかみ合わせて登る。"""
    if t < L[6]:
        im, d = base(t, (1, 1, 0), ('東京', '新潟', '高崎', '長野'))
        p = M.xy(*P['碓氷峠'])
        C.ring(im, p[0], p[1], 34 + 8 * math.sin(s * 6), C.WHITE, 8)
        C.tag(C.draw(im), p[0] - 40, p[1] + 86, '碓氷峠', 72, C.WHITE, C.ramp(s, 0.3), kind='serif')
        return im
    im = C.blank()
    d = C.draw(im)
    s2 = t - L[6]
    x0, x1, y0, k = 160, 1060, 800, 6.4
    g = C.seg(s2, 0.1, 1.2)
    C.slope(d, x0, y0, x1 - x0, 66.7, C.MUTED, k, grow=g, fillop=1)
    C.slope(d, x0, y0, x1 - x0, 20, C.OLD, k, grow=1, fillop=1)
    # 坂に沿った歯 (ラックレール) と、電車
    tk = C.ramp(t, v.at('レールのあいだの歯') - 0.2)
    if tk > 0 and g >= 1:
        n = 46
        for i in range(n):
            f = i / n
            xa, ya = x0 + f * (x1 - x0), y0 - f * 66.7 * k
            d.polygon([(xa, ya), (xa + 9, ya - 20), (xa + 18, ya - 2)], fill=C.rgba(C.WHITE, tk))
        deg = math.degrees(math.atan(66.7 * k / (x1 - x0)))
        f = 0.25 + 0.5 * C.clamp((t - v.at('機関車の歯車')) / 3.2)
        x = x0 + f * (x1 - x0)
        C.train(d, x, y0 - f * 66.7 * k - 18, deg, 0.8, C.WHITE, 1)
    C.bignum(d, 1500, 300, f'{66.7 * g:.1f}‰', 220, stroke=0)
    C.text(d, (1500, 450), '碓氷峠（信越線）', C.MIN, C.SOFT, anchor='mm')
    C.text(d, (1500, 640), '20‰', 160, C.OLD, 'black', 'mm')
    C.text(d, (1500, 765), '上越線の限度', C.MIN, C.OLD, anchor='mm')
    C.text(d, (40, 168), '高さを強調した模式図', C.MIN, C.SOFT, anchor='lm')
    return im


def hours(t, s):
    """信越線回りの急行は 11 時間以上。"""
    im, d = base(t, (1, 0.0, 0), ('東京', '新潟', '高崎', '長野', '直江津'))
    C.shade(im, (1180, 200, 1900, 760), 0.7)
    d = C.draw(im)
    C.text(d, (1520, 300), '信越線を回る急行', 56, anchor='mm')
    C.bignum(d, 1520, 480, f'{11 * C.seg(s, 0.3, v.at("11時間以上") - L[7] + 0.6):.0f}時間', 210, stroke=0)
    C.bignum(d, 1520, 660, '以上', 110, a=C.ramp(t, v.at('11時間以上') + 0.5), stroke=0)
    q = part(M.xy(*zip(*[P[n] for n in ROUTES['shinetsu'][1]])), (s / 4.0) % 1)
    C.dot(im, q[-1][0], q[-1][1], 16, C.WHITE)
    return im


def opened(t, s):
    """1931 年 9 月 1 日、上越線が全通。"""
    g = C.seg(s, 0.4, 3.2)
    im, d = base(t, (1, 1, g), ('東京', '新潟', '高崎', '水上', '長岡'))
    side(d, [('信越線ルート', C.MUTED, 1904, 445, 1), ('磐越西線ルート', C.SOFT, 1914, 420, 1), ('上越線ルート', C.OLD, 1931, 335, C.ramp(s, 0.6))])
    return im


def shorter(t, s):
    """道のりと時間の棒 (軸は 0 から)。"""
    im = C.blank()
    d = C.draw(im)
    C.text(d, (200, 172), '東京と新潟のあいだ（1931年）', C.MIN, kind='serif', anchor='lm')
    rows = [('信越線ルート', 445, 11, C.MUTED), ('上越線ルート', 335, 7, C.OLD)]
    time = t >= L[10] - 0.1
    for i, (name, km, h, col) in enumerate(rows):
        y = 296 + 232 * i
        g = C.seg(s, 0.1 + 0.4 * i, 1.0 + 0.4 * i)
        C.text(d, (200, y - 40), name, C.MIN, anchor='lm')
        C.bar(d, 200, y, 2.6 * km * g, 70, col)
        C.text(d, (200 + 2.6 * km * g + 20, y + 35), f'約{km * g:.0f}km', 84, kind='black', anchor='lm')
        if time:
            g2 = C.seg(t, L[10], L[10] + 0.9)
            C.bar(d, 200, y + 82, 100 * h * g2, 62, C.mix(col, C.BG, 0.35))
            C.text(d, (200 + 100 * h * g2 + 20, y + 113), f'約{h * g2:.0f}時間' if i else f'{h * g2:.0f}時間以上', 72, kind='black', anchor='lm')
    d.line((200, 280, 200, 690), fill=C.WHITE, width=4)
    for x, num, col, key in ((60, '約100km', C.WHITE, 'およそ100キロ'), (1010, '約4時間', C.OLD, 'およそ4時間')):
        a = C.ramp(t, v.at(key) - 0.2)
        C.bignum(d, x, 818, num, 160, col, a, 'lm', 0)
        C.bignum(d, x + C.font(160, 'black').getlength(num) + 16, 832, '短い', 84, col, a, 'lm', 0)
    return im


def grades(t, s):
    """3 つのルートのいちばんきつい坂。"""
    im = C.blank()
    d = C.draw(im)
    for i, (name, frac, pm, col, key) in enumerate((('信越線', '1/15', 66.7, C.MUTED, '15分の1'), ('磐越西線', '1/40', 25, C.SOFT, '40分の1'), ('上越線', '1/50', 20, C.OLD, '50分の1'))):
        x = 130 + 600 * i
        g = C.seg(t, v.at(key) - 0.5, v.at(key) + 0.3)
        C.slope(d, x, 760, 480, pm, col, 4.3, grow=g, fillop=1)
        a = C.ramp(t, v.at(key) - 0.5)
        C.text(d, (x + 240, 250), name, 64, kind='serif', anchor='mm', a=a)
        C.text(d, (x + 240, 370), frac, 160, col if col != C.MUTED else C.WHITE, 'black', 'mm', a=a)
    C.text(d, (40, 168), 'いちばんきつい坂。高さを強調した模式図', C.MIN, C.SOFT, anchor='lm')
    if t >= L[12]:
        a = C.ramp(t, L[12] + 0.3)
        d.rounded_rectangle((1300, 206, 1850, 784), 14, outline=C.rgba(C.OLD, a), width=8)
        C.text(d, (960, 855), 'ゆるい坂 + 電気機関車 → たくさん運べる', 80, C.WHITE, 'black', 'mm', a=C.ramp(t, v.at('比べものにならない') - 0.5))
    return im


def gate(t, s):
    """2 つの輪は、近道の入口。地図から輪の地形へ。"""
    cam = S.wide_cam(0.082 * (1 + 0.006 * s), tilt=64, az=40 + s)
    im, d = S.wide_base(cam)
    for i, p in enumerate(S.loops_xy(cam)):
        C.ring(im, p[0], p[1], 56 + 8 * math.sin(s * 5 + i), C.WHITE, 8)
    C.bignum(C.draw(im), 960, 300, '近道の入口', 170, a=C.ramp(t, v.at('近道の') - 0.3))
    C.exag_tag(C.draw(im), 2)
    return im


SRC = f'{C.CREDIT_JSCE}  |  海岸線: 国土数値情報（国土交通省）を加工'
if __name__ == '__main__':
    C.chapter(5, 'トンネルの前は、どこを回っていた？', [
        (0, detour, SRC), (L[5], usui, f'碓氷峠 66.7‰: Wikipedia「碓氷峠」  |  {SRC}'), (L[7], hours, f'{C.CREDIT_NIIGATA}  |  海岸線: 国土数値情報（国土交通省）を加工'),
        (L[8], opened, SRC), (L[9], shorter, f'{C.CREDIT_JSCE}  |  7時間ほど: 土木学会関東支部新潟会'),
        (L[11], grades, C.CREDIT_JSCE), (L[13], gate, C.CREDIT_MAP)], v)
