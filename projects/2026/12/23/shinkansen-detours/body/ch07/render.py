"""隣の駅まではまっすぐ: 97 組の中央値は 1.04 倍。測り方の断り (OpenStreetMap、営業キロ、山形と秋田)。

  python3 body/ch07/render.py            body/ch07/candidates/ch07.mp4 を書き出す
  python3 body/ch07/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch07.jpg)
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(7)
t_97 = v.at('隣り合う駅の組み合わせは')
t_med = v.at('倍率の中央値は')
t_str = v.at('半分以上の組が') + 1.8
t_four = v.at('1.2倍を超えるのは')
t_list = v.at('関門海峡の下をくぐる')
t_concl = v.at('遠回りは、細かい曲がり')
t_osm = v.at('線路の長さは、OpenStreetMap')
t_real = v.at('公表されている実際の長さ')
t_fare = v.at('きっぷの運賃に使う')
t_yama = v.at('山形新幹線と秋田新幹線')

JP = C.JAPAN
# 隣り合う駅の組 (端から端までしか測っていない西九州新幹線は除く)
ADJ = [p for (n, a_, b_), p in C.pairs().items() if p['hops'] == 1 and n != '西九州']
RATIO = np.array(sorted(p['ratio'] for p in ADJ))
assert len(ADJ) == 97 and abs(np.median(RATIO) - 1.0415) < 1e-3 and (RATIO < 1.05).sum() == 54 and (RATIO >= 1.2).sum() == 4 and RATIO.min() >= 1
BIG = [('山陽', '新下関', '小倉', '関門海峡', 'd'), ('北海道', '奥津軽いまべつ', '木古内', '津軽海峡（青函トンネル）', 'l'),
       ('北陸', '安中榛名', '軽井沢', '碓氷峠', 'l'), ('北陸', '高崎', '安中榛名', '碓氷峠', 'l')]


def stations(a, cam, f=1.0, r=5):
    k = 0
    for n in C.ENDS:
        if n == '西九州':
            continue
        st = C.tracks()[n]['st']
        for name, p in st.items():
            k += 1
            if k / 105 <= f:
                C.dot(a, *C.xy(cam, p[:2]), r, C.WHITE, 2)


def neighbours(t, s):
    """全国の駅に点を打つ。隣り合う組は 97。"""
    cam = C.drift(JP, s / t_med, 0.04)
    a = C.shot('japan', cam, 0.9)
    C.all_lines(a, cam, C.TRACK, 6)
    stations(a, cam, C.ease(s / 4.0))
    C.runners(a, cam, s, [n for n in C.ENDS if n != '西九州'], 0.1, 12)
    im = C.pil(a)
    d = C.draw(im)
    C.text(d, (90, 230), 'いちばん細かい物差し', 64, C.WHITE, 'black', 'lm', 1, 6)
    C.text(d, (90, 340), '隣り合う駅と駅のあいだ', 80, C.WHITE, 'black', 'lm', C.ramp(t, v.at('隣り合う駅と駅のあいだ')), 6)
    C.number(d, (90, 780), C.count((t - t_97 - 0.8) / 1.2, 97), '組', 300, C.WHITE, C.ramp(t, t_97 + 0.8), label='7つの路線で', lsize=64)
    return im


def hist(t, s):
    """97 組の倍率を小さい順に並べた棒。軸は 0 から。中央値 1.04 倍。"""
    im = C.backdrop()
    d = C.draw(im)
    x0, x1, y1, k = 200, 1800, 775, 330
    n = len(RATIO)
    w = (x1 - x0) / n
    g = C.ease(s / 1.5)
    four = t >= t_four
    for i, r in enumerate(RATIO):
        col = C.TRACK if (four and r >= 1.2) else C.DIM if four else C.TRACK
        hgt = max(r, 0) * k * g
        d.rectangle((x0 + i * w + 1, y1 - hgt, x0 + (i + 1) * w - 1, y1), fill=C.rgba(col))
    d.line((x0, y1, x1, y1), fill=C.rgba(C.WHITE), width=4)
    for m, lab in ((1.0, '1倍'), (1.2, '1.2倍')):
        d.line((x0, y1 - m * k, x1, y1 - m * k), fill=C.rgba(C.WHITE if m == 1 else C.MUTED), width=3)
        C.text(d, (x0 - 14, y1 - m * k), lab, 56, C.WHITE, 'sans', 'rm')
    if s > 1.5:  # 1 組ずつ、順になぞる
        i_ = int((s - 1.5) * 9) % n
        d.rectangle((x0 + i_ * w - 2, y1 - RATIO[i_] * k - 14, x0 + (i_ + 1) * w + 2, y1), fill=C.rgba(C.WHITE))
        C.text(d, (max(x0 + (i_ + 0.5) * w, x0 + 85), y1 - RATIO[i_] * k - 48), f'{RATIO[i_]:.2f}', 56, C.WHITE, 'black', 'mm', 1, 6)
    C.text(d, (x0 - 14, y1), '0', 56, C.WHITE, 'sans', 'rm')
    C.text(d, (x0, 814), '← まっすぐに近い', 56, C.SOFT, 'sans', 'lm')
    C.text(d, (x1, 814), '遠回り →', 56, C.SOFT, 'sans', 'rm')
    C.text(d, ((x0 + x1) / 2, 880), '隣り合う駅 97 組を、倍率の小さい順に並べた', 56, C.SOFT, 'sans', 'mm')
    if not four:
        q = C.ramp(t, t_med + 0.3)
        xm = x0 + 48.5 * w
        d.line((xm, y1 + 10, xm, 190), fill=C.rgba(C.WHITE, q), width=5)
        C.number(d, (xm + 30, 330), C.count((t - t_med - 0.3) / 0.8, 1.04, '{:.2f}'), '倍', 180, C.WHITE, q, label='中央値')
        q = C.ramp(t, v.at('半分以上の組が'))
        C.text(d, (200, 150), '54 組が 1.05 倍に届かない', 56, C.WHITE, 'black', 'lm', q)
        C.text(d, (200, 230), '隣の駅までは、', 80, C.TRACK, 'black', 'lm', C.ramp(t, t_str))
        C.text(d, (200, 316), 'ほとんどまっすぐ', 80, C.TRACK, 'black', 'lm', C.ramp(t, t_str))
    else:
        C.number(d, (200, 345), C.count((t - t_four) / 0.6, 4), '組だけ', 190, C.TRACK, 1, label='1.2倍を超えるのは')
    return im


def four(t, s):
    """1.2 倍を超える 4 組の場所。海峡と、碓氷峠。"""
    cam = C.drift(C.fit(129.6, 32.8, 142.4, 42.6, (900, 130, 1880, 930)), s / (t_osm - t_list), 0.04)
    a = C.shot('japan', cam, 0.9)
    C.all_lines(a, cam, C.DIM, 6)
    ks = [v.at('関門海峡の下をくぐる'), v.at('青函トンネルで'), v.at('碓氷峠を登る2つ'), v.at('碓氷峠を登る2つ')]
    for (n, a_, b_, _, _), t0 in zip(BIG, ks):
        if t >= t0:
            C.line(a, C.xy(cam, C.between(n, a_, b_)), C.TRACK, 14)
            x, y = C.xy(cam, C.between(n, a_, b_)).mean(0)
            r = 30 + 26 * (1 - C.ease((t - t0) / 0.6))
            import cv2
            cv2.circle(a, (int(x * 16), int(y * 16)), int(r * 16), C.WHITE, 5, cv2.LINE_AA, 4)
    C.runners(a, cam, s, [n for n in C.ENDS if n != '西九州'], 0.1, 9, C.SOFT)
    im = C.pil(a)
    C.left_shade(im, 900, 0.66)
    d = C.draw(im)
    rows = [('新下関 〜 小倉', 1.40, '関門海峡'), ('奥津軽いまべつ 〜 木古内', 1.25, '津軽海峡'), ('安中榛名 〜 軽井沢', 1.21, '碓氷峠'), ('高崎 〜 安中榛名', 1.20, '碓氷峠')]
    t1 = v.at('海峡と、大きな山脈')
    if t < t1:
        for i, ((nm, r, why), t0) in enumerate(zip(rows, ks)):
            q = C.ramp(t, t0 + 0.1 + (0.5 if i == 3 else 0))
            y = 185 + 185 * i
            C.text(d, (80, y), nm, 56, C.WHITE, 'black', 'lm', q, 5)
            C.text(d, (80, y + 78), f'{r:.2f}倍', 80, C.TRACK, 'black', 'lm', q, 5)
            C.text(d, (400, y + 78), why, 64, C.WHITE, 'black', 'lm', q, 5)
    else:  # 結論では 4 組の表を下げ、海峡と峠の名前を地図に残す
        for i, s_ in enumerate(('遠回りは、海峡と', '大きな山脈を', 'よける所で生まれる')):
            C.text(d, (80, 330 + 110 * i), s_, 88, C.WHITE, 'black', 'lm', C.ramp(t, t1), 6)
        for p, nm, side in (((130.92, 33.95), '関門海峡', 'u'), ((140.45, 41.3), '津軽海峡', 'l'), ((138.72, 36.33), '碓氷峠', 'l')):
            C.place(d, cam, p, nm, side, C.ramp(t, t1), r=0, dx=-44 if side == 'l' else 0, dy=-40 if side == 'u' else 0)
    return im


REAL = [('東海道', 514.9, 515.4), ('山陽', 553.2, 553.7), ('東北', 675.4, 674.9), ('上越', 269.7, 269.5), ('九州', 257.3, 256.8)]


def method(t, s):
    """測り方の断り。OpenStreetMap の線から測った長さと、公表の実キロ。"""
    im = C.backdrop()
    d = C.draw(im)
    C.text(d, (140, 170), '線路の長さは、OpenStreetMap の線をつないで測った値', 60, C.WHITE, 'black', 'lm')
    k = 1.25
    q0 = C.ramp(t, t_real)
    d.rectangle((900, 232, 940, 272), fill=C.rgba(C.TRACK))
    C.text(d, (956, 252), '測った長さ', 56, C.WHITE, 'sans', 'lm')
    d.rectangle((1360, 232, 1400, 272), fill=C.rgba(C.SOFT, q0))
    C.text(d, (1416, 252), '公表の実キロ', 56, C.WHITE, 'sans', 'lm', q0)
    for i, (n, m, r) in enumerate(REAL):
        y = 306 + 95 * i
        g = C.ease((s - 0.3 - 0.12 * i) / 0.9)
        C.text(d, (300, y + 36), n, 56, C.WHITE, 'black', 'rm')
        C.bar(d, 330, y, m * k * g, 34, C.TRACK)
        C.bar(d, 330, y + 38, r * k, 34, C.SOFT, q0)
        C.text(d, (1200, y + 36), f'{m:.1f} km', 64, C.TRACK, 'black', 'lm', C.ramp(s, 0.6 + 0.12 * i))
        C.text(d, (1540, y + 36), f'{r:.1f} km', 64, C.SOFT, 'black', 'lm', q0)
        C.bar_runner(d, 330, y, m * k * g, 34, s, 380, C.WHITE)
        if q0 > 0.9:
            C.bar_runner(d, 330, y + 38, r * k, 34, s, 380, C.BG)
    C.text(d, (W / 2, 850), '5つの路線で、差はどれも 1 km より小さい', 80, C.WHITE, 'black', 'mm', C.ramp(t, v.at('差はどれも')))
    return im


def fare(t, s):
    """営業キロは別の数字。東海道新幹線は 552.6 km で、実際より 37 km 長い。"""
    im = C.backdrop()
    d = C.draw(im)
    k = 2.5
    C.text(d, (140, 180), '東海道新幹線　東京 〜 新大阪', 72, C.WHITE, 'black', 'lm')
    g = C.ease(s / 0.8)
    C.text(d, (140, 300), '実際の線路の長さ（実キロ）', 60, C.WHITE, 'black', 'lm')
    C.bar(d, 140, 350, 515.4 * k * g, 90, C.TRACK, 1, '', '515.4 km', 60)
    C.bar_runner(d, 140, 350, 515.4 * k * g, 90, s, 520, C.WHITE)
    q = v.at('東海道新幹線では552.6')
    C.text(d, (140, 520), 'きっぷの運賃に使う営業キロ', 60, C.WHITE, 'black', 'lm', C.ramp(t, q))
    C.bar(d, 140, 570, 552.6 * k * C.ease((t - q) / 0.9), 90, C.SOFT, C.ramp(t, q), '', '552.6 km', 60)
    if t > q + 0.9:
        C.bar_runner(d, 140, 570, 552.6 * k, 90, s, 520, C.BG)
    q = v.at('37キロ長く')
    C.number(d, (W / 2, 880), '+' + C.count((t - q) / 0.8, 37), 'km', 170, C.WHITE, C.ramp(t, q), 'm')
    return im


def excluded(t, s):
    """山形新幹線と秋田新幹線は入れていない。"""
    cam = C.drift(C.fit(136.5, 34.5, 142.6, 42.0, (900, 130, 1880, 930)), s / 6, 0.04)
    a = C.shot('japan', cam, 0.9)
    C.all_lines(a, cam, C.TRACK, 7)
    C.runners(a, cam, s, ['東北', '上越', '北陸', '東海道'], 0.12)
    im = C.pil(a)
    C.left_shade(im, 900, 0.62)
    d = C.draw(im)
    C.place(d, cam, (140.3276, 38.2485), '山形', 'l', C.ramp(s, 0.3), 56, C.SOFT, r=12)
    C.place(d, cam, (140.1297, 39.7169), '秋田', 'l', C.ramp(s, 1.2), 56, C.SOFT, r=12)
    C.text(d, (80, 300), '山形新幹線', 80, C.SOFT, 'black', 'lm', C.ramp(s, 0.3), 6)
    C.text(d, (80, 410), '秋田新幹線', 80, C.SOFT, 'black', 'lm', C.ramp(s, 1.2), 6)
    C.text(d, (80, 560), '在来線の線路を走るので', 64, C.WHITE, 'black', 'lm', C.ramp(t, v.at('在来線の線路を走る')), 5)
    C.text(d, (80, 690), '今回の計算に', 80, C.WHITE, 'black', 'lm', C.ramp(t, v.at('今回の計算には')), 5)
    C.text(d, (80, 790), '入れていない', 80, C.WHITE, 'black', 'lm', C.ramp(t, v.at('今回の計算には')), 5)
    return im


M, N = C.CREDIT_MAP, f'{C.CALC}  |  {C.OSM}  |  {C.GSI}'
C.chapter(7, '隣の駅までは、どれだけ曲がっている？', [
    (0, neighbours, M), (t_med, hist, C.CALC), (t_list, four, N), (t_osm, method, f'測った長さ: {C.OSM} から計算  |  公表の実キロ: 各路線の公表値'),
    (t_fare, fare, '実キロと営業キロ: 東海道新幹線の公表値'), (t_yama, excluded, M)], v)
