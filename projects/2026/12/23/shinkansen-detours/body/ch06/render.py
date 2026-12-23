"""貫いた線は回らない: 高崎〜長野 1.43 倍、高崎〜新潟 1.09 倍 (大清水トンネル 22 km)。

  python3 body/ch06/render.py            body/ch06/candidates/ch06.mp4 を書き出す
  python3 body/ch06/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch06.jpg)
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(6)
t_split = v.at('群馬県の高崎駅で')
t_peak = v.at('どちらも、まっすぐ結んだ線の下')
t_nagano = v.at('高崎から長野までは')
t_usui = v.at('北陸新幹線は、碓氷峠')
t_niigata = v.at('一方、高崎から新潟')
t_109 = v.at('倍率は、1.09倍')
t_dai = v.at('上越新幹線は、群馬と新潟')
t_world = v.at('大清水トンネルは、1982年')
t_18 = v.at('東海道新幹線が、鈴鹿山脈の15キロ')
t_end = v.at('遠回りの大きさは')

AREA = (760, 130, 1880, 920)
BOTH = C.fit(137.9, 36.1, 139.5, 38.05, AREA)
TAKA, NAGA, NIIG = C.station('北陸', '高崎'), C.station('北陸', '長野'), C.station('上越', '新潟')
TUN = C.between('上越', '上毛高原', '越後湯沢')


def base(cam, t, fn=1.0, fj=1.0, chords=0.0, fill_n=0.0, fill_j=0.0, peak=0.0):
    a = C.shot('joetsu', cam, 0.95)
    C.above(a, 'joetsu', cam, 1700, C.PEAK, 0.75 * peak)
    C.detour(a, cam, '北陸', '高崎', '長野', chords, fn, fill_n, 12)
    C.detour(a, cam, '上越', '高崎', '新潟', chords, fj, fill_j, 12)
    return a


def names(d, cam, a=1.0):
    C.place(d, cam, TAKA, '高崎', 'r', 1, r=12)
    C.place(d, cam, NAGA, '長野', 'l', a, r=12)
    C.place(d, cam, NIIG, '新潟', 'l', a, r=12)


def split(t, s):
    """高崎から、2 つの新幹線が分かれる。どちらの直線の下にも 1,700 m を超える山。"""
    cam = C.drift(BOTH, s / (t_nagano - 0), 0.04)
    f = C.ease((t - t_split - 0.3) / 3.5)
    a = base(cam, t, max(f, 0.01), max(f, 0.01), C.ease((t - t_peak) / 1.5), 0, 0, C.ramp(t, t_peak + 0.5, 1.0))
    if f >= 1:
        C.tracer(a, C.xy(cam, C.between('北陸', '高崎', '長野')), s, 0.2)
        C.tracer(a, C.xy(cam, C.between('上越', '高崎', '新潟')), s, 0.2 * 117 / 192)
    im = C.pil(a)
    C.left_shade(im, 760, 0.62)
    d = C.draw(im)
    names(d, cam, C.ramp(t, t_split + 2.5))
    C.text(d, (80, 230), '山があれば、', 80, C.WHITE, 'black', 'lm', 1, 6)
    C.text(d, (80, 330), '必ず回るのか？', 80, C.WHITE, 'black', 'lm', 1, 6)
    C.text(d, (80, 520), '上越新幹線 → 新潟', 56, C.TRACK, 'black', 'lm', C.ramp(t, v.at('新潟へ向かう上越')), 5)
    C.text(d, (80, 610), '北陸新幹線 → 長野', 56, C.TRACK, 'black', 'lm', C.ramp(t, v.at('長野へ向かう北陸')), 5)
    q = C.ramp(t, t_peak + 0.5)
    d.rectangle((84, 740, 134, 790), fill=C.rgba(C.PEAK, q))
    C.text(d, (154, 765), '標高 1,700 m より上', 56, C.WHITE, 'black', 'lm', q, 5)
    return im


def lengths(d, straight, track):
    C.text(d, (80, 540), f'まっすぐ {straight} km', 56, C.WHITE, 'black', 'lm', 1, 5)
    C.text(d, (80, 615), f'線路 {track} km', 56, C.TRACK, 'black', 'lm', 1, 5)


def nagano(t, s):
    """高崎〜長野。82 km に 117 km、1.43 倍。碓氷峠を南へ回って登る。"""
    cam = C.move(C.drift(BOTH, 1, 0.04), C.fit(137.9, 35.95, 139.3, 37.0, AREA), C.ease(s / 1.8))
    a = C.shot('joetsu', cam, 0.95)
    C.above(a, 'joetsu', cam, 1700, C.PEAK, 0.75)
    C.line(a, C.xy(cam, C.between('上越', '高崎', '新潟')), C.DIM, 8)
    p = C.detour(a, cam, '北陸', '高崎', '長野', 1, 1, C.ramp(s, 1.5, 0.8), 13)
    if t >= t_usui:
        C.dot(a, *C.cut(p, 0, C.ease((t - t_usui) / 4.0))[-1], 14, C.WHITE)
    im = C.pil(a)
    C.left_shade(im, 760, 0.66)
    d = C.draw(im)
    C.place(d, cam, TAKA, '高崎', 'r', 1, r=12)
    C.place(d, cam, NAGA, '長野', 'l', 1, r=12)
    C.place(d, cam, (138.66, 36.345), '碓氷峠', 'd', C.ramp(t, t_usui), 56, C.WHITE, r=10, dy=16)
    C.text(d, (80, 190), '高崎 〜 長野', 80, C.WHITE, 'black', 'lm', 1, 6)
    q = v.at('1.43倍です') - 0.3
    if t < q:
        C.number(d, (80, 500), C.count((s - 1.5) / 0.9, 82), 'km', 170, C.WHITE, C.ramp(s, 1.5), label='まっすぐ')
        q = v.at('線路は117キロ')
        C.number(d, (80, 780), C.count((t - q) / 0.9, 117), 'km', 170, C.TRACK, C.ramp(t, q), label='線路')
    else:  # 倍率を出したら、2 つの長さは小さく残す
        C.number(d, (80, 450), C.count((t - q) / 0.8, 1.43, '{:.2f}'), '倍', 230, C.TRACK, C.ramp(t, q))
        lengths(d, 82, 117)
        q = C.ramp(t, v.at('南へ大きく回りながら'))
        C.text(d, (80, 740), '急な坂を、', 80, C.WHITE, 'black', 'lm', q, 5)
        C.text(d, (80, 840), '回りながら登る', 80, C.WHITE, 'black', 'lm', q, 5)
    return im


def niigata(t, s):
    """高崎〜新潟。177 km に 192 km、1.09 倍。大清水トンネル 22 km で貫く。"""
    cam = C.move(C.fit(137.9, 35.95, 139.3, 37.0, AREA), C.fit(138.2, 36.2, 139.7, 38.0, AREA), C.ease(s / 1.8))
    if t >= t_dai:
        cam = C.move(C.fit(138.2, 36.2, 139.7, 38.0, AREA), C.drift(C.fit(138.45, 36.45, 139.4, 37.2, AREA), (t - t_dai) / (t_18 - t_dai), 0.22), C.ease((t - t_dai) / 2.0))
    a = C.shot('joetsu', cam, 0.95)
    C.above(a, 'joetsu', cam, 1700, C.PEAK, 0.75)
    C.line(a, C.xy(cam, C.between('北陸', '高崎', '長野')), C.DIM, 8)
    C.detour(a, cam, '上越', '高崎', '新潟', C.ease((s - 0.5) / 1.5), 1, C.ramp(t, t_109, 0.8), 13)
    if t >= t_dai:
        C.line(a, C.xy(cam, TUN), C.WHITE, 9, C.ease((t - t_dai - 1.0) / 2.5), halo=False)
        C.tracer(a, C.xy(cam, C.between('上越', '高崎', '新潟')), s, 0.12, 13)
    elif s > 2:
        C.tracer(a, C.xy(cam, C.between('上越', '高崎', '新潟')), s, 0.2, 13)
    im = C.pil(a)
    C.left_shade(im, 760, 0.66)
    d = C.draw(im)
    q = 1 - C.ramp(t, t_dai, 0.5)  # 県境へ寄ると、2 つの駅は画面の外へ出る
    C.place(d, cam, TAKA, '高崎', 'r', q, r=12)
    C.place(d, cam, NIIG, '新潟', 'l', q, r=12)
    if t < t_dai:
        C.text(d, (80, 190), '高崎 〜 新潟', 80, C.WHITE, 'black', 'lm', 1, 6)
        if t < t_109 + 0.2:
            C.number(d, (80, 500), C.count((s - 1.8) / 0.9, 177), 'km', 170, C.WHITE, C.ramp(s, 1.8), label='まっすぐ')
            q = v.at('線路は192キロ')
            C.number(d, (80, 780), C.count((t - q) / 0.9, 192), 'km', 170, C.TRACK, C.ramp(t, q), label='線路')
        else:
            C.number(d, (80, 450), C.count((t - t_109 - 0.2) / 0.8, 1.09, '{:.2f}'), '倍', 230, C.TRACK, C.ramp(t, t_109 + 0.2))
            lengths(d, 177, 192)
            C.text(d, (80, 760), '高崎 〜 長野は 1.43倍', 64, C.SOFT, 'black', 'lm', C.ramp(t, t_109 + 1.0), 5)
    else:
        C.place(d, cam, C.station('上越', '上毛高原'), '上毛高原', 'l', 1, 56, C.SOFT, r=9)
        C.place(d, cam, C.station('上越', '越後湯沢'), '越後湯沢', 'l', 1, 56, C.SOFT, r=9)
        C.text(d, (80, 180), '県境の山を貫く', 64, C.WHITE, 'black', 'lm', 1, 6)
        C.text(d, (80, 280), '大清水トンネル', 88, C.WHITE, 'black', 'lm', C.ramp(t, v.at('大清水トンネルで貫いて') - 0.3), 6)
        q = v.at('長さ22キロ')
        C.number(d, (80, 540), C.count((t - q) / 0.9, 22), 'km', 230, C.WHITE, C.ramp(t, q))
        if t < t_world:
            C.text(d, (80, 660), '白い線は、線路のうち', 56, C.SOFT, 'sans', 'lm', 1, 5)
            C.text(d, (80, 735), '上毛高原〜越後湯沢', 56, C.SOFT, 'sans', 'lm', 1, 5)
        else:
            C.text(d, (80, 650), '1982年に開通', 72, C.WHITE, 'black', 'lm', C.ramp(t, t_world + 0.5), 5)
            q = C.ramp(t, v.at('世界でいちばん長い'))
            C.text(d, (80, 755), '当時、世界最長の', 72, C.WHITE, 'black', 'lm', q, 5)
            C.text(d, (80, 850), '山岳鉄道トンネル', 72, C.WHITE, 'black', 'lm', q, 5)
    return im


def era(t, s):
    """トンネルの長さを、時代の順に棒で並べる。"""
    im = C.backdrop()
    d = C.draw(im)
    k = 60
    rows = [('1931年 清水トンネル（当時の日本最長）', 9.7, C.SOFT, 0.2, '9.7 km'), ('1964年 東海道新幹線があきらめた鈴鹿山脈', 15, C.PEAK, 0.9, '15 km 超（掘らなかった）'),
            ('1982年 上越新幹線の大清水トンネル', 22.2, C.WHITE, v.at('18年後') - t_18, '22 km')]
    C.text(d, (140, 162), 'その時代に掘れたトンネルの長さ', 64, C.WHITE, 'black', 'lm')
    for i, (n, km, col, t0, val) in enumerate(rows):
        y = 256 + 155 * i
        q = C.ramp(s, t0)
        C.text(d, (140, y), n, 56, C.WHITE, 'black', 'lm', q)
        C.bar(d, 140, y + 36, km * k * C.ease((s - t0) / 0.9), 72, col, q, '', val, 56)
        if s > t0 + 0.9:  # 同じ速さで掘り進む印。長いトンネルほど、着くのが遅い
            C.bar_runner(d, 140, y + 36, km * k, 72, s - t0 - 0.9, 330, C.BG)
    q = C.ramp(t, t_end)
    C.text(d, (W / 2, 760), '遠回りは、山の高さと、', 80, C.WHITE, 'black', 'mm', q)
    C.text(d, (W / 2, 858), '掘れたトンネルの長さで決まった', 80, C.WHITE, 'black', 'mm', q)
    return im


M, N = C.CREDIT_MAP, f'{C.CALC}  |  {C.OSM}  |  {C.GSI}'
C.chapter(6, '山を貫いた線は、回らない？', [
    (0, split, M), (t_nagano, nagano, N), (t_niigata, niigata, f'{N}  |  大清水トンネル: 22,221 m'),
    (t_18, era, 'トンネルの長さ: 清水トンネル 9,702 m、大清水トンネル 22,221 m  |  鈴鹿山脈: 土木学会誌 49巻10号（1964年）')], v)
