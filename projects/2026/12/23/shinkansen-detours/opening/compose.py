"""冒頭の 1 分の画。声は opening/out/ (body/narration.py opening)、書き出しは opening/candidates/opening.mp4。

  python3 opening/compose.py            書き出す
  python3 opening/compose.py --stills   場面ごとの静止画の一覧を opening/candidates/stills/ に描く

上の見出し (題の問い) と大きな字幕は common.run(big=True) が描く。画は、地図に線が伸びる、大きな数、2 つを並べて比べる、の 3 種だけ。
最後の場面は 1 章の最初の場面と同じ全国の地図で終わり、暗転を挟まずに本編へ入る。
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'body'))
import common as C  # noqa: E402
from common import W, H  # noqa: E402,F401

v = C.Voice(HERE / 'out')
t_515 = v.at('ところが、新幹線')
t_q = v.at('新幹線は、まっすぐより')
t_113 = v.at('東京と新大阪の差')
t_mishima = v.at('東京から三島')
t_all = v.at('では、全国')
t_849 = v.at('地図の線から')
t_594 = v.at('8つの路線の遠回り')
t_hachi = v.at('東京から、青森県')
t_194 = v.at('まっすぐの1.94倍')
t_where = v.at('その区間は')
t_seki = v.at('そして、雪で有名')
t_rank = v.at('あの遠回りは')
t_end = v.at('遠回りの順位と')

TOKAI = C.fit(135.0, 33.7, 140.3, 36.3, (40, 235, 1250, 895))
IZU = C.fit(138.5, 34.6, 140.2, 35.9, (40, 235, 1250, 895))
JAPAN = C.JAPAN_OPEN
SEKI = C.fit(135.55, 34.75, 137.15, 35.65, (40, 235, 1250, 895))
TK, SO = C.station('東海道', '東京'), C.station('東海道', '新大阪')
RX = 1300  # 右の列 (数字) の左端


def tokai_base(cam, t):
    a = C.shot('tokai', cam, 0.9)
    p, e = C.xy(cam, C.between('東海道')), C.xy(cam, C.chord('東海道'))
    return a, p, e


def ends(d, cam, names=(('東京', 'u'), ('新大阪', 'd'))):
    for n, side in names:
        C.place(d, cam, C.station('東海道', n), n, side, r=12)


def tokyo_osaka(t, s):
    """最初のコマから線路が見えている。まっすぐの線が伸びて 402、線路の上を光が走って 515。"""
    cam = C.drift(TOKAI, t / t_q, 0.04)
    a, p, e = tokai_base(cam, t)
    C.line(a, p, C.TRACK, 12)
    q = C.ease((t - 0.15) / 2.0)
    C.line(a, e, C.WHITE, 8, max(q, 0.02), C.DASH)
    if t >= t_515:
        u = C.clamp((t - t_515) / (t_q - t_515 - 0.6))
        C.dot(a, *C.cut(p, 0, C.ease(u))[-1], 13, C.WHITE)
    im = C.pil(a)
    C.shade(im, (RX - 60, 230, W, 900), 0.55)
    d = C.draw(im)
    ends(d, cam)
    u = C.clamp((t - 1.2) / 1.5)
    C.number(d, (RX, 500), C.count(u, 402), 'km', 190, C.WHITE, C.ramp(t, 1.2, 0.25), label='まっすぐ結ぶと', lsize=60)
    u = C.clamp((t - t_515 - 0.9) / 1.7)
    C.number(d, (RX, 800), C.count(u, 515), 'km', 190, C.TRACK, C.ramp(t, t_515 + 0.9, 0.25), label='新幹線の線路', lsize=60)
    return im


def question(t, s):
    """題の問い。線路とまっすぐの線の間を、遠回りの色で塗っていく。"""
    cam = C.move(C.drift(TOKAI, 1, 0.04), C.fit(135.3, 33.9, 140.1, 36.2, (40, 235, 1250, 895)), s / (t_113 - t_q))
    a, p, e = tokai_base(cam, t)
    f = C.ease((s - 0.2) / (t_113 - t_q - 0.8))
    part = C.cut(p, 0, f)
    C.poly(a, np.vstack([part, C.cut(e, 0, f)[::-1]]), C.EXTRA, 0.42)
    C.line(a, e, C.WHITE, 8, 1, C.DASH)
    C.line(a, p, C.TRACK, 12)
    C.dot(a, *part[-1], 13, C.WHITE)
    im = C.pil(a)
    C.shade(im, (RX - 60, 230, W, 900), 0.55)
    d = C.draw(im)
    ends(d, cam)
    C.number(d, (RX, 500), '402', 'km', 190, C.WHITE, label='まっすぐ結ぶと', lsize=60)
    C.number(d, (RX, 800), '515', 'km', 190, C.TRACK, label='新幹線の線路', lsize=60)
    return im


def diff(t, s):
    """2 本の棒を並べて、差を出す。"""
    im = C.backdrop()
    d = C.draw(im)
    x0, k = 120, 1500 / 515
    C.text(d, (x0, 290), '東京 〜 新大阪', 60, C.WHITE, 'black', 'lm')
    g = C.ease(s / 0.5)
    C.bar(d, x0, 350, 402 * k * g, 96, C.WHITE, 1, 'まっすぐ', '402 km', 60)
    C.bar(d, x0, 476, 515 * k * g, 96, C.TRACK, 1, '線路', '', 60)
    u = C.clamp((s - 0.6) / 1.2)
    if u > 0:
        C.bar(d, x0 + 402 * k, 476, 113 * k * C.ease(u), 96, C.EXTRA)
        d.line((x0 + 402 * k, 340, x0 + 402 * k, 590), fill=C.rgba(C.BG), width=6)
    C.text(d, (x0 + 515 * k + 16, 524), '515 km', 68, C.TRACK, 'black', 'lm', 1, 5)
    C.number(d, (W / 2, 850), '+' + C.count(u, 113), 'km', 230, C.EXTRA, C.ramp(s, 0.6, 0.25), 'm')
    C.text(d, (W / 2 - 520, 790), '差は', 80, C.WHITE, 'black', 'rm', C.ramp(s, 0.6, 0.25))
    return im


def mishima(t, s):
    """113 km は、東京から三島までの線路とほぼ同じ。"""
    cam = C.move(TOKAI, IZU, C.ease(s / 1.6))
    cam = C.drift(cam, s / (t_all - t_mishima), 0.04)
    a = C.shot('tokai', cam, 0.9)
    C.line(a, C.xy(cam, C.between('東海道')), C.DIM, 9)
    seg = C.xy(cam, C.between('東海道', '東京', '三島'))
    f = C.ease((s - 0.5) / 1.9)
    head = C.line(a, seg, C.EXTRA, 16, max(f, 0.02))
    C.dot(a, *head, 14, C.WHITE)
    im = C.pil(a)
    C.shade(im, (RX - 60, 230, W, 900), 0.55)
    d = C.draw(im)
    C.place(d, cam, TK, '東京', 'u', size=56, r=14)
    C.place(d, cam, C.station('東海道', '三島'), '三島', 'd', C.ramp(s, 1.9), 56, r=14)
    C.number(d, (RX, 520), C.count(C.clamp((s - 0.5) / 1.6), 111), 'km', 190, C.EXTRA, label='東京 〜 三島の線路')
    C.text(d, (RX, 650), '遠回り 113 km と', 72, C.WHITE, 'black', 'lm', C.ramp(s, 2.2), 6)
    C.text(d, (RX, 760), 'ほぼ同じ長さ', 80, C.WHITE, 'black', 'lm', C.ramp(s, 2.2), 6)
    return im


def japan_lines(a, cam, f=1.0, col=C.TRACK, w=8):
    for i, n in enumerate(C.ENDS):
        C.line(a, C.xy(cam, C.between(n)), col, w, C.clamp(f * 1.5 - 0.06 * i), halo=False)


def nation(t, s):
    """全国の 8 路線が伸びる。"""
    cam = C.drift(JAPAN, s / (t_849 - t_all), 0.03)
    a = C.shot('japan', cam, 0.95)
    f = C.ease(s / 2.6)
    japan_lines(a, cam, f)
    for n in C.ENDS:
        C.dot(a, *C.cut(C.xy(cam, C.between(n)), 0, C.clamp(f * 1.5))[-1], 9, C.WHITE, 3)
    im = C.pil(a)
    d = C.draw(im)
    C.number(d, (110, 600), C.count(C.clamp(s / 1.6), 8), '路線', 300, C.TRACK, label='全国の新幹線', lsize=64)
    C.text(d, (116, 700), '線路 2,956 km', 80, C.WHITE, 'black', 'lm', C.ramp(s, 1.7), 6)
    return im


@C.lru_cache(1)
def chords():
    """駅のすべての組の、まっすぐの線 (経度, 緯度)。短い順。"""
    out = []
    for (n, a_, b_), p in C.pairs().items():
        out.append((p['straight_km'], np.array([C.station(n, a_), C.station(n, b_)])))
    return [c for _, c in sorted(out, key=lambda x: x[0])]


def measure(t, s):
    """駅と駅のあいだに、まっすぐの線を 849 本引く。"""
    cam = C.drift(C.drift(JAPAN, 1, 0.03), s / (t_594 - t_849), 0.03)
    a = C.shot('japan', cam, 0.8)
    japan_lines(a, cam)
    u = C.clamp((s - 0.4) / 2.6)
    n = int(round(849 * C.ease(u)))
    b = a.copy()
    for c in chords()[:n]:
        C.line(b, C.xy(cam, c), C.WHITE, 2, halo=False)
    a = (a * 0.45 + b * 0.55).astype('u1')
    im = C.pil(a)
    d = C.draw(im)
    C.number(d, (110, 600), str(n), '組', 300, C.WHITE, label='駅と駅のあいだ', lsize=64)
    C.text(d, (116, 700), '線路 ÷ まっすぐ を計算', 72, C.WHITE, 'black', 'lm', C.ramp(s, 2.6), 6)
    return im


def total(t, s):
    """線路と、端から端までのまっすぐの線の間を塗る。合計 594 km。"""
    cam = C.drift(C.drift(JAPAN, 1, 0.06), s / (t_hachi - t_594), 0.03)
    a = C.shot('japan', cam, 0.8)
    g = C.ease((s - 0.2) / 1.6)
    for n in C.ENDS:
        p, e = C.xy(cam, C.between(n)), C.xy(cam, C.chord(n))
        C.poly(a, np.vstack([p, e[::-1]]), C.EXTRA, 0.6 * g)
        C.line(a, e, C.WHITE, 3, 1, (12, 9), False)
        C.line(a, p, C.TRACK, 7, halo=False)
    im = C.pil(a)
    d = C.draw(im)
    u = C.clamp((s - 0.9) / 1.5)
    C.number(d, (100, 580), '+' + C.count(u, 594), 'km', 280, C.EXTRA, C.ramp(s, 0.9, 0.25), label='8 路線の遠回りの合計', lsize=60)
    C.text(d, (110, 690), '線路 2,956 km の', 80, C.WHITE, 'black', 'lm', C.ramp(s, 2.7), 6)
    C.text(d, (110, 800), '5 分の 1', 80, C.WHITE, 'black', 'lm', C.ramp(s, 2.7), 6)
    return im


def hachinohe(t, s):
    """594 km は、東京から八戸までの線路と同じ長さ。"""
    cam = C.move(C.drift(JAPAN, 1, 0.09), C.drift(C.fit(138.2, 35.2, 142.6, 41.2, (900, 225, 1880, 900)), s / (t_194 - t_hachi), 0.06), C.ease(s / 1.4))
    a = C.shot('japan', cam, 0.9)
    japan_lines(a, cam, 1, C.DIM, 6)
    seg = C.xy(cam, C.between('東北', '東京', '八戸'))
    head = C.line(a, seg, C.EXTRA, 14, max(C.ease((s - 0.4) / 2.2), 0.02))
    if s > 2.6:  # 伸びきったあとも、光が線路の上を走り続ける
        head = C.cut(seg, 0, ((s - 2.6) * 0.55) % 1)[-1]
    C.dot(a, *head, 13, C.WHITE)
    im = C.pil(a)
    d = C.draw(im)
    C.place(d, cam, C.station('東北', '東京'), '東京', 'l', size=56, r=14)
    C.place(d, cam, C.station('東北', '八戸'), '八戸', 'r', C.ramp(s, 2.2), 56, r=14)
    C.number(d, (100, 610), C.count(C.clamp((s - 0.4) / 1.8), 594), 'km', 280, C.EXTRA, label='東京 〜 八戸の線路', lsize=60)
    C.text(d, (110, 700), '遠回りの合計と同じ長さ', 80, C.WHITE, 'black', 'lm', C.ramp(s, 2.4), 6)
    return im


def double(t, s):
    """まっすぐ 1 に対して、線路 1.94。棒を並べる。"""
    im = C.backdrop()
    d = C.draw(im)
    x0, k = 150, 760
    g = C.ease(s / 0.5)
    C.bar(d, x0, 300, k * g, 110, C.WHITE, 1, 'まっすぐ', '1', 64)
    u = C.clamp((s - 0.5) / 1.5)
    C.bar(d, x0, 450, k * (1 + 0.94 * C.ease(u)) * g, 110, C.TRACK, 1, '線路', '', 64)
    if s > 0.5:  # 同じ速さの 2 つの点。まっすぐの点が着いても、線路の点はまだ走っている
        f = ((s - 0.5) * 0.62) % 1.3
        for y, lim, col in ((355, 1.0, C.TRACK), (505, 1 + 0.94 * C.ease(u), C.WHITE)):
            xx = x0 + k * min(f * 1.94, lim)
            d.ellipse((xx - 20, y - 20, xx + 20, y + 20), fill=C.rgba(col), outline=C.rgba(C.BG), width=5)
    C.number(d, (W / 2, 850), C.count(u, 1.94, '{:.2f}'), '倍', 250, C.TRACK, C.ramp(s, 0.5, 0.25), 'm')
    C.text(d, (W / 2 + 420, 800), 'の区間', 80, C.WHITE, 'black', 'lm', C.ramp(s, 2.0))
    return im


def where(t, s):
    """1.94 倍の区間は、どこ？ 全国の線路の上を、光が探す。"""
    cam = C.drift(JAPAN, s / (t_seki - t_where), 0.05)
    a = C.shot('japan', cam, 0.9)
    japan_lines(a, cam)
    f = (s / (t_seki - t_where)) % 1
    for n in C.ENDS:
        C.dot(a, *C.cut(C.xy(cam, C.between(n)), 0, C.ease(f))[-1], 12, C.WHITE)
    im = C.pil(a)
    d = C.draw(im)
    C.number(d, (110, 520), '1.94', '倍', 260, C.TRACK, label='', lsize=60)
    C.text(d, (116, 640), 'の区間は', 96, C.WHITE, 'black', 'lm', 1, 6)
    C.text(d, (116, 780 + 8 * math.sin(s * 7)), 'どこ？', 150, C.WHITE, 'black', 'lm', C.ramp(s, 0.5), 8)
    return im


FLAKES = np.random.default_rng(1964).random((260, 4))


def snow(a, cam, s, grow=1.0):
    cx, cy = C.xy(cam, (136.4666, 35.3633))
    for fx, fy, ph, sz in FLAKES[:int(260 * grow)]:
        r = math.sqrt(fx)
        ang = fy * 6.283
        x = cx + r * 150 * math.cos(ang) + 14 * math.sin(s * 1.3 + ph * 6)
        y = cy + r * 105 * math.sin(ang) + ((s * 46 + ph * 200) % 60) - 30
        C.dot(a, x, y, 3 + 3 * sz, C.SNOW, 0)


def sekigahara(t, s):
    """名古屋から京都。線路は北の関ケ原へ回る。雪が降る。"""
    cam = C.drift(SEKI, s / (t_end - t_seki), 0.10)
    a = C.shot('nagoya', cam, 0.9)
    p = C.xy(cam, C.between('東海道', '名古屋', '京都'))
    e = C.xy(cam, C.chord('東海道', '名古屋', '京都'))
    f = C.ease(s / 2.2)
    C.line(a, e, C.WHITE, 8, max(f, 0.02), C.DASH)
    head = C.line(a, p, C.TRACK, 13, max(f, 0.02))
    if f < 1:
        C.dot(a, *head, 13, C.WHITE)
    snow(a, cam, s, C.clamp((s - 0.8) / 1.5))
    im = C.pil(a)
    C.shade(im, (RX - 60, 230, W, 900), 0.55)
    d = C.draw(im)
    C.place(d, cam, C.station('東海道', '名古屋'), '名古屋', 'd', r=13)
    C.place(d, cam, C.station('東海道', '京都'), '京都', 'd', r=13)
    C.place(d, cam, (136.4666, 35.3633), '関ケ原', 'u', C.ramp(s, 1.2), 64, C.SNOW, r=0, dy=-70)
    if t < t_rank:
        C.text(d, (RX, 440), '雪で有名な', 80, C.SNOW, 'black', 'lm', C.ramp(s, 0.9), 6)
        C.text(d, (RX, 560), '関ケ原の', 100, C.WHITE, 'black', 'lm', C.ramp(s, 1.6), 8)
        C.text(d, (RX, 700), '遠回り', 130, C.TRACK, 'black', 'lm', C.ramp(s, 2.3), 8)
    else:
        q = t - t_rank
        C.text(d, (RX, 440), '全国で', 100, C.WHITE, 'black', 'lm', C.ramp(q, 0.1), 8)
        C.text(d, (RX, 620 + 8 * math.sin(q * 7)), '何番目？', 150, C.TRACK, 'black', 'lm', C.ramp(q, 0.7), 8)
    return im


def promise(t, s):
    """全国の地図で、順位と、理由の山を約束する。そのまま 1 章へ。"""
    cam = C.drift(JAPAN, s / (v.total - t_end), 0.05)
    a = C.shot('japan', cam, 0.95)
    C.above(a, 'japan', cam, 1500, C.PEAK, 0.75 * C.ramp(t, v.at('理由になった山'), 0.8))
    japan_lines(a, cam, C.ease(s / 1.2))
    for i, n in enumerate(C.ENDS):  # 光が線路の上を走り続ける (1 章の最初の画へ、止めずに渡す)
        C.dot(a, *C.cut(C.xy(cam, C.between(n)), 0, (s * 0.2 + i * 0.13) % 1)[-1], 10, C.WHITE)
    im = C.pil(a)
    d = C.draw(im)
    C.text(d, (110, 400), '遠回りの順位', 120, C.TRACK, 'black', 'lm', C.ramp(s, 0.2), 8)
    q = C.ramp(t, v.at('理由になった山'))
    C.text(d, (110, 580), '理由になった山', 120, C.PEAK, 'black', 'lm', q, 8)
    C.text(d, (110, 740), 'を、地図で確かめる', 80, C.WHITE, 'black', 'lm', C.ramp(t, v.at('地図で確かめます')), 6)
    return im


M = C.CREDIT_MAP
N = f'{C.CALC}  |  {C.OSM}  |  {C.GSI}'
if __name__ == '__main__':
    C.run(HERE, 'opening', None, [
        (0, tokyo_osaka, N), (t_q, question, N), (t_113, diff, C.CALC), (t_mishima, mishima, N), (t_all, nation, M),
        (t_849, measure, N), (t_594, total, N), (t_hachi, hachinohe, N), (t_194, double, C.CALC), (t_where, where, M),
        (t_seki, sekigahara, f'{M}  |  雪は模式図'), (t_end, promise, M)], v, big=True)
