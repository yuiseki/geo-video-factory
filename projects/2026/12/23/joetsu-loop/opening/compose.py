"""冒頭の 1 分の画。声は opening/out/ (body/narration.py opening)、書き出しは opening/candidates/opening.mp4。

  python3 opening/compose.py            書き出す
  python3 opening/compose.py --stills   場面ごとの静止画の一覧を opening/candidates/stills/ に描く
  python3 opening/compose.py --every 2  2 秒おきの一覧

1 分を 3 つの輪にする。画は「地形と地図に線が伸びる」「大きな数字」「2 つを並べて比べる」だけ。
題の問いは上に出し続け、字幕は大きく 1 行で出す (common.run の big=True)。
"""
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'body'))
import common as C  # noqa: E402
from common import H, W  # noqa: E402

v = C.Voice(HERE / 'out')
L = [l['start'] for l in v.lines] + [v.total]  # 行ごとの始まり
OLD, NEW = C.track('old'), C.track('new')
LO, HI = C.YUBISO
Z_LO, Z_HI = float(C.at_km(OLD, LO)[1]), float(C.at_km(OLD, HI)[1])
CR = C.at_km(OLD, LO)[3:5]  # 輪が自分と交わる所
LC = C.loop_centre(C.YUBISO)
NEAR = OLD[(OLD[:, 0] > 1.2) & (OLD[:, 0] < 9.6)]
EX = 3.0


def loop_cam(az, tilt, s, cy=560, at=None):
    lon, lat = at if at is not None else LC
    return C.terrain('yubiso').view(lon, lat, s, az, tilt, EX, h0=Z_LO, cy=cy)


def wide_cam(s=0.082, az=40.0, tilt=60.0, lon=138.905, lat=36.842):
    return C.terrain('wide').view(lon, lat, s, az, tilt, 2.0, h0=600, cy=620)


def gap(im, cam, a=1.0, big=True):
    """交わる所の、下の線路と上の線路の高さの差。"""
    p0, p1 = cam.xy(CR[0], CR[1], Z_LO), cam.xy(CR[0], CR[1], Z_HI)
    C.stroke(im, [p0, p1], C.WHITE, 10, a, halo=3)
    for p in (p0, p1):
        C.dot(im, p[0], p[1], 11, C.WHITE, a=a)
    return p0, p1


def hook(t, s):
    """最初のコマから、山の中で輪を描いて自分をまたぐ線路。5 秒までに 45 m を出す。"""
    cam = loop_cam(C.lerp(40, 28 + 2.4 * L[2], t / L[2]), 60, C.lerp(0.60, 0.70, C.ease(t / L[2])))
    im = cam.image()
    C.rail(im, cam, NEAR, C.OLD, 11)
    lap = HI - LO
    km = LO - 0.7 + ((t / 4.4) % 1.0) * (lap + 1.4) if t < L[1] else LO + ((t - L[1]) / (L[2] - L[1])) * lap
    r = C.at_km(OLD, km)
    p = cam.xy(r[3], r[4], r[1])
    C.dot(im, p[0], p[1], 17, C.WHITE)
    d = C.draw(im)
    a = C.ramp(t, v.at('高さを45') - 0.5, 0.25)
    if a > 0:
        p0, p1 = gap(im, cam, a)
        z = 1 + 0.25 * (1 - C.ramp(t, v.at('高さを45') - 0.5, 0.4))
        C.bignum(d, p1[0] + 60, p1[1] - 40, '約45m', 190 * z, a=a, anchor='lm')
        C.tag(d, p1[0] + 70, p1[1] + 110, '1周で変わる高さ', 56, C.WHITE, a, 'lm')
    C.tag(d, 60, 200, '上越線', 84, C.OLD, 1, 'lm', 'black')
    C.exag_tag(d, EX, 60, 300)
    return im


