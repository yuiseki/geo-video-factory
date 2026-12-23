"""長野と富山: まっすぐ 87 km に、線路 169 km。1.94 倍。飛騨山脈を日本海へ回る。

  python3 body/ch02/render.py            body/ch02/candidates/ch02.mp4 を書き出す
  python3 body/ch02/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch02.jpg)
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(2)
t_nt = v.at('長野駅と、富山駅')
t_87 = v.at('長野と富山をまっすぐ結ぶと')
t_169 = v.at('ところが、北陸新幹線の線路')
t_194 = v.at('倍率は、1.94倍')
t_82 = v.at('遠回りは82キロ')
t_why = v.at('なぜ、北陸新幹線は')
t_alps = v.at('長野と富山のあいだには')
t_prof = v.at('まっすぐ結んだ線の下の地面')
t_41 = v.at('87キロのうち41キロ')
t_sea = v.at('北陸新幹線は、この山脈を')
t_plan = v.at('1973年に国が決めた')
t_both = v.at('富山市の近く') + 0.9  # 場面の終わりまで 1.5 秒より長く読ませる
t_next = v.at('では、雪で有名な関ケ原')

WIDE = C.fit(135.6, 35.3, 139.5, 37.4, (1000, 150, 1880, 900))
NT = C.fit(136.85, 36.2, 138.55, 37.35, (980, 150, 1880, 900))
NAG, TOY, UEDA = C.station('北陸', '長野'), C.station('北陸', '富山'), C.station('北陸', '上田')
P = np.array(C.profiles()['長野〜富山']['profile'])


def names(d, cam, a=1.0, ueda=0.0):
    C.place(d, cam, NAG, '長野', 'r', a, r=12)
    C.place(d, cam, TOY, '富山', 'l', a, r=12)
    C.place(d, cam, UEDA, '上田', 'r', ueda, r=12)


def find(t, s):
    """北陸新幹線の全体から、長野と富山の間へ寄る。"""
    cam = C.move(WIDE, C.fit(136.3, 35.9, 139.2, 37.5, (1000, 150, 1880, 900)), C.ease(s / (t_87 - 0.5)))
    a = C.shot('hokuriku', cam, 0.92)
    C.line(a, C.xy(cam, C.between('北陸')), C.DIM, 9)
    q = C.ramp(t, t_nt - 0.2, 0.8)
    C.line(a, C.xy(cam, C.between('北陸', '長野', '富山')), C.mix(C.DIM, C.TRACK, q), 13)
    im = C.pil(a)
    C.left_shade(im, 1000, 0.6)
    d = C.draw(im)
    C.place(d, cam, NAG, '長野', 'r', q, r=12)
    C.place(d, cam, TOY, '富山', 'l', q, r=12)
    C.place(d, cam, C.station('北陸', '高崎'), '高崎', 'd', 1, 56, C.SOFT, r=9)
    C.place(d, cam, C.station('北陸', '敦賀'), '敦賀', 'r', 1 - C.ramp(s, 4.0), 56, C.SOFT, r=9)  # 寄ると字幕の裏へ入るので、先に消す
    C.text(d, (90, 240), '北陸新幹線の遠回り', 80, C.TRACK, 'black', 'lm', 1, 6)
    C.text(d, (90, 340), '+196 km は', 80, C.EXTRA, 'black', 'lm', 1, 6)
    C.text(d, (90, 520), '長野 〜 富山', 110, C.WHITE, 'black', 'lm', q, 8)
    C.text(d, (90, 650), 'に集まっている', 80, C.WHITE, 'black', 'lm', q, 6)
    return im


def numbers(t, s):
    """まっすぐ 87 km、線路 169 km、1.94 倍、+82 km、19 分。"""
    cam = C.drift(NT, s / (t_why - t_87), 0.05)
    a = C.shot('nagano', cam, 0.92)
    fc = C.ease((t - t_87 - 0.2) / 1.6)
    ft = C.ease((t - t_169 - 0.2) / 2.6)
    p = C.detour(a, cam, '北陸', '長野', '富山', max(fc, 0.02), ft, C.ramp(t, t_82, 0.8), 13)
    if t >= t_82:
        C.dot(a, *C.cut(p, 0, ((t - t_82) / 5.5) % 1)[-1], 13, C.WHITE)
    im = C.pil(a)
    C.left_shade(im, 980, 0.7)
    d = C.draw(im)
    names(d, cam)
    C.number(d, (90, 340), C.count((t - t_87 - 0.5) / 1.1, 87), 'km', 160, C.WHITE, C.ramp(t, t_87 + 0.5), label='まっすぐ結ぶと')
    if t < t_169:
        q = C.ramp(t, v.at('東京から熱海'))
        k = 7.4
        C.text(d, (90, 480), '東京 〜 熱海の線路 95 km', 56, C.SOFT, 'black', 'lm', q, 5)
        C.bar(d, 90, 520, 95 * k, 70, C.MUTED, q)
        C.text(d, (90, 670), '長野 〜 富山 87 km', 56, C.WHITE, 'black', 'lm', q, 5)
        C.bar(d, 90, 710, 87 * k, 70, C.WHITE, q)
    C.number(d, (540, 340), C.count((t - t_169 - 0.6) / 1.6, 169), 'km', 160, C.TRACK, C.ramp(t, t_169 + 0.6), label='線路')
    if t < t_82:
        C.number(d, (90, 640), C.count((t - t_194 - 0.3) / 1.0, 1.94, '{:.2f}'), '倍', 250, C.TRACK, C.ramp(t, t_194 + 0.3))
        C.text(d, (96, 750), 'ほぼ 2 倍の線路', 80, C.WHITE, 'black', 'lm', C.ramp(t, v.at('ほぼ2倍の線路')), 6)
    else:
        C.number(d, (90, 605), '+' + C.count((t - t_82 - 0.2) / 1.0, 82), 'km', 190, C.EXTRA, label='遠回り')
        q = v.at('時速260キロ')
        C.text(d, (96, 690), '時速 260 km で走り続けても', 56, C.WHITE, 'black', 'lm', C.ramp(t, q), 5)
        C.number(d, (90, 890), '約' + C.count((t - q - 1.2) / 1.0, 19), '分', 170, C.WHITE, C.ramp(t, q + 1.2))
    return im


def alps(t, s):
    """なぜ回るのか。長野と富山の間の、標高 2000 m より上の所を塗る。"""
    cam = C.move(C.fit(136.85, 36.05, 138.65, 37.35, (980, 150, 1880, 900)), C.fit(137.0, 36.2, 138.4, 37.1, (700, 150, 1880, 900)), C.ease(s / (t_prof - t_why)))
    a = C.shot('nagano', cam, 0.95)
    C.above(a, 'nagano', cam, 2000, C.PEAK, 0.8 * C.ramp(t, t_alps, 1.0))
    C.detour(a, cam, '北陸', '長野', '富山', 1, 1, 0, 11)
    C.tracer(a, C.xy(cam, C.between('北陸', '長野', '富山')), s, 0.15)
    im = C.pil(a)
    C.left_shade(im, 700, 0.6)
    d = C.draw(im)
    names(d, cam)
    C.text(d, (90, 300), 'なぜ、ここまで', 80, C.WHITE, 'black', 'lm', 1, 6)
    C.text(d, (90, 400), '回るのか？', 80, C.WHITE, 'black', 'lm', 1, 6)
    q = C.ramp(t, t_alps + 0.8)
    C.place(d, cam, (137.62, 36.52), '飛騨山脈（北アルプス）', 'd', q, 64, C.WHITE, r=0)
    d.rectangle((90, 560, 140, 610), fill=C.rgba(C.PEAK, q))
    C.text(d, (160, 585), '標高 2,000 m より上', 56, C.WHITE, 'black', 'lm', q, 5)
    return im


def section(t, s):
    """まっすぐの線の下の地面の断面。最高およそ 2,300 m、41 km が 1,000 m より上。"""
    im = C.backdrop()
    d = C.draw(im)
    box = (290, 330, 1700, 800)
    f = C.ease(s / 3.0)
    lv = 1000 if t >= t_41 - 0.3 else None
    X, Y = C.profile(d, box, P[:, 0], P[:, 1], f, 2800, level=lv, ticks=(1000, 2000))
    if f >= 1:
        C.sweep(d, X, Y, P[:, 0], P[:, 1], s - 3, 7.0, label=lv is None)
    C.text(d, (290, 855), '長野', 56, C.WHITE, 'black', 'mm')
    C.text(d, (1700, 855), '富山', 56, C.WHITE, 'black', 'mm', C.ramp(s, 2.6))
    C.text(d, (995, 855), 'まっすぐ結んだ線 87 km', 56, C.SOFT, 'sans', 'mm')
    i = int(P[:, 1].argmax())
    q = C.ramp(t, v.at('いちばん高い所は'))
    d.line((X(P[i, 0]), Y(P[i, 1]) - 6, X(P[i, 0]), 170), fill=C.rgba(C.WHITE, q), width=4)
    C.number(d, (X(P[i, 0]) + 30, 290), '約2,300', 'm', 160, C.WHITE, q)
    if lv:
        q = C.ramp(t, t_41 + 0.3)
        C.number(d, (1240, 560), C.count((t - t_41 - 0.3) / 1.0, 41), 'km', 170, C.PEAK, q, label='標高 1,000 m より上')
    C.text(d, (290, 180), '模式図（高さを強調）', 56, C.SOFT, 'sans', 'lm')
    return im


SEA = C.fit(136.7, 36.2, 138.7, 37.4, (700, 150, 1880, 900))


def coast(t, s):
    """山脈を貫かずに、日本海へ回る。"""
    cam = C.drift(SEA, s / (t_plan - t_sea), 0.05)
    a = C.shot('nagano', cam, 0.95)
    C.above(a, 'nagano', cam, 2000, C.PEAK, 0.8)
    p = C.detour(a, cam, '北陸', '長野', '富山', 1, 1, 0.5, 13)
    C.dot(a, *C.cut(p, 0, C.ease(s / 5.0))[-1], 14, C.WHITE)
    im = C.pil(a)
    C.left_shade(im, 700, 0.6)
    d = C.draw(im)
    names(d, cam)
    C.place(d, cam, (137.75, 37.22), '日本海', 'u', C.ramp(t, v.at('北の日本海')), 64, C.SOFT, r=0)
    C.place(d, cam, C.station('北陸', '糸魚川'), '糸魚川', 'd', C.ramp(t, v.at('海沿いを回って')), r=10)
    C.text(d, (90, 300), '山脈を', 80, C.PEAK, 'black', 'lm', 1, 6)
    C.text(d, (90, 400), '貫かずに', 80, C.WHITE, 'black', 'lm', 1, 6)
    C.text(d, (90, 560), '海沿いを回る', 80, C.TRACK, 'black', 'lm', C.ramp(t, v.at('海沿いを回って')), 6)
    return im


def plan(t, s):
    """1973 年の整備計画: 主な通り道は、長野市の近く、富山市の近く。"""
    cam = C.move(C.drift(SEA, 1, 0.05), C.drift(WIDE, s / (t_next - t_plan + 0.4), 0.16), C.ease(s / 3.0))
    a = C.shot('hokuriku', cam, 0.9)
    C.above(a, 'hokuriku', cam, 2000, C.PEAK, 0.8)
    C.line(a, C.xy(cam, C.between('北陸')), C.TRACK, 10)
    C.tracer(a, C.xy(cam, C.between('北陸')), s, 0.15)
    for p_, t0 in ((NAG, v.at('長野市の近く')), (TOY, v.at('富山市の近く'))):
        x, y = C.xy(cam, p_)
        r = 18 + 14 * C.ease((t - t0) / 0.5) * (1 if t < t_both else 0.6 + 0.4 * abs(np.sin((t - t_both) * 3)))
        if t >= t0:
            C.dot(a, x, y, r, C.WHITE)
    im = C.pil(a)
    C.left_shade(im, 1000, 0.72)
    d = C.draw(im)
    C.place(d, cam, NAG, '長野', 'r', C.ramp(t, v.at('長野市の近く')), 56, r=0, dx=30)
    C.place(d, cam, TOY, '富山', 'l', C.ramp(t, v.at('富山市の近く')), 56, r=0, dx=-30)
    C.text(d, (90, 220), '1973年 整備計画', 80, C.WHITE, 'serif', 'lm', C.ramp(s, 0.3))
    C.text(d, (90, 330), '北陸新幹線の主な通り道', 56, C.SOFT, 'sans', 'lm', C.ramp(s, 1.5))
    C.text(d, (90, 470), '長野市の近く', 84, C.WHITE, 'serif', 'lm', C.ramp(t, v.at('長野市の近く')))
    C.text(d, (90, 590), '富山市の近く', 84, C.WHITE, 'serif', 'lm', C.ramp(t, v.at('富山市の近く')))
    q = C.ramp(t, t_both)
    C.text(d, (90, 750), '北アルプスをはさんだ', 80, C.TRACK, 'black', 'lm', q, 6)
    C.text(d, (90, 850), '2 つの町', 80, C.TRACK, 'black', 'lm', q, 6)
    return im


SEKI = C.fit(135.55, 34.75, 137.15, 35.65, (700, 150, 1880, 900))


def teaser(t, s):
    """次は関ケ原。"""
    cam = C.drift(SEKI, s / 5, 0.08)
    a = C.shot('nagoya', cam, 0.92)
    C.detour(a, cam, '東海道', '名古屋', '京都', C.ease(s / 1.5), C.ease(s / 2.5), 0, 13)
    im = C.pil(a)
    C.left_shade(im, 700, 0.6)
    d = C.draw(im)
    C.place(d, cam, C.station('東海道', '名古屋'), '名古屋', 'd', 1, r=12)
    C.place(d, cam, C.station('東海道', '京都'), '京都', 'd', 1, r=12)
    C.place(d, cam, (136.4666, 35.3633), '関ケ原', 'u', C.ramp(s, 1.0), 60, C.SNOW, r=12)
    C.text(d, (90, 320), '雪で有名な', 80, C.SNOW, 'black', 'lm', 1, 6)
    C.text(d, (90, 430), '関ケ原の', 80, C.WHITE, 'black', 'lm', C.ramp(s, 0.6), 6)
    C.text(d, (90, 540), '遠回りは？', 80, C.WHITE, 'black', 'lm', C.ramp(s, 0.6), 6)
    return im


M, N = C.CREDIT_MAP, f'{C.CALC}  |  {C.OSM}  |  {C.GSI}'
C.chapter(2, '1.94倍の線路を走る区間は、どこ？', [
    (0, find, N), (t_87, numbers, N), (t_why, alps, M), (t_prof, section, f'断面: 2つの駅を結ぶ大圏の直線の下の標高  |  {C.GSI}'),
    (t_sea, coast, M), (t_plan - 0.4, plan, f'{M}  |  整備計画: 1973年11月13日'), (t_next, teaser, M)], v)
