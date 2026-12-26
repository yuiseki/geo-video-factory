"""冒頭の 1 分の画。声は opening/out/ (body/narration.py opening)、書き出しは opening/candidates/opening.mp4。

  python3 opening/compose.py            書き出す
  python3 opening/compose.py --stills   場面ごとの静止画の一覧を opening/candidates/stills/ に描く

題の問いは上に出したまま動かさない。本数 (10 本) と、輪にならなかった街の名前は見せない (本編の 2 章と 8 章で見せる)。
"""
import math
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'body'))
import common as C  # noqa: E402
from common import H, W  # noqa: E402

v = C.Voice(HERE / 'out')
D = C.DATA()
LEFT = (60, 260, 1130, 890)
t_hiro, t_q, t_all, t_yam, t_min = v.at('場所は、広島'), v.at('乗り換えずに'), v.at('全国の線路'), v.at('山手線の輪は'), v.at('いちばん小さな')
t_not, t_sap, t_nag = v.at('ところが、山手線'), v.at('札幌では'), v.at('名古屋の地下鉄')
t_two, t_73, t_why, t_end = v.at('一方、線路'), v.at('東京には'), v.at('輪の鉄道は、なぜ'), v.at('輪の数と')
JP = C.fit(128.8, 30.6, 146.2, 45.7, (60, 235, 1130, 915))


def blank():
    return Image.new('RGB', (W, H), C.BG)


def side(im, a=0.8):
    C.shade(im, (1150, 230, W, 920), a)
    return C.draw(im)


def born(t, s):
    c = C.zoom(C.fit_ring('広島電鉄 循環線', LEFT), 1 + 0.04 * C.clamp(t / 6))
    im = C.shot('hiroshima', c, 0.62)
    q = C.on(c, C.ring_pts('広島電鉄 循環線'))
    C.stroke(im, q, C.mix(C.BG, C.LOOP, 0.4), 8)
    C.stroke(im, C.cut(q, 0.25 + 0.75 * C.ease(t / 2.6)), C.LOOP, 14)
    C.train(im, *C.along(q, 0.25 + 0.75 * C.ease(t / 2.6)))
    d = side(im)
    C.num(d, 1190, 470, '2026', '年', 200, C.WHITE)
    C.text(d, (1190, 620), '新しい輪', 130, C.LOOP, 'black', 'ls', stroke=8)
    C.text(d, (1190, 760), '広島の路面電車', 72, C.WHITE, 'black', 'ls', C.ramp(t, t_hiro), 7)
    return im


def how_many(t, s):
    im = C.shot('japan', C.zoom(JP, 1 + 0.03 * C.clamp(s / 5)))
    d = side(im, 0.5)
    C.text(d, (1500, 560), '？', 420, C.WHITE, 'black', 'mm', C.ramp(s, 0.2), 10)
    C.text(d, (1500, 850), 'いくつある？', 100, C.LOOP, 'black', 'ms', C.ramp(t, v.at('いくつある') - 0.2), 8)
    return im


def search(t, s):
    c = C.zoom(JP, 1.03 + 0.03 * C.clamp(s / 4))
    im = C.shot('japan', c)
    full = C.rails(im.copy(), 'japan', c, C.WHITE, 0.95, 2)
    y = int(230 + 700 * C.clamp(s / 2.2))
    im.paste(full.crop((0, 0, W, y)), (0, 0))
    d = side(im, 0.5)
    C.text(d, (1190, 500), '全国の線路から', 84, C.WHITE, 'black', 'ls', stroke=7)
    C.text(d, (1190, 660), '輪を探す', 140, C.LOOP, 'black', 'ls', C.ramp(t, v.at('輪を探しました')), 8)
    return im


def yamanote(t, s):
    c = C.zoom(C.fit_ring('山手線', LEFT), 1 + 0.03 * C.clamp(s / 5))
    im = C.rails(C.shot('tokyo', c), 'tokyo', c, a=0.22)
    q = C.on(c, C.ring_pts('山手線'))
    f = C.ease((s + 0.2) / 2.2)
    C.stroke(im, C.cut(q, f), C.LOOP, 16)
    C.train(im, *C.along(q, f))
    d = side(im)
    C.text(d, (1190, 440), '山手線の輪', 80, C.WHITE, 'black', 'ls', stroke=7)
    C.num(d, 1190, 660, C.count(s / 2.2, 34.5), 'km', 230, C.LOOP)
    return im


