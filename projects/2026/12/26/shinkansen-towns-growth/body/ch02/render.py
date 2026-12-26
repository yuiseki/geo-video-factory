"""西郷村と白河市

  python3 body/ch02/render.py [--stills | --check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(2)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)
NEAR = C.fit(139.94, 37.0, 140.40, 37.27, (60, 150, 1120, 900))
ST = C.D['spots']['新白河'][::-1]


def area(im, c, n, col, a):
    p = C.Pen()
    for r in C.D['muni'][n]:
        p.poly(C.on(c, r))
    p.put(im, col, a)
    q = C.Pen()
    for r in C.D['muni'][n]:
        q.line(C.on(c, r + [r[0]]), 5)
    return q.put(im, col, min(1, a * 2.2))


def base(c, a=0.0, b=0.0):
    im = C.shot('fukushima', c)
    if a:
        area(im, c, '西郷村', C.UP, 0.42 * a)
    if b:
        area(im, c, '白河市', C.DOWN, 0.34 * b)
    C.rails(im, 'fukushima', c, C.WHITE, 0.9, 6)
    C.marker(im, *C.pt(c, ST), C.WHITE, 16)
    return im


def where(t, s):
    if t < at('福島県の') - 0.1:
        c = C.JP
        im = C.japan(c)
        C.spots(im, c, 1, lambda q: C.UP if q['gap'] > 0 else C.DOWN, rows=C.VS)
        d = C.side(im, 0.6)
        C.words(d, t, v, [(460, '似た街を', 110, C.WHITE, None), (620, 'いちばん', 130, C.UP, 'いちばん'), (780, '上回ったのは？', 96, C.UP, 'いちばん')])
        return im
    c = C.zoom(NEAR, 0.94 + 0.05 * C.ease((t - at('福島県の')) / 8))
    im = base(c, 1)
    d = C.side(im, 0.7)
    C.plate(d, *C.pt(c, (37.155, 140.09)), '西郷村', 80, C.UP, 'u')
    C.plate(d, *C.pt(c, ST), '新白河駅', 64, side='r', a=R(t, '新白河駅'))
    C.words(d, t, v, [(400, '西郷村', 170, C.UP, None), (620, '新幹線の駅がある村', 74, C.WHITE, '新幹線の駅がある村'), (770, '日本でここだけ', 92, C.WHITE, 'ここだけ')])
    return im


def grew(t, s):
    im = C.blank()
    d = C.draw(im)
    rows = [('駅ができる前（1980年）', 12744, C.SOFT, '駅ができる前の'), ('いま（2025年）', 20740, C.UP, 'いまは、2万')]
    for i, (n, q, col, key) in enumerate(rows):
        a = C.ease((t - at(key)) / 0.9)
        if a <= 0:
            continue
        y = 270 + 235 * i
        C.text(d, (120, y - 22), n, 64, C.WHITE, 'black', 'ls', a)
        d.rounded_rectangle((120, y, 120 + 1080 * q / 20740 * a, y + 120), 8, fill=C.rgba(col))
        C.num(d, 120 + 1080 * q / 20740 * a + 24, y + 104, f'{int(q * a):,}', '人', 120, col)
    a = R(t, '同じころ')
    C.text(d, (120, 780), '駅の無い、似た5つの町や村', 72, C.RIVAL, 'black', 'ls', a)
    C.text(d, (120, 890), '半分近くまで減った', 96, C.RIVAL, 'black', 'ls', R(t, '人口が半分近く'))
    return im


def photo(t, s):
    im, d = C.pair('shirakawa', '新白河', C.ease((t - at('いまは、2万') + 0.8) / 1.0), 1.7)
    for i, (n, col, k) in enumerate((('12,744', C.WHITE, '1万2744人'), ('20,740', C.UP, '2万740人'))):
        a = R(t, k)
        C.shade(im, (20 + 950 * i, 720, 950 + 950 * i, 915), 0.75 * a, 60)
        C.num(d, 50 + 950 * i, 885, n, '人', 150, col, a)
    C.text(d, (920, 210), '新白河駅', 72, C.WHITE, 'black', 'rs', 1, 9)
    return im


def next_door(t, s):
    c = C.zoom(NEAR, 0.99 + 0.03 * C.clamp(s / 12))
    im = base(c, 1, R(t, '隣の白河市'))
    d = C.side(im, 0.7)
    C.plate(d, *C.pt(c, (37.155, 140.09)), '西郷村', 72, C.UP, 'u')
    C.plate(d, *C.pt(c, (37.105, 140.285)), '白河市', 72, C.DOWN, 'u', R(t, '隣の白河市'))
    if t < at('市から村へ') - 0.1:
        C.text(d, (1190, 330), '西郷村', 76, C.WHITE, 'black', 'ls', 1, 8)
        C.num(d, 1470, 330, '+7996', '人', 112, C.UP)
        a = R(t, 'およそ4900')
        C.text(d, (1190, 490), '白河市', 76, C.WHITE, 'black', 'ls', a, 8)
        C.num(d, 1470, 490, '−4931', '人', 112, C.DOWN, a)
        b = R(t, '村と市を')
        C.text(d, (1190, 680), '合わせると', 84, C.WHITE, 'black', 'ls', b, 8)
        C.num(d, 1190, 860, '+4', '%だけ', 180, C.WHITE, R(t, '4パーセント'))
    else:
        C.words(d, t, v, [(330, '推測', 76, C.SOFT, None), (470, '市から村へ', 116, C.WHITE, None), (620, '移っただけ？', 112, C.WHITE, '人が移った')])
    return im


def edge(t, s):
    c = C.zoom(NEAR, 1.03 + 0.03 * C.clamp(s / 8))
    k = C.clamp((t - at('変わらない街')) / 0.6)
    im = C.shot('fukushima', c)
    area(im, c, '西郷村', C.mix(C.UP, C.WHITE, k), 0.4)
    if k:
        area(im, c, '白河市', C.WHITE, 0.4 * k)
    C.rails(im, 'fukushima', c, C.WHITE, 0.9, 6)
    d = C.side(im, 0.7)
    C.words(d, t, v, [(330, '境目の引き方で', 92, C.WHITE, None), (500, '伸びた街', 130, C.UP, '伸びた街にも'), (680, '変わらない街', 116, C.WHITE, '変わらない街')])
    return im


C.chapter(2, '似た街をいちばん上回ったのは、なぜ村だった？', [
    (0, where, C.MAPS), (at('駅ができる前の人口は'), photo, f'{C.PHOTO}  |  {C.CENSUS}'), (at('同じころ'), grew, C.CALC), (at('ところが、すぐ隣') - 0.0, next_door, C.MAPS), (at('境目の'), edge, C.MAPS)], v)
