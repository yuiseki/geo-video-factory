"""関ケ原は特別ではなかった: 名古屋〜京都 1.29 倍、東京〜名古屋 1.28 倍。まっすぐの線は富士山の北と南アルプスを通る。

  python3 body/ch05/render.py            body/ch05/candidates/ch05.mp4 を書き出す
  python3 body/ch05/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch05.jpg)
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(5)
t_129 = v.at('名古屋と京都のあいだは、1.29倍')
t_tn = v.at('東京と名古屋のあいだは、まっすぐ') - 0.4
t_268 = v.at('まっすぐ結ぶと268キロ')
t_128 = v.at('倍率は、1.28倍')
t_same = v.at('関ケ原は、特別な遠回り')
t_alps = v.at('東京と名古屋をまっすぐ結ぶ線は')
t_high = v.at('地面のいちばん高い所')
t_kato = v.at('1961年、国鉄の')
t_line = v.at('東京と大阪を一直線に')
t_402 = v.at('この動画で計算した直線')
t_end = v.at('東海道新幹線は、富士山と南アルプスを')

AREA = (700, 150, 1880, 900)
ALL = C.fit(135.0, 33.9, 140.3, 36.4, AREA)
TN = C.fit(136.5, 34.3, 140.1, 36.2, (880, 150, 1860, 900))  # 京都へ続く線が、左の数字にかからない位置
ST = lambda n: C.station('東海道', n)
P = np.array(C.profiles()['東京〜名古屋']['profile'])
FUJI, AKAISHI, SUZUKA, ISE, GOKO = (138.7274, 35.3606), (138.2, 35.45), (136.42, 35.05), (136.85, 34.78), (138.75, 35.50)


def ends(d, cam, names=('東京', '名古屋', '京都', '新大阪'), a=1.0):
    for n in names:
        C.place(d, cam, ST(n), n, 'u' if n in ('東京', '京都') else 'd', a, r=11)


def recap(t, s):
    """名古屋〜京都 1.29 倍。同じ新幹線の東京〜名古屋を測る。268 km、342 km、1.28 倍。"""
    cam = C.move(ALL, TN, C.ease((t - t_tn) / 2.0)) if t >= t_tn else C.drift(ALL, s / t_tn, 0.03)
    a = C.shot('tokai', cam, 0.92)
    C.line(a, C.xy(cam, C.between('東海道')), C.DIM, 8)
    C.detour(a, cam, '東海道', '名古屋', '京都', 1, 1, 0.9 if t < t_tn else 0.5, 12)
    if t >= t_tn:
        C.detour(a, cam, '東海道', '東京', '名古屋', C.ease((t - t_268) / 1.5), max(C.ease((t - t_tn - 0.3) / 3.0), 0.02), C.ramp(t, t_128, 0.8), 12)
    im = C.pil(a)
    C.left_shade(im, 700, 0.66)
    d = C.draw(im)
    ends(d, cam, ('東京', '名古屋', '京都', '新大阪') if t < t_tn + 0.6 else ('東京', '名古屋'))
    if t_tn <= t < t_128:  # 東京〜名古屋の長さを出す間は、関ケ原の区間の倍率を下げる
        C.text(d, (80, 190), '東京 〜 名古屋', 72, C.WHITE, 'black', 'lm', C.ramp(t, t_tn + 0.3), 5)
        C.number(d, (80, 500), C.count((t - t_268 - 0.5) / 0.9, 268), 'km', 170, C.WHITE, C.ramp(t, t_268 + 0.5), label='まっすぐ')
        q = v.at('線路は、342キロ')
        C.number(d, (80, 780), C.count((t - q - 0.2) / 0.9, 342), 'km', 170, C.TRACK, C.ramp(t, q + 0.2), label='線路')
    else:
        C.text(d, (80, 180), '名古屋 〜 京都（関ケ原）', 56, C.WHITE, 'black', 'lm', 1, 5)
        C.number(d, (80, 370), C.count((t - t_129 - 0.2) / 0.8, 1.29, '{:.2f}'), '倍', 170, C.TRACK, C.ramp(t, t_129 + 0.2))
    if t >= t_128:
        C.text(d, (80, 480), '東京 〜 名古屋', 56, C.WHITE, 'black', 'lm', 1, 5)
        C.number(d, (80, 670), C.count((t - t_128 - 0.2) / 0.8, 1.28, '{:.2f}'), '倍', 170, C.TRACK, C.ramp(t, t_128 + 0.2))
        C.text(d, (80, 800), 'ほとんど同じ', 80, C.WHITE, 'black', 'lm', C.ramp(t, v.at('ほとんど同じです')), 6)
    return im


def same(t, s):
    """2 つの区間の倍率を、棒で並べる。関ケ原は特別ではない。"""
    im = C.backdrop()
    d = C.draw(im)
    k = 900
    g = C.ease(s / 0.8)
    rows = [('名古屋 〜 京都（関ケ原）', 1.29), ('東京 〜 名古屋', 1.28), ('東海道新幹線の全線', 1.28)]
    for i, (n, r) in enumerate(rows):
        y = 180 + 180 * i
        q = 1 if i < 2 else C.ramp(s, 1.4)
        C.text(d, (140, y), n, 56, C.WHITE, 'black', 'lm', q)
        C.bar(d, 140, y + 44, r * k * g, 84, C.TRACK, q, '', f'{r:.2f}倍', 64)
        if q > 0.9:
            C.bar_runner(d, 140, y + 44, r * k * g, 84, s, 700)
    d.line((140 + k, 220, 140 + k, 680), fill=C.rgba(C.WHITE), width=4)
    C.text(d, (140 + k, 720), '1倍（まっすぐ）', 56, C.SOFT, 'sans', 'mm')
    C.text(d, (W / 2, 840), '関ケ原は、特別な遠回りではなかった', 80, C.WHITE, 'black', 'mm', C.ramp(s, 0.6))
    return im


def mountains(t, s):
    """東京〜名古屋のまっすぐの線。富士山の北を通り、南アルプスを横切る。断面で最高およそ 2,500 m。"""
    cam = C.drift(C.fit(136.6, 34.5, 140.0, 36.1, (100, 130, 1820, 560)), s / (t_kato - t_alps), 0.04)
    a = C.shot('tokai', cam, 0.95)
    C.above(a, 'tokai', cam, 1500, C.PEAK, 0.75)
    C.detour(a, cam, '東海道', '東京', '名古屋', C.ease(s / 2.5), 1, 0, 10)
    im = C.pil(a)
    C.shade(im, (0, 560, W, 1000), 0.9, 60)
    d = C.draw(im)
    ends(d, cam, ('東京', '名古屋'))
    C.place(d, cam, FUJI, '富士山', 'd', C.ramp(t, v.at('富士山の北')), 56, C.WHITE, r=10, dx=-34)
    C.place(d, cam, AKAISHI, '南アルプス', 'u', C.ramp(t, v.at('南アルプスを横切り')), 56, C.WHITE, r=0, dy=-22)
    box = (300, 640, 1620, 840)
    f = C.ease((s - 1.0) / 3.0)
    X, Y = C.profile(d, box, P[::-1, 0].max() - P[::-1, 0], P[::-1, 1], f, 3200, ticks=(1000, 2000))
    if f >= 1 and t < t_high:
        C.sweep(d, X, Y, P[::-1, 0].max() - P[::-1, 0], P[::-1, 1], s - 4.0, 8.0)
    C.text(d, (300, 878), '名古屋', 56, C.WHITE, 'black', 'mm')
    C.text(d, (1620, 878), '東京', 56, C.WHITE, 'black', 'mm')
    q = C.ramp(t, t_high + 0.6)
    i = int(P[:, 1].argmax())
    xx = X(P[:, 0].max() - P[i, 0])
    C.number(d, (xx + 40, 700), '約2,500', 'm', 160, C.PEAK, q)
    C.text(d, (960, 878), '断面は模式図（高さを強調）', 56, C.SOFT, 'sans', 'mm')
    return im


def kato(t, s):
    """1961 年の加藤一郎の講演。東京と大阪を一直線に結ぶ線が、通る所。"""
    cam = C.drift(C.fit(135.0, 33.9, 140.3, 36.4, (100, 130, 1820, 640)), s / (t_end - t_kato), 0.04)
    a = C.shot('tokai', cam, 0.8)
    C.above(a, 'tokai', cam, 1500, C.PEAK, 0.6)
    C.line(a, C.xy(cam, C.between('東海道')), C.DIM, 8)
    e = C.xy(cam, C.chord('東海道'))
    f = C.clamp((t - t_line) / (t_402 - t_line - 1.5))
    head = C.line(a, e, C.WHITE, 9, max(f, 0.01), C.DASH)
    if 0 < f < 1:
        C.dot(a, *head, 13, C.WHITE)
    elif f >= 1:
        C.tracer(a, e, t - t_402 + 1.5, 0.25, 13)
    im = C.pil(a)
    C.shade(im, (0, 640, W, 1000), 0.92, 60)
    d = C.draw(im)
    ends(d, cam, ('東京', '新大阪'))
    C.place(d, cam, GOKO, '富士五湖', 'u', C.ramp(t, v.at('富士五湖の下')), 56, C.WHITE, r=9)
    C.place(d, cam, AKAISHI, '南アルプス', 'd', C.ramp(t, v.at('南アルプスを横断')), 56, C.WHITE, r=0, dy=42)
    C.place(d, cam, SUZUKA, '鈴鹿山脈', 'u', C.ramp(t, v.at('鈴鹿山脈をトンネル')), 56, C.WHITE, r=0, dy=-26)
    if t < t_402:
        C.text(d, (120, 690), '1961年の講演　国鉄新幹線総局 計画審議室長 加藤一郎', 56, C.SOFT, 'sans', 'lm', C.ramp(s, 0.4))
        C.text(d, (120, 780), '「東京‐大阪間を一直線に結べば約400kmとなるが」', 64, C.WHITE, 'serif', 'lm', C.ramp(t, t_line))
        C.text(d, (120, 868), '「実際には路線とならない」', 64, C.WHITE, 'serif', 'lm', C.ramp(t, v.at('実際には路線にならない')))
    else:  # 引用を下げて、講演の数とこの動画の数を並べる
        C.number(d, (120, 890), '約400', 'km', 180, C.SOFT, label='1961年の講演')
        C.number(d, (1000, 890), '402', 'km', 180, C.WHITE, C.ramp(t, t_402 + 0.3), label='この動画で計算した直線')
    return im


def south(t, s):
    """東海道新幹線は、山を南の海沿いへよけた。関ケ原は、最後の 1 つ。"""
    cam = C.drift(ALL, s / 9, 0.05)
    a = C.shot('tokai', cam, 0.95)
    C.above(a, 'tokai', cam, 1500, C.PEAK, 0.7)
    p = C.detour(a, cam, '東海道', '東京', '新大阪', 1, 1, 0.5, 12)
    C.dot(a, *C.cut(p, 0, C.ease(s / 6.0))[-1], 14, C.WHITE)
    im = C.pil(a)
    C.left_shade(im, 700, 0.62)
    d = C.draw(im)
    ends(d, cam, ('東京', '新大阪'))
    C.place(d, cam, FUJI, '富士山', 'u', 1, 56, C.WHITE, r=9, dy=-44)
    C.place(d, cam, AKAISHI, '南アルプス', 'l', 1, 56, C.WHITE, r=0, dy=-34)
    C.place(d, cam, (136.4666, 35.3633), '関ケ原', 'u', C.ramp(t, v.at('関ケ原は、そのよけ方')), 56, C.WHITE, r=11)
    C.text(d, (80, 300), '山を、南の', 80, C.WHITE, 'black', 'lm', 1, 6)
    C.text(d, (80, 400), '海沿いへよけた', 80, C.TRACK, 'black', 'lm', 1, 6)
    q = C.ramp(t, v.at('関ケ原は、そのよけ方'))
    C.text(d, (80, 600), '関ケ原は', 80, C.WHITE, 'black', 'lm', q, 6)
    C.text(d, (80, 700), '最後の 1 つ', 96, C.WHITE, 'black', 'lm', C.ramp(t, v.at('最後の1つ')), 6)
    return im


M, N = C.CREDIT_MAP, f'{C.CALC}  |  {C.OSM}  |  {C.GSI}'
C.chapter(5, '関ケ原の遠回りは、全国で何番目？', [
    (0, recap, N), (t_same, same, C.CALC), (t_alps, mountains, f'断面: 東京駅と名古屋駅を結ぶ直線の下の標高  |  {M}'),
    (t_kato, kato, f'電気学会雑誌 81巻879号（1961年12月）加藤一郎「国鉄東海道新幹線計画について」  |  {M}'), (t_end, south, M)], v)
