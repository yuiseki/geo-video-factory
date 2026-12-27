"""国道174号はなぜ短いか

  python3 body/ch05/render.py [--stills | --check]
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(5)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)

NEAR = C.fit(135.1945, 34.6842, 135.2015, 34.6873, C.BOX)
WIDE = C.fit(135.1885, 34.6838, 135.2025, 34.6950, C.BOX)
SAN = (135.19435, 34.69315)  # 三宮の交差点
OLD = [(135.19855, 34.68471), (135.19847, 34.68547), (135.1980, 34.6864), (135.19746, 34.68765), (135.19641, 34.68931), (135.19530, 34.69151), SAN]
OLD2 = [(135.20150, 34.6962), (135.19674, 34.69405), (135.19512, 34.69340), SAN, (135.19249, 34.69237), (135.19013, 34.69101), (135.18892, 34.69006), (135.18707, 34.68921)]
NEW2 = [(135.20150, 34.6962), (135.19674, 34.69405), (135.19798, 34.69178), (135.19965, 34.68907), (135.20050, 34.68826), (135.19862, 34.68674), (135.19809, 34.68648), (135.19331, 34.68616), (135.18990, 34.68604), (135.18540, 34.68530)]
SHORT = [(135.19855, 34.68471), (135.19847, 34.68547), (135.19828, 34.68574), (135.19801, 34.6862), (135.19792, 34.68640)]


def near(f=1.0, dim=0.72, z=1.0):
    c = C.zoom(NEAR, z)
    im = C.over(C.shot('kobe16', c, dim), 'kobe', c)
    im = C.Image.blend(C.blank(), im, 0.8)
    if f > 0:
        C.stroke(im, C.cut(C.on(c, SHORT), f), C.RUN, 20)
    return im, c


def short(t, s):
    t1 = at('およそ190')
    im, c = near(C.ease((t - at('国道174号') + 0.1) / 2), z=1 + 0.02 * C.clamp(s / 17))
    d = C.side(im, 0.85)
    C.plate(d, *C.pt(c, (34.68471, 135.19855)), '神戸港の側', 60, C.WHITE, 'r', R(t, '神戸市の'))
    C.plate(d, *C.pt(c, (34.6864, 135.19792)), '国道2号', 60, C.WHITE, 'l', R(t, '神戸市の'))
    C.sign(im, 1490, 290, 174, 250)
    C.num(d, C.SIDE, 640, f'{190 * C.ease((t - t1) / 0.9):.0f}', 'm', 250, C.RUN, R(t, 'およそ190'))
    if t < at('459本の中') - 0.1:
        C.words(d, t, v, [(820, '歩いて3分以内', 98, C.WHITE, '歩いても')])
    else:
        C.words(d, t, v, [(820, 'いちばん短い', 110, C.WHITE, None)])
    return im


def wide(t, s):
    im = C.blank()
    d = C.draw(im)
    f = C.ease(s / 2.4)
    n = max(1, int(round(11 * f)))
    w = 128
    d.rounded_rectangle((960 - w * 5.5 - 16, 380, 960 + w * 5.5 + 16, 830), 10, fill=C.rgba(C.PANEL))
    for i in range(n):
        x = 960 + (i - 5) * w
        d.rectangle((x - w / 2 + 14, 400, x + w / 2 - 14, 810), fill=C.rgba(C.RUN))
    for i in range(1, 11):
        x = 960 + (i - 5.5) * w
        for y in range(400, 820, 70):
            d.rectangle((x - 3, y, x + 3, y + 40), fill=C.rgba(C.WHITE, 0.7))
    C.text(d, (900, 310), '広いところで', 100, C.WHITE, 'black', 'rs')
    C.num(d, 950, 310, str(n), '車線', 190, C.RUN)
    return im


def job(t, s):
    c = WIDE
    im = C.Image.blend(C.blank(), C.shot('kobe16', c), 0.62)
    C.stroke(im, C.cut(C.on(c, NEW2), C.ease(s / 1.8)), C.WHITE, 12)
    C.stroke(im, C.cut(C.on(c, SHORT), R(t, 'つなぐこと') if t > at('つなぐこと') - 0.2 else 0), C.RUN, 20)
    d = C.side(im, 0.85)
    C.plate(d, *C.pt(c, (34.6844, 135.1986)), '神戸の港', 64, C.WHITE, 'l', R(t, '神戸の港'))
    C.plate(d, *C.pt(c, (34.6861, 135.1915)), '国道2号', 64, C.WHITE, 'u', R(t, '国道2号を'))
    if t < at('大きな港と') - 0.1:
        C.words(d, t, v, [(460, '港と国道2号を', 92, C.WHITE, None), (640, 'つなぐ', 170, C.RUN, 'つなぐこと')])
    elif t < at('では、なぜ、ここ') - 0.1:
        C.words(d, t, v, [(460, '港と幹線を結ぶ', 92, C.WHITE, None), (640, '国道になれる', 108, C.RUN, '国道にできる')])
    else:
        C.words(d, t, v, [(460, 'なぜここまで', 108, C.WHITE, None), (660, '短い？', 200, C.RUN, '短いのでしょうか')])
    return im


def shift(t, s):
    c = WIDE
    im = C.Image.blend(C.blank(), C.shot('kobe16', c), 0.62)
    t2, t3 = at('ところが、国道2号'), at('つなぐ相手')
    u = C.ease((t - t2 - 0.6) / 2.2)
    A, B = (C.on(c, q) for q in (OLD2, NEW2))
    g = [C.along(A, i / 60) for i in range(61)]
    h = [C.along(B, i / 60) for i in range(61)]
    C.stroke(im, A, C.WHITE, 12, 1 - u)
    C.stroke(im, [(C.lerp(p[0], q[0], u), C.lerp(p[1], q[1], u)) for p, q in zip(g, h)] if u < 1 else B, C.WHITE, 12)
    if t < t3 - 0.1:
        C.stroke(im, C.cut(C.on(c, OLD), C.ease((t - at('昔はもっと')) / 1.6)), C.RUN, 20)
    else:
        C.dots(im, C.on(c, OLD), C.RUN, 10, 1, 0.55)
        C.stroke(im, C.on(c, SHORT), C.RUN, 20)
    d = C.side(im, 0.85)
    x, y = C.pt(c, SAN[::-1])
    C.marker(im, x, y, C.WHITE, 13)
    C.plate(d, x, y, '三宮の交差点', 60, C.WHITE, 'l', R(t, '三宮の') * (1 - C.ramp(t, at('道が削られた'))))
    C.plate(d, *C.pt(c, (34.6844, 135.1986)), '港', 64, C.WHITE, 'l')
    if t < t2 - 0.1:
        C.words(d, t, v, [(480, '昔はもっと', 108, C.WHITE, '昔はもっと'), (680, '長かった', 150, C.RUN, '長く、')])
    elif t < at('道が削られた') - 0.1:
        C.words(d, t, v, [(480, '国道2号が', 120, C.WHITE, None), (680, '海の側へ', 150, C.WHITE, '海の側へ')])
    else:
        C.words(d, t, v, [(480, 'ゴールが', 140, C.WHITE, 'ゴールが'), (680, '近くなった', 134, C.RUN, 'ゴールが')])
    return im


C.chapter(5, 'いちばん短い国道は、なぜ約190mしかない？', [
    (0, short, f'{C.PHOTO}  |  長さ: 道路統計年報2025（国土交通省）'), (at('短いのに、'), wide, '車線の数: 神戸市建設局への取材（乗りものニュース 2017年）  |  模式図'), (at('この道の仕事'), job, C.PHOTO),
    (at('神戸市の説明'), shift, f'{C.PHOTO}  |  神戸市建設局の説明（乗りものニュース 2017年）  |  昔の道筋は、いまの道から描いた目安')], v)
