"""世界の直線とくらべる。まとめ: 日本一は国道12号の 29 km、片側 5 m の物差しでは十勝の東5線。

  python3 body/ch07/render.py            body/ch07/candidates/ch07.mp4 を書き出す
  python3 body/ch07/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch07.jpg)
"""
import math
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402

v = C.chapter_voice(7)
D = C.DATA()
RUNS = D['runs']
t_eyre = v.at('オーストラリアのエア')
t_5x = v.at('国道12号の、およそ5倍')
t_shz = v.at('東京駅から静岡駅')
t_saudi = v.at('サウジアラビアには')
t_rail = v.at('線路では')
t_osaka = v.at('東京から大阪まで')
t_weak = v.at('ただし、まっすぐすぎる')
t_avoid = v.at('オーストラリアでは、道を')
t_tired = v.at('運転する人の')
t_sum = v.at('まとめます')
t_fine = v.at('ただし、物差しを片側')
t_width = v.at('どの道がいちばん')
t_you = v.at('あなたの町で')
t_sub = v.at('この動画が面白い')
t_idea = v.at('こんな地理の調査')

TOKYO, SHIZ, OSAKA = (35.6812, 139.7671), (34.9716, 138.3890), (34.7025, 135.4959)
ROWS = (('国道12号（日本）', 29.4, C.R12, t_eyre - 9), ('エア・ハイウェイ（オーストラリア）', 146.6, C.WHITE, t_eyre),
        ('ハイウェイ10（サウジアラビア）', 240.0, C.WHITE, t_saudi), ('大陸横断鉄道（オーストラリア）の線路', 478.0, C.WHITE, t_rail))


def world(t, s):
    """棒でくらべる。出てくるたびに目盛りが広がる。"""
    im = Image.new('RGB', (W, H), C.BG)
    d = C.draw(im)
    vmax = 160.0
    for n, val, col, tt in ROWS[2:]:
        vmax = C.lerp(vmax, val * 1.09, C.ease((t - tt + 0.2) / 1.0))
    x0, wmax = 130, 1200
    for i, (n, val, col, tt) in enumerate(ROWS):
        if t < tt - 0.2:
            continue
        g = C.ease((t - tt) / 1.3)
        y = 250 + 170 * i
        C.text(d, (x0, y - 14), n, 56, C.WHITE, 'black', 'ls')
        d.rounded_rectangle((x0, y, x0 + max(8, wmax * val * g / vmax), y + 76), 8, fill=C.rgba(col))
        s_ = f'{val * g:.1f}' if val < 400 else f'{val * g:.0f}'
        q = 0 if i == 0 else 1 - C.ramp(t, ROWS[i + 1][3] - 0.2, 0.3) if i + 1 < len(ROWS) else 1   # いま語っている長さだけ大きく、次が出たら縮める
        C.num(d, 1850, y + 96, s_, 'km', 160, col, q, anchor='r', stroke=0)
        C.text(d, (x0 + max(8, wmax * val * g / vmax) + 20, y + 38), s_ + ' km', 96, col, 'black', 'lm', 1 - q)
    d.line((x0 - 6, 190, x0 - 6, 850), fill=C.rgba(C.SOFT), width=4)
    C.text(d, (x0, 905), '棒の左端が 0 km', 56, C.SOFT, anchor='ls')
    C.text(d, (1850, 330), 'およそ5倍', 160, C.R12, 'black', 'rs', C.ramp(t, t_5x) * (1 - C.ramp(t, t_saudi - 0.3)))
    t8 = v.at('その8分の1')
    C.text(d, (1850, 300), '世界一とされる', 110, C.WHITE, 'black', 'rs', C.ramp(t, v.at('世界一とされて') - 0.2) * (1 - C.ramp(t, t8 - 0.3, 0.25)))
    q = C.ramp(t, t8) * (1 - C.ramp(t, t_rail - 0.3))
    C.text(d, (1850, 190), '国道12号は その', 56, C.R12, 'black', 'rs', q)
    C.text(d, (1850, 345), '約8分の1', 160, C.R12, 'black', 'rs', q)
    return im


HON = C.fit(134.9, 33.9, 140.6, 36.4, (80, 150, 1840, 960))


