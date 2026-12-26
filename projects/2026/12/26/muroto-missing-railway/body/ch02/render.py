"""山の無いトンネルと、列車を 12 年待ったレール

  python3 body/ch02/render.py            書き出す
  python3 body/ch02/render.py --stills   場面ごとの静止画、--check で文字の検査
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(2)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)


def south(t, s):
    c = C.zoom(C.fit(134.05, 33.52, 134.75, 34.12, (70, 150, 1120, 900)), 1 + 0.03 * C.clamp(s / 8))
    im = C.ground(c)
    q = C.on(c, C.L['徳島牟岐'] + C.L['牟岐阿波海南'] + C.L['海部甲浦'][:1])
    f = C.ease((s - 0.2) / 3.5)
    C.stroke(im, C.cut(q, f), C.RAIL, 14)
    d = C.side(im)
    C.marker(im, *q[0], C.WHITE)
    C.plate(d, *q[0], '徳島', 64, side='l')
    if f > 0.98:
        C.marker(im, *q[-1], C.WHITE)
        C.plate(d, *q[-1], '海部', 64, side='l')
    C.num(d, 1190, 480, '1973', '年', 210, C.WHITE, R(t, '1973年'))
    C.words(d, t, v, [(660, '海部駅まで届く', 96, C.RAIL, '海部駅まで')])
    return im


def odd(t, s):
    c = C.cam(33.59485, 134.35235, C._layers()['tunnel18']['k'] * (1.2 + 0.03 * s), 600, 540)
    im = C.shot('tunnel18', c, 0.95)
    x, y = C.pt(c, (33.59486, 134.35235))
    C.Pen().ring(x, y, 95 + 6 * math.sin(s * 5), 9).put(im, C.WHITE)
    d = C.side(im, 0.85)
    if t < at('長さ44') - 0.1:
        C.words(d, t, v, [(400, '海部駅のそば', 96, C.WHITE, None), (560, 'トンネルなのに', 96, C.WHITE, 'トンネルなのに'), (710, '山がない', 150, C.GAP, '上に山が')])
    else:
        C.words(d, t, v, [(400, '長さ', 90, C.WHITE, None), (780, '筒だけが立つ', 104, C.WHITE, 'コンクリートの')])
        C.num(d, 1190, 620, '44', 'm', 240, C.RAIL)
    return im


HILL = lambda x, h: 760 - h * math.exp(-((x - 960) / 330) ** 2)


def hill(t, s):
    """丘をくり抜いた筒と、削られた丘。"""
    im = C.blank()
    cut = C.ease((t - at('その後、家を') - 0.8) / 4)
    top = 430 * (1 - cut)
    xs = range(0, C.W + 1, 20)
    if top > 2:
        C.Pen().poly([(x, HILL(x, top)) for x in xs] + [(C.W, 760), (0, 760)]).put(im, C.mix(C.ROAD, C.BG, 0.45))
    C.Pen().poly([(0, 760), (C.W, 760), (C.W, 900), (0, 900)]).put(im, C.mix(C.WHITE, C.BG, 0.72))
    d = C.draw(im)
    d.rounded_rectangle((790, 600, 1130, 762), 20, fill=C.rgba((150, 146, 150)), outline=C.rgba(C.WHITE), width=7)
    C.Pen().line([(0, 744), (C.W, 744)], 12).put(im, C.RAIL)
    for i, x in enumerate((180, 400, 600, 1330, 1530, 1740)):
        a = C.ramp(cut, 0.5 + 0.08 * i, 0.1)
        if a > 0:
            C.Pen().poly([(x - 65, 725), (x + 65, 725), (x + 65, 635), (x, 575), (x - 65, 635)]).put(im, C.WHITE, a * 0.9)
    d = C.draw(im)
    if cut < 0.05:
        C.text(d, (960, 230), '1973年', 120, C.WHITE, 'black', 'mm', C.ramp(s, 0.2))
        C.text(d, (960, 860), '丘をくり抜いたトンネル', 72, C.WHITE, 'black', 'mm', C.ramp(t, at('小さな丘')))
    else:
        C.text(d, (960, 230), '丘だけが消えた', 130, C.GAP, 'black', 'mm', R(t, '丘が消えて'))
        C.text(d, (960, 860), '家を建てる土地にした', 72, C.WHITE, 'black', 'mm', C.ramp(cut, 0.5))
    return im


def real(t, s):
    c = C.zoom(C.fit(134.270, 33.538, 134.372, 33.602, (70, 150, 1120, 900)), 1 + 0.02 * C.clamp(s / 12))
    im = C.shot('asa', c)
    q = C.on(c, C.L['海部甲浦'])
    C.stroke(im, C.cut(q, C.ease(s / 2.5)), C.RAIL, 12)
    a = R(t, 'その55')
    for l in C.D['tunnels']:
        C.stroke(im, C.on(c, l), C.WHITE, 20, a, 3)
    d = C.side(im)
    C.ends(im, c, 1, ('海部', '甲浦', '宍喰'))
    C.num(d, 1190, 400, '8.5', 'km', 200, C.RAIL, R(t, '8.5'))
    C.num(d, 1190, 660, '55', '%', 260, C.WHITE, a)
    C.words(d, t, v, [(790, 'がトンネル（白）', 80, C.WHITE, 'その55')])
    return im


def wait(t, s):
    im = C.blank()
    x0, x1, y = 260, 1660, 560
    f = C.ease((t - at('それでも') + 0.2) / 3)
    C.Pen().line([(x0, y), (x1, y)], 10).put(im, C.MUTED)
    C.Pen().line([(x0, y), (C.lerp(x0, x1, f), y)], 22).put(im, C.GAP)
    C.marker(im, x0, y, C.WHITE, 20)
    if f > 0.98:
        C.marker(im, x1, y, C.WHITE, 20)
    d = C.draw(im)
    C.text(d, (x0, 430), '1980年', 110, C.WHITE, 'black', 'mm')
    C.text(d, (x0 + 20, 680), 'レールを敷く', 72, C.RAIL, 'black', 'mm')
    b = R(t, '1992年')
    C.text(d, (x1, 430), '1992年', 110, C.WHITE, 'black', 'mm', b)
    C.text(d, (x1 - 20, 680), '最初の列車', 72, C.RAIL, 'black', 'mm', b)
    C.num(d, 960, 860, '12', '年待った', 190, C.GAP, R(t, 'レールは12年'), 'm')
    return im


C.chapter(2, '海部駅のそばのトンネルには、なぜ山がない？', [
    (0, south, C.MAPS), (at('海部駅のすぐ'), odd, C.PHOTO), (at('雑誌の記事'), hill, '模式図  |  週刊現代 2015年10月17日号（現代ビジネス）の記事から'),
    (at('ところが、ここから'), real, C.MAPS + '  |  割合: 線路のデータから計算'), (at('途中の宍喰'), wait, '阿佐海岸鉄道 会社案内')], v)
