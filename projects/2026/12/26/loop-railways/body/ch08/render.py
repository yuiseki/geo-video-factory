"""神戸の 2 本の地下鉄のすき間と、次の輪になりそうな岡山

  python3 body/ch08/render.py            body/ch08/candidates/ch08.mp4 を書き出す
  python3 body/ch08/render.py --stills   場面ごとの静止画の一覧
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(8)
D = C.DATA()
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)
SAME = f'{C.CREDIT_RAIL}  |  {C.CREDIT_CALC}  |  同じ縮尺'

K = D['plans']['神戸 市営地下鉄']
YAMA, KAI = K['ring'][:K['split']], K['ring'][K['split']:]
OKA = D['plans']['岡山 ハレノワ線']['ring']
NEW = [OKA[-1], [OKA[0][0], OKA[-1][1]], OKA[0]]   # 大雲寺前から西大寺町へ。道の角を 1 回曲がる概略
KW = C.fit(135.137, 34.644, 135.206, 34.710, C.LEFT)


def kobe(t, s):
    c = C.zoom(KW, 1 + 0.02 * C.clamp(s / 30))
    im = C.shot('kobe', c, 0.55)
    A, B = C.on(c, YAMA), C.on(c, KAI)
    if t < at('神戸の山手線は') - 0.1:
        C.dashed(im, C.cut(A + B + [A[0]], C.ease((t - at('1968年')) / 4)), C.PLAN, 12) if t > at('1968年') else None
    else:
        k = C.nearest(YAMA, D['stations']['神戸']['大倉山|山手線'])   # 1983 年に開いたのは、新長田から大倉山まで
        C.stroke(im, C.cut(A[:k + 1], C.ease((t - at('神戸の山手線は')) / 2)), C.OTHER, 15)
        if t > at('海岸線は、2001'):
            C.stroke(im, C.cut(A[k:], C.ease((t - at('海岸線は、2001')) / 1)), C.OTHER, 15)
            C.stroke(im, C.cut(B, C.ease((t - at('海岸線は、2001')) / 2)), C.WHITE, 15)
    near = t > at('2本の線路は') - 0.1
    e, w = [(A[-1][i] + B[0][i]) / 2 for i in (0, 1)], [(A[0][i] + B[-1][i]) / 2 for i in (0, 1)]
    if near:
        for (x, y), k in ((w, '西の新長田'), (e, '東の三宮')):
            C.Pen().ring(x, y, 50 + 6 * math.sin(s * 5), 8).put(im, C.GAP, R(t, k))
    d = C.side(im)
    if near:
        C.plate(d, *w, '新長田', side='r', a=R(t, '西の新長田'), gap=66)
        C.plate(d, *e, '三宮', side='l', a=R(t, '東の三宮'), gap=66)
    if t < at('神戸の山手線は') - 0.1:
        C.text(d, (1190, 440), '神戸', 180, C.WHITE, 'black', 'ls', stroke=8)
        C.num(d, 1190, 680, '1968', '年', 170, C.WHITE, R(t, '1968年'))
        C.text(d, (1190, 830), '環状線に、の答え', 76, C.PLAN, 'black', 'ls', R(t, '環状線にする'), 8)
    elif not near:
        C.text(d, (1190, 350), '山手線', 84, C.OTHER, 'black', 'ls', stroke=8)
        C.num(d, 1190, 510, '1983', '年', 160, C.OTHER, R(t, '1983年'))
        C.text(d, (1190, 670), '海岸線', 84, C.WHITE, 'black', 'ls', R(t, '海岸線は、2001'), 8)
        C.num(d, 1190, 830, '2001', '年', 160, C.WHITE, R(t, '2001年'))
    else:
        C.text(d, (1190, 620), 'あと少しで輪？', 92, C.WHITE, 'black', 'ls', R(t, 'あと少しで'), 8)
    return im


def gap(t, s):
    st = D['stations']['神戸']
    p, q = st['三宮|山手線'][::-1], st['三宮・花時計前|海岸線'][::-1]
    c = C.move(KW, C.fit(min(p[1], q[1]) - 0.0012, 34.6908, max(p[1], q[1]) + 0.0012, 34.6952, C.LEFT), s / 1.6)
    im = C.over(C.shot('kobe', c, 0.6), 'sannomiya', c, C.clamp((c[2] - 40000) / 40000))
    C.shade(im, (0, 0, C.W, C.H), 0.35)
    for l, col in ((D['lines']['yamate'], C.OTHER), (D['lines']['kaigan'], C.WHITE)):
        for r in l:
            C.stroke(im, C.on(c, r), col, 15)
    a, b = C.pt(c, p), C.pt(c, q)
    g = C.ease((t - at('およそ400')) / 0.8)
    if g > 0:
        C.Pen().dash(a, (C.lerp(a[0], b[0], g), C.lerp(a[1], b[1], g)), 14, 26, 18).put(im, C.GAP)
    C.marker(im, *a, C.OTHER, 20)
    C.marker(im, *b, C.WHITE, 20)
    d = C.side(im)
    k = C.ramp(s, 1.3)
    C.plate(d, *a, '山手線 三宮', side='u', a=k)
    C.plate(d, b[0] - 120, b[1], '海岸線 三宮・花時計前', side='d', a=k)
    C.num(d, 1190, 620, '約400', 'm', 200, C.GAP, R(t, 'およそ400'))
    return im


def apart(t, s):
    c = KW
    im = C.shot('kobe', c, 0.5)
    A, B = C.on(c, YAMA), C.on(c, KAI)
    C.stroke(im, A, C.OTHER, 15)
    C.stroke(im, B, C.WHITE, 15)
    z = lambda k: 1 - abs((s / 5 + k) % 2 - 1)
    C.train(im, *C.along(A, z(0)))
    C.train(im, *C.along(B, z(0.4)))
    d = C.side(im)
    if t < at('海岸線は、建設費') - 0.1:
        C.text(d, (1190, 560), '別々の電車', 116, C.WHITE, 'black', 'ls', stroke=8)
    elif t < at('神戸市が、なぜ') - 0.1:
        C.text(d, (1190, 460), '海岸線は', 88, C.WHITE, 'black', 'ls', stroke=8)
        C.text(d, (1190, 600), 'トンネルも電車も', 78, C.WHITE, 'black', 'ls', R(t, 'トンネルも'), 8)
        C.text(d, (1190, 740), '小さめ', 150, C.WHITE, 'black', 'ls', R(t, '小さめに'), 8)
    else:
        C.text(d, (1190, 480), 'つながない理由', 88, C.WHITE, 'black', 'ls', stroke=8)
        C.text(d, (1190, 620), '資料は', 100, C.WHITE, 'black', 'ls', R(t, '理由を書いた'), 8)
        C.text(d, (1190, 750), '見つからず', 116, C.WHITE, 'black', 'ls', R(t, '見つかりません'), 8)
    return im


def okayama(t, s):
    c = C.zoom(C.fit_ring(None, C.LEFT, pts=OKA), 0.92 + 0.04 * C.clamp(s / 20))
    im = C.shot('okayama', c, 0.6)
    done = t > at('予定どおりに') - 0.1
    for l in D['lines']['okaden']:
        C.stroke(im, C.on(c, l), C.WHITE, 11)
    q = C.on(c, NEW)
    if done:
        C.stroke(im, C.on(c, OKA), C.LOOP, 15)
        C.stroke(im, q, C.LOOP, 15)
    elif t > at('あと600') - 0.2:
        C.dashed(im, C.cut(q, C.ease((t - at('あと600') + 0.2) / 1.2)), C.PLAN, 15)
    d = C.side(im)
    C.text(d, (1190, 340), '岡山の路面電車', 80, C.WHITE, 'black', 'ls', stroke=8)
    if not done:
        C.num(d, 1190, 560, '約600', 'm', 200, C.PLAN, R(t, 'あと600'))
        C.text(d, (1190, 720), '目標は2029年度中', 72, C.WHITE, 'black', 'ls', R(t, '2029年度中'), 8)
    else:
        C.num(d, 1190, 640, '12', '本目？', 260, C.LOOP, R(t, '12本目'))
    return im


POS = {'山手線': (160, 460), '大江戸線の輪': (450, 440), '名城線': (760, 440), '大阪環状線': (1030, 440), '札幌市電': (1290, 350), '広島電鉄 循環線': (1520, 350), '松山 環状線': (1750, 350),
       'ディズニーリゾートライン': (1190, 620), '富山 環状線': (1380, 620), 'ポートライナー': (1550, 620), 'ユーカリが丘線': (1730, 620)}


def ten(t, s):
    im = C.blank()
    for i, n in enumerate(C.ALL):
        C.glyph(im, n, *POS[n], 32, C.LOOP, 8, C.ease((s - 0.1 * i) / 0.6))
    d = C.draw(im)
    if t < at('大きな輪は、長く') - 0.1:
        C.num(d, 960, 890, '11', '本', 190, C.LOOP, C.ramp(s, 0.9), 'm')
    elif t < at('けれども、最後') - 0.1:
        C.text(d, (960, 870), '大きな輪は、長くて高い', 104, C.WHITE, 'black', 'ms')
    else:
        C.text(d, (960, 870), '短い線路で、閉じた輪もある', 100, C.WHITE, 'black', 'ms')
    return im


def yours(t, s):
    c = C.fit(128.8, 30.6, 146.2, 45.7, (60, 130, 1130, 915))
    c = C.zoom(c, 1 + 0.03 * C.clamp(s / 6))
    im = C.rails(C.shot('japan', c), 'japan', c, C.WHITE, 0.8, 2)
    d = C.side(im, 0.5)
    C.text(d, (1190, 520), 'あなたの街は', 100, C.WHITE, 'black', 'ls', stroke=8)
    C.text(d, (1190, 680), 'あと何km？', 124, C.LOOP, 'black', 'ls', R(t, 'あと何キロ'), 8)
    return im


H = f'{C.PHOTO}  |  神戸市交通局の年史'
C.chapter(8, '線路が2本ともできたのに、輪にならなかった街は？', [(0, kobe, H), (at('ところが三宮'), gap, f'{C.PHOTO}  |  駅の中心どうしの距離を計算'), (at('神戸の山手線と海岸線は'), apart, H),
          (at('一方、次の輪'), okayama, f'{C.PHOTO}  |  岡山市の資料（2026年1月）  |  新しい線路は概略'), (at('乗り換えずに1周'), ten, SAME), (at('あなたの街'), yours, C.MAPC)], v)
