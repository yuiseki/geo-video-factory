"""十勝の道はなぜ格子か: 殖民区画。300 間 (およそ 546 m) 四方の区画の境目が道になった。

  python3 body/ch06/render.py            body/ch06/candidates/ch06.mp4 を書き出す
  python3 body/ch06/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch06.jpg)
"""
import math
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402

v = C.chapter_voice(6)
D = C.DATA()
RUNS = D['runs']
t_name = v.at('東5線、東6線という')
t_meiji = v.at('明治の北海道庁')
t_shoku = v.at('これを、殖民区画')
t_300 = v.at('基本の区画は')
t_road = v.at('区画の境目が')
t_meas = v.at('東5線と東6線の間を')
t_town = v.at('手本にしたのは')
t_wind = v.at('風を防ぐ林も')
t_first = v.at('入植より先に線を')
t_ten = v.at('斜里町の天に続く道も')
t_hill = v.at('標高123メートル')
t_end = v.at('長い直線が北海道に')

GC = (43.175, 143.296)
TOK = C.fit(142.95, 43.02, 143.75, 43.335, (700, 150, 1840, 960))
HK = C.fit(139.6, 41.5, 145.9, 45.5, (500, 150, 1860, 960))
KX = 111320 * math.cos(math.radians(43.18))


def on_chord(name, lat):
    """弦 name の上で、緯度が lat の点。"""
    a, b = C.chord_pts(name)
    u = (lat - a[0]) / (b[0] - a[0])
    return (lat, a[1] + (b[1] - a[1]) * u)


def photo(c):
    return C.over(C.over(C.shot('tokachi14e', c), 'crank16', c, C.clamp((c[2] - 26000) / 12000)), 'grid16', c, C.clamp((c[2] - 26000) / 12000))


def square(lat=43.180):
    """東5線と東6線にはさまれた、1 辺がおよそ 546 m の区画の四隅。"""
    p5, p6 = on_chord('h5', lat), on_chord('h6', lat)
    a, b = C.chord_pts('h5')
    ux, uy = (b[1] - a[1]) * KX, (b[0] - a[0]) * 111320
    k = 546 / math.hypot(ux, uy)
    dlat, dlon = uy * k / 111320, ux * k / KX
    return [p5, p6, (p6[0] + dlat, p6[1] + dlon), (p5[0] + dlat, p5[1] + dlon)]


def grid(t, s):
    """空中写真。道が格子のように並ぶ。東5線、東6線は線の番号。"""
    c0 = C.cam(GC[0], GC[1], 40000, 1100, 560)
    c1 = C.cam(GC[0], GC[1], 24000, 1100, 560)
    c = C.move(c0, c1, s / (t_meiji - 0.5))
    im = photo(c)
    if t >= t_name - 0.2:
        g = C.clamp((t - t_name) / 1.4)
        C.road(im, c, 'h5', C.FINE, 8, a=C.ramp(g, 0.0, 0.3))
        C.road(im, c, 'h6', C.WHITE, 8, a=C.ramp(t, v.at('東6線という') - 0.2))
        d = C.draw(im)
        x, y = C.pt(c, on_chord('h5', 43.181))
        C.plate(d, x, y, '東5線', 56, C.FINE, 'l', C.ramp(g, 0.0, 0.3))
        x, y = C.pt(c, on_chord('h6', 43.181))
        C.plate(d, x, y, '東6線', 56, C.WHITE, 'r', C.ramp(t, v.at('東6線という') - 0.2))
    C.shade(im, (0, 150, 640, 620), 0.8)
    d = C.draw(im)
    C.text(d, (110, 330), '十勝平野', 60, C.WHITE, 'black', 'ls', stroke=6)
    C.text(d, (110, 450), '格子のような道', 76, C.WHITE, 'black', 'ls', C.ramp(t, v.at('格子のように') - 0.2), 7)
    C.text(d, (110, 570), '名前は線の番号', 60, C.FINE, 'black', 'ls', C.ramp(t, v.at('格子の線の番号') - 0.2), 6)
    return im