def smallest(t, s):
    im = blank()
    C.glyph(im, '山手線', 560, 575, 44, C.mix(C.BG, C.LOOP, 0.6), 10)
    g = C.ease((s - 0.3) / 0.8)
    x, y = 1330, 575
    C.glyph(im, 'ユーカリが丘線', x, y, 44, C.LOOP, 9, g)
    if g >= 1:
        C.Pen().ring(x, y, 92 + 8 * math.sin(s * 5), 6).put(im, C.WHITE)
    d = C.draw(im)
    C.text(d, (560, 575), '山手線', 72, C.WHITE, 'black', 'mm')
    C.text(d, (1330, 420), '同じ縮尺で', 64, C.WHITE, 'black', 'ms')
    C.num(d, 1330, 850, '約3', 'km', 190, C.LOOP, C.ramp(t, v.at('わずか3') - 0.2), 'm')
    return im


def not_loop(t, s):
    c = C.zoom(C.fit_ring('山手線', LEFT), 1.03 + 0.03 * C.clamp(s / 5))
    im = C.rails(C.shot('tokyo', c), 'tokyo', c, a=0.22)
    S = D['stations']['山手線']
    gap, rest = C.arcs('山手線', S['上野'], S['神田'])
    C.stroke(im, C.on(c, rest), C.LOOP, 16)
    g = C.on(c, gap)
    C.Pen().dash(g[0], g[-1], 14, 18, 26).put(im, C.GAP, 0.55 + 0.45 * math.sin(s * 5))
    d = side(im)
    C.plate(d, *g[0], '上野', side='r')
    C.plate(d, *C.pt(c, S['東京'][::-1]), '東京', side='r')
    C.text(d, (1190, 520), '初めは', 90, C.WHITE, 'black', 'ls', stroke=7)
    C.text(d, (1190, 680), '輪ではない', 130, C.GAP, 'black', 'ls', C.ramp(t, v.at('輪だったわけ')), 8)
    return im


