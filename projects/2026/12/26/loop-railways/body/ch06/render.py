"""大江戸線は数字の 6 の形で、1 周する電車は 1 日に 2 本。ほかの地方の、輪に見える線路

  python3 body/ch06/render.py            body/ch06/candidates/ch06.mp4 を書き出す
  python3 body/ch06/render.py --stills   場面ごとの静止画の一覧
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(6)
D = C.DATA()
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)
SAME = f'{C.CREDIT_RAIL}  |  {C.CREDIT_CALC}  |  同じ縮尺'

TOCHO, ROPPONGI = (35.69073, 139.69345), (35.6629, 139.7314)


def loop28(t, s):
    c = C.fit_ring('大江戸線の輪', C.LEFT)
    im = C.rails(C.shot('tokyo', c), 'tokyo', c, a=0.18)
    q = C.on(c, C.ring_pts('大江戸線の輪'))
    C.stroke(im, C.cut(q, C.ease((s + 0.3) / 3)), C.LOOP, 15)
    d = C.side(im)
    C.text(d, (1190, 330), '大江戸線', 116, C.WHITE, 'black', 'ls', stroke=8)
    C.num(d, 1190, 560, '約28', 'km', 200, C.LOOP, R(t, 'およそ28'))
    C.text(d, (1190, 700), '名城線は26.4km', 72, C.WHITE, 'black', 'ls', R(t, '名城線の輪よりも') * (1 - R(t, 'では、大江戸線に', 0.7)), 7)
    C.text(d, (1190, 720), '1周できる？', 108, C.WHITE, 'black', 'ls', R(t, 'では、大江戸線に'), 8)
    return im


PATH = D['oedo_path']
i0 = min(range(len(PATH)), key=lambda i: math.hypot(PATH[i][0] - TOCHO[1], PATH[i][1] - TOCHO[0]))


def ride(t, s):
    """光が丘から都庁前へ、輪を回って都庁前へ戻る。"""
    c = C.fit(139.625, 35.648, 139.803, 35.766, C.LEFT)
    im = C.rails(C.shot('tokyo', c), 'tokyo', c, a=0.15)
    a, b = C.on(c, PATH[:i0 + 1]), C.on(c, PATH[i0:])
    C.stroke(im, a, C.mix(C.BG, C.OTHER, 0.45), 9)
    C.stroke(im, b, C.mix(C.BG, C.OTHER, 0.45), 9)
    t1, t2 = at('都庁前駅から、輪に'), at('都庁前駅に戻ってきます') + 0.6
    f, g = C.ease(s / max(0.5, t1 - at('光が丘から'))), C.ease((t - t1) / (t2 - t1))
    C.stroke(im, C.cut(a, max(f, 0.01)), C.OTHER, 14)
    if g > 0:
        C.stroke(im, C.cut(b, g), C.OTHER, 14)
    C.train(im, *(C.along(b, g) if g > 0 else C.along(a, max(f, 0.01))))
    x, y = C.pt(c, TOCHO)
    late = t > at('ところが、戻って') - 0.1
    if late:
        C.Pen().ring(x, y, 44 + 6 * math.sin(s * 6), 8).put(im, C.GAP)
    if t > at('六本木のような') - 0.1:
        C.marker(im, *C.pt(c, ROPPONGI), C.WHITE, 13)
    d = C.side(im)
    C.plate(d, x, y, '都庁前', side='l')
    C.plate(d, *a[0], '光が丘', side='r', a=1 - R(t, 'ところが、戻って'))
    C.plate(d, *C.pt(c, ROPPONGI), '六本木', side='d', a=R(t, '六本木、両国'))
    C.plate(d, *C.pt(c, (35.6967, 139.7977)), '両国', side='l', a=R(t, '両国'))
    C.plate(d, *C.pt(c, (35.7020, 139.7450)), '飯田橋', side='u', a=R(t, '飯田橋と'))
    if late and t < at('都庁前駅から乗った') - 0.1:
        C.text(d, (1190, 520), '都庁前が', 100, C.WHITE, 'black', 'ls', stroke=8)
        C.text(d, (1190, 730), '終点', 190, C.GAP, 'black', 'ls', R(t, '都庁前駅が終点', 0.5), 8)
    elif late and t < at('けれども、六本木') - 0.1:
        C.text(d, (1190, 520), '都庁前から乗れば', 78, C.WHITE, 'black', 'ls', stroke=8)
        C.text(d, (1190, 660), '1周できる', 118, C.OTHER, 'black', 'ls', stroke=8)
    elif late:
        C.text(d, (1190, 520), '途中の駅からは', 88, C.WHITE, 'black', 'ls', stroke=8)
        C.text(d, (1190, 680), '乗り換え', 140, C.GAP, 'black', 'ls', R(t, '都庁前で乗り換え'), 8)
    return im


def six(t, s):
    c = C.fit(139.625, 35.648, 139.803, 35.766, C.LEFT)
    im = C.blank()
    C.stroke(im, C.cut(C.on(c, PATH), C.ease(s / 2)), C.OTHER, 18)
    d = C.draw(im)
    C.text(d, (1500, 560), '6', 620, C.OTHER, 'black', 'mm', R(t, '数字の6'))
    return im


def lap(t, s):
    """都庁前を出て、輪を 1 周して、都庁前で終わる 2 本。5:00 発は六本木まわり、23:47 発は飯田橋まわり。"""
    c = C.fit(139.625, 35.648, 139.803, 35.766, C.LEFT)
    im = C.rails(C.shot('tokyo', c), 'tokyo', c, a=0.15)
    b = C.on(c, PATH[i0:])
    C.stroke(im, C.on(c, PATH[:i0 + 1]), C.mix(C.BG, C.OTHER, 0.45), 9)
    C.stroke(im, b, C.mix(C.BG, C.LOOP, 0.45), 9)
    x, y = C.pt(c, TOCHO)
    A, B, Z = at('1本は、朝'), at('もう1本は'), at('大江戸線の輪だけ')
    now = None
    if A - 0.1 < t < Z - 0.1:
        t0, t1, q, m0, m1 = (A, B, b, 300, 360) if t < B - 0.1 else (B, Z, b[::-1], 1427, 1488)
        g = C.ease((t - t0 - 1.2) / (t1 - t0 - 2.4))
        C.stroke(im, C.cut(q, max(g, 0.004)), C.LOOP, 15)
        C.train(im, *C.along(q, g))
        m = round(m0 + (m1 - m0) * g)
        now = f'{m // 60 % 24}:{m % 60:02d}'
    elif t >= Z - 0.1:
        C.stroke(im, b, C.LOOP, 15)
        for q in (b, b[::-1]):
            C.train(im, *C.along(q, (s / 14) % 1))
    d = C.side(im)
    C.plate(d, x, y, '都庁前', side='l')
    C.plate(d, *C.pt(c, ROPPONGI), '六本木', side='d')
    C.plate(d, *C.pt(c, (35.7020, 139.7450)), '飯田橋', side='u')
    if now:
        C.text(d, (1190, 400), '朝の1本' if t < B - 0.1 else '夜の1本', 92, C.WHITE, 'black', 'ls', stroke=8)
        C.text(d, (1190, 640), now, 230, C.LOOP, 'black', 'ls', stroke=8)
        C.text(d, (1190, 780), '都庁前に到着', 84, C.WHITE, 'black', 'ls', 1.0 if g >= 0.999 else 0, 8)
    elif t < A:
        C.text(d, (1190, 480), '都庁前を出て', 92, C.WHITE, 'black', 'ls', R(t, '都庁前駅を出て'), 8)
        C.text(d, (1190, 630), '都庁前で終わる', 92, C.LOOP, 'black', 'ls', R(t, '都庁前駅で終わる'), 8)
    elif t < at('この2本があるので') - 0.1:
        C.text(d, (1190, 460), '1周する電車は', 92, C.WHITE, 'black', 'ls', stroke=8)
        C.text(d, (1190, 640), '1日2本', 160, C.LOOP, 'black', 'ls', stroke=8)
        C.text(d, (1190, 780), '5:00と23:47', 92, C.WHITE, 'black', 'ls', stroke=8)
    else:
        C.text(d, (1190, 520), '大江戸線も', 100, C.WHITE, 'black', 'ls', stroke=8)
        C.text(d, (1190, 680), '11本の1つ', 124, C.LOOP, 'black', 'ls', stroke=8)
    return im


def hakodate(t, s):
    c = C.zoom(C.fit_ring('hakodate', C.LEFT), 1 + 0.03 * C.clamp(s / 9))
    im = C.shot('hakodate', c)
    C.stroke(im, C.cut(C.on(c, C.ring_pts('hakodate')), C.ease((t - at('北海道の') + 0.5) / 3)), C.OTHER, 14)
    x, y = C.pt(c, (42.0633, 140.6775))
    d = C.side(im)
    C.text(d, (1190, 380), '北海道の函館線', 76, C.WHITE, 'black', 'ls', stroke=7)
    C.num(d, 1190, 600, '約54', 'km', 210, C.OTHER, R(t, 'およそ54'))
    if t > at('駒ヶ岳') - 0.2:
        C.marker(im, x, y, C.WHITE, 12)
        C.plate(d, x, y, '駒ヶ岳', side='u')
    return im


def others(t, s):
    im = C.blank()
    C.glyph(im, 'chuo', 520, 480, 34, C.OTHER, 11, C.ease(s / 1.6))
    C.glyph(im, 'nagasaki', 1400, 480, 34, C.OTHER, 11, C.ease((t - at('長崎県の') + 0.2) / 1.6))
    d = C.draw(im)
    C.text(d, (520, 230), '長野県 中央線', 72, C.WHITE, 'black', 'ms')
    C.text(d, (1400, 230), '長崎県 長崎線', 72, C.WHITE, 'black', 'ms', R(t, '長崎県の'))
    for x in (520, 1400):
        C.num(d, x, 860, '約35', 'km', 150, C.OTHER, R(t, 'およそ35'), 'm')
    return im


def ask(t, s):
    im = C.blank()
    C.dashed(im, C.on(C.fit_ring(None, (560, 170, 1360, 700), pts=D['plans']['エイトライナーとメトロセブン']['ring']), D['plans']['エイトライナーとメトロセブン']['ring']), C.PLAN, 13)
    d = C.draw(im)
    C.text(d, (960, 860), '計画の輪は、どうなった？', 112, C.PLAN, 'black', 'ms')
    return im


J = f'{C.CITY}  |  行き先: 東京都交通局の時刻表'
C.chapter(6, '大江戸線は、輪に見えるのに1周できる？', [(0, loop28, f'{C.CITY}  |  {C.CREDIT_CALC}'), (at('光が丘から'), ride, J), (at('大江戸線の線路は'), six, C.CREDIT_RAIL), (at('ところが、時刻表を'), lap, f'{C.CITY}  |  時刻表: 東京都交通局・公共交通オープンデータ'), (at('輪に見える線路は'), hakodate, f'{C.MAPC}  |  {C.CREDIT_CALC}'),
          (at('長野県の'), others, SAME), (at('では、輪になる'), ask, f'{C.CREDIT_RAIL}  |  計画の線は経由地を結んだ概略')], v)
