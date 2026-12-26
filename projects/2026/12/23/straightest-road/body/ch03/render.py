"""物差しを細くすると: 片側 5 m の帯では国道12号は 13.9 km に縮み、十勝の東5線が 27.0 km で 1 位になる。

  python3 body/ch03/render.py            body/ch03/candidates/ch03.mp4 を書き出す
  python3 body/ch03/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch03.jpg)
"""
import math
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402

v = C.chapter_voice(3)
D = C.DATA()
t_wig = v.at('どんな道も')
t_def = v.at('そこでこの動画では')
t_keep = v.at('道が帯の中に収まり続ける')
t_20 = v.at('20メートルは、道の幅')
t_5 = v.at('では、帯を片側5')
t_shr = v.at('国道12号は、29.4キロから')
t_lane = v.at('国道12号は4車線で')
t_h5 = v.at('かわりに1位')
t_27 = v.at('東5線は、27キロ')
t_chk = v.at('地図の描き方のせい')
t_pts = v.at('27キロの中から')
t_two = v.at('長さの日本一は')
t_but = v.at('ただし、5メートルの差')
t_trk = v.at('東5線には農道')
t_nor = v.at('それにしても')

SOR = C.fit(141.5, 43.27, 142.3, 43.585, (760, 150, 1840, 960))
TOK = C.fit(142.95, 43.02, 143.75, 43.335, (700, 150, 1840, 960))
PH = C.fit(143.13, 43.03, 143.47, 43.325, (700, 150, 1840, 960))
WIG = [(160 + i * 16, 46 * math.sin(i * 0.13) * math.sin(i * 0.031 + 1) + 30 * math.sin(i * 0.05)) for i in range(101)]


def what(t, s):
    """まっすぐとは何か。道は細かく見ると揺れている (模式図)。"""
    im = Image.new('RGB', (W, H), C.BG)
    f = C.clamp((t - t_wig + 0.3) / 2.5) if t > t_wig - 0.3 else 0
    amp = 1 + 2.2 * C.ease(f)
    C.stroke(im, [(x, 600 + y * 0.25 * amp) for x, y in WIG], C.R12, 14, 1, 0)
    d = C.draw(im)
    C.text(d, (W / 2, 330), 'まっすぐとは、何か？', 120, C.WHITE, 'serif', 'mm')
    C.text(d, (160, 780), '細かく見ると、道は少し揺れている', 60, C.WHITE, 'black', 'ls', C.ramp(t, t_wig))
    C.text(d, (160, 820), '模式図（揺れを大きく描いている）', 56, C.WHITE, a=C.ramp(t, t_wig))
    return im


def define(t, s):
    """2 点を結ぶ最短の線、両側 20 m ずつの帯、帯に収まり続ける長さ (模式図)。"""
    im = Image.new('RGB', (W, H), C.BG)
    y0 = 500
    g1 = C.ease((t - v.at('2つの地点を結ぶ') + 0.2) / 1.0)
    g2 = C.ease((t - v.at('20メートルずつの帯') + 0.3) / 0.9)
    road = [(x, y0 + y * 0.8 + (0 if x < 1250 else (x - 1250) * 0.55)) for x, y in WIG]
    if g2 > 0:
        C.Pen().poly([(160, y0 - 110 * g2), (1760, y0 - 110 * g2), (1760, y0 + 110 * g2), (160, y0 + 110 * g2)]).put(im, C.WHITE, 0.22)
    C.stroke(im, road, C.R12, 12, 1, 0)
    if g1 > 0:
        C.Pen().dash((160, y0), (160 + 1600 * g1, y0), 4).put(im, C.WHITE)
    C.marker(im, 160, y0, C.WHITE, 12)
    C.marker(im, 1760, y0, C.WHITE, 12, g1)
    d = C.draw(im)
    C.text(d, (160, 300), '2つの地点を結ぶ最短の線', 56, C.WHITE, 'black', 'ls', g1)
    for sgn in (-1, 1):
        d.line((1715, y0 + sgn * 6, 1715, y0 + sgn * 110 * g2), fill=C.rgba(C.WHITE, g2), width=5)
        C.text(d, (1695, y0 + sgn * 56), '20m', 56, C.WHITE, 'black', 'rm', g2)
    if t >= t_keep - 0.2:
        g3 = C.ease((t - t_keep) / 2.0)
        xe = 160 + (1392 - 160) * g3   # 道が帯を出る所まで
        C.stroke(im, [(160, 700), (xe, 700)], C.R12, 10, 1, 0)
        C.Pen().line([(1392, y0 - 130), (1392, 730)], 4).put(im, C.WHITE, C.ramp(g3, 0.95, 0.05))
        d = C.draw(im)
        C.text(d, (160, 800), 'まっすぐな長さ ＝ 帯の中に収まり続ける長さ', 60, C.WHITE, 'black', 'ls')
        C.text(d, (1410, 350), '帯から出る', 56, C.WHITE, 'black', 'ls', C.ramp(g3, 0.95, 0.05))
    C.text(d, (160, 830), '模式図（横のずれを大きく描いている）', 56, C.WHITE)
    return im


