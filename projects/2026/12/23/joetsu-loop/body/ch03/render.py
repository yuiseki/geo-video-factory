"""国鉄が見送った、22 キロのトンネル。1961 年の 3 つの案、1982 年の大清水トンネル、3 本のトンネルの高さと長さ。

  python3 body/ch03/render.py            body/ch03/candidates/ch03.mp4 を書き出す
  python3 body/ch03/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch03.jpg)
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
import scenes as S  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(3)
L = [l['start'] for l in v.lines] + [v.total]
ITEMS = [('案 1', '10‰', '22kmのトンネル'), ('案 2', '20‰', 'いまと同じ坂'), ('案 3', '30〜35‰', '特別な運転')]
LOST = {'湯檜曽駅': (-30, 12, 'rm'), '土合駅': (0, -58, 'mm'), '土樽駅': (0, -58, 'mm'), '越後中里駅': (0, 98, 'mm')}  # 札の位置 (輪と線路を隠さない所)


def plans(t, s):
    """3 つの案の札と、下の地図。10 パーミルの案は、水上から越後湯沢まで 22 km のトンネル (位置は概略)。"""
    cam = S.wide_cam(0.068 * (1 + 0.0015 * s), lon=138.888, lat=36.858, cy=725, tilt=62)
    im, d = S.wide_base(cam, 0.75, labels=('水上駅', '越後湯沢駅'))
    a, b = C.PLACES['水上駅'], C.PLACES['越後湯沢駅']
    p0, p1 = cam.xy(a[0], a[1], 488), cam.xy(b[0], b[1], 360)
    g = C.seg(t, L[2] + 0.2, v.at('22キロのトンネルで') + 1.0)
    if g > 0:
        C.stroke(im, [p0, p0 + (p1 - p0) * g], C.WHITE, 12, 1, (26, 16), 3)
        mid = p0 + (p1 - p0) * 0.5
        C.tag(C.draw(im), mid[0], mid[1] + 64, f'{22 * g:.0f}km（位置は概略）', C.MIN, a=C.ramp(t, L[2] + 0.6) * (1 - C.ramp(t, v.at('途中の4つの駅') - 0.6)))
    x = C.ramp(t, v.at('途中の4つの駅') - 0.3)
    if x > 0:
        d = C.draw(im)
        for i, (name, (dx, dy, anc)) in enumerate(LOST.items()):
            lon, lat = C.PLACES[name]
            q = cam.xy(lon, lat, float(C.terrain('wide').height(lon, lat)))
            ai = C.ramp(t, v.at('途中の4つの駅') - 0.3 + 0.25 * i)
            C.dot(im, q[0], q[1], 10, C.WHITE, a=ai)
            C.tag(C.draw(im), q[0] + dx, q[1] + dy, name, a=ai, anchor=anc)
    C.shade(im, (0, 100, W, 500), 0.8, 90)
    d = C.draw(im)
    al = [C.ramp(t, L[1] + 0.1), C.ramp(t, L[3] + 0.1), C.ramp(t, L[4] + 0.1)]
    sel = 0 if L[5] <= t < L[7] else 1 if t >= v.at('2つ目の、20パーミル') - 0.2 else None
    S.cards(d, ITEMS, sel=sel, a=al)
    if L[5] <= t < L[6]:
        C.tag(d, 76, 462, '「全線が10‰で通せるのは魅力」', a=C.ramp(t, v.at('魅力である') - 0.4), anchor='lm')
    if L[6] <= t < L[7]:
        C.tag(d, 76, 462, '工費が大きい・4駅が廃止に', a=C.ramp(t, L[6] + 0.2), anchor='lm')
    if t >= L[7]:
        C.tag(d, 960, 470, '国鉄が選んだ案', 80, a=C.ramp(t, v.at('2つ目の、20パーミル')))
    C.exag_tag(d, 2, 40, 580)
    return im


def later(t, s):
    """1961 年から 1982 年へ。21 年後。"""
    im = C.blank()
    d = C.draw(im)
    x0, x1, y = 260, 1660, 620
    g = C.seg(s, 0.3, v.at('21年後') - L[8] + 0.5)
    d.line((x0, y, x1, y), fill=C.rgba(C.MUTED), width=6)
    C.stroke(im, [(x0, y), (x0 + (x1 - x0) * max(g, 0.01), y)], C.SHIN, 14)
    d = C.draw(im)
    C.dot(im, x0, y, 16, C.WHITE)
    C.text(d, (x0, y + 60), '1961年', 64, anchor='ma')
    C.text(d, (60, y + 150), '複線化の工事が始まる', C.MIN, C.SOFT)
    C.dot(im, x0 + (x1 - x0) * g, y, 16, C.SHIN)
    C.text(d, (x0 + (x1 - x0) * g, y + 60), f'{1961 + 21 * g:.0f}年', 64, C.SHIN, anchor='ma', a=C.clamp((g - 0.18) * 12))
    C.bignum(d, 960, 360, f'{21 * g:.0f}年後', 250, stroke=0)
    return im


def daishimizu(t, s):
    """上越新幹線の大清水トンネルが伸びる。22.2 km。"""
    u = C.seg(s, 0, 1.5)
    cam = S.wide_cam(C.lerp(0.068, 0.051, u), lon=138.892, lat=C.lerp(36.858, 36.825, u), cy=652, tilt=62)
    g = C.seg(s, 0.5, v.at('長さは22.2キロ') - L[9] + 0.4)
    im, d = S.wide_base(cam, 0.5, 0.5, 1.0, labels=('上毛高原駅', '越後湯沢駅') if u >= 1 else ('越後湯沢駅',), shin_g=max(g, 0.03))
    C.tag(d, 1200, 170, '上越新幹線 大清水トンネル（1982年）', 60, C.SHIN, C.ramp(t, v.at('大清水トンネルです') - 0.3), kind='serif')
    a = C.ramp(t, v.at('長さは22.2キロ') - 0.3)
    C.bignum(d, 960, 312, f'{22.2 * C.seg(t, v.at("長さは22.2キロ") - 0.3, v.at("長さは22.2キロ") + 1.0):.1f}km', 190, C.SHIN, a)
    b = C.ramp(t, L[10] + 0.2)
    z = 1 + 0.2 * (1 - C.ramp(t, L[10] + 0.2, 0.4))
    C.tag(d, 960, 462, '当時、世界最長の鉄道トンネル', 80 * z, C.WHITE, b, kind='black')
    C.tag(d, 40, 880, '新幹線の線は地図の上の位置（高さは概略）', C.MIN, C.SOFT, 1, 'lm')
    C.exag_tag(d, 2)
    return im


def three(t, s):
    """3 本のトンネルを山の模式図に並べる。新しいほど低く、長い。"""
    im = C.blank()
    ts = [L[11] + 0.2, v.at('新清水トンネルが約618') - 0.6, v.at('大清水トンネルが約525') - 0.6]
    if t < L[12]:
        ts = [L[11] + 0.2, L[11] + 0.9, L[11] + 1.6]
    gs = [C.seg(t, L[11] + 0.2 + 0.6 * i, L[11] + 1.4 + 0.6 * i) for i in range(3)]
    seg, Y = S.mountain(im, box=(160, 220, 1240, 800), show=(1, 1, 1), grow=gs, labels=False, zr=(380, 1100))
    d = C.draw(im)
    hs = [v.at('清水トンネルが約676') - 0.2, v.at('新清水トンネルが約618') - 0.2, v.at('大清水トンネルが約525') - 0.2]
    for i, ((name, year, km, z, col), sg) in enumerate(zip(S.TUNNELS, seg)):
        y = 164 + 228 * i
        a = C.ramp(t, L[11] + 0.4 + 0.6 * i)
        C.text(d, (1290, y), f'{name}', 64, col, anchor='lm', a=a)
        C.text(d, (1290, y + 105), f'{year}年', 96, C.SOFT, 'black', 'lm', a=a * (1 - C.ramp(t, hs[i] - 0.25, 0.25)))  # 高さの数字と入れ替える
        C.text(d, (1290, y + 112), f'約{z}m', 160, col, 'black', 'lm', a=C.ramp(t, hs[i]))
        if sg:
            C.text(d, (sg[0] - 18, sg[2] - (8 if i == 0 else 0)), f'{km}km', 64, col, 'black', 'rm', a=C.ramp(t, L[13] + 0.2 + 0.3 * i), stroke=6)
    C.text(d, (700, 168), 'いちばん高い所の標高', 64, C.SOFT, anchor='mm', a=C.ramp(t, L[12]))
    return im


def era(t, s):
    """低い所を通れば、輪は要らない。3 本の線を同じ地形に重ねる。"""
    cam = S.wide_cam(0.062 * (1 + 0.004 * s), lon=138.892, lat=36.835, cy=640, tilt=64, az=40 + 1.2 * s)
    im, d = S.wide_base(cam, 1.0, 1.0, 1.0, labels=())
    for i, p in enumerate(S.loops_xy(cam)):
        C.ring(im, p[0], p[1], 50 + 8 * math.sin(s * 5 + i), C.WHITE, 7)
    d = C.draw(im)
    for i, (name, col) in enumerate((('1931年 輪2つ + 9.7km', C.OLD), ('1967年 13.5km', C.NEW), ('1982年 22.2km', C.SHIN))):
        C.tag(d, 60, 270 + 96 * i, name, 60, col, C.ramp(s, 0.2 + 0.3 * i), 'lm', 'black')
    a = C.ramp(t, L[15] + 0.3)
    C.shade(im, (840, 170, 1900, 470), 0.7 * a)
    d = C.draw(im)
    C.text(d, (1370, 220), '2つの輪は', 80, kind='serif', anchor='mm', a=a)
    C.text(d, (1370, 350), '長く掘れなかった時代の工夫', 80, C.OLD, 'serif', 'mm', a=C.ramp(t, v.at('長いトンネルを掘れなかった') - 0.2))
    C.exag_tag(d, 2)
    return im


def progress(t):
    if L[1] <= t < L[8]:
        return (1 if t < L[3] else 2 if t < L[4] else 3, 3, '案')


SUG = C.CREDIT_SUGITA
if __name__ == '__main__':
    C.chapter(3, '国鉄が見送った、22キロのトンネルとは？', [
        (0, plans, f'{SUG}  |  {C.CREDIT_MAP}'), (L[8], later, f'{SUG}  |  1982年の開業: 土木学会関東支部'),
        (L[9], daishimizu, f'長さ 22,221 m: 土木学会関東支部  |  当時世界最長: Wikipedia「清水トンネル」  |  {C.CREDIT_MAP}'),
        (L[11], three, f'{SUG}  |  大清水トンネル: 土木学会関東支部  |  新清水トンネルの標高は計算'), (L[14], era, C.CREDIT_MAP)], v, progress)