def same_place(t, s):
    """真上から見ると、入る所と出る所が同じ場所に重なる。"""
    u = C.seg(s, 0.0, 1.3)
    cam = loop_cam(28 + 2.4 * L[2] + 6 * u, 60 * (1 - u), C.lerp(0.70, 0.86, u), cy=C.lerp(560, 400, u))
    im = cam.image()
    C.rail(im, cam, NEAR, C.OLD, 11)
    p = cam.xy(CR[0], CR[1], Z_LO + (Z_HI - Z_LO) * 0.5)
    C.ring(im, p[0], p[1], 34 + 16 * (0.5 + 0.5 * math.sin(s * 7)), C.WHITE, 8, u)
    C.dot(im, p[0], p[1], 14, C.WHITE, a=u)
    d = C.draw(im)
    a = C.ramp(s, 1.0)
    C.bignum(d, p[0] + 90, p[1] - 10, '同じ場所', 170, a=a, anchor='lm')
    C.tag(d, p[0] + 100, p[1] + 130, '真上から見た地図', 56, C.WHITE, a, 'lm')
    C.tag(d, 60, 200, '上越線', 84, C.OLD, 1, 'lm', 'black')
    return im


def lift(t, s):
    """傾けると、高さの差が見える。15 階建ての建物を横に並べる。"""
    u = C.seg(s, 0.0, 1.1)
    at = (C.lerp(LC[0], CR[0], u), C.lerp(LC[1], CR[1], u))
    cam = loop_cam(28 + 2.4 * L[2] + 6 + 3 * s, 64 * u, C.lerp(0.86, 1.5, u), cy=C.lerp(400, 660, u), at=at)
    im = cam.image(fade=C.lerp(1, 0.5, u))
    C.rail(im, cam, NEAR, C.OLD, 12)
    d = C.draw(im)
    if u > 0.5 and cam.k * (Z_HI - Z_LO) > 30:
        a = C.seg(u, 0.5, 1)
        p0, p1 = gap(im, cam, a)
        # 建物: 線路の高さの差と同じ高さ (15 階)。窓が下から灯る
        bx, by, bh = p0[0] + 190, p0[1], p0[1] - p1[1]
        bw = bh * 0.42
        d.rectangle((bx, by - bh, bx + bw, by), fill=C.rgba(C.PANEL, a), outline=C.rgba(C.WHITE, a), width=4)
        n = round(15 * C.clamp((s - 1.1) / 1.3))
        for i in range(15):
            y1 = by - bh * i / 15
            if i < n and bh / 15 > 8:
                d.rectangle((bx + 8, y1 - bh / 15 + 4, bx + bw - 8, y1 - 3), fill=C.rgba(C.WHITE, a))
        C.bignum(d, bx + bw + 40, by - bh / 2 - 30, f'{max(n, 1)}階', 180, a=a, anchor='lm')
        C.tag(d, bx + bw + 46, by - bh / 2 + 130, '約45m', 110, C.WHITE, a, 'lm', 'black')
    C.tag(d, 60, 200, '上越線', 84, C.OLD, 1, 'lm', 'black')
    C.exag_tag(d, EX, 60, 300)
    return im


def straight(t, s):
    """輪を描かずに、入口と出口をまっすぐ結ぶ線が伸びる。"""
    u = C.seg(s, 0, 1.0)
    cam = loop_cam(28 + 2.4 * L[2] + 18 + 2 * s, C.lerp(64, 40, u), C.lerp(1.5, 0.62, u), cy=C.lerp(660, 540, u), at=(C.lerp(CR[0], LC[0], u), C.lerp(CR[1], LC[1], u)))
    im = cam.image()
    C.rail(im, cam, NEAR, C.mix(C.OLD, C.BG, 0.45), 9)
    a, b = C.at_km(OLD, LO - 0.5), C.at_km(OLD, HI + 0.5)
    p0, p1 = cam.xy(a[3], a[4], a[1]), cam.xy(b[3], b[4], b[1])
    g = C.seg(s, 0.9, 3.2)
    if g > 0:
        C.stroke(im, [p0, p0 + (p1 - p0) * g], C.WHITE, 12, 1, halo=3)
        q = p0 + (p1 - p0) * g
        C.dot(im, q[0], q[1], 16, C.WHITE)
    C.dot(im, p0[0], p0[1], 12, C.WHITE)
    d = C.draw(im)
    C.bignum(d, 1560, 330, 'まっすぐ', 160, a=C.ramp(s, 0.5), anchor='mm')
    C.bignum(d, 1560, 515, '登ると？', 160, a=C.ramp(s, 1.6), anchor='mm')
    C.exag_tag(d, EX, 60, 200)
    return im