def shizuoka(t, s):
    """東京駅から静岡駅のあたりまで (直線距離 147.8 km)。"""
    c = C.move(C.fit(137.6, 34.4, 140.6, 36.2, (500, 150, 1840, 960)), C.fit(137.5, 34.3, 140.5, 36.1, (500, 150, 1840, 960)), s / 5)
    im = C.over(C.shot('honshu', c), 'kanto', c, 0.0)
    a, b = C.pt(c, TOKYO), C.pt(c, SHIZ)
    f = C.clamp((s - 0.3) / 2.6)
    C.stroke(im, C.cut([a, b], C.ease(f)), C.WHITE, 10)
    C.marker(im, *C.cut([a, b], C.ease(f))[-1], C.WHITE, 12)
    C.marker(im, *a, C.WHITE, 10)
    d = C.draw(im)
    C.plate(d, *a, '東京駅', 56, side='r')
    C.plate(d, *b, '静岡駅', 56, side='l', a=C.ramp(f, 0.9, 0.1))
    C.text(d, (110, 330), 'エア・ハイウェイの直線', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.num(d, 110, 500, C.count(f, 146.6), 'km', 160, C.WHITE)
    C.text(d, (110, 620), '東京駅〜静岡駅（直線）', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.num(d, 110, 765, '147.8', 'km', 160, C.SOFT)
    t100 = v.at('時速100キロ')
    C.text(d, (110, 870), '一度も曲がらない', 72, C.WHITE, 'black', 'ls', C.ramp(t, v.at('一度も曲がらずに') - 0.2) * (1 - C.ramp(t, t100 - 0.3, 0.25)), 7)
    C.text(d, (110, 870), '時速100kmで 約1時間半', 72, C.WHITE, 'black', 'ls', C.ramp(t, t100), 7)
    if t >= t100:
        C.marker(im, *C.cut([a, b], C.clamp((t - t100) / 3.5))[-1], C.R12, 14)
    return im


def osaka(t, s):
    """東京から大阪までの直線距離 (403.1 km) より長い線路。"""
    c = C.zoom(HON, 1 + 0.03 * C.clamp(s / 5))
    im = C.shot('honshu', c)
    a, b = C.pt(c, TOKYO), C.pt(c, OSAKA)
    f = C.clamp((s - 0.2) / 1.8)
    C.stroke(im, C.cut([a, b], C.ease(f)), C.SOFT, 8)
    e = (a[0] + (b[0] - a[0]) * 478 / 403.1, a[1] + (b[1] - a[1]) * 478 / 403.1 + 60)
    g = C.clamp((s - 0.8) / 2.2)
    C.stroke(im, C.cut([(a[0], a[1] + 60), e], C.ease(g)), C.WHITE, 12)
    C.marker(im, *a, C.WHITE, 10)
    C.marker(im, *b, C.WHITE, 10, C.ramp(f, 0.9, 0.1))
    d = C.draw(im)
    C.plate(d, *a, '東京', 56, side='u')
    C.plate(d, *b, '大阪', 56, side='u', a=C.ramp(f, 0.9, 0.1))
    C.text(d, (110, 290), '東京〜大阪（直線） 403km', 56, C.SOFT, 'black', 'ls', stroke=6)
    C.text(d, (110, 470), '線路の直線', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.num(d, 480, 490, C.count(g, 478, 0), 'km', 160, C.WHITE)
    return im


def weak(t, s):
    """まっすぐすぎる道の弱点。付け替えで長い直線を避けた (模式図)。"""
    im = Image.new('RGB', (W, H), C.BG)
    y = 560
    x0, x1 = 140, 1780
    C.Pen().dash((x0, y), (x1, y), 5).put(im, C.MUTED)
    g = C.clamp((t - t_avoid) / 2.4) if t >= t_avoid else 0
    curve = [(x0 + (x1 - x0) * i / 120, y - 120 * math.sin(math.pi * i / 120 * 2) * math.sin(math.pi * i / 120)) for i in range(121)]
    if g > 0:
        C.stroke(im, C.cut(curve, C.ease(g)), C.WHITE, 12, 1, 0)
    u = (s * 0.16) % 1.0
    path = curve if t >= t_avoid + 2.4 else [(x0, y), (x1, y)]
    C.marker(im, *C.cut(path, u)[-1], C.WHITE, 14)
    d = C.draw(im)
    C.text(d, (140, 320), 'まっすぐすぎる道の弱点', 76, C.WHITE, 'black', 'ls')
    C.text(d, (x1, 395), '破線: 長い直線', 56, C.WHITE, anchor='rs')
    C.text(d, (140, 812), '付け替えで、長い直線をわざと避けた', 80, C.WHITE, 'black', 'ls', C.ramp(t, t_avoid + 0.6))
    C.text(d, (140, 906), '運転する人の退屈と疲れを防ぐため、とされる', 80, C.WHITE, 'black', 'ls', C.ramp(t, t_tired))
    C.text(d, (x1, 320), '模式図', 56, C.WHITE, anchor='rs')
    return im


HK = C.fit(139.6, 41.5, 145.9, 45.5, (980, 150, 1880, 960))


def summary(t, s):
    """まとめ。日本一は国道12号の 29 km。片側 5 m なら東5線。物差しの幅で変わる。"""
    c = C.zoom(HK, 1 + 0.03 * C.clamp(s / 16))
    im = C.shot('hokkaido', c)
    C.chord(im, c, 'r12', C.R12, 12, C.clamp(s / 1.5))
    x, y = C.pt(c, C.chord_pts('r12')[1])
    d = C.draw(im)
    C.plate(d, x, y, '国道12号', 56, C.R12, 'u')
    if t >= t_fine - 0.2:
        C.chord(im, c, 'h5', C.FINE, 12, C.clamp((t - t_fine) / 1.5))
        x, y = C.pt(c, C.chord_pts('h5')[0])
        d = C.draw(im)
        C.plate(d, x, y, '東5線', 56, C.FINE, 'r', C.ramp(t, t_fine + 0.4))
    C.text(d, (110, 205), '日本でいちばんまっすぐな道', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.text(d, (110, 345), '国道12号', 96, C.R12, 'black', 'ls', C.ramp(t, v.at('国道12号の29キロでした') - 0.2), 8)
    C.num(d, 545, 345, C.count((t - v.at('国道12号の29キロでした')) / 1.0, 29.4), 'km', 160, C.R12, C.ramp(t, v.at('国道12号の29キロでした') - 0.2))
    g = C.ramp(t, t_fine)
    C.text(d, (110, 455), '物差しを片側5mにすると', 56, C.WHITE, 'black', 'ls', g, 6)
    C.text(d, (110, 595), '十勝の東5線', 84, C.FINE, 'black', 'ls', C.ramp(t, v.at('1位は十勝の東5線') - 0.2), 8)
    C.num(d, 605, 595, '27.0', 'km', 160, C.FINE, C.ramp(t, v.at('1位は十勝の東5線') - 0.2))
    if t >= t_width - 0.2:
        q = C.ramp(t, t_width - 0.2)
        wd = 34 + 26 * math.sin((t - t_width) * 2.2)
        C.Pen().poly([(110, 850 - wd), (900, 850 - wd), (900, 850 + wd), (110, 850 + wd)]).put(im, C.WHITE, 0.25 * q)
        C.Pen().line([(110 + i * 7.9, 850 + 22 * math.sin(i * 0.13) * math.sin(i * 0.031 + 1)) for i in range(101)], 8).put(im, C.WHITE, q)
        d = C.draw(im)
        C.text(d, (110, 740), '答えは、物差しの幅で変わる', 80, C.WHITE, 'black', 'ls', q, 6)
    return im


JP = C.fit(128.6, 30.6, 146.4, 45.7, (760, 140, 1860, 970))


def you(t, s):
    """あなたの町でいちばんまっすぐな道は。全国の道の地図。結びの 2 文。"""
    c = C.zoom(C.move(JP, C.fit(129.0, 30.9, 146.0, 45.5, (700, 140, 1860, 970)), s / 14), 1 + 0.05 * C.clamp(s / 14))
    im = C.shot('japan', c)
    im.paste(C.WHITE, (0, 0), C.shot('japan_roads', c).convert('L').point(lambda x: max(0, x - 26) * 2))
    n = int(197 * C.clamp(s / 3.0))
    pen = C.Pen()
    for lo1, la1, lo2, la2, km, h in RUNS[:n]:
        if h:
            pen.line([C.pt(c, (la1, lo1)), C.pt(c, (la2, lo2))], 5)
    pen.put(im, C.HOKKAI)
    d = C.draw(im)
    if t < t_sub - 0.2:
        C.text(d, (110, 400), 'あなたの町で', 76, C.WHITE, 'black', 'ls', stroke=7)
        C.text(d, (110, 520), 'いちばんまっすぐな道は', 76, C.WHITE, 'black', 'ls', stroke=7)
        C.text(d, (110, 680 + 6 * math.sin(s * 5)), '何km？', 130, C.WHITE, 'black', 'ls', C.ramp(t, v.at('何キロあるでしょうか') - 0.2), 8)
    else:
        C.text(d, (110, 420), 'チャンネル登録', 84, C.WHITE, 'black', 'ls', C.ramp(t, v.at('チャンネル登録と') - 0.2), 7)
        C.text(d, (110, 540), '高評価', 84, C.WHITE, 'black', 'ls', C.ramp(t, v.at('高評価を') - 0.2), 7)
        C.text(d, (110, 720), '調査のアイデアは', 64, C.WHITE, 'black', 'ls', C.ramp(t, t_idea), 6)
        C.text(d, (110, 820), 'コメント欄へ', 96, C.WHITE, 'black', 'ls', C.ramp(t, v.at('ぜひコメント欄に') - 0.2), 7)
    return im


SRC = 'Wikipedia（英語）「Eyre Highway」「Highway 10 (Saudi Arabia)」「Trans-Australian Railway」'
C.chapter(7, '世界のいちばんまっすぐな道は？', [
    (0, world, f'{SRC}  |  国道12号: {C.CREDIT_CALC}'),
    (t_shz, shizuoka, f'東京駅〜静岡駅は直線距離（自前の計算）  |  Wikipedia（英語）「Eyre Highway」  |  {C.CREDIT_GSI}'),
    (t_saudi, world, f'{SRC}  |  国道12号: {C.CREDIT_CALC}'),
    (t_osaka, osaka, f'東京駅〜大阪駅は直線距離（自前の計算）  |  Wikipedia（英語）「Trans-Australian Railway」  |  {C.CREDIT_GSI}'),
    (t_weak, weak, 'Wikipedia（英語）「Eyre Highway」  |  道の付け替えの模式図'),
    (t_sum, summary, f'{C.CREDIT_CALC}。片側 5 m の順位は地図の誤差の影響を受ける  |  {C.CREDIT_GSI}'),
    (t_you, you, f'{C.CREDIT_OSM}  |  {C.CREDIT_GSI}  |  {C.CREDIT_COAST}')], v)
