"""10 km 以上の直線の候補 197 本。190 本 (96%) が北海道。北海道の外の最長は東京湾アクアライン 13.4 km。

  python3 body/ch04/render.py            body/ch04/candidates/ch04.mp4 を書き出す
  python3 body/ch04/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch04.jpg)
"""
import math
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import H, W  # noqa: E402

v = C.chapter_voice(4)
D = C.DATA()
RUNS = D['runs']
t_197 = v.at('見つかった候補は')
t_190 = v.at('そのうち190本')
t_area = v.at('北海道の面積は')
t_rail = v.at('線路でいちばん長いとされる直線も')
t_7 = v.at('北海道の外には')
t_out = v.at('では、北海道の外で')
t_aq = v.at('答えは、東京湾')
t_kw = v.at('川崎と木更津')
t_oh = v.at('陸の上では')
t_ka = v.at('10キロには届きませんが')
t_3 = v.at('海の上、山の中')
t_hon = v.at('本州の道は')
t_why = v.at('では、なぜ北海道では')

JP = C.fit(128.6, 30.6, 146.4, 45.7, (760, 140, 1860, 970))
HON = C.fit(134.6, 34.3, 141.2, 37.4, (80, 150, 1840, 960))
BAY = C.fit(139.55, 35.30, 140.15, 35.65, (600, 150, 1840, 960))
KAN = C.fit(138.2, 35.2, 140.9, 37.2, (700, 150, 1840, 960))
HK = C.fit(139.6, 41.5, 145.9, 45.5, (500, 150, 1860, 960))


def lines(im, c, n, w=5, hk=True, other=True, a=1.0):
    hp, wp = C.Pen(), C.Pen()
    for lo1, la1, lo2, la2, km, h in RUNS[:n]:
        (hp if h else wp).line([C.pt(c, (la1, lo1)), C.pt(c, (la2, lo2))], w)
    if hk:
        hp.put(im, C.HOKKAI, a)
    if other:
        wp.put(im, C.WHITE, a)