BX0, BX1, BY, K = 150, 1050, 800, 7.6  # 1 km を 900 px、1 m を 8.6 px に (高さを強調した模式図)


def slopes(t, s, slide=False):
    """1 km 進んで登る高さ。まっすぐ結ぶと 58 m (計算)、決まりは 20 m。"""
    im = C.blank()
    d = C.draw(im)
    g = C.seg(t, L[5] + 0.2, v.at('58メートル') + 0.9)
    n = 58 * g
    C.slope(d, BX0, BY, BX1 - BX0, 58, C.SOFT, K, grow=g)
    d.line((BX0, BY + 26, BX1, BY + 26), fill=C.WHITE, width=5)
    for x in (BX0, BX1):
        d.line((x, BY + 10, x, BY + 42), fill=C.WHITE, width=5)
    C.text(d, ((BX0 + BX1) / 2, BY + 30), ' 1km ', C.MIN, anchor='mm', stroke=14)
    C.bignum(d, 1130, 325, f'{n:.0f}m', 250, anchor='lm', stroke=0)
    C.text(d, (1140, 178), 'まっすぐ結ぶと（計算）', C.MIN, C.SOFT, anchor='lm')
    a = C.ramp(t, L[6] + 0.3)
    if a > 0:
        g2 = C.seg(t, L[6] + 0.3, v.at('20メートル') + 0.6)
        C.slope(d, BX0, BY, BX1 - BX0, 20, C.OLD, K, grow=g2, fillop=1)
        C.bignum(d, 1130, 670, f'{20 * g2:.0f}m', 250, C.OLD, a, 'lm', 0)
        C.text(d, (1140, 520), '当時の決まり', C.MIN, C.OLD, anchor='lm', a=a)
    if slide:
        deg = math.degrees(math.atan(58 * K / (BX1 - BX0)))
        f = 0.50 + 0.16 * C.seg(s, 0, 0.5) - 0.42 * C.clamp((s - 0.6) / 1.1) ** 2
        x = BX0 + f * (BX1 - BX0)
        C.train(d, x, BY - (x - BX0) * 58 * K / (BX1 - BX0), deg, 0.9, C.WHITE, 1)
        C.bignum(d, 470, 330, '登れない', 150, a=C.ramp(s, 0.5), anchor='mm')
    C.text(d, (60, 180), '高さを強調した模式図', C.MIN, C.SOFT, anchor='lm')
    return im


def around(t, s):
    """だから、回る。線路が輪を描いて登っていく。"""
    cam = loop_cam(60 + 5 * s, 58, 0.68)
    im = cam.image()
    g = C.seg(s, 0, 1.9)
    C.rail(im, cam, NEAR, C.mix(C.OLD, C.BG, 0.5), 9)
    p = C.rail(im, cam, NEAR, C.OLD, 13, upto=LO - 0.8 + g * (HI - LO + 1.8))
    if p is not None:
        C.dot(im, p[0], p[1], 17, C.WHITE)
    d = C.draw(im)
    C.bignum(d, 1580, 330, 'だから', 170, a=C.ramp(s, 0.1), anchor='mm')
    C.bignum(d, 1580, 520, '回る', 200, C.OLD, C.ramp(s, 0.5), 'mm')
    C.exag_tag(d, EX, 60, 200)
    return im


