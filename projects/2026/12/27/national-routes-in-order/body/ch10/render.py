"""まとめ

  python3 body/ch10/render.py [--stills | --check]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(10)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)

BAY = C.fit(138.95, 34.98, 140.55, 36.18, (60, 230, 600, 640))


def tag(t, s):
    im = C.japan(a=0.2)
    n = C.sweep(im, C.JP, 1, 507, s / 8.4, 4)
    d = C.side(im, 0.5)
    C.sign(im, 1490, 370, n, 320)
    if t < at('追加するたび') - 0.1:
        C.words(d, t, v, [(720, '走る順番', 130, C.WHITE, '走る順番'), (860, 'ではない', 130, C.WHITE, 'ではありません')])
    else:
        C.words(d, t, v, [(720, '北から付けた', 110, C.WHITE, '北から順'), (860, '道の名札', 140, C.RUN, '道の名札')])
    return im


def jump(t, s):
    im = C.japan()
    for a, _, _, _ in C.JUMPS:
        C.leg(im, C.JP, a, C.ease(s / 2.4), 11)
    d = C.side(im, 0.5)
    C.words(d, t, v, [(480, '沖縄の次に', 120, C.WHITE, '沖縄の次'), (700, '北海道', 200, C.MOVE, '北海道が')])
    return im


def kinds(t, s):
    im = C.blank()
    for i, (r, n, k, col) in enumerate(((16, '輪の道', '輪になった', C.RUN), (58, '海の上の道', '海の上の道', C.SEA), (339, '階段の道', '階段の道', C.STOP))):
        a = R(t, k)
        x = 340 + i * 620
        C.sign(im, x, 400, r, 380, a)
        C.text(C.draw(im), (x, 740), n, 100, col, 'black', 'ms', a)
    C.text(C.draw(im), (960, 880), 'どれも同じ、国道', 96, C.WHITE, 'black', 'ms', R(t, '同じ国道'))
    return im


def when(t, s):
    im = C.blank()
    d = C.draw(im)
    x0, x1, y = 140, 1780, 560
    X = lambda q: x0 + (x1 - x0) * q / 16.5
    d.rounded_rectangle((x0, y - 16, x0 + (x1 - x0) * C.ease(s / 3), y + 16), 14, fill=C.rgba(C.MOVE))
    C.text(d, (x0, 680), '東京 0', 66, C.WHITE, 'black', 'ls')
    C.text(d, (x1, 680), '那覇 16.5万km', 66, C.WHITE, 'black', 'rs')
    C.text(d, (960, 230), 'あなたのまちの国道は、何km目？', 96, C.WHITE, 'black', 'ms')
    for r, q, k, n in ((20, 1.7, '国道20号', '1.7万km目'), (246, 7.7, '国道246号', '7.7万km目')):
        a = R(t, k)
        if a > 0.01:
            C.sign(im, X(q), 410, r, 200, a)
            C.marker(im, X(q), y, C.WHITE, 18, a)
            C.text(C.draw(im), (X(q), 800), n, 92, C.RUN, 'black', 'ms' if r > 20 else 'ms', a)
    return im


def ask(t, s):
    im = C.japan(a=0.15)
    C.sweep(im, C.JP, 1, 507, (s / 9) % 1, 4)
    d = C.side(im, 0.6)
    C.words(d, t, v, [(440, 'よく通る国道は', 92, C.WHITE, None), (640, '何号？', 200, C.RUN, '何号ですか'), (820, 'コメントで', 110, C.WHITE, 'コメントで')])
    return im


def end(t, s):
    im = C.japan(a=0.15)
    C.bundle(im, C.JP, C.ORDER, 3, C.RUN, 0.7)
    C.paths(im, C.JP, 'legs', 2, 0.35)
    d = C.side(im, 0.6)
    if t < at('よろしければ') - 0.1:
        C.words(d, t, v, [(480, '地図の中の', 124, C.WHITE, '地図の中'), (680, 'なぜ', 220, C.RUN, 'なぜを')])
    else:
        C.words(d, t, v, [(480, 'チャンネル登録', 98, C.WHITE, 'チャンネル登録'), (660, '次の旅へ', 160, C.RUN, '次の旅も')])
    return im


C.chapter(10, '番号順の旅で、わかったことは？', [
    (0, tag, f'{C.MAPS}  |  {C.RULE}'), (at('だから、沖縄の次'), jump, C.CALC), (at('番号をたどると'), kinds, C.RULE), (at('あなたのまちの'), when, '番号順に走ったときの計算。長さ: 道路統計年報2025（国土交通省）、移動: © OpenStreetMap contributors'),
    (at('あなたが、いちばん'), ask, C.MAPS), (at('これからも'), end, C.CALC)], v)