def real(t, s):
    """実物の縮尺で。国道12号の空中写真に、片側 20 m の帯、次に片側 5 m の帯。"""
    P = D['panels']['r12'][2]
    c = C.cam(P['lat'], P['lon'], 186414 * 1.25, 1150, 560)
    c = C.zoom(c, 1 + 0.05 * C.clamp(s / 12))
    im = C.shot('p_r12_2', c)
    u = C.ease((t - t_5 - 1.2) / 1.6)
    half = C.lerp(20, 5, u)
    C.band(im, c, 'r12', half * C.ease(s / 0.8), 0.34)
    C.shade(im, (0, 150, 700, 960), 0.85)
    d = C.draw(im)
    C.text(d, (110, 330), '国道12号', 60, C.R12, 'black', 'ls', stroke=6)
    C.text(d, (110, 450), '帯の幅', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.num(d, 110, 640, f'片側{half:.0f}', 'm', 170, C.WHITE)
    C.text(d, (110, 760), '道の幅 ＋ 地図の誤差', 56, C.WHITE, 'black', 'ls', C.ramp(t, v.at('道の幅と')) * (1 - C.ramp(t, t_5)), 6)
    C.text(d, (110, 760), '細くすると？', 64, C.WHITE, 'black', 'ls', C.ramp(t, t_5 + 0.3), 6)
    return im


def shrink(t, s):
    """国道12号は 29.4 km から 13.9 km に縮む。"""
    im = C.shot('sorachi', SOR)
    u = C.ease((s - 0.9) / 2.2)
    a, b = C.pt(SOR, C.chord_pts('r12')[0]), C.pt(SOR, C.chord_pts('r12')[1])
    e = C.pt(SOR, C.chord_pts('r12w5')[1])
    C.stroke(im, [a, b], C.mix(C.BG, C.R12, 0.45), 8)
    tip = (C.lerp(b[0], e[0], u), C.lerp(b[1], e[1], u))
    C.stroke(im, [a, tip], C.R12, 14)
    C.marker(im, *tip, C.WHITE, 11)
    C.shade(im, (0, 150, 720, 960), 0.7)
    d = C.draw(im)
    C.text(d, (110, 330), '国道12号', 60, C.R12, 'black', 'ls', stroke=6)
    C.text(d, (110, 425), '片側5mの帯で測ると', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.num(d, 110, 620, f'{C.lerp(29.4, 13.9, u):.1f}', 'km', 200, C.R12)
    return im


def lanes(t, s):
    """4 車線の道は、左右の車線が別々の線。片側 5 m の帯から出る。"""
    P = D['panels']['r12'][3]
    c = C.cam(P['lat'], P['lon'], 186414 * 1.4, 1150, 560)
    c = C.zoom(c, 1 + 0.05 * C.clamp(s / 7))
    im = C.shot('p_r12_3', c)
    C.band(im, c, 'r12', 5, 0.4)
    C.road(im, c, 'r12', C.R12, 3, halo=2)
    C.shade(im, (0, 150, 700, 960), 0.85)
    d = C.draw(im)
    C.text(d, (110, 330), '4車線の国道12号', 60, C.R12, 'black', 'ls', stroke=6)
    C.text(d, (110, 470), '左右の車線が', 80, C.WHITE, 'black', 'ls', stroke=6)
    C.text(d, (110, 570), '別々の線', 80, C.WHITE, 'black', 'ls', stroke=6)
    C.text(d, (110, 700), '白: 片側5mの帯', 56, C.WHITE, 'black', 'ls', stroke=5)
    C.text(d, (110, 785), '水色: 地図の線', 56, C.R12, 'black', 'ls', stroke=5)
    return im


RANK = (('東5線', 27.0, C.FINE), ('東6線', 24.7, C.WHITE), ('天に続く道', 23.7, C.WHITE), ('国道12号', 13.9, C.R12))


def fine(t, s):
    """かわりに 1 位になる東5線。"""
    c = C.move(C.fit(141.3, 42.85, 144.0, 43.8, (700, 150, 1840, 960)), TOK, s / 1.5)
    im = C.over(C.shot('hokkaido', c), 'tokachi', c, C.clamp((c[2] - 800) / 500))
    f = C.clamp((s - 1.2) / 2.6)
    if f > 0:
        C.road(im, c, 'h5', C.FINE, 12, 27.1 * C.ease(f))
    C.shade(im, (0, 150, 820, 960), 0.8)
    d = C.draw(im)
    a = C.pt(c, C.chord_pts('h5')[0])
    C.plate(d, *a, '東5線', 56, C.FINE, 'r', C.ramp(s, 1.2))
    C.text(d, (110, 300), '片側5mの帯での順位', 56, C.WHITE, 'black', 'ls', stroke=6)
    for i, (n, val, col) in enumerate(RANK):
        g = C.ramp(s, 1.0 + 0.5 * i)
        y = 400 + 130 * i + (40 if i == 3 else 0)
        C.text(d, (110, y), f'{i + 1}位' if i < 3 else '…', 56, C.WHITE, 'black', 'ls', g, 5)
        C.text(d, (225, y), n, 56, col, 'black', 'ls', g, 5)
        C.text(d, (760, y), f'{val:.1f}km', 56, col, 'black', 'rs', g, 5)
    return im


def stay(t, s):
    """空中写真の上で、東5線が 27 km 伸びる。"""
    c = C.zoom(PH, 1 + 0.03 * C.clamp(s / 6))
    im = C.shot('tokachi14e', c)
    f = C.clamp((s - 0.2) / 3.0)
    C.road(im, c, 'h5', C.FINE, 9, 27.1 * C.ease(f))
    C.shade(im, (0, 150, 760, 960), 0.8)
    d = C.draw(im)
    C.text(d, (110, 330), '十勝平野 東5線', 64, C.FINE, 'black', 'ls', stroke=6)
    C.num(d, 110, 560, C.count(f, 27.0), 'km', 210, C.FINE)
    C.text(d, (110, 690), '細い帯から', 80, C.WHITE, 'black', 'ls', C.ramp(t, v.at('細い帯から')), 6)
    C.text(d, (110, 790), '一度も出ない', 80, C.WHITE, 'black', 'ls', C.ramp(t, v.at('一度も出ません')), 6)
    return im


def five(t, s):
    """27 km の 5 地点。空中写真に、計算した線と片側 5 m の帯を重ねる。"""
    im = Image.new('RGB', (W, H), C.BG)
    n = 5
    pw, ph, gap = 340, 520, 18
    x0 = (W - n * pw - (n - 1) * gap) / 2
    for i, P in enumerate(D['panels']['h5'][::-1]):   # 北から南へ、左から右に並べる
        g = C.ease((t - t_chk - 0.4 - i * ((t_two - t_chk - 3.0) / n)) / 0.5)
        if g <= 0:
            continue
        k = 4 - i
        c = C.cam(P['lat'], P['lon'], 186414 * 1.05, W / 2, H / 2)
        tile = C.shot(f'p_h5_{k}', c)
        a, b = C.pt(c, P['a']), C.pt(c, P['b'])
        half = 5 / (111320 * math.cos(math.radians(P['lat'])) / c[2])
        nx, ny = b[1] - a[1], a[0] - b[0]
        q = half / math.hypot(nx, ny)
        C.Pen().poly([(a[0] + nx * q, a[1] + ny * q), (b[0] + nx * q, b[1] + ny * q), (b[0] - nx * q, b[1] - ny * q), (a[0] - nx * q, a[1] - ny * q)]).put(tile, C.WHITE, 0.3)
        C.Pen().line([a, b], 2).put(tile, C.FINE)
        x = x0 + i * (pw + gap)
        crop = tile.crop((W // 2 - pw // 2, H // 2 - ph // 2, W // 2 + pw // 2, H // 2 + ph // 2))
        im.paste(crop, (int(x), 215 + int(30 * (1 - g))), Image.new('L', crop.size, int(255 * g)))
        C.text(C.draw(im), (x + pw / 2, 774), f'{27.0 - P["km"]:.0f}km地点', 56, C.WHITE, 'black', 'mm', g)
    d = C.draw(im)
    C.text(d, (x0, 192), '東5線の5地点', 56, C.FINE, 'black', 'ls')
    C.text(d, (W - x0, 192), '緑の線: 計算した線　白い帯: 片側5m', 56, anchor='rs')
    C.text(d, (W / 2, 908), 'どの地点でも 線は道の上', 80, C.WHITE, 'black', 'ms', C.ramp(t, v.at('どの地点でも')))
    return im


def two(t, s):
    """長さの日本一と、細い物差しでの 1 位。"""
    im = Image.new('RGB', (W, H), C.BG)
    d = C.draw(im)
    for i, (h, n, val, col, tt) in enumerate((('長さ（片側20mの帯）', '国道12号', '29.4', C.R12, t_two), ('細い物差し（片側5mの帯）', '十勝の東5線', '27.0', C.FINE, v.at('細い物差しでの1位')))):
        g = C.ramp(t, tt - 0.2)
        x = 130 + 860 * i
        C.panel(d, (x, 190, x + 800, 690), g, line=col, w=6)
        C.text(d, (x + 40, 270), h, 56, C.WHITE, 'black', 'ls', g)
        C.text(d, (x + 40, 410), n, 100, col, 'black', 'ls', g)
        C.num(d, x + 40, 640, val, 'km', 190, col, g, stroke=0)
    g = C.ramp(t, t_but)
    C.text(d, (130, 770), '5mの差は、地図の誤差と同じくらい', 56, C.WHITE, 'black', 'ls', g)
    C.text(d, (130, 875), 'この順位は確定ではない', 80, C.WHITE, 'black', 'ls', C.ramp(t, v.at('この順位は')))
    return im


def track(t, s):
    """東5線の農道の区間。"""
    P = D['panels']['h5'][1]
    c = C.cam(P['lat'], P['lon'], 186414 * 1.25, 1250, 560)
    c = C.zoom(c, 1 + 0.06 * C.clamp(s / 5))
    im = C.shot('p_h5_1', c)
    C.shade(im, (0, 150, 800, 960), 0.85)
    d = C.draw(im)
    C.text(d, (110, 330), '東5線', 64, C.FINE, 'black', 'ls', stroke=6)
    C.text(d, (110, 470), '農道の区間 9.4km', 72, C.WHITE, 'black', 'ls', stroke=7)
    C.text(d, (110, 600), '車で走り通せるかは', 56, C.WHITE, 'black', 'ls', C.ramp(t, v.at('車で走り通せるか')), 6)
    C.text(d, (110, 705), '確かめていない', 80, C.WHITE, 'black', 'ls', C.ramp(t, v.at('確かめていません')), 6)
    return im


HK = C.fit(139.6, 41.5, 145.9, 45.5, (500, 150, 1860, 960))


def north(t, s):
    """上位の道は、北海道ばかり。"""
    c = C.zoom(HK, 1 + 0.03 * C.clamp(s / 4))
    im = C.shot('hokkaido', c)
    for i, (key, col, n, sd) in enumerate((('r12', C.R12, '国道12号', 'l'), ('ten', C.WHITE, '天に続く道', 'u'), ('h5', C.FINE, '東5線', 'r'), ('h6', C.WHITE, '東6線', 'd'))):
        g = C.clamp((s - 0.3 * i) / 0.6)
        if g > 0:
            C.chord(im, c, key, col, 9, g)
            x, y = C.pt(c, C.chord_pts(key, 3)[1])
            C.plate(C.draw(im), x, y + (30 if sd == 'd' else 0), n, 56, col, sd, g)
    d = C.draw(im)
    C.text(d, (110, 420), '上位は', 72, C.WHITE, 'black', 'ls', stroke=7)
    C.text(d, (110, 560), '北海道', 130, C.HOKKAI, 'black', 'ls', stroke=8)
    C.text(d, (110, 680), 'ばかり', 72, C.WHITE, 'black', 'ls', stroke=7)
    return im


CALC = f'{C.CREDIT_CALC}  |  {C.CREDIT_OSM}'
PHOTO = f'{C.CREDIT_PHOTO}  |  {C.CREDIT_OSM}'
C.chapter(3, '物差しを細くすると、1位はどの道？', [
    (0, what, 'まっすぐの決め方の模式図'), (t_def, define, 'この動画での「まっすぐ」の決め方（模式図）'), (t_20, real, PHOTO), (t_shr, shrink, f'{CALC}  |  {C.CREDIT_GSI}'),
    (t_lane, lanes, PHOTO), (t_h5, fine, f'{CALC}  |  {C.CREDIT_GSI}'), (t_27, stay, f'{C.CREDIT_PHOTO}  |  {CALC}'), (t_chk, five, PHOTO),
    (t_two, two, f'{C.CREDIT_CALC}。片側 5 m の順位は地図の誤差の影響を受ける'), (t_trk, track, PHOTO), (t_nor, north, f'{CALC}  |  {C.MAPC}')], v)