MC = C.loop_centre(C.MATSUKAWA)
ENDS = {'水上駅': OLD[0], '越後中里駅': OLD[-1]}


def wide_base(cam, old=1.0, labels=True):
    im = cam.image()
    C.rail(im, cam, OLD, C.mix(C.OLD, C.BG, 1 - old), 9)
    d = C.draw(im)
    if labels:
        for name, r in ENDS.items():
            p = cam.xy(r[3], r[4], r[1])
            C.dot(im, p[0], p[1], 12, C.WHITE)
            C.tag(d, p[0], p[1] + C.LABEL_DY.get(name, 60), name)
    return im, d


def loops_xy(cam):
    out = []
    for c, span in ((LC, C.YUBISO), (MC, C.MATSUKAWA)):
        out.append(cam.xy(c[0], c[1], float(C.at_km(OLD, sum(span) / 2)[1])))
    return out


def two(t, s):
    """輪は県境をはさんで 2 つ。広い地形へ引く。"""
    u = C.seg(s, 0, 1.6)
    cam = wide_cam(C.lerp(0.16, 0.082, u), lon=C.lerp(LC[0], 138.905, u), lat=C.lerp(LC[1], 36.842, u))
    im, d = wide_base(cam, labels=u > 0.9)
    for i, p in enumerate(loops_xy(cam)):
        a = C.ramp(s, 1.2 + 0.7 * i)
        C.ring(im, p[0], p[1], (64 + 6 * math.sin(s * 6 + i)) * a + 1, C.WHITE, 8, a)
        C.tag(d, p[0], p[1] - 118, f'輪 {i + 1}', 64, C.WHITE, a, kind='black')
    C.bignum(d, 960, 300, '2つ', 230, a=C.ramp(t, v.at('2つあります') - 0.3), anchor='mm')
    C.exag_tag(d, 2, 60, 200)
    return im


def tokyo(t, s):
    """東京へ向かう列車だけが、2 つの輪を回る。"""
    cam = wide_cam(0.082 * (1 + 0.012 * s))
    im, d = wide_base(cam, 0.55)
    g = C.clamp(s / (L[10] - L[9] - 0.3))
    km = OLD[-1, 0] * (1 - g)
    C.rail(im, cam, OLD, C.OLD, 12, since=km)
    r = C.at_km(OLD, km)
    p = cam.xy(r[3], r[4], r[1])
    C.dot(im, p[0], p[1], 18, C.WHITE)
    C.bignum(d, 1500, 300, '東京へ ▶', 150, a=C.ramp(s, 0.3), anchor='mm')
    C.exag_tag(d, 2, 60, 200)
    return im


def niigata(t, s):
    """新潟へ向かう列車は輪を回らない。通る所は、まだ見せない。"""
    cam = wide_cam(0.082 * (1 + 0.012 * (L[10] - L[9]) + 0.008 * s))
    im, d = wide_base(cam, 0.45)
    g = C.seg(s, 0.2, 2.6)
    m = NEW[NEW[:, 0] < 3.4]
    p = C.rail(im, cam, m, C.NEW, 12, upto=3.4 * g + 0.05, tunnel=False)
    if p is not None:
        C.dot(im, p[0], p[1], 18, C.WHITE)
    for i, f in enumerate((0.3, 0.5, 0.7)):
        r = NEW[int(len(NEW) * f)]
        q = cam.xy(r[3], r[4], 620)
        a = C.ramp(s, 2.2 + 0.5 * i)
        z = 1 + 0.12 * math.sin(s * 5 + i)
        C.bignum(d, q[0], q[1] - 30, '？', 170 * z, C.NEW, a)
    C.bignum(d, 420, 322, '◀ 新潟へ', 150, a=C.ramp(s, 0.3), anchor='mm')
    C.exag_tag(d, 2, 60, 200)
    return im


