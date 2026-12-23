"""関ケ原の雪 (名古屋 12 cm、関ケ原 131 cm、京都 15 cm) と、3 つの通説を当時の資料で確かめる。

  python3 body/ch04/render.py            body/ch04/candidates/ch04.mp4 を書き出す
  python3 body/ch04/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch04.jpg)
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(4)
t_jma = v.at('気象庁の平年値で')
t_nagoya = v.at('名古屋が12センチ')
t_seki = v.at('そのあいだにある関ケ原')
t_wind = v.at('冬の季節風が')
t_myth = v.at('関ケ原の遠回りには')
t_m1 = v.at('1つ目の説')
t_m1a = v.at('工期を5年とする目標')
t_m1b = v.at('その10か月あと') + 1.6
t_m2 = v.at('2つ目の説')
t_m2a = v.at('1964年の国会で')
t_m2b = v.at('大野伴睦は、北回り')
t_m3 = v.at('3つ目の説')
t_m3a = v.at('JR東海は')
t_m3b = v.at('濡れた雪は')

AREA = (700, 150, 1880, 900)
NK = C.fit(135.4, 34.75, 137.2, 35.9, AREA)
PL = {'名古屋': ((136.965, 35.1667), 12), '関ケ原': ((136.4667, 35.3633), 131), '京都': ((135.7317, 35.0133), 15)}
RNG = np.random.default_rng(1964).random((420, 3))
PATH = np.array([(135.72, 35.72), (135.95, 35.52), (136.2, 35.4), (136.47, 35.36), (136.72, 35.3), (136.95, 35.22)])


def snow_bars(d, cam, t):
    for n, t0 in (('名古屋', t_nagoya), ('京都', v.at('京都が15センチ')), ('関ケ原', t_seki)):
        (lon, lat), cm = PL[n]
        x, y = C.xy(cam, (lon, lat))
        q = C.ramp(t, t0 + 0.2)
        if q <= 0.01:
            continue
        hgt = cm * 2.4 * C.ease((t - t0 - 0.2) / 0.9)
        d.rectangle((x - 26, y - hgt, x + 26, y), fill=C.rgba(C.SNOW, q))
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=C.rgba(C.WHITE, q))
        C.text(d, (x, y + 48), n, 56, C.WHITE, 'black', 'mm', q, 6)
        C.text(d, (x, y - hgt - 44), f'{cm * C.ease((t - t0 - 0.2) / 0.9):.0f} cm', 60, C.SNOW, 'black', 'mm', q, 6)


def snow(t, s):
    """線路に沿った 3 つの町の、1 年の降雪の深さの合計。棒の軸は 0 から。"""
    cam = C.drift(NK, s / (t_myth - 0), 0.05)
    a = C.shot('nagoya', cam, 0.9)
    p_ = C.xy(cam, C.between('東海道', '名古屋', '京都'))
    C.line(a, p_, C.TRACK, 9)
    C.dot(a, *C.cut(p_, 0, (s * 0.14) % 1)[-1], 11, C.WHITE)
    if t >= t_wind:  # 若狭湾から琵琶湖の上を通って、切れ目へ吹き込む風 (模式)
        u = (t - t_wind)
        for ph, off, sz in RNG:
            f = (u * 0.28 + ph) % 1
            pt = C.xy(cam, C.cut(PATH, 0, f)[-1])
            wob = (off - 0.5) * 90 * (1 - 0.6 * math.exp(-((f - 0.55) / 0.12) ** 2))
            C.dot(a, pt[0] + wob * 0.5, pt[1] + wob, 3 + 3 * sz, C.SNOW, 0)
    for k_, (n_, ((lon, lat), cm)) in enumerate(PL.items()):  # 降る雪の粒 (数は降雪の深さに合わせた模式)
        if t >= (t_nagoya if n_ != '関ケ原' else t_seki):
            x_, y_ = C.xy(cam, (lon, lat))
            for ph, off, sz in RNG[k_ * 100:k_ * 100 + max(3, round(cm * 0.6))]:
                f_ = (s * (0.25 + 0.2 * sz) + ph) % 1
                C.dot(a, x_ + (off - 0.5) * 230 + 30 * math.sin(f_ * 6 + ph * 9), y_ - 330 + 330 * f_, 3 + 3 * sz, C.SNOW, 0)
    im = C.pil(a)
    C.left_shade(im, 700, 0.62)
    d = C.draw(im)
    snow_bars(d, cam, t)
    C.text(d, (80, 170), '1年に降る雪の', 56, C.WHITE, 'black', 'lm', C.ramp(t, t_jma), 5)
    C.text(d, (80, 242), '深さの合計', 56, C.WHITE, 'black', 'lm', C.ramp(t, t_jma), 5)
    C.text(d, (80, 314), '気象庁の平年値', 56, C.SOFT, 'sans', 'lm', C.ramp(t, t_jma), 5)
    if t < t_wind:
        q = v.at('名古屋の11倍')
        C.number(d, (80, 660), C.count((t - q) / 0.8, 11), '倍', 260, C.SNOW, C.ramp(t, q), label='関ケ原は、名古屋の')
    else:
        C.place(d, cam, (135.72, 35.66), '若狭湾', 'l', C.ramp(t, v.at('若狭湾から')), 56, C.SOFT, r=0)
        C.place(d, cam, (136.08, 35.26), '琵琶湖', 'd', C.ramp(t, v.at('琵琶湖の上')), 56, C.SOFT, r=0)
        C.text(d, (80, 470), '冬の季節風が', 80, C.SNOW, 'black', 'lm', 1, 6)
        C.text(d, (80, 580), '切れ目へ吹き込む', 80, C.WHITE, 'black', 'lm', C.ramp(t, v.at('この切れ目へ')), 6)
    return im


MYTHS = [('オリンピックのために鈴鹿をあきらめた', t_m1), ('大野伴睦が線路を曲げさせた', t_m2), ('水をまいて雪を溶かしている', t_m3)]


def intro(t, s):
    """よく語られる説が 3 つ。"""
    cam = C.drift(NK, 1 + s / 8, 0.05)
    a = C.shot('nagoya', cam, 0.4)
    p_ = C.xy(cam, C.between('東海道', '名古屋', '京都'))
    C.line(a, p_, C.DIM, 9)
    C.dot(a, *C.cut(p_, 0, (s * 0.2) % 1)[-1], 11, C.TRACK)
    im = C.pil(a)
    d = C.draw(im)
    C.text(d, (W / 2, 240), '関ケ原の遠回りの、よく語られる説', 80, C.WHITE, 'black', 'mm')
    n = C.count(s / 1.2, 3)
    C.number(d, (W / 2, 620), n, 'つ', 330, C.TRACK, 1, 'm')
    C.text(d, (W / 2, 790), '当時の資料で、1つずつ確かめる', 80, C.WHITE, 'black', 'mm', C.ramp(s, 1.8))
    return im


def title(d, i):
    C.text(d, (100, 180), f'説 {i + 1}', 72, C.TRACK, 'black', 'lm')
    C.text(d, (290, 180), f'「{MYTHS[i][0]}」', 72, C.WHITE, 'black', 'lm')


def olympic(t, s):
    """年表: 工期 5 年の答申 (1958 年 7 月) は、開催決定 (1959 年 5 月) の 10 か月前。"""
    im = C.backdrop()
    d = C.draw(im)
    title(d, 0)
    kx = 205 + 28 * C.clamp(s / (t_m2 - t_m1))  # 年表は、場面のあいだ、ゆっくり伸び続ける
    x = lambda year: 200 + (year - 1958) * kx
    y = 520
    d.line((x(1958), y, x(1965) - 60, y), fill=C.rgba(C.MUTED), width=6)
    for yr in range(1958, 1965):
        d.line((x(yr), y - 14, x(yr), y + 14), fill=C.rgba(C.MUTED), width=4)
        C.text(d, (x(yr), y + 58), str(yr), 56, C.SOFT, 'sans', 'mm')
    # 時間が流れる印。語りに合わせて進み、場面のあいだ、動き続ける
    now = float(np.interp(t, [t_m1, t_m1a + 0.5, v.at('その10か月あと') + 0.8, t_m2 - 0.3], [1958.0, 1958.52, 1959.40, 1964.75]))
    d.line((x(1958), y, x(now), y), fill=C.rgba(C.WHITE), width=6)
    d.polygon([(x(now), y - 26), (x(now) + 22, y), (x(now), y + 26)], fill=C.rgba(C.WHITE))
    ev = [(1958 + 6.2 / 12, '答申「工期は概ね5年」', '1958年7月', C.TRACK, t_m1a, -1), (1959 + 4.8 / 12, '東京オリンピックの開催決定', '1959年5月', C.WHITE, v.at('東京オリンピックの開催が決まった'), 1),
          (1964 + 9 / 12, '開業', '1964年10月', C.SOFT, t_m1b, -1)]
    for yr, name, when, col, t0, side in ev:
        q = C.ramp(t, t0)
        if q <= 0.01:
            continue
        d.ellipse((x(yr) - 18, y - 18, x(yr) + 18, y + 18), fill=C.rgba(col, q))
        y_when, y_name = (y - 235, y - 165) if side < 0 else (y + 220, y + 150)
        d.line((x(yr), y + 18 * side, x(yr), y_when + 28 * side), fill=C.rgba(col, q), width=4)
        an = 'lm' if yr < 1963 else 'rm'
        C.text(d, (x(yr) + (24 if an == 'lm' else -24), y_name), name, 56, col, 'black', an, q)
        C.text(d, (x(yr) + (24 if an == 'lm' else -24), y_when), when, 56, C.SOFT, 'sans', an, q)
    q = C.ramp(t, v.at('その10か月あと'))
    x0, x1 = x(1958 + 6.2 / 12), x(1959 + 4.8 / 12)
    d.line((x0, y, x0 + (x1 - x0) * C.ease((t - v.at('その10か月あと')) / 0.8), y), fill=C.rgba(C.EXTRA, q), width=16)
    C.text(d, (x0 + 24, y - 75), '10か月', 80, C.EXTRA, 'black', 'lm', q)
    C.text(d, (W / 2, 850), '工期 5 年の目標は、開催の決定より先にあった', 80, C.WHITE, 'black', 'mm', C.ramp(t, v.at('その10か月あと') + 0.3))  # 場面の終わりまで 2 秒あまり読ませる
    return im


def ohno(t, s):
    """1964 年の国会: 大野伴睦は、国鉄の計画どおりでよいと、あいだに入った側。"""
    cam = C.drift(C.fit(136.3, 35.1, 137.1, 35.6, (40, 150, 1880, 900)), s / (t_m3 - t_m2), 0.3)
    a = C.shot('nagoya', cam, 0.5 if t >= t_m2a - 0.2 else 0.9)
    p_ = C.xy(cam, C.between('東海道', '名古屋', '京都'))
    C.line(a, p_, C.TRACK, 11)
    C.dot(a, *C.cut(p_, 0, 0.45 + 0.5 * ((s * 0.12) % 1))[-1], 13, C.WHITE)
    im = C.pil(a)
    d = C.draw(im)
    title(d, 1)
    if t < t_m2a - 0.2:
        C.place(d, cam, C.station('東海道', '岐阜羽島'), '岐阜羽島', 'd', 1, r=12)
        C.place(d, cam, (136.7566, 35.4095), '岐阜', 'u', 1, 56, C.SOFT, r=12)
        C.place(d, cam, C.station('東海道', '名古屋'), '名古屋', 'r', 1, r=12)
    else:
        q0 = C.ramp(t, t_m2a)
        C.quote(d, (110, 260, 1810, 740), ['「全く事実と逆である」', '「国鉄の計画のとおり技術的にぎりぎりの線まで', '　北へ上げるだけでよろしい」（大野伴睦の言葉として）'],
                '1964年6月2日 衆議院予算委員会　国鉄副総裁 磯崎叡の答弁', [C.ramp(t, v.at('事実は逆だ')) if q0 > 0.5 else q0 * 0.02 + 0.02, C.ramp(t, v.at('国鉄の計画どおりでよい')), C.ramp(t, v.at('国鉄の計画どおりでよい'))])
        C.text(d, (W / 2, 836), '答弁では、大野伴睦は国鉄の計画のほうに付いた', 80, C.WHITE, 'black', 'mm', C.ramp(t, v.at('あいだに入った側')), 6)
    return im


def sprinkler(t, s):
    """模式図: 乾いた雪は舞い上がって床下に付き、落ちて石をはね上げる。濡れた雪は舞い上がりにくい。"""
    im = C.backdrop()
    d = C.draw(im)
    title(d, 2)
    wet = t >= t_m3b - 0.2
    for k, (cx, name, col, on) in enumerate(((500, '乾いた雪', C.WHITE, True), (1420, '濡らした雪', C.SNOW, t >= t_m3a))):
        q = 1.0 if on else 0.25
        y0 = 690
        d.rectangle((cx - 380, y0, cx + 380, y0 + 14), fill=C.rgba(C.MUTED, q))
        d.rectangle((cx - 380, y0 - 26, cx + 380, y0), fill=C.rgba(col, 0.9 * q))
        bx = cx - 300 + ((s * 260 + k * 150) % 600) - 300 + 300
        d.rounded_rectangle((bx - 170, y0 - 190, bx + 170, y0 - 60), 26, fill=C.rgba(C.SOFT, q))
        d.rectangle((bx - 150, y0 - 60, bx + 150, y0 - 40), fill=C.rgba(C.MUTED, q))
        C.text(d, (cx, 310), name, 64, col, 'black', 'mm', q)
        if k == 0:
            for ph, off, sz in RNG[:90]:
                life = (s * 0.9 + ph) % 1
                x = bx - 160 + off * 320 - life * 120
                y = y0 - 30 - math.sin(life * 3.1) * (60 + 90 * sz)
                d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=C.rgba(C.WHITE, 0.9))
            C.text(d, (cx, 390), '列車の風で舞い上がる', 56, C.WHITE, 'sans', 'mm')
            q2 = C.ramp(t, v.at('雪が車両の下に'))
            C.text(d, (cx, 765), '車両の下に付いて固まり、落ちて', 56, C.WHITE, 'sans', 'mm', q2)
            C.text(d, (cx, 840), '線路の石をはね上げる', 56, C.TRACK, 'black', 'mm', q2)
        elif on:
            if t < t_m3b:
                for i in range(7):  # スプリンクラーの水
                    xx = cx - 330 + i * 110
                    g = (s * 1.5 + i * 0.3) % 1
                    d.arc((xx - 60 * g, y0 - 30 - 110 * g, xx + 60 * g, y0 - 30 + 30), 180, 360, fill=C.rgba(C.SNOW, 1 - g), width=5)
            C.text(d, (cx, 390), '舞い上がりにくい', 56, C.SNOW, 'black', 'mm', C.ramp(t, t_m3b))
            C.text(d, (cx, 765), 'スプリンクラーの役目は', 56, C.WHITE, 'sans', 'mm', C.ramp(t, v.at('雪を濡らすこと')))
            C.text(d, (cx, 840), '「雪を濡らす」', 56, C.SNOW, 'black', 'mm', C.ramp(t, v.at('雪を濡らすこと')))
    d.line((W / 2, 290, W / 2, 860), fill=C.rgba(C.MUTED), width=3)
    C.text(d, (W - 60, 310), '模式図', 56, C.SOFT, 'sans', 'rm')
    return im


def progress(t):
    if t >= t_m1:
        return (1 + (t >= t_m2) + (t >= t_m3), 3, '説')


M = C.CREDIT_MAP
C.chapter(4, '関ケ原の雪と、3つの通説は本当か？', [
    (0, snow, f'降雪の深さの合計: 気象庁の平年値（名古屋・京都 1991〜2020年、関ケ原 1997〜2020年）  |  雪の粒と風は模式図  |  {M}'),
    (t_myth, intro, M),
    (t_m1, olympic, '答申: 日本国有鉄道幹線調査会（1958年7月7日）、神奈川県立公文書館の解説パンフレットによる  |  開催決定: 1959年5月26日'),
    (t_m2, ohno, f'国会会議録 第46回国会 衆議院予算委員会 第20号  |  {M}'),
    (t_m3, sprinkler, 'JR東海ニュースリリース（2020年12月9日）「東海道新幹線の雪害対策における新型スプリンクラーによる散水の試行について」')], v, progress)
