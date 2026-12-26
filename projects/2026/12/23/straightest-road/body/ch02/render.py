"""30.7 km の道の正体: 帯の上では日本一に見えるが、橋のたもとで約 50 m 食い違っていた (空中写真)。

  python3 body/ch02/render.py            body/ch02/candidates/ch02.mp4 を書き出す
  python3 body/ch02/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch02.jpg)
"""
import math
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402

v = C.chapter_voice(2)
D = C.DATA()
t_town = v.at('上士幌町から')
t_name = v.at('道の名前は')
t_band = v.at('地図の線に、幅40')
t_new = v.at('計算の上では')
t_but = v.at('ところが、空中写真')
t_bridge = v.at('士幌町の、川に')
t_cross = v.at('北から来た道と')
t_50 = v.at('ずれの大きさ')
t_car = v.at('北から来た車は')
t_miss = v.at('2本の道はどちらも')
t_split = v.at('一本道として')
t_ans = v.at('日本でいちばんまっすぐな道は')
t_wide = v.at('ただしそれは')
t_thin = v.at('物差しを細くすると')

MIDC = C.fit(141.3, 42.85, 144.0, 43.8, (80, 150, 1840, 960))
TOK = C.fit(142.95, 43.02, 143.75, 43.335, (700, 150, 1840, 960))
PH = C.fit(143.13, 43.03, 143.47, 43.325, (700, 150, 1840, 960))
A, B = C.chord_pts('tok30')
CR = (43.1652, 143.2798)
JN, JS = (43.1652, 143.280098), (43.16517, 143.279532)   # 北の道と南の道が、東西の道に出る点 (空中写真から)
NORTH = [(43.17062, 143.28103), (43.1657, 143.27995), JN]
SOUTH = [JS, (43.16409, 143.27916), (43.1622, 143.2788)]


def find(t, s):
    """十勝平野の北。線が北から南へ伸びる。"""
    c = C.move(MIDC, TOK, s / 1.8)
    im = C.over(C.shot('hokkaido', c), 'tokachi', c, C.clamp((c[2] - 800) / 700))
    f = C.clamp((t - t_town + 0.2) / 3.0) if t > t_town - 0.2 else 0
    C.chord(im, c, 'tok30', C.mix(C.BG, C.RIVAL, 0.5), 6)
    if f > 0:
        C.road(im, c, 'tok30', C.RIVAL, 11, 30.8 * C.ease(f))
    d = C.draw(im)
    for p, n, tt in ((A, '上士幌町', t_town), (C.chord_pts('tok30', 3)[1], '士幌町', v.at('士幌町を通って')), (B, '音更町', v.at('音更町まで'))):
        x, y = C.pt(c, p)
        C.plate(d, x, y, n, 56, side='r', a=C.ramp(t, tt - 0.2))
    C.text(d, (110, 330), '十勝平野の北', 76, C.WHITE, 'black', 'ls', stroke=7)
    C.num(d, 110, 540, '30.7', 'km', 190, C.RIVAL)
    return im


