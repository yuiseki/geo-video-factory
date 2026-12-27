"""1931 年には、なぜ長いトンネルを掘らなかった？ 笹子トンネルの 2 倍、高い所に短く掘る、電化、『雪国』。

  python3 body/ch04/render.py            body/ch04/candidates/ch04.mp4 を書き出す
  python3 body/ch04/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch04.jpg)
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
import scenes as S  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(4)
L = [l['start'] for l in v.lines] + [v.total]
OLD = S.OLD
# 清水トンネル: 1931 年の線のうち、いちばん長いトンネルの区間 (水上からの km)
_e = [0, *(np.flatnonzero(np.diff(OLD[:, 2])) + 1), len(OLD) - 1]
T0, T1 = max(((OLD[a, 0], OLD[b, 0]) for a, b in zip(_e, _e[1:]) if OLD[a, 2]), key=lambda p: p[1] - p[0])


def why(t, s):
    """3 本の線から、1931 年の線だけを残す。着工は 1922 年。"""
    u = C.seg(s, 0.5, 2.5)
    cam = S.wide_cam(0.066 * (1 + 0.004 * s), lon=138.895, lat=36.84, tilt=64, az=46 - 0.8 * s)
    im, d = S.wide_base(cam, 1.0, 1 - u, 1 - u, labels=())
    a = C.ramp(t, v.at('1922年です') - 0.3)
    C.bignum(d, 960, 300, '1922年', 200, a=a)
    C.tag(d, 960, 444, '清水トンネルの工事が始まる', 56, a=C.ramp(t, L[1] + 0.2))
    C.exag_tag(d, 2)
    return im


def twice(t, s):
    """当時の日本最長 4.7 km と、清水トンネル 9.7 km。"""
    im = C.blank()
    d = C.draw(im)
    for i, (name, km, col, t0) in enumerate((('笹子トンネル（当時の鉄道で日本最長）', 4.7, C.MUTED, L[2] + 0.3), ('清水トンネル', 9.7, C.OLD, L[3] + 0.1))):
        y = 280 + 230 * i
        g = C.seg(t, t0, t0 + 1.0)
        C.text(d, (200, y - 48), name, C.MIN, anchor='lm')
        C.bar(d, 200, y, 100 * km * g, 96, col)
        C.text(d, (200 + 100 * km * g + 26, y + 56), f'約{km * g:.1f}km', 160, C.WHITE if i == 0 else col, 'black', 'lm', a=1 if g > 0.02 else 0)
    d.line((200, 250, 200, 640), fill=C.WHITE, width=4)
    C.bignum(d, 960, 800, '2倍以上', 170, a=C.ramp(t, v.at('その2倍') - 0.2), stroke=0)
    return im


def back(t, s, az0=20):
    cam = S.loop_cam('yubiso', az0 + 2.5 * s, 60, 0.5, exag=2)
    im = cam.image(fade=0.42)
    S.loop_rail(im, cam, a=0.5, w=8)
    return im


def snow(t, s):
    """測量できるのは夏の数か月だけ。入口の場所を決めるまで 2 年以上。"""
    im = back(t, s)
    d = C.draw(im)
    C.text(d, (960, 250), '測量ができるのは', 64, kind='serif', anchor='mm', a=C.ramp(s, 0.2))
    C.bignum(d, 960, 400, '夏の数か月だけ', 150, a=C.ramp(t, v.at('夏の数か月だけ') - 0.3))
    a = C.ramp(t, v.at('2年以上') - 0.6)
    C.text(d, (960, 600), 'トンネルの入口の場所を決めるまで', 56, anchor='mm', a=a, stroke=8)
    C.bignum(d, 960, 750, '2年以上', 170, C.OLD, C.ramp(t, v.at('2年以上') - 0.3))
    C.exag_tag(d, 2)
    return im


def tech(t, s):
    """土木学会関東支部の資料の言葉。"""
    im = back(t, s + (L[5] - L[4]))
    d = C.draw(im)
    C.panel(d, (190, 250, 1730, 720), C.ramp(s, 0.1))
    for i, row in enumerate(('「当時はまだ長大トンネルを', '確実に施工できる技術レベルにはなく」')):
        C.text(d, (960, 370 + 130 * i), row, 80, kind='serif', anchor='mm', a=C.ramp(s, 0.4 + 0.9 * i))
    C.text(d, (960, 640), '土木学会関東支部の資料', C.MIN, C.SOFT, anchor='mm', a=C.ramp(s, 0.4))
    return im


def high(t, s):
    """山の模式図。トンネルを高い所に掘るほど、短くてすむ。そのかわり、登るための輪が要る。"""
    im = C.blank()
    box = (60, 210, 1240, 800)
    S.mountain(im, box=box, show=(0, 0, 0), labels=False, zr=(380, 1100))
    d = C.draw(im)
    z = C.lerp(470, 676, C.seg(t, L[6] + 0.6, v.at('短くしました') + 0.2))
    km = float(np.interp(z, S._MZ, S._MW))
    cx, kx = (box[0] + box[2]) / 2, (box[2] - box[0]) / 30.0
    y = box[3] - (box[3] - box[1]) * (z - 380) / 720
    xa, xb = cx - km / 2 * kx, cx + km / 2 * kx
    C.stroke(im, [(xa, y), (xb, y)], C.OLD, 14)
    d = C.draw(im)
    C.text(d, (1580, 230), 'トンネルの長さ', C.MIN, C.SOFT, anchor='mm')
    C.text(d, (1580, 350), f'{km:.1f}km', 160, C.OLD, 'black', 'mm')
    C.text(d, (1580, 550), '掘る高さ', C.MIN, C.SOFT, anchor='mm')
    C.text(d, (1580, 670), f'約{z:.0f}m', 160, kind='black', anchor='mm')
    a = C.ramp(t, L[7] + 0.2)
    if a > 0:
        for x, sg in ((xa, -1), (xb, 1)):
            q = np.linspace(0, 2 * math.pi * C.seg(t, L[7] + 0.2, L[7] + 1.8), 40)
            c = (x + sg * 74, y + 6)
            C.stroke(im, np.stack([c[0] + 52 * np.cos(q + (0 if sg < 0 else math.pi)), c[1] + 30 * np.sin(q + (0 if sg < 0 else math.pi))], 1), C.OLD, 9, a)
        C.text(C.draw(im), (cx, y - 100), '登るための輪が、両側に要る', 80, C.WHITE, 'serif', 'mm', a=C.ramp(t, v.at('2つの輪が要った') - 0.3))
    return im


def cost(t, s):
    """工事は 9 年、殉職者 44 人。完成したとき、日本一で世界 9 番目。"""
    im = back(t, s, 80)
    d = C.draw(im)
    two = t >= L[9] - 0.05
    if not two:
        C.text(d, (560, 300), '工事の期間', 56, C.SOFT, anchor='mm', a=C.ramp(s, 0.1))
        C.bignum(d, 560, 480, f'{9 * C.seg(s, 0.1, 1.0):.0f}年', 260, a=C.ramp(s, 0.1))
        a = C.ramp(t, v.at('44人が') - 0.3)
        C.text(d, (1360, 300), '亡くなった人', 56, C.SOFT, anchor='mm', a=a)
        C.bignum(d, 1360, 480, '44人', 260, a=a)
        C.text(d, (1360, 660), '土木学会関東支部新潟会による', C.MIN, C.SOFT, anchor='mm', a=a, stroke=8)
    else:
        s2 = t - L[9]
        C.text(d, (960, 250), '清水トンネル 9,702m（1931年）', 60, kind='serif', anchor='mm', a=C.ramp(s2, 0.1))
        C.bignum(d, 560, 500, '日本一', 220, C.OLD, C.ramp(t, v.at('日本一、鉄道') - 0.3))
        C.bignum(d, 1360, 500, '世界9位', 220, a=C.ramp(t, v.at('世界でも9番目') - 0.3))
        C.text(d, (960, 700), '鉄道トンネルの、当時の長さの順位', C.MIN, C.SOFT, anchor='mm', a=C.ramp(s2, 0.4), stroke=8)
    return im


def electric(t, s):
    """開業のときから電化。電気機関車が引く。"""
    cam = S.wide_cam(0.082 * (1 + 0.004 * s), tilt=66)
    im, d = S.wide_base(cam)
    S.runner(im, cam, OLD, OLD[-1, 0] * C.clamp(s / (L[12] - L[10])))
    C.bignum(d, 960, 285, '開業のときから電化', 120, a=C.ramp(t, v.at('開業のときから') - 0.3))
    a = C.ramp(t, L[11] + 0.2)
    C.tag(d, 620, 432, '蒸気機関車', 72, C.MUTED, a, kind='black')
    if a > 0.5:
        d.line((440, 432, 800, 432), fill=C.rgba(C.WHITE), width=8)
    C.tag(d, 1300, 432, '電気機関車', 84, C.WHITE, C.ramp(t, v.at('電気機関車です') - 0.3), kind='black')
    C.exag_tag(d, 2)
    return im


QUOTE = '国境の長いトンネルを抜けると雪国であった。'


def yukiguni(t, s):
    """『雪国』の冒頭の 1 文の引用。作者と作品名を出す。"""
    im = C.blank()
    d = C.draw(im)
    C.text(d, (960, 260), '川端康成『雪国』の冒頭', 56, C.SOFT, anchor='mm', a=C.ramp(s, 0.2))
    n = int(len(QUOTE) * C.clamp((t - L[13]) / (L[14] - L[13] - 0.9))) if t >= L[13] else 0
    f = C.font(C.SUB, 'serif')
    w = f.getlength('「' + QUOTE + '」')
    C.text(d, (960 - w / 2, 480), '「' + QUOTE[:n] + ('」' if n == len(QUOTE) else ''), C.SUB, kind='serif', anchor='lm')
    d.line((960 - w / 2, 560, 960 - w / 2 + w * C.seg(s, 0.2, 3.0), 560), fill=C.rgba(C.MUTED), width=3)
    C.text(d, (960, 660), '引用: 川端康成『雪国』', C.MIN, C.SOFT, anchor='mm', a=C.ramp(t, L[13]))
    return im


def tunnel(t, s):
    """清水トンネルは、いまは東京へ向かう線路。"""
    u = C.seg(s, 0, 1.5)
    cam = S.wide_cam(C.lerp(0.082, 0.105, u), lon=C.lerp(138.905, 138.92, u), lat=C.lerp(36.842, 36.85, u), tilt=66)
    im, d = S.wide_base(cam, 0.7, labels=('土合駅', '土樽駅'))
    m = OLD[(OLD[:, 0] >= T0) & (OLD[:, 0] <= T1)]
    C.stroke(im, cam.xy(m[:, 3], m[:, 4], m[:, 1]), C.OLD, 16, 1, halo=3)
    mid = C.at_km(OLD, (T0 + T1) / 2)
    p = cam.xy(mid[3], mid[4], mid[1])
    d = C.draw(im)
    C.tag(d, p[0], p[1] - 100, '清水トンネル 9.7km', 60, C.OLD, C.ramp(s, 0.4), kind='black')
    if t >= L[15]:
        s2 = t - L[15]
        S.runner(im, cam, OLD, T1 - (T1 - T0) * ((s2 / 3.2) % 1))
        C.tag(d, 1400, 275, '東京へ ▶  いまの向き', 64, C.WHITE, C.ramp(s2, 0.2), kind='black')
        a = C.ramp(t, v.at('小説と同じ向き') - 0.3)
        C.tag(d, 520, 275, '◀ 新潟へ  小説の向き', 64, C.MUTED, a, kind='black')
        if a > 0.5:
            d.line((180, 275, 860, 275), fill=C.rgba(C.WHITE), width=8)
    C.exag_tag(d, 2)
    return im


if __name__ == '__main__':
    C.chapter(4, '1931年には、なぜ長いトンネルを掘らなかった？', [
        (0, why, f'{C.CREDIT_JSCE}  |  {C.CREDIT_MAP}'), (L[2], twice, C.CREDIT_JSCE),
        (L[4], snow, f'{C.CREDIT_NIIGATA}  |  {C.CREDIT_MAP}'), (L[5], tech, f'{C.CREDIT_JSCE}  |  {C.CREDIT_MAP}'),
        (L[6], high, f'{C.CREDIT_NIIGATA}  |  長さ: 土木学会関東支部  |  高さ: 土木学会誌 50巻9号（1965年）の図'),
        (L[8], cost, f'工期と順位: 土木学会関東支部  |  殉職者 44 名: {C.CREDIT_NIIGATA}  |  {C.CREDIT_MAP}'),
        (L[10], electric, f'{C.CREDIT_JSCE}  |  {C.CREDIT_MAP}'), (L[12], yukiguni, '引用: 川端康成『雪国』'),
        (L[14], tunnel, f'{C.CREDIT_NIIGATA}  |  {C.CREDIT_MAP}')], v)