def plan(t, s):
    """入植する土地を、あらかじめ碁盤の目に区切った。殖民区画。"""
    c = C.zoom(C.cam(43.18, 143.20, TOK[2], 1100, 560), 2.6 + 0.2 * C.clamp(s / 8))
    im = C.shot('tokachi', c, 0.85)
    # 東5線に平行な線と直交する線を、546 m おきに引いていく (区画の模式的な重ね描き)
    a, b = C.chord_pts('h5')
    ux, uy = (b[1] - a[1]) * KX, (b[0] - a[0]) * 111320
    L = math.hypot(ux, uy)
    ux, uy = ux / L, uy / L
    o = on_chord('h5', 43.18)
    pen = C.Pen()
    n = int(1 + 13 * C.ease(s / 4.0))   # 東5線のまわりの平らな畑の範囲だけに重ねる

    def P(e, q):   # 東5線に沿って e m、直交して q m
        return C.pt(c, (o[0] + (uy * e + ux * q) / 111320, o[1] + (ux * e - uy * q) / KX))
    for i in range(-n, n + 1):
        pen.line([P(-n * 546, i * 546), P(n * 546, i * 546)], 3)
        pen.line([P(i * 546, -n * 546), P(i * 546, n * 546)], 3)
    pen.put(im, C.WHITE, 0.6)
    C.shade(im, (0, 150, 900, 960), 0.85)
    d = C.draw(im)
    C.text(d, (110, 330), '明治の北海道庁', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.text(d, (110, 440), '入植する土地を', 64, C.WHITE, 'black', 'ls', C.ramp(t, v.at('入植する土地を') - 0.2), 6)
    C.text(d, (110, 530), '先に碁盤の目に区切った', 64, C.WHITE, 'black', 'ls', C.ramp(t, v.at('あらかじめ碁盤') - 0.2), 6)
    C.text(d, (110, 740), '殖民区画', 150, C.FINE, 'black', 'ls', C.ramp(t, t_shoku + 0.3), 8)
    C.text(d, (110, 900), '白い線: 546mおきの格子（重ね描き）', 56, C.WHITE, 'black', 'ls', stroke=6)
    return im


def block(t, s):
    """基本の区画は 300 間、およそ 546 m 四方。境目が道になった。"""
    sq = square()
    cy = sum(p[0] for p in sq) / 4
    cx = sum(p[1] for p in sq) / 4
    c = C.cam(cy, cx, 52000 * (1 + 0.1 * C.clamp(s / 20)), 1250, 540)
    im = photo(c)
    pts = [C.pt(c, p) for p in sq]
    g = C.ease((s - 0.3) / 1.6)
    C.stroke(im, C.cut(pts + pts[:1], g), C.FINE, 8)
    if t >= t_road - 0.2:
        q = C.ramp(t, t_road - 0.2, 0.6)
        C.road(im, c, 'h5', C.FINE, 9, a=q)
        C.road(im, c, 'h6', C.FINE, 9, a=q)
    C.shade(im, (0, 150, 760, 960), 0.85)
    d = C.draw(im)
    mx, my = (pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2
    C.plate(d, mx, my - 8, 'およそ546m', 56, C.WHITE, 'u', C.ramp(g, 0.4, 0.2) * (1 - C.ramp(t, t_meas)))
    if t >= t_meas:
        f = C.ease((t - t_meas - 0.3) / 1.2)
        C.Pen().line([pts[0], (C.lerp(pts[0][0], pts[1][0], f), C.lerp(pts[0][1], pts[1][1], f))], 12).put(im, C.WHITE)
        C.marker(im, *pts[0], C.WHITE, 10)
        C.marker(im, C.lerp(pts[0][0], pts[1][0], f), C.lerp(pts[0][1], pts[1][1], f), C.WHITE, 10)
        d = C.draw(im)
        C.plate(d, mx, my - 14, '550mあまり', 56, C.WHITE, 'u', C.ramp(f, 0.8, 0.2))
    C.text(d, (110, 330), '基本の区画', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.num(d, 110, 510, '300', '間', 170, C.FINE)
    C.text(d, (110, 620), 'およそ546m四方', 68, C.WHITE, 'black', 'ls', C.ramp(t, v.at('およそ546') - 0.2), 7)
    q = 1 - C.ramp(t, t_meas - 0.3, 0.25)
    C.text(d, (110, 800), '区画の境目が', 64, C.WHITE, 'black', 'ls', C.ramp(t, t_road) * q, 6)
    C.text(d, (110, 890), 'そのまま道になった', 80, C.FINE, 'black', 'ls', C.ramp(t, v.at('そのまま道に') - 0.2) * q, 6)
    C.text(d, (110, 800), '地図で測ると 550mあまり', 56, C.WHITE, 'black', 'ls', C.ramp(t, t_meas + 0.2), 6)
    C.text(d, (110, 890), '300間とほぼ同じ幅', 80, C.FINE, 'black', 'ls', C.ramp(t, v.at('300間の区画と')), 6)
    return im


def township(t, s):
    """手本はアメリカのタウンシップ制 (模式図)。"""
    im = Image.new('RGB', (W, H), C.BG)
    x0, y0, n, cell = 1200, 160, 6, 95
    g = C.clamp(s / 2.4)
    pen = C.Pen()
    for i in range(n + 1):
        f = C.ease(g * 1.6 - i * 0.08)
        if f > 0:
            pen.line([(x0, y0 + i * cell), (x0 + n * cell * f, y0 + i * cell)], 4)
            pen.line([(x0 + i * cell, y0), (x0 + i * cell, y0 + n * cell * f)], 4)
    pen.put(im, C.WHITE)
    k = int(s * 5) % (n * n)   # 区画を 1 つずつ順に光らせる
    cx, cy = x0 + (k % n) * cell, y0 + (k // n) * cell
    C.Pen().poly([(cx + 4, cy + 4), (cx + cell - 4, cy + 4), (cx + cell - 4, cy + cell - 4), (cx + 4, cy + cell - 4)]).put(im, C.FINE, 0.6)
    d = C.draw(im)
    C.text(d, (110, 330), '手本にしたのは', 56, C.WHITE, 'black', 'ls')
    C.text(d, (110, 460), 'アメリカの', 76, C.WHITE, 'black', 'ls', C.ramp(t, v.at('アメリカの') - 0.2))
    C.text(d, (110, 590), 'タウンシップ制', 110, C.FINE, 'black', 'ls', C.ramp(t, v.at('タウンシップ制') - 0.3))
    C.text(d, (110, 720), '土地を正方形に区切る方法', 56, C.WHITE, 'black', 'ls', C.ramp(t, v.at('タウンシップ制') + 0.4))
    C.text(d, (x0, y0 + n * cell + 75), '模式図（区画の数と', 56, C.WHITE, anchor='ls')
    C.text(d, (x0, y0 + n * cell + 150), '大きさは実物と違う）', 56, C.WHITE, anchor='ls')
    return im


def wind(t, s):
    """防風林。およそ 2 km ごとに、区画の線の上に残された。"""
    c = C.cam(43.21, 143.30, 19000 * (1 + 0.1 * C.clamp(s / 6)), 1150, 560)
    im = C.shot('tokachi14e', c)
    C.shade(im, (0, 150, 760, 700), 0.85)
    # 2 km の物差し
    p0 = C.pt(c, (43.1993, 143.262))
    wpx = 2000 / (KX / c[2])
    g = C.ease((s - 1.0) / 1.2)
    if g > 0:
        pen = C.Pen().line([p0, (p0[0] + wpx * g, p0[1])], 8)
        pen.line([(p0[0], p0[1] - 22), (p0[0], p0[1] + 22)], 6).line([(p0[0] + wpx * g, p0[1] - 22), (p0[0] + wpx * g, p0[1] + 22)], 6).put(im, C.WHITE)
        C.plate(C.draw(im), p0[0] + wpx / 2, p0[1] - 30, '2km', 56, C.WHITE, 'u', C.ramp(g, 0.7, 0.2))
    d = C.draw(im)
    C.text(d, (110, 330), '風を防ぐ林', 60, C.WHITE, 'black', 'ls', stroke=6)
    C.text(d, (110, 460), '防風林', 120, C.FINE, 'black', 'ls', stroke=8)
    C.text(d, (110, 580), 'およそ2kmごと', 68, C.WHITE, 'black', 'ls', C.ramp(t, v.at('およそ2キロごと') - 0.2), 7)
    C.text(d, (110, 670), '区画の線の上', 56, C.WHITE, 'black', 'ls', C.ramp(t, v.at('区画の線の上') - 0.2), 6)
    return im


def first(t, s):
    """入植より先に線を引いたので、線は何十キロもまっすぐ伸びた。"""
    c = C.zoom(TOK, 1 + 0.04 * C.clamp(s / 6))
    im = C.shot('tokachi', c)
    f = C.clamp((s - 0.4) / 3.0)
    for key, col, w in (('h5', C.FINE, 11), ('h6', C.WHITE, 8)):
        C.road(im, c, key, col, w, 28 * C.ease(f))
    d = C.draw(im)
    C.plate(d, *C.pt(c, C.chord_pts('h5')[1]), '東5線 27.0km', 56, C.FINE, 'l', C.ramp(f, 0.9, 0.1))
    C.plate(d, *C.pt(c, C.chord_pts('h6')[0]), '東6線 24.7km', 56, C.WHITE, 'r', C.ramp(f, 0.2, 0.2))
    C.text(d, (110, 380), '線が先', 110, C.FINE, 'black', 'ls', stroke=8)
    C.text(d, (110, 520), '入植が後', 110, C.WHITE, 'black', 'ls', C.ramp(t, t_first + 0.9), 8)
    C.text(d, (110, 670), 'だから何十キロも', 80, C.WHITE, 'black', 'ls', C.ramp(t, v.at('線は何十キロも') - 0.2), 6)
    C.text(d, (110, 770), 'まっすぐ伸びた', 80, C.WHITE, 'black', 'ls', C.ramp(t, v.at('まっすぐ伸びた') - 0.2), 6)
    return im


SH = C.fit(144.38, 43.80, 144.88, 43.99, (80, 150, 1840, 700))


def ten(t, s):
    """天に続く道も区画から生まれた。標高 123 m の丘から海辺へ下る。"""
    c = C.zoom(SH, 1 + 0.02 * C.clamp(s / 10))
    im = C.shot('shari', c)
    C.road(im, c, 'ten', C.WHITE, 10, 28.3 * C.ease(s / 2.2))
    C.shade(im, (0, 600, W, 1000), 0.88)
    d = C.draw(im)
    a, b = (C.pt(c, p) for p in C.chord_pts('ten'))
    C.plate(d, *a, '斜里町', 56, side='u')
    C.text(d, (110, 270), '天に続く道も、区画から生まれた道', 60, C.WHITE, 'black', 'ls', stroke=6)
    t_m = v.at('同じ物差しで測ると')
    if t_m <= t < t_hill:
        q = 1 - C.ramp(t, t_hill - 0.4, 0.3)
        C.text(d, (110, 790), '同じ物差しで', 56, C.WHITE, 'black', 'ls', q, 6)
        C.num(d, 520, 880, C.count((t - t_m) / 1.0, 28.2), 'km', 170, C.WHITE, q)
        g = C.ramp(t, v.at('公式の28.1') - 0.2) * q
        C.text(d, (1150, 740), '公式の値', 56, C.SOFT, 'black', 'ls', g, 6)
        C.num(d, 1150, 880, '28.1', 'km', 160, C.SOFT, g)
    if t >= t_hill - 0.3:
        f = C.clamp((t - t_hill) / 3.4)
        vals = D['profile']['ten']
        box = (700, 620, 1780, 785)
        x, y, q = C.profile(im, box, vals, C.WHITE, C.ease(f), 140)
        C.marker(im, x, y, C.FINE, 11)
        d = C.draw(im)
        C.text(d, (700, 846), '東（丘の上）', 56, C.WHITE, anchor='ls')
        C.text(d, (1780, 846), '西', 56, C.WHITE, anchor='rs')
        C.text(d, (700, 912), '縦を大きく引きのばした模式図', 56, C.WHITE, anchor='ls')
        C.text(d, (110, 690), '丘の上の標高', 56, C.WHITE, 'black', 'ls')
        C.num(d, 110, 850, '123', 'm', 170, C.WHITE)
    return im


def lines(im, c, n, w=5):
    pen = C.Pen()
    for lo1, la1, lo2, la2, km, h in RUNS[:n]:
        if h:
            pen.line([C.pt(c, (la1, lo1)), C.pt(c, (la2, lo2))], w)
    pen.put(im, C.HOKKAI)


def end(t, s):
    """長い直線が北海道に集まるのは、入植より先に区画の線が引かれたから。"""
    c = C.zoom(HK, 1 + 0.04 * C.clamp(s / 7))
    im = C.shot('hokkaido', c)
    lines(im, c, int(197 * C.clamp(s / 2.0)), 6)
    d = C.draw(im)
    C.text(d, (110, 330), '長い直線が', 60, C.WHITE, 'black', 'ls', stroke=6)
    C.text(d, (110, 420), '北海道に集まる理由', 60, C.HOKKAI, 'black', 'ls', stroke=6)
    C.text(d, (110, 600), '入植より先に', 84, C.WHITE, 'black', 'ls', C.ramp(t, v.at('入植より先に、区画') - 0.2), 7)
    C.text(d, (110, 720), '区画の線が引かれた', 84, C.WHITE, 'black', 'ls', C.ramp(t, v.at('区画の線が引かれた') - 0.2), 7)
    return im


MEAS = '東5線と東6線の間: OpenStreetMap の線から測った値'
SRC = '殖民区画: 農林水産省「雄大な北の大地『十勝平野』の圃場と防風林」、北海道開発協会「北海道を支えたインフラ事業の150年」'
PHOTO = f'{C.CREDIT_PHOTO}  |  {C.CREDIT_OSM}'
C.chapter(6, '十勝の道は、なぜ格子？', [
    (0, grid, PHOTO), (t_meiji, plan, f'{SRC}  |  {C.CREDIT_OSM}'), (t_300, block, f'{SRC}  |  {MEAS}  |  {C.CREDIT_PHOTO}'),
    (t_town, township, 'タウンシップ制: 北海道立林業試験場「防風林の多面的機能と造成管理のための解説書」'),
    (t_wind, wind, f'防風林: 林野庁 北海道森林管理局「防風林の管理について」  |  {C.CREDIT_PHOTO}'),
    (t_first, first, f'{C.CREDIT_CALC}  |  {C.MAPC}'),
    (t_ten, ten, f'公式の値: 北海道観光機構  |  {C.CREDIT_CALC}  |  標高: 国土地理院 地理院タイル（標高）'),
    (t_end, end, f'長さ 10 km 以上の直線の候補: OpenStreetMap の線から拾った値  |  {C.CREDIT_GSI}  |  {C.CREDIT_COAST}')], v)
