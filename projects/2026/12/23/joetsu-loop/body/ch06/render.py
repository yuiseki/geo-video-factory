"""新幹線は、雪国の町をどう変えた？ 越後湯沢の地形と、リゾートマンションの数。

  python3 body/ch06/render.py            body/ch06/candidates/ch06.mp4 を書き出す
  python3 body/ch06/render.py --stills   場面ごとの静止画の一覧 (candidates/stills/ch06.jpg)
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
import scenes as S  # noqa: E402
from common import H, W  # noqa: E402,F401

v = C.chapter_voice(6)
L = [l['start'] for l in v.lines] + [v.total]
ST = C.PLACES['越後湯沢駅']


def town(t, fade=1.0, s0=0.0):
    """越後湯沢の谷を、ゆっくり回りながら見る。"""
    cam = C.terrain('yuzawa').view(ST[0] + 0.004, ST[1] - 0.004, 0.6 * (1 + 0.002 * (t + s0)), 20 + 1.6 * (t + s0), 58, 2.0, h0=340, cy=600)
    im = cam.image(fade=fade)
    r = C.shinkansen()
    C.stroke(im, cam.xy(r[:, 1], r[:, 2], 360.0), C.mix(C.SHIN, C.BG, 1 - fade), 10, 1, (18, 12), 3)
    p = cam.xy(ST[0], ST[1], 360.0)
    return im, cam, p


def arrive(t, s):
    """大清水トンネルを抜けて、越後湯沢へ。"""
    if t < L[1]:
        u = C.seg(s, 0, L[1] - 0.5)
        cam = S.wide_cam(C.lerp(0.062, 0.1, u), lon=C.lerp(138.892, 138.83, u), lat=C.lerp(36.835, 36.91, u), cy=640, tilt=64)
        im, d = S.wide_base(cam, 0.5, 0.5, 1.0, labels=('越後湯沢駅',), shin_g=C.lerp(0.3, 1.0, u))
        C.exag_tag(d, 2)
        return im
    im, cam, p = town(t)
    d = C.draw(im)
    C.ring(im, p[0], p[1], 34 + 6 * math.sin(t * 5), C.WHITE, 7)
    C.tag(C.draw(im), p[0], p[1] + 100, '越後湯沢駅', 60, kind='serif')
    d = C.draw(im)
    if t < L[2]:
        C.tag(d, 960, 262, '上越新幹線 1982年', 80, C.SHIN, C.ramp(t, L[1] + 0.2), kind='black')
        C.tag(d, 960, 374, '東京からすぐに行ける町に', 80, a=C.ramp(t, v.at('東京からすぐに') - 0.2), kind='black')
    elif t < L[3]:
        C.tag(d, 620, 300, 'スキーブーム', 110, a=C.ramp(t, L[2] + 0.2), kind='black')
        C.tag(d, 1300, 300, 'バブル景気', 110, a=C.ramp(t, v.at('バブル景気') - 0.2), kind='black')
    else:
        z = 1 + 0.12 * (1 - C.ramp(t, L[3] + 0.3, 0.4))
        C.tag(d, 960, 300, 'リゾートマンションが次々と', 96 * z, a=C.ramp(t, L[3] + 0.3), kind='black')
    C.exag_tag(d, 2)
    return im


BARS = [('1980年代\nなかばまで', 2, '年1〜2棟', 'それが1989年度'), ('1989年度', 10, '10棟', '1989年度に'), ('1990年度', 15, '15棟', '1990年度には'), ('1993年度', 2, '2棟', None)]


def built(t, s, last=False):
    """その年度に建ったマンションの棟数 (軸は 0 から)。"""
    im = C.blank()
    d = C.draw(im)
    C.text(d, (180, 172), '湯沢町で、その年度に建ったマンション', C.MIN, kind='serif', anchor='lm')
    y1, k = 780, 24
    d.line((180, y1, 1740, y1), fill=C.WHITE, width=4)
    ts = [L[4] + 0.2, v.at('1989年度に') - 0.2, v.at('1990年度には') - 0.2, v.at('1993年度の2棟') - 0.3 if last else 1e9]
    for i, ((name, n, lab, _), t0) in enumerate(zip(BARS, ts)):
        x = 260 + 390 * i
        g = C.seg(t, t0, t0 + 0.8)
        if t < t0 - 0.1:
            continue
        col = C.OLD if i in (1, 2) else C.MUTED
        d.rectangle((x, y1 - k * n * g, x + 230, y1), fill=C.rgba(col))
        C.text(d, (x + 115, y1 - k * n * g - (92 if i else 64)), lab if g >= 1 else f'{n * g:.0f}棟', 160 if i else 96, C.WHITE, 'black', 'mm')
        for j, row in enumerate(name.split('\n')):
            C.text(d, (x + 115, y1 + 42 + 62 * j), row, C.MIN, anchor='mm')
    if last:
        C.text(d, (1590, 380), 'これを最後に', C.MIN, anchor='mm', a=C.ramp(t, v.at('最後に建っていません') - 0.2))
        C.text(d, (1590, 470), '建っていない', 80, kind='black', anchor='mm', a=C.ramp(t, v.at('最後に建っていません') - 0.2))
    return im


def totals(t, s):
    """57 棟、1 万 4665 戸、タワー 4 棟、人口 約 8 千人。"""
    im, cam, p = town(t, 0.4)
    d = C.draw(im)
    C.text(d, (960, 190), '湯沢町のマンション（共同通信 2024年）', C.MIN, C.SOFT, 'serif', 'mm')
    if t < L[7]:
        g = C.seg(t, L[5] + 0.3, v.at('57棟') + 0.5)
        C.bignum(d, 520, 400, f'{57 * g:.0f}棟', 250, a=C.ramp(t, L[5] + 0.3))
        g = C.seg(t, v.at('1万4665戸') - 0.3, v.at('1万4665戸') + 1.0)
        C.bignum(d, 1320, 400, f'{14665 * g:,.0f}戸', 190, a=C.ramp(t, v.at('1万4665戸') - 0.3))
        a = C.ramp(t, L[6] + 0.2)
        C.tag(d, 960, 650, '30階建て以上のタワーマンション', 56, a=a)
        C.bignum(d, 960, 800, '4棟', 170, a=C.ramp(t, v.at('4棟あります') - 0.3))
    else:
        s2 = t - L[7]
        for i, (name, n, col, t0, lab) in enumerate((('マンションの部屋', 14665, C.OLD, L[7] - 1, '14,665戸'), ('町の人口', 8000, C.WHITE, L[7] + 0.2, '約8,000人'))):
            y = 330 + 220 * i
            g = C.seg(t, t0, t0 + 0.9)
            C.text(d, (200, y - 44), name, C.MIN, anchor='lm')
            C.bar(d, 200, y, 0.06 * n * g, 90, col)
            C.text(d, (200 + 0.06 * n * g + 26, y + 45), lab, 160, col, 'black', 'lm', a=C.ramp(t, t0 + 0.3))
        d.line((200, 270, 200, 660), fill=C.WHITE, width=4)
        C.bignum(d, 960, 790, '部屋の数のほうが多い', 110, a=C.ramp(t, v.at('部屋の数のほうが') - 0.2))
    return im


def residents(t, s):
    """マンションに住む人は、178 人から 1700 人超へ。町の人のおよそ 2 割。"""
    im, cam, p = town(t, 0.4, 20)
    d = C.draw(im)
    C.text(d, (960, 190), 'マンションに住む人（共同通信 2024年）', C.MIN, C.SOFT, 'serif', 'mm')
    C.text(d, (400, 330), '1997年', 60, anchor='mm')
    C.bignum(d, 400, 500, '178人', 170, a=C.ramp(t, v.at('178人から') - 0.3))
    a = C.ramp(t, v.at('1700人を超える') - 0.4)
    C.text(d, (790, 500), '→', 110, anchor='mm', a=a)
    g = C.seg(t, v.at('1700人を超える') - 0.4, v.at('1700人を超える') + 0.7)
    C.text(d, (1360, 330), 'いま', 60, anchor='mm', a=a)
    C.bignum(d, 1360, 500, f'{178 + (1700 - 178) * g:,.0f}人超', 170, C.OLD, a)
    if t >= L[10]:
        b = C.ramp(t, L[10] + 0.2)
        x0, y0 = 465, 670
        for i in range(10):
            C.dot(im, x0 + 110 * i, y0 + 40, 38, C.OLD if i < 2 else C.MUTED, 0, b)
        C.text(C.draw(im), (960, 850), '町の人のおよそ2割', 100, kind='black', anchor='mm', a=b)
    return im


def closer(t, s):
    """トンネルが長くなるたびに、東京に近づいた。"""
    im, cam, p = town(t, 0.75, 40)
    d = C.draw(im)
    for i, (y, km, col, t0) in enumerate(((1931, '9.7km', C.OLD, 0.2), (1967, '13.5km', C.NEW, 0.9), (1982, '22.2km', C.SHIN, 1.6))):
        a = C.ramp(s, t0)
        x = (311, 910, 1557)[i]
        C.tag(d, x, 270, f'{y}年', 64, a=a, kind='black')
        C.tag(d, x, 420, km, 160, col, a, kind='black')
    C.tag(d, 960, 600, 'トンネルが長くなるたびに、東京に近づいた', 80, a=C.ramp(t, v.at('東京に近づいて') - 0.4), kind='serif')
    C.exag_tag(d, 2)
    return im


KYODO = '共同通信（47NEWS）2024年4月11日の記事'
if __name__ == '__main__':
    C.chapter(6, '新幹線は、雪国の町をどう変えた？', [
        (0, arrive, C.CREDIT_MAP), (L[4], built, f'棟数: {KYODO}'),
        (L[5], totals, f'57棟、1万4665戸、タワー4棟、人口: {KYODO}  |  {C.CREDIT_GSI}'),
        (L[8], lambda t, s: built(t, s, True), f'棟数: {KYODO}'),
        (L[9], residents, f'178人、1700人超、およそ2割: {KYODO}  |  {C.CREDIT_GSI}'),
        (L[11], closer, f'{C.CREDIT_JSCE}  |  {C.CREDIT_MAP}')], v)
