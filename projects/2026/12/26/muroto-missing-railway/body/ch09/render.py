"""まとめと問いかけ

  python3 body/ch09/render.py            書き出す
  python3 body/ch09/render.py --stills   場面ごとの静止画、--check で文字の検査
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(9)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)


def both(t, s):
    c = C.zoom(C.AWA, 1 + 0.03 * C.clamp(s / 8))
    im = C.ground(c)
    f = 0.2 + 0.8 * C.ease(s / 4.5)
    b = R(t, '真ん中が')
    C.tracks(im, c, f, f, b)
    d = C.side(im)
    C.words(d, t, v, [(400, '両方の端から', 100, C.RAIL, None), (520, '少しずつ', 100, C.RAIL, '少しずつ'), (720, '時間が切れた', 112, C.GAP, '時間が切れた')])
    C.num(d, 1190, 880, '1980', '年', 130, C.WHITE, R(t, '1980年'))
    return im


def edge(t, s):
    c = C.cam(33.5463, 134.2879, C._layers()['kannoura']['k'] * (1.5 - 0.35 * C.ease(s / 9)), 600, 480)
    im = C.shot('kannoura', c)
    C.stroke(im, C.on(c, C.EAST), C.RAIL, 14)
    C.dots(im, C.on(c, [C.CUT] + C.MISS[1:]), C.GAP, 13, C.ease((s - 0.5) / 3) * 0.12)
    x, y = C.pt(c, C.CUT[::-1])
    C.marker(im, x, y, C.WHITE, 16)
    d = C.side(im)
    C.plate(d, x, y, '甲浦駅', 64, side='r')
    if t < at('終わりの駅に') - 0.1:
        C.words(d, t, v, [(500, '室戸へ向かう', 104, C.WHITE, '室戸へ'), (650, '線路の途中', 124, C.GAP, '線路の、途中')])
    else:
        C.words(d, t, v, [(440, '終わりの駅の', 104, C.WHITE, None), (580, '線路の先を', 112, C.GAP, '線路の先'), (740, '地図で見てみる', 92, C.WHITE, '地図で')])
    return im


def call(t, s):
    c = C.zoom(C.JP, 1 + 0.03 * C.clamp(s / 12))
    im = C.shot('japan', c)
    C.rails(im, 'japan', c, C.WHITE, 0.35, 2)
    for _, p, _, q in C.D['pairs']:
        a, b = C.pt(c, p[::-1]), C.pt(c, q[::-1])
        C.Pen().line([a, b], 9).put(im, C.GAP)
    d = C.side(im, 0.6)
    C.words(d, t, v, [(400, 'つながるはずの', 92, C.WHITE, None), (520, '線路はありますか', 84, C.WHITE, None), (690, 'コメントで', 100, C.RAIL, 'コメントで'), (850, 'チャンネル登録', 92, C.WHITE, 'チャンネル登録')])
    return im


C.chapter(9, '室戸岬の手前で、線路が止まった理由', [(0, both, C.MODEL), (at('甲浦駅の高架'), edge, C.PHOTO + '  |  点線: 標高から計算した仮の道筋'), (at('みなさんの近く'), call, C.JAPANC)], v)