def plan(t, s):
    """国鉄が見送った 22 km のトンネルの案。水上から越後湯沢へ (位置は概略)。"""
    u = C.seg(s, 0, 1.2)
    cam = wide_cam(C.lerp(0.0835, 0.068, u), lon=C.lerp(138.905, 138.888, u), lat=C.lerp(36.842, 36.858, u))
    im, d = wide_base(cam, 0.45)
    a, b = C.PLACES['水上駅'], C.PLACES['越後湯沢駅']
    p0, p1 = cam.xy(a[0], a[1], 488), cam.xy(b[0], b[1], 360)
    g = C.seg(s, 0.5, v.at('22キロ') - L[12] + 0.9)
    C.stroke(im, [p0, p0 + (p1 - p0) * max(g, 0.01)], C.WHITE, 12, 1, (26, 16), 3)
    C.dot(im, p1[0], p1[1], 12, C.WHITE, a=C.ramp(s, 0.4))
    C.tag(d, p1[0], p1[1] + 60, '越後湯沢駅', a=C.ramp(s, 0.4))
    C.bignum(d, 960, 300, f'{22 * g:.0f}km', 250, a=C.ramp(s, 0.4), anchor='mm')
    C.tag(d, 960, 470, '見送ったトンネルの案（位置は概略）', C.MIN, a=C.ramp(s, 0.8))
    C.exag_tag(d, 2, 60, 200)
    return im


def posts(t, s):
    """100 m ごとの線路の高さが、柱になって立ち上がる。そのまま本編の最初の地図へ。"""
    cam = wide_cam(C.lerp(0.068, 0.082, C.seg(s, 0, 2.5)), lon=C.lerp(138.888, 138.905, C.seg(s, 0, 2.5)), lat=C.lerp(36.858, 36.842, C.seg(s, 0, 2.5)))
    im, d = wide_base(cam, 1.0)
    g = C.seg(s, 0.2, 3.6)
    rows = np.array(C.lines()['old'], float)
    n = int(len(rows) * g)
    top = cam.xy(rows[:n, 3], rows[:n, 4], rows[:n, 1] + 260 * 1.0)
    foot = cam.xy(rows[:n, 3], rows[:n, 4], rows[:n, 1])
    dd = C.draw(im)
    for a, b in zip(foot[::2], top[::2]):
        dd.line((a[0], a[1], b[0], b[1]), fill=C.rgba(C.WHITE, 0.55), width=2)
    if n > 1:
        C.stroke(im, top, C.WHITE, 5, 1, halo=2)
    C.bignum(d, 960, 322, '100mごと', 170, a=C.ramp(s, 0.3), anchor='mm')
    C.tag(d, 960, 452, '線路の高さを調べる', 56, a=C.ramp(s, 0.9))
    C.exag_tag(d, 2, 60, 200)
    return im


SRC = f'{C.CREDIT_MAP}'
NUM = f'高低差: 土木学会関東支部の資料（約46.5 m、約44 m）  |  {C.CREDIT_MAP}'
if __name__ == '__main__':
    C.run(HERE, 'opening', None, [
        (0, hook, NUM), (L[2], same_place, NUM), (L[3], lift, NUM),
        (L[4], straight, f'{C.CREDIT_CALC}'), (L[5], slopes, f'{C.CREDIT_CALC}  |  決まり: {C.CREDIT_NIIGATA}'),
        (L[7], lambda t, s: slopes(t, s, True), f'{C.CREDIT_CALC}  |  決まり: {C.CREDIT_NIIGATA}'),
        (v.at('だから、回る') - 0.15, around, SRC), (L[8], two, SRC), (L[9], tokyo, SRC), (L[10], niigata, SRC),
        (L[12], plan, f'{C.CREDIT_SUGITA}  |  {C.CREDIT_MAP}'), (L[13], posts, SRC)], v, big=True, blend=0.2)
