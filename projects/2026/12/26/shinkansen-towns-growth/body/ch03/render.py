"""1997 年の国会の説明

  python3 body/ch03/render.py [--stills | --check]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402

v = C.chapter_voice(3)
at = v.at
R = lambda t, s, lead=0.15: C.ramp(t, at(s) - lead)
DIET = '国会会議録 1997年4月4日 衆議院運輸委員会'
CITY = {'仙台': (38.26, 140.882, 1), '盛岡': (39.70, 141.136, 1), '青森': (40.827, 140.693, 0), '八戸': (40.509, 141.431, 0)}
CAM = C.fit(138.6, 37.7, 142.6, 41.3, (60, 140, 1130, 910))


def diet(t, s):
    c = C.zoom(CAM, 1 + 0.02 * C.clamp(s / 14))
    im = C.shot('japan', c)
    a, b = R(t, '仙台や盛岡'), R(t, '青森や八戸')
    # 1997 年に走っていたのは盛岡まで
    q = [[p for p in l if p[1] < 39.71] for l in C.D['rail']['shinkansen']]
    p = C.Pen()
    for l in q:
        if len(l) > 1:
            p.line(C.on(c, l), 6)
    p.put(im, C.WHITE, 0.8)
    d = C.side(im, 0.6)
    for n, (la, lo, k) in CITY.items():
        u = a if k else b
        C.marker(im, *C.pt(c, (la, lo)), C.UP if k else C.RIVAL, 20, u)
        C.plate(d, *C.pt(c, (la, lo)), n, 72, C.UP if k else C.RIVAL, 'l', u)
    C.text(d, (1190, 260), '国会の説明' if t < at('仙台と盛岡、') - 0.1 else 'この動画の計算', 80, C.WHITE, 'black', 'ls', 1, 8)
    mine = t >= at('仙台と盛岡、') - 0.1
    C.text(d, (1190, 390), '駅がある街', 80, C.UP, 'black', 'ls', a, 8)
    C.num(d, 1190, 560, '1.32' if mine else '約1.3', '倍', 170, C.UP, R(t, 'およそ1.3'))
    C.text(d, (1190, 690), '駅が無かった街', 80, C.RIVAL, 'black', 'ls', b, 8)
    C.num(d, 1190, 860, '1.09' if mine else '約1.05', '倍', 170, C.RIVAL, R(t, 'およそ1.05'))
    return im


def back(t, s):
    """1955、1975、1995 年の人口を、1955 年を 1 とした線で描く。先に右半分、次に左半分を見せる。"""
    im = C.blank()
    d = C.draw(im)
    X, Y = {1955: 230, 1975: 790, 1995: 1350}, lambda q: 830 - (q - 0.9) * 420
    f = C.ease((t - at('では、時計を') - 0.4) / 2.2)
    x0 = C.lerp(X[1975], X[1955], f)
    for a, b, col, n in ((1.64, 1.64 * 1.32, C.UP, '仙台と盛岡'), (1.35, 1.35 * 1.09, C.RIVAL, '青森と八戸')):
        pts = [(X[1955], Y(1)), (X[1975], Y(a)), (X[1995], Y(b))]
        C.Pen().line(pts[1:], 14).put(im, col)
        if f > 0:
            C.Pen().line([(x0, C.lerp(Y(a), Y(1), f)), pts[1]], 14).put(im, col)
        C.marker(im, *pts[1], col, 18)
        C.marker(im, *pts[2], col, 18)
        C.text(d, (X[1995] + 40, Y(b)), n, 80, col, 'black', 'lm')
    for y, u in ((1955, f), (1975, 1), (1995, 1)):
        C.text(d, (X[y], 880), f'{y}年', 68, C.WHITE, 'black', 'mm', u)
    d.line((X[1975], 180, X[1975], 835), fill=C.rgba(C.SOFT, 0.7), width=4)
    a = R(t, '新幹線は、まだ')
    C.text(d, (X[1975] - 30, 220), '新幹線なし', 80, C.WHITE, 'black', 'rs', a)
    C.text(d, (430, 420), '1.64倍', 116, C.UP, 'black', 'mm', R(t, '1.64倍'), 8)
    C.text(d, (590, 800), '1.35倍', 100, C.RIVAL, 'black', 'mm', R(t, '1.35倍'), 8)
    C.text(d, (1190, 760), '差は前からあった', 82, C.WHITE, 'black', 'ls', R(t, '差は、駅'), 8)
    return im


def caution(t, s):
    im = C.blank()
    d = C.draw(im)
    C.middle(d, 260, '説明の数字は、間違いではない', 104)
    C.middle(d, 470, '駅ができた後だけを見ると', 96, C.WHITE, R(t, 'ただ、駅が'))
    C.middle(d, 640, '前からあった差まで', 120, C.RIVAL, R(t, '前からあった差'))
    C.middle(d, 810, '新幹線の力に見える', 120, C.UP, R(t, '新幹線の力に'))
    return im


C.chapter(3, '国会の説明では、なぜ沿線の街が伸びていた？', [
    (0, diet, f'{DIET}  |  {C.MAPS}'), (at('では、時計を'), back, C.CALC), (at('説明の数字は'), caution, f'{DIET}  |  {C.CENSUS}')], v)