def collect(t, s):
    """全国から拾い出す。197 本、うち 190 本が北海道。"""
    c = C.zoom(JP, 1 + 0.03 * C.clamp(t / 30))
    im = C.shot('japan', c)
    f = C.clamp((t - 0.6) / (t_197 + 1.6 - 0.6))
    n = int(round(197 * C.ease(f)))
    lines(im, c, n)
    if t >= t_7:
        pen = C.Pen()
        for lo1, la1, lo2, la2, km, h in RUNS:
            if not h:
                x, y = C.pt(c, ((la1 + la2) / 2, (lo1 + lo2) / 2))
                pen.ring(x, y, 18 + 5 * math.sin(t * 6), 4)
        pen.put(im, C.WHITE)
    d = C.draw(im)
    C.text(d, (110, 270), '10km以上まっすぐな道', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.num(d, 110, 440, f'{n}', '本', 170, C.WHITE)
    g = C.ease((t - t_190) / 1.2)
    if 0 < g and t < t_7:   # 北海道の外の話に移ったら、同じ場所を 7 本に入れ替える
        C.text(d, (110, 600), '北海道', 56, C.HOKKAI, 'black', 'ls', stroke=6)
        C.num(d, 310, 600, f'{190 * g:.0f}', '本', 160, C.HOKKAI)
        d.rounded_rectangle((110, 635, 110 + 560, 685), 8, fill=C.rgba(C.WHITE))
        d.rounded_rectangle((110, 635, 110 + 560 * 190 / 197 * g, 685), 8, fill=C.rgba(C.HOKKAI))
        C.num(d, 110, 845, f'{96 * C.ease((t - v.at("全体の96") + 0.8) / 0.7):.0f}', '%', 160, C.HOKKAI, C.ramp(t, v.at('全体の96') - 0.8))
    g = C.ramp(t, t_7)
    C.text(d, (110, 560), '北海道の外', 60, C.WHITE, 'black', 'ls', g, 6)
    C.num(d, 110, 720, '7', '本', 170, C.WHITE, g)
    C.text(d, (110, 840), '合わせて約80km', 72, C.WHITE, 'black', 'ls', C.ramp(t, v.at('7本を合わせても')), 6)
    return im


def area(t, s):
    """面積はおよそ 2 割なのに、長い直線は 96%。"""
    c = C.zoom(C.fit(139.2, 41.2, 146.2, 45.7, (900, 150, 1860, 960)), 1 + 0.03 * C.clamp(s / 9))
    im = C.over(C.shot('japan', c), 'hokkaido', c)
    lines(im, c, 197, 5, other=False)
    d = C.draw(im)
    x0, wd = 110, 700
    for i, (n, val, lab, tt) in enumerate((('北海道の面積', 0.22, 'およそ2割', t_area), ('10km以上の直線', 190 / 197, '96%', v.at('2割の土地に')))):
        g = C.ease((t - tt - 0.2) / 1.2)
        if t < tt - 0.2:
            continue
        y = 215 + 315 * i
        C.text(d, (x0, y), n, 56, C.WHITE, 'black', 'ls', stroke=6)
        d.rounded_rectangle((x0, y + 18, x0 + wd, y + 74), 8, fill=C.rgba(C.MUTED))
        d.rounded_rectangle((x0, y + 18, x0 + max(8, wd * val * g), y + 74), 8, fill=C.rgba(C.HOKKAI))
        C.text(d, (x0, y + 230), lab, 160, C.HOKKAI, 'black', 'ls', C.ramp(g, 0.6, 0.3), 7)
    C.text(d, (x0, 870), '灰色の棒が日本全体', 56, C.WHITE, 'black', 'ls', stroke=4)
    return im


def rail(t, s):
    """線路でいちばん長いとされる直線も北海道。室蘭本線、公表 28.7 km、測ると 29.3 km。"""
    c = C.zoom(C.fit(140.6, 42.2, 142.6, 43.1, (760, 150, 1840, 960)), 1 + 0.05 * C.clamp(s / 16))
    im = C.shot('hokkaido', c)
    f = C.clamp((s - 0.5) / 2.6)
    tip = C.chord(im, c, 'muroran', C.WHITE, 12, C.ease(f))
    C.marker(im, *tip, C.WHITE, 11)
    a, b = (C.pt(c, p) for p in C.chord_pts('muroran'))
    d = C.draw(im)
    C.plate(d, *a, '沼ノ端', 56, side='u')
    C.plate(d, *b, '白老', 56, side='d', a=C.ramp(f, 0.9, 0.1))
    C.text(d, (110, 200), '線路でいちばん長いとされる直線', 56, C.WHITE, 'black', 'ls', stroke=6)
    C.text(d, (110, 325), '室蘭本線', 110, C.WHITE, 'black', 'ls', C.ramp(t, v.at('北海道の室蘭本線') - 0.2), 8)
    g = C.ramp(t, v.at('公表は28.7') - 0.2)
    C.text(d, (110, 480), '公表', 56, C.SOFT, 'black', 'ls', g, 6)
    C.num(d, 260, 480, '28.7', 'km', 160, C.SOFT, g)
    g = C.ramp(t, v.at('地図の線から測ると、29.3') - 0.2)
    C.text(d, (110, 580), '地図の線から', 56, C.WHITE, 'black', 'ls', g, 6)
    C.num(d, 110, 735, C.count((t - v.at('地図の線から測ると、29.3')) / 1.0, 29.3), 'km', 170, C.WHITE, g)
    C.text(d, (110, 860), '線路の端から端までを測った', 56, C.WHITE, 'black', 'ls', C.ramp(t, v.at('まっすぐな線路の端') - 0.2), 5)
    return im


def outside(t, s):
    """北海道の外の 7 本。"""
    c = C.move(C.fit(128.6, 30.6, 146.4, 45.7, (80, 150, 1840, 960)), HON, s / 1.6)
    im = C.over(C.shot('japan', c), 'honshu', c, C.clamp((c[2] - 180) / 150))
    lines(im, c, 197, 7, hk=False)
    pen = C.Pen()
    for lo1, la1, lo2, la2, km, h in RUNS:
        if not h:
            x, y = C.pt(c, ((la1 + la2) / 2, (lo1 + lo2) / 2))
            pen.ring(x, y, 30 + 6 * math.sin(t * 6), 5)
    pen.put(im, C.WHITE)
    d = C.draw(im)
    C.text(d, (110, 330), '北海道の外', 76, C.WHITE, 'black', 'ls', stroke=7)
    C.text(d, (110, 450), 'いちばん長い直線は？', 76, C.WHITE, 'black', 'ls', stroke=7)
    return im


def aqua(t, s):
    """東京湾アクアライン 13.4 km。"""
    c = C.move(C.fit(138.8, 34.9, 140.9, 36.2, (600, 150, 1840, 960)), BAY, s / 1.5)
    im = C.over(C.shot('honshu', c), 'kanto', c)
    f = C.clamp((s - 1.0) / 2.2)
    if f > 0:
        C.road(im, c, 'aqua', C.WHITE, 11, 13.5 * C.ease(f))
    a, b = (C.pt(c, p) for p in C.chord_pts('aqua'))
    d = C.draw(im)
    C.plate(d, *a, '川崎', 56, side='l', a=C.ramp(t, t_kw - 0.2))
    C.plate(d, *b, '木更津', 56, side='r', a=C.ramp(t, t_kw + 0.5))
    C.text(d, (110, 330), '東京湾アクアライン', 64, C.WHITE, 'black', 'ls', stroke=6)
    C.num(d, 110, 550, C.count(f, 13.4), 'km', 200, C.WHITE)
    C.text(d, (110, 680), '海の下のトンネルと', 56, C.WHITE, 'black', 'ls', C.ramp(t, v.at('海の下の')), 6)
    C.text(d, (110, 760), '海の上の橋', 56, C.WHITE, 'black', 'ls', C.ramp(t, v.at('海の上の橋')), 6)
    return im


def land(t, s):
    """陸の上: 大田原広域農道 11.7 km。関越トンネル付近 9.7 km。海の上、山の中、広い農地。"""
    c = C.move(BAY, KAN, s / 1.6)
    im = C.over(C.shot('honshu', c), 'kanto', c)
    items = (('aqua', '東京湾アクアライン', '13.4km', '海の上', 'r', 0), ('ohtawara', '大田原広域農道', '11.7km', '広い農地', 'r', t_oh), ('kanetsu', '関越トンネル付近', '9.7km', '山の中', 'l', t_ka))
    for key, n, km, kind, sd, tt in items:
        g = C.clamp((t - tt - 0.2) / 1.2)
        if g > 0:
            C.road(im, c, key, C.WHITE, 10, 20 * C.ease(g))
            x, y = C.pt(c, C.chord_pts(key, 3)[1])
            d = C.draw(im)
            q = C.ramp(g, 0.3, 0.3) * (C.ramp(s, 1.5) if key == 'aqua' else 1)   # 地図が動き終わってから出す
            if t >= t_3:
                C.plate(d, x, y, kind, 56, side=sd, a=q)
            elif key == 'aqua':   # 右には入らないので左へ、下は字幕なので上へ重ねる
                C.plate(d, x, y - 84, n, 56, side='l', a=q)
                C.plate(d, x, y, km, 56, side='l', a=q)
            else:
                C.plate(d, x, y, n, 56, side=sd, a=q)
                C.plate(d, x, y + 84, km, 56, side=sd, a=q)
    d = C.draw(im)
    C.text(d, (110, 330), '北海道の外の', 60, C.WHITE, 'black', 'ls', stroke=6)
    C.text(d, (110, 420), '長い直線', 60, C.WHITE, 'black', 'ls', stroke=6)
    C.text(d, (110, 600), '町を避けた所', 84, C.WHITE, 'black', 'ls', C.ramp(t, v.at('町を避けた所') - 0.2), 7)
    g = C.ramp(t, t_hon)
    C.text(d, (110, 740), '本州の道は', 56, C.SOFT, 'black', 'ls', g, 6)
    C.text(d, (110, 820), '町と町を結び', 56, C.SOFT, 'black', 'ls', g, 6)
    C.text(d, (110, 900), '川や山をよけて曲がる', 56, C.SOFT, 'black', 'ls', C.ramp(t, v.at('川や山をよけて')), 6)
    return im


def why(t, s):
    """なぜ北海道では。"""
    c = C.zoom(HK, 1 + 0.04 * C.clamp(s / 6))
    im = C.shot('hokkaido', c)
    n = int(197 * C.clamp(s / 1.5))
    lines(im, c, n, 6, other=False)
    d = C.draw(im)
    C.text(d, (110, 400), '北海道 190本', 84, C.HOKKAI, 'black', 'ls', stroke=7)
    C.text(d, (110, 560), 'なぜ、町の中まで', 80, C.WHITE, 'black', 'ls', C.ramp(t, v.at('町の中にまで') - 0.3), 7)
    C.text(d, (110, 670), '直線を引けた？', 80, C.WHITE, 'black', 'ls', C.ramp(t, v.at('長い直線を引けた') - 0.3), 7)
    return im


CAND = '長さ 10 km 以上の直線の候補: OpenStreetMap の線から拾った値（空中写真では確かめていない）'
C.chapter(4, '10キロ以上の直線は、どこにある？', [
    (0, collect, f'{CAND}  |  {C.CREDIT_GSI}  |  {C.CREDIT_COAST}'),
    (t_area, area, f'面積: Wikipedia「北海道」（北方地域を含む）  |  {CAND}  |  {C.CREDIT_GSI}'),
    (t_rail, rail, f'公表の値: 室蘭本線 28.736 km（Wikipedia「室蘭本線」、日本記録認定協会）  |  {C.CREDIT_CALC}  |  {C.CREDIT_GSI}'),
    (t_7, collect, f'{CAND}  |  {C.CREDIT_GSI}  |  {C.CREDIT_COAST}'), (t_out, outside, f'{CAND}  |  {C.CREDIT_GSI}'),
    (t_aq, aqua, f'{C.CREDIT_CALC}  |  {C.CREDIT_OSM}  |  {C.CREDIT_GSI}'), (t_oh, land, f'{C.CREDIT_CALC}  |  {C.CREDIT_OSM}  |  {C.CREDIT_GSI}'),
    (t_why, why, f'{CAND}  |  {C.CREDIT_GSI}')], v)