def name(t, s):
    """東3線。3〜12 km の所は国道273号と重なる。"""
    c = C.zoom(TOK, 1 + 0.03 * C.clamp(s / 7))
    im = C.shot('tokachi', c)
    C.road(im, c, 'tok30', C.RIVAL, 11)
    g = C.clamp((t - v.at('途中の9キロ') + 0.2) / 1.2)
    pts = [C.pt(c, p) for p in C.chord_pts('tok30', 31)]
    if g > 0:
        seg = pts[3:13]
        C.stroke(im, C.cut(seg, C.ease(g)), C.WHITE, 5, 1, 0)
    d = C.draw(im)
    C.text(d, (110, 330), '道の名前', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.text(d, (110, 480), '東3線', 150, C.RIVAL, 'black', 'ls', stroke=8)
    if g > 0:
        C.plate(d, *pts[8], '国道273号と重なる', 56, side='r', a=C.ramp(g, 0.1, 0.2))
        C.plate(d, pts[8][0], pts[8][1] + 86, '約9km', 56, side='r', a=C.ramp(g, 0.1, 0.2))
    return im


def band(t, s):
    """空中写真の上で、幅 40 m の帯を当てる。"""
    p0 = C.chord_pts('tok30', 31)[20]
    c0 = C.cam(p0[0], p0[1], 60000, 1180, 560)
    c = C.zoom(c0, 1 + 0.25 * C.clamp(s / 6))
    im = C.shot('tokachi14e', c)
    C.band(im, c, 'tok30', 20 * C.ease((s - 0.4) / 1.0), 0.3)
    C.road(im, c, 'tok30', C.RIVAL, 4, halo=2)
    C.shade(im, (0, 150, 760, 960), 0.8)
    d = C.draw(im)
    C.text(d, (110, 330), '物差しの帯', 64, C.WHITE, 'black', 'ls', stroke=6)
    C.num(d, 110, 520, '幅40', 'm', 170, C.WHITE)
    C.text(d, (110, 640), '道は帯の中', 80, C.RIVAL, 'black', 'ls', C.ramp(t, v.at('道は帯から') - 0.2), 7)
    return im


def bars_scene(rows, u, crown=None, sub=''):
    im = Image.new('RGB', (W, H), C.BG)
    d = C.draw(im)
    C.bars(d, rows, u, x0=150, y0=330, wmax=1130, vmax=31, h=110, gap=200)
    if sub:
        C.text(d, (150, 230), sub, 56, C.WHITE, 'black', 'ls')
    return im, d


def newtop(t, s):
    """計算の上では、国道12号を超える。"""
    im, d = bars_scene((('国道12号', 29.38, C.R12, 0.0), ('東3線と国道273号', 30.74, C.RIVAL, 0.15)), s / 3.2, sub='片側20mの帯で測った長さ')
    C.text(d, (150, 775), '計算の上では 新しい日本一', 84, C.RIVAL, 'black', 'ls', C.ramp(t, v.at('新しい日本一') - 0.3))
    C.text(d, (150, 885), '棒の左端が 0 km', 56, C.SOFT, anchor='ls')
    return im


def dive(t, s):
    """空中写真へ。橋のたもとまで寄る。"""
    c0 = C.cam(43.168, 143.282, 26000, W / 2, 560)
    c1 = C.cam(43.1655, 143.2799, 150000, W / 2, 560)
    c = C.move(c0, c1, (t - t_but - 0.6) / (t_cross - t_but - 1.0))
    q = C.clamp((c[2] - 45000) / 40000)
    im = C.over(C.over(C.shot('tokachi14e', c), 'crank16', c, C.clamp((c[2] - 26000) / 12000)), 'crank18', c, q)
    C.road(im, c, 'tok30', C.RIVAL, 5, a=0.9 * (1 - q), halo=2)
    d = C.draw(im)
    C.text(d, (110, 300), '空中写真で確かめる', 72, C.WHITE, 'black', 'ls', 1 - C.ramp(t, t_bridge - 0.2), 7)
    C.text(d, (110, 300), '士幌町 橋のたもと', 72, C.WHITE, 'black', 'ls', C.ramp(t, t_bridge), 7)
    return im


CLOSE = C.cam(43.1655, 143.2799, 150000, W / 2, 560)


def crank(t, s):
    """北から来た道と、南から来た道。交差点で約 50 m 食い違う。"""
    c = C.zoom(CLOSE, 1 + 0.06 * C.clamp(s / 14))
    im = C.over(C.over(C.shot('tokachi14e', c), 'crank16', c), 'crank18', c)   # 細かい写真の外は、粗い写真で埋める
    f = C.clamp((s - 0.2) / 1.6)
    np_, sp = [C.pt(c, p) for p in NORTH], [C.pt(c, p) for p in SOUTH]
    C.stroke(im, C.cut(np_, C.ease(f)), C.RIVAL, 9)
    C.stroke(im, C.cut(sp[::-1], C.ease(C.clamp((s - 1.4) / 1.4))), C.RIVAL, 9)
    d = C.draw(im)
    side = lambda p, q, y: C.lerp(p[0], q[0], (y - p[1]) / (q[1] - p[1]))   # 線の上で、高さが y の点の x
    C.plate(d, side(np_[0], np_[1], 250), 250, '北から来た道', 56, C.RIVAL, 'r', C.ramp(s, 0.3))
    C.plate(d, side(sp[0], sp[1], 740), 740, '南から来た道', 56, C.RIVAL, 'l', C.ramp(s, 1.6))
    if t >= t_50 - 0.2:
        g = C.ease((t - t_50 + 0.2) / 0.7)
        jn, js = np_[2], sp[0]
        y = min(jn[1], js[1]) - 70
        pen = C.Pen().line([(js[0], y), (C.lerp(js[0], jn[0], g), y)], 8)
        pen.line([(js[0], y - 26), (js[0], y + 26)], 6).line([(jn[0], y - 26), (jn[0], y + 26)], 6).put(im, C.WHITE)
        d = C.draw(im)
        C.num(d, jn[0] + 60, y + 20, '約50', 'm', 170, C.WHITE, g)
        C.text(d, (jn[0] + 66, y - 150), '25mプール 2つ分', 60, C.WHITE, 'black', 'ls', C.ramp(t, v.at('25メートルプール')) * (1 - C.ramp(t, t_car)), 7)
    if t >= t_car:
        u = C.clamp((t - t_car - 0.3) / 3.4)
        path = np_ + sp
        C.marker(im, *C.cut(path, C.ease(u))[-1], C.WHITE, 15)
        d = C.draw(im)
        C.text(d, (110, 900), 'いったん横にずれる', 64, C.WHITE, 'black', 'ls', C.ramp(t, v.at('いったん横に') - 0.2), 7)
    return im


def miss(t, s):
    """引いて、幅 40 m の帯を重ねる。2 本とも帯の中にある。"""
    c = C.move(CLOSE, C.cam(43.1655, 143.2799, 60000, W / 2, 560), s / 1.6)
    q = C.clamp((c[2] - 45000) / 40000)
    im = C.over(C.over(C.shot('tokachi14e', c), 'crank16', c), 'crank18', c, q)
    g = C.ease((s - 1.0) / 1.0)
    C.band(im, c, 'tok30', 20, 0.32 * g)
    C.stroke(im, [C.pt(c, p) for p in [(43.17062, 143.28103)] + NORTH[1:]], C.RIVAL, 6, 1, 2)
    C.stroke(im, [C.pt(c, p) for p in SOUTH], C.RIVAL, 6, 1, 2)
    C.road(im, c, 'tok30', C.RIVAL, 6, halo=2)
    C.shade(im, (0, 150, 800, 960), 0.75)
    d = C.draw(im)
    C.text(d, (110, 330), '幅40mの帯', 64, C.WHITE, 'black', 'ls', g, 6)
    C.text(d, (110, 480), '2本とも帯の中', 84, C.RIVAL, 'black', 'ls', C.ramp(t, v.at('どちらも帯の中') - 0.2), 7)
    C.text(d, (110, 620), '計算は見逃した', 84, C.WHITE, 'black', 'ls', C.ramp(t, v.at('食い違いを見逃') - 0.2), 7)
    return im


def split(t, s):
    """一本道としては 16.7 km と 14 km。"""
    c = TOK
    im = C.shot('tokachi', c)
    pts = [C.pt(c, p) for p in (A, CR, B)]
    g = C.ease(s / 1.0)
    gap = 16 * g
    u = ((pts[1][0] - pts[0][0]), (pts[1][1] - pts[0][1]))
    k = gap / math.hypot(*u)
    C.stroke(im, [pts[0], (pts[1][0] - u[0] * k, pts[1][1] - u[1] * k)], C.RIVAL, 12)
    C.stroke(im, [(pts[1][0] + u[0] * k, pts[1][1] + u[1] * k), pts[2]], C.RIVAL, 12)
    d = C.draw(im)
    C.plate(d, pts[1][0], pts[1][1], '食い違い', 56, C.WHITE, 'r')
    C.text(d, (110, 330), '一本道として数えると', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.num(d, 110, 520, C.count((t - v.at('16.7キロ') + 0.5) / 1.0, 16.7), 'km', 170, C.RIVAL)
    C.num(d, 110, 720, C.count((t - v.at('14キロに') + 0.5) / 1.0, 14.0), 'km', 170, C.RIVAL, C.ramp(t, v.at('14キロに') - 0.5))
    return im


def answer(t, s):
    """日本一は、やはり国道12号。"""
    rows = (('国道12号', 29.38, C.R12, 0.0), ('東3線の北の区間', 16.7, C.RIVAL, 0.1), ('東3線の南の区間', 14.0, C.RIVAL, 0.2))
    im, d = bars_scene(rows, s / 3.0, sub='片側20mの帯で測った、一本道の長さ')
    C.text(d, (1330, 285), '日本一', 84, C.R12, 'black', 'ls', C.ramp(t, v.at('やはり') - 0.2))
    return im


def thin(t, s):
    """ただし、幅 40 m のときの話。帯を細くすると。"""
    im = Image.new('RGB', (W, H), C.BG)
    u = C.ease((t - t_thin - 0.2) / 1.6)
    wd = C.lerp(150, 38, u)
    C.Pen().poly([(120, 560 - wd), (1060, 560 - wd), (1060, 560 + wd), (120, 560 + wd)]).put(im, C.WHITE, 0.22)
    pts = [(120 + i * 9.4, 560 + 46 * math.sin(i * 0.13) * math.sin(i * 0.031 + 1)) for i in range(101)]
    C.stroke(im, pts, C.R12, 12, 1, 0)
    d = C.draw(im)
    C.text(d, (120, 300), '物差しの幅', 60, C.WHITE, 'black', 'ls')
    C.num(d, 460, 310, f'{C.lerp(40, 10, u):.0f}', 'm', 160, C.WHITE, stroke=0)
    C.text(d, (120, 800), '模式図（道の揺れを大きく描いている）', 56, C.WHITE)
    y = 420 + 260 * C.ease((t - v.at('1位から落ちて') + 0.2) / 0.9)
    C.panel(d, (1220, y, 1800, y + 170), 1, line=C.R12, w=6)
    C.text(d, (1250, y + 85), '国道12号', 84, C.R12, 'black', 'lm')
    C.text(d, (1200, 505), '1位', 64, C.WHITE, 'black', 'rm')
    C.text(d, (1510, 505 + 6 * math.sin(t * 5)), '？', 150, C.WHITE, 'black', 'mm', C.ramp(t, v.at('1位から落ちて') + 0.6))
    return im


CALC = f'{C.CREDIT_CALC}  |  {C.CREDIT_OSM}'
PHOTO = f'{C.CREDIT_PHOTO}  |  {C.CREDIT_OSM}'
C.chapter(2, '30.7キロの道は、本当に一本道？', [
    (0, find, f'{CALC}  |  {C.CREDIT_GSI}'), (t_name, name, f'{C.CREDIT_OSM}  |  {C.CREDIT_GSI}'), (t_band, band, PHOTO), (t_new, newtop, C.CREDIT_CALC),
    (t_but, dive, PHOTO), (t_cross, crank, PHOTO), (t_miss, miss, PHOTO), (t_split, split, f'{CALC}  |  {C.CREDIT_GSI}'),
    (t_ans, answer, C.CREDIT_CALC), (t_wide, thin, '物差しの帯の模式図')], v)
