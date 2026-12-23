"""新潟へ向かう列車は、どこを通る？ 1967 年の新清水トンネル、58 m 低い線路、トンネルの中のホーム。

  python3 body/ch02/render.py            body/ch02/candidates/ch02.mp4 を書き出す
  python3 body/ch02/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch02.jpg)
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
import scenes as S  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(2)
L = [l['start'] for l in v.lines] + [v.total]
OLD, NEW = S.OLD, S.NEW


def single(t, s):
    """線路が 1 本だけ。両方の向きの列車が、同じ線路を使う。"""
    cam = S.wide_cam(0.082 * (1 + 0.004 * s), tilt=66)
    im, d = S.wide_base(cam)
    k = OLD[-1, 0]
    S.runner(im, cam, OLD, k * (0.5 - 0.5 * math.cos(s * 0.55)))
    if t > L[1]:
        S.runner(im, cam, OLD, k * (0.5 + 0.5 * math.cos((t - L[1]) * 0.8)), col=C.SOFT)
        S.runner(im, cam, OLD, k * (0.5 + 0.5 * math.sin((t - L[1]) * 0.6)), col=C.SOFT)
    C.bignum(d, 960, 300, '単線', 190, a=C.ramp(t, v.at('単線でした') - 0.3) * (1 - C.ramp(t, L[1])))
    C.tag(d, 960, 440, '線路が1本だけ', 56, a=C.ramp(s, 0.6) * (1 - C.ramp(t, L[1])))
    C.bignum(d, 960, 300, '1961年', 200, a=C.ramp(t, v.at('1961年に') - 0.2))
    C.tag(d, 960, 440, '線路を2本にする工事が始まる', 56, a=C.ramp(t, v.at('線路を2本') - 0.2))
    C.exag_tag(d, 2, 40, 150)
    return im


def newline(t, s):
    """新しいトンネルが、水上から伸びる。"""
    cam = S.wide_cam(0.082 * (1 + 0.004 * (L[2] + s)), tilt=66)
    g = C.seg(t, L[2] + 1.2, v.at('長さは、およそ') - 0.2)
    im, d = S.wide_base(cam, 0.6, 1.0, new_upto=max(0.05, g * NEW[-1, 0]))
    S.runner(im, cam, NEW, max(0.05, g * NEW[-1, 0]))
    a = C.ramp(t, v.at('新清水トンネルです') - 0.2)
    C.tag(d, 960, 190, '新清水トンネル（1967年）', 64, C.NEW, a, kind='serif')
    C.bignum(d, 960, 330, f'約{13.5 * C.seg(t, v.at("長さは、およそ") - 0.3, v.at("13.5キロ") + 0.5):.1f}km', 200, C.NEW, C.ramp(t, v.at('長さは、およそ') - 0.3))
    C.exag_tag(d, 2, 40, 150)
    return im


def longer(t, s):
    """9.7 km と 13.5 km。およそ 1.4 倍。"""
    im = C.blank()
    d = C.draw(im)
    for i, (name, km, col) in enumerate((('清水トンネル（1931年）', 9.7, C.OLD), ('新清水トンネル（1967年）', 13.5, C.NEW))):
        y = 300 + 220 * i
        g = C.seg(s, 0.1 + 0.5 * i, 1.0 + 0.5 * i)
        C.text(d, (200, y - 36), name, 50, anchor='lm')
        C.bar(d, 200, y, 88 * km * g, 90, col)
        C.text(d, (200 + 88 * km * g + 26, y + 45), f'{km * g:.1f}km', 110, col, 'black', 'lm')
    d.line((200, 240, 200, 640), fill=C.WHITE, width=4)
    C.bignum(d, 960, 780, 'およそ1.4倍', 150, a=C.ramp(t, v.at('およそ1.4倍') - 0.3), stroke=0)
    return im


def lower(t, s):
    """線路の高さの図。新しい線路は、低い場所から山に入る。"""
    im = C.blank()
    X, Y = S.profile(im, (240, 260, 1780, 760), grow=1, new=1.0 if s > 0.3 else 0)
    d = C.draw(im)
    C.text(d, (240, 170), '線路の高さ（地形のデータから）', 56, kind='serif', anchor='lm')
    a = C.ramp(s, 1.2)
    C.tag(d, X(5.5), Y(700), '1931年の線路: 輪で登る', 46, C.OLD, a)
    C.tag(d, X(10.5), Y(470), '1967年の線路: 低い所から山へ', 46, C.NEW, C.ramp(s, 2.0))
    r = C.at_km(NEW, min(NEW[-1, 0], NEW[-1, 0] * C.clamp(s / (L[6] - L[5]))))
    C.dot(im, X(r[0]), Y(r[1]), 13, C.WHITE)
    C.text(d, (1780, 850), '破線はトンネルの中（補間）。縦を強調した模式図', 40, C.SOFT, anchor='rm')
    return im


def summit(t, s):
    """山の模式図。新清水トンネルのいちばん高い所は、清水トンネルより 58 m 低い。"""
    im = C.blank()
    g = C.seg(s, 0.2, 1.6)
    seg, Y = S.mountain(im, show=(1, 1, 0), grow=(1, g, 0), zr=(380, 1100))
    d = C.draw(im)
    a = C.ramp(t, v.at('58メートル低く') - 0.3)
    x = 960
    y0, y1 = Y(676), Y(618)
    d.line((x, y0, x, y1), fill=C.rgba(C.WHITE, a), width=8)
    C.bignum(d, 520, 400, '58m 低い', 150, a=a, anchor='mm')
    b = C.ramp(t, L[7] + 0.2)
    if b > 0:
        C.panel(d, (1180, 190, 1840, 440), b)
        C.text(d, (1510, 240), '輪1つで稼ぐ高さ', 44, C.SOFT, anchor='mm', a=b)
        C.text(d, (1510, 330), '約45m', 110, C.OLD, 'black', 'mm', b)
        C.text(d, (1510, 410), '58m より小さい', 44, anchor='mm', a=C.ramp(t, v.at('大きな差です') - 0.2))
    return im


def below(t, s):
    """新しい線路は、駅よりずっと下を通る。湯檜曽駅と土合駅。"""
    u = C.seg(s, 0, 2.0)
    cam = S.wide_cam(C.lerp(0.082, 0.17, u), lon=C.lerp(138.905, 138.972, u), lat=C.lerp(36.842, 36.815, u), tilt=64)
    im, d = S.wide_base(cam, 0.8, 1.0, labels=())
    for name, key in (('湯檜曽駅', '湯檜曽駅と'), ('土合駅', '土合駅では')):
        lon, lat = C.PLACES[name]
        p = cam.xy(lon, lat, float(C.terrain('wide').height(lon, lat)))
        a = C.ramp(t, v.at(key) - 0.4)
        C.ring(im, p[0], p[1], (30 + 6 * math.sin(s * 5)) * a + 1, C.WHITE, 7, a)
        C.tag(d, p[0], p[1] - 80, name, 56, C.WHITE, a, kind='serif')
    C.shade(im, (1150, 170, 1900, 470), 0.7 * C.ramp(t, L[9]))
    d = C.draw(im)
    C.text(d, (1520, 250), '新潟へ向かう列車のホームは', 48, anchor='mm', a=C.ramp(t, L[9] + 0.3))
    C.text(d, (1520, 360), 'トンネルの中', 110, C.NEW, 'black', 'mm', a=C.ramp(t, v.at('トンネルの中にあります') - 0.3))
    C.exag_tag(d, 2, 40, 150)
    return im


def stairs(t, s):
    """土合駅の断面の模式図。ホームから駅舎まで 70.7 m、486 段。"""
    im = C.blank()
    d = C.draw(im)
    gx0, gy0, gx1, gy1 = 220, 330, 860, 800  # 駅舎 (上) とホーム (下)
    d.polygon([(100, gy0), (gx0 + 220, gy0), (gx1 + 220, 860), (100, 860)], fill=C.rgba((58, 56, 64)))
    d.rectangle((gx0 - 60, gy0 - 110, gx0 + 120, gy0), fill=C.rgba(C.PANEL), outline=C.rgba(C.WHITE), width=4)
    C.text(d, (gx0 + 30, gy0 - 140), '駅舎', 48, anchor='mm')
    d.rounded_rectangle((gx1 - 60, gy1 - 80, gx1 + 400, gy1 + 10), 40, fill=C.rgba(C.BG), outline=C.rgba(C.NEW), width=8)
    C.text(d, (gx1 + 195, gy1 - 36), 'トンネルの中のホーム', 36, C.NEW, anchor='mm')
    g = C.seg(t, L[10] + 0.3, v.at('階段は486') + 0.8)
    n = 60
    k = int(n * g)
    pts = [(gx1 - (gx1 - gx0 - 60) * i / n, gy1 - (gy1 - gy0) * i / n) for i in range(k + 1)]
    for a, b in zip(pts, pts[1:]):
        d.line((a[0], a[1], b[0], a[1]), fill=C.rgba(C.WHITE), width=5)
        d.line((b[0], a[1], b[0], b[1]), fill=C.rgba(C.WHITE), width=5)
    if pts:
        C.dot(im, pts[-1][0], pts[-1][1] - 16, 14, C.WHITE)
    d = C.draw(im)
    a = C.ramp(t, v.at('高さの差が') - 0.2)
    C.bignum(d, 1500, 330, f'{70.7 * C.seg(t, v.at("高さの差が") - 0.2, v.at("70.7メートル") + 0.6):.1f}m', 210, a=a, stroke=0)
    C.text(d, (1500, 190), '土合駅 ホームから駅舎まで', 46, C.SOFT, anchor='mm', a=a)
    a = C.ramp(t, v.at('階段は486') - 0.2)
    C.bignum(d, 1500, 600, f'{486 * C.seg(t, v.at("階段は486") - 0.2, v.at("階段は486") + 0.9):.0f}段', 210, a=a, stroke=0)
    a = C.ramp(t, L[11] + 0.3)
    z = 1 + 0.15 * (1 - C.ramp(t, L[11] + 0.3, 0.4))
    C.text(d, (1550, 790), '「日本一のモグラ駅」', 66 * z, kind='serif', anchor='mm', a=a)
    C.text(d, (60, 150), '模式図', 40, C.SOFT, anchor='lm')
    return im


def split(t, s):
    """新潟へは 1967 年の線路、東京へは 1931 年の線路。"""
    cam = S.wide_cam(0.082 * (1 + 0.004 * s), tilt=66)
    im, d = S.wide_base(cam, 1.0, 1.0)
    S.runner(im, cam, NEW, NEW[-1, 0] * C.clamp(s / (L[13] - L[12])) if t < L[13] else NEW[-1, 0])
    if t >= L[13]:
        S.runner(im, cam, OLD, OLD[-1, 0] * (1 - C.clamp((t - L[13]) / (v.total - L[13] - 1.2))))
    C.tag(d, 520, 230, '◀ 新潟へ  1967年の線路（輪なし）', 56, C.NEW, C.ramp(s, 0.3), kind='black')
    C.tag(d, 1340, 340, '東京へ ▶  1931年の線路（輪2つ）', 56, C.OLD, C.ramp(t, L[13] + 0.2), kind='black')
    C.exag_tag(d, 2, 40, 150)
    return im


SUG = C.CREDIT_SUGITA
if __name__ == '__main__':
    C.chapter(2, '新潟へ向かう列車は、どこを通る？', [
        (0, single, f'{SUG}  |  {C.CREDIT_MAP}'), (L[2], newline, f'{C.CREDIT_NIIGATA}  |  {C.CREDIT_MAP}'),
        (L[4], longer, f'長さ: {C.CREDIT_NIIGATA}'), (L[5], lower, C.CREDIT_CALC),
        (L[6], summit, f'58 m: {SUG}  |  清水トンネルは同じ資料の図、新清水トンネルは計算'), (L[8], below, f'{C.CREDIT_NIIGATA}  |  {C.CREDIT_MAP}'),
        (L[10], stairs, f'標高差 70.7 m、486 段、「日本一のモグラ駅」: {C.CREDIT_NIIGATA}'), (L[12], split, C.CREDIT_MAP)], v)
