"""結び: 全国で +594 km、1 位は北陸新幹線、関ケ原は特別ではない。あなたが乗る区間は？

  python3 body/ch08/render.py            body/ch08/candidates/ch08.mp4 を書き出す
  python3 body/ch08/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch08.jpg)
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(8)
t_594 = v.at('全国の8つの路線を合わせて')
t_hoku = v.at('いちばん遠回りなのは')
t_seki = v.at('雪の関ケ原は、特別では')
t_linear = v.at('建設が進むリニア')
t_you = v.at('あなたがよく乗る区間')
t_sub = v.at('この動画が面白い')
t_com = v.at('こんな地理の調査も')
JP = C.JAPAN


def ribbons(a, cam, g=1.0):
    for n in C.ENDS:
        p, e = C.xy(cam, C.between(n)), C.xy(cam, C.chord(n))
        C.poly(a, np.vstack([p, e[::-1]]), C.EXTRA, 0.6 * g)
        C.line(a, e, C.WHITE, 3, 1, (12, 9), False)
        C.line(a, p, C.TRACK, 7, halo=False)


def answer(t, s):
    """題の問いと、全国の答え。"""
    cam = C.drift(JP, s / t_hoku, 0.04)
    a = C.shot('japan', cam, 0.85)
    ribbons(a, cam, C.ease((t - t_594 + 0.5) / 1.5))
    C.runners(a, cam, s, None, 0.14)
    im = C.pil(a)
    d = C.draw(im)
    C.text(d, (90, 220), C.QUESTION[0], 56, C.WHITE, 'black', 'lm', 1, 6)
    C.text(d, (90, 300), C.QUESTION[1], 56, C.WHITE, 'black', 'lm', 1, 6)
    q = t_594 + 1.0
    C.number(d, (90, 640), '+' + C.count((t - q) / 1.0, 594), 'km', 260, C.EXTRA, C.ramp(t, q), label='8つの路線の合計', lsize=52)
    C.text(d, (96, 740), '線路の 5 分の 1', 72, C.WHITE, 'black', 'lm', C.ramp(t, v.at('線路の5分の1')), 6)
    return im


HOKU = C.fit(135.6, 35.3, 139.5, 37.4, (1000, 150, 1880, 900))


def hokuriku(t, s):
    cam = C.drift(HOKU, s / (t_seki - t_hoku), 0.05)
    a = C.shot('hokuriku', cam, 0.92)
    C.above(a, 'hokuriku', cam, 2000, C.PEAK, 0.75 * C.ramp(t, v.at('北アルプスを'), 0.8))
    p = C.detour(a, cam, '北陸', '高崎', '敦賀', 1, 1, 0.8, 13)
    C.dot(a, *C.cut(p, 0, C.ease(s / (t_seki - t_hoku)))[-1], 14, C.WHITE)
    im = C.pil(a)
    C.left_shade(im, 1000, 0.7)
    d = C.draw(im)
    C.text(d, (90, 240), '1位 北陸新幹線', 84, C.TRACK, 'black', 'lm', 1, 6)
    C.number(d, (90, 540), '1.71', '倍', 250, C.TRACK, C.ramp(s, 0.8))
    C.text(d, (90, 680), '北アルプスを、日本海へ回る', 56, C.WHITE, 'black', 'lm', C.ramp(t, v.at('北アルプスを')), 5)
    return im


TOKAI = C.fit(135.0, 33.9, 140.3, 36.4, (700, 150, 1880, 900))


def tokaido(t, s):
    cam = C.drift(TOKAI, s / (t_linear - t_seki), 0.05)
    a = C.shot('tokai', cam, 0.95)
    C.above(a, 'tokai', cam, 1500, C.PEAK, 0.7)
    p = C.detour(a, cam, '東海道', '東京', '新大阪', 1, 1, 0.6, 12)
    C.dot(a, *C.cut(p, 0, C.ease(s / (t_linear - t_seki)))[-1], 14, C.WHITE)
    im = C.pil(a)
    C.left_shade(im, 700, 0.64)
    d = C.draw(im)
    for n, k in (('富士山', (138.7274, 35.3606)), ('南アルプス', (138.2, 35.5)), ('鈴鹿山脈', (136.42, 35.05))):
        C.place(d, cam, k, n, 'u' if n == '南アルプス' else 'd', C.ramp(t, v.at('山をよけていました') - 1.5), 44, C.PEAK if n != '富士山' else C.WHITE, r=0 if n != '富士山' else 9)
    C.place(d, cam, (136.4666, 35.3633), '関ケ原', 'u', 1, 46, C.WHITE, r=10)
    C.text(d, (80, 240), '雪の関ケ原は', 64, C.WHITE, 'black', 'lm', 1, 6)
    C.text(d, (80, 340), '特別ではなかった', 64, C.WHITE, 'black', 'lm', 1, 6)
    q = C.ramp(t, v.at('同じくらいの割合'))
    C.text(d, (80, 520), '名古屋〜京都 1.29倍', 52, C.TRACK, 'black', 'lm', q, 5)
    C.text(d, (80, 600), '東京〜名古屋 1.28倍', 52, C.TRACK, 'black', 'lm', q, 5)
    return im


def linear(t, s):
    """リニア中央新幹線は測っていない。線は描かない。"""
    cam = C.move(C.drift(TOKAI, 1, 0.05), C.fit(136.6, 34.6, 140.0, 36.2, (700, 150, 1880, 900)), C.ease(s / 3.0))
    a = C.shot('tokai', cam, 0.95)
    C.above(a, 'tokai', cam, 1500, C.PEAK, 0.75)
    C.line(a, C.xy(cam, C.between('東海道', '東京', '名古屋')), C.DIM, 9)
    C.line(a, C.xy(cam, C.chord('東海道', '東京', '名古屋')), C.WHITE, 7, C.ease(s / 3.0), C.DASH)
    C.tracer(a, C.xy(cam, C.between('東海道', '東京', '名古屋')), s, 0.16, 11, C.TRACK)
    im = C.pil(a)
    C.left_shade(im, 700, 0.64)
    d = C.draw(im)
    C.place(d, cam, C.station('東海道', '東京'), '東京', 'u', 1, 46, r=11)
    C.place(d, cam, C.station('東海道', '名古屋'), '名古屋', 'd', 1, 46, r=11)
    C.place(d, cam, (138.2, 35.5), '南アルプス', 'u', 1, 50, C.PEAK, r=0)
    C.text(d, (80, 240), 'リニア中央新幹線', 68, C.WHITE, 'black', 'lm', 1, 6)
    C.text(d, (80, 350), '南アルプスを貫く計画', 56, C.PEAK, 'black', 'lm', C.ramp(t, v.at('南アルプスをトンネルで')), 5)
    q = C.ramp(t, v.at('その線は、この動画では'))
    C.text(d, (80, 540), 'リニアの線の長さは', 64, C.WHITE, 'black', 'lm', q, 6)
    C.text(d, (80, 640), 'まだ測っていない', 64, C.WHITE, 'black', 'lm', C.ramp(t, v.at('まだ測っていません')), 6)
    C.text(d, (80, 800), '点線: 東京駅と名古屋駅を', 38, C.SOFT, 'sans', 'lm', 1, 5)
    C.text(d, (80, 850), '結ぶ計算上の直線（計画の線ではない）', 38, C.SOFT, 'sans', 'lm', 1, 5)
    return im


def you(t, s):
    """あなたが乗る区間は。全国の線路の上を光が走る。結びの定型。"""
    cam = C.drift(JP, s / (v.total - t_you), 0.06)
    a = C.shot('japan', cam, 0.9)
    ribbons(a, cam, 0.7)
    for i, n in enumerate(C.ENDS):
        f = (s * 0.16 + i * 0.13) % 1
        C.dot(a, *C.cut(C.xy(cam, C.between(n)), 0, f)[-1], 10, C.WHITE)
    im = C.pil(a)
    d = C.draw(im)
    if t < t_sub:
        C.text(d, (90, 300), 'あなたがよく乗る区間は', 68, C.WHITE, 'black', 'lm', 1, 6)
        C.text(d, (90, 420), 'まっすぐ結んだ線より', 68, C.WHITE, 'black', 'lm', C.ramp(s, 1.0), 6)
        C.text(d, (90, 580), '何キロ長い？', 120, C.EXTRA, 'black', 'lm', C.ramp(s, 2.2), 8)
    else:
        C.text(d, (90, 330), 'チャンネル登録', 92, C.WHITE, 'black', 'lm', C.ramp(t, v.at('チャンネル登録と')), 6)
        C.text(d, (90, 460), '高評価', 92, C.WHITE, 'black', 'lm', C.ramp(t, v.at('高評価を')), 6)
        q = C.ramp(t, t_com)
        C.text(d, (90, 660), '調査のアイデアは', 64, C.TRACK, 'black', 'lm', q, 6)
        C.text(d, (90, 760), 'コメント欄へ', 64, C.TRACK, 'black', 'lm', C.ramp(t, v.at('ぜひコメント欄')), 6)
    return im


M, N = C.CREDIT_MAP, f'{C.CALC}  |  {C.OSM}  |  {C.GSI}'
C.chapter(8, 'あなたが乗る区間は、何キロ遠回り？', [
    (0, answer, N), (t_hoku, hokuriku, N), (t_seki, tokaido, N), (t_linear, linear, M), (t_you, you, N)], v)