def sapporo(t, s):
    c = C.zoom(C.fit_ring('札幌市電', LEFT), 1 + 0.04 * C.clamp(s / 5))
    im = C.shot('sapporo', c, 0.6)
    S = D['stations']['札幌市電']
    gap, rest = C.arcs('札幌市電', S['西4丁目'], S['すすきの'])
    C.stroke(im, C.on(c, rest), C.LOOP, 14)
    g = C.on(c, gap)
    C.stroke(im, C.cut(g, C.ease((t - v.at('線路が、輪を') + 0.6) / 0.8)), C.GAP, 18)
    x, y = g[len(g) // 2]
    C.Pen().ring(x, y, 60 + 6 * math.sin(s * 6), 7).put(im, C.WHITE)
    d = side(im)
    C.text(d, (1190, 440), '札幌の路面電車', 72, C.WHITE, 'black', 'ls', stroke=7)
    C.num(d, 1190, 650, '約400', 'm', 200, C.GAP, C.ramp(t, v.at('およそ400')))
    C.text(d, (1190, 780), 'で、輪になった', 80, C.WHITE, 'black', 'ls', C.ramp(t, v.at('輪を閉じ')), 7)
    return im


def nagoya(t, s):
    c = C.fit_ring('名城線', LEFT)
    im = C.rails(C.shot('nagoya', c), 'nagoya', c, a=0.2)
    y = C.lerp(1961, 2004, C.ease(s / 3.2))
    for yr, parts, _ in D['meijo']:
        if yr <= y:
            for p in parts:
                C.stroke(im, C.on(c, p), C.LOOP, 15, 1, 3)
    d = side(im)
    C.text(d, (1190, 440), '名古屋の地下鉄', 72, C.WHITE, 'black', 'ls', stroke=7)
    C.num(d, 1190, 640, f'{int(y)}', '年', 200, C.WHITE)
    C.num(d, 1190, 860, '43', '年かかった', 170, C.LOOP, C.ramp(t, v.at('43年かかり')))
    return im


def two(t, s):
    im = blank()
    P = D['plans']['神戸 市営地下鉄']
    r, k = P['ring'], P['split']
    c = C.fit(135.135, 34.645, 135.207, 34.712, (120, 270, 1080, 880))
    f = C.ease(s / 1.6)
    A, B = C.on(c, r[:k]), C.on(c, r[k:][::-1])
    C.stroke(im, C.cut(A, f), C.OTHER, 16, 1, 0)
    C.stroke(im, C.cut(B, f), C.WHITE, 16, 1, 0)
    if f >= 1:
        x, y = (A[-1][0] + B[-1][0]) / 2, (A[-1][1] + B[-1][1]) / 2
        C.Pen().ring(x, y, 52 + 7 * math.sin(s * 6), 8).put(im, C.GAP)
    d = C.draw(im)
    C.text(d, (1150, 480), '線路は2本とも', 84, C.WHITE, 'black', 'ls')
    C.text(d, (1150, 590), 'できたのに…', 84, C.WHITE, 'black', 'ls')
    C.text(d, (1150, 770), '輪にならない', 118, C.GAP, 'black', 'ls', C.ramp(t, v.at('輪にならなかった')))
    return im


def big(t, s):
    c = C.fit_ring(None, (60, 260, 1130, 890), pts=D['plans']['エイトライナーとメトロセブン']['ring'])
    im = C.rails(C.shot('tokyo', c), 'tokyo', c, a=0.2)
    C.stroke(im, C.on(c, C.ring_pts('山手線')), C.LOOP, 10)
    q = C.cut(C.on(c, D['plans']['エイトライナーとメトロセブン']['ring']), C.ease(s / 2))
    p = C.Pen()
    for a, b in zip(q, q[1:]):
        p.dash(a, b, 12, 24, 16)
    p.put(im, C.PLAN)
    d = side(im)
    C.plate(d, *C.pt(c, (35.68, 139.735)), '山手線', 56, C.LOOP, 'd', gap=-40)
    C.text(d, (1190, 440), '計画だけの輪', 80, C.WHITE, 'black', 'ls', stroke=7)
    C.num(d, 1190, 660, '73', 'km', 240, C.PLAN)
    return im


def why(t, s):
    im = C.shot('japan', C.zoom(JP, 1 + 0.03 * C.clamp(s / 5)))
    d = side(im, 0.6)
    C.text(d, (1190, 500), 'ほかの街に', 96, C.WHITE, 'black', 'ls', stroke=8)
    C.text(d, (1190, 680), 'なぜ少ない？', 110, C.LOOP, 'black', 'ls', C.ramp(t, v.at('ほかの街に')), 8)
    return im


def end(t, s):
    im = blank()
    for i, (n, x, k) in enumerate((('山手線', 330, 40), ('名城線', 860, 40), ('大阪環状線', 1420, 40))):
        C.glyph(im, n, x, 560, k, C.LOOP, 10, C.ease((s - 0.2 * i) / 1.4))
    d = C.draw(im)
    for n, x in (('山手線', 330), ('名城線', 860), ('大阪環状線', 1420)):
        C.text(d, (x, 560), n, 60, C.WHITE, 'black', 'mm', C.ramp(s, 0.8))
    return im


C.run(HERE, 'opening', None, [
    (0, born, C.PHOTO), (t_q, how_many, C.MAPC), (t_all, search, C.MAPC), (t_yam, yamanote, C.CITY), (t_min, smallest, f'{C.CREDIT_RAIL}  |  同じ縮尺'),
    (t_not, not_loop, C.CITY), (t_sap, sapporo, C.PHOTO), (t_nag, nagoya, f'{C.CITY}  |  開業年: 国土数値情報 鉄道時系列データ'), (t_two, two, C.CREDIT_RAIL),
    (t_73, big, f'{C.CITY}  |  計画の線は経由地を結んだ概略'), (t_why, why, C.MAPC), (t_end, end, f'{C.CREDIT_RAIL}  |  同じ縮尺')], v, big=True)
