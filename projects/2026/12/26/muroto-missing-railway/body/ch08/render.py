"""全国の 8 組

  python3 body/ch08/render.py            書き出す
  python3 body/ch08/render.py --stills   場面ごとの静止画、--check で文字の検査
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(8)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)

P = {a: (a, p, b, q) for a, p, b, q in C.D['pairs']}
KEY = (('甲浦', '室戸岬のほかに', '高知県', '室戸岬'), ('三厩', '青森県の', '青森県', '津軽半島'), ('左沢', '山形県の', '山形県', '左沢〜荒砥'), ('茂木', '栃木県の', '栃木県', '烏山〜茂木'),
       ('上総亀山', '千葉県の、房総', '千葉県', '房総半島'), ('修善寺', '静岡県の', '静岡県', '伊豆半島'), ('九頭竜湖', '福井県と', '福井県・岐阜県', '県境'), ('宇和島', 'そして、四国の反対', '愛媛県・高知県', '宇和島〜宿毛'))
SRC = C.JAPANC + '  |  鉄道敷設法 別表、国会会議録'


def pair(im, c, a, col, r=16):
    _, p, _, q = P[a]
    x, y = C.pt(c, p[::-1]), C.pt(c, q[::-1])
    C.Pen().line([x, y], 9).put(im, col)
    for z in (x, y):
        C.marker(im, *z, C.WHITE if col == C.GAP else col, 9)
    return (x[0] + y[0]) / 2, (x[1] + y[1]) / 2


def lens(im, a, u):
    """途切れた所だけを、日本海の空いた所に置いた円の中へ拡大する。"""
    _, p, _, q = P[a]
    x0, y0, r = 330, 395, 235
    k = 210 / max(0.02, math.hypot((p[0] - q[0]) * 0.8, p[1] - q[1]) * 1.2)
    c = C.cam((p[1] + q[1]) / 2, (p[0] + q[0]) / 2, k, x0, y0)
    b = C.shot('japan', c, 1.0, False)
    C.rails(b, 'japan', c, C.RAIL, 1, 8)
    C.dots(b, C.on(c, [p, q]), C.GAP, 12, C.ease(u / 0.8))
    for z in (p, q):
        C.marker(b, *C.pt(c, z[::-1]), C.WHITE, 13)
    m = C.Image.new('L', (C.W, C.H), 0)
    C.ImageDraw.Draw(m).ellipse((x0 - r, y0 - r, x0 + r, y0 + r), fill=int(255 * C.ramp(u, -0.1)))
    im.paste(b, (0, 0), m)
    C.Pen().ring(x0, y0, r, 7).put(im, C.WHITE)
    return x0, y0, r


def search(t, s):
    c = C.zoom(C.JP, 1 + 0.02 * C.clamp(s / 10))
    im = C.shot('japan', c)
    C.rails(im, 'japan', c, C.RAIL, 0.75 * C.ease(s / 2), 2)
    d = C.side(im, 0.6)
    C.words(d, t, v, [(420, 'つなぐ計画が', 96, C.WHITE, '国がつなぐ'), (550, 'あったのに', 96, C.WHITE, '国がつなぐ'), (720, '途切れた鉄道は？', 88, C.GAP, '間が途切れた')])
    return im


def found(t, s):
    k = max([i for i, q in enumerate(KEY) if t >= at(q[1]) - 0.15] or [0])
    c = C.fit(130.5, 30.6, 146.2, 45.7, (330, 140, 1130, 915))
    im = C.shot('japan', c)
    C.rails(im, 'japan', c, C.WHITE, 0.25, 2)
    for i in range(k + 1):
        m = pair(im, c, KEY[i][0], C.GAP)
    u = t - at(KEY[k][1]) if k else s  # 1 組目は、場面の始まりから見せる
    x0, y0, r = lens(im, KEY[k][0], u)
    w = math.atan2(m[1] - y0, m[0] - x0)
    n = math.hypot(m[0] - x0, m[1] - y0)
    C.Pen().line([(x0 + r * math.cos(w), y0 + r * math.sin(w)), (x0 + (n - 34) * math.cos(w), y0 + (n - 34) * math.sin(w))], 5).ring(*m, 34, 6).put(im, C.WHITE)
    d = C.side(im, 0.6)
    a = C.ramp(u, -0.15)
    C.text(d, (1190, 420), KEY[k][2], 84, C.WHITE, 'black', 'ls', a, 8)
    C.text(d, (1190, 580), KEY[k][3], 112 if len(KEY[k][3]) < 7 else 92, C.GAP, 'black', 'ls', a, 8)
    C.num(d, 1190, 820, str(k + 1), '組目', 180, C.WHITE)
    return im


def kihara(t, s):
    im = C.blank()
    d = C.draw(im)
    if t < at('昔、木原線') - 0.15:
        C.text(d, (960, 420), 'いすみ鉄道', 200, C.RAIL, 'black', 'mm')
        C.text(d, (960, 660), '昔の名前は？', 130, C.WHITE, 'black', 'mm', C.ramp(s, 0.5))
        return im
    f = C.ease((t - at('木更津の木')) / 1.2)
    a = R(t, '昔、木原線')
    C.text(d, (480, 320), '木更津', 150, C.WHITE, 'black', 'mm', R(t, '木更津の木'))
    C.text(d, (1440, 320), '大原', 150, C.WHITE, 'black', 'mm', R(t, '木更津の木'))
    if 0 < f:
        d.line((330, 410, 830, 560), fill=C.rgba(C.OLD, f), width=9)
        d.line((1515, 410, 1010, 560), fill=C.rgba(C.OLD, f), width=9)
    C.text(d, (960, 670), '木原線', 250, C.OLD, 'black', 'mm', a)
    C.text(d, (960, 860), '名前だけが、つながった', 88, C.WHITE, 'black', 'mm', R(t, '名前だけが'))
    return im


def shrink(t, s):
    c = C.JP
    im = C.shot('japan', c)
    C.rails(im, 'japan', c, C.WHITE, 0.25, 2)
    for k in KEY:
        m = pair(im, c, k[0], C.GAP)
        if k[0] in ('三厩', '上総亀山'):
            C.Pen().ring(*m, 58 + 7 * math.sin(s * 5), 8).put(im, C.WHITE)
    d = C.side(im, 0.6)
    C.words(d, t, v, [(290, '8組のうち2組', 92, C.WHITE, None), (440, '津軽線', 104, C.GAP, '津軽線と'), (560, '久留里線', 104, C.GAP, '津軽線と'), (720, '2027年4月1日', 92, C.WHITE, '2027年'), (840, '一部を廃止の予定', 80, C.WHITE, '廃止される')])
    return im


C.chapter(8, '両側から来て途切れた鉄道は、日本にいくつある？', [
    (0, search, C.JAPANC), (at('線路のデータから'), found, SRC), (at('房総半島のいすみ'), kihara, '国会会議録 1980年10月31日'), (at('しかも、8組'), shrink, SRC + '  |  時事通信、JR東日本（2026年）')], v)
