"""路線の順位: 8 つの新幹線を倍率で並べる。1 位は北陸新幹線の 1.71 倍、全国の合計は +594 km。

  python3 body/ch01/render.py            body/ch01/candidates/ch01.mp4 を書き出す
  python3 body/ch01/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch01.jpg)
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(1)
ROWS = [  # 語りの順 (8 位から)。名前、倍率、語りの中の言葉
    ('山陽', 1.14, '8位は山陽'), ('九州', 1.15, '7位は九州'), ('東北', 1.17, '6位は東北'), ('上越', 1.18, '5位は上越'),
    ('北海道', 1.24, '4位は北海道'), ('東海道', 1.28, '3位は東海道'), ('西九州', 1.29, '2位は、2022年'), ('北陸', 1.71, '1位は、北陸'),
]
T = [v.at(k) for _, _, k in ROWS]
t_rule = v.at('物差しは、倍率')
t_calc = v.at('まっすぐの線は、2つ')
t_rank = T[0] - 0.5
t_jump = v.at('ところが、1位だけ')
t_hoku = T[-1]
t_km = v.at('高崎から敦賀まで')
t_ratio = v.at('倍率は、1.71倍')
t_sum = v.at('8つの路線を合わせると')
t_ans = v.at('5分の1が遠回り') + 1.6
t_next = v.at('北陸新幹線は、どこで回って')
JP = C.JAPAN


def box_cam(name, pad=0.5):
    p = C.between(name)
    return C.fit(p[:, 0].min() - pad, p[:, 1].min() - pad, p[:, 0].max() + pad, p[:, 1].max() + pad, (1040, 150, 1860, 900))


CAMS = {n: box_cam(n) for n in C.ENDS}
for n in CAMS:  # 寄りすぎない
    CAMS[n][2] = min(CAMS[n][2], JP[2] * (4.5 if n == '西九州' else 2.6))


def rule(t, s):
    """冒頭と同じ全国の地図から。物差し (倍率) を決める。"""
    cam = C.move(C.JAPAN_OPEN, JP, C.ease(s / 1.5))
    cam = C.drift(cam, s / t_rank, 0.03)
    a = C.shot('japan', cam, 0.95)
    f = C.ease((t - t_calc + 0.6) / 2.0)
    for n in C.ENDS:
        C.line(a, C.xy(cam, C.chord(n)), C.WHITE, 4, f, (14, 10), False)
        C.line(a, C.xy(cam, C.between(n)), C.TRACK, 8, halo=False)
    C.runners(a, cam, s + 4, speed=0.12)
    im = C.pil(a)
    d = C.draw(im)
    C.text(d, (90, 230), '8つの新幹線を', 80, C.WHITE, 'black', 'lm', C.ramp(s, 0.3), 6)
    C.text(d, (90, 330), '同じ物差しで並べる', 80, C.WHITE, 'black', 'lm', C.ramp(s, 0.3), 6)
    q = C.ramp(t, t_rule + 0.5)
    C.text(d, (90, 520), '倍率 ＝', 80, C.WHITE, 'black', 'lm', q, 6)
    C.text(d, (420, 470), '線路の長さ', 80, C.TRACK, 'black', 'lm', C.ramp(t, v.at('線路の長さを、端の駅')), 6)
    d.line((420, 524, 980, 524), fill=C.rgba(C.WHITE, q), width=6)
    C.text(d, (420, 580), 'まっすぐの長さ', 80, C.WHITE, 'black', 'lm', C.ramp(t, v.at('まっすぐ結んだ長さで割')), 6)
    q = C.ramp(t, t_calc + 0.4)
    d.line((92, 710, 212, 710), fill=C.rgba(C.WHITE, q), width=7)
    d.line((132, 700, 172, 720), fill=C.rgba(C.BG, q), width=24)
    for i, s_ in enumerate(('まっすぐ: 2つの駅を結ぶ', 'いちばん短い線', '（計算の上だけの線）')):
        C.text(d, (236, 710 + 74 * i), s_, 56, C.WHITE, 'sans', 'lm', q, 5)
    return im


X0, K = 390, 290  # 順位の表の棒の左端と、1 倍の長さ


def table(d, t, upto, now=None):
    """左の順位の表。棒の軸は 0 から。下が 8 位。"""
    x0, k = X0, K
    C.text(d, (90, 168), '倍率（線路 ÷ まっすぐ）', 56, C.SOFT, 'sans', 'lm')
    d.line((x0 + k, 200, x0 + k, 850), fill=C.rgba(C.MUTED), width=3)
    C.text(d, (x0 + k, 880), '1倍', 56, C.SOFT, 'sans', 'mm')
    for i, (n, r, _) in enumerate(ROWS):
        y = 780 - i * 80
        rank = 8 - i
        shown = i <= upto
        q = C.ramp(t, T[i] + 0.25) if shown else 0
        C.text(d, (90, y + 30), f'{rank}位', 56, C.WHITE if shown else C.MUTED, 'black', 'lm')
        if not shown:
            continue
        hot = n == now
        col = C.TRACK if hot or n == '北陸' else C.DIM
        C.text(d, (X0 - 14, y + 30), n, 56, C.WHITE, 'black', 'rm', q, 4)
        C.bar(d, x0, y, r * k * C.ease((t - T[i] - 0.2) / 0.7), 60, col, q)
        C.text(d, (X0 + K * 1.3 + 14, y + 30), f'{r:.2f}倍', 64, C.WHITE, 'black', 'lm', q, 5)  # 値は 1.3 倍の線の右にそろえる


def ranking(i):
    name = ROWS[i][0]

    def scene(t, s):
        prev = CAMS[ROWS[i - 1][0]] if i else JP
        cam = C.move(prev, CAMS[name], C.ease(s / 1.3))
        cam = C.drift(cam, s / 6, 0.04)
        a = C.shot('japan', cam, 0.9)
        C.all_lines(a, cam, C.DIM, 6, skip=(name,))
        f = C.ease((s - 0.5) / 1.6)
        C.detour(a, cam, name, *C.ENDS[name], f_chord=max(f, 0.02), f_track=1, fill=C.ramp(s, 1.6, 0.6), w=11)
        im = C.pil(a)
        C.left_shade(im, 1000, 0.72)
        d = C.draw(im)
        for st, side in zip(C.ENDS[name], 'du' if name in ('東北', '北海道', '上越') else 'ud'):
            C.place(d, cam, C.station(name, st), st, 'r' if (name, st) == ('東北', '東京') else side, C.ramp(s, 0.8), r=9)
        table(d, t, i, name)
        return im
    return scene


HOKU = C.fit(135.6, 35.3, 139.5, 37.4, (1000, 150, 1880, 900))


def hokuriku(t, s):
    """1 位。高崎から敦賀まで。線路が伸び、まっすぐの線との間が塗られる。"""
    cam = C.drift(HOKU, s / (t_sum - t_hoku), 0.05)
    a = C.shot('hokuriku', cam, 0.92)
    f = C.clamp((t - t_hoku - 0.3) / (t_km - t_hoku + 2.5))
    C.detour(a, cam, '北陸', '高崎', '敦賀', C.ease((t - t_km) / 1.8), max(C.ease(f), 0.02), C.ramp(t, t_ratio, 0.8), 13)
    im = C.pil(a)
    C.left_shade(im, 1000, 0.72)
    d = C.draw(im)
    C.place(d, cam, C.station('北陸', '高崎'), '高崎', 'd', r=11)
    C.place(d, cam, C.station('北陸', '敦賀'), '敦賀', 'd', C.ramp(t, t_km + 0.5), r=11)
    C.text(d, (90, 180), '1位', 96, C.WHITE, 'black', 'lm', 1, 6)
    C.text(d, (270, 180), '北陸新幹線', 96, C.TRACK, 'black', 'lm', C.ramp(s, 0.5), 6)
    C.number(d, (90, 470), C.count((t - t_km - 0.8) / 1.2, 275), 'km', 160, C.WHITE, C.ramp(t, t_km + 0.8), label='まっすぐ結べば')
    C.number(d, (560, 470), C.count((t - v.at('そこに、470キロ') - 0.3) / 1.2, 470), 'km', 160, C.TRACK, C.ramp(t, v.at('そこに、470キロ') + 0.3), label='線路')
    C.number(d, (90, 700), C.count((t - t_ratio - 0.3) / 1.0, 1.71, '{:.2f}'), '倍', 210, C.TRACK, C.ramp(t, t_ratio + 0.3))
    q = v.at('北陸新幹線だけで')
    C.number(d, (90, 892), '+' + C.count((t - q - 0.6) / 1.0, 196), 'km', 160, C.EXTRA, C.ramp(t, q + 0.6))
    C.text(d, (640, 836), '遠回り', 80, C.EXTRA, 'black', 'lm', C.ramp(t, q + 0.6), 5)
    return im


def jump(t, s):
    """7 つは 1.3 倍より下。1 位だけ、枠が空いている。"""
    cam = C.move(CAMS['西九州'], JP, C.ease(s / 1.4))
    a = C.shot('japan', cam, 0.9)
    C.all_lines(a, cam, C.DIM, 6, skip=('北陸',))
    g = 0.5 + 0.5 * np.sin(s * 5)
    C.line(a, C.xy(cam, C.between('北陸')), C.mix(C.DIM, C.TRACK, g), 9, halo=False)
    im = C.pil(a)
    C.left_shade(im, 1000, 0.72)
    d = C.draw(im)
    table(d, t, 6)
    x = X0 + K * 1.3
    q = C.ramp(s, 0.5)
    d.line((x, 250, x, 850), fill=C.rgba(C.WHITE, q), width=5)
    C.text(d, (x + 14, 880), '1.3倍', 56, C.WHITE, 'black', 'lm', q)
    C.text(d, (X0, 250), '？', 80, C.TRACK, 'black', 'lm', C.ramp(t, t_jump))
    return im


def total(t, s):
    """8 路線の合計。線路 2,956 km のうち、594 km が遠回りの分。"""
    cam = C.drift(JP, s / (t_next - t_sum), 0.04)
    a = C.shot('japan', cam, 0.85)
    g = C.ease(s / 1.5)
    for n in C.ENDS:
        p, e = C.xy(cam, C.between(n)), C.xy(cam, C.chord(n))
        C.poly(a, np.vstack([p, e[::-1]]), C.EXTRA, 0.6 * g)
        C.line(a, e, C.WHITE, 3, 1, (12, 9), False)
        C.line(a, p, C.TRACK, 7, halo=False)
    im = C.pil(a)
    d = C.draw(im)
    k = 820 / 2956
    C.text(d, (90, 200), '8つの路線の合計', 80, C.WHITE, 'black', 'lm', 1, 6)
    C.bar(d, 90, 260, 2956 * k * g, 90, C.TRACK)
    C.text(d, (110, 305), '線路 2,956 km', 60, C.BG, 'black', 'lm', C.ramp(s, 0.8))
    q = v.at('線路はまっすぐより594キロ') - 0.3
    u = C.clamp((t - q - 0.3) / 1.2)
    if u > 0:
        C.bar(d, 90 + 2362 * k, 260, 594 * k * C.ease(u), 90, C.EXTRA)
    C.number(d, (90, 660), '+' + C.count(u, 594), 'km', 250, C.EXTRA, C.ramp(t, q + 0.3), label='まっすぐ結ぶより')
    C.text(d, (96, 750), '線路の 5 分の 1 が遠回り', 80, C.WHITE, 'black', 'lm', C.ramp(t, v.at('5分の1が遠回り')), 6)
    if t >= t_ans:
        C.text(d, (96, 860), '1位 北陸新幹線 1.71倍', 80, C.TRACK, 'black', 'lm', C.ramp(t, t_ans + 0.3), 6)
    return im


def ahead(t, s):
    """答えのあとの約束: 北陸はどこで回るのか、関ケ原は何番目か。"""
    cam = C.move(JP, C.drift(C.fit(134.8, 33.9, 139.8, 37.6, (1000, 150, 1880, 900)), s / (v.total - t_next), 0.14), C.ease(s / 2.0))
    a = C.shot('japan', cam, 0.9)
    C.all_lines(a, cam, C.DIM, 6, skip=('北陸', '東海道'))
    C.line(a, C.xy(cam, C.between('東海道')), C.TRACK, 9)
    C.line(a, C.xy(cam, C.between('北陸')), C.TRACK, 9)
    f = (s * 0.35) % 1
    C.dot(a, *C.cut(C.xy(cam, C.between('北陸')), 0, f)[-1], 12, C.WHITE)
    q2 = v.at('雪の関ケ原は、何番目')
    im = C.pil(a)
    C.left_shade(im, 1000, 0.6)
    d = C.draw(im)
    C.text(d, (90, 300), '北陸新幹線は', 80, C.TRACK, 'black', 'lm', 1, 6)
    C.text(d, (90, 410), 'どこで回っている？', 80, C.WHITE, 'black', 'lm', C.ramp(s, 0.6), 6)
    C.place(d, cam, (136.4666, 35.3633), '関ケ原', 'd', C.ramp(t, q2), 56, C.SNOW, r=12)
    C.text(d, (90, 620), '雪の関ケ原は', 80, C.SNOW, 'black', 'lm', C.ramp(t, q2), 6)
    C.text(d, (90, 730), '何番目？', 80, C.WHITE, 'black', 'lm', C.ramp(t, q2 + 0.8), 6)
    return im


def progress(t):
    if t_rank <= t < t_sum:
        n = sum(t >= x for x in T)
        return (n, 8, '順位')


M, N = C.CREDIT_MAP, f'{C.CALC}  |  {C.OSM}  |  {C.GSI}'
scenes = [(0, rule, N)] + [(T[i] - (0 if i else 0.5), ranking(i), N) for i in range(7)] + [(t_jump - 0.3, jump, N), (t_hoku, hokuriku, N), (t_sum, total, N), (t_next, ahead, M)]
C.chapter(1, 'いちばん遠回りな新幹線は？', scenes, v, progress)
