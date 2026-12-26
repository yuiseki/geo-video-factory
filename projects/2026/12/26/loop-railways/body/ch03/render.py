"""輪を閉じた最後の線路: 山手線、大阪、札幌、富山

  python3 body/ch03/render.py            body/ch03/candidates/ch03.mp4 を書き出す
  python3 body/ch03/render.py --stills   場面ごとの静止画の一覧
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(3)
D = C.DATA()
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)

def arc(n, a, b):
    S = D['stations'][n]
    return C.arcs(n, S[a], S[b])


def yama(t, s):
    """のの字: 中野から中央線で東京へ、品川と新宿を回って上野まで。1925 年に上野と東京がつながる。"""
    c = C.fit(139.655, 35.615, 139.785, 35.742, C.LEFT)
    im = C.rails(C.shot('tokyo', c), 'tokyo', c, a=0.15)
    gap, rest = arc('山手線', '上野', '神田')   # 神田と東京の間は、1919 年に中央線が東京へ入ったときの線路
    rest = rest if C.nearest(rest, D['stations']['山手線']['神田']) < 5 else rest[::-1]
    closed = t > at('1925年') - 0.1
    for l in D['lines']['chuo']:
        q = [p for p in l if 139.664 < p[0] < 139.7685]
        if len(q) > 1 and not closed:
            C.stroke(im, C.on(c, q), C.WHITE, 9, 1, 0)
    r = C.on(c, rest)
    g = C.ease((t - at('輪になる前の')) / 4) if t > at('輪になる前の') else 1
    C.stroke(im, C.cut(r, g) if g > 0 else r[:2], C.LOOP if closed else C.WHITE, 13)
    if g < 1:
        C.train(im, *C.along(r, g), C.LOOP)
    q = C.on(c, gap)
    if closed:
        C.stroke(im, C.cut(q, C.ease((t - at('1925年') + 0.1) / 0.9)), C.GAP, 18)
    elif t > at('上野駅と') - 0.1:
        C.Pen().dash(q[0], q[-1], 14, 18, 24).put(im, C.GAP, 0.6 + 0.4 * math.sin(s * 5))
    d = C.side(im)
    S = D['stations']['山手線']
    if t > at('上野駅と') - 0.1:
        for n in ('上野', '東京'):
            C.plate(d, *C.pt(c, S[n][::-1]), n, side='r')
    if t < at('輪になる前の') - 0.1:
        C.text(d, (1190, 560), '山手線も…', 120, C.WHITE, 'black', 'ls', stroke=8)
    elif t < at('上野駅と') - 0.1:
        C.text(d, (1240, 720), 'の', 440, C.WHITE, 'black', 'ls', R(t, 'ひらがなの'), 8)
    else:
        C.num(d, 1190, 560, '1925', '年', 210, C.WHITE, R(t, '1925年'))
        C.text(d, (1190, 730), '輪になった', 120, C.LOOP, 'black', 'ls', R(t, '山手線は輪に'), 8)
    return im


def osaka(t, s):
    c = C.zoom(C.fit_ring('大阪環状線', C.LEFT), 1 + 0.02 * C.clamp(s / 20))
    im = C.rails(C.shot('osaka', c), 'osaka', c, a=0.2)
    gap, rest = arc('大阪環状線', '西九条', '大正')
    S = D['stations']['大阪環状線']
    gap = gap if C.nearest(gap, S['西九条']) < 5 else gap[::-1]
    q, r = C.on(c, gap), C.on(c, rest)
    f = 2.5 / 3.5   # 西九条から境川の信号場までの約 2.5 km。西九条と大正の間は約 3.5 km
    new, old = C.cut(q, f), q
    whole = t > at('1周できるように') - 0.1
    C.stroke(im, r, C.LOOP, 13)
    C.stroke(im, old, C.LOOP, 13)
    if t < at('最後に造った') - 0.1:
        C.Pen().line(new, 20).put(im, C.BG)
    elif not whole:
        C.stroke(im, C.cut(new, C.ease((t - at('最後に造った')) / 1.6)), C.GAP, 17)
    if t > at('大阪環状線の西側') - 0.1 and t < at('最後に造った') - 0.1:
        w = C.on(c, C.arcs('大阪環状線', S['大阪'], S['西九条'])[0])
        C.stroke(im, w, C.WHITE, 15)
    x, y = C.pt(c, S['西九条'][::-1])
    if at('ところが、大阪') - 0.1 < t and not whole:
        C.Pen().ring(x, y, 46 + 6 * math.sin(s * 6), 8).put(im, C.GAP)
    ring = C.on(c, C.ring_pts('大阪環状線'))
    if whole:
        C.train(im, *C.along(ring, ((t - at('高架の')) / 7) % 1))
    d = C.side(im)
    C.plate(d, x, y, '西九条', side='r')
    if t < at('大阪環状線の西側') - 0.1:
        C.text(d, (1190, 560), '別々の線路を', 92, C.WHITE, 'black', 'ls', stroke=8)
        C.text(d, (1190, 690), 'つないだ輪', 110, C.LOOP, 'black', 'ls', stroke=8)
    elif t < at('最後に造った') - 0.1:
        C.text(d, (1190, 560), '港へ貨物を', 104, C.WHITE, 'black', 'ls', stroke=8)
        C.text(d, (1190, 690), '運んだ線路', 104, C.WHITE, 'black', 'ls', stroke=8)
    elif t < at('ところが、大阪') - 0.1:
        C.num(d, 1190, 500, '約2.5', 'km', 180, C.GAP)
        C.num(d, 1190, 720, '1961', '年', 180, C.WHITE, R(t, '1961年'))
    elif t < at('高架の') - 0.1:
        C.text(d, (1190, 540), 'まだ1周できない', 84, C.WHITE, 'black', 'ls', stroke=8)
        C.text(d, (1190, 690), '乗り換え', 130, C.GAP, 'black', 'ls', R(t, '乗り換えが'), 8)
    else:
        C.num(d, 1190, 520, '1964', '年', 200, C.WHITE, R(t, '1964年'))
        C.text(d, (1190, 690), '1周できる', 124, C.LOOP, 'black', 'ls', R(t, '1周できるように'), 8)
    return im


def sapporo(t, s):
    c = C.zoom(C.fit_ring('札幌市電', C.LEFT), 1 + 0.03 * C.clamp(s / 10))
    im = C.shot('sapporo', c, 0.6)
    gap, rest = arc('札幌市電', '西4丁目', 'すすきの')
    C.stroke(im, C.on(c, rest), C.LOOP, 14)
    q = C.on(c, gap)
    f = C.ease((t - at('およそ400')) / 1.2)
    if f > 0:
        C.stroke(im, C.cut(q, f), C.GAP, 18)
    x, y = q[len(q) // 2]
    C.Pen().ring(x, y, 60 + 6 * math.sin(s * 6), 7).put(im, C.WHITE)
    d = C.side(im)
    C.text(d, (1190, 300), '札幌', 84, C.WHITE, 'black', 'ls', stroke=8)
    if t < at('2015年') - 0.1:
        C.text(d, (1210, 720), 'コ', 380, C.WHITE, 'black', 'ls', R(t, 'カタカナの'), 8)
    else:
        C.num(d, 1190, 520, '2015', '年', 190, C.WHITE)
        C.num(d, 1190, 740, '約400', 'm', 190, C.GAP, R(t, 'およそ400'))
    return im


def toyama(t, s):
    c = C.zoom(C.fit_ring('富山 環状線', C.LEFT), 0.98 + 0.03 * C.clamp(s / 16))
    im = C.shot('toyama', c, 0.6)
    gap, rest = arc('富山 環状線', '丸の内', '西町')
    C.stroke(im, C.on(c, rest), C.LOOP, 14)
    q = C.on(c, gap)
    f = C.ease((t - at('およそ900')) / 1.4)
    if f > 0:
        C.stroke(im, C.cut(q, f), C.GAP, 18)
    d = C.side(im)
    C.text(d, (1190, 300), '富山', 84, C.WHITE, 'black', 'ls', stroke=8)
    if t < at('2009年') - 0.1:
        C.num(d, 1190, 560, '1973', '年', 190, C.WHITE, R(t, '1973年'))
        C.text(d, (1190, 720), '輪が切れた', 116, C.GAP, 'black', 'ls', R(t, '輪が切れ'), 8)
    else:
        C.num(d, 1190, 480, '2009', '年', 170, C.WHITE)
        C.num(d, 1190, 670, '約900', 'm', 170, C.GAP, R(t, 'およそ900'))
        C.text(d, (1190, 830), '36年ぶりの輪', 96, C.LOOP, 'black', 'ls', R(t, '36年ぶり'), 8)
    return im


def short(t, s):
    im = C.blank()
    d = C.draw(im)
    C.bars(d, [('大阪', 2.5, C.GAP, 0), ('富山', 0.9, C.GAP, 0.15), ('札幌', 0.4, C.GAP, 0.3)], s / 4, 160, 330, 1250, 3.0, 100, 200, size=130)
    C.text(d, (1160, 800), 'どれも3km未満', 100, C.WHITE, 'black', 'ls', R(t, 'どれも3キロ'))
    return im


def ask(t, s):
    c = C.fit_ring('名城線', C.LEFT)
    im = C.rails(C.shot('nagoya', c), 'nagoya', c, a=0.2)
    q = C.on(c, C.ring_pts('名城線'))
    C.stroke(im, q, C.mix(C.BG, C.LOOP, 0.6), 10)
    d = C.side(im)
    C.text(d, (1190, 520), '初めから輪の', 100, C.WHITE, 'black', 'ls', stroke=8)
    C.text(d, (1190, 660), '計画なら？', 124, C.LOOP, 'black', 'ls', stroke=8)
    return im


C.chapter(3, '輪を閉じた最後の線路は、何キロだった？', [(0, yama, C.CITY), (at('大阪環状線も'), osaka, C.CITY), (at('札幌の路面'), sapporo, C.PHOTO), (at('富山の輪は'), toyama, C.PHOTO),
          (at('大阪、札幌、富山'), short, C.CREDIT_RAIL + '  |  長さ: 国会会議録、都市と交通 104号'), (at('では、初めから'), ask, C.CITY)], v)
